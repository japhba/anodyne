"""Historic stops, daggers and editorial brackets."""

from drawing import bar, mix, path, rect, transform
from pictorial_layout import disk
from supplements_layout import SLANT
from supplements_editorial import hook
from punctuation import _comma


CELLS = (
    ("⸰", 521),
    ("⸱⸳⸲⸴⸵⹁", 278),
    ("⸶⸷", 417),
    ("⸸", 467),
    ("⸹", 544),
    ("⸼", 262),
    ("⸾", 373),
    ("⸿", 747),
    ("⹀", 349),
    ("⹂", 459),
    ("⹃", 1000),
    ("⹄", 373),
    ("⹅⹆⹇⹈", 405),
    ("⹉", 292),
    ("⹊", 421),
    ("⹋", 516),
    ("⹌⹎", 284),
    ("⹍", 534),
    ("⹏", 421),
    ("⹐⹑", 467),
    ("⹓", 602),
    ("⹔", 484),
    ("⹕⹖⹗⹘", 406),
    ("⹙⹚⹛⹜", 325),
)


def _low(ch, b):
    a = b.pen(28, 92)
    h = b.pen(29, 91)
    if ch == '⸰':
        t = b.pen(21, 101)
        r = 171 + 0.219 * t
        return [disk(0, 351, r), disk(0, 351, r - t, hole=True)]
    if ch in '⸱⸳':
        y = 351 if ch == '⸱' else 193
        return [rect(-a, y - h, a, y + h)]
    if ch in '⸲⸵':
        y = -124 if ch == '⸲' else 414
        d = b.pen(32, 85)
        out = [
            path(
                (-88, y),
                (-65, y + 83, -36, y + 171, 23 - d * 0.434, y + 241),
                (23 + d * 0.675, y + 241),
                (32 + d * 0.37, y + 154, 14 + d * 0.521, y + 79, -21 + d * 0.524, y),
            )
        ]
        if ch == '⸵':
            out += [disk(-16, 66, b.pen(33, 81))]
        return out
    if ch == '⹉':
        return [_comma(-a, y, 2 * a, 1.71 * h, 97 + 0.34 * a) for y in (41, 351)]
    out = [_comma(-a, 129 if ch == '⸴' else 0, 2 * a, 2 * h, 107 + 0.4 * a)]
    if ch == '⸴':
        return out
    if ch == '⹁':
        return transform(out, xx=-1)
    return transform(out, xx=-1, x=-107) + transform(out, xx=-1, x=107)


def _dagger(ch, b):
    # The flared blades have skinny waists where the guards join them.
    full = ch in '⸸⹋'
    high = ch in '⹐⹑'
    d = b.pen(31, 137)
    t = d * 0.55
    h = d * 0.953
    q = 0.532 * d
    m = 0 if full else -88
    y = (180, 379, 580) if ch == '⹋' else ((355,) if high else (530,))
    a, z = (82, 630) if high else (0, 760)
    side = [(-d / 2, a)]
    for i, k in enumerate(y):
        side += [(-t / 2, k)]
        if i < len(y) - 1:
            side += [(-d * 0.46, k + 99)]
    side += [(-d / 2, z)]
    out = [path(*side, *[(-x, y) for x, y in reversed(side)])]
    length = 200 if full else 236
    for p in y:
        arm = path((0, p - q / 2), (length, p - h / 2), (length, p + h / 2), (0, p + q / 2))
        out += [arm]
        if full:
            out += transform([arm], xx=-1)
    return transform(
        out,
        xx=-1 if ch in '⸶⹑' else 1,
        yy=-1 if ch == '⸸' else 1,
        x=-m if ch in '⸶⹑' else m,
        y=760 if ch == '⸸' else 0,
    )


def _section(b):
    h = b.pen(21, 95)
    v = b.pen(22, 109)
    t = 760
    r = 194 - v
    l = -194 + v
    y = 627
    return [
        path(
            (174, 722),
            (139, 749, 68, t, 9, t),
            (-102, t, -181, 714, -181, y),
            (-181, 568, -149, 539, -102, 513),
            (-157, 479, -194, 441, -194, 382),
            (-194, 295, -121, 237, 10, 237),
            (127, 237, 194, 285, 194, 387),
            (194, 541, -181 + v, 507 + h, -181 + v, y),
            (-181 + v, mix(y, t - h, 0.684), -44, t - h, 9, t - h),
            (53, t - h, 115, t - h - 11, 174 - 0.39 * h, 722 - 0.96 * h),
        ),
        path(
            (-48, 508 - 0.7 * h),
            (l, 464 - 0.53 * h, l, 436 - 0.19 * h, l, 383),
            (l, 332 + 0.386 * h, -49, 237 + h, 12, 237 + h),
            (mix(12, r, 0.576), 237 + h, r, 334 + 0.379 * h, r, 386),
            (r, 444 - 0.246 * h, 45, 483 - 0.565 * h, -48, 508 - 0.7 * h),
            hole=True,
        ),
    ]


