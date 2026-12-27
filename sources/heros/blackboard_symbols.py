"""Small Greek blackboard letters, the cursive symbols and partial."""

from math import hypot

from fontTools.misc.bezierTools import (
    curveCurveIntersections,
    curveLineIntersections,
    splitCubicAtT,
)

from blackboard_caps import _intersect, cee, cross, curved_bottom, fork, kay
from blackboard_figures import stack
from blackboard_lower import arch, shoulder, turned_stem


def alpha(p, w):
    """Single-storey alpha with a short, turned exit on the right."""
    d, s, b = p.d, 1.029 * p.s, p.b
    h = p.X
    low, top = -p.overshoot, h + p.overshoot
    y = h / 2
    r = w - 0.127 * w
    x = r - s
    k = 0.571
    centre = 0.5 * r
    q = max(centre + 0.177 * s, d + 0.427 * (x - d))
    right = x + s * 0.765
    arc = (
        (centre, top),
        (centre + 0.61 * (right - centre), top),
        (right, y + 0.598 * (top - y)),
        (right, y),
    )
    edge = _intersect(arc, 0, x)[0]
    start = 0.24 * h
    end = -0.44 * p.overshoot
    join = h - edge[3][1]
    p.out(
        (centre, top),
        edge[1] + edge[2] + edge[3],
        (x, h),
        (r, h),
        (r, start),
        (r, start - 0.62 * (start - end - b), w - 0.61 * (w - r), end + b, w, end + b),
        (w, end),
        (w - 0.681 * (w - x), end, x, end + 0.288 * (join - end), x, join),
        (edge[2][0], h - edge[2][1], edge[1][0], h - edge[1][1], centre, low),
        (centre * (1 - k), low, 0, y - k * (y - low), 0, y),
        (0, y + k * (top - y), centre * (1 - k), top, centre, top),
    )
    p.oval(d, low + b, x, top - b, 0.578, hole=True, cx=q)
    p.crescent(0, low, top, centre, q, k)


def beta(p, w, variant):
    """Descending beta has a single connected counter. In the curled
    variant the waist opens to the right, separating two closed loops."""
    h, d, b, s = p.asc, p.d, p.b * 0.958, p.s
    low, top = -p.overshoot, h + 0.614 * p.overshoot
    r = w - 0.071 * w
    y = 0.538 * h
    q = d + 0.443 * (r - d - s)
    x = min(q - 0.087 * s, 0.491 * w)
    z = d + 0.426 * (w - d - s)
    u, v = 0.751 * h, 0.261 * h
    t, l = top - b, low + b
    up = ((0, u), (0, u + 0.623 * (top - u)), (0.368 * x, top), (x, top))
    inside = ((d, u), (d, u + 0.603 * (t - u)), (q - 0.609 * (q - d), t), (q, t))
    begin = (up[0], up[1] + up[2] + up[3], (x + 0.632 * (r - x), top, r, u + 0.6 * (top - u), r, u))
    if variant:
        base, high = 0.579 * h, 0.492 * h
        head, shoulder_y = base + 0.062 * h, high - 0.071 * h
        peak = 0.533 * w
        lower = ((0, v), (0, v - 0.588 * (v - low)), (0.42 * peak, low), (peak, low))
        inner = ((d, v), (d, v - 0.59 * (v - l)), (z - 0.612 * (z - d), l), (z, l))
        p.out(
            *begin,
            (r, base + 0.298 * (u - base), q + 0.61 * (r - q), base, q, base),
            (q - 0.39 * (q - d), base, d + 0.156 * (q - d), base + 0.012 * h, d, head),
            (d, shoulder_y),
            (d + 0.221 * (z - d), high - 0.022 * h, z - 0.56 * (z - d), high, z, high),
            (z + 0.609 * (w - z), high, w, v + 0.59 * (high - v), w, v),
            (w, v - 0.6 * (v - low), peak + 0.607 * (w - peak), low, peak, low),
            lower[2] + lower[1] + lower[0],
        )
        inner_base = base + 0.821 * b
        inner_top = high - 0.916 * b
        p.cut(
            inside[0],
            inside[1] + inside[2] + inside[3],
            (q + 0.632 * (r - s - q), t, r - s, u + 0.53 * (t - u), r - s, u),
            (r - s, u - 0.61 * (u - inner_base), q + 0.61 * (r - s - q), inner_base, q, inner_base),
            (q - 0.529 * (q - d), inner_base, d, inner_base + 0.518 * (u - inner_base), d, u),
        )
        p.oval(d, l, w - s, inner_top, 0.587, hole=True)
        p.cut((p.r, u), *p.fade(up, inside), (d - p.r, v), *p.fade(inner, lower))
        return
    a, e = y - 0.42 * b, y + 0.44 * b
    top_right = ((r, u), (r, u - 0.615 * (u - a)), (q + 0.591 * (r - q), a), (q, a))
    low_right = ((z, e), (z + 0.641 * (w - z), e), (w, v + 0.64 * (e - v)), (w, v))
    pt = curveCurveIntersections(top_right, low_right)[0]
    upper = splitCubicAtT(*top_right, pt.t1)[0]
    lower = splitCubicAtT(*low_right, pt.t2)[1]
    left = _intersect(shoulder(d, z, v, low, s, 0.566), 0, d)[1]
    p.out(
        *begin,
        upper[1] + upper[2] + upper[3],
        lower[1] + lower[2] + lower[3],
        (w, v - 0.61 * (v - low), z + 0.608 * (w - z), low, z, low),
        left[2] + left[1] + left[0],
        (d, p.desc),
        (0, p.desc),
    )
    end = d + 0.19 * (w - d - s)
    j, k = y + 0.475 * b, y - 0.475 * b
    p.cut(
        inside[0],
        inside[1] + inside[2] + inside[3],
        (q + 0.596 * (r - s - q), t, r - s, u + 0.57 * (t - u), r - s, u),
        (r - s, u - 0.61 * (u - j), q + 0.581 * (r - s - q), j, q, j),
        (end, j),
        (end, k),
        (z, k),
        (z + 0.64 * (w - s - z), k, w - s, v + 0.64 * (k - v), w - s, v),
        (w - s, v - 0.62 * (v - l), z + 0.614 * (w - s - z), l, z, l),
        (z - 0.58 * (z - d), l, d, v - 0.517 * (v - l), d, v),
    )
    p.cut((p.r, p.desc + p.cap), (p.r, u), *p.fade(up, inside), (d - p.r, p.desc + p.cap))


