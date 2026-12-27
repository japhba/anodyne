"""Compact strokes and reusable cuts for technical and APL signs."""

from math import hypot

from drawing import mix, path
from relations_layout import Frame as MathFrame


class Frame(MathFrame):
    def pen(self, thin=21, black=112):
        # Keep a viable light outline in intricate signs, then allow for
        # the smaller apertures at the crowded end of the range.
        return mix(thin, black, (self.t - 18) / 136)


def cut(l, b, r, t):
    return path((l, b), (r, b), (r, t), (l, t), hole=True)


def delta(x, y, a, h, t):
    """Upright triangle of width 2a and height h with normal inset t."""
    foot, tip = y - h / 2, y + h / 2
    length = hypot(a, h)
    d = a - t * (a + length) / h
    return [
        path((x - a, foot), (x, tip), (x + a, foot)),
        path((x - d, foot + t), (x + d, foot + t), (x, tip - t * length / a), hole=True),
    ]


def diamond(x, y, r, t):
    def outline(d, hole=False):
        return path((x - d, y), (x, y + d), (x + d, y), (x, y - d), hole=hole)

    return [outline(r), outline(r - t * 2**0.5, True)]


def arrow(a, wing, length, t):
    """An arrow pointing to the left, its ends at -a and a."""
    neck = length - a
    return path(
        (-a, 0),
        (neck, wing),
        (neck - 0.102 * length, t / 2),
        (a, t / 2),
        (a, -t / 2),
        (neck - 0.102 * length, -t / 2),
        (neck, -wing),
    )


def quote(y0, y1, t):
    return path((-0.295 * t, y0), (-t / 2, y1), (t / 2, y1), (0.295 * t, y0))
