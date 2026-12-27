"""Greek historical letters, number signs, lunate sigmas and small omega.

Use the same spacing and colour model as the modern Greek drawings. The
first item for each form below is the parent for its vertical and lateral
zones. The next two items set its own Regular advance and any extra growth
needed by the dense constructions at heavier weights.
"""

from dataclasses import replace
from math import radians, tan

from drawing import path, transform
from geom import Glyph
from proportions import SHARED, SPACING, box


CHARS = "ʹͰͱͲͳʹ͵Ͷͷͻͼͽ;Ϳ·ϏϗϘϙϚϛϞϟϠϡϷϸϺϻϼϽϾϿꭥ"
SLANT = tan(radians(12))
PUNCTUATION = {";": ";", "·": "·"}
SAME = {"Ϳ": "J", "Ϸ": "Þ", "ϸ": "þ", "ꭥ": "Ω"}
FIT = {
    "Ͱ": ("Γ", 443, 0),
    "ͱ": ("η", 372, 0),
    "Ͳ": ("T", 668, 49),
    "ͳ": ("π", 625, 42),
    "Ͷ": ("Ν", 742, 24),
    "ͷ": ("η", 638, 19),
    "Ͻ": ("C", 722, 0),
    "ͻ": ("c", 500, 0),
    "Ͼ": ("C", 743, 31),
    "ͼ": ("c", 536, 29),
    "Ͽ": ("C", 743, 31),
    "ͽ": ("c", 536, 29),
    "Ϗ": ("Κ", 673, 15),
    "ϗ": ("κ", 544, 22),
    "Ϙ": ("Ο", 732, 22),
    "ϙ": ("ο", 582, 15),
    "Ϛ": ("C", 618, 39),
    "ϛ": ("ς", 508, 31),
    "Ϟ": ("Ο", 557, 51),
    "ϟ": ("ο", 563, 8),
    "Ϡ": ("Ο", 632, 54),
    "ϡ": ("ο", 581, 12),
    "Ϻ": ("Η", 882, 11),
    "ϻ": ("η", 722, 16),
    "ϼ": ("ρ", 628, 15),
}


def _frame(char, master, level, italic, smallcaps):
    parent, regular, gain = FIT[char]
    style = "smallcaps" if smallcaps else "text"
    b = box(parent, style, master, level, italic=italic)
    weight, width, _, opsz = master
    base = SPACING[SHARED.get(parent, parent)][0]
    extra = regular - base + gain * {100: 0, 400: 0, 705: 1, 900: 1.39}[weight]
    factor = (0.82 if width == 62.5 else 1) * (0.785 if smallcaps else 1)
    factor *= {6: 1.033, 14: 1, 72: 0.982}[opsz] + (0, 0.035, 0.057)[level]
    shift = round(extra * factor)
    inset = {"Ͳ": 23, "ͳ": 29}.get(char, 0) * factor
    return replace(b, w=b.w + shift, l=b.l + inset, r=b.r + shift - inset)


def _numeral(low, master, level, italic):
    b = box("i", "text", master, level, italic=italic)
    optical = {6: 5, 14: 0, 72: -4}[master[3]]
    t = b.cap + 34 + 2 * level + optical
    z = t - (195 + 2 * level + optical)
    # Both keraiai are cut by the same tapered pen. Shift the lower one
    # to the other side of the baseline and point its broad end down.
    thick = min(0.371 * b.w + 0.338 * b.v, 19 + 0.892 * b.v)
    thick *= 0.945 if master[1] == 62.5 else 1
    thin = 0.535 * thick
    k = min(0.283 * (t - z), 0.257 * b.w)
    m = b.mid - 0.071 * thick
    a = m - 0.5 * k
    x = m + 0.5 * k
    cs = [
        path((a - 0.5 * thin, z), (x - 0.5 * thick, t), (x + 0.5 * thick, t), (a + 0.5 * thin, z))
    ]
    if low:
        cs = transform(cs, xx=-1, yy=-1, x=b.w, y=z + 32)
    if italic:
        pivot = 236 + 0.18 * ((16 - 0.5 * (t - z) if low else 0.5 * (t + z)) - 236)
        cs = transform(cs, xy=SLANT, x=-SLANT * pivot)
    return b.w, cs


def draw(char, master, level=0, italic=False, smallcaps=False):
    """Return one Greek glyph. All italic designs receive one shear."""
    if char not in CHARS:
        raise KeyError(char)
    form = char.upper() if smallcaps and char.upper() in CHARS else char
    if form in PUNCTUATION:
        import punctuation

        g = punctuation.draw(PUNCTUATION[form], master, level, italic)
        return Glyph(char, g.width, g.contours)
    if form in SAME:
        import alphabet

        style = "smallcaps" if smallcaps or form == "ꭥ" else "text"
        g = alphabet.letter(alphabet.Recipe(SAME[form], style, level=level), master, italic)
        return Glyph(char, g.width, g.contours)
    if form in "ʹʹ͵":
        return Glyph(char, *_numeral(form == "͵", master, level, italic))
    b = _frame(form, master, level, italic, smallcaps)
    if form in "ϏϗϚϛϞϟϠϡ":
        from historicalgreek_numerals import cursive

        cs = cursive(form, b)
    else:
        from historicalgreek_letters import letter

        cs = letter(form, b)
    if italic:
        cs = transform(cs, xy=SLANT, x=-SLANT * (192 if smallcaps else 236))
    return Glyph(char, b.w, cs)
