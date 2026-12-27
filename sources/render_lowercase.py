#!/usr/bin/env python3
"""Compare the released variable lowercase with all eight Heros cuts on paper."""

from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path

import cairocffi as cairo
from fontTools.pens.cairoPen import CairoPen

from lowercase import measure, reference, slope_of
from proof_sheet import COLOR, FAINT, INK, MUTED, Font, load_faces
from render_inventory import Book, M, W, rgb


ROOT = Path(__file__).resolve().parents[1]
CUTS = list(product((100, 62.5), (400, 700), (False, True)))
GOLD = '#b54a10'
LIGHT = '#ffcc5e'
CENTRES = (286, 493, 700)
SIZE = 252


def letter(c, face, ch):
    glyph = face.font.get_nominal_glyph(ord(ch))
    if not glyph:
        raise ValueError(f'Missing {ch} in {face.path}')
    face.font.draw_glyph_with_pen(glyph, CairoPen(None, c))


def fill(c, color):
    c.set_source_rgb(*rgb(color))
    c.fill()


def example(book, face, text, baseline, size, weight, width):
    """Use one unscaled point size and each face's own shaping and kerning."""
    c = book.c
    x = 186
    c.save()
    c.translate(x, baseline)
    c.scale(size / 1000, -size / 1000)
    for info, pos in face.shape(text, weight, width):
        c.save()
        c.translate(pos.x_offset, pos.y_offset)
        face.font.draw_glyph_with_pen(info.codepoint, CairoPen(None, c))
        fill(c, INK)
        c.restore()
        c.translate(pos.x_advance, 0)
        x += pos.x_advance * size / 1000
    c.restore()
    if x > W - M:
        raise ValueError(f'Line exceeds print margin on page {book.number}: {text}')


def compare(book, fonts, weight, width, italic):
    anodyne = fonts['i' if italic else 'r']
    anodyne.font.set_variations(dict(wght=weight, wdth=width, GRAD=0, opsz=14))
    heros = Font(reference(weight, width, italic))
    if not heros.version.startswith('2.004'):
        raise ValueError(f'Unexpected reference {heros.path}')
    slant = (
        ('Bold Italic' if italic else 'Bold')
        if weight == 700
        else ('Italic' if italic else 'Regular')
    )
    title = ('Condensed ' if width < 100 else '') + slant
    book.outline(title)
    book.text(f'ANODYNE     /     {anodyne.version}', M, 35, 11, COLOR)
    book.text('Lowercase forms     /     TeX Gyre Heros 2.004', 190, 35, 11, MUTED)
    for page in range(1, book.pages + 1):
        active = page == book.number
        book.text(
            f'{page:02}',
            W - M - (book.pages - page) * 32,
            35,
            12,
            INK if active else COLOR,
            right=True,
            dest=None if active else (page, 0, 0),
        )
    book.rule(M, 49, W - 2 * M, 1, INK)
    book.text(title, M, 102, 41)
    book.text(
        f'Weight {weight}    /    Width {width:g}    /    Grade 0    /    Optical size 14',
        W - M,
        101,
        12.5,
        MUTED,
        right=True,
    )
    book.text(
        'The gold lines mark stroke thickness in font units. One em is 1,000 units.',
        M,
        137,
        15,
        MUTED,
    )
    book.c.set_font_size(15)
    for x, name in zip(CENTRES, ('Bowl to stem', 'Lower curve', 'Shoulder')):
        book.text(name, x - book.c.text_extents(name)[4] * 0.5, 182, 15, COLOR)
    book.rule(M, 195, W - 2 * M)
    c = book.c
    for row, (label, face) in enumerate(
        [('Anodyne', anodyne), ('TeX Gyre Heros', heros), ('Overlay', None)]
    ):
        base = 363 + 209 * row
        book.text(label, M, base - 83, 18)
        if face:
            marks = measure(face.font, slope_of(face.path))
            book.text(anodyne.version if row == 0 else '2.004', M, base - 61, 13, MUTED)
        else:
            for index, (key, color) in enumerate(
                [('Anodyne only', COLOR), ('Heros only', GOLD), ('Both', INK)]
            ):
                book.rule(M, base - 59 + 20 * index, 10, 10, color)
                book.text(key, M + 17, base - 50 + 20 * index, 12.5, color)
        for x, ch in zip(CENTRES, 'aen'):
            gid = anodyne.font.get_nominal_glyph(ord(ch))
            advance = anodyne.font.get_glyph_h_advance(gid)
            book.rule(x - 89, base, 178, 0.55, FAINT)
            c.save()
            # Align the origins and baselines of the two designs. Leave even
            # one-unit differences in sidebearings and advances visible.
            c.translate(x - advance * SIZE / 2000, base)
            c.scale(SIZE / 1000, -SIZE / 1000)
            if face:
                letter(c, face, ch)
                fill(c, INK)
                stroke = marks[ch]
                c.set_line_width(11)
                c.set_source_rgb(*rgb(LIGHT))
                c.move_to(*stroke.start)
                c.line_to(*stroke.end)
                c.stroke()
            else:
                letter(c, heros, ch)
                fill(c, GOLD)
                letter(c, anodyne, ch)
                c.set_source_rgb(*rgb(COLOR))
                c.fill_preserve()
                c.clip()
                letter(c, heros, ch)
                fill(c, INK)
            c.restore()
            if face:
                value = f'{stroke.thickness:.1f}'
                c.set_font_size(15)
                book.text(value, x - c.text_extents(value)[4] * 0.5, base + 26, 15, COLOR)
        book.rule(M, base + 41, W - 2 * M)
    book.text('In words', M, 862, 24)
    book.text('Both settings use the same point sizes.', W - M, 861, 13, MUTED, right=True)
    for j, (label, face) in enumerate([('Anodyne', anodyne), ('TeX Gyre Heros', heros)]):
        y = 938 + j * 108
        book.text(label, M, y, 15, MUTED)
        example(book, face, 'An evening in Annecy', y, 51, weight, width)
        example(
            book,
            face,
            'Hannah and René meet at nine near the entrance to the garden.',
            y + 34,
            17,
            weight,
            width,
        )
    book.end(
        'Anodyne by the OverLyX authors     /     TeX Gyre Heros by B. Jackowski and J. M. Nowacki for the TeX users groups'
    )


def render(fonts, output):
    faces = load_faces(fonts)
    output.parent.mkdir(exist_ok=True, parents=True)
    book = Book(output, {'version': faces['r'].version}, fonts / 'static/Anodyne-Regular.ttf')
    book.pages = len(CUTS)
    book.surface.set_metadata(
        cairo.PDF_METADATA_TITLE, f'Anodyne {book.version} · Lowercase forms and TeX Gyre Heros'
    )
    for width, weight, italic in CUTS:
        compare(book, faces, weight, width, italic)
    book.surface.finish()
    print(f'{output} · {book.pages} pages · {book.links} links')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--out', type=Path, default=ROOT / 'images/Anodyne-lowercase.pdf')
    args = parser.parse_args()
    render(args.fonts, args.out)
