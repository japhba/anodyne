"""Circular, square and triangular operators in the 1000-unit math design."""

from drawing import bar, path, rect, ring, transform
from relations_layout import Frame, angle, circle, dot, plus, rule
from relations_sets import _small_s

_CIRCLES = '⊕⊖⊗⊘⊙⊚⊛⊜⊝⦵⦶⦷⦸⦹⦺⦼⦽⦾⦿⧀⧁⧂⧃⨶⨷⨸'
_SQUARES = '⊞⊟⊠⊡⧄⧅⧆⧇⧈⧉⟤⟥'
_TRIANGLES = '⧊⧋⧌⧍⨹⨺⨻⟁'
_EMPTY = '∅⦰⦱⦲⦳⦴⦻'
CHARS = _CIRCLES + _SQUARES + _TRIANGLES + _EMPTY


def _frame(master, level, width):
    # Condense a circle in both dimensions. Reduce the width excursion
    # so the resulting diameter remains readable beside a tall figure.
    w, d, g, o = master
    return Frame((w, 100 - 0.52 * (100 - d), g, o), level, width)


def _asterisk(d, t):
    a = d / 2
    return [bar(-a * u, -a * v, a * u, a * v, t) for u, v in ((0, 1), (0.866, 0.5), (0.866, -0.5))]


def _circled(c, master, level, variant):
    extra = {'⦵': 244, '⧂': 284, '⧃': 215, '⨶': 92, '⨷': 92}.get(c, 0)
    f = _frame(master, level, 836 + extra)
    a = (f.span - (0 if c in '⨶⨷' else extra * f.scale)) / 2
    t = f.stroke(0.65 if c in '⨷⧀⧁⦼⊜⨸' else 0.79)
    b = a - t
    u = min(t, 0.35 * b)
    cs = circle(0, 0, 2 * a, t)
    together = b + 0.49 * t
    inside = b * 0.78
    if c in '⊕⊗⨶⨷':
        size = together if not variant and c in '⊕⊗' else inside
        if c == '⨷':
            mid = b - f.gap(67)
            cs.extend(circle(0, 0, 2 * mid, t * 0.89))
            size = 0.77 * (mid - 0.89 * t)
            u = min(u, 0.47 * size)
        if c == '⨶':
            cs += transform(
                [angle(0.45 * a, a, 0.79 * u)], xx=0, xy=1, yx=-1, yy=0, y=a + f.gap() + 0.225 * a
            )
        cs.extend(plus(0, 0, 2 * size, 2 * size, u if variant or c in '⨶⨷' else t, c != '⊕'))
    elif c in '⊖⦵⊝⦺':
        wide = {'⊖': together, '⦵': f.span / 2, '⊝': inside, '⦺': together}[c]
        cs.append(rule(0, 0, 2 * wide, t))
        if c == '⦺':
            cs.append(rect(-t / 2, 0, t / 2, together))
    elif c in '⊘⦸':
        x = together * 0.7071 * (1 if c == '⊘' else -1)
        cs.append(bar(-x, -together * 0.7071, x, together * 0.7071, t))
    elif c in '⊙⦿':
        cs.append(dot(0, 0, (b + t * 0.96) * (1.02 if c == '⦿' else 0.53)))
    elif c in '⊚⦾':
        d = b * (1.32 if c == '⦾' else 1.01)
        cs += circle(0, 0, d, min(0.90 * t, 0.31 * d))
    elif c == '⊛':
        cs.extend(_asterisk(inside * 1.93, u * 0.82))
    elif c == '⊜':
        width = 2 * together if variant else 1.33 * b
        cs.extend(rule(0, s * 0.31 * b, width, u) for s in (-1, 1))
    elif c in '⦶⦽':
        if c == '⦶':
            cs.append(rule(0, 0, t, 2 * together))
        else:
            top = a + 232
            cs += [
                rect(-t / 2, -a - 116, t / 2, top - t * 0.41),
                path(
                    (0, top),
                    (164, top - 140),
                    (164 - 0.42 * t, top - 140 - 0.42 * t),
                    (0, top - 0.91 * t),
                    (-164 + 0.42 * t, top - 140 - 0.42 * t),
                    (-164, top - 140),
                ),
            ]
    elif c in '⦷⦹':
        if c == '⦷':
            cs.extend(rule(s * 0.31 * b, 0, u, b * 1.33) for s in (-1, 1))
        else:
            cs.extend([rule(0, -0.49 * b, b * 1.18, u), rect(-u / 2, -0.49 * b, u / 2, b * 0.69)])
    elif c in '⦼⨸':
        r = 0.19 * b
        sign = [rule(0, 0, b * 1.31, 0.88 * u)]
        sign.extend(dot(0, i * 0.51 * b, r * 2) for i in (-1, 1))
        if c == '⦼':
            sign = transform(sign, xx=0.7071, xy=-0.7071, yx=0.7071, yy=0.7071)
        cs.extend(sign)
    elif c in '⧀⧁':
        cs.extend(transform([angle(1.09 * b, 0.95 * b, 0.88 * u)], xx=-1 if c == '⧁' else 1))
    elif c == '⧂':
        radius = 0.5 * (extra * f.scale - f.gap(61))
        cs.extend(
            circle(f.span / 2 + extra * f.scale / 2 - radius, 0, radius * 2, min(t, 0.63 * radius))
        )
        cs = transform(cs, x=-extra * f.scale / 2)
    elif c == '⧃':
        cs.extend(rect(a - t, y - u * 0.44, a + extra * f.scale, y + u * 0.44) for y in (-83, 83))
        cs = transform(cs, x=-extra * f.scale / 2)
    if c == '⨶':
        cs = transform(cs, y=-68)
    return f.finish(c, cs)


