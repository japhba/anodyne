"""Arrow marks, MATH part extents, and shaft alignment at shared joins."""
from pathlib import Path
import sys
import unittest

SOURCES = Path(__file__).resolve().parents[1] / 'sources'
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / 'heros'))
from arrows import CHARS, NAMES, PART_NAMES, ZERO_WIDTH_NAMES, draw
from geom import runs_on_line
from drawing import bounds
from relations import draw as relation


TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
LOCATIONS = TEXT, THIN, (705, 100, -100, 14), BLACK


class ArrowTests(unittest.TestCase):
    def test_inventory_and_grade(self):
        self.assertEqual(len(set(CHARS)), 84)
        self.assertEqual(len(NAMES), 148)
        self.assertEqual(len(ZERO_WIDTH_NAMES), 24)
        self.assertEqual(len(PART_NAMES), 49)
        for name in NAMES:
            regular = draw(name, TEXT)
            structure = [c.on for c in regular.contours]
            for m in LOCATIONS:
                glyph = draw(name, m)
                self.assertEqual([c.on for c in glyph.contours], structure, (name, m))
                self.assertEqual(glyph.width == 0, name in ZERO_WIDTH_NAMES, (name, m))
                w, d, _, o = m
                self.assertEqual(glyph.width, draw(name, (w, d, 0, o)).width, (name, m))

    def test_combining_whole_and_part_lengths(self):
        for master in LOCATIONS:
            for n in ('uni20D7', 'uni20D7.ssty1', 'uni20D7.ssty2'):
                left, _, right, _ = draw(n, master).bounds()
                self.assertAlmostEqual(left, -right)
                self.assertEqual(draw(n, master).width, 0)
            for n in PART_NAMES:
                glyph = draw(n, master)
                actual = 600 if n.endswith('.x') else 448 + 340*int(n[-1])
                self.assertEqual(glyph.width, actual, n)
                self.assertAlmostEqual(glyph.bounds()[0], 0, msg=n)
                self.assertAlmostEqual(glyph.bounds()[2], actual, msg=n)

    def test_horizontal_shafts(self):
        families = (('arrowleft.x', 'arrowleft.l', 'arrowright.r'),
                    ('uni20D6.x', 'uni20D0.s01', 'uni20D1.s01'),
                    ('uni20D6.x', 'uni20D6.s01', 'uni20D7.s01'),
                    ('uni20EE.x', 'uni20EE.s01', 'uni20EF.s01'))
        for m in LOCATIONS:
            for names in families:
                extender, left, right = [draw(n, m) for n in names]
                if names[0] == 'arrowleft.x':
                    self.assertEqual((extender.width, left.width, right.width), (658, 910, 910))
                middle = runs_on_line(extender, x=extender.width/2)
                self.assertEqual(len(middle), 1)
                for distance in (1, 99, 290):
                    self.assertEqual(middle, runs_on_line(extender, x=distance))
                    self.assertEqual(middle, runs_on_line(left, x=left.width-distance), (names, m))
                    self.assertEqual(middle, runs_on_line(right, x=distance), (names, m))

    def test_vertical_shafts(self):
        for m in LOCATIONS:
            for base, length, count in (('arrow', 600, 1), ('arrowdbl', 788, 2)):
                bottom, extender, top = [draw(base+k, m) for k in ('down', 'up.x', 'up')]
                for part, size in ((bottom, 910), (top, 910), (extender, length)):
                    self.assertEqual(part.width, top.width)
                    self.assertAlmostEqual(part.bounds()[1], -177)
                    self.assertAlmostEqual(part.bounds()[3], size-177)
                middle = runs_on_line(extender, y=0)
                self.assertEqual(len(middle), count)
                for d in (1, 99, 399):
                    self.assertEqual(middle, runs_on_line(extender, y=-177+d))
                    self.assertEqual(middle, runs_on_line(bottom, y=733-d))
                    self.assertEqual(middle, runs_on_line(top, y=-177+d))

    def test_reverse_tilde_and_dots(self):
        for m in LOCATIONS:
            wave = relation('⥳', m).contours[-1]
            reverse = draw('uni2B4B', m).contours[-1]
            self.assertNotEqual(sorted(wave.pts), sorted(reverse.pts))
            for g in (relation('⤑', m), draw('uni2B38', m)):
                self.assertEqual(len(g.contours), 6)
                for c in g.contours[1:]:
                    x, y, u, v = bounds([c])
                    self.assertAlmostEqual(u-x, v-y)
