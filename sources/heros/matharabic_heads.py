"""Arabic mathematical heads, returning diagonal strokes and ascenders."""

from fontTools.misc.bezierTools import splitCubic

from matharabic import reverse
from matharabic_bowls import _bowl_start, _loop_width, left, loop


def reh(p):
    t = 493 + p.lift
    if p.looped:
        v, h = p.v, p.h
        c = 339 + 0.91 * p.growth
        w = c + 196
        b = -69 - 0.47 * (h - 73)
        u = 224 + 0.64 * (h - 73)
        m = 88
        x = 0.47 * c
        l = c - 0.74 * v
        p.cut(
            (l, m),
            (l - 0.27 * (l - x), m - 0.59 * (m - b - h), x + 0.47 * (l - x), b + h, x, b + h),
            (x - 0.60 * (x - v), b + h, v, m - 0.55 * (m - b - h), v, m),
            (v, m + 0.57 * (u - h - m), x - 0.52 * (x - v), u - h, x, u - h),
            (x + 0.37 * (l - x), u - h, l - 0.25 * (l - x), m + 0.46 * (u - h - m), l, m),
        )
        r = c + 0.85 * v
        p.out(
            (r - 35, t),
            (r, t - 127, r + 33, m + 0.79 * h + 89, r, m + 0.05 * h),
            (r + 28, m - 18, w - 21, b + 74, w, b + 31),
            (w - 0.86 * v, b + 31 - 0.47 * h),
            (w - 0.86 * v - 21, b + 74 - 0.57 * h, c + 32, m - 0.77 * h - 29, c, m - 0.77 * h),
            (c - 0.22 * (c - x), b + 11, x + 67, b, x, b),
            (0.36 * x, b, 0, m - 0.63 * (m - b), 0, m),
            (0, m + 0.61 * (u - m), 0.40 * x, u, x, u),
            (x + 0.41 * (c - x), u, c - 0.28 * (c - x), m + 0.83 * h + 35, c, m + 0.83 * h),
            (r - v + 23, m + 0.85 * h + 93, r - v - 4, t - 122, r - v - 36, t - 0.24 * v),
        )
        mark = c + 0.22 * v - 22
    else:
        w = 418 if p.double else 337
        v, h = (p.d, p.b) if p.double else (p.v, p.h)
        m, b = 261, -91
        outer = [
            (w - 76, t),
            (w - 30, t - 82, w, m + 78, w, m),
            (w, m - 0.52 * (m - b), 0.69 * w, b + 71, 0.35 * v, b),
        ]
        inner = [
            (w - 76 - 0.90 * v, t - 0.42 * v),
            (w - v - 26, t - 0.42 * v - 67, w - v, m + 64, w - v, m),
            (w - v, m - 0.51 * (m - b - h), 0.63 * (w - v), b + h + 58, 0, b + h),
        ]
        p.out(*outer, *reverse(inner))
        p.inline(outer, inner, p.r / (t - m), 0.0023 * p.r)
        mark = w - 103 - 0.51 * v
    p.frame(w, 45, 50)
    if p.base == 6:
        p.dots(mark, t + 53 + 0.50 * p.diam)


def _small_dal(v, h, x, y, w, t):
    """The compact folded dal. The inner sign of kaf echoes its reversal."""
    l = x + 0.24 * w
    r = x + w
    a = y + 0.33 * (t - y)
    b = y + 0.68 * (t - y)
    return [
        (r - 0.76 * v, t),
        (r - 0.76 * v - 0.45 * (r - l - 0.76 * v), t - 0.24 * (t - b), l, b + 0.60 * (t - b), l, b),
        (l, b - 0.46 * (b - a), r - v, a + 0.40 * (b - a), r - v, a),
        (r - v, a - 0.52 * (a - y - h), x + 0.57 * (w - v), y + h + 0.13 * (a - y - h), x, y + h),
        (x + 0.22 * v, y),
        (x + 0.59 * w, y + 0.10 * (a - y), r, a - 0.62 * (a - y), r, a),
        (r, a + 0.49 * (b - a), l + v, b - 0.36 * (b - a), l + v, b),
        (
            l + v,
            b + 0.55 * (t - b - 0.93 * h),
            r - 0.34 * v - 0.41 * (r - l - 1.34 * v),
            t - 0.93 * h - 0.22 * (t - b - h),
            r - 0.34 * v,
            t - 0.93 * h,
        ),
    ]


