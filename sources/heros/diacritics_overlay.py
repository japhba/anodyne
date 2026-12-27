"""Overlays that strike a letter, contain it, or put a rule above it."""

from math import hypot, sqrt

import accents
from drawing import bar, path, rect, transform
from relations_layout import circle, rule


def _ring(c, b):
    # A true circle and a radial cut at the arrowhead. Reflect in the
    # horizontal diameter for the counterclockwise form.
    t = 0.897 * b.t
    r = 238 + 0.34 * (t - 56)
    cs = circle(0, 0, 2 * r, t)
    if c == 0x20D8:
        return cs
    x = 0.765 * (r - 0.5 * t)
    y = 0.644 * (r - 0.5 * t)
    d = 72 + 0.46 * t
    cs.append(path((x + d, y - d), (x + d, y + 1.02 * d), (x - 1.11 * d, y - d)))
    return transform(cs, yy=-1) if c == 0x20DA else cs


def _enclosure(c, b):
    # Maintain a usable inside area even at the heaviest grade. Broad
    # geometric enclosing marks retain their proportions in a narrow face.
    t = 0.718 * b.t
    v = b.f.narrow
    if c == 0x20DD:
        return circle(0, 0, 2 * (572 - 42 * v + t), t)
    if c == 0x20DE:
        a = 447 - 54 * v + t
        h = 441 + t
        return [
            rect(-a, -h, a, h),
            path((t - a, t - h), (a - t, t - h), (a - t, h - t), (t - a, h - t), hole=True),
        ]
    if c == 0x20DF:
        r = 798 - 57 * v
        outer = r + sqrt(2) * t
        return [
            path((0, outer), (outer, 0), (0, -outer), (-outer, 0)),
            path((0, r), (r, 0), (0, -r), (-r, 0), hole=True),
        ]
    # For equal stroke widths, the two inner obliques meet below the
    # outer apex by the following projected distance.
    a = 901 - 62 * v + 1.12 * t
    h = 1558 + 1.43 * t
    d = t * hypot(a, h) / a
    x = a * (1 - (d + t) / h)
    return [path((-a, 0), (0, h), (a, 0)), path((-x, t), (0, h - d), (x, t), hole=True)]


def _slash(c, b):
    if c == 0x337:
        return [bar(-142 * b.scale, -101, 142 * b.scale, 101, 0.89 * b.t)]
    flip = -1 if c == 0x20E5 else 1
    t = b.t * (0.755 if c == 0x20EB else 0.854)
    a = flip * 164 * b.scale
    h = 379
    k = t * hypot(a, h) / (2 * h)
    gap = k + 36
    return [
        path((x - a - k, -h), (x + a - k, h), (x + a + k, h), (x - a + k, -h))
        for x in ((-gap, gap) if c == 0x20EB else (0,))
    ]


def overlay(char, b):
    c = ord(char)
    if c in (0x20DD, 0x20DE, 0x20DF, 0x20E4):
        return _enclosure(c, b)
    if c in (0x20D8, 0x20D9, 0x20DA):
        return _ring(c, b)
    if c in (0x337, 0x338, 0x20E5, 0x20EB):
        return _slash(c, b)
    if c == 0x334:
        return accents.wave(343 * b.scale, 111 + 0.47 * b.t, 0.856 * b.t)
    if c in (0x335, 0x336):
        return [rule(0, 0, (414 if c == 0x335 else 777) * b.scale, 0.966 * b.t)]
    if c in (0x20D2, 0x20D3, 0x20E6):
        xs = (-119, 119) if c == 0x20E6 else (0,)
        t = b.t * (0.863 if c == 0x20E6 else 1.007)
        h = 610 if c == 0x20D3 else 944 if c == 0x20E6 else 874
        return [rule(x * b.scale, 0, t, h) for x in xs]
    if c == 0x20E7:
        a = 438 - 54 * b.f.narrow + 0.66 * b.t
        v = 0.968 * b.t
        return [
            path(
                (-a, 0), (-a, v), (a, v), (a, -846 - 0.54 * v), (a - v, -846 - 0.54 * v), (a - v, 0)
            )
        ]
    if c == 0x1ABE:
        from diacritics_special import parentheses

        return parentheses(b.t, wide=True)
    raise KeyError(char)
