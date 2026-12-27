"""Arabic mathematical bowls, their left terminals and returning strokes."""

from fontTools.misc.bezierTools import splitCubic, splitCubicAtT

from matharabic import reverse


def _loop_width(p):
    return 402 + 0.78 * p.growth


def loop(p, b, origin=0, direction=1):
    """Looped stroke crossing at the lower left. Reverse for jeem and ain."""
    v, h = p.v, p.h
    x = _loop_width(p)
    c = 181 + 0.39 * p.growth
    r = 2 * c - 36
    t = b + 361 + 0.85 * (h - 73)
    m = b + 202 + 0.78 * (h - 73)

    def place(*nodes):
        return [
            tuple(origin + direction * u if i % 2 == 0 else u for i, u in enumerate(row))
            for row in nodes
        ]

    # The crossing has four independently placed corners. At high weight
    # the loop expands and the inner crown sheds a little weight.
    a = c - 36
    u = a - 0.87 * v
    z = b + 1.33 * h
    d = t - 0.85 * h - m
    e = a - 0.78 * v
    p.cut(
        *place(
            (c, z),
            (c - 0.62 * u, z + 0.45 * u, c - u, m - 0.55 * (m - z), c - u, m),
            (c - u, m + 0.57 * d, c - 0.58 * u, t - 0.85 * h, c, t - 0.85 * h),
            (c + 0.58 * u, t - 0.85 * h, c + u, m + 0.55 * d, c + u, m),
            (c + u, m - 0.43 * (m - z), c + 0.51 * u, z + 0.47 * u, c, z),
        )
    )
    return place(
        (x, b),
        (x - 65, b, c + 0.58 * v, b + 0.025 * h, c, b + 0.25 * h),
        (c - 0.24 * a, b + 0.25 * h - 0.19 * a, 0.43 * v + 71, b - 49, 0.43 * v, b - 80),
        (0, b - 80 + 0.87 * h),
        (56, b - 51 + 0.85 * h, 36 + 0.74 * e, b + 0.74 * h - 0.22 * e, 36 + e, b + 0.74 * h),
        (36 + 0.39 * e, b + 0.74 * h + 0.46 * e, 36, m - 0.55 * (m - b - 0.74 * h), 36, m),
        (36, m + 0.57 * (t - m), c - 0.58 * a, t, c, t),
        (c + 0.58 * a, t, r, m + 0.55 * (t - m), r, m),
        (r, m - 0.43 * (m - b - h), r - 0.49 * e, b + 1.12 * h + 0.45 * e, r - e, b + 1.12 * h),
        (c + v, b + h, x - 56, b + h, x, b + h),
    )


def bow(p, x, b, v, h, top):
    """Bowl from the low horizontal tangents up to the open terminal."""
    m = b + 0.53 * (top - b) + 0.21 * (h - 73)
    a = min(55, 0.141 * (top - b))
    outside = [
        (x, b),
        (0.30 * x, b, 0, m - 0.44 * (top - b), 0, m),
        (0, m + 57, 0.41 * a, top - 47, a, top),
    ]
    inside = [
        (x, b + h),
        (v + 0.28 * (x - v), b + h, v, m - 0.67 * (m - b - h), v, m),
        (v, m + 47, v + 0.32 * a, top - 0.32 * v - 41, 0.96 * v + a, top - 0.32 * v),
    ]
    return outside, inside


