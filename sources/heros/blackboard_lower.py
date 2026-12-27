"""Blackboard lowercase. Paired stems, turning shoulders and open bowls."""

from math import hypot

from fontTools.misc.bezierTools import curveCurveIntersections, splitCubicAtT

from blackboard_caps import (
    _intersect,
    apex,
    cee,
    cross,
    diagonals,
    double_v,
    kay,
    round_letter,
    spine,
)


def shoulder(left, peak, mid, top, s, k=0.62):
    """The outside of a rising arch where it breaks away from a stem."""
    x = left - 0.83 * s
    return ((x, mid), (x, mid + k * (top - mid)), (peak - k * (peak - x), top), (peak, top))


def arch(p, w, height, count=1, base=0):
    """The n, h, m, u and eta join. In m two arches meet at a cusp."""
    d, b = p.d, p.b
    s = p.s * (0.964 if count == 2 else 1)
    h = p.X
    peak = h + 0.85 * p.overshoot
    high = peak - b
    low, y = 0.538 * h, 0.614 * h
    run = (w - d) / count - s
    up, down, inside = [], [], []
    for arm in range(count):
        x = d + arm * (run + s)
        r = x + run
        z = x + 0.526 * run
        q = z + 0.057 * s
        up.append(shoulder(x, q, low, peak, s, 0.592))
        down.append(
            (
                (q, peak),
                (q + 0.666 * (r + s - q), peak),
                (r + s, y + 0.662 * (peak - y)),
                (r + s, y),
            )
        )
        inside.extend(
            (
                (r, 0 if arm == 0 and count == 2 else base),
                (r, y),
                (r, y + 0.647 * (high - y), z + 0.65 * (r - z), high, z, high),
                (z - 0.61 * (z - x), high, x, low + 0.573 * (high - low), x, low),
            )
        )
    left = _intersect(up[0], 0, d)[1]
    outer = [left[0], left[1] + left[2] + left[3]]
    if count == 2:
        join = curveCurveIntersections(down[0], up[1])[0]
        a = splitCubicAtT(*down[0], join.t1)[0]
        z = splitCubicAtT(*up[1], join.t2)[1]
        outer.extend((a[1] + a[2] + a[3], z[1] + z[2] + z[3]))
        inside = inside[4:] + [(d + run + s, 0)] + inside[:4]
    r = down[-1]
    p.out((0, 0), (0, height), (d, height), *outer, r[1] + r[2] + r[3], (w, base), *inside, (d, 0))
    p.channel(0, 0, height)


def descender(p, x, end, low, start, top, k=0.64):
    """Left-turning descender. Return the outside and inside of the bend
    from the far stem edge to the near one, drawing its channel too."""
    d, b = p.d, p.b
    tip = end + 0.16 * (x - end)
    y = low + 0.35 * b
    z = low + b
    outer = (
        (x + d, start),
        (x + d, start - k * (start - low)),
        (tip + k * (x + d - tip), low),
        (tip, low),
    )
    inner = ((x, start), (x, start - k * (start - z)), (tip + k * (x - tip), z), (tip, z))
    p.cut(
        (x + d - p.r, top - p.cap),
        (x + d - p.r, start),
        *p.fade(outer, inner),
        (x + p.r, top - p.cap),
    )
    return (
        outer[0],
        outer[1] + outer[2] + outer[3],
        (end, low + 0.036 * b),
        (end, y + 0.708 * b),
        (tip, z),
        inner[2] + inner[1] + inner[0],
    )


def bowl(p, w, height, base=0, g=False):
    """Closed round on the right of a doubled stem. Reflect for d, g, q."""
    d, s, b = p.d, 1.026 * p.s, 1.015 * p.b
    h = p.X
    bottom = (0.036 * h if g else 0) - p.overshoot
    top = h + p.overshoot
    y = (bottom + top) / 2
    x = (w + d - 0.83 * s) / 2
    up = _intersect(shoulder(d, x, y, top, s, 0.569), 0, d)[1]
    left = up[0]
    dx = (w - x) * 0.592
    dy = (top - y) * 0.573
    low = (up[2][0], bottom, up[1][0], 2 * y - up[1][1], d, 2 * y - left[1])
    if g:
        # The lower bowl runs into the descender from the inside.
        foot = g_return(p, w, d, 0, p.desc, h)
    else:
        foot = ((d, base), (0, base))
        p.channel(0, base, height)
    p.out(
        (0, height),
        (d, height),
        left,
        up[1] + up[2] + up[3],
        (x + dx, top, w, y + dy, w, y),
        (w, y - dy, x + dx, bottom, x, bottom),
        low,
        *foot,
    )
    p.oval(d - 0.025 * s, bottom + b, w - s, top - b, 0.578, hole=True)


