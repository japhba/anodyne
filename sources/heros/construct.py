"""Heros-style drawings of letters TeX Gyre Heros does not have.

Every construction runs in each of the eight Heros styles on upright outlines,
from that style's own parts (stems, bars, bowls, arms measured or cut from its
drawings), so Regular, Bold and Condensed keep their own proportions. Parts are
merged with boolean union per style and the results are made point-compatible
with the same alignment that matches the original styles (compat.py); italics
are slanted afterwards with each style's own angle.

Spacing comes from a small model fitted on Heros' own Latin per style: the side
bearing falls linearly with the mean depth of the side profile (clipped), as in
HT Letterspacer, so new letters sit in the same rhythm as the drawn ones.
"""
import math

import pathops

from geom import Contour, Glyph, offset_contour, runs_on_line
from source import to_pathops, from_pathops
from compat import compatible_glyph
import source2 as S2

# Heros glyphs the constructions read
NEEDS = """H E F O C G Q U N K R P B T X Y V W A I J S L D M Z zero one two three four five six seven eight nine partialdiff
a b c d e f g h i j k l m n o p q r s t u v w x y z dotlessi uni0237
h.sc k.sc m.sc n.sc p.sc r.sc t.sc u.sc b.sc e.sc f.sc o.sc v.sc x.sc y.sc c.sc i.sc l.sc g.sc
a.sc d.sc j.sc w.sc z.sc s.sc
three.prop hbar longs schwa uni00B5 comma quoteright quoteleft period question exclam bar
Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu Nu Xi Omicron Pi Rho Sigma Tau
Upsilon Phi Chi Psi Omega alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu.greek
nu xi omicron pi rho uni03C2 sigma tau upsilon phi chi psi omega uni03D1 uni03D5 uni03D6 uni03F1 uni03F5
uni0300 uni0301 uni0302 uni0303 uni0304 uni0306 uni0307 uni0308 uni030A uni030B uni030C uni0309
uni030F uni0311 uni0323 uni0326 uni0331 uni032E uni0330 uni032F
Eacute Egrave Edieresis Ebreve Ecaron Emacron Ecircumflex Edotaccent Ntilde Aring Ohungarumlaut
eacute egrave edieresis ebreve ecaron emacron ecircumflex edotaccent ntilde aring ohungarumlaut
cedilla ogonek ccedilla eogonek acute grave dieresis breve tilde macron caron circumflex
dotaccent ring hungarumlaut Ecaron Emacron Ecircumflex""".split()


# ---------------------------------------------------------------- primitives

def box(cs):
    return Glyph("t", 0, cs).bounds()


