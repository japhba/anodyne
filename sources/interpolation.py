#!/usr/bin/env python3
"""Check the filled outlines between masters, including tiny enclosed shapes.

This optional pass streams extra locations without keeping a second copy
of every measurement. It needs only the finished variable fonts.
"""

from __future__ import annotations

import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import random

import numpy as np
import uharfbuzz as hb

from review import AXES, DEFAULT, FIELDS, SAMPLES, THRESHOLD, measure


def locations():
    """Probe the edges first, then ten reproducible positions inside each cell."""
    pts = []
    for weight in (100, 400, 700, 900):
        for width in (62.5, 100):
            for size in (6, 14, 72):
                pts.extend((weight, width, g, size) for g in (-50, 75))
            for grade in (-100, 0, 150):
                pts.extend((weight, width, grade, s) for s in (10, 43))
        for size in (6, 14, 72):
            for grade in (-100, 0, 150):
                pts.extend((weight, width, grade, size) for width in (75, 87.5))
    pts.extend(product((200, 300, 500, 600, 800), (62.5, 100), (-100, 0, 150), (6, 14, 72)))
    rng = random.Random(2868696)
    for bounds in product(
        ((100, 400), (400, 700), (700, 900)),
        ((62.5, 100),),
        ((-100, 0), (0, 150)),
        ((6, 14), (14, 72)),
    ):
        for _ in range(10):
            pts.append(tuple(round(rng.uniform(lo, hi), 2) for lo, hi in bounds))
    return [p for p in dict.fromkeys(pts) if p not in SAMPLES]


def problems(base, sample):
    """Indices and reasons to inspect. Small loops matter even if counts agree."""
    a = dict(zip(FIELDS, sample.T))
    b = dict(zip(FIELDS, base.T))
    flags = {
        'empty status': (a['ink'] < 1) != (b['ink'] < 1),
        'islands': a['islands'] != b['islands'],
        'counters': a['counters'] != b['counters'],
        'winding': a['cw'] != b['cw'],
        'outline arithmetic': (a['error'] != 0) | ~np.isfinite(sample).all(axis=1),
    }
    for key, label in (('min_blob', 'small island'), ('min_hole', 'small counter')):
        flags[label] = (a[key] > 0) & (a[key] <= THRESHOLD)
    for i in np.flatnonzero(np.logical_or.reduce(list(flags.values()))):
        yield int(i), [label for label, mask in flags.items() if mask[i]]


def scan(path, dest):
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    count = font.face.glyph_count
    if font.face.upem != 1000 or not count:
        raise ValueError(f'Unexpected units per em or no glyphs in {path}')

    def measurements(point):
        font.set_variations(dict(zip(AXES, point)))
        return np.array([measure(font, gid) for gid in range(count)])

    base = measurements(DEFAULT)
    samples = locations()
    issues = []
    for k, point in enumerate(samples, 1):
        block = measurements(point)
        for gid, reasons in problems(base, block):
            item = dict(
                position=point,
                gid=gid,
                name=font.glyph_to_string(gid),
                reasons=reasons,
                smallest_island=float(block[gid, FIELDS.index('min_blob')]),
                smallest_counter=float(block[gid, FIELDS.index('min_hole')]),
            )
            if len(issues) < 30:
                print(item, flush=True)
            issues.append(item)
        if k % 15 == 0 or k == len(samples):
            print(f'{path.name} · {k}/{len(samples)} · {len(issues)} issues', flush=True)
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'Font changed during measurement of {path}')
    report = dict(
        file=path.name,
        sha256=digest,
        glyphs=count,
        axes=AXES,
        samples=samples,
        comparisons=count * len(samples),
        reference=DEFAULT,
        threshold=THRESHOLD,
        issues=issues,
    )
    dest.write_text(json.dumps(report, indent=2) + '\n')
    return len(issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=Path('fonts'))
    parser.add_argument('--out', type=Path, default=Path('build/review'))
    parser.add_argument('--style', choices=['Roman', 'Italic'])
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    failed = 0
    for style in [args.style] if args.style else ['Roman', 'Italic']:
        paths = [
            p
            for p in (args.fonts / 'variable').glob('*.ttf')
            if ('-Italic' in p.name) == (style == 'Italic')
        ]
        if len(paths) != 1:
            parser.error(f'Expected one {style} variable TTF in {args.fonts}')
        failed += scan(paths[0], args.out / (style + '-interpolation.json'))
    raise SystemExit(int(bool(failed)))


if __name__ == '__main__':
    main()
