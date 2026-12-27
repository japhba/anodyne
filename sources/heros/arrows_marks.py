"""Small phonetic arrows and the two rows of stretchable mathematical accents."""

from drawing import path, rect, transform
from geom import Glyph
from relations_arrows import orient, shaft
from relations_layout import Frame, angle
from relations_logic import wedge


def _filled(w, h, t, both=False):
    a, b = w / 2, h / 2
    x = a - min(0.35 * w if both else 0.49 * w, 0.70 * h)
    y = min(0.30 * h, 0.5 * t)
    start = [(x, y), (x, b), (a, 0), (x, -b), (x, -y)]
    if both:
        return [path(*start, *((-u, -v) for u, v in start))]
    return [path((-a, y), *start, (-a, -y))]


def _wide(name, c, variant, master):
    level = int(variant[-1]) if variant.startswith('ssty') else 0
    f = Frame(master, level)
    # The unencoded size variants have positive advances, unlike a mark
    # or its ssty substitutes. All use the same shaft as their extender.
    part = variant.startswith('s0') or variant == 'x'
    span = (
        600
        if variant == 'x'
        else 448 + 340 * int(variant[-1])
        if part
        else {'\u20e1': 597, '\u20ea': 592}.get(c, (448, 515, 540)[level])
    )
    below = c in '\u20ec\u20ed\u20ee\u20ef'
    y = -128 if below else 286 if c == '\u20ea' else 700 + 11 * level
    t = 0.94 * f.stroke(0.72) + 1.12 * f.small
    if variant == 'x':
        cs = [rect(0, -t / 2, span, t / 2)]
    else:
        left = c in '\u20d0\u20d6\u20e1\u20ea\u20ed\u20ee'
        right = c in '\u20d1\u20d7\u20e1\u20ec\u20ef'
        barb = 1 if c in '\u20d0\u20d1' else -1 if c in '\u20ec\u20ed' else 2
        h = 125 if barb != 2 else 108 if c == '\u20e1' else 118
        h += 0.11 * (t - 60) + 4 * level
        if below and barb == 2:
            h = min(h, 120)
        h += 1.65 * f.small
        cs = shaft(0, span, t, h, left=barb if left else 0, right=barb if right else 0)
    return Glyph(name, span if part else 0, transform(cs, x=0 if part else -span / 2, y=y))


def _arched(c, f):
    t = f.stroke(0.63)
    h = 194 + 0.25 * (t - 60)
    a = 304 * f.scale + 0.31 * (t - 60)
    p = min(0.69 * a, 0.52 * h + 0.49 * t)
    # The left-facing triangular head meets the arch at a diagonal cut.
    j = 0.5 * p - min(0.28 * p, 0.35 * t)
    cs = [
        path(
            (-a, 0),
            (-a, p),
            (j - a, p - j),
            (-0.53 * a, h, -0.29 * a, h, 0.04 * a, h),
            (0.43 * a, h, 0.75 * a, 0.75 * h, a, 0.31 * h),
            (a - 0.79 * t, 0.31 * h - 0.56 * t),
            (0.56 * a, h - t, 0.32 * a, h - t, 0.04 * a, h - t),
            (-0.25 * a, h - t, -0.53 * a + 0.38 * t, h - t, p - j - a, j),
            (p - a, 0),
        )
    ]
    return transform(cs, xx=-1 if c == '\u20d5' else 1, y=608)


def _small(name, c, f):
    if c in '\u20d4\u20d5':
        return Glyph(name, 0, _arched(c, f))
    if c == '\u034d':
        cs = _filled(350, 184, 0.95 * f.stroke(0.73), both=True)
        y = -127
    elif c == '\u034e':
        cs = orient(_filled(215, 184 * f.scale, 0.97 * f.stroke(0.65)), True)
        y = -132
    elif c == '\u0362':
        cs = _filled(771 * f.scale, 184, 0.93 * f.stroke(0.71))
        y = -127
    elif c == '\u1ab3':
        t = 0.88 * f.stroke(0.72)
        a = 122 + 0.22 * (t - 60)
        cs = orient(shaft(-a, a, t, 108 * f.scale), True, True)
        y = 718
    else:
        # The paired arrowheads below are two separate marks in one
        # cell. Centre their combined bounds on the base glyph.
        t = 0.86 * f.stroke(0.53)
        w = 164 * f.scale + 0.36 * (t - 60)
        y = 690 if c in '\u0350\u1dfe' else -140
        right = c in '\u0350\u0355\u0356\u1dff'
        cs = transform([angle(w, 200, t)], xx=-1 if right else 1)
        if c in '\u0356\u1dff':
            width = 186 * f.scale + 0.42 * (t - 60)
            gap = 38 + 0.31 * t
            second = wedge(width, 200, t * 0.82, down=c == '\u1dff')
            cs = transform(cs, x=-(width + gap) / 2) + transform(second, x=(w + gap) / 2)
    return Glyph(name, 0, transform(cs, y=y))


def _modifier(name, c, master):
    f = Frame(
        master,
        0,
        285
        if c in '˂˃˄˅'
        else 414
        if c in '˯˰'
        else 331
        if c in '˱˲'
        else 534
        if c == '˿'
        else 486,
    )
    t = f.stroke(0.68)
    if c in '˂˃˄˅':
        u = 0.75 * t
        w = 236 * f.scale + 0.23 * (u - 46)
        cs = [angle(w, 246, u)] if c in '˂˃' else wedge(w, 235, u, c == '˅')
        if c == '˃':
            cs = transform(cs, xx=-1)
        y = 663
    elif c in '˯˰':
        cs = wedge(334 * f.scale, 222, 0.98 * t, c == '˯')
        y = -129
    elif c in '˱˲':
        cs = transform([angle(251 * f.scale, 263, 1.06 * t)], xx=-1 if c == '˲' else 1)
        y = -108.5
    elif c == '˿':
        a = 227 * f.scale
        v = 157.5
        u = 0.85 * t
        x = -0.08 * a
        # Unlike a harpoon this low modifier has an open, angular point.
        cs = [
            path(
                (-a, 0.43 * u),
                (x, v),
                (x, v - u),
                (-a + 1.6 * u, u / 2),
                (a, u / 2),
                (a, -u / 2),
                (-a + 1.6 * u, -u / 2),
                (x, u - v),
                (x, -v),
                (-a, -0.43 * u),
            )
        ]
        y = -82.5
    else:
        cs = orient(_filled(320, 346 * f.scale, 1.18 * t), True, c == 'ꜜ')
        y = 744 if c == 'ꜛ' else 730
    return Glyph(name, f.advance, transform(cs, x=f.advance / 2, y=y))


def draw_mark(name, c, variant, master):
    if c in '\u20d0\u20d1\u20d6\u20d7\u20e1\u20ea\u20ec\u20ed\u20ee\u20ef':
        return _wide(name, c, variant, master)
    if c in '˂˃˄˅˯˰˱˲˿ꜛꜜ':
        return _modifier(name, c, master)
    return _small(name, c, Frame(master, 0))
