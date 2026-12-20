"""Outline geometry for deriving point-compatible masters from one cubic source.

Every operation here maps points one-to-one, so any master produced from the
same base outline is interpolation-compatible with every other.

Conventions: PostScript orientation (outer contours counter-clockwise, ink on
the left of the direction of travel); contours are closed and start on-curve;
segments are lines (on, on) or cubics (on, off, off, on).
"""
import math
from fontTools.misc.bezierTools import calcCubicBounds, splitCubicAtT

EPS = 1e-7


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
        return 0.5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))

    def reverse(self):
        segs = self.segments()
        pts, on = [], []
        # walk segments backwards; new contour starts at the old first point
        rev = []
        for s in reversed(segs):
            rev.append(tuple(reversed(s)))
        start = rev[0][0]
        pts.append(self.pts[start]); on.append(True)
        for s in rev:
            for i in s[1:-1]:
                pts.append(self.pts[i]); on.append(False)
            pts.append(self.pts[s[-1]]); on.append(True)
        pts.pop(); on.pop()  # last == start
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
        self.fillets = []      # (contour index, segment index) of degenerate corner segments
        self.dots = set()      # contour indices that are detached dots (i, j)
        self.meta = {}

    def copy(self):
        g = Glyph(self.name, self.width, [c.copy() for c in self.contours], self.unicodes)
        g.fillets = list(self.fillets)
        g.dots = set(self.dots)
        g.meta = dict(self.meta)
        return g

    def bounds(self, contours=None):
        xs0, ys0, xs1, ys1 = [], [], [], []
        for ci, c in enumerate(self.contours):
            if contours is not None and ci not in contours:
                continue
            for s in c.segments():
                P = [tuple(c.pts[i]) for i in s]
                if len(s) == 2:
                    xs0 += [P[0][0], P[1][0]]; ys0 += [P[0][1], P[1][1]]
                else:
                    b = calcCubicBounds(*P)
                    xs0.append(b[0]); ys0.append(b[1]); xs0.append(b[2]); ys0.append(b[3])
        if not xs0:
            return None
        return min(xs0), min(ys0), max(xs0), max(ys0)

    def transform(self, fx):
        for c in self.contours:
            c.pts = [list(fx(x, y)) for x, y in c.pts]


# ---------------------------------------------------------------- vectors

def unit(vx, vy):
    l = math.hypot(vx, vy)
    if l < 1e-6:
        return None
    return (vx / l, vy / l)


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cubic_pt(P, t):
    mt = 1 - t
    return (mt ** 3 * P[0][0] + 3 * mt * mt * t * P[1][0] + 3 * mt * t * t * P[2][0] + t ** 3 * P[3][0],
            mt ** 3 * P[0][1] + 3 * mt * mt * t * P[1][1] + 3 * mt * t * t * P[2][1] + t ** 3 * P[3][1])


def cubic_len(P, steps=24):
    L, prev = 0.0, P[0]
    for k in range(1, steps + 1):
        q = cubic_pt(P, k / steps)
        L += math.hypot(q[0] - prev[0], q[1] - prev[1])
        prev = q
    return L


def cubic_t_at_len(P, target, from_end=False, steps=48):
    """Parameter where the arc length measured from the start (or end) reaches target."""
    pts = [cubic_pt(P, k / steps) for k in range(steps + 1)]
    if from_end:
        pts = pts[::-1]
    acc = 0.0
    for k in range(1, steps + 1):
        d = math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1])
        if acc + d >= target:
            f = (target - acc) / d if d > 0 else 0
            t = (k - 1 + f) / steps
            return 1 - t if from_end else t
        acc += d
    return 0.0 if from_end else 1.0


def seg_dirs(P):
    """Start and end unit tangents of a segment given its points (None if degenerate)."""
    if len(P) == 2:
        u = unit(P[1][0] - P[0][0], P[1][1] - P[0][1])
        return u, u
    us = (unit(P[1][0] - P[0][0], P[1][1] - P[0][1]) or unit(P[2][0] - P[0][0], P[2][1] - P[0][1])
          or unit(P[3][0] - P[0][0], P[3][1] - P[0][1]))
    ue = (unit(P[3][0] - P[2][0], P[3][1] - P[2][1]) or unit(P[3][0] - P[1][0], P[3][1] - P[1][1])
          or unit(P[3][0] - P[0][0], P[3][1] - P[0][1]))
    return us, ue