def delta(p, w):
    """A low round with a reverse curve growing into the open head."""
    h = p.asc
    s, b, d = p.s, p.b, p.d
    low, high = -p.overshoot, 0.607 * h
    top = h + 0.731 * p.overshoot
    mid = (low + high) / 2
    x = 0.493 * w
    q = max(x + 0.213 * s, d + 0.397 * (w - s - d))
    r, u = 0.893 * w, 0.934 * h
    a, z = 0.222 * w, 0.572 * w
    y = 0.816 * h
    top_right = x + 0.932 * s
    join = high + min(0.828 * b, 15)
    dx = 0.55 * (w - top_right)
    dy = 0.458 * s + 22
    reach = 0.58 * (x - a)
    rise = reach * dy / dx
    p.out(
        (r, u),
        (r - 0.087 * w, top - 0.011 * h, z + 0.14 * w, top, z, top),
        (z - 0.214 * w, top, a, top - 0.071 * h, a, y),
        (a, y - 0.582 * (y - high), x - reach, high + 0.149 * (y - high), x, high),
        (0.196 * w, high, 0, mid + 0.175 * h, 0, mid),
        (0, mid - 0.183 * h, 0.199 * w, low, x, low),
        (x + 0.312 * w, low, w, mid - 0.187 * h, w, mid),
        (w, mid + 0.592 * (high - mid), top_right + dx, join - dy, top_right, join),
        (top_right - reach, join + rise, a + s, y - 0.513 * (y - high), a + s, y),
        (a + s, y + 0.637 * (top - b - y), z - 0.624 * (z - a - s), top - b, z, top - b),
        (z + 0.122 * w, top - b, r - 0.129 * w, u - 0.374 * b, r - 0.483 * s, u - 0.773 * b),
    )
    p.oval(d, low + b, w - s, high - b, 0.576, hole=True, cx=q)
    p.crescent(0, low, high, x, q, 0.583)


def lamda(p, w):
    """Straight doubled leg flowing from an angled upper terminal."""
    h, s, b = p.asc, p.s, p.b
    d = p.d
    y = 0.685 * h
    for _ in range(3):
        run = w - d
        slope = 0.662 * run / y
        d = 0.967 * p.d * hypot(1, slope)
    run = w - d
    left = run - slope * y
    turn = h + 0.423 * p.overshoot
    x = 0.051 * w
    inner = (
        (left, y),
        (left - 0.543 * slope * (turn - b - y), y + 0.543 * (turn - b - y)),
        (x + 0.521 * (left - x), turn - b),
        (x, turn - b),
    )
    outer = (
        (left + d, y),
        (left + d - 0.645 * slope * (turn - y), y + 0.645 * (turn - y)),
        (x + 0.713 * (left + d - x), turn),
        (x, turn),
    )
    k = 0.807 * run / h
    dx = s * hypot(1, k)
    t = run / (slope + k)
    u = (run - dx) / (slope + k)
    p.out(
        (0, 0),
        (k * t, t),
        inner[0],
        inner[1] + inner[2] + inner[3],
        (x * 0.365, turn - b),
        (x * 0.365, turn),
        (x, turn),
        outer[2] + outer[1] + outer[0],
        (w, 0),
        (run, 0),
        (dx + k * u, u),
        (dx, 0),
    )
    r = d * p.r / p.d
    p.cut(
        (run - slope * p.cap + r, p.cap),
        (left + r, y),
        *p.fade(inner, outer, 0.795),
        (w - r - slope * p.cap, p.cap),
    )