def left(p, x, b, top=323):
    """The return to the left of the head, traversed from below."""
    v, h = p.v, p.h
    if p.initial:
        return [
            (x, b),
            (0.64 * x, b, 65, b + 6, 0, b + 21),
            (0.24 * v, b + h + 20),
            (0.36 * x, b + h + 4, 0.64 * x, b + h, x, b + h),
        ]
    if p.stretched:
        a = p.height
        m = b + 176 + 0.60 * (h - 73)
        return [
            (x, b),
            (74, b, 16, b + 26, 13, m),
            (0, a - 10),
            (v, a),
            (v + 12, m + 8),
            (v + 14, b + h + 23, v + 55, b + h, x, b + h),
        ]
    if p.looped:
        return loop(p, b)
    if p.tailed:
        l = 161
        m = b + 0.50 * (top - b) + 0.13 * (h - 73)
        return [
            (x, b),
            (l + 72, b, l, m - 114, l, m),
            (l, m + 42, l + 7, top - h - 28, l + 20, top - h),
            (0.24 * v, top - h - 58),
            (0, top - 56),
            (l + 22, top + 8),
            (l + 35 + 0.88 * v, top - 0.29 * v),
            (l + 15 + v, top - 0.29 * v - 51, l + v, m + 55, l + v, m),
            (l + v, m - 87, l + v + 35, b + h, x, b + h),
        ]
    a, d = bow(p, x, b, v, h, top)
    return [*a, *reverse(d)]


def _bowl_start(p, plain):
    if p.initial:
        return 190 + 0.30 * p.growth
    if p.stretched:
        return 242 + 0.62 * p.growth
    if p.looped:
        return _loop_width(p)
    if p.tailed:
        return plain + 161
    return plain


def _cup(p, x, b, right, landing, top, finish, title):
    """Continuous upright and bowl. Keep both bands on the turning stroke."""
    v = p.d if p.double else p.v
    h = 0.95 * p.b if p.double else p.h
    m = landing + 0.47 * (h - 73)
    if title == "lam":
        a, t = 14, p.height
        outer = [(right - a, t), (right, m)]
        inner = [(right - v - a, t - 10), (right - v, m)]
        cap = p.r / (t - m) if p.double else 0
    else:
        a, t = top
        outer = [
            (right - a, t),
            (right - 0.46 * a, t - 0.27 * (t - m), right, m + 0.36 * (t - m), right, m),
        ]
        inner = [
            (right - 0.92 * v - a, t - 0.36 * v),
            (
                right - v - 0.35 * a,
                t - 0.36 * v - 0.31 * (t - m),
                right - v,
                m + 0.28 * (t - m),
                right - v,
                m,
            ),
        ]
        cap = min(0.43, 0.81 * p.r / (t - m))
    outer.append((right, b + 0.30 * (m - b), x + 0.71 * (right - x), b, x, b))
    inner.append(
        (right - v, b + h + 0.31 * (m - b - h), x + 0.68 * (right - v - x), b + h, x, b + h)
    )
    if p.double:
        a, d = bow(p, x, b, 0.94 * v, h, finish)
        outer.extend(a[1:])
        inner.extend(d[1:])
        p.out(*outer, *reverse(inner))
        p.inline(outer, inner, cap, min(0.49, 0.79 * p.r / (finish - a[1][-1])))
    else:
        p.out(*outer, *left(p, x, b, finish)[1:], *reverse(inner)[1:])


def beh(p):
    x = _bowl_start(p, 382)
    if p.short:
        # A compact initial tooth with its own space for the upper dots.
        w = x + 262
        b, m = -7, 159 + 0.48 * (p.h - 73)
        v, h = p.v, p.h
        t = 338 + p.lift
        p.frame(w, 60 if p.stretched else 40, 54)
        p.out(
            (w - 45, t),
            (w - 15, t - 78, w, m + 65, w, m),
            (w, b + 44, w - 49, b, x, b),
            *left(p, x, b)[1:],
            (w - v - 46, b + h, w - v, b + h + 31, w - v, m + 9),
            (w - v, m + 52, w - v - 14, t - 0.29 * v - 46, w - v - 42, t - 0.29 * v),
        )
        dot_x = x + (105 if p.stretched else 43)
        upper = t + 47 + 0.5 * p.diam
    else:
        w = x + 522
        b = -20 if p.double else -14
        p.frame(w, 41 if p.looped else 51, 52)
        _cup(p, x, b, w, 185, (57, 423 + p.lift), 363 + p.lift, "beh")
        dot_x = x + 105 if p.looped else 0.51 * w
        upper = 344 + 0.5 * p.diam + p.lift + (48 if p.double else 0)
    if p.base in (1, 9):
        p.dots(dot_x, b - 57 - 0.5 * p.diam, 1 if p.base == 1 else 2)
    if p.base in (13, 21, 22):
        p.dots(dot_x, upper, {13: 1, 21: 2, 22: 3}[p.base])