def R(x0, y0, x1, y1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    return [Contour([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [True] * 4)]


def Q(*pts):
    c = Contour(list(pts), [True] * len(pts))
    if c.signed_area() < 0:
        c.reverse()
    return [c]


def T(cs, dx=0.0, dy=0.0):
    return [Contour([(x + dx, y + dy) for x, y in c.pts], c.on) for c in cs]


def S(cs, sx, sy=None, ox=0.0, oy=0.0):
    sy = sx if sy is None else sy
    return [Contour([(ox + (x - ox) * sx, oy + (y - oy) * sy) for x, y in c.pts], c.on) for c in cs]


def MX(cs, ax):
    out = []
    for c in cs:
        n = Contour([(2 * ax - x, y) for x, y in c.pts], c.on)
        n.reverse()
        out.append(n)
    return out


def MY(cs, ay):
    out = []
    for c in cs:
        n = Contour([(x, 2 * ay - y) for x, y in c.pts], c.on)
        n.reverse()
        out.append(n)
    return out


def ROT(cs, cx, cy):
    return [Contour([(2 * cx - x, 2 * cy - y) for x, y in c.pts], c.on) for c in cs]


def OFF(cs, dx, dy):
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return [c.copy() for c in cs]
    return [offset_contour(c, dx, dy) for c in cs]


def REFIT(cs, sx, sy, v0, h0, v1=None, h1=None, ox=0.0, oy=0.0):
    """Scale, then offset so that strokes of thickness v0 (vertical) and h0
    (horizontal) end up v1 and h1 (default: unchanged by the scaling)."""
    v1 = v0 if v1 is None else v1
    h1 = h0 if h1 is None else h1
    out = S(cs, sx, sy, ox, oy)
    return OFF(out, (v1 - v0 * sx) / 2, (h1 - h0 * sy) / 2)


def _op(a, b, op):
    pa, pb = to_pathops(a), to_pathops(b)
    return from_pathops(pathops.op(pa, pb, op))


def U(*parts):
    cs = [c for p in parts for c in p]
    p = to_pathops(cs)
    p.simplify(fix_winding=True)
    return from_pathops(p)


def KEEP(cs, x0=-5000, y0=-5000, x1=5000, y1=5000):
    return _op(cs, R(x0, y0, x1, y1), pathops.PathOp.INTERSECTION)


def CUT(cs, x0=-5000, y0=-5000, x1=5000, y1=5000):
    return _op(cs, R(x0, y0, x1, y1), pathops.PathOp.DIFFERENCE)


def runs_y(cs, y):
    return runs_on_line(Glyph("t", 0, cs), y=y)


def runs_x(cs, x):
    return runs_on_line(Glyph("t", 0, cs), x=x)


# ---------------------------------------------------------------- per-style context

class Ctx:
    def __init__(self, style):
        self.st = style
        self.cap, self.xh, self.desc = style.cap, style.xh, style.desc
        self.lv, self.lh = style.stem_v, style.stem_h
        self.asc = box(self.cs("l"))[3]
        H = self.cs("H")
        bH = box(H)
        r = runs_y(H, self.cap * 0.25)
        self.sv = r[0][1] - r[0][0]
        self.Hw = bH[2] - bH[0]
        rb = runs_x(H, (bH[0] + bH[2]) / 2)
        self.bt = rb[0][1] - rb[0][0]
        self.by = (rb[0][0] + rb[0][1]) / 2
        E = self.cs("E")
        bE = box(E)
        r = runs_x(E, bE[0] + (bE[2] - bE[0]) * 0.7)
        self.sh = r[-1][1] - r[-1][0]
        F = self.cs("F")
        self.Fw = box(F)[2] - box(F)[0]
        O = self.cs("O")
        bO = box(O)
        self.O = bO
        r = runs_y(O, (bO[1] + bO[3]) / 2)
        self.ov = r[0][1] - r[0][0]
        r = runs_x(O, (bO[0] + bO[2]) / 2)
        self.oh = r[0][1] - r[0][0]
        hs = self.cs("h.sc")
        bh = box(hs)
        r = runs_y(hs, self.xh * 0.25)
        self.scv = r[0][1] - r[0][0]
        self.scw = bh[2] - bh[0]
        rb = runs_x(hs, (bh[0] + bh[2]) / 2)
        self.scbt = rb[0][1] - rb[0][0]
        self.scby = (rb[0][0] + rb[0][1]) / 2
        es = self.cs("e.sc")
        be = box(es)
        r = runs_x(es, be[0] + (be[2] - be[0]) * 0.7)
        self.sca = r[-1][1] - r[-1][0]
        fs = self.cs("f.sc")
        self.scFw = box(fs)[2] - box(fs)[0]
        o = self.cs("o")
        bo = box(o)
        self.o = bo
        r = runs_y(o, (bo[1] + bo[3]) / 2)
        self.lov = r[0][1] - r[0][0]
        r = runs_x(o, (bo[0] + bo[2]) / 2)
        self.loh = r[0][1] - r[0][0]
        t3 = self.cs("three.prop")
        b3 = box(t3)
        r = runs_y(t3, self.st.fig * 0.27)
        self.fv = r[-1][1] - r[-1][0]
        r = runs_x(t3, (b3[0] + b3[2]) / 2)
        self.fh = r[-1][1] - r[-1][0]
        self.td = 0.21 * self.cap        # depth of descending tails (Ц, Щ, Д ...)

    def cs(self, name):
        g = self.st.glyphs[name]
        return S2.unskew(g.contours, self.st.tan) if self.st.italic else [c.copy() for c in g.contours]

    def w(self, name):
        return self.st.glyphs[name].width

    def P(self, case):
        """Proportions of a rectilinear letter: height, stem, arm, reference ink width."""
        if case == "cap":
            return dict(h=self.cap, v=self.sv, a=self.sh, W=self.Hw, Fw=self.Fw, bt=self.bt, by=self.by)
        return dict(h=self.xh, v=self.scv, a=self.sca, W=self.scw, Fw=self.scFw, bt=self.scbt, by=self.scby)


# ---------------------------------------------------------------- spacing model

def side_depths(cs, y0, y1, n=24):
    """Mean depth of the left and right profiles inside a band, and the band's ink extremes."""
    lefts, rights = [], []
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        r = runs_y(cs, y)
        if r:
            lefts.append(r[0][0]); rights.append(r[-1][1])
    if not lefts:
        b = box(cs)
        return 0, 0, b[0], b[2]
    xl, xr = min(lefts), max(rights)
    return [x - xl for x in lefts], [xr - x for x in rights], xl, xr


class Spacer:
    """sb = T - k * mean(min(depth, D)), fitted on the style's Latin."""
    def __init__(self, ctx):
        self.models = {}
        st = ctx.st
        for case, names, band in (("lc", "abcdeghkmnopqsuvwxyz", (0, ctx.xh)),
                                  ("cap", "ABCDEFGHKLMNOPRSTUVWXYZ", (0, ctx.cap))):
            samples = []
            for nm in names:
                cs = ctx.cs(nm)
                dl, dr, xl, xr = side_depths(cs, *band)
                samples.append((dl, xl))
                samples.append((dr, ctx.w(nm) - xr))
            best = None
            for D in (40, 60, 80, 100, 130, 170, 220):
                X = [sum(min(d, D) for d in ds) / len(ds) for ds, _ in samples]
                Y = [sb for _, sb in samples]
                n = len(X)
                mx, my = sum(X) / n, sum(Y) / n
                sxx = sum((x - mx) ** 2 for x in X) or 1.0
                k = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / sxx
                Tq = my - k * mx
                err = sum((Tq + k * x - y) ** 2 for x, y in zip(X, Y))
                if best is None or err < best[0]:
                    best = (err, D, Tq, k)
            self.models[case] = best[1:]
        self.band = {"lc": (0, ctx.xh), "cap": (0, ctx.cap)}

    def space(self, cs, case, tighten=1.0):
        D, Tq, k = self.models[case]
        dl, dr, xl, xr = side_depths(cs, *self.band[case])
        ml = sum(min(d, D) for d in dl) / max(len(dl), 1) if dl else 0
        mr = sum(min(d, D) for d in dr) / max(len(dr), 1) if dr else 0
        lsb = (Tq + k * ml) * tighten
        rsb = (Tq + k * mr) * tighten
        cs = T(cs, lsb - xl, 0)
        return cs, round(lsb + (xr - xl) + rsb)


# ---------------------------------------------------------------- rectilinear letters

def tail(x_out, P, td, ext=None):
    """Descender block below the right end of a base bar (Ц, Щ, Ң ...)."""
    v, a = P["v"], P["a"]
    ext = 0.45 * v if ext is None else ext
    return U(R(x_out - v, 0, x_out + ext, a), R(x_out + ext - 0.92 * v, -td, x_out + ext, a * 0.5))


def ghe(P):
    v, a, h = P["v"], P["a"], P["h"]
    we = P["Fw"] * 0.97
    return U(R(0, 0, v, h), R(0, h - a, we, h))


def pe(P, W=None):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"] if W is None else W
    return U(R(0, 0, v, h), R(W - v, 0, W, h), R(0, h - a, W, h))


def sha(P, n=3, k=1.43):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"] * k
    parts = [R(0, 0, W, a)]
    for i in range(n):
        x = (W - v) * i / (n - 1)
        parts.append(R(x, 0, x + v, h))
    return U(*parts), W


def tse(P, td):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"] * 0.98
    return U(R(0, 0, v, h), R(W - v, 0, W, h), R(0, 0, W, a), tail(W, P, td))


def dzhe(P, td):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"]
    return U(R(0, 0, v, h), R(W - v, 0, W, h), R(0, 0, W, a), R(W / 2 - v * 0.48, -td * 0.85, W / 2 + v * 0.48, a))


def el(P, W=None):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"] * 1.0 if W is None else W
    vl = v * 1.06
    xt = 0.13 * W
    leg = Q((0, 0), (vl, 0), (xt + vl, h - a * 0.4), (xt, h - a * 0.4))
    return U(R(W - v, 0, W, h), R(xt, h - a, W, h), leg)


def de(P, td):
    v, a, h = P["v"], P["a"], P["h"]
    W = P["W"] * 1.1
    e = 0.30 * v
    vl = v * 1.06
    xt = 0.25 * W
    leg = Q((e, a * 0.5), (e + vl, a * 0.5), (xt + vl, h - a * 0.4), (xt, h - a * 0.4))
    tv = 0.9 * v
    return U(R(0, 0, W, a), R(0, -td, tv, a), R(W - tv, -td, W, a), R(W - e - v, 0, W - e, h),
             R(xt, h - a, W - e, h), leg)


# ---------------------------------------------------------------- Cyrillic

def zhe(c, src):
    K = c.cs(src)
    bk = box(K)
    v = c.sv if src == "K" else c.scv
    f = 0.80
    K2 = REFIT(K, f, 1.0, v, 0, ox=bk[0])
    b2 = box(K2)
    axis = b2[0] + v / 2
    return U(K2, MX(K2, axis))


def ze(c, case):
    t3 = c.cs("three.prop")
    b = box(t3)
    if case == "cap":
        sy = (c.cap + 18) / (c.st.fig + 15)
        cs = REFIT(t3, 1.02, sy, c.fv, c.fh, c.sv * 0.98, c.sh * 1.0, oy=b[1])
    else:
        sy = (c.xh + 26) / (c.st.fig + 15)
        cs = REFIT(t3, 0.84, sy, c.fv, c.fh, c.lv * 0.98, c.loh * 1.0, oy=b[1])
    bb = box(cs)
    return T(cs, 0, -12 - bb[1] if case == "cap" else -13 - bb[1])


def ii(c, case):
    N = c.cs("N" if case == "cap" else "n.sc")
    b = box(N)
    return MX(N, (b[0] + b[2]) / 2)


def u_cyr(c):
    y = c.cs("y")
    b = box(y)
    sy = c.cap / (c.xh - c.desc)
    cs = REFIT(T(y, 0, -c.desc), 1.24, sy, c.lv, c.loh, c.sv * 0.97, c.sh * 0.95)
    bb = box(cs)
    return T(cs, 0, -bb[1])


def ef(c, case):
    if case == "cap":
        O = c.cs("O")
        bO = c.O
        sx, sy = 0.94, 0.74 * c.cap / (bO[3] - bO[1])
        ring = REFIT(O, sx, sy, c.ov, c.oh, c.ov * 0.97, c.oh * 0.97)
        br = box(ring)
        cx = (br[0] + br[2]) / 2
        ring = T(ring, 0, c.cap / 2 - (br[1] + br[3]) / 2)
        return U(ring, R(cx - c.sv / 2, 0, cx + c.sv / 2, c.cap))
    o = c.cs("o")
    ring = REFIT(o, 1.22, 1.0, c.lov, c.loh, c.lov * 0.95, c.loh)
    br = box(ring)
    cx = (br[0] + br[2]) / 2
    return U(ring, R(cx - c.lv / 2, c.desc, cx + c.lv / 2, c.asc))


def che(c, case):
    Ug = c.cs("U" if case == "cap" else "u.sc")
    b = box(Ug)
    h = c.cap if case == "cap" else c.xh
    v = c.sv if case == "cap" else c.scv
    ycut = 0.50 * h
    yb = 0.36 * h
    bowl = T(KEEP(Ug, y1=ycut), 0, yb - b[1])
    return U(bowl, R(b[0], yb + 0.3 * h, b[0] + v, h), R(b[2] - v, 0, b[2], h))


def soft(c, case):
    P = c.cs("P" if case == "cap" else "p.sc")
    h = c.cap if case == "cap" else c.xh
    return MY(P, h / 2)


def hard(c, case):
    Pr = c.P(case)
    s = soft(c, case)
    b = box(s)
    L = 0.27 * Pr["W"]
    s = T(s, L - b[0], 0)
    return U(s, R(0, Pr["h"] - Pr["a"], L + Pr["v"] * 0.5, Pr["h"]))


def yeru(c, case):
    Pr = c.P(case)
    s = soft(c, case)
    b = box(s)
    s = REFIT(s, 0.9, 1.0, Pr["v"], 0, ox=b[0])
    b = box(s)
    g = 0.86 * ((c.w("O") - box(c.cs("O"))[2]) + box(c.cs("H"))[0]) if case == "cap" else \
        0.86 * ((c.w("o") - box(c.cs("o"))[2]) + box(c.cs("n"))[0])
    x = b[2] + g
    v = Pr["v"] if case == "cap" else c.lv
    return s + R(x, 0, x + v, Pr["h"])


def e_rev(c, case):
    C = c.cs("C" if case == "cap" else "c")
    b = box(C)
    m = MX(C, (b[0] + b[2]) / 2)
    ov = c.ov if case == "cap" else c.lov
    a = c.sh * 0.95 if case == "cap" else c.loh * 0.95
    cy = (b[1] + b[3]) / 2
    x0 = b[0] + 0.36 * (b[2] - b[0])
    return U(m, R(x0, cy - a / 2, b[2] - ov * 0.5, cy + a / 2))


def ie_ukr(c, case):
    C = c.cs("C" if case == "cap" else "c")
    b = box(C)
    ov = c.ov if case == "cap" else c.lov
    a = c.sh * 0.95 if case == "cap" else c.loh * 0.95
    cy = (b[1] + b[3]) / 2
    return U(C, R(b[0] + ov * 0.5, cy - a / 2, b[0] + 0.64 * (b[2] - b[0]), cy + a / 2))


def yu(c, case):
    if case == "cap":
        O = c.cs("O"); v = c.sv; ov = c.ov; a = c.sh * 0.95; h = c.cap; L = 0.15 * c.Hw; sx = 0.82
        oh = c.oh
    else:
        O = c.cs("o"); v = c.lv; ov = c.lov; a = c.loh * 0.95; h = c.xh; L = 0.13 * c.scw; sx = 0.88
        oh = c.loh
    bO = box(O)
    O2 = REFIT(T(O, -bO[0], 0), sx, 1.0, ov, oh)
    b2 = box(O2)
    O2 = T(O2, v + L - b2[0], 0)
    b2 = box(O2)
    cy = (b2[1] + b2[3]) / 2
    return U(R(0, 0, v, h), R(v - 1, cy - a / 2, b2[0] + ov * 0.5, cy + a / 2), O2)


def ya(c, case):
    Rg = c.cs("R" if case == "cap" else "r.sc")
    b = box(Rg)
    return MX(Rg, (b[0] + b[2]) / 2)


def be_lc(c):
    o = c.cs("o")
    bo = c.o
    f = c.cs("f")
    bf = box(f)
    r = runs_y(f, c.xh * 0.5)
    s0, s1 = r[0]
    top = KEEP(f, y0=c.xh + 1)
    top = REFIT(top, 1.75, 1.0, s1 - s0, 0, c.lv, ox=s0)
    top = T(top, bo[0] - s0 + (c.lv - (s1 - s0)) / 2, 0)
    bt = box(top)
    r2 = runs_y(top, c.xh + 20)
    st0, st1 = r2[0]
    return U(o, top, R(st0, c.xh * 0.45, st1, c.xh + 22))


def tshe(c):
    h = c.cs("h")
    h = OFF(h, (c.sv - c.lv) / 2, (c.sh - c.lh) / 2)
    bh = box(h)
    r = runs_y(h, c.xh * 0.3)
    s0, s1 = r[0]
    return U(h, R(s0 - 0.36 * c.Hw, c.cap - c.sh, s1 + 0.27 * c.Hw, c.cap))


def j_tail(c):
    j = c.cs("j")
    return KEEP(j, y1=120)


def dje(c, case):
    if case == "cap":
        base = tshe(c)
        r = runs_y(base, c.cap * 0.1)
        l0, l1 = r[-1]
        tl = j_tail(c)
        tl = OFF(tl, (c.sv - c.lv) / 2, (c.sh - c.lh) / 2)
        rt = runs_y(tl, 60)
        t0, t1 = rt[0]
        bt = box(tl)
        dy = -0.10 * c.cap - bt[1]
        tl = T(tl, l1 - t1, dy)
        top_tail = box(tl)[3]
        return U(KEEP(base, y0=top_tail - 40), tl)
    base = c.cs("hbar")
    r = runs_y(base, c.xh * 0.1)
    l0, l1 = r[-1]
    tl = j_tail(c)
    rt = runs_y(tl, 60)
    t0, t1 = rt[0]
    tl = T(tl, l1 - t1, 0)
    top_tail = box(tl)[3]
    return U(KEEP(base, y0=top_tail - 40), tl)


def lje(c, case):
    Pr = c.P(case)
    L = el(Pr, Pr["W"] * 0.80)
    bL = box(L)
    s = soft(c, case)
    bs = box(s)
    s = T(s, bL[2] - Pr["v"] - bs[0], 0)
    return U(L, s)


def nje(c, case):
    Pr = c.P(case)
    v, h = Pr["v"], Pr["h"]
    W = Pr["W"] * 0.80
    Hs = U(R(0, 0, v, h), R(W - v, 0, W, h), R(0, Pr["by"] - Pr["bt"] / 2, W, Pr["by"] + Pr["bt"] / 2))
    s = soft(c, case)
    bs = box(s)
    return U(Hs, T(s, W - v - bs[0], 0))


def schwa_cap(c):
    e = c.cs("e")
    be = box(e)
    sx, sy = 1.25, (c.cap + 36) / (be[3] - be[1])
    cs = REFIT(T(e, -be[0], -be[1]), sx, sy, c.lov, c.loh, c.ov, c.oh)
    b = box(cs)
    cs = ROT(cs, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    b = box(cs)
    return T(cs, 0, -18 - b[1])


def barred_o(c, case):
    if case == "cap":
        O = c.cs("O"); b = box(O); ov = c.ov; a = c.sh * 0.95
    else:
        O = c.cs("o"); b = box(O); ov = c.lov; a = c.loh * 0.95
    cy = (b[1] + b[3]) / 2
    return U(O, R(b[0] + ov * 0.5, cy - a / 2, b[2] - ov * 0.5, cy + a / 2))


def with_tail(cs, P, td, side="right"):
    """A descender at the bottom-right end of the ink."""
    b = box(cs)
    r = runs_y(cs, 2)
    x_out = r[-1][1] if side == "right" else r[0][0]
    v = P["v"]
    if side == "right":
        return U(cs, R(x_out - v * 0.92, -td, x_out + 0.0, P["a"] * 0.5 + 1))
    return U(cs, R(x_out, -td, x_out + v * 0.92, P["a"] * 0.5 + 1))


def stem_tail(cs, P, td):
    """Tail on the right of the last stem (Ң, Ҷ, Ӊ ...): bar extension and block."""
    r = runs_y(cs, P["h"] * 0.1)
    x_out = r[-1][1]
    return U(cs, tail(x_out, P, td))


def ue_straight(c):
    v = c.cs("v")
    bv = box(v)
    r = runs_y(v, 8)
    cx = (r[0][0] + r[-1][1]) / 2
    return U(v, R(cx - c.lv / 2, c.desc, cx + c.lv / 2, 60))


def ghe_up(c, case):
    Pr = c.P(case)
    g = ghe(Pr)
    we = Pr["Fw"] * 0.97
    up = 0.19 * c.cap if case == "cap" else 0.22 * c.xh
    return U(g, R(we - Pr["v"] * 0.9, Pr["h"] - Pr["a"], we, Pr["h"] + up))


def ghe_stroke(c, case):
    Pr = c.P(case)
    g = ghe(Pr)
    y = Pr["h"] * 0.46
    a = Pr["bt"]
    return U(g, R(-0.17 * Pr["W"], y - a / 2, Pr["v"] + 0.26 * Pr["W"], y + a / 2))


def te_tail(c, case):
    Tg = c.cs("T" if case == "cap" else "t.sc")
    Pr = c.P(case)
    r = runs_y(Tg, 10)
    s0, s1 = r[0]
    ext = 0.45 * Pr["v"]
    return U(Tg, R(s0, 0, s1 + ext, Pr["a"]), R(s1 + ext - 0.92 * Pr["v"], -c.td, s1 + ext, Pr["a"] * 0.5))


def es_tail(c, case):
    C = c.cs("C" if case == "cap" else "c")
    b = box(C)
    r = runs_y(C, b[1] + 8)
    cx = (r[0][0] + r[-1][1]) / 2
    v = c.sv if case == "cap" else c.lv
    return U(C, R(cx - v / 2, -c.td, cx + v / 2, b[1] + 40))


def ue_stroke(c, case):
    if case == "cap":
        Y = c.cs("Y")
        y = 0.30 * c.cap
        r = runs_y(Y, y)
        a = c.bt
        return U(Y, R(r[0][0] - 0.16 * c.Hw, y - a / 2, r[-1][1] + 0.16 * c.Hw, y + a / 2))
    u = ue_straight(c)
    y = -0.10 * c.xh
    r = runs_y(u, y)
    a = c.scbt
    return U(u, R(r[0][0] - 0.2 * c.scw, y - a / 2, r[-1][1] + 0.2 * c.scw, y + a / 2))


def shha(c):
    h = c.cs("h")
    bh = box(h)
    return REFIT(h, 1.12, 1.0, c.lv, c.lh, c.sv, c.sh, ox=bh[0])


def dotless_stem(c, case):
    if case == "cap":
        return R(0, 0, c.sv, c.cap)
    return R(0, 0, c.lv, c.xh)


# ---------------------------------------------------------------- Greek

def eta(c):
    n = c.cs("n")
    r = runs_y(n, c.xh * 0.3)
    s0, s1 = r[-1]
    return U(n, R(s0, c.desc, s1, c.xh * 0.4))


def alpha(c):
    d = c.cs("d")
    pts = []
    out = []
    for cc in d:
        out.append(Contour([(x, c.xh) if y > c.xh + 60 else (x, y) for x, y in cc.pts], cc.on))
    return out


def narrowed(c, name, f):
    cs = c.cs(name)
    b = box(cs)
    return REFIT(cs, f, 1.0, c.lv, 0, ox=b[0])


def epsilon(c):
    cs = c.cs("epsilon")
    b = box(cs)
    o = c.o
    return REFIT(T(cs, 0, -b[1]), 0.92, (o[3] - o[1]) / (b[3] - b[1]), c.lv, c.loh, oy=0)


# ---------------------------------------------------------------- recipes

def recipes():
    """name -> (case, function(ctx) -> upright contours, options)."""
    rc = {}

    def add(name, case, fn, **opt):
        rc[name] = (case, fn, opt)

    cap, sc = "cap", "lc"
    # Cyrillic capitals
    add("Be-cy", cap, be_cap)
    add("Ghe-cy", cap, lambda c: ghe(c.P(cap)))
    add("Gheup-cy", cap, lambda c: ghe_up(c, cap))
    add("Ghestroke-cy", cap, lambda c: ghe_stroke(c, cap))
    add("De-cy", cap, lambda c: de(c.P(cap), c.td))
    add("Zhe-cy", cap, lambda c: zhe(c, "K"))
    add("Zhedesc-cy", cap, lambda c: with_tail(zhe(c, "K"), c.P(cap), c.td))
    add("Ze-cy", cap, lambda c: ze(c, cap))
    add("Zedesc-cy", cap, lambda c: es_tail_shape(ze(c, cap), c, cap))
    add("Ii-cy", cap, lambda c: ii(c, cap))
    add("El-cy", cap, lambda c: el(c.P(cap)))
    add("Pe-cy", cap, lambda c: pe(c.P(cap)))
    add("U-cy", cap, u_cyr)
    add("Ef-cy", cap, lambda c: ef(c, cap))
    add("Tse-cy", cap, lambda c: tse(c.P(cap), c.td))
    add("Che-cy", cap, lambda c: che(c, cap))
    add("Chedesc-cy", cap, lambda c: stem_tail(che(c, cap), c.P(cap), c.td))
    add("Sha-cy", cap, lambda c: sha(c.P(cap))[0])
    add("Shcha-cy", cap, lambda c: (lambda s: U(s[0], tail(s[1], c.P(cap), c.td)))(sha(c.P(cap))))
    add("Hard-cy", cap, lambda c: hard(c, cap))
    add("Yeru-cy", cap, lambda c: yeru(c, cap), union=False)
    add("Soft-cy", cap, lambda c: soft(c, cap))
    add("Ereversed-cy", cap, lambda c: e_rev(c, cap))
    add("Yu-cy", cap, lambda c: yu(c, cap))
    add("Ya-cy", cap, lambda c: ya(c, cap))
    add("Dje-cy", cap, lambda c: dje(c, cap))
    add("Tshe-cy", cap, tshe)
    add("Ie-cy", cap, lambda c: ie_ukr(c, cap))
    add("Lje-cy", cap, lambda c: lje(c, cap))
    add("Nje-cy", cap, lambda c: nje(c, cap))
    add("Dzhe-cy", cap, lambda c: dzhe(c.P(cap), c.td))
    add("Kadesc-cy", cap, lambda c: with_tail(c.cs("K"), c.P(cap), c.td))
    add("Endesc-cy", cap, lambda c: stem_tail(c.cs("H"), c.P(cap), c.td))
    add("Hadesc-cy", cap, lambda c: with_tail(c.cs("X"), c.P(cap), c.td))
    add("Tedesc-cy", cap, lambda c: te_tail(c, cap))
    add("Esdesc-cy", cap, lambda c: es_tail(c, cap))
    add("Ustraight-cy", cap, lambda c: c.cs("Y"))
    add("Ustraightstroke-cy", cap, lambda c: ue_stroke(c, cap))
    add("Shha-cy", cap, shha)
    add("Schwa-cy", cap, schwa_cap)
    add("Obarred-cy", cap, lambda c: barred_o(c, cap))
    # Cyrillic lowercase (Heros small capitals are x-height letters at lowercase weight)
    add("ghe-cy", sc, lambda c: ghe(c.P(sc)))
    add("gheup-cy", sc, lambda c: ghe_up(c, sc))
    add("ghestroke-cy", sc, lambda c: ghe_stroke(c, sc))
    add("de-cy", sc, lambda c: de(c.P(sc), c.td))
    add("zhe-cy", sc, lambda c: zhe(c, "k.sc"))
    add("zhedesc-cy", sc, lambda c: with_tail(zhe(c, "k.sc"), c.P(sc), c.td))
    add("ze-cy", sc, lambda c: ze(c, sc))
    add("zedesc-cy", sc, lambda c: es_tail_shape(ze(c, sc), c, sc))
    add("ii-cy", sc, lambda c: ii(c, sc))
    add("el-cy", sc, lambda c: el(c.P(sc)))
    add("pe-cy", sc, lambda c: pe(c.P(sc)))
    add("ef-cy", sc, lambda c: ef(c, sc))
    add("tse-cy", sc, lambda c: tse(c.P(sc), c.td))
    add("che-cy", sc, lambda c: che(c, sc))
    add("chedesc-cy", sc, lambda c: stem_tail(che(c, sc), c.P(sc), c.td))
    add("sha-cy", sc, lambda c: sha(c.P(sc))[0])
    add("shcha-cy", sc, lambda c: (lambda s: U(s[0], tail(s[1], c.P(sc), c.td)))(sha(c.P(sc))))
    add("hard-cy", sc, lambda c: hard(c, sc))
    add("yeru-cy", sc, lambda c: yeru(c, sc), union=False)
    add("soft-cy", sc, lambda c: soft(c, sc))
    add("ereversed-cy", sc, lambda c: e_rev(c, sc))
    add("yu-cy", sc, lambda c: yu(c, sc))
    add("ya-cy", sc, lambda c: ya(c, sc))
    add("be-cy", sc, be_lc)
    add("dje-cy", sc, lambda c: dje(c, sc))
    add("ie-cy", sc, lambda c: ie_ukr(c, sc))
    add("lje-cy", sc, lambda c: lje(c, sc))
    add("nje-cy", sc, lambda c: nje(c, sc))
    add("dzhe-cy", sc, lambda c: dzhe(c.P(sc), c.td))
    add("kadesc-cy", sc, lambda c: with_tail(c.cs("k.sc"), c.P(sc), c.td))
    add("endesc-cy", sc, lambda c: stem_tail(c.cs("h.sc"), c.P(sc), c.td))
    add("hadesc-cy", sc, lambda c: with_tail(c.cs("x"), c.P(sc), c.td))
    add("tedesc-cy", sc, lambda c: te_tail(c, sc))
    add("esdesc-cy", sc, lambda c: es_tail(c, sc))
    add("ustraight-cy", sc, ue_straight)
    add("ustraightstroke-cy", sc, lambda c: ue_stroke(c, sc))
    add("obarred-cy", sc, lambda c: barred_o(c, sc))
    # Greek
    add("alpha-gr", sc, alpha)
    add("eta-gr", sc, eta)
    add("epsilon-gr", sc, epsilon)
    return rc


def es_tail_shape(cs, c, case):
    b = box(cs)
    r = runs_y(cs, b[1] + 8)
    cx = (r[0][0] + r[-1][1]) / 2
    v = c.sv if case == "cap" else c.lv
    return U(cs, R(cx - v / 2, -c.td, cx + v / 2, b[1] + 40))


# Greek and other Heros glyphs kept as drawn but respaced (and optionally narrowed)
RESPACE = {  # name: (case, horizontal factor)
    "beta": ("lc", 0.92), "gamma": ("lc", 0.95), "delta": ("lc", 0.92), "zeta": ("lc", 0.9),
    "theta": ("lc", 0.9), "iota": ("lc", 1.0), "kappa": ("lc", 0.92), "lambda": ("lc", 0.92),
    "nu": ("lc", 0.95), "xi": ("lc", 0.88), "pi": ("lc", 0.88), "rho": ("lc", 0.92),
    "sigma": ("lc", 0.9), "uni03C2": ("lc", 0.9), "tau": ("lc", 0.92), "upsilon": ("lc", 0.92),
    "phi": ("lc", 0.84), "chi": ("lc", 0.92), "psi": ("lc", 0.88), "omega": ("lc", 0.86),
    "uni03D1": ("lc", 0.9), "uni03D5": ("lc", 0.86), "uni03D6": ("lc", 0.84), "uni03F1": ("lc", 0.92),
    "uni03F5": ("lc", 0.92),
    "Gamma": ("cap", 1.0), "Delta": ("cap", 1.0), "Theta": ("cap", 1.0), "Lambda": ("cap", 1.0),
    "Xi": ("cap", 1.0), "Pi": ("cap", 1.0), "Sigma": ("cap", 1.0), "Phi": ("cap", 1.0),
    "Psi": ("cap", 1.0), "Omega": ("cap", 1.0),
}


def respaced(c, name, case, f):
    cs = c.cs(name)
    if f != 1.0:
        b = box(cs)
        v = c.lv if case == "lc" else c.sv
        cs = REFIT(cs, f, 1.0, v, 0, ox=b[0])
    return cs


# ---------------------------------------------------------------- driver

def build(styles, names=None, log=print):
    """Add every construction to every style's glyphs (contours slanted back for italics)."""
    ctxs = [Ctx(s) for s in styles]
    spacers = [Spacer(c) for c in ctxs]
    rc = recipes()
    jobs = [(n, case, fn, opt) for n, (case, fn, opt) in rc.items()]
    for n, (case, f) in RESPACE.items():
        jobs.append((n + ".sp", case, (lambda nm, cs_, ff: (lambda c: respaced(c, nm, cs_, ff)))(n, case, f), {"union": False}))
    known = {j[0] for j in jobs}
    for n in sorted(names or []):
        if n not in known and n.rsplit(".", 1)[-1] in ("ds", "mono", "sup", "sub"):
            jobs.append(derived_job(n))
    ipa = [(n, case, fn, {}) for n, (case, fn) in IPA_RECIPES.items()]
    jobs = jobs[:len(rc)] + ipa + jobs[len(rc):]
    made, failed = [], []
    for name, case, fn, opt in jobs:
        if names and name not in names:
            continue
        try:
            per, widths = [], []
            for c in ctxs:
                cs = fn(c)
                if opt.get("mono"):
                    cs, wd = cs
                    widths.append(wd)
                if opt.get("union", True):
                    cs = U(cs)
                per.append(cs)
            counts = {len(cs) for cs in per}
            if len(counts) != 1:
                raise ValueError(f"contour counts differ {[len(cs) for cs in per]}")
            comp, worst = compatible_glyph(per, [False] * len(per))
            if worst > 0.2:
                log(f"  {name}: loose alignment {worst:.2f}")
            for k, (s, c, sp, cs) in enumerate(zip(styles, ctxs, spacers, comp)):
                if opt.get("mono"):
                    cs2, w = cs, widths[k]
                elif opt.get("small"):
                    b = box(cs)
                    src = name.rsplit(".", 1)[0]
                    w = round(c.w(src) * 0.60 + 0.2 * c.lv) if src in s.glyphs else round((b[2] - b[0]) + 60)
                    cs2 = T(cs, (w - (b[2] - b[0])) / 2 - b[0], 0)
                else:
                    cs2, w = sp.space(cs, case, opt.get("tighten", 1.0))
                if s.italic:
                    cs2 = S2.reskew(cs2, s.tan)
                s.glyphs[name] = Glyph(name, w, cs2)
            made.append(name)
        except Exception as e:  # report and carry on: the glyph stays Anodyne's
            failed.append((name, str(e)[:160]))
    made += build_marks(styles, ctxs, log)
    return made, failed


def be_cap(c):
    s = soft(c, "cap")
    b = box(s)
    r = runs_y(s, c.cap * 0.9)
    x0 = r[0][0]
    return U(s, R(x0, c.cap - c.sh, x0 + c.Fw * 0.9, c.cap))


# Unicode -> drawing (construction name or Heros glyph)
UNI = {
    0x0410: "A", 0x0411: "Be-cy", 0x0412: "B", 0x0413: "Ghe-cy", 0x0414: "De-cy", 0x0415: "E", 0x0416: "Zhe-cy",
    0x0417: "Ze-cy", 0x0418: "Ii-cy", 0x041A: "K", 0x041B: "El-cy", 0x041C: "M", 0x041D: "H", 0x041E: "O",
    0x041F: "Pe-cy", 0x0420: "P", 0x0421: "C", 0x0422: "T", 0x0423: "U-cy", 0x0424: "Ef-cy", 0x0425: "X",
    0x0426: "Tse-cy", 0x0427: "Che-cy", 0x0428: "Sha-cy", 0x0429: "Shcha-cy", 0x042A: "Hard-cy", 0x042B: "Yeru-cy",
    0x042C: "Soft-cy", 0x042D: "Ereversed-cy", 0x042E: "Yu-cy", 0x042F: "Ya-cy",
    0x0430: "a", 0x0431: "be-cy", 0x0432: "b.sc", 0x0433: "ghe-cy", 0x0434: "de-cy", 0x0435: "e", 0x0436: "zhe-cy",
    0x0437: "ze-cy", 0x0438: "ii-cy", 0x043A: "k.sc", 0x043B: "el-cy", 0x043C: "m.sc", 0x043D: "h.sc", 0x043E: "o",
    0x043F: "pe-cy", 0x0440: "p", 0x0441: "c", 0x0442: "t.sc", 0x0443: "y", 0x0444: "ef-cy", 0x0445: "x",
    0x0446: "tse-cy", 0x0447: "che-cy", 0x0448: "sha-cy", 0x0449: "shcha-cy", 0x044A: "hard-cy", 0x044B: "yeru-cy",
    0x044C: "soft-cy", 0x044D: "ereversed-cy", 0x044E: "yu-cy", 0x044F: "ya-cy",
    0x0402: "Dje-cy", 0x0404: "Ie-cy", 0x0405: "S", 0x0406: "I", 0x0408: "J", 0x0409: "Lje-cy", 0x040A: "Nje-cy",
    0x040B: "Tshe-cy", 0x040F: "Dzhe-cy",
    0x0452: "dje-cy", 0x0454: "ie-cy", 0x0455: "s", 0x0456: "i", 0x0458: "j", 0x0459: "lje-cy", 0x045A: "nje-cy",
    0x045B: "hbar", 0x045F: "dzhe-cy",
    0x0490: "Gheup-cy", 0x0491: "gheup-cy", 0x0492: "Ghestroke-cy", 0x0493: "ghestroke-cy",
    0x0496: "Zhedesc-cy", 0x0497: "zhedesc-cy", 0x0498: "Zedesc-cy", 0x0499: "zedesc-cy",
    0x049A: "Kadesc-cy", 0x049B: "kadesc-cy", 0x04A2: "Endesc-cy", 0x04A3: "endesc-cy",
    0x04AA: "Esdesc-cy", 0x04AB: "esdesc-cy", 0x04AC: "Tedesc-cy", 0x04AD: "tedesc-cy",
    0x04AE: "Y", 0x04AF: "ustraight-cy", 0x04B0: "Ustraightstroke-cy", 0x04B1: "ustraightstroke-cy",
    0x04B2: "Hadesc-cy", 0x04B3: "hadesc-cy", 0x04B6: "Chedesc-cy", 0x04B7: "chedesc-cy",
    0x04BA: "Shha-cy", 0x04BB: "h", 0x04C0: "I", 0x04CF: "l", 0x04D8: "Schwa-cy", 0x04D9: "schwa",
    0x04E8: "Obarred-cy", 0x04E9: "obarred-cy", 0x0472: "Obarred-cy", 0x0473: "obarred-cy",
    0x0474: "V", 0x0475: "v", 0x051A: "Q", 0x051B: "q", 0x051C: "W", 0x051D: "w",
    0x018F: "Schwa-cy", 0x019F: "Obarred-cy", 0x0275: "obarred-cy", 0x03F4: "Obarred-cy",
}
# Heros drawings replaced by better ones wherever they are used (text and maths)
OVERRIDE = {"alpha": "alpha-gr", "eta": "eta-gr", "epsilon": "epsilon-gr", "mu.greek": "uni00B5"}
OVERRIDE.update({n: n + ".sp" for n in RESPACE})
# Heros' capital theta has a short floating bar that thins away from the sides at light
# weights; a bar that reaches the ring stays put on every axis (as θ, ϴ and Ө have it)
OVERRIDE["Theta"] = "Obarred-cy"


# ---------------------------------------------------------------- marks

CAP_MARK_SRC = {"acute": "Eacute", "grave": "Egrave", "dieresis": "Edieresis", "breve": "Ebreve",
                "macron": "Emacron", "caron": "Ecaron", "circumflex": "Ecircumflex", "dotaccent": "Edotaccent",
                "tilde": "Ntilde", "ring": "Aring", "hungarumlaut": "Ohungarumlaut"}


def cap_mark(c, mark):
    src = CAP_MARK_SRC[mark]
    cs = c.cs(src)
    return [cc for cc in cs if box([cc])[1] > c.cap - 5]


def psili(c):
    q = c.cs("quoteright")
    b = box(q)
    cs = REFIT(T(q, -b[0], -b[1]), 0.70, 0.70, c.lv * 1.1, c.lv * 1.1, c.lv * 0.92, c.lv * 0.92)
    bb = box(cs)
    return T(cs, 0, c.xh + 62 - bb[1])


def small_iota(c, k, top=None, bottom=None):
    io = c.cs("iota")
    b = box(io)
    cs = REFIT(T(io, -b[0], -b[1]), k, k, c.lv, c.lh, c.lv * 0.82, c.lh * 0.82)
    bb = box(cs)
    dy = (top - bb[3]) if top is not None else (bottom - bb[1])
    return T(cs, 0, dy)


def two_marks(c, base, top):
    d = c.cs(base)
    a = c.cs(top)
    bd, ba = box(d), box(a)
    a = S(a, 0.9, 0.9, (ba[0] + ba[2]) / 2, ba[1])
    ba = box(a)
    return d + T(a, (bd[0] + bd[2]) / 2 - (ba[0] + ba[2]) / 2, bd[1] - 8 - ba[1])


MARK_RECIPES = {  # name: (function, width reference)
    "psili": (psili, "acute"),
    "dasia": (lambda c: (lambda p: MX(p, (box(p)[0] + box(p)[2]) / 2))(psili(c)), "acute"),
    "ypogegrammeni": (lambda c: small_iota(c, 0.50, top=-45), None),
    "prosgegrammeni": (lambda c: small_iota(c, 0.62, bottom=0), None),
    "dieresisacute": (lambda c: two_marks(c, "dieresis", "acute"), "dieresis"),
    "dieresisgrave": (lambda c: two_marks(c, "dieresis", "grave"), "dieresis"),
    "quotereversed": (lambda c: (lambda q: MX(q, (box(q)[0] + box(q)[2]) / 2))(c.cs("quoteright")), "quoteright"),
}
for _m in CAP_MARK_SRC:
    MARK_RECIPES[_m + ".cap"] = ((lambda mm: (lambda c: cap_mark(c, mm)))(_m), _m)


def build_marks(styles, ctxs, log=print):
    made = []
    for name, (fn, ref) in MARK_RECIPES.items():
        try:
            per = [fn(c) for c in ctxs]
            if len({len(cs) for cs in per}) != 1:
                raise ValueError("contour counts differ")
            comp, worst = compatible_glyph(per, [False] * len(per))
            for s, c, cs in zip(styles, ctxs, comp):
                b = box(cs)
                w = c.w(ref) if ref else (b[2] - b[0]) + 60
                cs2 = T(cs, (w - (b[2] - b[0])) / 2 - b[0], 0)
                if s.italic:
                    cs2 = S2.reskew(cs2, s.tan)
                s.glyphs[name] = Glyph(name, round(w), cs2)
            made.append(name)
        except Exception as e:
            log(f"  mark {name} failed: {e}")
    return made


# Anodyne mark glyphs -> drawings. Zero-width targets keep their width and centre.
MARKS = {
    "acute": "acute", "grave": "grave", "circumflex": "circumflex", "caron": "caron", "breve": "breve",
    "dieresis": "dieresis", "dotaccent": "dotaccent", "ring": "ring", "tilde": "tilde", "macronmod": "macron",
    "macron": "macron", "hungarumlaut": "hungarumlaut", "cedilla": "cedilla", "ogonek": "ogonek",
    "tonos": "acute", "uni1FEF": "grave", "uni1FFD": "acute", "uni1FBF": "psili", "uni1FFE": "dasia",
    "uni037A": "ypogegrammeni", "uni1FBE": "prosgegrammeni", "uni1FC0": "tilde", "dieresistonos": "dieresisacute",
    "uni1FED": "dieresisgrave", "uni1FEE": "dieresisacute", "quotereversed": "quotereversed",
    "cyrillicbreve": "breve", "cyrillicbreve.cap": "breve.cap", "uni0308.loclCYR.cap": "dieresis.cap",
    "uni0308.loclCYR": "uni0308", "acutecomb.loclCYR": "uni0301", "uni0300.loclCYR": "uni0300",
    "uni0308.sc": "uni0308", "acutecomb.sc": "uni0301", "gravecomb.sc": "uni0300", "uni0306.sc": "uni0306",
    "uni0304.sc": "uni0304", "uni0307.sc": "uni0307", "uni0302.sc": "uni0302", "uni030A.sc": "uni030A",
    "tildecomb.sc": "uni0303",
}
COMBINING = [0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x309, 0x30A, 0x30B, 0x30C, 0x30F,
             0x311, 0x323, 0x326, 0x32E, 0x32F, 0x330, 0x331]

# kerning proxies of constructions: (left side like, right side like) in Heros
PROXY = {
    "Be-cy": ("E", "B"), "Ghe-cy": ("F", "T"), "Gheup-cy": ("F", "T"), "Ghestroke-cy": ("F", "T"),
    "De-cy": ("A", "H"), "Zhe-cy": ("X", "K"), "Zhedesc-cy": ("X", "K"), "Ze-cy": ("S", "B"), "Zedesc-cy": ("S", "B"),
    "Ii-cy": ("H", "H"), "El-cy": ("A", "H"), "Pe-cy": ("H", "H"), "U-cy": ("Y", "Y"), "Ef-cy": ("O", "O"),
    "Tse-cy": ("H", "H"), "Che-cy": ("U", "H"), "Chedesc-cy": ("U", "H"), "Sha-cy": ("H", "H"), "Shcha-cy": ("H", "H"),
    "Hard-cy": ("T", "B"), "Yeru-cy": ("H", "H"), "Soft-cy": ("H", "B"), "Ereversed-cy": ("J", "O"),
    "Yu-cy": ("H", "O"), "Ya-cy": ("O", "H"), "Dje-cy": ("T", "H"), "Tshe-cy": ("T", "H"), "Ie-cy": ("O", "C"),
    "Lje-cy": ("A", "B"), "Nje-cy": ("H", "B"), "Dzhe-cy": ("H", "H"), "Kadesc-cy": ("K", "K"),
    "Endesc-cy": ("H", "H"), "Hadesc-cy": ("X", "X"), "Tedesc-cy": ("T", "T"), "Esdesc-cy": ("C", "C"),
    "Ustraightstroke-cy": ("Y", "Y"), "Shha-cy": ("H", "n"), "Schwa-cy": ("O", "O"), "Obarred-cy": ("O", "O"),
    "be-cy": ("o", "o"), "ghe-cy": ("n", "v"), "gheup-cy": ("n", "v"), "ghestroke-cy": ("n", "v"),
    "de-cy": ("v", "n"), "zhe-cy": ("x", "k"), "zhedesc-cy": ("x", "k"), "ze-cy": ("s", "o"), "zedesc-cy": ("s", "o"),
    "ii-cy": ("n", "n"), "el-cy": ("v", "n"), "pe-cy": ("n", "n"), "ef-cy": ("o", "o"), "tse-cy": ("n", "n"),
    "che-cy": ("u", "n"), "chedesc-cy": ("u", "n"), "sha-cy": ("n", "n"), "shcha-cy": ("n", "n"),
    "hard-cy": ("v", "o"), "yeru-cy": ("n", "n"), "soft-cy": ("n", "o"), "ereversed-cy": ("o", "o"),
    "yu-cy": ("n", "o"), "ya-cy": ("o", "n"), "dje-cy": ("h", "n"), "ie-cy": ("o", "c"), "lje-cy": ("v", "o"),
    "nje-cy": ("n", "o"), "dzhe-cy": ("n", "n"), "kadesc-cy": ("n", "k"), "endesc-cy": ("n", "n"),
    "hadesc-cy": ("x", "x"), "tedesc-cy": ("v", "v"), "esdesc-cy": ("c", "c"), "ustraight-cy": ("v", "v"),
    "ustraightstroke-cy": ("v", "v"), "obarred-cy": ("o", "o"),
    "b.sc": ("n", "o"), "k.sc": ("n", "k"), "m.sc": ("n", "n"), "h.sc": ("n", "n"), "t.sc": ("v", "v"),
    "alpha-gr": ("o", "n"), "eta-gr": ("n", "n"), "epsilon-gr": ("o", "c"), "uni00B5": ("u", "u"),
}
PROXY.update({
    "Alpha": ("A", "A"), "Beta": ("B", "B"), "Epsilon": ("E", "E"), "Zeta": ("Z", "Z"), "Eta": ("H", "H"),
    "Iota": ("I", "I"), "Kappa": ("K", "K"), "Mu": ("M", "M"), "Nu": ("N", "N"), "Omicron": ("O", "O"),
    "Rho": ("P", "P"), "Tau": ("T", "T"), "Upsilon": ("Y", "Y"), "Chi": ("X", "X"),
    "Gamma.sp": ("F", "T"), "Delta.sp": ("A", "A"), "Theta.sp": ("O", "O"), "Lambda.sp": ("A", "A"),
    "Xi.sp": ("I", "I"), "Pi.sp": ("H", "H"), "Sigma.sp": ("E", "Z"), "Phi.sp": ("O", "O"), "Psi.sp": ("Y", "Y"),
    "Omega.sp": ("O", "O"), "beta.sp": ("h", "o"), "gamma.sp": ("v", "v"), "delta.sp": ("o", "o"),
    "zeta.sp": ("o", "c"), "theta.sp": ("o", "o"), "iota.sp": ("i", "i"), "kappa.sp": ("n", "k"),
    "lambda.sp": ("v", "v"), "nu.sp": ("v", "v"), "xi.sp": ("o", "c"), "pi.sp": ("n", "n"), "rho.sp": ("o", "o"),
    "sigma.sp": ("o", "v"), "uni03C2.sp": ("o", "c"), "tau.sp": ("v", "v"), "upsilon.sp": ("u", "u"),
    "phi.sp": ("o", "o"), "chi.sp": ("x", "x"), "psi.sp": ("u", "u"), "omega.sp": ("o", "o"),
})


# ---------------------------------------------------------------- double-struck (inline stems)

import numpy as _np
from PIL import Image as _Image, ImageDraw as _ImageDraw

DS_RES = 2.0


def _raster(cs, res=DS_RES):
    b = box(cs)
    x0, y0 = b[0] - 6 * res, b[1] - 6 * res
    W = int((b[2] - x0) / res) + 12
    H = int((b[3] - y0) / res) + 12
    acc = _np.zeros((H, W), bool)
    for c in cs:
        img = _Image.new("1", (W, H), 0)
        d = _ImageDraw.Draw(img)
        poly = [((x - x0) / res, (H - 1) - (y - y0) / res) for x, y in c.polyline(16)]
        if len(poly) >= 3:
            d.polygon(poly, fill=1)
        acc ^= _np.array(img, bool)
    return acc, x0, y0, H


def _morph(m, n, grow):
    for i in range(n):
        k = m.copy()
        sh = [((1, 0), (0, 0)), ((0, 1), (0, 0))]
        pairs = [(slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None))]
        for a, b in pairs:
            if grow:
                k[a, :] |= m[b, :]; k[:, a] |= m[:, b]
            else:
                k[a, :] &= m[b, :]; k[:, a] &= m[:, b]
        if grow:
            k[0, :] |= False
        else:
            k[0, :] = False; k[-1, :] = False; k[:, 0] = False; k[:, -1] = False
        if i % 2 == 1:
            for (a1, b1), (a2, b2) in (((slice(1, None), slice(None, -1)), (slice(1, None), slice(None, -1))),
                                       ((slice(None, -1), slice(1, None)), (slice(None, -1), slice(1, None))),
                                       ((slice(1, None), slice(None, -1)), (slice(None, -1), slice(1, None))),
                                       ((slice(None, -1), slice(1, None)), (slice(1, None), slice(None, -1)))):
                if grow:
                    k[a1, a2] |= m[b1, b2]
                else:
                    k[a1, a2] &= m[b1, b2]
        m = k
    return m


def _runs(row):
    d = _np.diff(_np.concatenate(([0], row.astype(_np.int8), [0])))
    s = _np.where(d == 1)[0]
    e = _np.where(d == -1)[0]
    return list(zip(s, e))


def _components(m):
    """Connected run chains: list of {row: (start, end)} when every row has one run."""
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    prev = []
    allruns = []
    for r in range(m.shape[0]):
        cur = []
        for s, e in _runs(m[r]):
            key = (r, s, e)
            parent[key] = key
            for p in prev:
                if p[1] < e and s < p[2]:
                    ra, rb = find(key), find(p)
                    if ra != rb:
                        parent[ra] = rb
            cur.append(key)
            allruns.append(key)
        prev = cur
    comps = {}
    for k in allruns:
        comps.setdefault(find(k), []).append(k)
    out = []
    for runs in comps.values():
        rows = {}
        ok = True
        for r, s, e in runs:
            if r in rows:
                ok = False
                break
            rows[r] = (s, e)
        if ok:
            out.append(rows)
    return out


def _dp(pts, tol):
    if len(pts) < 3:
        return pts
    a, b = _np.array(pts[0]), _np.array(pts[-1])
    ab = b - a
    L = _np.hypot(*ab) or 1e-9
    best, bi = 0, 0
    for i in range(1, len(pts) - 1):
        p = _np.array(pts[i])
        d = abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / L
        if d > best:
            best, bi = d, i
    if best > tol:
        return _dp(pts[:bi + 1], tol)[:-1] + _dp(pts[bi:], tol)
    return [pts[0], pts[-1]]


def double_struck(c, cs, v, h, band=None):
    """Blackboard letters: the letter drawn in light lines, its main stroke (the longest
    continuous leftmost stroke) drawn twice - a parallel copy on its left, joined to it
    at both ends. Everything is vector: the copy is the stroke itself, moved."""
    t = 0.58 * v
    g = 0.85 * t
    thin = U(OFF(cs, -(v - t) / 2, -(h - 0.62 * h) / 2))
    b = box(thin)
    step = 4.0
    rows = []
    y = b[1] + step / 2
    while y < b[3]:
        r = runs_y(thin, y)
        inside = band is None or b[1] + band[0] * (b[3] - b[1]) <= y <= b[1] + band[1] * (b[3] - b[1])
        if r and inside:
            # in a band (S, s) the doubled stroke is the spine: the run nearest the middle
            rr = r[0] if band is None else min(r, key=lambda q: abs((q[0] + q[1]) / 2 - (b[0] + b[2]) / 2))
            rows.append((y, rr[0], rr[1]))
        y += step
    chunks, cur = [], []
    for row in rows:
        if cur and (row[0] - cur[-1][0] > step * 1.5 or abs(row[1] - cur[-1][1]) > 2.2 * step):
            chunks.append(cur)
            cur = []
        cur.append(row)
    if cur:
        chunks.append(cur)
    best = max(chunks, key=len) if chunks else []
    if len(best) * step < 2.5 * t:
        return thin
    widths = sorted(x1 - x0 for yy, x0, x1 in best)
    wh = min(widths[len(widths) // 3], 1.6 * t)  # the stroke's horizontal width (arms excluded)
    shift = wh + g * wh / t                      # keeps the perpendicular gap for slanted strokes
    y0, y1 = best[0][0] - step / 2, best[-1][0] + step / 2
    left = [(x0 - 40, yy) for yy, x0, x1 in best]
    # clip at the stroke's own right edge, so arms and bars stay out of the copy
    right = [(min(x1 + 3, x0 + wh + 0.5), yy) for yy, x0, x1 in best]
    left = [(left[0][0], y0)] + left + [(left[-1][0], y1)]
    right = [(right[0][0], y0)] + right + [(right[-1][0], y1)]
    region = Q(*(_dp(left, 0.5) + _dp(right[::-1], 0.5)))
    stroke = _op(thin, region, pathops.PathOp.INTERSECTION)
    if not stroke:
        return thin
    twin = T(stroke, -shift, 0)
    a = 0.9 * t
    caps = []
    for yy, x0, x1 in (best[0], best[-1]):
        lo = yy - step / 2 if yy == best[0][0] else yy + step / 2 - a
        caps += R(x0 - shift, lo, x0 + 1, lo + a)
    return U(thin, twin, caps)


# ---------------------------------------------------------------- monospace

MONO_CELL = {100: 680, 75: 510}


def mono(c, src, case):
    cell = MONO_CELL[c.st.wdth]
    cs = c.cs(src)
    b = box(cs)
    v = c.sv if case == "cap" else c.lv
    h = c.cap if case == "cap" else c.xh
    a = c.sh if case == "cap" else c.lh
    base = src.split(".")[0]
    maxw = cell * (0.80 if case == "cap" else 0.76)
    if b[2] - b[0] > maxw:
        cs = REFIT(cs, maxw / (b[2] - b[0]), 1.0, v, 0, ox=b[0])
        b = box(cs)
    extra = []
    if base in ("i", "j", "l", "dotlessi"):
        r = runs_y(cs, h * 0.5 if base != "l" else c.xh * 0.5)
        s0, s1 = r[0]
        top = c.asc if base == "l" else c.xh
        extra.append(R(s0 - 0.20 * cell, top - a * 0.95, s0 + 1, top))
        if base != "j":
            cx = (s0 + s1) / 2
            extra.append(R(cx - 0.29 * cell, 0, cx + 0.29 * cell, a * 0.95))
    elif base in ("I", "one"):
        r = runs_y(cs, h * 0.3)
        s0, s1 = r[0] if base == "I" else r[-1]
        cx = (s0 + s1) / 2
        extra.append(R(cx - 0.27 * cell, 0, cx + 0.27 * cell, a))
        if base == "I":
            extra.append(R(cx - 0.27 * cell, c.cap - a, cx + 0.27 * cell, c.cap))
    if extra:
        cs = U(cs, *extra)
        b = box(cs)
    return T(cs, (cell - (b[2] - b[0])) / 2 - b[0], 0), cell


def derived_job(name):
    """Jobs for names like 'A.ds' or 'alpha-gr.mono' (case from the source)."""
    src, kind = name.rsplit(".", 1)
    figs = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
    case = "cap" if (src[:1].isupper() or src in figs) else "lc"
    if kind == "ds":
        def fn(c):
            v, h = (c.sv, c.sh) if case == "cap" else (c.lv, c.lh)
            band = (0.28, 0.72) if src in ("S", "s") else None
            return double_struck(c, c.cs(src), v, h, band)
        return (name, case, fn, {"union": False})
    if kind == "mono":
        return (name, case, (lambda c: mono(c, src, case)), {"union": True, "mono": True})
    if kind in ("sup", "sub"):
        return (name, "small", (lambda c: sup_sub(c, src, kind == "sub")), {"union": False, "small": True})
    raise KeyError(name)


# ---------------------------------------------------------------- IPA and other Latin from Heros parts

def _rot(c, name):
    """Turned letter: half a turn about the middle of the x-height."""
    cs = c.cs(name)
    b = box(cs)
    return ROT(cs, (b[0] + b[2]) / 2, c.xh / 2)


_rot_x = _rot


def _mirror(c, name):
    cs = c.cs(name)
    b = box(cs)
    return MX(cs, (b[0] + b[2]) / 2)


def _bar(c, name, y=None, ext=0.18):
    cs = c.cs(name)
    b = box(cs)
    y = c.xh * 0.5 if y is None else y
    r = runs_y(cs, y)
    a = c.lh * 0.9
    return U(cs, R(r[0][0] - ext * (b[2] - b[0]), y - a / 2, r[-1][1] + ext * (b[2] - b[0]), y + a / 2))


def esh(c):
    s = c.cs("longs")
    r = runs_y(s, c.xh * 0.5)
    s0, s1 = r[0]
    tl = j_tail(c)
    rt = runs_y(tl, 60)
    t0, t1 = rt[0]
    tl = T(tl, s0 - t0, 0)
    return U(KEEP(s, y0=40), tl)


def glottal(c, mirror=False):
    q = c.cs("question")
    b = box(q)
    dots = [cc for cc in q if box([cc])[3] < c.xh * 0.35]
    body = [cc for cc in q if cc not in dots]
    bb = box(body)
    r = runs_y(body, bb[1] + 10)
    s0, s1 = r[0]
    out = U(body, R(s0, 0, s1, bb[1] + 20))
    if mirror:
        bo = box(out)
        out = MX(out, (bo[0] + bo[2]) / 2)
    return out


def ezh(c):
    z = ze(c, "lc")
    b = box(z)
    sy = (c.xh - c.desc * 0.78) / (b[3] - b[1])
    cs = REFIT(T(z, 0, -b[1]), 1.0, sy, c.lv, c.loh)
    bb = box(cs)
    return T(cs, 0, c.xh - bb[3] + 12)


def bullseye(c):
    O = c.cs("O")
    p = c.cs("period")
    bO, bp = box(O), box(p)
    return O + T(p, (bO[0] + bO[2]) / 2 - (bp[0] + bp[2]) / 2, (bO[1] + bO[3]) / 2 - (bp[1] + bp[3]) / 2)


IPA_RECIPES = {
    "aturned": ("lc", lambda c: _rot_x(c, "a")), "alphaturned": ("lc", lambda c: _rot(c, "alpha-gr")),
    "oopen": ("lc", lambda c: _mirror(c, "c")), "epsilonrev": ("lc", lambda c: _mirror(c, "epsilon-gr")),
    "jdotlessstroke": ("lc", lambda c: _rot(c, "f")), "hturned": ("lc", lambda c: _rot(c, "h")),
    "ibar": ("lc", lambda c: _bar(c, "dotlessi", ext=0.9)), "mturned": ("lc", lambda c: _rot_x(c, "m")),
    "rturned": ("lc", lambda c: _rot_x(c, "r")), "tturned": ("lc", lambda c: _rot(c, "t")),
    "ubar": ("lc", lambda c: _bar(c, "u")), "vturned": ("lc", lambda c: _rot_x(c, "v")),
    "wturned": ("lc", lambda c: _rot_x(c, "w")), "yturned": ("lc", lambda c: _rot(c, "y")),
    "kturned": ("lc", lambda c: _rot(c, "k")), "rsmallinv": ("lc", lambda c: MY(c.cs("r.sc"), c.xh / 2)),
    "esh": ("lc", esh), "glottal": ("cap", lambda c: glottal(c)), "glottalrev": ("cap", lambda c: glottal(c, True)),
    "ezh": ("lc", ezh), "bullseye": ("cap", bullseye), "Oopen": ("cap", lambda c: _mirror(c, "C")),
    "Eopen": ("cap", lambda c: _mirror(c, "three.prop")),
}
IPA_UNI = {
    0x0250: "aturned", 0x0251: "alpha-gr", 0x0252: "alphaturned", 0x0254: "oopen", 0x025B: "epsilon-gr",
    0x025C: "epsilonrev", 0x025F: "jdotlessstroke", 0x0261: "g", 0x0262: "g.sc", 0x0263: "gamma.sp",
    0x0265: "hturned", 0x0268: "ibar", 0x0269: "iota.sp", 0x026A: "i.sc", 0x026F: "mturned", 0x0274: "n.sc",
    0x0278: "phi.sp", 0x0279: "rturned", 0x0280: "r.sc", 0x0281: "rsmallinv", 0x0283: "esh", 0x0287: "tturned",
    0x0289: "ubar", 0x028A: "upsilon.sp", 0x028C: "vturned", 0x028D: "wturned", 0x028E: "yturned",
    0x028F: "y.sc", 0x0292: "ezh", 0x0294: "glottal", 0x0295: "glottalrev", 0x0298: "bullseye", 0x0299: "b.sc",
    0x029C: "h.sc", 0x029E: "kturned", 0x029F: "l.sc", 0x0186: "Oopen", 0x0190: "Eopen",
    0x1D00: "a.sc", 0x1D04: "c.sc", 0x1D05: "d.sc", 0x1D07: "e.sc", 0x1D0A: "j.sc", 0x1D0B: "k.sc", 0x1D0D: "m.sc",
    0x1D0F: "o.sc", 0x1D18: "p.sc", 0x1D1B: "t.sc", 0x1D1C: "u.sc", 0x1D20: "v.sc", 0x1D21: "w.sc", 0x1D22: "z.sc",
    0xA731: "s.sc", 0xA730: "f.sc",
}


def sup_sub(c, src, sub):
    cs = c.cs(src)
    b = box(cs)
    v, h = c.lv, c.lh
    k, wr = 0.60, 0.80
    cs = REFIT(cs, k, k, v, h, v * wr, h * wr)
    bb = box(cs)
    if sub:
        base = -150.0
    else:
        base = c.st.fig + 60 - k * c.st.fig
    lo = 0.0 if b[1] > -40 else b[1] * k
    return T(cs, 0, base - (bb[1] - lo))


# ---------------------------------------------------------------- told-apart forms (ss15)

def i_serif(c):
    I = c.cs("I")
    r = runs_y(I, c.cap * 0.5)
    s0, s1 = r[0]
    cx = (s0 + s1) / 2
    hw = 0.215 * c.Hw
    a = c.sh * 0.95
    return U(I, R(cx - hw, 0, cx + hw, a), R(cx - hw, c.cap - a, cx + hw, c.cap))


def l_tail(c):
    l = c.cs("l")
    t = c.cs("t")
    rl = runs_y(l, c.xh * 0.6)
    rt = runs_y(t, c.xh * 0.4)
    l0 = rl[0][0]
    t0 = rt[0][0]
    foot = KEEP(t, y1=c.xh * 0.45)
    foot = T(foot, l0 - t0, 0)
    return U(KEEP(l, y0=c.xh * 0.3), foot)


IPA_RECIPES["I.serif"] = ("cap", i_serif)
IPA_RECIPES["l.tail"] = ("lc", l_tail)
NEW_GLYPHS = {"I.serif": "I.serif", "l.tail": "l.tail"}
TOLD_APART = {"I": "I.serif", "l": "l.tail"}
