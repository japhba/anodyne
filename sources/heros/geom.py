"""Closed cubic contours, bounding boxes and sampling for the master drawings."""

from fontTools.misc.bezierTools import calcCubicBounds


class Contour:
    __slots__ = ("pts", "on")

    def __init__(self, pts, on):
        self.pts = [list(p) for p in pts]
        self.on = list(on)

    def copy(self):
        return Contour(self.pts, self.on)

    def segments(self):
        """List of index tuples: (i0, i3) for a line, (i0, i1, i2, i3) for a cubic."""
        n = len(self.pts)
        on_idx = [i for i in range(n) if self.on[i]]
        segs = []
        for k, i0 in enumerate(on_idx):
            i3 = on_idx[(k + 1) % len(on_idx)]
            offs = []
            j = (i0 + 1) % n
            while j != i3:
                offs.append(j)
                j = (j + 1) % n
            if not offs:
                segs.append((i0, i3))
            elif len(offs) == 2:
                segs.append((i0, offs[0], offs[1], i3))
            else:
                raise ValueError(f"unsupported segment with {len(offs)} off-curve points")
        return segs

    def signed_area(self):
        p = self.polyline(8)
        n = len(p)
        return 0.5 * sum(
            p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)
        )

    def reverse(self):
        segs = self.segments()
        pts, on = [], []
        # walk segments backwards; new contour starts at the old first point
        rev = []
        for s in reversed(segs):
            rev.append(tuple(reversed(s)))
        start = rev[0][0]
        pts.append(self.pts[start])
        on.append(True)
        for s in rev:
            for i in s[1:-1]:
                pts.append(self.pts[i])
                on.append(False)
            pts.append(self.pts[s[-1]])
            on.append(True)
        pts.pop()
        on.pop()  # last == start
        self.pts, self.on = [list(p) for p in pts], on

    def polyline(self, steps=12):
        out = []
        for s in self.segments():
            P = [self.pts[i] for i in s]
            if len(s) == 2:
                out.append(tuple(P[0]))
            else:
                for k in range(steps):
                    t = k / steps
                    out.append(cubic_pt(P, t))
        return out


class Glyph:
    def __init__(self, name, width, contours, unicodes=()):
        self.name = name
        self.width = width
        self.contours = contours
        self.unicodes = list(unicodes)
        self.dots = set()  # contour indices that are detached dots (i, j)
        self.meta = {}

    def copy(self):
        g = Glyph(self.name, self.width, [c.copy() for c in self.contours], self.unicodes)
        g.dots = set(self.dots)
        g.meta = dict(self.meta)
        return g

    def bounds(self, contours=None):
        xs0, ys0 = [], []
        for ci, c in enumerate(self.contours):
            if contours is not None and ci not in contours:
                continue
            for s in c.segments():
                P = [tuple(c.pts[i]) for i in s]
                if len(s) == 2:
                    xs0 += [P[0][0], P[1][0]]
                    ys0 += [P[0][1], P[1][1]]
                else:
                    b = calcCubicBounds(*P)
                    xs0.append(b[0])
                    ys0.append(b[1])
                    xs0.append(b[2])
                    ys0.append(b[3])
        if not xs0:
            return None
        return min(xs0), min(ys0), max(xs0), max(ys0)

    def transform(self, fx):
        for c in self.contours:
            c.pts = [list(fx(x, y)) for x, y in c.pts]


def cubic_pt(P, t):
    mt = 1 - t
    return (
        mt**3 * P[0][0] + 3 * mt * mt * t * P[1][0] + 3 * mt * t * t * P[2][0] + t**3 * P[3][0],
        mt**3 * P[0][1] + 3 * mt * mt * t * P[1][1] + 3 * mt * t * t * P[2][1] + t**3 * P[3][1],
    )


def runs_on_line(g, y=None, x=None, contours=None, steps=16):
    hits = []
    for ci, c in enumerate(g.contours):
        if contours is not None and ci not in contours:
            continue
        p = c.polyline(steps)
        n = len(p)
        for i in range(n):
            (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]
            if y is not None:
                if (y0 <= y < y1) or (y1 <= y < y0):
                    hits.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            else:
                if (x0 <= x < x1) or (x1 <= x < x0):
                    hits.append(y0 + (x - x0) * (y1 - y0) / (x1 - x0))
    hits.sort()
    return [(hits[i], hits[i + 1]) for i in range(0, len(hits) - 1, 2)]
