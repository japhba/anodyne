"""Ksi, zemlya, dzelo, the two monograph uks and rounded ve."""

from dataclasses import replace

from drawing import mix, path, rect, ring, transform
from slavonic_historical import _dzwe


def _ksi(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    top = t + b.os
    v = min(b.thick, 0.273 * w)
    h = min(b.h, 0.19 * t)
    a = l + 0.038 * w
    e = r - 0.017 * w
    mid = l + 0.492 * w
    x = l + 0.528 * w
    y = 0.523 * t
    z = 0.038 * t
    base = b.desc
    low = mix(base, z, 0.479)
    d = min(h, 0.376 * (z - base))
    knee = l + 0.312 * w
    k = 0.647
    start = r - 0.047 * w
    tip = l + 0.206 * w
    u = 0.765 * t
    j = 0.289 * t
    notch = mix(x, e, 0.49 + 0.123 * b.dark)
    hi = y + 0.446 * h
    lo = y - 0.461 * h
    p = path(
        (a, 0.92 * t),
        (mix(a, mid, 0.242), top - 0.024 * t, mix(a, mid, 0.608), top, mid, top),
        (mix(mid, e, k), top, e, mix(u, top, k), e, u),
        (e, mix(u, y, 0.568), mix(notch, e, 0.601), y + 0.042 * t, notch, y),
        (mix(notch, r, 0.666), y - 0.041 * t, r, mix(j, y, 0.574), r, j),
        (r, mix(j, z, 0.668), mix(x, r, 0.677), z, x, z),
        (mix(l + v, x, 0.304), z, l + 0.847 * v, mix(low, z, 0.649), l + 0.847 * v, low),
        (
            l + 0.847 * v,
            mix(low, base + d, 0.691),
            mix(knee, l + 0.847 * v, k),
            base + d,
            knee,
            base + d,
        ),
        (
            mix(knee, start, 0.627),
            base + d,
            start - 0.117 * w,
            base + d + 0.026 * t,
            start,
            base + d - 0.014 * t,
        ),
        (start, base - 0.027 * t),
        (start - 0.127 * w, base + 0.009 * t, mix(knee, start, 0.634), base, knee, base),
        (mix(knee, l, k), base, l, mix(low, base, 0.657), l, low),
        (l, mix(low, z + d, 0.662), mix(x, l, 0.684), z + d, x, z + d),
        (mix(x, r - v, 0.651), z + d, r - v, mix(j, z + d, 0.666), r - v, j),
        (r - v, mix(j, lo, k), mix(x, r - v, k), lo, x, lo),
        (tip, lo),
        (tip, hi),
        (mid, hi),
        (mix(mid, e - v, k), hi, e - v, mix(u, hi, k), e - v, u),
        (e - v, mix(u, top - h, k), mix(mid, e - v, k), top - h, mid, top - h),
        (
            mix(a, mid, 0.662),
            top - h,
            mix(a, mid, 0.453),
            top - h - 0.023 * t,
            a + min(0.097 * w, 0.482 * h),
            0.923 * t - h,
        ),
    )
    # A forked head tucks into the upper bowl.
    left = l + 0.161 * w
    right = r - 0.095 * w
    high = top + 106 + 0.249 * h
    arm = min(0.753 * v, 0.189 * w)
    y0 = top - 0.443 * h
    j = x + 0.043 * w
    c = right - 0.092 * w
    u = high - 0.823 * arm
    accent = path(
        (left, high),
        (left + arm, high),
        (j, top + 0.035 * t),
        (mix(j, c, 0.347), mix(top, high, 0.804), mix(j, c, 0.515), high, c, high),
        (right, high),
        (right, u),
        (c, u),
        (mix(j, c, 0.451), u, mix(j, c, 0.34), top + 0.046 * t, j + 0.369 * arm, y0),
        (j - 0.437 * arm, y0),
    )
    return [p, accent]


def _zemlya(b, crossed):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.273 * w)
    h = min(b.h, 0.192 * t)
    y = 0.087 * t
    a = l + 0.065 * w
    e = r - 0.021 * w
    base = b.desc + 0.011 * t
    d = min(h, 0.391 * (y - base))
    knee = mix(y, base, 0.498)
    c = l + 0.634 * w
    diag = min(1.218 * v, 0.348 * w)
    k = 0.648
    p = path(
        (l, t - h),
        (l, t),
        (e, t),
        (e, t - 0.885 * h),
        (l + diag, y),
        (c, y),
        (mix(c, r, k), y, r, mix(knee, y, k), r, knee),
        (r, mix(knee, base, k), mix(c, r, k), base, c, base),
        (mix(a, c, 0.562), base, mix(a, c, 0.244), base + 0.036 * t, a, base - 0.022 * t),
        (a, base + d - 0.013 * t),
        (mix(a, c, 0.291), base + d + 0.034 * t, mix(c, a, 0.421), base + d, c, base + d),
        (mix(c, r - v, 0.661), base + d, r - v, mix(knee, base + d, 0.673), r - v, knee),
        (r - v, mix(knee, y - d, 0.662), mix(c, r - v, 0.656), y - d, c, y - d),
        (l, y - d),
        (l, y - 0.12 * d),
        (e - diag, t - h),
    )
    if not crossed:
        return [p]
    z = 0.536 * t
    return [p, rect(l + 0.034 * w, z - 0.417 * h, r - 0.106 * w, z + 0.417 * h)]