def intersect(A, u, B, v):
    c = cross(u, v)
    if abs(c) < 1e-4:
        return None
    t = cross((B[0] - A[0], B[1] - A[1]), v) / c
    return (A[0] + t * u[0], A[1] + t * u[1])


# ---------------------------------------------------------------- offset

def _disp(u, dx, dy):
    # outward normal for ink-on-the-left orientation
    nx, ny = u[1], -u[0]
    return (dx * nx, dy * ny)


def _node_offset(P, a, b, dx, dy, limit):
    da, db = _disp(a, dx, dy), _disp(b, dx, dy)
    c, d = cross(a, b), dot(a, b)
    if abs(c) < 0.02:
        q = (P[0] + 0.5 * (da[0] + db[0]), P[1] + 0.5 * (da[1] + db[1]))
    else:
        t = cross((db[0] - da[0], db[1] - da[1]), b) / c
        q = (P[0] + da[0] + t * a[0], P[1] + da[1] + t * a[1])
    L = math.hypot(q[0] - P[0], q[1] - P[1])
    m = limit * max(abs(dx), abs(dy), 1e-9)
    if L > m:
        q = (P[0] + (q[0] - P[0]) * m / L, P[1] + (q[1] - P[1]) * m / L)
    return q


def _bern(t):
    mt = 1 - t
    return mt ** 3, 3 * mt * mt * t, 3 * mt * t * t, t ** 3


def _deriv(P, t):
    mt = 1 - t
    return (3 * mt * mt * (P[1][0] - P[0][0]) + 6 * mt * t * (P[2][0] - P[1][0]) + 3 * t * t * (P[3][0] - P[2][0]),
            3 * mt * mt * (P[1][1] - P[0][1]) + 6 * mt * t * (P[2][1] - P[1][1]) + 3 * t * t * (P[3][1] - P[2][1]))


_TS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)


def _fit_offset_cubic(P, Qs, Qe, us, ue, dx, dy, m0=1.0, m1=1.0):
    """Least-squares cubic through Qs/Qe with fixed end tangents that follows the
    displaced curve C(t) + D(n(t)).  Linear in (dx, dy) for a fixed source curve."""
    A11 = A12 = A22 = r1 = r2 = 0.0
    for t in _TS:
        b0, b1, b2, b3 = _bern(t)
        c = cubic_pt(P, t)
        u = unit(*_deriv(P, t))
        if u is None:
            continue
        mt = m0 + (m1 - m0) * t
        dd = _disp(u, dx * mt, dy * mt)
        T = (c[0] + dd[0], c[1] + dd[1])
        R = (T[0] - (b0 + b1) * Qs[0] - (b2 + b3) * Qe[0], T[1] - (b0 + b1) * Qs[1] - (b2 + b3) * Qe[1])
        A11 += b1 * b1
        A22 += b2 * b2
        A12 += -b1 * b2 * dot(us, ue)
        r1 += b1 * dot(R, us)
        r2 += -b2 * dot(R, ue)
    det = A11 * A22 - A12 * A12
    h0 = math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1])
    h1 = math.hypot(P[3][0] - P[2][0], P[3][1] - P[2][1])
    if abs(det) < 1e-9:
        al, be = h0, h1
    else:
        al = (r1 * A22 - A12 * r2) / det
        be = (A11 * r2 - A12 * r1) / det
    chord = math.hypot(Qe[0] - Qs[0], Qe[1] - Qs[1])
    al = max(0.0, min(al, 1.5 * chord + 1))
    be = max(0.0, min(be, 1.5 * chord + 1))
    if h0 < 1e-6:
        al = 0.0
    if h1 < 1e-6:
        be = 0.0
    return [Qs, (Qs[0] + al * us[0], Qs[1] + al * us[1]), (Qe[0] - be * ue[0], Qe[1] - be * ue[1]), Qe]


def _sample(Q, n=32):
    if len(Q) == 2:
        return [(Q[0][0] + (Q[1][0] - Q[0][0]) * k / n, Q[0][1] + (Q[1][1] - Q[0][1]) * k / n) for k in range(n + 1)]
    return [cubic_pt(Q, k / n) for k in range(n + 1)]