def g_return(p, w, d, start, low, h):
    """Turn the descender into the open lower arc of g."""
    s, b = p.s, p.b
    z = low + b
    x = 0.516 * w
    q = (d + w - s) / 2
    y = low * 0.342
    outer = ((0, start), (0, start - 0.682 * (start - low)), (x * 0.35, low), (x, low))
    inner = ((d, start), (d, start - 0.671 * (start - z)), (q - 0.62 * (q - d), z), (q, z))
    p.cut((p.r, h - p.cap), (p.r, start), *p.fade(outer, inner), (d - p.r, h - p.cap))
    return (
        inner[0],
        inner[1] + inner[2] + inner[3],
        (
            q + 0.163 * w,
            z,
            w - s - 0.023 * w,
            z + 0.137 * (y - z),
            w - s - 0.006 * w,
            y + 0.014 * h,
        ),
        (w - 0.011 * w, y),
        (w - 0.045 * w, low + 0.166 * (y - low), x + 0.232 * w, low, x, low),
        outer[2] + outer[1] + outer[0],
    )


def two_storey(p, w):
    """Two-storey a: a high open mouth over a teardrop counter."""
    h, d, s, b = p.X, p.d, p.s * 0.99, p.b * 0.942
    low, top = -p.overshoot, h + p.overshoot
    x = w - d
    centre = (x + s) / 2
    peak = centre + min(0.318 * s, 0.07 * w)
    y = 0.702 * h
    mid = 0.285 * h
    a = 0.574 * h
    z = a - b
    q = 0.498 * (x + s)
    outside = (
        (q, low),
        (q + 0.59 * (x + 0.47 * s - q), low),
        (x + 0.47 * s, mid - 0.599 * (mid - low)),
        (x + 0.47 * s, mid),
    )
    right = _intersect(outside, 0, x)[0]
    u = 0.706 * h
    t = top - b
    c = s + 0.041 * w
    p.out(
        (0.044 * w, u),
        (0.064 * w, u + 0.684 * (top - u), 0.405 * peak, top, peak, top),
        (peak + 0.651 * (w - peak), top, w, y + 0.649 * (top - y), w, y),
        (w, 0),
        (x, 0),
        right[3],
        right[2] + right[1] + right[0],
        (0.151 * w, low, 0, 0.111 * h, 0, mid),
        (0, 0.48 * h, 0.163 * w, a - 0.019 * h, 0.54 * x, a),
        (x, a + 0.028 * h),
        (x, y),
        (x, y + 0.606 * (top - b - y), centre + 0.585 * (x - centre), top - b, centre, top - b),
        (centre - 0.59 * (centre - c), t, c + 0.012 * w, u + 0.598 * (t - u), c, u - 0.013 * h),
    )
    p.cut(
        (x, z + 0.026 * h),
        (x, mid),
        (x, mid - 0.571 * (mid - low - b), centre + 0.612 * (x - centre), low + b, centre, low + b),
        (centre - 0.638 * (centre - s), low + b, s, mid - 0.621 * (mid - low - b), s, mid),
        (
            s,
            mid + 0.626 * (z - mid),
            s + 0.329 * (x - s),
            z - 0.014 * h,
            s + 0.584 * (x - s),
            z + 0.003 * h,
        ),
    )
    outer = ((w, y), (w, y + 0.649 * (top - y)), (peak + 0.651 * (w - peak), top), (peak, top))
    inner = (
        (x, y),
        (x, y + 0.606 * (top - b - y)),
        (centre + 0.585 * (x - centre), top - b),
        (centre, top - b),
    )
    p.cut((w - p.r, p.cap), (w - p.r, y), *p.fade(outer, inner, 0.81), (x + p.r, p.cap))


