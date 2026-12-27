"""Proof checks for the text punctuation and currency drawings."""
from itertools import product
from pathlib import Path
from string import punctuation as ascii_punctuation
import sys
import unittest

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
import pathops

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
from proportions import box
from punctuation import CHARS, draw


REGULAR = (400, 100, 0, 14)
PROOFS = (
    ((100, 62.5, -100, 72), 0),
    (REGULAR, 0),
    ((705, 62.5, 0, 14), 1),
    ((900, 100, 150, 6), 2),
    ((900, 62.5, 150, 6), 2),
)
# Counts refer to actual islands of ink and counterspaces after overlaps
# have been resolved. For instance the peso has one bowl and three windows.
PARTS = {
    (1, 1): "#§@¢¤₽₵₰",
    (1, 2): "&$₿₡₲₳₻",
    (1, 3): "₩₱₷",
    (1, 4): "฿₦",
    (2, 0): ':;!¡?¿⸮‥"“”„‟«»™₸₪⃀',
    (2, 1): "©₫₧₨",
    (2, 2): "®₯",
    (3, 0): "…",
    (3, 1): "№",
    (3, 2): "%",
    (4, 3): "‰",
    (5, 4): "‱",
}


def filled(glyph):
    path = pathops.Path()
    pen = path.getPen()
    for c in glyph.contours:
        pen.moveTo(c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                pen.lineTo(c.pts[seg[1]])
            else:
                pen.curveTo(*(c.pts[i] for i in seg[1:]))
        pen.closePath()
    path.simplify(clockwise=True)
    return path


class PunctuationTests(unittest.TestCase):
    def test_text_and_currency_coverage(self):
        reserved = set("()[]{}|/\\+<=>^~")
        self.assertEqual(len(CHARS), len(set(CHARS)))
        self.assertFalse(reserved.intersection(CHARS))
        self.assertLessEqual(set(ascii_punctuation) - reserved, set(CHARS))
        signs = "$¢£¤¥৳฿₠₡₢₣₤₥₦₧₨₩₪₫€₭₮₯₰₱₲₳₴₵₶₷₸₹₺₻₼₽₾₿⃀"
        self.assertLessEqual(set(signs), set(CHARS))

    def test_compatible_masters_and_fixed_grade_advances(self):
        for char in CHARS:
            flags = [c.on for c in draw(char, REGULAR).contours]
            for wght, wdth, opsz, level in product(
                (100, 400, 705, 900), (62.5, 100), (6, 14, 72), range(3)
            ):
                advances = set()
                for grade, italic in product((-100, 0, 150), (False, True)):
                    master = wght, wdth, grade, opsz
                    glyph = draw(char, master, level, italic)
                    self.assertEqual(flags, [c.on for c in glyph.contours],
                                     (char, master, level, italic))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (char, wght, wdth, opsz, level))
                if char in "#‒$¢£¤¥₣₤₸₺₽₹€":
                    self.assertEqual(advances, {box("0", "text", master, level).w})

    def test_ink_and_white_at_extremes(self):
        counts = {c: pair for pair, chars in PARTS.items() for c in chars}
        for c, (master, level), italic in product(CHARS, PROOFS, (False, True)):
            with self.subTest(c=c, master=master, level=level, italic=italic):
                glyph = draw(c, master, level, italic)
                self.assertLess(glyph.contours[0].signed_area(), 0)
                path = filled(glyph)
                contours = list(path.contours)
                parts = (sum(x.clockwise for x in contours),
                         sum(not x.clockwise for x in contours))
                self.assertEqual(parts, counts.get(c, (1, 0)))
                self.assertGreater(min(x.area for x in contours), 500)

    def test_grade_changes_ink_at_black(self):
        for c, width in product(CHARS, (62.5, 100)):
            with self.subTest(c=c, width=width):
                areas = [filled(draw(c, (900, width, g, 14))).area for g in (-100, 0, 150)]
                self.assertLess(areas[0], areas[1])
                self.assertLess(areas[1], areas[2])

    def test_ampersand_reference_fit(self):
        for italic, style in ((False, "regular"), (True, "italic")):
            with TTFont(HEROS / "texgyreheros" / f"texgyreheros-{style}.otf") as font:
                glyphs = font.getGlyphSet()
                ampersand = glyphs[font.getBestCmap()[ord("&")]]
                pen = BoundsPen(glyphs)
                ampersand.draw(pen)
                new = draw("&", REGULAR, italic=italic)
                self.assertEqual(new.width, ampersand.width)
                for x, y in zip(new.bounds(), pen.bounds):
                    self.assertAlmostEqual(x, y, delta=1)


if __name__ == "__main__":
    unittest.main()
