"""Encode the pinned GPOS advances without dense zero-valued class matrices.

Some TeX readers expand even a zero in PairPos class 0 to a kerning entry
for every glyph in the font. That can mean several hundred million entries
for Anodyne. Keep ordinary kerning in PairPos with shared, sparse PairSets.
The mixed-alphabet lookup would still expand to tens of millions of pairs.
Keep frequent text and mathematical pairs available to simple loaders, and
use shared contextual rules for the rest.

Only the representation changes. Each lookup still advances the first glyph
and reads the following glyph without consuming it. Preserve lookup order,
flags, all references, and the original classes in the variable fonts.
"""

from collections import defaultdict
from itertools import groupby
from typing import NamedTuple

import unicodedata2 as ud

from fontTools import subset as _subset  # noqa: F401  Registers lookup remapping methods.
from fontTools.otlLib.builder import buildCoverage, buildLookup, buildValue
from fontTools.ttLib.tables import otTables as ot


# A pair list works well for ordinary text. The cross-alphabet matrix is
# much larger, and loading even its nonzero pairs can exhaust a TeX run.
PAIR_LIMIT = 1_200_000
# Above this limit restrict explicit pairs to the text and formula sets.
# LuaTeX's base loader copies them for each requested mathematical size.
TEXT_LIMIT = 20_000
FORMULA_SIGNS = '–—‖‘’‚“”„′″‴‵‶‷‹›⁇⁈⁉⁗←→↔↦⇒⇔∈∉∋∌∏∐∑−∓∖∗∝∣∥∧∨∩∪∫∮∼≃≅≈≠≡≤≥⊂⊃⊆⊇⋀⋁⋂⋃⌈⌉⌊⌋⟦⟧⟨⟩'


class Row(NamedTuple):
    left: tuple[str, ...]
    right: dict[int, tuple[str, ...]]
    pairs: tuple[tuple[int, int], ...]


def rows(block):
    left = defaultdict(list)
    for name in block.Coverage.glyphs:
        left[block.ClassDef1.classDefs.get(name, 0)].append(name)
    columns = defaultdict(list)
    for name, ix in block.ClassDef2.classDefs.items():
        if ix:
            columns[ix].append(name)
    right = {ix: tuple(names) for ix, names in columns.items()}
    for ix, names in left.items():
        values = []
        for j, rec in enumerate(block.Class1Record[ix].Class2Record):
            if j in right and (amount := getattr(rec.Value1, 'XAdvance', 0)):
                values.append((j, amount))
        if values:
            yield Row(tuple(names), right, tuple(values))


def pair_table(records, order):
    sub = ot.PairPos()
    sub.Format = 1
    sub.Coverage = buildCoverage(records, order)
    sub.ValueFormat1 = 4
    sub.ValueFormat2 = 0
    sub.PairSet = [records[n] for n in sub.Coverage.glyphs]
    sub.PairSetCount = len(sub.PairSet)
    return sub


def sparse_pairs(matrix, order):
    """Reuse the same PairSet for every member of a left class."""
    values = {}
    records = {}
    used = 20
    for names, right, pairs in matrix:
        amounts = {name: v for k, v in pairs for name in right[k]}
        for _, value in pairs:
            if value not in values:
                values[value] = buildValue({'XAdvance': value})
        seconds = sorted(amounts, key=order.__getitem__)
        # PairSet offsets are 16-bit. Leave room for coverage and counts.
        for i in range(0, len(seconds), 10000):
            chunk = seconds[i : i + 10000]
            size = 2 + 4 * (len(names) + len(chunk))
            if records and (used + size > 56000 or i):
                yield pair_table(records, order)
                records = {}
                used = 20
            pairs_set = ot.PairSet()
            pairs_set.PairValueRecord = []
            for n in chunk:
                r = ot.PairValueRecord()
                r.SecondGlyph = n
                r.Value1 = values[amounts[n]]
                r.Value2 = None
                pairs_set.PairValueRecord.append(r)
            pairs_set.PairValueCount = len(chunk)
            for n in names:
                records[n] = pairs_set
            used += size
    if records:
        yield pair_table(records, order)


def classdef(values):
    result = ot.ClassDef()
    result.classDefs = values
    return result


def rule(column, lookup):
    r = ot.ChainPosClassRule()
    r.Backtrack = []
    r.BacktrackGlyphCount = 0
    r.Input = []
    r.InputGlyphCount = 1
    r.LookAhead = [column]
    r.LookAheadGlyphCount = 1
    rec = ot.PosLookupRecord()
    rec.SequenceIndex = 0
    rec.LookupListIndex = lookup
    r.PosLookupRecord = [rec]
    r.PosCount = 1
    return r


