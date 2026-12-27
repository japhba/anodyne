#!/usr/bin/env python3
"""A searchable print companion to the glyph viewer, including all drawing notes.

The PDF uses the released Roman for its text. The four images in each cell
are drawn directly from variable glyph IDs so unencoded pieces appear too.
Needs Cairo with FreeType and Fontconfig support, as on Linux.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from ctypes.util import find_library
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import subprocess
import os
import re

import cairocffi as cairo
from fontTools.pens.cairoPen import CairoPen

from proof_sheet import COLOR, FAINT, INK, MUTED, Font, sha

ROOT = Path(__file__).resolve().parents[1]
W, H, M = 842, 1191, 35
COLS, ROWS = 6, 12
COUNT = COLS * ROWS
TOP, BOTTOM = 132, 1128
CW, RH = (W - 2 * M) / COLS, (BOTTOM - TOP) / ROWS
PANEL = '#edf2f8'
CHAPTERS = {
    'script': 'Script',
    'bold-script': 'Bold script',
    'fraktur': 'Fraktur',
    'bold-fraktur': 'Bold Fraktur',
    'double-struck': 'Double-struck',
    'monospace': 'Monospace',
    'chancery': 'Chancery',
    'double-struck-italic': 'Double-struck italic',
    'math-upright': 'Upright mathematical sans',
    'math-italic': 'Mathematical italic',
    'math-bold': 'Mathematical bold',
    'math-bolditalic': 'Mathematical bold italic',
    'text': 'Text and figures',
    'smallcaps': 'Small capitals',
    'fraction': 'Fractions',
    'special': 'Regional forms and alternates',
    'extended': 'Extended Latin',
    'historical': 'Historical Latin',
    'additional': 'Additional Latin',
    'phonetics': 'Phonetic transcription',
    'historicalgreek': 'Historical Greek',
    'slavonic': 'Extended Cyrillic',
    'titlo': 'Cyrillic marks',
    'devanagari': 'Devanagari',
    'matharabic': 'Arabic mathematical letters',
    'arabicsigns': 'Arabic signs and digits',
    'mark': 'Marks and accent components',
    'diacritics': 'Diacritics',
    'modsigns': 'Modifier letters and tones',
    'punctuation': 'Punctuation and currencies',
    'relations': 'Operators and relations',
    'arrows': 'Arrows and their components',
    'integrals': 'Integrals',
    'largeops': 'Large operators',
    'delimiters': 'Delimiters and assembly pieces',
    'stretch': 'Radicals and horizontal constructions',
    'supplements': 'Supplementary signs',
    'technical': 'Technical symbols',
    'pictorial': 'Shapes and pictorial signs',
    'boxrules': 'Box rules',
    'separator': 'Separators',
    'control': 'Visible controls',
    'spaces': 'Spaces and invisible controls',
}
VIEWS = [
    ('Roman', 400, 100, 0, 14),
    ('Italic', 400, 100, 0, 14),
    ('Roman', 100, 62.5, -100, 72),
    ('Italic', 900, 62.5, 150, 6),
]


def read(path, key):
    with path.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    index = {r[key]: r for r in rows}
    if len(index) != len(rows):
        raise ValueError(f'Duplicate {key} in {path}')
    return index


def label_face(path):
    """Select the supplied file without installing it or resolving a family name."""
    ffi = cairo.ffi
    ffi.cdef(
        """
        void *FcFreeTypeQuery(const char *, unsigned int, void *, int *);
        void FcPatternDestroy(void *);
        cairo_font_face_t *cairo_ft_font_face_create_for_pattern(void *);
        """,
        override=True,
    )
    fc = ffi.dlopen(find_library('fontconfig') or 'libfontconfig.so.1')
    cr = ffi.dlopen(find_library('cairo') or 'libcairo.so.2')
    pattern = fc.FcFreeTypeQuery(bytes(path.resolve()), 0, ffi.NULL, ffi.new('int *'))
    if pattern == ffi.NULL:
        raise ValueError(f'Cannot load {path}')
    try:
        pointer = cr.cairo_ft_font_face_create_for_pattern(pattern)
        return cairo.FontFace._from_pointer(pointer, incref=False)
    finally:
        fc.FcPatternDestroy(pattern)


def source_order(row):
    """Within a hand, put related index sizes together and keep case order."""
    base = row['character']
    cp = ord(base[0]) if base else 0x110000
    return (
        cp,
        row['variant'],
        row['position'],
        row['glyph'].split('.ssty')[0],
        int(row['level']),
        int(row['gid']),
    )


def sources(fonts, review):
    meta = json.loads((review / 'summary.json').read_text())
    rows, faces = {}, []
    for slant, weight, width, grade, optical in VIEWS:
        path = fonts / 'variable' / Path(meta['styles'][slant]['file']).name
        f = Font(path)
        h = f.font
        if slant not in rows:
            if sha(path) != meta['styles'][slant]['sha256']:
                raise ValueError(f'Run make catalog for {path.name} before printing')
            data = read(review / (slant + '.tsv'), 'glyph')
            if len(data) != f.face.glyph_count:
                raise ValueError(f'Incomplete {slant} inventory')
            for n, r in data.items():
                if h.glyph_to_string(int(r['gid'])) != n:
                    raise ValueError(f'Unexpected glyph order at {n} in {slant}')
            rows[slant] = data
        h.set_variations(dict(wght=weight, wdth=width, GRAD=grade, opsz=optical))
        faces.append((h, rows[slant]))
    labels = fonts / 'static/Anodyne-Regular.ttf'
    if Font(labels).version != meta['version']:
        raise ValueError('The label font is from a different release')
    return meta, rows, faces, labels


def group(rows):
    by_hand = defaultdict(list)
    by_note = defaultdict(list)
    for name in set().union(*rows.values()):
        current = [r[name] for r in rows.values() if name in r]
        row = dict(current[0])
        for key in ('notes', 'Unicode'):
            row[key] = ' '.join(dict.fromkeys(x for r in current for x in r[key].split()))
        by_hand[row['hand']].append(row)
        for k, note in enumerate(row['notes'].split()):
            by_note[note].append((k, row['level'], not row['Unicode'], len(name), name))
    if missing := by_hand.keys() - CHAPTERS.keys():
        raise ValueError(f'Assign new drawing groups to the contents page {missing}')
    parts = {k: sorted(by_hand[k], key=source_order) for k in CHAPTERS if by_hand[k]}
    examples = {k: min(v)[-1] for k, v in by_note.items()}
    return parts, examples


def rgb(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


class Book:
    def __init__(self, path, meta, labels):
        self.surface = cairo.PDFSurface(str(path), W, H)
        # The link annotations and their destinations exceed 65,535 PDF
        # objects. A classic cross-reference table keeps their full indices
        # when Cairo would otherwise put them all in one object stream.
        self.surface.restrict_to_version(cairo.PDF_VERSION_1_4)
        self.version = meta['version']
        self.surface.set_metadata(
            cairo.PDF_METADATA_TITLE, f'Anodyne {self.version} · Glyphs and drawing notes'
        )
        epoch = json.loads((ROOT / 'sources/source-lock.json').read_text())['source_date_epoch']
        stamp = datetime.fromtimestamp(epoch, timezone.utc).isoformat()
        self.surface.set_metadata(cairo.PDF_METADATA_CREATE_DATE, stamp)
        self.surface.set_metadata(cairo.PDF_METADATA_MOD_DATE, stamp)
        self.c = cairo.Context(self.surface)
        options = cairo.FontOptions()
        options.set_hint_metrics(cairo.HINT_METRICS_OFF)
        options.set_hint_style(cairo.HINT_STYLE_NONE)
        self.c.set_font_options(options)
        self.c.set_font_face(label_face(labels))
        self.links = 0
        self.number = 1

    def outline(self, name):
        self.surface.add_outline(cairo.PDF_OUTLINE_ROOT, name, f'page={self.number}')

    def rule(self, x, y, w, h=0.54, color=FAINT):
        self.c.set_source_rgb(*rgb(color))
        self.c.rectangle(x, y, w, h)
        self.c.fill()

    def text(self, s, x, y, size, color=INK, right=False, limit=None, dest=None):
        """Keep glyph identifiers and references searchable in the PDF."""
        c = self.c
        c.set_font_size(size)
        w = c.text_extents(s)[4]
        scale = min(1.0, limit / w) if limit and w else 1.0
        if right:
            x -= scale * w
        if x < M - 1 or x + w * scale > W - M + 1 or y > H - 12 or y < 16:
            raise ValueError(f'Label exceeds print margin on page {self.number}: {s}')
        c.save()
        c.set_source_rgb(*rgb(color))
        c.translate(x, y)
        c.scale(scale, 1)
        c.move_to(0, 0)
        c.show_text(s)
        c.restore()
        if dest:
            self.link(dest, x - 1, y - size, w * scale + 2, size * 1.36)
        return x + w * scale

    def link(self, target, x, y, w, h):
        page, dest_x, dest_y = target
        if not (1 <= page <= self.pages and 0 <= dest_x < W and 0 <= dest_y < H):
            raise ValueError(f'Link on page {self.number} points outside the book')
        self.links += 1
        self.c.tag_begin(
            cairo.TAG_LINK,
            f'page={page} pos=[{dest_x:g} {dest_y:g}] rect=[{x:g} {y:g} {w:g} {h:g}]',
        )
        self.c.tag_end(cairo.TAG_LINK)

    def title(self, title, caption):
        self.text(f'ANODYNE     /     {self.version}', M, 35, 11, COLOR)
        self.text('Glyphs and drawing notes', M + 158, 35, 11, MUTED)
        self.text(
            'Contents',
            W - M,
            35,
            11,
            COLOR,
            right=True,
            dest=(1, 0, 0) if self.number > 1 else None,
        )
        self.rule(M, 48, W - 2 * M, 1, INK)
        self.text(title, M, 89, 33, limit=500)
        self.text(caption, W - M, 88, 12, MUTED, right=True, limit=253)

    def end(self, label):
        self.rule(M, BOTTOM, W - 2 * M, 1, INK)
        self.text(label, M, 1155, 10.1, MUTED, limit=680)
        self.text(str(self.number), W - M, 1155, 12, right=True)
        self.c.show_page()
        self.number += 1

    def contents(self, parts, starts, note_start, meta):
        self.outline('Contents')
        total = sum(v['glyphs'] for v in meta['styles'].values())
        self.title('Every drawing', f'{total:,} entries in two slants')
        self.text('Find a name in the PDF, or select a chapter below.', M, 133, 18)
        self.text(
            'Each cell compares one glyph at four settings. From left to right', M, 164, 13, MUTED
        )
        self.rule(M, 181, W - 2 * M, 65, PANEL)
        for i, (style, w, d, g, o) in enumerate(VIEWS):
            x = M + 12 + i * (W - 2 * M) / 4
            self.text(f'{i + 1}   {style}', x, 205, 15, COLOR if i >= 2 else INK)
            self.text(f'{w}   /   {d:g}   /   {g}   /   {o}', x, 229, 12)
        self.text(
            'The numbers give weight, width, grade and optical size. A star marks a reduced scale for the entire cell.',
            M,
            271,
            12.2,
            MUTED,
        )
        self.text(
            'The first line below each drawing gives its code points or feature, then the Roman and Italic glyph IDs.',
            M,
            291,
            12.2,
            MUTED,
        )
        self.text(
            'A dash means the name is absent in that slant. Blue ticks show the advance of an empty character.',
            M,
            311,
            12.2,
            MUTED,
        )
        self.text(
            'Select a note number for the assessment. Its heading links back to a representative drawing.',
            M,
            331,
            12.2,
            MUTED,
        )
        self.text('Drawing groups', M, 381, 24)
        self.text('Names   /   First page', W - M, 379, 11.5, MUTED, right=True)
        items = [(CHAPTERS[hand], len(rows), starts[hand]) for hand, rows in parts.items()]
        items.append(('Drawing notes', meta['notes'], note_start))
        size = (len(items) + 1) // 2
        col_width = (W - 2 * M - 32) / 2
        for i, (s, count, page) in enumerate(items):
            col, row = divmod(i, size)
            x, y = M + (col_width + 32) * col, 401 + row * 32
            self.rule(x, y, col_width)
            self.text(s, x, y + 22, 14.2, limit=col_width - 112)
            self.text(f'{count:,}', x + col_width - 64, y + 22, 12.6, MUTED, right=True)
            self.text(str(page), x + col_width - 5, y + 22, 13.8, COLOR, right=True)
            self.link((page, 0, 0), x, y, col_width, 32)
        self.end(
            'For the comparison with 0.700, control points, component offsets and arbitrary settings, use the glyph viewer.'
        )

    def draw(self, views, name, x, y):
        """Use one scale and baseline per cell. Small accents retain their height."""
        glyphs = []
        span, bottom, top = 0, 0, 0
        for h, data in views:
            if name not in data:
                glyphs.append(None)
                continue
            row = data[name]
            gid = int(row['gid'])
            ext = h.get_glyph_extents(gid)
            empty = row['type'] == 'empty'
            if empty:
                x0, x1, y0, y1 = 0, h.get_glyph_h_advance(gid), 0, 0
            else:
                if not ext or not ext.width or not ext.height:
                    raise ValueError(f'No ink in {name}')
                x0, y1 = ext.x_bearing, ext.y_bearing
                x1, y0 = x0 + ext.width, y1 + ext.height
            span = max(span, x1 - x0)
            bottom, top = min(bottom, y0), max(top, y1)
            glyphs.append((h, gid, (x0 + x1) / 2, empty))
        scale = min(0.027, 27 / max(1, span), 35 / max(1, top - bottom))
        baseline = y + min(52 + bottom * scale, max(43.6, 17 + top * scale))
        c = self.c
        for i, g in enumerate(glyphs):
            cx = x + (i + 0.5) * CW / 4
            if g is None:
                self.rule(cx - 3.5, y + 34, 7, 0.82, MUTED)
                continue
            h, gid, mid, empty = g
            if empty:
                half = mid * scale
                self.rule(cx - half, y + 36, 2 * half, 0.48, COLOR)
                for dx in {-half, half}:
                    self.rule(cx + dx, y + 33, 0.6, 6, COLOR)
                continue
            c.save()
            c.translate(cx - mid * scale, baseline)
            c.scale(scale, -scale)
            c.set_source_rgb(*rgb(INK if i < 2 else COLOR))
            h.draw_glyph_with_pen(gid, CairoPen(None, c))
            c.fill()
            c.restore()
        return scale < 0.02699

    def grid(self, hand, start, rows, views, targets):
        if not start:
            self.outline(CHAPTERS[hand])
        current = rows[start : start + COUNT]
        self.title(
            CHAPTERS[hand], f'{start + 1:,}–{start + len(current):,}   /   {len(rows):,} names'
        )
        self.text('Roman     Italic', M, 117, 11)
        self.text('Thin display     Black italic caption', M + 108, 117, 11, COLOR)
        self.text(
            'Code or feature     /     Roman and Italic glyph IDs',
            W - M,
            117,
            10.5,
            MUTED,
            right=True,
        )
        for i in range(COLS - 1):
            self.rule(M + (i + 1) * CW, TOP, 0.44, RH * ((len(current) - 1) // COLS + 1))
        for i, r in enumerate(current):
            row, col = divmod(i, COLS)
            x, y = M + col * CW, TOP + row * RH
            if not col:
                self.rule(M, y, W - 2 * M)
            n = r['glyph']
            smaller = self.draw(views, n, x, y)
            self.text(n, x + 5, y + 12, 8.6, limit=CW - (17 if smaller else 10))
            if smaller:
                self.text('*', x + CW - 4, y + 12, 10, MUTED, right=True)
            ids = ' / '.join(data[n]['gid'] if n in data else '–' for _, data in views[:2])
            self.text(ids, x + CW - 5, y + 63, 7.7, MUTED, right=True)
            id_width = self.c.text_extents(ids)[4]
            level = r['level']
            label = r['Unicode'] or (
                f'ssty {level}' if level != '0' else r['features'] or r['type']
            )
            self.text(label, x + 5, y + 63, 7.7, MUTED, limit=CW - 16 - id_width)
            at = self.text('Notes', x + 5, y + 76, 7.8, MUTED)
            links = r['notes'].split()
            size = min(7.9, (CW - 42) / max(1, sum(len(k) for k in links) * 0.6))
            for k in links:
                at = self.text(k, at + 3, y + 76, size, COLOR, dest=targets[k])
            if at > x + CW - 1:
                raise ValueError(f'Note references for {n} exceed their column')
        self.end(
            'The four drawings share a scale inside each cell. A star marks a reduction. Select a blue number for the corresponding note.'
        )

    def note_layout(self, notes, first):
        pages = [[]]
        width = (W - 2 * M - 28) / 2
        y, col = TOP + 1, 0
        self.c.set_font_size(9.8)
        targets = {}
        for note, r in notes.items():
            lines = []
            text = ''
            for word in r['text'].split():
                trial = f'{text} {word}'.strip()
                if text and self.c.text_extents(trial)[4] > width - 3:
                    lines.append(text)
                    text = word
                else:
                    text = trial
            lines.append(text)
            height = 28 + 12.5 * len(lines)
            if y + height > BOTTOM:
                y = TOP + 1
                col += 1
                if col == 2:
                    col = 0
                    pages.append([])
            x = M + col * (width + 28)
            targets[note] = (first + len(pages) - 1, x - 5, y - 10)
            pages[-1].append((note, r, lines, x, y, width))
            y += height
        return pages, targets

    def notes(self, items, examples, cells):
        self.title('Drawing notes', f'{items[0][0]}–{items[-1][0]}')
        self.text('Select the blue name to return to a drawing.', M, 117, 11, COLOR)
        self.text('Source file and line', W - M, 117, 10.5, MUTED, right=True)
        for k, r, lines, x, y, w in items:
            self.rule(x, y, w)
            self.text(k, x, y + 13, 9.5, MUTED)
            name = examples[k]
            self.text(name, x + 31, y + 13, 10.2, COLOR, limit=177, dest=cells[name])
            ref = Path(r['source']).name + '   /   ' + r['line']
            self.text(ref, x + w, y + 13, 8.5, MUTED, right=True, limit=w - 212)
            for i, line in enumerate(lines):
                self.text(line, x, y + 28 + i * 12.5, 9.8, limit=w)
        self.end(
            'Related letters, composites and size variants can share observations. The full cross-references are in the glyph viewer.'
        )


def draw(fonts, review, path):
    meta, rows, views, labels = sources(fonts, review)
    parts, examples = group(rows)
    notes = read(review / 'Notes.tsv', 'id')
    if notes.keys() != examples.keys() or len(notes) != meta['notes']:
        raise ValueError('Drawing notes and glyph references disagree')
    book = Book(path, meta, labels)
    starts, cells = {}, {}
    sheets = []
    for key, group_rows in parts.items():
        starts[key] = len(sheets) + 2
        for start in range(0, len(group_rows), COUNT):
            page = len(sheets) + 2
            sheets.append((key, start, group_rows))
            for i, r in enumerate(group_rows[start : start + COUNT]):
                row, col = divmod(i, COLS)
                cells[r['glyph']] = page, M + col * CW, TOP + row * RH
    first = len(sheets) + 2
    pages, targets = book.note_layout(notes, first)
    book.pages = len(sheets) + 1 + len(pages)
    book.contents(parts, starts, first, meta)
    print(f'{len(cells):,} names · {len(sheets)} sheets · {len(pages)} pages of notes', flush=True)
    for key, start, group_rows in sheets:
        if start == 0:
            print(f'{book.number:>3}   {CHAPTERS[key]} · {len(group_rows):,}', flush=True)
        book.grid(key, start, group_rows, views, targets)
    book.outline('Drawing notes')
    for page in pages:
        book.notes(page, examples, cells)
    book.surface.finish()
    verify_text(path, cells, targets, book.pages)
    return dict(
        version=meta['version'],
        pages=book.number - 1,
        names=len(cells),
        notes=len(notes),
        first_note_page=first,
        chapters=starts,
        views=VIEWS,
        links=book.links,
        sources={s: info['sha256'] for s, info in meta['styles'].items()},
        labels=sha(labels),
        inventory={name: sha(review / name) for name in ('Roman.tsv', 'Italic.tsv', 'Notes.tsv')},
        sha256=sha(path),
    )


def verify_text(path, cells, targets, count):
    """Check that every label and note number can be found on its own page."""
    extracted = subprocess.run(
        ['pdftotext', '-raw', '-enc', 'UTF-8', path, '-'], check=True, capture_output=True
    )
    text = extracted.stdout.decode('utf-8').split('\f')
    if len(text) < count or b'Syntax Error' in extracted.stderr:
        raise ValueError(f'Incomplete text in {path} {extracted.stderr.decode("utf-8", "replace")}')
    words = [set(page.split()) for page in text]
    for name, (page, _, _) in cells.items():
        if name not in words[page - 1]:
            raise ValueError(f'Cannot search for glyph {name} on page {page}')
    for number, (page, _, _) in targets.items():
        if number not in words[page - 1]:
            raise ValueError(f'Cannot search for note {number} on page {page}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument('--review', type=Path, default=ROOT / 'review')
    parser.add_argument('--out', type=Path, default=ROOT / 'build/dist/Anodyne-glyphs.pdf')
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        path = Path(temp) / args.out.name
        info = draw(args.fonts, args.review, path)
        report = subprocess.run(
            ['pdfinfo', path],
            check=True,
            capture_output=True,
            text=True,
            env=dict(os.environ, LC_ALL='C'),
        )
        count = re.search(r'^Pages:\s+(\d+)', report.stdout, re.M)
        if not count or int(count[1]) != info['pages'] or 'Syntax Error' in report.stderr:
            raise ValueError(f'Cannot verify the PDF page tree: {report.stderr}')
        path.replace(args.out)
        args.out.with_suffix('.json').write_text(json.dumps(info, indent=2) + '\n')
        print(f'{args.out} · {info["pages"]} pages · {info["sha256"]}')


if __name__ == '__main__':
    main()