def _seg_x(p, q, r, s):
    """Intersection parameters of segments pq and rs, or None."""
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (s[0] - r[0], s[1] - r[1])
    c = cross(d1, d2)
    if abs(c) < 1e-12:
        return None
    w = (r[0] - p[0], r[1] - p[1])
    t = cross(w, d2) / c
    u = cross(w, d1) / c
    if 0 <= t <= 1 and 0 <= u <= 1:
        return t, u
    return None


def _trim(Q, t0, t1):
    """Sub-curve of Q between parameters t0 < t1."""
    if len(Q) == 2:
        a = (Q[0][0] + (Q[1][0] - Q[0][0]) * t0, Q[0][1] + (Q[1][1] - Q[0][1]) * t0)
        b = (Q[0][0] + (Q[1][0] - Q[0][0]) * t1, Q[0][1] + (Q[1][1] - Q[0][1]) * t1)
        return [a, b]
    sub = list(Q)
    if t1 < 1.0:
        sub = list(splitCubicAtT(*sub, t1)[0])
    if t0 > 0.0:
        sub = list(splitCubicAtT(*sub, t0 / t1)[1])
    return sub


def offset_contour(c, dx, dy, limit=6.0, mult=None):
    """Anisotropic offset: an edge with outward normal n moves by (dx*nx, dy*ny).

    Positive values thicken ink.  Smooth parts are fitted least-squares; at
    corners where the offset edges cross (e.g. the acute junction of an arch
    and a stem) both neighbours are trimmed to the real intersection.
    """
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return c.copy()
    P = c.pts
    segs = c.segments()
    m = len(segs)
    dirs = [seg_dirs([P[i] for i in s]) for s in segs]
    real = [k for k in range(m) if dirs[k][0] is not None]
    if not real:
        return c.copy()
    # raw offset of each real segment with simple endpoint displacement
    # per-node multipliers (e.g. local stroke thickness for proportional thinning)
    M = mult if mult is not None else [1.0] * m
    raw = {}
    for k in real:
        s = segs[k]
        us, ue = dirs[k]
        S = [tuple(P[i]) for i in s]
        m0, m1 = M[k], M[(k + 1) % m]
        Qs = _add(S[0], _disp(us, dx * m0, dy * m0))
        Qe = _add(S[-1], _disp(ue, dx * m1, dy * m1))
        raw[k] = [Qs, Qe] if len(s) == 2 else _fit_offset_cubic(S, Qs, Qe, us, ue, dx, dy, m0, m1)
    # corners: between consecutive real segments (degenerate ones in between collapse)
    node = {}
    trims = {k: [0.0, 1.0] for k in real}
    d_glob = max(abs(dx), abs(dy), 1e-9) * max(M)
    for idx, kin in enumerate(real):
        kout = real[(idx + 1) % len(real)]
        a, b = dirs[kin][1], dirs[kout][0]
        Pn = tuple(P[segs[kout][0]])
        mn = M[kout]
        d_ref = max(abs(dx), abs(dy), 1e-9) * mn
        ea, sb = raw[kin][-1], raw[kout][0]
        cr, dt = cross(a, b), dot(a, b)
        if abs(cr) < 0.02 and dt > 0:
            q = ((ea[0] + sb[0]) / 2, (ea[1] + sb[1]) / 2)
        else:
            q = _node_offset(Pn, a, b, dx * mn, dy * mn, 1e9)
            # offset edges converge (and must be trimmed) at concave corners when
            # thickening and at convex corners when thinning; otherwise they diverge
            converging = (cr < 0) == (dx + dy > 0)
            if not converging:
                L = math.hypot(q[0] - Pn[0], q[1] - Pn[1])
                mx = (1.5 if cr > 0 else 2.0) * d_ref
                if L > mx:
                    q = (Pn[0] + (q[0] - Pn[0]) * mx / L, Pn[1] + (q[1] - Pn[1]) * mx / L)
            elif len(raw[kin]) == 4 or len(raw[kout]) == 4 or math.hypot(q[0] - Pn[0], q[1] - Pn[1]) > 1.6 * d_ref:
                hit = _corner_hit(raw[kin], raw[kout], 3 * d_ref)
                if hit is not None:
                    q, tin, tout = hit
                    trims[kin][1] = min(trims[kin][1], tin)
                    trims[kout][0] = max(trims[kout][0], tout)
                else:
                    L = math.hypot(q[0] - Pn[0], q[1] - Pn[1])
                    mx = limit * d_ref
                    if L > mx:
                        q = (Pn[0] + (q[0] - Pn[0]) * mx / L, Pn[1] + (q[1] - Pn[1]) * mx / L)
        node[kin] = q
    # an edge that the offset reverses (a short flat eaten by its neighbours) is
    # collapsed to the point where the neighbours' offsets cross
    collapsed = set()
    R = len(real)
    pos = {k: i for i, k in enumerate(real)}
    for _ in range(4):
        changed = False
        for idx, k in enumerate(real):
            if k in collapsed or R - len(collapsed) < 3:
                continue
            prev = real[idx - 1]
            a, b = node[prev], node[k]
            S = [P[i] for i in segs[k]]
            ov = (S[-1][0] - S[0][0], S[-1][1] - S[0][1])
            nv = (b[0] - a[0], b[1] - a[1])
            if dot(ov, nv) >= 0 or math.hypot(*ov) > 6 * d_glob:
                continue
            j = idx - 1
            while real[j % R] in collapsed:
                j -= 1
            before = real[j % R]
            j = idx + 1
            while real[j % R] in collapsed:
                j += 1
            after = real[j % R]
            hit = _corner_hit(raw[before], raw[after], 3 * d_glob)
            if hit is not None:
                q, tin, tout = hit
                trims[before][1] = min(trims[before][1], tin)
                trims[after][0] = max(trims[after][0], tout)
            else:
                q = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            collapsed.add(k)
            # every node from the end of `before` to the start of `after` moves to q
            j = pos[before]
            while True:
                node[real[j % R]] = q
                j += 1
                if real[j % R] == after:
                    break
            changed = True
        if not changed:
            break
    Q = [None] * len(P)
    for idx, k in enumerate(real):
        s = segs[k]
        t0, t1 = trims[k]
        if t1 <= t0 + 1e-3:
            mid = (t0 + t1) / 2
            t0, t1 = max(0.0, mid - 5e-4), min(1.0, mid + 5e-4)
        pts = _trim(raw[k], t0, t1) if (t0 > 0 or t1 < 1) else list(raw[k])
        kprev = real[idx - 1]
        start, end = node[kprev], node[k]
        if k in collapsed:
            pts = [end] * len(pts)
        # move the endpoints onto the corner nodes, carrying handles along
        if len(pts) == 4:
            pts[1] = _add(pts[1], _sub(start, pts[0]))
            pts[2] = _add(pts[2], _sub(end, pts[3]))
        pts[0], pts[-1] = start, end
        for i, pt in zip(s, pts):
            Q[i] = pt
    # degenerate segments sit on their corner node
    for k in range(m):
        if dirs[k][0] is None:
            # find the node: the end of the previous real segment
            j = k
            while dirs[j % m][0] is None:
                j -= 1
            q = node[j % m]
            for i in segs[k]:
                Q[i] = q
    return Contour([list(q) for q in Q], c.on)


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _end_dir(Q, at_end):
    if at_end:
        return seg_dirs(Q)[1]
    return seg_dirs(Q)[0]


