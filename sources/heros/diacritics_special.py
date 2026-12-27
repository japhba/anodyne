"""Combined tones, medieval abbreviation shapes and phonetic symbols."""

import accents
from diacritics_simple import asterisk, bridge, dots, double_wave, paired_arch, tack, zigzag
from drawing import bar, bounds, mix, path, transform
from relations_layout import circle, dot, plus, rule
from relations_ops import _loop


def parentheses(t, wide=False, double=False):
    a = 458 if wide else 197
    b = 118 + 0.18 * t
    d = 0.91 * t
    span = 0.54 * b
    r = span - a
    one = [
        path(
            (r, b),
            (r - 0.745 * span, 0.54 * b, r - 0.745 * span, -0.54 * b, r, -b),
            (r + d, -b),
            (r + d - 0.57 * span, -0.61 * b, r + d - 0.57 * span, 0.61 * b, r + d, b),
        )
    ]
    if double:
        one += transform(one, x=-d - 64)
    return one + transform(one, xx=-1)


def _two_hats(t):
    h = 146 + 0.22 * t
    a = 261
    p = a / 2
    d = 0.918 * t
    return [
        path(
            (-a, 0),
            (-p - 0.44 * d, h),
            (-p + 0.44 * d, h),
            (0, 0.741 * d),
            (p - 0.44 * d, h),
            (p + 0.44 * d, h),
            (a, 0),
            (a - d, 0),
            (p, h - 0.914 * d),
            (0.49 * d, 0),
            (-0.49 * d, 0),
            (-p, h - 0.914 * d),
            (d - a, 0),
        )
    ]


def _tone_sequence(c, t):
    """The upper and lower edges turn at the same x coordinate."""
    a = 168
    h = 77
    v = 0.454 * t
    if c < 0x1DC8:
        trace = [(-a, 0), (0, 0), (a, h)]
        flip_x = c in (0x1DC5, 0x1DC7)
        flip_y = c in (0x1DC6, 0x1DC7)
    else:
        trace = [(-233, h), (-79, 0), (79, h), (233, 0)]
        flip_x = c == 0x1DC9
        flip_y = False
    cs = [path(*[(x, y + v) for x, y in trace], *[(x, y - v) for x, y in reversed(trace)])]
    return transform(cs, xx=-1 if flip_x else 1, yy=-1 if flip_y else 1)


def _tones(c, t):
    if c in (0x1DC0, 0x1DC1, 0x1ACB):
        triple = c == 0x1ACB
        tone = accents.tone('\u0300' if c == 0x1DC0 else '\u0301', t * 0.92)
        tone = transform(tone, xx=0.786 if triple else 0.951)
        l, _, r, h = bounds(tone)
        if triple:
            step = r - l + 26
            return transform(tone, x=-step) + tone + transform(tone, x=step)
        d = 48 + 0.59 * t
        x = 0.5 * (r - l) + d / 2 + 27
        y = 41 if c == 0x1DC0 else h - 41
        return tone + [rule(-x, y, d, d), rule(x, h - y, d, d)]
    if c == 0x1DC3:
        # A shallow cup to the left, swelling into a rising stroke.
        h = 72 + 0.89 * t
        return [
            path(
                (0, h),
                (0, 0.235 * h, 41, 0, 113, 0),
                (184, 0, 239, h - 0.92 * t, 363, h - 0.92 * t),
                (363, h),
                (237, h, 184, 0.92 * t, 117, 0.92 * t),
                (t + 6, 0.92 * t, t, 0.86 * h, t, h),
            )
        ]
    if c in (0x1DCB, 0x1DCC):
        # The macron starts within the same contour as the outer turn.
        h = 154 + 0.25 * t
        d = 0.926 * t
        xs = 270
        cs = [
            path(
                (0, h),
                (0, 0.32 * h, 69, 0, 149, 0),
                (216, 0, xs, 0.322 * h, xs + 0.46 * d, h - d),
                (480, h - d),
                (480, h),
                (xs - 0.469 * d, h),
                (xs - 0.469 * d, mix(d, h, 0.29), 190, d, 149, d),
                (101, d, d, mix(d, h, 0.36), d, h),
            )
        ]
        return transform(cs, xx=-1) if c == 0x1DCC else cs
    return _tone_sequence(c, t)


