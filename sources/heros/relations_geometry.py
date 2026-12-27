"""Measured angles, triangles, bowties and relational joins."""

from math import hypot

from drawing import bar, bounds, path, rect, transform
from relations_layout import Frame, angle, dot, rule
from relations_sets import _small_s

_ANGLES = '∟∠∡∢⊾⊿⟀⟓⟔⦛⦜⦝⦞⦟⦠⦡⦢⦣⦤⦥⦦⦧⦨⦩⦪⦫⦬⦭⦮⦯'
_TRIANGLES = '⟎⟏⧎⧏⧐⧡⧨⧩'
_BOWTIE = '⋈⋉⋊⋋⋌⟕⟖⟗⧑⧒⧓⧔⧕⧖⧗'
CHARS = _ANGLES + _TRIANGLES + _BOWTIE


def _arc(r, t, quarter=False):
    a, b = r + t / 2, r - t / 2
    if quarter:
        return path(
            (a, 0), (a, a * 0.55, a * 0.55, a, 0, a), (0, b), (b * 0.55, b, b, b * 0.55, b, 0)
        )
    return path(
        (0.96 * a, -0.28 * a),
        (1.1 * a, 0.23 * a, 0.91 * a, 0.68 * a, 0.41 * a, 0.91 * a),
        (0.41 * b, 0.91 * b),
        (0.91 * b, 0.68 * b, 1.1 * b, 0.23 * b, 0.96 * b, -0.28 * b),
    )


def _right(c, f):
    w = f.span
    t = f.stroke(0.70 if c == '⦝' else 0.83)
    cs = [path((0, 0), (0, w), (t, w), (t, t), (w, t), (w, 0))]
    if c in '⊾⦝':
        r = w * 0.52
        cs += transform([_arc(r, t * 0.73, True)], x=t * 0.51, y=t * 0.51)
        if c == '⦝':
            cs.append(dot(0.31 * w, 0.31 * w, 0.13 * w + 0.14 * t))
    if c == '⦜':
        d = w * 0.556
        cs += [rect(d - 0.76 * t, t / 2, d, d), rect(t / 2, d - 0.76 * t, d, d)]
    if c == '⟀':
        cs.append(bar(0.69 * t, 0.69 * t, 0.83 * w, 0.83 * w, t))
    if c in '⟓⟔':
        cs.append(dot(0.43 * w, 0.57 * w, 0.14 * w + 0.40 * t))
        cs = transform(cs, xx=-1, x=w)
        if c == '⟔':
            cs = transform(cs, xx=-1, yy=-1, x=w, y=w)
    return f.finish(c, transform(cs, x=-w / 2, y=-w / 2))


def _angular(c, master, level):
    tipped = c in '⦨⦩⦪⦫⦬⦭⦮⦯'
    f = Frame(master, level, 731 if tipped else 677 if c in '⦞⊿' else 652)
    w = f.span
    # The crossing arc leaves only a small triangular space near the
    # vertex. Keep the two rays as light as those of the measured angle.
    t = f.stroke(0.68 if tipped or c in '∡∢⦛⦞⦠⦡' else 0.83)
    if c in '∟⊾⦝⦜⟀⟓⟔':
        return _right(c, f)
    if c in '∢⦠⦡':
        cs = [
            angle(w, 528, t),
            path(
                (-0.04 * w, 266),
                (0.21 * w, 72, 0.21 * w, -72, -0.04 * w, -266),
                (-0.04 * w - 0.64 * t, -266 + 0.34 * t),
                (
                    0.21 * w - 0.79 * t,
                    -72,
                    0.21 * w - 0.79 * t,
                    72,
                    -0.04 * w - 0.64 * t,
                    266 - 0.34 * t,
                ),
            ),
        ]
        if c == '⦠':
            cs = transform(cs, xx=-1)
        if c == '⦡':
            cs = transform(cs, xx=0, xy=w / 532, yx=1, yy=0)
        return f.finish(c, cs)
    if c in '⦦⦧':
        cs = [
            path(
                (-w / 2, 119),
                (-w / 2 + 0.68 * t, 119 + 0.68 * t),
                (-0.09 * w, t - 104),
                (w / 2, t - 104),
                (w / 2, -104),
                (-0.09 * w - 0.42 * t, -104),
            )
        ]
        return f.finish(c, transform(cs, yy=-1) if c == '⦧' else cs)
    if c == '⊿':
        cs = [
            path((-w / 2, -w / 2), (w / 2, w / 2), (w / 2, -w / 2)),
            path(
                (-w / 2 + 2.42 * t, -w / 2 + t),
                (w / 2 - t, w / 2 - 2.42 * t),
                (w / 2 - t, -w / 2 + t),
                hole=True,
            ),
        ]
        return f.finish(c, cs)

    h = 0.56 * w if c == '⦟' else w
    k = t * h / hypot(h, w)
    j = t * w / hypot(h, w)
    cs = [
        path(
            (0, 0),
            (0, 0.72 * t),
            (w - k, h),
            (w, h - j),
            (1.42 * t if c != '⦟' else 2.15 * t, t),
            (w, t),
            (w, 0),
        )
    ]
    if c in '∡⦛' or tipped:
        cs += transform([_arc(0.66 * w, 0.76 * t)], x=0.55 * t, y=0.55 * t)
    if c == '⦞':
        d = 0.255 * w
        cs += transform([_small_s(d * 0.76, d, min(0.25 * d, 0.53 * t))], x=0.76 * w, y=0.39 * w)
    if c in '⦤⦥':
        cs.append(rule(w / 2, -f.gap() - t / 2, w, t))
    if tipped:
        v = 0.30 * w
        cs.append(
            path((w, w), (w - v, w - 0.08 * v), (w - 0.46 * v, w - 0.46 * v), (w - 0.08 * v, w - v))
        )
    if c in '⦬⦭⦮⦯':
        f.advance += round(127 * f.scale)
        cs = transform(cs, xx=0, xy=1, yx=1, yy=0)
    if c in '⦛⦢⦣⦥⦩⦫⦭⦯':
        cs = transform(cs, xx=-1)
    if c in '⦢⦪⦫⦮⦯':
        cs = transform(cs, yy=-1)
    l, b, r, top = bounds(cs)
    return f.finish(c, transform(cs, x=-(l + r) / 2, y=-(b + top) / 2))


