"""Build the base (default-master) glyph set from TeX Gyre Heros Regular.

Collects letters, figures and a little punctuation, constructs the glyphs
Heros lacks (single-storey a, double-storey g, fraction figures, superiors,
small-cap figures, narrow figures, case forms, extra ligatures), then splits
convex corners so a rounding master can be derived.
"""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import pathops

from geom import Contour, Glyph, offset_contour, split_corners, runs_on_line, horizontal_extremes

HEROS = "src/heros/texgyreheros-regular.otf"

FIGS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
SUPS_U = [0x2070, 0x00B9, 0x00B2, 0x00B3, 0x2074, 0x2075, 0x2076, 0x2077, 0x2078, 0x2079]
SINF_U = [0x2080 + i for i in range(10)]

# metrics of the source design
XH, CAP, FIGH, DESC = 524, 729, 709, -218
STEM_V, STEM_H = 85.0, 77.0

PUNCT = {
    "space": 0x20, "exclam": 0x21, "quotedbl": 0x22, "numbersign": 0x23, "percent": 0x25,
    "ampersand": 0x26, "quotesingle": 0x27, "parenleft": 0x28, "parenright": 0x29,
    "comma": 0x2C, "hyphen": 0x2D, "period": 0x2E, "slash": 0x2F, "colon": 0x3A,
    "semicolon": 0x3B, "question": 0x3F, "at": 0x40, "endash": 0x2013, "emdash": 0x2014,
    "quoteleft": 0x2018, "quoteright": 0x2019, "quotedblleft": 0x201C, "quotedblright": 0x201D,
    "fraction": 0x2044, "ordfeminine": 0xAA, "ordmasculine": 0xBA,
    "plus": 0x2B, "equal": 0x3D,
}


def contours_from_pen(value):
    """RecordingPen value -> list[Contour] (cubic/line only)."""
    out, pts, on = [], [], []
    cur = None

    def finish():
        if pts:
            # drop duplicated closing point
            if len(pts) > 1 and on[-1] and abs(pts[-1][0] - pts[0][0]) < 1e-6 and abs(pts[-1][1] - pts[0][1]) < 1e-6:
                pts.pop(); on.pop()
            out.append(Contour(list(pts), list(on)))
        pts.clear(); on.clear()

    for op, args in value:
        if op == "moveTo":
            finish()
            pts.append(args[0]); on.append(True)
            cur = args[0]
        elif op == "lineTo":
            pts.append(args[0]); on.append(True); cur = args[0]
        elif op == "curveTo":
            if len(args) != 3:
                raise ValueError("curveTo with %d args" % len(args))
            pts += [args[0], args[1], args[2]]; on += [False, False, True]; cur = args[2]
        elif op == "qCurveTo":
            # convert quadratic runs to cubics
            q = [cur] + list(args)
            for i in range(1, len(q) - 1):
                p0 = q[i - 1] if i == 1 else ((q[i - 1][0] + q[i][0]) / 2, (q[i - 1][1] + q[i][1]) / 2)
                c = q[i]
                p1 = q[i + 1] if i == len(q) - 2 else ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2)
                c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
                c2 = (p1[0] + 2 / 3 * (c[0] - p1[0]), p1[1] + 2 / 3 * (c[1] - p1[1]))
                pts += [c1, c2, p1]; on += [False, False, True]
            cur = q[-1]
        elif op in ("closePath", "endPath"):
            finish()
    finish()
    return out


def to_pathops(contours):
    p = pathops.Path()
    for c in contours:
        segs = c.segments()
        P = c.pts
        p.moveTo(*P[segs[0][0]])
        for s in segs:
            if len(s) == 2:
                p.lineTo(*P[s[1]])
            else:
                p.cubicTo(*P[s[1]], *P[s[2]], *P[s[3]])
        p.close()
    return p


