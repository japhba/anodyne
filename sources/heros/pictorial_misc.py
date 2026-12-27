"""Conventional marks with their own stroke, spacing and internal openings."""

from math import atan, cos, hypot, pi, sin

from drawing import bar, mix, path, rect, transform
from pictorial_layout import arc, disk, spin, symmetric


CHARS = '☉☐☑☒☡☸☻☼☽☾♾♿✓✔✕✖✗✘✠'


def _check(t):
    # A shorter, wider entry leads into the rising diagonal.
    return path(
        (-314, -47),
        (-314 + 0.707 * t, -47 + 0.701 * t),
        (-92, -269 + 1.49 * t),
        (296 - 0.806 * t, 275 + 0.587 * t),
        (296, 275),
        (-92, -311),
    )


def _ballot(ch, b):
    if ch in '✓✔':
        a = b.pen(36, 117) if ch == '✓' else b.pen(94, 187)
        return b.finish(ch, 785, transform([_check(a)], x=10))
    if ch in '✕✖✗✘':
        x = 278 if ch in '✕✖' else 204
        t = b.pen(31, 117) if ch in '✕✗' else b.pen(94, 178)
        out = [bar(-x, -282, x, 282, t), bar(x, -282, -x, 282, t)]
        return b.finish(ch, 814 if x == 278 else 706, out)
    r = 351
    t = b.pen(22, 84)
    a = r - t
    out = [rect(-r, -r, r, r), path((-a, -a), (a, -a), (a, a), (-a, a), hole=True)]
    if ch == '☑':
        out += transform([_check(b.pen(45, 133))], xx=0.661, yy=0.676, x=9, y=1)
    if ch == '☒':
        v = b.pen(34, 92)
        out += [bar(-176, -176, 176, 176, v), bar(-176, 176, 176, -176, v)]
    return b.finish(ch, 824, out)


def _caution(b):
    # The curved Z has two circular bends. Solve for their centres so
    # the long diagonal meets both arcs on a tangent, even in Black.
    h = b.pen(24, 118)
    y = 326
    inside = b.pen(46, 17)
    outside = inside + h
    slope = 0.987
    z = y - outside
    x = (z - 0.5 * hypot(1, slope) * (outside + inside)) / slope
    a = atan(slope) - pi / 2
    top = [(-263, y), (x, y), *arc(x, z, outside, pi / 2, a - pi / 2, 2)]
    back = [
        (x + inside * cos(a), z + inside * sin(a)),
        *arc(x, z, inside, a, pi / 2 - a, 2),
        (-263, y - h),
    ]

    def opposite(nodes):
        return [tuple(-v for v in node) for node in nodes]

    return [path(*top, *opposite(back), *opposite(top), *back)]


def _wheel(b):
    t = b.pen(22, 68)
    h = b.pen(19, 54)
    radius = 320
    hub = b.pen(90, 122)
    end = b.pen(37, 56)
    out = [
        disk(0, 0, radius),
        disk(0, 0, radius - t, hole=True),
        disk(0, 0, hub),
        disk(0, 0, hub - 0.91 * t, hole=True),
    ]
    shaft = rect(-h / 2, hub - 0.487 * t, h / 2, 399)
    for i in range(8):
        out.extend(spin([shaft, disk(0, 399, end)], pi * i / 4))
    return out


def _sky(ch, b):
    if ch == '☸':
        return b.finish(ch, 1010, _wheel(b))
    if ch == '☉':
        r, t = 365, b.pen(23, 102)
        return b.finish(
            ch, 858, [disk(0, 0, r), disk(0, 0, r - t, hole=True), disk(0, 0, b.pen(58, 103))]
        )
    if ch == '☼':
        r, t = 227, b.pen(22, 98)
        out = [disk(0, 0, r), disk(0, 0, r - t, hole=True)]
        h = b.pen(48, 85)
        d = b.pen(7, 25)
        ray = path((-h, 266), (-d, 429), (d, 429), (h, 266))
        for i in range(8):
            out.extend(spin([ray], pi * i / 4))
        return b.finish(ch, 994, out)
    x = 206
    head = 356
    rim = b.pen(46, 189)
    toe = b.pen(18, 63)
    crescent = path(
        (-x, head),
        (-0.859 * x, head),
        (0.342 * x, head, x, 194, x, 0),
        (x, -194, 0.342 * x, -head, -0.859 * x, -head),
        (-x, -head),
        (-x, -head + toe),
        (-65, -head + toe, x - rim, -166, x - rim, 0),
        (x - rim, 166, -65, head - toe, -x, head - toe),
    )
    out = [crescent] if ch == '☽' else transform([crescent], xx=-1)
    return b.finish(ch, 558, out)


