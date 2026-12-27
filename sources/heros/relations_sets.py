"""Set membership, repeated comparisons, assertion bars and vertical signs."""

from drawing import bar, path, rect, transform
from relations_layout import Frame, angle, circle, dot, negation, rule, subset, wave


_MEMBER = '∈∉∊∋∌∍⋲⋳⋴⋵⋶⋷⋸⋹⋺⋻⋼⋽⋾⋿'
_VERTICALS = '∕∖∣∤∥∦⫮⫯⫰⫱⫲⫳⫴⫵⫻⫽⫾'
_TACK = '⊢⊣⊤⊥⊦⊧⊨⊩⊪⊫⊬⊭⊮⊯⫞⫟⫠⫡⫢⫣⫤⫥⫦⫧⫨⫩⫪⫫⫬⫭'
_MULTI = '≪≫⪡⪢⪣⪤⪥⪻⪼⋘⋙⋐⋑⫗⫘⫷⫸'
CHARS = _MEMBER + _VERTICALS + _TACK + _MULTI


def _member(c, master, level, variant):
    compact = c in '∊∍⋴⋷⋼⋾' or 'compact' in variant
    mirror = c in '∋∌∍⋺⋻⋼⋽⋾'
    long = c in '⋲⋺'
    w = 452 if compact else 679 if long or c == '⋿' else 562
    f = Frame(master, level, w)
    t = f.stroke(0.6 if compact or c == '⋹' else 0.78 if c in '∉∌' else 0.93)
    a = f.span / 2 - (54 * f.scale if long else 0)
    b = (222 if compact else 291) + 0.21 * (t - 71)
    cs = [subset(2 * a, 2 * b, t, c == '⋿')]
    if c == '⋹':
        cs += [rect(-a + 0.32 * t, y - t / 2, a, y + t / 2) for y in (-b * 0.29, b * 0.29)]
    else:
        left = -a - 108 * f.scale if long else -a + 0.38 * t
        cs.append(rect(left, -t / 2, a, t / 2))
    if c in '⋳⋴⋻⋼':
        cs.append(rect(a - 0.86 * t, -0.43 * b, a, 0.43 * b))
    if c == '⋵':
        r = 39 + 0.32 * t
        cs.append(dot(a - r, b + f.gap() + r, 2 * r))
    if c in '⋶⋷⋸⋽⋾':
        cs.append(rule(0, (b + f.gap(79) + t / 2) * (-1 if c == '⋸' else 1), a * 2, t))
    if long:
        cs = transform(cs, x=54 * f.scale)
    if mirror:
        cs = transform(cs, xx=-1)
    if c in '∉∌':
        cs.append(
            negation(
                0,
                2 * b + (138 if compact else 186),
                t,
                vertical='vertical' in variant,
                x=a * (-0.20 if mirror else 0.20),
                lean=0.23,
            )
        )
    return f.finish(c, cs)


_BAR_WIDTH = {
    '∣': 173,
    '∥': 360,
    '∤': 431,
    '⫮': 431,
    '∦': 616,
    '∕': 403,
    '∖': 403,
    '⫽': 590,
    '⫻': 777,
    '⫯': 376,
    '⫰': 376,
    '⫱': 472,
    '⫲': 572,
    '⫳': 572,
    '⫴': 547,
    '⫵': 735,
    '⫾': 385,
}


