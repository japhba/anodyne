"""Shape and master invariants of the six mathematical Arabic alphabets."""
import itertools
from pathlib import Path
import sys
import unicodedata
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
from matharabic import CHARS, draw


TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
DOTS = {
    1: 1, 2: 1, 6: 1, 9: 2, 13: 1, 16: 1, 18: 2, 20: 3, 21: 2, 22: 3,
    23: 1, 24: 1, 25: 1, 26: 1, 27: 1,
}


def expected_shape(char):
    row, base = divmod(ord(char)-0x1EE00, 32)
    islands = 1 + DOTS.get(base, 0) + (row == 0 and base == 10)
    counters = 2 if base == 4 else int(base in (5, 8, 16, 17, 18, 25, 26, 30, 31))
    counters += base == 12 and row in (1, 3)
    counters += row in (4, 5)
    return islands, counters


def outline(glyph):
    path = pathops.Path()
    for c in glyph.contours:
        path.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                path.lineTo(*c.pts[seg[1]])
            else:
                path.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        path.close()
    return path


class ArabicMathTest(unittest.TestCase):
    def test_inventory(self):
        assigned = "".join(chr(cp) for cp in range(0x1EE00, 0x1EEC0)
                           if unicodedata.name(chr(cp), "").startswith("ARABIC MATHEMATICAL "))
        self.assertEqual(len(CHARS), 141)
        self.assertEqual(CHARS, assigned)
        for cp in (0x1EEF0, 0x1EEF1):
            self.assertNotIn(chr(cp), CHARS)

    def test_compatible_masters_and_fixed_grade_spacing(self):
        for char in CHARS:
            signature = [c.on for c in draw(char, TEXT).contours]
            for w, width, size in itertools.product((100, 400, 705, 900), (62.5, 100), (6, 14, 72)):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(char, master)
                    self.assertEqual([c.on for c in glyph.contours], signature, (char, master))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (char, w, width, size))
                self.assertGreater(advances.pop(), 0)

    def test_distinct_dots_loops_and_double_strokes(self):
        for char in CHARS:
            signature = [c.on for c in draw(char, TEXT).contours]
            for master, level in ((TEXT, 0), (THIN, 0), (TEXT, 1), (BLACK, 2)):
                with self.subTest(cp=f"U+{ord(char):X}", master=master, level=level):
                    glyph = draw(char, master, level)
                    self.assertEqual([c.on for c in glyph.contours], signature)
                    path = outline(glyph)
                    before = sorted((c.clockwise, c.area) for c in path.contours)
                    path.simplify(clockwise=True)
                    after = sorted((c.clockwise, c.area) for c in path.contours)
                    ink = sum(cw for cw, area in after)
                    self.assertEqual((ink, len(after) - ink), expected_shape(char))
                    self.assertEqual(len(before), len(after))
                    for (cw, area), (new_cw, new_area) in zip(before, after):
                        self.assertEqual(cw, new_cw)
                        self.assertGreater(area, 25)
                        self.assertAlmostEqual(area, new_area, delta=3)

    def test_related_forms_share_a_body(self):
        for row in (0, 32, 64, 96, 128, 160):
            for family in ((1, 21, 22, 28), (2, 7, 23), (6, 19), (8, 26), (13, 29),
                           (14, 20), (15, 27), (16, 30), (17, 25), (18, 31)):
                cs = [chr(0x1EE00 + row + cell) for cell in family]
                bodies = []
                for c in cs:
                    if c in CHARS:
                        glyph = draw(c, TEXT)
                        body = []
                        for i, contour in enumerate(glyph.contours):
                            l, b, r, t = glyph.bounds([i])
                            if contour.signed_area() >= 0 or r - l > 120 or t - b > 120:
                                body.append(contour.pts)
                        bodies.append((glyph.width, body))
                if bodies:
                    self.assertTrue(all(b == bodies[0] for b in bodies), cs)


if __name__ == "__main__":
    unittest.main()
