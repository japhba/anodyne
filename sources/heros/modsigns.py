"""Spacing phonetic marks and the two- and three-level tone ligatures."""

from functools import lru_cache
from itertools import product
from math import radians, tan

from drawing import Box, bounds, transform
from geom import Glyph
from proportions import colour


CHARS = "ʺʻʼʽˀˁˈˌˍˎˏːˑ˒˓˔˕˖˗˟˥˦˧˨˩˪˫ˬ˭ˮ˳˴˵˶˷˸˹˺˻˼˽˾꜀꜁꜂꜃꜄꜅꜆꜇꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖ꜗꜘꜙꜚꜝꜞꜟ꜠꜡꭛꭪꭫"
BARS = "˥˦˧˨˩"
UPRIGHT = "˪˫˹˺˻˼˽˾꜀꜁꜂꜃꜄꜅꜆꜇ꜗꜘꜙꜚ꜠꜡"
SLANT = tan(radians(12))


def _name(chars):
    return "uni" + "".join(f"{ord(c):04X}" for c in chars)


_TACKS = {"꭪": "lefttackmod", "꭫": "righttackmod"}
ENCODED = {_TACKS.get(c, _name(c)): (c, 0) for c in CHARS}
SCRIPTS = {_name(c) + f".ssty{k}": (c, k) for c in "˔˕" for k in (1, 2)}
LIGATURES = {
    _name(cs): tuple(4 - BARS.index(c) for c in cs)
    for n in (2, 3)
    for cs in product(BARS, repeat=n)
    if len(set(cs)) > 1
}
LEVELS = {_name(c): (4 - i % 5,) for i, c in enumerate(BARS + "꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖")}
NAMES = (*ENCODED, *LIGATURES, *SCRIPTS)

# Regular advance, Regular ink span, extra room at Black.
_CELLS = (
    ("ˀˁ", 310, 239, 79),
    ("ˈˌ", 180, 77, 102),
    ("ˍ", 338, 264, 42),
    ("ˎˏ˴", 278, 184, 82),
    ("˵˶", 436, 348, 119),
    ("ːˑ", 308, 177, 80),
    ("˒˓", 382, 281, 87),
    ("˔˕꭪꭫", 278, 205, 87),
    ("˖˗", 295, 218, 74),
    ("˟", 293, 214, 87),
    ("˪˫", 375, 262, 78),
    ("ˬ", 347, 271, 65),
    ("˭", 414, 324, 76),
    ("˳", 324, 225, 77),
    ("˷", 391, 306, 73),
    ("˹˺˻˼", 295, 206, 80),
    ("˽˾", 510, 420, 63),
    ("꜀꜁꜂꜃꜄꜅꜆꜇", 357, 267, 89),
    ("ꜗ", 316, 223, 123),
    ("ꜘ", 372, 273, 131),
    ("ꜙ", 350, 258, 81),
    ("ꜚ", 351, 256, 86),
    ("ꜝꜞꜟ", 241, 134, 83),
    ("꜠꜡", 447, 351, 97),
    ("꭛", 461, 314, 106),
)
FIT = {c: (w, a, g) for chars, w, a, g in _CELLS for c in chars}


@lru_cache(maxsize=216)
def _ink(master, level):
    i, v, h, xh, cap, desc, dark, over, _, optical, grade = colour(master, "text", level)
    # Scale the short strokes independently of the face's long uprights.
    # The extra grade room leaves distinct tips after integer rounding.
    head = -1 if i == 0 and grade < 0 else 1 if i == 3 and grade > 0 else 0
    stem = 12.4 + 0.658 * v + 0.88 * head
    bar = 10.1 + 0.73 * h + 0.65 * head
    gain = 0.258 * grade + 1.86 * head
    return i, stem, bar, xh, cap, desc, dark, over, optical, gain


def _frame(c, master, level, italic):
    i, v, h, xh, cap, desc, dark, over, op, gain = _ink(master, level)
    regular, span, extra = FIT[c]
    growth = extra * (-0.194, 0, 0.674, 1)[i]
    scale = (0.829 if master[1] == 62.5 else 1) * (1 + 0.031 * op + 0.037 * level)
    track = 17 * op
    if c in "˽˾˳꜀꜁꜂꜃꜄꜅꜆꜇":
        # At display sizes the low line can face a projecting descender.
        track = max(0, track)
    advance = round((regular + growth) * scale + track + (0, 49, 81)[level])
    ink = (span + 0.822 * growth) * scale + gain + (0, 24, 36)[level]
    if italic:
        # A low accent can face the returning leg of j. Reserve room
        # on both sides for that leg and for high projecting terminals.
        if c in "꜀꜁꜂꜃꜄꜅꜆꜇":
            advance += 85
        elif c in "˽˾˳":
            advance += 46
        elif c in "ˌˍˎˏ˷":
            advance += 26
        elif c in "ˀˁ":
            advance += 16
        elif c in UPRIGHT:
            advance += 36 if c in "ꜗꜘꜙꜚ꜠˹˺" else 21
    l = 0.5 * (advance - ink)
    return Box(advance, l, advance - l, v, h, xh, cap, desc, over, dark, italic=italic)


def _shared(c, master, italic):
    import punctuation

    if c == "ʺ":
        from historicalgreek import draw as prime

        g = prime("ʹ", master, 0, italic)
        gap = round(0.742 * g.width)
        extra = 12 if italic else 0
        both = g.contours + transform(g.contours, x=gap)
        return Glyph(c, g.width + gap + extra, transform(both, x=extra))
    base = {"ʻ": "‘", "ʼ": "’", "ʽ": "‛", "ˮ": "”", "˸": ":"}[c]
    g = punctuation.draw(base, master, 0, italic)
    if c == "˸":
        _, _, _, top = bounds(g.contours)
        delta = (729 if master[1] == 100 else 722) - top + 6
        g.contours = transform(g.contours, y=delta, x=0.48 * SLANT * delta if italic else 0)
    return Glyph(c, g.width, g.contours)


def draw(name, master, italic=False):
    """Draw by full glyph name, including any suffix."""
    if name in LIGATURES or name in LEVELS:
        from modsigns_tones import tone

        levels = LIGATURES.get(name) or LEVELS[name]
        c = ENCODED[name][0] if name in ENCODED else ""
        return Glyph(name, *tone(c, levels, master, italic))
    c, level = SCRIPTS[name] if name in SCRIPTS else ENCODED[name]
    if c in "ʺʻʼʽˮ˸":
        g = _shared(c, master, italic)
        return Glyph(name, g.width, g.contours)
    b = _frame(c, master, level, italic)
    if c in UPRIGHT:
        from modsigns_tones import symbol

        cs = symbol(c, b)
        if italic:
            # Keep the pitch reference vertical but align its middle with
            # the neighboring letters at the actual height of the sign.
            _, lo, _, hi = bounds(cs)
            cs = transform(cs, x=SLANT * (0.5 * (lo + hi) - 236))
    else:
        from modsigns_marks import mark

        cs = mark(c, b)
        if italic:
            # Follow the normal text slope. Recenter high and low marks
            # partway toward the middle of their individual advances.
            _, lo, _, hi = bounds(cs)
            center = 0.5 * hi if c == "ˑ" else 0.5 * (lo + hi)
            pivot = 236 + 0.15 * (center - 236)
            cs = transform(cs, xy=SLANT, x=-SLANT * pivot)
    return Glyph(name, b.w, cs)