def _squared(c, master, level):
    extra = 193 if c == '⧉' else 153 if c in '⟤⟥' else 0
    f = _frame(master, level, 756 + extra)
    a = (f.span - extra * f.scale) / 2
    t = f.stroke(0.76)
    b = a - t
    x = b + 0.5 * t
    if c == '⧉':
        a *= 0.85
        b = a - t
    cs = [rect(-a, -a, a, a), path((-b, -b), (b, -b), (b, b), (-b, b), hole=True)]
    if c == '⊞':
        cs.extend(plus(0, 0, 2 * x, 2 * x, t))
    elif c == '⊟':
        cs.append(rule(0, 0, 2 * x, t))
    elif c in '⊠⧄⧅':
        v = 1 if c == '⧄' else -1
        cs.append(bar(-x, -v * x, x, v * x, t * 0.93))
        if c == '⊠':
            cs.append(bar(-x, -x, x, x, t * 0.93))
    elif c == '⊡':
        cs.append(dot(0, 0, (b + t * 0.96) * 0.61))
    elif c == '⧆':
        cs.extend(_asterisk(b * 1.47, min(0.35 * b, 0.84 * t)))
    elif c in '⧇⧈':
        d = 1.15 * b
        u = min(0.29 * d, 0.92 * t)
        if c == '⧇':
            cs.extend(circle(0, 0, d, u))
        else:
            cs += [
                rule(0, 0, d, d),
                path(
                    (u - d / 2, u - d / 2),
                    (d / 2 - u, u - d / 2),
                    (d / 2 - u, d / 2 - u),
                    (u - d / 2, d / 2 - u),
                    hole=True,
                ),
            ]
    elif c == '⧉':
        z = f.span / 2 - a
        cs = transform(cs, x=-z, y=z) + transform(cs, x=z, y=-z)
    elif c in '⟤⟥':
        cs.append(rect(x, -t / 2, a + extra * f.scale, t / 2))
        cs = transform(cs, x=-extra * f.scale / 2)
        if c == '⟤':
            cs = transform(cs, xx=-1)
    return f.finish(c, cs)


def _empty(c, master, level, variant):
    f = _frame(master, level, 590 if variant else 838)
    a = f.span / 2
    b = 360 if variant else a
    t = f.stroke(0.83)
    r = a - t * 0.54
    y = b - t * 0.54
    cs = ring(-r, -y, r, y, t, t, 0.60 if variant else 0.55228475)
    d = a - t * 0.37
    if variant:
        d = 0.66 * a
        b += 124
    u = 0.90 * t
    if c != '⦰':
        cs.append(bar(-d, -b + 0.36 * t, d, b - 0.36 * t, u))
    if c in '⦰⦻':
        cs.append(bar(d, -b + 0.36 * t, -d, b - 0.36 * t, u))
    if c == '⦱':
        cs.append(rule(0, b + f.gap(74) + t / 2, 1.37 * a, t))
    if c == '⦲':
        radius = 73 + 0.39 * t
        cs += circle(0, b + f.gap(49) + radius, 2 * radius, min(radius * 0.6, 0.75 * t))
    if c in '⦳⦴':
        s = 1 if c == '⦳' else -1
        m = b + f.gap(98) + 0.41 * t
        x = 0.69 * a
        k = 78 + 0.54 * t
        cs.extend(
            transform(
                [
                    path(
                        (-x, m + 0.4 * t),
                        (x - k, m + 0.4 * t),
                        (x - k * 1.15, m + k),
                        (x, m),
                        (x - k * 1.15, m - k),
                        (x - k, m - 0.4 * t),
                        (-x, m - 0.4 * t),
                    )
                ],
                xx=s,
            )
        )
    return f.finish(c, transform(cs, y=77 if c == '∅' else -56 if c in '⦲⦳⦴' else 0))


def _triangle(a, h, t):
    return [
        path((-a, 0), (-0.34 * t, h), (0.34 * t, h), (a, 0)),
        path((-a + 1.5 * t, t), (a - 1.5 * t, t), (0, h - 1.57 * t), hole=True),
    ]


def _triangles(c, master, level):
    f = _frame(master, level, 961 if c == '⧍' else 868)
    a = (f.span - (116 * f.scale if c == '⧍' else 0)) / 2
    h = 2 * a * 0.974
    t = f.stroke(0.68 if c in '⟁⧌⨹⨺⨻' else 0.82)
    cs = _triangle(a, h, t)
    if c == '⧊':
        d = 74 + 0.67 * t
        cs.append(dot(0, h + f.gap() + d / 2, d))
    elif c == '⧋':
        cs.append(rule(0, -f.gap() - t / 2, 2 * a, t))
    elif c == '⧍':
        cs.append(rule(0, t / 2, f.span, t))
    elif c == '⟁':
        b = h * 0.256
        cs += transform(_triangle(b * 0.53, b * 1.05, min(0.58 * t, 0.18 * b)), y=h * 0.251)
    else:
        size = h * 0.31
        if c == '⧌':
            cs += transform([_small_s(size * 0.73, size, min(0.66 * t, 0.21 * size))], y=0.365 * h)
        elif c == '⨺':
            cs.append(rule(0, h * 0.35, size, min(t, 0.33 * size)))
        else:
            cs.extend(plus(0, h * 0.35, size * 0.91, size * 0.91, min(t, 0.29 * size), c == '⨻'))
    return f.finish(c, transform(cs, y=-h / 2 + (0 if c in '⧊⧌' else 70)))


def draw(char, master, level, variant=''):
    if char in _CIRCLES:
        return _circled(char, master, level, variant)
    if char in _SQUARES:
        return _squared(char, master, level)
    if char in _EMPTY:
        return _empty(char, master, level, variant)
    return _triangles(char, master, level)