def eye(p, w):
    h, b = p.X, p.b
    low, top = -p.overshoot, h + p.overshoot
    y = 0.498 * h
    x = 0.514 * w
    d, s = 1.032 * p.d, 1.048 * p.s
    a = 0.493 * h - 0.45 * b
    z = a + 0.926 * b
    mid = 0.53 * h
    cx = max(d + 0.417 * (w - d - s), x + 0.191 * s)
    k = 0.584
    # In the differential e the bar rises slightly toward the opening.
    slant = 0.053 * h if p.italic else 0
    p.out(
        (w, a + slant),
        (w, mid + slant),
        (w, top - 0.381 * (top - mid), x + 0.61 * (w - x), top, x, top),
        (x * (1 - k), top, 0, y + k * (top - y), 0, y),
        (0, y - k * (y - low), x * (1 - k), low, x, low),
        (x + 0.261 * w, low, w - 0.062 * w, 0.077 * h, w - 0.018 * w, 0.276 * h),
        (w - s, 0.298 * h),
        (w - s - 0.048 * w, low + b + 0.044 * h, cx + 0.12 * w, low + b, cx, low + b),
        (cx - k * (cx - d), low + b, d, a - k * (a - low - b), d, a),
    )
    p.cut(
        (d, z),
        (d, z + 0.576 * (top - b - z), cx - k * (cx - d), top - b, cx, top - b),
        (cx + 0.604 * (w - s - cx), top - b, w - s, z + 0.59 * (top - b - z), w - s, z + slant),
    )
    p.crescent(0, low, top, x, cx, k, spread=1.032, mid=y)


def turned_stem(p, w, top, x=0, crossbar=None, up=False, tau=False):
    """Stem turning to the right, with an optional crossbar. Reflect for f."""
    h, d, b = p.X, p.d, p.b
    reach = w
    if tau:
        w *= 0.897
    low = -p.overshoot * 0.51
    z = low + b
    y = max(0.248 * h, 1.21 * b)
    tip = w - 0.273 * (w - d - x)
    outer = ((x, y), (x, y - 0.734 * (y - low)), (tip - 0.67 * (tip - x), low), (tip, low))
    inner = ((x + d, y), (x + d, y - 0.687 * (y - z)), (tip - 0.628 * (tip - x - d), z), (tip, z))
    if crossbar is not None:
        a, t = crossbar
        left = ((x, a), (0, a), (0, t), (x, t))
        right = ((x + d, t), (w, t), (w, a), (x + d, a))
    else:
        left = right = ()
    head = (
        ((x, top - b), (0, top - b), (0, top), (reach, top), (reach, top - b), (x + d, top - b))
        if tau
        else ((x, top), (x + d, top))
    )
    p.out(
        outer[0],
        *left,
        *head,
        *right,
        inner[0],
        inner[1] + inner[2] + inner[3],
        (tip + (w - tip) / 3, z, w - (w - tip) / 3, z + 2, w, z + 6),
        (w, low + 6),
        (w - (w - tip) / 3, low + 2, tip + (w - tip) / 3, low, tip, low),
        outer[2] + outer[1] + outer[0],
    )
    p.cut(
        (x + p.r, top - p.cap),
        (x + p.r, y),
        *p.fade(outer, inner, 0.78),
        (x + d - p.r, top - p.cap),
    )
    if up:
        p.reflect(y=top)


def dot(p, x):
    # A single dot reads at small sizes, even when both rails are very fine.
    size = p.dot_size(p.s)
    y = p.asc + 1
    p.oval(x - size / 2, y - size, x + size / 2, y, 0.57)
    p.glyph.dots.add(len(p.glyph.contours) - 1)


def desc_y(p, w):
    h = p.X
    d = p.d
    for _ in range(3):
        d = 0.962 * p.d * hypot(1, (w - d) / (2 * h))
    run = (w - d) / 2
    s = p.s * 0.986 * hypot(1, run / h)
    low = p.desc
    y = h * s / (2 * run)
    x = run + d
    turn = low * 0.345
    r = x + run * turn / h
    tip = w * 0.235
    a = w * 0.082
    z = low + p.b
    inside = turn + 0.256 * s
    p.out(
        (0, h),
        (d, h),
        (x - s / 2, y),
        (w - s, h),
        (w, h),
        (r, turn),
        (
            r + 0.62 * run * (low - turn) / h,
            turn + 0.62 * (low - turn),
            tip + 0.18 * w,
            low,
            tip,
            low,
        ),
        (tip - 0.065 * w, low, a + 0.061 * w, low + 3, a, low + 9),
        (a + 0.008 * w, z + 9),
        (a + 0.054 * w, z + 3, tip - 0.053 * w, z, tip, z),
        (
            tip + 0.157 * w,
            z,
            x - s + run * (0.42 * inside + 0.58 * z) / h,
            0.42 * inside + 0.58 * z,
            x - s + run * inside / h,
            inside,
        ),
        (x - s, 0),
        (run, 0),
    )
    gap = d * p.g / (2 * p.d)
    cap = p.cap
    shift = run * cap / h
    mid = d / 2
    p.cut(
        (mid + shift - gap, h - cap),
        (mid + shift + gap, h - cap),
        (mid + run - shift + gap, cap),
        (mid + run - shift - gap, cap),
    )