def _corner_hit(Qin, Qout, ext=0.0, n=32):
    """Where the offset incoming segment crosses the offset outgoing one, nearest the corner.

    Both are extended along their end tangents by `ext` so a corner that the
    neighbouring miter pushed outwards is still found.  Parameters in an
    extension map to 1.0 (incoming) / 0.0 (outgoing): no trim.
    """
    A = _sample(Qin, n)
    B = _sample(Qout, n)
    ua = _end_dir(Qin, True)
    ub = _end_dir(Qout, False)
    if ext > 0 and ua is not None:
        A.append((A[-1][0] + ua[0] * ext, A[-1][1] + ua[1] * ext))
    if ext > 0 and ub is not None:
        B.insert(0, (B[0][0] - ub[0] * ext, B[0][1] - ub[1] * ext))
        boff = 1
    else:
        boff = 0
    best = None
    na, nb = len(A) - 1, len(B) - 1
    for i in range(na - 1, -1, -1):
        for j in range(nb):
            r = _seg_x(A[i], A[i + 1], B[j], B[j + 1])
            if r is None:
                continue
            tin = min(1.0, (i + r[0]) / n)
            tout = max(0.0, (j - boff + r[1]) / n)
            cost = (1 - tin) + tout + (1e-3 * i if i >= n else 0)
            if best is None or cost < best[0]:
                pt = (A[i][0] + (A[i + 1][0] - A[i][0]) * r[0], A[i][1] + (A[i + 1][1] - A[i][1]) * r[0])
                best = (cost, pt, tin, tout)
        if best is not None and (1 - (min(i, n) / n)) > best[0] + 0.05:
            break
    if best is None:
        return None
    return best[1], best[2], best[3]