def noon_lam(p):
    x = _bowl_start(p, 302)
    w = x + 315
    lam = p.base == 11
    p.frame(w, 36 if p.tailed or p.looped else 50, 64 if lam else 51)
    if lam:
        _cup(p, x, -194, w, 169, None, 228 + p.lift, "lam")
    else:
        _cup(p, x, -15, w, 256, (81, 531 + p.lift), 395 + p.lift, "noon")
        if p.base == 13:
            p.dots(x - 13, 582 + p.lift + 0.48 * p.diam)


def yeh(p):
    h, v = p.h, p.v
    x = _bowl_start(p, 318)
    w = x + 435
    b = -16
    low = 0.85 * p.b if p.double else h
    l = x + 11
    t = 654 + p.lift + 0.77 * (h - 73)
    m = 414 + 0.75 * (h - 73)
    y = 206 + 0.58 * (low - 73)
    p.frame(w, 40 if p.looped or p.tailed else 52, 45)
    # From the open head down through the reversal to the basin.
    outside = [(w - 36, y), (w - 36, b + 97, x + 214, b, x, b)]
    inside = [(w - 36 - v, y + 7), (w - 36 - v, b + low + 66, x + 160, b + low, x, b + low)]
    if p.double:
        a, d = bow(p, x, b, 0.91 * p.d, low, 388 + p.lift)
        outside.extend(a[1:])
        inside.extend(d[1:])
        p.inline(outside, inside, 0.17, min(0.44, 0.004 * p.r), fade_start=True)
        lower = [*outside, *reverse(inside)]
    else:
        lower = [*outside, *left(p, x, b, 359 + p.lift)[1:], *reverse(inside)[1:]]
    u = w - 139
    p.out(
        (w - 0.40 * v, t - h - 21),
        (
            w - 0.40 * v - 0.34 * (w - u - 0.40 * v),
            t - h - 7,
            u + 0.38 * (w - u - 0.40 * v),
            t - h,
            u,
            t - h,
        ),
        (u - 0.56 * (u - l - v), t - h, l + v, m + 0.60 * (t - h - m), l + v, m),
        (l + v, m - 111 + 0.49 * h, w - 36, y + 103 + 0.37 * h, *lower[0]),
        *lower[1:],
        (w - 36 - v, y + 103 - 0.49 * h, l, m - 111 - 0.39 * h, l, m),
        (l, m + 0.58 * (t - m), u - 0.57 * (u - l), t, u, t),
        (w - 61, t, w - 29, t - 6, w, t - 21),
    )
    p.dots(x + 31, b - 62 - 0.46 * p.diam, 2)


def _oval_head(p, left_x, w, b, t, tip, post=0):
    """The long pointed eye shared by sad and tah."""
    h, v = p.h, p.v
    c = w - 188 - 0.38 * p.growth
    x = left_x + 0.48 * (w - left_x)
    y = b + 0.48 * (t - b)
    l = tip + 1.24 * v
    z = b + h
    p.cut(
        (l, z + 5),
        (l + 0.31 * (c - l), z + 0.61 * (t - h - z), c - 0.36 * (c - l), t - h, c, t - h),
        (c + 0.63 * (w - c - v), t - h, w - v, y + 0.57 * (t - y - h), w - v, y),
        (w - v, z + 0.28 * (y - z), x + 0.71 * (w - v - x), z, x, z),
        (x - 0.33 * (x - l), z, l + 0.26 * (x - l), z + 1, l, z + 5),
    )
    rise = [
        (tip, z + 9),
        (tip + 0.30 * (c - tip), z + 0.59 * (t - z), c - 0.41 * (c - tip), t, c, t),
    ]
    if post:
        # Interrupt the blade where it meets both sides of the ascender.
        # This keeps its ink thickness independent of a wide double post.
        s, u = rise
        lower, upper = splitCubicAtT(s, u[:2], u[2:4], u[4:], 0.128)
        a, b1, b2, (r, m) = lower
        _, right = splitCubic(*upper, r + post, False)
        (_, n), c1, c2, d = right
        rise = [
            a,
            b1 + b2 + (r, m),
            (r - 19, p.height - 10),
            (r + post - 19, p.height),
            (r + post, n),
            c1 + c2 + d,
        ]
        if p.double:
            p.cut(
                (r + p.r, m + 0.34 * (n - m)),
                (r + p.r - 18, p.height - p.r - 6),
                (r + post - p.r - 18, p.height - p.r),
                (r + post - p.r, n - 0.17 * (n - m)),
            )
    return [
        *rise,
        (c + 0.61 * (w - c), t, w, y + 0.57 * (t - y), w, y),
        (w, b + 0.30 * (y - b), x + 0.70 * (w - x), b, x, b),
    ]


