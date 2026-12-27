"""Typographic note signs and the related family of ring-and-stem symbols."""

from math import pi

from drawing import mix, oval, path, rect, transform
from pictorial_layout import disk, spin


CHARS = '♩♪♫♬♭♮♯♀♂⚢⚣⚤⚥⚦⚧⚨⚩⚭⚮⚯⚲'


def _notes(ch, b):
    # Sink the stem in the head close to the tangent of the inclined oval.
    # This avoids a short projection underneath it at the fine end.
    v = b.pen(23, 124)
    rx, ry = b.pen(106, 148), b.pen(68, 112)
    proj = 0.949 * rx

    def head(x, y, t):
        ink = spin([oval(-rx, -ry, rx, ry, 0.556)], 0.409, x, y)
        return ink + [rect(x + proj - v, y + 16, x + proj, t)]

    base = 0.362 * rx + 0.548 * ry
    t = 711 if ch in '♩♪' else 637
    if ch == '♩':
        return b.finish(ch, 341, head(0, base, t), standing=True)
    if ch == '♪':
        x = -104
        out = head(x, base, t)
        stem = x + proj
        r = 214 + b.pen(0, 30)
        y = 382
        thickness = b.pen(22, 107)
        out.append(
            path(
                (stem - 0.53 * v, t - 113 - 0.61 * thickness),
                (stem - 0.53 * v, t),
                (stem, t),
                (stem + 12, 663, stem + 49, 637, stem + 109, 589),
                (r - 28, 524, r, 474, r, y),
                (r, 308, r - 29, 243, r - 65, 201),
                (r - 65 - 0.69 * thickness, 201 + 0.44 * thickness),
                (r - thickness - 22, 283, r - thickness, 323, r - thickness, 373),
                (r - thickness, 462, stem + 64, 514, stem - 0.53 * v, t - 113 - 0.61 * thickness),
            )
        )
        return b.finish(ch, 597, out, standing=True)
    a, d = -193, 159
    rise = 97
    left = a + proj - v
    right = d + proj
    h = b.pen(29, 110)
    out = head(a, base, t - 0.272 * h) + head(d, base + 0.741 * rise, t + rise - 0.272 * h)
    for k in range(2 if ch == '♬' else 1):
        y = t - k * 141
        out.append(path((left, y), (right, y + rise), (right, y + rise - h), (left, y - h)))
    return b.finish(ch, 697, out, standing=True)


def _flat(b):
    # The upper stem continues through to the foot of the tear-shaped
    # bowl. Its inside ends well above the bottom point.
    l = -161
    r = b.pen(139, 193)
    v = b.pen(19, 77)
    x = l + v
    top = 384
    y = 272
    shoulder = 56
    shell = path(
        (l, -39),
        (l, 726),
        (x, 726),
        (x, 332),
        (-54, 371, 5, top, shoulder, top),
        (mix(shoulder, r, 0.578), top, r, mix(y, top, 0.678), r, y),
        (r, 148, 29, 42, l, -39),
    )
    inside = r - v
    high = top - 0.872 * v
    return [
        shell,
        path(
            (x, -39 + 1.564 * v),
            (x, 332 - 0.914 * v),
            (x + 33, high - 19, 2, high, 38, high),
            (mix(38, inside, 0.607), high, inside, mix(y, high, 0.606), inside, y),
            (inside, 161, -8, 69 + 0.92 * v, x, -39 + 1.564 * v),
            hole=True,
        ),
    ]


def _accidental(ch, b):
    if ch == '♭':
        return b.finish(ch, 454, _flat(b), standing=True)
    if ch == '♮':
        t = b.pen(19, 87)
        h = b.pen(36, 121)
        l, r = -128, 128
        low, high = 162, 597
        slope = 0.421
        return b.finish(
            ch,
            415,
            [
                path(
                    (l, low - 128 * slope),
                    (l, 738),
                    (l + t, 738),
                    (l + t, high - (128 - t) * slope),
                    (r, high + 128 * slope),
                    (r, 0),
                    (r - t, 0),
                    (r - t, low + (128 - t) * slope),
                ),
                path(
                    (l + t, low + h - (128 - t) * slope),
                    (l + t, high - h - (128 - t) * slope),
                    (r - t, high - h + (128 - t) * slope),
                    (r - t, low + h + (128 - t) * slope),
                    hole=True,
                ),
            ],
            standing=True,
        )
    # A sharp has vertical staffs with two steeply ascending beams.
    t = b.pen(21, 83)
    h = b.pen(31, 107)
    out = []
    for k in (-1, 1):
        x = 113 * k
        y = 351 + 52 * k
        out.append(rect(x - t / 2, y - 323, x + t / 2, y + 323))
        y = 351 + 142 * k
        out.append(
            path(
                (-236, y - 107 - h / 2),
                (236, y + 107 - h / 2),
                (236, y + 107 + h / 2),
                (-236, y - 107 + h / 2),
            )
        )
    return b.finish(ch, 572, out, standing=True)


