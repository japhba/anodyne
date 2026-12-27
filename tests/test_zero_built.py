"""Check the final zero, figure styles and both mathematical index sizes.

The native Noto comparisons in test_zero exercise the bootstrap. The final
four-axis figures use their own compatible drawings in both slants.
"""

from itertools import product
import os
from pathlib import Path
import sys
import unittest

import numpy as np
import pathops
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
from review import AXES, SAMPLES, measure
from verify_pairs import spans

FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
DIGITS = 'zero one two three four five six seven eight nine'.split()
STYLES = (
    ({}, ''),
    ({'onum': 1}, '.tosf'),
    ({'pnum': 1}, '.lf'),
    ({'onum': 1, 'pnum': 1}, '.osf'),
)
ZERO_STYLES = (*STYLES, ({'case': 1}, '.lf'))


def run(font, text, **features):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, features)
    return tuple((g.codepoint, p.x_advance) for g, p in zip(b.glyph_infos, b.glyph_positions))


def open_font(path):
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))


class ReleasedZeroTests(unittest.TestCase):
    def assert_choices(self, font, location):
        for (options, suffix), level in product(ZERO_STYLES, range(3)):
            tag = f'.ssty{level}' if level else ''
            features = dict(options, ssty=level)
            for c, base in (('0', 'zero' + suffix), ('𝟢', 'u1D7E2')):
                key = (location, c, features)
                (regular,) = run(font, c, **features)
                (slashed,) = run(font, c, **features, zero=1)
                self.assertEqual(font.glyph_to_string(regular[0]), base + tag, key)
                self.assertEqual(font.glyph_to_string(slashed[0]), base + '.slash' + tag, key)
                self.assertEqual(regular[1], slashed[1], key)
                open_shape = measure(font, regular[0])
                slash_shape = measure(font, slashed[0])
                self.assertEqual(open_shape[6:8], [1, 1], key)
                self.assertEqual(slash_shape[6:8], [1, 2], key)
                self.assertGreater(slash_shape[5], open_shape[5], key)
        for level in range(3):
            (mono,) = run(font, '𝟶', ssty=level)
            self.assertEqual(measure(font, mono[0])[6:8], [2, 1], location)
            self.assertEqual((mono,), run(font, '𝟶', zero=1, ssty=level), location)

    def test_variable_zero_and_index_widths(self):
        paths = sorted((FONTS / 'variable').glob('*.ttf'))
        self.assertEqual(len(paths), 2)
        for path in paths:
            font = open_font(path)
            for point in SAMPLES:
                font.set_variations(dict(zip(AXES, point)))
                self.assert_choices(font, (path.name, point))

    def test_named_static_faces_keep_the_figure_choices(self):
        for name in ('Regular', 'Italic', 'Bold', 'BoldItalic'):
            font = open_font(FONTS / 'static' / f'Anodyne-{name}.ttf')
            self.assert_choices(font, name)
            self.assertEqual(run(font, '0\ufe00'), run(font, '0', zero=1), name)

    def assert_columns(self, font, location):
        digits = '0123456789'
        pairs = ''.join(a + b for a in digits for b in digits)
        cells = {}
        for (options, suffix), level in product(STYLES, range(3)):
            tag = f'.ssty{level}' if level else ''
            features = dict(options, ssty=level)
            context = (location, features)
            shaped = run(font, digits, **features)
            names = [font.glyph_to_string(gid) for gid, width in shaped]
            self.assertEqual(names, [base + suffix + tag for base in DIGITS], context)
            widths = {width for gid, width in shaped}
            if options.get('pnum'):
                self.assertGreater(len(widths), 1, context)
                continue
            # A printed column can mix lining and oldstyle values. Check
            # all ordered neighbours so pair positioning cannot move a place.
            cell = cells.setdefault(level, shaped[0][1])
            self.assertEqual(widths, {cell}, context)
            for slashed in (0, 1):
                line = run(font, pairs, zero=slashed, **features)
                self.assertEqual(len(line), len(pairs), context)
                self.assertEqual({width for _, width in line}, {cell}, context)
            if not level:
                spaces = run(font, '0\u2007‒', **features)
                self.assertEqual([width for _, width in spaces], [cell] * 3, context)
        return cells

    def test_all_ten_digits_follow_the_selected_index_size(self):
        paths = sorted((FONTS / 'variable').glob('*.ttf'))
        self.assertEqual(len(paths), 2)
        fonts = [open_font(path) for path in paths]
        for point in SAMPLES:
            widths = []
            for path, font in zip(paths, fonts, strict=True):
                font.set_variations(dict(zip(AXES, point)))
                widths.append(self.assert_columns(font, (path.name, point)))
            self.assertEqual(widths[0], widths[1], point)

    def test_tabular_signs_and_spaces(self):
        chars = '0123456789\u2007#‒$¢£¤¥₣₤₸₺₽₹€'
        pairs = ''.join(a + b for a in chars for b in chars)
        paths = sorted((FONTS / 'variable').glob('*.ttf'))
        self.assertEqual(len(paths), 2)
        for path in paths:
            font = open_font(path)
            for point in SAMPLES:
                font.set_variations(dict(zip(AXES, point)))
                for level in range(3):
                    tag = f'.ssty{level}' if level else ''
                    shapes = {}
                    for old, slash in product((0, 1), repeat=2):
                        features = dict(onum=old, ssty=level, zero=slash)
                        context = (path.name, point, features)
                        ((zero, cell),) = run(font, '0', **features)
                        line = run(font, pairs, **features)
                        self.assertEqual(len(line), len(pairs), context)
                        self.assertEqual({width for _, width in line}, {cell}, context)
                        (blank, width), (space, dot), period = run(
                            font, '\u2007\u2008.', kern=0, **features
                        )
                        name = 'uni2007' + ('.tosf' if old else '') + tag
                        self.assertEqual(font.glyph_to_string(blank), name, context)
                        self.assertEqual(font.glyph_to_string(space), 'uni2008' + tag, context)
                        self.assertEqual((width, dot), (cell, period[1]), context)
                        for gid, _ in run(font, chars, **features):
                            if gid != blank and gid not in shapes:
                                shape = pathops.Path()
                                font.draw_glyph_with_pen(gid, shape.getPen())
                                shapes[gid] = shape
                    # Include mixed oldstyle, lining and slashed digits. A
                    # fixed advance still needs positive space at every height.
                    self.assertEqual(len(shapes), 36, context)
                    lo, hi = spans(list(shapes.values()))
                    gaps = cell + (lo[None, :, :] - hi[:, None, :]).min(axis=2)
                    i, j = np.unravel_index(gaps.argmin(), gaps.shape)
                    pair = [font.glyph_to_string(list(shapes)[k]) for k in (i, j)]
                    self.assertGreater(gaps[i, j], 0, (path.name, point, level, pair))

    def test_named_static_columns(self):
        for name in ('Regular', 'Italic', 'Bold', 'BoldItalic'):
            font = open_font(FONTS / 'static' / f'Anodyne-{name}.ttf')
            self.assert_columns(font, name)


if __name__ == '__main__':
    unittest.main()
