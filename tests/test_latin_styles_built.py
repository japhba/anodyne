"""Ordinary Latin and mathematical Unicode must select identical drawings."""

import json
import os
from pathlib import Path
from string import ascii_letters, digits
import sys
import unittest

from fontTools.ttLib import TTFont
import pathops
import uharfbuzz as hb
import unicodedata2 as ud

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from review import master_coordinates

# An independent Unicode map, including the Letterlike Symbols exceptions.
MATH = json.loads((ROOT / 'assets/math-variants.json').read_text())['styles']
HANDS = (
    'script',
    'bold-script',
    'fraktur',
    'bold-fraktur',
    'double-struck',
    'monospace',
    'chancery',
)


def sets(level=0):
    for number, hand in enumerate(HANDS, 8):
        source = MATH['script' if hand == 'chancery' else hand]
        letters = {ord(c): source[c] for c in ascii_letters + digits if c in source}
        yield (
            {f'ss{number:02d}': 1, 'ssty': level},
            letters,
            {'ss01': int(hand == 'chancery'), 'ssty': level},
        )


def open_font(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


def shape(font, text, settings, language='en'):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = language
    hb.shape(font, buf, settings)
    return [
        (g.codepoint, p.x_advance, p.x_offset, p.y_offset)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True)
    ]


def outlines(font, text, settings):
    origin = 0
    for gid, width, x, y in shape(font, text, settings):
        ink = pathops.Path()
        font.draw_glyph_with_pen(gid, ink.getPen())
        yield ink.transform(1, 0, 0, 1, origin + x, y)
        origin += width


