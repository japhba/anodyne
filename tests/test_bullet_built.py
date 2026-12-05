"""The bullet (U+2022) is a circle at every weight, width and grade, in both styles."""
import itertools
import math
import os
from pathlib import Path
import unittest

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
LOCATIONS = [{'wght': w, 'wdth': d, 'GRAD': g}
             for w, d, g in itertools.product((100, 250, 400, 550, 700, 900), (62.5, 81.25, 100), (-100, 0, 75, 150))]


class BuiltBulletTests(unittest.TestCase):
    def test_bullet_is_a_circle_throughout_the_axes(self):
        files = sorted(FONTS.glob('variable/*.ttf')) + sorted(FONTS.glob('static/*.ttf'))
        files += sorted((FONTS / 'webfonts').glob('*-latin.woff2'))
        self.assertTrue(files)
        for path in files:
            with self.subTest(font=path.name), TTFont(path, lazy=True) as font:
                if font['head'].fontRevision < 0.6015:
                    self.skipTest('The circular bullet is released in version 0.602')
                name = font.getBestCmap()[0x2022]
                variable = 'fvar' in font
                for location in LOCATIONS if variable else [None]:
                    glyphs = font.getGlyphSet(location=location) if variable else font.getGlyphSet()
                    bounds, area = BoundsPen(glyphs), AreaPen(glyphs)
                    glyphs[name].draw(bounds)
                    glyphs[name].draw(area)
                    x0, y0, x1, y1 = bounds.bounds
                    # Variable outlines interpolate exactly; named statics are
                    # rounded to whole units at their instance location.
                    self.assertAlmostEqual(x1 - x0, y1 - y0, delta=0.01 if variable else 1.0, msg=location)
                    radius = (x1 - x0 + y1 - y0) / 4
                    self.assertAlmostEqual(abs(area.value) / (math.pi * radius * radius), 1, delta=0.01, msg=location)


if __name__ == '__main__':
    unittest.main()
