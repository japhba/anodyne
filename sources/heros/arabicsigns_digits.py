"""Individually drawn Arabic-Indic and Persian lining figures."""

from dataclasses import replace
from functools import lru_cache

from fontTools.misc.bezierTools import curveCurveIntersections, splitCubicAtT

from drawing import mix, path, ring, transform


def diamond(x, y, width, height, k=0.137):
    """An ink dot with a small rounding at all four points."""
    a, d = width / (2 - k), height / (2 - k)
    p = []
    for u, v in ((0, 1), (1, 0), (0, -1), (-1, 0)):

        def corner(r, t):
            return x + a * (r * u + v * t), y + d * (r * v - u * t)

        p.append(corner(1 - k, -k))
        p.append(corner(1 - k / 3, -k / 3) + corner(1 - k / 3, k / 3) + corner(1 - k, k))
    return path(*p)


def _zero(b, persian):
    m = b.mid
    if persian:
        y = 0.482 * b.cap
        a = min(95 + 0.462 * b.v, 0.31 * b.span)
        d = 94 + 0.498 * b.v
        vx, hy = min(0.891 * b.v, 0.65 * a), min(0.933 * b.h, 0.651 * d)
        return ring(m - a, y - d, m + a, y + d, vx, hy, 0.582, 0.598)
    w = min(78 + 0.94 * b.v, 0.446 * b.span)
    return [diamond(m, 0.442 * b.cap, w, 84 + 0.981 * b.v)]


