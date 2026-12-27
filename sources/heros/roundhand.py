"""Pointed-pen roundhand and broad-pen chancery for Anodyne math.

The drawings in roundhand_{caps,small,greek} are successive passes of
the pen. Coordinates are upright, before inclination. A node is (x, y,
pressure[, cut]), a curve adds the two control points *before* that node.
Pressure runs from a hairline (0) to a full downstroke (1). Cut moves
one edge along the tangent and the opposite edge back, in pen radii.
The two edges have independent Bezier handles, with a common tangent
at each node. A crossing of strokes is an intentional ink overlap.
"""

from math import hypot

from geom import Contour, Glyph
from roundhand_caps import capital
from roundhand_greek import greek
from roundhand_small import small


# True homographs. In particular, gamma, nu, rho and upsilon have their
# own drawings. They are not Latin y, v, p and u in either hand.
_HOMOGRAPHS = str.maketrans('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧϜϹοϲϳ', 'ABEZHIKMNOPTYXFCocj')

# Downstroke and hairline in design units. Bold script is a second math
# alphabet at *each* text weight, including Black.
_INK = {
    'script': ((35, 12), (104, 22), (148, 32), (174, 40)),
    'bold-script': ((72, 19), (148, 34), (186, 46), (205, 56)),
    'chancery': ((34, 13), (94, 31), (143, 49), (169, 61)),
}


# The lower left of a slanted letter can extend into a full-height fence.
# Reserve enough room for the returning stroke when it stands alone.
# In a run of the same hand, the preceding letter slopes away from the
# stroke and kerning can reclaim that room. Values are for Thin and Black.
_FENCE_ROOM = {
    False: (
        ('fjȷ', 181, 136),
        ('Jzϱ', 143, 94),
        ('pβ', 121, 104),
        ('ρ', 156, 137),
        ('μχϝ', 138, 116),
        ('gγ', 104, 51),
        ('yζξς', 77, 24),
        ('℘', 128, 72),
        ('GΔΞΣφ', 40, 10),
        ('Y', 34, 50),
        ('λπ', 8, 61),
        ('DZ', 16, 0),
    ),
    True: (
        ('Jfgjȷyρχϱ', 42, 33),
        ('pβμϝ℘', 25, 22),
        ('AXMNΛ', 0, 62),
        ('xΠλ', 0, 40),
        ('BDEFHIKLPRΓΞΩ', 3, 26),
    ),
}


def extra_left(char, style, master, level=0):
    """Additional left bearing in front of an upright neighbour.

    All three script sizes share the allowance. As with the advance,
    it is independent of grade. The anchor in the inclined frame moves
    right by the full amount.
    """
    c = char.translate(_HOMOGRAPHS)
    wght, wdth, _, _ = master
    broad = style == 'chancery'
    for chars, light, dark in _FENCE_ROOM[broad]:
        if c in chars:
            t = (wght - 100) / 800
            if broad and light == 0:
                t = max(0, (wght - 400) / 500)
                t *= 1 - 0.55 * (100 - wdth) / 37.5
            return round(light + t * (dark - light))
    return 0


def _mix(a, b, t):
    return a + t * (b - a)


def _inks(style, w):
    for (lo, hi), (a, b) in zip(
        ((100, 400), (400, 705), (705, 900)), zip(_INK[style], _INK[style][1:])
    ):
        if w <= hi:
            return tuple(_mix(l, r, (w - lo) / (hi - lo)) for l, r in zip(a, b))
    return _INK[style][-1]


def _unit(a, b):
    length = hypot(a, b)
    return a / length, b / length


def _outline(edges):
    pts = []
    flags = []
    for edge in edges:
        pts.extend(edge[:-1])
        flags.append(True)
        if len(edge) > 2:
            flags.extend((False, False))
    return Contour(pts, flags)


def _reverse(edges):
    return [edge[::-1] for edge in reversed(edges)]


