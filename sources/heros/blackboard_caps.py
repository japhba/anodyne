"""Blackboard capitals and the related round, diagonal and spine forms."""

from math import hypot

from fontTools.misc.bezierTools import (
    curveCurveIntersections,
    curveLineIntersections,
    splitCubicAtT,
)


def apex(p, w, h, bar="cross"):
    """Right downstroke carries the channel in A, Λ and Δ. Rotate for V."""
    d = p.d
    for _ in range(3):
        d = 0.965 * p.d * hypot(1, (w - d) / (2 * h))
    run = (w - d) / 2
    s = 0.97 * p.s * hypot(1, run / h)
    top = h * (1 - s / (2 * run))
    inside = run + s / 2
    b = p.b * 0.93
    if bar == "base":
        p.out((0, 0), (run, h), (run + d, h), (w, 0))
        left = s + run * b / h
        p.cut((left, b), (inside, top), (2 * inside - left, b))
    elif bar == "cross":
        y = 0.289 * h - 0.18 * b
        left = s + run * y / h
        p.out(
            (0, 0),
            (run, h),
            (run + d, h),
            (w, 0),
            (w - d, 0),
            (2 * inside - left, y),
            (left, y),
            (s, 0),
        )
        left += run * b / h
        p.cut((left, y + b), (inside, top), (2 * inside - left, y + b))
    else:
        p.out((0, 0), (run, h), (run + d, h), (w, 0), (w - d, 0), (inside, top), (s, 0))
    cap = p.cap
    gap = p.g * d / p.d / 2
    x = run * cap / h
    p.cut(
        (w / 2 + x - gap, h - cap),
        (w / 2 + x + gap, h - cap),
        (w - d / 2 - x + gap, cap),
        (w - d / 2 - x - gap, cap),
    )


def double_v(p, w, h):
    # Both falling strokes have equal colour. Separate the vertices a
    # little more at the heavy end, where four stems compete for space.
    d = 0.87 * p.d
    s = 0.88 * p.s
    q = (w - 2 * d + s) / 2
    r = q / 2
    step = q + d - s
    high = h * s / q
    notch = h - high
    v = r + d - s / 2
    p.out(
        (0, h),
        (d, h),
        (v, high),
        (step, h),
        (step + d, h),
        (step + v, high),
        (w - s, h),
        (w, h),
        (step + r + d, 0),
        (step + r, 0),
        (step + s / 2, notch),
        (r + d, 0),
        (r, 0),
    )
    for side in (0, step):
        cap = p.cap * 0.92
        delta = cap * r / h
        x = side + d / 2
        a = p.g * 0.45
        p.cut(
            (x + delta - a, h - cap),
            (x + delta + a, h - cap),
            (x + r - delta + a, cap),
            (x + r - delta - a, cap),
        )


def cross(p, w, top, bottom=0):
    """The single diagonal stops at the rails, leaving the cut uninterrupted."""
    h = top - bottom
    d = p.d
    s = p.s
    for _ in range(3):
        d = p.d * 0.93 * hypot(1, (w - d) / h)
        s = p.s * 0.93 * hypot(1, (w - s) / h)
    run = w - d
    u = (run - s) / (2 * w - d - s)
    v = run / (2 * w - d - s)
    a, b = d + u * run, d + v * run
    p.out(
        (0, top),
        (d, top),
        (a, top - h * u),
        (w - s, top),
        (w, top),
        (b, top - h * v),
        (w, bottom),
        (w - d, bottom),
        (w - a, bottom + h * u),
        (s, bottom),
        (0, bottom),
        (w - b, bottom + h * v),
    )
    cap = p.cap
    x = run * cap / h + d / 2
    gap = d * p.g / (2 * p.d)
    p.cut(
        (x - gap, top - cap),
        (x + gap, top - cap),
        (w - x + gap, bottom + cap),
        (w - x - gap, bottom + cap),
    )


