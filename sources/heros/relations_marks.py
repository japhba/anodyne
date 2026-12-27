"""Mapping signs, mathematical waves, lozenges and error bars."""

from drawing import path, rect, transform
from relations_layout import Frame, circle, dot, rule, wave
from relations_arrows import orient, shaft
from relations_sets import _bars, _tacks

_CURL = '∾∿≀≬⊰⊱'
_MAP = '⊶⊷⊸⟜⧟'
_BARS = '⟂⟊⟋⟌⟍⟘⟙⟚⟛⟝⟞⟟⧢⧴⧵⧶⧷'
_DIAMOND = '⋄⟐⟠⟡⟢⟣⧫'
_ERRORS = '⧠⧪⧬⧭⧮⧯⧰⧱⧲⧳'
CHARS = _CURL + _MAP + _BARS + _DIAMOND + _ERRORS


def _curl(c, master, level):
    width = {'∾': 696, '∿': 667, '≀': 266, '≬': 381}.get(c, 589)
    f = Frame(master, level, width)
    w, t = f.span, f.stroke(0.73)
    a = w / 2
    if c == '≀':
        cs = transform([wave(503, w, t)], xx=0, xy=-1, yx=1, yy=0)
    elif c == '≬':
        h = 376 + 0.41 * (t - 71)
        u = min(t, 0.59 * a)
        outer = -1.54 * a + 0.33 * u
        inner = outer + u
        cs = [
            path(
                (a, h),
                (a - u, h),
                (outer, 0.29 * h, outer, -0.29 * h, a - u, -h),
                (a, -h),
                (inner, -0.28 * h, inner, 0.28 * h, a, h),
            )
        ]
        cs += transform(cs, xx=-1)
    elif c in '⊰⊱':
        b = 278 + 0.26 * (t - 71)
        u = 0.90 * t
        x = 0.04 * w
        y = b * 0.69
        cs = [
            path(
                (-a, -0.4 * t),
                (-a, 0.4 * t),
                (0.92 * x, 0.32 * b, a - u, 0.25 * b, a - u, y),
                (a - u, b - u * 0.72, x + u, b - u * 0.52, x + u, 0.6 * b),
                (x, 0.6 * b),
                (x, 1.17 * b, a, 1.2 * b, a, y),
                (a, 0.18 * b, 0.29 * a, 0.11 * b, -0.31 * a + 0.29 * t, 0),
                (0.29 * a, -0.11 * b, a, -0.18 * b, a, -y),
                (a, -1.2 * b, x, -1.17 * b, x, -0.6 * b),
                (x + u, -0.6 * b),
                (x + u, -b + u * 0.52, a - u, -b + u * 0.72, a - u, -y),
                (a - u, -0.25 * b, 0.92 * x, -0.32 * b, -a, -0.4 * t),
            )
        ]
        if c == '⊱':
            cs = transform(cs, xx=-1)
    else:
        # Draw one edge through the two changes of curvature. The other
        # edge is its half turn, including the cut across the terminal.
        sine = c == '∿'
        b = (267 if sine else 151) + 0.29 * (t - 71)
        x = a * 0.53
        u = min(0.40 * a, t)
        if sine:
            edge = [
                (-a, 0),
                (-a, 0.71 * b, -0.94 * a, b, -x, b),
                (0.14 * a, b, 0.02 * a, -b + u, x, -b + u),
                (0.85 * a, -b + u, a - u, -0.58 * b, a - u, 0),
            ]
        else:
            edge = [
                (-x, -b),
                (-a, -b, -a, 0.94 * b, -x, b),
                (-0.04 * a, b, 0.06 * a, -b + u, x, -b + u),
                (a - u, -b + u, a - u, b - u, x, b - u),
            ]
        cs = [path(*edge, *(tuple(-v for v in node) for node in edge))]
    return f.finish(c, cs)