class LatinSets(unittest.TestCase):
    def test_text_math_and_indices(self):
        for folder, count in (('variable', 2), ('static', 4)):
            paths = sorted((FONTS / folder).glob('*.ttf'))
            self.assertEqual(len(paths), count)
            for path in paths:
                font = open_font(path)
                text = ascii_letters + digits
                for level in range(3):
                    seen = set()
                    for style, mapping, math in sets(level):
                        encoded = text.translate(mapping)
                        with self.subTest(font=path.name, features=style):
                            result = shape(font, text, style)
                            self.assertEqual(result, shape(font, encoded, math))
                            self.assertEqual(len(result), len(text))
                            self.assertTrue(all(g[0] for g in result))
                            seen.add(tuple(result))
                            self.assertEqual(
                                shape(font, '𝔄𝔅ℭ 𝒜ℋ 𝕔𝕕 𝚡𝚢', style),
                                shape(font, '𝔄𝔅ℭ 𝒜ℋ 𝕔𝕕 𝚡𝚢', {'ssty': level}),
                            )
                            self.assertEqual(
                                shape(font, 'ÆØß Ж', style),
                                shape(font, 'ÆØß Ж', {'ssty': level}),
                            )
                    self.assertEqual(len(seen), 7)

    def test_every_master(self):
        text = ascii_letters + digits
        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            font = open_font(path)
            locations = master_coordinates(path)
            self.assertEqual(len(locations), 72)
            for point, coordinates in locations.items():
                font.set_var_coords_normalized(coordinates)
                for level in range(3):
                    for style, mapping, math in sets(level):
                        self.assertEqual(
                            shape(font, text, style),
                            shape(font, text.translate(mapping), math),
                            (path.name, point, style),
                        )

    def test_monospace_bowls_at_index_sizes(self):
        # A capped horizontal in a Black caption must not make the two
        # indices identical. Inspect the ink as well as the fixed cell.
        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            font = open_font(path)
            for point, coordinates in master_coordinates(path).items():
                font.set_var_coords_normalized(coordinates)
                rows = [
                    shape(font, 'PRΡῬ', {'ss13': 1, 'ssty': level}) for level in range(3)
                ]
                self.assertTrue(all(len(row) == 4 for row in rows))
                self.assertEqual(len({entry[1] for row in rows for entry in row}), 1)
                for letter, sizes in zip('PRΡῬ', zip(*rows, strict=True), strict=True):
                    widths = [font.get_glyph_extents(entry[0]).width for entry in sizes]
                    with self.subTest(path=path.name, location=point, letter=letter):
                        self.assertGreaterEqual(widths[1] - widths[0], 4)
                        self.assertGreaterEqual(widths[2] - widths[1], 4)

    def test_mixed_text_and_local_forms(self):
        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            font = open_font(path)
            for style, mapping, math in sets():
                with self.subTest(font=path.name, features=style):
                    latin = 'ABC abc'
                    greek = 'ΑΒΓ αβγ'
                    run = shape(font, latin + ' · ' + greek, style)
                    self.assertEqual(run[: len(latin)], shape(font, latin.translate(mapping), math))
                    self.assertEqual(run[-len(greek) :], shape(font, greek, style, 'el'))
                    self.assertNotEqual(run[-len(greek) :], shape(font, greek, {}, 'el'))
                    for language, text, base in (
                        ('ro', 'ŞşŢţ', 'ȘșȚț'),
                        ('mh', 'ĻļŅņ', 'ĻļŅņ'),
                        ('nv', 'ĄąĘęĮįŲų', 'ĄąĘęĮįŲų'),
                        ('ee', 'ff ﬀﬁﬂﬃﬄ', 'ff fffiflffiffl'),
                        ('nl', 'Ĳĳ', 'IJij'),
                        ('vi', 'Ấẫắẵ', 'Ấẫắẵ'),
                        ('en', 'ḿẹịọụǹṃṅṣ', 'ḿẹịọụǹṃṅṣ'),
                    ):
                        expected = ud.normalize('NFD', base).translate(mapping)
                        self.assertEqual(
                            shape(font, text, style, language),
                            shape(font, expected, math, language),
                            (text, language),
                        )
                    for bare, dotted in (('ı', 'i'), ('ȷ', 'j')):
                        self.assertEqual(
                            shape(font, bare, style),
                            shape(font, dotted.translate(mapping), dict(math, dtls=1)),
                        )

    def test_words(self):
        # Exercise contextual substitutions, especially default ligatures.
        # An office or an ij should still select every styled letter.
        words = {
            'en': 'ABC affine office files fluff riffraff 07 𝔄ℭ',
            'fr': 'Anaïs déﬁlé café Noël garçon',
            'nl': 'IJsselmeer Ĳsselmeer ijs ĳs fijn',
            'tr': 'İzmir ve ılık çay',
            'vi': 'Nguyễn trường nước ước mơ',
            'pl': 'pięć książek Łódź',
        }
        for path in sorted(FONTS.glob('*/*.ttf')):
            font = open_font(path)
            for level in range(3):
                for style, mapping, math in sets(level):
                    for language, text in words.items():
                        # Expand compatibility ligatures only. Normalizing the
                        # mathematical letters would erase their explicit style.
                        expanded = text.replace('Ĳ', 'IJ').replace('ĳ', 'ij').replace('ﬁ', 'fi')
                        encoded = ud.normalize('NFD', expanded).translate(mapping)
                        settings = dict(math)
                        if 'ı' in encoded:
                            # Mathematical Unicode has no Fraktur dotless i.
                            settings['dtls'] = [
                                (i, i + 1, 1) for i, c in enumerate(encoded) if c == 'ı'
                            ]
                            encoded = encoded.replace('ı', mapping[ord('i')])
                        actual = shape(font, text, style, language)
                        expected = shape(font, encoded, settings, language)
                        self.assertEqual(actual, expected, (path.name, style, language))
                        self.assertTrue(all(g[0] for g in actual))

    def test_accent_decompositions(self):
        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            font = open_font(path)
            accents = {}
            for cp in font.face.unicodes:
                text = ud.normalize('NFD', chr(cp))
                if (
                    len(text) > 1
                    and text[0] in ascii_letters
                    and all(ud.category(c).startswith('M') for c in text[1:])
                ):
                    accents[chr(cp)] = text
            self.assertEqual(len(accents), 489)
            for style, mapping, math in sets():
                with self.subTest(font=path.name, features=style):
                    for ch, text in accents.items():
                        # Unicode calls these cedillas. In the text face,
                        # Latvian uses commas, with the turned one over g.
                        spelling = text
                        if ch in 'ĢĶķĻļŅņŖŗ':
                            spelling = text[0] + '\u0326'
                        elif ch == 'ģ':
                            spelling = 'g\u0314'
                        expected = shape(font, spelling.translate(mapping), math)
                        got = shape(font, ch, style)
                        self.assertEqual(got, expected, ch)
                        self.assertEqual(got, shape(font, text, style), ch)
                        self.assertGreater(len(got), 1, ch)
                        for gid, width, x, y in got[1:]:
                            self.assertTrue(gid, ch)
                            self.assertEqual(width, 0, ch)
                            self.assertTrue(x or y, ch)

    def test_attached_hooks_and_stacked_marks(self):
        def overlap(a, b):
            return pathops.op(a, b, pathops.PathOp.INTERSECTION).area

        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            font = open_font(path)
            for w, d, g, o in (
                (400, 100, 0, 14),
                (100, 62.5, 150, 72),
                (900, 62.5, 150, 6),
                (550, 75, -50, 22),
            ):
                font.set_variations(dict(wght=w, wdth=d, GRAD=g, opsz=o))
                for level in range(3):
                    for style, _, _ in sets(level):
                        with self.subTest(font=path.name, weight=w, settings=style):
                            for c in 'ĄąĘęĮįǪǫŲųÇçŞşŢţƠơƯư':
                                body, hook = outlines(font, c, style)
                                self.assertGreater(overlap(body, hook), 0.1, c)
                                self.assertLess(overlap(body, hook), hook.area * 0.4, c)
                            for c in 'ḯḮǗǘǛǜấẫắẵ':
                                _, dots, tone = outlines(font, c, style)
                                self.assertGreater(tone.bounds[1] - dots.bounds[3], 10, c)
                            for text in ('ỡ', 'ữ', 'ơn', 'ưi'):
                                _, horn, other = outlines(font, text, style)
                                self.assertLess(overlap(horn, other), 0.1, text)

    def test_feature_names_and_coverage(self):
        for path in sorted((FONTS / 'variable').glob('*.ttf')):
            with TTFont(path, lazy=True) as font:
                tags = {f'ss{n:02d}' for n in range(8, 15)}
                table = font['GSUB'].table
                records = table.FeatureList.FeatureRecord
                for record in records:
                    if record.FeatureTag in tags:
                        label = font['name'].getDebugName(record.Feature.FeatureParams.UINameID)
                        self.assertIn('Latin and Greek', label)
                scripts = {r.ScriptTag: r.Script for r in table.ScriptList.ScriptRecord}
                for script in ('DFLT', 'latn', 'grek', 'math'):
                    default = scripts[script].DefaultLangSys
                    self.assertTrue(tags <= {records[i].FeatureTag for i in default.FeatureIndex})


if __name__ == '__main__':
    unittest.main()