def diagonals(p, w, h, zee):
    """N has single uprights. Z has single horizontals."""
    d = p.d
    for _ in range(3):
        d = p.d * 0.93 * hypot(1, (w - d) / h)
    run = w - d
    if zee:
        b = p.b
        x = run * 2 * b / h
        p.out(
            (0, 0),
            (0, b),
            (run - x, h - b),
            (0, h - b),
            (0, h),
            (w, h),
            (w, h - b),
            (d + x, b),
            (w, b),
            (w, 0),
        )
        cap = b * 0.79
        # The falling diagonal stops at the inside corners of the two bars.
        slope = run / h
        gap = d * p.g / (2 * p.d)
        centre = (w - slope * (h - 2 * cap)) / 2
        p.cut(
            (centre - gap, cap),
            (centre + gap, cap),
            (w - centre + gap, h - cap),
            (w - centre - gap, h - cap),
        )
    else:
        s = p.s * 0.95
        y = h * s / run
        p.out(
            (0, 0),
            (0, h),
            (d, h),
            (w - s, y),
            (w - s, h),
            (w, h),
            (w, 0),
            (run, 0),
            (s, h - y),
            (s, 0),
        )
        cap = p.cap
        gap = p.g * d / (2 * p.d)
        x = d / 2 + run * cap / h
        p.cut((x - gap, h - cap), (x + gap, h - cap), (w - x + gap, cap), (w - x - gap, cap))


def kay(p, w, h, arm):
    d = p.d
    run = w - d
    # Fit the junction by measuring the arm perpendicular to its slope.
    rise = arm * 0.62
    right = w - 0.02 * run
    slope = rise / (right - d)
    thickness = 0.93 * p.s * hypot(1, slope)
    below = arm - rise
    above = below + thickness
    shoulder = d + 0.395 * run
    high = below + slope * (shoulder - d)
    dx = 0.98 * p.s * hypot(1, (w - shoulder) / high)
    step = dx / (1 + slope * (w - shoulder) / high)
    p.out(
        (0, 0),
        (0, h),
        (d, h),
        (d, above),
        (right - thickness / slope, arm),
        (right, arm),
        (shoulder, high),
        (w, 0),
        (w - dx, 0),
        (shoulder - step, high - slope * step),
        (d, below),
        (d, 0),
    )
    p.channel(0, 0, h)


def fork(p, w, h):
    d = p.d
    t = (w - d) / 2
    y = 0.406 * h
    rise = h - y
    arm = 0.946 * p.s * hypot(1, t / rise)
    width = 0.972 * d * hypot(1, t / rise)
    slope = (w - t - width) / rise
    cut = arm / (slope + t / rise)
    p.out(
        (0, h),
        (width, h),
        (t + d - cut * slope, y + cut),
        (w - arm, h),
        (w, h),
        (t + d, y),
        (t + d, 0),
        (t, 0),
        (t, y),
    )
    r, cap = p.r, p.cap
    a = width * r / d
    p.cut(
        (a + t * cap / rise, h - cap),
        (width - a + slope * cap, h - cap),
        (t + d - r, y),
        (t + d - r, cap),
        (t + r, cap),
        (t + r, y),
    )


def _intersect(arc, slope, x):
    """Split where the curve crosses the straight edge at X + slope * Y = x."""
    line = ((x + slope * 1000, -1000), (x - slope * 1000, 1000))
    (hit,) = curveLineIntersections(arc, line)
    return splitCubicAtT(*arc, hit.t1)


def _tail(arc, p, w, h, outer):
    """Splice the tail of Q into the two lower right arcs."""
    slope = 0.98 * w / h
    centre = w * 0.867
    radius = p.s * 0.47 * hypot(1, slope)
    first = _intersect(arc, slope, centre - radius)[0]
    last = _intersect(arc, slope, centre + radius)[1]
    y = (-0.075 if outer else 0.243) * h
    x = centre - slope * y
    a = radius / (1 + slope**2)
    return (
        first[1] + first[2] + first[3],
        (x - a, y - a * slope),
        (x + a, y + a * slope),
        last[0],
        last[1] + last[2] + last[3],
    )