def dal(p):
    v, h = p.v, p.h
    if p.base == 3 and not (p.double or p.looped):
        w = 383
        p.frame(w, 50, 51)
        p.out(*_small_dal(v, h, 0, -42, w, 506 + p.lift))
        return
    if p.double:
        v, h = p.d, p.b
    b = -12
    t = 491 + p.lift
    x = _loop_width(p) if p.looped else 177
    w = x + 262 + (42 if p.double else 0)
    m = b + 159 + 0.56 * (h - 73)
    outer = [
        (w - 158, t),
        (w - 60, t - 114, w, m + 91, w, m),
        (w, b + 0.31 * (m - b), x + 0.70 * (w - x), b, x, b),
    ]
    inner = [
        (w - 158 - 0.84 * v, t - 0.53 * v),
        (w - v - 43, t - 0.53 * v - 110, w - v, m + 72, w - v, m),
        (w - v, b + h + 0.34 * (m - b - h), x + 0.70 * (w - v - x), b + h, x, b + h),
    ]
    if p.looped:
        p.out(*outer, *loop(p, b)[1:], *reverse(inner)[1:])
    else:
        outer.append((x - 63, b, 53, b + 15, 0, b + 46))
        inner.append(
            (
                x - 0.30 * (x - 0.42 * v),
                b + h,
                0.42 * v + 0.31 * (x - 0.42 * v),
                b + h + 14,
                0.42 * v,
                b + h + 42,
            )
        )
        p.out(*outer, *reverse(inner))
        p.inline(outer, inner, 0.0030 * p.r, 0.0052 * p.r)
    p.frame(w, 42, 51)
    if p.base == 24:
        p.dots(w - 201 - 0.47 * v, t + 49 + 0.5 * p.diam)


def _foot(p, b):
    """The small crossing below the upright in looped alef and meem."""
    h, v = p.h, p.v
    c = 113 + 0.64 * p.growth
    x = 227 + 1.13 * p.growth
    w = x + 123 + 0.59 * p.growth
    t = b + 244 + 1.50 * (h - 73)
    m = (t + b) / 2
    j = c + 0.75 * v
    r = w - 0.88 * v
    ink = 0.88 * h
    p.cut(
        (j, m),
        (j + 0.35 * (x - j), m + 0.59 * (t - ink - m), x - 0.36 * (x - j), t - ink, x, t - ink),
        (x + 0.60 * (r - x), t - ink, r, m + 0.54 * (t - ink - m), r, m),
        (r, m - 0.56 * (m - b - ink), x + 0.57 * (r - x), b + ink, x, b + ink),
        (x - 0.52 * (x - j), b + ink, j + 0.26 * (x - j), m - 0.57 * (m - b - ink), j, m),
    )
    return [
        (c - 0.53 * v, m + 0.36 * h),
        (0.69 * (c - 0.53 * v), m - 0.05 * h, 0.27 * (c - 0.53 * v), b + 43, 0, b + 4),
        (0.77 * v, b + 4 - 0.41 * h),
        (
            0.77 * v + 0.23 * (c - 0.72 * v),
            b + 41 - 0.39 * h,
            c + 0.05 * v - 0.29 * (c - 0.72 * v),
            m - 0.68 * h - 19,
            c + 0.05 * v,
            m - 0.62 * h,
        ),
        (c + 0.27 * v, b + 11, x - 0.52 * (x - c), b, x, b),
        (x + 0.59 * (w - x), b, w, m - 0.61 * (m - b), w, m),
        (w, m + 0.60 * (t - m), x + 0.60 * (w - x), t, x, t),
        (x - 0.43 * (x - c), t, c + 0.73 * v, m + 0.91 * h + 5, c + 0.46 * v, m + 0.66 * h),
    ]