def mu(p, w):
    """The long descender is paired, the shorter stem kicks out to the right."""
    d, s, b = p.d, p.s, p.b
    h = p.X
    low = -0.81 * p.overshoot
    r = 0.89 * w
    z = r - s
    x = (d + z) / 2
    y = 0.416 * h
    l = _intersect(shoulder(d, x, y, low, s, 0.627), 0, d)[1]
    turn = l[0][1]
    start = 0.253 * h
    p.out(
        (0, p.desc),
        (0, h),
        (d, h),
        (d, y),
        (d, y - 0.61 * (y - low - b), x - 0.613 * (x - d), low + b, x, low + b),
        (x + 0.613 * (z - x), low + b, z, y - 0.61 * (y - low - b), z, y),
        (z, h),
        (r, h),
        (r, start),
        (r, start - 0.64 * (start - b), r + 0.263 * (w - r), b, w, b),
        (w, 0),
        (w - 0.627 * (w - z), 0, z, 0.401 * turn, z, turn),
        (2 * x - l[1][0], l[1][1], 2 * x - l[2][0], low, x, low),
        l[2] + l[1] + l[0],
        (d, p.desc),
    )
    p.channel(0, p.desc, h)


def nu(p, w):
    h = p.X
    run = 0.296 * w
    d = p.d * 0.967 * hypot(1, run / h)
    s = p.s
    x = run + d
    y = 0.624 * h
    rise = min(0.382 * h, 0.856 * s)
    tip = x - run * rise / h
    p.out(
        (0, h),
        (d, h),
        (tip, rise),
        (tip + 0.675 * (w - s - tip), rise + 0.108 * h, w - s, y - 0.588 * (y - rise), w - s, y),
        (w - s, y + 0.123 * h, w - s - 0.023 * w, h - 0.106 * h, w - s - 0.047 * w, h),
        (w - 0.056 * w, h),
        (w - 0.025 * w, h - 0.114 * h, w, y + 0.128 * h, w, y),
        (w, y - 0.302 * h, w - 0.26 * (w - x), 0.127 * h, x, 0),
        (run, 0),
    )
    shift = p.cap * run / h
    r = p.r * d / p.d
    p.cut(
        (r + shift, h - p.cap),
        (d - r + shift, h - p.cap),
        (x - r - shift, p.cap),
        (run + r - shift, p.cap),
    )


def sigma(p, w):
    """The terminal sweeps up and out from the top of the round."""
    h, d, s, b = p.X, p.d * 1.027, p.s * 1.019, p.b
    low, high = -p.overshoot, h + p.overshoot
    r, y = 0.881 * w, h / 2
    x = r / 2
    q = max(x + 0.22 * s, d + 0.399 * (r - s - d))
    arc = ((x, high), (x + 0.579 * x, high), (r, y + 0.581 * (high - y)), (r, y))
    line = ((x, high - b), (w, high - b + 0.022 * h))
    pt = curveLineIntersections(arc, line)[0]
    end = splitCubicAtT(*arc, pt.t1)[1]
    p.out(
        (x, high),
        (x + 0.181 * w, high, w - 0.135 * w, high + 0.009 * h, w - 0.018 * w, high + 0.037 * h),
        (w, high - b + 0.022 * h),
        end[0],
        end[1] + end[2] + end[3],
        (r, y - 0.58 * (y - low), x + 0.577 * x, low, x, low),
        (0.423 * x, low, 0, y - 0.58 * (y - low), 0, y),
        (0, y + 0.58 * (high - y), 0.423 * x, high, x, high),
    )
    p.oval(d, low + b, r - s, high - b, 0.575, hole=True, cx=q)
    p.crescent(0, low, high, x, q, 0.579, 1.027)


