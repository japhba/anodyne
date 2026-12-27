"""Variable text kerning, with optical classes for each side of a letter.

Start from the four Heros reference tables for the slant. Interpolate the
class values with weight and width. A cheap outline profile prevents, for
example, an accented lowercase from inheriting the full T-o pair. Leave
grade out of the result, even if a heavy grade needs more clearance.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from string import ascii_letters

import numpy as np
from alphabet import PEN_STYLES
from fontTools.otlLib.builder import (
    buildCoverage,
    buildLookup,
    buildPairPosClassesSubtable,
    buildPairPosGlyphsSubtable,
    buildValue,
)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from lattice import GRID, across_grades, contour_samples
from proportions import SHARED
from roundhand import WORD_PAIRS, extra_left, scale_kern, word_kern

ROOT = Path(__file__).parent / 'texgyreheros'
SIGNS = '.,:;!?¡¿-–—/‘’“”„‹›«»()' + "'" + '"'
PROXY = {
    'Æ': 'AE',
    'æ': 'ae',
    'Œ': 'OE',
    'œ': 'oe',
    'Ø': 'OO',
    'ø': 'oo',
    'Ð': 'DD',
    'ð': 'oo',
    'Đ': 'DD',
    'đ': 'dd',
    'Š': 'SS',
    'Ŋ': 'HJ',
    'ŋ': 'nj',
    'Þ': 'HP',
    'þ': 'bo',
    'ẞ': 'HB',
    'ß': 'hs',
    'ı': 'ii',
    'ȷ': 'jj',
    'ſ': 'fh',
    'Γ': 'FT',
    'Δ': 'AA',
    'Θ': 'OO',
    'Λ': 'AA',
    'Ξ': 'EE',
    'Π': 'HH',
    'Σ': 'EZ',
    'Φ': 'OO',
    'Ψ': 'YY',
    'Ω': 'OO',
    'α': 'on',
    'β': 'ho',
    'γ': 'vv',
    'δ': 'oo',
    'ε': 'oe',
    'ζ': 'oc',
    'η': 'nn',
    'θ': 'oo',
    'ι': 'in',
    'κ': 'nk',
    'λ': 'vv',
    'μ': 'un',
    'ν': 'vv',
    'ξ': 'oc',
    'π': 'nn',
    'ρ': 'oo',
    'σ': 'ov',
    'ς': 'oc',
    'τ': 'vn',
    'υ': 'uu',
    'φ': 'oo',
    'χ': 'xx',
    'ψ': 'uu',
    'ω': 'oo',
    'ϱ': 'oo',
    'Б': 'EB',
    'Г': 'FT',
    'Ґ': 'FT',
    'Ғ': 'FT',
    'Д': 'AH',
    'Ж': 'XK',
    'З': 'SB',
    'И': 'HH',
    'Л': 'AH',
    'П': 'HH',
    'У': 'YY',
    'Ф': 'OO',
    'Ц': 'HH',
    'Ч': 'UH',
    'Ш': 'HH',
    'Щ': 'HH',
    'Ъ': 'TB',
    'Ы': 'HH',
    'Ь': 'HB',
    'Э': 'JO',
    'Ю': 'HO',
    'Я': 'OH',
    'Ђ': 'TH',
    'Ћ': 'TH',
    'Є': 'OC',
    'Љ': 'AB',
    'Њ': 'HB',
    'Џ': 'HH',
    'Қ': 'KK',
    'Ң': 'HH',
    'Ү': 'YY',
    'Ә': 'OO',
    'Ө': 'OO',
    'б': 'oo',
    'в': 'no',
    'г': 'nv',
    'д': 'vn',
    'ж': 'xk',
    'з': 'so',
    'и': 'nn',
    'к': 'nk',
    'л': 'vn',
    'м': 'nn',
    'н': 'nn',
    'п': 'nn',
    'т': 'vv',
    'ф': 'oo',
    'ц': 'nn',
    'ч': 'un',
    'ш': 'nn',
    'щ': 'nn',
    'ъ': 'vo',
    'ы': 'nn',
    'ь': 'no',
    'э': 'oo',
    'ю': 'no',
    'я': 'on',
    'ґ': 'nv',
    'ә': 'oo',
    'ө': 'oo',
    'є': 'oc',
    'љ': 'vo',
    'њ': 'no',
    'ҕ': 'no',
    'қ': 'nk',
    'ң': 'nn',
    'ү': 'vv',
    'ј': 'jj',
    'Ѳ': 'OO',
    'ѳ': 'oo',
    'Ĳ': 'IJ',
    'ĳ': 'ij',
    'ﬀ': 'ff',
    'ﬁ': 'fi',
    'ﬂ': 'fl',
    'ﬃ': 'fi',
    'ﬄ': 'fl',
}
# The two letters in each key are the right and left optical neighbours.
ADDITIONAL = {
    'Ve': -54,
    'Vs': -43,
    'Fa': -31,
    'Ke': -26,
    'Ko': -27,
    'Ku': -14,
    'Yo': -86,
    'Te': -84,
    'Ta': -84,
    'To': -90,
    'Tu': -70,
    'Tr': -58,
    'Ty': -81,
    'Wa': -33,
    'Ye': -81,
    'Ya': -79,
    'Yu': -64,
    'XA': -9,
    'KO': -28,
    'XO': -23,
    'T.': -74,
    'V.': -73,
    'P.': -91,
    'F.': -76,
    'Y.': -93,
    'r.': -56,
}
IDS = np.array([i for i, (_, _, g, _) in enumerate(GRID) if g == 0])
BACK = np.repeat(np.arange(len(IDS)).reshape(4, 2, 1, 3), 3, axis=2).reshape(-1)
BIN = 19
LOW = -22
COUNT = 88
HEIGHT = np.arange(COUNT)
NONE = 4000.0


def profile(m):
    """Minimum bearing in horizontal strips, enveloping all three grades.

    Quadratics use the implied on-curve point between two controls. Linear
    samples on long diagonals are just as important as samples on curves.
    """
    data = contour_samples(m)
    side = np.full((2, len(IDS), COUNT), NONE, dtype=np.float32)
    idx = np.clip(np.rint(data[:, :, 1] / BIN).astype(np.int32) - LOW, 0, COUNT - 1)
    ix = (BACK[:, None], idx)
    np.minimum.at(side[0], ix, data[:, :, 0])
    np.minimum.at(side[1], ix, m.width[:, None] - data[:, :, 0])
    return np.rint(side).astype(np.int16)


def combined(comp, m, profiles, frames):
    out = np.full((2, len(IDS), COUNT), NONE, dtype=np.int16)
    for i, name in enumerate(comp.names):
        p = profiles.get(name)
        if p is None:
            continue
        for index in (IDS, IDS + 3, IDS + 6):
            # Anchors move with grade even if the advance stays put.
            x, y = m.coords[index, i].T
            right = m.width[index] - frames[name].width[index].astype(np.int16) - x
            bins = np.rint(y / BIN).astype(np.int16)
            ix = np.clip(HEIGHT[None, :] - bins[:, None], 0, COUNT - 1)
            target = np.take_along_axis(p, ix[None, :, :], axis=-1)
            target[0] += x[:, None]
            target[1] += right[:, None]
            out = np.minimum(out, target)
    return out


# Upper bars leave a large rectangle of white over short lowercase letters.
# These letters need their own classes. For example, an o-shaped side can
# be as low as α or have the tall projecting top of ξ.
LOW_GREEK = 'αγεηικμνοπρσςτυφχψω'
LOW_CYRILLIC = 'авгдежзиклмнопрстуфхцчшщъыьэюяє'
BARRED = {
    'Γ': 'gamma',
    'Г': 'gamma',
    'Ґ': 'gamma',
    'Τ': 'tau',
    'Т': 'tau',
    'Υ': 'upsilon',
    'У': 'u-cyrillic',
    'Ү': 'upsilon',
}
UNDER_BAR = {'gamma': (176, 115), 'tau': (94, 79), 'upsilon': (58, 56), 'u-cyrillic': (58, 56)}


def under_bar_models():
    scale = np.array(
        [
            {100: 1.04, 400: 1.0, 705: 0.883, 900: 0.78}[w]
            * {6: 0.86, 14: 1.0, 72: 1.073}[o]
            * (1 if d == 100 else 0.81)
            for w, d, g, o in (GRID[i] for i in IDS)
        ]
    )
    return {
        (side, mark): -scale * v
        for side, targets in UNDER_BAR.items()
        for mark, v in zip(('low', 'tonos'), targets)
    }


def proxy(plan, n):
    comp = plan.composites.get(n)
    spec = plan.plan[comp.base if comp else n]
    if (
        spec.level
        or spec.position
        or spec.style not in ('text', 'smallcaps', 'punctuation', 'slavonic')
    ):
        return None
    c = spec.char
    if c in '⅁⅂⅃⅄Ⅎⅎ':
        # The uprights and overhangs change sides under a half turn.
        return None
    if c in PROXY:
        key = PROXY[c]
    else:
        c = SHARED.get(c, c)
        if c in PROXY:
            key = PROXY[c]
        elif c in ascii_letters + SIGNS:
            key = c + c
        else:
            return None
    small = spec.style == 'smallcaps' or spec.variant == 'smallcaps'
    left = right = 'small' if small else ''
    if comp:
        for _, kind in comp.marks:
            if kind == 'above' and c.islower() and not small:
                left = right = 'accent'
            elif kind == 'left':
                left = 'pre'
            elif kind in ('adscript', 'post', 'horn'):
                right = 'post'
    # Keep the original pair when an unrelated shape uses its optical
    # class. For example, the top stroke of ξ needs more room than o.
    if spec.char in BARRED:
        right = right or BARRED[spec.char]
    if spec.char in LOW_GREEK or spec.char in LOW_CYRILLIC:
        if not comp:
            # The overbars on Serbian г, п, т come much closer to the
            # preceding capital than the bare letters. A central stem
            # (ψ, ф) has quite different clearance again.
            if spec.variant == 'serbian' and spec.char in 'гпт':
                left = left or 'overbar'
            elif spec.char in 'ψф':
                left = left or 'central'
            else:
                left = left or 'low'
        elif (
            not small
            and spec.char in 'αεηουω'
            and len(comp.marks) == 1
            and comp.marks[0] == ('acutecomb', 'above')
        ):
            left = 'tonos'
    if c == 'У':
        left = left or 'cyrillic'
        right = right or 'cyrillic'
    if c in 'ovOYLTFAҮ':
        left = left or 'plain'
        right = right or 'plain'
    return ((key[0], left), (key[1], right))


def reference(italic, narrow, bold):
    mode = ('bold' if bold else '') + ('italic' if italic else '') or 'regular'
    fname = 'texgyreheros' + ('cn' if narrow else '') + '-' + mode + '.otf'
    with TTFont(ROOT / fname) as font:
        plain = {
            n: chr(u) for u, n in font.getBestCmap().items() if chr(u) in ascii_letters + SIGNS
        }
        gpos = font['GPOS'].table
        ids = {
            i
            for f in gpos.FeatureList.FeatureRecord
            if f.FeatureTag == 'kern'
            for i in f.Feature.LookupListIndex
        }
        pairs = {}
        for i in sorted(ids):
            for sub in gpos.LookupList.Lookup[i].SubTable:
                if sub.Format != 1:
                    continue
                for first, ps in zip(sub.Coverage.glyphs, sub.PairSet):
                    if first not in plain:
                        continue
                    for r in ps.PairValueRecord:
                        if r.SecondGlyph in plain and r.Value1 is not None:
                            pairs[plain[first] + plain[r.SecondGlyph]] = r.Value1.XAdvance
        for key, v in ADDITIONAL.items():
            pairs.setdefault(key, round(v * (0.81 if narrow else 1) * (0.883 if bold else 1)))
        return pairs


def models(italic):
    refs = {(b, d): reference(italic, d == 62.5, b) for b in (False, True) for d in (100, 62.5)}
    pairs = {}
    for pair in sorted(set().union(*refs.values())):
        values = []
        for i in IDS:
            w, d, _g, o = GRID[i]
            b = w >= 705
            scale = {100: 1.04, 400: 1, 705: 1, 900: 0.904}[w] * {6: 0.86, 14: 1, 72: 1.073}[o]
            values.append(scale * refs[b, d].get(pair, 0))
        pairs[pair] = np.array(values)
    return pairs


def drop_old(font, replaced):
    """Keep the original exceptions and classes of unaffected scripts."""
    gpos = font['GPOS'].table
    indexes = {
        i
        for f in gpos.FeatureList.FeatureRecord
        if f.FeatureTag == 'kern'
        for i in f.Feature.LookupListIndex
    }
    for i in sorted(indexes):
        lookup = gpos.LookupList.Lookup[i]
        for wrapper in lookup.SubTable:
            s = getattr(wrapper, 'ExtSubTable', wrapper)
            if s.LookupType != 2:
                continue
            if s.Format == 1:
                names = []
                keep = []
                for first, pairs in zip(s.Coverage.glyphs, s.PairSet):
                    if first in replaced:
                        continue
                    pairs.PairValueRecord = [
                        r for r in pairs.PairValueRecord if r.SecondGlyph not in replaced
                    ]
                    pairs.PairValueCount = len(pairs.PairValueRecord)
                    if pairs.PairValueCount:
                        names.append(first)
                        keep.append(pairs)
                s.Coverage.glyphs = names
                s.PairSet = keep
                s.PairSetCount = len(keep)
            elif s.Format == 2:
                s.Coverage.glyphs = [n for n in s.Coverage.glyphs if n not in replaced]
                for attr in ('ClassDef1', 'ClassDef2'):
                    d = getattr(s, attr)
                    d.classDefs = {n: v for n, v in d.classDefs.items() if n not in replaced}
                # Drop empty rows and columns too. Class 0 is the implicit
                # complement and remains at index 0.
                for axis, classes in enumerate((s.ClassDef1, s.ClassDef2)):
                    live = sorted(set(classes.classDefs.values()) | {0})
                    index = {v: i for i, v in enumerate(live)}
                    classes.classDefs = {n: index[v] for n, v in classes.classDefs.items()}
                    if axis == 0:
                        s.Class1Record = [s.Class1Record[k] for k in live]
                        s.Class1Count = len(live)
                    else:
                        for row in s.Class1Record:
                            row.Class2Record = [row.Class2Record[k] for k in live]
                        s.Class2Count = len(live)


def pair_value(positions, samples):
    amount, dev = positions.value(samples)
    attrs = {'XAdvance': amount}
    if dev:
        attrs['XAdvDevice'] = dev
    return buildValue(attrs), None


def pen_pairs(plan, positions):
    # A descending swash has to clear a tall upright neighbour. The
    # preceding letter in the same inclined hand already clears the stroke.
    # Return the extra bearing only within a run of that hand.
    groups = defaultdict(list)
    allowances = defaultdict(list)
    for n in sorted(plan.plan.keys() | plan.composites.keys()):
        comp = plan.composites.get(n)
        spec = plan.plan[comp.base if comp else n]
        if spec.style not in PEN_STYLES or spec.position:
            continue
        key = spec.style, spec.level
        groups[key].append(n)
        if comp and any(kind == 'left' for _, kind in comp.marks):
            continue
        extra = tuple(extra_left(spec.char, spec.style, m, spec.level) for m in GRID)
        if any(extra):
            allowances[key, extra].append(n)
    pairs = {}
    for (key, extra), names in allowances.items():
        pairs[tuple(groups[key]), tuple(names)] = pair_value(positions, -np.array(extra))
    return pairs


PEN_FENCES = (']⌉⌋}', ')⟩', '[⌈⌊⟦', '({', '|‖', '!', '′″‴‵‶‷⁗', '+−×÷=≠<≤±', '⟧', '>≥∓', ';:')


def fence_pairs(plan, frames, positions):
    # Outside TeX or MathML a shaper cannot rely on the MATH italic
    # correction. Give a projecting flourish clearance before tall fences
    # and primes, and keep lower-case forms tucked beneath the upper turn.
    groups = defaultdict(list)
    columns = [tuple(n for c in col if (n := plan.cmap_name(c))) for col in PEN_FENCES]
    for n in sorted(plan.plan.keys() | plan.composites.keys()):
        comp = plan.composites.get(n)
        spec = plan.plan[comp.base if comp else n]
        if spec.style not in PEN_STYLES or spec.position or n not in frames:
            continue
        f = frames[n]
        excess = across_grades(np.maximum(0, f.x1 - f.width))
        broad = spec.style == 'chancery'
        high = across_grades(f.y1) >= 590
        shifts = [
            np.where(high, excess + 12, 0),
            np.where(high, excess, 0),
            np.maximum(0, excess - 28),
            np.minimum(excess, 18 if broad else 94),
            np.maximum(0, excess - 65),
            np.maximum(0, excess - 37),
            excess + 32,
            np.minimum(excess, 30 if broad else 75),
            excess + 12,
            np.minimum(excess, 56 if broad else 140),
            np.minimum(excess, 68),
        ]
        # Quantize upward to a four-unit grid for reuse across identical
        # shapes. All horizontal text adjustments remain grade independent.
        values = tuple(tuple((4 * np.ceil(row / 4)).astype(np.int16)) for row in shifts)
        groups[values].append(n)
    pairs = {}
    for values, group in groups.items():
        for names, samples in zip(columns, values):
            if names and any(samples):
                pairs[tuple(group), names] = pair_value(positions, samples)
    scripts = tuple(n for group in groups.values() for n in group)
    for chars, gap in (('=≠<≤≥±∓', 48), ('×,;', 26)):
        names = tuple(n for c in chars if (n := plan.cmap_name(c)))
        if names and scripts:
            pairs[names, scripts] = pair_value(positions, [gap] * len(GRID))
    return pairs


# Bare double-struck letters have generous optical bearings for identifiers.
# In names such as Γραφή and Topology tuck low forms underneath a projecting
# bar. Keep the accent-bearing composites out of those classes.
BOARD_PAIRS = (
    ('AΑΛΔ', 'VW', 107),
    ('AΑΛΔ', 'YΥ', 125),
    ('AΑΛΔ', 'TΤ', 74),
    ('VW', 'AΑΛΔ', 112),
    ('VW', 'acegoqαεοσϲϵ', 51),
    ('YΥ', 'AΑΛΔ', 125),
    ('YΥ', 'acegoqαεοσϲϵ', 116),
    ('YΥ', 'mnprsuvwxyzγηικμνπρτυφχω', 66),
    ('TΤ', 'AΑΛΔ', 100),
    ('TΤ', 'acegoqαεοσϲϵ', 124),
    ('TΤ', 'mnprsuvwxyzγηικμνπρτυφχω', 116),
    ('L', 'VW', 95),
    ('L', 'YΥ', 112),
    ('L', 'TΤ', 84),
    ('PΡ', 'AΑΛΔ', 82),
    ('Γ', 'AΑΛΔ', 123),
    ('Γ', 'acegoqαεοσϲϵ', 240),
    ('Γ', 'mnprsuvwxyzγηικμνπρτυφχω', 222),
    ('FϜ', 'AΑΛΔ', 77),
)


def pen_words(plan, positions):
    # Fit the slanted capitals to the following stroke. These classes
    # are specific to the three hands, including their Greek counterparts.
    alphabets = defaultdict(lambda: defaultdict(list))
    for n, s in sorted(plan.plan.items()):
        if (s.style in PEN_STYLES or s.style == 'double-struck') and not s.position:
            alphabets[s.style, s.level][s.char].append(n)
    pairs = {}
    for (style, level), letters in alphabets.items():
        rows = (
            BOARD_PAIRS
            if style == 'double-struck'
            else ((left, right, None) for left, right in WORD_PAIRS)
        )
        for left, right, amount in rows:
            a = tuple(n for c in left for n in letters[c])
            b = tuple(n for c in right for n in letters[c])
            if not (a and b):
                continue
            if amount is None:
                values = [word_kern(left[0], right[0], style, m, level) for m in GRID]
            else:
                values = [scale_kern(amount, m, level) for m in GRID]
            if any(values):
                pairs[a, b] = pair_value(positions, values)
    return pairs


def add_lookup(font, lookup, active=True):
    """Return a lookup index. Referenced lookups are only run in context."""
    gpos = font['GPOS'].table
    index = len(gpos.LookupList.Lookup)
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = index + 1
    if active:
        for record in gpos.FeatureList.FeatureRecord:
            if record.FeatureTag == 'kern':
                record.Feature.LookupListIndex.append(index)
                record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    return index


def class_lookup(font, pairs, active=True):
    if not pairs:
        return
    order = font.getReverseGlyphMap()
    parts = []
    keys = sorted({k[0] for k in pairs})
    count = len({v for _, v in pairs})
    block = max(6, min(32, 5600 // max(count, 1)))
    for i in range(0, len(keys), block):
        rows = set(keys[i : i + block])
        part = {k: v for k, v in pairs.items() if k[0] in rows}
        parts.append(buildPairPosClassesSubtable(part, order))
    return add_lookup(font, buildLookup(parts, flags=8), active)


def direct_lookup(font, pairs):
    """The corrections are sparse. Keep each row in one PairPos subtable."""
    if not pairs:
        return
    order = font.getReverseGlyphMap()
    rows = defaultdict(dict)
    for (a, b), values in pairs.items():
        rows[a][a, b] = values
    part, parts = {}, []
    for name in sorted(rows):
        if part and len(part) + len(rows[name]) > 3000:
            parts.append(buildPairPosGlyphsSubtable(part, order))
            part = {}
        part.update(rows[name])
    parts.append(buildPairPosGlyphsSubtable(part, order))
    add_lookup(font, buildLookup(parts, flags=8, table='GPOS', extension=True))


def chain(font, inputs, following, index, at=0):
    """Apply a nested adjustment when the following marks really are present."""
    order = font.getReverseGlyphMap()
    sub = ot.ChainContextPos()
    sub.Format = 3
    sub.BacktrackCoverage = []
    sub.InputCoverage = [buildCoverage(names, order) for names in inputs]
    sub.LookAheadCoverage = [buildCoverage(names, order) for names in following]
    sub.BacktrackGlyphCount = 0
    sub.InputGlyphCount = len(inputs)
    sub.LookAheadGlyphCount = len(following)
    rec = ot.PosLookupRecord()
    rec.SequenceIndex = at
    rec.LookupListIndex = index
    sub.PosLookupRecord = [rec]
    sub.PosCount = 1
    return sub


def vietnamese_pairs(plan, positions):
    """Refine the acute over a circumflex after a capital T.

    At the darkest grade the lower left point of the circumflex comes
    close to the right corner of the bar. The two corners can land in
    different profile strips. Fit just those three vowels by eye at the
    optical masters, preserving both the bare vowel and the single acute.
    """
    pairs = {}
    for letter in 'ấếố':
        base = plan.cmap_name(letter)
        names = tuple(n for n in (base, base + '.flat') if n in plan.composites)
        amounts = []
        for weight, width, _, optical in GRID:
            narrow = width < 100
            extra = 0
            if weight == 400:
                if letter == 'ố':
                    extra = {6: 12, 14: 4, 72: 3}[optical]
                elif letter == 'ế' and optical == 6:
                    extra = 6
            elif weight >= 705:
                if letter == 'ấ' and plan.italic:
                    extra = {6: 4, 14: 14, 72: 6}[optical] if narrow else 6
                elif letter == 'ế' or (letter == 'ố' and narrow):
                    extra = 8 if narrow else 4
                elif letter == 'ấ' and narrow:
                    extra = 4
                if weight == 900:
                    extra = max(4, extra // 2) if extra else 0
            amounts.append(extra)
        pairs[(plan.cmap_name('T'),), names] = pair_value(positions, amounts)
    return pairs


def stressed_pairs(plan, frames, positions, ordinary):
    """Leave room above a short vowel carrying a separate stress mark.

    In Город the first bowl fits under the bar. In Го́род the shaper
    can leave an acute as a separate glyph after о. The ordinary pair
    must give back just enough space for its leftmost edge. Precomposed
    accents already have their own fit and never take this lookup.
    """
    from positioning import top, mark_coords

    font = plan.font
    rules = []
    count = 0
    # Keep the diagonal accent directions apart. The grave typically
    # reaches farther left. Double grave and inverted breve run wide.
    for accents in (
        '\u0301',
        '\u0300',
        '\u0304\u0306\u030f\u0311',
        '\u0302\u0303\u0307\u0308\u030c\u0313\u0314\u0342',
    ):
        names = [
            n
            for n, s in plan.plan.items()
            if s.style == 'mark'
            and len(s.char) == 1
            and s.char in accents
            and not s.level
            and s.variant in ('', 'cap', 'narrow')
        ]
        if not names:
            continue
        projection = np.maximum.reduce(
            [
                np.rint(mark_coords(frames[n], 'top', plan.plan[n].char)[0]) - frames[n].x0
                for n in names
            ]
        )
        adjust = {}
        for (left, right), kern in ordinary.items():
            edge = np.maximum.reduce([frames[n].x1 - frames[n].width for n in left])
            for n in right:
                available = np.rint(top(frames[n])) - projection - edge + kern
                give = 4 * np.ceil(np.maximum(0, across_grades(27 - available)) / 4)
                if give.any():
                    adjust[left, (n,)] = pair_value(positions, give)
        if adjust:
            index = class_lookup(font, adjust, False)
            groups = [{n for pair in adjust for n in pair[k]} for k in range(2)]
            rules.append(chain(font, groups, [names], index))
            count += len(adjust)
    if rules:
        # The parent must see the following combining mark, even though
        # the nested pair lookup sees just the two bases.
        add_lookup(font, buildLookup(rules, flags=0))
    return count


def install(plan, profiles, positions, frames):
    font = plan.font
    drop_old(font, plan.plan.keys() | plan.composites.keys())
    groups = [defaultdict(list), defaultdict(list)]
    for n in sorted(profiles):
        if pair := proxy(plan, n):
            for j in (0, 1):
                groups[j][pair[j]].append(n)
    reference_pairs = models(plan.italic)
    overhangs = under_bar_models()
    left, right = groups
    sides = [
        {key: np.minimum.reduce([profiles[n][i] for n in ns]) for key, ns in group.items()}
        for i, group in enumerate(groups)
    ]
    pairs = {}
    ordinary = {}
    for k1, n1 in right.items():
        a, side1 = k1
        if side1 == 'post':
            continue
        edge = sides[1][k1]
        for k2, n2 in left.items():
            b, side2 = k2
            key = a + b
            target = overhangs.get((side1, 'low' if side2 in ('central', 'overbar') else side2))
            if side2 == 'pre' or (target is None and key not in reference_pairs):
                continue
            values = reference_pairs.get(key, 0)
            if target is not None:
                values = np.minimum(values, target)
            if side1 == 'small' or side2 == 'small':
                values = values * (0.78 if side1 == side2 else 0.61)
            fit = edge
            if target is not None and side1 in ('gamma', 'tau'):
                # Check the underside of the bar against the strip below
                # as well as its own. This protects the tips of ν and у.
                fit = edge.copy()
                fit[:, :-1] = np.minimum(edge[:, :-1], edge[:, 1:])
            gap = np.min(fit + sides[0][k2], axis=1)
            # Pairs at a high grade must have a slit of white. Where
            # overhangs overlap vertically this also helps italic setting.
            minimum = 36 if 'small' in (side1, side2) and key in ('AY', 'YA', 'AT', 'TA') else 19
            # This fit limits negative kerning. A second lookup below
            # supplies extra space to overhanging glyphs of either slant.
            safe = np.maximum(values, np.minimum(0, minimum - gap))
            result = np.rint(safe).astype(np.int16)
            if not result.any():
                continue
            group = tuple(n1), tuple(n2)
            pairs[group] = pair_value(positions, result[BACK])
            if target is not None and side2 in ('low', 'overbar', 'central'):
                ordinary[group] = result[BACK]
    pairs.update(pen_pairs(plan, positions))
    class_lookup(font, pairs)
    fences = fence_pairs(plan, frames, positions)
    class_lookup(font, fences)
    words = pen_words(plan, positions)
    class_lookup(font, words)
    import clearance

    kinds = clearance.families(plan)
    count = len(pairs) + len(fences) + len(words)
    peaks = vietnamese_pairs(plan, positions)
    class_lookup(font, peaks)
    count += len(peaks)
    count += stressed_pairs(plan, frames, positions, ordinary)
    for mixed in (False, True):
        adjustments = clearance.pairs(profiles, kinds, positions, mixed)
        class_lookup(font, adjustments)
        count += len(adjustments)
    printed = clearance.sign_adjustments(plan, profiles, kinds, positions)
    direct_lookup(font, printed)
    return count + len(printed)
