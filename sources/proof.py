#!/usr/bin/env python3
"""Draw feature/axis proofs and typeset final-geometry math instances with LuaLaTeX."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

from proof_sheet import Font, Sheet, sha
from build import VERSION
from instance import create_instance

ROOT = Path(__file__).resolve().parents[1]
FEATURES = [
    ('ss02', 'Upright integrals', '∫∮∭'),
    ('ss03', 'Slanted inequalities', '≤≥'),
    ('ss04', 'Compact set symbols', '∈∉∋∖∣∥'),
    ('ss05', 'Vertical negations', '≠∉⊄'),
    ('cv01', 'Oval empty set', '∅'),
    ('cv02', 'Lowered-bar hbar', 'ℏ'),
]
LOCATIONS = [
    ('Regular', 400, 100, 0, 14),
    ('ThinLightGrade', 100, 100, -100, 14),
    ('BlackDarkGrade', 900, 100, 150, 14),
    ('ExtraCondensed', 400, 62.5, 0, 14),
    ('DarkGrade', 400, 100, 150, 14),
    ('CondensedBold', 700, 75, 0, 14),
    ('Caption', 400, 100, 0, 6),
    ('Display', 400, 100, 0, 72),
]


def svg_proofs(font_path, output):
    face = Font(font_path)
    p = Sheet({'r': face}, 1280, 1004, 'Anodyne mathematical choices',
              'Six OpenType features compared at weight 400 and optical size 14.')
    t = p.text
    t('Mathematical signs', 61, 93, 73, 505, optical=44)
    t(f'ANODYNE     /     {p.version}', 1216, 90, 23, 540, color=p.blue, align='right')
    p.rule(135, color=p.ink, width=2)
    t('FEATURE', 64, 190, 22, 530, color=p.muted)
    t('Default', 472, 190, 26, 510)
    t('Alternate', 874, 190, 26, 510, color=p.blue)
    for index, (tag, label, chars) in enumerate(FEATURES):
        y = 222 + index * 122
        p.rule(y)
        t(tag, 64, y + 49, 25, 610, color=p.blue)
        t(label, 64, y + 88, 27, 445, color=p.muted)
        runs = []
        for active, x in enumerate((472, 874)):
            features = {tag: active}
            runs.append(tuple(g.codepoint for g, _ in face.shape(chars, features=features)))
            t(chars, x, y + 86, 79, features=features, limit=335, color=p.blue if active else p.ink)
        if runs[0] == runs[1]:
            raise ValueError(f'No change for {tag} in {chars}')
    p.rule(954, color=p.ink, width=2)
    (output / 'features.svg').write_bytes(p.svg())

    p = Sheet({'r': face}, 1400, 1240, 'Anodyne mathematical outlines',
              'Weight, width, grade and optical size in mathematical text.')
    t = p.text
    t('Mathematics across the axes', 61, 97, 72, 505, optical=44, limit=1022)
    t(f'ANODYNE     /     {p.version}', 1336, 94, 23, 540, color=p.blue, align='right')
    p.rule(141, color=p.ink, width=2)
    t('wght     wdth     GRAD     opsz', 64, 198, 22, 550, color=p.blue)
    t('Text     /     Variables     /     Alphabets     /     Operators', 464, 198, 24, 450, color=p.muted)
    for i, (_, w, d, g, o) in enumerate(LOCATIONS):
        baseline = 311 + i * 120
        p.rule(baseline - 83)
        for x, val in zip((114, 201, 305, 386), (w, d, g, o)):
            t(str(val).replace('-', '−'), x, baseline - 10, 26, 475, align='right')
        t('Hox  𝑥𝑦𝛼𝛽  𝒜𝔤ℝ  ∑∫√≤∅ℏ', 464, baseline, 65,
          weight=w, width=d, grade=g, optical=o, limit=865)
    p.rule(1188, color=p.ink, width=2)
    (output / 'variations.svg').write_bytes(p.svg())


FORMULAS = r'''
\[
\sum_{k=1}^{n}\frac{\alpha_k x^{2k}}{\sqrt{1+\beta_k^2}}
\leq\int_{-\infty}^{\infty}\left|\frac{\partial\Phi}{\partial t}\right|\,\mathrm{d}t
\]
\[
\left\{\left[\begin{matrix} a_1 & b_1 \\ a_2 & b_2 \\ a_3 & b_3 \end{matrix}\right]
\prod_{i=1}^{m}\lambda_i\right\}^{1/m}
\quad \sqrt[3]{\hbar+\varepsilon}\quad \hat{x}+\widehat{xyz}+\overbrace{a+b+c}^{n}
\]
\[
\left(\frac{\frac{x+1}{y+2}}{\frac{z+3}{w+4}}\right)
\quad\left\{\begin{matrix}1\\2\\3\\4\\5\\6\\7\\8\end{matrix}\right\}
\quad f^{a^b}_{i_j}+\int\!f'(x)\,\mathrm{d}x
\]
\[
A\cap B=\varnothing\quad A\cup B\subset C\quad x\notin A\quad a\nmid b\quad a\nparallel b
\]
\[
\symscr{ABx}\quad\symbfscr{EFz}\quad\symfrak{Hkg}\quad\symbffrak{Ym}\quad
\symbb{RNC}\quad\symtt{A01}\quad\symbf{\alpha\beta x}\quad\symbfsf{ABCxyz}
\]
\[
\hat{\imath}\quad\widehat{\symfrak{AB}}\quad\tilde{\alpha}_{\symbb{N}}^{\symscr{H}}
\quad\symbb{Z}^{\symtt{m}\times\symtt{n}}\quad\int_{\symfrak{g}} f(v)\,\mathrm{d}v
\quad \left\langle \frac{\sum_{i=1}^{n} x_i}{n}, \symbb{R}\right\rangle
\]
'''


def formula_pdf(font_path, output, label, weight, width, grade, optical):
    folder = output / label
    folder.mkdir(parents=True, exist_ok=True)
    instance = folder / f'proof-{label}.ttf'
    create_instance(font_path, weight=weight, width=width, grade=grade, opsz=optical, output=instance)
    tex = '\n'.join([
        r'\documentclass[border=12pt]{standalone}',
        r'\pdfvariable suppressoptionalinfo 767\relax',
        r'\usepackage{amsmath}', r'\usepackage{unicode-math}',
        r'\tracinglostchars=3',
        rf'\setmainfont{{{instance.name}}}[Path=./]',
        rf'\setmathfont{{{instance.name}}}[Path=./]',
        r'\begin{document}\begin{minipage}{470pt}',
        f'Anodyne {VERSION} / {label} (weight {weight}, width {width}, grade {grade}, optical size {optical})',
        FORMULAS,
        r'\end{minipage}\end{document}',
    ])
    (folder / 'proof.tex').write_text(tex)
    environment = os.environ.copy()
    environment.setdefault('SOURCE_DATE_EPOCH',
                           str(json.loads((ROOT / 'sources/source-lock.json').read_text())['source_date_epoch']))
    environment['FORCE_SOURCE_DATE'] = '1'
    environment['TEXMFVAR'] = str(output / 'texmfvar')
    run = subprocess.run(['lualatex', '-interaction=nonstopmode', '-halt-on-error', 'proof.tex'],
                         cwd=folder, env=environment, capture_output=True, text=True)
    (folder / 'run.log').write_text(run.stdout + run.stderr)
    if run.returncode or not (folder / 'proof.pdf').exists():
        raise RuntimeError(f'LuaLaTeX failed for {label}; see {folder / "run.log"}')
    log = (folder / 'proof.log').read_text(errors='replace')
    if 'Missing character:' in log:
        raise RuntimeError(f'missing glyphs in {label}; see {folder / "proof.log"}')
    subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to', '1600',
                    str(folder / 'proof.pdf'), str(folder / 'proof')], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return {'label': label, 'wght': weight, 'wdth': width, 'GRAD': grade, 'opsz': optical,
            'source_sha256': sha(font_path), 'instance_sha256': sha(instance),
            'pdf': f'proofs/{label}/proof.pdf', 'pdf_sha256': sha(folder / 'proof.pdf'),
            'missing_glyphs': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/proofs')
    parser.add_argument('--svg-only', action='store_true')
    parser.add_argument('--only', choices=[p[0] for p in LOCATIONS])
    args = parser.parse_args()
    args.out = args.out.resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    source = args.fonts / 'variable/Anodyne[GRAD,opsz,wdth,wght].ttf'
    svg_proofs(source, args.out)
    if not args.svg_only:
        if not shutil.which('lualatex'):
            parser.error('lualatex is required, or use --svg-only')
        results = []
        for location in LOCATIONS:
            if args.only and args.only != location[0]:
                continue
            print('typesetting', location[0], flush=True)
            results.append(formula_pdf(source, args.out, *location))
        path = args.out / (f'formula-{args.only}.json' if args.only else 'formula-checks.json')
        path.write_text(json.dumps(results, indent=2) + '\n')
    print('Proofs:', args.out)


if __name__ == '__main__':
    main()
