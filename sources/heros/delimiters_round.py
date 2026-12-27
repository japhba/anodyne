"""Bowed and crossed parentheses, braces, bag delimiters and images."""

from drawing import mix, path, rect, transform


def _bow(b, l, r, v, d, flat=False):
    """Turn a straight stem at each end. The straight length at the
    waist of the largest parenthesis covers the whole join allowance.
    """
    z = b.h
    if b.piece in ('m', 'x'):
        return rect(l, 0, l + v, z)
    a = r - v * (0.843 if flat else 0.937)
    x = l + v
    u, k = (0.424, 0.603) if flat else (0.647, 0.544)
    p, q = mix(a, l, u), mix(r, x, u)
    lower = (p, (1 - k) * d * 0.602, l, k * d, l, d)
    inner = (x, k * d, q, (1 - k) * d * 0.602, r, 0)
    if b.piece:
        out = [path((a, 0), lower, (l, z), (x, z), (x, d), inner)]
        if b.piece == 't':
            out = transform(out, yy=-1, y=z)
        return out[0]
    out = [(a, 0), lower]
    if z > 2 * d:
        out.append((l, z - d))
    out += [
        (l, z - k * d, p, z - (1 - k) * d * 0.602, a, z),
        (r, z),
        (q, z - (1 - k) * d * 0.602, x, z - k * d, x, z - d),
    ]
    if z > 2 * d:
        out.append((x, d))
    return path(*out, inner)


def _paren(b):
    flat = b.ch == '⟮'
    if flat:
        d = 236 * b.grow
    else:
        d = (b.top - b.bottom) / 2 - 327 * (b.n / 12) ** 2
    v = b.pen(28, 173)
    return [_bow(b, 0, b.span, v, d, flat)]


def _crossed(b):
    # The outer angle in a single fence encloses a window against the
    # curved side. In the double fence the angle faces the other way
    # and makes two windows, one between the arcs.
    double = b.ch == '⦕'
    w, z = b.span, b.h
    v = b.pen(23, 99 if double else 136)
    # Two extenders separate these three fixed pieces. The first
    # pair needs 1577 units of total overlap to reach 3768 + 1.
    d = 471 + 65 * (b.grow - 1)
    if double:
        out = [_bow(b, 0.147 * w, 0.642 * w, v, d), _bow(b, 0.506 * w, w, v, d)]
    else:
        out = [_bow(b, 0.462 * w, w, v, d)]
    if b.piece in ('', 'm'):
        t = b.pen(22, 81)
        h = (245 if double else 232) + 14 * (b.grow - 1)
        m = z / 2
        span = w * (1 - 0.087 * (b.grow - 1))
        a = 0.338 * t
        tip = (t - a) * span / (h - a)
        wedge = [
            path(
                (0, m - a),
                (0, m + a),
                (span, m + h),
                (span, m + h - t),
                (tip, m),
                (span, m - h + t),
                (span, m - h),
            )
        ]
        out += transform(wedge, xx=-1, x=span) if double else wedge
    return out


def _interior(left, right, v, d, a, k):
    """Match the inside curves where the two walls come together.

    Centre and outer edges have the same y profile. Find where their
    horizontal distance is two strokes, then split the Beziers there.
    This keeps the thin tips of a hollow parenthesis as light as its
    centre, including in the longest sizes.
    """

    def cut(rail, t):
        x, u, r = rail
        p = mix(x, u, t)
        q = mix(u, r, t)
        second = mix(q, r, t)
        return mix(mix(p, q, t), second, t), second, r

    lo, hi = 0.0, 1.0
    for _ in range(24):
        t = (lo + hi) / 2
        if cut(right, t)[0] - cut(left, t)[0] < 2 * v:
            lo = t
        else:
            hi = t
    x, p, q = cut(left, t)
    _, r, s = cut(right, t)
    y = mix(0, a, t)
    j = mix(a, k, t)
    h = mix(k, d, t)
    m = mix(j, h, t)
    b = mix(mix(y, j, t), m, t)
    return (x + v, b), (p + v, m, q + v, h), (r - v, m, s - v, h)


def _white(b):
    w, z = b.span, b.h
    v = b.pen(24, 93)
    m = z / 2
    l = 0.704 * w
    q = w - v
    u = 0.376 * q
    a, k = 0.296 * m, 0.58 * m
    j = mix(w, l, 0.547)
    (x, y), (p, s, r, h), (d, _, c, _) = _interior((q, u, 0), (w, j, l), v, m, a, k)
    return [
        path(
            (0, m),
            (0, k, u, a, q, 0),
            (w, 0),
            (j, a, l, k, l, m),
            (l, z - k, j, z - a, w, z),
            (q, z),
            (u, z - a, 0, z - k, 0, m),
        ),
        path(
            (x, y),
            (p, s, r, h, r, m),
            (r, z - h, p, z - s, x, z - y),
            (d, z - s, c, z - h, c, m),
            (c, h, d, s, x, y),
            hole=True,
        ),
    ]


