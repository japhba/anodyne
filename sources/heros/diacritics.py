"""Small letters, phonetic marks, overlays and paired combining marks.

Use the same global zones as the text accents. A routine draws one mark
in a local coordinate system, and the final pass gives it the requested
position, width treatment and, where appropriate, inclination.
"""

from functools import lru_cache

import accents
from drawing import bounds, transform
from geom import Glyph
from proportions import colour
from relations_layout import Frame


def _range(first, last):
    return ''.join(chr(i) for i in range(first, last + 1))


CHARS = (
    '\u030d\u030e\u0310\u0312'
    + _range(0x315, 0x31A)
    + _range(0x31C, 0x322)
    + _range(0x329, 0x32C)
    + '\u032f'
    + _range(0x334, 0x33E)
    + '\u0340\u0341\u0343'
    + _range(0x346, 0x34C)
    + _range(0x351, 0x353)
    + _range(0x357, 0x361)
    + _range(0x363, 0x36F)
    + _range(0x1AB0, 0x1AB2)
    + _range(0x1AB4, 0x1AC0)
    + '\u1ac5'
    + _range(0x1AC7, 0x1ACE)
    + _range(0x1DC0, 0x1DF9)
    + _range(0x1DFB, 0x1DFD)
    + '\u20d2\u20d3'
    + _range(0x20D8, 0x20DF)
    + _range(0x20E4, 0x20E9)
    + '\u20eb\u20f0'
    + _range(0xFE20, 0xFE2F)
)

# These three canonical decompositions must still match in the unlikely
# case that the shaper leaves the original scalar in the glyph stream.
EQUIVALENT = {'\u0340': '\u0300', '\u0341': '\u0301', '\u0343': '\u0313'}
LETTERS = _range(0x363, 0x36F) + '\u1abf\u1ac0\u1acc\u1acd\u1ace\u1dca' + _range(0x1DD4, 0x1DF4)
SPANNING = _range(0x35C, 0x361) + '\u1dcd\u1dfc'
LEFT_HALF = '\ufe20\ufe22\ufe24\ufe27\ufe29\ufe2b\ufe2e'
RIGHT_HALF = '\ufe21\ufe23\ufe25\ufe28\ufe2a\ufe2c\ufe2f'
OVERLAY = (
    _range(0x334, 0x338)
    + '\u1abe\u20d2\u20d3\u20d8\u20d9\u20da'
    + '\u20dd\u20de\u20df\u20e4\u20e5\u20e6\u20e7\u20eb'
)
BELOW = (
    _range(0x316, 0x319)
    + _range(0x31C, 0x322)
    + _range(0x329, 0x32C)
    + '\u032f'
    + _range(0x339, 0x33C)
    + '\u0347\u0348\u0349\u0353\u0359\u035a'
    + '\u035c\u035f'
    + _range(0x1AB5, 0x1ABA)
    + '\u1abd\u1abf\u1ac0\u1aca'
    + '\u1dc2\u1dca\u1dcf\u1dd0\u1df9\u1dfc\u1dfd\u20e8'
    + _range(0xFE27, 0xFE2D)
)
ATTACHED = '\u0321\u0322\u1ab9\u1aba\u1dd0'
UPRIGHT = '\u20d8\u20d9\u20da\u20dd\u20de\u20df\u20e4\u20e7'


class Mark:
    def __init__(self, master, level):
        self.master = master
        self.level = level
        self.f = Frame(master, level)
        i, _, _, xh, _, _, _, over, _, _, _ = colour(master, 'text', level)
        self.top = xh + over + 47
        self.scale = (0.917, 1, 1.039, 1.074)[i] * (1 - 0.141 * self.f.narrow)
        self.scale *= 1 + 0.027 * self.f.small
        self.t = 12 + 0.82 * self.f.stroke(0.77)
        self.dot = 42 + 0.81 * self.t

    def place(self, char, cs, italic):
        # The letters and the overlays have their own width fitting.
        k = 1 if char in LETTERS + OVERLAY else self.scale
        cs = transform(cs, xx=k)
        left, low, right, high = bounds(cs)
        mid = (low + high) / 2
        if char in OVERLAY:
            y = (355 if char in '\u20dd\u20de\u20df\u20e4\u20e7' else 268) - mid
        elif char in ATTACHED:
            y = (18 if char == '\u1dd0' else 36) - high
        elif char in BELOW:
            y = -51 - high
        else:
            y = self.top - low
        slope = 0.21256 if italic and char not in UPRIGHT else 0
        cs = transform(cs, x=-(left + right) / 2 - mid * slope, y=y, xy=slope)
        if slope:
            l, _, r, _ = bounds(cs)
            cs = transform(cs, x=-(l + r) / 2)
        return Glyph(char, 0, cs)


@lru_cache(maxsize=256)
def _mark(master, level):
    return Mark(master, level)


def draw(char, master, level=0, italic=False):
    if char in EQUIVALENT:
        g = accents.draw(EQUIVALENT[char], '', master, italic)
        g.name = char
        return g
    b = _mark(master, level)
    if char in LETTERS:
        from diacritics_letters import letter

        cs = letter(char, b)
    elif char in OVERLAY:
        from diacritics_overlay import overlay

        cs = overlay(char, b)
    elif char in SPANNING or ord(char) >= 0xFE20:
        from diacritics_span import spanning

        cs = spanning(char, b)
    elif ord(char) < 0x1AB0:
        from diacritics_simple import simple

        cs = simple(char, b)
    else:
        from diacritics_special import special

        cs = special(char, b)
    return b.place(char, cs, italic)
