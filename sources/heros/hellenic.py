"""Greek text, mathematical Greek variants, and their fixed-pitch counterparts."""

from dataclasses import replace

from fontTools.misc.bezierTools import splitCubic

from drawing import mix, oval, path, rect, ring, transform
from latin import arch, capital, cup, diagonal_cross, hook, kay, open_round, triangle


def phi(b, bottom, top, tail, head):
    # The central staff and each curved side share a budget. Keep two real
    # counters under the heavy condensed, fixed-pitch and script-size designs.
    v = min(b.v, 0.203 * b.span + 0.143 * b.v) if b.mono else min(b.v, 0.239 * b.span)
    m = b.mid
    return ring(b.l, bottom, b.r, top, v, min(b.h, 0.242 * (top - bottom)), 0.57, 0.571) + [
        rect(m - 0.496 * v, tail, m + 0.496 * v, head)
    ]


def psi(b, bottom, top, tail):
    l, r, w, m = b.l, b.r, b.span, b.mid
    v = min(b.v, 0.247 * w)
    y = mix(bottom, top, 0.394)
    h = min(b.h, 0.235 * (top - bottom))
    i = bottom + h
    k = 0.617
    d = 0.027 * w
    return [
        path(
            (l, top),
            (l + d, y),
            (l + d, mix(y, bottom, k), mix(m, l, k), bottom, m, bottom),
            (mix(m, r, k), bottom, r - d, mix(y, bottom, k), r - d, y),
            (r, top),
            (r - v, top),
            (r - v - d, y),
            (r - v - d, mix(y, i, k), mix(m, r - v - d, k), i, m, i),
            (mix(m, l + v + d, k), i, l + d + v, mix(y, i, k), l + d + v, y),
            (l + v, top),
        ),
        rect(m - 0.494 * v, tail, m + 0.494 * v, b.cap),
    ]


def omega_cap(b):
    l, r, w, m, cap = b.l, b.r, b.span, b.mid, b.cap
    top = cap + b.os * 0.835
    h, v = min(b.h, 0.207 * cap), min(b.thick, 0.31 * w)
    # Turn each shoulder into a short upright before it meets the foot.
    # The uprights have the weight of the arch, with extra room between
    # their inner edges as the stroke grows.
    gap = (0.096 + 0.018 * b.dark) * w
    x1, x2 = m - gap, m + gap
    left, right = l + 0.032 * w, r - 0.032 * w
    y = cap * 0.582
    z = h + 0.082 * cap
    j = z + 0.657 * h
    a, d = left + v, right - v
    outer = mix(z, y, 0.171) + 0.112 * h
    inner = mix(j, y, 0.171 - 0.072 * b.dark)
    rise = mix(j, y, 0.563 - 0.039 * b.dark)
    k = 0.574
    return [
        path(
            (l, 0),
            (l, h),
            (x1 - v, h),
            (x1 - v, z),
            (mix(x1 - v, left, 0.612), outer, left, mix(z, y, 0.563), left, y),
            (left, mix(y, top, k), mix(m, left, k), top, m, top),
            (mix(m, right, k), top, right, mix(y, top, k), right, y),
            (right, mix(z, y, 0.563), mix(x2 + v, right, 0.612), outer, x2 + v, z),
            (x2 + v, h),
            (r, h),
            (r, 0),
            (x2, 0),
            (x2, j),
            (mix(x2, d, 0.612), inner, d, rise, d, y),
            (d, mix(y, top - h, k), mix(m, d, k), top - h, m, top - h),
            (mix(m, a, k), top - h, a, mix(y, top - h, k), a, y),
            (a, rise, mix(x1, a, 0.612), inner, x1, j),
            (x1, 0),
        )
    ]


