"""Upright rules for the same one-em square as the block elements.

The advance, center and endpoints are fixed. Varying the pen changes
every edge meeting at a junction by the same amount, including at the
straight ends of a rounded corner.
"""

from math import sqrt

from drawing import path, rect, transform
from geom import Glyph


CHARS = "─│┆┌┐└┘├┤┬┴┼═╭╮╯╰╱╲╳╴╵╶╷"
CELL = 1000
MID = CELL // 2
RADIUS = 344


def _pen(master):
    weight, _, grade, size = master
    # Half the rule thickness. Keep adjoining rules interchangeable
    # across widths and give Thin a visible line at text sizes.
    d = {100: 13, 400: 23, 705: 35, 900: 44}[weight]
    change = {-100: -3, 0: 0, 150: 4}[grade]
    if weight == 100 and grade < 0:
        change = -2
    return d + change + {6: 3, 14: 0, 72: -2}[size]


def _corner(c, l, r):
    n = CELL
    if c in "┌┐└┘":
        cs = [path((l, 0), (l, r), (n, r), (n, l), (r, l), (r, 0))]
    else:
        # Concentric quarter circles with horizontal and vertical tangents.
        # Both arcs leave the same straight length on each side.
        a = MID + RADIUS
        b = MID - RADIUS
        u = 0.55228475 * (a - l)
        v = 0.55228475 * (a - r)
        cs = [
            path(
                (l, 0),
                (l, b),
                (l, b + u, a - u, r, a, r),
                (n, r),
                (n, l),
                (a, l),
                (a - v, l, r, b + v, r, b),
                (r, 0),
            )
        ]
    if c in "┐┘╮╯":
        cs = transform(cs, xx=-1, x=n)
    if c in "└┘╰╯":
        cs = transform(cs, yy=-1, y=n)
    return cs


def _junction(c, l, r):
    n = CELL
    if c == "┼":
        return [
            path(
                (l, 0),
                (l, l),
                (0, l),
                (0, r),
                (l, r),
                (l, n),
                (r, n),
                (r, r),
                (n, r),
                (n, l),
                (r, l),
                (r, 0),
            )
        ]
    cs = [path((l, 0), (l, n), (r, n), (r, r), (n, r), (n, l), (r, l), (r, 0))]
    if c == "├":
        return cs
    if c == "┤":
        return transform(cs, xx=-1, x=n)
    if c == "┬":
        return transform(cs, xx=0, xy=1, yx=-1, yy=0, y=n)
    return transform(cs, xx=0, xy=1, yx=1, yy=0)


def _diagonal(c, d):
    # Clip each diagonal to the four tile edges. A reflected neighbor
    # then shares the entire short terminal at a change of direction.
    a = round(sqrt(2) * d)
    n, m = CELL, MID
    if c == "╳":
        return [
            path(
                (0, 0),
                (0, a),
                (m - a, m),
                (0, n - a),
                (0, n),
                (a, n),
                (m, m + a),
                (n - a, n),
                (n, n),
                (n, n - a),
                (m + a, m),
                (n, a),
                (n, 0),
                (n - a, 0),
                (m, m - a),
                (a, 0),
            )
        ]
    cs = [path((0, 0), (0, a), (n - a, n), (n, n), (n, n - a), (a, 0))]
    return transform(cs, xx=-1, x=n) if c == "╲" else cs


def draw(char, master):
    """Draw a fresh 1000-unit cell at a source master in either slant."""
    if char not in CHARS or len(char) != 1:
        raise KeyError(char)
    d = _pen(master)
    l, r = MID - d, MID + d
    if char in "─╴╶":
        cs = [rect(l if char == "╶" else 0, l, r if char == "╴" else CELL, r)]
    elif char in "│╵╷":
        cs = [rect(l, l if char == "╵" else 0, r, r if char == "╷" else CELL)]
    elif char == "┆":
        # The two 50-unit half spaces at the seam together equal either
        # of the two 100-unit interior spaces.
        cs = [rect(l, z, r, t) for z, t in ((50, 283), (383, 617), (717, 950))]
    elif char == "═":
        y = 20 + round(0.5 * d)
        cs = [rect(0, MID - y - 2 * d, CELL, MID - y), rect(0, MID + y, CELL, MID + y + 2 * d)]
    elif char in "┌┐└┘╭╮╯╰":
        cs = _corner(char, l, r)
    elif char in "├┤┬┴┼":
        cs = _junction(char, l, r)
    else:
        cs = _diagonal(char, d)
    return Glyph(char, CELL, cs)
