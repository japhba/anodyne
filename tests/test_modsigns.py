"""Spacing phonetic marks and five-level contour tone letters."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
import alphabet
import historicalgreek
import modsigns as ms
import punctuation

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
PROOFS = [TEXT, THIN, BLACK, (400, 62.5, 150, 72), (705, 62.5, 150, 72),
          (900, 100, 150, 6)]
NAMES = {c: n for n, (c, _) in ms.ENCODED.items()}


def fill(g):
    path = pathops.Path()
    for c in g.contours:
        path.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                path.lineTo(*c.pts[seg[1]])
            else:
                path.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        path.close()
    path.simplify(clockwise=True)
    return path


def geometry(g):
    return g.width, [(c.on, c.pts) for c in g.contours]


class ModifierTest(unittest.TestCase):
    def test_inventory(self):
        ranges = [(0x2BA, 0x2BD), (0x2C0, 0x2C1), (0x2C8, 0x2C8), (0x2CC, 0x2D7),
                  (0x2DF, 0x2DF), (0x2E5, 0x2EE), (0x2F3, 0x2FE),
                  (0xA700, 0xA71A), (0xA71D, 0xA721), (0xAB5B, 0xAB5B), (0xAB6A, 0xAB6B)]
        expected = ''.join(chr(i) for l, r in ranges for i in range(l, r+1))
        self.assertEqual(ms.CHARS, expected)
        self.assertEqual(NAMES["꭪"], "lefttackmod")
        self.assertEqual(NAMES["꭫"], "righttackmod")
        for size in (2, 3):
            for levels in product(range(5), repeat=size):
                name = "uni"+''.join(f"02E{9-k}" for k in levels)
                if len(set(levels)) == 1:
                    self.assertNotIn(name, ms.LIGATURES)
                else:
                    self.assertEqual(ms.LIGATURES[name], levels)
        self.assertEqual(len(ms.LIGATURES), 140)
        self.assertEqual(len(set(ms.NAMES)), 221)

    def test_all_masters(self):
        for name, italic in product(ms.NAMES, (False, True)):
            expected = [c.on for c in ms.draw(name, TEXT, italic).contours]
            for w, width, size in product((100, 400, 705, 900), (62.5, 100), (6, 14, 72)):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    g = ms.draw(name, master, italic)
                    self.assertEqual([c.on for c in g.contours], expected, (name, master))
                    advances.add(g.width)
                self.assertEqual(len(advances), 1)
                self.assertGreater(advances.pop(), 0)

    def test_extrema_of_contour_tones(self):
        for m, italic in product(PROOFS, (False, True)):
            # Recover the heights from the five horizontal bars themselves.
            limits = []
            for c in "˩˨˧˦˥":
                g = ms.draw(NAMES[c], m, italic)
                (x, y), (a, t) = g.contours[0].pts[:2]
                self.assertAlmostEqual(x, a)
                limits.append((y, t))
            widths = {2: set(), 3: set()}
            for name, levels in ms.LIGATURES.items():
                g = ms.draw(name, m, italic)
                widths[len(levels)].add(g.width)
                ink = fill(g)
                self.assertEqual(len(list(ink.contours)), 1, (name, m))
                points = g.contours[0].pts
                # Trace from the foot of the staff to the initial cut
                # along the lower edge, then back on the upper edge.
                first, last = levels[0], levels[-1]
                bent = len(levels) == 3 and 2*levels[1] != first+last
                j = 2+int(last != 0)+int(bent)
                start_edge = int(first > levels[1])
                self.assertAlmostEqual(points[j+start_edge][1], limits[first][start_edge])
                lower = points[1 if last == 0 else 2][1]
                upper = points[-2 if last == 4 else -3][1]
                if levels[-2] <= last:
                    self.assertAlmostEqual(upper, limits[last][1])
                if levels[-2] >= last:
                    self.assertAlmostEqual(lower, limits[last][0])
                if bent and levels[1] < min(first, last):
                    self.assertAlmostEqual(points[j-1][1], limits[levels[1]][0])
                if bent and levels[1] > max(first, last):
                    self.assertAlmostEqual(points[j+2][1], limits[levels[1]][1])
            self.assertEqual([len(s) for s in widths.values()], [1, 1])
            self.assertLess(widths[2].pop(), widths[3].pop())

    def test_shared_marks_and_cuts(self):
        for m, italic in product(PROOFS, (False, True)):
            for c, base in zip("ʻʼʽˮ", "‘’‛”", strict=True):
                master = punctuation.draw(base, m, 0, italic)
                self.assertEqual(geometry(ms.draw(NAMES[c], m, italic)), geometry(master))
            prime = historicalgreek.draw("ʹ", m, 0, italic)
            two = ms.draw("uni02BA", m, italic)
            self.assertEqual(len(list(fill(two).contours)), 2)
            for c in two.contours:
                self.assertEqual(c.on, prime.contours[0].on)
                points = zip(c.pts, prime.contours[0].pts, strict=True)
                dx = c.pts[0][0]-prime.contours[0].pts[0][0]
                for (x, y), (a, b) in points:
                    self.assertAlmostEqual(x-a, dx)
                    self.assertEqual(y, b)
            full = ms.draw("uni02D0", m, italic)
            half = ms.draw("uni02D1", m, italic)
            self.assertEqual(full.width, half.width)
            self.assertEqual(full.contours[0].pts, half.contours[0].pts)
            for i in ("4", "5"):
                base = "uni02D"+i
                sizes = [ms.draw(base+suffix, m, italic)
                         for suffix in ("", ".ssty1", ".ssty2")]
                self.assertLess(sizes[0].width, sizes[1].width)
                self.assertLess(sizes[1].width, sizes[2].width)
                for g in sizes:
                    _, bottom, _, top = g.bounds()
                    self.assertEqual((bottom, top), (232, 392))

    def test_italic_neighbors(self):
        for m in PROOFS:
            for c, neighbors, after in (("T", "ꜗꜘꜙꜚ꜠꜄ˀ˹˭˥", True),
                                        ("ʃ", "꜅ˀˁʺ˥", True),
                                        ("j", "꜁꜇ˌˍˎ˳˽˾", False)):
                g = alphabet.letter(alphabet.Recipe(c), m, True)
                for n in neighbors:
                    sign = ms.draw(NAMES[n], m, True)
                    a, b = (g, sign) if after else (sign, g)
                    right = fill(b).transform(1, 0, 0, 1, a.width-9, 0)
                    q = pathops.op(fill(a), right, pathops.PathOp.INTERSECTION)
                    self.assertEqual(q.area, 0, (m, c, n))


if __name__ == "__main__":
    unittest.main()