def alef(p):
    v, h = p.v, p.h
    t = p.height
    if p.looped:
        end = _foot(p, -26)
        w = end[5][4]
        x = end[0][0]
        p.out(
            *end,
            (x + v - 6, end[-1][-1] + 96, x + v - 11, t - 151, x + v - 20, t),
            (x - 20, t - 12),
            (x - 11, t - 194, x - 6, end[0][-1] + 53, *end[0]),
        )
        p.frame(w, 45, 50)
    else:
        # Draw the top flick around the stem as a short, flattened nib.
        x = 33
        size = 0.64 + 0.0031 * h
        w = x + 1.44 * v + 28
        p.frame(x + 1.44 * (78 + p.growth) + 28, 43, 40)
        p.out(
            (x + 15, 0),
            (x + 8, t - 245 * size),
            (4, t - 258 * size),
            (0, t - 221 * size),
            (x + 7, t - 205 * size),
            (x, t - 7),
            (x + 0.92 * v, t),
            (x + v + 35 * size, t - 74 * size, w, t - 104 * size, w, t - 143 * size),
            (w, t - 182 * size, x + v + 51 * size, t - 203 * size, x + v + 7, t - 221 * size),
            (x + v + 15, 0),
        )


def kaf_lam(p):
    v, h = p.v, p.h
    b = -9
    t = p.height
    if not p.short:
        x = 369
        w = 803 + 0.51 * p.growth
        p.frame(w, 51, 65)
        m = b + 191 + 0.57 * (h - 73)
        p.out(
            (w - 23, t),
            (w, m),
            (w + 6, b + 0.27 * (m - b), w - 102, b, x, b),
            *left(p, x, b, 346 + p.lift)[1:],
            (w - v - 90, b + h, w - v + 3, b + h + 0.23 * (m - b - h), w - v, m),
            (w - 23 - v, t - 11),
        )
        p.out(
            *_small_dal(
                0.76 * v, 0.71 * h, 284, 217 + 0.27 * (h - 73), 263 + 0.27 * p.growth, 569 + p.lift
            )
        )
        return
    x = _bowl_start(p, 0)
    if p.base == 11:
        w = x + 222 + 0.38 * p.growth
        m = b + 169 + 0.44 * (h - 73)
        p.out(
            (w - 17, t),
            (w, m),
            (w + 4, b + 41, w - 64, b, x, b),
            *left(p, x, b)[1:],
            (w - v - 48, b + h, w - v + 3, b + h + 39, w - v, m),
            (w - v - 17, t - 10),
        )
    else:
        w = x + 359 + 0.54 * p.growth
        l = x - 98 if p.initial else x + 15
        t = 714
        u = 444
        m = b + 171 + 0.47 * (h - 73)
        p.out(
            (w, t - 0.87 * h),
            (
                w - 0.35 * (w - l - v),
                t - 0.87 * h - 0.24 * (t - u - h),
                l + v + 0.19 * (w - l - v),
                u + 0.31 * (t - u - h),
                l + v,
                u + 3,
            ),
            (l + v + 0.46 * (w - l - v), u - 0.36 * (u - m), w - 37, m + 0.62 * (u - m), w - 37, m),
            (w - 37, b + 32, x + 0.66 * (w - x), b, x, b),
            *left(p, x, b)[1:],
            (x + 0.61 * (w - x - v), b + h, w - v - 37, b + h + 22, w - v - 37, m),
            (
                w - v - 37,
                m + 0.55 * (u - m),
                l + 0.47 * (w - l - v),
                u - 0.42 * (u - m),
                l,
                u - 0.48 * h,
            ),
            (
                l + 0.16 * (w - l),
                u + 0.38 * (t - u),
                w - 0.42 * v - 0.35 * (w - l),
                t - 0.24 * (t - u),
                w - 0.42 * v,
                t,
            ),
        )
    p.frame(w, 62 if p.stretched else 40, 60 if p.base == 11 else 47)


