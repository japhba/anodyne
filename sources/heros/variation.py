"""Variation plumbing for the patched Anodyne: evaluate any glyph at a location,
add the optical-size axis, synthesise optical sizes for glyphs that keep their
Anodyne drawings, and re-seat every composite's components on the new bases.
"""
import copy

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import supportScalar, VariationModel
from fontTools.varLib.iup import iup_delta_optimize

OPSZ = (6.0, 14.0, 72.0)


# ---------------------------------------------------------------- evaluation

class Evaluator:
    """Points, component offsets and advance of glyphs at normalised locations."""

    def __init__(self, font, axes=None):
        self.font = font
        self.glyf = font["glyf"]
        self.gvar = font["gvar"]
        self.hm = font["hmtx"].metrics
        self.axes = axes
        self.cache = {}

    def _loc(self, loc):
        if self.axes is not None:
            loc = {k: v for k, v in loc.items() if k in self.axes}
        return loc

    def raw(self, name, loc):
        """(coords incl. 4 phantoms, controls) with deltas applied."""
        loc = self._loc(loc)
        key = (name, tuple(sorted(loc.items())))
        if key in self.cache:
            return self.cache[key]
        coords, ctrl = self.glyf._getCoordinatesAndControls(name, self.hm, None)
        total = GlyphCoordinates(coords)
        for tv in self.gvar.variations.get(name, []):
            s = supportScalar(loc, tv.axes)
            if not s:
                continue
            if None in tv.coordinates:
                tv = copy.copy(tv)
                tv.coordinates = list(tv.coordinates)
                tv.calcInferredDeltas(coords, ctrl.endPts)
            d = GlyphCoordinates([(0, 0) if c is None else c for c in tv.coordinates])
            d *= s
            total += d
        res = (total, ctrl)
        self.cache[key] = res
        return res

    def advance(self, name, loc):
        c, _ = self.raw(name, loc)
        return c[-3][0] - c[-4][0]

    def offsets(self, name, loc):
        c, _ = self.raw(name, loc)
        return [tuple(p) for p in c[:-4]]

    def points(self, name, loc):
        g = self.glyf[name]
        if g.isComposite():
            offs = self.offsets(name, loc)
            out = []
            for comp, (dx, dy) in zip(g.components, offs):
                sub = self.points(comp.glyphName, loc)
                if hasattr(comp, "transform"):
                    (a, b), (cc, d) = comp.transform
                    sub = [(x * a + y * cc, x * b + y * d) for x, y in sub]
                out += [(x + dx, y + dy) for x, y in sub]
            return out
        if g.numberOfContours <= 0:
            return []
        c, _ = self.raw(name, loc)
        return [tuple(p) for p in c[:-4]]

    def invalidate(self, name):
        for k in [k for k in self.cache if k[0] == name]:
            del self.cache[k]


def bbox(pts):
    if not pts:
        return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def top_anchor(pts, b):
    t = b[3] - (b[3] - b[1]) * 0.25
    xs = [x for x, y in pts if y >= t]
    return (min(xs) + max(xs)) / 2 if xs else (b[0] + b[2]) / 2


def bottom_anchor(pts, b):
    t = b[1] + (b[3] - b[1]) * 0.25
    xs = [x for x, y in pts if y <= t]
    return (min(xs) + max(xs)) / 2 if xs else (b[0] + b[2]) / 2


# ---------------------------------------------------------------- the opsz axis

