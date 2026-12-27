"""Cyrillic combining letters, abbreviation marks and numeral enclosures."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
import alphabet
import slavonic
from titlo import ABOVE, CHARS, ENCLOSING, LETTERS, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
PROOFS = [(THIN, 0), (TEXT, 0), ((705, 62.5, 150, 72), 1),
          (BLACK, 0), (BLACK, 2), ((900, 100, 150, 6), 2)]


def silhouette(glyph):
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
    return path


def centered(glyph):
    x, y, r, t = glyph.bounds()
    return silhouette(glyph).transform(1, 0, 0, 1, -.5*(x+r), -.5*(y+t))


class TitloTest(unittest.TestCase):
    def test_inventory(self):
        ranges = [(0x483, 0x489), (0x2DE0, 0x2DFF), (0xA66F, 0xA672),
                  (0xA674, 0xA67D), (0xA69E, 0xA69F)]
        self.assertEqual(CHARS, ''.join(chr(n) for a, b in ranges for n in range(a, b+1)))
        self.assertEqual(ENCLOSING, "҈҉꙰꙱꙲")
        self.assertEqual(set(CHARS)-set(ENCLOSING), set(ABOVE))
        self.assertEqual(len(LETTERS), 42)

    def test_attachment_and_compatibility(self):
        for char, italic in product(CHARS, (False, True)):
            expected = [c.on for c in draw(char, TEXT, 0, italic).contours]
            for w, width, grade, size in product((100, 400, 705, 900), (62.5, 100),
                                                 (-100, 0, 150), (6, 14, 72)):
                master = w, width, grade, size
                g = draw(char, master, 0, italic)
                self.assertEqual(g.width, 0)
                self.assertEqual([c.on for c in g.contours], expected, (char, master, italic))
                x, y, r, t = g.bounds()
                self.assertAlmostEqual(x, -r)
                if char in ABOVE:
                    self.assertGreater(y, 550)
                    self.assertLess(t, 1060)
                else:
                    self.assertLess(y, 0)
                    self.assertGreater(t, 760)

    def test_counters_and_separate_strokes(self):
        strokes = dict(zip("҈҉꙰꙱꙲ꙶꙹ", (8, 8, 8, 2, 10, 3, 2), strict=True))
        eyes = "ⷠⷡⷣⷪⷬⷴⷶⷷⷹⷺⷻⷼⷽⷾⷿꙸꙹꙺꚞ"
        for c, italic in product(CHARS, (False, True)):
            expected = [q.on for q in draw(c, TEXT, 0, italic).contours]
            for master, level in PROOFS:
                g = draw(c, master, level, italic)
                self.assertEqual([q.on for q in g.contours], expected)
                directions = [q.clockwise for q in silhouette(g).contours]
                self.assertEqual(directions.count(True), strokes.get(c, 1), (c, master))
                self.assertEqual(directions.count(False), int(c in eyes)+int(c in "ⷡⷴꚞ"),
                                 (c, master, italic, level))

    def test_sides_and_headroom(self):
        # Tall ksi and ef, wide omega and the projecting feet of de and tse.
        for (m, level), italic in product(PROOFS, (False, True)):
            for char in "ѯѮфФѱѰѡѠДЦМѴ":
                if char in slavonic.CHARS:
                    base = slavonic.draw(char, m, level, italic)
                else:
                    spec = alphabet.Recipe(char, "text", level=level)
                    base = alphabet.letter(spec, m, italic)
                letter = centered(base)
                for c in ENCLOSING:
                    sign = centered(draw(c, m, level, italic))
                    ink = pathops.op(letter, sign, pathops.PathOp.INTERSECTION)
                    self.assertEqual(ink.area, 0, (char, c, m, italic))


if __name__ == "__main__":
    unittest.main()
