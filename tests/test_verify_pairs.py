"""Broad-phase outline tests must preserve every real intersection."""

from pathlib import Path
import sys
import unittest

import numpy as np
import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
from verify_pairs import Alphabet, collision_areas, repeated_outlines, spans


def beam(x, slope):
    p = pathops.Path()
    p.moveTo(x, -200)
    p.lineTo(x + slope, 700)
    p.lineTo(x + slope + 60, 700)
    p.lineTo(x + 60, -200)
    p.close()
    return p


def eye():
    p = pathops.Path()
    p.moveTo(20, 0)
    p.quadTo(450, 160, 20, 450)
    p.quadTo(-110, 340, 20, 0)
    p.close()
    return p


class PairChecks(unittest.TestCase):
    def test_rectangular_pair_order_and_unmeasured_cells(self):
        forms = tuple('ABxyz')
        table = Alphabet('script', 0, forms, '', {}, list(range(5)), 2)
        self.assertEqual(table.comparisons, 12)
        matrix = table.advance_matrix(np.arange(12))
        self.assertTrue(np.all(np.isinf(matrix[:2, :2])))
        self.assertTrue(np.all(np.isinf(matrix[2:, 2:])))
        np.testing.assert_array_equal(matrix[:2, 2:], [[0, 1, 2], [3, 4, 5]])
        np.testing.assert_array_equal(matrix[2:, :2], [[6, 7], [8, 9], [10, 11]])
        # Only the measured A → x and A → y pairs are close enough to meet.
        paths = [beam(0, 0) for _ in forms]
        hits = {(i, j) for i, j, _ in collision_areas(paths, matrix + 58)}
        self.assertEqual(hits, {(0, 2), (0, 3)})

    def test_only_matched_spaces_accept_blank_indices(self):
        class Blanks:
            widths = [278, 312, 336]
            ink = False

            def get_glyph_h_advance(self, gid):
                return self.widths[gid]

            def draw_glyph_with_pen(self, gid, pen):
                if self.ink and gid == 1:
                    pen.moveTo((0, 0))

        font = Blanks()
        cells = {key: (0, 1, 2) for key in ('uni2007', 'uni2007.tosf', 'uni2008')}
        self.assertEqual(list(repeated_outlines(font, cells)), [])
        self.assertEqual(list(repeated_outlines(font, {'period': (0, 1, 2)})), ['period'])
        font.ink = True
        self.assertEqual(list(repeated_outlines(font, cells)), list(cells))
        font.ink = False
        for widths in ([0, 312, 336], [278, 278, 336], [278, 336, 312]):
            font.widths = widths
            self.assertEqual(list(repeated_outlines(font, cells)), list(cells))

    def test_slanted_bearings_and_touching_edges(self):
        shape = beam(12, 424)
        for advance in (424, 80, 60):
            self.assertEqual(list(collision_areas([shape], np.array([[advance]]))), [])
        (failure,) = collision_areas([shape], np.array([[57]]))
        self.assertAlmostEqual(failure[2], 2700, delta=0.1)

    def test_hull_includes_extremum(self):
        lo, hi = spans([eye()])
        self.assertLessEqual(lo.min(), -45)
        self.assertGreaterEqual(hi.max(), 235)
        self.assertLess(hi.max(), 236)

    def test_curves_against_unfiltered_intersections(self):
        paths = [eye(), beam(-105, -275), beam(5, 328), beam(32, 0)]
        a = np.arange(16).reshape((4, 4))
        for pos in range(-40, 710, 31):
            advances = (pos + 2 * a).astype(int)
            expected = {}
            for i, first in enumerate(paths):
                for j, second in enumerate(paths):
                    moved = second.transform(1, 0, 0, 1, int(advances[i, j]), 0)
                    area = pathops.op(first, moved, pathops.PathOp.INTERSECTION).area
                    if area > 0.025:
                        expected[i, j] = area
            actual = {(i, j): area for i, j, area in collision_areas(paths, advances)}
            self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
