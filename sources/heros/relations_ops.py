"""Arithmetic signs, mathematical points, quantifiers and repeated operators."""

from drawing import path, rect, transform
from geom import Glyph
from relations_layout import Frame, circle, dot, negation, plus, rule, star, wave
from relations_logic import smash, wedge
from relations_enclosed import _asterisk

_QUANTIFIERS = '∀∁∃∄∆∎'
_POINTS = '∗∘∙∴∵∶∷∹⋅⋆⋮⋯⋰⋱⦁⦂⦙⫶⨾'
_CROSS = '⊹⊺⋇⨡⨢⨣⨤⨥⨦⨧⨨⨩⨪⨫⨬⨭⨮⨯⨰⨱⨲⨳⨴⨵⨼⨽⧾⧿'
_EQUAL = '≔≕≖⩴⩵⩶'
_INFINITY = '∝∞⧜⧝⧞'
_GRID = '⋕⧣⧤⧥⧦⧧⧺⧻⩨⩩'
CHARS = _QUANTIFIERS + _POINTS + _CROSS + _EQUAL + _INFINITY + _GRID


def _quantifier(c, master, level):
    if c == '∆':
        from hellenic import greek_capital
        from proportions import box

        b = box('Δ', 'text', master, level)
        return Glyph(c, round(b.w), greek_capital('Δ', b))
    width = {'∀': 750, '∁': 441, '∎': 558}.get(c, 577)
    f = Frame(master, level, width)
    w, h = f.span, 714
    t = f.stroke(0.84 if c in '∁∄' else 1)
    a, b = w / 2, h / 2
    if c == '∀':
        cs = wedge(w, h, t * 1.04, down=True)
        cs.append(rule(0, 0.13 * h, 0.625 * w - 0.61 * t, t))
    elif c == '∁':
        r, u = a - t, b - t
        cs = [
            path(
                (a, 0.37 * b),
                (a, 0.78 * b, 0.69 * a, b, 0, b),
                (-0.78 * a, b, -a, 0.73 * b, -a, 0),
                (-a, -0.73 * b, -0.78 * a, -b, 0, -b),
                (0.69 * a, -b, a, -0.78 * b, a, -0.37 * b),
                (r, -0.37 * b),
                (r, -0.79 * u, 0.65 * r, -u, 0, -u),
                (-0.83 * r, -u, -r, -0.64 * u, -r, 0),
                (-r, 0.64 * u, -0.83 * r, u, 0, u),
                (0.65 * r, u, r, 0.79 * u, r, 0.37 * b),
            )
        ]
    elif c == '∎':
        cs = [rule(0, 0, 0.96 * w + 0.11 * t, 650 + 0.34 * t)]
    else:
        cs = [
            path(
                (-a, b),
                (a, b),
                (a, -b),
                (-a, -b),
                (-a, -b + t),
                (a - t, -b + t),
                (a - t, -t / 2),
                (-a + 0.07 * w, -t / 2),
                (-a + 0.07 * w, t / 2),
                (a - t, t / 2),
                (a - t, b - t),
                (-a, b - t),
            )
        ]
        if c == '∄':
            cs.append(negation(0, h + 147, t, x=-0.09 * w, lean=0.24))
    return f.finish(c, transform(cs, y=79))


_POINT_WIDTH = {
    '∗': 456,
    '∘': 382,
    '∙': 290,
    '⋅': 222,
    '⋆': 474,
    '∶': 222,
    '⋮': 222,
    '⋯': 830,
    '⋰': 836,
    '⋱': 836,
    '∹': 617,
    '⦁': 406,
    '⦂': 376,
    '⦙': 224,
    '⫶': 222,
    '⨾': 322,
}


