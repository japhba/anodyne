"""Regression checks on built fonts. Set ANODYNE_FONTS for a staged distribution."""
import os
from pathlib import Path
import re
import sys
import unittest
import unicodedata
from urllib.parse import unquote
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from check import check_metadata, check_variation, check_math
from compare_alphabets import ACCENTED
from mathweb import adapter_specs
from build import WEB_BASES, WEB_MARKS, WEB_RANGES, unicodes

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))


class FontReleaseTests(unittest.TestCase):
    def test_metadata(self):
        version = re.search(r"^VERSION = ['\"]([^'\"]+)", (ROOT / 'sources/build.py').read_text(), re.M)[1]
        files = sorted(p for p in FONTS.glob('*/*') if p.suffix in ('.ttf', '.woff2'))
        self.assertEqual(len(files), 8 + 2 * (len(WEB_RANGES) + len(adapter_specs())))
        for path in files:
            with self.subTest(font=path.name):
                self.assertEqual(check_metadata(path, version), [])

    def test_production_names(self):
        for path in FONTS.glob('*/*.ttf'):
            with self.subTest(font=path.name), TTFont(path, lazy=True) as f:
                self.assertFalse([r.nameID for r in f['name'].names if r.platformID == 1])
                names = f.getGlyphOrder()
                self.assertEqual(len(set(names)), len(names))
                self.assertEqual(f['post'].formatType, 2)
                for n in names:
                    if n not in ('.notdef', '.null'):
                        self.assertRegex(n, r'^[A-Za-z][A-Za-z0-9._]{0,30}$')

    def test_web_ranges_reach_every_encoded_character(self):
        for style in ('roman', 'italic'):
            exposed = set()
            for part, ranges in WEB_RANGES:
                with TTFont(FONTS / 'webfonts' / f'anodyne-{style}-{part}.woff2') as web:
                    exposed.update(set(unicodes(ranges)).intersection(web.getBestCmap()))
            prefix = 'Anodyne-Italic' if style == 'italic' else 'Anodyne'
            with TTFont(next((FONTS / 'variable').glob(prefix + '[[]*.ttf'))) as desktop:
                self.assertEqual(set(desktop.getBestCmap()), exposed)

    def test_web_clusters_and_selectors(self):
        def sequences(font):
            return {(u, sel) for t in font['cmap'].tables if t.format == 14
                    for sel, entries in t.uvsDict.items() for u, _ in entries}

        css = (FONTS / 'webfonts' / 'anodyne.css').read_text()
        for style in ('roman','italic'):
            exposed = set()
            prefix = 'Anodyne-Italic' if style == 'italic' else 'Anodyne'
            with TTFont(next((FONTS / 'variable').glob(prefix + '[[]*.ttf')), lazy=True) as f:
                expected = sequences(f)
                marks = set(f.getBestCmap()).intersection(unicodes(WEB_MARKS))
            self.assertGreaterEqual(len(expected), 51)
            for part, ranges in WEB_RANGES:
                name = f'anodyne-{style}-{part}.woff2'
                rule, = (line for line in css.splitlines() if name in line)
                self.assertIn(f'unicode-range: {ranges};', rule)
                allowed = set(unicodes(ranges))
                with TTFont(FONTS / 'webfonts' / name, lazy=True) as f:
                    physical = set(f.getBestCmap())
                    codes = allowed.intersection(physical)
                    if part in ('latin', 'math-alpha', 'greek'):
                        # The alternate glyphs need the same height references
                        # as the desktop face, outside the CSS selection range.
                        for char in 'БЕОСПхопруф':
                            self.assertIn(ord(char), physical, name)
                            self.assertNotIn(ord(char), allowed, name)
                    if part in WEB_BASES:
                        self.assertTrue(marks.issubset(codes), name)
                    if part == 'phonetic':
                        self.assertTrue(set(map(ord, 'əɜ˞ɚɝ')).issubset(codes), name)
                        refs = set(map(ord, 'CEHLOQSTUZbcdefghijknopqrsuvxyz'))
                        refs.update(map(ord, '⁰¹²³⁵⁷ⁱ'))
                        refs.update(map(ord, '₀₁₂₃₅₇₈ⱼₕₖₗₐₑₒₓₙₛₚ'))
                        self.assertTrue(refs.issubset(physical), name)
                        self.assertTrue(refs.isdisjoint(allowed), name)
                    if part == 'latin':
                        self.assertTrue({ord(c) for c in 'ftilſﬀﬁﬂﬃﬄﬅﬆ'} <= codes, name)
                        for letters in (ACCENTED, unicodedata.normalize('NFD', ACCENTED)):
                            self.assertEqual(set(map(ord, letters)) - codes, set(), name)
                    exposed.update((u,v) for u,v in sequences(f) if u in codes and v in allowed)
            self.assertEqual(expected, exposed)

    def test_web_alphabet_sizes_and_math_fallback(self):
        # The 37 MB expanded text subset failed to load in WPE WebKit.
        # Keep each text subset within the size of the tested Greek fonts.
        for path in (FONTS / 'webfonts').glob('*.woff2'):
            with self.subTest(path=path.name), path.open('rb') as binary:
                header = binary.read(20)
                self.assertEqual(header[:4], b'wOF2')
                self.assertLess(int.from_bytes(header[16:20], 'big'), 30 * 1024**2)
        css = (FONTS / 'mathwebfonts/anodyne-math.css').read_text().splitlines()
        for style in ('', '-italic'):
            name = 'anodyne-math' + style + '.woff2'
            rule, = (r for r in css if name in r)
            urls = re.findall(r'url\("([^"]+)"\) format\("([^"]+)"\)', rule)
            variable, = (FONTS / 'variable').glob(
                ('Anodyne-Italic' if style else 'Anodyne') + '[[]*.ttf')
            self.assertEqual([(unquote(url), fmt) for url, fmt in urls],
                             [('./' + name, 'woff2'), ('../variable/' + variable.name, 'truetype')])

    def test_web_alphabets_remain_in_single_subsets(self):
        import json
        maps = json.loads((ROOT / 'assets/math-variants.json').read_text())['styles']
        alternates = {'script', 'bold-script', 'fraktur', 'bold-fraktur', 'double-struck', 'monospace'}
        ranges = {key: set(unicodes(spec)) for key, spec in WEB_RANGES}
        for name, mapping in maps.items():
            part = 'math-alpha' if name in alternates else 'math-letters'
            with self.subTest(style=name):
                self.assertFalse(set(map(ord, mapping.values())) - ranges[part])
        for style in ('roman', 'italic'):
            for part in ('latin', 'math-alpha'):
                path = FONTS / 'webfonts' / f'anodyne-{style}-{part}.woff2'
                with TTFont(path, lazy=True) as font:
                    physical = set(font.getBestCmap())
                    for hand in alternates:
                        for plain, styled in maps[hand].items():
                            if plain.isascii() and plain.isalnum():
                                self.assertIn(ord(plain), physical, path.name)
                                self.assertIn(ord(styled), physical, path.name)

    def test_grade_and_layout(self):
        for path in (FONTS / 'variable').glob('*.ttf'):
            with self.subTest(font=path.name):
                errors, samples = check_variation(path)
                self.assertEqual(errors, [])
                self.assertEqual(len(samples), 12)

    def test_math_constructions_and_variations(self):
        for path in list(FONTS.glob('*/*.ttf')) + list((FONTS / 'mathwebfonts').glob('*.woff2')):
            with self.subTest(font=path.name):
                errors, _ = check_math(path)
                self.assertEqual(errors, [])

    def test_every_math_alphanumeric_responds_to_weight_width_and_grade(self):
        for path in (FONTS / 'variable').glob('*.ttf'):
            with self.subTest(font=path.name), TTFont(path) as font:
                characters = {codepoint: name for codepoint, name in font.getBestCmap().items()
                              if (0x1D400 <= codepoint <= 0x1D7FF
                                  or 0x1EE00 <= codepoint <= 0x1EEFF
                                  or (0x2100 <= codepoint <= 0x214F
                                      and (unicodedata.decomposition(chr(codepoint)).startswith('<font>')
                                           or unicodedata.name(chr(codepoint), '').startswith(
                                               ('SCRIPT ', 'BLACK-LETTER ', 'DOUBLE-STRUCK ')))))}
                self.assertGreaterEqual(len(characters), 1177)
                self.assertTrue({0x212C, 0x210C, 0x210D, 0x2118, 0x213D, 0x2146} <= characters.keys(),
                                'Historical mathematical letterlike symbols belong to the alphabet test')
                # This sans-serif family intentionally aliases some serif and
                # sans mathematical codepoints to the same drawing.
                names = set(characters.values())
                # Optical, dotless and chancery glyphs also belong to these
                # alphabets. The separate Greek suite covers the new ss08–14
                # families, so avoid rechecking their Greek targets here.
                greek = re.compile(r'^uni[0-9A-F]+[.]ss(?:0[89]|1[0-4])(?:[.]|$)')
                edges = []
                for lookup in font['GSUB'].table.LookupList.Lookup:
                    for subtable in lookup.SubTable:
                        subtable = getattr(subtable, 'ExtSubTable', subtable)
                        for source, targets in getattr(subtable, 'mapping', {}).items():
                            edges.extend((source, target) for target in
                                         (targets if isinstance(targets, list) else [targets]))
                        for source, targets in getattr(subtable, 'alternates', {}).items():
                            edges.extend((source, target) for target in targets)
                while True:
                    descendants = {target for source, target in edges if source in names
                                   and not greek.match(target)}
                    if descendants <= names:
                        break
                    names.update(descendants)
                locations = [
                    {'wght': 400, 'wdth': 100, 'GRAD': 0},
                    {'wght': 900, 'wdth': 100, 'GRAD': 0},
                    {'wght': 400, 'wdth': 62.5, 'GRAD': 0},
                    {'wght': 400, 'wdth': 100, 'GRAD': 150},
                ]
                glyphsets = [font.getGlyphSet(location=l) for l in locations]
                unchanged = {'weight': [], 'width': [], 'grade': []}
                for name in names:
                    areas = []
                    for glyphset in glyphsets:
                        pen = AreaPen(glyphset)
                        glyphset[name].draw(pen)
                        areas.append(pen.value)
                    for i, axis in enumerate(unchanged, 1):
                        if abs(areas[0] - areas[i]) < 1:
                            unchanged[axis].append(name)
                self.assertEqual(unchanged, {'weight': [], 'width': [], 'grade': []})


if __name__ == '__main__':
    unittest.main()
