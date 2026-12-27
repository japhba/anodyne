"""Stroke, counter and master invariants of the mathematical hands."""
import itertools
from pathlib import Path
import string
import sys
import unittest

import pathops

SOURCES = Path(__file__).resolve().parents[1] / 'sources'
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / 'heros'))
from greekstyles import BASE_CHARACTERS
from roundhand import WORD_PAIRS, draw, extra_left, word_kern

HANDS = 'script', 'bold-script', 'chancery'
ALPHABET = string.ascii_letters + 'ıȷℓ℘' + BASE_CHARACTERS
TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)


def outline(glyph):
    path = pathops.Path()
    for c in glyph.contours:
        path.moveTo(*c.pts[0])
        for seg in c.segments():
            if len(seg) == 2:
                path.lineTo(*c.pts[seg[1]])
            else:
                path.cubicTo(*(v for i in seg[1:] for v in c.pts[i]))
        path.close()
    return path


def measure(glyph):
    path = outline(glyph)
    ink = sum((1 if s.clockwise else -1) * s.area for s in path.contours)
    # The pen crosses itself in the loops. Count visible islands and eyes
    # after filling all passes together, with the TrueType winding rule.
    path.simplify(clockwise=True)
    islands = [s.area for s in path.contours if s.clockwise]
    eyes = [s.area for s in path.contours if not s.clockwise]
    return ink, (len(islands), len(eyes)), min(islands + eyes)


class RoundhandTest(unittest.TestCase):
    def test_loops_and_strokes_survive_in_compatible_masters(self):
        for style, char in itertools.product(HANDS, ALPHABET):
            base = draw(char, style, TEXT)
            structure = [c.on for c in base.contours]
            _, expected, _ = measure(base)
            islands = 3 if char == 'Ξ' else 2 if char in 'ijϳΘ' else 1
            self.assertEqual(expected[0], islands, (style, char))
            for master, level in ((THIN, 0), (TEXT, 1), ((705, 100, 150, 72), 0), (BLACK, 2)):
                case = (style, char, master, level)
                g = draw(char, style, master, level)
                self.assertEqual([c.on for c in g.contours], structure, case)
                ink, counts, smallest = measure(g)
                self.assertGreater(ink, 0, case)
                self.assertEqual(counts, expected, case)
                self.assertGreater(smallest, 500, case)

    def test_grade_changes_strokes_with_fixed_advances(self):
        for style, char in itertools.product(HANDS, ALPHABET):
            cuts = [draw(char, style, (400, 100, grade, 14)) for grade in (-100, 0, 150)]
            self.assertEqual(len({g.width for g in cuts}), 1, (style, char))
            ink = [measure(g)[0] for g in cuts]
            self.assertTrue(0 < ink[0] < ink[1] < ink[2], (style, char, ink))

    def test_greek_variants_and_dotless_forms(self):
        for style in HANDS:
            forms = {c: draw(c, style, TEXT) for c in ALPHABET}
            for c, islands, eyes in (('φ', 1, 1), ('ϕ', 1, 2), ('Θ', 2, 1), ('ϴ', 1, 2)):
                self.assertEqual(measure(forms[c])[1], (islands, eyes), (style, c))
            for a, b in ('ΓΤ', 'γy', 'νv', 'υu', 'ρp', 'εϵ', 'θϑ', 'κϰ', 'ρϱ', 'πϖ', 'βϐ', 'Υϒ'):
                self.assertNotEqual([c.pts for c in forms[a].contours],
                                    [c.pts for c in forms[b].contours], (style, a, b))
            for a, b in ('iı', 'jȷ'):
                self.assertEqual(forms[a].width, forms[b].width, (style, a))
                self.assertEqual([c.pts for c in forms[a].contours[:-1]],
                                 [c.pts for c in forms[b].contours], (style, a))

    def test_spacing_classes_and_descenders(self):
        for classes in zip(*WORD_PAIRS):
            # Each side of the lookup has disjoint glyph classes.
            joined = ''.join(set(classes))
            self.assertEqual(len(joined), len(set(joined)))
        for hand, master in itertools.product(HANDS, (TEXT, THIN, BLACK, (705, 100, 150, 72))):
            for char in 'fjμρ':
                self.assertGreater(extra_left(char, hand, master), 0)
            for pair in ('AV', 'Fa', 'To', 'Ya', 'Vg', 'Τρ', 'Γα', 'ζε'):
                a, b = pair
                g, h = draw(a, hand, master), draw(b, hand, master)
                change = word_kern(a, b, hand, master)
                self.assertLess(change, 0)
                offset = g.width + change - extra_left(b, hand, master)
                second = outline(h).transform(1, 0, 0, 1, offset, 0)
                overlap = pathops.op(outline(g), second, pathops.PathOp.INTERSECTION)
                self.assertFalse(overlap.verbs, (pair, hand, master))
