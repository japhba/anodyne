"""Combining Cyrillic letters, abbreviation marks and numeral enclosures.

All are marks with zero advance. Put ABOVE in the normal top and stacking
classes. The five ENCLOSING marks instead attach at the centre of the base.
"""

from functools import lru_cache

from drawing import Box, bounds, transform
from geom import Glyph
from proportions import colour


ENCLOSING = "҈҉꙰꙱꙲"
SIGNS = "҃҄҅҆҇꙯꙼꙽"
LETTERS = "ⷠⷡⷢⷣⷤⷥⷦⷧⷨⷩⷪⷫⷬⷭⷮⷯⷰⷱⷲⷳⷴⷵⷶⷷⷸⷹⷺⷻⷼⷽⷾⷿꙴꙵꙶꙷꙸꙹꙺꙻꚞꚟ"
ABOVE = "".join(sorted(SIGNS + LETTERS))
CHARS = "".join(sorted(ABOVE + ENCLOSING))

# Ink widths at text Regular. The italic cursive has its own widths
# wherever the number or orientation of the strokes changes.
WIDTH = dict(
    zip(
        LETTERS,
        (
            220,
            207,
            159,
            263,
            337,
            194,
            214,
            218,
            282,
            213,
            227,
            211,
            221,
            193,
            205,
            217,
            242,
            205,
            314,
            349,
            229,
            361,
            211,
            208,
            222,
            206,
            247,
            308,
            318,
            261,
            296,
            366,
            201,
            231,
            137,
            232,
            273,
            297,
            203,
            334,
            289,
            297,
        ),
        strict=True,
    )
)
CURSIVE = {
    "ⷡ": 209,
    "ⷢ": 189,
    "ⷣ": 212,
    "ⷤ": 359,
    "ⷧ": 236,
    "ⷫ": 218,
    "ⷮ": 321,
    "ⷰ": 249,
    "ⷲ": 324,
    "ⷳ": 359,
    "ⷵ": 429,
}
WIDTH.update(dict(zip(SIGNS, (357, 366, 119, 119, 379, 492, 337, 221), strict=True)))


@lru_cache(maxsize=216)
def _pen(master, level):
    i, v, h, xh, _, _, dark, over, _, optical, grade = colour(master, "text", level)
    width = (0.935, 1, 1.088, 1.153)[i] * (0.863 if master[1] == 62.5 else 1)
    width *= 1 + 0.031 * optical + 0.028 * level
    # Keep a viable nib in Thin. At Black avoid using all the available
    # gain in the stems. The short bars need more air around them.
    stem = 12.5 + 0.343 * v
    bar = 10 + 0.294 * h
    body = 214 + 4 * optical + 5 * level + (0, 0, 3, 7)[i]
    # The smallest changes at the ends of the grade axis would vanish
    # after rounding opposite contours to the integer TrueType grid.
    # Make use of the side room within a mark's zero advance.
    nudge = -1 if i == 0 and grade < 0 else 1 if i == 3 and grade > 0 else 0
    extra = 0.177 * grade + (3.4 if nudge < 0 else 5.2) * nudge
    return width, extra, stem + 0.91 * nudge, bar + 0.62 * nudge, body + nudge, dark, xh, over


def draw(char, master, level=0, italic=False):
    """Draw one unattached combining mark at a master."""
    scale, extra, v, h, t, dark, xh, over = _pen(master, level)
    if char in ENCLOSING:
        from titlo_enclosing import surround

        cs = surround(char, scale, v, h, t, dark)
    else:
        nominal = CURSIVE.get(char, WIDTH[char]) if italic else WIDTH[char]
        w = nominal * scale + extra
        b = Box(w, 0, w, v, h, t, t, -0.356 * t, 4.2 - 0.84 * dark, dark, italic=italic)
        if char in SIGNS:
            from titlo_signs import sign

            cs = sign(char, b)
        else:
            from titlo_letters import miniature

            cs = miniature(char, b)
    lo, bot, hi, top = bounds(cs)
    mid = 0.5 * (bot + top)
    if italic:
        cs = transform(cs, xy=0.21256, x=-mid * 0.21256)
        lo, _, hi, _ = bounds(cs)
    dy = 0.5 * xh - mid if char in ENCLOSING else xh + over + 47 - bot
    return Glyph(char, 0, transform(cs, x=-0.5 * (lo + hi), y=dy))
