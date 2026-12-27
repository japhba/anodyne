"""Small phonetic tacks, accent shapes and the first row of math accents."""

from math import cos, sin, pi

import accents
from drawing import bar, path, rect, transform
from relations_layout import circle, plus, rule


def bridge(t, wide=False, inverted=False):
    a = 265 if wide else 174
    h = 156 + 0.30 * t
    u = min(t, 0.492 * h)
    v = 91 if wide and inverted else 0
    cs = [
        path(
            (-a, 0),
            (v - a, h),
            (a - v, h),
            (a, 0),
            (a - u, 0),
            (a - u - v * (1 - u / h), h - u),
            (v * (1 - u / h) + u - a, h - u),
            (u - a, 0),
        )
    ]
    return transform(cs, yy=-1) if inverted else cs


def tack(t, up):
    a = 107
    h = 162 + 0.16 * t
    b = t / 2
    cs = [path((-a, 0), (-a, t), (-b, t), (-b, h), (b, h), (b, t), (a, t), (a, 0))]
    return cs if up else transform(cs, yy=-1)


def paired_arch(t, inverted=False, flat=False):
    # The low point separating the two bowls is shared by the two strokes.
    a = 235 if flat else 193
    y = 116 + 0.30 * t
    h = min(0.81 * t, y * 0.60)
    b = h / 2
    m = (a + b) / 2
    sag = (y - h) * 0.68
    cs = [
        path(
            (-a, y),
            (h - a, y),
            (h - a, 0.38 * y + 0.62 * h, -0.731 * a, h, -m, h),
            (-0.29 * a, h, -b, 0.40 * y + 0.60 * h, -b, y),
            (b, y),
            (b, 0.40 * y + 0.60 * h, 0.29 * a, h, m, h),
            (0.731 * a, h, a - h, 0.38 * y + 0.62 * h, a - h, y),
            (a, y),
            (a, 0.376 * y, 0.774 * a, 0, m, 0),
            (0.283 * a, 0, 0.107 * a, 0.274 * sag, 0, sag),
            (-0.107 * a, 0.274 * sag, -0.283 * a, 0, -m, 0),
            (-0.774 * a, 0, -a, 0.376 * y, -a, y),
        )
    ]
    return transform(cs, yy=-1) if inverted else cs


def zigzag(t):
    t *= 0.71
    a = 102
    r = 43
    h = 105 + 0.21 * t
    return [
        path(
            (-a, -0.5 * t),
            (r - a, h),
            (r - a + t, h),
            (t - a * 0.68, 0.5 * t),
            (a, 0.5 * t),
            (a - r, -h),
            (a - r - t, -h),
            (a * 0.68 - t, -0.5 * t),
        )
    ]


def asterisk(t, large):
    r = (144 if large else 108) + 0.246 * (t - 62)
    b = (0.476 if large else 0.392) * t
    pts = []
    for i in range(5):
        angle = pi / 2 - i * 0.4 * pi
        c, s = cos(angle), sin(angle)
        pts += [
            (r * c - b * s, r * s + b * c),
            (r * c + b * s, r * s - b * c),
            (1.702 * b * cos(angle - 0.2 * pi), 1.702 * b * sin(angle - 0.2 * pi)),
        ]
    return [path(*pts)]


def double_wave(t):
    u = 0.756 * t
    h = 76 + 0.63 * u
    step = h + 24
    return accents.wave(341, h, u) + transform(accents.wave(341, h, u), y=step)


def dots(n, d):
    pitch = d + 58
    return [rule(pitch * (i - (n - 1) / 2), 0, d, d) for i in range(n)]


def _hook(t, reverse):
    t *= 0.969
    d = 146 + 0.31 * t
    x = 132 + 0.49 * t
    cs = [
        path(
            (0, d),
            (-t, d),
            (-t, 0),
            (-t, -68, -1.02 * t, -83, -x, -64),
            (-x, -64 - 0.91 * t),
            (-0.318 * x, -95 - t, 0, -65, 0, 0),
        )
    ]
    return transform(cs, xx=-1) if reverse else cs


