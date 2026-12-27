"""Lining and oldstyle numerals, with the same figures for fractions and maths."""

from drawing import bar, clamp, mix, oval, path, ring, transform


NAMES = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")


def three(b, low, top):
    """Two distinct lobes. This also supplies Cyrillic Ze."""
    l, r, w = b.l, b.r, b.span
    v = min(b.thick, w * 0.322)
    t = top - low
    h = min(b.h, 0.202 * t)
    a, d = l + 0.044 * w, r - 0.051 * w
    waist = low + 0.522 * t
    shoulder, foot = top - 0.282 * t, low + 0.306 * t
    u, y = top - 0.239 * t, low + 0.266 * t
    x, j = l + 0.496 * w, l + 0.482 * w
    notch = r - (0.31 - 0.138 * b.dark) * w
    k = 0.62
    z = l + 0.363 * w
    t1 = waist + 0.468 * h
    t2 = waist - 0.461 * h
    # Keep both white spaces open even on the light-on-dark caption master.
    return [
        path(
            (a, shoulder),
            (a + 0.014 * w, mix(shoulder, top, k), mix(a, x, 0.39), top, x, top),
            (mix(x, d, k), top, d, mix(u, top, k), d, u),
            (d, mix(u, waist, 0.478), mix(d, notch, 0.366), mix(u, waist, 0.80), notch, waist),
            (mix(r, notch, 0.364), mix(y, waist, 0.836), r, mix(y, waist, 0.521), r, y),
            (r, mix(y, low, k), mix(j, r, k), low, j, low),
            (mix(j, l, k), low, l + 0.011 * w, mix(foot, low, 0.67), l, foot),
            (l + 0.973 * v, foot),
            (l + v, mix(foot, low + h, k), mix(j, l + v, k), low + h, j, low + h),
            (mix(j, r - v, k), low + h, r - v, mix(y, low + h, k), r - v, y),
            (r - v, mix(y, t2, 0.635), mix(j, r - v, 0.61), t2, j, t2),
            (z, t2),
            (z, t1),
            (x, t1),
            (mix(x, d - v, k), t1, d - v, mix(u, t1, 0.618), d - v, u),
            (d - v, mix(u, top - h, k), mix(x, d - v, k), top - h, x, top - h),
            (
                mix(x, a + v, k),
                top - h,
                a + v,
                mix(shoulder, top - h, 0.607),
                a + 0.973 * v,
                shoulder,
            ),
        )
    ]


def six(b, low, top):
    l, r, w, m, v = b.l, b.r, b.span, b.mid, min(b.thick, b.span * 0.336)
    t = top - low
    h = min(b.h, t * 0.207)
    end, a = r - 0.038 * w, top - (0.267 - 0.041 * b.dark) * t
    z = low + (0.61 + 0.058 * b.dark) * t
    cy = (z + low) * 0.5
    x = m + 0.038 * w
    cx = m + 0.052 * w
    k = 0.599
    # Lift the join of the bowl with the left stem as the eye grows
    # heavier. A deep notch leaves a hairline across the corner.
    knee = z - max(0.094, 0.168 - 0.123 * b.dark) * t
    start = l + 0.973 * v
    p = mix(start, cx, 0.247)
    shoulder = 0.686 + max(0, 0.39 - b.dark) * 0.201
    return [
        path(
            (end, a),
            (end - 0.032 * w, mix(a, top, 0.66), mix(x, end, 0.581), top, x, top),
            (mix(x, l, 0.746), top, l, top - 0.187 * t, l, low + 0.461 * t),
            (l, low + 0.146 * t, mix(l, m, 0.265), low, m, low),
            (mix(m, r, k), low, r, mix(cy, low, k), r, cy),
            (r, mix(cy, z, k), mix(cx, r, k), z, cx, z),
            (mix(cx, start, 0.49), z, p, mix(knee, z, 0.684), start, knee),
            (start, mix(knee, top - h, 0.635), mix(x, start, shoulder), top - h, x, top - h),
            (mix(x, end - v, k), top - h, end - v, mix(a, top - h, 0.62), end - 0.95 * v, a),
        ),
        oval(l + 1.034 * v, low + h, r - v, z - h, 0.583, hole=True),
    ]


