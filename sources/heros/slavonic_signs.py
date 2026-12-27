"""Ocular letters, counting sign and high Slavonic signs."""

from math import cos, sin, sqrt, pi, tan, acos

from fontTools.misc.bezierTools import splitCubic

from drawing import bar, mix, oval, path, ring


def _pair(b, pupils):
    """The two rounds share a central stem in one continuous drawing."""
    l, r, w, c = b.l, b.r, b.span, b.mid
    t, y, z = b.cap + b.os, b.cap * 0.5, -b.os
    v = min(b.thick, 0.148 * w)
    h = min(b.h, 0.226 * b.cap)
    mid = v * 0.88
    x = 0.5 * (l + v + c - 0.5 * mid)
    a = l + r - x
    k = 0.593
    low = z + 0.324 * (t - z) - 0.56 * h
    high = t + z - low
    cs = [
        path(
            (l, y),
            (l, mix(y, t, k), mix(x, l, k), t, x, t),
            (mix(x, c, 0.52), t, mix(x, c, 0.83), mix(t, high, 0.37), c, high),
            (mix(a, c, 0.83), mix(t, high, 0.37), mix(a, c, 0.52), t, a, t),
            (mix(a, r, k), t, r, mix(y, t, k), r, y),
            (r, mix(y, z, k), mix(a, r, k), z, a, z),
            (mix(a, c, 0.52), z, mix(a, c, 0.83), mix(z, low, 0.37), c, low),
            (mix(x, c, 0.83), mix(z, low, 0.37), mix(x, c, 0.52), z, x, z),
            (mix(x, l, k), z, l, mix(y, z, k), l, y),
        )
    ]
    for m in (x, a):
        radius = 0.5 * (c - 0.5 * mid - l - v)
        cs.append(oval(m - radius, z + h, m + radius, t - h, 0.602, hole=True))
        if pupils:
            d = min(31 + 0.36 * v, radius * 0.579)
            cs.append(oval(m - d, y - d, m + d, y + d, 0.635))
    return cs


def _multi(b):
    """Seven eyes in the 2–3–2 arrangement of the existing Anodyne sign.

    A single rosette surrounds all seven counters. Compute the meeting of
    neighbouring petals in local circular coordinates, before stretching
    to the width of the letter. The corners stay joined at every weight.
    """
    separation = 1.732
    x, y = b.mid, 0.416 * b.cap
    rx = 0.5 * b.span / (1 + separation)
    ry = 0.584 * b.cap / (1 + separation * sqrt(3) / 2)
    arc = 2 * pi / 3 - acos(separation / 2)
    handle = 4 / 3 * tan(arc / 4)
    outline = []
    centres = [(x, y)]
    for i in range(6):
        a = i * pi / 3
        u = separation * cos(a)
        v = separation * sin(a)
        centres.append((x + rx * u, y + ry * v))

        def point(angle, tangent=0):
            return (
                x + rx * (u + cos(angle) - tangent * sin(angle)),
                y + ry * (v + sin(angle) + tangent * cos(angle)),
            )

        if i == 0:
            outline.append(point(a - arc))
        outline.append(point(a - arc, handle) + point(a, -handle) + point(a))
        end = outline[0] if i == 5 else point(a + arc)
        outline.append(point(a, handle) + point(a + arc, -handle) + end)
    cs = [path(*outline)]
    ink = 0.84 * b.dark + 0.16 * (b.v - 20) / 172
    inside = mix(0.795, 0.603, ink)
    pupil = mix(0.148, 0.243, ink)
    for u, v in centres:
        cs.append(
            oval(
                u - rx * inside, v - ry * inside, u + rx * inside, v + ry * inside, 0.565, hole=True
            )
        )
        cs.append(oval(u - rx * pupil, v - ry * pupil, u + rx * pupil, v + ry * pupil, 0.614))
    return cs