def _initial_meem(p):
    x = _bowl_start(p, 0)
    w = x + 527 + 0.92 * p.growth
    p.frame(w, 60 if p.stretched else 40, 50)
    b = -9
    h, v = p.h, p.v
    t = 372 + p.lift + 1.13 * (h - 73)
    m = b + 0.45 * (t - b)
    c = w - 176 - 0.41 * p.growth
    j = x + 125 + 0.54 * (v - 78)
    l = j + 0.50 * v
    z = b + 0.84 * h
    d = 0.91 * h
    p.cut(
        (l, b + 1.53 * h),
        (
            l + 0.39 * (c - l),
            t - d - 0.28 * (t - d - b - 1.53 * h),
            c - 0.43 * (c - l),
            t - d,
            c,
            t - d,
        ),
        (c + 0.59 * (w - v - c), t - d, w - v, m + 0.55 * (t - m - d), w - v, m),
        (w - v, m - 0.68 * (m - b - d), c + 0.73 * (w - v - c), b + d, c, b + d),
        (c - 0.36 * (c - l), b + d, l + 0.37 * (c - l), b + 1.09 * h, l, b + 1.53 * h),
    )
    p.out(
        *left(p, x, b),
        (x + 0.43 * (c - x), b + h, x + 0.48 * (c - x), t, c, t),
        (c + 0.61 * (w - c), t, w, m + 0.55 * (t - m), w, m),
        (w, m - 0.64 * (m - b), c + 0.72 * (w - c), b, c, b),
        (c - 0.40 * (c - j), b, j + 0.41 * (c - j), b + 0.30 * h, j, z),
        (j - 26, b + 0.30 * h, x + 64, b, x, b),
    )


def meem(p):
    if p.short:
        _initial_meem(p)
        return
    v, h = p.v, p.h
    post = p.d if p.double else v
    w = 448 + 0.63 * p.growth + (79 if p.double else 0)
    p.frame(w, 49, 51)
    t = 552 + p.lift + 0.83 * (h - 73)
    x = 0.54 * w
    y = 281 + 0.86 * (h - 73)
    j = w - 0.27 * v
    m = 98 + 0.65 * (h - 73)
    u = t - 162
    if p.looped:
        end = _foot(p, -249)
        a, b = end[0]
        c, d = end[-1][-2:]
        outer = [end[0], (a - 22, b + 0.30 * (m - b), 21, b + 0.63 * (m - b), 21, m)]
        inner = [(c, d), (c - 18, d + 0.32 * (m - d), 21 + v, d + 0.65 * (m - d), 21 + v, m)]
    else:
        end = []
        outer = [(66, -224), (26, -98, 0, 3, 0, m)]
        inner = [
            (66 + 0.96 * post, -224 + 0.27 * post),
            (post + 23, -85 + 0.26 * post, post, 7, post, m),
        ]
    a = outer[-1][-2]
    outer.append((a, m + 0.64 * (y - m), a + 0.34 * (x - a), y, x, y))
    inner.append((a + post, m + 0.69 * (y - m - h), x - 0.63 * (x - a - post), y - h, x, y - h))
    if p.double:
        p.inline(outer, inner, 0.0030 * p.r, 0.18, fade_end=True)
    p.out(
        *outer,
        (x + 0.29 * (w - v - x), y, w - v - 0.28 * (w - v - x), y - 5, w - v, y - 15),
        (w - v, y + 0.67 * (t - h - y), x + 0.71 * (w - v - x), t - h, x, t - h),
        (
            x - 0.52 * (x - 49 - 0.87 * v),
            t - h,
            49 + 0.87 * v + 0.21 * (x - 49 - 0.87 * v),
            u - 0.36 * v + 0.62 * (t - h - u + 0.36 * v),
            49 + 0.87 * v,
            u - 0.36 * v,
        ),
        (49, u),
        (49 + 0.21 * (x - 49), u + 107, x - 0.51 * (x - 49), t, x, t),
        (x + 0.65 * (w - x), t, w, y + 0.65 * (t - y), w, y),
        (w, y - 0.49 * h, j + 0.20 * v, y - 0.84 * h, j - 0.09 * v, y - h - 19),
        (j - 0.31 * v - 0.17 * (j - x), y - h - 8, x + 0.39 * (j - x), y - h, x, y - h),
        *reverse(inner)[1:],
        *(reverse(end)[1:] if end else ()),
    )


