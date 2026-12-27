"""Invariants of the double-struck drawings before the release build."""
import itertools
from pathlib import Path
import string
import sys
import unittest

import pathops

SOURCES = Path(__file__).resolve().parents[1] / "sources"
sys.path.insert(0, str(SOURCES))
sys.path.insert(0, str(SOURCES / "heros"))
from blackboard import draw
from geom import runs_on_line
from lattice import GRID, Masters
from greekstyles import BASE_CHARACTERS

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
UPRIGHT = "double-struck"
ITALIC = "double-struck-italic"
ALPHABET = string.ascii_letters + "ıȷ" + string.digits + BASE_CHARACTERS + "∑"
CASES = [(char, UPRIGHT) for char in ALPHABET] + [(char, ITALIC) for char in "Ddeij"]


def structure(glyph):
    return [contour.on for contour in glyph.contours]


def geometry(glyph):
    return [contour.pts for contour in glyph.contours]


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


class BlackboardTest(unittest.TestCase):
    def test_compatible_masters_and_fixed_grade_spacing(self):
        for char, style in CASES:
            expected = structure(draw(char, style, TEXT))
            for w, width, size in itertools.product((100, 400, 705, 900), (62.5, 100), (6, 14, 72)):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(char, style, master)
                    self.assertEqual(structure(glyph), expected, (char, master))
                    advances.add(glyph.width)
                    # Uprights and inclined differentials share a line in
                    # ordinary text, even without MATH italic correction.
                    left, _, right, _ = outline(glyph).bounds
                    self.assertGreater(min(left, glyph.width-right), 5, (char, master))
                self.assertEqual(len(advances), 1, (char, w, width, size))
                self.assertGreater(advances.pop(), 0)

    def test_contours_survive_nonzero_fill_and_small_size_redrawing(self):
        for char, style in CASES:
            expected = structure(draw(char, style, TEXT))
            for master, level in ((TEXT, 0), (THIN, 0), (TEXT, 1), (BLACK, 2)):
                with self.subTest(char=char, style=style, master=master, level=level):
                    glyph = draw(char, style, master, level)
                    self.assertEqual(structure(glyph), expected)
                    path = outline(glyph)
                    before = sorted((c.clockwise, c.area) for c in path.contours)
                    self.assertTrue(any(not cw for cw, area in before))
                    self.assertTrue(any(cw for cw, area in before))
                    path.simplify(clockwise=True)
                    after = sorted((c.clockwise, c.area) for c in path.contours)
                    self.assertEqual(len(before), len(after))
                    for (cw, area), (new_cw, new_area) in zip(before, after):
                        self.assertEqual(cw, new_cw)
                        self.assertGreater(area, 25)
                        self.assertAlmostEqual(area, new_area, delta=3)

    def test_channels_stay_open_at_crossings_and_follow_grade(self):
        for char, y in (("H", 375), ("N", 363), ("X", 363), ("Π", 341), ("φ", 265)):
            lines = []
            for grade in (-100, 0, 150):
                glyph = draw(char, UPRIGHT, (400, 100, grade, 14))
                runs = runs_on_line(glyph, y=y)
                self.assertGreaterEqual(len(runs), 2, char)
                lines.append(sum(right - left for left, right in runs))
            self.assertLess(lines[0], lines[1], char)
            self.assertLess(lines[1], lines[2], char)
        for level in range(3):
            glyph = draw("I", UPRIGHT, BLACK, level)
            a, b = runs_on_line(glyph, y=363)
            self.assertGreater(b[0] - a[1], 40)
            self.assertAlmostEqual(a[1] - a[0], b[1] - b[0])

    def test_variant_identities(self):
        for normal, variant in zip("εθκφρπΘβΥσ", "ϵϑϰϕϱϖϴϐϒς"):
            self.assertNotEqual(geometry(draw(normal, UPRIGHT, TEXT)),
                                geometry(draw(variant, UPRIGHT, TEXT)))
        for char in "Ddeij":
            self.assertNotEqual(geometry(draw(char, ITALIC, TEXT)),
                                geometry(draw(char, UPRIGHT, TEXT)))

    def test_dotless_substitution_preserves_every_stem_and_advance(self):
        def compiled(c, style, level):
            glyphs = [draw(c, style, m, level) for m in GRID]
            return Masters.from_cubics(glyphs)

        for style in (UPRIGHT, ITALIC):
            pairs = [("i", "ı"), ("j", "ȷ")]
            if style == UPRIGHT:
                pairs.append(("ϳ", "ȷ"))
            for char, dotless in pairs:
                for level in range(3):
                    dotted = compiled(char, style, level)
                    stem = compiled(dotless, style, level)
                    self.assertEqual(dotted.width.tolist(), stem.width.tolist())
                    self.assertEqual(dotted.ends[:-1], stem.ends)
                    count = len(stem.flags)
                    self.assertEqual(dotted.flags[:count], stem.flags)
                    self.assertTrue((dotted.coords[:, :count] == stem.coords).all())
                    self.assertGreater(dotted.coords[:, :, 0].min(), 0)
                    self.assertGreater((dotted.width-dotted.coords[:, :, 0].max(axis=1)).min(), 0)


if __name__ == "__main__":
    unittest.main()
