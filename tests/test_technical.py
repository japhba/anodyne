"""Regression proofs for APL, engineering and standalone technical pieces."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
from technical import CHARS, draw


REGULAR = (400, 100, 0, 14)
PROOFS = (
    ((100, 62.5, -100, 72), 0),
    (REGULAR, 0),
    ((705, 62.5, 0, 14), 1),
    ((900, 100, 150, 6), 2),
    ((900, 62.5, 150, 6), 2),
)
QUADS = "⎕⌸⌹⌺⌻⌼⍁⍂⍃⍄⍇⍈⍌⍍⍐⍓⍔⍗⍞⍠⍯⍰"
RESERVED = "⌈⌉⌊⌋⌠⌡⎛⎜⎝⎞⎟⎠⎡⎢⎣⎤⎥⎦⎧⎨⎩⎪⎫⎬⎭⎮⎰⎱⎴⎵⎷⏜⏝⏞⏟⏠⏡"
PARTS = {
    (1, 1): "⎕⌷⍱⍲⍧⍴⍺⌂⌑⌓⌗⎔⏢⏥⏎",
    (1, 2): "⍁⍂⍇⍈⍌⍐⍓⍗⍎⍕⍫⍬⌽⍉⍋⍒⌀⌲⏦⍼",
    (1, 3): "⌼⍃⍄⍍⍔",
    (1, 5): "⌘",
    (2, 0): "⍊⍑⍘⍪⍸⍹⍷⌅⎶⏧",
    (2, 1): "⍞⍯⍜⍟⍙⍛⍚⍝⍶",
    (2, 2): "⌺⌻⌾⏣",
    (3, 0): "⍡⍨⍮⍣⍩⌆",
    (3, 1): "⌸⍠⍰⍥⍢⍤",
    (4, 1): "⌹⌬",
}


def printed(glyph):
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


class TechnicalTests(unittest.TestCase):
    def test_inventory_and_compatible_masters(self):
        self.assertEqual(len(set(CHARS)), 106)
        self.assertEqual(len(CHARS), len(set(CHARS)))
        self.assertFalse(set(CHARS).intersection(RESERVED))
        self.assertTrue(all(chr(u) in CHARS for u in range(0x2336, 0x237B)))
        for ch in CHARS:
            flags = [c.on for c in draw(ch, REGULAR).contours]
            for w, width, size, level in product(
                (100, 400, 705, 900), (62.5, 100), (6, 14, 72), range(3)
            ):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(ch, master, level)
                    self.assertEqual(flags, [c.on for c in glyph.contours], (ch, master, level))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (ch, w, width, size, level))

    def test_printed_components(self):
        counts = {c: pair for pair, chars in PARTS.items() for c in chars}
        for c, (master, level) in product(CHARS, PROOFS):
            with self.subTest(c=c, master=master, level=level):
                glyph = draw(c, master, level)
                self.assertLess(glyph.contours[0].signed_area(), 0)
                path = printed(glyph)
                contours = list(path.contours)
                parts = (sum(x.clockwise for x in contours),
                         sum(not x.clockwise for x in contours))
                self.assertEqual(parts, counts.get(c, (1, 0)))
                self.assertGreater(min(x.area for x in contours), 500)
                if c != "⎯":
                    self.assertGreater(path.bounds[0], 10)
                    self.assertLess(path.bounds[2], glyph.width-10)

    def test_quad_alignment_and_apl_underbars(self):
        self.assertEqual(draw("⎕", REGULAR).width, 728)
        for master, level in PROOFS:
            base = draw("⎕", master, level)
            self.assertLess(draw("⌷", master, level).width, base.width)
            for c in QUADS:
                glyph = draw(c, master, level)
                self.assertEqual(glyph.width, base.width)
                self.assertEqual(glyph.bounds(), base.bounds())
                l, b, r, t = glyph.bounds()
                self.assertAlmostEqual((l+r)/2, glyph.width/2)
                self.assertAlmostEqual((b+t)/2, 278)
            for pair in ("⍳⍸", "⍵⍹", "⍺⍶"):
                plain, marked = [draw(c, master, level) for c in pair]
                self.assertEqual(plain.width, marked.width)
                self.assertEqual([c.pts for c in plain.contours],
                                 [c.pts for c in marked.contours[:-1]])
                self.assertLess(marked.bounds([len(marked.contours)-1])[3], plain.bounds()[1])

    def test_standalone_joins(self):
        for master, level in PROOFS:
            a = draw("⎯", master, level)
            self.assertEqual(a.width, 1000)
            self.assertLess(a.bounds()[0], 0)
            self.assertGreater(a.bounds()[2], a.width)
            self.assertEqual(a.bounds()[1] + a.bounds()[3], 556)
            for c, x in (("⎸", 205), ("⎹", 661), ("⏐", 250)):
                l, b, r, t = draw(c, master, level).bounds()
                self.assertAlmostEqual((l+r)/2, x)
                self.assertGreater(t-b, 1362)
            cap, foot = [draw(c, master, level) for c in "⎲⎳"]
            self.assertEqual(cap.width, foot.width)
            low = cap.bounds()[1]
            high = foot.bounds()[3]
            self.assertGreater(high, low+1492)
            self.assertEqual(sorted(x for x, y in cap.contours[0].pts if y == low),
                             sorted(x for x, y in foot.contours[0].pts if y == high))

    def test_ink_order_across_grade(self):
        for ch, weight in product(CHARS, (100, 900)):
            areas = [printed(draw(ch, (weight, 62.5, g, 14))).area for g in (-100, 0, 150)]
            self.assertLess(areas[0], areas[1], (ch, weight))
            self.assertLess(areas[1], areas[2], (ch, weight))


if __name__ == "__main__":
    unittest.main()