def _mapping(c, master, level):
    f = Frame(master, level, 796 if c == '⊸' else 914)
    w, t = f.span, f.stroke(0.78)
    a = w / 2
    r = 0.18 * w if c == '⊸' else 0.17 * w
    if c == '⟜':
        r = 0.196 * w
    u = min(t, 0.61 * r)
    cs = circle(-a + r, 0, 2 * r, u)
    x = a if c in '⊸⟜' else a - 2 * r + 0.59 * u
    cs.append(rect(-a + 2 * r - 0.41 * u, -t / 2, x, t / 2))
    if c in '⊶⊷':
        cs.append(dot(a - r, 0, 2 * r))
    if c == '⧟':
        cs += circle(a - r, 0, 2 * r, u)
    if c in '⊸⊷':
        cs = transform(cs, xx=-1)
    return f.finish(c, cs)


def _bars_and_tacks(c, master, level, variant):
    if c == '⟂':
        g = _tacks('⊥', master, level)
        g.name = c
        return g
    if c in '⧵⧶':
        g = _bars('∖' if c == '⧵' else '∕', master, level, variant)
        g.name = c
        if c == '⧶':
            f = Frame(master, level, 403)
            t = f.t
            g.contours.append(rule(g.width / 2, 816 + 0.55 * (t - 71), f.span, t * 0.87))
        return g
    width = {
        '⟊': 361,
        '⟋': 855,
        '⟌': 411,
        '⟍': 855,
        '⟚': 1309,
        '⟛': 1309,
        '⟝': 876,
        '⟞': 876,
        '⟟': 383,
        '⧢': 845,
        '⧴': 917,
        '⧷': 539,
    }.get(c, 756)
    f = Frame(master, level, width)
    t = f.stroke(0.83)
    a = f.span / 2
    if c in '⟊⧷':
        if c == '⧷':
            u = 0.54 * a
            cs = [path((-u - t / 2, 440), (-u + t / 2, 440), (u + t / 2, -440), (u - t / 2, -440))]
        else:
            cs = [rule(0, 0, t, 880)]
        cs += [rule(0, 0, 2 * a, t)]
    elif c in '⟋⟍':
        s = 1 if c == '⟋' else -1
        cs = [
            path((-a, -327 * s), (-a + 1.49 * t, -327 * s), (a, 327 * s), (a - 1.49 * t, 327 * s))
        ]
    elif c == '⟌':
        cs = [
            path(
                (-a, -408),
                (0.37 * a, -91, 0.37 * a, 290, -a, 532 - t),
                (-a, 532),
                (a, 532),
                (a, 532 - t),
                (-a + t, 532 - t),
                (0.37 * a + t, 283, 0.37 * a + t, -93, -a + t, -408),
            )
        ]
    elif c in '⟘⟙':
        cs = [rule(0, 94, t, 782), rule(0, -297 + t / 2, 2 * a, t)]
        if c == '⟙':
            cs = transform(cs, yy=-1, y=188)
    elif c in '⟚⟛':
        x = (t + f.gap(112)) / 2
        y = 124 if c == '⟚' else 0
        cs = [rule(x, 0, t, 654), rect(x, y - t / 2, a, y + t / 2)]
        if c == '⟚':
            cs.append(rect(x, -y - t / 2, a, -y + t / 2))
        cs += transform(cs, xx=-1)
    elif c in '⟝⟞':
        cs = [rule(0, 0, 2 * a, t), rule((-1 if c == '⟝' else 1) * (a - t / 2), 0, t, 454)]
    elif c == '⟟':
        u = min(0.64 * a, t)
        cs = circle(0, 372 - a, 2 * a, u)
        cs += [rect(-t / 2, -372, t / 2, 372 - 2 * a + 0.41 * u), rule(0, -372 + t / 2, 2 * a, t)]
    elif c == '⧢':
        cs = [rule(0, -211 + t / 2, 2 * a, t)]
        cs += [rule(x, 0, t, 422) for x in (t / 2 - a, 0, a - t / 2)]
    else:
        d = 86 + 0.70 * t
        cs = shaft(-a + d + f.gap(77), a, t, 188)
        cs.extend(dot(-a + d / 2, i * 171, d) for i in (-1, 1))
    return f.finish(c, cs)


