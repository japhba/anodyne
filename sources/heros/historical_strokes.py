"""Stroke, loop and tail variants in Latin Extended-D."""

from dataclasses import replace

from drawing import Glyph, bar, mix, path, rect, ring
from extended import regular, reserve, flip, horizontal
from geom import runs_on_line
import latin


def cross_leg(c, b, cs):
    # Read the actual declining stroke of K instead of placing a mark on
    # a fixed fraction. At small text sizes the inward end moves with it.
    t = b.cap if c.isupper() else b.xh
    y = 0.223 * t
    runs = runs_on_line(Glyph('', 0, cs), y=y)
    a, d = runs[-1]
    x = (a + d) * 0.5
    v = min(b.v, 0.314 * b.span)
    t0 = min(0.117 * b.span, 0.446 * (a - b.l - v), 0.263 * (d - a) + 52)
    t1 = 0.12 * b.span
    z = 0.747
    return [
        bar(a - t0, y - z * (x - a + t0), d + t1, y + z * (d - x + t1), min(b.v * 0.617, 0.101 * t))
    ]


def returned(b, top):
    v = min(0.976 * b.v, 0.318 * b.span)
    t = b.cap if top else b.xh
    h = min(0.896 * b.h, 0.169 * t)
    l, r, w = b.l, b.r, b.span
    z = 0.453 * t
    y = mix(z, t, 0.484)
    x = l + 0.497 * w
    a = r - 0.043 * w
    d = 0.951 * v
    k = 0.608
    end = mix(x, l, 0.892)
    start = l + 0.171 * w
    return [
        path(
            (l, t),
            (x, t),
            (mix(x, a, k), t, a, mix(y, t, k), a, y),
            (a, mix(y, z, k), mix(x, a, 0.697), z, x + 0.655 * v, z),
            (r, 0),
            (r - d, 0),
            (x - 0.336 * v, z),
            (end, z),
            (end, z + h),
            (x, z + h),
            (mix(x, a - v, k), z + h, a - v, mix(y, z + h, k), a - v, y),
            (a - v, mix(y, t - h, k), mix(x, a - v, k), t - h, x, t - h),
            (start, t - h),
        )
    ]


def round_tail(b, c):
    l, r, m, w = b.l, b.r, b.mid, b.span
    t = b.cap if c.isupper() else b.xh
    v = min(b.v, 0.304 * w)
    h = min(b.h, 0.179 * t)
    if c.isupper():
        cs = regular('O', b)
        a = m + 0.069 * w
        d = b.desc * 0.868
        s = min(0.927 * v, 0.257 * w)
        cs += [
            path(
                (a - 0.513 * s, 0.389 * h),
                (a + 0.46 * s, 0.389 * h),
                (r - 0.094 * w, d),
                (r - 0.094 * w - s, d),
            )
        ]
        if c == 'Ꝗ':
            return cs + [bar(a - 0.172 * w, d * 0.76, r - 0.013 * w, d * 0.282, 0.717 * h)]
        return cs + diagonal_return(
            b, a - 0.211 * w, d * 0.796, r + 0.36 * w, 0.194 * t, 0.452 * t, 0.366
        )
    cs = regular('q', b)
    if c == 'ꝗ':
        return horizontal(cs, b, l + 0.382 * w, r + 0.114 * w, b.desc * 0.457, 0.748)
    return cs + diagonal_return(
        b, l + 0.407 * w, b.desc + 0.046 * t, r + 0.335 * w, 0.326 * t, 0.631 * t, 0.898
    )


def diagonal_return(b, x, y, r, u, peak, slope):
    # A rising pen stroke finishes in a return at the right of Q or q.
    # A parallel pair of edges, each tangent to the turn.
    v = min(b.v * 0.758, 0.113 * b.span)
    t = v * (1 + slope * slope) ** 0.5
    k = 0.574
    q = r - 0.173 * b.span
    slope = min(slope, (u - 0.21 * t - 0.077 * b.span - y) / (q - x))
    z = y + (q - x) * slope
    head = r - 0.208 * b.span
    h = min(0.862 * v, 0.438 * (peak - u))
    inner = q - 0.356 * v
    return [
        path(
            (x, y),
            (q, z),
            (mix(q, r, k), z + slope * (r - q) * k, r, mix(u, z, 0.531), r, u),
            (r, mix(u, peak, 0.671), mix(head, r, 0.67), peak, head, peak),
            (head, peak - h),
            (mix(head, r - v, 0.723), peak - h, r - v, mix(u, peak - h, 0.645), r - v, u),
            (
                r - v,
                mix(u, z + t, 0.461),
                mix(inner, r - v, k),
                z + 0.644 * t + slope * (r - v - inner) * k,
                inner,
                z + 0.644 * t,
            ),
            (x - 0.527 * v, y + t - slope * 0.527 * v),
        )
    ]


