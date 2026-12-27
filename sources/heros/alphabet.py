"""One drawing source per letter, shared by Unicode, GSUB and script sizes."""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import radians, tan
from string import ascii_letters, digits

import blackboard
import blackletter
import cyrillic
import extensions
import figures
import hellenic
import latin
import roundhand
from drawing import Glyph, clamp, oval, path, transform
from proportions import METRICS, SHARED, SPACING, box

PEN_STYLES = ('script', 'bold-script', 'chancery')
FRAKTUR = ('fraktur', 'bold-fraktur')
BOARD = ('double-struck', 'double-struck-italic')
HANDS = PEN_STYLES + FRAKTUR + BOARD + ('monospace',)
SLANT = tan(radians(12))
TEXT = (
    (set(SPACING) - set('+−=()')) | set(SHARED) | set(extensions.LIGATURES) | set(extensions.SMALL)
)
TEXT |= set('℩ⅎ⅁⅂⅃⅄℧ℲƎƧƨƜ')
# Compensations measured on the oblique. Counters stay the same height as
# in the upright. A change to these fits has no effect on the advance.
OBLIQUE = {
    'a': (-1, 8),
    'e': (0, 2),
    's': (-1, -6),
    'R': (0, -5),
    'Q': (0, -1),
    'c': (-1, 4),
    'b': (0, 3),
    'd': (2, 0),
    'f': (0, -6),
    'g': (1, 1),
    'r': (0, -3),
    'v': (-2, -2),
    'y': (0, -4),
    'α': (-1, 3),
    'λ': (0, 3),
    'σ': (0, 4),
}


@dataclass(frozen=True)
class Recipe:
    char: str
    style: str = 'text'
    variant: str = ''
    level: int = 0
    position: str = ''
    mirror: bool = False
    display: bool = False

    @property
    def tabular_figure(self):
        return self.style == 'text' and self.char.isdigit() and 'prop' not in self.variant

    def sloped(self, italic):
        if self.style.startswith('math-'):
            return self.style.endswith('italic')
        return italic and self.style in (
            'text',
            'smallcaps',
            'punctuation',
            'mark',
            'extended',
            'slavonic',
            'historicalgreek',
            'historical',
            'additional',
            'special',
            'titlo',
            'diacritics',
            'phonetics',
            'supplements',
            'separator',
        )


def redress(cs, c, b):
    if c in '⅁⅂⅄Ⅎⅎ℧℩Ɯ':
        y = b.cap if c not in 'ⅎ℩' else b.xh
        return transform(cs, xx=-1, yy=-1, x=b.l + b.r, y=y)
    if c in '⅃ƎƧƨↃↄ':
        return transform(cs, xx=-1, x=b.l + b.r)
    return cs


def crossed_h(b):
    # The reduced Planck constant has its own bar cut, clear of the arch.
    body = replace(b, l=b.l + 0.117 * b.span, xh=min(b.xh, b.cap - 197))
    cs = latin.small('h', body)
    low = b.variant == 'lowbar'
    top = body.cap
    y = body.xh * 0.561 if low else (top + body.xh) * 0.50
    thick = min(0.811 * b.h, 89)
    u = b.l + 0.558 * b.span
    d = 0.027 * top
    if low:
        u = b.l + 0.423 * b.span
        d *= 0.675
    return cs + [
        path(
            (b.l, y - 0.5 * thick - d),
            (b.l, y + 0.5 * thick - d),
            (u, y + 0.5 * thick + d),
            (u, y - 0.5 * thick + d),
        )
    ]


