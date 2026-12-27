"""Small set of construction tools for Anodyne's compatible cubic drawings.

Coordinates are in type space, y up. Each path starts on curve. A node is a
pair for a straight segment or two control pairs and an endpoint for a cubic.
The closing segment can itself be a cubic. Ink winds clockwise in the TTF.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot

from geom import Contour, Glyph


def clamp(a, x, b):
    return max(a, min(x, b))


def mix(a, b, t):
    return a + (b - a) * t


def path(start, *nodes, hole=False):
    points, flags = [start], [True]
    for node in nodes:
        if len(node) == 2:
            points.append(node)
            flags.append(True)
        else:
            assert len(node) == 6
            points.extend((node[:2], node[2:4], node[4:]))
            flags.extend((False, False, True))
    if points[-1] == start:
        points.pop()
        flags.pop()
    result = Contour(points, flags)
    # The control polygon has the same winding as the curve except on very
    # tight returns. Use the curve for those. Keeping the original start node
    # when reversing is essential when a reflection is copied to all masters.
    area = sum(x * y1 - y * x1 for (x, y), (x1, y1) in zip(points, points[1:] + points[:1]))
    if abs(area) < 1000:
        area = result.signed_area()
    if (area > 0) != hole:
        result.reverse()
    return result


def rect(l, b, r, t):
    return path((l, b), (l, t), (r, t), (r, b))


def oval(l, b, r, t, k=0.56, *, hole=False, cx=None, cy=None):
    """Four continuously tangent quadrants. k controls squareness."""
    x = (l + r) / 2 if cx is None else cx
    y = (t + b) / 2 if cy is None else cy
    a, d = mix(x, l, k), mix(x, r, k)
    e, f = mix(y, b, k), mix(y, t, k)
    return path(
        (x, t),
        (d, t, r, f, r, y),
        (r, e, d, b, x, b),
        (a, b, l, e, l, y),
        (l, f, a, t, x, t),
        hole=hole,
    )


def ring(l, b, r, t, v, h, k=0.56, inner=None):
    return [
        oval(l, b, r, t, k),
        oval(l + v, b + h, r - v, t - h, k if inner is None else inner, hole=True),
    ]


def bar(x1, y1, x2, y2, thickness):
    """Line with terminals normal to its centre line."""
    dx, dy = x2 - x1, y2 - y1
    half = 0.5 * thickness / hypot(dx, dy)
    u, v = -dy * half, dx * half
    return path((x1 + u, y1 + v), (x2 + u, y2 + v), (x2 - u, y2 - v), (x1 - u, y1 - v))


def transform(cs, xx=1, xy=0, yx=0, yy=1, x=0, y=0):
    out = []
    for c in cs:
        d = Contour([(xx * u + xy * v + x, yx * u + yy * v + y) for u, v in c.pts], c.on)
        if xx * yy < xy * yx:
            d.reverse()
        out.append(d)
    return out


def bounds(cs):
    return Glyph("", 0, cs).bounds()


@dataclass(frozen=True)
class Box:
    """Horizontal frame and shared vertical zones for one letter."""

    w: float  # advance
    l: float  # left edge
    r: float  # right edge
    v: float  # straight stem
    h: float  # horizontal stroke
    xh: float
    cap: float
    desc: float
    os: float  # overshoot
    dark: float  # 0..1, Thin to Black
    mono: bool = False
    italic: bool = False
    small: bool = False
    variant: str = ""
    condensed: bool = False

    @property
    def span(self):
        return self.r - self.l

    @property
    def mid(self):
        return (self.r + self.l) / 2

    @property
    def thick(self):
        return self.v * (1.055 - 0.045 * self.dark)
