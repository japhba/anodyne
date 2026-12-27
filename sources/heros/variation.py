"""Sample the component masters and add optical size to the variation data."""

import copy

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.models import supportScalar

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


def add_opsz_axis(font, name_text="Optical size"):
    from fontTools.ttLib.tables._f_v_a_r import Axis

    fvar = font["fvar"]
    if any(a.axisTag == "opsz" for a in fvar.axes):
        return
    ax = Axis()
    ax.axisTag = "opsz"
    ax.minValue, ax.defaultValue, ax.maxValue = OPSZ
    ax.flags = 0
    ax.axisNameID = font["name"].addMultilingualName({"en": name_text}, font, minNameID=256, mac=False)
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
        # A linked RIBBI style name ends with its slant. Keep the two
        # naming axes in that order without changing any fvar indices.
        axes = stat.DesignAxisRecord.Axis
        idx = next((i for i, a in enumerate(axes) if a.AxisTag == "ital"), len(axes))
        for value in stat.AxisValueArray.AxisValue:
            records = value.AxisValueRecord if value.Format == 4 else (value,)
            for record in records:
                if record.AxisIndex >= idx:
                    record.AxisIndex += 1
        axes.insert(idx, rec)
        for i, axis in enumerate(axes):
            axis.AxisOrdering = i
        stat.DesignAxisCount = len(axes)
        for val, label, flags in (
            (OPSZ[0], "Caption", 0),
            (OPSZ[1], "Text", 2),
            (OPSZ[2], "Display", 0),
        ):
            v = ot.AxisValue()
            v.Format = 1
            v.AxisIndex = idx
            v.Flags = flags
            v.ValueNameID = font["name"].addMultilingualName({"en": label}, font, minNameID=256, mac=False)
            v.Value = val
            stat.AxisValueArray.AxisValue.append(v)
        stat.AxisValueCount = len(stat.AxisValueArray.AxisValue)
