"""Arabic mathematical letters for Anodyne.

These are isolated mathematical identifiers. The initial, stretched, tailed
and looped signs have their own construction, independent of Arabic text
joining. A second pen travels along the principal stroke of each blackboard
letter. Dots always have their own, solid impressions.
"""

from fontTools.misc.bezierTools import splitCubicAtT

from blackboard import weight_value
from drawing import mix, path
from geom import Glyph


# The low five bits identify a letter across the six Arabic math alphabets.
# List the assigned cells explicitly so builds are independent of unicodedata.
_ROWS = (
    "00 01 02 03 05 06 07 08 09 0A 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F",
    "01 02 04 07 09 0A 0B 0C 0D 0E 0F 10 11 12 14 15 16 17 19 1B",
    "02 07 09 0B 0D 0E 0F 11 12 14 17 19 1B 1D 1F",
    "01 02 04 07 08 09 0A 0C 0D 0E 0F 10 11 12 14 15 16 17 19 1A 1B 1C 1E",
    "00 01 02 03 04 05 06 07 08 09 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B",
    "01 02 03 05 06 07 08 09 0B 0C 0D 0E 0F 10 11 12 13 14 15 16 17 18 19 1A 1B",
)
CHARS = "".join(
    chr(0x1EE00 + 32 * row + int(cell, 16))
    for row, cells in enumerate(_ROWS)
    for cell in cells.split()
)


def reverse(line):
    """Turn an open sequence of line / cubic fragments around."""
    out = [line[-1][-2:]]
    for i in range(len(line) - 1, 0, -1):
        segment = line[i]
        out.append(
            segment[2:4] + segment[:2] + line[i - 1][-2:] if len(segment) == 6 else line[i - 1][-2:]
        )
    return out


def _trim_start(line, t):
    """Shorten the first segment to leave a bridge of ink at the terminal."""
    a, b = line[:2]
    if len(b) == 2:
        return [tuple(mix(u, v, t) for u, v in zip(a, b)), *line[1:]]
    p, q, r, s = splitCubicAtT(a, b[:2], b[2:4], b[4:], t)[1]
    return [p, q + r + s, *line[2:]]


