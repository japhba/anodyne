"""Compare the released variable fonts with all eight Heros references."""

from base64 import b64decode
from collections import Counter
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile

from fontTools.ttLib import TTFont
import numpy as np
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from build import VF
from compare_heros import CUTS, sheet, standalone
from lowercase import Outline, reference, slope_of
from review import master_coordinates, measure


def face(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


def joins(font, ch, tilt):
    """Measure the two narrowest joins on the stem side of the bowl."""
    pen = Outline()
    font.draw_glyph_with_pen(font.get_nominal_glyph(ord(ch)), pen)
    outer, inner = sorted(pen.loops, key=lambda p: np.ptp(p[:, 1]), reverse=True)
    mid = (min(inner[:, 1]) + max(inner[:, 1])) * 0.5

    def horizontal(points):
        # Remove the slant to choose the stem side. Measure the actual
        # distances on the original curves, including the slant.
        return (points[:, 0] - points[:, 1] * tilt) * (1 if ch in 'bp' else -1)

    x = horizontal(inner)
    near = outer[horizontal(outer) < (min(x) + max(x)) * 0.5]
    for sign in (1, -1):
        a = near[sign * (near[:, 1] - mid) > 0]
        b = inner[sign * (inner[:, 1] - mid) > 0]
        diff = a[:, None, :] - b[None, :, :]
        yield np.sqrt(np.min(np.sum(diff * diff, axis=2)))


class OfflineOverlayTests(unittest.TestCase):
    def test_self_contained_archive(self):
        sheets = {'regular': {
            'anodyne': {'licence': 'A & B'},
            'heros': {'licence': 'C < D'},
            'items': [{'name': '</script>'}],
        }}
        with TemporaryDirectory() as folder:
            target = Path(folder) / 'Anodyne-heros.html'
            archive = target.with_suffix('.zip')
            standalone(sheets, target, archive)
            with zipfile.ZipFile(archive) as bundle:
                self.assertEqual(len(bundle.namelist()), 3)
                self.assertEqual(bundle.read('OFL.txt'), b'A & B')
                self.assertEqual(bundle.read('GUST-FONT-LICENSE.txt'), b'C < D')
                self.assertEqual(bundle.read(target.name), target.read_bytes())
            text = target.read_text(encoding='utf-8')
            self.assertNotIn('href="../', text)
            self.assertNotIn('src="heros.js"', text)
            self.assertNotIn('src="bookmark.js"', text)
            self.assertNotIn('url("../', text)
            ui = text.split('data:font/woff2;base64,', 1)[1].split('"', 1)[0]
            self.assertEqual(b64decode(ui, validate=True), (ROOT / 'assets/anodyne-ui.woff2').read_bytes())
            self.assertIn('C &lt; D', text)
            embedded = text.split('id="sheets">', 1)[1].split('</script>', 1)[0]
            self.assertEqual(json.loads(embedded), sheets)


@unittest.skipUnless((FONTS / 'variable' / VF[False]).is_file(), 'Run make build first')
class HerosOverlayTests(unittest.TestCase):
    def test_comparison_set(self):
        order = None
        for width, weight, italic in CUTS:
            path = FONTS / 'variable' / VF[italic]
            data = sheet(path, width, weight, italic)
            with self.subTest(style=data['title']):
                rows = data['items']
                self.assertEqual(Counter(row['feature'] for row in rows), {
                    '': 668, 'smcp': 199, 'c2sc': 1, 'pnum': 10,
                    'onum pnum': 10, 'onum tnum': 10, 'zero': 1,
                })
                for face_id in ('a', 'h'):
                    self.assertEqual(len({r[face_id]['name'] for r in rows}), len(rows))
                keys = [(r['code'], r['feature']) for r in rows]
                if order is None:
                    order = keys
                self.assertEqual(order, keys)
                self.assertIn('Open Font License', data['anodyne']['licence'])
                self.assertIn('Jackowski', data['heros']['copyright'])
                self.assertIn('GUST Font License', data['heros']['licence'])
                self.assertEqual([chr(r['code']) for r in rows if 'strokes' in r['a']], list('aen'))
                for row in rows:
                    if 'strokes' in row['a']:
                        parts = {
                            'a': ('join', 'floor', 'head'),
                            'e': ('floor', 'bar', 'head'),
                            'n': ('shoulder', 'turn'),
                        }[chr(row['code'])]
                        self.assertFalse(row['feature'])
                        for side in ('a', 'h'):
                            self.assertEqual(tuple(row[side]['strokes']), parts)
                            for stroke in row[side]['strokes'].values():
                                start, end = map(np.array, (stroke['start'], stroke['end']))
                                self.assertAlmostEqual(
                                    np.linalg.norm(start - end), stroke['thickness'], delta=0.052
                                )
                                self.assertGreater(stroke['thickness'], 30)
                    else:
                        self.assertNotIn('strokes', row['h'])
                    self.assertGreaterEqual(row['shared'], 0)
                    self.assertLessEqual(row['shared'], min(row['a']['area'], row['h']['area']))
                    ch = chr(row['code'])
                    if ch == 'a' and not row['feature']:
                        self.assertGreater(row['shared'], 0.8 * row['h']['area'])
                    # Small capitals have their own width and need enough
                    # colour to sit beside a full-size lowercase stem.
                    if row['feature'] == 'smcp' and ch in 'behios':
                        ratio = row['a']['area'] / row['h']['area']
                        self.assertAlmostEqual(ratio, 1, delta=0.11, msg=ch)

    def test_bowls_and_figures(self):
        for width, weight, italic in CUTS:
            path = FONTS / 'variable' / VF[italic]
            source = reference(weight, width, italic)
            font, ref = face(path), face(source)
            font.set_var_coords_normalized(master_coordinates(path)[weight, width, 0, 14])
            for ch in 'bdgpq':
                actual = joins(font, ch, slope_of(path))
                expected = joins(ref, ch, slope_of(source))
                for turn, a, b in zip(('top', 'bottom'), actual, expected, strict=True):
                    with self.subTest(style=source.name, letter=ch, turn=turn):
                        self.assertAlmostEqual(a / b, 1, delta=0.17)
            with self.subTest(style=source.name, figure='4'):
                areas = [measure(f, f.get_nominal_glyph(ord('4')))[9] for f in (font, ref)]
                self.assertAlmostEqual(areas[0] / areas[1], 1, delta=0.18)
            with self.subTest(style=source.name, sign='hyphen'):
                a, b = [measure(f, f.get_nominal_glyph(ord('-'))) for f in (font, ref)]
                self.assertAlmostEqual(a[4] - a[2], b[4] - b[2], delta=5)

    def test_attached_hooks_and_stacked_accents(self):
        for italic in (False, True):
            path = FONTS / 'variable' / VF[italic]
            font = face(path)
            for point, coords in master_coordinates(path).items():
                font.set_var_coords_normalized(coords)
                with self.subTest(italic=italic, point=point):
                    # The ogonek stays on the right foot of a even when
                    # the heel flattens at heavy weights.
                    self.assertEqual(measure(font, font.get_nominal_glyph(ord('ą')))[6:8], [1, 1])
            with TTFont(path, lazy=True) as f:
                glyphs, cmap = f['glyf'], f.getBestCmap()
                for ch in 'ḮḯǗǘǛǜ':
                    with self.subTest(italic=italic, letter=ch):
                        _, dots, tone = glyphs[cmap[ord(ch)]].components
                        self.assertGreater(
                            tone.y + glyphs[tone.glyphName].yMin,
                            dots.y + glyphs[dots.glyphName].yMax,
                        )
                for ch in 'ΐΰ':
                    with self.subTest(italic=italic, letter=ch):
                        self.assertEqual(len(glyphs[cmap[ord(ch)]].components), 2)
