"""Patterns of points, asterisms, and marked bullets."""

from math import cos, pi, sin

from drawing import bar, path, rect, transform
from pictorial_layout import disk
from supplements_layout import fit


CELLS = (
    ("※", 865),
    ("⁖", 531),
    ("⁘⁙⸪⸫⸬⸭", 842),
    ("⁛", 672),
    ("⁜", 811),
    ("⁚⁝⁞⸽", 277),
    ("⁎⁑", 421),
    ("⁂", 1128),
    ("⁕", 596),
    ("‣", 381),
    ("⁃", 333),
    ("⁌⁍", 642),
    ("⁒", 526),
)


def _dots(ch, b):
    # The widest four-point arrangement can also take a fifth central
    # point. The narrower lozenge distributes the same mass vertically.
    r = b.pen(36, 89)
    q = 368 - r
    p = q - 0.9
    out = []
    m = 357
    if ch in '⁚⁝⁞⸽':
        n = {'⁚': 2, '⁝': 3, '⁞': 4, '⸽': 6}[ch]
        if n == 6:
            m, q = 338, 548 - r
        if n >= 4:
            r = b.pen(35, 76)
        at = [(0, q * (1 - 2 * i / (n - 1))) for i in range(n)]
    elif ch == '⁖':
        u = 207 - 0.705 * r
        at = [(u, q), (u, -q), (-u, 0)]
    elif ch in '⁘⁛⸭':
        if ch == '⁛':
            p = 275 - r
        at = [(0, q), (-p, 0), (p, 0), (0, -q)]
        if ch == '⸭':
            at += [(0, 0)]
    elif ch in '⁙⸬':
        at = [(x, y) for x in (-p, p) for y in (-q, q)]
        if ch == '⁙':
            at += [(0, 0)]
    elif ch in '⸪⸫':
        y = q if ch == '⸪' else -q
        at = [(-p, y), (p, y), (0, -y)]
    elif ch == '⁜':
        d = b.pen(25, 126)
        out = [rect(-361, m - d / 2, 361, m + d / 2), rect(-d / 2, m - 376, d / 2, m + 376)]
        at = [(x, y) for x in (-226, 226) for y in (-226, 226)]
    else:
        d = b.pen(21, 101)
        out = [bar(-343, m - s * 343, 343, m + s * 343, d) for s in (-1, 1)]
        at = [(0, q), (-q, 0), (q, 0), (0, -q)]
    out.extend(disk(x, m + y, r) for x, y in at)
    return out


def _stars(ch, b):
    if ch == '⁕':
        t = b.pen(22, 109)
        out = []
        for i in range(4):
            x, y = 254 * cos(i * pi / 4), 254 * sin(i * pi / 4)
            out.append(bar(-x, 252 - y, x, 252 + y, t))
        return out
    # The five-ray asterisks have the same upright arm as the text mark.
    cs = b.text('*')
    if ch == '⁂':
        return (
            fit(cs, -214, 356, 214, 758)
            + fit(cs, -501, -120, -73, 282)
            + fit(cs, 73, -120, 501, 282)
        )
    out = fit(cs, -151, -69, 151, 219)
    if ch == '⁑':
        out += fit(cs, -151, 441, 151, 729)
    return out


def _bullet(ch, b):
    if ch == '‣':
        a = b.pen(109, 151)
        return [path((-a + 14, 367 - 1.11 * a), (-a + 14, 367 + 1.11 * a), (a + 14, 367))]
    if ch == '⁃':
        h = b.pen(27, 152)
        return [rect(-122, 271 - h / 2, 122, 271 + h / 2)]
    # Retain the rectangular window at the straight end of the bullet.
    t = b.pen(35, 86)
    a = b.pen(229, 274)
    y = 287
    k = a - t
    l = 61 + 0.62 * t
    out = [
        path(
            (a, y - a),
            (a, y + a),
            (-0.13 * a, y + a),
            (-0.735 * a, y + a, -a, y + 0.73 * a, -a, y),
            (-a, y - 0.73 * a, -0.735 * a, y - a, -0.13 * a, y - a),
        ),
        path((l, y - k), (l, y + k), (k, y + k), (k, y - k), hole=True),
    ]
    return transform(out, xx=-1 if ch == '⁍' else 1)


def _discount(b):
    v = b.pen(30, 147)
    r = b.pen(44, 99)
    x = 172
    return [
        path((-x - v / 2, 0), (-x + v / 2, 0), (x + v / 2, 718), (x - v / 2, 718)),
        disk(-139, 726 - r, r),
        disk(139, r - 7, r),
    ]


def draw(ch, b):
    if ch in '⁎⁑⁂⁕':
        cs = _stars(ch, b)
    elif ch in '‣⁃⁌⁍':
        cs = _bullet(ch, b)
    elif ch == '⁒':
        cs = _discount(b)
    else:
        cs = _dots(ch, b)
    return b.finish(ch, cs, slant=0.157 if ch in '⁎⁑⁂‣⁃' else 0)
