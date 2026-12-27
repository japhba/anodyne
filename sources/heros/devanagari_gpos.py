"""Variable positioning of above and below marks in Devanagari."""

from copy import copy
from functools import lru_cache

from fontTools.varLib.varStore import VarStoreInstancer
import numpy as np

from devanagari import belongs
from devanagari_design import CORNERS, STROKE, Y, scales
from variation import Evaluator


def slots(font):
    """Match records by script-specific mark coverage.

    The compiled font subdivides some large lookups. A name alone would
    confuse the special attachment of U+0951 with its ordinary anchor.
    """
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for wrapper in lookup.SubTable:
            sub = getattr(wrapper, "ExtSubTable", wrapper)
            kind = sub.LookupType
            if kind not in (4, 5, 6):
                continue
            marks = (sub.Mark1Coverage if kind == 6 else sub.MarkCoverage).glyphs
            group = frozenset(n for n in marks if belongs(n))
            if not group:
                continue
            rows = (sub.Mark1Array if kind == 6 else sub.MarkArray).MarkRecord
            for i, n in enumerate(marks):
                if n in group:
                    yield (n, "MarkAnchor", group), rows, i
            if kind == 5:
                continue
            if kind == 6:
                bases = sub.Mark2Coverage.glyphs
                records = sub.Mark2Array.Mark2Record
                field = "Mark2Anchor"
            else:
                bases = sub.BaseCoverage.glyphs
                records = sub.BaseArray.BaseRecord
                field = "BaseAnchor"
            for i, n in enumerate(bases):
                if belongs(n):
                    yield (n, field, group), records, i


def anchors(source, target, positions):
    axes = source["fvar"].axes
    store = source["GDEF"].table.VarStore
    locations = [VarStoreInstancer(store, axes, dict(wght=w, wdth=d)) for w, d in CORNERS]
    outlines = Evaluator(source)

    @lru_cache(maxsize=None)
    def xscale(name):
        advance = np.array([outlines.advance(name, dict(wght=w, wdth=d)) for w, d in CORNERS])
        return scales(name, advance)[1]

    @lru_cache(maxsize=None)
    def samples(index):
        return STROKE @ np.array([loc[index] for loc in locations])

    def value(anchor, axis):
        default = getattr(anchor, axis + "Coordinate")
        device = getattr(anchor, axis + "DeviceTable", None)
        if device and device.DeltaFormat == 0x8000:
            return default + samples((device.StartSize << 16) | device.EndSize)
        return default

    native = {}
    for key, records, i in slots(source):
        n, field, _ = key
        a = getattr(records[i], field)
        if field != "MarkAnchor":
            (a,) = a
        if a is not None and key not in native:
            x = value(a, "X") * xscale(n)
            y = value(a, "Y") * Y
            native[key] = positions.anchor(x, y)

    for key, records, i in slots(target):
        if key in native:
            row = records[i] = copy(records[i])
            field = key[1]
            anchor = native[key]
            setattr(row, field, anchor if field == "MarkAnchor" else [anchor])
