"""Union, intersection and logical operators with their compound forms."""

from drawing import bar, path, rect, transform
from relations_layout import Frame, angle, circle, cup, dot, plus, rule, subset

_UNION = '∩∪⊌⊍⊎⊓⊔⋒⋓⋔⟃⟄⟈⟉⟒⨿⩀⩁⩂⩃⩄⩅⩆⩇⩈⩉⩊⩋⩌⩍⩎⩏⩐⫙⫚⫛⫝̸⫝'
_WEDGE = '∧∨⊻⊼⊽⋎⋏⟇⟑⩑⩒⩓⩔⩕⩖⩗⩘⩙⩚⩛⩜⩝⩞⩟⩠⩡⩢⩣⩤⩥'
CHARS = _UNION + _WEDGE


def smash(w, t):
    """Two diagonal pairs on either side of a central diamond."""
    return [
        bar(-w * 0.39 + s, -w * 0.39 - s, w * 0.39 + s, w * 0.39 - s, t)
        for s in (-0.123 * w, 0.123 * w)
    ] + [
        bar(-w * 0.39 + s, w * 0.39 + s, w * 0.39 + s, -w * 0.39 + s, t)
        for s in (-0.123 * w, 0.123 * w)
    ]


def _union(c, master, level, variant):
    if c in '⟃⟄⟈⟉':
        striped = c in '⟈⟉'
        f = Frame(master, level, 991 if striped else 679)
        t = f.stroke(0.84)
        w = f.span - (333 * f.scale if striped else 0)
        cs = [subset(w, 482, t)]
        if striped:
            cs = transform(cs, x=(f.span - w) / 2)
            x = -f.span / 2 + min(0.5 * t, 24)
            cs.append(
                path(
                    (x, 440), (x + t, 440), (x + t + 0.23 * f.span, -440), (x + 0.23 * f.span, -440)
                )
            )
        else:
            d = min(482 - 2 * t - 67, 174 + 0.93 * t)
            cs.extend(circle(w * 0.24, 0, d, min(0.84 * t, d * 0.31)))
        return f.finish(c, transform(cs, xx=-1) if c in '⟄⟉' else cs)
    if c in '⩆⩇⩈⩉':
        f = Frame(master, level, 522)
        t = f.stroke(0.75)
        cap = c in '⩇⩉'
        h = 294 + 0.47 * (t - 71)
        space = f.gap(88)
        if c in '⩈⩉':
            space += t + f.gap(37)
        cs = transform(cup(f.span, h, t, cap=cap), y=(space + h) / 2)
        cs += transform(cs, yy=-1)
        if c in '⩈⩉':
            cs.append(rule(0, 0, f.span, t))
        return f.finish(c, cs)
    if c in '⩊⩋':
        f = Frame(master, level, 802)
        t = f.stroke(0.74)
        w = (f.span + t) / 2
        cs = transform(cup(w, 325, t, cap=c == '⩋'), x=(w - t) / 2)
        return f.finish(c, cs + transform(cs, xx=-1))

    top = c in '∩⊓⋒⋔⩀⩃⩄⩍⩎⫙⫚⫛'
    square = c in '⊓⊔⩎⩏'
    closed = c in '⩌⩍⩐'
    extra = 126 if closed or variant else 0
    f = Frame(
        master, level, (644 if square else 814 if c == '⨿' else 607 if c in '⫝̸⫝' else 684) + extra
    )
    density = 0.57 if c in '⋒⋓⩎⩏⫝̸' else 0.70 if c in '⊌⊍⊎⩀⩁⩄⩅⩐' else 0.9
    t = f.stroke(density)
    w = f.span - extra * f.scale
    h = (460 if c in '⟒⫙' else 390 if c in '⫝̸⫝' else 590) + 0.42 * (t - 71)
    a, b = w / 2, h / 2
    if c == '⨿':
        b = 357
        cs = [rule(0, -b + t / 2, w, t)]
        cs.extend(rule(i * 0.31 * w, 0, t, 2 * b) for i in (-1, 1))
        return f.finish(c, transform(cs, y=79))
    cs = cup(w, h, t, square=square)
    if variant:
        for i in (-1, 1):
            cs.append(
                rect(
                    i * (a - t / 2) - t / 2 - extra * f.scale / 2,
                    b - t,
                    i * (a - t / 2) + t / 2 + extra * f.scale / 2,
                    b,
                )
            )
    if closed:
        cs.append(rule(0, b - 0.5 * t, f.span, t))
    if c in '⋒⋓⩎⩏':
        # The inner cup loses area at caption size if the slot grows
        # as fast as the gaps between unrelated strokes.
        space = t + f.gap(58) - 2.4 * f.small
        cs.extend(transform(cup(w - 2 * space, h - space, t, square=square), y=space / 2))
    if c in '⊍⩀':
        cs.append(dot(0, 78, 118 + 0.72 * t))
    if c == '⊌':
        x = w * 0.21
        cs.append(
            path(
                (-x, 73),
                (-0.03 * w, 73 + 0.18 * w),
                (-0.03 * w, 73 + 0.40 * t),
                (x, 73 + 0.40 * t),
                (x, 73 - 0.40 * t),
                (-0.03 * w, 73 - 0.40 * t),
                (-0.03 * w, 73 - 0.18 * w),
            )
        )
    if c == '⊎':
        cs.extend(plus(0, 75, w * 0.43, w * 0.43, min(t, 0.14 * w)))
    if c == '⩁':
        cs.append(rule(0, 75, 0.41 * w, t))
    if c in '⩄⩅':
        cs.extend(
            transform([angle(0.45 * h, 0.45 * w, 0.67 * t)], xx=0, xy=1, yx=1, yy=0, y=0.275 * h)
        )
    if c == '⩐':
        d = 0.478 * w
        cs += transform(smash(d, min(0.46 * t, 0.146 * d)), y=0.02 * h)
    if c in '⋔⟒⫙⫚⫛⫝̸⫝':
        if c in '⫝̸⫝':
            cs = transform(cs, y=-75)
        u = b + 128 if c in '⫝̸⫝' else b
        l = -b + 0.4 * t if c not in '⋔⫚⫛⫝̸⫝' else -b - 110
        if c == '⫚':
            l -= 0.37 * t
            cs.append(rule(0, l + 0.48 * t, 0.49 * w, 0.90 * t))
        if c in '⫚⫛':
            u += 122
        if c in '⫝̸⫝':
            l = -b - 75 + 0.35 * t
        if c == '⫝̸':
            cs.append(bar(-0.48 * w, -b - 118, 0.37 * w, u, 0.83 * t))
        cs.append(rect(-t / 2, l, t / 2, u))
    if top:
        cs = transform(cs, yy=-1)
    if c in '⩂⩃':
        cs.append(rule(0, b + f.gap(64) + t / 2, w, t))
    return f.finish(c, cs)