def _points(c, master, level):
    f = Frame(master, level, _POINT_WIDTH.get(c, 572))
    a = f.span / 2
    t = f.stroke(0.85)
    d = (71 + 0.71 * t) * (0.78 + 0.22 * f.scale)
    if c in '⋅∶⋮⫶⦙':
        n, gap = {'⋅': (1, 0), '∶': (2, 341), '⋮': (3, 304), '⫶': (3, 304), '⦙': (4, 201)}[c]
        cs = [dot(0, (i - 0.5 * (n - 1)) * gap, d) for i in range(n)]
    elif c in '∴∵∷':
        x = a - d / 2
        cs = [dot(j * x, -171, d) for j in (-1, 1)]
        if c == '∷':
            cs += transform(cs, yy=-1)
        else:
            cs.append(dot(0, 171, d))
            if c == '∵':
                cs = transform(cs, yy=-1)
    elif c in '⋯⋰⋱':
        dy = 0 if c == '⋯' else 303 if c == '⋰' else -303
        cs = [dot(j * (a - d / 2), j * dy, d) for j in (-1, 0, 1)]
    elif c == '∹':
        x = a - d / 2
        cs = [dot(x, i * (0.57 * d + 48), d) for i in (-1, 1)]
        cs.append(rect(-a, -t / 2, x - d / 2 - f.gap(67), t / 2))
    elif c == '∗':
        cs = _asterisk(a * 1.91, 0.82 * t)
    elif c == '⋆':
        cs = [star(0, -0.06 * a, 2.08 * a, inside=0.35 + 0.0013 * t)]
    elif c in '∙⦁':
        cs = [dot(0, 0, 2 * a)]
    elif c == '∘':
        cs = circle(0, 0, 2 * a, min(0.65 * a, t))
    else:
        r = a
        u = min((0.66 if c == '⦂' else 0.58) * r, 0.86 * t)
        if c == '⦂':
            d = r + f.gap() / 2
            cs = circle(0, d, 2 * r, u) + circle(0, -d, 2 * r, u)
        else:
            y = -53
            cs = circle(0, y, 2 * r, u) + circle(0, y + 2 * r + f.gap(), 2 * r, u)
            cs.append(
                path(
                    (r, y),
                    (r, y - 1.42 * r, 0.5 * r, y - 2 * r, -0.39 * r, y - 2.27 * r),
                    (-0.39 * r, y - 2.27 * r + u),
                    (0.26 * r, y - 2 * r + u, r - u, y - 1.25 * r, r - u, y),
                )
            )
    return f.finish(c, cs)


def _two(d, h, t):
    """The small 2 beside the foot of the plus in U+2A27."""
    return path(
        (0, h * 0.71),
        (0, h * 0.9, 0.18 * d, h, 0.5 * d, h),
        (0.82 * d, h, d, 0.9 * h, d, 0.72 * h),
        (d, 0.43 * h, 0.43 * d, 0.37 * h, t, t),
        (d, t),
        (d, 0),
        (0, 0),
        (0, 0.4 * h, d - t, 0.53 * h, d - t, 0.72 * h),
        (d - t, h - 0.59 * t, t, h - 0.60 * t, t, 0.71 * h),
    )