# ---------------------------------------------------------------- corners

def split_corners(g, min_turn_deg=20.0):
    """Insert a zero-length cubic at every convex corner (for a rounding axis)."""
    thr = math.radians(min_turn_deg)
    new_contours, fillets = [], []
    for ci, c in enumerate(g.contours):
        segs = c.segments()
        m = len(segs)
        dirs = [seg_dirs([c.pts[i] for i in s]) for s in segs]
        pts, on, fl = [], [], []
        for k, s in enumerate(segs):
            a = dirs[k - 1][1]
            b = dirs[k][0]
            P0 = c.pts[s[0]]
            corner = False
            if a is not None and b is not None:
                ang = math.atan2(cross(a, b), dot(a, b))
                corner = ang > thr
            pts.append(P0); on.append(True)
            if corner:
                # degenerate fillet segment: P0 -> (P0, P0) -> P0
                fl.append(len([o for o in on if o]) - 1)
                pts += [P0, P0, P0]; on += [False, False, True]
            for i in s[1:-1]:
                pts.append(c.pts[i]); on.append(False)
        nc = Contour(pts, on)
        new_contours.append(nc)
        for segidx in fl:
            fillets.append((ci, segidx))
    g.contours = new_contours
    g.fillets = fillets
    return g


def _fillet_handle(A, a, B, b):
    chord = math.hypot(B[0] - A[0], B[1] - A[1])
    if chord < 1e-6:
        return 0.0
    phi = abs(math.atan2(cross(a, b), dot(a, b)))
    if phi < 1e-3:
        return chord / 3
    rho = chord / (2 * math.sin(phi / 2))
    return 4.0 / 3.0 * math.tan(phi / 4) * rho


def round_corners(g, radius, amount=1.0):
    """Turn degenerate fillet segments into round arcs of about `radius` (scaled by amount)."""
    if amount <= 0 or not g.fillets:
        return g
    by_contour = {}
    for ci, si in g.fillets:
        by_contour.setdefault(ci, set()).add(si)
    for ci, fset in by_contour.items():
        c = g.contours[ci]
        segs = c.segments()
        m = len(segs)
        P = c.pts
        lens = []
        for s in segs:
            Q = [P[i] for i in s]
            lens.append(math.hypot(Q[1][0] - Q[0][0], Q[1][1] - Q[0][1]) if len(s) == 2 else cubic_len(Q))
        dirs = [seg_dirs([P[i] for i in s]) for s in segs]
        trim_start = [0.0] * m
        trim_end = [0.0] * m
        for si in fset:
            kin, kout = (si - 1) % m, (si + 1) % m
            a, b = dirs[kin][1], dirs[kout][0]
            if a is None or b is None:
                continue
            phi = math.atan2(cross(a, b), dot(a, b))
            if phi <= 0.05:
                continue
            t = radius * amount * math.tan(min(phi, math.radians(150)) / 2)
            lim_in = lens[kin] * (0.5 if ((kin - 1) % m) in fset else 0.8)
            lim_out = lens[kout] * (0.5 if ((kout + 1) % m) in fset else 0.8)
            t = max(0.0, min(t, lim_in, lim_out))
            trim_end[kin] = t
            trim_start[kout] = t
        newP = [list(p) for p in P]
        for k, s in enumerate(segs):
            ts, te = trim_start[k], trim_end[k]
            if ts <= 0 and te <= 0:
                continue
            Q = [tuple(P[i]) for i in s]
            if len(s) == 2:
                u = unit(Q[1][0] - Q[0][0], Q[1][1] - Q[0][1])
                if u is None:
                    continue
                newP[s[0]] = [Q[0][0] + u[0] * ts, Q[0][1] + u[1] * ts]
                newP[s[1]] = [Q[1][0] - u[0] * te, Q[1][1] - u[1] * te]
            else:
                t0 = cubic_t_at_len(Q, ts) if ts > 0 else 0.0
                t1 = cubic_t_at_len(Q, te, from_end=True) if te > 0 else 1.0
                if t1 <= t0 + 1e-4:
                    continue
                sub = Q
                if t1 < 1.0:
                    sub = splitCubicAtT(*sub, t1)[0]
                if t0 > 0.0:
                    sub = splitCubicAtT(*sub, t0 / t1)[1]
                for i, pnt in zip(s, sub):
                    newP[i] = list(pnt)
        # now shape each fillet as an arc between the trimmed neighbours
        for si in fset:
            s = segs[si]
            kin, kout = (si - 1) % m, (si + 1) % m
            Pin = [newP[i] for i in segs[kin]]
            Pout = [newP[i] for i in segs[kout]]
            a = seg_dirs(Pin)[1]
            b = seg_dirs(Pout)[0]
            A, B = newP[s[0]], newP[s[3]]
            if a is None or b is None:
                continue
            h = _fillet_handle(A, a, B, b)
            newP[s[1]] = [A[0] + a[0] * h, A[1] + a[1] * h]
            newP[s[2]] = [B[0] - b[0] * h, B[1] - b[1] * h]
        c.pts = newP
    return g