def round_letter(p, w, h, letter="O", k=0.562, bar=0):
    bottom, top = -p.overshoot, h + p.overshoot
    t = 1.035 * p.b
    d, s = 1.035 * p.d, 1.04 * p.s
    y = h / 2
    for hole in (False, True):
        l, r = (d, w - s) if hole else (0, w)
        b, a = (bottom + t, top - t) if hole else (bottom, top)
        # The right-hand stroke stays even through both quadrants.
        x = max(w / 2 + 0.233 * s, l + 0.399 * (r - l)) if hole else w / 2
        dx, dy = k * (r - x), k * (y - b)
        left_dx = k * (x - l)
        arc = ((x, b), (x + dx, b), (r, y - dy), (r, y))
        if hole and bar:
            # Theta's cross-stroke joins the counter on each side.
            left = ((x, b), (x - left_dx, b), (l, y - dy), (l, y))
            (t0,) = curveLineIntersections(arc, ((0, y - bar / 2), (w, y - bar / 2)))
            ll = splitCubicAtT(*left, t0.t1)[0]
            rr = splitCubicAtT(*arc, t0.t1)[0]
            for sign in (-1, 1):

                def reflect(point):
                    return point[0], y + sign * (y - point[1])

                p.cut(
                    reflect(ll[3]),
                    reflect(ll[2]) + reflect(ll[1]) + reflect(ll[0]),
                    reflect(rr[1]) + reflect(rr[2]) + reflect(rr[3]),
                )
            continue
        tail = _tail(arc, p, w, h, not hole) if letter == "Q" else (arc[1] + arc[2] + arc[3],)
        draw = p.cut if hole else p.out
        draw(
            (x, b),
            *tail,
            (r, y + dy, x + dx, a, x, a),
            (x - left_dx, a, l, y + dy, l, y),
            (l, y - dy, x - left_dx, b, x, b),
        )
    p.crescent(0, bottom, top, w / 2, x, k, spread=1.035, bar=t)


def cee(p, w, h, gee=False, epsilon=False):
    """Almost flat terminals with a slight optical undercut."""
    bottom, top = -p.overshoot, h + p.overshoot
    mid = 0.501 * h
    s, b = p.s * 1.07, p.b * 1.025
    d = p.d * 1.035
    x = w * 0.536
    u = max(d + 0.425 * (w - s - d), x + 0.087 * s)
    k = 0.567
    r = 0.978 * w
    y = 0.72 * h
    high, low = top - b, bottom + b
    if gee:
        shelf = h * 0.459
        a = d + 0.34 * (w - d - s)
        corner = (
            (x, bottom),
            (x + 0.588 * (w - x), bottom),
            (w, shelf - 0.56 * (shelf - bottom)),
            (w, shelf),
        )
        arc = _intersect(corner, 0, w - 0.83 * s)[0]
        inside = shelf - 0.95 * b
        end = (
            arc[1] + arc[2] + arc[3],
            (w - 0.69 * s, 0),
            (w, 0),
            (w, shelf),
            (a, shelf),
            (a, inside),
            (w - s, inside),
            (w - s, inside - 0.58 * (inside - low), u + 0.59 * (w - s - u), low, u, low),
        )
    else:
        end = (
            (x + 0.256 * w, bottom, w - 0.042 * w, 0.09 * h, w, 0.293 * h),
            (w - s, 0.312 * h),
            (w - s - 0.037 * w, low + 0.084 * h, u + 0.15 * w, low, u, low),
        )
    lower = ((u, low), (u - k * (u - d), low), (d, mid - k * (mid - low)), (d, mid))
    upper = ((d, mid), (d, mid + k * (high - mid)), (u - k * (u - d), high), (u, high))
    arm = ()
    if epsilon:
        n = mid - 0.47 * b
        m = mid + 0.47 * b
        down = curveLineIntersections(lower, ((0, n), (w, n)))[0]
        up = curveLineIntersections(upper, ((0, m), (w, m)))[0]
        lower = splitCubicAtT(*lower, down.t1)[0]
        upper = splitCubicAtT(*upper, up.t1)[1]
        arm = ((0.876 * w, n), (0.876 * w, m), upper[0])
    p.out(
        (r, y),
        (r - 0.044 * w, 0.914 * h, x + 0.223 * w, top, x, top),
        (x * (1 - k), top, 0, mid + k * (top - mid), 0, mid),
        (0, mid - k * (mid - bottom), x * (1 - k), bottom, x, bottom),
        *end,
        lower[1] + lower[2] + lower[3],
        *arm,
        upper[1] + upper[2] + upper[3],
        (u + 0.151 * w, high, r - s - 0.051 * w, high - 0.073 * h, r - s, y - 0.021 * h),
    )
    p.crescent(0, bottom, top, x, u, k, spread=1.035, mid=mid, bar=b)


