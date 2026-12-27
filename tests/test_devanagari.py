"""Regression proofs for the native Devanagari adaptation."""
from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

HEROS = Path(__file__).resolve().parents[1] / "sources" / "heros"
sys.path.insert(0, str(HEROS))
import devanagari
from devanagari_gpos import anchors, slots
from heros_anodyne import tt_glyph
from lattice import GRID, NORMAL, Masters


def expanded(plans):
    """Expand component placements, keeping every grid sample in register."""
    result = {}

    def visit(name):
        if name in result:
            return result[name]
        m, children = plans[name]
        result[name] = m
        if children:
            flags = b""
            pts = []
            ends = []
            for j, child in enumerate(children):
                part = visit(child)
                pts.append(part.coords + m.coords[:, j:j+1, :])
                ends.extend(i+len(flags) for i in part.ends)
                flags += part.flags
            result[name] = Masters(np.concatenate(pts, axis=1), m.width, tuple(ends), flags)
        return result[name]

    for name in plans:
        visit(name)
    return result


def filled(m, index):
    start = 0
    contours = []
    for end in m.ends:
        contours.append((m.coords[index, start:end+1].tolist(), m.flags[start:end+1]))
        start = end+1
    path = pathops.Path()
    tt_glyph(contours).draw(path.getPen(), None)
    path.simplify(clockwise=True)
    return path


def printed(m, index):
    path = filled(m, index)
    visible = [c.clockwise for c in path.contours if c.area > 25]
    return (visible.count(True), visible.count(False)), path.area


