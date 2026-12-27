"""Spacing, feature and contour checks for the upright mathematical signs."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

SOURCES = Path(__file__).resolve().parents[1] / 'sources'
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / 'heros'))
from condense import MATH_SIGNS
from relations import ALTERNATES, CHARS, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
DRAWINGS = tuple(CHARS) + tuple(ALTERNATES.values())


def visible(glyph):
    path = pathops.Path()
    for c in glyph.contours:
        path.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                path.lineTo(*c.pts[seg[1]])
            else:
                path.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        path.close()
    if not path.clockwise:
        raise AssertionError(f'Wrong winding for {glyph.name}')
    path.simplify(clockwise=True)
    islands = [s.area for s in path.contours if s.clockwise]
    eyes = [s.area for s in path.contours if not s.clockwise]
    return (len(islands), len(eyes)), min(islands + eyes)


class RelationsTests(unittest.TestCase):
    def test_cells_and_compound_widths(self):
        for weight, optical, level in product((100, 400, 550, 700, 900),
                                               (6, 14, 72), (0, 1, 2)):
            normal = (weight, 100, 0, optical)
            unit = draw('+', normal, level).width
            ratios = {c: draw(c, normal, level).width / unit for c in '≔≕⩴'}
            for wdth, grade in product((62.5, 75, 87.5, 100), (-100, 0, 150)):
                master = (weight, wdth, grade, optical)
                cell = draw('+', master, level).width
                for c in MATH_SIGNS:
                    self.assertEqual(draw(c, master, level).width, cell, (c, master, level))
                for c, ratio in ratios.items():
                    self.assertAlmostEqual(draw(c, master, level).width / cell, ratio,
                                           delta=.006, msg=(c, master, level))

    def test_compatible_contours_and_surviving_details(self):
        self.assertEqual(len(set(CHARS)), 843)
        self.assertEqual(len(set(DRAWINGS)), 889)
        for key in DRAWINGS:
            base = draw(key, TEXT)
            structure = [c.on for c in base.contours]
            expected, _ = visible(base)
            for grade in (-100, 150):
                self.assertEqual(draw(key, (400, 100, grade, 14)).width, base.width, key)
            for master, level in ((THIN, 0), ((705, 100, -100, 14), 1), (BLACK, 2)):
                case = (key, master, level)
                g = draw(key, master, level)
                self.assertEqual([c.on for c in g.contours], structure, case)
                counts, smallest = visible(g)
                self.assertEqual(counts, expected, case)
                self.assertGreater(smallest, 100, case)

    def test_rows_crossings_and_counters(self):
        counts = {
            '≤': (2, 0), '≦': (3, 0), '∓': (2, 0), '⩴': (6, 0), '≔': (4, 0),
            '∝': (1, 1), '∞': (1, 2), '⇠': (4, 0), '⇮': (1, 2),
            '⤧': (1, 0), '⤭': (3, 0),
        }
        for char, expected in counts.items():
            self.assertEqual(visible(draw(char, TEXT))[0], expected, char)

    def test_distinct_feature_drawings(self):
        for key in ALTERNATES.values():
            base = draw(key[0], TEXT)
            alt = draw(key, TEXT)
            self.assertNotEqual([c.pts for c in alt.contours], [c.pts for c in base.contours], key)
