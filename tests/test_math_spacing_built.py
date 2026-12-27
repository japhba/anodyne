"""Check mathematical plaintext without a layout engine's italic correction."""

import os
import sys
import unittest
from functools import lru_cache, partial
from pathlib import Path

import pathops
import uharfbuzz as hb
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from review import AXES, SAMPLES

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
PAIRS = (
    '𝒵∥',
    '∥𝒴',
    '𝒵∣',
    '𝒵‖',
    '𝒱∖',
    'ℋ⊢',
    '𝒵∎',
    '𝒱⟫',
    '𝒱½',
    '𝒱¼',
    '𝒱²',
    '𝒱*',
    '𝓘∥',
    '𝓨½',
    '𝓗⊤',
    '𝒱′',
    'ℐ]',
    'ℱ)',
    '𝒱⟩',
    '𝒥}',
    '𝒱´',
    '𝒵∄',
    '𝒱⇑',
)


def shape(h, text, features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(h, buf, features)
    x = 0
    run = []
    for info, p in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
        run.append((info.cluster, info.codepoint, x + p.x_offset, p.y_offset))
        x += p.x_advance
    return run, x


def ink(h, glyph, x, y):
    p = pathops.Path()
    h.draw_glyph_with_pen(glyph, TransformPen(p.getPen(), (1, 0, 0, 1, x, y)))
    return p


class PlaintextTests(unittest.TestCase):
    def assert_separation(self, samples, locations=SAMPLES):
        fonts = list((FONTS / 'variable').glob('*.ttf'))
        self.assertTrue(fonts)
        for file in fonts:
            h = hb.Font(hb.Face(hb.Blob.from_file_path(str(file))))
            advances = {}
            for location in locations:
                h.set_variations(dict(zip(AXES, location)))
                draw = lru_cache(maxsize=600)(partial(ink, h))
                for text, options in samples:
                    for level in range(3):
                        features = dict(options, ssty=level)
                        run, width = shape(h, text, features)
                        key = (text, level, tuple(options.items()), *location[:2], location[-1])
                        self.assertEqual(advances.setdefault(key, width), width, key)
                        self.assertTrue(all(g for _, g, x, y in run), (file.name, text))
                        groups = [
                            [draw(g, x, y) for i, g, x, y in run if i == which]
                            for which in sorted({i for i, *_ in run})
                        ]
                        self.assertEqual(len(groups), 2, (text, run))
                        for left in groups[0]:
                            for right in groups[1]:
                                if left.bounds[2] <= right.bounds[0]:
                                    continue
                                overlap = pathops.op(left, right, pathops.PathOp.INTERSECTION)
                                self.assertLess(
                                    overlap.area, 0.025, (file.name, location, text, features, run)
                                )

    def test_projecting_capitals_and_mathematical_signs(self):
        cases = [(t, {}) for t in PAIRS]
        for tag in ('ss08', 'ss09', 'ss14'):
            cases.extend((t, {tag: 1}) for t in ('Ζ∥', 'Η⊢', 'Ι]', 'Τ῞', 'Ι∣'))
        cases.extend((t, {'ss01': 1}) for t in ('ℱ∥', 'ℐ⟫', '𝒱¼'))
        self.assert_separation(cases)

    def test_sloping_signs_and_spacing_accents(self):
        symbols = (
            '”\\',
            '!\\',
            '\\„',
            '\\.',
            '∖,',
            '∥„',
            '’∥',
            '“′',
            '“‵',
            '⁈\\',
            '′\\',
            '–{',
            '—∥',
            '–⁗',
            '—=',
            '´]',
            '˝⟧',
            '¨˝',
            '˝ˇ',
            'ˈ∖',
            '[ˌ',
            '⁈∖',
            '⁈}',
            '*∓',
            '∓˝',
            '⟨‚',
            '∖„',
        )
        self.assert_separation([(pair, {}) for pair in symbols])

    def test_brackets_by_sloped_letters_quotes_and_currencies(self):
        # The inside edge of a bracket can cross the cap line or the
        # bottom of a low quote between Thin and Regular.
        pairs = [c + fence for c in '¥₣₸₹' for fence in ']⌉}⟧']
        pairs.extend(('⟦‚', '⟦„', '“⟧', '”⟧', '7⟧', 'X]', 'j]', 'j⌉', '𝑓⌉', '𝒇⌉', '𝜻]', 'Ŋ⌉', 'ᾚ⌉'))
        pairs.extend(fence + c for fence in ']⌉⌋⟧(⟨∣∥' for c in '𝑗𝚥')
        positions = [
            (weight, width, grade, size)
            for weight, width, size in (
                (100, 100, 10),
                (205, 87.5, 72),
                (205, 100, 72),
                (220, 100, 72),
                (250, 100, 14),
                (260, 100, 6),
                (265, 62.5, 14),
                (300, 62.5, 6),
                (300, 75, 14),
                (300, 87.5, 72),
                (320, 75, 72),
                (555, 62.5, 6),
                (630, 100, 33),
            )
            for grade in (-100, 0, 150)
        ]
        self.assert_separation([(pair, {}) for pair in pairs], [*SAMPLES, *positions])

    def test_literal_radicals_clear_brackets(self):
        cases = [(root + fence, {}) for root in '√∛∜' for fence in '()[]{}⟦⟧⌈⌉⌊⌋']
        self.assert_separation(cases)

    def test_consecutive_dashes_still_form_rules(self):
        for file in (FONTS / 'variable').glob('*.ttf'):
            h = hb.Font(hb.Face(hb.Blob.from_file_path(str(file))))
            for point in SAMPLES:
                h.set_variations(dict(zip(AXES, point)))
                for pair in ('––', '–—', '—–', '——'):
                    run, width = shape(h, pair, {})
                    self.assertEqual(width, shape(h, pair, {'kern': 0})[1])
                    before, after = [ink(h, g, x, y).bounds for _, g, x, y in run]
                    self.assertGreaterEqual(before[2], after[0], (file.name, pair, point))

    def test_adjacent_hats_on_narrow_stems(self):
        cases = [((c + mark) * 2, {}) for c in '𝔦𝔧𝖎𝖏𝕚𝕛' for mark in '\u0302\u0303\u0304\u0308']
        cases.extend((('𝒾' + mark) * 2, {'ss01': 1}) for mark in '\u0302\u0303\u0304\u0308')
        cases.extend(('ι̂ι̂', {tag: 1}) for tag in ('ss08', 'ss10', 'ss14'))
        self.assert_separation(cases)


if __name__ == '__main__':
    unittest.main()
