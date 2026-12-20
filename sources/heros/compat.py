"""Make the eight TeX Gyre Heros styles point-compatible.

The styles come from one production pipeline, so their outlines are close in
structure, but many glyphs differ by a few nodes. Each contour of every style
is aligned to Regular with a small edit-distance alignment over on-curve nodes
(positions normalised to the contour's own box, italics unslanted first, plus
tangent agreement). Wherever one side has a node the other lacks, the other
side's path is split at the same arc-length fraction, so no outline changes
shape. Lines facing curves become cubics with thirds handles.
"""
import math
from fontTools.misc.bezierTools import splitCubicAtT

from geom import Contour, cubic_len, cubic_t_at_len, seg_dirs, unit, cross, dot

ITALIC_TAN = math.tan(math.radians(12))


# ---------------------------------------------------------------- segment lists

def to_segs(c):
    return [[tuple(c.pts[i]) for i in s] for s in c.segments()]


def from_segs(segs):
    pts, on = [], []
    for s in segs:
        pts.append(s[0]); on.append(True)
        for p in s[1:-1]:
            pts.append(p); on.append(False)
    return Contour(pts, on)


def seg_len(s):
    if len(s) == 2:
        return math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1])
    return cubic_len(s)


def split_seg(s, f):
    """Split a segment at arc-length fraction f -> two segments."""
    if len(s) == 2:
        m = (s[0][0] + (s[1][0] - s[0][0]) * f, s[0][1] + (s[1][1] - s[0][1]) * f)
        return [s[0], m], [m, s[1]]
    L = cubic_len(s)
    t = cubic_t_at_len(s, f * L) if L > 1e-6 else f
    t = min(max(t, 1e-4), 1 - 1e-4)
    a, b = splitCubicAtT(*s, t)
    return list(a), list(b)


def as_cubic(s):
    if len(s) == 4:
        return s
    p0, p3 = s
    return [p0, (p0[0] + (p3[0] - p0[0]) / 3, p0[1] + (p3[1] - p0[1]) / 3),
            (p0[0] + 2 * (p3[0] - p0[0]) / 3, p0[1] + 2 * (p3[1] - p0[1]) / 3), p3]


def signed_area(segs):
    pts = []
    for s in segs:
        if len(s) == 2:
            pts.append(s[0])
        else:
            for k in range(8):
                t = k / 8
                mt = 1 - t
                pts.append((mt ** 3 * s[0][0] + 3 * mt * mt * t * s[1][0] + 3 * mt * t * t * s[2][0] + t ** 3 * s[3][0],
                            mt ** 3 * s[0][1] + 3 * mt * mt * t * s[1][1] + 3 * mt * t * t * s[2][1] + t ** 3 * s[3][1]))
    n = len(pts)
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))


def reverse_segs(segs):
    return [list(reversed(s)) for s in reversed(segs)]


# ---------------------------------------------------------------- node descriptors

def descriptors(segs, italic):
    """Per on-curve node: normalised position and in/out tangents (italics unslanted)."""
    def un(p):
        return (p[0] - p[1] * ITALIC_TAN, p[1]) if italic else p
    pts = [un(s[0]) for s in segs]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for s in segs:
        for p in s:
            q = un(p); xs.append(q[0]); ys.append(q[1])
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = max(x1 - x0, 1.0), max(y1 - y0, 1.0)
    out = []
    n = len(segs)
    for k in range(n):
        s_in = [un(p) for p in segs[k - 1]]
        s_out = [un(p) for p in segs[k]]
        a = seg_dirs(s_in)[1]
        b = seg_dirs(s_out)[0]
        p = pts[k]
        corner = a is not None and b is not None and abs(math.atan2(cross(a, b), dot(a, b))) > math.radians(20)
        out.append(((p[0] - x0) / w, (p[1] - y0) / h, a, b, corner))
    return out


def match_cost(d1, d2):
    pos = (d1[0] - d2[0]) ** 2 + (d1[1] - d2[1]) ** 2
    tang = 0.0
    for a, b in ((d1[2], d2[2]), (d1[3], d2[3])):
        if a is not None and b is not None:
            tang += (1 - dot(a, b)) / 2
        else:
            tang += 0.25
    return 4 * pos + 0.5 * tang + (0.04 if d1[4] != d2[4] else 0.0)


