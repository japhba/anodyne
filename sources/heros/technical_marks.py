"""Technical symbols built from arcs, turned rules and corner cuts."""

from math import asin, hypot, pi, sqrt

from drawing import bar, path, rect, transform
from pictorial_layout import arc, spin
from relations_layout import angle, circle, rule
from technical_layout import cut


CELLS = (
    ("⌀", 502),
    ("⌂", 716),
    ("⌅⌆", 560),
    ("⌐⌙", 572),
    ("⌑", 516),
    ("⌒⌓", 844),
    ("⌗", 823),
    ("⌘", 814),
    ("⌜⌝⌞⌟", 442),
    ("⌢⌣", 951),
)


def _house(b):
    r = b.span / 2
    t = b.pen(24, 118)
    floor = -278
    eave = 127
    pitch = 303
    peak = eave + pitch
    drop = t * hypot(1, pitch / r)
    q = r - t
    u = eave + t * pitch / r - drop
    return [
        path((-r, floor), (-r, eave), (0, peak), (r, eave), (r, floor)),
        path((-q, floor + t), (-q, u), (0, peak - drop), (q, u), (q, floor + t), hole=True),
    ]


def _projective(ch, b):
    # Align each stack as a whole around the common axis.
    t = b.pen(22, 99)
    h = 354 + 0.326 * (b.t - 71)
    w = 0.912 * b.span
    n = 1 if ch == '⌅' else 2
    gap = b.gap(67)
    shift = -0.5 * n * (gap + t)
    out = spin([angle(h, w, t)], -pi / 2, y=shift)
    out += [rule(0, shift + h / 2 + (i + 1) * (gap + t) - t / 2, b.span, t) for i in range(n)]
    return out


def _square_lozenge(b):
    def sides(r, d, hole=False):
        a = r - d
        k = 0.375 * r
        return path(
            (-r, r),
            (-k, a, k, a, r, r),
            (a, k, a, -k, r, -r),
            (k, -a, -k, -a, -r, -r),
            (-a, -k, -a, k, -r, r),
            hole=hole,
        )

    r = b.span / 2
    t = b.pen(19, 81)
    return [sides(r, 0.326 * r), sides(r - 1.347 * t, 0.326 * r - 0.442 * t, True)]


def _arch(ch, b):
    r = b.span / 2
    t = b.pen(23, 115)
    q = r - t
    if ch == '⌓':
        h = t * 0.904
        a = asin(h / q)
        x = sqrt(q * q - h * h)
        out = [
            path((-r, 0), *arc(0, 0, r, pi, -pi, 2)),
            path((-x, h), *arc(0, 0, q, pi - a, 2 * a - pi, 2), hole=True),
        ]
    else:
        out = [path((-r, 0), *arc(0, 0, r, pi, -pi, 2), (q, 0), *arc(0, 0, q, 0, pi, 2))]
    return transform(out, y=-r / 2)


def _viewdata(b):
    r = b.span / 2
    x = 0.593 * r
    t = b.pen(25, 118)
    return [rule(0, i * x, 2 * r, t) for i in (-1, 1)] + [
        rect(i * x - t / 2, -r, i * x + t / 2, r) for i in (-1, 1)
    ]


def _interest(b):
    # Choose the spacing so each loop counter is exactly as wide as the
    # square opening in the middle. Turn tangent to both straight edges.
    r = b.span / 2
    t = min(b.pen(24, 105), 0.267 * r)
    q = (r - 2 * t) / 3
    a = q + t
    z = (r + q) / 2
    corner = [(q, a), (q, z), *arc(z, z, z - q, pi, -1.5 * pi, 3), (a, q)]
    outside = []
    for i in range(4):
        for node in corner:
            points = []
            for x, y in zip(node[::2], node[1::2]):
                points.extend(((x, y), (y, -x), (-x, -y), (-y, x))[i])
            outside.append(tuple(points))
    loop = path((a, a), (a, z), *arc(z, z, z - a, pi, -1.5 * pi, 3), hole=True)
    return [path(*outside), cut(-q, -q, q, q)] + [spin([loop], i * pi / 2)[0] for i in range(4)]


def _corner(ch, b):
    x = b.span / 2
    v = b.pen(24, 117)
    top = 436
    stem = 368
    out = [
        path(
            (-x, top),
            (-x, top - stem),
            (-x + v, top - stem),
            (-x + v, top - v),
            (x, top - v),
            (x, top),
        )
    ]
    bottom = ch in '⌞⌟'
    return transform(
        out, xx=-1 if ch in '⌝⌟' else 1, yy=-1 if bottom else 1, y=158 if bottom else 0
    )


def _not(ch, b):
    x = b.span / 2
    v = b.t
    z = 225 + v * 0.176
    out = [path((-x, v / 2), (x, v / 2), (x, -v / 2), (-x + v, -v / 2), (-x + v, -z), (-x, -z))]
    return out if ch == '⌐' else transform(out, yy=-1)


def _expression(ch, b):
    # Two shallow curves with horizontal cuts and a common vertex axis.
    x = b.span / 2
    t = b.pen(23, 105)
    q = x - t * 1.164
    y = 116 + t / 2
    foot = -66
    c = path(
        (-x, foot),
        (-0.744 * x, 63, -0.414 * x, y, 0, y),
        (0.414 * x, y, 0.744 * x, 63, x, foot),
        (q, foot),
        (0.663 * q, 48 - 0.504 * t, 0.414 * q, y - t, 0, y - t),
        (-0.414 * q, y - t, -0.663 * q, 48 - 0.504 * t, -q, foot),
    )
    return [c] if ch == '⌢' else transform([c], yy=-1)


def draw(ch, b):
    if ch == '⌀':
        d = b.span
        t = b.pen(25, 108)
        x = min(0.512 * d, b.advance / 2 - 0.312 * t - 18)
        out = circle(0, 0, d, t) + [bar(-x, -x, x, x, 0.88 * t)]
    elif ch == '⌂':
        out = _house(b)
    elif ch in '⌅⌆':
        out = _projective(ch, b)
    elif ch in '⌐⌙':
        out = _not(ch, b)
    elif ch == '⌑':
        out = _square_lozenge(b)
    elif ch in '⌒⌓':
        out = _arch(ch, b)
    elif ch == '⌗':
        out = _viewdata(b)
    elif ch == '⌘':
        out = _interest(b)
    elif ch in '⌜⌝⌞⌟':
        out = _corner(ch, b)
    else:
        out = _expression(ch, b)
    return b.finish(ch, out)