def wedge(w, h, t, down=False, curved=False):
    return transform([angle(h, w, t, curved)], xx=0, xy=1, yx=1 if down else -1, yy=0)


def _wedges(c, master, level):
    width = 572 if c in '⊻⊼⊽⩡' else 785 if c in '⩕⩖⩤⩥' else 714
    f = Frame(master, level, width)
    w = f.span
    t = f.stroke(0.61 if c in '⩓⩔⩕⩖⩙' else 0.78 if c in '⟇⟑⩚⩛⩜⩝⩤⩥' else 0.89)
    h = (310 if c == '⩡' else 447 if c in '⊻⊼⊽' else 570) + 0.43 * (t - 71)
    a, b = w / 2, h / 2
    down = c in '∨⊻⊽⋎⟇⩒⩔⩖⩛⩝⩡⩢⩣'
    if c in '⩤⩥':
        cs = [
            path((-a, 0.40 * t), (a, 331), (a, -331), (-a, -0.40 * t)),
            path((-a + 1.48 * t, 0), (a - t, 331 - 1.56 * t), (a - t, -331 + 1.56 * t), hole=True),
            rule(0, 0, w - 1.24 * t, t * 0.86),
        ]
        return f.finish(c, transform(cs, xx=-1) if c == '⩥' else cs)
    if c in '⩗⩘':
        cs = [
            path(
                (-a, b),
                (-a + t, b),
                (-a + t, -b + 2 * t),
                (a - 1.42 * t, b),
                (a, b),
                (-a + 0.82 * t, -b),
                (-a, -b),
            )
        ]
        return f.finish(c, transform(cs, xx=-1, yy=-1) if c == '⩘' else cs)
    if c in '⩕⩖':
        cs = transform(wedge(w * 0.71, h, t, down), x=0.145 * w)
        return f.finish(c, cs + transform(cs, xx=-1))
    if c == '⩙':
        cs = transform(wedge(w, 0.846 * h, t, down=True), y=0.102 * h)
        return f.finish(c, cs + transform(cs, yy=-1))
    cs = wedge(0.90 * w if c in '⩜⩝' else w, h, t, down, c in '⋎⋏')
    if c in '⩓⩔':
        cs += transform(wedge(0.46 * w, h * 0.46, t, down), y=(1 if down else -1) * 0.27 * h)
    if c in '⟇⟑':
        cs.append(dot(0, 0.24 * h * (1 if down else -1), 81 + 0.48 * t))
    if c in '⩑⩒':
        cs.append(dot(0, b + f.gap() + 63, 81 + 0.61 * t))
    if c in '⩚⩛':
        cs.append(rule(0, 0, 0.88 * t, h))
    if c in '⩜⩝':
        cs.append(rule(0, -0.16 * h if not down else 0.16 * h, w, 0.88 * t))
    if c in '⊻⊼⊽⩞⩟⩠⩡⩢⩣':
        above = c in '⊼⊽⩞⩢'
        n = 2 if c in '⩞⩠⩢⩣' else 1
        g = f.gap(65)
        for i in range(n):
            cs.append(rule(0, (1 if above else -1) * (b + (i + 1) * (g + t) - t / 2), w, t))
        cs = transform(cs, y=(-1 if above else 1) * 0.5 * n * (g + t))
    return f.finish(c, cs)


def draw(char, master, level, variant=''):
    if char in _UNION:
        return _union(char, master, level, variant)
    return _wedges(char, master, level)