def from_pathops(path):
    rp = RecordingPen()
    path.draw(rp)
    cs = contours_from_pen(rp.value)
    cs = [c for c in cs if abs(c.signed_area()) > 60]   # drop boolean slivers
    return normalize_orientation(cs)


def normalize_orientation(cs):
    """Outer contours counter-clockwise, holes clockwise (depth parity)."""
    polys = [c.polyline(8) for c in cs]

    def inside(pt, poly):
        x, y = pt
        n, ins = len(poly), False
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            if (y0 > y) != (y1 > y):
                if x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                    ins = not ins
        return ins
    for i, c in enumerate(cs):
        depth = sum(1 for j, pj in enumerate(polys) if j != i and inside(polys[i][0], pj))
        want_ccw = depth % 2 == 0
        if (c.signed_area() > 0) != want_ccw:
            c.reverse()
    return cs


def boolean(op, a_contours, b_contours):
    a, b = to_pathops(a_contours), to_pathops(b_contours)
    res = pathops.op(a, b, {"union": pathops.PathOp.UNION, "intersection": pathops.PathOp.INTERSECTION,
                            "difference": pathops.PathOp.DIFFERENCE}[op])
    return from_pathops(res)


def union_all(contours):
    p = to_pathops(contours)
    p.simplify(fix_winding=True)
    return from_pathops(p)