def crossed_v(b, top):
    w = b.span
    v = min(1.031 * b.v, 0.162 * w + 0.097 * b.v)
    t = min(0.674 * v, 0.093 * w + 0.081 * b.v)
    distance = 0.08 * w + 0.801 * v
    arm = b.r - v
    q = b.mid - 0.491 * v - distance
    x = arm - distance
    return latin.vee(replace(b, v=v / 1.04), top) + [
        path(
            (q, -0.036 * top),
            (x, top + 0.036 * top),
            (x + t, top + 0.036 * top),
            (q + t, -0.036 * top),
        )
    ]


def visigothic(b, cap):
    l, w = b.l, b.span
    t = b.cap if cap else b.xh
    d = b.desc * 0.569 if cap else b.desc
    top = t + 0.271 * b.xh
    x = l + 0.407 * w
    v = min(b.v, 0.29 * w)
    y = 0.426 * (top - t) + t
    h = min(b.h, 0.106 * (top - d))
    z = replace(b, xh=t - 0.178 * b.xh, desc=d, v=v, h=h)
    high = z.xh
    arc = path(
        (x, high - h),
        (mix(x, l, 0.593), high - h, l, mix(y, high - h, 0.648), l, y),
        (l, mix(y, top, 0.646), mix(x, l, 0.653), top, x, top),
        (l + 0.629 * w, top),
        (l + 0.629 * w, top - h),
        (x, top - h),
        (mix(x, l + v, 0.651), top - h, l + v, mix(y, top - h, 0.676), l + v, y),
        (l + v, mix(y, high, 0.685), mix(x, l + v, 0.684), high, x, high),
        (x + 0.114 * w, high),
        (x + 0.114 * w, high - h),
    )
    return regular('ʒ', replace(z, variant='visigothic')) + [arc]


def strokes(c, key, b, variant):
    if c in 'ꝀꝁꝄꝅꝈꝉꝐꝑꝤꝥꝦꝧ':
        b = reserve(b, 101)
    if c in 'Ꝋꝋ':
        b = reserve(b, 87, 87)
    if c in 'Ꝍꝍ':
        b = reserve(b, 0, 188)
    if c in 'Ꝕꝕ':
        b = reserve(b, 288 if c == 'Ꝕ' else 327)
    if c in 'ꝗꝘꝙ':
        b = reserve(b, 0, 81 if c == 'ꝗ' else 241)
    if c == 'ꝇ':
        b = replace(b, l=0.182 * b.w, r=1.09 * b.w, w=round(b.w * 1.221))
    if c in 'Ꝛꝛ':
        b = replace(b, r=b.r - 0.155 * b.w, w=round(b.w * 0.845))
    l, r, w, m, v, h, a = b.l, b.r, b.span, b.mid, b.v, b.h, b.xh
    cap = c.isupper()
    t = b.cap if cap else a

    def X(f):
        return l + f * w

    if c in 'Ꜿꜿ':
        cs = flip(latin.open_round(b, -b.os, t + b.os), b)
        d = min(v * 1.032 + 0.043 * w, 0.245 * w)
        return b, cs + [rect(m - d * 0.5, t * 0.493 - d * 0.5, m + d * 0.5, t * 0.493 + d * 0.5)]
    if c in 'ꝀꝁꝂꝃꝄꝅ':
        cs = regular(key, b)
        if c in 'ꝀꝁꝄꝅ':
            length = min(v, 0.314 * w)
            z = b.cap * 0.826 if cap else (b.cap + a) * 0.5
            reach = (0.128 - 0.069 * b.dark) * w if cap else 0.128 * w
            if cap:
                z = 0.867 * b.cap
            cs = horizontal(cs, b, l - 0.132 * w, l + length + reach, z, 0.678 if cap else 0.589)
        if c in 'ꝂꝃꝄꝅ':
            cs += cross_leg(c, b, cs)
        return b, cs
    if c in 'Ꝇꝇ':
        t = b.cap
        z = 0.431 * t
        v = min(v, 0.316 * w if cap else 0.242 * w + 0.149 * v)
        h = min(0.916 * h, 0.149 * t)
        rise = 0.089 * t
        distance = 0.237 * w if cap else 0.592 * w
        end = l + distance + v
        # The step strokes are parallel, including where they enter the
        # two verticals on either side of the bend.
        gap = h + v * (rise / distance)
        cs = [
            path(
                (l, t),
                (l + v, t),
                (l + v, z + gap),
                (end, z + rise + gap),
                (end, 0),
                (end - v, 0),
                (end - v, z + rise),
                (l, z),
            )
        ]
        if cap:
            cs += [rect(end - 0.518 * v, 0, r, h)]
        return b, cs
    if c in 'Ꝉꝉ':
        if cap:
            cs = regular('L', b)
            x = l
        else:
            v = min(v, 0.474 * w)
            x = m - 0.64 * v
            cs = regular('ɩ', replace(b, l=x, cap=b.cap, xh=b.cap, v=v))
        return b, horizontal(cs, b, x - 0.191 * w, x + v + 0.191 * w, b.cap * 0.812, 0.767)
    if c in 'Ꝋꝋ':
        return b, horizontal(regular(key, b), b, l - 0.105 * w, r + 0.105 * w, t * 0.498, 0.837)
    if c in 'Ꝍꝍ':
        cs = regular(key, b)
        y = 0.811 * t
        # The small ring meets O on its upper right shoulder.
        p, q = runs_on_line(Glyph('', 0, cs), y=y)[-1]
        radius = 0.189 * w
        d = min(0.726 * v, 0.693 * radius)
        x = q - 0.173 * d + 0.812 * radius
        z = y + 0.485 * radius
        return b, cs + ring(x - radius, z - radius, x + radius, z + radius, d, d, 0.616)
    if c in 'Ꝑꝑ':
        z = 0.159 * t if cap else 0.512 * b.desc
        return b, horizontal(
            regular(key, b), b, l - 0.142 * w, l + min(v, 0.32 * w) + 0.17 * w, z, 0.708
        )
    if c in 'ꝒꝓꝔꝕ':
        return b, flourish(b, c)
    if c in 'ꝖꝗꝘꝙ':
        return b, round_tail(b, c)
    if c in 'Ꝛꝛ':
        return b, returned(b, cap)
    if c in 'Ꝝꝝ':
        h = min(0.904 * b.h, 0.174 * t)
        x = X(0.766)
        v = min(0.889 * v, 0.225 * w)
        cs = regular('2', replace(b, cap=t, r=r - 0.035 * w, h=h))
        return b, cs + [rect(x - 0.5 * v, -0.182 * t, x + 0.5 * v, 0.313 * t)]
    if c in 'Ꝟꝟ':
        return b, crossed_v(b, t)
    if c in 'Ꝣꝣ':
        return b, visigothic(b, cap)
    if c in 'ꝤꝥꝦꝧ':
        cs = regular(key, b)
        if c in 'Ꝥꝥ':
            mid = b.cap * 0.902 if cap else (b.cap + b.xh) * 0.5
            rise = 0.064 * b.cap
            s = min(0.707 * h, 0.075 * b.cap)
            return b, cs + [
                bar(l - 0.161 * w, mid - rise, l + min(v, 0.325 * w) + 0.124 * w, mid + rise, s)
            ]
        return b, horizontal(
            cs,
            b,
            l - 0.158 * w,
            l + min(v, 0.326 * w) + 0.174 * w,
            0.094 * t if cap else b.desc * 0.517,
            0.573,
        )
    if c in 'Ꝩꝩ':
        v = min(v, 0.386 * w)
        slope = (0.615 * t) / (w - v)
        thickness = min(0.941 * v, 0.275 * w)
        return b, [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, 0.385 * t + 1.316 * thickness * slope),
                (r - 1.316 * thickness, t),
                (r, t),
                (l + v, 0.385 * t),
                (l + v, 0),
            )
        ]
    raise KeyError(c)