def _ring(r, t, x=0, y=0):
    return [disk(x, y, r), disk(x, y, r - t, hole=True)]


def _tail(r, t, x=0, y=0, cross=True):
    end = y - r - 246
    out = [rect(x - t / 2, end, x + t / 2, y - r + 0.5 * t)]
    if cross:
        out.append(rect(x - 103, end + 108 - 0.5 * t, x + 103, end + 108 + 0.5 * t))
    return out


def _arrow(r, t, direction, cross=False, x=0, y=0):
    # One full profile avoids a seam in the arrowhead. Orient the stem
    # normal to the rim before turning it to one of the four positions.
    end = r + (299 if cross else 232)
    neck = end - 124
    shoulder = 99
    rod = path(
        (-t / 2, r - 0.51 * t),
        (-t / 2, neck - 6),
        (-shoulder, neck - 32),
        (0, end),
        (shoulder, neck - 32),
        (t / 2, neck - 6),
        (t / 2, r - 0.51 * t),
    )
    out = [rod]
    if cross:
        z = r + 76
        h = 0.824 * t
        out.append(rect(-79, z - h / 2, 79, z + h / 2))
    return spin(out, direction, x, y)


def _gender(ch, b):
    t = b.pen(21, 85)
    r = 210
    ne = -pi / 4
    if ch in '♀⚲':
        out = _ring(r, t) + _tail(r, t, cross=ch == '♀')
        return b.finish(ch, 542, out, centre=465)
    if ch == '♂':
        return b.finish(ch, 693, transform(_ring(r, t) + _arrow(r, t, ne), x=-52), centre=307)
    if ch == '⚢':
        r, t = 192, b.pen(19, 61)
        out = []
        for x in (-117, 117):
            out += _ring(r, t, x) + _tail(r, t, x)
        return b.finish(ch, 751, out, centre=455)
    if ch == '⚣':
        r, t = 186, b.pen(19, 58)
        out = []
        for k in (-1, 1):
            x, y = 84 * k, -84 * k
            out += _ring(r, t, x, y) + _arrow(r, t, ne, x=x, y=y)
        return b.finish(ch, 781, transform(out, x=-53), centre=303)
    if ch == '⚤':
        r, t = 183, b.pen(19, 58)
        out = _ring(r, t, -45, -106) + _ring(r, t, 45, 106)
        out += _tail(r, t, -45, -106) + _arrow(r, t, ne, x=45, y=106)
        return b.finish(ch, 725, transform(out, x=-57), centre=414)
    if ch in '⚥⚦⚧⚨⚩':
        stroke = ch in '⚦⚨⚩'
        direction = 0 if ch == '⚨' else -pi / 2 if ch == '⚩' else ne
        r = 193 if ch in '⚥⚧' else 206
        if ch in '⚦⚧⚨⚩':
            t = b.pen(22, 69)
        out = _ring(r, t) + _arrow(r, t, direction, stroke)
        if ch in '⚥⚧':
            out += _tail(r, t)
        if ch == '⚧':
            out += _arrow(r, t, pi / 4, True)
        width, dx, y = {
            '⚥': (630, -52, 428),
            '⚦': (697, -73, 283),
            '⚧': (823, 28, 396),
            '⚨': (541, 0, 208),
            '⚩': (835, -149, 357),
        }[ch]
        return b.finish(ch, width, transform(out, x=dx), centre=y)
    raise KeyError(ch)


def _partnership(ch, b):
    # The inner radii must still exceed half the distance between
    # centres in the linked pair, even in Black with positive grade.
    r = 220
    t = b.pen(25, 98)
    if ch == '⚭':
        step, width = 110, 767
    elif ch == '⚮':
        step, width = 283, 1101
    else:
        step, width = 314, 1175
    out = _ring(r, t, -step) + _ring(r, t, step)
    if ch == '⚮':
        # The central stroke has white on both sides at every weight.
        out.append(rect(-t / 2, -341, t / 2, 341))
    if ch == '⚯':
        end = step - r + 0.5 * t
        out.append(rect(-end, -t / 2, end, t / 2))
    return b.finish(ch, width, out)


def draw(ch, b):
    if ch in '♩♪♫♬':
        return _notes(ch, b)
    if ch in '♭♮♯':
        return _accidental(ch, b)
    if ch in '⚭⚮⚯':
        return _partnership(ch, b)
    return _gender(ch, b)