def _bars(c, master, level, variant):
    compact = variant == 'compact'
    f = Frame(master, level, 331 if compact and c == '∖' else _BAR_WIDTH[c])
    t = f.stroke(0.78 if c in '⫴⫵⫻⫽' else 0.90 if c in '∥∦⫲⫳⫾' else 1)
    a = f.span / 2
    b = (334 if compact else 440) + 0.34 * (t - 71)
    if c in '⫯⫰⫱':
        b = 477 if c == '⫱' else 372
        r = min(a, 126 + 0.27 * t)
        cs = circle(0, b - r, 2 * r, 0.66 * t)
        cs.append(rule(0, -r + 0.16 * t, t, 2 * b - 2 * r + 0.32 * t))
        if c == '⫱':
            cs.append(rule(0, -b + t / 2, 2 * a, t))
        if c != '⫯':
            cs = transform(cs, yy=-1)
        return f.finish(c, cs)
    if c == '⫾':
        return f.finish(
            c,
            [
                rect(-a, -307, a, 307),
                path(
                    (-a + t, -307 + t),
                    (a - t, -307 + t),
                    (a - t, 307 - t),
                    (-a + t, 307 - t),
                    hole=True,
                ),
            ],
        )
    count = 3 if c in '⫻⫴⫵' else 2 if c in '∥∦⫲⫳⫽' else 1
    run = (111 if not compact else 72) * f.scale if c in '∕∖⫽⫻' else 0
    if c == '∖':
        run *= -1
    pitch = (
        min(191 * f.scale + 0.41 * (t - 71), max(1, (f.span - t - 2 * abs(run)) / (count - 1)))
        if count > 1
        else 0
    )
    if c == '∥':
        # Open the inner edges in dark, narrow settings. Keep the two
        # outside edges in place and the full height of the paired bars.
        relief = max(0, (64 - (pitch - t)) / 2)
        t -= relief
        pitch += relief
    cs = []
    for i in range(count):
        x = (i - (count - 1) / 2) * pitch
        cs.append(
            path(
                (x - run - t / 2, -b),
                (x - run + t / 2, -b),
                (x + run + t / 2, b),
                (x + run - t / 2, b),
            )
        )
    if c in '∤∦⫮':
        s = 1 if c != '⫮' else -1
        cs.append(bar(-0.81 * a, -s * 0.92 * a, 0.81 * a, s * 0.92 * a, 0.78 * t))
    if c in '⫲⫵':
        cs.append(rule(0, 0, f.span, t))
    elif c == '⫳':
        cs.append(wave(f.span, 65 + t, t))
    return f.finish(c, cs)


def _small_s(w, h, t):
    x, y = w / 2, h / 2
    return path(
        (x, 0.48 * y),
        (0.92 * x, y, 0.49 * x, y, 0.04 * x, y),
        (-0.55 * x, y, -x, 0.74 * y, -x, 0.39 * y),
        (-x, -0.26 * y, x - t, -0.10 * y, x - t, -0.44 * y),
        (x - t, -0.87 * y, -x + t, -0.85 * y, -x + t, -0.4 * y),
        (-x, -0.4 * y),
        (-x, -0.85 * y, -0.48 * x, -y, 0, -y),
        (0.6 * x, -y, x, -0.78 * y, x, -0.4 * y),
        (x, 0.28 * y, -x + t, 0.10 * y, -x + t, 0.43 * y),
        (-x + t, 0.8 * y, x - t, 0.82 * y, x - t, 0.48 * y),
    )


def _tacks(c, master, level):
    double = c in '⊩⊫⊮⊯⫣⫥⫦'
    w = 476 if c in '⊦⊧⫞' else 836 if double or c == '⊪' else 572 if c in '⫬⫭' else 756
    f = Frame(master, level, w)
    t = f.stroke(0.80 if double or c in '⊪⫢⫬⫭' else 0.92)
    a = f.span / 2
    b = 327 + 0.22 * (t - 71)
    step = t + f.gap(107)
    if c in '⊤⊥⫟⫠⫡⫧⫨⫩⫪⫫':
        short = c in '⫟⫠⫧⫨⫩'
        if short:
            b = 191 + 0.25 * (t - 71)
        cs = [rule(0, b - t / 2, 2 * a, t)]
        for x in (-step / 2, step / 2) if c in '⫪⫫' else (0,):
            cs.append(rect(x - t / 2, -b, x + t / 2, b - t * 0.48))
        if c in '⫧⫨':
            cs.append(rule(0, b + step - t / 2, 2 * a, t))
            cs = transform(cs, y=-step / 2)
        if c == '⫩':
            cs = transform(cs, y=-b - f.gap(99) / 2)
            cs.extend(transform(cs, yy=-1))
        if c in '⊥⫠⫡⫨⫫':
            cs = transform(cs, yy=-1)
        if c == '⫡':
            cs.extend(
                transform(
                    [_small_s(149 * f.scale + 0.30 * t, 265, 22 + 0.22 * t)], x=0.64 * a, y=-34
                )
            )
    elif c in '⫬⫭':
        cs = [
            rule(0, t / 2 + f.gap(59), 2 * a, t),
            rule(0, -t / 2, 2 * a, t),
            rect(a - t, -t - 76, a, t * 0.5 + f.gap(59)),
        ]
        if c == '⫭':
            cs = transform(cs, xx=-1)
    else:
        poles = 3 if c == '⊪' else 2 if double else 1
        rows = 3 if c == '⫢' else 2 if c in '⊧⊨⊫⊭⊯⫤⫥' else 1
        pitch = min(step, 0.25 * f.span)
        xs = [-a + t / 2 + i * pitch for i in range(poles)]
        cs = [rect(x - t / 2, -b, x + t / 2, b) for x in xs]
        u = xs[0 if c == '⫦' else -1]
        for j in range(rows):
            y = (j - (rows - 1) / 2) * step
            cs.append(rect(u, y - t / 2, a, y + t / 2))
        if c in '⊬⊭⊮⊯':
            cs.append(negation(0, b * 2 + 71, t, x=(u + a) / 2, lean=0.27 if double else 0.32))
        if c in '⊣⫞⫣⫤⫥':
            cs = transform(cs, xx=-1)
    return f.finish(c, cs)