class Pen:
    def __init__(self, char, master, level):
        wght, wdth, grade, opsz = master
        self.glyph = Glyph(char, 0, [])
        self.base = ord(char) & 31
        row = (ord(char) >> 5) & 7
        self.initial = row == 1
        self.tailed = row == 2
        self.stretched = row == 3
        self.looped = row == 4
        self.double = row == 5
        self.short = self.initial or self.stretched

        caption = max(0, (14 - opsz) / 8)
        display = max(0, (opsz - 14) / 58)
        narrow = (100 - wdth) / 37.5
        script = (0, 1, 1.65)[level]

        def weight(*values):
            return weight_value(wght, *values)

        # A little expansion at each transition keeps the repeated teeth,
        # loop crossings and dot clusters clear in the narrow black master.
        self.sx = weight(0.947, 1, 1.078, 1.134) * (1 - 0.257 * narrow)
        self.sx *= 1 + 0.03 * caption - 0.017 * display + 0.043 * script
        self.height = 724
        self.lift = 12 * caption - 8 * display + 14 * script
        self.space = weight(1.11, 1, 0.95, 0.92) * (1 - 0.23 * narrow)
        self.space *= 1 + 0.20 * caption - 0.14 * display + 0.25 * script
        change = grade / (150 if grade >= 0 else 100) * weight(4, 9, 8, 7)
        boost = (5 * caption - 4 * display + 7 * script) * weight(1, 1, 0.83, 0.67)
        vx = (1 - 0.135 * narrow) / self.sx
        hy = 1 - 0.047 * narrow
        v, h = weight(24, 78, 118, 144), weight(23, 73, 110, 132)
        # Growth measures the widening around the joins, excluding grade.
        self.growth = (v + boost) * vx - 78
        if self.double:
            v, h = weight(23, 65, 98, 116), weight(22, 61, 89, 106)
        self.v = (v + boost + change) * vx
        self.h = (h + 0.92 * boost + change) * hy
        self.r = (weight(20, 44, 66, 79) + 0.85 * boost + 0.86 * change) * vx
        gap = weight(59, 63, 61, 59) + 8 * caption - 5 * display + 9 * script
        self.d = 2 * self.r + (gap - 0.55 * change) * (1 - 0.17 * narrow) / self.sx
        self.b = self.d * hy / vx * 0.89
        self.diam = (weight(58, 112, 141, 156) + 0.84 * boost + 0.66 * change) * hy
        self.dotwidth = self.diam * (1 - 0.06 * narrow) / self.sx
        self.dotgap = (37 + 5 * caption + 7 * script - 5 * display) / self.sx
        self.rounding = 0.245 + 0.012 * caption - 0.015 * display + 0.014 * script

    def frame(self, width, left=48, right=48):
        # The stretched upright may meet an italic superscript in a
        # different bidirectional run. Kerning cannot cross that boundary.
        extra = max(0, 94 - left * self.space) if self.stretched else 0
        self.offset = left * self.space + extra
        self.glyph.width = round(width * self.sx + (left + right) * self.space + extra)

    def out(self, *parts):
        self.glyph.contours.append(path(*parts))

    def cut(self, *parts):
        self.glyph.contours.append(path(*parts, hole=True))

    def inline(self, outer, inner, start, end, fade_start=False, fade_end=False):
        """Draw the channel from matched, explicitly drawn stroke edges.

        At a transition into a single stroke the two sides meet in a point.
        Otherwise the white ends with the same cut as the pen.
        """
        if not self.double:
            return

        def side(t):
            line = [tuple(mix(u, v, t) for u, v in zip(a, b)) for a, b in zip(outer, inner)]
            line = _trim_start(line, start)
            return reverse(_trim_start(reverse(line), end))

        a = side(self.r / self.d)
        b = side(1 - self.r / self.d)
        if fade_start:
            a[0] = b[0] = tuple((u + v) / 2 for u, v in zip(a[0], b[0]))
        if fade_end:
            tip = tuple((u + v) / 2 for u, v in zip(a[-1][-2:], b[-1][-2:]))
            a[-1], b[-1] = a[-1][:-2] + tip, b[-1][:-2] + tip
        self.cut(*a, *reverse(b)[int(fade_end) :])

    def dots(self, x, y, n=1):
        """The lower row sits at (x, y). The third dot is raised."""
        k = 1 if n == 1 else 0.91
        a, b = self.dotwidth * k / 2, self.diam * k / 2

        def dot(cx, cy):
            # Four short quadratic corners joined on their common tangents.
            # Store them as exact cubics. This leaves long enough handles
            # after TT conversion even on the smallest dot in Thin.
            e = self.rounding
            parts = []
            for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0)):

                def corner(u, v):
                    return cx + a * (x * u + y * v), cy + b * (y * u - x * v)

                parts.append(corner(1 - e, -2 * e))
                parts.append(
                    corner(1 + e / 3, -2 * e / 3)
                    + corner(1 + e / 3, 2 * e / 3)
                    + corner(1 - e, 2 * e)
                )
            self.out(*parts)

        if n == 1:
            dot(x, y)
        else:
            dx = a + self.dotgap / 2
            dot(x - dx, y)
            dot(x + dx, y)
            if n == 3:
                dot(x, y + 1.66 * b + self.dotgap * self.sx * 0.79)

    def finish(self):
        self.glyph.transform(lambda x, y: (self.offset + x * self.sx, y))
        return self.glyph


def draw(char, master, level=0):
    """Draw one mathematical Arabic letter in its encoded form, upright."""
    from matharabic_bowls import bowl
    from matharabic_heads import head

    if char not in CHARS:
        raise ValueError(f"No Arabic math drawing for {char!r}")
    p = Pen(char, master, level)
    if not bowl(p):
        head(p)
    return p.finish()
