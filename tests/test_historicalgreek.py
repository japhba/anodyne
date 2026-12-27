"""Case, placement and form identities of historical Greek glyphs."""
from itertools import product
from math import radians, tan
from pathlib import Path
import sys
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
import alphabet
import punctuation
from historicalgreek import CHARS, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
CASES = [(char, italic, small)
         for char in CHARS for italic in (True, False) for small in (True, False)
         if char.isupper() or not small]


def structure(glyph):
    return [contour.on for contour in glyph.contours]


def geometry(glyph):
    return glyph.width, [(c.on, c.pts) for c in glyph.contours]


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


class HistoricalGreekTest(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(CHARS), 34)
        self.assertEqual(set(CHARS), set("ʹͰͱͲͳʹ͵Ͷͷͻͼͽ;Ϳ·ϏϗϘϙϚϛϞϟϠϡϷϸϺϻϼϽϾϿꭥ"))

    def test_grade_and_point_sequences(self):
        for char, italic, small in CASES:
            expected = structure(draw(char, TEXT, 0, italic, small))
            for w, width, size in product((100, 400, 705, 900), (62.5, 100), (6, 14, 72)):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(char, master, 0, italic, small)
                    self.assertEqual(structure(glyph), expected, (char, master, italic, small))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (char, italic, small, w, width, size))
                self.assertGreater(advances.pop(), 0)

    def test_apertures_and_counters(self):
        for char, italic, small in CASES:
            expected = structure(draw(char, TEXT, 0, italic, small))
            topology = (1+int(char in "ͼͽϾϿ;"), int(char in "ϘϙϷϸϼ"))
            for master, level in ((THIN, 0), (TEXT, 1), (BLACK, 0), (BLACK, 2),
                                  ((900, 100, 150, 6), 2), ((705, 62.5, 150, 72), 0)):
                glyph = draw(char, master, level, italic, small)
                self.assertEqual(structure(glyph), expected)
                self.assertEqual(filled(glyph), topology, (char, master, level, italic, small))
                if not italic:
                    left, _, right, _ = glyph.bounds()
                    self.assertGreaterEqual(left, 0)
                    self.assertLessEqual(right, glyph.width)

    def test_canonical_equivalents_and_shared_outlines(self):
        for m, level, italic in product((THIN, TEXT, BLACK), range(3), (False, True)):
            def actual(c):
                return geometry(draw(c, m, level, italic))

            self.assertEqual(actual("ʹ"), actual("ʹ"))
            for c, base in ((";", ";"), ("·", "·")):
                self.assertEqual(actual(c), geometry(punctuation.draw(base, m, level, italic)))
            for c, base in (("Ϳ", "J"), ("Ϸ", "Þ"), ("ϸ", "þ"), ("ꭥ", "Ω")):
                style = "smallcaps" if c == "ꭥ" else "text"
                recipe = alphabet.Recipe(base, style, level=level)
                self.assertEqual(actual(c), geometry(alphabet.letter(recipe, m, italic)))

    def test_cases_and_shear(self):
        for cap in (c for c in CHARS if c.isupper()):
            small = draw(cap, TEXT, smallcaps=True)
            self.assertGreater(draw(cap, TEXT).width, small.width, cap)
            if cap.lower() in CHARS:
                self.assertEqual(geometry(small),
                                 geometry(draw(cap.lower(), TEXT, smallcaps=True)), cap)
        for c in "ͰͳͷͻϏϙϛϟϠϡϺϻϼϿ":
            roman, italic = draw(c, TEXT), draw(c, TEXT, italic=True)
            self.assertEqual(structure(roman), structure(italic))
            for a, b in zip(roman.contours, italic.contours):
                for (x, y), (i, j) in zip(a.pts, b.pts):
                    self.assertAlmostEqual(i, x+(y-236)*tan(radians(12)))
                    self.assertEqual(y, j)
        for c in "Ϗϗϙϛϟϡϻϼ":
            self.assertLess(draw(c, TEXT).bounds()[1], -150, c)


if __name__ == "__main__":
    unittest.main()
