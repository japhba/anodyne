"""One-em box drawings after the production quadratic conversion."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
import boxrules
from lattice import GRID, Masters
import pictorial


def edge(pts, axis, coordinate):
    return sorted(p[1-axis] for p in pts if p[axis] == coordinate)


class BoxTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = {c: Masters.from_cubics([boxrules.draw(c, m) for m in GRID])
                     for c in boxrules.CHARS}

    def test_inventory_and_pitch(self):
        self.assertEqual(boxrules.CHARS, "─│┆┌┐└┘├┤┬┴┼═╭╮╯╰╱╲╳╴╵╶╷")
        self.assertFalse(set(self.cells) & set(pictorial.CHARS))
        for master in GRID:
            block = pictorial.draw("█", master)
            self.assertEqual(block.width, 1000)
            self.assertEqual(block.bounds(), (0, 0, 1000, 1000))
        for char, tile in self.cells.items():
            self.assertEqual(set(tile.width), {1000}, char)
            self.assertGreaterEqual(tile.coords.min(), 0, char)
            self.assertLessEqual(tile.coords.max(), 1000, char)
            for w, g, o in product((100, 400, 705, 900), (-100, 0, 150), (6, 14, 72)):
                u, v = (GRID.index((w, d, g, o)) for d in (100, 62.5))
                self.assertEqual(tile.coords[u].tolist(), tile.coords[v].tolist(), char)

    def test_all_horizontal_and_vertical_joins(self):
        sides = {(0, 1000): "─┌└├┬┴┼╭╰╶", (0, 0): "─┐┘┤┬┴┼╮╯╴",
                 (1, 1000): "│└┘├┤┴┼╯╰╵", (1, 0): "│┌┐├┤┬┼╭╮╷"}
        for i, master in enumerate(GRID):
            seam = edge(self.cells["─"].coords[i], 0, 0)
            self.assertEqual(len(seam), 2)
            self.assertEqual(sum(seam), 1000)
            self.assertGreater(seam[1], seam[0])
            for char, tile in self.cells.items():
                if char in "╱╲╳═":
                    continue
                pts = tile.coords[i]
                for (axis, coordinate), joined in sides.items():
                    self.assertEqual(edge(pts, axis, coordinate),
                                     seam if char in joined else [], (char, master))
            double = self.cells["═"].coords[i]
            low, a, b, high = edge(double, 0, 0)
            self.assertEqual(edge(double, 0, 1000), [low, a, b, high])
            self.assertEqual(low+high, 1000)
            self.assertEqual(a-low, seam[1]-seam[0])
            self.assertEqual(a-low, high-b)
            self.assertGreater(b-a, 0)
            steps = sorted(set(self.cells["┆"].coords[i, :, 1]))
            gaps = [steps[2]-steps[1], steps[4]-steps[3], 1000+steps[0]-steps[5]]
            self.assertEqual(gaps, [100]*3)

    def test_diagonal_repeats_and_center_join(self):
        for i, master in enumerate(GRID):
            rising, falling, cross = (self.cells[c].coords[i] for c in "╱╲╳")
            for axis, pos in product((0, 1), (0, 1000)):
                a = edge(rising, axis, pos)
                b = edge(falling, axis, pos)
                self.assertEqual(len(a), 2)
                self.assertEqual(a, edge(falling, axis, 1000-pos), master)
                self.assertEqual(sorted(a+b), edge(cross, axis, pos), master)
            d = max(edge(rising, 0, 0))
            center = {(x, y) for x, y in cross if 0 < x < 1000 and 0 < y < 1000}
            expected = {(500-d, 500), (500+d, 500), (500, 500-d), (500, 500+d)}
            self.assertEqual(center, expected, master)

    def test_pen_response(self):
        def thickness(m):
            lo, hi = edge(self.cells["─"].coords[GRID.index(m)], 0, 0)
            return hi-lo
        for axis, stops in ((0, (100, 400, 705, 900)), (2, (-100, 0, 150)), (3, (72, 14, 6))):
            for m in GRID:
                if m[axis] == stops[0]:
                    pens = [thickness(m[:axis]+(v,)+m[axis+1:]) for v in stops]
                    self.assertEqual(sorted(set(pens)), pens, m)


if __name__ == "__main__":
    unittest.main()
