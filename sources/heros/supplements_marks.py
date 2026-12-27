"""Primes, rules, ties, editorial punctuation and paired emphatic stops."""

from drawing import mix, path, rect, transform
from geom import Glyph
from relations_layout import wave
from supplements_layout import fit


CELLS = (
    ("′‵", 244),
    ("″‶", 420),
    ("‴‷", 596),
    ("⁗", 772),
    ("‗", 419),
    ("‾", 500),
    ("⸺", 2000),
    ("⸻", 3000),
    ("‿⁀⁐⁔", 617),
    ("⁓", 1000),
    ("‸", 411),
    ("⁁", 424),
    ("‼", 517),
    ("⁇", 1104),
    ("⁈⁉", 822),
    ("‽⸘", 493),
    ("⁅⁆", 355),
    ("⁊⹒", 572),
    ("⁋", 666),
    ("⁏", 278),
)


def _prime(ch, b):
    n = '′″‴⁗'.index(ch) + 1 if ch in '′″‴⁗' else '‵‶‷'.index(ch) + 1
    s = -1 if ch in '‵‶‷' else 1
    k = (1, 5 / 3, 2)[b.level]
    y = (714, 692, 498)[b.level]
    z = y - k * 258
    t = b.pen(36, 120)
    out = []
    for i in range(n):
        x = (i - (n - 1) / 2) * 176
        a = k * (x - s * 72)
        d = k * (x + s * 58)
        out.append(
            path(
                (a - 0.337 * t * k, z),
                (a + 0.337 * t * k, z),
                (d + 0.5 * t * k, y),
                (d - 0.5 * t * k, y),
            )
        )
    b.w = round(k * b.nominal * b.scale + 2 * b.tracking)
    return b.finish(ch, out, slant=0.088, pivot=(y + z) / 2)


def _rule(ch, b):
    # Long rules take their full advance, including tracking, to admit
    # runs in either direction. Grade changes only the thickness.
    if ch == '‗':
        y = (-58, -190)
        t = b.pen(22, 90) + 0.38 * b.delta
    elif ch == '‾':
        y = (798,)
        t = b.pen(19, 100) + 0.38 * b.delta
    else:
        y = (0.527 * b.xh,)
        t = 1.013 * b.h
    return Glyph(ch, b.w, [rect(-1, p - t / 2, b.w + 1, p + t / 2) for p in y])


def _tie(ch, b):
    t = b.pen(18, 96)
    a = 273 - 0.25 * t
    left, right = a + 0.427 * t, a - 0.427 * t
    y = -42
    upper = [
        path(
            (-left, y - 0.249 * t),
            (-187, -285 - t * 0.73, 187, -285 - t * 0.73, left, y - 0.249 * t),
            (right, y + 0.249 * t),
            (
                177 - 0.413 * t,
                -285 + 0.682 * t,
                -177 + 0.413 * t,
                -285 + 0.682 * t,
                -right,
                y + 0.249 * t,
            ),
        )
    ]
    if ch == '‿':
        return upper
    if ch == '⁔':
        return transform(upper, yy=-1, y=-273)
    lower = transform(upper, yy=-1, y=550)
    return lower if ch == '⁀' else upper + lower


def _caret(ch, b):
    t = b.pen(26, 114)
    if ch == '‸':
        a = 145 + t * 0.27
        return [
            path(
                (-a, -235),
                (-0.392 * t, 87),
                (0.392 * t, 87),
                (a, -235),
                (a - 1.064 * t, -235),
                (0, 87 - 1.43 * t),
                (-a + 1.064 * t, -235),
            )
        ]
    # A full oblique with a shorter descending branch.
    y = -237
    a = 144
    return [
        path((-a - t * 0.5, y), (-a + t * 0.5, y), (a + t * 0.5, 407), (a - t * 0.5, 407)),
        path((-t * 0.5, 85), (t * 0.5, 85), (143 + t * 0.5, y), (143 - t * 0.5, y)),
    ]