def rect(x0, y0, x1, y1):
    return Contour([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [True] * 4)


def translated(contours, tx, ty):
    return [Contour([(x + tx, y + ty) for x, y in c.pts], c.on) for c in contours]


def scaled(contours, sx, sy, ox=0.0, oy=0.0):
    return [Contour([(ox + (x - ox) * sx, oy + (y - oy) * sy) for x, y in c.pts], c.on) for c in contours]


def load_heros():
    f = TTFont(HEROS)
    gs = f.getGlyphSet()
    hm = f["hmtx"]

    def get(name):
        rp = RecordingPen()
        gs[name].draw(rp)
        return contours_from_pen(rp.value), hm[name][0]
    return f, get


def derive_small(src, name, scale, weight_ratio, shift_y, width_extra=0.0, sx=None):
    """Scaled copy of a glyph with stroke compensation so stems end at weight_ratio of normal."""
    sx = scale if sx is None else sx
    cs = scaled(src.contours, sx, scale)
    cdx = (weight_ratio - sx) * STEM_V / 2
    cdy = (weight_ratio - scale) * STEM_H / 2
    cs = [offset_contour(c, cdx, cdy) for c in cs]
    g = Glyph(name, 0, cs)
    b = g.bounds()
    width = src.width * sx + 2 * cdx + width_extra
    # centre the ink in the new advance
    tx = (width - (b[2] - b[0])) / 2 - b[0]
    g.contours = translated(g.contours, tx, shift_y)
    g.width = round(width)
    return g


def build_base():
    f, get = load_heros()
    cmap = f.getBestCmap()
    glyphs = {}

    def add(name, src=None, uni=None):
        cs, w = get(src or name)
        g = Glyph(name, w, cs, [uni] if uni else [])
        glyphs[name] = g
        return g

    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz":
        add(ch, ch, ord(ch))
    for i, fg in enumerate(FIGS):
        add(fg, fg + ".prop", 0x30 + i)          # Google Sans default: proportional figures
        add(fg + ".tf", fg)                       # Heros default figures are tabular
        add(fg + ".osf", fg + ".oldstyle")
        add(fg + ".tosf", fg + ".taboldstyle")
    for ch in "abcdefghijklmnopqrstuvwxyz":
        add(ch + ".sc", ch + ".sc")
    for lig in ["f_f", "f_i", "f_l", "f_f_i", "f_f_l", "f_k"]:
        add(lig)
    for name, u in PUNCT.items():
        add(name, name, u)
    nb = glyphs["space"].copy(); nb.name = "uni00A0"; nb.unicodes = [0xA0]; glyphs["uni00A0"] = nb

    # slashed zero: tabular from Heros, proportional re-spaced to zero's metrics
    add("zero.slash.tf", "zero.slash")
    z, zt = glyphs["zero"], glyphs["zero.tf"]
    dx = z.bounds()[0] - zt.bounds()[0]
    zs = Glyph("zero.slash", z.width, translated(glyphs["zero.slash.tf"].contours, dx, 0))
    glyphs["zero.slash"] = zs

    # fraction figures, superiors, inferiors (Heros has only three superiors)
    sc_scale = XH / FIGH
    for i, fg in enumerate(FIGS):
        base = glyphs[fg]
        top = FIGH
        numr = derive_small(base, fg + ".numr", 0.60, 0.80, 0)
        glyphs[numr.name] = numr
        dn = derive_small(base, fg + ".dnom", 0.60, 0.80, 0)
        glyphs[dn.name] = dn
        sup = Glyph(fg + ".sups", numr.width, [c.copy() for c in numr.contours], [SUPS_U[i]])
        glyphs[sup.name] = sup
        inf = Glyph(fg + ".sinf", dn.width, translated(dn.contours, 0, -150), [SINF_U[i]])
        glyphs[inf.name] = inf
        smc = derive_small(base, fg + ".sc", sc_scale, 0.92, (0.92 - sc_scale) * STEM_H / 2, width_extra=12)
        glyphs[smc.name] = smc
        thin = derive_small(base, fg + ".ss03", 1.0, 1.0, 0, sx=0.84)
        thin.width = round(base.width * 0.86)
        b = thin.bounds()
        thin.contours = translated(thin.contours, (thin.width - (b[2] - b[0])) / 2 - b[0], 0)
        glyphs[thin.name] = thin
    # numerators/superiors: flat top of one.numr on the figure height
    off = FIGH - glyphs["one.numr"].bounds()[3]
    for fg in FIGS:
        for suf in (".numr", ".sups"):
            g = glyphs[fg + suf]
            g.contours = translated(g.contours, 0, off)
    off_d = 0 - glyphs["one.dnom"].bounds()[1]
    for fg in FIGS:
        g = glyphs[fg + ".dnom"]
        g.contours = translated(g.contours, 0, off_d)
        g2 = glyphs[fg + ".sinf"]
        g2.contours = translated(g2.contours, 0, off_d)
    xs = derive_small(glyphs["x"], "x.sups", 0.60, 0.80, 0)
    xs.contours = translated(xs.contours, 0, glyphs["one.sups"].bounds()[1] - xs.bounds()[1])
    xs.unicodes = [0x02E3]
    glyphs["x.sups"] = xs

    # case-sensitive punctuation and the raised time colon
    for nm, dy in [("hyphen", 88), ("endash", 88), ("emdash", 88), ("parenleft", 70), ("parenright", 70)]:
        g = glyphs[nm]
        glyphs[nm + ".case"] = Glyph(nm + ".case", g.width, translated(g.contours, 0, dy))
    col = glyphs["colon"]
    glyphs["colon.time"] = Glyph("colon.time", col.width, translated(col.contours, 0, FIGH / 2 - XH / 2))

    # single-storey a: the bowl of d with the stem cut at x-height
    d = glyphs["d"]
    runs = runs_on_line(d, y=650)
    stem_l = runs[-1][0]
    clip = [rect(-500, -400, stem_l - 0.5, 1000), rect(-500, -400, 2000, XH)]
    clip = union_all(clip)
    a_alt = boolean("intersection", d.contours, clip)
    glyphs["a.alt"] = Glyph("a.alt", d.width, a_alt)

    glyphs["g.alt"] = make_double_storey_g(glyphs)

    # discretionary ligatures that join crossbars
    for lig, (l, r) in {"f_t": ("f", "t"), "t_t": ("t", "t"), "t_f": ("t", "f")}.items():
        glyphs[lig] = join_crossbars(glyphs[l], glyphs[r], lig)

    return glyphs


def crossbar(g):
    """(y0, y1, x_left, x_right) of the x-height crossbar of f or t."""
    b = g.bounds()
    # the left arm of the crossbar is the only ink near the left edge
    y0, y1 = [r for r in runs_on_line(g, x=b[0] + 12) if abs(r[1] - XH) < 30][0]
    r = runs_on_line(g, y=(y0 + y1) / 2)
    return y0, y1, r[0][0], r[-1][1]


def join_crossbars(left, right, name):
    l0, l1, lx0, lx1 = crossbar(left)
    r0, r1, rx0, rx1 = crossbar(right)
    rc = translated(right.contours, left.width, 0)
    bar = rect(lx1 - 10, max(l0, r0), rx0 + left.width + 10, min(l1, r1))
    cs = union_all(left.contours + rc + [bar])
    return Glyph(name, left.width + right.width, cs)


def make_double_storey_g(glyphs):
    """A double-storey g assembled from scaled o rings, a link and an ear."""
    o = glyphs["o"]
    ob = o.bounds()
    ow, oh = ob[2] - ob[0], ob[3] - ob[1]

    def ring(x0, y0, x1, y1, tv, th):
        # scale o into the box, then restore stroke weights
        sx = (x1 - x0) / ow
        sy = (y1 - y0) / oh
        cs = scaled(translated(o.contours, -ob[0], -ob[1]), sx, sy)
        cdx = (tv - 83 * sx) / 2
        cdy = (th - 77 * sy) / 2
        cs = [offset_contour(c, cdx, cdy) for c in cs]
        bb = Glyph("t", 0, cs).bounds()
        # re-fit the outer box after compensation
        k = ((x1 - x0) / (bb[2] - bb[0]), (y1 - y0) / (bb[3] - bb[1]))
        cs = scaled(cs, k[0], k[1], bb[0], bb[1])
        return translated(cs, x0 - bb[0], y0 - bb[1])

    cx = 270
    upper = ring(cx - 166, 170, cx + 166, 539, 82, 72)
    lower = ring(cx - 200, -218, cx + 214, 62, 78, 66)
    # link: leaves the bowl at its lower left and swings down-left into the loop
    link = Contour([(cx - 124, 240), (cx - 174, 8), (cx - 100, 8), (cx - 40, 240)], [True] * 4)
    ear = [rect(cx + 96, XH - 72, cx + 226, XH)]
    cs = union_all(upper + lower + [link] + ear)
    return Glyph("g.alt", glyphs["g"].width, cs)


# ---------------------------------------------------------------- analysis for master generation

ZONES = {"desc": (DESC, -1), "base": (0, -1), "xh": (XH, 1), "fig": (FIGH, 1), "cap": (CAP, 1)}


def body_zone(name, bb):
    """Vertical range holding a glyph's main counters."""
    base = name.split(".")[0]
    suffix = name[len(base):]
    if any(x in suffix for x in (".numr", ".dnom", ".sups", ".sinf")):
        return bb[1], bb[3]
    if suffix in (".osf", ".tosf") or suffix.startswith(".sc") or (base.islower() and base[0].isalpha()) or "_" in base:
        return 0, XH
    if base in FIGS:
        return 0, FIGH
    if base[:1].isupper():
        return 0, CAP
    return bb[1], bb[3]


def analyse(g):
    """Per-glyph data the master generator needs (computed on the base outline)."""
    meta = {}
    b = g.bounds()
    meta["empty"] = b is None
    if b is None:
        return meta
    # detached dots of i and j (and ligatures containing them)
    dots = set()
    if len(g.contours) > 1:
        for ci, c in enumerate(g.contours):
            cb = Glyph("t", 0, [c]).bounds()
            if cb[1] > XH + 40 and (cb[3] - cb[1]) < 200 and (cb[2] - cb[0]) < 200:
                dots.add(ci)
    g.dots = dots
    body = [ci for ci in range(len(g.contours)) if ci not in dots]
    # zones touched by outer extremes
    found = {}
    for ci in body:
        for y, facing in horizontal_extremes(g.contours[ci]):
            best = None
            for zn, (zy, zf) in ZONES.items():
                if zf == facing and abs(y - zy) <= 26:
                    if best is None or abs(y - zy) < abs(y - ZONES[best][0]):
                        best = zn
            if best:
                found[best] = True
    meta["zones"] = sorted(found)
    # dot geometry
    if dots:
        db = g.bounds(dots)
        meta["dot_gap"] = db[1] - XH
    bb = g.bounds(set(body))
    meta["lsb"] = b[0]
    meta["rsb"] = g.width - b[2]
    # horizontal counters (for adaptive widening): median gap inside the body zone
    y0, y1 = body_zone(g.name, bb)
    gaps = []
    for frac in (0.3, 0.4, 0.5, 0.6, 0.7):
        y = y0 + (y1 - y0) * frac
        r = runs_on_line(g, y=y, contours=set(body))
        lo = runs_on_line(g, y=y - 15, contours=set(body))
        hi = runs_on_line(g, y=y + 15, contours=set(body))
        if len(lo) != len(r) or len(hi) != len(r):
            continue
        for i in range(len(r) - 1):
            gap = r[i + 1][0] - r[i][1]
            # only counters between near-vertical strokes (not diagonals)
            steep = (abs(hi[i][1] - lo[i][1]) < 18 and abs(hi[i + 1][0] - lo[i + 1][0]) < 18)
            if gap >= 30 and steep:
                gaps.append(gap)
    gaps.sort()
    meta["hgap"] = gaps[len(gaps) // 2] if gaps else None
    # vertical crowding (eyes, apertures, spines) only matters for curved glyphs
    curved = any(len(sg) == 4 and len({tuple(map(round, c.pts[i])) for i in sg}) > 1
                 for c in g.contours for sg in c.segments())
    vg = []
    if curved:
        for i in range(1, 25):
            x = bb[0] + (bb[2] - bb[0]) * i / 25
            r = runs_on_line(g, x=x, contours=set(body))
            lo = runs_on_line(g, x=x - 12, contours=set(body))
            hi = runs_on_line(g, x=x + 12, contours=set(body))
            if len(lo) != len(r) or len(hi) != len(r):
                continue
            for j in range(len(r) - 1):
                gap = r[j + 1][0] - r[j][1]
                flat = abs(hi[j][1] - lo[j][1]) < 16 and abs(hi[j + 1][0] - lo[j + 1][0]) < 16
                if gap >= 25 and flat:
                    vg.append(gap)
    meta["vgap"] = min(vg) if vg else None
    # stroke-weight multiplier for small derived figures
    k = 1.0
    if any(g.name.endswith(s) for s in (".numr", ".dnom", ".sups", ".sinf")):
        k = 0.80
    elif g.name.endswith(".sc") and g.name.split(".")[0] in FIGS:
        k = 0.92
    meta["k"] = k
    meta["punct"] = g.name.split(".")[0] in ("period", "comma", "colon", "semicolon", "quoteleft", "quoteright",
                                              "quotedblleft", "quotedblright", "quotesingle", "quotedbl")
    return meta


def prepare():
    glyphs = build_base()
    for g in glyphs.values():
        if g.contours:
            split_corners(g)
        g.meta = analyse(g)
    return glyphs


if __name__ == "__main__":
    gl = prepare()
    print(len(gl), "glyphs")
    for n in ["n", "h", "e", "i", "a.alt", "g.alt", "one.numr", "zero.sc", "f_t", "m", "B"]:
        g = gl[n]
        print(n, g.width, len(g.contours), sum(len(c.pts) for c in g.contours), "fillets", len(g.fillets), g.meta)
