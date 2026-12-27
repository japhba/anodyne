"""Regression proofs for supplemental punctuation and letterlike symbols."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
from supplements import CHARS, draw


REGULAR = (400, 100, 0, 14)
PROOFS = (
    ((100, 62.5, -100, 72), 0),
    (REGULAR, 0),
    ((705, 62.5, 0, 14), 1),
    ((900, 100, 150, 6), 2),
    ((900, 62.5, 150, 6), 2),
)
PARTS = {
    (1, 1): "℺℔℄℞℮⁌⁍⸋⸰⸹⹍␢",
    (1, 2): "⅋⅊℟円�",
    (1, 3): "⅏⸿",
    (1, 5): "⅌",
    (2, 0): "℠⁚⁑″‶‗⁐⁏⸁⸄⸅⸇⸈⸗⸞⸟⸨⸩⸵⹀⹂⹄⹆⹈⹉⹌⹎⹔〒",
    (2, 1): "℃℉‽⸘⸛",
    (2, 2): "℗",
    (3, 0): "℆℡⁖⸪⸫⁝⁂⁒‴‷⸓⸖⸚⹓⑴⑵",
    (3, 1): "℀℁℅⅍℻",
    (3, 5): "圓",
    (4, 0): "⁘⸬⁛⁞⁗‼⁇⁈⁉⹏",
    (5, 0): "※⁙⸭⁜",
    (6, 0): "⸽",
    (9, 2): "⸎",
    (19, 3): "￼",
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


class SupplementsTests(unittest.TestCase):
    def test_inventory_and_compatible_masters(self):
        self.assertEqual(len(set(CHARS)), 178)
        self.assertEqual(len(CHARS), len(set(CHARS)))
        self.assertTrue(all(c in CHARS for c in "ℵℶℷℸ℅℟⅌⅏⸼⸚"))
        for ch, italic in product([*CHARS, "‼.sc"], (False, True)):
            flags = [c.on for c in draw(ch, REGULAR, italic=italic).contours]
            for w, width, size, level in product(
                (100, 400, 705, 900), (62.5, 100), (6, 14, 72), range(3)
            ):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(ch, master, level, italic)
                    self.assertEqual(flags, [c.on for c in glyph.contours], (ch, master, level))
                    self.assertEqual(glyph.width > 0, ch != "ꣿ", (ch, master, italic))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (ch, w, width, size, level))

    def test_printed_components(self):
        counts = {c: pair for pair, chars in PARTS.items() for c in chars}
        for c, (master, level), italic in product(CHARS, PROOFS, (False, True)):
            with self.subTest(c=c, master=master, level=level, italic=italic):
                glyph = draw(c, master, level, italic)
                self.assertLess(glyph.contours[0].signed_area(), 0)
                path = printed(glyph)
                contours = list(path.contours)
                parts = (sum(x.clockwise for x in contours),
                         sum(not x.clockwise for x in contours))
                self.assertEqual(parts, counts.get(c, (1, 0)))
                self.assertGreater(min(x.area for x in contours), 300)

    def test_upright_math_and_meter(self):
        for c, (master, level) in product("ℵℶℷℸ℗℮⅌⅏圓円", PROOFS):
            a = draw(c, master, level)
            b = draw(c, master, level, italic=True)
            self.assertEqual(a.width, b.width)
            self.assertEqual([x.pts for x in a.contours], [x.pts for x in b.contours])
        for master, level in PROOFS:
            self.assertLess(draw("ꣿ", master, level).bounds()[2], 0)
            for c in "‗‾⸺⸻⸏⸐⸑":
                glyph = draw(c, master, level)
                l, _, r, _ = glyph.bounds()
                self.assertLessEqual(l, 0)
                self.assertGreaterEqual(r, glyph.width)

    def test_script_forms_and_small_caps(self):
        for italic in (False, True):
            for level, target in enumerate(((456, 714), (262, 692), (-18, 498))):
                for series in ("′″‴⁗", "‵‶‷"):
                    for i, c in enumerate(series, 1):
                        glyph = draw(c, REGULAR, level, italic)
                        self.assertEqual(len(glyph.contours), i)
                        self.assertEqual(glyph.bounds()[1::2], target)
            small = draw("‼.sc", REGULAR, italic=italic)
            full = draw("‼", REGULAR, italic=italic)
            self.assertLess(small.width, full.width)
            self.assertEqual(len(small.contours), 4)
            self.assertEqual(small.bounds()[3], 525)

    def test_ink_order_across_grade(self):
        for ch, weight in product(CHARS, (100, 900)):
            areas = [printed(draw(ch, (weight, 62.5, g, 14))).area for g in (-100, 0, 150)]
            self.assertLess(areas[0], areas[1], (ch, weight))
            self.assertLess(areas[1], areas[2], (ch, weight))


if __name__ == "__main__":
    unittest.main()
