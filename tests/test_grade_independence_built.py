"""Verify grade-independent advances throughout the variation stores.

The marks should follow the moving ink. Their anchors and offsets may vary
even while the widths and horizontal pair adjustments have to remain fixed.
"""

import os
from pathlib import Path
import unittest

from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))


def grade_items(store, axis):
    """Variation indices with nonzero deltas supported by the grade axis."""
    regions = {
        i
        for i, region in enumerate(store.VarRegionList.Region)
        if region.VarRegionAxis[axis].PeakCoord
    }
    result = set()
    for outer, data in enumerate(store.VarData):
        columns = [i for i, index in enumerate(data.VarRegionIndex) if index in regions]
        if columns:
            result.update(
                outer << 16 | j
                for j, deltas in enumerate(data.Item)
                if any(deltas[i] for i in columns)
            )
    return result


def adjustments(lookup):
    """Include nested positioning regardless of the script or feature."""
    for wrapper in lookup.SubTable:
        sub = getattr(wrapper, 'ExtSubTable', wrapper)
        if sub.LookupType == 1:
            yield from [sub.Value] if sub.Format == 1 else sub.Value
        elif sub.LookupType == 2:
            if sub.Format == 1:
                rows = (s.PairValueRecord for s in sub.PairSet)
            elif sub.Format == 2:
                rows = (r.Class2Record for r in sub.Class1Record)
            else:
                raise ValueError(f'Unrecognized PairPos format {sub.Format}')
            for row in rows:
                for record in row:
                    yield record.Value1
                    yield record.Value2


class GradeIndependence(unittest.TestCase):
    def test_all_advances_and_kerning(self):
        paths = list((FONTS / 'variable').glob('*.ttf'))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(font=path.name), TTFont(path, lazy=True) as font:
                axis = [a.axisTag for a in font['fvar'].axes].index('GRAD')
                hvar = font['HVAR'].table
                widths = (
                    hvar.AdvWidthMap.mapping.values()
                    if hvar.AdvWidthMap
                    else range(len(font.getGlyphOrder()))
                )
                self.assertFalse(grade_items(hvar.VarStore, axis).intersection(widths))
                for tag in ('GSUB', 'GPOS'):
                    variants = getattr(font[tag].table, 'FeatureVariations', None)
                    if variants:
                        for rec in variants.FeatureVariationRecord:
                            for test in rec.ConditionSet.ConditionTable:
                                self.assertNotEqual(test.AxisIndex, axis)
                depends = grade_items(font['GDEF'].table.VarStore, axis)
                self.assertTrue(depends, 'Expected grade-specific positioning for marks')
                seen = set()
                for i, lookup in enumerate(font['GPOS'].table.LookupList.Lookup):
                    for value in adjustments(lookup):
                        device = getattr(value, 'XAdvDevice', None)
                        if device and device.DeltaFormat == 0x8000:
                            index = device.StartSize << 16 | device.EndSize
                            if index in depends:
                                self.fail(f'Grade changes the advance in lookup {i}, index {index}')
                            seen.add(index)
                self.assertTrue(seen, 'Expected variable pair adjustments')


if __name__ == '__main__':
    unittest.main()
