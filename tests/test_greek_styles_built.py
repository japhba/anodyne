"""Every added Greek alphabet must vary in the released desktop fonts."""
from itertools import groupby
import os
from pathlib import Path
import sys
import unittest

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from build import single_subst_map

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))


class BuiltGreekStyleVariationTests(unittest.TestCase):
    def test_blackboard_main_stem_retains_two_rails_and_an_open_channel(self):
        # A horizontal slice through Γ should cross two lines. Π and ℝ also
        # cross a single right leg. The old Π doubled both legs, and Γ's
        # hairline was too light to distinguish at ordinary reading sizes.
        for path in (FONTS / 'variable').glob('*.ttf'):
            with TTFont(path) as font:
                cmap = font.getBestCmap()
                greek = single_subst_map(font, 'ss12')
                for weight, width, grade in ((100, 62.5, -100), (400, 100, 0),
                                             (550, 80, 50), (900, 62.5, 150)):
                    glyphs = font.getGlyphSet(location={'wght': weight, 'wdth': width, 'GRAD': grade})
                    for name, count in ((greek[cmap[ord('Γ')]], 2), (greek[cmap[ord('Π')]], 3),
                                        (cmap[ord('ℝ')], 3), (cmap[ord('ℾ')], 2)):
                        with self.subTest(face=path.name, glyph=name, weight=weight, width=width):
                            pen = PointInsidePen(glyphs, (0, 237))
                            outline = RecordingPen()
                            glyphs[name].draw(outline)
                            samples = []
                            for x in range(-50, 1050, 2):
                                pen.setTestPoint((x, 237))
                                outline.replay(pen)
                                samples.append(pen.getResult())
                            spans = [(ink, 2 * len(list(run))) for ink, run in groupby(samples)]
                            rails = [length for ink, length in spans if ink]
                            self.assertEqual(len(rails), count)
                            self.assertGreaterEqual(min(rails[:2]) / max(rails[:2]), .55)
                            self.assertGreaterEqual(spans[2][1], 20)

    def test_all_greek_style_targets_respond_to_weight_width_and_grade(self):
        files = sorted((FONTS / 'variable').glob('*.ttf'))
        self.assertEqual(len(files), 2)
        for path in files:
            with TTFont(path) as font:
                names = set()
                for number in range(8, 15):
                    mapping = single_subst_map(font, f'ss{number:02d}')
                    self.assertTrue(mapping, f'{path.name}: Greek ss{number:02d} missing')
                    names.update(mapping.values())
                self.assertEqual(len(names), 2121)
                glyphsets = [font.getGlyphSet(location=location) for location in (
                    {'wght': 400, 'wdth': 100, 'GRAD': 0},
                    {'wght': 900, 'wdth': 100, 'GRAD': 0},
                    {'wght': 400, 'wdth': 62.5, 'GRAD': 0},
                    {'wght': 400, 'wdth': 100, 'GRAD': 150},
                )]
                unchanged = {'weight': [], 'width': [], 'grade': []}
                moved_by_grade = []
                for name in sorted(names):
                    areas = []
                    for glyphset in glyphsets:
                        pen = AreaPen(glyphset)
                        glyphset[name].draw(pen)
                        areas.append(pen.value)
                    for index, axis in enumerate(unchanged, 1):
                        if abs(areas[index] - areas[0]) < 1:
                            unchanged[axis].append(name)
                    if abs(glyphsets[3][name].width - glyphsets[0][name].width) > .01:
                        moved_by_grade.append(name)
                with self.subTest(font=path.name):
                    self.assertEqual(unchanged, {'weight': [], 'width': [], 'grade': []})
                    self.assertEqual(moved_by_grade, [])


if __name__ == '__main__':
    unittest.main()
