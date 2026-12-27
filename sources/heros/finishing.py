"""Build the four-dimensional designs one glyph at a time."""

from __future__ import annotations

from collections import Counter
import gc
import time

from fontTools.ttLib import TTFont
from fontTools.varLib.hvar import add_HVAR

import alphabet
import devanagari
import kerning
import clearance
import placement
import positioning
import relations
import controls
import postscript
from lattice import GRID, Masters, across_grades, shared_width
from metadata import finalize_metrics
from selection import Plan
from variation import add_opsz_axis


def prepare_plan(font, italic):
    # Capture the original three axis tags and glyph order before new
    # names and the optical-size axis become visible to the lazy reader.
    font['gvar']
    add_opsz_axis(font)
    plan = Plan(font, italic)
    plan.relations(relations)
    plan.install()
    if plan.edits.by_name:
        plan.edits.bind(postscript.drawing_names(font.getGlyphOrder()))
    unknown = plan.edits.by_name.keys() - set(font.getGlyphOrder())
    if unknown:
        raise ValueError(f'Edits refer to unknown glyphs: {sorted(unknown)}')
    return plan


def install_drawings(plan, frames, profiles, log, emit=Masters.install):
    """Emit the same master data to the compiler or round-trip verifier."""

    font = plan.font
    uses = Counter(plan.plan.values())
    cache = {}
    kinds = clearance.families(plan) if profiles is not None else {}
    profile_names = (
        {n for n in plan.plan if n in kinds or kerning.proxy(plan, n)}
        if profiles is not None
        else set()
    )
    for n, c in plan.composites.items():
        if profiles is not None and (n in kinds or kerning.proxy(plan, n)):
            profile_names.update(c.names)
    for i, (n, spec) in enumerate(plan.plan.items(), 1):
        m = cache.get(spec)
        if m is None:
            try:
                m = Masters.from_cubics([alphabet.draw(spec, point, plan.italic) for point in GRID])
            except Exception as error:
                raise ValueError(f'Cannot draw {n} ({spec})') from error
            if (
                spec.level
                and not spec.position
                and spec.sloped(plan.italic)
                and spec.style in ('text', 'math-italic', 'math-bolditalic')
            ):
                # Short indices can sit immediately above an upright stem
                # without a kerning lookup. Keep the return of j and χ off it.
                shift = across_grades((-6 - m.coords[:, :, 0].min(axis=1)).clip(min=0))
                m.coords[:, :, 0] += shift[:, None]
                # In a column of figures the hook of 2 and the descenders
                # of oldstyle 3, 4, 5 and 9 move inside a common cell.
                # Paying for the left clearance with extra advance would
                # put each following place in a different column.
                if not spec.tabular_figure:
                    m.width = shared_width(m.width + shift)
            if uses[spec] > 1:
                cache[spec] = m
        uses[spec] -= 1
        if not uses[spec]:
            cache.pop(spec, None)
        m = plan.edits.apply(n, m)
        emit(m, font, n)
        frames[n] = placement.Frame.measure(m, spec, plan.italic)
        if n in profile_names:
            profiles[n] = kerning.profile(m)
        if i % 1000 == 0:
            log(f'Drawn {i}/{len(plan.plan)}')
    for n, comp in plan.composites.items():
        m, frames[n] = placement.position(comp, frames, plan.plan)
        if n in plan.edits.by_name:
            m = plan.edits.apply(n, m, comp.names)
            frames[n] = placement.component_frame(m, [frames[c] for c in comp.names])
        emit(m, font, n, comp.names)
        if profiles is not None and (n in kinds or kerning.proxy(plan, n)):
            profiles[n] = kerning.combined(comp, m, profiles, frames)
    log(f'Drawn {len(plan.plan)} base forms and fitted {len(plan.composites)} composites')


def install_layout(plan, frames, profiles, log):
    positions = positioning.Positions(plan.font)
    positioning.gpos(plan, frames, positions)
    devanagari.position(plan, positions)
    positioning.math(plan, frames, positions)
    count = kerning.install(plan, profiles, positions, frames)
    positions.install()
    log(f'Variable mark and math attachment, {count} kern class pairs')


def run(font_path, out_path, italic, log=print):
    start = time.monotonic()

    def report(text):
        log(f'  {text} ({time.monotonic() - start:.0f}s)')

    with TTFont(font_path, recalcTimestamp=False) as font:
        plan = prepare_plan(font, italic)
        report(
            f'{"Italic" if italic else "Roman"} · {len(font.getGlyphOrder())} glyphs · {len(GRID)} locations'
        )
        frames = {}
        profiles = {}
        install_drawings(plan, frames, profiles, report)
        native = devanagari.install(plan, frames)
        spaces = controls.install_spaces(plan, frames)
        remaining = set(font.getGlyphOrder()) - frames.keys() - spaces
        if remaining:
            raise ValueError(f'Unresolved glyphs in {font_path}: {sorted(remaining)}')
        report(f'Fitted {native} Devanagari forms and {len(spaces)} spacing characters')
        install_layout(plan, frames, profiles, report)
        # Interpolation inside each cell is multilinear, so no coordinate
        # exceeds all corners. Keep the original bounds of tall constructions.
        clip = (
            min(float(f.y0.min()) for f in frames.values()) - 2,
            max(float(f.y1.max()) for f in frames.values()) + 2,
        )
        del profiles, frames
        gc.collect()
        add_HVAR(font)
        finalize_metrics(font, clip_bounds=clip)
        postscript.install(font)
        report('Updated metrics')
        font.save(out_path)
        report(f'Saved {out_path}')
