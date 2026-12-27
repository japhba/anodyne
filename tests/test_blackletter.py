"""Regression proofs for the authored Latin and Greek Fraktur outlines."""
from itertools import product
from pathlib import Path
from string import ascii_letters
import sys
import unittest

import pathops

SOURCES = Path(__file__).resolve().parents[1] / "sources"
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / "heros"))
from blackletter import draw
from greekstyles import BASE_CHARACTERS


CHARACTERS = ascii_letters + "ıȷ" + BASE_CHARACTERS
STYLES = ("fraktur", "bold-fraktur")
REGULAR = (400, 100, 0, 14)
PROOFS = (
    ((100, 100, -100, 72), 0),
    ((100, 62.5, -100, 72), 0),
    (REGULAR, 0),
    ((705, 62.5, 0, 14), 1),
    ((900, 100, 150, 6), 2),
    ((900, 62.5, 150, 6), 2),
)


def filled(glyph):
    """Count what the reader sees, including strokes crossing other strokes."""
    path = pathops.Path()
    pen = path.getPen()
    for c in glyph.contours:
        pen.moveTo(c.pts[0])
        for segment in c.segments():
            if len(segment) == 2:
                pen.lineTo(c.pts[segment[1]])
            else:
                pen.curveTo(*(c.pts[i] for i in segment[1:]))
        pen.closePath()
    path.simplify(clockwise=True)
    return path


class BlackletterTests(unittest.TestCase):
    def test_compatible_masters_and_stable_grade_advances(self):
        for char in CHARACTERS:
            flags = [c.on for c in draw(char, STYLES[0], REGULAR).contours]
            for style, level, weight, width, size in product(
                STYLES, range(3), (100, 400, 705, 900), (62.5, 100), (6, 14, 72)
            ):
                advances = set()
                for grade in (-100, 0, 150):
                    master = weight, width, grade, size
                    glyph = draw(char, style, master, level)
                    self.assertEqual(flags, [c.on for c in glyph.contours],
                                     (char, style, master, level))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (char, style, weight, width, size))

    def test_visible_parts_at_pressure_extremes(self):
        for char, (master, level) in product(CHARACTERS, PROOFS):
            parts = 3 if char == "Ξ" else 2 if char in "ijϳΘ" else 1
            counters = (2 if char in "BWswΒΦθϕϴϐ"
                        else 1 if char in "OPQRVabdegkopqvΔΘΟΡαβδορσφϑϱϖ∂∇"
                        else 0)
            last_area = 0
            for style in STYLES:
                with self.subTest(char=char, style=style, master=master, level=level):
                    glyph = draw(char, style, master, level)
                    self.assertLess(glyph.contours[0].signed_area(), 0)
                    path = filled(glyph)
                    contours = list(path.contours)
                    self.assertEqual(sum(c.clockwise for c in contours), parts)
                    self.assertEqual(sum(not c.clockwise for c in contours), counters)
                    self.assertGreater(min(c.area for c in contours), 1000)
                    self.assertGreater(path.area, last_area)
                    last_area = path.area

    def test_letter_and_symbol_forms_are_distinct(self):
        for style, (master, level), pair in product(
            STYLES, PROOFS, ("εϵ", "ϵ϶", "θϑ", "Θϴ", "κϰ", "φϕ", "ρϱ",
                             "πϖ", "σς", "βϐ", "Υϒ", "Δ∇", "δ∂", "γy", "ΙI", "ΧX")
        ):
            a, b = [draw(c, style, master, level) for c in pair]
            self.assertNotEqual([c.pts for c in a.contours], [c.pts for c in b.contours],
                                (style, master, level, pair))

    def test_dotless_letters_keep_their_stems(self):
        for style, (master, level), (a, b) in product(STYLES, PROOFS, ("iı", "jȷ", "ϳȷ")):
            dotted = draw(a, style, master, level)
            plain = draw(b, style, master, level)
            self.assertEqual(dotted.width, plain.width)
            self.assertEqual(len(dotted.dots), 1)
            self.assertEqual([c.pts for i, c in enumerate(dotted.contours) if i not in dotted.dots],
                             [c.pts for c in plain.contours])


if __name__ == "__main__":
    unittest.main()
