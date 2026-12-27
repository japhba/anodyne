#!/usr/bin/env python3
"""Compare text alternates side by side and at the same size in both slants."""

from __future__ import annotations

import argparse
from pathlib import Path

from proof_sheet import Sheet, load_faces

ROOT = Path(__file__).resolve().parents[1]
ROWS = [
    ('ss15', 'Distinct I and l', 'Il1  Ἰ  І'),
    ('cv03', 'Descending J', 'J Ĵ Ǉ Ǌ'),
    ('cv04', 'Tapered t', 't ť ţ ŧ'),
    ('cv05', 'Capital Eng', 'Ŋ'),
    ('cv06', 'Straight florin', 'ƒ  ƒ42'),
    ('cv07', 'Flat heel', 'a á ą ấ'),
    ('cv08', 'Closed phi', 'φ φίλη'),
    ('cv09', 'Medial beta', 'ϐ  ϐα'),
    ('zero', 'Slashed zero', 'O 0 o'),
    ('dlig', 'Ligatures', 'fi ffi ſt st'),
]


def render(fonts, output):
    faces = load_faces(fonts)
    p = Sheet(faces, 1400, 1300, 'Anodyne text alternates',
              'The default and alternate forms of the same letters in Roman and Italic. '
              'The three alternate forms of capital Eng are shown in feature value order.')
    t = p.text
    t('Text alternates', 62, 108, 86, 495, optical=44)
    t(f'ANODYNE     /     {p.version}', 1336, 105, 23, 550, color=p.blue, align='right')
    p.rule(149, color=p.ink, width=2)
    t('FEATURE', 64, 197, 22, 530, color=p.muted)
    for x, label in ((338, 'Roman'), (874, 'Italic')):
        t(label, x, 197, 27, 540)
        t('Default', x, 239, 23, 465, color=p.muted)
        t('Alternate', x + 248, 239, 23, 495, color=p.blue)
    for i, (tag, label, sample) in enumerate(ROWS):
        y = 262 + i * 99
        p.rule(y)
        t(tag, 64, y + 42, 25, 610, color=p.blue)
        t(label, 64, y + 75, 23, 425, color=p.muted)
        size = 51 if tag == 'dlig' else 60
        for face, x in (('r', 338), ('i', 874)):
            f = faces[face]
            default = f.shape(sample, features={tag: 0})
            prior = {tuple(g.codepoint for g, _ in default)}
            t(sample, x, y + 70, size, face=face, limit=222, features={tag: 0})
            for choice in range(1, 4 if tag == 'cv05' else 2):
                features = {tag: choice}
                gids = tuple(g.codepoint for g, _ in f.shape(sample, features=features))
                if gids in prior:
                    raise ValueError(f'No change for {tag} {choice} in {face}')
                prior.add(gids)
                t(sample, x + 248 + 75 * (choice - 1), y + 70, size, face=face,
                  limit=219, color=p.blue, features=features)
    p.rule(1252, color=p.ink, width=2)
    return p.write(output, 'text-settings', alternates=[tag for tag, _, _ in ROWS],
                   samples={tag: s for tag, _, s in ROWS}, alternate_values={'cv05': [1, 2, 3]})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'images')
    args = parser.parse_args()
    render(args.fonts, args.out)