def heh(p):
    """Two crossed eyes. The looped form carries a third at the exit."""
    v, h = p.v, p.h
    x = _bowl_start(p, 0)
    c = x + 183 + 0.51 * p.growth
    a = 161 + 0.47 * p.growth
    r = c + a
    w = r + 181 + 0.81 * p.growth
    p.frame(w, 60 if p.stretched else 40, 49)
    b = -9
    m = 216 + 0.73 * (h - 73)
    t = 414 + p.lift + 1.15 * (h - 73)
    u = t + 52 + 0.74 * h
    d = 146 + 0.77 * (h - 73)
    z = b + 1.49 * h
    gap = a - 0.91 * v
    p.cut(
        (c, z),
        (c - 0.62 * gap, z + 0.47 * gap, c - gap, m - 0.45 * (m - z), c - gap, m),
        (c - gap, m + 0.57 * (t - h - m), c - 0.56 * gap, t - h, c, t - h),
        (c + 0.56 * gap, t - h, c + gap, m + 0.57 * (t - h - m), c + gap, m),
        (c + gap, m - 0.45 * (m - z), c + 0.62 * gap, z + 0.47 * gap, c, z),
    )
    s = r - 0.038 * a
    q = c + 0.76 * v
    e = r + 0.11 * (w - r)
    j = m + 0.62 * (t - h - m)
    p.cut(
        (q, b + 1.12 * h),
        (
            r - 0.39 * (r - q),
            b + 1.12 * h + 0.39 * (m - b - 1.12 * h),
            r,
            m - 0.44 * (m - b - 1.12 * h),
            r,
            m,
        ),
        (r, m + 0.46 * (j - m), r - 0.14 * (r - s), j - 0.25 * (j - m), s, j),
        (s + 0.38 * (w - v - s), j - 0.27 * (j - d), w - v, d + 0.48 * (j - d), w - v, d),
        (w - v, d - 0.64 * (d - b - h), e + 0.65 * (w - v - e), b + h, e, b + h),
        (e - 0.31 * (e - q), b + h, q + 0.34 * (e - q), b + 1.03 * h, q, b + 1.12 * h),
    )
    p.out(
        *left(p, x, b),
        (x + 0.32 * (c - x), b + h, c - 0.98 * v, b + 1.07 * h, c - 0.76 * v, b + 1.19 * h),
        (
            c - a + 0.39 * (a - 0.76 * v),
            b + 1.19 * h + 0.39 * (m - b - 1.19 * h),
            c - a,
            m - 0.44 * (m - b - 1.19 * h),
            c - a,
            m,
        ),
        (c - a, m + 0.51 * (t - m), c - 0.59 * a, t - 9, c - 0.25 * v, t),
        (c - 90, u - 0.81 * h),
        (c - 90 + 0.54 * v, u),
        (c + 61, u - 114, w, d + 0.53 * (u - d), w, d),
        (w, d - 0.66 * (d - b), e + 0.61 * (w - e), b, e, b),
        (e - 0.36 * (e - c), b, c + 0.45 * (e - c), b + 0.08 * h, c, b + 0.40 * h),
        (c - 0.36 * (c - x), b + 0.09 * h, x + 0.36 * (c - x), b, x, b),
    )