def flourish(b, c):
    l, w, t, v, h = b.l, b.span, b.cap, b.v, b.h
    side = c in 'Ꝕꝕ'
    upper = c.isupper()
    cs = regular('P' if upper else 'p', b)
    v = min(v, 0.301 * w)
    z = 0.418 * t if upper else 0.109 * b.xh
    s = min(0.841 * v, 0.244 * w)
    h = min(h, 0.159 * t)
    if not side:
        # Give the inner turn a clear channel even in the heaviest cuts.
        y = z - 0.246 * t
        x = l - max(0.261 * w, s + 0.112 * w)
        cs += [
            path(
                (l + 0.42 * v, z + h),
                (l, z + h),
                (mix(l, x, 0.691), z + h, x, mix(y, z + h, 0.668), x, y),
                (x + s, y),
                (x + s, mix(y, z, 0.64), mix(l, x + s, 0.624), z, l, z),
                (l + 0.42 * v, z),
            )
        ]
        return cs
    # The return of a tailed P rises to the full shoulder of the bowl.
    x = l - 0.333 * w
    y = t if upper else b.xh
    p = l - 0.071 * w
    bottom = mix(z, y, 0.362)
    return cs + [
        path(
            (x - 0.231 * w, y),
            (x + 0.055 * w, y),
            (x + 0.88 * s, y, x + s, mix(bottom, y, 0.601), x + s, bottom),
            (x + s, mix(bottom, z + h, 0.707), mix(p, x + s, 0.686), z + h, p, z + h),
            (l + 0.372 * v, z + h),
            (l + 0.372 * v, z),
            (p, z),
            (mix(p, x, 0.577), z, x, mix(bottom, z, 0.689), x, bottom),
            (x, mix(bottom, y - h, 0.768), x - 0.09 * w, y - h, x - 0.231 * w, y - h),
        )
    ]
