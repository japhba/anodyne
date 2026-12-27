#!/usr/bin/env python3
"""Build a small heading and control font for the Anodyne website."""

import argparse
from io import BytesIO
from pathlib import Path

from fontTools.ttLib import TTFont
import uharfbuzz as hb

from build import VF
from check import check_notices


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/anodyne-ui.woff2'
CHARS = (*range(32, 127), *map(ord, '©®±²³↗→↑←↓–—‘’“”…·−×÷≥≤\u00a0ℏ'))


def tag(name):
    return int.from_bytes(name.encode('ascii'), 'big')


def build(fonts):
    # Keep the variable axis mapping, regular shaping and full credits.
    # Stylistic sets would add all seven mathematical alphabets to the
    # page title. The tester and alphabet samples load their own fonts.
    path = fonts / 'variable' / VF[False]
    face = hb.Face(hb.Blob.from_file_path(str(path)))
    subset = hb.SubsetInput()
    subset.name_id_set.update([9, 13, 14])
    subset.unicode_set.update(list(CHARS))
    subset.layout_feature_tag_set.clear()
    subset.layout_feature_tag_set.update([tag(t) for t in ('kern', 'ccmp', 'liga', 'locl')])
    subset.drop_table_tag_set.add(tag('MATH'))
    raw = hb.subset(face, subset).blob.data
    output = BytesIO()
    with TTFont(BytesIO(raw), recalcTimestamp=False) as font:
        if errors := check_notices(font['name']):
            raise ValueError(errors)
        if set(font.getBestCmap()) != set(CHARS):
            raise ValueError('Missing letters or symbols for the website')
        font.flavor = 'woff2'
        font.save(output)
    return output.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    data = build(args.fonts)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(data)
    print(f'{args.out} · {len(data):,} bytes for the site headings and controls')
