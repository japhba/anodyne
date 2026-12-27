"""Brackets, parentheses, braces and tortoise shells over and under a formula.

A bracket grows along x. Work with the tips at zero, compose one contour
from the outside and inside edges, then set the upper or lower baseline.
The straight zones at joins include the entire specified MATH overlap.
"""

from math import hypot

from drawing import mix, path, rect, transform
from geom import Glyph
from relations_layout import Frame
from stretch import DELIMITER_WIDTH


def _backwards(edge):
    """Reverse a sequence of line and cubic nodes."""
    nodes = []
    for a, b in zip(edge, edge[1:]):
        if len(b) == 2:
            nodes.append(a[-2:])
        else:
            nodes.append(b[2:4] + b[:2] + a[-2:])
    return [edge[-1][-2:], *reversed(nodes)]


def _opposite(edge, w):
    return [
        tuple(w - v if i % 2 == 0 else v for i, v in enumerate(node)) for node in _backwards(edge)
    ]


def _join(w, outer, inner, part, middle=None):
    if part in ('l', 'r'):
        upper, lower = outer[-1][-1], inner[-1][-1]
        c = path(*outer, (w, upper), (w, lower), *_backwards(inner))
        return transform([c], xx=-1, x=w) if part == 'r' else [c]
    if part == 'x':
        return [rect(0, inner[-1][-1], w, outer[-1][-1])]
    if part == 'm':
        upper, lower = outer[-1][-1], inner[-1][-1]
        outer, inner = [(0, upper)], [(0, lower)]
    up, down = middle or ([], [])
    top = outer + up + _opposite(outer, w)
    bottom = inner + down + _opposite(inner, w)
    return [path(*top, *_backwards(bottom))]


def _bracket(w, part, f, shell):
    t = f.stroke(0.80)
    # The arms of a shell must fit in the 153 units left by its longest
    # connector. The square bracket has 100 units to turn the corner.
    h = (201 if shell else 184) + 0.36 * (t - 63)
    a = 0.508 * h if shell else 0
    b = a * (1 - t / h)
    v = min(151 - b if shell else 98, f.stroke(0.74) * (1.11 if shell else 0.947))
    outer = [(0, 0), (a, h)]
    inner = [(v, 0), (v + b, h - t)]
    return _join(w, outer, inner, part)


def _arc(w, k, part, f):
    t = f.stroke(0.79)
    h = (238 if part else (206, 216, 227, 238, 250, 259)[k]) + 0.25 * (t - 63)
    a = 525 if part else w / 2
    # The end cuts turn with the changing tangent. Both arcs meet the
    # flat section horizontally before the 250-unit connection begins.
    slope = 2 * h / a
    y = 0.94 * t / hypot(1, slope)
    x = slope * y
    b = h - t
    outer = [(0, y), (0.269 * a, mix(y, h, 0.627), 0.608 * a, h, a, h)]
    inner = [(x, 0), (mix(x, a, 0.267), 0.615 * b, mix(x, a, 0.614), b, a, b)]
    if part:
        return _join(w, outer, inner, part)
    # At the two shared extrema there is no intervening straight run.
    top = outer + _opposite(outer, w)[1:]
    bottom = inner + _opposite(inner, w)[1:]
    return [path(*top, *_backwards(bottom))]


def _brace(w, part, f):
    # Draw the end turns and the central pinch independently. They retain
    # their depth as the flat sections lengthen in the five larger sizes.
    t = f.stroke(0.79)
    short = not part and w == DELIMITER_WIDTH[0]
    reach = 143 if short else 205
    inset = 133 if short else 173
    v = min(0.68 * reach, 1.043 * t)
    b = 93 + 0.25 * (t - 63)
    h = b + t
    rise = 89 + 0.21 * (t - 63)
    outer = [(0, 0), (0, 0.709 * h, 0.269 * reach, h, reach, h)]
    inner = [(v, 0), (v, 0.768 * b, mix(v, reach, 0.215), b, reach, b)]
    x = w / 2
    l, r = x - inset, x + inset
    tip = 0.427 * t
    up = [
        (l, h),
        (mix(l, x - tip, 0.682), h, x - tip, h + 0.16 * rise, x - tip, h + rise),
        (x + tip, h + rise),
        (x + tip, h + 0.16 * rise, mix(r, x + tip, 0.682), h, r, h),
    ]
    down = [
        (l, b),
        (x - 0.404 * inset, b, x - 0.174 * inset, b + 0.212 * rise, x, b + 0.815 * rise),
        (x + 0.174 * inset, b + 0.212 * rise, x + 0.404 * inset, b, r, b),
    ]
    return _join(w, outer, inner, part, (up, down))


def bracket(name, master):
    base, _, suffix = name.partition('.')
    c = chr(int(base[3:], 16))
    k = int(suffix[-1]) if suffix.startswith('s0') else 0
    part = suffix if suffix in ('l', 'r', 'm', 'x') else ''
    if part:
        w = (
            1478
            if part == 'm'
            else 781
            if c in '⏞⏟' and part != 'x'
            else 662
            if c == '⏠' and part == 'l'
            else 800
        )
    else:
        w = DELIMITER_WIDTH[k]
    f = Frame(master, 0)
    if c in '⏜⏝':
        cs = _arc(w, k, part, f)
    elif c in '⏞⏟':
        cs = _brace(w, part, f)
    else:
        cs = _bracket(w, part, f, c in '⏠⏡')
    low = c in '⎵⏝⏟⏡'
    return Glyph(name, w, transform(cs, yy=-1 if low else 1, y=-60 if low else 658))
