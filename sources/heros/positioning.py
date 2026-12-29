"""Variable positioning of accents and italic corrections.

One source of measurements feeds composites, GPOS and MATH. GPOS coverage
is inherited for features specific to a script. New alphabets also take the
ordinary above, below and overlay classes, including in their script sizes.
The two tables use the same variation indices for upper attachments.
"""

from __future__ import annotations

from copy import copy

from fontTools.otlLib.builder import buildMarkBasePosSubtable
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib.builder import buildVarDevTable
from fontTools.varLib.varStore import OnlineVarStoreBuilder
import numpy as np

from lattice import GRID, MODEL, deltas
import operators
import diacritics
import stretch_roots
from proportions import box
from pairing import append_store, store_offset
from placement import GAP, ZERO


class Positions:
    def __init__(self, font):
        self.font = font
        self.offset = store_offset(font)
        self.store = OnlineVarStoreBuilder([a.axisTag for a in font['fvar'].axes])
        self.store.setModel(MODEL)
        self.items = {}

    def value(self, samples):
        data = np.rint(samples).astype(np.int16)
        key = data.tobytes()
        item = self.items.get(key)
        if item is None:
            code = None
            if (data != data[0]).any():
                code = self.offset + self.store.storeDeltas(deltas(data)[1:].tolist())
            item = self.items[key] = (int(data[0]), code)
        return item[0], None if item[1] is None else buildVarDevTable(item[1])

    def anchor(self, x, y):
        a = ot.Anchor()
        a.XCoordinate, a.XDeviceTable = self.value(x)
        a.YCoordinate, a.YDeviceTable = self.value(y)
        a.Format = 3 if (a.XDeviceTable or a.YDeviceTable) else 1
        return a

    def math_value(self, data):
        r = ot.MathValueRecord()
        r.Value, r.DeviceTable = self.value(data)
        return r

    def install(self):
        append_store(self.font, self.store.finish())
        self.items.clear()


def top(f):
    # Optical centre above the last stroke, following the direction of
    # the pen into the gap. A near-vertical stem needs little adjustment.
    return f.top + f.slant * (GAP + 49)


def base_coords(f, kind, stack=False):
    if kind == 'top':
        return top(f), f.y1 - (15 if stack else 0)
    if kind == 'right':
        return f.right, f.y1
    if kind == 'under':
        return f.bottom - f.slant * 51, f.y0 + (15 if stack else 0)
    if kind == 'overlay':
        return f.mid, 0.5 * (f.y0 + f.y1)
    raise ValueError(kind)


# One ordinary stem-and-shoulder advance is the horizontal distance to
# the next letter in a typical pair below a double combining mark.
LETTER = np.array([box('n', 'text', p).w for p in GRID], dtype=np.float32)


def mark_coords(f, kind, c):
    x = f.mid
    c = diacritics.EQUIVALENT.get(c, c)
    if c == 'uni0362':
        c = '\u0362'
    if c in diacritics.SPANNING + '\u0362' and c:
        x = x - 0.5 * LETTER
    elif c in diacritics.LEFT_HALF and c:
        x = x - 0.29 * f.span
    elif c in diacritics.RIGHT_HALF and c:
        x = x + 0.29 * f.span
    if kind == 'top':
        if c in ('\u0301', '\u0300'):
            x = x - f.span * (0.087 if c == '\u0301' else -0.087)
        if c in ('\u0358', '\u1df6'):
            x = x - 0.28 * LETTER
        if c in ('\u1df7', '\u1df8'):
            x = x + 0.28 * LETTER
        if c == '\ufe2f':
            return x, f.y0 - GAP - 0.516 * f.height
        if c == '\u1dce':
            return x, f.y0 + 20
        return x, f.y0 - GAP
    if kind == 'under':
        if c in ('\u0327', '\u0328'):
            return ZERO, ZERO
        if c in diacritics.ATTACHED and c:
            if c == '\u0321':
                x = f.x1 - 0.203 * f.span
            elif c == '\u0322':
                x = f.x0 + 0.203 * f.span
            elif c == '\u1dd0':
                x = f.mid - 0.25 * f.span
            return x, ZERO
        return x, f.y1 + GAP
    if kind == 'right':
        return f.x0 - 22, f.y1
    if c == '\u20e4':
        return x, f.y0 + 0.35 * f.height
    return x, 0.5 * (f.y0 + f.y1)


def mark_kind(plan, marks):
    for char, kind in (
        ('\u0302', 'top'),
        ('\u0323', 'under'),
        ('\u0334', 'overlay'),
        ('\u0315', 'right'),
    ):
        if plan.cmap_name(char) in marks:
            return kind
    return None