def bowl(p, w, h, leg=False):
    d, s, b = p.d, p.s * 1.04, p.b
    low = (0.405 if leg else 0.393) * h
    mid = (h + low) / 2
    radius = (h - low) / 2
    r = w * 0.948 if leg else w
    x = d + 0.369 * (r - d)
    z = x + s * 0.12
    if leg:
        shoulder = x - 0.38 * s
        dx = s
        for _ in range(3):
            slope = (w - dx - shoulder) / low
            dx = 0.972 * p.s * hypot(1, slope)
        lower = ((r, mid), (r, mid - 0.636 * radius), (x + 0.625 * (r - x), low), (x, low))
        part = _intersect(lower, slope, w)[0]
        end = (part[1] + part[2] + part[3], (w, 0), (w - dx, 0), (shoulder, low))
    else:
        end = ((r, mid - 0.636 * radius, x + 0.625 * (r - x), low, x, low),)
    p.out(
        (0, 0),
        (0, h),
        (x, h),
        (x + 0.641 * (r - x), h, r, mid + 0.627 * radius, r, mid),
        *end,
        (d, low),
        (d, 0),
    )
    p.cut(
        (d, h - b),
        (z, h - b),
        (z + 0.646 * (r - s - z), h - b, r - s, mid + 0.59 * (radius - b), r - s, mid),
        (r - s, mid - 0.602 * (radius - b), z + 0.626 * (r - s - z), low + b, z, low + b),
        (d, low + b),
    )
    p.channel(0, 0, h)


def bee(p, w, h):
    b, d, s = p.b, p.d, p.s * 1.035
    u = w - d
    x, z = d + 0.388 * u, d + 0.434 * u
    y = 0.522 * h
    r = w - 0.057 * u
    high, low = y + 0.42 * b, y - 0.42 * b
    upper, lower = (h + low) / 2, high / 2
    top = ((r, upper), (r, upper - 0.604 * (upper - low)), (x + 0.649 * (r - x), low), (x, low))
    base = ((z, high), (z + 0.646 * (w - z), high), (w, lower * 1.604), (w, lower))
    join = curveCurveIntersections(top, base)[0]
    a = splitCubicAtT(*top, join.t1)[0]
    c = splitCubicAtT(*base, join.t2)[1]
    p.out(
        (0, 0),
        (0, h),
        (x, h),
        (x + 0.363 * u, h, r, upper + 0.604 * (h - upper), r, upper),
        a[1] + a[2] + a[3],
        c[1] + c[2] + c[3],
        (w, lower * 0.396, w - 0.187 * u, 0, z, 0),
    )
    p.channel(0, 0, h)
    for left, right, low, high in ((x, r - s, y + 0.47 * b, h - b), (z, w - s, b, y - 0.47 * b)):
        mid = (low + high) / 2
        dx = (right - left) * 0.65
        dy = (high - mid) * 0.6
        p.cut(
            (d, low),
            (left, low),
            (left + dx, low, right, mid - dy, right, mid),
            (right, mid + dy, left + dx, high, left, high),
            (d, high),
        )


def deed(p, w, h):
    d, b, s = p.d, p.b, p.s * 1.045
    for hole in (False, True):
        l, r = (d, w - s) if hole else (0, w)
        low, top = (b, h - b) if hole else (0, h)
        x = d + 0.257 * (w - d)
        y = 0.5 * h
        dx = (r - x) * 0.64
        dy = (top - y) * 0.605
        draw = p.cut if hole else p.out
        draw(
            (l, low),
            (l, top),
            (x, top),
            (x + dx, top, r, y + dy, r, y),
            (r, y - dy, x + dx, low, x, low),
        )
    p.channel(0, 0, h)