def tail(p, w, x, top):
    """Continue an incoming horizontal tangent into the turned Greek tail.
    The return is slightly shorter than the upper part of its curve."""
    bottom = p.desc
    y = (top + bottom) / 2
    z = x + 0.081 * (w - x)
    right = w - 0.088 * w
    s = min(0.928 * p.s, 0.716 * (right - z))
    t = bottom + 0.908 * top
    return (
        (x + 0.632 * (right - x), top, right, y + 0.613 * (top - y), right, y),
        (right, y - 0.612 * (y - bottom), z + 0.59 * (right - z), bottom, z, bottom),
        (z, t),
        (z + 0.594 * (right - s - z), t, right - s, t + 0.418 * (y - t), right - s, y),
        (right - s, 0.386 * y, x + 0.64 * (right - s - x), 0, x, 0),
    )


def zeta(p, w, final=False):
    """The final sigma exchanges zeta's high straight cap for an open arch."""
    h, d, s, b = p.X if final else p.asc, p.d, p.s, p.b
    x = max(0.511 * w, d + 0.248 * (w - d))
    high = h + p.overshoot if final else h
    y = 0.502 * h if final else 0.357 * h
    if final:
        z = 0.554 * w
        q = max(d + 0.417 * (w - d - s), z + 0.133 * s)
        outer = ((0, y), (0, y + 0.598 * (high - y)), (0.435 * z, high), (z, high))
        inner = (
            (d, y),
            (d, y + 0.591 * (high - b - y)),
            (q - 0.583 * (q - d), high - b),
            (q, high - b),
        )
        cap = (
            (z + 0.184 * w, high, 0.871 * w, high - 0.035 * h, w, high - 0.123 * h),
            (w - 0.417 * s, high - 0.123 * h - 0.866 * b),
            (0.844 * w, high - 0.915 * b - 0.026 * h, q + 0.106 * w, high - b, q, high - b),
        )
    else:
        t = h - b
        outer = ((0, y), (0, y + 0.442 * (t - y)), (0.426 * (w - d), t - 0.172 * h), (w - d, t))
        inner = ((d, y), (d, y + 0.433 * (t - y)), (d + 0.437 * (w - d), t - 0.175 * h), (w, t))
        cap = ((0.045 * w, t), (0.045 * w, h), (w, h), (w, t))
    bottom = ((0, y), (0, 0.396 * y), (0.394 * x, 0), (x, 0))
    turn = ((d, y), (d, y - 0.626 * (y - b)), (x - 0.63 * (x - d), b), (x, b))
    p.out(
        (0, y),
        outer[1] + outer[2] + outer[3],
        *cap,
        inner[2] + inner[1] + inner[0],
        turn[1] + turn[2] + turn[3],
        *tail(p, w, x, b),
        bottom[2] + bottom[1] + bottom[0],
    )
    if final:
        rise = p.fade(outer, inner)
    else:
        a = p.r
        t = h - 0.886 * b
        rise = (
            (a, y + 0.439 * (t - y), a + 0.429 * (w - d), t - 0.173 * h, a + w - d, t),
            (w - a, t),
            (w - a - 0.565 * (w - d), t - 0.173 * h, d - a, y + 0.434 * (t - y), d - a, y),
        )
    p.cut((p.r, y), *rise, *p.fade(turn, bottom))


def rho(p, w, curled=False):
    h, d, b, s = p.X, p.d, p.b, p.s
    low = -p.overshoot
    high = h + p.overshoot
    y = h / 2
    x = 0.503 * w
    q = max(d + 0.413 * (w - d - s), x + 0.168 * s)
    z = q + 0.07 * s
    k = 0.575
    join = _intersect(shoulder(d, z, y, low, s, k), 0, d)[1]
    cap = ((0, y), (0, y + k * (high - y)), (0.401 * x, high), (x, high))
    inside = ((d, y), (d, y + k * (high - y - b)), (q - k * (q - d), high - b), (q, high - b))
    if curled:
        start = min(0.023 * h, join[0][1] - 0.056 * h)
        bottom = p.desc + 0.086 * h
        u = bottom + 0.931 * b
        end = max(0.482 * w, d + 0.061 * w)
        outer = (
            (0, start),
            (0, start - 0.66 * (start - bottom)),
            (end * 0.349, bottom),
            (end, bottom),
        )
        inner = (
            (d, start),
            (d, start - 0.684 * (start - u)),
            (end - 0.612 * (end - d), u),
            (end, u),
        )
        foot = (
            inner[0],
            inner[1] + inner[2] + inner[3],
            (end + 0.181 * w, u, 0.839 * w, u - 0.019 * h, 0.926 * w, u - 0.108 * h),
            (0.926 * w - 0.618 * s, p.desc - 0.015 * h),
            (0.827 * w - 0.529 * s, bottom - 0.012 * h, end + 0.152 * w, bottom, end, bottom),
            outer[2] + outer[1] + outer[0],
        )
        channel = ((d - p.r, start), *p.fade(inner, outer, 0.806))
    else:
        foot = ((d, p.desc), (0, p.desc))
        channel = ((d - p.r, p.desc + p.cap), (p.r, p.desc + p.cap))
    p.out(
        cap[0],
        cap[1] + cap[2] + cap[3],
        (x + 0.608 * (w - x), high, w, y + 0.576 * (high - y), w, y),
        (w, y - 0.582 * (y - low), z + 0.611 * (w - z), low, z, low),
        join[2] + join[1] + join[0],
        *foot,
    )
    p.oval(d, low + b, w - s, high - b, k, hole=True, cx=q)
    p.cut((p.r, y), *p.fade(cap, inside), *channel)