def lowercase(p, c):
    h, a, d, s, b = p.X, p.asc, p.d, p.s, p.b
    if c == "a":
        two_storey(p, p.frame(466, 40, 55, 1.1))
    elif c in "bdpqg":
        right = c in "dqg"
        w = p.frame(503 if c != "g" else 495, 36 if right else 61, 61 if right else 36, 1.1)
        bowl(p, w, a if c in "bd" else h, p.desc if c in "pq" else 0, g=c == "g")
        if right:
            p.reflect(x=w)
    elif c == "c":
        cee(p, p.frame(486, 34, 30, 1.07), h)
    elif c == "e":
        eye(p, p.frame(494, 34, 35, 1.07))
    elif c == "f":
        w = p.frame(389, 15, 21)
        turned_stem(p, w, a, 95 * p.scale, (a - h, a - h + 0.931 * b), up=True)
    elif c in "hnmu":
        multi = c == "m"
        w = p.frame(754 if multi else 459, 61, 61, 1.45 if multi else 1.1)
        arch(p, w, a if c == "h" else h, 2 if multi else 1)
        if c == "u":
            p.reflect(x=w, y=h)
    elif c in "iıjȷ":
        j = c in "jȷ"
        if j:
            # The inclined stem gives the return its own lateral reach.
            w = p.frame(241 if p.italic else 272, 16, 64)
            x = w - d
            end = descender(p, x, 0, p.desc, -0.079 * h, h)
            p.out((x, h), (w, h), *end)
        else:
            p.frame(161, 67, 67)
            x = 0
            p.out((0, 0), (0, h), (d, h), (d, 0))
            p.channel(0, 0, h)
        if c in "ij":
            dot(p, x + d / 2)
    elif c == "k":
        kay(p, p.frame(494, 61, 20, 1.12), a, h)
    elif c == "l":
        turned_stem(p, p.frame(265, 63, 26), a)
    elif c == "o":
        round_letter(p, p.frame(512, 34, 35, 1.1), h, k=0.571)
    elif c == "r":
        w = p.frame(332, 61, 18)
        top, y = h + p.overshoot, 0.504 * h
        x = w - 0.141 * (w - d)
        left = _intersect(shoulder(d, x, y, top, s, 0.586), 0, d)[1]
        p.out(
            (0, 0),
            (0, h),
            (d, h),
            left[0],
            left[1] + left[2] + left[3],
            (w, top - 0.056 * b),
            (w, top - 1.172 * b),
            (x, top - 1.111 * b),
            (x - 0.566 * (x - d), top - 1.111 * b, d, y + 0.52 * (top - b - y), d, y),
            (d, 0),
        )
        p.channel(0, 0, h)
    elif c == "s":
        spine(p, p.frame(440, 34, 34, 0.991), h)
    elif c == "t":
        w = p.frame(359, 16, 23)
        turned_stem(p, w, 0.908 * a, 88 * p.scale, (h - 0.93 * b, h))
    elif c == "v":
        w = p.frame(510, 15, 16, 1.08)
        apex(p, w, h, bar=None)
        p.reflect(x=w, y=h)
    elif c == "w":
        double_v(p, p.frame(758, 15, 15, 1.81), h)
    elif c == "x":
        cross(p, p.frame(496, 19, 20, 1.17), h)
    elif c == "y":
        desc_y(p, p.frame(519, 15, 16, 1.13))
    elif c == "z":
        diagonals(p, p.frame(458, 31, 31, 1.05), h, True)
    else:
        raise KeyError(c)
