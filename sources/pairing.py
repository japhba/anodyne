"""Merge large, compatible GPOS kerning classes without expanding their rows.

Anodyne's source fonts already have the same class definitions in all masters.
The general varLib merger first unites the split coverage sets of each master
and aligns the resulting matrices again across masters. That materializes
millions of temporary ValueRecords, including the empty rows. Here we retain
the original class and subtable boundaries, and store just a vector of signed
values per source until the variation model is available. If the class layout
differs in an edited source, the standard merger handles the entire lookup.
"""

from array import array
from dataclasses import dataclass

from fontTools.ttLib import TTFont
from fontTools.varLib.builder import buildVarDevTable
from fontTools.varLib.varStore import OnlineVarStoreBuilder


def inners(tables):
    return [getattr(t, 'ExtSubTable', t) for t in tables]


def class_values(tables):
    for sub in inners(tables):
        for row in sub.Class1Record:
            for column in row.Class2Record:
                yield column.Value1


def matrix(lookup):
    """Only plain class-pair lookups with horizontal kerning are eligible."""
    if lookup.LookupType not in (2, 9) or not lookup.SubTable:
        return None
    tabs = inners(lookup.SubTable)
    if any(t.LookupType != 2 or t.Format != 2 or t.ValueFormat1 != 4 or t.ValueFormat2 for t in tabs):
        return None
    if sum(t.Class1Count * t.Class2Count for t in tabs) < 4096:
        return None
    return lookup.LookupType, [(t.Coverage.glyphs, t.ClassDef1.classDefs, t.ClassDef2.classDefs,
             t.Class1Count, t.Class2Count) for t in tabs]


@dataclass
class Pairs:
    keys: tuple
    tables: list
    values: list


def defer_classes(document):
    """Separate the dense numeric data, leaving GPOS lookup indices intact."""
    pending = {}
    for i, source in enumerate(document.sources):
        font = source.font = TTFont(source.path)
        lookups = font['GPOS'].table.LookupList.Lookup if 'GPOS' in font else []
        if not i:
            for j, lookup in enumerate(lookups):
                keys = matrix(lookup)
                if keys:
                    pending[j] = Pairs(keys, lookup.SubTable, [])
        for j, pack in list(pending.items()):
            if j >= len(lookups) or matrix(lookups[j]) != pack.keys:
                # Restore unmodified source GPOS on a topology change. No
                # partial merge of the incompatible sources is permitted.
                for s in document.sources[:i]:
                    with TTFont(s.path) as original:
                        s.font['GPOS'].table.LookupList.Lookup[j] = original['GPOS'].table.LookupList.Lookup[j]
                del pending[j]
                continue
            lookup = lookups[j]
            pack.values.append(array('h', (v.XAdvance for v in class_values(lookup.SubTable))))
            lookup.SubTable = []
            lookup.SubTableCount = 0
    return pending


def append_store(font, store):
    """Append data after any existing GDEF blocks, preserving device indices."""
    if not store.VarData:
        return
    gdef = font['GDEF'].table
    gdef.Version = max(gdef.Version, 0x00010003)
    old = getattr(gdef, 'VarStore', None)
    if old is None:
        gdef.VarStore = store
        return
    first = len(old.VarRegionList.Region)
    old.VarRegionList.Region.extend(store.VarRegionList.Region)
    old.VarRegionList.RegionCount = len(old.VarRegionList.Region)
    for data in store.VarData:
        data.VarRegionIndex = [n + first for n in data.VarRegionIndex]
        old.VarData.append(data)
    old.VarDataCount = len(old.VarData)


def store_offset(font):
    store = getattr(font['GDEF'].table, 'VarStore', None)
    return (len(store.VarData) << 16) if store else 0


def merge_classes(font, model, pending):
    if not pending:
        return
    lookups = font['GPOS'].table.LookupList.Lookup
    builder = OnlineVarStoreBuilder([a.axisTag for a in font['fvar'].axes])
    builder.setModel(model)
    offset = store_offset(font)
    cache = {}
    for index, pack in pending.items():
        lookup = lookups[index]
        lookup.SubTable = pack.tables
        lookup.SubTableCount = len(lookup.SubTable)
        samples = zip(*pack.values, strict=True)
        for sub in inners(lookup.SubTable):
            varying = False
            for value in class_values([sub]):
                vector = next(samples)
                if vector not in cache:
                    if min(vector) == max(vector):
                        cache[vector] = vector[0], None
                    else:
                        base, delta = builder.storeMasters(vector)
                        cache[vector] = base, delta + offset
                value.XAdvance, device = cache[vector]
                if device is not None:
                    varying = True
                    value.XAdvDevice = buildVarDevTable(device)
            if varying:
                sub.ValueFormat1 |= 0x40
        if next(samples, None) is not None:
            raise ValueError(f'Unexpected extra values in kerning lookup {index}')
    append_store(font, builder.finish())