def simple(char, b):
    c = ord(char)
    t = b.t
    if c in (0x30D, 0x30E, 0x329, 0x348):
        xs = (-74, 74) if c in (0x30E, 0x348) else (0,)
        return [rule(x, 0, 1.088 * t, 151 + 0.23 * t) for x in xs]
    if c in (0x310, 0x352):
        d = b.dot * 0.93
        h = 132 + 0.52 * t
        arc = accents.breve(338, h, 0.837 * t)
        cs = arc + [rule(0, 0.84 * t + 45 + d / 2, d, d)]
        return transform(cs, yy=-1) if c == 0x352 else cs
    if c in (0x312, 0x315):
        cs = accents.comma(t)
        return transform(cs, xx=-1, yy=-1) if c == 0x312 else cs
    if c in (0x316, 0x317):
        return accents.tone(chr(c - 0x16), t)
    if c in (0x318, 0x319):
        return transform(tack(t * 0.90, True), xx=0, xy=-1 if c == 0x318 else 1, yx=1, yy=0)
    if c in (0x31A, 0x349):
        w = 220 if c == 0x31A else 188
        return [path((0, w), (w, w), (w, 0), (w - t, 0), (w - t, w - t), (0, w - t))]
    if c in (0x31C, 0x339, 0x351, 0x357):
        high = c in (0x351, 0x357)
        cs = accents.breve(293 if high else 219, 169 if high else 122, t * (0.88 if high else 0.72))
        return transform(cs, xx=0, xy=1 if c in (0x31C, 0x351) else -1, yx=1, yy=0)
    if c in (0x31D, 0x31E):
        return tack(t * 0.94, c == 0x31D)
    if c == 0x31F:
        return plus(0, 0, 222, 222, 0.92 * t)
    if c == 0x320:
        return [rule(0, 0, 241, t)]
    if c in (0x321, 0x322):
        return _hook(t, c == 0x322)
    if c in (0x32A, 0x33A, 0x346):
        return bridge(t, inverted=c == 0x33A)
    if c in (0x32B, 0x33C):
        return paired_arch(t, inverted=c == 0x33C)
    if c in (0x32C, 0x32F):
        return accents.simple('\u030c' if c == 0x32C else '\u0311', t)
    if c == 0x33B:
        u = 0.805 * t
        return [
            rect(0, 0, 365, 215),
            path((u, u), (365 - u, u), (365 - u, 215 - u), (u, 215 - u), hole=True),
        ]
    if c in (0x33D, 0x353):
        return plus(0, 0, 244, 244, 0.88 * t, True)
    if c == 0x33E:
        return transform(accents.simple('\u0303', 0.87 * t), xx=0, xy=-1, yx=-1, yy=0)
    if c == 0x347:
        return [rule(0, y, 349, 0.81 * t) for y in (0, 0.81 * t + 67)]
    if c in (0x34A, 0x34B):
        h = 105 + 0.58 * t
        cs = transform(accents.wave(365, h, 0.78 * t), y=-0.5 * h)
        if c == 0x34A:
            return cs + [bar(-71, -0.671 * h, 71, 0.671 * h, 0.744 * t)]
        d = 0.76 * b.dot
        y = 0.37 * h + 31 + 0.5 * d
        return cs + [rule(0, v, d, d) for v in (y, -y)]
    if c == 0x34C:
        return double_wave(t)
    if c == 0x358:
        return dots(1, b.dot)
    if c == 0x359:
        return asterisk(t, False)
    if c == 0x35A:
        d = 177 + 0.41 * t
        r = (d - 0.41 * t) / 2
        return circle(-r, 0, d, 0.70 * t) + circle(r, 0, d, 0.70 * t)
    if c == 0x35B:
        return zigzag(t)
    raise KeyError(char)