def letter(spec, master, italic):
    c = spec.char
    level, style, variant = spec.level, spec.style, spec.variant
    slope = spec.sloped(italic)
    if c in extensions.SMALL:
        # The IPA near-close vowel ɪ needs both slabs. Without them it
        # can be mistaken for a dotless ı in running transcriptions.
        if c == 'ɪ':
            variant = 'serif'
        c = extensions.SMALL[c]
        style = 'smallcaps'
    if c in extensions.LIGATURES:
        chars = extensions.LIGATURES[c]
        frames = [
            box(ch, style, master, level, variant if j == 0 else '', slope)
            for j, ch in enumerate(chars)
        ]
        width, cs = extensions.ligature(chars, frames, variant)
        b = frames[0]
    else:
        if c in 'ıȷ':
            variant = 'dotless'
        base = {'℩': 'ι', 'ℏ': 'ħ', 'ℹ': 'i'}.get(c, c)
        if variant == 'serbian':
            base = {'г': 'i', 'д': 'g', 'п': 'u', 'т': 'm'}.get(c, c)
        b = box(base, style, master, level, variant, slope)
        key = SHARED.get(base, base)
        variable_italic = style in ('math-italic', 'math-bolditalic')
        if variable_italic and key == 'a':
            b = replace(b, l=b.l - 1, r=b.r - 20)
        elif variable_italic and key == 'f':
            width = b.w + (77 if master[1] == 100 else 67)
            b = replace(b, w=width, r=width - 12, l=b.l + 13)
        elif slope and key in OBLIQUE and not (variable_italic and key == 'α'):
            x, y = OBLIQUE[key]
            b = replace(b, l=b.l + x, r=b.r + y)
        if slope and style == 'smallcaps' and key in 'YWTŦ' and master[1] == 62.5:
            # Leave room for an adjacent ascending stroke, especially v.
            width_gain = 5 if master[3] == 72 else 3
            b = replace(b, w=b.w + width_gain)
        width = b.w
        if key == 'l' and spec.position in ('sups', 'subs') and master[0] == 100:
            # Give the short straight stem a full unit of grade after
            # reduction to the modifier size and rounding to the grid.
            b = replace(b, v=b.v + min(master[2], 0) * 0.014)
        if key == 'j' and spec.position in ('sups', 'subs') and master[1] == 62.5:
            # Keep air under the short return in the narrower modifier.
            b = replace(b, v=b.v * 0.967)
        if variant == 'serbian':
            cs = cyrillic.serbian(c, b)
        elif c == 'ℏ':
            cs = crossed_h(b)
        elif c == 'ℹ':
            b = box('I', style, master, level, 'serif')
            b = replace(b, mono=True)
            width = b.w
            cs = latin.small('i', b)
        elif variable_italic and key == 'a':
            cs = latin.bowl_and_stem(b, right=True)
        elif variable_italic and key == 'f':
            cs = latin.math_f(b)
        elif variable_italic and key == 'α':
            cs = hellenic.math_alpha(b)
        elif key in ascii_letters:
            cs = latin.capital(key, b) if key.isupper() else latin.small(key, b)
        elif key in digits:
            cs = figures.digit(key, b, variant.startswith('old'), 'slash' in variant)
        elif key in '+−=()':
            cs = extensions.raised_symbol(key, b)
        elif key in METRICS:
            cs = extensions.extension(key, b)
        elif key in 'ҒғҖҗҘҙҚқҢңҪҫҬҭҲҳҶҷ':
            cs = cyrillic.extended(key, b)
        elif key in '∇∂' or 0x370 <= ord(key) < 0x400:
            cs = hellenic.greek(key, b)
        else:
            cs = cyrillic.cyrillic(key, b)
        cs = redress(cs, c, b)
    # Shear in design coordinates. Condensation must not change the angle.
    if slope:
        pivot = 236 if style != 'smallcaps' else 192
        cs = transform(cs, xy=SLANT, x=-SLANT * pivot)
    g = Glyph(c, width, cs)
    if c in 'ijϳіј' and variant != 'dotless' and len(cs) > 1:
        g.dots.add(len(cs) - 1)
    return g


def reduced(g, position, italic):
    # Give script-size signs breathing room around fraction slashes. The
    # reduction includes an optical gain, supplied by the script-size frame.
    y0 = {'numr': 321, 'dnom': 0, 'sups': 369, 'subs': -151, 'ord': 354}[position]
    if position in ('numr', 'dnom'):
        sx, sy = 0.624, 0.562
    elif position == 'ord':
        sx, sy = 0.632, 0.638
    else:
        sx, sy = 0.619, 0.56
    # The oblique's stem has already moved around the text pivot. Bring
    # the small stem back onto the same slant line at its new height.
    offset = 0
    if italic:
        offset = {'sups': 56, 'ord': 56, 'subs': -55, 'numr': 43, 'dnom': -42}.get(position, 0)
    g.contours = transform(g.contours, xx=sx, yy=sy, x=offset, y=y0)
    g.width = round(g.width * sx) + (
        22 if position == 'subs' and (italic or g.name not in digits) else 0
    )
    return g