def _monograph(b, upper, cap, tall=False):
    l, r, w = b.l, b.r, b.span
    t = b.cap if upper else cap
    x = b.mid
    top = t * 0.56 + (0 if upper else 0.52 * b.os)
    v, h = min(b.thick, 0.255 * w), min(b.h, 0.193 * t)
    if upper or tall:
        cs = ring(l, -b.os, r, top, v, h, 0.611, 0.612)
        d = min(1.161 * b.v, 0.273 * w)
        a = l + (0.069 if upper else 0.021) * w
        z = top - 0.36 * h
        e = r - (a - l)
        cs.append(
            path(
                (a, t),
                (a + d, t),
                (x, z + 0.787 * d),
                (e - d, t),
                (e, t),
                (x + 0.4 * d, z),
                (x - 0.4 * d, z),
            )
        )
        if upper:
            cs.append(rect(x - 0.442 * v, 0.282 * t, x + 0.442 * v, top - 0.176 * h))
        return cs
    # Lowercase monograph uk has a curved crossover and unequal terminals.
    tip = t
    y = 0.487 * t
    left = l + 0.06 * w
    right = r - 0.044 * w
    u = t - 0.139 * t
    z = 0.214 * t
    bottom = -b.os
    a = x - 0.788 * v
    e = x + 0.788 * v
    return [
        path(
            (l, u),
            (l + v, u),
            (l + v, mix(y, u, 0.532), mix(x, l + v, 0.573), y + 0.142 * t, x, y + 0.673 * v),
            (mix(x, r - v, 0.632), y + 0.142 * t, r - v, mix(y, tip, 0.525), r - v, tip),
            (r, tip),
            (r, mix(y, tip, 0.43), mix(r, e, 0.588), y + 0.064 * t, e, y),
            (mix(e, right, 0.625), y - 0.068 * t, right, mix(z, y, 0.497), right, z),
            (right, mix(z, bottom, 0.642), mix(x, right, 0.63), bottom, x, bottom),
            (mix(x, left, 0.64), bottom, left, mix(z, bottom, 0.648), left, z),
            (left, mix(z, y, 0.501), mix(a, left, 0.606), y - 0.06 * t, a, y),
            (mix(a, l, 0.572), y + 0.062 * t, l, mix(y, u, 0.474), l, u),
        ),
        path(
            (x, y - 0.632 * v),
            (
                mix(x, right - v, 0.677),
                y - 0.632 * v - 0.069 * t,
                right - v,
                mix(z, y - 0.632 * v, 0.441),
                right - v,
                z,
            ),
            (
                right - v,
                mix(z, bottom + h, 0.65),
                mix(x, right - v, 0.662),
                bottom + h,
                x,
                bottom + h,
            ),
            (mix(x, left + v, 0.644), bottom + h, left + v, mix(z, bottom + h, 0.666), left + v, z),
            (
                left + v,
                mix(z, y - 0.632 * v, 0.523),
                mix(x, left + v, 0.66),
                y - 0.632 * v - 0.063 * t,
                x,
                y - 0.632 * v,
            ),
            hole=True,
        ),
    ]


