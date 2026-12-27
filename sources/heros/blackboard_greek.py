"""Greek-specific blackboard forms, including mathematical variants."""

from math import hypot

from fontTools.misc.bezierTools import curveCurveIntersections, splitCubicAtT

from blackboard_caps import apex, round_letter


def sigma(p, w, h, operator=False):
    """The white stroke follows the upper diagonal to the angle of the turn."""
    s = p.s * (1.144 if operator else 1)
    b = p.b * (1.16 if operator else 1)
    d = p.d * (1.123 if operator else 1)
    y = 0.506 * h - 0.266 * (d - s)
    run = 0.456 * w
    for _ in range(5):
        a = run / (h - b - y)
        z = run / (y - b)
        wide = d * 0.957 * hypot(1, a)
        narrow = s * 0.979 * hypot(1, z)
        run = (0.757 if operator else 0.753) * w - 0.5 * (wide + narrow)
    shoulder = (wide - narrow) / (a + z)
    p.out(
        (w, h),
        (0, h),
        (0, h - b),
        (run, y),
        (0, b),
        (0, 0),
        (w, 0),
        (w, b),
        (narrow, b),
        (run + wide - a * shoulder, y + shoulder),
        (wide, h - b),
        (w, h - b),
    )
    rail = wide * p.r / p.d

    def turn(x):
        t = (x - 0.559 * narrow) / (a + z)
        return run + x - a * t, y + t

    p.cut(
        (rail - 0.176 * b * a, h - 0.824 * b),
        (wide - rail - 0.176 * b * a, h - 0.824 * b),
        turn(wide - rail),
        turn(rail),
    )


def psi(p, w, lower):
    """Two single arms curve to the long, uninterrupted central stroke."""
    d, s, b = p.d, p.s, p.b
    bottom, high = (p.desc, p.asc) if lower else (0, p.H)
    top = p.X if lower else 0.937 * p.H
    low = -p.overshoot * 0.82 if lower else 0.265 * p.H
    y = 0.445 * p.X if lower else 0.601 * p.H
    x = (w - d) / 2
    z = x + d
    inner = low + b
    a = 0.593 * x
    c = 0.598 * (x - s)
    g = 0.573 * (y - low)
    j = 0.584 * (y - inner)
    p.out(
        (x, bottom),
        (x, low),
        (x - a, low, 0, y - g, 0, y),
        (0, top),
        (s, top),
        (s, y),
        (s, y - j, x - c, inner, x, inner),
        (x, high),
        (z, high),
        (z, inner),
        (z + c, inner, w - s, y - j, w - s, y),
        (w - s, top),
        (w, top),
        (w, y),
        (w, y - g, z + a, low, z, low),
        (z, bottom),
    )
    p.channel(x, bottom, high)


def phi(p, w, lower):
    """Closed phi. The counter pinches a little where it meets the centre."""
    d, s, b = p.d, p.s * 1.029, p.b
    base, top = (p.desc, p.asc) if lower else (0, p.H)
    low = -p.overshoot if lower else 0.147 * p.H
    high = p.X + p.overshoot if lower else 0.853 * p.H
    y = (low + high) / 2
    x = (w - d) / 2
    z = x + d
    t = 0.572 * x
    u = 0.568 * (high - y)
    p.out(
        (x, base),
        (x, low),
        (x - t, low, 0, y - u, 0, y),
        (0, y + u, x - t, high, x, high),
        (x, top),
        (z, top),
        (z, high),
        (z + t, high, w, y + u, w, y),
        (w, y - u, z + t, low, z, low),
        (z, base),
    )
    a, e = high - b, low + b
    v, j = 0.563 * (x - s), 0.56 * (a - y)
    p.cut((x, e), (x - v, e, s, y - j, s, y), (s, y + j, x - v, a, x, a))
    p.cut((z, e), (z + v, e, w - s, y - j, w - s, y), (w - s, y + j, z + v, a, z, a))
    p.channel(x, base, top)


def omega(p, w):
    d, b, s = 1.028 * p.d, p.b, 1.041 * p.s
    high = p.H + p.overshoot
    mid = 0.551 * p.H
    low = b
    x = 0.5 * w
    a, z = 0.377 * w - 0.473 * d, 0.707 * w + 0.437 * s
    u = max(d + 0.416 * (w - d - s), x + 0.21 * s)
    l, r = min(u - 0.086 * w, a + 0.967 * d), max(u + 0.086 * w, z - 0.98 * s)
    y = low + 0.34 * b
    top = high - b
    p.out(
        (0, 0),
        (0, low),
        (a, low),
        (0.083 * w, low + 0.085 * p.H, 0, 0.352 * p.H, 0, mid),
        (0, mid + 0.594 * (high - mid), x * 0.398, high, x, high),
        (x * 1.602, high, w, mid + 0.594 * (high - mid), w, mid),
        (w, 0.352 * p.H, w - 0.084 * w, low + 0.085 * p.H, z, low),
        (w, low),
        (w, 0),
        (r, 0),
        (r, y),
        (r + 0.68 * (w - s - r), y + 0.109 * p.H, w - s, mid - 0.428 * (mid - y), w - s, mid),
        (w - s, mid + 0.594 * (top - mid), u + 0.599 * (w - s - u), top, u, top),
        (u - 0.582 * (u - d), top, d, mid + 0.583 * (top - mid), d, mid),
        (d, mid - 0.61 * (mid - y), l - 0.685 * (l - d), y + 0.107 * p.H, l, y),
        (l, 0),
    )
    outer = ((0, mid), (0, mid + 0.594 * (high - mid)), (x * 0.398, high), (x, high))
    inner = ((d, mid), (d, mid + 0.583 * (top - mid)), (u - 0.582 * (u - d), top), (u, top))
    base = ((0, mid), (0, 0.352 * p.H), (0.083 * w, low + 0.085 * p.H), (a, low))
    rise = ((d, mid), (d, mid - 0.61 * (mid - y)), (l - 0.685 * (l - d), y + 0.107 * p.H), (l, y))
    p.cut((p.r * d / p.d, mid), *p.fade(outer, inner), *p.fade(rise, base, 0.88))


