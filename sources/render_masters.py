#!/usr/bin/env python3
"""A facing pair of printable, linked alphabet proofs at every master."""

from __future__ import annotations

import argparse
from itertools import groupby, product
import json
from pathlib import Path
from string import ascii_uppercase, ascii_lowercase, digits
import subprocess
import tempfile

import cairocffi as cairo
import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.teePen import TeePen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cairoPen import CairoPen

from greekstyles import UPPER, LOWER, VARIANTS
from proof_sheet import COLOR, FAINT, INK, MUTED, Font, sha
from render_inventory import Book, label_face, CHAPTERS, W, H, M, PANEL, rgb
from review import GRID, master_coordinates
from verify_pairs import HANDS

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = {100: 'Thin', 400: 'Regular', 700: 'Bold', 900: 'Black'}
SIZES = {14: 'Text', 6: 'Caption', 72: 'Display'}
SLANTS = ('Roman', 'Italic')
GRADES = (-100, 0, 150)
WIDTHS = (100, 62.5)
ROWS = list(product(SIZES, WIDTHS, GRADES))
ORDER = [(w, d, g, o) for o, d, g in ROWS for w in WEIGHTS]
AXES = (
    ('Weight', tuple(WEIGHTS), 205),
    ('Width', WIDTHS, 108),
    ('Grade', GRADES, 146),
    ('Optical size', (6, 14, 72), 147),
    ('Slant', SLANTS, 126),
)
RIGHT = W - M
COL = 434
MEASURE = 369
TYPE = 14.5
INDEX = 13
WHITE = '#ffffff'


def page(point, slant):
    return 2 + ORDER.index(tuple(point)) * 2 + SLANTS.index(slant)


def grade(value):
    return '−100' if value < 0 else '+150' if value else '0'


def describe(point, slant):
    weight, width, g, size = point
    label = WEIGHTS[weight] + (' condensed' if width < 100 else '')
    return (
        label + ' ' + slant,
        f'{SIZES[size]}   /   {size} pt   /   {width:g}% width   /   grade {grade(g)}',
    )


def option(axis, value):
    if axis == 1:
        return f'{value:g}%'
    if axis == 2:
        return grade(value)
    if axis == 3:
        return f'{value} pt'
    return str(value)


def page_font(face, number, ids, path):
    """Embed a small, static subset of the chosen master for the PDF.

    HarfBuzz supplies the final, expanded outlines. Doubling the em preserves
    half-unit midpoints between consecutive quadratic controls. The PDF
    retains each glyph only once, even when it appears in several samples.
    """
    gids = [0, *sorted(set(ids) - {0})]
    index = {g: i for i, g in enumerate(gids)}
    names = ['.notdef'] + [f'g{i}' for i in gids[1:]]
    font = face.font
    fb = FontBuilder(2000, isTTF=True)
    fb.setupGlyphOrder(names)
    outlines = {}
    reference = {}
    for gid, name in zip(gids, names, strict=True):
        pen = TTGlyphPen(None)
        reference[gid] = pathops.Path()
        font.draw_glyph_with_pen(
            gid, TeePen(TransformPen(pen, (2, 0, 0, 2, 0, 0)), reference[gid].getPen())
        )
        outlines[name] = pen.glyph(dropImpliedOnCurves=True)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics(
        {
            name: (2 * font.get_glyph_h_advance(gid), getattr(outlines[name], 'xMin', 0))
            for gid, name in zip(gids, names, strict=True)
        }
    )
    fb.setupHorizontalHeader(ascent=2000, descent=-600)
    fb.setupCharacterMap(
        {
            u: names[index[g]]
            for u in face.face.unicodes
            if (g := font.get_nominal_glyph(u)) in index
        }
    )
    family = f'Anodyne Sheet {number:03d}'
    fb.setupNameTable(
        {
            'familyName': family,
            'styleName': 'Regular',
            'fullName': family,
            'psName': family.replace(' ', '-'),
            'version': f'Version {face.version}',
        }
    )
    fb.setupOS2(
        sTypoAscender=2000, sTypoDescender=-600, usWinAscent=3000, usWinDescent=1000, fsType=0
    )
    fb.setupPost(keepGlyphNames=False)
    epoch = json.loads((ROOT / 'sources/source-lock.json').read_text())['source_date_epoch']
    fb.font['head'].created = fb.font['head'].modified = epoch + 2082844800
    fb.font.recalcTimestamp = False
    fb.save(path)
    # Check every subset drawing against the variable before handing it to
    # the PDF renderer. This includes unencoded forms, accents and indices.
    subset = Font(path)
    for gid, original in reference.items():
        new = pathops.Path()
        subset.font.draw_glyph_with_pen(index[gid], new.getPen())
        if not len(new) and not len(original):
            continue
        error = max(abs(a - b) for a, b in zip(original.bounds, new.bounds))
        if error > 0.01 or abs(original.area - new.area) > 1:
            raise ValueError(f'Subset differs from {font.glyph_to_string(gid)} on page {number}')
    return index