def curved_bottom(p, w, h, jay=False):
    """A smooth turn of the outer rail into the foot of J or U."""
    d, s, b = p.d, p.s, 1.025 * p.b
    low = -p.overshoot
    y = (0.288 if jay else 0.37) * h
    x = 0.508 * w
    z = max(d + 0.421 * (w - s - d), x + 0.155 * s)
    k = 0.626
    if jay:
        p.out(
            (0, h),
            (d, h),
            (d, y),
            (d, y - (y - low - b) * k, z - (z - d) * k, low + b, z, low + b),
            (z + (w - s - z) * k, low + b, w - s, 0.12 * h, w - s, 0.25 * h),
            (w, 0.25 * h),
            (w, 0.055 * h, x + (w - x) * k, low, x, low),
            (x * (1 - k), low, 0, y - (y - low) * k, 0, y),
        )
    else:
        p.out(
            (0, h),
            (0, y),
            (0, y - (y - low) * k, x * (1 - k), low, x, low),
            (x + (w - x) * k, low, w, y - (y - low) * k, w, y),
            (w, h),
            (w - s, h),
            (w - s, y),
            (w - s, y - (y - low - b) * k, z + (w - s - z) * k, low + b, z, low + b),
            (z - (z - d) * k, low + b, d, y - (y - low - b) * k, d, y),
            (d, h),
        )
    outside = ((0, y), (0, y - (y - low) * k), (x * (1 - k), low), (x, low))
    inside = ((d, y), (d, y - (y - low - b) * k), (z - (z - d) * k, low + b), (z, low + b))
    p.cut((p.r, h - p.cap), (p.r, y), *p.fade(outside, inside), (p.r + p.g, h - p.cap))
    if jay:
        p.reflect(x=w)


def spine(p, w, h):
    """S and s. A lenticular opening follows the falling spine."""
    o, b, s = p.overshoot, p.b, p.s
    low, high = -o, h + o
    y = 0.507 * h
    thickness = min(0.336 * h, 0.897 * p.d)
    upper, lower = y + thickness / 2, y - thickness / 2
    top, bottom = high - b, low + b
    u = (top + upper) / 2
    v = (bottom + lower) / 2
    a, z = 0.036 * w, 0.967 * w
    x, c = 0.523 * w, 0.474 * w
    i, j = a + s, w - s
    m = w / 2
    # The halves share the same descending tangent on both sides.
    left_outer = ((m, lower), (0.216 * w, lower + 0.0568 * h), (a, u - 0.599 * (u - lower)), (a, u))
    left_inner = ((m, upper), (0.316 * w, upper + 0.0368 * h), (i, u - 0.575 * (u - upper)), (i, u))
    right_inner = (
        (m, lower),
        (0.684 * w, lower - 0.0368 * h),
        (j, v + 0.575 * (lower - v)),
        (j, v),
    )
    right_outer = (
        (m, upper),
        (0.784 * w, upper - 0.0568 * h),
        (w, v + 0.599 * (upper - v)),
        (w, v),
    )
    p.out(
        (z, 0.752 * h),
        (z - 0.015 * w, 0.916 * h, 0.82 * w, high, x, high),
        (0.225 * w, high, a, high - 0.11 * h, a, u),
        left_outer[2] + left_outer[1] + left_outer[0],
        right_inner[1] + right_inner[2] + right_inner[3],
        (j, v - 0.65 * (v - bottom), 0.722 * w, bottom, c, bottom),
        (0.238 * w, bottom, s + 0.011 * w, bottom + 0.085 * h, s, 0.298 * h),
        (0, 0.282 * h),
        (0.006 * w, 0.102 * h, 0.191 * w, low, c, low),
        (0.81 * w, low, w, low + 0.117 * h, w, v),
        right_outer[2] + right_outer[1] + right_outer[0],
        left_inner[1] + left_inner[2] + left_inner[3],
        (i, u + 0.638 * (top - u), 0.257 * w, top, x, top),
        (0.751 * w, top, z - s - 0.014 * w, top - 0.074 * h, z - s, 0.737 * h),
    )
    p.cut(
        (m, y - p.g * thickness / (2 * p.d)),
        *p.fade(left_outer, left_inner, 0.915),
        *p.fade(right_outer, right_inner, 0.915),
    )


