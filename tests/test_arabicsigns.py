"""Arabic tabularity, punctuation and MATH constructions."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
from arabicsigns import CHARS, INDIC, PERSIAN, SIZES, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
CASES = [(char, size) for char in CHARS for size in range(SIZES.get(char, 0)+1)]
MASTERS = list(product((100, 400, 705, 900), (62.5, 100), (-100, 0, 150), (6, 14, 72)))


def structure(glyph):
    return [contour.on for contour in glyph.contours]


def geometry(glyph):
    return [contour.pts for contour in glyph.contours]


def filled(glyph):
    path = pathops.Path()
    for c in glyph.contours:
        path.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                path.lineTo(*c.pts[seg[1]])
            else:
                path.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        path.close()
    path.simplify(clockwise=True)
    directions = [c.clockwise for c in path.contours]
    return directions.count(True), directions.count(False)


class ArabicSignsTest(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(CHARS), set("؆؇؈؉؊،٠١٢٣٤٥٦٧٨٩٪٫٬۰۱۲۳۴۵۶۷۸۹𞻰𞻱"))
        self.assertEqual(SIZES, {"؆": 4, "؇": 4, "𞻰": 1, "𞻱": 5})
        self.assertEqual(len(CASES), 45)
        for char in CHARS:
            with self.assertRaises(ValueError):
                draw(char, TEXT, size=SIZES.get(char, 0)+1)

    def test_tabular_group_and_form_identity(self):
        for master, level in product(MASTERS, range(3)):
            forms = [draw(c, master, level) for c in INDIC+PERSIAN]
            self.assertEqual(len({g.width for g in forms}), 1, (master, level))
            if master == TEXT and level == 0:
                self.assertEqual(forms[0].width, 572)
            for i, (indic, persian) in enumerate(zip(forms, forms[10:])):
                self.assertEqual(geometry(indic) == geometry(persian),
                                 i in (1, 2, 3, 7, 8, 9), (master, level, i))

    def test_grade_and_point_sequences(self):
        for char, size in CASES:
            expected = structure(draw(char, TEXT, size=size))
            advances = {}
            for master in MASTERS:
                w, wd, _, op = master
                glyph = draw(char, master, size=size)
                self.assertEqual(structure(glyph), expected, (char, master, size))
                width = advances.setdefault((w, wd, op), glyph.width)
                self.assertEqual(glyph.width, width, (char, master, size))
                self.assertGreater(width, 0)

    def test_counters_and_separate_diamonds(self):
        extra = {"؆": 1, "؇": 1, "٪": 2, "؉": 3, "؊": 4}
        for char, size in CASES:
            expected = structure(draw(char, TEXT, size=size))
            for master, level in ((THIN, 0), (TEXT, 1), (BLACK, 0), (BLACK, 2),
                                  ((900, 100, 150, 6), 2), ((705, 62.5, 150, 72), 0)):
                glyph = draw(char, master, level, size)
                self.assertEqual(structure(glyph), expected)
                topology = (1 + extra.get(char, 0), int(char in "؈٥٩۰۵۹"))
                self.assertEqual(filled(glyph), topology, (char, master, level, size))
                left, _, right, _ = glyph.bounds()
                self.assertGreaterEqual(left, -121 if char in "؆؇" else 0)
                self.assertLessEqual(right, glyph.width)

    def test_rounded_grade_at_heavy_limit(self):
        # The integer outlines of a small index can lose more ink than
        # the long diagonals gain when both strokes have reached a cap.
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
        from lattice import GRID, Masters

        for char, size in (("؆", 0), ("؆", 4), ("؇", 0), ("؇", 4), ("۵", 0)):
            grid = Masters.from_cubics([draw(char, m, size=size) for m in GRID])
            glyph = grid.simple()
            areas = {}
            for m, coords in zip(GRID, grid.coords):
                if m[0] != 900:
                    continue
                glyph.coordinates = GlyphCoordinates(coords.tolist())
                outline = pathops.Path()
                glyph.draw(outline.getPen(), None)
                outline.simplify(clockwise=True)
                areas[m] = outline.area
            for width, opsz in product((62.5, 100), (6, 14, 72)):
                light, normal, dark = [areas[900, width, g, opsz] for g in (-100, 0, 150)]
                self.assertTrue(light < normal < dark, (char, size, width, opsz))

    def test_math_measurements(self):
        roots = (1080, 1419, 1781, 2143, 2505)
        for master in MASTERS:
            for char, measurements in (("؆", roots), ("؇", roots), ("𞻰", (644, 901)),
                                       ("𞻱", (1375, 1880, 2384, 2889, 3393, 3898))):
                for size, desired in enumerate(measurements):
                    glyph = draw(char, master, size=size)
                    left, low, right, high = glyph.bounds()
                    value = right-left if char == "𞻱" else high-low
                    self.assertAlmostEqual(value, desired, msg=(char, master, size))
                    if char in "؆؇":
                        self.assertEqual((left, low), (-121, -218))


if __name__ == "__main__":
    unittest.main()
