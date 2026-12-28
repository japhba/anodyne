"""Alphabet selection, contextual fractions, ligatures and Greek length marks."""

from copy import deepcopy
from string import ascii_letters, digits
import unicodedata2 as ud

from fontTools.otlLib.builder import (
    buildAlternateSubstSubtable,
    buildCoverage,
    buildLigatureSubstSubtable,
    buildLookup,
    buildSingleSubstSubtable,
    buildMultipleSubstSubtable,
)
from fontTools.ttLib.tables import otTables as ot

import greekstyles
from heros_anodyne import add_feature


def extend_feature(plan, tag, lookup):
    table = plan.gs
    index = len(table.LookupList.Lookup)
    table.LookupList.Lookup.append(lookup)
    table.LookupList.LookupCount = index + 1
    for fr in table.FeatureList.FeatureRecord:
        if fr.FeatureTag == tag:
            fr.Feature.LookupListIndex.append(index)
            fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)


def ligatures(plan):
    """Offer the seven typographic ligatures without changing default text.

    The encoded ligatures need to split back into capitals under smcp.
    Input containing a compatibility character and the equivalent sequence
    should have identical rhythm. Ewe localizes f before either lookup.
    """
    rules = {}
    capitals = {}
    for c in 'ﬀﬁﬂﬃﬄﬅﬆ':
        text = 'ſt' if c == 'ﬅ' else ud.normalize('NFKD', c)
        n = plan.cmap_name(c)
        rules[tuple(map(plan.cmap_name, text))] = n
        capitals[n] = [plan.small(k) for k in text]
        if plan.italic and text.startswith('f'):
            letters = tuple('f.ss02' if k == 'f' else k for k in text)
            alt = '_'.join(text) + '.ss02'
            rules[letters] = alt
            capitals[alt] = capitals[n]
    if plan.italic:
        capitals['f.ss02'] = [plan.small('f')]
    extend_feature(plan, 'smcp', buildLookup([buildMultipleSubstSubtable(capitals)]))
    add_feature(plan.font, 'dlig', buildLookup([buildLigatureSubstSubtable(rules)]))


def rhotic_schwa(plan):
    """Use the inherited turned-e hook rule for the IPA schwa as well."""
    turned, schwa, hook, rhotic = map(plan.cmap_name, 'ǝə˞ɚ')
    # Preserve the original mark filtering, feature order and script coverage.
    # U+01DD and U+0259 have distinct character codes and uppercase partners.
    lookups = plan.gs.LookupList.Lookup
    for record in plan.gs.FeatureList.FeatureRecord:
        if record.FeatureTag != 'ccmp':
            continue
        for index in record.Feature.LookupListIndex:
            lookup = lookups[index]
            if lookup.LookupType != 4:
                continue
            for sub in lookup.SubTable:
                for rule in sub.ligatures.get(turned, ()):
                    if rule.Component == [hook] and rule.LigGlyph == rhotic:
                        rules = sub.ligatures.setdefault(schwa, [])
                        if not any(r.Component == [hook] for r in rules):
                            rules.append(deepcopy(rule))
                        return
    raise ValueError('Missing source composition for turned e and rhotic hook')


def greek_lengths(plan):
    """Compose the complete Greek length stacks before selecting a hand.

    The first ccmp lookup already handles ligatures without filtering
    marks. Put the longest matches first. A shaper may have composed
    a breve, macron or diaeresis with the letter before running GSUB.
    """
    rules = {}
    for name, text in plan.length_stacks.items():
        for sequence in (text, ud.normalize('NFC', text)):
            names = tuple(map(plan.cmap_name, sequence))
            rules[names] = name
            # MathML adapters start at the selected hand's cmap entry.
            for spec in greekstyles.FEATURES.values():
                hand = spec['style']
                first = plan.greek(sequence[0], hand)
                rules[first, *names[1:]] = name + '.anodyne.grk.' + hand
    if not rules:
        return
    table = plan.gs
    first = next(
        fr.Feature.LookupListIndex[0]
        for fr in table.FeatureList.FeatureRecord
        if fr.FeatureTag == 'ccmp'
    )
    lookup = table.LookupList.Lookup[first]
    if lookup.LookupType != 4 or lookup.LookupFlag:
        raise ValueError('Expected an unfiltered ligature lookup first in ccmp')
    lookup.SubTable.insert(0, buildLigatureSubstSubtable(rules))
    lookup.SubTableCount = len(lookup.SubTable)