def _crest(p, l, c, r, t, z):
    """The upper wave and short cut at the beak of jeem."""
    h, v = p.h, p.v
    q = r - 1.74 * v
    return [
        (q, z + 0.59 * h),
        (c + 0.57 * (q - c), z + 0.85 * h, c + 0.48 * (q - c), t - h, c, t - h),
        (c - 0.34 * (c - l), t - h, l + 0.28 * (c - l), t - h - 6, l + 0.18 * v, t - h - 17),
        (l, t - 16),
        (l + 0.30 * (c - l), t - 5, c - 0.36 * (c - l), t, c, t),
        (c + 0.44 * (r - c), t, r - 0.42 * (r - c), z + h, r, z + h),
        (r, z),
    ]


def _initial_jeem(p):
    x = _bowl_start(p, 0)
    w = x + 496 + 0.66 * p.growth
    p.frame(w, 60 if p.stretched else 40, 45)
    l = x - 28 if p.initial else x + 31
    b = -9
    h = p.h
    c = l + 131
    t = 372 + p.lift + 0.94 * (h - 73)
    z = 163 + 0.34 * (h - 73)
    crest = _crest(p, l, c, w, t, z)
    q, d = crest[0]
    p.out(
        *left(p, x, b),
        (x + 0.43 * (q - x), b + h, q - 0.32 * (q - x), d - 0.08 * (d - b - h), q, d),
        *crest[1:],
        (w - 0.28 * (w - x), z, x + 0.43 * (w - x), b, x, b),
    )
    if p.base == 2:
        p.dots(x + 181, b - 55 - 0.5 * p.diam)
    elif p.base == 23:
        p.dots(c + 26, t + 53 + 0.5 * p.diam)


def _upper_ain(p, l, c, q, t, sweep):
    """Let the two sides of the head meet the same rising pen stroke."""
    h, v = p.h, p.v
    (_, a1, a2, (q, z)), _ = splitCubic(*sweep, q, False)
    _, ((u, y), b1, b2, end) = splitCubic(*sweep, q + 1.23 * v, False)
    m = z + 0.44 * (t - z)
    return [
        sweep[0],
        a1 + a2 + (q, z),
        (q - 0.62 * (q - l), z + 0.19 * (m - z), l, m - 0.54 * (m - z), l, m),
        (l, m + 0.59 * (t - m), c - 0.56 * (c - l), t, c, t),
        (c + 47, t, c + 89, t - 4, c + 133, t - 19),
        (c + 133 - 0.26 * v, t - h - 18),
        (c + 83 - 0.21 * v, t - h - 5, c + 39, t - h, c, t - h),
        (c - 0.56 * (c - l - v), t - h, l + v, m + 0.60 * (t - h - m), l + v, m),
        (l + v, m - 0.54 * (m - y), u - 0.62 * (u - l - v), y + 0.19 * (m - y), u, y),
        b1 + b2 + end,
    ]


def _initial_ain(p):
    x = _bowl_start(p, 0)
    b = -7
    h, v = p.h, p.v
    l = x + 34
    c = l + 202 + 0.26 * p.growth
    w = x + 482 + 0.71 * p.growth
    t = 457 + p.lift + 0.86 * (h - 73)
    q = x + 135
    p.frame(w, 60 if p.stretched else 40, 39)
    sweep = [
        (x, b + h),
        (x + 0.47 * (w - x), b + h),
        (w - 153 - 0.28 * v, b + h + 41),
        (w - 0.28 * v, b + h + 107),
    ]
    head = _upper_ain(p, l, c, q, t, sweep)
    p.out(*left(p, x, b), *head[1:], (w, b + 107), (w - 153, b + 41, x + 0.47 * (w - x), b, x, b))
    if p.base == 27:
        p.dots(c, t + 49 + 0.50 * p.diam)


