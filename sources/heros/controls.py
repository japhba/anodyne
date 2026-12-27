"""Missing character, visible direction markers and typographical spaces.

The debug symbols have zero advance. A shaper normally hides these default
ignorable characters. Exposing them must not change the measure of a line.
"""

from __future__ import annotations

from math import cos, sin, tau

import numpy as np

from drawing import Glyph, clamp, oval, path, rect, transform
from lattice import GRID, Masters, SIZE, shared_width
from proportions import box

DIRECTIONS = (
    tuple(range(0x200E, 0x2010)) + tuple(range(0x202A, 0x202F)) + tuple(range(0x206A, 0x2070))
)
CHARS = tuple(map(chr, DIRECTIONS + (0x034F,)))
MATCH_WIDTHS = {'uni2007': 'zero', 'uni2007.tosf': 'zero.tosf', 'uni2008': 'period'}
FIXED = {
    # A compositor can rely on em fractions even in the condensed faces.
    'uni2000': 500,
    'uni2001': 1000,
    'uni2002': 500,
    'uni2003': 1000,
    'uni2004': 333,
    'uni2005': 250,
    'uni2006': 167,
    'uni2009': 166,
    'uni200A': 100,
    'uni202F': 166,
    'uni205F': 222,
}
INVISIBLE = (
    '.null',
    'NULL',
    'NullMark',
    'uniFEFF',
    'uniFE00',
    'uni200B',
    'uni200C',
    'uni200D',
    'uni2028',
    'uni2029',
    'uni2060',
    'uni2061',
    'uni2062',
    'uni2063',
    'uni2064',
    'uni2066',
    'uni2067',
    'uni2068',
    'uni2069',
)


def dotted_frame(h):
    # A broken frame around a dotted circle lets the grapheme joiner be
    # distinguished from the dotted circle U+25CC at display size.
    a = 347
    u = 109 + h * 0.616
    t = 102 + 0.897 * h
    d = 0.471 * h
    side = [
        path((-a, a - u), (-a, a), (-a + u, a), (-a + u, a - h), (-a + h, a - h), (-a + h, a - u)),
        rect(-t * 0.5, a - h, t * 0.5, a),
    ]
    cs = []
    for j in range(4):
        cs.extend(side)
        side = [c.copy() for c in side]
        for c in side:
            c.pts = [(-y, x) for x, y in c.pts]
    for j in range(16):
        x, y = 212 * cos(tau * j / 16), 212 * sin(tau * j / 16)
        cs.append(oval(x - d, y - d, x + d, y + d))
    return transform(cs, y=354)


def missing(b):
    # Open rectangular counters to either side of a rising slash.
    w = round(0.897 * b.w)
    l = 0.115 * w
    r = w - l
    t = b.cap
    # Let the frame keep darkening once the inner triangles get narrow.
    nominal = 0.582 * b.v + 16
    h = min(nominal, 0.094 * w + 0.45 * nominal)
    diag = h * 1.018
    left = l + h
    right = r - h
    return Glyph(
        '.notdef',
        w,
        [
            rect(l, 0, r, t),
            path((left, h + diag), (left, t - h), (right - 0.804 * diag, t - h), hole=True),
            path((left + 0.804 * diag, h), (right, h), (right, t - h - diag), hole=True),
        ],
    )


