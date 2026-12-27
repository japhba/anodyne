"""Crosses, flared asterisks, stars and reverse badges."""

from math import cos, hypot, pi, sin

from drawing import path, transform
from pictorial_layout import disk, spin


CROSSES = '🞡🞢🞣🞤🞥🞦🞧'
SALTIRES = '🞨🞩🞪🞫🞬🞭🞮'
FIVE = '🞯🞰🞱🞲🞳🞴'
SIX = '🞵🞶🞷🞸🞹🞺'
EIGHT = '🞻🞼🞽🞾🞿'
# Number of points, outer radius and root radii in fractions of the tip
# radius. The named weights need distinct valley depths at either end.
STARS = {
    '🟀': (3, 404, 0.093, 0.173),
    '🟁': (3, 404, 0.183, 0.264),
    '🟂': (3, 404, 0.283, 0.371),
    '🟃': (3, 404, 0.294, 0.368),
    '🟄': (4, 354, 0.145, 0.243),
    '🟅': (4, 354, 0.254, 0.344),
    '🟆': (4, 354, 0.364, 0.466),
    '🟇': (4, 354, 0.392, 0.464),
    '🟈': (4, 354, 0.367, 0.431),
    '🟉': (5, 370, 0.208, 0.311),
    '🟊': (5, 370, 0.471, 0.570),
    '✶': (6, 403, 0.253, 0.351),
    '🟋': (6, 403, 0.370, 0.474),
    '🟌': (6, 403, 0.524, 0.614),
    '🟍': (6, 403, 0.467, 0.551),
    '🟎': (8, 354, 0.408, 0.502),
    '🟏': (8, 354, 0.541, 0.638),
    '🟐': (8, 354, 0.672, 0.757),
    '🟑': (8, 354, 0.579, 0.670),
    '🟒': (12, 354, 0.438, 0.567),
    '✹': (12, 354, 0.581, 0.683),
    '🟓': (12, 354, 0.716, 0.808),
    '🟔': (12, 354, 0.707, 0.792),
}
RATINGS = {'★': 445, '☆': 445, '⭐': 318, '⭑': 197, '⭒': 197}
CHARS = CROSSES + SALTIRES + FIVE + SIX + EIGHT + ''.join(STARS) + ''.join(RATINGS) + '✪✽🟕🟖🟗🟘'


def _turn(x, y, angle):
    return (cos(angle) * x + sin(angle) * y, cos(angle) * y - sin(angle) * x)


def _spokes(ch, b):
    # Draw a single edge all the way round. The spokes of the asterisks
    # taper into their centre. The two crosses keep parallel sides.
    if ch in CROSSES + SALTIRES:
        n = 4
        index = (CROSSES if ch in CROSSES else SALTIRES).index(ch)
        t = b.pen(
            (18, 52, 96, 132, 169, 204, 238)[index], (86, 132, 171, 210, 248, 283, 322)[index]
        )
        r = 300
        taper = 1
        advance = 708
    elif ch in FIVE:
        n = 5
        index = FIVE.index(ch)
        t = b.pen((44, 77, 111, 146, 181, 216)[index], (104, 143, 184, 222, 266, 304)[index])
        r = 300
        taper = b.pen(0.518, 0.667)
        advance = 763
    elif ch in SIX:
        n = 6
        index = SIX.index(ch)
        t = b.pen((39, 69, 99, 130, 161, 192)[index], (91, 126, 160, 197, 228, 263)[index])
        r = 300
        taper = b.pen(0.518, 0.667)
        advance = 745
    else:
        n = 8
        index = EIGHT.index(ch)
        t = b.pen((34, 61, 88, 116, 146)[index], (73, 104, 135, 166, 200)[index])
        r = 300
        taper = b.pen(0.518, 0.667)
        advance = 708
    alpha = pi / n
    root = t * taper / (2 * sin(alpha))
    parts = []
    for i in range(n):
        angle = 2 * alpha * i
        parts += [_turn(-t / 2, r, angle), _turn(t / 2, r, angle), _turn(0, root, angle + alpha)]
    offset = (min(y for x, y in parts) + r) / 2
    out = [path(*parts)]
    if ch in SALTIRES:
        out = spin(out, pi / 4)
    elif n == 5:
        out = transform(out, y=-offset)
    return b.finish(ch, advance, out)