def add_opsz_axis(font, name_text="Optical size"):
    from fontTools.ttLib.tables._f_v_a_r import Axis
    fvar = font["fvar"]
    if any(a.axisTag == "opsz" for a in fvar.axes):
        return
    ax = Axis()
    ax.axisTag = "opsz"
    ax.minValue, ax.defaultValue, ax.maxValue = OPSZ
    ax.flags = 0
    ax.axisNameID = font["name"].addMultilingualName({"en": name_text}, font, minNameID=256)
    fvar.axes.append(ax)
    # item variation stores index regions by axis position: give every region the new axis
    from fontTools.ttLib.tables import otTables as ot
    for tag in ("GDEF",):
        if tag in font and getattr(font[tag].table, "VarStore", None):
            rl = font[tag].table.VarStore.VarRegionList
            for reg in rl.Region:
                ra = ot.VarRegionAxis()
                ra.StartCoord, ra.PeakCoord, ra.EndCoord = 0.0, 0.0, 0.0
                reg.VarRegionAxis.append(ra)
            rl.RegionAxisCount = len(fvar.axes)
    for inst in fvar.instances:
        inst.coordinates["opsz"] = OPSZ[1]
    if "avar" in font:
        font["avar"].segments["opsz"] = {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0}
    if "STAT" in font:
        from fontTools.ttLib.tables import otTables as ot
        stat = font["STAT"].table
        rec = ot.AxisRecord()
        rec.AxisTag = "opsz"
        rec.AxisNameID = ax.axisNameID
        rec.AxisOrdering = len(stat.DesignAxisRecord.Axis)
        stat.DesignAxisRecord.Axis.append(rec)
        stat.DesignAxisCount = len(stat.DesignAxisRecord.Axis)
        idx = stat.DesignAxisCount - 1
        for val, label, flags in ((OPSZ[0], "Caption", 0), (OPSZ[1], "Text", 2), (OPSZ[2], "Display", 0)):
            v = ot.AxisValue()
            v.Format = 1
            v.AxisIndex = idx
            v.Flags = flags
            v.ValueNameID = font["name"].addMultilingualName({"en": label}, font, minNameID=256)
            v.Value = val
            stat.AxisValueArray.AxisValue.append(v)
        stat.AxisValueCount = len(stat.AxisValueArray.AxisValue)


def synth_opsz(font, skip, no_spacing, k_small=0.5, k_large=0.35, sb_small=0.25, sb_large=-0.20,
               s_small=1.04, s_large=0.985, graded=None):
    """Optical sizes for glyphs that keep Anodyne's drawings: the small size takes a share of
    the positive grade (heavier stems at the same advance) plus looser spacing and slightly
    wider ink, the large size a share of the negative grade and tighter spacing."""
    glyf, gvar, hmtx = font["glyf"], font["gvar"], font["hmtx"]
    n = 0
    for name in font.getGlyphOrder():
        if name in skip:
            continue
        g = glyf[name]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        tvs = gvar.variations.get(name, [])
        new = []
        for tv in (tvs if graded is None or name in graded else []):
            r = tv.axes.get("GRAD")
            if r is None or "opsz" in tv.axes:
                continue
            lo, pk, hi = r
            k = k_small if pk > 0 else k_large
            axes = {a: v for a, v in tv.axes.items() if a != "GRAD"}
            axes["opsz"] = (-hi, -pk, -lo)
            coords = [None if c is None else (c[0] * k, c[1] * k) for c in tv.coordinates]
            nt = TupleVariation(axes, coords)
            nt.coordinates = [None if c is None else (round(c[0]), round(c[1])) for c in nt.coordinates]
            new.append(nt)
        adv, lsb = hmtx[name]
        if adv > 0 and name not in no_spacing:
            coords, ctrl = glyf._getCoordinatesAndControls(name, hmtx.metrics, None)
            pts = list(coords)[:-4]
            xs = [p[0] for p in pts]
            x0, x1 = min(xs), max(xs)
            rsb = adv - x1
            for reg, sbk, s in (((-1.0, -1.0, 0.0), sb_small, s_small), ((0.0, 1.0, 1.0), sb_large, s_large)):
                tl, tr = sbk * max(lsb, 0), sbk * max(rsb, 0)
                d = [(round(tl + (s - 1) * (x - x0)), 0) for x, y in pts]
                dadv = tl + (s - 1) * (x1 - x0) + tr
                d += [(0, 0), (round(dadv), 0), (0, 0), (0, 0)]
                if any(v[0] for v in d):
                    # a linear function of x: interpolation infers most points
                    ends = list(ctrl.endPts)
                    try:
                        opt = iup_delta_optimize(d, list(coords), ends, tolerance=0.5)
                    except Exception:
                        opt = d
                    new.append(TupleVariation({"opsz": reg}, opt))
        if new:
            gvar.variations[name] = tvs + new
            n += 1
    return n