def tah(p):
    v = p.d if p.double else p.v
    x = _loop_width(p) if p.looped else (265 if p.stretched else 173)
    w = x + 554 + 0.68 * p.growth + (84 if p.double else 0)
    p.frame(w, 60 if p.stretched else 39, 49)
    b, h = -9, p.h
    t = 425 + 0.96 * (h - 73) + p.lift
    head = _oval_head(p, x, w, b, t, x, v)
    if p.looped or p.stretched:
        end = left(p, x, b)
    else:
        end = [
            (x, b),
            (0.69 * x, b, 49, b + 4, 0, b + 11),
            (0.17 * p.v, b + h + 11),
            (46, b + h + 4, 0.68 * x, b + h + 8, *head[0]),
        ]
    p.out(*end, *head[1:], (x + 0.21 * (w - x), b, x + 66, b, x, b))
    if p.base == 26:
        p.dots(w - 168, t + 49 + 0.50 * p.diam)


def _teeth(p, r, b, end):
    v, h = p.v, p.h
    pitch = 263 + 0.68 * p.growth
    mid = r + pitch
    w = mid + pitch + 19
    x = (r + mid - v) / 2
    z = (mid + w - v) / 2
    t = b + 304 + p.lift
    u = t + 81
    k = b + h
    l = mid - 0.54 * v
    a = 84 - 0.20 * v
    if p.base == 20:
        p.dots(mid - 0.43 * v, t + 58 + 0.45 * p.diam, 3)
    return w, [
        (r + 4, k + 84, x - 0.715 * (x - r), k, x, k),
        (x + 0.84 * (mid - v - x), k, mid - v - 5, k + 0.33 * (t - k), mid - v + 21, t - 0.16 * v),
        (mid + 21, t),
        (mid + 4, t - 76, mid, k + 0.74 * (t - k), mid, k + 0.45 * (t - k)),
        (mid, k + 0.18 * (t - k), z - 0.72 * (z - mid), k, z, k),
        (w - v - 21, k, w - v, k + 0.15 * (u - k), w - v, k + 0.41 * (u - k)),
        (w - v, k + 0.59 * (u - k), w - v - 25, u - 0.32 * v - 64, w - v - 51, u - 0.32 * v),
        (w - 51, u),
        (w - 19, u - 83, w, k + 0.66 * (u - k), w, k + 0.33 * (u - k)),
        (w, b + 47, w - 66, b, z, b),
        (z - 0.53 * (z - l), b, l + 0.16 * (z - l), b + 0.29 * a, l, b + a),
        (l - 0.16 * (l - x), b + 0.29 * a, x + 0.56 * (l - x), b, x, b),
        (x - 0.62 * (x - r), b, r + 18, b + 0.18 * h, *end),
    ]


