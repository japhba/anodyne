"""The five enclosing Cyrillic numeral signs, centered on the base glyph."""

from math import cos, sin, pi

from accents import breve
from drawing import Box, path, rect, transform
from latin import diagonal_cross


def _stations(radius, height):
    yield 0, height
    yield radius, 0
    yield 0, -height
    yield -radius, 0
    for i in (-1, 1):
        for j in (-1, 1):
            yield i * 0.792 * radius, j * 0.851 * height


def _rays(x, y, d):
    # All eight tapered pen strokes turn in the same direction.
    a = 0.511 * d
    out = []
    for i in range(8):
        even = i % 2 == 0
        length = 143 + 0.714 * d
        yy = y if even else y + 81
        xx = x if even else x + 87
        c, s = cos(i * pi / 4), sin(i * pi / 4)
        width = 0.245 * d
        slash = path(
            (-a - 19, 0),
            (-a - 11, 0.316 * length, 3 - width, 0.654 * length, 25 - width, length),
            (25 + width, length),
            (17 + width, 0.704 * length, -11 + a, 0.363 * length, -19 + a, 0),
        )
        out += transform([slash], xx=c, xy=s, yx=-s, yy=c, x=xx * s, y=yy * c)
    return out


def _brackets(radius, height, d):
    x = radius
    low = height - 0.181 * height
    t = height + d
    top = path(
        (-x - d, low),
        (-x - d, t),
        (x + d, t),
        (x + d, low),
        (x, low),
        (x, height),
        (-x, height),
        (-x, low),
    )
    return [top, *transform([top], yy=-1)]


def _thousand(radius, height, d):
    # A cross above, three bars on either side and three uprights below.
    u = 210 + 1.02 * d
    width = 0.56 * u
    step = 0.59 * d + 67
    x = radius
    y = height + width
    cs = [rect(-width, y - 0.5 * d, width, y + 0.5 * d), rect(-0.5 * d, height, 0.5 * d, y + width)]
    for i in (-1, 0, 1):
        a, b = i * step - 0.5 * d, i * step + 0.5 * d
        cs.extend([rect(x, a, x + u, b), rect(-x - u, a, -x, b), rect(a, -y - width, b, -height)])
    return cs


def surround(ch, scale, v, h, t, dark):
    # The tall ksi has a head and a tail. Both need to remain inside
    # the inner edge. Omega governs the lateral clearance.
    radius = 505 + 366 * (scale - 1) + 0.431 * (v - 41)
    height = 589 + 0.341 * (t - 214) + 0.109 * (v - 41)
    d = 0.585 * v + 0.38 * h
    if ch == "҈":
        width = 218 + 121 * (scale - 1) + 0.597 * v
        high = 83 + 0.744 * h
        cup = breve(width, high, min(0.623 * high, 10 + 0.857 * d))
        cs = []
        for x, y in _stations(radius + 0.529 * width, height + 0.484 * high):
            cs.extend(transform(cup, yy=-1, x=x, y=y + 0.5 * high))
        return cs
    if ch == "҉":
        return _rays(radius, height, 31 + 1.116 * d)
    if ch == "꙰":
        w = 119 + 82 * (scale - 1) + 0.802 * v
        t = 171 + 0.64 * h
        stem = 0.562 * d + 5
        b = Box(w, 0, w, stem, stem, t, t, 0, 0, dark)
        cross = diagonal_cross(b, t)
        cs = []
        for x, y in _stations(radius + 0.486 * w, height + 0.571 * t):
            cs.extend(transform(cross, x=x - 0.5 * w, y=y - 0.5 * t))
        return cs
    if ch == "꙱":
        return _brackets(radius, height, 14 + 1.141 * d)
    if ch == "꙲":
        return _thousand(radius, height, 9 + 0.923 * d)
    raise KeyError(ch)