def eight(b, low, top):
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = top - low
    h = min(b.h * 0.953, 0.207 * t)
    v = min(b.v * 1.019, w * 0.324)
    a, d = l + 0.052 * w, r - 0.052 * w
    y, u, z = low + 0.27 * t, low + 0.762 * t, low + 0.523 * t
    k = 0.604
    pinch = (0.313 - 0.129 * b.dark) * w
    ca, cd = l + pinch, r - pinch
    outer = path(
        (m, top),
        (mix(m, d, k), top, d, mix(u, top, k), d, u),
        (d, mix(u, z, 0.478), mix(d, cd, 0.328), mix(u, z, 0.805), cd, z),
        (mix(r, cd, 0.328), mix(y, z, 0.805), r, mix(y, z, 0.478), r, y),
        (r, mix(y, low, k), mix(m, r, k), low, m, low),
        (mix(m, l, k), low, l, mix(y, low, k), l, y),
        (l, mix(y, z, 0.478), mix(l, ca, 0.328), mix(y, z, 0.805), ca, z),
        (mix(a, ca, 0.328), mix(u, z, 0.805), a, mix(u, z, 0.478), a, u),
        (a, mix(u, top, k), mix(m, a, k), top, m, top),
    )
    return [
        outer,
        oval(a + 0.952 * v, z + 0.49 * h, d - 0.952 * v, top - h, 0.576, hole=True),
        oval(l + v, low + h, r - v, z - 0.49 * h, 0.582, hole=True),
    ]


def two(b, low, top):
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = top - low
    v, h = min(b.thick, 0.307 * w), min(b.h, t * 0.197)
    start, end = l + 0.032 * w, r - 0.012 * w
    shoulder, y = top - 0.352 * t, top - 0.298 * t
    x = m + 0.029 * w
    k = 0.63
    along = 0.533
    slope = (0.375 + 0.074 * b.dark) * t / w
    z = low + (0.418 - 0.029 * b.dark) * t
    arm = (0.551 - 0.086 * b.dark) * h
    foot = l + v * (1.031 + 0.234 * b.dark)
    cut = low + min(1.134 * h, 0.20 * t)
    # The tangent across the waist should match on both sides.
    high, midlow = x - 0.192 * v, x + 0.192 * v

    def nose(xx, zz, xr):
        return (xr, mix(y, zz, 0.517), mix(xx, xr, along), zz + along * (xr - xx) * slope, xx, zz)

    def heel(xx, zz, xl, yy):
        return (
            mix(xx, xl, along),
            zz - along * (xx - xl) * slope,
            xl + 0.016 * w + 0.109 * (xl - l),
            mix(yy, zz, 0.521),
            xl,
            yy,
        )

    outer = nose(midlow, z - arm, end)
    inner = nose(high, z + arm, end - v)
    foot_in = heel(high, z + arm, l, low)
    return [
        path(
            (start, shoulder),
            (start, mix(shoulder, top, 0.677), mix(m, start, k), top, m, top),
            (mix(m, end, 0.597), top, end, mix(y, top, k), end, y),
            outer,
            heel(midlow, z - arm, foot, cut),
            (r, cut),
            (r, low),
            (l, low),
            foot_in[2:4] + foot_in[:2] + (high, z + arm),
            inner[2:4] + inner[:2] + (end - v, y),
            (end - v, mix(y, top - h, k), mix(m, end - v, 0.596), top - h, m, top - h),
            (
                mix(m, start + v, k),
                top - h,
                start + v,
                mix(shoulder, top - h, 0.642),
                start + v,
                shoulder,
            ),
        )
    ]


def five(b, low, top):
    l, r, w, m = b.l, b.r, b.span, b.mid
    h = min(b.h, 0.198 * (top - low))
    v = min(b.v, w * 0.331)
    t = top - low
    end = r - 0.048 * w
    lip = l + 0.055 * w
    z = low + (0.655 + 0.024 * b.dark) * t
    y = (low + z) / 2
    x = m + 0.032 * w
    edge = l + 0.144 * w
    k = 0.608
    cut = l + 0.074 * w + 0.853 * v
    shoulder = low + (0.45 - 0.008 * b.dark) * t
    foot = low + 0.277 * t
    inside = low + h
    roof = top - min(1.124 * h, 0.205 * t)
    cusp = z - (0.111 - 0.074 * b.dark) * t
    return [
        path(
            (l, foot),
            (l + 0.031 * w, mix(foot, low, 0.628), mix(m, l, k), low, m, low),
            (mix(m, r, k), low, r, mix(y, low, k), r, y),
            (r, mix(y, z, 0.589), mix(x, r, k), z, x, z),
            (mix(x, cut, 0.454), z, mix(x, cut, 0.802), mix(z, cusp, 0.434), cut, cusp),
            (edge + 0.854 * v, roof),
            (end, roof),
            (end, top),
            (edge, top),
            (lip, shoulder),
            (lip + 0.909 * v, shoulder),
            (
                mix(lip + 0.909 * v, x, 0.21),
                mix(shoulder, z - h, 0.714),
                mix(x, cut, 0.571),
                z - h,
                x,
                z - h,
            ),
            (mix(x, r - v, k), z - h, r - v, mix(y, z - h, k), r - v, y),
            (r - v, mix(y, inside, k), mix(m, r - v, k), inside, m, inside),
            (mix(m, l + v, k), inside, l + v, mix(foot, inside, 0.592), l + 0.956 * v, foot),
        )
    ]