def _crossed(b):
    """Let the crossing bars end precisely on the four arcs of the eye."""
    y = 0.5 * b.cap
    top = b.cap + b.os
    x = b.mid
    v, h = min(b.thick, 0.258 * b.span), min(b.h, 0.221 * b.cap)
    a, d = 0.38 * v, 0.374 * h
    rx, ry = 0.5 * b.span - v, top - y - h
    _, arc = splitCubic((0, ry), (0.602 * rx, ry), (rx, 0.602 * ry), (rx, 0), a, False)
    (start, c1, c2, end), _ = splitCubic(*arc, d, True)
    cs = [oval(b.l, -b.os, b.r, top, 0.595)]
    for u, z in ((1, 1), (1, -1), (-1, -1), (-1, 1)):

        def corner(pt):
            return x + u * pt[0], y + z * pt[1]

        cs.append(
            path(corner((a, d)), corner(start), corner(c1) + corner(c2) + corner(end), hole=True)
        )
    return cs


def _high_sign(ch, b, cap):
    l, r, w = b.l, b.r, b.span
    v = min(b.v * 0.81, 0.276 * w)
    t = cap + 61
    if ch == '꙾':
        d = min(0.72 * b.h, 70)
        low = t - 115 - 0.20 * v
        return [
            path(
                (l, t),
                (l + v, t),
                (l + v, low + d + 19, l + v + 19, low + d, b.mid, low + d),
                (r - v - 19, low + d, r - v, low + d + 19, r - v, t),
                (r, t),
                (r, low + 37, r - 52, low, b.mid, low),
                (l + 52, low, l, low + 37, l, t),
            )
        ]
    h = min(0.72 * b.h, 63)
    z = t - 131
    return [
        path(
            (l, t - 12),
            (l + v, t - 12),
            (l + v, z + h),
            (r - 0.91 * v - 0.13 * w, z + h),
            (r - 0.91 * v, t),
            (r, t),
            (r - 0.26 * w, t - 198),
            (r - 0.26 * w - 0.92 * v, t - 198),
            (r - 0.18 * w - 0.92 * v, z),
            (l + 0.31 * w, z),
            (l + 0.08 * w, z, l, z + 20, l, z + 54),
        )
    ]


def symbol(ch, upper, b, cap):
    l, r, x, w = b.l, b.r, b.mid, b.span
    t, y = b.cap, b.cap * 0.5
    if ch == 'ꙮ':
        return _multi(b)
    if ch in 'ꙬꚘ':
        return _pair(b, ch == 'Ꙭ')
    if ch == 'Ꚛ':
        return _crossed(b)
    if ch in 'ꙨꙪѺ':
        v = min(b.thick, (0.229 if ch == 'Ꙫ' else 0.282) * w)
        cs = ring(l, -b.os, r, t + b.os, v, b.h, 0.596, 0.604)
        if ch == 'Ѻ':
            d = min(0.165 * w, 43 + 0.381 * v)
            for u in (-b.os + 0.30 * b.h, t + b.os - 0.30 * b.h):
                cs.append(oval(x - d, u - d, x + d, u + d, 0.649))
        elif ch == 'Ꙩ':
            d = min(30 + 0.378 * v, 0.292 * (w - 2 * v))
            cs.append(oval(x - d, y - d, x + d, y + d, 0.635))
        else:
            d = min(26 + 0.31 * v, 0.160 * (w - 2 * v))
            for u in (x - 0.218 * (w - 2 * v), x + 0.218 * (w - 2 * v)):
                cs.append(oval(u - d, y - d, u + d, y + d, 0.622))
        return cs
    if ch == '꙳':

        def star(rx, ry):
            return [
                (x + rx * sin(i * pi / 6) * k, 0.727 * t + ry * cos(i * pi / 6) * k)
                for i in range(12)
                for k in (1 / sqrt(3) if i % 2 else 1,)
            ]

        k = mix(0.797, 0.407, b.dark)
        return [
            path(*star(0.562 * w, 0.333 * t)),
            path(*star(k * 0.562 * w, k * 0.333 * t), hole=True),
        ]
    if ch == '҂':
        v = min(0.80 * b.v, 0.187 * w)
        return [
            bar(l + 0.184 * w, 0.02 * t, r - 0.181 * w, 0.895 * t, v),
            bar(l + 0.225 * w, 0.796 * t, r - 0.034 * w, 0.483 * t, v),
            bar(l + 0.034 * w, 0.441 * t, r - 0.225 * w, 0.128 * t, v),
        ]
    if ch in '꙾ꙿ':
        return _high_sign(ch, b, cap)
    raise KeyError(ch)
