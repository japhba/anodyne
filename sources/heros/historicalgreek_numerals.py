"""Greek kai, stigma, koppa and sampi in both cases."""

from math import hypot

from fontTools.misc.bezierTools import cubicPointAtT, splitCubicAtT

from drawing import mix, path


def _kai(b, t, upper):
    """Continue the lower diagonal of kappa into a deep return."""
    l, r, w = b.l, b.r, b.span
    v = min(b.v, 0.302 * w)
    d = min(v * 1.253, 0.388 * w)
    a = l + v
    j = (0.353 if upper else 0.371) * t
    cut = mix(a, r, 0.34)
    y = j + (t - j) * (cut - a) / (r - a)
    end = l + 0.043 * w
    c = l + 0.435 * w
    z = b.desc * (0.79 if b.small else 1.027 if upper else 0.911)
    h = min(0.958 * b.h, -0.511 * z)
    lift = -0.221 * z
    inside = r - 1.009 * d
    return [
        path(
            (l, 0),
            (l, t),
            (a, t),
            (a, min(0.953 * t, j + d * (t - j) / (r - a))),
            (r - 0.017 * w - d, t),
            (r - 0.017 * w, t),
            (cut, y),
            (r, 0),
            (r - 0.047 * w, 0.652 * z, mix(c, r, 0.579), z, c, z),
            (mix(c, end, 0.406), z, mix(c, end, 0.842), z + 0.069 * lift, end, z + lift),
            (end, z + lift + h),
            (mix(end, c, 0.278), z + h + 0.371 * lift, mix(end, c, 0.573), z + h, c, z + h),
            (mix(c, inside, 0.626), z + h, inside - 0.027 * w, 0.684 * (z + h), inside, 0),
            (cut - 0.68 * v, y - 0.79 * v),
            (a, j),
            (a, 0),
        )
    ]


def _stigma(b, t, upper):
    # Both cases have the same pen entry. The capital ends in a short
    # vertical. The small letter takes the lower arc into an open curl.
    l, r, w = b.l, b.r, b.span
    v = min(b.thick, 0.31 * w)
    h = min(b.h, 0.213 * t)
    top = t + b.os
    x = l + 0.641 * w
    y = (0.584 if upper else 0.473) * t
    k = 0.619
    start = [
        (r, top - 0.044 * t),
        (mix(r, x, 0.276), top - 0.016 * t, mix(r, x, 0.648), top, x, top),
        (mix(x, l, k), top, l, mix(y, top, k), l, y),
    ]
    end = [
        (l + v, mix(y, top - h, k), mix(x, l + v, k), top - h, x, top - h),
        (
            mix(x, r, 0.427),
            top - h,
            r - 0.172 * w,
            top - h - 0.018 * t,
            r - 0.095 * h,
            top - h - 0.043 * t,
        ),
    ]
    if upper:
        a = l + 0.727 * w
        d = min(0.953 * v, 0.238 * w)
        low = 0.217 * t
        join = low + h
        return [
            path(
                *start,
                (l, mix(y, low, k), mix(a - d, l, k), low, a - d, low),
                (a - d, 0),
                (a, 0),
                (a, join),
                (mix(a, l + v, k), join, l + v, mix(y, join, k), l + v, y),
                *end,
            )
        ]
    tail = r - 0.051 * w
    base = b.desc * 0.94
    low = -0.021 * t
    join = low + h
    c = l + 0.426 * w
    m = l + 0.445 * w
    e = l + 0.174 * w
    d = min(0.91 * v, 0.271 * w)
    h1 = min(0.882 * h, -0.494 * base)
    rise = 0.026 * t
    q = -0.342 * abs(base) + 0.118 * h
    return [
        path(
            *start,
            (l, mix(y, low, k), mix(c, l, k), low + 0.032 * t, c, low),
            (mix(c, tail - d, 0.626), low - 0.017 * t, tail - d, mix(q, low, k), tail - d, q),
            (tail - d, mix(q, base + h1, k), mix(m, tail - d, k), base + h1, m, base + h1),
            (
                mix(m, e, 0.387),
                base + h1,
                mix(m, e, 0.701),
                base + h1 + 0.162 * rise,
                e,
                base + h1 + rise,
            ),
            (e, base + rise),
            (mix(m, e, 0.627), base + 0.086 * rise, mix(m, e, 0.392), base, m, base),
            (mix(m, tail, k), base, tail, mix(q, base, k), tail, q),
            (tail, mix(q, join, k), mix(c, tail, k), join - 0.037 * t, c, join),
            (mix(c, l + v, k), join + 0.018 * t, l + v, mix(y, join, k), l + v, y),
            *end,
        )
    ]