def fractions(plan):
    """Change only the figures on either side of a fraction bar.

    The numerator is read backwards from the bar. A forward pass then
    sets the denominator, leaving whole numbers and ordinary / untouched.
    Keep the feature order relative to onum, tnum and the zero variants.
    """
    feature = {
        fr.FeatureTag: fr.Feature.LookupListIndex for fr in plan.gs.FeatureList.FeatureRecord
    }
    rule, numerator, denominator = feature['frac']
    lookups = plan.gs.LookupList.Lookup
    slash = lookups[denominator].SubTable[0].SubstLookupRecord[0].LookupListIndex
    names = plan.font.getReverseGlyphMap()

    def coverage(group):
        return buildCoverage(group, names)

    def context(previous, inputs, following, index):
        chain = ot.ChainContextSubst()
        chain.Format = 3
        chain.BacktrackCoverage = [coverage(previous)]
        chain.BacktrackGlyphCount = 1
        chain.InputCoverage = [coverage(inputs)]
        chain.InputGlyphCount = 1
        chain.LookAheadCoverage = [coverage(following)] if following else []
        chain.LookAheadGlyphCount = len(chain.LookAheadCoverage)
        record = ot.SubstLookupRecord()
        record.SequenceIndex = 0
        record.LookupListIndex = index
        chain.SubstLookupRecord = [record]
        chain.SubstCount = 1
        return buildLookup([chain])

    figures = list(map(plan.cmap_name, digits))
    numerators = [n + '.numr' for n in figures]
    denominators = [n + '.dnom' for n in figures]
    # The former numr -> dnom helper is private to frac. Reuse its
    # lookup index for / -> ⁄ without moving other lookup references.
    lookups[slash] = buildLookup([buildSingleSubstSubtable({'slash': 'fraction'})])
    lookups[rule] = context(figures, ['slash'], figures, slash)
    reverse = ot.ReverseChainSingleSubst()
    reverse.Format = 1
    reverse.Coverage = coverage(figures)
    reverse.BacktrackGlyphCount = 0
    reverse.BacktrackCoverage = []
    reverse.LookAheadGlyphCount = 1
    reverse.LookAheadCoverage = [coverage(['fraction'] + numerators)]
    reverse.GlyphCount = len(figures)
    reverse.Substitute = [n + '.numr' for n in reverse.Coverage.glyphs]
    lookups[numerator] = buildLookup([reverse])
    lookups[denominator] = context(['fraction'] + denominators, figures, [], feature['dnom'][0])


def stylistic_alternates(plan):
    """Expose the character choices to editors with a single salt menu.

    The legacy .salt glyphs include a descending small-cap J. That choice
    is deliberately independent of the text J switch (cv03).
    """
    choices = dict(plan.apart)
    for tag in ('cv03', 'cv04', 'cv06', 'cv07', 'cv08', 'cv09'):
        choices.update(greekstyles.single_mapping(plan.font, tag))
    encoded = set(plan.cmap.values())
    for name in sorted(plan.order):
        if not name.endswith('.salt') or name in encoded:
            continue
        base = name[:-5].replace('_sc', '.sc').replace('_loclNAV', '.loclNAV')
        if base == 'idotaccent.sc':
            base = 'i.loclTRK.sc'
        if base in plan.order:
            choices[base] = name
    alternates = {n: [v] for n, v in choices.items()}
    alternates['Eng'] = ['Eng.alt1', 'Eng.alt2', 'Eng.alt3']
    add_feature(plan.font, 'salt', buildLookup([buildAlternateSubstSubtable(alternates)]))


def latin_decompositions(plan):
    """Expose the stem and marks to the alphabet and positioning lookups."""
    mapping = {}
    for cp, name in sorted(plan.cmap.items()):
        text = ud.normalize('NFD', chr(cp))
        if len(text) < 2 or text[0] not in ascii_letters:
            continue
        if not all(ud.category(mark).startswith('M') for mark in text[1:]):
            continue
        base = plan.cmap_name(text[0])
        if text[0] in 'ij' and any(ud.combining(mark) == 230 for mark in text[1:]):
            base = plan.dot[base]
        marks = [plan.cmap_name(c) for c in text[1:]]
        if all(marks):
            mapping[name] = [base, *marks]
    for ch in 'Ĳĳﬀﬁﬂﬃﬄ':
        if name := plan.cmap_name(ch):
            mapping[name] = [plan.cmap_name(c) for c in ud.normalize('NFKD', ch)]
    return mapping


def latin_hands(plan):
    """Select the same drawings as mathematical Unicode, before ssty.

    A single decomposition lookup serves all seven hands. It only runs
    under these features, so ordinary text retains its fitted composites.
    The original Greek lookups and their script registrations stay intact.
    """
    table = plan.gs
    lookups = table.LookupList.Lookup
    locl = greekstyles.single_mapping(plan.font, 'locl')
    split = latin_decompositions(plan)
    for name in list(split):
        if name in locl:
            # Romanian localization changes cedillas to commas. Keep the
            # target's own decomposition when it already has one.
            split.setdefault(locl[name], split[name])
    # Retain the text cut's language choices. For instance, Latvian ķ
    # takes a detached comma, ģ a turned comma above, and Marshallese
    # ļ a real cedilla. Use the resolved local glyph, including in Italic.
    cedilla = plan.cmap_name('\u0327')
    for name, parts in split.items():
        comp = plan.composites.get(name)
        if parts[1:] == [cedilla] and comp and len(comp.marks) == 1:
            split[name] = [parts[0], comp.marks[0][0]]
    shared = len(lookups)
    lookups.append(buildLookup([buildMultipleSubstSubtable(split)]))
    table.LookupList.LookupCount = len(lookups)
    for tag, spec in greekstyles.FEATURES.items():
        style = spec['style']
        letters = {}
        for ch in ascii_letters:
            target = plan.cmap[greekstyles.latin_codepoint(ch, style)]
            if style == 'chancery':
                target = plan.chancery[target]
            source = plan.cmap_name(ch)
            letters[source] = target
            if ch in 'ij':
                letters[plan.dot[source]] = plan.dot[target]
        if style in ('double-struck', 'monospace'):
            first = ord('𝟘' if style == 'double-struck' else '𝟶')
            for n, ch in enumerate(digits):
                letters[plan.cmap_name(ch)] = plan.cmap[first + n]
        for name in list(letters):
            if name in locl:
                letters[locl[name]] = letters[name]
        for record in table.FeatureList.FeatureRecord:
            if record.FeatureTag == tag:
                record.Feature.LookupListIndex.append(shared)
                # Reuse the name ID included in static fonts and web subsets.
                name_id = record.Feature.FeatureParams.UINameID
                label = spec['name'].replace('Greek ', 'Latin and Greek ')
                plan.font['name'].setName(label, name_id, 3, 1, 0x409)
        extend_feature(plan, tag, buildLookup([buildSingleSubstSubtable(letters)]))