def marker(u, h):
    d = 0.5 * h
    a = 109 + 0.208 * h
    z = 578
    top = z + a
    low = z - a
    if u in (0x200E, 0x200F, 0x202A, 0x202B):
        if u < 0x2010:
            end = a * 1.669
            reach = 0.836 * a
            horizontal = path(
                (-d, -127),
                (-d, z + d),
                (end - 0.815 * d, z + d),
                (end - reach, z + reach),
                (end - reach + 1.414 * d, z + reach + 1.414 * d),
                (end + 2 * d, z),
                (end - reach + 1.414 * d, z - reach - 1.414 * d),
                (end - reach, z - reach),
                (end - 0.815 * d, z - d),
                (d, z - d),
                (d, -127),
            )
        else:
            horizontal = path(
                (-d, -127),
                (-d, z + d),
                (a * 1.829, z + d),
                (a * 1.829, z - d),
                (d, z - d),
                (d, -127),
            )
        return transform([horizontal], xx=-1 if u in (0x200F, 0x202B) else 1)
    if u in (0x206C, 0x206D):
        tri = [path((-a, top), (a, top), (0, low))]
        if u == 0x206D:
            tri = transform(tri, yy=-1, y=2 * z)
        return tri + [rect(-d, -127, d, z)]
    if u in (0x206E, 0x206F):
        # National and nominal digit shaping. Keep an open and a filled
        # diamond so nominal and inhibit-symmetric are no longer identical.
        a *= 0.964
        p = a - h * 1.248
        cs = [path((0, top), (-a, z), (0, low), (a, z)), rect(-d, -127, d, low + 0.862 * h)]
        if u == 0x206E:
            cs.append(path((0, z + p), (-p, z), (0, z - p), (p, z), hole=True))
        return cs
    if u == 0x206A:
        return [rect(-a, low, a, low + h), rect(-d, -127, d, top), rect(-a, top - h, d, top)]
    if u in (0x202D, 0x202E):
        body = [
            path(
                (-d, -127),
                (-d, low),
                (-a, low),
                (-a, top),
                (a, top),
                (a, top - h),
                (-a + h, top - h),
                (-a + h, low + h),
                (a, low + h),
                (a, low),
                (d, low),
                (d, -127),
            )
        ]
        return transform(body, xx=-1 if u == 0x202E else 1)
    outer = path(
        (-d, -127), (-d, low), (-a, low), (-a, top), (a, top), (a, low), (d, low), (d, -127)
    )
    if u == 0x202C:
        return [outer]
    if u == 0x206B:
        return [
            outer,
            path(
                (-a + h, low + h), (-a + h, top - h), (a - h, top - h), (a - h, low + h), hole=True
            ),
        ]
    raise KeyError(u)


def draw(c, master):
    b = box('H', 'text', master)
    if c == '.notdef':
        return missing(b)
    # The marks sit on the origin. Allow for rounding on both edges
    # so the light and regular stems stay distinct at display sizes.
    gain = {6: 1, 14: 0, 72: -1}[master[3]] + 0.011 * master[2]
    h = clamp(16, 12 + 0.338 * b.h + gain, 69)
    cs = dotted_frame(h) if c == '\u034f' else marker(ord(c), h)
    if master[1] == 62.5:
        cs = transform(cs, xx=0.913)
    return Glyph(c, 0, cs)


def install_spaces(plan, frames, emit=None):
    """Match the current word, digit and punctuation widths on every axis."""
    width = np.array(
        [
            round(
                0.475 * box('0', 'text', m).w
                + {100: -7, 400: 0, 705: 7, 900: 14}[m[0]]
                + {6: 8, 14: 0, 72: -4}[m[3]]
            )
            for m in GRID
        ]
    )
    sizes = {n: width for n in ('space', 'uni00A0', 'CR', 'nonmarkingreturn')}
    for name, value in FIXED.items():
        sizes[name] = np.full(SIZE, value)
    for name in INVISIBLE:
        sizes[name] = np.zeros(SIZE)
    for name, reference in MATCH_WIDTHS.items():
        sizes[name] = frames[reference].width
        for space, source in zip(plan.optical[name], plan.optical[reference], strict=True):
            sizes[space] = frames[source].width
    font = plan.font
    for name, values in sizes.items():
        if font['glyf'][name].numberOfContours:
            raise ValueError(f'Unexpected ink in space {name}')
        m = Masters(np.empty((SIZE, 0, 2), dtype=np.int16), shared_width(values), (), b'')
        m = plan.edits.apply(name, m)
        if emit is not None:
            emit(m, font, name)
            continue
        font['hmtx'][name] = (int(m.width[0]), 0)
        font['gvar'].variations[name] = m.variations(True)
    return set(sizes)
