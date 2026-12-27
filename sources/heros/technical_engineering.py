"""Engineering marks, molecular diagrams and electrical signs."""

from math import atan2, cos, hypot, pi, sin, sqrt

from drawing import bar, path, rect, transform
from pictorial_layout import disk, spin
from relations_layout import circle, rule
from technical_layout import arrow


CELLS = (
    ("⌬", 788),
    ("⌲", 872),
    ("⎔", 828),
    ("⏢", 1016),
    ("⏣", 756),
    ("⏤⏦", 1025),
    ("⏥", 1366),
    ("⏧", 862),
)


def _hexagon(ch, b):
    # Use a normal offset on every edge of the regular hexagon.
    r = b.span / 2
    turn = pi / 2 if ch == '⎔' else 0
    x = r * sqrt(3) / 2 if turn else r
    t = b.pen(24, 105) if turn else b.pen(22, 81)

    def hexagon(radius, hole=False):
        a = radius * 2 / sqrt(3)
        return path(
            *[(a * sin(turn + i * pi / 3), a * cos(turn + i * pi / 3)) for i in range(6)], hole=hole
        )

    out = [hexagon(x), hexagon(x - t, True)]
    gap = b.pen(33, 50)
    if ch == '⌬':
        z = x - t - gap
        h = min(0.785 * t, 0.237 * z)
        d = 0.454 * (x - t)
        bond = rect(-z, -d, -z + h, d)
        for i in range(3):
            out += spin([bond], i * 2 * pi / 3)
    elif ch == '⏣':
        a = x - t - gap
        out += circle(0, 0, 2 * a, min(t, 0.463 * a))
    return out


def _taper(b):
    r = b.span / 2
    y = 332 + 0.163 * (b.t - 71)
    t = b.pen(23, 94)
    slope = y / (2 * r)
    off = t * hypot(1, slope)
    h = 0.46 * t
    x = -r + t
    slot = path((x, h), (x, y - slope * t - off), (r - (off + h) / slope, h), hole=True)
    return [path((-r, y), (r, 0), (-r, -y)), slot] + transform([slot], yy=-1)


def _planes(ch, b):
    r = b.span / 2
    t = b.pen(22, 113)
    h = 307 if ch == '⏢' else 252
    shift = 0.682 * r if ch == '⏢' else 0.484 * r
    k = shift / (2 * h)
    v = t * hypot(1, k)
    if ch == '⏢':
        return [
            path((-r, h), (r - shift, h), (r, -h), (-r, -h)),
            path(
                (-r + t, h - t),
                (r - shift + k * t - v, h - t),
                (r - k * t - v, t - h),
                (-r + t, t - h),
                hole=True,
            ),
        ]
    return [
        path((-r + shift, h), (r, h), (r - shift, -h), (-r, -h)),
        path(
            (-r + shift - k * t + v, h - t),
            (r - k * t - v, h - t),
            (r - shift + k * t - v, t - h),
            (-r + k * t + v, t - h),
            hole=True,
        ),
    ]


def _ac(b):
    # Each half-wave crosses the horizontal at the same angle. Both ends
    # stop inside the straight rule so both closed spaces survive in Black.
    r = b.span / 2
    x = 0.924 * r
    h = b.pen(21, 101)
    y = b.pen(168, 222)
    t = 0.512 * h
    end = x - 0.978 * h
    gap = end - 0.498 * x
    top = [
        (-x, 0),
        (-0.816 * x, 0.805 * y, -0.738 * x, y + t, -0.498 * x, y + t),
        (-0.225 * x, y + t, -0.137 * x, 0.584 * y + 0.783 * h, 0, 0.783 * h),
        (0.137 * x, -0.584 * y + 0.783 * h, 0.228 * x, -y + t, 0.498 * x, -y + t),
        (0.498 * x + 0.49 * gap, -y + t, end - 0.229 * gap, -0.573 * y, end, 0),
    ]
    return [rule(0, 0, 2 * r, h), path(*top, *[tuple(-v for v in node) for node in top])]


def _intersection(b):
    r = b.span / 2
    d = 0.315 * r
    t = b.pen(17, 74)
    x = -0.036 * r
    out = [disk(x, 0, d)]
    for ex, ey in [(-0.414 * r, 496), (0.946 * r, 317), (0.752 * r, -475), (-0.773 * r, -475)]:
        out.append(bar(x, 0, ex, ey, t))
    # Keep a clear channel between the incoming arrow and the upper leg.
    start, end = (-0.931 * r, 449), (-0.669 * r, 76)
    dx, dy = end[0] - start[0], end[1] - start[1]
    pointer = arrow(hypot(dx, dy) / 2, 0.183 * r, 117, t)
    out += spin([pointer], atan2(dy, dx) - pi, start[0] + dx / 2, start[1] + dy / 2)
    return out


def draw(ch, b):
    if ch in '⌬⏣⎔':
        out = _hexagon(ch, b)
    elif ch == '⌲':
        out = _taper(b)
    elif ch in '⏢⏥':
        out = _planes(ch, b)
    elif ch == '⏤':
        out = [rule(0, 0, b.span, b.t)]
    elif ch == '⏦':
        out = _ac(b)
    else:
        out = _intersection(b)
    return b.finish(ch, out)
