"""Reproducible checks of ink changes between the master drawings."""

from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np
import uharfbuzz as hb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
from catalog import extrema, finding_locations, focus
from interpolation import locations, problems
from review import AXES, FIELDS, GRID, SAMPLES, THRESHOLD, changes_in_ink, measure, retry_simplify


class OutlineReviewTests(unittest.TestCase):
    def test_near_tangent_in_earlier_fraktur(self):
        path = Path(__file__).resolve().parents[1] / 'review/0.700/Anodyne-Roman.ttf.bin'
        font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        font.set_variations(dict(zip(AXES, (700, 62.5, 0, 72))))
        gid = font.glyph_from_string('u1D525.ssty1')
        # A failed union used to look like a lost component at this master.
        result = retry_simplify(font, gid)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result.area, 161065.0, delta=0.1)
        fields = dict(zip(FIELDS, measure(font, gid), strict=True))
        self.assertEqual(fields['error'], 0)
        self.assertEqual((fields['islands'], fields['counters']), (1, 1))
        self.assertAlmostEqual(fields['min_hole'], 18009.54, delta=0.1)

    def test_accented_greek_alternates_are_searchable(self):
        names = {'iotadieresistonos': 'ΐ'}
        letter = {'char': 'ι'}
        composite = {'root': 'ι'}
        for name in (
            'iotadieresistonos',
            'uni0390.anodyne.grk.fraktur',
            'uni0390.anodyne.grk.script.ssty2',
        ):
            self.assertEqual(focus(name, letter, composite, names), 'ΐ')
        name = 'uni03B9030403140301.anodyne.grk.script.ssty1'
        self.assertEqual(focus(name, letter, composite, names), 'ῑ̔́')

    def test_interior_locations(self):
        points = locations()
        self.assertEqual(len(set(points)), 378)
        self.assertEqual(points, locations())
        self.assertFalse(set(points).intersection(SAMPLES))
        self.assertIn((900, 87.5, 150, 14), points)
        self.assertIn((400, 100, -100, 10), points)
        for ranges in product(
            ((100, 400), (400, 700), (700, 900)),
            ((62.5, 100),),
            ((-100, 0), (0, 150)),
            ((6, 14), (14, 72)),
        ):
            inside = [p for p in points if all(a < v < b for v, (a, b) in zip(p, ranges))]
            self.assertEqual(len(inside), 10)

    def test_extreme_locations_use_unrounded_measurements(self):
        data = {
            'min_blob': [36.1, 21.3, 21.2, 0],
            'min_hole': [0, 0, 0, 0],
            'ink': [155, 204, 530, 155],
            'advance': [250, 300, 310, 240],
            'xmin': [-6, -7, -4, 12],
            'xmax': [217, 240, 235, 239],
        }
        where = extrema({key: np.array([values]) for key, values in data.items()}, 0)
        self.assertEqual(
            where,
            dict(
                minIslandAt=2,
                minCounterAt='',
                minInkAt=0,
                maxInkAt=2,
                minLSBAt=1,
                minRSBAt=3,
            ),
        )

    def test_previous_findings_follow_the_order_in_the_row(self):
        data = {
            'islands': np.array([[2, 1, 2, 3, 1, 2]]),
            'counters': np.array([[1, 1, 1, 0, 0, 2]]),
            'cw': np.array([[2, 1, 2, 2, 2, 1]]),
            'error': np.array([[0, 0, 0, 0, 1, 0]]),
        }
        flags = 'outline arithmetic, islands separate, islands merge, counter closes, extra counter, winding changes'
        self.assertEqual(
            finding_locations(data, 0, flags),
            dict(firstAt='4 3 1 3 5 1', occurrences='1 1 2 2 1 2'),
        )
        self.assertEqual(finding_locations(data, 0, ''), dict(firstAt='', occurrences=''))
        data['counters'][:] = 1
        with self.assertRaisesRegex(ValueError, 'No location'):
            finding_locations(data, 0, 'counter closes')

    def test_interior_issues(self):
        base = np.zeros((8, len(FIELDS)))
        sample = base.copy()
        for i, (field, value) in enumerate(
            (
                ('min_blob', 0.0001),
                ('min_hole', THRESHOLD),
                ('ink', 1),
                ('counters', 1),
                ('islands', 1),
                ('cw', 1),
                ('error', 1),
                ('min_blob', THRESHOLD + 0.01),
            )
        ):
            sample[i, FIELDS.index(field)] = value
        self.assertEqual(
            list(problems(base, sample)),
            [
                (0, ['small island']),
                (1, ['small counter']),
                (2, ['empty status']),
                (3, ['counters']),
                (4, ['islands']),
                (5, ['winding']),
                (6, ['outline arithmetic']),
            ],
        )
        self.assertEqual(list(problems(base, base)), [])

    def test_direction_of_ink_change(self):
        # Optical size is the one axis that runs from darker to lighter.
        area = np.array([w + d + g - o for w, d, g, o in GRID])
        changes = changes_in_ink(np.stack([area, np.ones_like(area), -area]))
        for tag, step in zip(('wght', 'wdth', 'GRAD', 'opsz'), (200, 37.5, 100, 8)):
            self.assertEqual(changes[tag][0], step)
            self.assertEqual(changes[tag][1], 0)
            self.assertLess(changes[tag][2], 0)


if __name__ == '__main__':
    unittest.main()