def pieces(sub, limit=460):
    names = sub.BaseCoverage.glyphs
    if len(names) <= limit:
        yield sub
        return
    for start in range(0, len(names), limit):
        s = copy(sub)
        s.BaseCoverage = ot.Coverage()
        s.BaseCoverage.glyphs = names[start : start + limit]
        a = s.BaseArray = ot.BaseArray()
        a.BaseRecord = sub.BaseArray.BaseRecord[start : start + limit]
        a.BaseCount = len(a.BaseRecord)
        yield s


def bases(plan, frames, positions, sub, kind, extend):
    records = dict(zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord, strict=True))
    if extend and kind in ('top', 'under', 'overlay', 'right') and sub.ClassCount == 1:
        for name, spec in plan.plan.items():
            if (
                spec.style
                in (
                    'text',
                    'smallcaps',
                    'slavonic',
                    'extended',
                    'phonetics',
                    'historicalgreek',
                    'historical',
                    'additional',
                    'special',
                )
                or name in plan.math
                or spec.style.startswith('math-')
                or spec.level
                and spec.style
                in (
                    'double-struck',
                    'double-struck-italic',
                    'script',
                    'chancery',
                    'bold-script',
                    'fraktur',
                    'bold-fraktur',
                    'monospace',
                )
            ):
                if not spec.position and name not in records:
                    r = ot.BaseRecord()
                    r.BaseAnchor = [True]
                    records[name] = r
        for n in plan.composites:
            if n not in records:
                r = ot.BaseRecord()
                r.BaseAnchor = [True]
                records[n] = r
    for name, old in records.items():
        f = frames.get(name)
        if f is None:
            continue
        r = ot.BaseRecord()
        r.BaseAnchor = [
            positions.anchor(*base_coords(f, kind)) if a is not None else None
            for a in old.BaseAnchor
        ]
        records[name] = r
    names = sorted(records, key=plan.font.getReverseGlyphMap().__getitem__)
    sub.BaseCoverage.glyphs = names
    sub.BaseArray.BaseRecord = [records[n] for n in names]
    sub.BaseArray.BaseCount = len(names)


def ligatures(frames, positions, sub, kind):
    for name, r in zip(sub.LigatureCoverage.glyphs, sub.LigatureArray.LigatureAttach):
        f = frames.get(name)
        if f is None:
            continue
        parts = r.ComponentRecord
        for j, component in enumerate(parts):
            x = (j + 0.5) / len(parts) * f.width
            _, y = base_coords(f, kind)
            x = x + (y - 236) * f.slant
            component.LigatureAnchor = [
                positions.anchor(x, y) if a is not None else None for a in component.LigatureAnchor
            ]


def extend_marks(plan, frames, sub, kind, t):
    """Include the zero-advance vector and arrow accents in text. Long
    variants and extenders with positive advances remain MATH parts.
    """
    if sub.ClassCount != 1:
        return
    extra = {n for n, place in plan.extra_marks.items() if place == kind and n in frames}
    cov = sub.Mark1Coverage if t == 6 else sub.MarkCoverage
    ma = sub.Mark1Array if t == 6 else sub.MarkArray
    records = {
        n: r
        for n, r in zip(cov.glyphs, ma.MarkRecord, strict=True)
        if n not in plan.extra_marks or plan.extra_marks[n] == kind
    }
    for n in extra - records.keys():
        r = ot.MarkRecord()
        r.Class = 0
        records[n] = r
    order = plan.font.getReverseGlyphMap()
    names = cov.glyphs = sorted(records, key=order.__getitem__)
    ma.MarkRecord = [records[n] for n in names]
    ma.MarkCount = len(names)
    if t != 6 or kind == 'overlay':
        return
    bases = {
        n: r
        for n, r in zip(sub.Mark2Coverage.glyphs, sub.Mark2Array.Mark2Record, strict=True)
        if n not in plan.extra_marks or plan.extra_marks[n] == kind
    }
    for n in extra - bases.keys():
        r = ot.Mark2Record()
        r.Mark2Anchor = [True]
        bases[n] = r
    names = sub.Mark2Coverage.glyphs = sorted(bases, key=order.__getitem__)
    sub.Mark2Array.Mark2Record = [bases[n] for n in names]
    sub.Mark2Array.Mark2Count = len(names)


def joined_marks(plan, frames, positions, marks):
    """Override the general centre anchor only for these mark/base pairs."""
    for ch in ('\u0327', '\u0328', '\u031b'):
        mark = plan.cmap_name(ch)
        if mark not in marks:
            continue
        anchors = {
            n: {0: positions.anchor(*f.joints[ch])}
            for n, f in frames.items()
            if f.joints and ch in f.joints and n != mark
        }
        if anchors:
            yield buildMarkBasePosSubtable(
                {mark: (0, positions.anchor(*frames[mark].joints[ch]))},
                anchors,
                plan.font.getReverseGlyphMap(),
            )