def hooked_upsilon(p, w):
    """The channel turns toward the left hook. The two rising strokes
    intersect above it, producing the narrow cleft between the hooks."""
    h, d, s, b = p.H, p.d, p.s, p.b
    x = (w - d) / 2
    z = x + d
    high = h + 0.719 * p.overshoot
    y = 0.388 * h
    tip = 0.761 * h
    a = 0.16 * w
    u, r = high - b, min(0.926 * s, 0.794 * a)
    left = ((z, y), (z, y + 0.243 * h), (a + 0.585 * (z - a), high), (a, high))
    right = (
        (z - s, y),
        (z - s, y + 0.237 * h),
        (w - a - 0.548 * (w - a - z + s), high),
        (w - a, high),
    )
    inside = ((x, y), (x, y + 0.222 * h), (a + 0.504 * (x - a), u), (a, u))
    join = curveCurveIntersections(left, right)[0]
    l = splitCubicAtT(*left, join.t1)[1]
    j = splitCubicAtT(*right, join.t2)[1]
    p.out(
        (x, 0),
        (x, y),
        inside[1] + inside[2] + inside[3],
        (a - 0.627 * (a - r), u, r, u - 0.407 * (u - tip), r, tip),
        (0, tip + 0.012 * h),
        (0, 0.919 * h, 0.41 * a, high, a, high),
        l[2] + l[1] + l[0],
        j[1] + j[2] + j[3],
        (w - 0.41 * a, high, w, 0.919 * h, w, tip + 0.012 * h),
        (w - r, tip),
        (w - r, u - 0.407 * (u - tip), w - a + 0.627 * (a - r), u, w - a, u),
        (w - a - 0.504 * (w - a - z), u, z, y + 0.222 * h, z, y),
        (z, 0),
    )
    p.cut((x + p.r, p.cap), (x + p.r, y), *p.fade(inside, left, 0.773), (z - p.r, p.cap))


def greek(p, c):
    h, d, b, s = p.H, p.d, p.b, p.s
    if c == "Γ":
        w = p.frame(526, 72, 26, 0.914)
        p.out((0, 0), (0, h), (w, h), (w, h - b), (d, h - b), (d, 0))
        p.channel(0, 0, h)
    elif c in "ΔΛ∇":
        w = p.frame(679 if c != "Λ" else 667, 18, 19, 1.041)
        apex(p, w, h, bar=None if c == "Λ" else "base")
        if c == "∇":
            p.reflect(x=w, y=h)
    elif c in "Θθϴ":
        if c == "θ":
            round_letter(p, p.frame(495, 37, 37, 1.14), p.asc, k=0.635, bar=0.938 * b)
        else:
            w = p.frame(686, 42, 42)
            round_letter(p, w, h, bar=0.956 * b if c == "ϴ" else 0)
            if c == "Θ":
                # The free stroke sits in the remaining white oval, right
                # of the double stem. Keep a gap even at a small index size.
                margin = 0.184 * (w - s - d)
                x, z = d + margin, w - s - margin
                lo, hi = h / 2 - 0.465 * b, h / 2 + 0.465 * b
                p.out((x, lo), (x, hi), (z, hi), (z, lo))
    elif c == "Ξ":
        w = p.frame(557, 52, 52, 0.759)
        size = 0.837 * d
        for y in (0, h - size):
            p.out((0, y), (0, y + size), (w, y + size), (w, y))
            a, z = y + 0.837 * p.r, y + size - 0.837 * p.r
            p.cut((p.cap, a), (p.cap, z), (w - p.cap, z), (w - p.cap, a))
        x = 0.11 * w
        p.out(
            (x, h / 2 - b / 2), (x, h / 2 + b / 2), (w - x, h / 2 + b / 2), (w - x, h / 2 - b / 2)
        )
    elif c == "Π":
        w = p.frame(610, 72, 75)
        p.out((0, 0), (0, h), (w, h), (w, 0), (w - s, 0), (w - s, h - b), (d, h - b), (d, 0))
        p.channel(0, 0, h)
    elif c == "Σ":
        sigma(p, p.frame(602, 44, 37, 1.076), h)
    elif c == "∑":
        sigma(p, p.frame(773, 58, 58, 1.183), 1080, operator=True)
        p.glyph.transform(lambda x, y: (x, y - 218))
    elif c in "Φϕ":
        lower = c == "ϕ"
        w = p.frame(636 if lower else 706, 38, 38, 1.405)
        phi(p, w, lower)
    elif c in "Ψψ":
        lower = c == "ψ"
        w = p.frame(616 if lower else 668, 57, 57, 1.462)
        psi(p, w, lower)
    elif c == "Ω":
        omega(p, p.frame(719, 37, 37, 1.174))
    elif c == "ϒ":
        hooked_upsilon(p, p.frame(684, 25, 25, 1.178))
    else:
        from blackboard_symbols import small_greek

        small_greek(p, c)