def labels(plan):
    """Name inherited stylistic sets and list all encoded variant inputs."""
    names = plan.font['name']
    labels = {
        'ss01': 'Chancery script',
        'ss06': 'Accents on Greek small capitals',
        'ss07': 'Greek adscript iota',
    }
    descriptions = {
        'cv03': 'Extend J below the baseline, including Ĵ, Ǉ, Ǌ and related letters.',
        'cv04': 'Taper the upper left shoulder of t.',
    }
    for record in plan.gs.FeatureList.FeatureRecord:
        tag = record.FeatureTag
        if tag in labels:
            params = record.Feature.FeatureParams = ot.FeatureParamsStylisticSet()
            params.Version = 0
            params.UINameID = names.addName(labels[tag], platforms=((3, 1, 0x409),))
        if not tag.startswith('cv'):
            continue
        params = record.Feature.FeatureParams
        if tag in descriptions:
            names.setName(descriptions[tag], params.FeatUITooltipTextNameID, 3, 1, 0x409)
        # The sample string can stay short. Character[] describes every
        # input, including accented characters available through the cmap.
        mapping = greekstyles.single_mapping(plan.font, tag)
        if mapping:
            params.Character = sorted(u for u, n in plan.cmap.items() if n in mapping)
            params.CharCount = len(params.Character)


def narrow_accents(plan):
    """Use the fitted narrow marks over a bare mathematical i or j.

    The text dot-removal lookup precedes this one. Adjacent highlighted
    stems such as 𝔦̂𝔦̂ must leave daylight between the two hats, even at
    condensed widths. Keep the original advance of the stem.
    """
    stems = {n for n in plan.math if n in plan.plan and plan.plan[n].char in 'ıȷι'}
    # The ssty lookup may already have selected an optical size when
    # a math shaper applies ccmp. Include those stems in the context.
    stems.update(alt for n in list(stems) for alt in plan.optical.get(n, ()))
    mapping = {}
    for c in '\u0302\u0303\u0304\u0306\u0308\u030c\u030f\u0311':
        target = f'mark.{ord(c):04X}.narrow'
        if target in plan.plan and (source := plan.cmap_name(c)):
            mapping[source] = target
            plan.extra_marks[target] = 'top'
    if not stems or not mapping:
        return
    order = plan.font.getReverseGlyphMap()
    # A second mark must see the fitted form as a valid first mark
    # (for example the acute above the two dots in ḯ).
    for coverage in plan.font['GDEF'].table.MarkGlyphSetsDef.Coverage:
        selected = set(coverage.glyphs)
        selected.update(target for base, target in mapping.items() if base in selected)
        coverage.glyphs = sorted(selected, key=order.__getitem__)

    def following(bases, replacements):
        sub = ot.ReverseChainSingleSubst()
        sub.Format = 1
        sub.Coverage = buildCoverage(replacements, order)
        sub.BacktrackGlyphCount = 1
        sub.BacktrackCoverage = [buildCoverage(bases, order)]
        sub.LookAheadGlyphCount = 0
        sub.LookAheadCoverage = []
        sub.GlyphCount = len(replacements)
        sub.Substitute = [replacements[name] for name in sub.Coverage.glyphs]
        return sub

    # A full-width tilde crowds the horn in Vietnamese ỡ and ữ.
    tilde = plan.cmap_name('\u0303')
    horn = plan.cmap_name('\u031b')
    extend_feature(
        plan,
        'ccmp',
        buildLookup(
            [
                following(stems, mapping),
                following([horn], {tilde: mapping[tilde]}),
            ]
        ),
    )


def install(plan):
    labels(plan)
    narrow_accents(plan)
    rhotic_schwa(plan)
    greek_lengths(plan)
    fractions(plan)
    ligatures(plan)
    add_feature(
        plan.font,
        'hist',
        buildLookup([buildSingleSubstSubtable({plan.cmap_name('Ꞙ'): 'Fstroke.hist'})]),
    )