def pi(p, w):
    """A broad table with the left end turned down."""
    h, d, b, s = p.X, p.d, p.b, p.s
    x = 0.231 * w
    z = max(0.834 * w, x + d + s + 0.089 * w)
    y = h - b
    low = 0.673 * h
    a = min(0.862 * s, 0.638 * x)
    p.out(
        (0, low),
        (0, low + 0.674 * (h - low), 0.302 * x, h, x, h),
        (w, h),
        (w, y),
        (z, y),
        (z, 0),
        (z - s, 0),
        (z - s, y),
        (x + d, y),
        (x + d, 0),
        (x, 0),
        (x, y),
        (x - 0.632 * (x - a), y, a, low + 0.579 * (y - low), a, low),
    )
    p.channel(x, 0, h)


def phi(p, w):
    """Open phi, with the ascending stroke closing only the right counter."""
    h, d, b, s = p.X, p.d, p.b, p.s
    x = (w - d) / 2
    z = x + d
    low = -p.overshoot
    top = h + p.overshoot
    y = h / 2
    t = 0.293 * w
    q = z + 0.331 * (w - z - s)
    a = 0.721 * w
    k = 0.588
    start = ((x, y), (x, y + 0.625 * (top - y)), (a - 0.614 * (a - x), top), (a, top))
    inner = ((z, y), (z, y + 0.644 * (top - y - b)), (q - 0.676 * (q - z), top - b), (q, top - b))
    p.out(
        (x, p.desc),
        (x, low),
        (x * 0.417, low, 0, y - 0.581 * (y - low), 0, y),
        (0, y + 0.21 * h, t - 0.158 * w, top - 0.095 * h, t, top),
        (t + 0.248 * s, top - 0.975 * b),
        (t - 0.627 * (t - s), top - 0.975 * b - 0.064 * h, s, y + 0.118 * h, s, y),
        (s, y - k * (y - low - b), x - k * (x - s), low + b, x, low + b),
        start[0],
        start[1] + start[2] + start[3],
        (a + 0.653 * (w - a), top, w, y + 0.606 * (top - y), w, y),
        (w, y - 0.6 * (y - low), z + 0.635 * (w - z), low, z, low),
        (z, p.desc),
    )
    p.cut(
        inner[0],
        inner[1] + inner[2] + inner[3],
        (q + 0.631 * (w - s - q), top - b, w - s, y + 0.589 * (top - b - y), w - s, y),
        (w - s, y - k * (y - low - b), z + k * (w - z - s), low + b, z, low + b),
    )
    p.cut(
        (x + p.r, p.desc + p.cap),
        (x + p.r, y),
        *p.fade(start, inner, 0.816),
        (z - p.r, p.desc + p.cap),
    )