def _koppa(b, upper):
    """The small koppa has a sloping middle and a full descender."""
    l, r, w = b.l, b.r, b.span
    top = b.cap + b.os
    low = -0.44 * b.os if upper else b.desc
    total = top - low
    d = min(1.041 * b.v, 0.341 * w)
    h = min(b.h, 0.148 * total)
    stroke = min(0.963 * h, 0.137 * total)
    slope = 0 if upper else 0.19
    k = l + 0.057 * w
    y = 0.5 * (top + low) - (0.5 * w - (k - l)) * slope
    a = k + 0.118 * total + 0.029 * w
    touch = top - 0.129 * total - 0.646 * stroke
    c = l + 0.113 * w
    dx = 0.204 * stroke
    inset = k + d - 0.195 * h
    # End both diagonals in equivalent turns. Joining the reflected ends
    # supplies both edges of the crossbar with exactly the same slope.
    high = y + 0.5 * h + (inset - k) * slope
    ii = 0.616 * (top - stroke - touch)
    io = 0.538 * (top - touch)
    inside = a + ii * (a - k) / (touch - y - 0.112 * h)
    outside = a + d + io * (a + d - inset) / (touch - high)
    half = [
        (k, y - 0.5 * h),
        (k, y + 0.112 * h),
        (a, touch),
        (inside, touch + ii, mix(c, a, 0.647), top - stroke, c, top - stroke),
        (
            mix(c, l, 0.466),
            top - stroke,
            l + dx + 0.017 * w,
            top - stroke - 0.007 * total,
            l + dx,
            top - stroke - 0.015 * total,
        ),
        (l, top - 0.017 * total),
        (l + 0.025 * w, top - 0.008 * total, mix(c, l, 0.434), top, c, top),
        (mix(c, a + d, 0.744), top, outside, touch + io, a + d, touch),
        (inset, high),
    ]

    def opposite(node):
        return tuple((top + low if i % 2 else l + r) - v for i, v in enumerate(node))

    return [path(*half, *(opposite(node) for node in half))]


def _ribs(curve, ribs, thickness, slope):
    """Interrupt the inner curve at each rib's actual line of contact."""

    def intercept(t):
        x, y = cubicPointAtT(*curve, t)
        return y - slope * x

    def crossing(value):
        lo, hi = 0, 1
        for _ in range(19):
            t = (lo + hi) / 2
            if intercept(t) < value:
                lo = t
            else:
                hi = t
        return (lo + hi) / 2

    z = hypot(1, slope)
    times = []
    cuts = []
    for pos, x in ribs:
        y0 = intercept(pos)
        a = 0.5 * thickness * z
        times.extend((crossing(y0 - a), crossing(y0 + a)))
        y = y0 + slope * x
        dy = 0.5 * thickness / z
        dx = dy * slope
        cuts.extend([(x + dx, y - dy), (x - dx, y + dy)])
    first, _, middle, _, last = splitCubicAtT(*curve, *times)
    return [
        first[1] + first[2] + first[3],
        *cuts[:2],
        middle[0],
        middle[1] + middle[2] + middle[3],
        *cuts[2:],
        last[0],
        last[1] + last[2] + last[3],
    ]


def _sampi(b, upper):
    # The upper case enters horizontally from the left. The small sign
    # sweeps over the bars and descends well below the baseline.
    l, r, w = b.l, b.r, b.span
    top = b.cap + b.os
    z = 0 if upper else b.desc
    total = top - z
    y = z + (0.374 if upper else 0.396) * total
    v = min(b.thick, 0.291 * w)
    h = min(b.h, 0.17 * total)
    x = r - 0.114 * w
    if upper:
        c = l + 0.373 * w
        start = [
            (l, top - 0.079 * total),
            (mix(l, c, 0.269), top - 0.026 * total, mix(l, c, 0.615), top, c, top),
            (mix(c, r, 0.652), top, r, mix(y, top, 0.618), r, y),
        ]
        end = [
            (
                mix(l, c, 0.627),
                top - h,
                mix(l, c, 0.398),
                top - h - 0.039 * total,
                l + 0.516 * h,
                top - h - 0.074 * total,
            )
        ]
        curve = (
            (r - v, y),
            (r - v, mix(y, top - h, 0.628)),
            (mix(c, r - v, 0.637), top - h),
            (c, top - h),
        )
        ribs = ((0.205, l + 0.393 * w), (0.531, l + 0.187 * w))
        slope = 0.558
    else:
        start = [
            (l + 0.154 * h, top),
            (mix(l, r, 0.728), top - 0.071 * total, r, mix(y, top, 0.577), r, y),
        ]
        end = []
        curve = (
            (r - v, y),
            (r - v, mix(y, top - h, 0.582)),
            (mix(l, r - v, 0.711), top - h - 0.064 * total),
            (l, top - h),
        )
        ribs = ((0.177 - 0.023 * b.dark, l + 0.348 * w), (0.411 + 0.057 * b.dark, l + 0.188 * w))
        slope = 0.324
    d = min((0.893 if upper else 0.864) * h, 0.272 * (top - h - y) + 0.022 * w)
    return [
        path(
            *start,
            (r, mix(y, z, 0.365), r - 0.037 * w, mix(y, z, 0.749), x, z),
            (x - v, z),
            (r - v - 0.039 * w, mix(y, z, 0.735), r - v, mix(y, z, 0.352), r - v, y),
            *_ribs(curve, ribs, d, slope),
            *end,
        )
    ]


def cursive(ch, b):
    upper = ch.isupper()
    t = b.cap if upper else b.xh
    if ch in "Ϗϗ":
        return _kai(b, t, upper)
    if ch in "Ϛϛ":
        return _stigma(b, t, upper)
    if ch in "Ϟϟ":
        return _koppa(b, upper)
    if ch in "Ϡϡ":
        return _sampi(b, upper)
    raise KeyError(ch)
