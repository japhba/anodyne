"""Joins and rotations specific to Latin extended and phonetic text."""

from dataclasses import replace

from fontTools.misc.bezierTools import splitCubic, splitCubicAtT

import latin
from drawing import mix, oval, path, transform


def closed_omega(b):
    """The two low lobes share one enclosed counter above the centre spur."""
    l, r, w, m = b.l, b.r, b.span, b.mid
    top = b.xh + b.os
    low = -b.os
    y = 0.512 * b.xh
    v = min(b.thick, 0.201 * w)
    h = min(b.h, 0.204 * b.xh)
    stem = min(0.94 * b.v, 0.191 * w)
    a, d = m - 0.224 * w, m + 0.224 * w
    join = low + 0.134 * b.xh
    outer = path(
        (m, top),
        (m + 0.318 * w, top, r, y + 0.315 * top, r, y),
        (r, y * 0.332, d + 0.184 * w, low, d, low),
        (d - 0.124 * w, low, m + 0.056 * w, mix(low, join, 0.36), m, join),
        (m - 0.056 * w, mix(low, join, 0.36), a + 0.124 * w, low, a, low),
        (a - 0.184 * w, low, l, y * 0.332, l, y),
        (l, y + 0.315 * top, m - 0.318 * w, top, m, top),
    )
    x0, x1 = m - 0.5 * stem, m + 0.5 * stem
    a, d = mix(l + v, x0, 0.542), mix(x1, r - v, 0.458)
    z = low + h
    foot = 0.277 * b.xh + 0.29 * h
    inner = path(
        (m, top - h),
        (mix(m, l + v, 0.654), top - h, l + v, mix(y, top - h, 0.664), l + v, y),
        (l + v, mix(y, z, 0.705), mix(a, l + v, 0.755), z, a, z),
        (mix(a, x0, 0.674), z, x0, mix(z, foot, 0.358), x0, foot),
        (x0, 0.546 * b.xh),
        (x1, 0.546 * b.xh),
        (x1, foot),
        (x1, mix(z, foot, 0.358), mix(d, x1, 0.674), z, d, z),
        (mix(d, r - v, 0.755), z, r - v, mix(y, z, 0.705), r - v, y),
        (r - v, mix(y, top - h, 0.664), mix(m, r - v, 0.654), top - h, m, top - h),
        hole=True,
    )
    return [outer, inner]


def joined_oi(b, cap):
    """Fit the shoulder of OI to the exterior of the bowl.

    Splitting its upper quadrant twice gives the arch a continuous join.
    In Thin the underside must stop on the curve to keep a clean eye.
    """
    top = b.cap if cap else b.xh
    bottom = 0 if cap else b.desc
    lo, hi = -b.os, top + b.os
    l, r, w = b.l, b.r, b.span
    edge = l + 0.656 * w
    m = (l + edge) / 2
    y = top / 2
    d = min(b.v, 0.19 * w)
    v = min(b.thick, 0.208 * w)
    h = min(b.h, 0.222 * top)
    k = 0.586
    curve = ((m, hi), (mix(m, edge, k), hi), (edge, mix(y, hi, k)), (edge, y))
    cut = 0.436
    a, _, c = splitCubicAtT(*curve, cut, cut + min(0.338, 1.39 * h / top))
    px, py = a[-1]
    qx, qy = c[0]
    centre = l + 0.773 * w
    shoulder = 0.694 * top
    u = top - h
    outer = path(
        (m, hi),
        (*a[1], *a[2], *a[3]),
        (mix(px, centre, 0.265), mix(py, top, 0.64), mix(px, centre, 0.54), top, centre, top),
        (mix(centre, r, 0.656), top, r, mix(shoulder, top, 0.655), r, shoulder),
        (r, bottom),
        (r - d, bottom),
        (r - d, shoulder),
        (r - d, mix(shoulder, u, 0.71), mix(centre, r - d, 0.68), u, centre, u),
        (mix(centre, qx, 0.481), u, mix(centre, qx, 0.818), mix(qy, u, 0.638), qx, qy),
        (*c[1], *c[2], *c[3]),
        (edge, mix(y, lo, k), mix(m, edge, k), lo, m, lo),
        (mix(m, l, k), lo, l, mix(y, lo, k), l, y),
        (l, mix(y, hi, k), mix(m, l, k), hi, m, hi),
    )
    return [outer, oval(l + v, lo + h, edge - v, hi - h, 0.601, hole=True)]


def high_hook(b, left, width, rise, peak, reach):
    """Turn a straight ascender to the right, with a square terminal."""
    h = min(0.9 * b.h, 0.542 * (peak - rise))
    x = left + width
    r = x + reach
    shoulder = r - 0.193 * reach
    inside = peak - h
    return [
        path(
            (left, rise - 28),
            (left, rise),
            (left, mix(rise, peak, 0.687), mix(left, shoulder, 0.328), peak, shoulder, peak),
            (r, peak),
            (r, inside),
            (shoulder, inside),
            (mix(shoulder, x, 0.689), inside, x, mix(inside, rise, 0.318), x, rise),
            (x, rise - 28),
        )
    ]