@unittest.skipUnless(devanagari.SOURCE.exists(), "run make fetch to supply the pinned Noto outlines")
class DevanagariTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with TTFont(devanagari.SOURCE, lazy=True) as f:
            cls.plans = {n: (m, cc) for n, m, cc in devanagari.drawings(f)}
            cls.cmap = f.getBestCmap()
        cls.proofs = expanded(cls.plans)

    def test_inventory_and_advances(self):
        self.assertEqual(len(self.plans), 630)
        self.assertEqual(sum(bool(c) for m, c in self.plans.values()), 226)
        self.assertNotIn("uni09F3", self.plans)
        self.assertIn(self.cmap[0xA8FF], self.plans)
        for cp in range(0x900, 0x980):
            self.assertIn(self.cmap[cp], self.plans)
        for n, m in self.proofs.items():
            self.assertEqual(m.coords.shape, (72, len(m.flags), 2), n)
            self.assertEqual(m.ends[-1]+1, len(m.flags), n)
            self.assertTrue(np.all(m.width == m.width[NORMAL]), n)
            if not m.width[0]:
                self.assertFalse(m.width.any(), n)

    def test_headline_joins(self):
        reference = self.proofs["uni093E"].coords
        starts, ends = 0, 0
        for n, m in self.proofs.items():
            if not m.width[0] or n == "uni093D":
                continue
            start = 0
            for end in m.ends:
                for i in range(start, end+1):
                    j = i+1 if i < end else start
                    x, y = m.coords[0, i]
                    u, v = m.coords[0, j]
                    if {y, v} != {551, 622} or abs(x-u) > 1:
                        continue
                    for k in (i, j):
                        expected = reference[:, 4 if m.coords[0, k, 1] == 551 else 5, 1]
                        self.assertTrue(np.array_equal(m.coords[:, k, 1], expected), n)
                    if x <= 2:
                        starts += 1
                        self.assertLessEqual(m.coords[:, i, 0].max(), 0, n)
                    if x >= m.width[0]:
                        ends += 1
                        self.assertGreaterEqual((m.coords[:, i, 0]-m.width).min(), 6, n)
                start = end+1
        self.assertEqual((starts, ends), (437, 480))

    def test_counter_and_dot_survival(self):
        cases = [(400, 100, 0, 14), (100, 62.5, -100, 72),
                 (705, 62.5, 150, 6), (900, 100, 150, 6), (900, 62.5, 150, 6)]
        counts = Counter()
        for n, m in self.proofs.items():
            shape, regular = printed(m, 0)
            _, condensed = printed(m, GRID.index((400, 62.5, 0, 14)))
            counts[shape] += 1
            for master in cases[1:]:
                found, ink = printed(m, GRID.index(master))
                self.assertEqual(found, shape, (n, master))
                area = regular if master[1] == 100 else condensed
                if master[0] == 100:
                    self.assertLess(ink, area, n)
                else:
                    self.assertGreater(ink, area, n)
        self.assertEqual(counts, {
            (1, 0): 230, (2, 0): 169, (3, 0): 91, (4, 0): 10, (5, 0): 1, (6, 0): 1,
            (1, 1): 69, (2, 1): 30, (3, 1): 6, (1, 2): 14, (2, 2): 4, (3, 2): 2,
            (1, 3): 2, (1, 4): 1,
        })

    def test_dense_stacks_and_grade(self):
        names = ("uni091B", "uni0926", "uni097E", "uni0955", "uni091A094D091B",
                 "uni0938094D094D0930", "uni0933094D094D0930093C", "uni094D09300963",
                 "uni093C094D09300962", "rakar_llVocalicMatra_UIdeva", "h_ra_uuMatra_UIdeva")
        for name in names:
            m = self.proofs[name]
            shapes, inks = zip(*(printed(m, j) for j in range(len(GRID))))
            self.assertEqual(len(set(shapes)), 1, name)
            for w, width, grade, size in GRID:
                if grade:
                    continue
                a, b, c = [inks[GRID.index((w, width, g, size))] for g in (-100, 0, 150)]
                self.assertLess(a, b, name)
                self.assertLess(b, c, name)

    def join_examples(self):
        names = {
            "uni092A", "uni096E.NEP", "uni092C094D0927", "uni092A094D0928",
            "uni0926094D0927094D092F", "uni0926094D0927", "uni091A094D091B",
            "uni0937094D0920094D092F", "bb_radeva", "y_ra_heavydeva",
            "uni0915094D0930", "uni0915094D094D0930", "uni0918094D0930",
            "uni091A094D0930", "uni0925094D0930", "uni0927094D0930",
            "uni092A094D0930", "uni092B094D0930", "uni092C094D0930",
            "uni092F094D0930", "uni0932094D0930.MAR", "uni0935094D0930",
            "uni0937094D0930", "uni092B094D094D0930", "uni0919094D0915",
            "uni091F094D0920", "uni0920094D0920", "uni0939094D092E",
        }
        dotted = {n for n, (_, cc) in self.plans.items() if names.intersection(cc)}
        return sorted(names | dotted)

    def test_join_fragments(self):
        # A tiny loop can fall below the normal counter threshold.
        for name in self.join_examples():
            for i, point in enumerate(GRID):
                path = filled(self.proofs[name], i)
                self.assertGreater(min(c.area for c in path.contours), 25, (name, point))

    def test_joins_between_masters(self):
        # Keep fractional coordinates. Rounding them first can hide a
        # triangular opening between the bowl and the rakar. Check each
        # edge of the lattice, then intermediate locations inside cells.
        # Weights here are in design coordinates (Bold is at 705).
        axes = [sorted(set(values)) for values in zip(*GRID)]
        probes = []
        for i, source in enumerate(GRID):
            for axis, knots in enumerate(axes):
                k = knots.index(source[axis])
                if k + 1 == len(knots):
                    continue
                target = list(source)
                target[axis] = knots[k+1]
                j = GRID.index(tuple(target))
                for t in (0.25, 0.5, 0.75):
                    probes.append(((1-t)*np.array(source) + t*np.array(target), [i, j], [1-t, t]))
        for point in [
            (325, 100, 37.5, 28.5), (100, 62.5, -25, 8),
            (802.5, 90.625, -100, 72), (552.5, 100, 0, 10),
            (628.75, 100, -75, 14), (552.5, 62.5, 37.5, 72),
            (476.25, 62.5, 112.5, 12), (552.5, 62.5, -50, 8),
            (900, 73.75, 150, 72),
        ]:
            weights = np.ones(len(GRID))
            for axis, (knots, value) in enumerate(zip(axes, point)):
                at_knot = dict(zip(knots, (np.interp(value, knots, row) for row in np.eye(len(knots)))))
                weights *= [at_knot[k[axis]] for k in GRID]
            ids = np.flatnonzero(weights)
            probes.append((point, ids, weights[ids]))
        for name in self.join_examples():
            m = self.proofs[name]
            glyph = m.simple()
            expected = sorted(c.clockwise for c in filled(m, 0).contours)
            for point, ids, weights in probes:
                coords = np.einsum("i,ijk->jk", weights, m.coords[ids])
                glyph.coordinates = GlyphCoordinates(coords.tolist())
                path = pathops.Path()
                glyph.draw(path.getPen(), None)
                path.simplify(clockwise=True)
                self.assertGreater(min(c.area for c in path.contours), 25, (name, point))
                self.assertEqual(sorted(c.clockwise for c in path.contours), expected, (name, point))

    def test_above_and_below_anchors(self):
        class Capture:
            @staticmethod
            def anchor(x, y):
                return np.rint(x), np.rint(y)

        with TTFont(devanagari.SOURCE, lazy=True) as source, TTFont(devanagari.SOURCE) as target:
            anchors(source, target, Capture())
            seen = set()
            for key, records, index in slots(target):
                n, field, group = key
                a = getattr(records[index], field)
                if field != "MarkAnchor":
                    a, = a
                if a is None:
                    continue
                seen.add(key)
                x, y = a
                self.assertEqual((x.shape, y.shape), ((72,), (72,)), key)
                if n == "uni0915" and "uni0948" in group:
                    self.assertTrue(np.array_equal(y, self.proofs[n].coords[:, 58, 1]))
            self.assertEqual(len(seen), 1366)
            self.assertGreater(len({g for n, f, g in seen if n == "uni0951" and f == "MarkAnchor"}), 1)


if __name__ == "__main__":
    unittest.main()
