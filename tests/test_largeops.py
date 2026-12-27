"""Large-operator sizes and details under condensation."""
import sys
import unittest
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1] / 'sources'
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / 'heros'))
from largeops import NAMES, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)


class LargeOperatorTests(unittest.TestCase):
    def test_exact_construction_boundaries(self):
        self.assertEqual(len(NAMES), 60)
        for name in NAMES:
            display = name.endswith('.s01')
            bounds = {'uni2A1D': ((-239, 716), (-430, 907)),
                      'uni2A1F': ((-239, 714), (-430, 905))}
            y0, y1 = bounds.get(name.split('.')[0], ((-218, 862), (-434, 1078)))[display]
            structure = [c.on for c in draw(name, TEXT).contours]
            for master in (TEXT, THIN, BLACK, (705, 100, -100, 6)):
                g = draw(name, master)
                x, y, u, v = g.bounds()
                self.assertAlmostEqual(y, y0, msg=(name, master))
                self.assertAlmostEqual(v, y1, msg=(name, master))
                self.assertGreater(min(x, g.width-u), 20)
                self.assertEqual(structure, [c.on for c in g.contours])
            for grade in (-100, 150):
                self.assertEqual(draw(name, (400, 100, grade, 14)).width, draw(name, TEXT).width)

    def test_circles_and_crosses_stay_square(self):
        for char in '⨀⨁⨂⨉':
            for suffix in ('', '.s01'):
                n = f'uni{ord(char):04X}'+suffix
                for m in (THIN, TEXT, BLACK):
                    x, y, u, v = draw(n, m).bounds()
                    self.assertAlmostEqual(u-x, v-y, msg=(n, m))

    def test_spacing_of_the_triple_bar(self):
        for n in ('uni2AFC', 'uni2AFC.s01'):
            for m in (THIN, TEXT, BLACK):
                cs = draw(n, m).contours
                edges = [sorted(x for x, _ in c.pts) for c in cs]
                gaps = [b[0]-a[-1] for a, b in zip(edges, edges[1:])]
                self.assertAlmostEqual(gaps[0], gaps[1])
                self.assertGreater(gaps[0], 38)