def text_clusters(text, run):
    groups = [(key, len(list(items))) for key, items in groupby(run, key=lambda g: g[0].cluster)]
    starts = [key for key, length in groups] + [len(text)]
    if not starts or starts[0] or starts != sorted(starts):
        raise ValueError('Expected left-to-right clusters')
    return [
        (len(text[start : starts[i + 1]].encode()), length)
        for i, (start, length) in enumerate(groups)
    ]


def output_lines(book, lines, path):
    index = page_font(
        book.face, book.number, [g.codepoint for _, _, _, _, _, run in lines for g, _ in run], path
    )
    book.checked += len(index)
    c = book.c
    c.save()
    c.set_font_face(label_face(path))
    for text, x, y, size, color, run in lines:
        c.set_font_size(size)
        c.set_source_rgb(*rgb(color))
        glyphs = []
        factor = size / 1000
        for g, p in run:
            glyphs.append((index[g.codepoint], x + p.x_offset * factor, y - p.y_offset * factor))
            x += factor * p.x_advance
        c.show_text_glyphs(text, glyphs, text_clusters(text, run))
    c.restore()


class Masters(Book):
    """Use the embedded Regular only for labels. Proof sizes never auto-fit."""

    def __init__(self, path, fonts, faces):
        version = faces['Roman'].version
        super().__init__(path, {'version': version}, fonts / 'static/Anodyne-Regular.ttf')
        self.surface.set_metadata(
            cairo.PDF_METADATA_TITLE, f'Anodyne {version} · The 144 master drawings'
        )
        self.pages = 1 + 2 * len(ORDER)
        self.faces = faces
        self.locations = {side: master_coordinates(f.path) for side, f in faces.items()}
        self.count = 0
        self.checked = 0
        self.lines = []
        self.folder = path.parent

    def choose(self, point, slant):
        self.face = self.faces[slant]
        self.point = tuple(point)
        self.slant = slant

    def line(self, text, x, y, size=TYPE, limit=MEASURE, features=None, lang=None, color=INK):
        run = self.face.shape(
            text, features=features, lang=lang, normalized=self.locations[self.slant][self.point]
        )
        c = self.c
        c.save()
        c.set_source_rgb(*rgb(color))
        factor = size / 1000
        c.translate(x, y)
        c.scale(factor, -factor)
        origin = 0
        for glyph, pos in run:
            box = self.face.font.get_glyph_extents(glyph.codepoint)
            if box and box.width:
                l = factor * (origin + pos.x_offset + box.x_bearing)
                r = l + factor * box.width
                top = y - factor * (pos.y_offset + box.y_bearing)
                bottom = top - factor * box.height
                if l < -5 or r > limit + 2 or top < 20 or bottom > H - M:
                    raise ValueError(
                        f'Outside column on p. {self.number} at {self.point}: {text}, {l:g}..{r:g}'
                    )
            # The index has only two letters per master. Draw them as
            # outlines so the index can be viewed without loading 144 fonts.
            if self.number == 1:
                c.save()
                c.translate(pos.x_offset, pos.y_offset)
                c.new_path()
                self.face.font.draw_glyph_with_pen(glyph.codepoint, CairoPen(None, c))
                c.fill()
                c.restore()
                c.translate(pos.x_advance, pos.y_advance)
            origin += pos.x_advance
            self.count += 1
        c.restore()
        if self.number != 1:
            self.lines.append((text, x, y, size, color, run))

    def index(self):
        self.outline('Choose a master')
        self.choose((400, 100, 0, 14), 'Roman')
        self.text(f'ANODYNE     /     {self.version}', M, 35, 11, COLOR)
        self.text('MASTER INDEX', RIGHT, 35, 11, COLOR, right=True)
        self.line('Anodyne', M, 92, 48)
        self.text('144 master drawings', RIGHT, 89, 28, right=True)
        self.text(
            'Select a sample to open its proof. On any sheet, select an axis value to change just that setting.',
            M,
            135,
            14,
        )
        self.text(
            'Roman and Italic face one another in two-page view. The letter size stays fixed throughout the book.',
            M,
            156,
            14,
        )
        start = 195
        step = (RIGHT - start) / 8
        self.rule(M, 177, RIGHT - M, 1, INK)
        for x, s in zip((M, 90, 142), ('Size', 'Width', 'Grade')):
            self.text(s, x, 217, 10, MUTED)
        for i, weight in enumerate(WEIGHTS):
            x = start + i * 2 * step
            self.text(f'{WEIGHTS[weight]}   {weight}', x + 7, 199, 12, INK)
            for k, slant in enumerate(SLANTS):
                self.text(slant, x + k * step + 7, 217, 10, MUTED)
        for row, (o, d, g) in enumerate(ROWS):
            y = 228 + row * 46
            if row % 3 == 0:
                self.rule(M, y, RIGHT - M, 0.75, INK)
                self.text(f'{o} pt', M, y + 28, 12, INK)
                self.text(f'{d:g}%', 90, y + 28, 12, INK)
            else:
                self.rule(142, y, RIGHT - 142, 0.36)
            self.text(grade(g), 142, y + 28, 12, MUTED)
            for i, (w, side) in enumerate(product(WEIGHTS, SLANTS)):
                x = start + i * step
                loc = (w, d, g, o)
                n = page(loc, side)
                if i % 2:
                    self.rule(x, y + 2, step, 42, PANEL)
                self.choose(loc, side)
                self.line('Ag', x + 7, y + 29, 21, 43)
                self.text(str(n), x + step - 6, y + 27, 9.5, COLOR, right=True)
                self.link((n, 0, 0), x, y, step, 46)
        self.rule(M, 1056, RIGHT - M, 0.75, INK)
        self.text('Start with the text master', M, 1095, 14)
        for x, side in zip((254, 376), SLANTS):
            n = page((400, 100, 0, 14), side)
            self.text(f'{side}    /    {n}', x, 1095, 14, COLOR, dest=(n, 0, 0))
        self.end(
            'Each proof shows the text face, seven mathematical alphabets and two index levels.'
        )

    def navigation(self):
        x = M
        options = [*self.point, self.slant]
        for axis, (name, values, total) in enumerate(AXES):
            self.text(name, x, 117, 10.5, MUTED)
            step = total / len(values)
            for index, value in enumerate(values):
                text = option(axis, value)
                active = value == options[axis]
                left = x + index * step
                self.rule(left, 125, step - 2, 24, INK if active else PANEL)
                self.c.set_font_size(11)
                w = self.c.text_extents(text)[4]
                self.text(text, left + (step - 2 - w) / 2, 141, 11, WHITE if active else COLOR)
                if not active:
                    target = options[:]
                    target[axis] = value
                    self.link((page(target[:4], target[4]), 0, 0), left, 125, step - 2, 24)
            x += total + 10

    def text_proof(self):
        self.text('Text and figures', M, 178, 13, COLOR)
        self.text('Latin and Greek alphabets at 14.5 pt', RIGHT, 178, 10, MUTED, right=True)
        for x, caps, lower in ((M, ascii_uppercase, ascii_lowercase), (COL, UPPER, LOWER + 'ς')):
            self.line(caps, x, 203)
            self.line(lower, x, 224)
        self.line('The ferry turned into the wind at eight.', M, 250, 16)
        self.line('Αθήνα · λόγος · ἄνθρωπος · φῶς · ᾱ̔́ ῥῆμα', COL, 250, 15.5, lang='el')
        self.line('Наверху зажёгся свет. Київ · Ђак', M, 276, 16, lang='ru')
        self.line('राम और गीता · क्षेत्र · १२३४५', COL, 276, 17, lang='hi')
        self.line('0123456789 · 3/40 ≈ 0.075 · + − × ÷ = √ π ∑ ∫', M, 302, 15, features={'frac': 1})
        self.line('Il1 O0 · Ŋ ƒ Æ ß · Vá Ťě ấ · ɐ ɑ ɡ ɣ ʃ ʒ ɛ ɫ ə ʑ ᵆ', COL, 302, 14.5)

    def hand(self, row, name):
        y = 321 + row * 114
        self.rule(M, y, RIGHT - M, 0.85 if not row else 0.5, INK if not row else FAINT)
        self.text(CHAPTERS[name], M, y + 21, 13, COLOR)
        self.text(
            f'ss{8 + row:02d}',
            M + 113,
            y + 21,
            10,
            MUTED,
        )
        features = {f'ss{row + 8:02d}': 1}

        for i, label in enumerate(('Main', 'Index 1', 'Index 2')):
            x = COL + 126 * i
            self.text(label, x, y + 21, 9.5, MUTED)
            self.line('Ag γφ', x + 43, y + 21, INDEX, 77, {**features, 'ssty': i})
        for i, (l, r) in enumerate(((ascii_uppercase, UPPER), (ascii_lowercase, LOWER + 'ς'))):
            self.line(l, M, y + 47 + 21 * i, features=features)
            self.line(r, COL, y + 47 + 21 * i, features=features, lang='el')
        words = 'Anodyne  ' + (digits if name in ('monospace', 'double-struck') else 'Quill   WaVe')
        self.line(words, M, y + 95, 18, features=features)
        self.line(VARIANTS + '  ἄᾧ ᾱ̔́', COL, y + 95, 17, features=features, lang='el')

    def sheet(self, point, slant):
        self.choose(point, slant)
        if page(point, slant) != self.number:
            raise ValueError(f'Master out of order on page {self.number}')
        n = ORDER.index(point) + 1
        style, settings = describe(point, slant)
        self.text(
            f'ANODYNE     /     {self.version}         MASTER     {n:02d}   /   72',
            M,
            35,
            11,
            COLOR,
        )
        self.text('Master index    /    1', RIGHT, 35, 11, COLOR, right=True, dest=(1, 0, 0))
        self.line('Anodyne', M, 85, 44)
        self.text(style, RIGHT, 67, 23, right=True)
        self.text(settings, RIGHT, 89, 12, MUTED, right=True)
        self.navigation()
        self.text_proof()
        for i, hand in enumerate(HANDS):
            self.hand(i, hand)
        output_lines(self, self.lines, self.folder / f'sheet-{self.number}.ttf')
        self.lines.clear()
        self.end(
            'Choose an axis or slant above to compare. The main and two index samples beside each hand are set at 13 pt.'
        )