def omega(p, w, roof):
    """Cupped omega and the roofed pi symbol. The bowl junction is
    positioned by the meeting of the two outside curves."""
    d, b, s = p.d, p.b, p.s
    h = p.X
    bottom = -p.overshoot
    low = bottom + b
    mid = 0.534 * h
    t = h - b if roof else h
    a = 0.064 * w
    offset = 0.07 * w if roof else 0
    l, r = offset, w - offset
    left = l + d
    right = r - s
    centre = (left + right) / 2
    size = 0.936 * s
    x, z = centre - size / 2, centre + size / 2
    q = (left + x) / 2
    v = (z + right) / 2
    m = max((l + z) / 2, q - 0.273 * s)
    n = (x + r) / 2
    y = 0.413 * h
    k = 0.618
    rise = ((m, bottom), (m + k * (z - m), bottom), (z, y - k * (y - bottom)), (z, y))
    fall = ((x, y), (x, y - k * (y - bottom)), (n - k * (n - x), bottom), (n, bottom))
    meet = curveCurveIntersections(rise, fall)[0]
    first = splitCubicAtT(*rise, meet.t1)[0]
    second = splitCubicAtT(*fall, meet.t2)[1]
    outside = ((l, mid), (l, mid - k * (mid - bottom)), (m - 0.604 * (m - l), bottom), (m, bottom))
    inside = ((left, mid), (left, mid - k * (mid - low)), (q - k * (q - left), low), (q, low))
    start = (
        (l, mid),
        (l, mid + 0.41 * (t - mid)),
        (l + 0.413 * a, t - 0.29 * (t - mid)),
        (l + a, t),
    )
    end = (
        (left, mid),
        (left, mid + 0.419 * (t - mid)),
        (left + 0.366 * a, t - 0.31 * (t - mid)),
        (left + a, t),
    )
    stem_top = 0.528 * h
    if roof:
        head = ((w, t), (w, h), (0, h), (0, t), start[3])
    right_outer = (
        (r, mid),
        (r, mid + 0.41 * (t - mid)),
        (r - 0.413 * a, t - 0.29 * (t - mid)),
        (r - a, t),
    )
    right_inner = (
        (right, mid),
        (right, mid + 0.419 * (t - mid)),
        (right - 0.366 * a, t - 0.31 * (t - mid)),
        (right - a, t),
    )
    outer = (
        start[0],
        outside[1] + outside[2] + outside[3],
        first[1] + first[2] + first[3],
        second[1] + second[2] + second[3],
        (n + 0.604 * (r - n), bottom, r, mid - k * (mid - bottom), r, mid),
        right_outer[1] + right_outer[2] + right_outer[3],
    )
    inner = (
        right_inner[3],
        right_inner[2] + right_inner[1] + right_inner[0],
        (right, mid - k * (mid - low), v + k * (right - v), low, v, low),
        (v - k * (v - z), low, z, y - k * (y - low), z, y),
        (z, stem_top),
        (x, stem_top),
        (x, y),
        (x, y - k * (y - low), q + k * (x - q), low, q, low),
        inside[2] + inside[1] + inside[0],
        end[1] + end[2] + end[3],
    )
    top_left = start[2] + start[1] + start[0]
    if roof:
        p.out(*outer, *head, top_left)
        p.cut(*inner)
    else:
        p.out(*outer, *inner, start[3], top_left)
    cap = t if not roof else h
    shift = p.cap * a / (cap - mid)
    p.cut(
        (l + p.r, mid),
        *p.fade(outside, inside),
        (
            left - p.r,
            mid + 0.412 * (t - mid),
            left - p.r + 0.411 * a,
            cap - p.cap - 0.252 * (t - mid),
            left - p.r + a - shift,
            cap - p.cap,
        ),
        (l + p.r + a - shift, cap - p.cap),
        (
            l + p.r + 0.411 * a,
            cap - p.cap - 0.252 * (t - mid),
            l + p.r,
            mid + 0.412 * (t - mid),
            l + p.r,
            mid,
        ),
    )


def theta_symbol(p, w):
    """Looped theta. The cross-stroke leaves the bowl on the right."""
    h, d, b, s = p.asc, p.d, 0.959 * p.b, p.s
    bottom, top = -p.overshoot, h + p.overshoot
    middle = 0.501 * h
    upper, lower = middle + b / 2, middle - b / 2
    r = 0.888 * w
    x = r - d
    a = 0.046 * w
    u, v = 0.714 * h, 0.261 * h
    high, low = top - b, bottom + b
    q = (a + s + x) / 2
    z = (s + x) / 2
    peak = min(0.491 * w, q + 0.204 * s)
    t = min(0.439 * w, z + 0.196 * s)
    arc = ((r, u), (r, u + 0.595 * (top - u)), (peak + 0.588 * (r - peak), top), (peak, top))
    inner = ((x, u), (x, u + 0.592 * (high - u)), (q + 0.592 * (x - q), high), (q, high))
    foot = ((r, v), (r, v - 0.619 * (v - bottom)), (t + 0.621 * (r - t), bottom), (t, bottom))
    rise = ((x, v), (x, v - 0.633 * (v - low)), (z + 0.621 * (x - z), low), (z, low))
    p.out(
        (r, upper),
        arc[0],
        arc[1] + arc[2] + arc[3],
        (peak - 0.603 * (peak - a), top, a, u + 0.602 * (top - u), a, u),
        (a, u - 0.593 * (u - lower), q - 0.651 * (q - a), lower, q, lower),
        (x, lower),
        rise[0],
        rise[1] + rise[2] + rise[3],
        (z - 0.639 * (z - s), low, s, v - 0.537 * (v - low), s, v),
        (s, 0.367 * h),
        (0, 0.367 * h),
        (0, v),
        (0, v - 0.571 * (v - bottom), t * 0.384, bottom, t, bottom),
        foot[2] + foot[1] + foot[0],
        (r, lower),
        (w, lower),
        (w, upper),
    )
    p.cut(
        (x, upper),
        inner[0],
        inner[1] + inner[2] + inner[3],
        (q - 0.592 * (q - a - s), high, a + s, u + 0.569 * (high - u), a + s, u),
        (a + s, u - 0.607 * (u - upper), q - 0.628 * (q - a - s), upper, q, upper),
    )
    p.cut((r - p.r, u), *p.fade(arc, inner), (x + p.r, v), *p.fade(rise, foot))