class Pen:
    def __init__(self, char, style, master, level):
        wght, wdth, grade, opsz = master
        self.contours = []
        self.ends = []
        self.joins = []
        self.char = char
        self.allowance = extra_left(char, style, master, level)
        self.chancery = style == 'chancery'
        condensed = (100 - wdth) / 37.5
        # Small designs gain x-height and widen their fine strokes.
        # Scale the branch above x-height back towards the cap line.
        optical = (14 - opsz) / (8 if opsz <= 14 else 58)
        self.text = optical + (0.0, 0.66, 1.08)[level]
        self.xrise = 21 * optical + (0, 15, 23)[level]
        nominal, _ = _inks(style, wght)
        # Soften the grade response at the ends of the weight axis.
        requested = wght + grade * 0.77
        limited = max(100, min(900, requested))
        base, fine = _inks(style, limited)
        base += (requested - limited) * 0.039
        fine += (requested - limited) * 0.012
        black = max(0.0, (nominal - 105) / 100)
        swell = (7 - 5 * black if self.text > 0 else 4) * self.text
        reinforce = (8 - 3 * black if self.text > 0 else 4) * self.text
        self.major = (base + swell) * (1 - 0.185 * condensed)
        self.fine = (fine + reinforce) * (1 - 0.105 * condensed)
        if char.islower() or char in '∂℘':
            self.major *= 0.91
            self.fine *= 0.94
        # The grade changes the pen alone. Width, spacing and the
        # inclination of the writing line use the ungraded weight.
        # Compensate for growth at both ends of a turn. In the small
        # designs a heavier pen otherwise raises the capitals twice.
        self.zone = (self.fine - (30 if self.chancery else 21)) * 0.39
        self.heavy = (nominal - 100) / 100
        self.slant = (
            (0.19 if self.chancery else 0.455)
            - (0.01 if self.chancery else 0.045) * self.heavy
            - (0.022 if self.chancery else 0.058) * condensed
        )
        self.scale = (1 + self.heavy * 0.124 + 0.026 * self.text) * (1 - 0.277 * condensed)
        self.track = (
            (24 if self.heavy > 0 else 3) * self.heavy
            + (12 if self.text > 0 else 4) * self.text
            + 2 * condensed
        )
        self.nib = self.major / self.scale
        self.dark = max(0, (self.nib - 100) / 100)

    def _radius(self, tangent, pressure):
        x, y = tangent
        # A steeply rising hairline would otherwise lose weight under
        # the lean. Keep a little more contrast on broad downstrokes.
        hair = self.fine * (1 + min(0, pressure))
        broad = self.major * max(0, pressure)
        fine = hair * (1 - max(0, pressure))
        factor = hypot(self.scale * x + self.slant * y, y)
        return 0.5 * (fine * factor + broad * (0.72 * self.scale + 0.28 * factor)) / self.scale

    def _side(self, a, b, seg, ra, rb):
        """Fit both edge handles to the pressure between two nodes.

        At each sample project the separation of the two edges onto the
        pen normal. Its error relative to the intended stroke thickness
        is linear in the two handle adjustments. A small regularizer
        stabilizes straight and nearly straight lines.
        """
        ax, ay = seg[0] - a[0], seg[1] - a[1]
        bx, by = seg[2] - b[0], seg[3] - b[1]
        mx, my = seg[2] - seg[0], seg[3] - seg[1]
        aa = bb = min(9.0, 0.055 * hypot(b[0] - a[0], b[1] - a[1])) ** 2
        ab = ar = br = 0.0
        for t in (0.16, 0.32, 0.5, 0.68, 0.84):
            u = 1 - t
            tx, ty = _unit(
                u * u * ax + 2 * t * u * mx - t * t * bx, u * u * ay + 2 * t * u * my - t * t * by
            )
            nx, ny = -ty, tx
            s = t * t * (3 - 2 * t)
            r = self._radius((tx, ty), _mix(a[2], b[2], s))
            err = r - _mix(ra[0], rb[0], s) * nx - _mix(ra[1], rb[1], s) * ny
            fa = 3 * t * u * u * (ax * nx + ay * ny)
            fb = 3 * t * t * u * (bx * nx + by * ny)
            aa += fa * fa
            bb += fb * fb
            ab += fa * fb
            ar += fa * err
            br += fb * err
        det = aa * bb - ab * ab
        ma, mb = (bb * ar - ab * br) / det, (aa * br - ab * ar) / det
        return max(-0.80, min(0.80, ma)), max(-0.80, min(0.80, mb))

    def _tip(self, a, b, tangent, r, mode, direction):
        if mode == 'f':
            return (a, b)
        # r = round point, h = shallow heel, c = hollow chisel cut.
        fullness = {'r': 4 / 3, 'h': 0.46, 'c': -0.24}[mode]
        dx, dy = (z * direction * r * fullness for z in tangent)
        if mode == 'c':
            return (
                a,
                (_mix(a[0], b[0], 0.33) + dx, _mix(a[1], b[1], 0.33) + dy),
                (_mix(a[0], b[0], 0.67) + dx, _mix(a[1], b[1], 0.67) + dy),
                b,
            )
        return (a, (a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), b)

    def stroke(self, first, *segments, caps='rr', ring=False):
        nodes = [first]
        tangents = []
        for seg in segments:
            x, y = nodes[-1][:2]
            tangents.append(_unit(seg[0] - x, seg[1] - y))
            nodes.append(seg[4:] if len(seg) >= 7 else seg)
        if len(segments[-1]) >= 7:
            x, y = nodes[-1][:2]
            tangents.append(_unit(x - segments[-1][2], y - segments[-1][3]))
        else:
            tangents.append(tangents[-1])
        if ring:
            tangents[-1] = tangents[0]

        radii = []
        offsets = []
        for node, tangent in zip(nodes, tangents):
            r = self._radius(tangent, node[2])
            radii.append(r)
            tx, ty = tangent
            cut = node[3] if len(node) == 4 else 0
            offsets.append((r * (-ty + cut * tx), r * (tx + cut * ty)))

        left, right = [], []
        for i, seg in enumerate(segments):
            a, b = nodes[i : i + 2]
            ra, rb = offsets[i : i + 2]
            curve = len(seg) >= 7
            if curve:
                da, db = self._side(a, b, seg, ra, rb)
            for sign, edge in ((1, left), (-1, right)):
                start = a[0] + sign * ra[0], a[1] + sign * ra[1]
                end = b[0] + sign * rb[0], b[1] + sign * rb[1]
                if curve:
                    u = (
                        start[0] + (seg[0] - a[0]) * (1 + sign * da),
                        start[1] + (seg[1] - a[1]) * (1 + sign * da),
                    )
                    v = (
                        end[0] + (seg[2] - b[0]) * (1 + sign * db),
                        end[1] + (seg[3] - b[1]) * (1 + sign * db),
                    )
                    edge.append((start, u, v, end))
                else:
                    edge.append((start, end))
        if ring:
            self.contours.extend((_outline(left), _outline(_reverse(right))))
        else:
            start = self._tip(right[0][0], left[0][0], tangents[0], radii[0], caps[0], -1)
            end = self._tip(left[-1][-1], right[-1][-1], tangents[-1], radii[-1], caps[1], 1)
            self.ends.append(sum(len(edge) - 1 for edge in left))
            self.contours.append(_outline(left + [end] + _reverse(right) + [start]))

    def corner(self, x, y, dx, dy, *, turn=None):
        """Unify the previous two cuts into one sharp meeting of strokes.

        The outer corner is fixed on the writing line. The white notch
        between stems moves with the pen width, independently of the
        outer point. The two cuts to be joined must both be flat.
        """
        a, b = self.contours[-2:]
        corner = (x, y)
        nib = self.major / self.scale
        notch = (x + dx * nib, y + dy * nib)
        if turn is None:
            turn = 'left' if dy > 0 else 'right'
        left, right = (notch, corner) if turn == 'left' else (corner, notch)
        end = self.ends[-2]
        for c, i, node, side in (
            (a, end, left, -1),
            (a, end + 1, right, 1),
            (b, 0, left, 1),
            (b, -1, right, -1),
        ):
            if not c.on[i + side]:
                a0, b0 = c.pts[i]
                u, v = c.pts[i + side]
                dx, dy = node[0] - a0, node[1] - b0
                if node is notch:
                    # Keep both inner tangents pointing into the notch.
                    # Shorten their handles along the stroke.
                    tx, ty = u - a0, v - b0
                    projection = (dx * tx + dy * ty) / (tx * tx + ty * ty)
                    length = 1 - min(0.69, max(0, 0.74 * projection))
                    c.pts[i + side] = [node[0] + tx * length, node[1] + ty * length]
                else:
                    c.pts[i + side] = [u + dx * 0.68, v + dy * 0.68]
            c.pts[i] = list(node)
        self.joins.append((len(self.contours) - 2, end))

    def dot(self, x, y):
        r = (20 + 0.36 * self.major) / self.scale
        v = 19 + 0.38 * self.major
        if self.chancery:
            self.contours.append(
                Contour(
                    [(x, y + v), (x + r, y + v * 0.06), (x, y - v), (x - r, y - v * 0.06)],
                    [True] * 4,
                )
            )
        else:
            # Compensate the pen's inclination in a detached pearl.
            k = 0.55228475
            pts = [
                (0, 1),
                (k, 1),
                (1, k),
                (1, 0),
                (1, -k),
                (k, -1),
                (0, -1),
                (-k, -1),
                (-1, -k),
                (-1, 0),
                (-1, k),
                (-k, 1),
            ]
            self.contours.append(
                Contour(
                    [
                        (x + u * r - w * v * self.slant * 0.54 / self.scale, y + w * v)
                        for u, w in pts
                    ],
                    [True, False, False] * 4,
                )
            )

    def finish(self, width, shift=0):
        """Set hand-spaced sidebearings in the inclined frame."""
        advance = round(width * self.scale + 2 * self.track) + self.allowance
        offset = self.track + shift * self.scale + self.allowance
        # Splice adjacent strokes into a single outline. Duplicate
        # edges on the same cut can separate after pixel rounding.
        for i, end in reversed(self.joins):
            a = self.contours[i]
            b = self.contours.pop(i + 1)
            a.pts[end : end + 2] = b.pts
            a.on[end : end + 2] = b.on
        result = Glyph(self.char, advance, self.contours)

        def coordinates(x, y):
            y += self.xrise * max(0, min(y / 500, (730 - y) / 230))
            y += self.zone * (1 - y / 350)
            return x * self.scale + offset + self.slant * (y - 230), y

        result.transform(coordinates)
        return result