SKIP = 0.07


def align(dr, ds, rot):
    """Edit-distance alignment of node lists, ds rotated by rot; node 0 matches node rot.
    Returns (cost, path of matched (i, j) pairs ending with the closure (n, m))."""
    n, m = len(dr), len(ds)
    s = [ds[(j + rot) % m] for j in range(m)]
    r = dr
    INF = float("inf")
    D = [[INF] * m for _ in range(n)]
    B = [[None] * m for _ in range(n)]
    D[0][0] = match_cost(r[0], s[0])
    for i in range(n):
        for j in range(m):
            if i == 0 and j == 0:
                continue
            best, arg = INF, None
            if i > 0 and j > 0:
                c = D[i - 1][j - 1] + match_cost(r[i], s[j])
                if c < best:
                    best, arg = c, (i - 1, j - 1, "m")
            if i > 0 and D[i - 1][j] + SKIP < best:
                best, arg = D[i - 1][j] + SKIP, (i - 1, j, "r")
            if j > 0 and D[i][j - 1] + SKIP < best:
                best, arg = D[i][j - 1] + SKIP, (i, j - 1, "s")
            D[i][j], B[i][j] = best, arg
    # end on the last matched pair; nodes after it are skips before the closure
    best_end, bi, bj = INF, 0, 0
    for i in range(n):
        for j in range(m):
            if B[i][j] is not None and B[i][j][2] != "m" and not (i == 0 and j == 0):
                continue
            c = D[i][j] + SKIP * ((n - 1 - i) + (m - 1 - j))
            if c < best_end:
                best_end, bi, bj = c, i, j
    path = [(n, m)]
    i, j = bi, bj
    path.append((i, j))
    while (i, j) != (0, 0):
        pi, pj, kind = B[i][j]
        i, j = pi, pj
        if (i, j) == (0, 0) or B[i][j][2] == "m":
            path.append((i, j))
    path = sorted(set(path))
    return best_end, path


def best_alignment(dr, ds):
    n, m = len(dr), len(ds)
    cands = sorted(range(m), key=lambda j: match_cost(dr[0], ds[j]))[:5]
    best = None
    for rot in cands:
        cost, path = align(dr, ds, rot)
        if best is None or cost < best[0]:
            best = (cost, rot, path)
    return best


# ---------------------------------------------------------------- inserting nodes

def cumulative(segs, a, b):
    """Arc-length positions of nodes a..b (b may wrap = len)."""
    n = len(segs)
    pos = [0.0]
    for k in range(a, b):
        pos.append(pos[-1] + seg_len(segs[k % n]))
    return pos


def insert_fractions(segs_list, a, b, fracs):
    """In every contour of segs_list, add nodes between node a and node b (indices on
    the shared structure) at arc-length fractions `fracs` of that stretch, measured
    on the first contour. Returns the new segment lists and the number inserted."""
    if not fracs:
        return segs_list
    ref = segs_list[0]
    n = len(ref)
    pos = cumulative(ref, a, b)
    total = pos[-1] if pos[-1] > 0 else 1.0
    # map each fraction to (segment offset, local fraction) on the reference
    targets = []
    for f in sorted(fracs):
        d = f * total
        k = 0
        while k < len(pos) - 2 and pos[k + 1] < d:
            k += 1
        L = pos[k + 1] - pos[k]
        lf = (d - pos[k]) / L if L > 1e-9 else 0.5
        targets.append((k, min(max(lf, 0.02), 0.98)))
    out = []
    for segs in segs_list:
        segs = [list(s) for s in segs]
        # group local fractions per segment, split from the end so indices hold
        per = {}
        for k, lf in targets:
            per.setdefault(k, []).append(lf)
        for k in sorted(per, reverse=True):
            idx = (a + k) % len(segs)
            s = segs[idx]
            pieces = []
            rest, done = s, 0.0
            for lf in sorted(per[k]):
                f_rel = (lf - done) / (1 - done)
                p1, rest = split_seg(rest, min(max(f_rel, 0.02), 0.98))
                pieces.append(p1)
                done = lf
            pieces.append(rest)
            segs[idx:idx + 1] = pieces
        out.append(segs)
    return out


