"""Final metric regressions: text line height and mathematical clipping differ."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys
import unittest
import os

from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from metadata import finalize_metrics, finish_names, static_stat


class MetadataTests(unittest.TestCase):
    def test_math_clip_bounds_do_not_change_text_line_height(self):
        font = TTFont(FONTS / 'static/Anodyne-Regular.ttf')
        metrics = (font['hhea'].ascent, font['hhea'].descent, font['hhea'].lineGap)
        finalize_metrics(font)
        self.assertGreaterEqual(font['OS/2'].usWinAscent, font['head'].yMax)
        self.assertGreaterEqual(font['OS/2'].usWinDescent, -font['head'].yMin)
        self.assertEqual(metrics, (font['hhea'].ascent, font['hhea'].descent, font['hhea'].lineGap))
        self.assertTrue(font['OS/2'].fsSelection & 0x80)

    def test_desktop_faces_share_windows_clipping_bounds(self):
        bounds = set()
        for cohort in ('static', 'variable'):
            for path in (FONTS / cohort).glob('*.ttf'):
                with TTFont(path) as font:
                    os2 = font['OS/2']
                    bounds.add((os2.usWinAscent, os2.usWinDescent))
                    self.assertGreaterEqual(os2.usWinAscent, font['head'].yMax, path.name)
                    self.assertGreaterEqual(os2.usWinDescent, -font['head'].yMin, path.name)
        self.assertEqual(len(bounds), 1, bounds)

    def test_text_subset_clip_envelope_covers_axis_corners(self):
        font = TTFont(FONTS / 'variable/Anodyne[GRAD,opsz,wdth,wght].ttf')
        options = subset.Options()
        options.notdef_outline = True
        tool = subset.Subsetter(options)
        tool.populate(glyphs=['.notdef', 'space', 'H', 'x', 'acutecomb'])
        tool.subset(font)
        finalize_metrics(font, reset_clip=True)
        self.assertLess(font['OS/2'].usWinAscent, 2000)
        for weight in (100, 400, 900):
            for width in (62.5, 100):
                for grade in (-100, 150):
                    glyphset = font.getGlyphSet(location={'wght': weight, 'wdth': width, 'GRAD': grade})
                    for name in font.getGlyphOrder():
                        pen = BoundsPen(glyphset)
                        glyphset[name].draw(pen)
                        if pen.bounds:
                            self.assertGreaterEqual(font['OS/2'].usWinAscent, pen.bounds[3])
                            self.assertGreaterEqual(font['OS/2'].usWinDescent, -pen.bounds[1])

    def test_static_stat_keeps_arbitrary_axis_coordinates(self):
        font = TTFont(FONTS / 'static/Anodyne-Regular.ttf')
        static_stat(font, 550, 75, 50, True)
        table = font['STAT'].table
        values = {table.DesignAxisRecord.Axis[a.AxisIndex].AxisTag: a.Value for a in table.AxisValueArray.AxisValue}
        self.assertEqual(values, {'wght': 550, 'wdth': 75, 'GRAD': 50, 'ital': 1})

    def test_static_roman_links_to_the_matching_italic(self):
        for path in (FONTS / 'static').glob('*.ttf'):
            with TTFont(path, lazy=True) as font:
                table = font['STAT'].table
                self.assertEqual(table.DesignAxisRecord.Axis[-1].AxisTag, 'ital')
                italic = 'Italic' in path.name
                value, = (a for a in table.AxisValueArray.AxisValue
                          if a.AxisIndex == len(table.DesignAxisRecord.Axis) - 1)
                self.assertEqual(value.Value, int(italic))
                self.assertEqual(getattr(value, 'LinkedValue', None), None if italic else 1)

    def test_variable_axis_labels(self):
        for path in (FONTS / 'variable').glob('*.ttf'):
            with self.subTest(font=path.name), TTFont(path, lazy=True) as f:
                tags = {a.AxisTag: a.AxisNameID for a in f['STAT'].table.DesignAxisRecord.Axis}
                for axis in f['fvar'].axes:
                    self.assertEqual(tags[axis.axisTag], axis.axisNameID)
                    self.assertTrue(f['name'].getName(axis.axisNameID, 3, 1, 0x409))

    def test_retiring_legacy_names_preserves_the_live_labels(self):
        with TTFont(FONTS / 'static/Anodyne-Regular.ttf', lazy=True) as f:
            names = f['name']
            original = names.getDebugName(1)
            names.setName('Untranslated family', 1, 1, 0, 0)
            with self.assertRaisesRegex(ValueError, 'No Unicode name'):
                finish_names(f)
            names.setName(original, 1, 1, 0, 0)
            extra = names.addName('Unused feature')
            finish_names(f)
            self.assertIsNone(names.getDebugName(extra))
            self.assertEqual(names.getDebugName(1), original)
            self.assertFalse(any(n.platformID == 1 for n in names.names))
            # The character variant labels are referenced as a contiguous
            # range. A missing intermediate entry would break the menu.
            feature = next(r for r in f['GSUB'].table.FeatureList.FeatureRecord
                           if r.FeatureTag == 'cv05').Feature.FeatureParams
            self.assertGreater(feature.NumNamedParameters, 1)
            for i in range(feature.NumNamedParameters):
                self.assertTrue(names.getDebugName(feature.FirstParamUILabelNameID + i))

    def test_all_variable_menu_names_fit_legacy_windows_limit(self):
        for path in (FONTS / 'variable').glob('*.ttf'):
            with TTFont(path) as font:
                names = font['name']
                family = names.getDebugName(16) or names.getDebugName(1)
                for instance in font['fvar'].instances:
                    name = f'{family} {names.getDebugName(instance.subfamilyNameID)}'
                    self.assertLessEqual(len(name), 31, name)
                styles = defaultdict(list)
                for value in font['STAT'].table.AxisValueArray.AxisValue:
                    label = names.getDebugName(value.ValueNameID)
                    if not value.Flags & 2 and label not in ('Regular', 'Italic'):
                        styles[value.AxisIndex].append(label)
                for labels in product(*styles.values()):
                    name = ' '.join((family, *labels))
                    self.assertLessEqual(len(name), 31, name)


if __name__ == '__main__':
    unittest.main()
