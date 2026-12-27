"""Metrics and shared strokes for the upright mathematical signs.

Draw in a frame centred on the axis. Choose stroke contrast locally, so the
four rows of a compound relation can be fitted with real spaces between
them, even at Black. Grade affects the drawing inside a fixed advance.
"""

from math import hypot, sin, cos, pi

from drawing import bar, clamp, mix, oval, path, rect, transform
from geom import Glyph

AXIS = 278
_CIRCLE = 0.55228475


def _at(weight, values):
    for i, (a, b) in enumerate(((100, 400), (400, 705), (705, 900))):
        if weight <= b:
            return mix(values[i], values[i + 1], (weight - a) / (b - a))
    return values[-1]


class Frame:
    def __init__(self, master, level, width=572):
        wght, wdth, grade, opsz = master
        narrow = (100 - wdth) / 37.5
        optical = (14 - opsz) / (8 if opsz <= 14 else 58)
        self.narrow = narrow
        self.small = optical + (0, 0.86, 1.38)[level]
        # All ordinary arithmetic has the same width, including × and ∓.
        self.scale = mix(1, _at(wght, (400, 430, 465, 488)) / 572, narrow)
        tracking = (13 if optical > 0 else 8) * optical + (0, 18, 30)[level]
        self.advance = round(width * self.scale + tracking + 8 * narrow)
        nominal = _at(wght, (29, 71, 105, 130))
        delta = (
            grade / 100 * _at(wght, (4, 17, 16, 14))
            if grade < 0
            else grade / 150 * _at(wght, (15, 17, 13, 7))
        )
        size = (7 if self.small > 0 else 4) * self.small
        self.t = (nominal + delta + size * clamp(0.5, (174 - nominal) / 68, 1)) * (
            1 - 0.092 * narrow
        )
        self.wide = width
        self.span = (width - 102) * self.scale + 0.74 * (self.t - 71)
        self.dark = (self.t - 71) / 70

    def stroke(self, density=1):
        """Keep busy signs finer, with less thinning at the light end."""
        return self.t * mix(1, density, clamp(0.18, self.t / 128, 1))

    def gap(self, regular=60):
        return regular + self.small * 3 - 10 * self.dark

    def finish(self, c, contours):
        return Glyph(c, self.advance, transform(contours, x=self.advance / 2, y=AXIS))


def dot(x, y, d, *, hole=False):
    r = d / 2
    return oval(x - r, y - r, x + r, y + r, _CIRCLE, hole=hole)


def circle(x, y, d, t):
    return [dot(x, y, d), dot(x, y, d - 2 * t, hole=True)]


def rule(x, y, w, t):
    return rect(x - w / 2, y - t / 2, x + w / 2, y + t / 2)


def plus(x, y, w, h, t, cross=False):
    # A single winding avoids diagonal seams when rotated into ×.
    v, a, b = 0.51 * t, w / 2, h / 2
    cs = [
        path(
            (-v, b),
            (v, b),
            (v, t / 2),
            (a, t / 2),
            (a, -t / 2),
            (v, -t / 2),
            (v, -b),
            (-v, -b),
            (-v, -t / 2),
            (-a, -t / 2),
            (-a, t / 2),
            (-v, t / 2),
        )
    ]
    if cross:
        k = 0.70710678
        return transform(cs, xx=k, xy=-k, yx=k, yy=k, x=x, y=y)
    return transform(cs, x=x, y=y)


def star(x, y, d, *, n=5, inside=0.435):
    return path(
        *[
            (x + r * sin(pi * i / n), y + r * cos(pi * i / n))
            for i in range(2 * n)
            for r in [d / 2 if i % 2 == 0 else d * inside / 2]
        ]
    )


def negation(y, h, t, *, vertical=False, x=0, lean=0.32):
    """Bar with cuts perpendicular to the stroke, independent of reflection."""
    d = 0 if vertical else h * 0.5 * lean
    return bar(x - d, y - h / 2, x + d, y + h / 2, 0.82 * t)


def wave(w, h, t):
    """Two low, opposed turns, rising at both ends."""
    a, b = w / 2, h / 2
    return path(
        (-a, -0.49 * t),
        (-0.83 * a, b - t - 0.16 * (h - t), -0.68 * a, b - t, -0.47 * a, b - t),
        (-0.14 * a, b - t, 0.1 * a, -b, 0.46 * a, -b),
        (0.68 * a, -b, 0.84 * a, -b + 0.27 * (h - t), a, -0.49 * t),
        (a, 0.49 * t),
        (0.83 * a, -b + t + 0.16 * (h - t), 0.68 * a, -b + t, 0.47 * a, -b + t),
        (0.14 * a, -b + t, -0.10 * a, b, -0.46 * a, b),
        (-0.68 * a, b, -0.84 * a, b - 0.27 * (h - t), -a, 0.49 * t),
    )


def angle(w, h, t, curved=False):
    """A flat apex removes the brittle tip from < and its relatives."""
    a, b = w / 2, h / 2
    tip = t * 0.43
    end = t * hypot(1, (b - tip) / w)
    if curved:
        return path(
            (-a, tip),
            (-0.28 * a, tip + 0.066 * h, 0.61 * a, b - 0.16 * h, a, b),
            (a, b - end),
            (0.70 * a, b - end - 0.09 * h, 0.16 * a, 0.08 * h, -0.76 * a + 0.56 * t, 0),
            (0.16 * a, -0.08 * h, 0.70 * a, -b + end + 0.09 * h, a, -b + end),
            (a, -b),
            (0.61 * a, -b + 0.16 * h, -0.28 * a, -tip - 0.066 * h, -a, -tip),
        )
    inside = -a + w * (end - tip) / (b - tip)
    return path((-a, -tip), (-a, tip), (a, b), (a, b - end), (inside, 0), (a, -b + end), (a, -b))


def subset(w, h, t, square=False):
    """Left-facing set inclusion. Rotate to make union and intersection."""
    a, b = w / 2, h / 2
    if square:
        return path(
            (-a, -b),
            (-a, b),
            (a, b),
            (a, b - t),
            (-a + t, b - t),
            (-a + t, -b + t),
            (a, -b + t),
            (a, -b),
        )
    r = min(0.57 * w, b)
    k = _CIRCLE
    v = t * (0.88 + 0.12 * r / b)
    u = -a + r
    return path(
        (a, b),
        (u, b),
        (u - k * r, b, -a, k * b, -a, 0),
        (-a, -k * b, u - k * r, -b, u, -b),
        (a, -b),
        (a, -b + t),
        (u, -b + t),
        (u - k * (r - v), -b + t, -a + v, -k * (b - t), -a + v, 0),
        (-a + v, k * (b - t), u - k * (r - v), b - t, u, b - t),
        (a, b - t),
    )


def cup(w, h, t, *, cap=False, square=False):
    return transform([subset(h, w, t, square)], xx=0, yy=0, xy=1, yx=-1 if cap else 1)