def draw(spec, master, italic=False):
    """Return a fresh compatible cubic master. Ordered contours are semantic."""
    c, style, level = spec.char, spec.style, spec.level
    if style in PEN_STYLES:
        g = roundhand.draw(c, style, master, level)
    elif style in FRAKTUR:
        g = blackletter.draw(c, style, master, level)
    elif style in BOARD:
        g = blackboard.draw(c, style, master, level)
    elif style == 'fraction':
        g = fraction(c, master, italic)
    elif style == 'separator':
        # Georgian paragraph sign. Three stops on two axes, with the
        # centre dot to the right of the evenly spaced outer pair.
        b = box('o', 'text', master, level)
        w = round(0.928 * b.w)
        d = clamp(69, 58 + 0.685 * b.v, min(129 + 0.225 * b.v, 0.385 * w))
        q = w * 0.248
        cs = [
            oval(x - d * 0.5, y - d * 0.5, x + d * 0.5, y + d * 0.5, 0.663)
            for x, y in ((q, 620), (w - q, 324), (q, 28))
        ]
        if italic:
            cs = transform(cs, xy=SLANT, x=-SLANT * 236)
        g = Glyph(c, w, cs)
    elif style == 'extended':
        import extended

        g = extended.draw(
            c,
            master,
            level,
            italic,
            spec.variant == 'smallcaps',
            spec.variant == 'dotless',
            spec.variant == 'serif',
            modifier=spec.position == 'sups',
        )
    elif style == 'additional':
        import additional

        g = additional.draw(c, master, level, italic, spec.variant)
    elif style == 'modsigns':
        import modsigns

        g = modsigns.draw(c, master, italic)
    elif style == 'control':
        import controls

        g = controls.draw(c, master)
    elif style == 'boxrules':
        import boxrules

        g = boxrules.draw(c, master)
    elif style == 'special':
        import special

        g = special.draw(c, master, level, italic)
    elif style == 'historical':
        import historical

        g = historical.draw(c, master, level, italic, spec.variant)
    elif style == 'diacritics':
        import diacritics

        g = diacritics.draw(c, master, level, italic and spec.variant != 'upright')
    elif style == 'phonetics':
        import phonetics

        g = phonetics.draw(c, master, level, italic, spec.variant)
    elif style == 'arabicsigns':
        import arabicsigns

        g = arabicsigns.draw(c, master, level, int(spec.variant or 0))
    elif style == 'titlo':
        import titlo

        g = titlo.draw(c, master, level, italic)
    elif style == 'delimiters':
        import delimiters

        g = delimiters.draw(c, master)
    elif style == 'stretch':
        import stretch

        g = stretch.draw(c, master)
    elif style == 'arrows':
        import arrows

        g = arrows.draw(c, master)
    elif style == 'historicalgreek':
        import historicalgreek

        g = historicalgreek.draw(c, master, level, italic, spec.variant == 'smallcaps')
    elif style == 'slavonic':
        import slavonic

        g = slavonic.draw(c, master, level, italic, spec.variant == 'smallcaps')
    elif style == 'integrals':
        import integrals

        g = integrals.draw(c, master)
    elif style == 'largeops':
        import largeops

        g = largeops.draw(c, master)
    elif style == 'technical':
        import technical

        g = technical.draw(c, master, level)
    elif style == 'pictorial':
        import pictorial

        g = pictorial.draw(c, master, level)
    elif style == 'supplements':
        import supplements

        g = supplements.draw(c, master, level, italic)
    elif style == 'punctuation':
        import punctuation

        g = punctuation.draw(c, master, level, italic and spec.variant != 'upright')
    elif style == 'matharabic':
        import matharabic

        g = matharabic.draw(c, master, level)
    elif style == 'relations':
        import relations

        g = relations.draw(c, master, level)
    elif style == 'mark':
        import accents

        g = accents.draw(c, spec.variant, master, italic, level)
    else:
        g = letter(spec, master, italic)
    if spec.position:
        g = reduced(g, spec.position, spec.sloped(italic))
    if spec.display:
        g.contours = transform(g.contours, xx=1.4, yy=1.4, y=-0.4 * 322)
        g.width = round(1.4 * g.width)
    if spec.mirror:
        g.contours = transform(g.contours, xx=-1, x=g.width)
    g.width = round(g.width)
    return g


def fraction(char, master, italic):
    """Use exactly the same geometry as the numr, frac and dnom lookups."""
    import delimiters

    head, tail = char.split('⁄')
    lead = 0
    cs = []
    for position, text in (('numr', head), ('dnom', tail)):
        for c in text:
            g = draw(Recipe(c, 'text', '', 2, position), master, italic)
            cs.extend(transform(g.contours, x=lead))
            lead += g.width
        if position == 'numr':
            slash = delimiters.draw('fraction', master)
            cs.extend(transform(slash.contours, x=lead))
            lead += slash.width
    return Glyph(char, lead + (100 if not tail else 0), cs)
