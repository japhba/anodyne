"""Variable blackboard alphabets. Coordinates in 1000 UPM.

A doubled stroke has two ink rails and a channel of paper between them.
Its full width, the weight of an undoubled stroke and the channel width
are independent design decisions. Draw the paper as carefully as the ink,
including at the intersections of the strokes.

The letter drawings are closed paths. Each tuple after the first point
is either a line endpoint or two Bézier handles followed by an endpoint.
No offsetting, overlap removal, bitmap tracing or point matching is needed.
"""

from bisect import bisect_right
from math import hypot

from fontTools.misc.bezierTools import splitCubicAtT

from drawing import oval, path
from geom import Glyph


TILT = 0.205


def weight_value(w, thin, regular, bold, black):
    """Piecewise interpolation between the four drawn weights."""
    weights = (100, 400, 705, 900)
    values = thin, regular, bold, black
    i = max(0, min(2, bisect_right(weights, w) - 1))
    fraction = (w - weights[i]) / (weights[i + 1] - weights[i])
    return values[i] + fraction * (values[i + 1] - values[i])


class Drawing:
    def __init__(self, char, master, level, italic):
        wght, wdth, grade, opsz = master
        self.char = char
        self.italic = italic
        self.glyph = Glyph(char, 0, [])
        self.offset = 0
        # The small-size and script drawings need more room twice over,
        # inside each channel and between adjacent letters.
        caption = max(0, (14 - opsz) / 8)
        display = max(0, (opsz - 14) / 58)
        narrow = (100 - wdth) / 37.5
        script = (0, 1, 1.65)[level]
        self.scale = (1 - 0.25 * narrow) * (1 + 0.038 * caption - 0.022 * display + 0.046 * script)
        spacing = weight_value(wght, 1.08, 1, 0.95, 0.92)
        self.space = (
            spacing * (1 - 0.20 * narrow) * (1 + 0.14 * caption - 0.15 * display + 0.17 * script)
        )
        self.extra = 3 * caption - 2 * display + 5 * script
        self.H = 726
        self.X = weight_value(wght, 508, 518, 525, 530) + 15 * caption - 10 * display + 12 * script
        self.asc = self.H + 6
        self.desc = -205 + 5 * script
        self.overshoot = 13 - caption + 2 * display

        rail = weight_value(wght, 20, 48, 73, 91)
        single = weight_value(wght, 25, 65, 98, 122)
        bar = weight_value(wght, 23, 57, 82, 99)
        gap = weight_value(wght, 61, 65, 62, 59)
        resize = weight_value(wght, 1, 1, 0.85, 0.68)
        opening = 9 * caption - 6 * display + 10 * script
        strength = (5 * caption - 4 * display + 7 * script) * resize
        v = 1 - 0.16 * narrow
        h = 1 - 0.075 * narrow
        # Grade expands both rails slightly into the channel. The grade
        # contribution to the outer edges is offset in the sidebearings.
        change = grade / (150 if grade >= 0 else 100)
        change *= weight_value(wght, 4, 8, 8, 7) * v
        self.r = (rail + strength) * v + change
        self.g = (gap + opening) * (1 - 0.19 * narrow) - 0.55 * change
        self.d = 2 * self.r + self.g
        self.s = (single + 1.24 * strength) * v + 1.4 * change
        self.b = (bar + 1.06 * strength) * h + 1.12 * change
        self.cap = self.r * 0.93
        self.grade = 1.45 * change
        self.growth = self.d - self.grade - 161 * self.scale
        # The differential dot can project beyond the inclined stem.
        # Size its allowance with the ungraded strokes.
        if italic and char in "iıjȷ":
            size = self.dot_size(self.s - 1.4 * change)
            x = TILT * (self.asc + 1 - size / 2 - 0.44 * self.X)
            self.dot_edge = x + (size * hypot(1, TILT) - (self.d - self.grade)) / 2

    def dot_size(self, single):
        return min(self.asc - self.X - 46, 1.028 * single + 32)

    def frame(self, ink, left, right, growth=1):
        """Set the advance and return the drawing width, starting at x = 0."""
        width = ink * self.scale + self.growth * growth
        # Short diagonal bearings must survive the heaviest condensed grade.
        left = max(17, left * self.space)
        right = max(17, right * self.space)
        if self.italic:
            # A differential sits next to upright letters in text and math.
            # Leave room for the foot of D, the head of d, and both ends of j.
            if self.char == 'D':
                left, right = max(left, 82), max(right, 46)
            elif self.char == 'd':
                right = max(right, 17 + TILT * (self.asc - 0.44 * self.X))
            elif self.char == 'e':
                right = max(right, 40)
            elif self.char in 'iıjȷ':
                base = self.desc if self.char in 'jȷ' else 0
                left = max(left, 16 + TILT * (0.44 * self.X - base))
                right = max(right, 17 + max(TILT * 0.56 * self.X, self.dot_edge))
        self.offset = left + self.extra - self.grade / 2
        self.glyph.width = round(width + left + right + 2 * self.extra)
        return width + self.grade

    def _path(self, parts, hole):
        # Close curves to the same floating-point endpoint when a turn
        # has been evaluated both forwards and backwards.
        start, *nodes = parts
        last = nodes[-1]
        if all(abs(a - b) < 1e-7 for a, b in zip(last[-2:], start)):
            nodes[-1] = last[:-2] + start
        self.glyph.contours.append(path(start, *nodes, hole=hole))

    def out(self, *parts):
        self._path(parts, False)

    def cut(self, *parts):
        self._path(parts, True)

    def channel(self, x, bottom, top, bottom_cap=None, top_cap=None):
        """Continuous channel inside a straight stem at x, crossing all joins."""
        low = bottom + (self.cap if bottom_cap is None else bottom_cap)
        high = top - (self.cap if top_cap is None else top_cap)
        a = x + self.r
        b = a + self.g
        self.cut((a, low), (a, high), (b, high), (b, low))

    def oval(self, left, bottom, right, top, k=0.56, hole=False, cx=None):
        self.glyph.contours.append(oval(left, bottom, right, top, k, hole=hole, cx=cx))

    def fade(self, outside, inside, end=0.84):
        """Two sides of a curved channel from the waist to a common tip.

        Follow the two boundaries of the ink for most of the turn, then
        ease to a point as the stroke becomes a single. Interpolating
        corresponding handles preserves the tangents at the waist.
        """
        a = splitCubicAtT(*outside, end)[0]
        b = splitCubicAtT(*inside, end)[0]

        def between(i, t):
            return tuple(x + t * (y - x) for x, y in zip(a[i], b[i]))

        r = self.r / self.d
        return (
            between(1, r) + between(2, r) + between(3, 0.5),
            between(2, 1 - r) + between(1, 1 - r) + between(0, 1 - r),
        )

    def crescent(self, left, bottom, top, cx, inner_x, k=0.56, spread=1, mid=None, bar=None):
        """White left-hand bow inside a round stroke."""
        y = (bottom + top) / 2 if mid is None else mid
        d = left + self.d * spread
        b = self.b if bar is None else bar

        def turn(z, t):
            outer = ((left, y), (left, y + k * (z - y)), (cx - k * (cx - left), z), (cx, z))
            inner = ((d, y), (d, y + k * (t - y)), (inner_x - k * (inner_x - d), t), (inner_x, t))
            return outer, inner

        self.cut(
            (left + self.r * spread, y),
            *self.fade(*turn(top, top - b)),
            *self.fade(*reversed(turn(bottom, bottom + b))),
        )

    def reflect(self, x=None, y=None):
        """Reflect about the centre of a frame of width x and/or height y."""
        self.glyph.transform(lambda a, b: (a if x is None else x - a, b if y is None else y - b))
        if (x is None) != (y is None):
            for contour in self.glyph.contours:
                contour.reverse()

    def finish(self):
        tilt = TILT if self.italic else 0
        origin = self.H * 0.43 if self.char == 'D' else self.X * 0.44
        self.glyph.transform(lambda x, y: (self.offset + x + tilt * (y - origin), y))
        return self.glyph


# Genuine homographs use the same drawing and spacing.
_SHARED = dict(zip("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧϜϹοϲϳ", "ABEZHIKMNOPTYXFCocj"))


def draw(char, style, master, level=0):
    """Draw a blackboard base for one (weight, width, grade, optical size)."""
    from blackboard_caps import capital
    from blackboard_lower import lowercase
    from blackboard_figures import figure
    from blackboard_greek import greek

    p = Drawing(char, master, level, style == "double-struck-italic")
    c = _SHARED.get(char, char)
    if "A" <= c <= "Z":
        capital(p, c)
    elif "a" <= c <= "z" or c in "ıȷ":
        lowercase(p, c)
    elif "0" <= c <= "9":
        figure(p, c)
    else:
        greek(p, c)
    return p.finish()
