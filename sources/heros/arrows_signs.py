"""Remaining mathematical arrows, the drafting point and halfwidth forms."""

from math import sqrt

from drawing import bounds, path, transform
from geom import Glyph
from relations import draw as relation
from relations_arrowforms import annotated
from relations_arrows import head, orient, parallel, shaft
from relations_layout import AXIS, Frame


# The two Unicode blocks split up the horizontal pairs. Both members
# need exactly the same head, bar placement and optical spacing.
_MIRROR = dict(zip('⬰⬱⬲⬳⬴⬵⬶⬷⬸⬹⬺⬻⬼⬽⬾⬿⭃⭄', '⇴⇶⟴⟿⤀⤁⤅⤐⤑⤔⤕⤖⤗⤘⥇⤳⥷⥺', strict=True))


def _white(c, master):
    horizontal = c == '⬄'
    base = relation('⇳' if horizontal else '⇧', master)
    f = Frame(master, 0, 965 if horizontal else 696)
    if horizontal:
        cs = transform(base.contours, xx=0, xy=1, yx=-1, yy=0)
    else:
        u = sqrt(0.5) * (-1 if c in '⬁⬃' else 1)
        v = sqrt(0.5) * (-1 if c in '⬂⬃' else 1)
        cs = transform(base.contours, xx=u, xy=u, yx=-v, yy=v)
    left, bottom, right, top = bounds(cs)
    # Diagonals condense uniformly. Their counters follow the same 45
    # degree sides as the outside, through all the width positions.
    k = f.span / (right - left)
    height = 560 + 0.35 * (f.t - 71)
    v = height / (top - bottom) if horizontal else k
    return f.advance, transform(
        cs,
        xx=k,
        yy=v,
        x=(f.advance - k * (left + right)) / 2,
        y=(342 if horizontal else 303) - v * (top + bottom) / 2,
    )


def _drafting(master):
    f = Frame(master, 0, 1006)
    a = f.span / 2
    t = f.stroke(0.91)
    b = 199 + 0.43 * (t - 71)
    neck = -0.18 * a
    q = -0.41 * a
    # Draw shaft and point together. The thin neck must not depend on
    # the rasterizer joining two coincident outlines at a single pixel.
    cs = [
        path(
            (-a, 0.5 * t),
            (neck, 0.21 * t),
            (neck - 0.14 * a, 0.40 * b, q + 0.03 * a, 0.71 * b, q, b - 0.11 * t),
            (q + 0.10 * t, b),
            (0.01 * a, 0.53 * b, 0.59 * a, 0.19 * b, a, 0.065 * t),
            (a, -0.065 * t),
            (0.59 * a, -0.19 * b, 0.01 * a, -0.53 * b, q + 0.10 * t, -b),
            (q, 0.11 * t - b),
            (q + 0.03 * a, -0.71 * b, neck - 0.14 * a, -0.40 * b, neck, -0.21 * t),
            (-a, -0.5 * t),
        )
    ]
    return f.advance, transform(cs, x=f.advance / 2, y=299)


def _elbow(c, master):
    f = Frame(master, 0, 1012)
    a = f.span / 2
    t = f.stroke(0.84)
    h = (195 + 0.35 * (t - 71)) * f.scale
    x = a - h
    cs, end = head(-455, t, h, direction=-1)
    cs = transform(orient(cs, True), x=x)
    cs.append(
        path(
            (-a, t / 2),
            (x + t / 2, t / 2),
            (x + t / 2, end),
            (x - t / 2, end),
            (x - t / 2, -t / 2),
            (-a, -t / 2),
        )
    )
    return f.advance, transform(
        cs, xx=-1 if c in '⬐⬑' else 1, yy=-1 if c in '⬏⬑' else 1, x=f.advance / 2, y=454
    )


def _horizontal(c, master):
    four = c in '⭅⭆'
    f = Frame(master, 0, 1026 if four else 1012)
    a = f.span / 2
    if four:
        t = f.stroke(0.61)
        h = 419 * (1 - 0.12 * f.narrow) + 0.28 * (t - 71)
        pitch = min(t + f.gap(112), (1.51 * h - t) / 3)
        cs = parallel(-a, a, t, h, pitch, n=4)
        if c == '⭅':
            cs = transform(cs, xx=-1)
    else:
        t = f.stroke(0.69)
        cs = annotated(c, f, shaft(-a, a, t, 194 + 0.25 * (t - 71)), t)
    return f.advance, transform(cs, x=f.advance / 2, y=AXIS)


def _halfwidth(c, master):
    f = Frame(master, 0, 500)
    vertical = c in '￪￬'
    a = 455 if vertical else (195 * f.scale + 0.28 * (f.t - 71))
    t = f.stroke(0.76)
    h = 195 * f.scale + 0.28 * (t - 71)
    cs = orient(shaft(-a, a, t, h), vertical, c in '￩￬')
    return f.advance, transform(cs, x=f.advance / 2, y=AXIS)


def draw_sign(name, c, master):
    if c in _MIRROR:
        g = relation(_MIRROR[c], master)
        width = g.width
        cs = transform(g.contours, xx=-1, x=width)
    elif c in '⬀⬁⬂⬃⬄':
        width, cs = _white(c, master)
    elif c == '➛':
        width, cs = _drafting(master)
    elif c in '⬎⬏⬐⬑':
        width, cs = _elbow(c, master)
    elif c in '￩￪￫￬':
        width, cs = _halfwidth(c, master)
    else:
        width, cs = _horizontal(c, master)
    return Glyph(name, width, cs)