def _squiggle(b):
    t = b.pen(24, 93)
    r = 72 + 0.226 * t

    # Go from one vertical tangent to the next without using separate
    # arcs. The two sides of the curled line turn in phase.
    def side(offset):
        x = -r - offset
        out = [(r, 852 + offset), (2 - offset, 852 + offset, x, 797 + offset, x, 712)]
        for k in range(7):
            y = 712 - 132 * k
            q = (r if k % 2 == 0 else -r) - offset
            u = offset * (-0.717 if k % 2 == 0 else 0.717)
            out += [(x, y - 68 + u, q, y - 64 + u, q, y - 132)]
            x = q
        out += [(x, -304 + offset, -2 - offset, -347 + offset, -r, -347 + offset)]
        return out

    a = side(-t / 2)
    z = side(t / 2)
    other = [z[-1][-2:]]
    for prev, node in zip(reversed(z[:-1]), reversed(z[1:])):
        other += [(*node[2:4], *node[:2], *prev[-2:])]
    return [path(*a, *other)]


def _capitulum(b):
    t = b.pen(19, 71)
    v = b.pen(22, 89)
    # The two staves stop at the edge of the white line within C.
    # This leaves one continuous hairline counter below both of them.
    first, second = -12, 165
    inner_left = -304 + 3 * t
    p = 767
    return [
        path(
            (306, 651),
            (211, 694, 139, 698, 33, 698),
            (-189, 698, -304, 597, -304, 420),
            (-304, 234, -189, 132, 27, 132),
            (127, 132, 223, 142, 303, 176),
            (303, 176 + 3 * t),
            (230, 134 + 3 * t, 128, 132 + 3 * t, 41, 132 + 3 * t),
            (
                mix(41, inner_left, 0.62),
                132 + 3 * t,
                inner_left,
                mix(420, 132 + 3 * t, 0.612),
                inner_left,
                420,
            ),
            (inner_left, mix(420, 698 - 2.37 * t, 0.641), -68, 698 - 2.37 * t, 33, 698 - 2.37 * t),
            (136, 698 - 2.37 * t, 216, 683 - 2.15 * t, 306 - 0.43 * t, 651 - 1.76 * t),
        ),
        path(
            (first, 698 - 0.681 * t),
            (-172, 682 - 0.71 * t, -304 + t, 581, -304 + t, 420),
            (-304 + t, 273 + 0.5 * t, -184, 132 + t, 33, 132 + t),
            (131, 132 + t, 196, 145 + t, 303 - t, 176 + 0.775 * t),
            (303 - t, 176 + 1.86 * t),
            (213, 141 + 2 * t, 131, 132 + 2 * t, 37, 132 + 2 * t),
            (-167, 132 + 2 * t, -304 + 2 * t, 313 + 0.53 * t, -304 + 2 * t, 420),
            (-304 + 2 * t, 548, -162, 669 - 1.26 * t, first, 698 - 1.25 * t),
            hole=True,
        ),
        *[rect(x - v / 2, 132 + 2.55 * t, x + v / 2, p) for x in (first, second)],
        *[rect(x - v / 2, -127, x + v / 2, 132 + 0.627 * t) for x in (first, second)],
    ]


def _dash(ch, b):
    h = b.pen(25, 118)
    if ch == '⹀':
        return [rect(-121, y - h / 2, 121, y + h / 2) for y in (268, 463)]
    if ch == '⹄':
        return [
            path(
                (-90 - 0.337 * h, y + 0.265 * h),
                (-90 + 0.337 * h, y - 0.265 * h),
                (90 + 0.521 * h, y + 231 - 0.43 * h),
                (90 - 0.521 * h, y + 231 + 0.43 * h),
            )
            for y in (-21, 500)
        ]
    d = b.pen(39, 118)
    return [
        path(
            (-456, 406),
            (-456, 462, -456 + 0.28 * d, 479, -456 + 0.59 * d, 479),
            (-456 + d, 479, -456 + d, 436, -456 + d, 382),
            (-456 + d, 327 + 0.515 * h, -331, 263 + h / 2, -250, 263 + h / 2),
            (459, 263 + h / 2),
            (459, 263 - h / 2),
            (-257, 263 - h / 2),
            (-392, 263 - h / 2, -456, 287, -456, 406),
        )
    ]


def _kavyka(ch, b):
    t = b.pen(24, 93)
    h = 98 + t * 0.71
    x = 151 - t
    a = [
        path(
            (-151, h),
            (-146, 0.367 * h, -91, 0, 0, 0),
            (91, 0, 146, 0.367 * h, 151, h),
            (x, h),
            (x, mix(t, h, 0.248), x * 0.586, t, 0, t),
            (-x * 0.586, t, -x, mix(t, h, 0.248), -x, h),
        )
    ]
    if ch == '⹅':
        return transform(a, yy=-1, y=341)
    if ch == '⹆':
        return transform(a, yy=-1, y=46 + h) + transform(a, y=507 - h)
    out = transform(a, y=209)
    if ch == '⹈':
        out.append(disk(0, 209 + h + 64, b.pen(34, 68)))
    return out