# ---------------------------------------------------------------- vertical zones

def remap_fn(knots):
    """Piecewise-linear y map through (pre, post) knots, slope 1 outside."""
    ks = sorted(knots)
    if not ks:
        return lambda y: y

    def f(y):
        if y <= ks[0][0]:
            return ks[0][1] + (y - ks[0][0])
        for (a0, b0), (a1, b1) in zip(ks, ks[1:]):
            if y <= a1:
                if a1 - a0 < 1e-9:
                    return b1
                return b0 + (y - a0) * (b1 - b0) / (a1 - a0)
        return ks[-1][1] + (y - ks[-1][0])
    return f


def skew(g, angle_deg, y0=0.0):
    t = math.tan(math.radians(angle_deg))
    g.transform(lambda x, y: (x + (y - y0) * t, y))
    return g


# ---------------------------------------------------------------- analysis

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


def horizontal_extremes(c):
    """(y, facing) for on-curve points with a horizontal tangent; facing +1 top, -1 bottom."""
    out = []
    segs = c.segments()
    dirs = [seg_dirs([c.pts[i] for i in s]) for s in segs]
    m = len(segs)
    for k, s in enumerate(segs):
        y = c.pts[s[0]][1]
        a = dirs[k - 1][1]
        b = dirs[k][0]
        for u in (a, b):
            if u is not None and abs(u[1]) < 0.08:
                out.append((y, -1 if u[0] > 0 else 1))
                break
    return out


def node_thickness(contours, default, cap):
    """Ink thickness under every on-curve node: distance along the inward normal
    (corner bisector) to the next outline crossing. Used to thin proportionally."""
    import numpy as np
    polys = [c.polyline(12) for c in contours]
    E0, E1 = [], []
    for p in polys:
        n = len(p)
        for i in range(n):
            E0.append(p[i]); E1.append(p[(i + 1) % n])
    if not E0:
        return [[default] * len(c.segments()) for c in contours]
    E0 = np.array(E0, float); E1 = np.array(E1, float)
    D = E1 - E0
    out = []
    for c in contours:
        segs = c.segments()
        m = len(segs)
        dirs = [seg_dirs([c.pts[i] for i in s]) for s in segs]
        res = []
        for k, s in enumerate(segs):
            a = None
            for j in range(1, m + 1):
                if dirs[(k - j) % m][1] is not None:
                    a = dirs[(k - j) % m][1]; break
            b = None
            for j in range(0, m):
                if dirs[(k + j) % m][0] is not None:
                    b = dirs[(k + j) % m][0]; break
            if a is None or b is None:
                res.append(default); continue
            # stroke thickness: shortest crossing along either edge's inward normal
            best = cap
            for e in (a, b):
                vx, vy = -e[1], e[0]               # inward (ink on the left)
                P = np.array(c.pts[s[0]], float) + np.array([vx, vy]) * 0.5
                den = vx * D[:, 1] - vy * D[:, 0]
                ok = np.abs(den) > 1e-9
                w = E0 - P
                t = np.where(ok, (w[:, 0] * D[:, 1] - w[:, 1] * D[:, 0]) / np.where(ok, den, 1), np.inf)
                u = np.where(ok, (w[:, 0] * vy - w[:, 1] * vx) / np.where(ok, den, 1), -1)
                hit = ok & (t > 1.0) & (u >= 0) & (u <= 1)
                if hit.any():
                    best = min(best, float(t[hit].min()) + 0.5)
            res.append(best if best < cap else default)
        out.append(res)
    return out
