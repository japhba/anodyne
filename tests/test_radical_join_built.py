"""Check the rule join and the straight seams in extensible square roots."""

import json
import os
from pathlib import Path
import sys
import unittest

from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from check import harfbuzz_font, shape
from review import AXES, SAMPLES


def outline(font, glyph):
    pen = RecordingPen()
    font.draw_glyph_with_pen(glyph, pen)
    return [point for _, points in pen.value for point in points]


class RadicalJoinTests(unittest.TestCase):
    def check_degree(self, font, glyph, rtl):
        # The degree ends at -RadicalKernAfterDegree, measured from the
        # origin of the sign. Intersect the actual diagonal at its baseline.
        width = font.get_glyph_h_advance(glyph)
        points = [(width - x if rtl else x, y) for x, y in outline(font, glyph)]
        low, high = min(y for x, y in points), max(y for x, y in points)
        percent = font.get_math_constant(hb.OTMathConstant.RADICAL_DEGREE_BOTTOM_RAISE_PERCENT)
        line = low + (high - low) * percent / 100
        xs = [x + (u - x) * (line - a) / (b - a)
              for (x, a), (u, b) in zip(points, points[1:] + points[:1])
              if min(a, b) <= line < max(a, b)]
        kern = font.get_math_constant(hb.OTMathConstant.RADICAL_KERN_AFTER_DEGREE)
        self.assertLess(kern, 0)
        # Leave .030 em at the masters, allowing two units for interpolation
        # and integer rounding of both the MATH value and the outline.
        self.assertGreaterEqual(min(xs) + kern, 28, (glyph, kern))

    def check_cap(self, font, glyph, rtl, height):
        width = font.get_glyph_h_advance(glyph)
        rule = font.get_math_constant(hb.OTMathConstant.RADICAL_RULE_THICKNESS)
        # Measure outwards from the point where the renderer starts its rule.
        points = [(-x if rtl else x - width, y) for x, y in outline(font, glyph)]
        top = max(y for x, y in points)
        self.assertAlmostEqual(top - min(y for x, y in points), height, delta=1)
        edge = max(x for x, y in points)
        self.assertGreater(edge, 0)
        for level in (top, top - rule):
            xs = [x for x, y in points if abs(y - level) <= 1]
            self.assertTrue(xs, (glyph, level))
            self.assertLess(min(xs), 0)
            self.assertAlmostEqual(max(xs), edge, delta=1)

    def check_assembly(self, font, parts):
        bottom, extender, cap = parts
        self.assertTrue(extender.flags & hb.OTMathGlyphPartFlags.EXTENDER)
        self.assertEqual(len({font.get_glyph_h_advance(p.glyph) for p in parts}), 1)
        minimum = font.get_math_min_connector_overlap('ttb')
        self.assertGreater(minimum, 0)
        # Both ends of the extender must also join another copy of itself.
        stem = None
        for part in (bottom, extender, cap):
            points = outline(font, part.glyph)
            self.assertEqual(min(y for x, y in points), 0)
            self.assertEqual(max(y for x, y in points), part.full_advance)
            for y, length in ((0, part.start_connector_length),
                              (part.full_advance, part.end_connector_length)):
                if (part == bottom and y == 0) or (part == cap and y > 0):
                    continue
                self.assertGreaterEqual(length, minimum)
                edges = sorted(x for (x, a), (u, b) in zip(points, points[1:])
                               if y in (a, b) and abs(x - u) < 0.01 and abs(a - b) >= length)
                self.assertEqual(len(edges), 2)
                if stem is None:
                    stem = edges
                for x, expected in zip(edges, stem):
                    self.assertAlmostEqual(x, expected, delta=0.01)

    def check_demo_rules(self, font):
        # CSS cannot read a variable MATH constant. Keep the demo's copy
        # of the three grade rows tied to the actual compiled rule.
        rules = json.loads((ROOT / 'assets/radical-rules.json').read_text())
        self.assertEqual(set(rules), {'-100', '0', '150'})
        self.assertEqual(font.face.upem, 1000)
        # Native MathML uses the default gaps and extra ascender to lay
        # out the sign, including when it draws the bar in Regular.
        default = font.get_math_constant
        self.assertEqual(default(hb.OTMathConstant.RADICAL_VERTICAL_GAP), 89)
        self.assertEqual(default(hb.OTMathConstant.RADICAL_DISPLAY_STYLE_VERTICAL_GAP), 190)
        self.assertEqual(default(hb.OTMathConstant.RADICAL_EXTRA_ASCENDER), rules['0'][3])
        for grade, row in rules.items():
            values = []
            for weight in range(100, 901, 100):
                font.set_variations({'wght': weight, 'GRAD': int(grade)})
                values.append(font.get_math_constant(hb.OTMathConstant.RADICAL_RULE_THICKNESS))
            self.assertEqual(values, row, grade)
        font.set_variations({})

    def test_radical_joins(self):
        files = sorted(FONTS.glob('*/*.ttf'))
        self.assertTrue(files)
        files += [FONTS / 'mathwebfonts' / name
                  for name in ('anodyne-math.woff2', 'anodyne-math-italic.woff2')]
        for path in files:
            font = harfbuzz_font(path)
            if font.face.axis_infos:
                self.check_demo_rules(font)
            roots = {shape(font, '√', features)[0][0]: 'rtlm' in features
                     for features in ({}, {'ssty': 1}, {'ssty': 2}, {'rtlm': 1})}
            self.assertEqual(len(roots), 4, path.name)
            for point in SAMPLES if font.face.axis_infos else [()]:
                font.set_variations(dict(zip(AXES, point)))
                for root, rtl in roots.items():
                    with self.subTest(font=path.name, location=point, root=root):
                        variants = font.get_math_glyph_variants(root, 'ttb')
                        self.assertTrue(variants)
                        self.assertEqual(variants[0].glyph, root)
                        for variant in variants:
                            self.check_cap(font, variant.glyph, rtl, variant.advance)
                            self.check_degree(font, variant.glyph, rtl)
                        parts, _ = font.get_math_glyph_assembly(root, 'ttb')
                        self.check_assembly(font, parts)
                        self.check_cap(font, parts[-1].glyph, rtl, parts[-1].full_advance)


if __name__ == '__main__':
    unittest.main()
