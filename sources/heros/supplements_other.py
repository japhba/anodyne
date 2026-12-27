"""Spacing symbols, enclosed digits, currency ideographs and fallback signs."""

from math import pi

from drawing import bar, mix, path, rect, transform
from geom import Glyph
from pictorial_layout import disk, spin
from supplements_layout import fit
from technical_layout import cut


CELLS = (
    ("␢", 669),
    ("␣", 696),
    ("⑴⑵", 1000),
    ("〒", 761),
    ("〰", 1006),
    ("円圓", 1000),
    ("ꣿ", 0),
    ("꤮", 499),
    ("￼�", 1000),
)


def _blank(ch, b):
    if ch == '␢':
        t = b.pen(27, 95)
        cs = fit(b.text('b'), -189, -8, 277, 774)
        return cs + [bar(-278, 604, 37, 716, t)]
    t = b.pen(28, 141)
    return [
        path(
            (-298, 0),
            (-298, -217),
            (298, -217),
            (298, 0),
            (298 - t, 0),
            (298 - t, -217 + t),
            (-298 + t, -217 + t),
            (-298 + t, 0),
        )
    ]


def _enclosed(ch, b):
    d = b.pen(25, 94)
    l = -431
    a = [
        path(
            (l, 355),
            (l, 507, l + 58, 680, l + 132, 768),
            (l + 132 + 0.851 * d, 768),
            (l + 47 + d, 616, l + d, 520, l + d, 355),
            (l + d, 190, l + 47 + d, 94, l + 132 + 0.851 * d, -58),
            (l + 132, -58),
            (l + 58, 30, l, 203, l, 355),
        )
    ]
    if ch == '⑴':
        cs = fit(b.text('1', small=True), -87, 128, 62, 575)
    else:
        cs = fit(b.text('2', small=True), -157, 128, 159, 578)
    return a + cs + transform(a, xx=-1)


def _post(b):
    h = b.pen(27, 128)
    v = b.pen(31, 149)
    return [
        rect(-326, 658 - h, 326, 658),
        path(
            (-326, 388 + h / 2),
            (326, 388 + h / 2),
            (326, 388 - h / 2),
            (v / 2, 388 - h / 2),
            (v / 2, 0),
            (-v / 2, 0),
            (-v / 2, 388 - h / 2),
            (-326, 388 - h / 2),
        ),
    ]


def _waves(b):
    h = b.pen(27, 103)
    a = 78 + 0.139 * h

    def side(s):
        d = s * h / 2
        y = 277
        out = [(-434 - 0.731 * d, y - a + 0.72 * d)]
        for i in range(4):
            q = -270 + 180 * i
            sign = 1 if i % 2 == 0 else -1
            u = y + sign * a + d
            if i == 0:
                out += [(-379 - 0.593 * d, y - 0.21 * a + 1.35 * d, q - 59, u, q, u)]
            else:
                out += [
                    (
                        q - 106 - s * sign * 0.39 * h,
                        y - sign * a + d,
                        q - 73 - s * sign * 0.39 * h,
                        u,
                        q,
                        u,
                    )
                ]
        out += [
            (
                329,
                y - a + d,
                379 - 0.593 * d,
                y + 0.21 * a + 1.35 * d,
                434 - 0.731 * d,
                y + a + 0.72 * d,
            )
        ]
        return out

    a1, a2 = side(1), side(-1)
    back = [a2[-1][-2:]]
    for prev, node in zip(reversed(a2[:-1]), reversed(a2[1:])):
        back.append((*node[2:4], *node[:2], *prev[-2:]))
    return [path(*a1, *back)]


def _yen(b):
    v, h = b.pen(27, 123), b.pen(24, 111)
    a = 413
    x = a - v
    y = 770 - h
    p, q = 361 - h / 2, 361 + h / 2
    return [
        path(
            (-a, -82),
            (-a, 770),
            (a, 770),
            (a, 50),
            (a, -64, 357, -82, 259, -82),
            (168, -82),
            (168 - 0.36 * h, -82 + h),
            (238, -82 + h),
            (x, -82 + h, x, -69 + h, x, 53 + 0.59 * h),
            (x, p),
            (-x, p),
            (-x, -82),
        ),
        cut(-x, q, -v / 2, y),
        cut(v / 2, q, x, y),
    ]


