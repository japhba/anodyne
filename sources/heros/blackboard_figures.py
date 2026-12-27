"""Lining blackboard figures. Round figures and the two lobes of epsilon."""

from math import hypot

from fontTools.misc.bezierTools import (
    curveCurveIntersections,
    curveLineIntersections,
    splitCubicAtT,
)

from blackboard_caps import _intersect, round_letter
from blackboard_lower import shoulder


def two(p, w, h):
    """The channel turns through the crown and opens out over the foot."""
    s, b = p.s, p.b
    d = p.d * 1.035
    high = h + p.overshoot
    y = 0.712 * h
    x = 0.484 * w
    q = (s + w - d) / 2
    z = high - b
    low = 0.89 * b
    dy = y - low
    left = w - d
    deep = min(d * 0.212, 0.136 * dy)
    cap = ((w, y), (w, y + 0.645 * (high - y)), (x + 0.63 * (w - x), high), (x, high))
    inner = ((left, y), (left, y + 0.637 * (z - y)), (q + 0.625 * (left - q), z), (q, z))
    p.out(
        (0, 0.695 * h),
        (0.02 * w, 0.907 * h, x * 0.343, high, x, high),
        cap[2] + cap[1] + cap[0],
        (w, y - 0.453 * dy - deep, d + 0.063 * left, b + 0.384 * dy - deep, d, b),
        (w, b),
        (w, 0),
        (0, 0),
        (0, low),
        (0.056 * left, low + 0.391 * dy + deep, left, y - 0.454 * dy + deep, left, y),
        inner[1] + inner[2] + inner[3],
        (q - 0.647 * (q - s), z, s + 0.016 * w, z - 0.344 * (z - y), s, 0.683 * h),
    )
    a = p.r / p.d
    r = d * a
    f = 1 - 2 * a
    p.cut(
        (r, 0.795 * b),
        (
            r + 0.056 * left,
            low + 0.39 * dy + f * deep,
            left + r,
            y - 0.453 * dy + f * deep,
            left + r,
            y,
        ),
        *p.fade(inner, cap, 0.826),
        (
            w - r,
            y - 0.453 * dy - f * deep,
            d - r + 0.062 * left,
            b + 0.384 * dy - f * deep,
            d - r,
            0.795 * b,
        ),
    )


def stack(p, w, h, eight=False, hook=None):
    """A pair of joined bowls, with a crescent cut in each.

    Draw the full quarters first to establish both channels and the waist,
    then keep the outside of each curve up to its intersection with the
    adjoining lobe. Reflect for 3. The open form faces right for epsilon.
    """
    s = p.s
    b = p.b * (0.94 if h < p.H else 0.986)
    d = p.d * (0.933 if h < p.H else 0.977)
    low, high = (0, h) if hook else (-p.overshoot, h + p.overshoot)
    waist = 0.52 * h
    inset = 0.029 * w
    r = w - inset
    x = 0.511 * w if eight else 0.501 * w
    j, k = waist - 0.435 * b, waist + 0.435 * b
    u, v = (high + j) / 2, (k + low) / 2
    t, z = high - b, low + b
    m, n = waist + 0.48 * b, waist - 0.48 * b
    q = max(x + 0.226 * s, d + 0.407 * (w - d - s))
    if hook:
        x = q = max(0.537 * w, d + 0.223 * (w - d))

    def arc(left, y, centre, top):
        return (
            (left, y),
            (left, y + 0.582 * (top - y)),
            (centre + 0.612 * (left - centre), top),
            (centre, top),
        )

    def join(a, b):
        pt = curveCurveIntersections(a, b)[0]
        c = splitCubicAtT(*a, pt.t1)[0]
        e = splitCubicAtT(*b, pt.t2)[0]
        return c[1] + c[2] + c[3], e[2] + e[1] + e[0]

    def forward(c):
        return c[1] + c[2] + c[3]

    def back(c):
        return c[2] + c[1] + c[0]

    outer = arc(inset, u, x, high), arc(inset, u, x, j), arc(0, v, x, k), arc(0, v, x, low)
    inner = arc(inset + d, u, q, t), arc(inset + d, u, q, m), arc(d, v, q, n), arc(d, v, q, z)
    top, up, down, bottom = outer
    a, e, f, g = inner
    start = ((x, high), back(top), *join(up, down), forward(bottom))
    if hook:
        # In xi, the top is a straight cap and the lower bowl
        # flows straight into a descending hook.
        bar = q + 0.379 * (w - q)
        pt = curveLineIntersections(top, ((0, t), (w, t)))[0]
        clipped = splitCubicAtT(*top, pt.t1)[0]
        p.out(
            (inset, t),
            (inset, h),
            (w, h),
            (w, t),
            (q, t),
            back(a),
            forward(e),
            (bar, m),
            (bar, n),
            (q, n),
            back(f),
            forward(g),
            *hook(p, w, q, z),
            back(bottom),
            *join(down, up),
            forward(clipped),
        )
    elif eight:
        end = (
            back(arc(w, v, x, low)),
            *join(arc(w, v, x, k), arc(r, u, x, j)),
            forward(arc(r, u, x, high)),
        )
        p.out(*start, *end)
        p.cut((q, t), back(a), forward(e), back(arc(r - s, u, q, m)), forward(arc(r - s, u, q, t)))
        p.cut((q, n), back(f), forward(g), back(arc(w - s, v, q, z)), forward(arc(w - s, v, q, n)))
    else:
        bar = q + 0.235 * (w - q)
        p.out(
            *start,
            (x + 0.303 * w, low, w - 0.028 * w, low + 0.101 * h, w, 0.264 * h),
            (w - s, 0.28 * h),
            (w - s - 0.023 * w, z + 0.33 * (0.28 * h - z), q + 0.611 * (w - s - q), z, q, z),
            back(g),
            forward(f),
            (bar, n),
            (bar, m),
            (q, m),
            back(e),
            forward(a),
            (
                q + 0.614 * (r - s - q),
                t,
                r - s - 0.023 * w,
                t - 0.361 * (t - 0.742 * h),
                r - s,
                0.742 * h,
            ),
            (r, 0.758 * h),
            (r - 0.023 * w, high - 0.092 * h, x + 0.296 * w, high, x, high),
        )
    for i in (0, 2):
        offset = inset if i == 0 else 0
        y = u if i == 0 else v
        upper = 0.814 if i == 0 else 0.628
        lower = 0.655 if i == 0 else 0.834
        p.cut(
            (offset + p.r * d / p.d, y),
            *p.fade(outer[i], inner[i], upper),
            *p.fade(inner[i + 1], outer[i + 1], lower),
        )


