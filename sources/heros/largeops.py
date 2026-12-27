"""Large operators in the text, display and summation script sizes.

The MATH extent is vertical. For circles and rotated squares, condense
the sidebearings and keep the figure at its prescribed height.
"""

from math import sqrt

from drawing import path, rect, transform
from geom import Glyph
from integrals_forms import summation
from relations_layout import Frame, angle, circle, dot, plus
from relations_logic import wedge


CHARS = '∏∐∑⋀⋁⋂⋃⨀⨁⨂⨃⨄⨅⨆⨇⨈⨉⨝⨞⨟⨠⫼⫿⧸⧹'
_FORMS = {
    f'uni{ord(c):04X}' + rtl + size: (c, bool(rtl), bool(size), 0)
    for c in CHARS
    for rtl in (('', '.rtlm') if c in '∑⨞⨟⨠' else ('',))
    for size in ('', '.s01')
}
_FORMS.update({f'uni2211.ssty{k}': ('∑', False, False, k) for k in (1, 2)})
NAMES = set(_FORMS)


def _product(w, h, v):
    a, b = w / 2, h / 2
    x = a - 0.103 * w
    return path(
        (-a, b),
        (a, b),
        (a, b - 0.56 * v),
        (x, b - 0.80 * v),
        (x, -b),
        (x - v, -b),
        (x - v, b - 0.89 * v),
        (v - x, b - 0.89 * v),
        (v - x, -b),
        (-x, -b),
        (-x, b - 0.80 * v),
        (-a, b - 0.56 * v),
    )


def _union(w, h, t, square):
    a, b = w / 2, h / 2
    d = 0.91 * t
    if square:
        return path(
            (-a, b),
            (t - a, b),
            (t - a, d - b),
            (a - t, d - b),
            (a - t, b),
            (a, b),
            (a, -b),
            (-a, -b),
        )
    # A slightly deeper turn keeps the long upright stems related to
    # their curve at the narrow end of the width axis.
    r = 0.70 * a + 0.125 * h
    y = r - b
    k = 0.55228475
    p, q = a - t, r - d
    return path(
        (-a, b),
        (-a, y),
        (-a, y - k * r, -k * a, -b, 0, -b),
        (k * a, -b, a, y - k * r, a, y),
        (a, b),
        (p, b),
        (p, y),
        (p, y - k * q, k * p, d - b, 0, d - b),
        (-k * p, d - b, -p, y - k * q, -p, y),
        (-p, b),
    )


def _join(w, h, t):
    a, b = w / 2, h / 2
    x = a - 0.63 * t
    y = 0.48 * t * b / x + 0.23 * t
    cs = [
        path(
            (-a, 0.24 * t - b),
            (-a, b - 0.24 * t),
            (-x, b),
            (0, y),
            (x, b),
            (a, b - 0.24 * t),
            (a, 0.24 * t - b),
            (x, -b),
            (0, -y),
            (-x, -b),
        )
    ]
    # Match the slopes of both eyes to the outer diagonals.
    end = (a - t - 0.68 * t) * (b - y) / x
    for i in (-1, 1):
        cs.append(path((i * 0.68 * t, 0), (i * (a - t), end), (i * (a - t), -end), hole=True))
    return cs


def _triangle(w, h, t):
    a, b = w / 2, h / 2
    tip = t * 0.15
    x = a - 0.64 * t
    m = (b - tip) / (a + x)
    start = (t * sqrt(1 + m * m) - tip) / m
    end = (w - t - start) * m
    return [
        path((-a, -tip), (-a, tip), (x, b), (a, b - 0.23 * t), (a, 0.23 * t - b), (x, -b)),
        path((start - a, 0), (a - t, end), (a - t, -end), hole=True),
    ]


def _composition(r, h, t):
    # This operator has two open rings and a curved comma tail.
    b = h / 2
    m = -b + 2 * r
    k = 0.55228475
    return [
        *circle(0, b - r, 2 * r, t),
        path(
            (r, m),
            (r, m + k * r, k * r, m + r, 0, m + r),
            (-k * r, m + r, -r, m + k * r, -r, m),
            (-r, m - k * r, -k * r, m - r, 0, m - r),
            (0.21 * r, m - r, 0.37 * r, m - 0.94 * r, 0.51 * r, m - 0.84 * r),
            (0.35 * r, m - 1.28 * r, -0.26 * r, t - b, -0.78 * r, t - b),
            (-0.78 * r, -b),
            (0.36 * r, -b, r, m - 1.08 * r, r, m),
        ),
        dot(0, m, 2 * (r - t), hole=True),
    ]