def draw(char, style, master, level=0):
    """Return one compatible, cubic, clockwise-ink math letter."""
    c = char.translate(_HOMOGRAPHS)
    p = Pen(c, style, master, level)
    if 'A' <= c <= 'Z':
        g = capital(p, c)
    elif 'a' <= c <= 'z' or c in 'ıȷℓ℘':
        g = small(p, c)
    else:
        g = greek(p, c)
    if g is None:
        raise ValueError(f'Unsupported math hand {style} for {char!r}')
    g.name = char
    return g


# Each row is a non-overlapping pair of classes, followed by the amount
# taken out of the roundhand and chancery pairs respectively. The full
# height before an accent needs the normal interval, so use only these
# unaccented letters. Preserve Greek homographs in the exposed classes.
_WORD_ROWS = (
    ('AΑΛΔ', 'VW', 116, 95),
    ('AΑΛΔ', 'YΥ', 34, 86),
    ('AΑΛΔ', 'TΤ', 12, 72),
    ('AΑΛΔ', 'OΟQΘCϹ', 30, 26),
    ('L', 'VW', 74, 147),
    ('L', 'YΥ', 37, 97),
    ('L', 'TΤ', 16, 106),
    ('L', 'OΟQΘCϹ', 26, 24),
    ('FϜ', 'AΑΛΔ', 152, 100),
    ('FϜ', 'OΟQΘCϹ', 68, 51),
    ('FϜ', 'acegoqαοσϲ', 94, 74),
    ('FϜ', 'ειω', 83, 73),
    ('FϜ', 'mnprsvwxyzuνχρκμ', 59, 39),
    ('FϜ', 'φπτ', 62, 54),
    ('Γ', 'AΑΛΔ', 103, 105),
    ('Γ', 'OΟQΘCϹ', 26, 61),
    ('Γ', 'acegoqαοσϲ', 80, 137),
    ('Γ', 'ειω', 49, 127),
    ('Γ', 'mnprsvwxyzuνχρκμ', 39, 113),
    ('Γ', 'φπτ', 54, 135),
    ('PΡ', 'AΑΛΔ', 114, 94),
    ('PΡ', 'acegoqαοσϲ', 63, 55),
    ('PΡ', 'ειω', 32, 38),
    ('PΡ', 'φπτ', 46, 34),
    ('TΤ', 'AΑΛΔ', 160, 131),
    ('TΤ', 'OΟQΘCϹ', 106, 95),
    ('TΤ', 'acegoqαοσϲ', 170, 127),
    ('TΤ', 'ειω', 156, 125),
    ('TΤ', 'mnprsvwxyzuνχρκμ', 139, 128),
    ('TΤ', 'φπτ', 149, 138),
    ('TΤ', 'f', 111, 92),
    ('TΤ', 't', 80, 120),
    ('TΤ', 'i', 37, 41),
    ('VW', 'AΑΛΔ', 104, 78),
    ('VW', 'OΟQΘCϹ', 27, 24),
    ('VW', 'acegoqαοσϲ', 50, 50),
    ('VW', 'ειω', 40, 35),
    ('VW', 'φπτ', 18, 19),
    ('YΥ', 'AΑΛΔ', 147, 84),
    ('YΥ', 'OΟQΘCϹ', 53, 41),
    ('YΥ', 'acegoqαοσϲ', 164, 83),
    ('YΥ', 'ειω', 115, 64),
    ('YΥ', 'mnprsvwxyzuνχρκμ', 106, 39),
    ('YΥ', 'φπτ', 130, 59),
    ('YΥ', 'f', 91, 38),
    ('YΥ', 't', 53, 38),
    ('Ψϒ', 'AΑΛΔ', 109, 72),
    ('Ψϒ', 'acegoqαοσϲ', 121, 71),
    ('Ψϒ', 'ειω', 76, 62),
    ('Ψϒ', 'mnprsvwxyzuνχρκμ', 79, 45),
    ('Ψϒ', 'φπτ', 89, 49),
    ('r', 'acegoqαοσϲ', 23, 45),
    ('r', 'ειω', 21, 33),
    ('ζξ', 'acegoqαοσϲ', 64, 54),
    ('ζξ', 'ειω', 69, 65),
    ('ζξ', 'mnprsvwxyzuνχρκμ', 43, 42),
    ('ζξ', 'φπτ', 58, 55),
)
WORD_PAIRS = tuple((left, right) for left, right, _, _ in _WORD_ROWS)
_WORD = {(a, b): (r, c) for left, right, r, c in _WORD_ROWS for a in left for b in right}


def word_kern(left, right, style, master, level=0):
    """Adjustment for a pair of letters, in addition to extra_left recovery."""
    amount = _WORD.get((left, right), (0, 0))[style == 'chancery']
    return scale_kern(amount, master, level)


def scale_kern(amount, master, level):
    """Class adjustments follow size, width and weight, never grade."""
    wght, wdth, _, opsz = master
    k = (1 - 0.277 * (100 - wdth) / 37.5) * (1 - 0.065 * (wght - 400) / 500)
    k *= 1 - 0.069 * max(0, (14 - opsz) / 8) - 0.04 * level
    return -round(amount * k)