def _is_below(t):
    # The long return finishes above the right-hand bowl, open to the left.
    d = 0.795 * t + 5
    k = -249 + d
    l = k + 0.42 * (52 + 0.86 * d)
    crest = -66
    r = 230 - d
    end = 137 - 0.264 * d
    top = 126 - 0.96 * d
    return [
        path(
            (-249, -115),
            (-149, 123),
            (-149 + d, 123),
            (l, -63 + 0.86 * d),
            (mix(l, crest, 0.405), -49 + d, mix(l, crest, 0.664), -47 + d, crest, -47 + d),
            (3, -47 + d, 22, -115 + d, 94, -115 + d),
            (mix(94, r, 0.702), -115 + d, r, mix(-115 + d, 8, 0.274), r, 8),
            (r, mix(8, top, 0.604), mix(r, end, 0.45), top - 8, end, top),
            (137, 126),
            (196, 110, 230, 68, 230, 8),
            (230, -73, 185, -115, 94, -115),
            (22, -115, 3, -47, crest, -47),
            (mix(crest, k, 0.519), -47, mix(crest, k, 0.786), -73, k, -115),
        )
    ]


def _ur(t):
    # Construct one turn of this horizontal S and continue with its
    # half-turn. The outside and inside terminals have the same depth.
    r = 109 + 0.17 * t
    d = 0.773 * t
    u = r - d
    a = r - d / 2
    z = a + r
    w = a + u
    k = 0.593
    side = [
        (-a, -r),
        (-a - k * r, -r, -z, -k * r, -z, 0),
        (-z, k * r, -a - k * r, r, -a, r),
        (-a + k * r, r, d / 2, k * r, d / 2, 0),
        (d / 2, -k * u, a - k * u, -u, a, -u),
        (a + k * u, -u, w, -k * u, w, 0),
        (w, k * u, a + k * u, u, a, u),
    ]
    return [path(*side, *(tuple(-v for v in node) for node in side))]


def _us(t):
    # The lower terminal of the loop stops short of the descending stem.
    d = 0.704 * t
    r = 114 + 0.28 * t
    a = r - d
    end = -0.068 * r
    return [
        path(
            (end, d - r),
            (end, -r),
            (-0.61 * r, -r, -r, -0.674 * r, -r, 0),
            (-r, 0.628 * r, -0.614 * r, r, 0, r),
            (0.634 * r, r, r, 0.619 * r, r, 0),
            (r, -1.032 * r, 0.61 * r, -1.54 * r, -0.086 * r, -1.812 * r),
            (-0.086 * r, -1.812 * r + d),
            (0.31 * a, -1.57 * r + d, a, -1.16 * r + d, a, 0),
            (a, 0.578 * a, 0.56 * a, a, 0, a),
            (-0.626 * a, a, -a, 0.570 * a, -a, 0),
            (-a, -0.584 * a, -0.61 * a, -1.14 * a, end, -a),
        )
    ]


def _snake(t):
    # Two short waves across a vertical line.
    d = 0.61 * t + 9
    a = 48 + 0.27 * t
    r = 29 + 0.21 * t
    nodes = []
    for side in (-1, 1):
        for i in range(5):
            k = i if side < 0 else 4 - i
            x = side * d * 0.46 + (a * 0.57 if k % 2 else -a * 0.57)
            y = (2 - k) * r
            if i:
                x0, y0 = nodes[-1][-2:]
                v = side * 0.49 * r
                nodes.append((x0, y0 + v, x, y - v, x, y))
            else:
                nodes.append((x, y))
    return [path(*nodes)]


def _wiggle(t):
    d = 0.815 * t
    h = 162 + 0.36 * t
    u = h - d
    nodes = [(0, 0), (0, 0.562 * h, 49, h, 151, h)]
    for i in range(1, 5):
        x = i * 157 + 151
        a, b = (h, d) if i % 2 else (d, h)
        shift = 0.31 * d if i % 2 else -0.31 * d
        nodes.append((x - 79 + shift, a, x - 78 + shift, b, x, b))
    nodes += [(881, h, 930, 0.562 * h, 930, 0), (930 - d, 0), (930 - d, 0.565 * u, 819, u, 779, u)]
    for i in range(1, 5):
        x = 779 - i * 157
        a, b = (u, 0) if i % 2 else (0, u)
        shift = -0.31 * d if i % 2 else 0.31 * d
        nodes.append((x + 79 + shift, a, x + 78 + shift, b, x, b))
    nodes.append((111, u, d, 0.565 * u, d, 0))
    return [path(*nodes)]