def digit(ch, b, old=False, slash=False):
    """Optical shoulders and feet are relative to the figure's own height."""
    l, r, w, m = b.l, b.r, b.span, b.mid
    top_line = b.xh if old and ch in '01234579' else b.cap - (27 - 7 * b.dark)
    base = -173 if old and ch in '34579' else 0
    low, top = base - b.os, top_line + b.os
    v, h = min(b.v * 1.029, 0.343 * w), min(b.h, 0.215 * (top - low))
    if ch == "0":
        if b.mono:
            v = min(v, w * 0.282)
        k = 0.583 if old else 0.655
        cs = ring(l, low, r, top, v, h, k, k + 0.012)
        if b.mono:
            d = min(22 + v * 0.49, (w - 2 * v) * 0.303)
            cy = (top + low) / 2
            cs.append(oval(m - d, cy - d, m + d, cy + d, 0.55228))
        elif slash:
            # Centre the endpoints halfway through their curved strokes.
            # At t=.5 an oval quadrant lies at (.5 + .375*k) of each radius.
            q = 0.25 + 0.1875 * (k + 0.006)
            dx, dy = q * (w - v), q * (top - low - h)
            stroke = min(0.81 * v, 0.57 * (w - 2 * v))
            cs.append(bar(m - dx, (top + low) / 2 - dy, m + dx, (top + low) / 2 + dy, stroke))
        return cs
    if ch == "1":
        ctr = m + min(0.118 * w, 0.47 * v)
        a, d = ctr - v / 2, ctr + v / 2
        y = top_line - 0.186 * (top_line - base)
        start = l + 0.05 * w if b.mono else l
        outer = [
            (start, y - 0.834 * h),
            (start, y),
            (
                mix(start, ctr, 0.577),
                y,
                ctr - 0.32 * v,
                top_line - 0.141 * (top_line - base),
                a + 0.185 * v,
                top_line,
            ),
            (d, top_line),
        ]
        if b.mono:
            return [
                path(
                    (a, base + h),
                    (a, y - 0.834 * h),
                    *outer,
                    (d, base + h),
                    (r, base + h),
                    (r, base),
                    (l, base),
                    (l, base + h),
                )
            ]
        return [path((a, base), (a, y - 0.834 * h), *outer, (d, base))]
    if ch == "2":
        return two(b, base, top)
    if ch == "3":
        return three(b, low, top)
    if ch == "4":
        # Parallel edges keep the diagonal from swelling at the crossbar.
        # Let the stem move right as it gains weight to protect the triangle.
        gain = clamp(0, (b.dark - 0.39) / 0.37, 1)
        stem = r - (0.211 - 0.06 * gain) * w
        # Reduce the post just enough to open the counter in Bold.
        v = min(v * (1 - 0.039 * gain), w * 0.324)
        y = base + (0.238 - 0.014 * gain) * (top_line - base)
        h *= 1.067 - 0.017 * gain
        off = min(v * (0.795 + 0.380 * gain), 0.366 * w)
        slope = (stem - off - l) / (top_line - y - h)
        a = l + v * (0.821 - 0.181 * gain) * (1 + slope * slope) ** 0.5
        peak = y + h + (stem - v - a) / slope
        return [
            path(
                (l, y),
                (l, y + h),
                (stem - off, top_line),
                (stem, top_line),
                (stem, y + h),
                (r, y + h),
                (r, y),
                (stem, y),
                (stem, base),
                (stem - v, base),
                (stem - v, y),
            ),
            path((a, y + h), (stem - v, y + h), (stem - v, peak), hole=True),
        ]
    if ch == "5":
        return five(b, low, top_line)
    if ch == "6":
        return six(b, low, top)
    if ch == "7":
        p = l + 0.21 * w
        d = min(v * (1.153 - 0.221 * b.dark), w * 0.321)
        h *= 1.124
        t = top_line - base - h
        right = t + 0.109 * h
        belly = p + (0.117 - 0.079 * b.dark) * w
        shoulder = r - 0.294 * w
        return [
            path(
                (l, top_line - h),
                (l, top_line),
                (r, top_line),
                (r, base + right),
                (
                    shoulder,
                    base + 0.698 * right,
                    belly + 0.957 * d,
                    base + 0.364 * right,
                    p + d,
                    base,
                ),
                (p, base),
                (
                    belly,
                    base + 0.364 * t,
                    shoulder - 1.015 * d,
                    base + 0.698 * t,
                    r - d,
                    top_line - h,
                ),
            )
        ]
    if ch == "8":
        return eight(b, low, top)
    if ch == "9":
        return transform(six(b, low, top), xx=-1, yy=-1, x=l + r, y=top + low)
    raise KeyError(ch)