def kappa_symbol(p, w):
    """The curved variant rises from the foot into a long upstroke.
    Interrupt that curve for the splayed leg."""
    h, d, s, b = p.X, p.d, p.s, p.b
    bottom = -p.overshoot
    y = 0.393 * h
    low = bottom + b
    left = 0.062 * w
    x = max(0.358 * w, d + 0.09 * w)
    q = max(x - 0.11 * s, d + 0.079 * w)
    u = w - 0.045 * w
    run = u - x
    right = u - 0.967 * s * hypot(1, run / h)
    upper = ((d, y), (d, y - 0.61 * (y - low)), (q - 0.627 * (q - d), low), (q, low))
    outer = ((0, y), (0, y - 0.616 * (y - bottom)), (x * 0.381, bottom), (x, bottom))
    start = ((left, h), (0.409 * left, h - 0.195 * h, 0, y + 0.181 * h, 0, y))
    arm = ((x, bottom), (x + 0.419 * run, bottom), (u - 0.36 * run, h - 0.377 * h), (u, h))
    t = 0.45 + 0.041 * s / h
    span = 0.388 * s / h
    a = splitCubicAtT(*arm, t - span)[0]
    z = splitCubicAtT(*arm, t + span)[1]
    end = w - 0.047 * w
    lo = bottom + 7
    p.out(
        *start,
        outer[1] + outer[2] + outer[3],
        a[1] + a[2] + a[3],
        (a[3][0] + 0.123 * (end - a[3][0]), 0.136 * h, end - 0.225 * (end - a[3][0]), lo, end, lo),
        (w, lo + 4),
        (w, lo + b + 5),
        (end, lo + b),
        (
            end - 0.228 * (end - z[0][0]),
            lo + b,
            z[0][0] + 0.232 * (end - z[0][0]),
            z[0][1] - 0.079 * h,
            *z[0],
        ),
        z[1] + z[2] + z[3],
        (right, h),
        (right - 0.34 * (right - q), h - 0.361 * h, q + 0.444 * (right - q), low, q, low),
        upper[2] + upper[1] + upper[0],
        (d, y + 0.181 * h, d + 0.409 * left, h - 0.195 * h, d + left, h),
    )
    a = left * (1 - 1.844 * p.cap / h)
    p.cut(
        (p.r, y),
        *p.fade(outer, upper),
        (
            d - p.r,
            y + 0.166 * h,
            d - p.r + 0.387 * a,
            h - p.cap - 0.173 * h,
            d - p.r + a,
            h - p.cap,
        ),
        (p.r + a, h - p.cap),
        (p.r + 0.387 * a, h - p.cap - 0.173 * h, p.r, y + 0.166 * h, p.r, y),
    )


def partial(p, w):
    """An oblique lower eye under a generous, open upper arc."""
    h, d, s, b = p.asc, p.d, p.s, p.b
    bottom, top = -p.overshoot, h + p.overshoot
    high = 0.557 * h
    y = (bottom + high) / 2
    x = w - d
    peak = 0.447 * w
    z = 0.464 * w
    q = (s + x) / 2
    a = max(0.083 * w, 0.46 * s)
    upper = top - b
    mid = 0.516 * h
    shoulder_y = (
        (q, high),
        (q + 0.602 * (x + 0.781 * s - q), high),
        (x + 0.781 * s, y + 0.617 * (high - y)),
        (x + 0.781 * s, y),
    )
    end = _intersect(shoulder_y, 0, x)[0]
    mid = max(mid, end[3][1] + 0.036 * h)
    outer = (
        (w, mid),
        (w, mid + 0.652 * (top - mid)),
        (peak + 0.603 * (w - peak), top),
        (peak, top),
    )
    inner = ((x, mid), (x, mid + 0.647 * (upper - mid)), (q + 0.618 * (x - q), upper), (q, upper))
    base = ((w, y), (w, y - 0.61 * (y - bottom)), (z + 0.621 * (w - z), bottom), (z, bottom))
    turn = (
        (x, y),
        (x, y - 0.574 * (y - bottom - b)),
        (q + 0.573 * (x - q), bottom + b),
        (q, bottom + b),
    )
    p.out(
        (a, 0.926 * h),
        (a + 0.086 * w, top - 0.017 * h, peak - 0.122 * w, top, peak, top),
        outer[2] + outer[1] + outer[0],
        base[0],
        base[1] + base[2] + base[3],
        (z * 0.428, bottom, 0, y - 0.578 * (y - bottom), 0, y),
        (0, y + 0.609 * (high - y), q * 0.39, high, q, high),
        end[1] + end[2] + end[3],
        inner[0],
        inner[1] + inner[2] + inner[3],
        (
            q - 0.136 * w,
            upper,
            a + 0.127 * w,
            upper - 0.031 * h,
            a + 0.471 * s,
            0.926 * h - 0.872 * b,
        ),
    )
    p.oval(s, bottom + b, x, high - b, 0.573, hole=True)
    p.cut((w - p.r, mid), *p.fade(outer, inner), (x + p.r, y), *p.fade(turn, base))
    p.glyph.transform(lambda x, y: (x + 0.114 * (y - 0.43 * h), y))


