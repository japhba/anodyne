"""Printed shapes, cell edges and stroke order in the pictorial masters."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
from pictorial import CHARS, draw


REGULAR = (400, 100, 0, 14)
PROOFS = (
    ((100, 62.5, -100, 72), 0),
    (REGULAR, 0),
    ((705, 62.5, 0, 14), 1),
    ((900, 100, 150, 6), 2),
    ((900, 62.5, 150, 6), 2),
)
TILES = "▀▄█▌▐░▒▓"
# Islands of ink and counterspaces after overlaps are united. All other
# signs have one connected component and no counter.
PARTS = {
    (1, 1): "♡♢♤♧⚈♬♭♮♯♀♂⚥⚦⚧⚨⚩⚲☐□▫◻◽⬜⬞🞎🞏🞐🞑🞒🞓▢▭▯▱◧◨◩◪⬒⬓⬔⬕"
            "△▷▽◁▵▹▿◃◸◹◿◺◇⬦◊⬨⬫◭◮⬖⬗⬘⬙▻◅⬠⬡⭔◦○◯⚪⚬🞅🞆🞇🞈🞉◐◑◒◓◔◕◘⬭⬯☆⭐⭒✪",
    (1, 2): "♛♟⚉⚯◫◰◱◲◳◴◵◶◷",
    (1, 3): "♖♗♙♚♜♝⚢⚣⚤⚭☻🟃",
    (1, 4): "♔♞▤▥◍🟇🟈",
    (1, 6): "▧▨🟍",
    (1, 8): "♕🟑",
    (1, 9): "☸",
    (1, 12): "🟔",
    (1, 16): "▦",
    (1, 24): "▩",
    (1, 36): "▓",
    (2, 0): "♿◚◛",
    (2, 1): "⚀⚆☉☑☒▣🞔🞕◈◬🞚🞛🞠◉◙🞊🟖🟘",
    (2, 2): "🞜◎🟕🟗",
    (2, 3): "♾",
    (3, 1): "⚁⚇",
    (3, 2): "⚮🞖🞋",
    (4, 1): "⚂",
    (4, 2): "♘",
    (5, 1): "⚃",
    (6, 1): "⚄",
    (7, 1): "⚅",
    (9, 1): "☼",
    (16, 0): "⬚◌",
    (36, 0): "░▒",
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


class PictorialTests(unittest.TestCase):
    def test_inventory_and_compatible_masters(self):
        self.assertEqual(len(set(CHARS)), 307)
        self.assertEqual(len(CHARS), len(set(CHARS)))
        self.assertFalse(any(0x2500 <= ord(ch) < 0x2580 for ch in CHARS))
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
                contours = list(printed(glyph).contours)
                parts = (sum(x.clockwise for x in contours),
                         sum(not x.clockwise for x in contours))
                self.assertEqual(parts, counts.get(c, (1, 0)))
                self.assertGreater(min(x.area for x in contours), 500)

    def test_tiles_and_chess_cells(self):
        for master, level in PROOFS:
            for ch, bounds in zip(TILES, (
                (0, 500, 1000, 1000), (0, 0, 1000, 500), (0, 0, 1000, 1000),
                (0, 0, 500, 1000), (500, 0, 1000, 1000)
            )):
                glyph = draw(ch, master, level)
                self.assertEqual(glyph.width, 1000)
                self.assertEqual(glyph.bounds(), bounds)
            for i, ch in enumerate("░▒▓", 1):
                glyph = draw(ch, master, level)
                self.assertEqual(glyph.width, 1000)
                self.assertAlmostEqual(printed(glyph).area/1e6, i/4, delta=.002)
            for group in ("♔♕♖♗♘♙♚♛♜♝♞♟", "⚀⚁⚂⚃⚄⚅"):
                self.assertEqual(len({draw(ch, master, level).width for ch in group}), 1)

    def test_halves_and_quadrants_face_the_right_way(self):
        # Probe each interior along the four compass points, starting at east.
        for ch, expected in {
            "◩": "0110", "◪": "1001", "⬔": "1100", "⬕": "0011",
            "◰": "0110", "◱": "0011", "◲": "1001", "◳": "1100",
            "◴": "0110", "◵": "0011", "◶": "1001", "◷": "1100",
        }.items():
            glyph = draw(ch, REGULAR)
            path = printed(glyph)
            probes = [(160, 0), (0, 160), (-160, 0), (0, -160)]
            seen = [path.contains((glyph.width/2+u, 357+v)) for u, v in probes]
            self.assertEqual(seen, [c=="1" for c in expected], ch)
        # Diagonal probes distinguish the four possible half fills.
        probes = [(-81, 81), (-81, -81), (81, -81), (81, 81)]
        for group in ("◧⬓◨⬒", "◐◒◑◓", "⬖⬙⬗⬘"):
            for i, ch in enumerate(group):
                glyph = draw(ch, REGULAR)
                path = printed(glyph)
                seen = [path.contains((glyph.width/2+u, 357+v)) for u, v in probes]
                self.assertEqual(seen, [j in (i, (i+1)%4) for j in range(4)], ch)
        for ch, expected in (("◔", [False,False,False,True]), ("◕", [False,True,True,True])):
            glyph = draw(ch, REGULAR)
            path = printed(glyph)
            seen = [path.contains((glyph.width/2+u, 357+v)) for u, v in probes]
            self.assertEqual(seen, expected, ch)

    def test_grade_changes_ink_except_for_tiles(self):
        for ch, weight in product(CHARS, (100, 900)):
            areas = [printed(draw(ch, (weight, 62.5, g, 14))).area for g in (-100, 0, 150)]
            if ch in TILES:
                self.assertEqual(len(set(areas)), 1, (ch, weight))
            else:
                self.assertLess(areas[0], areas[1], (ch, weight))
                self.assertLess(areas[1], areas[2], (ch, weight))

    def test_size_and_weight_order(self):
        sequences = (
            "🞌⬝▪🞍◾◼■⬛", "🞗🞘⬩🞙⬥◆", "🞝🞞⬪🞟⬧", "🞄⚫●⬤",
            "🞔▣🞕", "🞚◈🞛", "○🞅🞆🞇🞈🞉", "🞎🞏🞐🞑🞒🞓",
            "🞡🞢🞣🞤🞥🞦🞧", "🞨🞩🞪🞫🞬🞭🞮", "🞯🞰🞱🞲🞳🞴",
            "🞵🞶🞷🞸🞹🞺", "🞻🞼🞽🞾🞿", "🟀🟁🟂", "🟄🟅🟆", "✶🟋🟌", "🟎🟏🟐", "🟒✹🟓",
        )
        for (master, level), group in product(PROOFS, sequences):
            areas = [printed(draw(ch, master, level)).area for ch in group]
            self.assertEqual(areas, sorted(set(areas)), (group, master, level))
        for (master, level), ch in product(PROOFS, "○◉◌◎⚫■□◧⬛⬜▩◆◈◇"):
            l, b, r, t = draw(ch, master, level).bounds()
            self.assertAlmostEqual(r-l, t-b, msg=(ch, master, level))


if __name__ == "__main__":
    unittest.main()