def four(p, w, h):
    d, b = p.d * 0.978, p.b
    x = w - 0.153 * w - d
    low = 0.238 * h
    z = low + b
    slope = x / (h - z)
    dx = 0.968 * p.s * hypot(1, slope)
    p.out(
        (0, low),
        (0, z),
        (x, h),
        (x + d, h),
        (x + d, z),
        (w, z),
        (w, low),
        (x + d, low),
        (x + d, 0),
        (x, 0),
        (x, low),
    )
    p.cut((dx, z), (x, h - dx / slope), (x, z))
    a = p.r * d / p.d
    p.cut((x + a, p.cap), (x + a, h - p.cap), (x + d - a, h - p.cap), (x + d - a, p.cap))


def five(p, w, h):
    b, d, s = p.b, p.d, p.s
    high, low = 0.634 * h, -p.overshoot
    y = (high + low) / 2
    upper, lower = high - b, low + b
    q = 0.481 * w
    left, top = 0.034 * w, 0.094 * w
    bottom_y = 0.429 * h
    shoulder_y = min(high - 0.028 * h, bottom_y + b + 0.029 * h)
    bend = left + d
    slope = (top - left) / (h - bottom_y)
    anchor = bend + slope * (shoulder_y - bottom_y)
    x = max(0.537 * w, bend + 0.278 * (w - bend - s))
    p.out(
        (top, h),
        (w - 0.041 * w, h),
        (w - 0.041 * w, h - b),
        (top + d - b * slope, h - b),
        (anchor, shoulder_y),
        (
            anchor + 0.267 * (x - anchor),
            shoulder_y + 0.689 * (high - shoulder_y),
            x - 0.56 * (x - anchor),
            high,
            x,
            high,
        ),
        (x + 0.635 * (w - x), high, w, y + 0.171 * h, w, y),
        (w, y - 0.188 * h, q + 0.324 * w, low, q, low),
        (q - 0.289 * w, low, 0.038 * w, 0.074 * h, 0, 0.246 * h),
        (s, 0.263 * h),
        (s + 0.019 * w, lower + 0.051 * h, q - 0.178 * w, lower, q, lower),
        (q + 0.64 * (w - s - q), lower, w - s, y - 0.591 * (y - lower), w - s, y),
        (w - s, y + 0.611 * (upper - y), x + 0.591 * (w - s - x), upper, x, upper),
        (
            x - 0.544 * (x - bend),
            upper,
            bend + 0.253 * (x - bend),
            bottom_y + 0.74 * (upper - bottom_y),
            bend,
            bottom_y,
        ),
        (left, bottom_y),
    )
    shift = p.cap * slope
    a, z = left + shift, top - shift
    p.cut(
        (a + p.r, bottom_y + p.cap),
        (z + p.r, h - p.cap),
        (z + d - p.r, h - p.cap),
        (a + d - p.r, bottom_y + p.cap),
    )