def seen_sad(p):
    sad = p.base in (17, 25)
    x = _bowl_start(p, 313)
    v = p.d if p.double else p.v
    h = 0.95 * p.b if p.double else p.h
    r = x + (183 if p.short else 298) + (63 if p.double else 0)
    b = -6 if p.short else -107
    u = b if p.short else 122
    y = u + (42 + 0.17 * p.h if sad else 65 - 0.15 * p.h)
    t = u + 313 + p.lift
    a = -28 if p.short else 44
    m = y + 0.17 * p.h
    beginning = (r - a, t)
    end = (r, y)
    if sad:
        w = r + 665 + 0.86 * p.growth
        top = u + 403 + p.lift + 0.92 * (p.h - 73)
        l = r + 83
        head = _oval_head(p, r, w, u, top, l)
        head[0] = (r + 3, u + p.h + 75, r + 14, u + p.h + 19, *head[0])
        head.append((r + 134, u, r + 42, u + 0.20 * p.h, *end))
        if p.base == 25:
            p.dots(w - 191, top + 47 + 0.5 * p.diam)
    else:
        w, head = _teeth(p, r, u, end)
    p.frame(w, 60 if p.stretched else 37 if p.initial or p.tailed or p.looped else 51, 49)
    if p.short:
        p.out(
            beginning,
            *head,
            (r - 32, b + 10, x + 65, b, x, b),
            *left(p, x, b)[1:],
            (r - v - 23, b + h, r - v - 9, b + h + 52, r - a - v, t - 0.23 * v),
        )
        return
    outer = [
        beginning,
        (r - 11, t - 120, r, y + 66, *end),
        (r, b + 0.31 * (y - b), x + 0.71 * (r - x), b, x, b),
    ]
    inner = [
        (r - a - 0.97 * v, t - 0.29 * v),
        (r - v - 15, t - 0.29 * v - 91, r - v, m + 58, r - v, m),
        (r - v, b + h + 0.31 * (m - b - h), x + 0.67 * (r - v - x), b + h, x, b + h),
    ]
    if p.double:
        a, d = bow(p, x, b, 0.90 * v, h, 298 + p.lift)
        outer.extend(a[1:])
        inner.extend(d[1:])
        p.inline(outer, inner, p.r / (t - y), min(0.47, 0.0044 * p.r))
        p.out(beginning, *head, *outer[2:], *reverse(inner))
    else:
        p.out(beginning, *head, outer[2], *left(p, x, b, 298 + p.lift)[1:], *reverse(inner)[1:])


def _looped_waw(p, w, a):
    """The small horizontal loop beneath the eye of waw."""
    v, h = p.v, p.h
    b = -126 - 0.34 * (h - 73)
    t = b + 278 + 1.16 * (h - 73)
    m = (t + b) / 2
    c = 264 + 0.63 * p.growth
    x = 0.45 * c
    d = c - 0.67 * v
    p.cut(
        (d, b + 1.06 * h),
        (d - 0.31 * (d - x), b + h, x + 0.23 * (d - x), b + h, x, b + h),
        (x - 0.72 * (x - 0.85 * v), b + h, 0.85 * v, m - 0.55 * (m - b - h), 0.85 * v, m),
        (0.85 * v, m + 0.57 * (t - h - m), x - 0.49 * (x - 0.85 * v), t - h, x, t - h),
        (x + 0.41 * (d - x), t - h, d - 0.28 * (d - x), b + 1.52 * h, d, b + 1.06 * h),
    )
    return [
        (w, a),
        (w, b + 164, w - 0.34 * (w - c), b + 1.11 * h, c + 0.58 * v, b + 0.35 * h),
        (c + 75 + 0.5 * v, b - 0.07 * h, c + 80 + 0.54 * v, b - 23, c + 99 + 0.54 * v, b - 65),
        (c + 99 - 0.44 * v, b - 65 - 0.26 * h),
        (c + 82 - 0.45 * v, b - 29, c + 55 - 0.53 * v, b - 5, c - 0.52 * v, b + 0.08 * h),
        (c - 0.95 * v, b, x + 29, b, x, b),
        (0.31 * x, b, 0, m - 0.67 * (m - b), 0, m),
        (0, m + 0.60 * (t - m), 0.44 * x, t, x, t),
        (x + 0.69 * (c - x), t, c - 0.28 * (c - x), b + 1.81 * h, c + 0.02 * v, b + 1.47 * h),
        (c + 0.49 * (w - v - c), b + 1.87 * h, w - v, a - 0.56 * (a - b - h), w - v, a),
    ]