def gpos(plan, frames, positions):
    table = plan.font['GPOS'].table
    mark_lookups = {
        ix
        for record in table.FeatureList.FeatureRecord
        if record.FeatureTag == 'mark'
        for ix in record.Feature.LookupListIndex
    }
    for ix, lookup in enumerate(table.LookupList.Lookup):
        out = []
        for wrapper in lookup.SubTable:
            sub = getattr(wrapper, 'ExtSubTable', wrapper)
            t = sub.LookupType
            if t not in (4, 5, 6):
                out.append(wrapper)
                continue
            marks = (sub.Mark1Coverage if t == 6 else sub.MarkCoverage).glyphs
            if not marks and len(lookup.SubTable) > 1:
                # The aligner can leave a zero-class subtable in front of
                # a real class. It has no anchors and no coverage of marks.
                continue
            kind = mark_kind(plan, marks)
            if not kind:
                out.append(wrapper)
                continue
            extend_marks(plan, frames, sub, kind, t)
            marks = (sub.Mark1Coverage if t == 6 else sub.MarkCoverage).glyphs
            ma = sub.Mark1Array if t == 6 else sub.MarkArray
            for i, n in enumerate(marks):
                if n not in frames:
                    continue
                spec = plan.plan.get(n)
                rec = ma.MarkRecord[i] = copy(ma.MarkRecord[i])
                rec.MarkAnchor = positions.anchor(
                    *mark_coords(frames[n], kind, spec.char if spec else '')
                )
            if t == 4:
                bases(plan, frames, positions, sub, kind, ix in mark_lookups)
                fitted = joined_marks(plan, frames, positions, marks) if ix in mark_lookups else ()
                for split in (*fitted, *pieces(sub)):
                    if wrapper is sub:
                        out.append(split)
                    else:
                        w = copy(wrapper)
                        w.ExtSubTable = split
                        out.append(w)
                continue
            if t == 5:
                ligatures(frames, positions, sub, kind)
            elif t == 6:
                for n, r in zip(sub.Mark2Coverage.glyphs, sub.Mark2Array.Mark2Record):
                    if n in frames:
                        r.Mark2Anchor = [
                            positions.anchor(*base_coords(frames[n], kind, True))
                            if a is not None
                            else None
                            for a in r.Mark2Anchor
                        ]
            out.append(wrapper)
        lookup.SubTable = out
        lookup.SubTableCount = len(out)


def math(plan, frames, positions):
    font = plan.font
    font['MATH'].table.MathConstants.RadicalKernAfterDegree = positions.math_value(
        [stretch_roots.degree_kern(master) for master in GRID]
    )
    info = font['MATH'].table.MathGlyphInfo
    ta = info.MathTopAccentAttachment
    ic = info.MathItalicsCorrectionInfo
    tops = dict(zip(ta.TopAccentCoverage.glyphs, ta.TopAccentAttachment, strict=True))
    corrections = dict(zip(ic.Coverage.glyphs, ic.ItalicsCorrection, strict=True))
    optical = {n for base, targets in plan.optical.items() if base in plan.math for n in targets}
    letters = plan.math | optical
    for n, f in frames.items():
        if n in tops or n in letters:
            anchor = top(f)
            # MATH uses 16-bit offsets even in a variable font. Script sizes
            # that stay within .006 em of the standard half-advance position
            # at all 72 masters can use that fallback. Preserve every named
            # alphabet and every pre-existing attachment, including Greek.
            if n in tops or n in plan.math or np.max(np.abs(anchor - 0.5 * f.width)) > 6:
                tops[n] = positions.math_value(anchor)
        if n in corrections or n in letters:
            # Positive space above the baseline for superscripts. Keep a
            # construction's own assembly correction and connector geometry.
            if n in plan.keep and n not in plan.plan:
                continue
            spec = plan.plan.get(n)
            edge = f.right
            if spec and spec.char in ('k', 'ϑ') and spec.sloped(plan.italic):
                edge = f.x1
            correction = np.maximum(0, edge - f.width)
            if correction.any():
                corrections[n] = positions.math_value(correction)
            else:
                corrections.pop(n, None)
    operators.variant_sizes(font, frames)
    operators.italic_corrections(corrections, positions)
    order = font.getReverseGlyphMap()
    names = ta.TopAccentCoverage.glyphs = sorted(tops, key=order.__getitem__)
    ta.TopAccentAttachment = [tops[n] for n in names]
    ta.TopAccentAttachmentCount = len(names)
    names = ic.Coverage.glyphs = sorted(corrections, key=order.__getitem__)
    ic.ItalicsCorrection = [corrections[n] for n in names]
    ic.ItalicsCorrectionCount = len(names)