def _drops(b):
    # The pear-shaped ends meet only at a robust central hub. Each neck
    # tapers before the two curves swing out into a round head.
    r = 363
    d = b.pen(54, 91)
    s = b.pen(14, 47)
    y = s * 3**0.5
    k = 0.55228475 * d
    h = r - d
    a = s * 0.786
    neck = y + (h - y) * 0.426
    arm = [
        (-a, neck, -d, h - d * 1.03, -d, h),
        (-d, h + k, -k, r, 0, r),
        (k, r, d, h + k, d, h),
        (d, h - d * 1.03, a, neck, s, y),
    ]
    nodes = [(-s, y)]
    for i in range(6):
        for c in arm:
            nodes.append(sum((_turn(x, z, i * pi / 3) for x, z in zip(c[::2], c[1::2])), ()))
    nodes[-1] = nodes[-1][:4] + nodes[0]
    return [path(*nodes)]


def _star(n, r, d, hole=False):
    return path(*[_turn(0, d if i % 2 else r, i * pi / n) for i in range(2 * n)], hole=hole)


def _rating(ch, b):
    if ch == '✪':
        r = b.pen(326, 262)
        d = r * b.pen(0.422, 0.359)
        return b.finish(ch, 880, [disk(0, 0, 386), _star(5, r, d, True)])
    r = RATINGS[ch]
    d = r * b.pen(0.335, 0.467)
    out = [_star(5, r, d)]
    if ch not in '★⭑':
        # The inset is measured normal to the side of a point. Matching
        # just the two radii would give the small star an unreadable eye.
        x, y = _turn(0, d, pi / 5)
        t = b.pen(min(0.072 * r, 21), min(0.187 * r, 70))
        k = 1 - t * hypot(x, r - y) / (r * x)
        out.append(_star(5, k * r, k * d, True))
    offset = r * (1 - cos(pi / 5)) / 2
    return b.finish(ch, 2 * r * sin(2 * pi / 5) + 112, transform(out, y=-offset))


def _pointed(ch, b):
    n, r, light, dark = STARS[ch]
    d = r * b.pen(light, dark)
    out = [_star(n, r, d)]
    if ch in '🟃🟇🟈🟍🟑🟔':
        # Each white facet has three independent vertices. Stop the
        # innermost tips short of the pole and leave black at every tip.
        alpha = pi / n
        x, y = _turn(0, d, alpha)
        t = b.pen(18, 42 if n < 8 else 32) + 0.121 * b.delta
        k = 1 - t * hypot(x, r - y) / (r * x)
        m = b.pen(14, 29) / sin(alpha)
        side = 1 if ch == '🟈' else -1
        facet = [path((0, m), (0, k * r), (side * x * k, y * k), hole=True)]
        for i in range(n):
            out.extend(spin(facet, 2 * i * alpha))
    # Centre the odd stars between their actual extremities.
    if n % 2:
        out = transform(out, y=-r * (1 - cos(pi / n)) / 2)
    span = 2 * r * (sin(2 * pi / 5) if n == 5 else sin(pi / 3) if n in (3, 6) else 1)
    return b.finish(ch, span + 116, out)


def _badge(ch, b):
    n = 3 if ch in '🟕🟖' else 4
    negative = ch in '🟖🟘'
    angle = pi / 4 if n == 4 else 0

    def shape(r, hole):
        return path(*[_turn(0, r, angle + 2 * pi * i / n) for i in range(n)], hole=hole)

    out = [disk(0, 0, 415)]
    if negative:
        t = b.pen(82, 49)
        r = b.pen(311, 283) if n == 3 else b.pen(287, 248)
    else:
        t = b.pen(21, 67)
        r = b.pen(321, 278) if n == 3 else b.pen(274, 248)
        out.append(disk(0, 0, 415 - b.pen(21, 81), hole=True))
    out += [shape(r, negative), shape(r - t / cos(pi / n), not negative)]
    return b.finish(ch, 939, out)


def draw(ch, b):
    if ch in STARS:
        return _pointed(ch, b)
    if ch in RATINGS or ch == '✪':
        return _rating(ch, b)
    if ch == '✽':
        return b.finish(ch, 792, _drops(b))
    if ch in '🟕🟖🟗🟘':
        return _badge(ch, b)
    return _spokes(ch, b)