def _face(b):
    # Keep both the eyes and the corners of the grin visible in Black.
    d = b.pen(56, 41)
    z = b.pen(19, 11)
    low = b.pen(-136, -156)
    out = [disk(0, 0, 352), disk(-117, 83, d, hole=True), disk(117, 83, d, hole=True)]
    out.append(
        symmetric(
            (0, -226),
            (87, -226, 163, -145, 194, -43),
            (194 - 2.7 * z, -43 + z),
            (115, -93, 66, low, 0, low),
            hole=True,
        )
    )
    return out


def _paper(b):
    # Rounded infinity sign with a symmetric crossing within the ring.
    radius, t = 351, b.pen(21, 70)
    h = b.pen(18, 68)
    r, y = 226, 126
    x = r * 0.539
    a = h * 0.743
    out = [disk(0, 0, radius), disk(0, 0, radius - t, hole=True)]
    out.append(
        symmetric(
            (0, a),
            (x * 0.437, 0.68 * y, x * 0.512, y, x, y),
            (x + 0.548 * (r - x), y, r, 0.605 * y, r, 0),
            (r, -0.605 * y, x + 0.548 * (r - x), -y, x, -y),
            (x * 0.512, -y, x * 0.437, -0.68 * y, 0, -a),
        )
    )
    y -= h
    r -= h
    x += 0.109 * h
    p = path(
        (0.642 * h, 0),
        (x * 0.651, 0.687 * y, x * 0.723, y, x, y),
        (mix(x, r, 0.626), y, r, 0.57 * y, r, 0),
        (r, -0.57 * y, mix(x, r, 0.626), -y, x, -y),
        (x * 0.723, -y, x * 0.651, -0.687 * y, 0.642 * h, 0),
        hole=True,
    )
    return out + [p] + transform([p], xx=-1)


def _access(b):
    # Keep the seat distinct from the wheel by ending the arc underneath
    # the rider's back, on the left of the post.
    x, y = -106, 176
    r = 190
    t = b.pen(26, 79)
    start, end = 0.677 * pi, 1.936 * pi
    draw = [
        (x + r * cos(start), y + r * sin(start)),
        *arc(x, y, r, start, end - start, 4),
        (x + (r - t) * cos(end), y + (r - t) * sin(end)),
        *arc(x, y, r - t, end, start - end, 4),
    ]
    rim = path(*draw)
    v, h = b.pen(33, 96), b.pen(28, 85)
    upper = 312
    leg = 129
    foot = 322
    chair = path(
        (-151, 645),
        (-151 + v, 645),
        (-127 + v, upper + 96),
        (82, upper + 96),
        (82, upper + 96 - h * 0.76),
        (-121 + v, upper + 96 - h * 0.76),
        (-113 + v, upper),
        (leg + v * 0.49, upper),
        (244 + v * 0.429, 94),
        (foot, 118),
        (foot + 0.312 * h, 118 - h),
        (236 - v * 0.493, 57 - h * 0.692),
        (leg - v * 0.62, upper - h),
        (-113, upper - h),
    )
    return [rim, chair, disk(-151 + v * 0.5, 664, b.pen(63, 89))]


def _cross(b):
    # Thin, concave arm tops with a continuous pinch through the centre.
    t = b.pen(16, 87)
    a = b.pen(175, 213)
    r = 312
    h = b.pen(18, 62)
    arm = [
        (-a, r),
        (-a * 0.57, r - h, a * 0.57, r - h, a, r),
        (a, r - h * 0.615),
        (0.51 * a, r - 0.67 * h, t, 0.485 * r, t, t),
        (0.485 * r, t, r - 0.67 * h, 0.51 * a, r - 0.615 * h, a),
    ]
    out = []
    for k in range(4):
        for p in arm:
            points = []
            for x, y in zip(p[0::2], p[1::2]):
                points.extend(((x, y), (y, -x), (-x, -y), (-y, x))[k])
            out.append(tuple(points))
    return [path(*out)]


def draw(ch, b):
    if ch in '☐☑☒✓✔✕✖✗✘':
        return _ballot(ch, b)
    if ch in '☉☸☼☽☾':
        return _sky(ch, b)
    width, func = {
        '☻': (813, _face),
        '☡': (718, _caution),
        '♾': (827, _paper),
        '♿': (828, _access),
        '✠': (751, _cross),
    }[ch]
    return b.finish(ch, width, func(b), standing=ch == '♿')