def hooked_ascender(c, key, b):
    # Match the stem where each parent exits its branch. The d, g and q
    # turn over the right bearing. The other hooks sit above their bowls.
    w, v = b.span, b.v
    rise = b.xh
    peak = b.cap + 9
    reach = 79 + 0.161 * v
    if key in 'bdgpq':
        stem = 0.942 * min(v, 0.341 * w)
        body = latin.small(key, replace(b, cap=rise))
        x = b.r - stem if key in 'dgq' else b.l
    elif key == 'h':
        stem = 0.955 * min(v, 0.34 * w)
        body = latin.small(key, replace(b, cap=rise))
        x = b.l
    else:
        stem = min(v, 0.314 * w)
        if c == 'Ƙ':
            peak = b.cap + 98
            rise = b.cap - 0.129 * b.cap
        body = latin.kay(b, b.cap if key == 'K' else b.xh, rise)
        x = b.l
    return body + high_hook(b, x, stem, rise, peak, reach)


def latin_chi(b, capital):
    """A long descending diagonal curves out at its entry and exit."""
    l, r, w = b.l, b.r, b.span
    top = b.cap if capital else b.xh
    low = b.desc * 0.891
    t = top - low
    d = min(1.087 * b.v, 0.207 * w + 0.239 * b.v)
    h = min(0.891 * b.h, 0.103 * t + 0.127 * b.h)
    # The tangent at each shoulder follows the connecting diagonal.
    # This leaves room for the tip even in Black condensed.
    shoulder = 0.155 * t + 0.119 * h
    left = l + 0.161 * w
    right = r - 0.161 * w
    tip = min(0.056 * w, 0.795 * h)
    a = top - shoulder
    z = low + shoulder
    slope = (right - left - d) / (a - z)
    back = 0.47 * shoulder
    front = 0.55 * (shoulder - h)
    rise = path((l, low), (r - d, top), (r, top), (l + d, low))
    fall = path(
        (l, top - h),
        (l, top),
        (l + tip, top),
        (mix(l + tip, left + d, 0.62), top, left + d - slope * back, a + back, left + d, a),
        (right, z),
        (right + slope * front, z - front, mix(right, r - tip, 0.481), low + h, r - tip, low + h),
        (r, low + h),
        (r, low),
        (r - tip, low),
        (mix(r - tip, right - d, 0.62), low, right - d + slope * back, z - back, right - d, z),
        (left, a),
        (left - slope * front, a + front, mix(left, l + tip, 0.481), top - h, l + tip, top - h),
    )
    return [rise, fall]


def half_o(b, upper):
    """Retain the two vertical tangents at the cut across the middle of o."""
    l, r, m, w = b.l, b.r, b.mid, b.span
    base = -b.os
    y = b.xh * 0.5
    v = min(b.thick, 0.321 * w)
    h = min(b.h, 0.47 * (y - base))
    cut = base + h
    cs = [
        path(
            (l, y),
            (l, mix(y, base, 0.604), mix(m, l, 0.615), base, m, base),
            (mix(m, r, 0.615), base, r, mix(y, base, 0.604), r, y),
            (r - v, y),
            (r - v, mix(y, cut, 0.594), mix(m, r - v, 0.608), cut, m, cut),
            (mix(m, l + v, 0.608), cut, l + v, mix(y, cut, 0.594), l + v, y),
        )
    ]
    return transform(cs, yy=-1, y=b.xh) if upper else cs


def round_hook(key, b):
    """Plant both sides of the hook on the upper arc of C, c or G."""
    body = (latin.small if key == 'c' else latin.capital)(key, b)
    # The upper-right quadrant is the closing cubic of open_round.
    curve = [tuple(p) for p in body[0].pts[-3:] + body[0].pts[:1]]
    x1 = b.l + 0.856 * b.span
    x0 = x1 - min(0.817 * b.v, 0.214 * b.span)
    y0, y1 = (splitCubic(*curve, x, False)[0][-1][1] for x in (x0, x1))
    peak = (b.xh if key == 'c' else b.cap) + 134
    r = b.r + 25
    shoulder = mix(r, x1, 0.189)
    z = peak - min(0.879 * b.h, 0.534 * (peak - y0))
    lap = 0.364 * b.h
    body.append(
        path(
            (x0, y0 - lap),
            (x0, y0),
            (x0, mix(y0, peak, 0.654), mix(x0, shoulder, 0.327), peak, shoulder, peak),
            (r, peak),
            (r, z),
            (shoulder, z),
            (mix(shoulder, x1, 0.671), z, x1, mix(y1, z, 0.69), x1, y1),
            (x1, y1 - lap),
        )
    )
    return body


def hooked_y(b, cap):
    """Continue both tangents of the right arm into a gently rising hook."""
    if cap:
        body = latin.capital('Y', b)
        top = b.cap
    else:
        body = latin.small('y', replace(b, v=min(b.v, 0.227 * b.span + 0.192 * b.v)))
        top = b.xh
    fork = body[0]
    # The six initial points run from the left tip across the crotch
    # to the stem. Trim both sides of the second diagonal at the same y.
    inner, a, d, outer = fork.pts[2:6]
    y = 0.862 * top

    def trim(u, v):
        slope = (u[0] - v[0]) / (u[1] - v[1])
        return v[0] + slope * (y - v[1]), slope

    left, sl = trim(a, inner)
    right, sr = trim(d, outer)
    h = min(0.891 * b.h, 0.166 * top)
    peak = top + 17 + 0.519 * h
    end = b.r + 78
    x = end - min(27, 0.057 * b.span)
    p = 0.587 * (peak - y)
    q = 0.601 * (peak - h - y)
    fork.pts[3:5] = [
        [left, y],
        [left + sl * p, y + p],
        [mix(left, x, 0.448), peak],
        [x, peak],
        [end, peak],
        [end, peak - h],
        [x, peak - h],
        [mix(right, x, 0.404), peak - h],
        [right + sr * q, y + q],
        [right, y],
    ]
    fork.on[3:5] = [True, False, False, True, True, True, True, False, False, True]
    return body