def six(p, w, h):
    """A continuous rail through the open head and the closed bowl."""
    low, top = -p.overshoot, h + p.overshoot
    d, s, b = p.d * 1.021, p.s * 1.036, p.b
    x, high = 0.539 * w, 0.629 * h
    y, u = (high + low) / 2, 0.473 * h
    z = w - 0.012 * w
    q = max(0.5 * w + 0.198 * s, d + 0.406 * (w - d - s))
    a = (w + d - 0.834 * s) / 2
    shoulder_arc = shoulder(d, a, y, high, s, 0.567)
    join = _intersect(shoulder_arc, 0, d)[1]
    # The tangent to the head rises slightly past the shoulder at large weights.
    turn = max(u, join[0][1] + 0.019 * h)
    upper = top - b
    p.out(
        (z, 0.761 * h),
        (z - 0.047 * w, 0.922 * h, x + 0.241 * w, top, x, top),
        (x * 0.328, top, 0, turn + 0.611 * (top - turn), 0, turn),
        (0, y),
        (0, y - 0.615 * (y - low), 0.179 * w, low, 0.511 * w, low),
        (0.815 * w, low, w, y - 0.58 * (y - low), w, y),
        (w, y + 0.594 * (high - y), a + 0.589 * (w - a), high, a, high),
        join[2] + join[1] + join[0],
        (d, turn),
        (d, turn + 0.639 * (upper - turn), q - 0.631 * (q - d), upper, q, upper),
        (
            q + 0.57 * (z - s - q),
            upper,
            z - s - 0.031 * w,
            upper - 0.316 * (upper - 0.743 * h),
            z - s,
            0.743 * h,
        ),
    )
    p.oval(d, low + b, w - s, high - b, 0.578, hole=True)
    outer = ((0, turn), (0, turn + 0.611 * (top - turn)), (x * 0.328, top), (x, top))
    inner = (
        (d, turn),
        (d, turn + 0.639 * (upper - turn)),
        (q - 0.631 * (q - d), upper),
        (q, upper),
    )
    centre = (w + d - s) / 2
    base = ((0, y), (0, y - 0.615 * (y - low)), (0.179 * w, low), (0.511 * w, low))
    counter = (
        (d, y),
        (d, y - 0.578 * (y - low - b)),
        (centre - 0.578 * (centre - d), low + b),
        (centre, low + b),
    )
    p.cut(
        (p.r * d / p.d, y),
        (p.r * d / p.d, turn),
        *p.fade(outer, inner),
        (d - p.r * d / p.d, y),
        *p.fade(counter, base),
    )


def seven(p, w, h):
    b, d = p.b, p.d
    y = h - b
    x = 0.164 * w
    reach = w - x - d
    p.out(
        (0, h),
        (w, h),
        (w, y),
        (w - 0.583 * reach, 0.628 * h, x + d + 0.086 * reach, 0.366 * h, x + d, 0),
        (x, 0),
        (x + 0.087 * reach, 0.347 * h, w - d - 0.563 * reach, 0.655 * h, w - d, y),
        (0, y),
    )
    r, cap = p.r, p.cap
    p.cut(
        (x + r + 0.008 * reach, cap),
        (
            x + r + 0.097 * reach,
            0.368 * h,
            w - d + r - 0.558 * reach,
            0.649 * h,
            w - d + r,
            h - cap,
        ),
        (w - r, h - cap),
        (
            w - r - 0.57 * reach,
            0.634 * h,
            x + d - r + 0.095 * reach,
            0.381 * h,
            x + d - r + 0.008 * reach,
            cap,
        ),
    )


def figure(p, c):
    h = p.H
    if c == "0":
        round_letter(p, p.frame(526, 45, 45, 1.125), h, k=0.673)
    elif c == "1":
        w = p.frame(408, 43, 46)
        d, b = p.d, p.b
        x = 0.55 * (w - d)
        y = 0.844 * h
        p.out(
            (0, y),
            (x, h),
            (x + d, h),
            (x + d, b),
            (w, b),
            (w, 0),
            (0.019 * w, 0),
            (0.019 * w, b),
            (x, b),
            (x, h - 1.397 * b),
            (0.043 * w, y - 1.115 * b),
        )
        p.channel(x, 0, h)
    elif c == "2":
        two(p, p.frame(517, 39, 39, 1.083), h)
    elif c == "3":
        w = p.frame(531, 34, 41, 1.133)
        stack(p, w, h)
        p.reflect(x=w)
    elif c == "4":
        four(p, p.frame(561, 28, 25, 1.17), h)
    elif c == "5":
        five(p, p.frame(517, 37, 39, 1.099), h)
    elif c in "69":
        w = p.frame(534, 42, 42, 1.124)
        six(p, w, h)
        if c == "9":
            p.reflect(x=w, y=h)
    elif c == "7":
        seven(p, p.frame(518, 34, 36, 1.036), h)
    elif c == "8":
        stack(p, p.frame(537, 43, 43, 1.128), h, eight=True)
    else:
        raise KeyError(c)