def _image(b):
    w, z = b.span, b.h
    d = 878 if b.piece else min(878, z / 2)
    v = b.pen(25, 94)
    r = w - v
    a, k = 0.217 * d, 0.542 * d
    u = 0.432 * r
    if b.piece == 'x':
        return [rect(0, 0, v, z), rect(r, 0, w, z)]
    (_, y), (p, s, _, h), _ = _interior((r, u, 0), (w, w, w), v, d, a, k)
    if b.piece:
        out = [
            path(
                (0, z),
                (0, d),
                (0, k, u, a, r, 0),
                (w, 0),
                (w, z),
                (r, z),
                (r, y),
                (p, s, v, h, v, d),
                (v, z),
            )
        ]
        return transform(out, yy=-1, y=z) if b.piece == 't' else out
    outside = [(0, d), (0, k, u, a, r, 0), (w, 0), (w, z), (r, z), (u, z - a, 0, z - k, 0, z - d)]
    inside = [(v, d), (v, h, p, s, r, y), (r, z - y), (p, z - s, v, z - h, v, z - d)]
    return [path(*outside), path(*inside, hole=True)]


def _brace(b):
    white = b.ch == '⦃'
    swap = b.ch == '⎰'
    w, z = b.span, b.h
    m = z / 2
    c = w * (0.344 if white else 0.5)
    v = b.pen(27, 128 if white else 159)
    h = b.pen(24, 113 if white else 135)
    k = (153 if swap else 161) * b.grow
    e = 126 * b.grow
    a, r = c - v / 2, c + v / 2
    cross = 0.397 * h
    p = 0.692 * w if white else w

    # A square-cut end turns into a vertical arm. Only the length of
    # that arm changes when the construction is extended.
    def top(y):
        nodes = [(a, y - k), (a, y - 0.327 * k, mix(a, p, 0.356), y, p, y)]
        if white:
            nodes.extend(((w, y), (w, y - h)))
        nodes.extend(((p, y - h), (mix(p, r, 0.712), y - h, r, y - mix(h, k, 0.317), r, y - k)))
        return nodes

    if b.piece == 'x':
        out = [rect(a, 0, r, z)]
    elif b.piece in ('t', 'b'):
        out = [path((a, 0), *top(z), (r, 0))]
        if b.piece == 'b':
            out = transform(out, yy=-1, y=z)
    elif swap:
        # A reversed lower terminal uses the same stem position.
        head = top(z)
        base = [tuple((w if i % 2 == 0 else z) - x for i, x in enumerate(node)) for node in head]
        out = [path(*head, *base)]
    else:
        top_end = top(z) if not b.piece else [(a, z), (r, z)]
        low_end = [(r, 0), (a, 0)]
        if not b.piece:
            low_end = [(r, k), (r, mix(h, k, 0.317), mix(p, r, 0.712), h, p, h)]
            if white:
                low_end.extend(((w, h), (w, 0)))
            low_end.extend(((p, 0), (mix(a, p, 0.356), 0, a, 0.327 * k, a, k)))
        x = 0.645 * a
        j = a * (0.31 + 0.546 * b.pressure**0.562)
        out = [
            path(
                (a, m - e),
                (a, m - 0.578 * e, x, m - cross, 0, m - cross),
                (0, m + cross),
                (x, m + cross, a, m + 0.578 * e, a, m + e),
                *top_end,
                (r, m + e),
                (r, m + 0.405 * e, mix(j, r, 0.669), m + 0.149 * e, j, m),
                (mix(j, r, 0.669), m - 0.149 * e, r, m - 0.405 * e, r, m - e),
                *low_end,
            )
        ]
    if white:
        t = b.pen(22, 109)
        x = 0.742 * w
        # The second rail continues through the whole assembly.
        bottom = 0.515 * h if b.piece in ('', 'b') else 0
        high = z - 0.515 * h if b.piece in ('', 't') else z
        out.append(rect(x - t / 2, bottom, x + t / 2, high))
    return out


def _bag(b):
    # A broad hook at the top. The waist stays on a gentle slope even
    # in the last size, and the lower hook opens to a free cut.
    w, z = b.span, b.h
    v = b.pen(24, 115)
    t = b.pen(21, 101)
    d = 176 * b.grow
    a = 198 * b.grow
    low = a
    high = z - d
    l = 0.103 * w
    x = w - v
    j = 0.694 * w
    q = w - 0.29 * t
    m = 0.503 * w
    return [
        path(
            (0, high - 48),
            (0, mix(high, z, 0.558), 0.421 * m, z, m, z),
            (mix(m, w, 0.656), z, w, mix(high, z, 0.651), w, high),
            (w, mix(high, low, 0.327), l + v, mix(low, high, 0.344), l + v, low),
            (l + v, mix(low, t, 0.648), mix(j, l + v, 0.665), t, j, t),
            (mix(j, q, 0.407), t, mix(j, q, 0.733), t + 0.084 * d, q, t + 0.167 * d),
            (w, 0.098 * d),
            (mix(w, j, 0.399), 0.032 * d, mix(w, j, 0.665), 0, j, 0),
            (mix(j, l, 0.623), 0, l, 0.34 * low, l, low),
            (l, mix(low, high, 0.344), x, mix(high, low, 0.327), x, high),
            (x, mix(high, z - t, 0.716), mix(m, x, 0.637), z - t, m, z - t),
            (mix(m, v, 0.658), z - t, v, mix(high, z - t, 0.609), v, high - 48),
        )
    ]


def round_fence(b):
    if b.ch in '{｛⎰⦃':
        return _brace(b)
    if b.ch in '⦓⦕':
        return _crossed(b)
    if b.ch == '⦅':
        return _white(b)
    if b.ch == '⦇':
        return _image(b)
    if b.ch == '⟅':
        return _bag(b)
    return _paren(b)