def _stem(b, kind):
    """A rightward sweep down the page, with the head cut across the nib."""
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    drift = 0.164 * w
    if kind == '1':
        l = b.mid - 0.5 * (drift + v)
    elif kind == '3':
        v = min(v, 0.201 * w + 0.035 * v)
        drift = 0.132 * w
    else:
        l += 0.083 * w * (1 - 0.634 * b.dark)
        r -= 0.084 * w * (1 - 0.61 * b.dark)
        v = min(v, 0.261 * (r - l))
        drift = 0.182 * (r - l)
    w = r - l
    x = l + drift
    a = l + v
    tip = -0.371 * b.os
    start = [
        (x, tip),
        (x - 0.027 * drift, 0.223 * t, l + 0.67 * drift, 0.708 * t, l, t - 0.256 * v),
        (a, t),
    ]
    if kind == '1':
        return [
            path(
                *start,
                (
                    a + 0.69 * drift,
                    0.706 * t,
                    x + v - 0.036 * drift,
                    0.286 * t,
                    x + v,
                    tip + 0.117 * v,
                ),
            )
        ]
    upper = 0.837 * t
    low = upper - min(h, 0.165 * t)
    head = a + 0.329 * drift
    q = a + 0.555 * drift
    y = tip + 0.117 * v
    end = [(x + v - 0.194 * drift, 0.459 * t, x + v - 0.039 * drift, 0.204 * t, x + v, y)]
    if kind == '2':
        c = mix(head, r, 0.401)
        g = min(0.902 * v, 0.213 * w)
        high = t - 0.018 * t
        z = upper - 0.013 * t
        u = low - 0.013 * t
        front = [
            (a + 0.108 * drift, 0.95 * t, a + 0.228 * drift, 0.892 * t, head, upper),
            (mix(head, c, 0.247), z + 0.003 * t, mix(head, c, 0.572), z, c, z),
            (mix(c, r - g, 0.645), z, r - g - 0.022 * w, mix(high, z, 0.711), r - g, high),
            (r, high - 0.155 * g),
            (r - 0.026 * w, mix(high, u, 0.714), mix(c, r, 0.684), u, c, u),
            (mix(c, q, 0.445), u, mix(c, q, 0.777), u + 0.004 * t, q, low),
        ]
    elif kind == '3':
        g = min(0.837 * v, 0.182 * w)
        centre = l + 0.555 * w
        left = centre - 0.5 * g
        right = centre + 0.5 * g
        c = mix(head, left, 0.473)
        d = mix(right, r - g, 0.561)
        z = upper - 0.045 * t
        u = low - 0.045 * t
        s = 0.902 * t
        notch = u + 0.064 * t
        lip = min(0.06 * w, 0.66 * g)
        lip_y = t - min(0.232 * g, 0.036 * t)
        front = [
            (a + 0.137 * drift, t - 0.059 * t, a + 0.242 * drift, 0.899 * t, head, upper),
            (head + 0.093 * (left - head), mix(z, upper, 0.284), mix(c, head, 0.616), z, c, z),
            (mix(c, left, 0.711), z, left - 0.022 * w, mix(t, z, 0.702), left, t - 0.034 * t),
            (right, t - 0.05 * t),
            (right - 0.012 * w, s),
            (right - 0.015 * w, mix(s, z, 0.707), mix(right, d, 0.327), z, d, z),
            (mix(d, r - g, 0.649), z, r - g, mix(z, s, 0.361), r - g, s),
            (r - g, 0.934 * t, r - g - 0.313 * lip, mix(s, lip_y, 0.719), r - g - lip, lip_y),
            (r - lip, t),
            (r - 0.298 * lip, 0.961 * t, r, 0.902 * t, r, 0.836 * t),
            (r, mix(0.836 * t, u, 0.713), mix(d, r, 0.668), u, d, u),
            (mix(d, centre, 0.463), u, mix(d, centre, 0.812), u + 0.019 * t, centre, notch),
            (mix(c, centre, 0.698), u + 0.019 * t, mix(c, centre, 0.614), u, c, u),
            (mix(c, q, 0.454), u, mix(c, q, 0.791), u + 0.011 * t, q, u + 0.031 * t),
        ]
    else:  # Persian four
        c = l + 0.64 * w
        j = l + 0.479 * w
        edge = r - 0.048 * w
        z = 0.647 * t
        e = min(h, 0.138 * t)
        cap = min(0.906 * v, 0.164 * w)
        top = t + b.os
        eye = mix(top, z, 0.536)
        h1 = z + e
        ankle = l + 0.692 * w
        front = [
            (a + 0.136 * drift, 0.942 * t, a + 0.248 * drift, 0.849 * t, head, h1 + 0.018 * t),
            (mix(head, j, 0.695), h1),
            (j - 0.061 * w, h1 + 0.026 * t, j - 0.079 * w, mix(h1, eye, 0.741), j - 0.079 * w, eye),
            (j - 0.079 * w, mix(eye, top, 0.64), mix(c, j - 0.079 * w, 0.617), top, c, top),
            (
                mix(c, edge, 0.551),
                top,
                edge - 0.087 * w,
                top - 0.008 * t,
                edge - 0.031 * w,
                top - 0.024 * t,
            ),
            (edge - 0.063 * w, top - e - 0.021 * t),
            (edge - 0.121 * w, top - e - 0.009 * t, mix(c, edge, 0.373), top - e, c, top - e),
            (
                mix(c, j + cap, 0.635),
                top - e,
                j + cap - 0.079 * w,
                mix(eye, top - e, 0.63),
                j + cap - 0.079 * w,
                eye,
            ),
            (
                j + cap - 0.079 * w,
                mix(eye, h1, 0.662),
                mix(ankle, j + cap - 0.079 * w, 0.511),
                h1,
                ankle,
                h1,
            ),
            (mix(ankle, r, 0.436), h1, edge - 0.054 * w, h1 + 0.031 * t, edge, h1 + 0.058 * t),
            (r, h1 + 0.058 * t - e),
            (r - 0.106 * w, z + 0.013 * t, mix(ankle, r, 0.552), z, ankle, z),
            (mix(ankle, q, 0.586), z, mix(ankle, q, 0.706), z + 0.009 * t, q, z + 0.017 * t),
        ]
    return [path(*start, *front, *end)]


@lru_cache(maxsize=448)
def _four_join(upper, lower):
    """Meet both lobes at their first intersection. Keep the same handles
    in the fourth-root index regardless of the scale of its radical.
    """
    meet = min(curveCurveIntersections(upper, lower), key=lambda p: p.t1)
    (_, u1, u2, _), _ = splitCubicAtT(*upper, meet.t1)
    (_, v1, v2, _), _ = splitCubicAtT(*lower, meet.t2)
    return u1 + u2 + meet.pt, v2 + v1 + lower[0]


