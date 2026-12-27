#!/usr/bin/env python3
"""Draw every Greek math alphabet from the built font as PNG, SVG and PDF.

Examples:
  python sources/render_greek_specimen.py --fonts fonts --out images
  python sources/render_greek_specimen.py --weight 100 --out build/greek-thin

The outlines are shaped with HarfBuzz. No locally installed fonts, browser font
fallbacks, private Unicode characters or screenshot rasterization are involved.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile

import cairosvg
from cairosvg.surface import PDFSurface, cairo
import greekstyles
from proof_sheet import Sheet, Font, sha

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1920, 4630
STACKS = (
    'α\u0306\u0313\u0300', 'α\u0304\u0314\u0301',
    'ι\u0308\u0304\u0301', 'ι\u0306\u0313\u0301',
    'υ\u0308\u0306\u0300', 'υ\u0304\u0314\u0301',
)
ROWS = (
    ('Capitals', greekstyles.UPPER),
    ('Lowercase', greekstyles.LOWER),
    ('Variants', greekstyles.VARIANTS),
    ('Modern accents', greekstyles.MODERN_ACCENTS),
    ('Polytonic', 'ἄἆἌἍᾄᾌᾳῇΐῧᾧᾦἦὯᾟ' + ''.join(STACKS)),
)


def render(source, output, location, pixels=3200):
    source, output = Path(source), Path(output)
    face = Font(source)
    page = Sheet({'r': face}, WIDTH, HEIGHT, 'Anodyne Greek mathematical alphabets',
                 'Capitals, lowercase, variants, modern Greek accents, polytonic Greek '
                 'and stacked length marks in seven hands.')
    t = page.text
    t('Greek alphabets', 90, 150, 124, 505, optical=58)
    t(f'ANODYNE     /     {page.version}', 1824, 144, 30, 550, color=page.blue, align='right')
    t('Mathematical forms on the original Greek characters', 96, 238, 35, 430)
    opt = location.get('opsz', 14)
    settings = (f'Weight {location["wght"]:g}      Width {location["wdth"]:g}      '
                f'Grade {location["GRAD"]:g}      Optical size {opt:g}')
    t(settings, 1824, 238, 26, 480, color=page.muted, align='right')
    for index, (tag, spec) in enumerate(greekstyles.FEATURES.items()):
        y = 294 + 590 * index
        page.rule(y, 96, 1824, color=page.ink, width=2)
        name = spec['style'].replace('-', ' ').capitalize()
        if name == 'Double struck':
            name = 'Double-struck'
        if name == 'Bold fraktur':
            name = 'Bold Fraktur'
        t(name, 95, y + 71, 51, 540, color=page.blue)
        t(tag, 1824, y + 68, 34, 570, color=page.blue, align='right')
        for row, (label, characters) in enumerate(ROWS):
            baseline = y + 161 + 93 * row
            page.rule(baseline - 66, 96, 1824)
            t(label, 96, baseline - 5, 28, 430, color=page.muted)
            t(characters, 372, baseline, 64 if row < 3 else 58,
              weight=location['wght'], width=location['wdth'], grade=location['GRAD'],
              optical=opt, features={tag: 1}, require='.' + tag, lang='el', limit=1445)
    page.rule(4424, 96, 1824, color=page.ink, width=2)
    t('The last six vowels in each polytonic line combine a length mark, a breathing or a diaeresis, and a tone.',
      96, 4494, 30, 430, limit=1718)
    t('336 forms per hand, each with two additional drawings for mathematical indices.',
      96, 4553, 29, 450, color=page.muted)
    t('SIL OFL 1.1', 1824, 4553, 27, 530, color=page.muted, align='right')
    svg = page.svg()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.greek-specimen-', dir=output) as temporary:
        stage = Path(temporary)
        (stage/'greek-math-styles.svg').write_bytes(svg)
        cairosvg.svg2png(bytestring=svg, write_to=str(stage/'greek-math-styles.png'), output_width=pixels)
        epoch = int(os.environ.get('SOURCE_DATE_EPOCH',
                    json.loads((ROOT/'sources/source-lock.json').read_text())['source_date_epoch']))
        timestamp = datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        class StablePDF(PDFSurface):
            def finish(self):
                self.cairo.set_metadata(cairo.PDF_METADATA_CREATE_DATE, timestamp)
                super().finish()
        StablePDF.convert(bytestring=svg, write_to=str(stage/'greek-math-styles.pdf'))
        manifest = {'version': page.version, 'font_sha256': sha(source),
                    'generator_sha256': sha(__file__), 'greek_sources_sha256': sha(greekstyles.__file__),
                    'location': location, 'pixels': pixels, 'source_date_epoch': epoch,
                    'source_characters_per_family': len(greekstyles.CODEPOINTS),
                    'native_accented_characters_per_family': len(greekstyles.ACCENTED_CHARACTERS),
                    'stacked_forms_per_family': 32, 'dotless_forms_per_family': 1,
                    'samples': dict(ROWS), 'features': greekstyles.FEATURES, 'missing_glyphs': False,
                    'all_glyphs_drawn_from_font': True,
                    'outputs': {p.name: sha(p) for p in sorted(stage.iterdir())}}
        (stage/'greek-math-styles.json').write_text(json.dumps(manifest, indent=2, sort_keys=True)+'\n')
        for path in stage.iterdir():
            path.replace(output/path.name)
    print(output/'greek-math-styles.png')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--fonts', type=Path, default=ROOT/'fonts')
    parser.add_argument('--font', type=Path, help='Override the normal variable font path')
    parser.add_argument('--out', type=Path, default=ROOT/'images')
    parser.add_argument('--weight', type=float, default=400)
    parser.add_argument('--width', type=float, default=100)
    parser.add_argument('--grade', type=float, default=0)
    parser.add_argument('--opsz', type=float, default=14)
    parser.add_argument('--pixels', type=int, default=3200, help='PNG width; vector outputs retain all outlines')
    args = parser.parse_args()
    if not (100 <= args.weight <= 900 and 62.5 <= args.width <= 100 and -100 <= args.grade <= 150 and 6 <= args.opsz <= 72):
        parser.error('Axes must lie inside wght 100–900, wdth 62.5–100, GRAD −100–150, opsz 6–72')
    if not 960 <= args.pixels <= 6400:
        parser.error('--pixels must be between 960 and 6400')
    render(args.font or args.fonts/'variable/Anodyne[GRAD,opsz,wdth,wght].ttf', args.out,
           {'wght': args.weight, 'wdth': args.width, 'GRAD': args.grade, 'opsz': args.opsz}, args.pixels)


if __name__ == '__main__':
    main()
