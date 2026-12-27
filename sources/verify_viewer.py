#!/usr/bin/env python3
"""Compare the proof reader's curves and advance with HarfBuzz at all 90 settings."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from fontTools.ttLib import TTFont
import numpy as np

from review import AXES, SAMPLES

ROOT = Path(__file__).resolve().parents[1]


def verify(path, report):
    sample = [dict(zip(AXES, loc)) for loc in SAMPLES]
    with np.load(report) as ref, path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if str(ref['sha256']) != digest or not np.array_equal(ref['samples'], SAMPLES):
            raise ValueError(f'Stale scan for {path}')
        expected = ref['data'][:, :, :5].copy()
    output = subprocess.run(
        ['node', ROOT / 'tests/outlines.cjs', path],
        check=True,
        input=json.dumps(sample).encode('ascii'),
        stdout=subprocess.PIPE,
    )
    actual = np.frombuffer(output.stdout, dtype='<f4').reshape(expected.shape)
    difference = np.abs(actual - expected)
    limits = np.full((1, len(SAMPLES), 5), 0.05)
    # The advance is rounded to a whole design unit by HarfBuzz. Rounding
    # mapped coordinates to 2.14 also affects non-master locations slightly.
    limits[:, :, 0] = 0.51
    errors = ~np.isfinite(actual) | (difference > limits)
    print(path.name, 'comparison', expected.shape, 'maximum errors', difference.max(axis=(0, 1)))
    if errors.any():
        with TTFont(path, lazy=True) as f:
            names = f.getGlyphOrder()
        for i, k, j in np.argwhere(errors)[:12]:
            print(names[i], SAMPLES[k], j, actual[i, k, j], expected[i, k, j])
        raise ValueError(f'{errors.sum()} differences in {errors.any(axis=(1, 2)).sum()} glyphs')
    return dict(
        file=path.name, sha256=digest, glyphs=len(expected), settings=len(SAMPLES),
        comparisons=len(expected) * len(SAMPLES), fields=['advance', 'xmin', 'ymin', 'xmax', 'ymax'],
        tolerances=limits[0, 0].tolist(), maximum_errors=difference.max(axis=(0, 1)).tolist(),
        differences=int(errors.sum()),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--reports', type=Path, default=ROOT / 'build/review')
    args = parser.parse_args()
    fonts = sorted((args.fonts / 'variable').glob('*.ttf'))
    if not fonts:
        parser.error('No variable fonts to inspect')
    for path in fonts:
        style = 'Italic' if 'Italic' in path.name else 'Roman'
        out = args.reports / (style + '-viewer.json')
        out.unlink(missing_ok=True)
        report = verify(path, args.reports / (style + '.npz'))
        out.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
