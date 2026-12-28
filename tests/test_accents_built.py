"""Check the cedilla, Vietnamese hook and Devanagari marks in context."""

import os
from pathlib import Path
import sys
import unittest

from fontTools.pens.transformPen import TransformPen
import numpy as np
import pathops
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get('ANODYNE_FONTS', ROOT / 'fonts'))
sys.path.insert(0, str(ROOT / 'sources'))
from build import VF
from check import shape
from lowercase import Outline, sections
from review import SAMPLES


def samples():
    for italic in (False, True):
        path = FONTS / 'variable' / VF[italic]
        font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        for location in SAMPLES:
            font.set_variations(dict(zip(('wght', 'wdth', 'GRAD', 'opsz'), location)))
            yield font, italic, location


def outlines(font, glyph):
    pen = Outline()
    font.draw_glyph_with_pen(font.get_glyph_from_name(glyph), pen)
    return pen.loops


def positioned_paths(font, word):
    x = 0
    paths = []
    for gid, advance, dx, dy in shape(font, word):
        outline = pathops.Path()
        pen = TransformPen(outline.getPen(), (1, 0, 0, 1, x + dx, dy))
        font.draw_glyph_with_pen(gid, pen)
        paths.append(outline)
        x += advance
    return paths


@unittest.skipUnless((FONTS / 'variable' / VF[False]).is_file(), 'Run make build first')
class AccentTests(unittest.TestCase):
    def test_light_cedilla_matches_the_stem(self):
        for font, italic, location in samples():
            if location[0] > 250:
                continue
            with self.subTest(italic=italic, location=location):
                # Swap x and y to take horizontal cuts through the side of
                # small-cap C and the return of its attached cedilla.
                loops = [p[:, ::-1] for p in outlines(font, 'ccedilla.sc')]
                stem = sections(loops, 235, 0)[-1].thickness
                turn = sections(loops, -146, 0)[-1].thickness
                self.assertGreater(turn, 0.75 * stem)
                self.assertLess(turn, 1.25 * stem)

    def test_nukta_clears_the_vowel(self):
        for font, italic, location in samples():
            for word in ('क़ु', 'क़ू', 'क़ॗ', 'ज़ु', 'च़ु', 'बंदूक़'):
                with self.subTest(italic=italic, location=location, word=word):
                    paths = positioned_paths(font, word)
                    # In बंदूक़ the vowel sign belongs to the previous
                    # syllable. In च़ु the dot is a separate glyph.
                    if word == 'च़ु':
                        dot, vowel = paths[-2:]
                    else:
                        base, vowel = paths[-2:][::-1] if word == 'बंदूक़' else paths
                        base.simplify()
                        body, dot = sorted(base.contours, key=lambda p: p.area, reverse=True)
                        self.assertGreater(body.area, dot.area)
                    self.assertGreater(dot.area, 0)
                    self.assertGreater(vowel.area, 0)
                    contact = pathops.op(dot, vowel, pathops.PathOp.INTERSECTION)
                    self.assertAlmostEqual(contact.area, 0, places=2)

    def test_short_u_joins_the_upright_once(self):
        for font, italic, location in samples():
            for word in ('झु', 'ॹु'):
                with self.subTest(italic=italic, location=location, word=word):
                    base, vowel = positioned_paths(font, word)
                    contact = pathops.op(base, vowel, pathops.PathOp.INTERSECTION)
                    # Attach to the upright at the baseline. The free tip
                    # must clear the diagonal descending to its left.
                    self.assertGreater(contact.area, 0)
                    self.assertEqual(len(list(contact.contours)), 1)
                    self.assertGreaterEqual(contact.bounds[1], -1)

    def test_vietnamese_hook_has_one_inner_arch(self):
        hooks = ('hookabovecomb', 'mark.0309.nar', 'tone.0302.0309', 'tone.0306.0309')
        for font, italic, location in samples():
            for glyph in hooks:
                with self.subTest(italic=italic, location=location, glyph=glyph):
                    # The hook is the upper contour in both stacked forms.
                    # From its flat foot the inside edge rises and falls once.
                    hook = max(outlines(font, glyph), key=lambda p: p[:, 1].max())
                    y = hook[:, 1]
                    inside = y[y.argmin():]
                    left = np.maximum.accumulate(inside)
                    right = np.maximum.accumulate(inside[::-1])[::-1]
                    # Two peaks with a dip between them create white spikes.
                    dip = np.minimum(left, right) - inside
                    self.assertLessEqual(dip.max(), 1.0)


if __name__ == '__main__':
    unittest.main()