def _medieval(ch, b):
    r = b.pen(34, 84)
    t = b.pen(25, 114)
    if ch == '⹌':
        return [disk(0, 61, r), hook(-51, 308, 109, 203, b.pen(23, 66))]
    if ch == '⹎':
        v = b.pen(22, 69)
        return [
            disk(0, 61, r),
            path(
                (-91, 358),
                (-121, 281, -72, 220, -12, 220),
                (33, 220, 88, 254, 109, 301),
                (109 - 0.814 * v, 301 + 0.588 * v),
                (58 - 0.671 * v, 257 + 0.674 * v, 26, 220 + v, -12, 220 + v),
                (-67 + 0.45 * v, 220 + v, -93 + 0.74 * v, 279 + 0.435 * v, -91 + v, 358),
            ),
        ]
    if ch == '⹓':
        return [
            disk(-188, 57, r),
            disk(-92, 245, r),
            path(
                (-32 - 0.43 * t, 377 + 0.196 * t),
                (-32 + 0.43 * t, 377 - 0.196 * t),
                (184 + 0.649 * t, 697 - 0.337 * t),
                (184 - 0.649 * t, 697 + 0.337 * t),
            ),
        ]
    # A shallow S, finishing vertically above the stop.
    return [
        disk(-103, 59, r),
        path(
            (-103 - t * 0.452, 210),
            (-103 - t * 0.452, 352, 98 - t * 0.503, 431, 98 - t * 0.503, 529),
            (98 - t * 0.503, 582, 57 - t * 0.318, 640, 16 - t * 0.417, 690 - 0.292 * t),
            (16 + t * 0.417, 690 + 0.292 * t),
            (62 + t * 0.462, 653, 98 + t * 0.55, 575, 98 + t * 0.55, 529),
            (98 + t * 0.55, 364, -103 + t * 0.452, 339, -103 + t * 0.452, 210),
        ),
    ]


def _stroked(ch, b):
    if ch in '⹙⹚⹛⹜':
        d = b.pen(27, 128)
        out = [
            path(
                (-121, 278),
                (-121, 458, -54, 609, 36, 715),
                (36 + 0.834 * d, 715),
                (-55 + d, 590, -121 + d, 451, -121 + d, 278),
            )
        ]
        if ch in '⹛⹜':
            out = transform(out, yy=-1, y=557)
    else:
        t = b.pen(23, 74)
        h = b.pen(23, 105)
        v = b.pen(28, 128)
        l = -72
        r = 163
        out = [
            path(
                (l, -158),
                (l, 784),
                (r, 784),
                (r, 784 - h),
                (l + v, 784 - h),
                (l + v, -158 + h),
                (r, -158 + h),
                (r, -158),
            )
        ]
        for y in (309,) if ch in '⹕⹖' else (72, 204):
            out += [rect(-166, y - t / 2, 134, y + t / 2)]
    return transform(out, xx=-1 if ch in '⹖⹘⹚⹜' else 1)


def _diagonal(ch, b):
    t = b.pen(26, 119)
    r = b.pen(45, 99)
    if ch == '⹊':
        return [
            path((-128 - t / 2, 0), (-128 + t / 2, 0), (128 + t / 2, 714), (128 - t / 2, 714)),
            disk(0, 357, r),
        ]
    t = b.pen(23, 87)
    return [bar(-134, y - 89, 134, y + 89, t) for y in (192, 371)] + [
        disk(-126, 487, r * 0.864),
        disk(126, 81, r * 0.864),
    ]


def draw(ch, b):
    if ch in '⸰⸱⸲⸳⸴⸵⹁⹂⹉':
        out = _low(ch, b)
    elif ch in '⸶⸷⸸⹋⹐⹑':
        out = _dagger(ch, b)
    elif ch == '⸹':
        out = _section(b)
    elif ch == '⸾':
        out = _squiggle(b)
    elif ch == '⸿':
        out = _capitulum(b)
    elif ch in '⹀⹃⹄':
        out = _dash(ch, b)
    elif ch in '⹅⹆⹇⹈':
        out = _kavyka(ch, b)
    elif ch in '⹌⹎⹓⹔':
        out = _medieval(ch, b)
    elif ch in '⹊⹏':
        out = _diagonal(ch, b)
    elif ch == '⹍':
        t = b.pen(26, 119)
        out = [
            path(
                (-171, 0),
                (-171, 729),
                (199, 729),
                (199, 729 - t),
                (-171 + t, 729 - t),
                (-171 + t, 0),
            ),
            bar(-171 + 0.61 * t, 389, 162, 700, t * 0.706),
        ]
    elif ch == '⸼':
        t = b.pen(25, 78)
        out = [bar(-71, -75, 71, -217, t), bar(71, -75, -71, -217, t)]
    else:
        out = _stroked(ch, b)
    return b.finish(ch, out, slant=0 if ch in '⸰⸾⸿' else SLANT, pivot=286)