def _cross(c, master, level, variant):
    paired = c in '⨭⨮⨴⨵'
    width = 751 if paired else 675 if c in '⨧⨳' else 335 if c == '⨡' else 572
    f = Frame(master, level, width)
    w = f.span
    t = f.stroke(0.62 if c in '⋇⨲⨳' else 0.82 if paired or c in '⨧⨨' else 1)
    a = w / 2
    b = 0.175 * w + 159.5
    if c == '⊺':
        cs = [rect(-t / 2, -321, t / 2, 321), rule(0, 321 - t / 2, w, t)]
    elif c == '⊹':
        cs = [rule(i * 0.36 * w, 0, 0.28 * w, t) for i in (-1, 1)]
        cs += [rule(0, i * 0.36 * w, t, 0.28 * w) for i in (-1, 1)]
    elif c == '⋇':
        k = w * 0.97
        cs = plus(0, 0, k, k, t * 0.91, cross=True)
        cs.append(rule(0, 0, w, t * 0.92))
        cs.extend(dot(0, s * 0.51 * w, 0.15 * w + 0.35 * t) for s in (-1, 1))
    elif c == '⨡':
        cs = [
            path(
                (-a, -362),
                (-a, 362),
                (-a + 0.63 * t, 362),
                (a, 362 - 0.72 * w),
                (a - 0.52 * t, 362 - 0.72 * w - 0.58 * t),
                (-a + t, 362 - 1.5 * t),
                (-a + t, -362),
            )
        ]
    elif c in '⨩⨪⨫⨬':
        cs = [rule(0, 0, w, t)]
        d = 72 + 0.72 * t
        if c == '⨩':
            u = t / 2 + 74
            cs += [path((-78, u), (-20, u + 211), (t, u + 211), (-78 + 0.69 * t, u))]
        elif c == '⨪':
            cs.append(dot(0, -79 - (t + d) / 2, d))
        else:
            for i in (-1, 1):
                cs.append(dot(i * (w - d) / 2, i * (79 + (t + d) / 2) * (1 if c == '⨬' else -1), d))
    elif c in '⨼⨽':
        x, y = a, 518 if variant else 141
        cs = [path((-x, -y), (x, -y), (x, y), (x - t, y), (x - t, -y + t), (-x, -y + t))]
        if c == '⨽':
            cs = transform(cs, xx=-1)
    elif c == '⨳':
        cs = smash(0.83 * w, t * 0.97)
    elif c in '⨯⨰⨱⨲':
        d = 1.33 * w - t
        cs = plus(0, 0, d, d, t, cross=True)
        y = (d + t) * 0.35355339
        if c == '⨰':
            cs.append(dot(0, y + 0.48 * t, 78 + 0.55 * t))
        if c == '⨱':
            cs.append(rule(0, -y - t / 2 - f.gap(), 0.94 * w, t))
        if c == '⨲':
            u = t * 0.697
            cs = [
                path(
                    (-a, -y),
                    (-a, -y + 0.75 * t),
                    (-u, 0),
                    (-a, y - u),
                    (-a + u, y),
                    (0, u),
                    (a - u, y),
                    (a, y - u),
                    (u, 0),
                    (a, -y + 0.75 * t),
                    (a, -y),
                ),
                path(
                    (0, -u),
                    (0.95 * a - 1.42 * t, -y + t),
                    (-0.95 * a + 1.42 * t, -y + t),
                    hole=True,
                ),
            ]
    elif paired:
        # A half circle follows the operator without touching its end.
        r = min(420, 0.655 * w)
        u = 0.82 * t
        q = r - u
        cs = [
            path(
                (0, r),
                (-0.55 * r, r, -r, 0.55 * r, -r, 0),
                (-r, -0.55 * r, -0.55 * r, -r, 0, -r),
                (0, -q),
                (-0.55 * q, -q, -q, -0.55 * q, -q, 0),
                (-q, 0.55 * q, -0.55 * q, q, 0, q),
            )
        ]
        d = 0.66 * w
        cs += plus(0, 0, d, d, t, cross=c in '⨴⨵')
        cs = transform(cs, x=0.15 * w, xx=1)
        if c in '⨮⨵':
            cs = transform(cs, xx=-1)
    elif c in '⧾⧿':
        b = 0.49 * t
        cs = [
            path(
                (-a, b * 1.31),
                (-a * 0.43, b * 0.79, a * 0.43, b * 0.79, a, b * 1.31),
                (a, -b * 1.31),
                (a * 0.43, -b * 0.79, -a * 0.43, -b * 0.79, -a, -b * 1.31),
            )
        ]
        if c == '⧾':
            cs += transform(cs, xx=0, xy=-1, yx=1, yy=0)
    else:
        if c == '⨧':
            space = f.gap(68)
            d = 0.30 * w
            v = d + space * 0.78 + 0.5 * t
            x = min(-0.037 * w, 0.50 * w - v)
            cs = plus(x, 0, w + 2 * x, 0.93 * 2 * b, t)
            cs += transform([_two(d, 287, 0.24 * d)], x=a - d, y=-t / 2 - space - 287)
        else:
            cs = plus(0, 0, w, 2 * b, t)
        if c == '⨢':
            r = 87 + 0.39 * t
            cs += circle(0, b + f.gap() + r, r * 2, min(t, 0.66 * r))
        elif c == '⨣':
            h = 0.32 * w
            cs += transform(wedge(0.70 * w, h, t * 0.66), y=b + f.gap() + h / 2)
        elif c in '⨤⨦':
            h = t * 0.77 + 65
            cs += transform(
                [wave(0.76 * w, h, 0.77 * t)], y=(1 if c == '⨤' else -1) * (b + f.gap() + h / 2)
            )
        elif c == '⨥':
            cs.append(dot(0, -b - f.gap() - 68, 75 + 0.61 * t))
        elif c == '⨨':
            cs.append(path((-0.37 * w, -0.72 * b), (0, 0), (0.37 * w, -0.72 * b)))
    return f.finish(c, cs)