# ---------------------------------------------------------------- composites

def _order(font, names):
    glyf = font["glyf"]
    seen, out = set(), []

    def visit(n):
        if n in seen:
            return
        seen.add(n)
        g = glyf[n]
        if g.isComposite():
            for c in g.components:
                visit(c.glyphName)
            out.append(n)
    for n in names:
        visit(n)
    return out


def fix_composites(old_font, new_font, locs, axis_order, log=print, frozen=()):
    """Re-seat the components of every composite on the (re)drawn glyphs at every master:
    marks keep their gap above or below the base and their offset from its top or bottom
    anchor, side-by-side parts keep their gaps, zero-width marks keep their centre.
    `locs`: normalised master locations (the default first or anywhere)."""
    glyf, hmtx, gvar = new_font["glyf"], new_font["hmtx"], new_font["gvar"]
    old_axes = {a.axisTag for a in old_font["fvar"].axes}
    OE = Evaluator(old_font, axes=old_axes)
    NE = Evaluator(new_font)
    locs = [dict(l) for l in locs]
    model = VariationModel([{k: v for k, v in l.items() if v} for l in locs], axisOrder=axis_order)
    default = [i for i, l in enumerate(locs) if not any(l.values())][0]
    comps_all = [n for n in new_font.getGlyphOrder() if glyf[n].isComposite()]
    changed = 0
    roles = {}
    for name in _order(new_font, comps_all):
        if name in frozen:
            continue
        g = glyf[name]
        comps = g.components
        per_offsets, per_adv = [None] * len(locs), [None] * len(locs)
        for li in [default] + [q for q in range(len(locs)) if q != default]:
            loc = locs[li]
            o_off = OE.offsets(name, loc)
            o_adv = OE.advance(name, loc)
            o_pts = [OE.points(c.glyphName, loc) for c in comps]
            n_pts = [NE.points(c.glyphName, loc) for c in comps]
            o_cadv = [OE.advance(c.glyphName, loc) for c in comps]
            n_cadv = [NE.advance(c.glyphName, loc) for c in comps]
            new_off = list(o_off)
            if len(comps) == 1:
                ob, nb = bbox(o_pts[0]), bbox(n_pts[0])
                if abs(o_adv) < 0.5 and ob and nb:
                    new_off[0] = (o_off[0][0] + (ob[0] + ob[2]) / 2 - (nb[0] + nb[2]) / 2, o_off[0][1])
                    adv = 0
                else:
                    adv = o_adv + (n_cadv[0] - o_cadv[0])
            else:
                n = len(comps)
                placed_old = [[(x + o_off[k][0], y + o_off[k][1]) for x, y in o_pts[k]] for k in range(n)]
                boxes = [bbox(p) for p in placed_old]
                B0 = boxes[0]
                kind = ["part"] + [None] * (n - 1)
                ref = [None] * n
                # the roles of the parts are decided once, at the first (default) master
                for k in (range(1, n) if name not in roles else []):
                    Mo = boxes[k]
                    if Mo is None or B0 is None or bbox(n_pts[k]) is None:
                        kind[k] = "keep"
                        continue
                    best, r = None, None
                    for q in range(k):
                        if boxes[q] is None:
                            continue
                        ov = min(Mo[2], boxes[q][2]) - max(Mo[0], boxes[q][0])
                        if best is None or ov > best:
                            best, r = ov, q
                    Br = boxes[r]
                    bh = max(Br[3] - Br[1], 1)
                    small = (Mo[3] - Mo[1]) <= 0.6 * bh
                    if small and (Mo[1] >= Br[1] + 0.45 * bh or Mo[3] <= Br[1] + 0.55 * bh) \
                            and best > -0.1 * max(Br[2] - Br[0], 1):
                        kind[k], ref[k] = "mark", r
                    elif (Mo[3] - Mo[1]) <= 0.6 * max(B0[3] - B0[1], 1) and Mo[2] <= B0[0] + 0.15 * (B0[2] - B0[0]) \
                            and (Mo[1] + Mo[3]) / 2 > B0[1] + 0.5 * (B0[3] - B0[1]):
                        kind[k] = "front"
                    else:
                        kind[k] = "part"
                if name in roles:
                    kind, ref = roles[name]
                else:
                    roles[name] = (kind, ref)
                # parts (letters of a ligature, the pieces of a fraction) move by the advance
                # changes of the parts to their left, so only advances move the composite
                parts = sorted([k for k in range(n) if kind[k] == "part"], key=lambda k: o_off[k][0])
                acc = 0.0
                placed_new = [None] * n
                for k in parts:
                    new_off[k] = (o_off[k][0] + acc, o_off[k][1])
                    acc += n_cadv[k] - o_cadv[k]
                for k in range(n):
                    if kind[k] in ("part", "keep"):
                        placed_new[k] = [(x + new_off[k][0], y + new_off[k][1]) for x, y in n_pts[k]]
                lead = parts[0] if parts else 0
                for k in range(1, n):
                    if kind[k] not in ("mark", "front"):
                        continue
                    Mo, Mo_u, Mn_u = boxes[k], bbox(o_pts[k]), bbox(n_pts[k])
                    if kind[k] == "mark":
                        r = ref[k]
                        if placed_new[r] is None:
                            placed_new[r] = [(x + new_off[r][0], y + new_off[r][1]) for x, y in n_pts[r]]
                        Bo_pts, Bn_pts = placed_old[r], placed_new[r]
                        Bo, Bn = bbox(Bo_pts), bbox(Bn_pts)
                        bw = max(Bo[2] - Bo[0], 1)
                        if (Mo[1] + Mo[3]) / 2 > Bo[1] + 0.5 * (Bo[3] - Bo[1]):
                            ao, an = top_anchor(Bo_pts, Bo), top_anchor(Bn_pts, Bn)
                            ny = Bn[3] + (Mo[1] - Bo[3]) - Mn_u[1]
                        else:
                            ao, an = bottom_anchor(Bo_pts, Bo), bottom_anchor(Bn_pts, Bn)
                            ny = Bn[1] - (Bo[1] - Mo[3]) - Mn_u[3]
                        rel = (Mo[0] + Mo[2]) / 2 - ao
                        nx = an + rel * ((Bn[2] - Bn[0]) / bw) - (Mn_u[0] + Mn_u[2]) / 2
                    else:
                        # a mark in front of a capital (Greek tonos, breathings): keep its gap
                        Po, Pn = bbox(placed_old[lead]), bbox(placed_new[lead])
                        nx = Pn[0] - (Po[0] - Mo[2]) - Mn_u[2]
                        ny = Pn[3] + (Mo[3] - Po[3]) - Mn_u[3]
                    new_off[k] = (nx, ny)
                    placed_new[k] = [(x + nx, y + ny) for x, y in n_pts[k]]
                flagged = [k for k, c in enumerate(comps) if c.flags & 0x200]
                if flagged:
                    adv = n_cadv[flagged[0]]
                else:
                    adv = o_adv + acc
            per_offsets[li] = new_off
            per_adv[li] = adv
        # write the default and the deltas
        d_off = per_offsets[default]
        same = all(abs(a[0] - c.x) < 0.5 and abs(a[1] - c.y) < 0.5 for a, c in zip(d_off, comps))
        for c, (x, y) in zip(comps, d_off):
            c.x, c.y = round(x), round(y)
        coords = []
        for offs, adv in zip(per_offsets, per_adv):
            cc = [(round(x), round(y)) for x, y in offs] + [(0, 0), (round(adv), 0), (0, 0), (0, 0)]
            coords.append(GlyphCoordinates(cc))
        deltas = model.getDeltas(coords, round=round)
        tvs = []
        for sup, delta in zip(model.supports, deltas):
            if not sup:
                continue
            dl = [tuple(p) for p in delta]
            if all(dx == 0 and dy == 0 for dx, dy in dl):
                continue
            tvs.append(TupleVariation(sup, dl))
        gvar.variations[name] = tvs
        g.recalcBounds(glyf)
        hmtx[name] = (max(0, round(per_adv[default])), getattr(g, "xMin", 0))
        NE.invalidate(name)
        if not same:
            changed += 1
    return changed