def class_table(block, order, adjustments, controls):
    c = ot.ChainContextPos()
    c.Format = 2
    names = {n: i for i, row in enumerate(block) for n in row.left}
    c.Coverage = buildCoverage(names, order)
    c.BacktrackClassDef = classdef({})
    # Coverage limits the first class to its original members. In contrast
    # class 0 on the right must remain free for all unused followers.
    c.InputClassDef = classdef({n: v for n, v in names.items() if v})
    used = sorted({ix for row in block for ix, _ in row.pairs})
    columns = {ix: j for j, ix in enumerate(used, 1)}
    # A contextual match can explicitly consume a default-ignorable
    # character such as a soft hyphen. PairPos looks past it instead.
    c.LookAheadClassDef = classdef(
        {n: columns[ix] for ix in used for n in block[0].right[ix] if n not in controls}
    )
    c.ChainPosClassSet = []
    for row in block:
        cs = ot.ChainPosClassSet()
        cs.ChainPosClassRule = [rule(columns[ix], adjustments[v]) for ix, v in row.pairs]
        cs.ChainPosClassRuleCount = len(cs.ChainPosClassRule)
        c.ChainPosClassSet.append(cs)
    c.ChainPosClassSetCount = len(c.ChainPosClassSet)
    return c


def contextual_pairs(matrix, order, lookups, flags, controls):
    """Share a SinglePos adjustment across classes with the same correction."""
    allowed = defaultdict(set)
    for names, _, pairs in matrix:
        for _, value in pairs:
            allowed[value].update(names)
    adjustments = {}
    for amount, coverage in sorted(allowed.items()):
        s = ot.SinglePos()
        s.Format = 1
        s.Coverage = buildCoverage(coverage, order)
        s.ValueFormat = 4
        s.Value = buildValue({'XAdvance': amount})
        adjustments[amount] = len(lookups)
        lookups.append(buildLookup([s], flags=flags, table='GPOS', extension=True))
    block = []
    used = 0
    for row in matrix:
        # Keep each class definition with its rows. Reserve space for the
        # right-side classes, whose glyph IDs can span almost the whole font.
        size = 16 * len(row.pairs) + 6 * len(row.left) + 4
        if block and (used + size > 26000 or row.right is not block[0].right):
            yield class_table(block, order, adjustments, controls)
            block = []
            used = 0
        block.append(row)
        used += size
    if block:
        yield class_table(block, order, adjustments, controls)


def eligible(parts):
    """Zero pairs can only be dropped if they do not mask a later subtable."""
    seen = set()
    for part in parts:
        if (
            part.LookupType != 2
            or part.Format != 2
            or part.ValueFormat1 != 4
            or part.ValueFormat2 != 0
            or seen.intersection(part.Coverage.glyphs)
        ):
            return False
        for row in part.Class1Record:
            if getattr(row.Class2Record[0].Value1, 'XAdvance', 0):
                return False
        seen.update(part.Coverage.glyphs)
    # Small inherited classes can be kept as-is.
    return len(seen) >= 100


def part_matrix(matrix, alphabet):
    """Separate text pairs, keeping the two sets of adjustments disjoint."""
    simple, other_left, other_right = [], [], []
    for _, rows_in_subtable in groupby(matrix, key=lambda row: id(row.right)):
        block = list(rows_in_subtable)
        # One shared map per original class definition keeps the number of
        # contextual subtables small, even for a sparse matrix.
        right = block[0].right
        basic = {i: tuple(n for n in group if n in alphabet) for i, group in right.items()}
        other = {i: tuple(n for n in group if n not in alphabet) for i, group in right.items()}
        for row in block:
            base = tuple(n for n in row.left if n in alphabet)
            alt = tuple(n for n in row.left if n not in alphabet)
            if alt:
                other_left.append(Row(alt, right, row.pairs))
            if base:
                for dest, table in ((simple, basic), (other_right, other)):
                    pairs = tuple((j, v) for j, v in row.pairs if table[j])
                    if pairs:
                        dest.append(Row(base, table, pairs))
    return simple, other_left + other_right


def skip_direct(group, order):
    """Stop the contextual lookup for a pair already handled by PairPos.

    This is an OpenType ignore-positioning rule. One coverage on each
    side avoids duplicating the largest class matrix for each alphabet.
    """
    sub = ot.ChainContextPos()
    sub.Format = 3
    sub.BacktrackGlyphCount = 0
    sub.BacktrackCoverage = []
    coverage = buildCoverage(group, order)
    sub.InputGlyphCount = 1
    sub.InputCoverage = [coverage]
    sub.LookAheadGlyphCount = 1
    sub.LookAheadCoverage = [coverage]
    sub.PosCount = 0
    sub.PosLookupRecord = []
    return sub