def make_group_compatible(group_segs, new_segs, italic_flags, new_italic):
    """group_segs: list of compatible segment lists (index 0 = reference).
    Returns (updated group, aligned new contour, cost)."""
    ref = group_segs[0]
    if (signed_area(ref) > 0) != (signed_area(new_segs) > 0):
        new_segs = reverse_segs(new_segs)
    dr = descriptors(ref, italic_flags[0])
    ds = descriptors(new_segs, new_italic)
    cost, rot, path = best_alignment(dr, ds)
    m = len(new_segs)
    new_segs = new_segs[rot:] + new_segs[:rot]
    # walk matched pairs from the end so earlier indices stay valid
    for (ia, ja), (ib, jb) in reversed(list(zip(path, path[1:]))):
        r_extra = list(range(ia + 1, ib))
        s_extra = list(range(ja + 1, jb))
        if not r_extra and not s_extra:
            continue
        rpos = cumulative(group_segs[0], ia, ib)
        spos = cumulative(new_segs, ja, jb)
        rf = [rpos[k - ia] / rpos[-1] for k in r_extra] if rpos[-1] > 0 else []
        sf = [spos[k - ja] / spos[-1] for k in s_extra] if spos[-1] > 0 else []
        # reference side needs the S nodes, S side needs the R nodes
        group_segs = insert_fractions(group_segs, ia, ib, sf)
        new_segs = insert_fractions([new_segs], ja, jb, rf)[0]
    if len(new_segs) != len(group_segs[0]):
        raise ValueError(f"alignment failed: {len(new_segs)} vs {len(group_segs[0])}")
    # harmonise segment types
    all_segs = group_segs + [new_segs]
    for k in range(len(new_segs)):
        if any(len(s[k]) == 4 for s in all_segs):
            for s in all_segs:
                s[k] = as_cubic(s[k])
    return all_segs[:-1], all_segs[-1], cost


def match_contours(ref_contours, contours, italic_ref, italic):
    """Order `contours` to correspond with ref_contours (by normalised centroid and area)."""
    def info(cs, it):
        allp = [p for c in cs for p in c.pts]
        sk = (lambda p: (p[0] - p[1] * ITALIC_TAN, p[1])) if it else (lambda p: p)
        xs = [sk(p)[0] for p in allp]; ys = [sk(p)[1] for p in allp]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        res = []
        for c in cs:
            ps = [sk(p) for p in c.pts]
            cx = sum(p[0] for p in ps) / len(ps); cy = sum(p[1] for p in ps) / len(ps)
            res.append(((cx - x0) / max(x1 - x0, 1), (cy - y0) / max(y1 - y0, 1), c.signed_area() > 0))
        return res
    a = info(ref_contours, italic_ref)
    b = info(contours, italic)
    import itertools
    n = len(a)
    if n <= 6:
        best = min(itertools.permutations(range(n)),
                   key=lambda perm: sum((a[i][0] - b[perm[i]][0]) ** 2 + (a[i][1] - b[perm[i]][1]) ** 2
                                        + (0 if a[i][2] == b[perm[i]][2] else 1) for i in range(n)))
    else:
        best = list(range(n))
    return [contours[k] for k in best]


def compatible_glyph(per_style, italic_flags):
    """per_style: list of contour lists (index 0 = Regular). Returns list of compatible contour lists."""
    nstyle = len(per_style)
    ordered = [per_style[0]] + [match_contours(per_style[0], cs, italic_flags[0], italic_flags[k])
                                for k, cs in enumerate(per_style[1:], start=1)]
    ncont = len(per_style[0])
    result = [[None] * ncont for _ in range(nstyle)]
    worst = 0.0
    for ci in range(ncont):
        group = [to_segs(ordered[0][ci])]
        flags = [italic_flags[0]]
        for k in range(1, nstyle):
            group, new, cost = make_group_compatible(group, to_segs(ordered[k][ci]), flags, italic_flags[k])
            group.append(new)
            flags.append(italic_flags[k])
            worst = max(worst, cost / max(1, len(group[0])))
        for k in range(nstyle):
            result[k][ci] = from_segs(group[k])
    return result, worst
