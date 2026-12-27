"""Check the local turns and joins against the Heros originals."""

from itertools import product
import os
from pathlib import Path
import sys
import unittest

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from build import VF
from lowercase import measure, reference, slope_of
from review import GRID


def face(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


@unittest.skipUnless((FONTS / 'variable' / VF[False]).is_file(), 'Run make build first')
class LowercaseTests(unittest.TestCase):
    def test_reference_cuts(self):
        for italic in (False, True):
            path = FONTS / 'variable' / VF[italic]
            font = face(path)
            slope = slope_of(path)
            for weight, width in product((400, 700), (100, 62.5)):
                source = reference(weight, width, italic)
                ref = face(source)
                expected = measure(ref, slope_of(source))
                font.set_variations(dict(wght=weight, wdth=width, GRAD=0, opsz=14))
                actual = measure(font, slope)
                for region, cut in expected.items():
                    with self.subTest(reference=source.name, stroke=region):
                        # Allow for differences in curvature and the stronger
                        # 12-degree slant in the condensed italic.
                        ratio = actual[region].thickness / cut.thickness
                        self.assertGreaterEqual(ratio, 0.92)
                        self.assertLessEqual(ratio, 1.14)
                with self.subTest(reference=source.name, variant='cv07'):
                    flat = measure(font, slope, variant=True)['a']
                    self.assertAlmostEqual(flat.thickness, expected['a'].thickness, delta=5)
                for ch in 'aen':
                    with self.subTest(reference=source.name, advance=ch):
                        self.assertAlmostEqual(
                            font.get_glyph_h_advance(font.get_nominal_glyph(ord(ch))),
                            ref.get_glyph_h_advance(ref.get_nominal_glyph(ord(ch))),
                            delta=1,
                        )

    def test_grade_and_weight(self):
        for italic in (False, True):
            path = FONTS / 'variable' / VF[italic]
            font = face(path)
            slope = slope_of(path)
            for weight, width, grade, optical in GRID:
                with self.subTest(
                    italic=italic, weight=weight, width=width, grade=grade, optical=optical
                ):
                    font.set_variations(dict(wght=weight, wdth=width, GRAD=grade, opsz=optical))
                    cuts = {name: s.thickness for name, s in measure(font, slope).items()}
                    self.assertGreater(cuts['a'], 0.44 * cuts['a floor'])
                    self.assertGreater(cuts['e'], 0.93 * cuts['e head'])
                    self.assertGreater(cuts['e bar'], 0.77 * cuts['e head'])
                    self.assertGreater(cuts['n'], 0.85 * cuts['e head'])
                    self.assertGreater(cuts['n turn'], 0.88 * cuts['n'])


if __name__ == '__main__':
    unittest.main()
