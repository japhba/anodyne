"""Yat, neutral and back yer, and the historical tall forms."""

from dataclasses import replace

from drawing import mix, oval, path, rect
from latin import right_hole


def _cursive_yat(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.195 * w)
    h = min(b.h, 0.19 * t)
    a = l + 0.452 * w
    top = t + b.os
    base = -b.os
    y = 0.698 * t
    z = 0.572 * t
    bottom = 0.259 * t
    x = l + 0.298 * w
    c = mix(a, r, 0.491)
    edge = a + v
    k = 0.656
    return [
        path(
            (l, 0),
            (l, t),
            (l + 0.92 * v, t),
            (l + 0.92 * v, 0.806 * t),
            (mix(x, l + v, 0.651), 0.944 * t, mix(x, l + v, 0.38), top, x, top),
            (mix(x, edge, k), top, edge, mix(y, top, k), edge, y),
            (edge, z - 0.034 * t),
            (mix(edge, c, 0.256), z - 0.013 * t, mix(c, edge, 0.49), z, c, z),
            (mix(c, r, 0.668), z, r, mix(bottom, z, 0.659), r, bottom),
            (r, mix(bottom, base, 0.636), mix(c, r, k), base, c, base),
            (mix(c, a, 0.647), base, a, mix(bottom, base, k), a, bottom),
            (a, y),
            (a, mix(y, top - h, k), mix(x, a, k), top - h, x, top - h),
            (mix(x, l + v, 0.638), top - h, l + v, 0.688 * t, l + v, 0.523 * t),
            (l + v, 0),
        ),
        oval(edge, base + h, r - v, z - h, 0.625, hole=True),
    ]


def _bowl(b, edge, stem, t, cursive):
    """The graph begins at the top-right of the stem and ends at its left."""
    r = b.r
    w = r - stem
    v = min(b.thick, 0.316 * w)
    h = min(b.h, 0.176 * t)
    high = 0.572 * t
    x = stem + 0.556 * w
    low = -b.os if cursive else 0
    y = mix(low, high, 0.498)
    k = 0.637
    if cursive:
        c = mix(stem, r, 0.494)
        return (
            [
                (edge, high - 0.036 * t),
                (mix(c, edge, 0.706), high - 0.016 * t, mix(c, edge, 0.358), high, c, high),
                (mix(c, r, k), high, r, mix(y, high, k), r, y),
                (r, mix(y, low, k), mix(c, r, k), low, c, low),
                (mix(c, stem, k), low, stem, mix(y, low, k), stem, y),
            ],
            oval(edge, low + h, r - v, high - h, k, hole=True),
        )
    return (
        [
            (edge, high),
            (x, high),
            (mix(x, r, k), high, r, mix(y, high, k), r, y),
            (r, mix(y, low, k), mix(x, r, k), low, x, low),
            (stem, low),
        ],
        right_hole(edge, h, r - v, high - 0.944 * h, min(x, r - v - 0.131 * w), k),
    )


def yer(ch, upper, b, cap):
    if ch == 'Ѣ' and b.italic and not upper:
        return _cursive_yat(b)
    l, r, w, t = b.l, b.r, b.span, b.cap
    post = ch == 'Ꙑ'
    if post:
        b = replace(b, r=r - 0.284 * w)
    j = ch == 'Ꙓ'
    x = l + (0.308 if j else 0.219 if ch in 'ꙎᲆꙐ' else 0.193) * w
    v = min(b.v, 0.302 * (b.r - x))
    e = x + v
    h = min(0.941 * b.h, 0.174 * t)
    curved = not upper and b.italic and ch in 'ꙎꙐꙒ'
    body, hole = _bowl(b, e, x, t, curved)
    if ch == 'Ꙏ':
        top = t + b.os
        a = mix(l, x, 0.531)
        y = 0.743 * t
        start = [
            (x, y),
            (x, mix(y, top - h, 0.655), mix(a, x, 0.686), top - h, a, top - h),
            (
                mix(a, l, 0.43),
                top - h,
                l + 0.048 * w,
                top - h - 0.016 * t,
                l + 0.027 * w,
                top - h - 0.023 * t,
            ),
            (l, top - 0.026 * t),
            (l + 0.048 * w, top - 0.007 * t, mix(a, l, 0.36), top, a, top),
            (mix(a, e, 0.686), top, e, mix(y, top, 0.64), e, y),
        ]
        return [path(*start, *body), hole]
    if post or ch == 'ᲆ':
        top = cap if ch == 'ᲆ' else t
        cs = [path((x, top - h), (l, top - h), (l, top), (e, top), *body), hole]
        if post:
            cs.append(rect(r - min(b.v, 0.181 * w), 0, r, t))
        return cs
    # The lower crossbar stays near x-height even on the tall variant.
    top = t if upper else cap if ch == 'ᲇ' else min(cap, 1.203 * t)
    y = t - 0.5 * h if j and not upper else (0.801 if upper else 0.927) * t
    j_end = l + (0.749 if j else 0.678) * w
    low = y - 0.5 * h
    high = y + 0.5 * h
    cs = [
        path(
            (x, low),
            (l if not j else l + 0.55 * v, low),
            (l if not j else l + 0.55 * v, high),
            (x, high),
            (x, top),
            (e, top),
            (e, high),
            (j_end, high),
            (j_end, low),
            (e, low),
            *body,
        ),
        hole,
    ]
    if j:
        cs.append(rect(l, 0, l + min(b.v, 0.203 * w), t))
    return cs
