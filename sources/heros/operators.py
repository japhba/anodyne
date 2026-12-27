"""Preserve the complete size ladders of the redesigned operators."""

from __future__ import annotations

from copy import deepcopy

import numpy as np

import integrals
from lattice import GRID


def upright_sizes(font):
    """Match ss02 with rtlm, ssty, display size and extensible forms.

    The same straight extenders continue to fit on both kinds of spine.
    Copying from the sloped source also fixes the RTL variants whose display
    records pointed back at a sloped sign in the original construction.
    """
    lookup = font['GSUB'].table
    ids = {
        i
        for record in lookup.FeatureList.FeatureRecord
        if record.FeatureTag == 'ss02'
        for i in record.Feature.LookupListIndex
    }
    if len(ids) != 1:
        raise ValueError('Expected a single upright integrals lookup')
    wrapped = lookup.LookupList.Lookup[ids.pop()].SubTable[0]
    sub = getattr(wrapped, 'ExtSubTable', wrapped)
    sub.mapping.update(integrals.UPRIGHT)

    math = font['MATH'].table
    variants = math.MathVariants
    groups = dict(
        zip(variants.VertGlyphCoverage.glyphs, variants.VertGlyphConstruction, strict=True)
    )
    extended = math.MathGlyphInfo.ExtendedShapeCoverage
    shape = set(extended.glyphs)
    for name, target in integrals.UPRIGHT.items():
        if name in shape:
            shape.add(target)
        if name not in groups:
            continue
        construction = groups[target] = deepcopy(groups[name])
        for record in construction.MathGlyphVariantRecord:
            record.VariantGlyph = integrals.UPRIGHT[record.VariantGlyph]
        assembly = construction.GlyphAssembly
        if assembly:
            assembly.ItalicsCorrection.Value = 0
            assembly.ItalicsCorrection.DeviceTable = None
    order = font.getReverseGlyphMap()
    extended.glyphs = sorted(shape, key=order.__getitem__)
    names = variants.VertGlyphCoverage.glyphs = sorted(groups, key=order.__getitem__)
    variants.VertGlyphConstruction = [groups[n] for n in names]
    variants.VertGlyphCount = len(names)

    # Only the straight part of a radical leg can overlap an extender.
    # The cap is 1069 units long and the thickest roof takes 117.
    for group in variants.VertGlyphConstruction:
        if group.GlyphAssembly:
            for part in group.GlyphAssembly.PartRecords:
                if part.glyph in ('uni221A.t', 'uni221A.rtlm.t'):
                    part.StartConnectorLength = 952
                if part.glyph in ('uni23B7', 'uni23B7.rtlm'):
                    part.EndConnectorLength = 1070
    # A horizontal arrow or rule must be able to repeat in either
    # direction. Both connector lengths can use the full straight shaft.
    for group in variants.HorizGlyphConstruction:
        # Keep the text caron free to fit narrow letters. MATH needs a
        # spacing first size like the other five carons and the wide hat.
        for record in group.MathGlyphVariantRecord:
            if record.VariantGlyph == 'uni030C':
                record.VariantGlyph = 'uni030C.s00'
        if group.GlyphAssembly:
            for part in group.GlyphAssembly.PartRecords:
                if part.glyph == 'arrowleft.x' or (
                    part.PartFlags & 1
                    and part.glyph in ('uni0305.s00', 'uni0332.s00', 'uni0333.s00', 'uni033F.s00')
                ):
                    part.StartConnectorLength = part.EndConnectorLength = part.FullAdvance


def variant_sizes(font, frames):
    """Measure fixed MATH sizes on the new quadratic outlines.

    The stretch dimension has one integer value for the entire design.
    Measure the actual drawing even when the character's advance is zero,
    as it is for the combining arrows above and below a letter.
    """
    mv = font['MATH'].table.MathVariants
    for groups, dimension in (
        (mv.HorizGlyphConstruction, 'span'),
        (mv.VertGlyphConstruction, 'height'),
    ):
        for group in groups:
            for record in group.MathGlyphVariantRecord:
                n = record.VariantGlyph
                extent = getattr(frames[n], dimension)
                if extent[0] <= 0 or np.any(extent != extent[0]):
                    raise ValueError(f'Inconsistent MATH {dimension} across masters for {n}')
                record.AdvanceMeasurement = int(extent[0])


def italic_corrections(records, positions):
    # This is the distance from the lower to the upper limit on the slope,
    # distinct from the shoulder overhang that is appropriate for a letter.
    for n in sorted(integrals.NAMES):
        samples = np.array([integrals.correction(n, m) for m in GRID])
        if samples.any():
            records[n] = positions.math_value(samples)
        else:
            records.pop(n, None)
