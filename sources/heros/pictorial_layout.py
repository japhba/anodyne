"""Drawing frame for upright symbols and games.

Work around a vertical centre line. Geometric signs have equal x and y
scale so circles, marked squares and targets agree at every width. Pieces
that stand on a baseline can use the full height of the text beside them.
"""

from math import copysign, cos, sin, tan

from drawing import mix, oval, path, transform
from geom import Glyph
from proportions import colour


class Frame:
    def __init__(self, master, level):
        i, v, h, xh, cap, desc, dark, over, wide, ops, delta = colour(master, 'text', level)
        narrow = master[1] == 62.5
        tracking = {1: 11, 0: 0, -1: -6}[ops] + (0, 12, 21)[level]
        self.space = 2 * tracking
        self.scale = (0.953, 1, 1.031, 1.056)[i] * (0.879 if narrow else 1)
        self.scale *= 1 + 0.024 * ops + (0, 0.029, 0.048)[level]
        self.delta = delta
        self.pressure = (v - 17) / (160 if narrow else 182)
        self.cap = cap
        self.y = 357 if not narrow else 353
        self.narrow = narrow

    def pen(self, thin=22, black=135):
        return mix(thin, black, self.pressure)

    def finish(self, ch, advance, contours, *, centre=None, standing=False):
        w = round(advance * self.scale + self.space)
        # Small fills such as U+1F78C need a visible grade step after
        # rounding to whole font units. The outer bearing stays positive.
        ink = self.scale
        if self.delta:
            radius = max(55, advance / 2 - 61)
            change = max(0.00122 * abs(self.delta), 1.52 / radius)
            ink *= 1 + copysign(change, self.delta)
        sy = self.cap / 729 if standing else ink
        y = 0 if standing else self.y if centre is None else centre
        return Glyph(ch, w, transform(contours, xx=ink, yy=sy, x=w / 2, y=y))


def disk(x, y, r, *, hole=False):
    return oval(x - r, y - r, x + r, y + r, 0.5522847498, hole=hole)


def arc(x, y, r, start, turn, n):
    """n circular Beziers. Positive angular distance is counterclockwise."""
    step = turn / n
    k = (4 / 3) * r * tan(step / 4)
    for i in range(n):
        a, b = start + step * i, start + step * (i + 1)
        yield (
            x + r * cos(a) - k * sin(a),
            y + r * sin(a) + k * cos(a),
            x + r * cos(b) + k * sin(b),
            y + r * sin(b) - k * cos(b),
            x + r * cos(b),
            y + r * sin(b),
        )


def spin(cs, angle, x=0, y=0):
    a, b = cos(angle), sin(angle)
    return transform(cs, xx=a, xy=-b, yx=b, yy=a, x=x, y=y)


def symmetric(*right, hole=False):
    """A right edge running between two points on the vertical centre."""
    assert right[0][0] == right[-1][-2] == 0
    left = []
    for a, z in zip(right, right[1:]):
        x, y = a[-2:]
        if len(z) == 2:
            left.append((-x, y))
        else:
            left.append((-z[2], z[3], -z[0], z[1], -x, y))
    return path(*right, *reversed(left), hole=hole)