def _yuan(b):
    # The inner member has four horizontal counters. Give it a pen of
    # its own so all four survive the heaviest condensed script master.
    v, h = b.pen(24, 79), b.pen(21, 68)
    d, t = b.pen(21, 63), b.pen(19, 47)
    a = 418
    out = [
        rect(-a, -82, a, 793),
        cut(-a + v, -82 + h, a - v, 793 - h),
        rect(-203, 536, 203, 676),
        cut(-203 + d, 536 + t, 203 - d, 676 - t),
        rect(-245, 153, 245, 485),
    ]
    slot = (332 - 4 * t) / 3
    for i in range(3):
        y = 153 + t + i * (t + slot)
        out.append(cut(-245 + d, y, 245 - d, y + slot))
    z = b.pen(22, 61)
    out += [
        path(
            (-123, 158 + 0.26 * t),
            (-48, 158 + 0.26 * t),
            (-102, 104, -207, 52, -284, 36),
            (-284 - 0.52 * z, 36 + 0.741 * z),
            (-231, 84 + 0.46 * z, -162, 110 + 0.53 * z, -123, 158 + 0.26 * t),
        ),
        path(
            (68, 158 + 0.24 * t),
            (135, 158 + 0.24 * t),
            (187, 151 + 0.173 * z, 265, 87 + 0.662 * z, 314, 70 + 0.2 * z),
            (314 - 0.729 * z, 70 - 0.582 * z),
            (215, 86 - 0.451 * z, 135, 118 - 0.346 * z, 68, 158 + 0.24 * t),
        ),
    ]
    return out


def _ay(ch, b):
    # A nonspacing Devanagari sign. The base is to the left of the
    # origin and the two shoulders close only near the head-line.
    v = b.pen(27, 89)
    t = b.pen(25, 77)
    x = -124 - 0.238 * t
    a, z = 701 - 0.53 * t, 701 + 0.47 * t
    out = [
        path(
            (-464, 795),
            (-445, 722, -405, a, -306, a),
            (-225, a, -191, 677 - 0.41 * t, -171, 616),
            (-104, 616),
            (-41, 778, -106, 810, -176, 826),
            (-221 - v * 0.195, 836, -304 + v, 854, -304 + v, 895),
            (-304, 895),
            (-304, 823 - 0.296 * v, -252, 808 - 0.279 * v, -192, 794 - 0.385 * v),
            (-143, 782 - 0.385 * v, -124, 746 - 0.224 * v, x, 674 + 0.122 * t),
            (-173, 705 + 0.36 * t, -217, z, -306, z),
            (-381, z, -425 + v * 0.48, 745 + 0.631 * t, -464 + v, 795 + 0.275 * v),
        )
    ]
    return Glyph(ch, 0, transform(out, xx=b.sx, yy=b.sy))


def _cwi(b):
    v = b.pen(27, 101)
    t = b.pen(25, 86)
    a = 224 - v
    z = 357 + 0.318 * t
    return [
        path(
            (-224, 200),
            (-199, 303, -104, z, 0, z),
            (104, z, 199, 303, 224, 200),
            (a, 200),
            (a - 28, 289 - 0.516 * t, 0.521 * a, z - t, 0, z - t),
            (-0.521 * a, z - t, -a + 28, 289 - 0.516 * t, -a, 200),
        )
    ]


def _object(b):
    # Dash count is the same on all four sides. The lettering has an
    # explicit separation from the dashes at the heaviest grade.
    d = b.pen(25, 76)
    out = []
    for i in range(4):
        row = [
            path(
                (-459, 309),
                (-459, 459),
                (-309, 459),
                (-309, 459 - d),
                (-459 + d, 459 - d),
                (-459 + d, 309),
            )
        ]
        row += [rect(x - 63, 459 - d, x + 63, 459) for x in (-188, 0, 188)]
        out += spin(row, i * pi / 2, y=279)
    out += fit(b.text('O', small=True), -326, 130, -108, 429)
    out += fit(b.text('B', small=True), -66, 136, 127, 423)
    out += fit(b.text('J', small=True), 169, 130, 320, 423)
    return out


def _replacement(b):
    # A white question mark needs compensating in the opposite direction
    # from a black one. Keep the diamond clear beside the high shoulder.
    a = b.pen(431, 472)
    t, v = b.pen(82, 47), b.pen(96, 56)
    w = 128
    p, q = -v * 0.5, v * 0.5
    return [
        path((0, 308 - a), (-a, 308), (0, 308 + a), (a, 308)),
        path(
            (-151, 517),
            (-101, 557, -51, 570, 3, 570),
            (104, 570, w, 513, w, 455),
            (w, 357, q, 354, q, 241),
            (p, 241),
            (p, 374, w - v, 375, w - v, 454),
            (w - v, mix(454, 570 - t, 0.713), 31, 570 - t, 0, 570 - t),
            (-30, 570 - t, -59, 566 - t, -151 + 0.526 * t, 517 - 0.86 * t),
            hole=True,
        ),
        disk(0, 128, b.pen(55, 43), hole=True),
    ]


def draw(ch, b):
    if ch == 'ꣿ':
        return _ay(ch, b)
    if ch in '␢␣':
        out = _blank(ch, b)
    elif ch in '⑴⑵':
        out = _enclosed(ch, b)
    else:
        fn = {
            '〒': _post,
            '〰': _waves,
            '円': _yen,
            '圓': _yuan,
            '꤮': _cwi,
            '￼': _object,
            '�': _replacement,
        }[ch]
        out = fn(b)
    return b.finish(ch, out, slant=0)