def _multiple(c, master, level):
    if c in '⫗⫘':
        f = Frame(master, level, 1329)
        t = f.stroke(0.85)
        gap = f.gap(78)
        w = (f.span - gap) / 2
        left = transform([subset(w, 482, t)], xx=-1, x=-(w + gap) / 2)
        cs = left + transform(left, xx=-1)
        if c == '⫘':
            cs.append(rule(0, 0, 0.38 * f.span, t))
        return f.finish(c, cs)
    if c in '⋐⋑':
        f = Frame(master, level, 679)
        t = f.stroke(0.68)
        h = 515 + 0.57 * (t - 71)
        u = 0.79 * t
        step = u + f.gap(64)
        cs = [subset(f.span, h, u)]
        cs += transform([subset(f.span - step, h - 2 * step, u)], x=step / 2)
        return f.finish(c, transform(cs, xx=-1) if c == '⋑' else cs)
    n = 3 if c in '⋘⋙⫷⫸' else 2
    nested = c in '⪡⪢⫷⫸'
    w = 1151 if c in '⋘⋙' else 928 if n == 3 else 696 if c == '⪤' else 1103 if c == '⪥' else 854
    f = Frame(master, level, w)
    t = f.stroke(0.54 if n == 3 or c == '⪤' else 0.65)
    a, b = f.span / 2, 250 + 0.29 * (t - 71)
    if c in '⪤⪥':
        gap = f.gap(87) if c == '⪥' else -0.63 * f.span
        d = (f.span - gap) / 2
        cs = transform([angle(d, 2 * b, t)], x=(f.span - d) / 2)
        cs += transform(cs, xx=-1)
    elif nested:
        cs = []
        # Maintain space measured across the diagonals. Fixed horizontal
        # spacing nearly closes the white in a dark, nested triple.
        pitch = f.span / (n + 0.55) + (0.68 if n == 3 else 0.47) * t
        for i in range(n):
            d = f.span - i * pitch
            cs += transform([angle(d, d * 0.96 + t, t)], x=a - d / 2)
    else:
        curved = c in '⪻⪼'
        pitch = f.span / (n + 0.71) + (0.53 if curved else 0.38 if n == 2 else 0) * t
        d = f.span - (n - 1) * pitch
        cs = []
        for i in range(n):
            cs.extend(transform([angle(d, 2 * b, t, curved)], x=-a + d / 2 + i * pitch))
        if c == '⪣':
            cs = transform(cs, y=(t + f.gap()) / 2)
            cs.append(rule(0, -b - f.gap() / 2, f.span, t))
    if c in '≫⋙⪢⪼⫸':
        cs = transform(cs, xx=-1)
    return f.finish(c, cs)


def draw(char, master, level, variant=''):
    if char in _MEMBER:
        return _member(char, master, level, variant)
    if char in _VERTICALS:
        return _bars(char, master, level, variant)
    if char in _TACK:
        return _tacks(char, master, level)
    return _multiple(char, master, level)
