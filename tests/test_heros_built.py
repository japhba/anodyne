"""Heros text proportions, the optical-size axis and the told-apart set."""
import os
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
HEROS = ROOT / 'sources/heros/texgyreheros'
VF = {False: 'Anodyne[GRAD,opsz,wdth,wght].ttf', True: 'Anodyne-Italic[GRAD,opsz,wdth,wght].ttf'}


def bounds(glyphset, name):
    pen = BoundsPen(glyphset)
    glyphset[name].draw(pen)
    return pen.bounds


def shaped(path, text, features=None, variations=None):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    if variations:
        font.set_variations(variations)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [(i.codepoint, p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


class HerosReleaseTests(unittest.TestCase):
    def setUp(self):
        if not (FONTS / 'variable' / VF[False]).exists():
            self.skipTest('Release fonts are built by make build')

    def test_optical_size_axis(self):
        for italic in (False, True):
            with TTFont(FONTS / 'variable' / VF[italic]) as font:
                axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font['fvar'].axes}
                self.assertEqual(axes['opsz'], (6, 14, 72))
                self.assertEqual(set(axes), {'wght', 'wdth', 'GRAD', 'opsz'})
                stat = font['STAT'].table
                design = stat.DesignAxisRecord.Axis
                self.assertEqual([r.AxisTag for r in design], ['wght', 'wdth', 'GRAD', 'opsz', 'ital'])
                self.assertEqual([r.AxisOrdering for r in design], list(range(5)))
                values = stat.AxisValueArray.AxisValue
                self.assertEqual([r.Value for r in values if r.AxisIndex == 3], [6, 14, 72])
                slant, = [r for r in values if r.AxisIndex == 4]
                self.assertEqual(slant.Value, int(italic))
                if not italic:
                    self.assertEqual(slant.LinkedValue, 1)
                    self.assertTrue(slant.Flags & 2)
                for inst in font['fvar'].instances:
                    self.assertEqual(inst.coordinates['opsz'], 14)

    def test_default_letters_keep_heros_bounds_and_spacing(self):
        for italic, heros in ((False, 'texgyreheros-regular.otf'), (True, 'texgyreheros-italic.otf')):
            with TTFont(FONTS / 'variable' / VF[italic]) as font, TTFont(HEROS / heros) as ref:
                gs, rs = font.getGlyphSet(location={}), ref.getGlyphSet()
                fc, rc = font.getBestCmap(), ref.getBestCmap()
                for ch in 'aegnsRQ&':
                    with self.subTest(italic=italic, ch=ch):
                        a, b = bounds(gs, fc[ord(ch)]), bounds(rs, rc[ord(ch)])
                        for u, v in zip(a, b):
                            self.assertAlmostEqual(u, v, delta=2.5)
                        self.assertAlmostEqual(gs[fc[ord(ch)]].width, rs[rc[ord(ch)]].width, delta=1)

    def test_optical_size_changes_text_and_kept_drawings(self):
        path = FONTS / 'variable' / VF[False]
        for text in ('Hamburg', 'Жизнь', 'αβγ', '∑∫≤'):
            small = shaped(path, text, variations={'opsz': 6})
            text_ = shaped(path, text, variations={'opsz': 14})
            large = shaped(path, text, variations={'opsz': 72})
            with self.subTest(text=text):
                self.assertGreater(sum(a for _, a in small), sum(a for _, a in text_))
                self.assertLess(sum(a for _, a in large), sum(a for _, a in text_))

    def test_cyrillic_and_greek_are_drawn(self):
        with TTFont(FONTS / 'variable' / VF[False]) as font:
            cmap = font.getBestCmap()
            glyf = font['glyf']
            for ch in 'БДЖЗИЛПФЦЧШЩЪЫЬЭЮЯбджзилпфцчшщъыьэюяαηλπ':
                with self.subTest(ch=ch):
                    self.assertGreater(glyf[cmap[ord(ch)]].numberOfContours, 0)

    def test_told_apart_set(self):
        path = FONTS / 'variable' / VF[False]
        plain = shaped(path, 'Il')
        apart = shaped(path, 'Il', {'ss15': True})
        self.assertNotEqual(plain[0][0], apart[0][0])
        self.assertNotEqual(plain[1][0], apart[1][0])

    def test_static_faces_are_static_text_size(self):
        for name in ('Anodyne-Regular.ttf', 'Anodyne-Bold.ttf', 'Anodyne-Italic.ttf', 'Anodyne-BoldItalic.ttf'):
            with self.subTest(name=name), TTFont(FONTS / 'static' / name) as font:
                self.assertNotIn('fvar', font)
                self.assertNotIn('gvar', font)
                self.assertIn('MATH', font)


if __name__ == '__main__':
    unittest.main()