def _pair(ch, b):
    first, second = {'‼': '!!', '‼.sc': '!!', '⁇': '??', '⁈': '?!', '⁉': '!?'}[ch]
    out = []
    small = ch == '‼.sc'
    step = (249, 555)
    cells = [step[int(c == '?')] for c in (first, second)]
    a = -sum(cells) / 2
    for letter, cell in zip((first, second), cells):
        if letter == '!':
            t = b.pen(43, 165)
            left, right = a + (cell - t) / 2, a + (cell + t) / 2
        else:
            left, right = a + 67, a + cell - 54
        out += fit(b.text(letter), left, 0, right, 729 if letter == '!' else 741)
        a += cell
    if small:
        out = transform(out, xx=0.811, yy=(b.xh + 1) / b.cap)
    return b.finish(ch, out, pivot=315)


def _interrobang(ch, b):
    t, v = min(b.h, 131), min(b.v / b.scale, 140)
    arm = min(v, 116)
    d = 20 + 0.921 * v
    top, lip, u = 735, 489, 525
    m = -4
    a, x = m - 0.45 * v, m + 0.45 * v
    l, r = -209 + arm, 209 - arm
    fine = max(0, (83 - v) / 55)
    y = 189 + v * 0.287
    # The exclamation stroke rises past the crown. The left arm curls
    # down beside it, leaving the hook distinct even at heavy grades.
    out = [
        path(
            (-209, lip),
            (-209, 637, -148, top - 15, a, top - 6),
            (a, top + 44),
            (x, top + 44),
            (x, top - 5),
            (158, top - 14, 209, 650, 209, u),
            (209, 346, m + 0.416 * v, 361, m + 0.416 * v, y),
            (m - 0.398 * v, y),
            (a, top - t - 8),
            (mix(a, l, 0.68), top - t - 21, l, lip + 142 - 0.765 * t, l, lip),
        ),
        path(
            (x, top - t - 7),
            (mix(x, r, 0.636 + 0.11 * fine), top - t - 18, r, 643 - 0.785 * t, r, u),
            (
                r,
                392 + 0.56 * t,
                mix(x, r, 0.451),
                352 + 0.93 * t + 9 * fine,
                x,
                337 + 0.531 * t - 49 * fine,
            ),
            hole=True,
        ),
        rect(m - d / 2, 0, m + d / 2, d),
    ]
    if ch == '⸘':
        out = transform(out, xx=-1, yy=-1, y=729)
    return b.finish(ch, out, pivot=368)


def _tironian(ch, b):
    y = 729 if ch == '⹒' else b.xh / b.sy
    t, v = b.pen(27, 132), b.pen(28, 166)
    x = 240
    z = -96 if ch == '⹒' else -112
    return [
        path(
            (-x, y),
            (x, y),
            (x, y - 0.812 * t),
            (z + 0.515 * v, 0),
            (z - 0.564 * v, 0),
            (x - 1.166 * v, y - t),
            (-x, y - t),
        )
    ]


def _quill(ch, b):
    t = b.pen(29, 128)
    h = b.pen(24, 107)
    l, r = -107, 124
    x = l + t
    q = 280
    out = [
        path(
            (l, -154),
            (l, 714),
            (r, 714),
            (r, 714 - h),
            (x, 714 - h),
            (x, q + h / 2),
            (r, q + h / 2),
            (r, q - h / 2),
            (x, q - h / 2),
            (x, -154 + h),
            (r, -154 + h),
            (r, -154),
        )
    ]
    return transform(out, xx=-1 if ch == '⁆' else 1)


def draw(ch, b):
    if ch in '′″‴‵‶‷⁗':
        return _prime(ch, b)
    if ch in '‗‾⸺⸻':
        return _rule(ch, b)
    if ch in '‽⸘':
        return _interrobang(ch, b)
    if ch in '‼⁇⁈⁉' or ch == '‼.sc':
        return _pair(ch, b)
    if ch in '‿⁀⁐⁔':
        cs = _tie(ch, b)
    elif ch in '‸⁁':
        cs = _caret(ch, b)
    elif ch in '⁊⹒':
        cs = _tironian(ch, b)
    elif ch in '⁅⁆':
        cs = _quill(ch, b)
    elif ch == '⁓':
        t = b.pen(24, 114)
        cs = transform([wave(850, 103 + t, t)], y=294)
    elif ch == '⁏':
        cs = fit(transform(b.text(';'), xx=-1), -b.pen(28, 89), -141, b.pen(28, 89), b.xh)
    else:
        cs = fit(transform(b.text('¶'), xx=-1), -259, -155, 259, 736)
    return b.finish(ch, cs)