def waw_feh_qaf(p):
    waw = p.base == 5
    qaf = p.base in (18, 31) and not p.short
    h, v = p.h, p.v
    post = p.d if p.double else v
    span = 366 + 0.92 * p.growth + (93 if p.double else 0)
    if waw:
        w = span + (202 if p.looped else 34)
    else:
        x = _bowl_start(p, 319 if qaf else 382)
        w = x + (437 if qaf else 554) + (85 if p.double else 0)
        if p.short:
            w = x + 392 + 0.78 * p.growth
    p.frame(w, 60 if p.stretched else 40 if p.initial or p.tailed or waw else 49, 50)
    l = w - span
    c = (l + w) / 2 - 0.33 * (post - v)
    t = (606 if qaf else 526) + 0.89 * (h - 73) + 0.59 * p.lift
    u = (237 if qaf else 178 if waw else 191) + 0.77 * (h - 73)
    a = u + 0.21 * h
    d = u + 1.13 * h
    j = l + 0.54 * (w - l - post + v)
    m = u + 0.40 * (t - u)
    right = w - post
    p.cut(
        (c, t - h),
        (c - 0.61 * (c - l - v), t - h, l + v, m + 0.55 * (t - m - h), l + v, m),
        (l + v, u + h + 0.28 * (m - u - h), j - 0.71 * (j - l - v), u + h, j, u + h),
        (j + 0.42 * (right - j), u + h, right - 0.28 * (right - j), u + 1.05 * h, right, d),
        (right, d + 0.61 * (t - h - d), c + 0.60 * (right - c), t - h, c, t - h),
    )
    outer = [(c, t), (c + 0.61 * (w - c), t, w, d + 0.59 * (t - d), w, d), (w, a)]
    inner = [
        (c, t - h),
        (c + 0.60 * (right - c), t - h, right, d + 0.61 * (t - h - d), right, d),
        (right, a),
    ]
    if waw and p.looped:
        lower = _looped_waw(p, w, a)
        edges = [*outer, *lower[1:]]
    else:
        if waw:
            b = -135 if p.double else -105
            k = p.b if p.double else h
            outer.append((w, b + 0.39 * (a - b), w * 0.60, b + 27, 0.19 * post, b))
            inner.append((right, b + k + 0.39 * (a - b - k), right * 0.62, b + k + 29, 0, b + k))
            end = [inner[-1][-2:]]
        else:
            b = -13
            outer.append((w, b + 0.29 * (a - b), x + 0.79 * (w - x), b, x, b))
            inner.append(
                (right, b + h + 0.30 * (a - b - h), x + 0.79 * (right - x), b + h, x, b + h)
            )
            end = left(p, x, b, 365 + p.lift)[1:]
        edges = [*outer, *end, reverse(inner)[1]]
        p.inline(
            outer,
            inner,
            0.19,
            min(0.42, 0.003 * p.r) if waw else 0.29,
            fade_start=True,
            fade_end=not waw,
        )
    p.out(
        *edges,
        (right - 0.35 * (right - j), u + 0.05 * h, j + 0.36 * (right - j), u, j, u),
        (j - 0.65 * (j - l), u, l, u + 0.29 * (m - u), l, m),
        (l, m + 0.55 * (t - m), c - 0.61 * (c - l), t, c, t),
    )
    if p.base in (16, 18):
        p.dots(c, t + 49 + 0.49 * p.diam, 1 if p.base == 16 else 2)


def bowl(p):
    c = p.base
    if c in (1, 21, 22, 28) or p.short and c in (9, 13):
        beh(p)
    elif c in (13, 29) or c == 11 and not p.initial:
        noon_lam(p)
    elif c == 9:
        yeh(p)
    elif c in (8, 26):
        tah(p)
    elif c in (14, 17, 20, 25):
        seen_sad(p)
    elif c in (5, 16, 18, 30, 31):
        waw_feh_qaf(p)
    else:
        return False
    return True
