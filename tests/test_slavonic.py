"""Master compatibility and character identities in extended Cyrillic."""
from itertools import product
from math import radians, tan
from pathlib import Path
import sys
import unittest

import pathops

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources" / "heros"))
from slavonic import CHARS, draw

TEXT = (400, 100, 0, 14)
THIN = (100, 62.5, -100, 72)
BLACK = (900, 62.5, 150, 6)
CASES = [(char, italic, small)
         for char in CHARS for italic in (True, False) for small in (True, False)
         if char.isupper() or not small]


def structure(glyph):
    return [contour.on for contour in glyph.contours]


def geometry(glyph):
    return [contour.pts for contour in glyph.contours]


def openings(glyph):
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
    counters = [c.clockwise for c in path.contours]
    return (counters.count(True), counters.count(False)), min(c.area for c in path.contours)


class SlavonicTest(unittest.TestCase):
    def test_inventory(self):
        caps = ("ѠѢѤѦѨѪѬѮѰѸѺѼѾҀҊҌҎҔҜҞҠҤҦҨҴҸҼҾӃӅӇӉӋӍӠӶӺӼӾ"
                "ԀԂԄԆԈԊԌԎԐԒԔԖԘԞԠԢԤԦԨԪԬԮ"
                "ꙀꙂꙄꙆꙈꙊꙌꙎꙐꙒꙔꙖꙘꙚꙜꙞꙠꙢꙤꙦꙨꙪꙬꚀꚂꚄꚆꚈꚊꚌꚎꚐꚒꚔꚖꚘꚚ")
        self.assertEqual(len(CHARS), 210)
        self.assertEqual(set(CHARS), set(caps + caps.lower() + "҂ᲀᲁᲂᲃᲄᲅᲆᲇᲈꙮ꙳꙾ꙿ"))

    def test_grade_and_point_sequences(self):
        for char, italic, small in CASES:
            expected = structure(draw(char, TEXT, 0, italic, small))
            for w, width, size in product((100, 400, 705, 900), (62.5, 100), (6, 14, 72)):
                advances = set()
                for grade in (-100, 0, 150):
                    master = w, width, grade, size
                    glyph = draw(char, master, 0, italic, small)
                    self.assertEqual(structure(glyph), expected, (char, master, italic, small))
                    advances.add(glyph.width)
                self.assertEqual(len(advances), 1, (char, italic, small, w, width, size))
                self.assertGreater(advances.pop(), 0)

    def test_filled_shapes_at_script_sizes(self):
        for char, italic, small in CASES:
            reference = draw(char, TEXT, 0, italic, small)
            signature = structure(reference)
            topology, _ = openings(reference)
            for master, level in ((THIN, 0), (TEXT, 1), (BLACK, 0), (BLACK, 2)):
                with self.subTest(char=char, italic=italic, small=small, master=master, level=level):
                    glyph = draw(char, master, level, italic, small)
                    self.assertEqual(structure(glyph), signature)
                    actual, area = openings(glyph)
                    self.assertEqual(actual, topology)
                    self.assertGreater(area, 40)
                    if not italic:
                        left, _, right, _ = glyph.bounds()
                        self.assertGreaterEqual(left, 0)
                        self.assertLessEqual(right, glyph.width)

    def test_projecting_edges_in_bold_and_black(self):
        # Check unkerned pairs such as ѠѢ even in a renderer without GPOS.
        # At a given height the oblique edges have the same relative fit.
        for char, italic, small in CASES:
            shear = tan(radians(12)) if italic else 0
            pivot = 192 if small else 236
            for weight, width, size in product((705, 900), (62.5, 100), (14, 72)):
                master = weight, width, 150, size
                glyph = draw(char, master, 0, italic, small)
                xs = [x - shear * (y - pivot) for c in glyph.contours for x, y in c.pts]
                gap = min(min(xs), glyph.width - max(xs))
                self.assertGreaterEqual(gap, 9 - 1e-6, (char, master, italic, small))

    def test_ocular_pupils_and_joined_branches(self):
        shapes = {"Ꙩ": (2, 1), "Ꙫ": (3, 1), "Ꙭ": (3, 2), "ꙮ": (8, 7),
                  "Ꚙ": (1, 2), "Ꚛ": (1, 4), "Ҟ": (1, 0), "Ԟ": (1, 0),
                  "ԙ": (1, 2), "Ԭ": (1, 2), "Ꙛ": (1, 2), "Ꚉ": (1, 1)}
        for char, expected in shapes.items():
            for case in (char, char.lower()):
                for m, level in ((THIN, 0), (TEXT, 0), (BLACK, 2)):
                    self.assertEqual(openings(draw(case, m, level))[0], expected, (case, m))

    def test_case_identity_and_oblique(self):
        for cap in (c for c in CHARS if c.isupper()):
            small = draw(cap, TEXT, smallcaps=True)
            small_from_lower = draw(cap.lower(), TEXT, smallcaps=True)
            self.assertEqual(geometry(small), geometry(small_from_lower), cap)
            self.assertGreater(draw(cap, TEXT).width, small.width, cap)
        for char in "ԪꙮҎѾԂꚘꙬ":
            regular = draw(char, TEXT)
            oblique = draw(char, TEXT, italic=True)
            self.assertEqual(structure(regular), structure(oblique))
            for upright, sloped in zip(regular.contours, oblique.contours):
                for (x, y), (a, b) in zip(upright.pts, sloped.pts):
                    self.assertAlmostEqual(a, x + (y - 236) * tan(radians(12)))
                    self.assertEqual(y, b)
        for char in "ѣҋҼҽԙꙗ":
            self.assertNotEqual(structure(draw(char, TEXT)),
                                structure(draw(char, TEXT, italic=True)), char)
        self.assertLess(draw("ѣ", TEXT).bounds()[3], draw("ᲇ", TEXT).bounds()[3])
        self.assertNotEqual(geometry(draw("ꙋ", TEXT)), geometry(draw("ᲈ", TEXT)))


if __name__ == "__main__":
    unittest.main()
