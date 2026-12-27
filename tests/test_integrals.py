"""Drawing and assembly checks, independent of the OpenType builder."""
from itertools import product
from pathlib import Path
import sys
import unittest

import pathops

SOURCES = Path(__file__).resolve().parents[1] / 'sources'
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / 'heros'))
from drawing import transform
from integrals import EXISTING, EXTRA, NAMES, UPRIGHT, correction, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
LOCATIONS = TEXT, THIN, (705, 100, 150, 14), BLACK


def counts(contours):
    p = pathops.Path()
    for c in contours:
        p.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                p.lineTo(*c.pts[seg[1]])
            else:
                p.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        p.close()
    if not p.clockwise:
        raise AssertionError('Expected clockwise ink')
    p.simplify(clockwise=True)
    dark = [q.area for q in p.contours if q.clockwise]
    light = [q.area for q in p.contours if not q.clockwise]
    return (len(dark), len(light)), min(dark + light)


def part_names(n, rtl):
    suffix = '.rtlm' if rtl else ''
    if n == 1:
        return [f'uni{code}'+suffix for code in ('2321', '23AE', '2320')]
    prefix = {2: 'uni222C', 3: 'uni222D', 4: 'uni2A0C'}[n] + suffix
    return [prefix+'.'+k for k in 'bxt']


def xs_at(g, y):
    return sorted(x for c in g.contours for x, v in c.pts if v == y)


class IntegralTests(unittest.TestCase):
    def test_feature_inventory_and_mirrors(self):
        self.assertEqual(len(NAMES), 254)
        self.assertEqual(len(EXISTING), 72)
        self.assertEqual(len(EXTRA), 44)
        self.assertEqual(len(UPRIGHT), 116)
        for cp in (*range(0x222B, 0x2234), *range(0x2A0B, 0x2A1D)):
            root = f'uni{cp:04X}'
            base = 'integral' if cp == 0x222B else root
            for name in (base, base+'.rtlm', root+'.s01', root+'.rtlm.s01'):
                self.assertIn(UPRIGHT[name], NAMES)
        for name in NAMES:
            if '.rtlm' in name:
                mirror = draw(name, BLACK)
                normal = draw(name.replace('.rtlm', ''), BLACK)
                self.assertEqual(mirror.width, normal.width, name)
                self.assertAlmostEqual(mirror.width-mirror.bounds()[2], normal.bounds()[0], msg=name)

    def test_compatible_masters_and_stable_counters(self):
        for name in NAMES:
            g = draw(name, TEXT)
            structure = [c.on for c in g.contours]
            expected, _ = counts(g.contours)
            for master in LOCATIONS:
                glyph = draw(name, master)
                case = (name, master)
                self.assertEqual([c.on for c in glyph.contours], structure, case)
                observed, smallest = counts(glyph.contours)
                self.assertEqual(observed, expected, case)
                self.assertGreater(smallest, 1000, case)
                self.assertGreater(glyph.bounds()[0], 0, case)
                self.assertLess(glyph.bounds()[2], glyph.width, case)
            for grade in (-100, 150):
                self.assertEqual(draw(name, (400, 100, grade, 14)).width, g.width, name)

    def test_vertical_sizes_and_meaning(self):
        cases = {
            'integral': (1, 0), 'uni222C': (2, 0), 'uni222D': (3, 0), 'uni2A0C': (4, 0),
            'uni222E': (1, 2), 'uni222F': (1, 3), 'uni2230': (1, 4), 'uni2231': (1, 0),
            'uni2232': (1, 2), 'uni2233': (1, 2), 'uni2A0B': (1, 2), 'uni2A15': (2, 1),
            'uni2A16': (1, 2), 'uni2A1B': (2, 0), 'uni2A1C': (2, 0),
        }
        for base, expected in cases.items():
            size = ('uni222B' if base == 'integral' else base)+'.s01'
            for name in (base, UPRIGHT[base], size, UPRIGHT[size]):
                ordinary, display = {'uni2A15': (1134, 2317), 'uni2A1B': (1267, 2458),
                                     'uni2A1C': (1276, 2466)}.get(base, (1131, 2317))
                for master in LOCATIONS:
                    g = draw(name, master)
                    _, y0, _, y1 = g.bounds()
                    self.assertAlmostEqual(y1-y0, display if '.s01' in name else ordinary, msg=name)
                    self.assertEqual(counts(g.contours)[0], expected, name)

    def test_upright_stems_and_italic_correction(self):
        for master in LOCATIONS:
            for name in UPRIGHT.values():
                self.assertEqual(correction(name, master), 0, name)
            for name in ('integral', 'uni222B.s01', 'integral.ssty1', 'integral.ssty2'):
                for source in (name, UPRIGHT[name]):
                    g = draw(source, master)
                    c = g.contours[0]
                    _, y0, _, y1 = g.bounds()
                    axis = (y1+y0)/2
                    sides = [(c.pts[i], c.pts[j]) for i, *_, j in c.segments()
                             if (c.pts[i][1]-axis)*(c.pts[j][1]-axis) < 0]
                    self.assertEqual(len(sides), 2)
                    for (x, y), (a, b) in sides:
                        slope = (x-a)/(y-b)
                        if source == name:
                            self.assertGreater(slope, .05)
                            self.assertGreater(correction(name, master), 0)
                        else:
                            self.assertEqual(slope, 0)

    def test_full_connector_runs_and_assembled_stems(self):
        for n, rtl, master in product(range(1, 5), (False, True), LOCATIONS):
            bottom, extender, top = [draw(name, master) for name in part_names(n, rtl)]
            self.assertEqual(bottom.width, top.width)
            self.assertEqual(extender.width, top.width)
            self.assertEqual(xs_at(extender, 0), xs_at(bottom, 1362))
            self.assertEqual(xs_at(extender, 1362), xs_at(top, 0))
            self.assertEqual(xs_at(extender, 0), xs_at(bottom, 184))
            self.assertEqual(xs_at(extender, 1362), xs_at(top, 1291))
            for repetitions, overlap in ((0, 100), (1, 100), (2, 1178)):
                pieces = [bottom] + [extender]*repetitions + [top]
                contours = [c for i, g in enumerate(pieces)
                            for c in transform(g.contours, y=i*(1362-overlap))]
                self.assertEqual(counts(contours)[0], (n, 0), (n, rtl, master, overlap))
