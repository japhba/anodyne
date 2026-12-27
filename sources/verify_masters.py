#!/usr/bin/env python3
"""Compare every source master with the drawings recovered from the exported TTF.

The comparison goes through the same quadratic master reader as the UFO
editor. It decodes gvar including inferred points. A separate HarfBuzz pass
checks every HVAR advance at the corresponding user coordinates.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
import numpy as np
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources/heros'))

import build
import controls
import devanagari
import finishing
from drawings import checksum
from editing import style_name
from lattice import GRID, Masters
from postscript import production_name
from review import GRID as USER_GRID, AXES


def compare(written, name, original, components=()):
    """Return the fields that differ. Ignore compression and overlap flags."""
    glyph = written['glyf'][name]
    actual = Masters.from_font(written, name)
    written['gvar'].variations.pop(name, None)
    failures = []
    if components:
        if not glyph.isComposite() or tuple(components) != tuple(
            glyph.getComponentNames(written['glyf'])
        ):
            failures.append('component names or order')
        elif any(hasattr(c, 'transform') for c in glyph.components):
            failures.append('component transform')
    else:
        if glyph.isComposite() or original.ends != actual.ends:
            failures.append('contour ends')
        if bytes(x & 1 for x in original.flags) != bytes(x & 1 for x in actual.flags):
            failures.append('point types')
    if not np.array_equal(original.width, actual.width):
        failures.append('advance')
    if original.coords.shape != actual.coords.shape:
        failures.append('point count')
    elif not np.array_equal(original.coords, actual.coords):
        first = int(np.flatnonzero(np.any(original.coords != actual.coords, axis=(1, 2)))[0])
        failures.append(f'coordinates at {GRID[first]}')
    return failures


def verify(raw, output, italic, log=print):
    counts = Counter()
    mismatches = {}
    checked = set()
    with TTFont(output, lazy=True) as written, TTFont(raw, recalcTimestamp=False) as source:
        plan = finishing.prepare_plan(source, italic)
        order = written.getGlyphOrder()
        gids = written.getReverseGlyphMap()
        if list(map(production_name, source.getGlyphOrder())) != order:
            raise ValueError(f'The glyph order in {output} does not match the drawing sources')
        cmap = {u: production_name(n) for u, n in source.getBestCmap().items()}
        if cmap != written.getBestCmap():
            raise ValueError(f'The character map in {output} does not match the drawing sources')
        widths = np.zeros((len(GRID), len(order)), dtype=np.int32)

        def inspect(master, _font, name, children=()):
            target = production_name(name)
            if target in checked:
                raise ValueError(f'Drawing visited twice for {name}')
            checked.add(target)
            spec = plan.plan.get(name)
            if spec:
                group = spec.style
            elif name in plan.composites:
                group = 'composites'
            else:
                group = 'devanagari' if devanagari.belongs(name) else 'spaces'
            counts[group] += 1
            widths[:, gids[target]] = master.width
            parts = tuple(map(production_name, children))
            if issues := compare(written, target, master, parts):
                mismatches[target] = issues

        frames = {}
        finishing.install_drawings(plan, frames, None, log, emit=inspect)
        devanagari.install(plan, frames, emit=inspect)
        controls.install_spaces(plan, frames, emit=inspect)
        if missing := set(order) - checked:
            raise ValueError(f'Unexamined glyphs in {output} {sorted(missing)}')

    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(output))))
    for index, location in enumerate(USER_GRID):
        font.set_variations(dict(zip(AXES, location, strict=True)))
        advances = np.fromiter(
            map(font.get_glyph_h_advance, range(len(order))), dtype=np.int32, count=len(order)
        )
        for gid in np.flatnonzero(advances != widths[index]):
            reasons = mismatches.setdefault(order[gid], [])
            if not any(r.startswith('HVAR') for r in reasons):
                reasons.append(f'HVAR at {location} {advances[gid]} vs {widths[index, gid]}')
    return dict(
        style=style_name(italic),
        font=output.name,
        sha256=checksum(output),
        glyphs=len(checked),
        masters=len(GRID),
        checks=len(checked) * len(GRID),
        groups=dict(sorted(counts.items())),
        differences=mismatches,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled', type=Path, default=ROOT / 'build/compiled')
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--style', choices=('Roman', 'Italic'))
    parser.add_argument('--out', type=Path, default=ROOT / 'build/review')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    failed = False
    for italic in (False, True):
        style = style_name(italic)
        if args.style and args.style != style:
            continue
        path = args.fonts / 'variable' / build.VF[italic]

        def log(msg):
            print(f'{style} · {msg}', flush=True)

        report = verify(args.compiled / build.RAW_VF[italic], path, italic, log)
        dest = args.out / f'{style}-masters.json'
        dest.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
        log(
            f"{report['checks']:,} master drawings · {len(report['differences'])} differences · {dest}"
        )
        failed |= bool(report['differences'])
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