def _triangles(c, master, level):
    width = 956 if c in '⧏⧐' else 948 if c in '⧨⧩' else 756
    f = Frame(master, level, width)
    w = f.span
    a = w / 2
    t = f.stroke(0.70)
    if c in '⟎⟏':
        # The triangles touch the square by design. Draw the three
        # apertures independently to keep both corner spaces open.
        u = a - t
        cs = [
            rect(-a, -a, a, a),
            path((0, u - 1.70 * t), (u - 0.99 * t, -u), (-u + 0.99 * t, -u), hole=True),
        ]
        side = [path((-u, u), (-0.69 * t, u), (-u, -u + 1.49 * t), hole=True)]
        cs += side + transform(side, xx=-1)
        return f.finish(c, transform(cs, yy=-1) if c == '⟏' else cs)
    if c in '⧏⧐':
        b = 0.27 * w
        g = f.gap(96)
        z = a - t - g
        cs = [
            path((-a, 0), (z, b), (z, -b)),
            path((-a + 3.46 * t, 0), (z - t, b - 1.38 * t), (z - t, -b + 1.38 * t), hole=True),
            rect(a - t, -b, a, b),
        ]
        return f.finish(c, transform(cs, xx=-1) if c == '⧐' else cs)
    if c in '⧨⧩':
        cs = [
            path((-a, 359), (a, 359), (0, -359)),
            path((0, 359 - t), (a - 1.64 * t, 359 - t), (0, -359 + 1.88 * t), hole=True),
        ]
        return f.finish(c, transform(cs, xx=-1) if c == '⧩' else cs)
    if c == '⧎':
        t = f.stroke(0.54)
        cs = [
            path((-a, 372), (a, 191), (-a, 18)),
            path((-a + t, 372 - 1.26 * t), (a - 3.85 * t, 191), (-a + t, 18 + 1.26 * t), hole=True),
        ]
        return f.finish(c, cs + transform(cs, xx=-1, yy=-1))
    cs = [
        path((-a, -112), (a, 232), (a, -112)),
        path((-a + 3.58 * t, -112 + t), (a - t, 232 - 1.72 * t), (a - t, -112 + t), hole=True),
        rule(0, -112 - t / 2 - f.gap(71), w, t),
    ]
    return f.finish(c, cs)


def _bowties(c, master, level):
    l, r = (c in '⟕⟗'), (c in '⟖⟗')
    extra = 186 * (l + r)
    f = Frame(master, level, 739 + extra)
    a = (f.span - extra * f.scale) / 2
    b = a
    t = f.stroke(0.78)
    cs = []
    if c in '⋋⋌':
        cs = [
            bar(-a + 0.35 * t, b - 0.35 * t, a - 0.35 * t, -b + 0.35 * t, t),
            bar(-a + 0.35 * t, -b + 0.35 * t, 0, 0, t),
        ]
        return f.finish(c, transform(cs, xx=-1) if c == '⋌' else cs)
    for sign, extension, filled, open_edge in (
        (-1, l, c in '⧑⧓⧔⧗', c in '⋊⧕'),
        (1, r, c in '⧒⧓⧕⧗', c in '⋉⧔'),
    ):
        if open_edge:
            half = [bar(0, 0, a - 0.35 * t, side * (b - 0.35 * t), t) for side in (-1, 1)]
        else:
            half = [path((-0.69 * t, 0), (a, b), (a, -b))]
            if not filled:
                half.append(
                    path((0.74 * t, 0), (a - t, b - 2.05 * t), (a - t, -b + 2.05 * t), hole=True)
                )
            if extension:
                half.extend(
                    rule(
                        a + extra * f.scale / (2 * (l + r)) - 0.21 * t,
                        s * (b - t / 2),
                        extra * f.scale / (l + r) + 0.42 * t,
                        t,
                    )
                    for s in (-1, 1)
                )
        cs.extend(transform(half, xx=sign))
    if c in '⧖⧗':
        cs = transform(cs, xx=0, xy=1, yx=1, yy=0)
    return f.finish(c, transform(cs, x=(l - r) * extra * f.scale / 2))


def draw(char, master, level, variant=''):
    if char in _ANGLES:
        return _angular(char, master, level)
    if char in _TRIANGLES:
        return _triangles(char, master, level)
    return _bowties(char, master, level)