def _end(p, x, w, b):
    """The letter opens on the right, with a choice of three terminals."""
    v, h = p.v, p.h
    if p.looped:
        return loop(p, b, w, -1)
    if p.tailed:
        q = w - 154
        return [
            (x, b),
            (x + 0.30 * (q - x), b, q - 0.32 * (q - x), b + 9, q, b + 25),
            (w - 0.78 * v, b - 111),
            (w, b - 111 + 0.60 * h),
            (q + 0.25 * v, b + 25 + 1.21 * h),
            (q - 0.29 * (q - x), b + h + 15, x + 0.35 * (q - x), b + h, x, b + h),
        ]
    return [
        (x, b),
        (x + 0.40 * (w - x), b, w - 78, b + 17, w, b + 49),
        (w - 0.35 * v, b + h + 45),
        (w - 0.35 * v - 73, b + h + 16, x + 0.36 * (w - x), b + h, x, b + h),
    ]


def jeem_ain(p):
    ain = p.base in (15, 27)
    if p.short:
        if ain:
            _initial_ain(p)
        else:
            _initial_jeem(p)
        return
    h, v = p.h, p.v
    post = p.d if p.double else v
    x = 349 + 0.39 * p.growth + (66 if p.double else 0)
    if p.looped:
        x += 51
    w = x + (_loop_width(p) if p.looped else 351 if p.tailed else 266)
    p.frame(w, 51, 35 if p.tailed else 46)
    b = -116
    m = 128 + 0.21 * (h - 73)
    if ain:
        t = 733 + 0.34 * (h - 73) + 0.21 * p.lift
        c = 260 + 0.25 * p.growth
        r = 431 + 0.61 * p.growth + (55 if p.double else 0)
        q = 177 + 0.20 * p.growth
        a = r - 0.23 * v
        z = 462 + 0.13 * (h - 73)
        y = z - h
        sweep = [(0, m), (0, m + 0.55 * (z - m)), (0.44 * a, z - 0.13 * (z - m)), (a, z)]
        head = _upper_ain(p, 46, c, q, t, sweep)
        outer = [(a, z), sweep[2] + sweep[1] + (0, m)]
    else:
        t = 705 + 0.71 * (h - 73) + 0.35 * p.lift
        r = x + 231
        c = 155 + 0.15 * p.growth
        y = 528 - 0.46 * (h - 73)
        head = _crest(p, 27, c, r, t, y)
        q, z = head[0]
        outer = [(q, z), (0.44 * q, z - 0.13 * (z - m), 0, m + 0.55 * (z - m), 0, m)]
    outer.append((0, b + 0.30 * (m - b), 0.36 * x, b, x, b))
    inner = [
        (r, y),
        (post + 0.44 * (r - post), y - 0.13 * (y - m), post, m + 0.55 * (y - m), post, m),
        (post, b + h + 0.31 * (m - b - h), x - 0.66 * (x - post), b + h, x, b + h),
    ]
    # On ain the short part of the outer sweep remains in the head.
    begin = [(0, m), outer[-1]] if ain else outer
    p.out(*begin, *_end(p, x, w, b)[1:], *reverse(inner)[1:], *reverse(head)[0 if ain else 1 :])
    if p.double:
        p.inline(outer, inner, 0.21 if ain else 0.15, 0.20, fade_start=True, fade_end=True)
    if p.base == 2:
        reach = x + (61 if p.looped else 209)
        p.dots(post + 0.49 * (reach - post), 205)
    elif p.base in (23, 27):
        p.dots(c + 6, t + 48 + 0.50 * p.diam)


def head(p):
    c = p.base
    if c in (3, 24):
        dal(p)
    elif c in (6, 19):
        reh(p)
    elif c == 0:
        alef(p)
    elif c in (10, 11):
        kaf_lam(p)
    elif c == 12:
        meem(p)
    elif c == 4:
        heh(p)
    elif c in (2, 7, 15, 23, 27):
        jeem_ain(p)
    else:
        raise ValueError(f'No Arabic math head for {p.glyph.name!r}')