def _diamond_path(a, b, curved=False, hole=False):
    if not curved:
        return path((0, b), (a, 0), (0, -b), (-a, 0), hole=hole)
    r = 0.33
    return path(
        (0, b),
        (r * a, 0.49 * b, 0.49 * a, r * b, a, 0),
        (0.49 * a, -r * b, r * a, -0.49 * b, 0, -b),
        (-r * a, -0.49 * b, -0.49 * a, -r * b, -a, 0),
        (-0.49 * a, r * b, -r * a, 0.49 * b, 0, b),
        hole=hole,
    )


def _diamonds(c, master, level):
    curved = c in '⟡⟢⟣'
    tick = c in '⟢⟣'
    width = 589 if c in '⋄⟠⧫' else 862 if c == '⟐' else 939 if tick else 802
    f = Frame(master, level, width)
    allowance = 168 * f.scale if tick else 0
    a = (f.span - allowance) / 2
    b = 357 if c in '⟠⧫' else a
    t = f.stroke(0.73)
    cs = [_diamond_path(a, b, curved)]
    if c != '⧫':
        cs.append(_diamond_path(a - 1.34 * t, b - 1.38 * t, curved, True))
    if c == '⟠':
        cs.append(rule(0, 0, 2 * a - 1.27 * t, t))
    if c == '⟐':
        cs.append(dot(0, 0, 82 + 0.61 * t))
    if tick:
        cs.append(rect(a - t, -t / 2, a + allowance, t / 2))
        cs = transform(cs, x=-allowance / 2)
        if c == '⟢':
            cs = transform(cs, xx=-1)
    return f.finish(c, cs)


def _errors(c, master, level):
    square = c in '⧠⧮⧯'
    diamond = c in '⧪⧰⧱'
    black = c in '⧪⧭⧯⧱⧳'
    f = Frame(master, level, 638 if c in '⧮⧯' else 798 if diamond else 764)
    t = f.stroke(0.79)
    a = f.span / 2
    u = a - t
    if square:
        if c == '⧠':
            cs = [path((-a, a), (u, a), (a, a - 0.59 * t), (a, -a), (-u, -a), (-a, -a + 0.59 * t))]
            # The bevel casts a broader edge along the top and left.
            v, z = a - 1.42 * t, a - 0.82 * t
            cs.append(path((-v, -z), (-v, v), (z, v), (z, -z), hole=True))
        else:
            cs = [rule(0, 0, 2 * a, 2 * a)]
            if not black:
                cs.append(path((-u, -u), (-u, u), (u, u), (u, -u), hole=True))
    elif diamond:
        cs = [_diamond_path(a, a)]
        if not black:
            cs.append(_diamond_path(a - 1.39 * t, a - 1.39 * t, hole=True))
    else:
        cs = [dot(0, 0, 2 * a)] if black else circle(0, 0, 2 * a, t)
    if c == '⧠':
        return f.finish(c, cs)
    if c in '⧪⧬⧭':
        h = 489 + 0.26 * (t - 71)
        cs = transform(cs, y=h - a)
        # Keep the apex below the figure and the shaft in its wall.
        arrow = shaft(-h, h - 2 * a + t / 2, t * 0.88, min(167, h - a), left=2, right=0)
        cs += orient(arrow, True)
    else:
        h = 470 + 0.24 * (t - 71)
        cap = min(424, f.span * 0.78)
        for i in (-1, 1):
            cs.append(rule(0, i * (h - t / 2), cap, t))
            cs.append(rule(0, i * (h + a - t) / 2, t, h - a + t * 0.24))
    return f.finish(c, cs)


def draw(char, master, level, variant=''):
    if char in _CURL:
        return _curl(char, master, level)
    if char in _MAP:
        return _mapping(char, master, level)
    if char in _BARS:
        return _bars_and_tacks(char, master, level, variant)
    if char in _DIAMOND:
        return _diamonds(char, master, level)
    return _errors(char, master, level)