def greek_capital(ch, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.cap, b.v, b.h, b.mid
    if ch == "Γ":
        return [path((l, 0), (l, t), (r, t), (r, t - h), (l + v, t - h), (l + v, 0))]
    if ch in 'Δ∇':
        cs = triangle(b, t, base=True)
        return cs if ch == 'Δ' else transform(cs, yy=-1, y=t)
    if ch == "Λ":
        return triangle(b, t, cross=False)
    if ch in 'Θϴ' and b.mono:
        # In a narrow cell the free bar of Θ can almost touch the bowl
        # at the second script size. Give both thetas a little more of
        # the cell and keep the short stroke visibly wider than tall.
        gain = 0.145 * max(0, v - 0.16 * w)
        l, r, w = l - gain, r + gain, w + 2 * gain
        side = min(b.thick, 0.31 * w)
        cs = ring(l, -b.os, r, t + b.os, side, h, 0.584, 0.60)
        if ch == 'Θ':
            a, dy = min(0.389 * w, side + 0.105 * w), min(0.458 * h, 0.086 * w)
        else:
            a, dy = 0.58 * side, 0.458 * h
        return cs + [rect(l + a, 0.5 * t - dy, r - a, 0.5 * t + dy)]
    if ch in 'Θϴ':
        cs = capital('O', b)
        a = v * 0.58 if ch == 'ϴ' else min(w * 0.377, v + 0.092 * w)
        return cs + [rect(l + a, 0.5 * t - 0.458 * h, r - a, 0.5 * t + 0.458 * h)]
    if ch == 'Ξ':
        # Leave air on both sides of the shorter central bar. The long
        # horizontals need more colour than the crossbar of a closed form.
        gain = min(1, b.dark / 0.38, max(0, (0.286 - h / t) / 0.103))
        weight = min(1, max(0, (b.dark - 0.38) / 0.385))
        k = (0.124 + (0.127 if b.condensed else 0.087) * weight) * w
        h *= 1 + gain * (0.076 if b.condensed else 0.153)
        return [
            rect(l, 0, r, h),
            rect(l + k, 0.5 * t - 0.47 * h, r - k, 0.5 * t + 0.47 * h),
            rect(l, t - h, r, t),
        ]
    if ch == 'Π':
        return [
            path(
                (l, 0),
                (l, t),
                (r, t),
                (r, 0),
                (r - v, 0),
                (r - v, t - h),
                (l + v, t - h),
                (l + v, 0),
            )
        ]
    if ch == 'Σ':
        d = min(v * 1.286, w * 0.361)
        return [
            path(
                (l, 0),
                (l, 0.9 * h),
                (m + 0.085 * w - 0.674 * d, 0.51 * t),
                (l, t - 0.883 * h),
                (l, t),
                (r, t),
                (r, t - h),
                (l + d, t - h),
                (m + 0.085 * w + 0.336 * d, 0.51 * t),
                (l + d, h),
                (r, h),
                (r, 0),
            )
        ]
    if ch == 'Φ':
        return phi(b, 0.135 * t, 0.865 * t, 0, t)
    if ch == 'Ψ':
        return psi(b, 0.236 * t, t, 0)
    if ch == 'Ω':
        return omega_cap(b)
    if ch == 'ϒ':
        v = min(v, 0.291 * w)
        j = t * 0.407
        h = min(h, 0.183 * t)
        d = min(0.074 * w, 0.7 * v)
        # Match the two cubic paths through the throat, even in Thin.
        return [
            path(
                (l, t - h),
                (l, t),
                (l + d, t),
                (l + d + 0.205 * w, t, m - 0.096 * w, t - 0.161 * t, m, j + v * 0.828),
                (m + 0.096 * w, t - 0.161 * t, r - d - 0.205 * w, t, r - d, t),
                (r, t),
                (r, t - h),
                (r - d * 0.763, t - h),
                (
                    r - d * 0.763 - 0.165 * w,
                    t - h,
                    m + 0.126 * w + 0.337 * v,
                    t - h - 0.183 * t,
                    m + v * 0.496,
                    j,
                ),
                (m + v * 0.496, 0),
                (m - v * 0.496, 0),
                (m - v * 0.496, j),
                (
                    m - 0.126 * w - 0.337 * v,
                    t - h - 0.183 * t,
                    l + d * 0.763 + 0.165 * w,
                    t - h,
                    l + d * 0.763,
                    t - h,
                ),
            )
        ]
    raise KeyError(ch)


def alpha(b):
    """Open, curved leg on the right, with a round entry and narrowing joint."""
    l, r, w, t = b.l, b.r, b.span, b.xh
    base, top = -b.os, t + b.os
    v, h = min(b.v, 0.277 * w), min(b.h, 0.23 * t)
    k = 0.6
    m, y = l + 0.423 * w, t * 0.49
    x = r - 0.145 * w
    tip = r - 0.044 * w
    i = x - 0.939 * v
    # Narrow the right side of the eye towards both joins. The outer
    # edge of the leg has a vertical tangent where it turns to the foot.
    neck = i + 0.158 * v
    joint = i + 0.213 * v
    gain = min(1, b.dark / 0.38)
    high_join, low_join = (0.752 + 0.068 * gain) * t, (0.253 - 0.055 * gain) * t
    end = r - 0.034 * w
    a = l + 1.032 * v
    inner, upper, low = (a + i) * 0.5, top - h, base + h
    return [
        path(
            (tip, t),
            (tip - v, t),
            (neck, high_join),
            (mix(m, neck, 0.722), t * 0.954, mix(m, neck, 0.448), top, m, top),
            (mix(m, l, k), top, l, mix(y, top, k), l, y),
            (l, mix(y, base, k), mix(m, l, k), base, m, base),
            (mix(m, joint, 0.52), base, mix(m, joint, 0.784), 0.061 * t, joint, low_join),
            (mix(joint, end, 0.063), 0.06 * t, mix(joint, end, 0.397), base, end, base),
            (r, base),
            (r, low),
            (end, low),
            (mix(end, x, 0.784), low, x, mix(low, y, 0.324), x, y),
            (x, mix(y, t, 0.29), mix(x, tip, 0.5), 0.826 * t, tip, t),
        ),
        path(
            (inner, upper),
            (mix(inner, a, k), upper, a, mix(y, upper, k), a, y),
            (a, mix(y, low, k), mix(inner, a, k), low, inner, low),
            (mix(inner, i, 0.551), low, i, mix(y, low, 0.493), i, y),
            (i, mix(y, upper, 0.493), mix(inner, i, 0.551), upper, inner, upper),
            hole=True,
        ),
    ]


def beta(b):
    """Tall β. Both bowls spring from a common straight back."""
    l, r, w, t, m = b.l, b.r, b.span, b.cap + b.os, b.mid
    v = min(b.v, w * 0.304)
    h = min(b.h, 0.204 * t)
    x = m - 0.029 * w
    u, y, z = t * 0.772, t * 0.269, t * 0.531
    top_end, base = r - 0.094 * w, -b.os
    notch = r - (0.351 - 0.13 * b.dark) * w
    k = 0.605
    # Turn both sides of the upper shoulder at the same height. Lower
    # the junction at the foot as its counter gets narrower.
    shoulder = 0.751 * t
    joint = t * (0.117 - 0.057 * b.dark)
    a = l + v
    i = top_end - v
    return [
        path(
            (l, b.desc),
            (l, shoulder),
            (l, mix(shoulder, t, k), mix(x, l, k), t, x, t),
            (mix(x, top_end, k), t, top_end, mix(u, t, k), top_end, u),
            (top_end, mix(u, z, 0.502), mix(top_end, notch, 0.291), mix(u, z, 0.78), notch, z),
            (mix(notch, r, 0.657), mix(z, y, 0.14), r, mix(y, z, 0.522), r, y),
            (r, mix(y, base, k), mix(m, r, k), base, m, base),
            (mix(m, a, 0.364), base, mix(m, a, 0.747), mix(base, joint, 0.381), a, joint),
            (a, b.desc),
        ),
        path(
            (a, z + 0.472 * h),
            (a, shoulder),
            (a, mix(shoulder, t - h, k), mix(x, a, k), t - h, x, t - h),
            (mix(x, i, k), t - h, i, mix(u, t - h, k), i, u),
            (i, mix(u, z + 0.472 * h, k), mix(x, i, k), z + 0.472 * h, x, z + 0.472 * h),
            hole=True,
        ),
        path(
            (a, z - 0.455 * h),
            (m, z - 0.455 * h),
            (mix(m, r - v, k), z - 0.455 * h, r - v, mix(y, z - 0.455 * h, k), r - v, y),
            (r - v, mix(y, base + h, k), mix(m, r - v, k), base + h, m, base + h),
            (mix(m, a, 0.586), base + h, a, mix(y, base + h, 0.571), a, y),
            hole=True,
        ),
    ]


def curled_beta(b):
    """Medial beta. The loop returns above, clear of the lower bowl."""
    l, r, w, t, m = b.l, b.r, b.span, b.cap + b.os, b.mid
    bot = -b.os
    v = min(b.v, w * 0.256)
    h = min(0.963 * b.h, 0.131 * t)
    head = r - 0.064 * w
    peak = m + 0.081 * w
    y = 0.816 * t
    notch = 0.641 * t
    low = 0.564 * t
    a = l + v
    u = m + 0.053 * w
    k = 0.593
    return [
        path(
            (l, t * 0.434),
            (l, 0.817 * t, l + 0.142 * w, t, peak, t),
            (mix(peak, head, k), t, head, mix(y, t, k), head, y),
            (head, mix(y, notch, k), mix(peak, head, k), notch, peak, notch),
            (
                mix(peak, a, 0.468),
                notch,
                mix(peak, a, 0.702),
                notch + 0.018 * t,
                a + 0.04 * w,
                notch + 0.044 * t,
            ),
            (a, notch - 0.028 * t, a, 0.513 * t, a, 0.478 * t),
            (a + 0.105 * w, 0.542 * t, m - 0.086 * w, low, u, low),
            (mix(u, r, k), low, r, mix(0.272 * t, low, k), r, 0.272 * t),
            (r, mix(0.272 * t, bot, k), mix(m, r, k), bot, m, bot),
            (mix(m, l, 0.719), bot, l, 0.119 * t, l, 0.434 * t),
        ),
        path(
            (a + 0.072 * w, notch + 0.072 * t + 0.59 * h),
            (mix(a, peak, 0.43), mix(y, t - h, 0.479), mix(a, peak, 0.645), t - h, peak, t - h),
            (mix(peak, head - v, k), t - h, head - v, mix(y, t - h, k), head - v, y),
            (
                head - v,
                mix(y, notch + 0.786 * h, k),
                mix(peak, head - v, k),
                notch + 0.786 * h,
                peak,
                notch + 0.786 * h,
            ),
            (
                mix(peak, a, 0.511),
                notch + 0.786 * h,
                a + 0.115 * w,
                notch + 0.06 * t + 0.59 * h,
                a + 0.072 * w,
                notch + 0.072 * t + 0.59 * h,
            ),
            hole=True,
        ),
        path(
            (a, 0.391 * t - 0.366 * h),
            (a + 0.091 * w, low - 1.153 * h, m - 0.059 * w, low - h, u, low - h),
            (mix(u, r - v, k), low - h, r - v, mix(0.272 * t, low - h, k), r - v, 0.272 * t),
            (r - v, mix(0.272 * t, bot + h, k), mix(m, r - v, k), bot + h, m, bot + h),
            (mix(m, a, 0.694), bot + h, a, 0.186 * t, a, 0.391 * t - 0.366 * h),
            hole=True,
        ),
    ]


def medial_beta(b):
    """Second medial β with a complete oval at the foot.

    The small upper loop falls away from the back with a deep notch at
    the waist. The stroke returns to the left of the larger lower counter.
    """
    t = b.cap + b.os
    l, r, w, m = b.l, b.r, b.span, b.mid
    v = min(b.v, 0.289 * w)
    h = min(0.942 * b.h, 0.148 * t)
    k = 0.607
    shoulder = 0.707 * t
    waist = 0.554 * t
    bot = -b.os
    y = 0.284 * t
    z = 0.79 * t
    head = r - 0.099 * w
    peak = m + 0.025 * w
    x = m + 0.013 * w
    notch = r - 0.389 * w
    a = l + v
    p = head - v
    return [
        path(
            (l, 0.385 * t),
            (l, shoulder),
            (l, mix(shoulder, t, k), mix(peak, l, k), t, peak, t),
            (mix(peak, head, k), t, head, mix(z, t, k), head, z),
            (head, mix(z, waist, k), mix(notch, head, 0.577), waist + 0.046 * t, notch, waist),
            (mix(notch, r, 0.543), waist - 0.027 * t, r, mix(y, waist, 0.642), r, y),
            (r, mix(y, bot, k), mix(x, r, k), bot, x, bot),
            (mix(x, l, 0.751), bot, l, 0.151 * t, l, 0.385 * t),
        ),
        path(
            (a, waist + 0.387 * h),
            (a, shoulder),
            (a, mix(shoulder, t - h, 0.597), mix(peak, a, k), t - h, peak, t - h),
            (mix(peak, p, k), t - h, p, mix(z, t - h, k), p, z),
            (
                p,
                mix(z, waist + 0.491 * h, 0.928),
                mix(a, p, 0.658),
                waist + 0.515 * h,
                a,
                waist + 0.387 * h,
            ),
            hole=True,
        ),
        path(
            (a, 0.361 * t),
            (a, waist - 0.496 * h),
            (
                a + 0.124 * w,
                waist - 0.413 * h,
                m - 0.068 * w,
                waist - 0.413 * h,
                x,
                waist - 0.413 * h,
            ),
            (mix(x, r - v, k), waist - 0.413 * h, r - v, mix(y, waist - 0.413 * h, k), r - v, y),
            (r - v, mix(y, bot + h, k), mix(x, r - v, k), bot + h, x, bot + h),
            (mix(x, a, 0.634), bot + h, a, 0.216 * t, a, 0.361 * t),
            hole=True,
        ),
    ]


def delta(b):
    """Low oval and hooked ascender. A single returning ribbon for the head."""
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    v = min(b.thick, 0.317 * w)
    h = min(b.h, 0.223 * t)
    top, base = b.cap + b.os, -b.os
    z = t * 0.831
    y = (z + base) * 0.5
    k = 0.579
    a, d = l + 0.13 * w, r - 0.083 * w
    edge = top - 0.105 * t
    peak = m + 0.023 * w
    left = a + v * 0.899
    roof = top - 0.91 * h
    turn = min(roof - 0.029 * t, top - (top - z) * 0.418)
    p = l + 0.423 * w - 0.125 * v
    x = p + 0.784 * v
    j = z + 0.64 * h
    # Carry the inside of the hook into the bowl on one tangent.
    dx, dy = 0.485 * (r - x), 0.243 * (j - y)
    reach = min(0.61 * (x - left) / dx, 0.77 * (turn - j) / dy)
    u, z1 = min(p + 0.806 * v, m + 0.081 * w), z - 0.903 * h
    a1, d1 = l + v, r - v
    return [
        path(
            (d, edge),
            (d - 0.097 * w, mix(edge, top, 0.64), peak + 0.161 * w, top, peak, top),
            (mix(peak, a, 0.617), top, a, mix(turn, top, k), a, turn),
            (a, mix(turn, z, 0.423), mix(a, p, 0.29), mix(turn, z, 0.691), p, z),
            (l + 0.128 * w, z - 0.062 * t, l, mix(y, z, 0.527), l, y),
            (l, mix(y, base, k), mix(m, l, k), base, m, base),
            (mix(m, r, k), base, r, mix(y, base, k), r, y),
            (r, mix(y, j, 0.459), x + dx, j - dy, x, j),
            (x - reach * dx, j + reach * dy, left, mix(turn, j, 0.384), left, turn),
            (left, mix(turn, roof, k), mix(peak, left, 0.637), roof, peak, roof),
            (
                mix(peak, d - 0.559 * h, 0.43),
                roof,
                d - 0.097 * w - 0.45 * h,
                mix(edge, top, 0.64) - 0.89 * h,
                d - 0.559 * h,
                edge - 0.738 * h,
            ),
        ),
        path(
            (u, z1),
            (mix(u, a1, 0.574), mix(z1, y, 0.041), a1, mix(y, z1, 0.519), a1, y),
            (a1, mix(y, base + h, k), mix(m, a1, k), base + h, m, base + h),
            (mix(m, d1, k), base + h, d1, mix(y, base + h, k), d1, y),
            (d1, mix(y, z1, 0.489), mix(u, d1, 0.479), mix(z1, y, 0.227), u, z1),
            hole=True,
        ),
    ]


def epsilon(b):
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    a = l + 0.052 * w
    top, base = t + b.os, -b.os
    v = min(b.thick, 0.315 * w)
    h = min(0.937 * b.h, 0.205 * t)
    z = t * 0.507
    z1, z2 = z + 0.454 * h, z - 0.475 * h
    d = r - 0.03 * w
    u, y = t * 0.761, t * 0.237
    shoulder, foot = t * 0.863, t * 0.132
    x = m + 0.021 * w
    extent = r - 0.201 * w
    k = 0.619
    notch = l + w * (0.318 - 0.138 * b.dark)
    return [
        path(
            (d, shoulder),
            (d - 0.088 * w, mix(shoulder, top, 0.579), mix(x, d, 0.409), top, x, top),
            (mix(x, a, k), top, a, mix(u, top, k), a, u),
            (a, mix(u, z, 0.485), mix(a, notch, 0.274), mix(z, u, 0.194), notch, z),
            (mix(l, notch, 0.284), mix(z, y, 0.126), l, mix(z, y, 0.47), l, y),
            (l, mix(y, base, k), mix(x, l, k), base, x, base),
            (mix(x, r, 0.461), base, r - 0.115 * w, mix(base, foot, 0.265), r, foot),
            (r - 0.432 * h, foot + 0.819 * h),
            (r - 0.172 * w, mix(foot, base, 0.422) + h, mix(x, r, 0.369), base + h, x, base + h),
            (mix(x, l + v, k), base + h, l + v, mix(y, base + h, k), l + v, y),
            (l + v, mix(y, z2, k), mix(x, l + v, k), z2, x, z2),
            (extent, z2),
            (extent, z1),
            (x, z1),
            (mix(x, a + v, k), z1, a + v, mix(u, z1, k), a + v, u),
            (a + v, mix(u, top - h, k), mix(x, a + v, k), top - h, x, top - h),
            (
                mix(x, d, 0.374),
                top - h,
                d - 0.154 * w,
                mix(shoulder, top, 0.329) - h,
                d - 0.436 * h,
                shoulder - 0.82 * h,
            ),
        )
    ]


def tail(b, x, right, join, low):
    """The curved, open tail in zeta, xi and final sigma."""
    # Traverse the inside first, starting on the shared lower tangent.
    v = min(0.92 * b.v, (right - x) * 0.704)
    h = min(0.857 * b.h, (join - b.desc) * 0.381)
    bottom = b.desc
    cx = mix(x, right, 0.102)
    y = (join + bottom) * 0.5
    k = 0.62
    return [
        (mix(x, right - v, k), low, right - v, mix(y, low, k), right - v, y),
        (right - v, mix(y, bottom + h, k), mix(cx, right - v, k), bottom + h, cx, bottom + h),
        (cx, bottom),
        (mix(cx, right, k), bottom, right, mix(y, bottom, k), right, y),
        (right, mix(y, join, k), mix(x, right, k), join, x, join),
    ]


def zig(ch, b):
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = b.cap if ch != 'ς' else b.xh + b.os
    v = min(b.v, w * 0.292)
    h = min(b.h * 0.955, t * 0.186)
    # Let the narrow bend into each tail follow the horizontal stroke.
    # A fixed depth here leaves an extra lump in Thin.
    join = h * 0.956
    low = -0.085 * h
    x = l + 0.505 * w
    d = r - 0.072 * w
    y = {'ς': 0.489, 'ζ': 0.297, 'ξ': 0.245}[ch] * t
    k = 0.601
    start = [
        (l, y),
        (l, mix(y, low, k), mix(x, l, k), low, x, low),
        *tail(b, x, d, join, low),
        (mix(x, l + v, k), join, l + v, mix(y, join, k), l + v, y),
    ]
    if ch == 'ς':
        end = r - 0.026 * w
        x1 = l + 0.555 * w
        z = b.xh * 0.681
        i = end - 0.926 * v
        return [
            path(
                *start,
                (l + v, mix(y, t - h, k), mix(x1, l + v, k), t - h, x1, t - h),
                (mix(x1, i, k), t - h, i - 0.044 * w, mix(t - h, z, 0.335), i, z),
                (end, z),
                (end - 0.032 * w, mix(z, t, 0.67), mix(x1, end, k), t, x1, t),
                (mix(x1, l, 0.615), t, l, mix(y, t, k), l, y),
            )
        ]
    if ch == 'ζ':
        dx = min(v * 1.643, 0.489 * w)
        z = t - h
        shoulder = mix(y, z, 0.807)
        side = mix(y, z, 0.434)
        return [
            path(
                *start,
                (l + v, side, r - 0.389 * (w - v), shoulder + 0.072 * h, r, z + 0.107 * h),
                (r, t),
                (l + 0.061 * w, t),
                (l + 0.061 * w, z),
                (r - dx, z),
                (r - dx - 0.389 * (w - dx), shoulder, l, side, l, y),
            )
        ]
    # Xi's shoulders nest around a short central horizontal.
    a = l + 0.074 * w
    e = r - 0.126 * w
    end = r - 0.018 * w
    z = 0.541 * t
    h1 = min(h, 0.162 * t)
    z1, z2 = z + 0.466 * h1, z - 0.466 * h1
    u = 0.767 * t
    notch = l + (0.329 - 0.135 * b.dark) * w
    return [
        path(
            *start,
            (l + v, mix(y, z2, k), mix(m, l + v, k), z2, m, z2),
            (e, z2),
            (e, z1),
            (m, z1),
            (mix(m, a + v, k), z1, a + v, mix(u, z1, k), a + v, u),
            (a + v, mix(u, t - h1, k), mix(m, a + v, k), t - h1, m, t - h1),
            (end, t - h1),
            (end, t),
            (l + 0.023 * w, t),
            (l + 0.023 * w, t - h1),
            (notch - 0.031 * w, t - h1),
            (a + 0.051 * w, t - h1 - 0.023 * t, a, mix(u, t - h1, 0.54), a, u),
            (a, mix(u, z, 0.478), mix(a, notch, 0.321), mix(z, u, 0.145), notch, z),
            (mix(l, notch, 0.31), mix(z, y, 0.176), l, mix(z, y, 0.465), l, y),
        )
    ]


def omega(b):
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = b.xh
    v = min(0.956 * b.v, w * 0.195)
    h = min(0.945 * b.h, 0.213 * t)
    x = -b.os
    x1, x2 = l + 0.275 * w, r - 0.275 * w
    y = t * 0.417
    a = l + 0.104 * w
    d = r - 0.104 * w
    z = 0.564 * t
    j = 0.136 * t
    c = 0.445 * v
    k = 0.641
    return [
        path(
            (a, t),
            (l + 0.029 * w, t * 0.83, l, t * 0.642, l, y),
            (l, mix(y, x, k), mix(x1, l, k), x, x1, x),
            (mix(x1, m, 0.582), x, m - 0.061 * w, 0.021 * t, m, j),
            (m + 0.061 * w, 0.021 * t, mix(x2, m, 0.582), x, x2, x),
            (mix(x2, r, k), x, r, mix(y, x, k), r, y),
            (r, mix(y, t, 0.308), r - 0.033 * w, t * 0.83, d, t),
            (d - v, t),
            (d - v + 0.057 * w, 0.816 * t, r - v, 0.639 * t, r - v, y),
            (r - v, mix(y, x + h, k), mix(x2, r - v, k), x + h, x2, x + h),
            (mix(x2, m + c, k), x + h, m + c, mix(y, x + h, k), m + c, y),
            (m + c, z),
            (m - c, z),
            (m - c, y),
            (m - c, mix(y, x + h, k), mix(x1, m - c, k), x + h, x1, x + h),
            (mix(x1, l + v, k), x + h, l + v, mix(y, x + h, k), l + v, y),
            (l + v, 0.639 * t, a + v - 0.057 * w, 0.816 * t, a + v, t),
        )
    ]


def rho(b, hooked=False):
    l, r, w, t = b.l, b.r, b.span, b.xh
    if hooked:
        a = l + 0.054 * w
        v = min(b.v, w * 0.294)
    else:
        a = l
        v = min(b.v, w * 0.336)
    x = (a + r) / 2
    y = 0.493 * t
    h = b.h
    top, base = t + b.os, -b.os
    k = 0.607
    j = t * (0.223 - 0.111 * b.dark)
    tail = [(a + v, b.desc), (a, b.desc)]
    if hooked:
        e = l + 0.518 * w
        z = -0.028 * t
        tail = [
            (a + v, z),
            (a + v, mix(z, b.desc + h, k), mix(e, a + v, k), b.desc + h, e, b.desc + h),
            (r - 0.181 * w, b.desc + h),
            (r - 0.181 * w, b.desc),
            (e, b.desc),
            (mix(e, a, k), b.desc, a, mix(z, b.desc, k), a, z),
        ]
    return [
        path(
            (a, y),
            (a, mix(y, top, k), mix(x, a, k), top, x, top),
            (mix(x, r, k), top, r, mix(y, top, k), r, y),
            (r, mix(y, base, k), mix(x, r, k), base, x, base),
            (mix(x, a + v, 0.471), base, mix(x, a + v, 0.82), mix(base, j, 0.403), a + v, j),
            *tail,
        ),
        oval(a + v, base + h, r - v * 1.023, top - h, 0.6, hole=True),
    ]


def sigma(b):
    l, r, w, t = b.l, b.r, b.span, b.xh
    width = w * 0.882
    v, h = min(b.thick, width * 0.339), min(b.h, t * 0.213)
    top, bottom = t + b.os, -b.os
    x, y = l + 0.493 * width, t * 0.483
    end = l + width
    k = 0.60
    edge = l + 0.807 * width
    return [
        path(
            (x, top),
            (mix(x, l, k), top, l, mix(y, top, k), l, y),
            (l, mix(y, bottom, k), mix(x, l, k), bottom, x, bottom),
            (mix(x, end, k), bottom, end, mix(y, bottom, k), end, y),
            (end, mix(y, top, 0.467), mix(end, edge, 0.373), top - h - 0.064 * t, edge, top - h),
            (r, top - h),
            (r, top),
        ),
        oval(l + v, bottom + h, end - v, top - h, 0.606, hole=True),
    ]


def cursive_theta(b):
    l, r, w, t, v = b.l, b.r, b.span, b.cap, min(b.v, 0.275 * b.span)
    m, lo, top = b.mid, -b.os, t + b.os
    d = r - 0.139 * w
    h = min(0.961 * b.h, 0.195 * t)
    a = l + 0.029 * w
    k = 0.608
    x = m - 0.027 * w
    y = t * 0.763
    arm = 0.527 * t
    z = t * 0.25
    return [
        path(
            (l, z + 0.077 * t),
            (l, z),
            (l, mix(z, lo, k), mix(x, l, k), lo, x, lo),
            (mix(x, d, k), lo, d, mix(z, lo, k), d, z),
            (d, arm - h * 0.424),
            (r, arm - h * 0.424),
            (r, arm + h * 0.495),
            (d, arm + h * 0.495),
            (d, y),
            (d, mix(y, top, k), mix(x, d, k), top, x, top),
            (mix(x, a, k), top, a, mix(y, top, k), a, y),
            (a, mix(y, arm - h * 0.424, k), mix(x, a, k), arm - h * 0.424, x, arm - h * 0.424),
            (d - v, arm - h * 0.424),
            (d - v, z),
            (d - v, mix(z, lo + h, k), mix(x, d - v, k), lo + h, x, lo + h),
            (mix(x, l + v, k), lo + h, l + v, mix(z, lo + h, k), l + v, z),
            (l + v, z + 0.077 * t),
        ),
        path(
            (d - v, arm + h * 0.495),
            (d - v, y),
            (d - v, mix(y, top - h, k), mix(x, d - v, k), top - h, x, top - h),
            (mix(x, a + v, k), top - h, a + v, mix(y, top - h, k), a + v, y),
            (
                a + v,
                mix(y, arm + h * 0.495, k),
                mix(x, a + v, k),
                arm + h * 0.495,
                x,
                arm + h * 0.495,
            ),
            hole=True,
        ),
    ]


def open_phi(b):
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    top, base = t + b.os, -b.os
    v = min(b.v, 0.235 * w)
    h = min(b.h, t * 0.213)
    a = m - 0.43 * v
    z = t * 0.531
    inner, upper = base + h, top - h
    p = m + 0.198 * w
    gap = l + (0.321 - 0.05 * b.dark) * w
    k = 0.62
    return [
        path(
            (gap, top),
            (l + 0.112 * w, top - 0.041 * t, l, t * 0.728, l, z),
            (l, mix(z, base, k), mix(a, l, k), base, a, base),
            (a, b.desc),
            (a + v, b.desc),
            (a + v, base),
            (mix(a + v, r, k), base, r, mix(z, base, k), r, z),
            (r, mix(z, top, k), mix(p, r, k), top, p, top),
            (mix(p, a, k), top, a, mix(t * 0.661, top, k), a, t * 0.661),
            (a, inner),
            (mix(a, l + v, k), inner, l + v, mix(z, inner, k), l + v, z),
            (
                l + v,
                t * 0.697,
                l + v + 0.069 * w,
                t - 0.074 * t - 0.775 * h,
                gap + 0.321 * h,
                top - h,
            ),
        ),
        path(
            (a + v, inner),
            (mix(a + v, r - v, k), inner, r - v, mix(z, inner, k), r - v, z),
            (r - v, mix(z, upper, k), mix(p, r - v, k), upper, p, upper),
            (mix(p, a + v, k), upper, a + v, mix(t * 0.627, upper, k), a + v, t * 0.627),
            hole=True,
        ),
    ]


def partial(b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    v = min(b.thick, 0.315 * w)
    h = min(b.h, 0.179 * t)
    top, base = t + b.os, -b.os
    x, y = l + 0.453 * w, 0.301 * t
    z = 0.631 * t
    peak = m - 0.039 * w
    k = 0.615
    j = 0.499 * t
    a = l + 0.167 * w
    return [
        path(
            (a, t - 0.079 * t),
            (mix(a, peak, 0.28), t, mix(a, peak, 0.644), top, peak, top),
            (mix(peak, r, 0.71), top, r, mix(top, j, 0.309), r, j),
            (r, mix(j, base, 0.73), mix(x, r, 0.671), base, x, base),
            (mix(x, l, k), base, l, mix(y, base, k), l, y),
            (l, mix(y, z, k), mix(x, l, k), z, x, z),
            (mix(x, r - v, 0.544), z, mix(x, r - v, 0.78), mix(z, j, 0.478), r - v, j),
            (r - v, mix(j, top - h, 0.655), mix(peak, r - v, 0.713), top - h, peak, top - h),
            (
                mix(peak, a, 0.371),
                top - h,
                mix(peak, a, 0.601),
                top - h - 0.031 * t,
                a + 0.061 * w,
                t - 0.075 * t - h,
            ),
        ),
        oval(l + v, base + h, r - v * 1.042, z - h, 0.584, hole=True, cx=x),
    ]


def lower_kappa(b):
    # Cursive kappa with two swept terminals and an independent returning leg.
    l, r, w, t = b.l, b.r, b.span, b.xh
    v = min(b.v, 0.22 * w)
    h = min(b.h, t * 0.207)
    a = l + 0.173 * w
    p = a - 0.033 * w
    d = r - 0.075 * w
    m = b.mid - 0.033 * w + 0.312 * v
    y = 0.547 * t
    stem = path(
        (l, t - h),
        (l, t),
        (l + 0.019 * w, t),
        (a + v, t, a + v, t * 0.817, a + v, t * 0.694),
        (a + v, t * 0.483, p + v + 0.09 * w, t * 0.305, p + v, 0),
        (p, 0),
        (p + 0.063 * w, t * 0.275, a, t * 0.424, a, t * 0.694),
        (a, mix(t * 0.694, t - h, 0.699), a - 0.063 * w, t - h, l, t - h),
    )
    arm = path(
        (a + 0.374 * v, t * 0.292 + 0.601 * v),
        (r - 1.387 * v, t),
        (r, t),
        (a + 0.37 * v, t * 0.292 - 0.871 * v),
    )
    leg = path(
        (m - 0.702 * v, y + 0.102 * h),
        (m + 0.175 * v, y + 0.989 * h),
        (m + 0.077 * w + 0.319 * v, t * 0.181, d - 0.163 * w, h, d, h),
        (r, h),
        (r, 0),
        (d, 0),
        (d - 0.221 * w, 0, m + 0.084 * w - 0.702 * v, t * 0.157, m - 0.702 * v, y + 0.102 * h),
    )
    return [stem, arm, leg]


def digamma_small(b):
    v, h = b.v, b.h
    l, r, t = b.l, b.r, b.xh
    mid = t * 0.396
    return [
        path(
            (l, b.desc),
            (l, t),
            (r, t),
            (r, t - h),
            (l + v, t - h),
            (l + v, mid + h * 0.31),
            (r - 0.043 * b.span, mid + h * 0.31),
            (r - 0.043 * b.span, mid - 0.639 * h),
            (l + v, mid - 0.639 * h),
            (l + v, b.desc),
        )
    ]


def lower_pi(b):
    l, r, w, t = b.l, b.r, b.span, b.xh
    v, h = min(b.v, 0.256 * w), b.h
    a = l + 0.174 * w
    d = r - 0.151 * w
    y = 0.237 * t
    base = -b.os * 0.554
    p = mix(d, r, 0.668)
    x = l + 0.049 * w
    return [
        path(
            (l, t - h),
            (l, t),
            (r, t),
            (r, t - h),
            (d, t - h),
            (d, y),
            (d, mix(y, base + h, 0.663), mix(d, p, 0.323), base + h, p, base + h),
            (r, base + h),
            (r, base),
            (p, base),
            (mix(p, d - v, 0.647), base, d - v, mix(y, base, 0.634), d - v, y),
            (d - v, t - h),
            (a + v, t - h),
            (a + v, t * 0.352, x + v + 0.088 * w, t * 0.166, x + 1.044 * v, base),
            (x, base),
            (x + 0.079 * w, 0.173 * t, a, t * 0.353, a, t - h),
        )
    ]


def gamma(b):
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    d = min(b.v * 1.052, w * 0.263 + b.v * 0.175)
    v = 0.481 * d
    y = 0.024 * t
    # The right branch sets the depth of the fork. Follow its angle
    # with a gently bowed stroke on the left, above a straight drop.
    j = mix(y, t, (d - v) / (0.5 * w - v)) + 0.07 * d
    x = m - v
    return [
        path(
            (l, t),
            (l + d, t),
            (
                mix(l + d, m, 0.402),
                mix(t, j, 0.333),
                mix(l + d, m, 0.795),
                mix(t, j, 0.667),
                m + 0.032 * d,
                j,
            ),
            (r - d, t),
            (r, t),
            (m + v, y),
            (m + v, b.desc),
            (x, b.desc),
            (x, y),
            (mix(l, x, 0.795), mix(t, y, 0.667), mix(l, x, 0.402), mix(t, y, 0.333), l, t),
        )
    ]


def lambda_small(b):
    l, r, w, t = b.l, b.r, b.span, b.xh
    v = min(b.v * 1.058, 0.249 * w + 0.147 * b.v)
    h = min(b.h, 0.16 * t + 0.126 * b.h)
    top = b.cap + 0.22 * b.os
    end = l + 0.046 * w
    x = l + 0.443 * w - 0.311 * v
    y = t * 0.916
    # Find the intersection of the parallel inner edges. Bring the high
    # return into the right leg on the same tangent, inside and out.
    fraction = (w - 2 * v) / (w - v)
    tip = l + v + (x - l) * fraction
    slope = (r - x - v) / y
    outer = 0.438 * (top - y)
    inner = 0.438 * (top - h - y)
    return [
        path(
            (end, top - h),
            (end, top),
            (mix(end, x + v, 0.609), top, x + v - slope * outer, y + outer, x + v, y),
            (r, 0),
            (r - v, 0),
            (tip, y * fraction),
            (l + v, 0),
            (l, 0),
            (x, y),
            (x - slope * inner, y + inner, mix(end, x, 0.609), top - h, end, top - h),
        )
    ]


def greek_small(ch, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    if ch == "α":
        return alpha(b)
    if ch == "β":
        return beta(b)
    if ch == "γ":
        return gamma(b)
    if ch == "δ":
        return delta(b)
    if ch == "ε":
        return epsilon(b)
    if ch in 'ζξς':
        return zig(ch, b)
    if ch == 'η':
        return arch(b, down=b.desc)
    if ch == 'θ':
        k = b.cap
        return ring(l, -b.os, r, k + b.os, min(b.thick, w * 0.335), h, 0.628, 0.632) + [
            rect(l + 0.51 * v, k * 0.521 - 0.46 * h, r - 0.51 * v, k * 0.521 + 0.46 * h)
        ]
    if ch in 'ιτ':
        left = l if ch == 'ι' and not b.mono else m - v * 0.547
        right = r if ch == 'ι' else r - 0.104 * w
        top = t - 0.464 * h if ch == 'τ' else t
        cs = transform([hook(left, -0.76 * b.os, right, top, v, h * 0.963)], xx=-1, x=left + right)
        if ch == 'τ':
            cs.append(rect(l, t - h, r, t))
        if ch == 'ι' and b.mono:
            cs.append(rect(l, t - 0.919 * h, left + v * 0.49, t))
        return cs
    if ch == 'κ':
        return kay(b, t)
    if ch == 'λ':
        return lambda_small(b)
    if ch == 'μ':
        right = r - 0.114 * w
        a = min(v, 0.34 * (right - l))
        body = replace(b, r=right, v=a)
        # Keep the turned shoulder shared with u. Join its two outside
        # curves directly to the exit and descender. Overlapping the
        # stem with a second foot can trap a tiny counter in interpolation.
        bowl, = transform(arch(body), xx=-1, yy=-1, x=l + right, y=t)
        outer, back, inner, rise = [
            [tuple(bowl.pts[i]) for i in s] for s in bowl.segments() if len(s) == 4
        ]
        q, join = outer[0]
        _, c1, c2, cut = splitCubic(*back, l + a, False)[0]
        base = -0.7 * b.os
        y = max(0.188 * t, 1.232 * h)
        e = r - 0.027 * w
        lip = base + 0.932 * h
        return [
            path(
                (right, t),
                (right, y),
                (right, mix(y, lip, 0.687), mix(e, right, 0.67), lip, e, lip),
                (r, lip),
                (r, base),
                (e, base),
                (mix(e, q, 0.693), base, q, mix(join, base, 0.724), q, join),
                (*outer[1], *outer[2], *outer[3]),
                (*c1, *c2, *cut),
                (l + a, b.desc),
                (l, b.desc),
                (l, t),
                (l + a, t),
                inner[0],
                (*inner[1], *inner[2], *inner[3]),
                (*rise[1], *rise[2], *rise[3]),
                (right - a, t),
            )
        ]
    if ch == 'ν':
        d = min(v * 1.052, 0.26 * w + 0.151 * v)
        x = l + 0.48 * w
        y = 0.842 * t
        z = -b.os * 0.31
        j = 1.243 * d
        return [
            path(
                (l, t),
                (l + d, t),
                (x + 0.079 * d, j),
                (
                    mix(x + 0.079 * d, r - d, 0.568),
                    mix(j, y, 0.397),
                    r - d,
                    mix(j, y, 0.693),
                    r - d,
                    y,
                ),
                (r - d, t),
                (r, t),
                (r, y),
                (
                    r,
                    mix(z, y, 0.679),
                    mix(x + 0.511 * d, r, 0.556),
                    mix(z, y, 0.357),
                    x + 0.511 * d,
                    z,
                ),
                (x - 0.505 * d, z),
            )
        ]
    if ch == 'π':
        return lower_pi(b)
    if ch in 'ρϱ':
        return rho(b, ch == 'ϱ')
    if ch == 'σ':
        return sigma(b)
    if ch == 'υ':
        return cup(b, -b.os, t)
    if ch == 'φ':
        return open_phi(b)
    if ch == 'χ':
        return diagonal_cross(b, t, b.desc)
    if ch == 'ψ':
        return psi(b, -b.os, t, b.desc)
    if ch == 'ω':
        return omega(b)
    if ch in 'ϵ϶':
        cs = open_round(b, -b.os, b.xh + b.os)
        cs.append(rect(l + 0.598 * v, t * 0.5 - 0.439 * h, r - 0.097 * w, t * 0.5 + 0.439 * h))
        return cs if ch == 'ϵ' else transform(cs, xx=-1, x=l + r)
    if ch == 'ϑ':
        return cursive_theta(b)
    if ch == 'ϰ':
        return lower_kappa(b)
    if ch == 'ϕ':
        return phi(b, -b.os, t + b.os, b.desc, b.cap)
    if ch == 'ϖ':
        # A continuous roof, with the same top line as π. Lower the two
        # curves just far enough for a positive overlap at every weight.
        h0 = min(0.89 * h, 0.198 * t)
        return omega(replace(b, l=l + 0.043 * w, r=r - 0.043 * w, xh=t - 0.56 * h0)) + [
            rect(l, t - 0.94 * h0, r, t + 0.06 * h0)
        ]
    if ch == 'ϝ':
        return digamma_small(b)
    if ch == 'ϐ':
        return medial_beta(b) if b.variant == 'curved' else curled_beta(b)
    if ch == '∂':
        return partial(b)
    raise KeyError(ch)


def greek(ch, b):
    return greek_capital(ch, b) if ch.isupper() or ch == '∇' else greek_small(ch, b)


def math_alpha(b):
    # The crossing exposes two distinct cuts. Tuck the foot under the
    # oblique shoulder, leaving mathematical a with its straight stem.
    l, r, w, t = b.l, b.r, b.span, b.xh
    v = min(b.v, 0.263 * w)
    h = min(b.h, 0.223 * t)
    top = t + b.os
    low = -b.os
    y = t * 0.493
    k = 0.604
    m = l + 0.379 * w
    tip = r - 0.016 * w
    a = l + 0.728 * w - 0.85 * v
    d = l + 0.759 * w
    end_y = low + t * 0.052
    outer = path(
        (tip, t),
        (tip - 0.963 * v, t),
        (a + 0.067 * w, t * 0.727),
        (mix(m, a, 0.847), t * 0.977, mix(m, a, 0.491), top, m, top),
        (mix(m, l, k), top, l, mix(y, top, k), l, y),
        (l, mix(y, low, k), mix(m, l, k), low, m, low),
        (mix(m, a, 0.61), low, mix(m, a, 0.866), 0.132 * t, a + 0.046 * w, 0.272 * t),
        (a + 0.091 * w, 0.064 * t, d - 0.213 * v, low, r - 0.125 * w, low),
        (r - 0.060 * w, low, r, low + 0.046 * t, r, end_y),
        (r - 0.046 * w, end_y + 0.903 * h),
        (
            r - 0.084 * w,
            low + 0.945 * h,
            r - 0.112 * w,
            low + 0.942 * h,
            r - 0.135 * w,
            low + 0.942 * h,
        ),
        (r - 0.202 * w, low + 0.942 * h, d + 0.038 * w, 0.259 * t, d, 0.451 * t),
    )
    return [outer, oval(l + 1.031 * v, low + h, a + 0.039 * w, top - h, 0.601, hole=True)]