def special(char, b):
    c = ord(char)
    t = b.t
    if c == 0x1AB0:
        return _two_hats(t)
    if c == 0x1AB1:
        d = 172 + 0.51 * t
        x = d / 2 + b.dot / 2 + 49
        return circle(0, 0, d, 0.729 * t) + [rule(i, 0, b.dot, b.dot) for i in (-x, x)]
    if c == 0x1AB2:
        side = _loop(234, 104 + 0.248 * t, 0.772 * t)
        return side + transform(side, xx=-1)
    if c == 0x1AB4:
        d = b.dot
        p = 0.5 * (d + 51)
        return [rule(x, y, d, d) for x, y in ((-p, 0), (p, 0), (0, 1.88 * p))]
    if c == 0x1AB5:
        return plus(-131, 0, 207, 207, t * 0.75, True) + plus(131, 0, 207, 207, t * 0.75, True)
    if c == 0x1AB6:
        return _wiggle(t)
    if c in (0x1AB7, 0x1AB8):
        d = 0.884 * t
        x = 79 + 0.62 * t
        cs = [
            path(
                (0, 206),
                (0, 88),
                (0, 23, 0.326 * x, 0, x, 0),
                (x, d),
                (d, d, d, d + 22, d, d + 43),
                (d, 206),
            )
        ]
        return cs if c == 0x1AB7 else cs + transform(cs, x=x + 61)
    if c in (0x1AB9, 0x1ABA):
        cs = [bar(-69, 0, 69, 248, t * 0.737)]
        if c == 0x1ABA:
            cs.append(dot(-61, 14, 88 + 0.60 * t))
        return cs
    if c in (0x1ABB, 0x1ABC, 0x1ABD):
        return parentheses(t, double=c == 0x1ABC)
    if c == 0x1AC5:
        a = 209
        x = min(0.91 * t, 60 + 0.27 * t)
        cs = [
            path(
                (a, 0),
                (a, 221),
                (70, 221),
                (70, 221 - x),
                (a - x, 221 - x),
                (a - x, x),
                (70, x),
                (70, 0),
            )
        ]
        return cs + transform(cs, xx=-1)
    if c in (0x1AC7, 0x1DD3):
        return paired_arch(t, flat=c == 0x1DD3)
    if c in (0x1AC8, 0x1AC9, 0x1ACA):
        if c == 0x1AC8:
            return plus(0, 0, 222, 222, 0.92 * t)
        return plus(-125, 0, 198, 198, 0.856 * t) + plus(125, 0, 198, 198, 0.856 * t)
    if c == 0x1DC2:
        return _snake(t)
    if c == 0x1ACB or 0x1DC0 <= c <= 0x1DCC:
        return _tones(c, t)
    if c == 0x1DCE:
        return transform(accents.ogonek(t), xx=-1, yy=-1)
    if c == 0x1DCF:
        return zigzag(t)
    if c == 0x1DD0:
        return _is_below(t)
    if c == 0x1DD1:
        return _ur(t)
    if c == 0x1DD2:
        return _us(t)
    if c == 0x1DF5:
        return tack(0.94 * t, True)
    if c in (0x1DF6, 0x1DF7):
        return accents.breve(323, 135, 0.874 * t)
    if c == 0x1DF8:
        return dots(1, b.dot)
    if c == 0x1DF9:
        return bridge(t, wide=True, inverted=True)
    if c == 0x1DFB:
        return [bar(x - 63, 0, x + 63, 233, 0.838 * t) for x in (-184, 0, 184)]
    if c == 0x1DFD:
        return double_wave(t)
    if c in (0x20DB, 0x20DC, 0x20E8):
        return dots(4 if c == 0x20DC else 3, b.dot)
    if c == 0x20E9:
        return bridge(t, wide=True)
    if c == 0x20F0:
        return asterisk(t, True)
    raise KeyError(char)