class Operator:
    def __init__(self, master, display, level):
        self.f = Frame(master, level)
        self.ratio = 1.4 if display else 1
        self.level = level
        self.display = display
        self.mid = 322
        self.h = 1512 if display else 1080

    def span(self, width, advance, *, fixed=False, scale=None):
        f = self.f
        k = f.scale if scale is None else scale
        track = f.advance - round(572 * f.scale)
        # Preserve the nominal advances of both MATH sizes, including
        # independent rounding in the display drawings.
        cell = advance[self.display] if isinstance(advance, tuple) else self.ratio * advance
        if fixed:
            d = width * self.ratio
            self.advance = round(d + (cell - d) * (1 - 0.41 * f.narrow) + track * self.ratio)
            return d
        self.advance = round(cell * k + self.ratio * track)
        return self.ratio * (width * k + 0.46 * (f.t - 71))

    def stroke(self, scale, density):
        return self.ratio * scale * self.f.stroke(density)

    def form(self, c):
        f, h, ratio = self.f, self.h, self.ratio
        if c in '∏∐':
            w = self.span(921, (1048, 1468))
            cs = [_product(w, h, self.stroke(1.37, 0.88))]
            return transform(cs, yy=-1) if c == '∐' else cs
        if c == '∑':
            width = (848, 952, 1002)[self.level]
            advance = ((966, 1353), 1076, 1152)[self.level]
            w = self.span(width, advance)
            t = self.stroke((1.28, 1.39, 1.44)[self.level], 0.86)
            return [summation(w, h, t)]
        if c in '⋀⋁':
            w = self.span(930, (1035, 1450))
            return wedge(w, h, self.stroke(1.26, 0.88), down=c == '⋁')
        if c in '⨇⨈':
            w = self.span(1132, 1248)
            t = self.stroke(1.23, 0.73)
            d = ratio * 206 * f.scale + 0.89 * (t - 81 * ratio)
            cs = wedge(w - d, h, t, down=c == '⨈')
            return transform(cs, x=-d / 2) + transform(cs, x=d / 2)
        if c in '⋂⋃⨃⨄⨅⨆':
            square = c in '⨅⨆'
            w = self.span(906, 1016) if square else self.span(905, (1011, 1416))
            t = self.stroke(1.29, 0.92)
            cs = [_union(w, h, t, square)]
            if c in '⋂⨅':
                return transform(cs, yy=-1)
            if c == '⨃':
                cs.append(dot(0, 0, 136 * ratio + 0.64 * t))
            if c == '⨄':
                size = min(396 * ratio, w - 2 * t - 124 * ratio)
                cs.extend(plus(0, 0, size, size, self.stroke(0.84, 0.77)))
            return cs
        if c in '⨀⨁⨂':
            w = self.span(1080, 1205, fixed=True)
            t = self.stroke(1.06, 0.82)
            cs = circle(0, 0, w, t)
            if c == '⨀':
                cs.append(dot(0, 0, 142 * ratio + 0.76 * t))
            else:
                d = w - t
                cs.extend(plus(0, 0, d, d, self.stroke(0.78, 0.76), c == '⨂'))
            return cs
        if c == '⨉':
            w = self.span(1080, (1186, 1661), fixed=True)
            t = self.stroke(1.26, 0.86)
            size = w * sqrt(2) - 1.02 * t
            k = sqrt(0.5)
            return transform(plus(0, 0, size, size, t), xx=k, xy=-k, yx=k, yy=k)
        if c == '⨝':
            self.mid = 238.5
            w = self.span(949, (1051, 1431))
            return _join(w, 1337 if self.display else 955, self.stroke(1.07, 0.79))
        if c == '⨞':
            return _triangle(self.span(983, 1094), h, self.stroke(1.23, 0.82))
        if c == '⨟':
            self.mid = 237.5
            d = self.span(343, (445, 583), fixed=True)
            return _composition(d / 2, 1335 if self.display else 953, self.stroke(1.10, 0.69))
        if c == '⨠':
            w = self.span(1191, (1295, 1814))
            row = [angle(0.59 * w, h, self.stroke(1.29, 0.84))]
            return transform(row, xx=-1, x=-0.205 * w) + transform(row, xx=-1, x=0.205 * w)
        if c == '⫼':
            w = self.span(509, 613)
            t = self.stroke(1.35, 0.68)
            return [
                rect(x - t / 2, -h / 2, x + t / 2, h / 2) for x in ((t - w) / 2, 0, (w - t) / 2)
            ]
        if c == '⫿':
            w = self.span(320, 436)
            t = self.stroke(0.89, 0.74)
            l, b = w / 2 - t, h / 2 - t
            return [
                rect(-w / 2, -h / 2, w / 2, h / 2),
                path((-l, b), (l, b), (l, -b), (-l, -b), hole=True),
            ]
        if c in '⧸⧹':
            a, b = self.span(376, 472, scale=(1 + f.scale) / 2) / 2, h / 2
            t = self.stroke(1.39, 0.87)
            cs = [path((-a, -b), (a - t, b), (a, b), (t - a, -b))]
            return transform(cs, xx=-1) if c == '⧹' else cs
        raise KeyError(c)


def draw(name, master):
    c, rtl, display, level = _FORMS[name]
    box = Operator(master, display, level)
    cs = box.form(c)
    return Glyph(
        name, box.advance, transform(cs, xx=-1 if rtl else 1, x=box.advance / 2, y=box.mid)
    )