def _four(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    a = l + 0.039 * w
    v = min(v, 0.277 * w)
    h = min(h, 0.192 * t)
    base = -b.os
    cap = min(0.371 * h, 0.086 * w)
    end = r - 0.244 * w
    k = 0.617
    z = 0.493 * t
    e = r - 0.211 * w
    y = 0.692 * t
    mid = l + 0.549 * w
    c = l + 0.516 * w
    bottom = 0.219 * t
    d = 0.91 * h
    shoulder = e - 0.197 * v
    high = z + d + 0.015 * t
    upper = [(a, y), (a, mix(y, z, k)), (mix(a, mid, 0.316), z), (mid, z)]
    lower = [
        (l, bottom),
        (l, 0.394 * t + 0.479 * d),
        (mix(l, shoulder, 0.568), high - 0.031 * t),
        (shoulder, high),
    ]
    return [
        path(
            (end, t),
            (mix(end, a, 0.491), t - 0.052 * t, a, 0.819 * t, a, y),
            *_four_join(tuple(upper), tuple(lower)),
            (l, mix(bottom, base, 0.65), mix(c, l, 0.636), base, c, base),
            (mix(c, r, 0.552), base, r - 0.122 * w, base + 0.029 * t, r, base + 0.071 * t),
            (r - cap, base + h + 0.069 * t),
            (mix(r, c, 0.337), base + h + 0.026 * t, mix(c, r, 0.361), base + h, c, base + h),
            (mix(c, l + v, 0.651), base + h, l + v, mix(bottom, base + h, 0.68), l + v, bottom),
            (l + v, 0.394 * t - 0.385 * d, mix(l + v, e, 0.568), z - 0.016 * t, e, z + 0.015 * t),
            (shoulder, high),
            (mix(mid, shoulder, 0.64), z + d, mix(mid, shoulder, 0.251), z + d, mid, z + d),
            (mix(mid, a + v, 0.623), z + d, a + v, mix(y, z + d, 0.692), a + v, y),
            (
                a + v,
                mix(y, t - h, 0.566),
                mix(a + v, end, 0.554),
                t - h - 0.053 * t,
                end + cap,
                t - h,
            ),
        )
    ]


def _five(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    m = b.mid
    y = 0.337 * t
    top = 0.948 * t
    base = -b.os
    v = min(v, 0.296 * w)
    h = min(h, 0.21 * t)
    k = 0.669

    def egg(x, e, high, low, hole):
        return path(
            (m, high),
            (mix(m, e, 0.577), high, e, mix(y, high, 0.469), e, y),
            (e, mix(y, low, 0.618), mix(m, e, k), low, m, low),
            (mix(m, x, k), low, x, mix(y, low, 0.619), x, y),
            (x, mix(y, high, 0.48), mix(m, x, 0.559), high, m, high),
            hole=hole,
        )

    return [egg(l, r, top, base, False), egg(l + v, r - v, top - h, base + h, True)]


def _six(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    h = min(h, 0.218 * t)
    v = min(v, 0.306 * w)
    x = r - 0.139 * w
    c = l + 0.398 * w
    y = t - 0.034 * t
    base = -0.437 * b.os
    return [
        path(
            (l, t - 0.996 * h),
            (l + 0.158 * h, t),
            (mix(l, c, 0.429), y, mix(c, l, 0.298), y, c, y),
            (mix(c, x, 0.414), y, mix(c, x, 0.822), y + 0.009 * t, x, t - 0.003 * t),
            (x + 0.004 * w, 0.71 * t, r - 0.095 * w, 0.314 * t, r, base + 0.117 * v),
            (r - v, base),
            (r - v - 0.091 * w, 0.308 * t, x - v + 0.033 * w, 0.657 * t, x - v, y - h + 0.016 * t),
            (mix(x - v, c, 0.488), y - h + 0.003 * t, mix(x - v, c, 0.784), y - h, c, y - h),
            (mix(l, c, 0.568), y - h, mix(l, c, 0.226), y - h + 0.007 * t, l, t - 0.996 * h),
        )
    ]


def _vee(b):
    l, r, w, t, v = b.l, b.r, b.span, b.cap, b.v
    d = min(1.035 * v, 0.305 * w)
    m = b.mid
    tip = min(1.235 * d * t / (w - d), 0.58 * t)
    z = -0.542 * b.os
    return [
        path(
            (l, t - 0.361 * d),
            (l + 0.952 * d, t),
            (
                l + 0.952 * d + 0.141 * w,
                mix(t, tip, 0.289),
                m - 0.082 * w,
                mix(tip, t, 0.285),
                m,
                tip,
            ),
            (
                m + 0.083 * w,
                mix(tip, t, 0.279),
                r - 0.939 * d - 0.144 * w,
                mix(t, tip, 0.282),
                r - 0.939 * d,
                t - 0.006 * t,
            ),
            (r, t - 0.371 * d),
            (
                r - 0.174 * w,
                0.663 * t,
                m + 0.47 * d + 0.087 * w,
                0.261 * t,
                m + 0.465 * d,
                z + 0.123 * d,
            ),
            (m - 0.464 * d, z),
            (m - 0.464 * d - 0.09 * w, 0.273 * t, l + 0.161 * w, 0.667 * t, l, t - 0.361 * d),
        )
    ]


def _nine(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    v = min(v, 0.269 * w)
    h = min(h, 0.196 * t)
    top = t + b.os
    x = l + 0.436 * w
    y = 0.681 * t
    z = 0.476 * t
    a = r - 0.145 * w
    q = a - v
    base = -0.37 * b.os
    end = r - v
    j = q + 0.037 * w
    k = 0.646
    return [
        path(
            (r, base + 0.157 * v),
            (a + 0.271 * (r - a), 0.261 * t, mix(a, r, 0.311), y, a, 0.791 * t),
            (a - 0.031 * w, 0.957 * t, mix(x, a, 0.656), top, x, top),
            (mix(x, l, 0.626), top, l, mix(y, top, k), l, y),
            (l, mix(y, z, 0.628), mix(x, l, 0.627), z, x, z),
            (mix(x, j, 0.57), z, mix(j, x, 0.268), z + 0.005 * t, j, z + 0.016 * t),
            (mix(j, end, 0.216), 0.33 * t, mix(j, end, 0.664), 0.109 * t, end, base),
        ),
        path(
            (q + 0.046 * w, z + h + 0.023 * t),
            (mix(q, x, 0.341), z + h + 0.006 * t, mix(x, q, 0.397), z + h, x, z + h),
            (mix(x, l + v, k), z + h, l + v, mix(y, z + h, 0.624), l + v, y),
            (l + v, mix(y, top - h, 0.612), mix(x, l + v, 0.544), top - h, x, top - h),
            (mix(x, q, 0.681), top - h, q + 0.021 * w, 0.837 * t, q + 0.046 * w, z + h + 0.023 * t),
            hole=True,
        ),
    ]


def _persian_five(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    v = min(v, 0.144 * w + 0.198 * v)
    h = min(h, 0.127 * t + 0.247 * h)
    x = b.mid
    z = -b.os
    y = 0.268 * t
    left = l + 0.284 * w
    right = r - 0.282 * w
    notch = max(z + 0.091 * t, 0.212 * t - 0.783 * h)
    hinge = 0.854 * t - 0.381 * h
    tip = x + 0.033 * w - 0.132 * v
    foot = 0.263 * t
    k = 0.65
    return [
        path(
            (l, y),
            (l, 0.536 * t, mix(l, x - 0.568 * v, 0.584), hinge - 0.145 * t, x - 0.568 * v, hinge),
            (x - 0.155 * w - 0.45 * v, t - 0.665 * h),
            (x - 0.155 * w + 0.461 * v, t),
            (x + 0.142 * w + 0.431 * v, 0.805 * t, r, 0.515 * t, r, y),
            (r, mix(y, z, k), mix(right, r, k), z, right, z),
            (mix(x, right, 0.522), z, x + 0.032 * w, z + 0.008 * t, x, notch),
            (x - 0.035 * w, z + 0.009 * t, mix(x, left, 0.498), z, left, z),
            (mix(left, l, k), z, l, mix(y, z, k), l, y),
        ),
        path(
            (tip, hinge - 0.761 * h),
            (mix(tip, l + v, 0.572), hinge - 0.196 * t, l + v, 0.509 * t, l + v, y),
            (l + v, mix(y, z + h, k), mix(left, l + v, k), z + h, left, z + h),
            (mix(left, x, 0.661), z + h, x - 0.343 * v, foot - 0.094 * t, x - 0.343 * v, foot),
            (x + 0.343 * v, foot),
            (x + 0.343 * v, foot - 0.094 * t, mix(right, x, 0.651), z + h, right, z + h),
            (mix(right, r - v, k), z + h, r - v, mix(y, z + h, k), r - v, y),
            (r - v, 0.518 * t, mix(tip, r - v, 0.527), hinge - 0.165 * t, tip, hinge - 0.761 * h),
            hole=True,
        ),
    ]


def _persian_six(b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    v = min(v, 0.293 * w)
    h = min(h, 0.211 * t)
    base = -0.34 * b.os
    a = l + 0.081 * w
    c = l + 0.616 * w
    tip = r - 0.073 * w
    y = 0.761 * t
    end = r - 0.451 * v
    d = 1.011 * v
    high = 0.626 * t + 0.267 * h
    crossing = [
        (l, base + 0.427 * h),
        (l + 0.151 * w, 0.212 * t + 0.394 * h),
        (l + 0.518 * w, 0.488 * t + 0.324 * h),
        (end, high),
    ]
    (_, c1, c2, a1), _ = splitCubicAtT(*crossing, 0.533 - 0.118 * v / w)
    _, (a2, c3, c4, _) = splitCubicAtT(*crossing, 0.533 + 0.714 * v / w)
    return [
        path(
            crossing[0],
            c1 + c2 + a1,
            (mix(a1[0], a, 0.598), a1[1] + 0.045 * t, a, 0.607 * t, a, y),
            (a, mix(y, t, 0.656), mix(c, a, 0.607), t, c, t),
            (mix(c, tip, 0.511), t, tip - 0.069 * w, t - 0.014 * t, tip, t - 0.039 * t),
            (tip - 0.231 * h, t - 1.026 * h - 0.036 * t),
            (tip - 0.111 * w, t - h - 0.014 * t, mix(c, tip, 0.401), t - h, c, t - h),
            (mix(c, a + v, 0.601), t - h, a + v, mix(y, t - h, 0.656), a + v, y),
            (a + v, mix(y, a2[1], 0.643), mix(a + v, a2[0], 0.534), a2[1] + 0.047 * t, *a2),
            c3 + c4 + crossing[-1],
            (r, high - 0.889 * h),
            (
                l + 0.518 * w + 0.551 * d,
                0.488 * t - 0.618 * h,
                l + 0.151 * w + 0.923 * d,
                0.212 * t - 0.265 * h,
                l + d,
                base,
            ),
        )
    ]


def digit(ch, b):
    # Shared 0.700 outlines remain shared. Four pairs have distinct skeletons.
    if ch in '٠۰':
        return _zero(b, ch == '۰')
    if ch in '١۱':
        return _stem(b, '1')
    if ch in '٢۲':
        return _stem(b, '2')
    if ch in '٣۳':
        return _stem(b, '3')
    if ch == '۴':
        return _stem(b, '4')
    inset = {
        '٤': 0.084,
        '٥': 0.057,
        '٦': 0.082,
        '٩': 0.082,
        '۹': 0.082,
        '۵': 0.087,
        '۶': 0.102,
    }.get(ch, 0)
    q = replace(b, l=b.l + inset * b.span, r=b.r - inset * b.span)
    if ch == '٤':
        return _four(q)
    if ch == '٥':
        return _five(q)
    if ch == '٦':
        return _six(q)
    if ch in '٧۷':
        return _vee(q)
    if ch in '٨۸':
        return transform(_vee(q), xx=-1, yy=-1, x=q.l + q.r, y=q.cap)
    if ch in '٩۹':
        return _nine(q)
    if ch == '۵':
        return _persian_five(q)
    if ch == '۶':
        return _persian_six(q)
    raise KeyError(ch)