def small_greek(p, c):
    h, a, b = p.X, p.asc, p.b
    if c == "α":
        alpha(p, p.frame(562, 35, 18, 1.148))
    elif c in "βϐ":
        beta(p, p.frame(553, 56 if c == "β" else 38, 41, 1.148), c == "ϐ")
    elif c == "γ":
        fork(p, p.frame(523, 17, 18, 1.147), h - p.desc)
        p.glyph.transform(lambda x, y: (x, y + p.desc))
    elif c == "δ":
        delta(p, p.frame(499, 36, 36, 1.124))
    elif c == "ε":
        stack(p, p.frame(458, 35, 29, 1.125), h)
    elif c in "ζς":
        zeta(p, p.frame(487, 34, 26, 1.12), final=c == "ς")
    elif c == "η":
        arch(p, p.frame(468, 59, 61, 1.12), h, base=p.desc)
    elif c == "ι":
        turned_stem(p, p.frame(267, 60, 25), h)
    elif c == "κ":
        kay(p, p.frame(494, 59, 21, 1.117), h, h)
    elif c == "λ":
        lamda(p, p.frame(545, 15, 17, 1.143))
    elif c == "μ":
        mu(p, p.frame(547, 61, 20, 1.21))
    elif c == "ν":
        nu(p, p.frame(492, 17, 31, 1.196))
    elif c == "ξ":
        stack(p, p.frame(491, 34, 35, 1.16), a, hook=tail)
    elif c == "π":
        pi(p, p.frame(618, 16, 20, 1.356))
    elif c in "ρϱ":
        rho(p, p.frame(503, 56, 35, 1.145), c == "ϱ")
    elif c == "σ":
        sigma(p, p.frame(574, 34, 20, 1.23))
    elif c == "τ":
        w = p.frame(468, 17, 26, 1.062)
        turned_stem(p, w, h, (w - p.d) / 2, tau=True)
    elif c == "υ":
        curved_bottom(p, p.frame(463, 53, 56, 1.106), h)
    elif c == "φ":
        phi(p, p.frame(636, 37, 37, 1.405))
    elif c == "χ":
        cross(p, p.frame(549, 20, 20, 1.163), h, p.desc)
    elif c in "ωϖ":
        roof = c == "ϖ"
        omega(p, p.frame(795 if roof else 687, 23 if roof else 36, 23 if roof else 36, 1.677), roof)
    elif c in "ϵ϶":
        w = p.frame(488, 34, 34, 1.078)
        cee(p, w, h, epsilon=True)
        if c == "϶":
            p.reflect(x=w)
    elif c == "ϑ":
        theta_symbol(p, p.frame(562, 38, 21, 1.178))
    elif c == "ϰ":
        kappa_symbol(p, p.frame(599, 35, 18, 1.234))
    elif c == "∂":
        partial(p, p.frame(527, 45, 54, 1.143))
    elif c == "ϝ":
        w = p.frame(469, 59, 29, 1.062)
        d = p.d
        r = w - 0.118 * w
        y = 0.486 * h
        p.out(
            (0, p.desc),
            (0, h),
            (w, h),
            (w, h - b),
            (d, h - b),
            (d, y),
            (r, y),
            (r, y - 1.717 * b),
            (r - 0.874 * p.s, y - 1.717 * b),
            (r - 0.874 * p.s, y - 0.906 * b),
            (d, y - 0.906 * b),
            (d, p.desc),
        )
        p.channel(0, p.desc, h)
    else:
        raise KeyError(c)
