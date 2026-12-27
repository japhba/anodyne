#!/usr/bin/env python3
"""Draw the family specimen in light and dark colours from both variable fonts."""

from __future__ import annotations

import argparse
from pathlib import Path

from proof_sheet import Sheet, load_faces

ROOT = Path(__file__).resolve().parents[1]
HANDS = [
    ('Script', '𝒜α'),
    ('Bold script', '𝓑β'),
    ('Fraktur', 'ℭγ'),
    ('Bold Fraktur', '𝕯δ'),
    ('Double-struck', '𝔼ε'),
    ('Monospace', '𝙵ζ'),
    ('Chancery', '𝒢η'),
]


def render(faces, out, dark=False):
    p = Sheet(
        faces, 1400, 1140, 'Anodyne for text and mathematics',
        'Roman and Italic, the four axes, seven alternate Latin and Greek alphabets, '
        'Cyrillic, Greek, figures and mathematical identifiers.',
        dark,
    )
    t = p.text
    t('TEXT  +  MATHEMATICS', 64, 59, 22, 590, color=p.blue)
    t(f'ROMAN     /     ITALIC                      {p.version}', 1336, 59, 22, 520, align='right')
    p.rule(85, color=p.ink, width=2)
    t('Anodyne', 55, 295, 241, 510, optical=72, limit=916)
    for i, (name, value) in enumerate((
        ('Weight', '100–900'),
        ('Width', '62.5–100'),
        ('Grade', '−100–150'),
        ('Optical size', '6–72'),
    )):
        y = 154 + 52 * i
        t(name, 1008, y, 25, 440, color=p.muted)
        t(value, 1336, y, 25, 530, align='right')
        if i < 3:
            p.rule(y + 17, x=1008)
    p.panel(0, 386, 1400, 232, '#183e9c' if dark else p.blue)
    for i, (name, letters) in enumerate(HANDS):
        features = {f'ss{i + 8:02}': 1}
        if i == 6:
            features['ss01'] = 1
        x = 155 + i * (1090 / 6)
        t(letters, x, 523, 100, 400, features=features,
          align='center', color='#ffffff', optical=36, limit=155)
        t(name, x, 577, 20, 500, align='center', color='#ffffff', limit=166)
    t('The tide turns at half past six.', 62, 722, 84, 450, optical=36, limit=1264)
    t('Seven swifts circle the lighthouse.', 60, 810, 76, 360, face='i', optical=30, limit=1263)
    p.rule(860)
    t('ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ', 64, 928, 34, 510, limit=555)
    t('αβγδεζηθικλμνξοπρσςτυφχψω', 64, 978, 34, limit=555)
    t('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', 654, 928, 34, 510, width=62.5, limit=682)
    t('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 654, 978, 34, width=62.5, limit=682)
    p.rule(1018)
    t('0123456789', 64, 1092, 54, 440, limit=323)
    t('0123456789', 431, 1092, 54, 440, features={'onum': 1}, limit=322)
    t('∫  𝑥𝑦  ∑  𝛼𝛽  ≤  ∞  ∂  ∇', 1336, 1092, 49, 420, align='right', color=p.blue, limit=524)
    return p.write(out, 'specimen-dark' if dark else 'specimen',
                   hands=dict(HANDS), axes=['wght', 'wdth', 'GRAD', 'opsz'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'images')
    args = parser.parse_args()
    fonts = load_faces(args.fonts)
    render(fonts, args.out)
    render(fonts, args.out, dark=True)
    print(args.out / 'specimen.png')
