"""Historical regional forms. The folded tails below Ꚏ and Ꚗ stay open."""

from dataclasses import replace

from cyrillic import che
from drawing import mix, path, rect
from figures import three


def _dzwe(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    top = t + b.os
    base = b.desc
    y = mix(base, top, 0.513)
    a = l + 0.049 * w
    x = l + 0.528 * w
    c = l + 0.447 * w
    v = min(b.thick, 0.316 * w)
    h = min(b.h, 0.208 * t)
    j = x - 0.028 * w
    u = mix(y, top, 0.53)
    d = mix(y, base, 0.474)
    end = r - 0.044 * w
    slope = 0.293 * (top - base) / w
    k = h * 0.663

    def spine(left, right, offset):
        before = (j - left) * 0.624
        after = (right - j) * 0.636
        z = y + offset
        return [
            (left, mix(u, z + before * slope, 0.618), j - before, z + before * slope, j, z),
            (j + after, z - after * slope, right, mix(d, z - after * slope, 0.667), right, d),
        ]

    top_half, low_half = spine(a + v, r, k)
    return [
        path(
            (end, top - 0.063 * t),
            (end - 0.116 * w, top - 0.018 * t, mix(x, end, 0.424), top, x, top),
            (mix(x, a, 0.62), top, a, mix(u, top, 0.637), a, u),
            *spine(a, r - v, -k),
            (r - v, mix(d, base + h, 0.631), mix(c, r - v, 0.614), base + h, c, base + h),
            (
                mix(c, l, 0.438),
                base + h,
                l + 0.124 * w,
                base + h + 0.026 * t,
                l,
                base + h + 0.078 * t,
            ),
            (l, base + 0.07 * t),
            (l + 0.112 * w, base + 0.021 * t, mix(c, l, 0.394), base, c, base),
            (mix(c, r, 0.645), base, r, mix(d, base, 0.642), r, d),
            low_half[2:4] + low_half[:2] + top_half[4:],
            top_half[2:4] + top_half[:2] + (a + v, u),
            (a + v, mix(u, top - h, 0.647), mix(x, a + v, 0.648), top - h, x, top - h),
            (
                mix(x, end, 0.369),
                top - h,
                end - 0.191 * w,
                top - h - 0.016 * t,
                end - min(0.092 * w, 0.489 * h),
                top - h - 0.064 * t,
            ),
        )
    ]


def _zhwe(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    z = l + 0.441 * w
    v = min(b.v, 0.145 * w)
    h = min(0.941 * b.h, 0.192 * t)
    x = l + 0.62 * w
    cs = three(replace(b, r=z, v=v, h=h), -b.os, t + b.os)
    y = 0.522 * t
    j = x + 0.433 * v + 0.044 * w
    d = min(v * 1.193, 0.153 * w)
    start = l + 0.243 * w
    return cs + [
        path(
            (start, y - 0.475 * h),
            (x - 0.5 * v, y - 0.475 * h),
            (x - 0.5 * v, 0),
            (x + 0.5 * v, 0),
            (x + 0.5 * v, y - 0.475 * h),
            (j, y - 0.475 * h),
            (r - d, 0),
            (r, 0),
            (j + 0.824 * d, y + 0.052 * h),
            (r - 0.012 * w, t),
            (r - 0.012 * w - d, t),
            (j, y + 0.474 * h),
            (x + 0.5 * v, y + 0.474 * h),
            (x + 0.5 * v, t),
            (x - 0.5 * v, t),
            (x - 0.5 * v, y + 0.474 * h),
            (start, y + 0.474 * h),
        )
    ]


def _te_hook(b, upper):
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = l + 0.287 * w
    v, h = min(b.v, 0.219 * w), min(b.h, 0.202 * t)
    edge = x + v
    top = 0.596 * t
    y = 0.303 * t
    base = b.desc
    end = r - 0.399 * w
    a = mix(x, r, 0.533)
    c = mix(end, r, 0.329)
    lip = l + 0.729 * w
    z = 0.057 * t - 0.302 * h
    d = top - (0 if upper else 0.09 * t)
    dh = min(h, -0.656 * base)
    return [
        path(
            (l, t - h),
            (l, t),
            (lip, t),
            (lip, t - h),
            (edge, t - h),
            (edge, d),
            (mix(edge, a, 0.389), mix(d, top, 0.686), mix(a, edge, 0.319), top, a, top),
            (mix(a, r, 0.69), top, r, mix(y, top, 0.681), r, y),
            (r, z),
            (r, mix(z, base, 0.677), mix(c, r, 0.643), base, c, base),
            (mix(c, end, 0.477), base, end + 0.042 * w, base + 0.008 * t, end, base + 0.024 * t),
            (end, base + dh + 0.026 * t),
            (end + 0.039 * w, base + dh + 0.008 * t, mix(c, end, 0.458), base + dh, c, base + dh),
            (mix(c, r - v, 0.683), base + dh, r - v, mix(z, base + dh, 0.63), r - v, z),
            (r - v, y),
            (r - v, mix(y, top - h, 0.684), mix(a, r - v, 0.673), top - h, a, top - h),
            (
                mix(a, edge, 0.452),
                top - h,
                mix(edge, a, 0.327),
                mix(d, top, 0.693) - h,
                edge,
                d - h,
            ),
            (edge, 0),
            (x, 0),
            (x, t - h),
        )
    ]


def _twe(b, below):
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = b.mid
    v, h = min(b.v, 0.287 * w), min(b.h, 0.227 * t)
    a = x - 0.5 * v
    e = x + 0.5 * v
    head = [(l, t - h), (l, t), (r, t), (r, t - h), (e, t - h)]
    if not below:
        base = -b.os
        lip = r - 0.067 * w
        y = 0.251 * t
        c = mix(e, lip, 0.544)
        return [
            path(
                *head,
                (e, y),
                (e, mix(y, base + h, 0.654), mix(c, e, 0.636), base + h, c, base + h),
                (
                    mix(c, lip, 0.494),
                    base + h,
                    lip - 0.033 * w,
                    base + h + 0.009 * t,
                    lip,
                    base + h + 0.021 * t,
                ),
                (lip, base + 0.017 * t),
                (lip - 0.044 * w, base + 0.004 * t, mix(c, lip, 0.427), base, c, base),
                (mix(c, a, 0.647), base, a, mix(y, base, 0.662), a, y),
                (a, t - h),
            )
        ]
    base = b.desc * 0.932
    high = 0.426 * h
    y = 0.5 * (base + high)
    start = l + 0.179 * w
    c = mix(start, x, 0.804)
    lip = e - 0.148 * v
    d = min(0.727 * h, -0.327 * base)
    stroke = min(0.814 * v, 0.157 * w)
    return [
        path(
            *head,
            (e, 0),
            (c, 0),
            (mix(c, start + stroke, 0.634), 0, start + stroke, mix(y, 0, 0.653), start + stroke, y),
            (
                start + stroke,
                mix(y, base + d, 0.681),
                mix(c, start + stroke, 0.66),
                base + d,
                c,
                base + d,
            ),
            (lip, base + d + 0.013 * t),
            (lip, base + 0.014 * t),
            (mix(c, lip, 0.602), base, mix(c, lip, 0.307), base, c, base),
            (mix(c, start, 0.666), base, start, mix(y, base, 0.648), start, y),
            (start, mix(y, high, 0.734), mix(a, start, 0.628), high, a, high),
            (a, t - h),
        )
    ]


def _folded_tail(b, middle):
    """Leave a channel between successive rows of the folded stroke."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    edge = r - (0.118 if middle else 0.161) * w
    v = min(b.v, (0.203 if middle else 0.249) * w)
    h = min(b.h, 0.201 * t)
    base = b.desc
    a = l + (0.164 if middle else 0) * w
    d = min(0.822 * h, -0.338 * base)
    elbow = min(0.844 * v, -0.44 * base)
    gap = 0.472 * (-base - 2 * d)
    centre = 0.5 * (l + edge)
    n = r - (0.213 if middle else 0.304) * w
    c = mix(a, n, 0.236)
    y = 0.47 * (h + base)
    z = 0.5 * (base - gap)
    end = mix(a, n, 0.911)
    spin = base + d
    top = -gap
    start = [(l, 0), (l, t), (l + v, t), (l + v, h)]
    if middle:
        start.extend(
            [
                (centre - 0.5 * v, h),
                (centre - 0.5 * v, t),
                (centre + 0.5 * v, t),
                (centre + 0.5 * v, h),
            ]
        )
    start.extend([(edge - v, h), (edge - v, t), (edge, t), (edge, h * 0.849)])
    btm = top - d
    # The upper run ends in a square cut. Follow both sides of the
    # hairpin turn, letting its width vary independently of the verticals.
    return [
        path(
            *start,
            (mix(edge, r, 0.724), mix(h * 0.849, y, 0.167), r, mix(y, h * 0.849, 0.463), r, y),
            (r, mix(y, base, 0.679), mix(n, r, 0.642), base, n, base),
            (c, base),
            (mix(c, a, 0.637), base, a, mix(z, base, 0.636), a, z),
            (a, mix(z, top, 0.665), mix(c, a, 0.65), top, c, top),
            (end, top),
            (end, btm),
            (c, btm),
            (mix(c, a + elbow, 0.653), btm, a + elbow, mix(z, btm, 0.63), a + elbow, z),
            (a + elbow, mix(z, spin, 0.666), mix(c, a + elbow, 0.646), spin, c, spin),
            (n, spin),
            (
                mix(n, r - 0.866 * v, 0.674),
                spin,
                r - 0.866 * v,
                mix(y, spin, 0.674),
                r - 0.866 * v,
                y,
            ),
            (r - 0.866 * v, mix(y, 0, 0.652), mix(n, r - 0.866 * v, 0.681), 0, n, 0),
        )
    ]


def _hwe(b, upper, cap):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.297 * w), min(b.h, 0.202 * t)
    top = cap + b.os
    a = l + v
    z = t * (0.623 if upper else 0.968) + b.os
    y = 0.336 * t if upper else 0.638 * t
    x = l + 0.574 * w
    c = l + 0.401 * w
    end = l + 0.553 * w
    lip = min(h, 0.585 * (top - z))
    start = top - 0.224 * t
    join = z - (0.073 if upper else 0.223) * t
    return [
        path(
            (l, 0),
            (l, start),
            (l, mix(start, top, 0.673), mix(c, l, 0.639), top, c, top),
            (mix(c, end, 0.641), top, end - 0.04 * w, top - 0.011 * t, end, top - 0.027 * t),
            (end, top - lip - 0.022 * t),
            (end - 0.041 * w, top - lip - 0.007 * t, mix(c, end, 0.584), top - lip, c, top - lip),
            (mix(c, a, 0.656), top - lip, a, mix(start, top - lip, 0.638), a, start),
            (a, join),
            (mix(a, x, 0.187), mix(join, z, 0.682), mix(x, a, 0.518), z, x, z),
            (mix(x, r, 0.662), z, r, mix(y, z, 0.672), r, y),
            (r, 0),
            (r - v, 0),
            (r - v, y),
            (r - v, mix(y, z - h, 0.655), mix(x, r - v, 0.673), z - h, x, z - h),
            (mix(x, a, 0.592), z - h, mix(a, x, 0.174), mix(join, z, 0.607) - h, a, join - h),
            (a, 0),
        )
    ]


def historical(ch, upper, b, cap):
    if ch == 'Ꚃ':
        return _dzwe(b)
    if ch == 'Ꚅ':
        return _zhwe(b)
    if ch == 'Ꚋ':
        return _te_hook(b, upper)
    if ch in 'ꚌꚐ':
        return _twe(b, ch == 'Ꚑ')
    if ch in 'ꚎꚖ':
        return _folded_tail(b, ch == 'Ꚗ')
    if ch == 'Ꚓ':
        x = b.l + 0.257 * b.span
        v = min(b.v, 0.226 * b.span)
        h = min(b.h, 0.215 * b.cap)
        end = min(b.l + 0.728 * b.span, b.r - v - 0.087 * b.span)
        return che(replace(b, l=x, v=v, h=h)) + [rect(b.l, b.cap - h, end, b.cap)]
    if ch == 'Ꚕ':
        return _hwe(b, upper, cap)
    raise KeyError(ch)
