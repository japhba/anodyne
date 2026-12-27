"""Arabic-Indic and Persian figures, punctuation and mathematical signs.

Both series of figures use the same tabular cell throughout the design
space. Keep independent Unicode entries for the two and the seven even
where the shapes coincide. One, three, eight and nine also share GIDs.
"""

from dataclasses import replace
from functools import lru_cache

from geom import Glyph
from proportions import box


INDIC = "٠١٢٣٤٥٦٧٨٩"
PERSIAN = "۰۱۲۳۴۵۶۷۸۹"
CHARS = "؆؇؈؉؊،" + INDIC + "٪٫٬" + PERSIAN + "𞻰𞻱"
SIZES = {"؆": 4, "؇": 4, "𞻰": 1, "𞻱": 5}


@lru_cache(maxsize=216)
def cell(master, level):
    weight, width, _, _ = master
    b = box("0", "text", master, level)
    extra = {100: 16, 400: 16, 705: 43, 900: 51}[weight]
    advance = b.w + round(extra * (0.82 if width == 62.5 else 1))
    space = max(17, 0.31 * (b.l + b.w - b.r))
    t = b.cap - 34 + 6 * b.dark
    return replace(
        b,
        w=advance,
        l=space,
        r=advance - space,
        cap=t,
        v=(0.989 - 0.094 * b.dark) * b.v,
        h=1.026 * b.h,
        os=0.681 * b.os,
    )


def draw(char, master, level=0, size=0):
    """Return one upright drawing, including any requested MATH size."""
    if char not in CHARS or not 0 <= size <= SIZES.get(char, 0):
        raise ValueError(f"No drawing for {char!r} in size {size}")
    b = cell(master, level)
    if char in INDIC or char in PERSIAN:
        from arabicsigns_digits import digit

        return Glyph(char, b.w, digit(char, b))
    weight, wdth, _, opsz = master
    reference = cell((weight, wdth, 0, opsz), level)
    if char in "،٪٫٬؉؊":
        from arabicsigns_marks import mark

        w, contours = mark(char, b, reference)
    else:
        from arabicsigns_operators import operator

        w, contours = operator(char, b, reference, size)
    return Glyph(char, round(w), contours)