def _ve(b, cap):
    l, r, w = b.l, b.r, b.span
    top = cap + b.os
    base = -b.os
    v, h = min(b.thick, 0.252 * w), min(b.h, 0.134 * cap)
    a = r - 0.028 * w
    y = 0.477 * cap
    z = 0.651 * cap
    d = 0.394 * cap
    u = 0.826 * cap
    low = 0.182 * cap
    x = l + 0.584 * w
    k = 0.641
    return [
        path(
            (l, y),
            (l, mix(y, top, 0.67), mix(x, l, 0.73), top, x, top),
            (mix(x, a, k), top, a, mix(u, top, k), a, u),
            (a, mix(u, z, k), mix(x, a, 0.634), z, x, z),
            (
                mix(x, l + v, 0.477),
                z,
                mix(l + v, x, 0.268),
                z + 0.009 * cap,
                l + v,
                z + 0.046 * cap,
            ),
            (l + 0.953 * v, mix(y, z, 0.574), l + 0.927 * v, mix(y, z, 0.318), l + 0.927 * v, y),
            (l + 0.927 * v, 0.446 * cap, l + 0.941 * v, 0.403 * cap, l + v, d - 0.06 * cap),
            (mix(l + v, x, 0.233), d - 0.02 * cap, mix(x, l + v, 0.493), d, x, d),
            (mix(x, r, k), d, r, mix(low, d, k), r, low),
            (r, mix(low, base, k), mix(x, r, 0.648), base, x, base),
            (mix(x, l, 0.71), base, l, mix(y, base, 0.676), l, y),
        ),
        path(
            (l + v + 0.063 * w, z + h + 0.022 * cap),
            (
                l + v + 0.107 * w,
                mix(z + h, top - h, 0.628),
                mix(x, l + v, 0.644),
                top - h,
                x,
                top - h,
            ),
            (mix(x, a - v, 0.634), top - h, a - v, mix(u, top - h, k), a - v, u),
            (a - v, mix(u, z + h, k), mix(x, a - v, 0.615), z + h, x, z + h),
            (
                mix(x, l + v, 0.398),
                z + h,
                mix(l + v, x, 0.321),
                z + h + 0.013 * cap,
                l + v + 0.063 * w,
                z + h + 0.022 * cap,
            ),
            hole=True,
        ),
        path(
            (l + v + 0.052 * w, d - h - 0.033 * cap),
            (mix(l + v, x, 0.313), d - h - 0.007 * cap, mix(x, l + v, 0.432), d - h, x, d - h),
            (mix(x, r - v, k), d - h, r - v, mix(low, d - h, k), r - v, low),
            (r - v, mix(low, base + h, k), mix(x, r - v, k), base + h, x, base + h),
            (
                mix(x, l + v, 0.687),
                base + h,
                l + v + 0.082 * w,
                mix(base + h, d - h, 0.617),
                l + v + 0.052 * w,
                d - h - 0.033 * cap,
            ),
            hole=True,
        ),
    ]


def curved(ch, upper, b, cap):
    if ch == 'Ѯ':
        return _ksi(b)
    if ch in 'ꙀꙂ':
        return _zemlya(b, ch == 'Ꙃ')
    if ch == 'Ꙅ':
        return transform(_dzwe(replace(b, desc=-b.os)), xx=-1, x=b.l + b.r)
    if ch in 'Ꙋᲈ':
        return _monograph(b, upper, cap, ch == 'ᲈ')
    if ch == 'ᲀ':
        return _ve(b, cap)
    raise KeyError(ch)