def _equal(c, master, level):
    f = Frame(master, level, {'≔': 822, '≕': 822, '⩴': 1056, '⩵': 872, '⩶': 1302}.get(c, 572))
    w = f.span
    t = f.stroke(0.85 if c != '≖' else 0.71)
    dy = (t + f.gap(118)) / 2
    if c == '≖':
        r = dy + 0.45 * t
        cs = circle(0, 0, 2 * r, 0.77 * t)
        for i in (-1, 1):
            cs.append(rule(0, i * dy, w, t))
    elif c in '≔≕⩴':
        # The compound cells retain their proportion of the common
        # arithmetic advance including small-size and width tracking.
        f.advance = round(f.wide * Frame(master, level).advance / 572)
        d = 71 + 0.64 * t
        pitch = 230 * f.scale + 0.45 * (t - 71)
        n = 2 if c == '⩴' else 1
        cs = [rule(-w / 2 + d / 2 + i * pitch, j * 151, d, d) for i in range(n) for j in (-1, 1)]
        cs += [rule(0.5 * n * pitch, j * dy, w - n * pitch, t) for j in (-1, 1)]
        if c == '≕':
            cs = transform(cs, xx=-1)
    else:
        n = 3 if c == '⩶' else 2
        gap = f.gap(96)
        span = (w - (n - 1) * gap) / n
        cs = [
            rule(-w / 2 + span / 2 + i * (span + gap), j * dy, span, t)
            for i in range(n)
            for j in (-1, 1)
        ]
    return f.finish(c, cs)


def _loop(a, b, t, open_end=False):
    """One loop of infinity, from the crossing down and back up."""
    x = 0.53 * a
    r, u = a - t, b - t
    if open_end:
        return [
            path(
                (-0.55 * t, 0.23 * t),
                (0.26 * a, -b, 0.49 * a, -b, a, -b),
                (a, -u),
                (0.49 * a, -u, 0.37 * a, -0.62 * u, 0.55 * t, 0.42 * t),
            ),
            path(
                (-0.55 * t, -0.23 * t),
                (0.26 * a, b, 0.49 * a, b, a, b),
                (a, u),
                (0.49 * a, u, 0.37 * a, 0.62 * u, 0.55 * t, -0.42 * t),
            ),
        ]
    k = x + 0.55 * (r - x)
    return [
        path(
            (-0.53 * t, 0),
            (0.17 * a, 0.75 * b, 0.28 * a, b, x, b),
            (0.84 * a, b, a, 0.65 * b, a, 0),
            (a, -0.65 * b, 0.84 * a, -b, x, -b),
            (0.28 * a, -b, 0.17 * a, -0.75 * b, -0.53 * t, 0),
        ),
        path(
            (0.64 * t, 0),
            (0.22 * a + 0.29 * t, 0.62 * u, 0.35 * a, u, x, u),
            (k, u, r, 0.60 * u, r, 0),
            (r, -0.60 * u, k, -u, x, -u),
            (0.35 * a, -u, 0.22 * a + 0.29 * t, -0.62 * u, 0.64 * t, 0),
            hole=True,
        ),
    ]


