"""Omega with wedge-shaped feet, broad omega, ot, and omega with titlo."""

from drawing import mix, path


def _wedge(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    a = l + 0.244 * w
    e = r - 0.237 * w
    m = l + 0.489 * w
    v = min(b.v, 0.172 * w + 0.071 * b.v)
    d = 0.492 * v
    bottom = 1.327 * v

    def leg(start, end, low=0, from_u=0, to_u=1):
        # x grows quadratically with distance from the top. Split the
        # central stroke at the diagonal without changing its curvature.
        def point(u):
            return mix(start, end, u * u), mix(t, low, u)

        p, q = point(from_u), point(to_u)
        h = (to_u - from_u) / 3
        return (
            p[0] + 2 * from_u * h * (end - start),
            p[1] + h * (low - t),
            q[0] - 2 * to_u * h * (end - start),
            q[1] - h * (low - t),
            *q,
        )

    edge = e - 0.535 * v
    y = 0.281
    z = y + 1.246 * v / t
    arm = leg(m - d, edge, from_u=y, to_u=0)
    return [
        path(
            (l, t),
            (l + v, t),
            leg(l + v, a, bottom),
            leg(m - d, edge, to_u=y)[-2:],
            arm,
            (m + d, t),
            leg(m + d, e, bottom),
            leg(r - v, e, bottom, 1, 0),
            (r, t),
            leg(r, e + 0.539 * v),
            (edge, 0),
            leg(m - d, edge, 0, 1, z),
            (a + 0.554 * v, 0),
            (a - 0.536 * v, 0),
            leg(l, a - 0.536 * v, 0, 1, 0),
        )
    ]


def _broad(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = b.mid
    top = t + b.os
    base = -b.os
    y = 0.487 * t
    v = min(b.thick, 0.195 * w)
    h = min(0.975 * b.h, 0.205 * t)
    a = l + 0.294 * w
    lip = x - 0.054 * w
    near = x - 0.476 * v
    tip = 0.439 * t
    u = 0.121 * t + 0.694 * h
    d = base + 0.095 * t - 0.119 * h
    k = 0.641
    side = [
        (lip, top - 0.058 * t),
        (mix(a, lip, 0.71), top - 0.018 * t, mix(a, lip, 0.411), top, a, top),
        (mix(a, l, k), top, l, mix(y, top, k), l, y),
        (l, mix(y, base, k), mix(a, l, k), base, a, base),
        (mix(a, x, 0.494), base, mix(a, x, 0.822), base + 0.029 * t, x, d),
    ]
    side_inner = [
        (near, tip),
        (near, u),
        (mix(a, near, 0.721), base + h + 0.023 * t, mix(a, near, 0.39), base + h, a, base + h),
        (mix(a, l + v, 0.668), base + h, l + v, mix(y, base + h, 0.681), l + v, y),
        (l + v, mix(y, top - h, k), mix(a, l + v, 0.668), top - h, a, top - h),
        (
            mix(a, lip, 0.358),
            top - h,
            mix(a, lip, 0.598),
            top - h - 0.013 * t,
            lip - 0.046 * w,
            top - h - 0.06 * t,
        ),
    ]

    def mirror(point):
        return l + r - point[0], point[1]

    def reflect(nodes):
        points = [s[-2:] for s in nodes]
        for j in reversed(range(1, len(nodes))):
            arc = nodes[j]
            end = mirror(points[j - 1])
            yield mirror(arc[2:4]) + mirror(arc[:2]) + end if len(arc) == 6 else end

    return [
        path(*side, *reflect(side), mirror(side_inner[-1][-2:]), *reflect(side_inner), *side_inner)
    ]


def _crown(b):
    """Three small hanging teeth under a level rail."""
    x = b.mid
    w = min(0.514 * b.span, 0.642 * b.cap)
    z = b.cap + 0.073 * b.cap + 9
    t = z + 58 + 0.45 * b.h
    d = min(0.527 * b.h, 0.639 * (t - z))
    a = x - 0.5 * w
    e = x + 0.5 * w
    y = t - d
    return path(
        (a, t),
        (e, t),
        (e, y + 0.129 * d),
        (e - 0.069 * w, z),
        (e - 0.114 * w, z),
        (e - 0.176 * w, y),
        (x + 0.088 * w, y),
        (x + 0.023 * w, z),
        (x - 0.023 * w, z),
        (x - 0.088 * w, y),
        (a + 0.176 * w, y),
        (a + 0.114 * w, z),
        (a + 0.069 * w, z),
        (a, y + 0.129 * d),
    )


def _titlo(b):
    """Separate the comma from the rising end of the superscript wave."""
    x = b.mid
    w = min(0.427 * b.span, 0.581 * b.cap)
    z = b.cap + 0.064 * b.cap
    h = min(0.644 * b.h, 69)
    t = z + 237 + 0.221 * h
    a = x - 0.526 * w
    e = x + 0.476 * w
    c = x - 0.244 * w
    high = t - 44
    left = a + 0.842 * h
    tilt = path(
        (a, t - h - 18),
        (a, t - 0.348 * h, mix(c, a, 0.593), t, c, t),
        (mix(c, e, 0.35), t, mix(c, e, 0.568), high, e, high),
        (e, high - h),
        (mix(c, e, 0.56), high - h, mix(c, e, 0.344), t - h, c, t - h),
        (mix(c, left, 0.571), t - h, left, t - h - 8, left, t - h - 18),
    )
    y = z + 86
    r = x + 16 + 0.427 * h
    l = x - 16 - 0.421 * h
    d = 21 + 0.446 * h
    c = x - 6
    m = x - 11 - 0.21 * h
    comma = path(
        (l, y),
        (l, y + 0.635 * d, mix(c, l, 0.636), y + d, c, y + d),
        (mix(c, r, 0.647), y + d, r, y + 0.671 * d, r, y),
        (r, mix(y, z, 0.634), mix(r, m, 0.442), z + 18, m, z),
        (m, z + 0.487 * d),
        (m + 14 + 0.174 * h, z + 0.487 * d + 14, x + 0.14 * h, z + 44, x + 0.14 * h, y - 0.468 * d),
        (mix(l, x, 0.362), y - 0.468 * d, l, y - 0.258 * d, l, y),
    )
    return [tilt, comma]


def omega(ch, b):
    if ch in 'ꙌѼ':
        return _broad(b) + (_titlo(b) if ch == 'Ѽ' else [])
    return _wedge(b) + ([_crown(b)] if ch == 'Ѿ' else [])
