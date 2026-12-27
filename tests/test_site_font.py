"""The site's labels should match the Roman font without loading all its hands."""

from io import BytesIO
import os
from pathlib import Path
import sys
import unittest

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from build import VF
from check import check_notices, shape
from review import AXES, GRID
import site_font


def outline(font, gid):
    pen = RecordingPen()
    font.draw_glyph_with_pen(gid, pen)
    return pen.value


@unittest.skipUnless((FONTS / 'variable' / VF[False]).is_file(), 'Run make build first')
class SiteFontTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = site_font.build(FONTS)
        cls.source = hb.Font(hb.Face(hb.Blob.from_file_path(str(FONTS / 'variable' / VF[False]))))
        with TTFont(BytesIO(cls.data), recalcTimestamp=False) as compressed:
            compressed.flavor = None
            raw = BytesIO()
            compressed.save(raw)
            cls.subset = hb.Font(hb.Face(raw.getvalue()))

    def test_asset_and_notices(self):
        if FONTS.resolve() == (ROOT / 'fonts').resolve():
            self.assertEqual(self.data, site_font.OUT.read_bytes(), 'Run make site-font')
        self.assertLess(len(self.data), 250_000)
        with TTFont(BytesIO(self.data)) as font:
            self.assertEqual(check_notices(font['name']), [])
            self.assertEqual(set(font.getBestCmap()), set(site_font.CHARS))
            self.assertNotIn('MATH', font)
            self.assertEqual({a.axisTag for a in font['fvar'].axes}, set(AXES))

    def test_heading_and_control_outlines(self):
        points = GRID + [(w, 100, 0, 14) for w in (600, 650, 680, 720, 800)]
        source, subset = self.source, self.subset
        pairs = [(cp, source.get_nominal_glyph(cp), subset.get_nominal_glyph(cp))
                 for cp in site_font.CHARS]
        text = 'Anodyne · Try it · Edit a sample · TeX Gyre Heros · Lowered-bar ℏ'
        for point in points:
            location = dict(zip(AXES, point, strict=True))
            source.set_variations(location)
            subset.set_variations(location)
            self.assertEqual(
                [p[1:] for p in shape(subset, text)],
                [p[1:] for p in shape(source, text)], point,
            )
            for cp, a, b in pairs:
                self.assertEqual(source.get_glyph_h_advance(a), subset.get_glyph_h_advance(b),
                                 (point, chr(cp)))
                self.assertEqual(outline(source, a), outline(subset, b), (point, chr(cp)))


if __name__ == '__main__':
    unittest.main()