def _infinity(c, master, level):
    f = Frame(master, level, 760 if c == '∝' else 930)
    t = f.stroke(0.81)
    w = f.span
    b = 241 + 0.40 * (t - 71)
    a = w * (0.592 if c == '∝' else 0.5)
    cs = transform(_loop(a, b, t), xx=-1)
    if c == '⧜':
        # The incomplete sign has one smooth descending spine. Keep
        # only the inside contour of the closed loop on the left.
        x, y = 0.53 * a, 0.79 * t
        u, r = b - t, a - t
        cs[0] = path(
            (a, 0),
            (a, -0.65 * b, 0.84 * a, -b, x, -b),
            (0.28 * a, -b, 0.15 * a, -0.70 * b, 0, -y),
            (-0.15 * a, -0.70 * b, -0.28 * a, -b, -x, -b),
            (-0.84 * a, -b, -a, -0.65 * b, -a, 0),
            (-a, 0.65 * b, -0.84 * a, b, -x, b),
            (-0.02 * a, b, 0.08 * a, -u, x, -u),
            (x + 0.55 * (r - x), -u, r, -0.60 * u, r, 0),
        )
    else:
        cs += _loop(w - a, b, t, open_end=c == '∝')
    if c == '⧞':
        cs.append(rule(0, 0, 0.83 * t, 923))
    elif c == '⧝':
        x = 0.53 * a
        top = b + 169
        u = 0.79 * t
        cs.append(
            path(
                (-x, b - 0.36 * t),
                (-0.9 * x, top + 0.29 * b, 0.9 * x, top + 0.29 * b, x, b - 0.36 * t),
                (x - u, b - 0.36 * t),
                (
                    0.67 * x,
                    top + 0.29 * b - u * 1.29,
                    -0.67 * x,
                    top + 0.29 * b - u * 1.29,
                    -x + u,
                    b - 0.36 * t,
                ),
            )
        )
    return f.finish(c, transform(cs, x=a - w / 2))


def _grid(c, master, level):
    width = {'⧣': 689, '⧤': 689, '⧦': 822, '⧧': 607, '⧺': 744, '⧻': 916, '⩨': 745, '⩩': 745}.get(
        c, 572
    )
    f = Frame(master, level, width)
    t = f.stroke(0.75)
    pitch = f.gap(103) + t
    b = 357 if c in '⧣⧤⩨⩩' else 241 if c in '⧺⧻' else 311 if c in '⧦⧧' else 440
    n = 3 if c in '⩩⧻' else 1 if c == '⧧' else 2
    m = 1 if c in '⧺⧻' else 3 if c in '⧥⩨⩩' else 2
    w = f.span
    run = 0.23 * w if c in '⧣⧤' else 0.16 * w if c == '⧥' else 0
    d = w - t if c == '⧦' else min(0.40 * w, pitch)
    if n == 3:
        d = min(d, (w - t - 109) / 2)
    if run:
        d = 0.39 * w
    cs = [rule(0, (i - (m - 1) / 2) * pitch, w, t) for i in range(m)]
    for j in range(n):
        x = (j - (n - 1) / 2) * d
        cs.append(
            path(
                (x - run - t / 2, -b),
                (x + run - t / 2, b),
                (x + run + t / 2, b),
                (x - run + t / 2, -b),
            )
        )
    if c == '⧤':
        cs += transform([wave(0.55 * w, t + 61, t)], x=-0.22 * w, y=b + 69 + t * 0.49)
    return f.finish(c, cs)


def draw(char, master, level, variant=''):
    if char in _QUANTIFIERS:
        return _quantifier(char, master, level)
    if char in _POINTS:
        return _points(char, master, level)
    if char in _CROSS:
        return _cross(char, master, level, variant)
    if char in _EQUAL:
        return _equal(char, master, level)
    if char in _INFINITY:
        return _infinity(char, master, level)
    return _grid(char, master, level)