def direct_sets(cmap):
    """Plain text, mathematical identifiers with signs, and invisible controls."""
    text, math, controls = set(), set(), set()
    for u, n in cmap.items():
        category = ud.category(chr(u))
        if category == 'Cf' or u == 0x034F:
            controls.add(n)
        if category == 'Sc':
            # Currency signs can flank a dash, bracket or formula. Give
            # every currency the same direct coverage as the dollar sign.
            text.add(n)
            math.add(n)
            continue
        if u <= 0x206F or 0x2C60 <= u <= 0x2C7F or 0xA640 <= u <= 0xA7FF or 0xAB30 <= u <= 0xAB6F:
            text.add(n)
        if (
            u <= 0xFF
            or 0x2100 <= u <= 0x218F
            or 0x1D400 <= u <= 0x1D7FF
            or 0x1EE00 <= u <= 0x1EEFF
            or chr(u) in FORMULA_SIGNS
        ):
            math.add(n)
    return text, math, controls


def insert_adjacent(gpos, added):
    """Run each additional PairPos next to the context lookup it came from."""
    extra = set(added.values())
    order = []
    for index in range(gpos.LookupList.LookupCount):
        if index not in extra:
            order.append(index)
        if index in added:
            order.append(added[index])
    # Remap each shared feature once. This also accounts for the position
    # of nested lookups in unrelated features and in the new context rules.
    features = {id(rec.Feature): rec.Feature for rec in gpos.FeatureList.FeatureRecord}
    for feature in features.values():
        indices = []
        for i in feature.LookupListIndex:
            indices.append(i)
            if i in added:
                indices.append(added[i])
        feature.LookupListIndex = indices
        feature.subset_lookups(order)
    gpos.LookupList.subset_lookups(order)


def text_lookups(gpos):
    """Split only direct kern lookups that can be replaced as a unit."""
    if not gpos.FeatureList or getattr(gpos, 'FeatureVariations', None):
        return set()
    nested = {i for lookup in gpos.LookupList.Lookup for i in lookup.collect_lookups()}
    direct = set()
    for rec in gpos.FeatureList.FeatureRecord:
        target = direct if rec.FeatureTag == 'kern' else nested
        target.update(rec.Feature.LookupListIndex)
    return direct - nested


def pack(font):
    """Rewrite only large first-advance lookups in a fully pinned instance."""
    if 'GPOS' not in font or 'fvar' in font:
        return
    gpos = font['GPOS'].table
    if not gpos.LookupList:
        return
    order = font.getReverseGlyphMap()
    lookups = gpos.LookupList.Lookup
    allowed = text_lookups(gpos)
    letters, math, controls = direct_sets(font.getBestCmap() or {})
    added = {}
    for i, lookup in enumerate(list(lookups)):
        parts = [getattr(s, 'ExtSubTable', s) for s in lookup.SubTable]
        if lookup.LookupFlag != 8 or not eligible(parts):
            continue
        matrix = [row for part in parts for row in rows(part)]
        count = sum(len(row.left) * sum(len(row.right[j]) for j, _ in row.pairs) for row in matrix)
        if not count:
            continue
        guards = []
        direct = []
        flags = lookup.LookupFlag
        if count > TEXT_LIMIT and i in allowed:
            # Split the smaller lookups by encoding. For the very large
            # one, keep the full contextual matrix with leading exceptions.
            large = count > PAIR_LIMIT
            groups = (letters, math) if large else (letters | math,)
            other = matrix
            for group in groups:
                simple, other = part_matrix(other, group)
                if simple:
                    direct.extend(sparse_pairs(simple, order))
                    if large and group - controls:
                        guards.append(skip_direct(group - controls, order))
            if direct and other:
                added[i] = len(lookups)
                lookups.append(buildLookup(direct, flags=flags, table='GPOS', extension=True))
            if other:
                context = matrix if guards else other
                tables = guards + list(contextual_pairs(context, order, lookups, flags, controls))
            else:
                tables = direct
        elif count > PAIR_LIMIT:
            tables = contextual_pairs(matrix, order, lookups, flags, controls)
        else:
            tables = sparse_pairs(matrix, order)
        lookups[i] = buildLookup(
            list(tables), flags=lookup.LookupFlag, table='GPOS', extension=True
        )
    gpos.LookupList.LookupCount = len(lookups)
    if added:
        insert_adjacent(gpos, added)