def draw(fonts, review, dest):
    if set(GRID) != set(ORDER) or len(ORDER) != 72:
        raise ValueError('The proof grid and the master grid disagree')
    meta = json.loads((review / 'summary.json').read_text())
    faces = {s: Font(fonts / 'variable' / Path(meta['styles'][s]['file']).name) for s in SLANTS}
    regular = fonts / 'static/Anodyne-Regular.ttf'
    if any(f.version != meta['version'] for f in (*faces.values(), Font(regular))):
        raise ValueError('Mismatched specimen and label faces')
    hashes = {s: sha(f.path) for s, f in faces.items()}
    for side in SLANTS:
        if hashes[side] != meta['styles'][side]['sha256']:
            raise ValueError(f'Use matching {side} files for the glyph inventory and proof')
    book = Masters(dest, fonts, faces)
    book.index()
    record = []
    for point in ORDER:
        w, d, g, o = point
        if w == next(iter(WEIGHTS)):
            section = book.surface.add_outline(
                cairo.PDF_OUTLINE_ROOT,
                f'{SIZES[o]} {o} pt  /  {d:g}% width  /  grade {grade(g)}',
                f'page={book.number}',
            )
        for side in SLANTS:
            label = f'{WEIGHTS[w]} {side}'
            book.surface.add_outline(section, label, f'page={book.number}')
            record.append(dict(page=book.number, location=point, style=side))
            book.sheet(point, side)
        if book.number % 24 == 2:
            print(f'{len(record)} of {book.pages - 1} masters', flush=True)
    book.surface.finish()
    expected = 144 + 2 + 144 * (1 + sum(len(v) - 1 for _, v, _ in AXES))
    if book.links != expected or book.number - 1 != book.pages:
        raise ValueError('Unexpected master link or page count')
    result = subprocess.run(['pdftotext', '-raw', dest, '-'], capture_output=True, check=True)
    pages = result.stdout.decode().rstrip('\n\f').split('\f')
    if len(pages) != book.pages or b'Syntax Error' in result.stderr:
        raise ValueError(f'Cannot verify the master book: {result.stderr}')
    for entry in record:
        text = pages[entry['page'] - 1]
        if not all(
            name in text
            for name in (*[CHAPTERS[h] for h in HANDS], entry['style'], 'Anodyne', 'ἄνθρωπος')
        ):
            raise ValueError(f'Missing proof labels on page {entry["page"]}')
    return dict(
        version=book.version,
        pages=book.pages,
        links=book.links,
        glyphs=book.count,
        checked_subset_glyphs=book.checked,
        masters=record,
        sources=hashes,
        labels=sha(regular),
        sha256=sha(dest),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--review', type=Path, default=ROOT / 'review')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/dist/Anodyne-masters.pdf')
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        path = Path(temp) / args.out.name
        info = draw(args.fonts, args.review, path)
        path.replace(args.out)
        args.out.with_suffix('.json').write_text(json.dumps(info, indent=2) + '\n')
        print(f'{args.out} · {info["pages"]} pages · {info["links"]} links · {info["sha256"]}')


if __name__ == '__main__':
    main()
