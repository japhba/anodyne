"""Standalone line and summation pieces outside the MATH constructions."""

from drawing import path, rect, transform
from geom import Glyph
from relations_layout import rule


CELLS = (("⎯", 1000), ("⏐", 500), ("⎸⎹", 866), ("⎲⎳", 1193), ("⎶", 764))


def _sum(ch, b):
    # Existing baseline offset of 1492 between successive parts. Put both
    # diagonals on one common cut with three units of overlap on each
    # side. The overlap prevents a raster seam at fractional sizes.
    w = b.advance
    t = b.pen(39, 184)
    x = 0.540 * w
    z = 0.683 * t
    left = 0.066 * w
    if ch == '⎲':
        top, joint = 206, -426
        end = 0.912 * w
        edge = path(
            (x - z, joint),
            (left, top - 0.768 * t),
            (left, top),
            (end, top),
            (end, top - t),
            (left + 1.463 * t, top - t),
            (x + z, joint),
        )
    else:
        low, joint = 362, 1072
        end = 0.932 * w
        edge = path(
            (x - z, joint),
            (left, low + 0.768 * t),
            (left, low),
            (end, low),
            (end, low + t),
            (left + 1.392 * t, low + t),
            (x + z, joint),
        )
    return Glyph(ch, w, [edge])


def _brackets(ch, b):
    x = b.span / 2
    t = b.pen(24, 99)
    g = b.gap(66) / 2
    h = g + 127 + t
    m = g + t
    c = path((-x, g), (-x, h), (-x + t, h), (-x + t, m), (x - t, m), (x - t, h), (x, h), (x, g))
    return b.finish(ch, [c] + transform([c], yy=-1))


def draw(ch, b):
    if ch in '⎲⎳':
        return _sum(ch, b)
    if ch == '⎶':
        return _brackets(ch, b)
    # A two-unit trap at each horizontal join follows the original tile.
    if ch == '⎯':
        return Glyph(ch, 1000, [rule(500, 278, 1004, b.pen(19, 111))])
    centre = {'⏐': 250, '⎸': 205, '⎹': 661}[ch]
    return Glyph(ch, b.wide, [rect(centre - b.t / 2, -3, centre + b.t / 2, 1365)])