def capital(p, c):
    h, d, b, s = p.H, p.d, p.b, p.s
    if c == "A":
        apex(p, p.frame(666, 19, 18), h)
    elif c == "B":
        bee(p, p.frame(589, 72, 43), h)
    elif c == "C":
        cee(p, p.frame(651, 43, 36), h)
    elif c == "D":
        deed(p, p.frame(631, 72, 46), h)
    elif c in "EF":
        e = c == "E"
        w = p.frame(556 if e else 529, 72, 41 if e else 26, 0.92)
        y = (0.527 if e else 0.544) * h
        z = w - 0.077 * w
        end = ((d, b), (w, b), (w, 0)) if e else ((d, 0),)
        p.out(
            (0, 0),
            (0, h),
            (w - (0.025 * w if e else 0), h),
            (w - (0.025 * w if e else 0), h - b),
            (d, h - b),
            (d, y + 0.485 * b),
            (z, y + 0.485 * b),
            (z, y - 0.485 * b),
            (d, y - 0.485 * b),
            *end,
        )
        p.channel(0, 0, h)
    elif c == "G":
        cee(p, p.frame(668, 43, 55), h, gee=True)
    elif c == "H":
        w = p.frame(610, 72, 75)
        y = 0.515 * h
        a, z = y + b / 2, y - b / 2
        p.out(
            (0, 0),
            (0, h),
            (d, h),
            (d, a),
            (w - s, a),
            (w - s, h),
            (w, h),
            (w, 0),
            (w - s, 0),
            (w - s, z),
            (d, z),
            (d, 0),
        )
        p.channel(0, 0, h)
    elif c == "I":
        w = p.frame(350, 44, 44)
        x = (w - d) / 2
        p.out(
            (0, 0),
            (0, b),
            (x, b),
            (x, h - b),
            (0, h - b),
            (0, h),
            (w, h),
            (w, h - b),
            (x + d, h - b),
            (x + d, b),
            (w, b),
            (w, 0),
        )
        p.channel(x, 0, h)
    elif c == "J":
        curved_bottom(p, p.frame(487, 22, 64), h, jay=True)
    elif c == "K":
        kay(p, p.frame(612, 72, 25), h, h)
    elif c == "L":
        w = p.frame(513, 72, 21, 0.94)
        p.out((0, 0), (0, h), (d, h), (d, b), (w, b), (w, 0))
        p.channel(0, 0, h)
    elif c == "M":
        w = p.frame(747, 72, 75, 1.32)
        t = 1.055 * s
        m = (d + w - s) / 2
        drop = t * h / (w - s - d)
        p.out(
            (0, 0),
            (0, h),
            (d + 0.377 * t, h),
            (m, drop),
            (w - s - 0.377 * t, h),
            (w, h),
            (w, 0),
            (w - s, 0),
            (w - s, h - 1.28 * drop),
            (m + t / 2, 0),
            (m - t / 2, 0),
            (d, h - 1.28 * drop),
            (d, 0),
        )
        p.channel(0, 0, h)
    elif c == "N":
        diagonals(p, p.frame(610, 72, 75, 1.14), h, False)
    elif c in "OQ":
        round_letter(p, p.frame(686, 42, 42 if c == "O" else 58), h, c)
    elif c == "P":
        bowl(p, p.frame(578, 72, 36), h)
    elif c == "R":
        bowl(p, p.frame(619, 72, 24), h, leg=True)
    elif c == "S":
        spine(p, p.frame(573, 43, 39, 0.87), h)
    elif c == "T":
        w = p.frame(599, 18, 18, 0.86)
        x = (w - d) / 2
        p.out(
            (0, h - b), (0, h), (w, h), (w, h - b), (x + d, h - b), (x + d, 0), (x, 0), (x, h - b)
        )
        p.channel(x, 0, h)
    elif c == "U":
        curved_bottom(p, p.frame(592, 67, 69), h)
    elif c == "V":
        w = p.frame(657, 17, 18)
        apex(p, w, h, bar=None)
        p.reflect(x=w, y=h)
    elif c == "W":
        double_v(p, p.frame(941, 17, 18, 1.65), h)
    elif c == "X":
        cross(p, p.frame(637, 22, 21, 1.08), h)
    elif c == "Y":
        fork(p, p.frame(656, 18, 19), h)
    elif c == "Z":
        diagonals(p, p.frame(580, 37, 37, 0.88), h, True)
    else:
        raise KeyError(c)
