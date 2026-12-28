#!/usr/bin/env python3
"""Build a vector proof using only the actual Anodyne fonts and their layout data."""

from __future__ import annotations

import argparse
from pathlib import Path
import json
from datetime import datetime, timezone
from string import ascii_uppercase, ascii_lowercase
from itertools import product
import cairocffi as cairo
from fontTools.pens.cairoPen import CairoPen

from build import VERSION
from proof_sheet import PAPER, INK, MUTED, FAINT, COLOR, Font, encodings, load_faces

ROOT = Path(__file__).resolve().parents[1]

W, H = 1120, 1370


def paint(ctx, color):
    ctx.set_source_rgb(*(v / 255 for v in bytes.fromhex(color[1:])))


class Page:
    def __init__(self, surface, faces, scale=1):
        self.c = cairo.Context(surface)
        self.c.scale(scale, scale)
        self.faces = faces
        self.page = 0
        paint(self.c, PAPER)
        self.c.paint()

    def text(
        self, t, x, y, size, weight=400, face='r', color=INK, limit=None, align='left', **variations
    ):
        f = self.faces[face]
        run = f.shape(t, weight=weight, **variations)
        advance = sum(p.x_advance for _, p in run)
        factor = size / 1000 if not limit else min(size / 1000, limit / max(1, advance))
        if align == 'right':
            x -= advance * factor
        if align == 'center':
            x -= advance * factor / 2
        c = self.c
        c.save()
        paint(c, color)
        c.translate(x, y)
        c.scale(factor, -factor)
        pos = x
        for g, p in run:
            if self.page:
                box = f.font.get_glyph_extents(g.codepoint)
                if box and box.width:
                    left = pos + factor * (p.x_offset + box.x_bearing)
                    u = y - factor * (p.y_offset + box.y_bearing)
                    r = left + factor * box.width
                    b = u - factor * box.height
                    if min(left, W - r, u, HEIGHT - b) < 19:
                        raise ValueError(
                            f'Print margin on page {self.page} for {t!r} at {left, u, r, b}'
                        )
            pos += p.x_advance * factor
            c.save()
            c.translate(p.x_offset, p.y_offset)
            c.new_path()
            f.font.draw_glyph_with_pen(g.codepoint, CairoPen(None, c))
            c.fill()
            c.restore()
            c.translate(p.x_advance, p.y_advance)
        c.restore()
        return x + factor * advance

    def pair(self, text, before, after, y, size, face, width_limit, **variations):
        """Apply the same size to both releases, including wide strings."""
        samples = [('o' + face, before), (face, after)]
        advances = [
            sum(p.x_advance for _, p in self.faces[key].shape(text, **variations))
            for key, _ in samples
        ]
        fitted = min(size, 1000 * width_limit / max(1, *advances))
        for key, x in samples:
            self.text(text, x, y, fitted, face=key, **variations)

    def rule(self, y, x=55, end=W - 55, color=FAINT, width=1):
        c = self.c
        paint(c, color)
        c.set_line_width(width)
        c.move_to(x, y)
        c.line_to(end, y)
        c.stroke()


def comparison(page):
    t = page.text
    t('Anodyne', 51, 117, 99, 560, optical=48)
    t('DRAWING PROOF', W - 55, 69, 18, 560, color=COLOR, align='right')
    t('Roman and alternate alphabets', W - 55, 110, 24, 450, color=MUTED, align='right')
    page.rule(160, color=INK, width=1.6)
    x1, x2 = 246, 672
    t('Setting', 55, 203, 21, 510, color=MUTED)
    t('0.700', x1, 203, 23, 560, color=MUTED)
    t(VERSION, x2, 203, 23, 610, color=COLOR)
    rows = [
        ('Thin', 'b d p q S a', 67, dict(weight=100, optical=32)),
        ('Black condensed', 'Anodyne 46', 65, dict(weight=900, width=62.5, grade=85, optical=8)),
        ('Italics', 'Rainfall Ω', 67, dict(weight=480, optical=28)),
        ('Script', 'ΑΒΗΞ αβφ', 62, dict(features={'ss08': 1})),
        ('Bold script', 'ΓΕΚΛ ζηω', 62, dict(features={'ss09': 1})),
        ('Fraktur', 'ΑΓΘΜ βγκ', 62, dict(features={'ss10': 1})),
        ('Bold Fraktur', 'ΒΖΝΣ ξφψ', 62, dict(features={'ss11': 1})),
        ('Double-struck', 'ΔΘΠΦ αζη', 62, dict(features={'ss12': 1})),
        ('Monospace', 'ΓΞΠΨ βλω', 62, dict(features={'ss13': 1})),
        ('Chancery', 'ΑΗΜΞ ϑρυ', 62, dict(features={'ss14': 1})),
    ]
    for j, (label, letters, size, kw) in enumerate(rows):
        y = 234 + 102 * j
        page.rule(y)
        t(label, 55, y + 57, 19, 510, color=MUTED, limit=173)
        page.pair(letters, x1, x2, y + 71, size, 'i' if j == 2 else 'r', 380, **kw)
    page.rule(1254, color=INK, width=1.5)
    t('Four axes', 55, 1309, 21, 570, color=COLOR)
    t('Weight    Width    Grade    Optical size', 214, 1309, 21, 410)
    t('72 masters per slant', W - 55, 1309, 21, 450, color=MUTED, align='right')


def changes(p):
    """Compare the default and one revealing master at a shared scale."""
    t = p.text
    t('Joins and counters', 52, 94, 64, 570, optical=40)
    t('ANODYNE', W - 55, 60, 19, 590, color=COLOR, align='right')
    t('Roman   /   Seven alphabets', W - 55, 94, 22, 440, color=MUTED, align='right')
    p.rule(134, color=INK, width=1.6)
    x = (352, 542, 766, 956)
    t('Axis settings', 55, 175, 22, 550)
    t('0.700', 447, 175, 26, 550, color=MUTED, align='center')
    t(VERSION, 861, 175, 26, 580, color=COLOR, align='center')
    t('wght   wdth   GRAD   opsz', 55, 211, 15, 440, color=MUTED)
    for j, u in enumerate(x):
        t('Default' if j % 2 == 0 else 'Selected', u, 211, 20, 430, color=MUTED, align='center')
    descriptions = [
        ('Script', 'A', '𝒜', (400, 100, -100, 14)),
        ('Bold script', 'A', '𝓐', (400, 62.5, 150, 14)),
        ('Fraktur', 'V', '𝔙', (100, 100, 0, 14)),
        ('Bold Fraktur', 'Q', '𝕼', (100, 100, 0, 14)),
        ('Double-struck', 'x', '𝕩', (700, 100, -100, 72)),
        ('Monospace', 'M', '𝙼', (700, 100, 0, 72)),
        ('Chancery', 'ἆ', 'ἆ', (400, 62.5, 150, 6)),
    ]
    for j, (label, char, text, setting) in enumerate(descriptions):
        y = 235 + 144 * j
        p.rule(y)
        t(label, 55, y + 49, 24, 570, limit=153)
        t(char, 237, y + 49, 26, 450, color=COLOR, align='right')
        t(
            '   '.join(str(v).replace('-', '−') for v in setting),
            55,
            y + 94,
            18,
            420,
            color=MUTED,
            limit=184,
        )
        for k, pos in enumerate(x):
            kw = dict(zip(('weight', 'width', 'grade', 'optical'), setting)) if k % 2 else {}
            ftag = 'or' if k < 2 else 'r'
            if label == 'Chancery':
                kw['features'] = {'ss14': 1}
            t(
                text,
                pos,
                y + (122 if label == 'Chancery' else 108),
                122,
                face=ftag,
                align='center',
                color=MUTED if k < 2 else INK,
                **kw,
            )
    p.rule(1243, color=INK, width=1.5)
    t('Default', 55, 1292, 21, 560, color=COLOR)
    t('400   100   0   14', 55, 1325, 19, 450)
    t('Selected', 303, 1292, 21, 560, color=COLOR)
    t('Weight    Width    Grade    Optical size', 303, 1325, 19, 450)
    t('Same scale throughout', W - 55, 1325, 19, 460, align='right', color=MUTED)


# ISO A4. The comparison PNG above has a shorter aspect ratio for the web.
HEIGHT = 1584
SCALE = 595.28 / W
PALE = '#eaf0f0'
HAND_NAMES = {
    8: 'Script',
    9: 'Bold script',
    10: 'Fraktur',
    11: 'Bold Fraktur',
    12: 'Double-struck',
    13: 'Monospace',
    14: 'Chancery',
}
GREEK_CAPS = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
GREEK_LOWER = 'αβγδεζηθικλμνξοπρσςτυφχψω'
GREEK_FORMS = 'ϐ ϴ ϑ ϰ ϖ ϱ ϕ ϵ ∂ ∇'


def tag(hand):
    return {f'ss{hand:02d}': 1}


class Proof(Page):
    def __init__(self, surface, faces, maps, number, title, section):
        super().__init__(surface, faces, SCALE)
        self.page = number
        self.maps = maps
        surface.add_outline(cairo.PDF_OUTLINE_ROOT, title, f'page={number}')
        if number == 1:
            return
        t = self.text
        t('ANODYNE', 54, 65, 21, 680, optical=22)
        t(VERSION, 177, 65, 21, 480, color=COLOR)
        t(section.upper(), 1065, 65, 19, 600, align='right', color=COLOR)
        self.rule(89, color=INK, width=1.5)
        t(title, 52, 192, 79, 540, limit=1010, optical=46)
        self.rule(1485, color=INK, width=1.5)
        t('Anodyne', 55, 1532, 22, 590)
        t('Drawing proof', 164, 1532, 20, 440, color=MUTED)
        t(f'{number:02d}    /    28', 1065, 1532, 20, 540, align='right', color=COLOR)

    def label(self, s, x, y, **kwargs):
        return self.text(s, x, y, 20, 560, color=COLOR, **kwargs)

    def note(self, s, x, y, **kwargs):
        return self.text(s, x, y, 22, 405, color=MUTED, **kwargs)

    def panel(self, x, y, w, h, color=PALE):
        paint(self.c, color)
        self.c.rectangle(x, y, w, h)
        self.c.fill()

    def lead(self, a, b):
        self.note(a, 55, 254, limit=1000)
        self.note(b, 55, 286, limit=1000)

    def translate(self, style, s):
        alphabet = self.maps[style]
        return ''.join(alphabet[c] if c.isalpha() or c in alphabet else c for c in s)

    def hand(self, h, s, **options):
        features = tag(h)
        features.update(options.pop('features', {}))
        return self.text(s, features=features, **options)

    def paragraph(self, s, x, y, width, size, leading, **options):
        f = self.faces[options.get('face', 'r')]

        def length(value):
            run = f.shape(value, **{k: v for k, v in options.items() if k not in ('face', 'color')})
            return sum(p.x_advance for _, p in run) * size / 1000

        line = ''
        for word in s.split():
            next_line = (line + ' ' + word).lstrip()
            if line and length(next_line) > width:
                self.text(line, x, y, size, **options)
                y += leading
                line = word
            else:
                line = next_line
        if line:
            self.text(line, x, y, size, **options)
        return y

    def glyph(self, code, center, baseline, size, face='r', color=INK):
        """Draw a MATH variant or assembly part by index without Unicode substitution."""
        f = self.faces[face].font
        ctx = self.c
        ctx.save()
        paint(ctx, color)
        ctx.translate(center, baseline)
        ctx.scale(size / 1000, -size / 1000)
        ctx.translate(-f.get_glyph_h_advance(code) / 2, 0)
        ctx.new_path()
        f.draw_glyph_with_pen(code, CairoPen(None, ctx))
        ctx.fill()
        ctx.restore()

    def finish(self):
        self.c.show_page()


def cover(p):
    t = p.text
    p.label('TYPE SPECIMEN', 55, 77)
    t(VERSION, 1065, 77, 25, 590, align='right')
    p.rule(108, color=INK, width=1.7)
    t('Anodyne', 43, 337, 256, 610, limit=1027, optical=72)
    t('Roman and Italic', 55, 462, 38, 440)
    t('Four axes   /   Seven alternate alphabets', 1065, 462, 27, 430, align='right', color=MUTED)
    p.panel(0, 529, W, 721, COLOR)
    # Repeating the same letters isolates the changes of pen and proportion.
    for i, h in enumerate(HAND_NAMES):
        x = 126 + i * 144
        p.hand(h, 'A', x=x, y=788, size=170, align='center', color=PAPER, optical=60, limit=136)
        p.hand(
            h, 'φ', x=x, y=1014, size=170, align='center', color=PAPER, optical=60, limit=133
        )
        t(HAND_NAMES[h], x, 1162, 19, 530, align='center', color=PAPER, limit=132)
    t('A typeface for text and mathematics', 55, 1376, 49, 525, optical=42, limit=1000)
    p.rule(1453, color=INK, width=1.5)
    t('Weight     Width     Grade     Optical size', 55, 1515, 25, 460)
    t('72 masters per slant', 1065, 1515, 25, 460, color=COLOR, align='right')


def guide(p):
    t = p.text
    p.lead(
        'The two columns show the same letters at the default setting of each release.',
        'Follow the curves of b and d, the cut of the Fraktur capitals and the eyes of the doubled strokes.',
    )
    for x, label in [(272, '0.700'), (688, VERSION)]:
        p.label(label, x, 365)
    rows = [
        ('Roman', 'b d p q a g 6', 'r', {}),
        ('Italic', 'R a y Q j ξ', 'i', {}),
        ('Script', 'ΑΒΗΞ αβφ', 'r', tag(8)),
        ('Fraktur', 'ΑΓΘΜ βγκ', 'r', tag(10)),
        ('Double-struck', 'ΔΘΠΦ αζη', 'r', tag(12)),
    ]
    for i, (label, s, face, ft) in enumerate(rows):
        y = 391 + i * 113
        p.rule(y)
        t(label, 55, y + 64, 23, 490)
        p.pair(s, 272, 688, y + 79, 65, face, 360, features=ft)
    p.rule(958, color=INK)
    t('Inside the proof', 55, 1055, 49, 550, optical=38)
    for i, (number, title) in enumerate(
        [
            ('03–04', 'Master grids'),
            ('05–07', 'Weight, width, size and grade'),
            ('08–09', 'Reading sizes'),
            ('10–15', 'Letters, scripts and figures'),
            ('16', 'Mathematical identifiers'),
            ('17–23', 'Seven alternate alphabets'),
            ('24–27', 'Operators and symbols'),
            ('28', 'Glyph review'),
        ]
    ):
        x = 55 + (i // 4) * 516
        y = 1143 + (i % 4) * 84
        p.rule(y - 48, x, x + 482)
        p.label(number, x, y)
        t(title, x + 108, y, 26, 450, limit=365)


def masters(p, face):
    t = p.text
    p.lead(
        'Read across a row to compare grades at each width. All 72 drawings use the same print size.',
        'The first number at the left gives weight. The second gives optical size in points.',
    )
    start = 196
    cell = (1065 - start) / 6
    p.label('wght   opsz', 55, 401)
    for i, width in enumerate([100, 62.5]):
        t(f'Width {width}%', start + cell * (1.5 + i * 3), 354, 24, 490, align='center')
        for j, g in enumerate(['−100', '0', '+150']):
            p.label(g, start + cell * (j + 0.5 + i * 3), 401, align='center')
    for row, (w, o) in enumerate(product([100, 400, 700, 900], [6, 14, 72])):
        y = 428 + row * 85
        first = row % 3 == 0
        if row in (3, 4, 5, 9, 10, 11):
            p.panel(55, y, 1010, 85)
        if first:
            p.rule(y, color=INK)
        t(str(w), 65, y + 52, 21, 570 if first else 410, color=INK if first else MUTED)
        t(str(o), 172, y + 52, 21, 440, align='right', color=MUTED)
        for col, (d, g) in enumerate(product([100, 62.5], [-100, 0, 150])):
            t(
                'Agφ6',
                start + cell * (col + 0.5),
                y + 57,
                46,
                w,
                face=face,
                width=d,
                grade=g,
                optical=o,
                align='center',
            )
    p.rule(1448, color=INK)


def weights(p):
    t = p.text
    p.lead(
        'The thinnest weights need an unbroken join on the arch of n and at the shoulder of r.',
        'In Black, the eye of e and the lower bowl of a need enough white to stay distinct.',
    )
    p.label('ROMAN', 182, 379)
    p.label('ITALIC', 656, 379)
    for i, w in enumerate(range(100, 901, 100)):
        y = 412 + i * 114
        p.rule(y)
        t(str(w), 55, y + 65, 23, 550, color=COLOR)
        for face, x in [('r', 180), ('i', 654)]:
            t('Oranges', x, y + 80, 84, w, face, limit=390, optical=32)
    p.rule(1438)


def widths(p):
    t = p.text
    p.lead(
        'Both sides of the arch move as the width changes. Watch the space within m,',
        'the joining diagonal of k and the leg of R as the letters become narrower.',
    )
    for i, d in enumerate([100, 87.5, 75, 62.5]):
        y = 363 + i * 268
        p.rule(y)
        p.label(f'{d:g}%', 55, y + 52)
        t('Remaking 46', 203, y + 114, 108, 430, width=d, optical=36)
        t('Remaking 46', 203, y + 222, 108, 815, face='i', width=d, optical=36)
    p.rule(1435)


def optical(p):
    t = p.text
    p.lead(
        'These rows show the optical drawings at equal magnification. In the caption cut the',
        'counters open, the lowercase grows and the letters stand farther apart.',
    )
    for i, (o, title) in enumerate([(6, 'Caption'), (14, 'Text'), (72, 'Display')]):
        y = 356 + i * 242
        p.rule(y)
        p.label(title, 55, y + 50)
        p.note(f'{o} pt', 55, y + 87)
        p.rule(y + 178, 226, 1065)
        t('Rea 6īα', 222, y + 178, 183, 440, optical=o, limit=810)
    p.rule(1082, color=INK)
    t('Grade', 55, 1160, 45, 540)
    p.note('At a fixed weight the line endings hold as the strokes darken.', 235, 1158, limit=825)
    for i, g in enumerate([-100, 0, 150]):
        y = 1242 + i * 85
        p.label(['−100', '0', '+150'][i], 55, y - 7)
        t('Signal, station, quarter past six.', 226, y, 56, 410, grade=g, optical=21, limit=826)


ROMAN_STORY = (
    'At six, Mina unlocked the back door and wheeled the cases of type into the light. The south windows looked on to a yard where the baker set his trays to cool. On a still day the room smelled of hot bread by half past seven.',
    'She put a narrow strip of paper alongside the stick. The first line gave the date. On the second she set the name of the boat, letter by letter, until the last space was just wide enough for a thin piece of brass.',
    'Outside, a bicycle bell sounded twice. A boy came up the stairs carrying a rolled chart under his arm. He put it on the stone and held down the corners while she found a pair of weights.',
    'The harbour on the map was smaller than her hand. Beyond the jetty, a row of pencilled numbers followed the channel to a little cross in the bay. A dark print of a thumb covered the year.',
)
ITALIC_STORY = (
    'The envelope had come from a new address, though I knew the writing at once. There was the tall R in River Street, its foot drawn all the way under the next letter. The stamps showed three birds in flight.',
    'Inside was the smallest book I had ever seen. Each of its eight pages bore a single view of the island, taken from the very same spot at the end of the pier.',
    'I opened it out on the kitchen table. In the first picture a fishing boat was pulling away from shore. Three pages later it passed the old red buoy. In the last there was only a thin white line on the water.',
    'I folded the book up again. In the lower corner of the cover she had written the time in pencil, down to the minute. I found my coat and went to catch the ferry.',
)


def reading(p, face):
    t = p.text
    italic = face == 'i'
    story = ITALIC_STORY if italic else ROMAN_STORY
    p.label('DISPLAY     /     58 PT', 55, 273)
    t(
        'A letter from home' if italic else 'The harbour chart',
        48,
        404,
        110,
        550,
        face,
        optical=58,
        limit=1002,
    )
    p.rule(461)
    p.label('TEXT     /     15 PT', 55, 526)
    y = p.paragraph(story[0], 55, 603, 1000, 29, 44, face=face, optical=15)
    p.paragraph(story[1], 55, y + 68, 1000, 29, 44, face=face, optical=15)
    p.rule(930)
    for i, (size, opsz, weight, title) in enumerate(
        [(21, 11, 400, '11 PT     /     REGULAR'), (19, 10, 540, '10 PT     /     MEDIUM')]
    ):
        x = 55 + i * 527
        p.label(title, x, 998)
        y = p.paragraph(
            story[2], x, 1056, 477, size, 1.48 * size, face=face, weight=weight, optical=opsz
        )
        p.paragraph(
            story[3],
            x,
            y + size * 2.35,
            477,
            size,
            1.48 * size,
            face=face,
            weight=weight,
            optical=opsz,
        )


def variants(p):
    t = p.text
    p.lead(
        'Compare the same sequence with one switch enabled. The last line has all four',
        'capital Eng forms in order, from the default to the third alternate.',
    )
    p.label('FEATURE', 55, 362)
    p.label('DEFAULT', 335, 362)
    p.label('ALTERNATE', 705, 362)
    rows = [
        ('ss15', 'Distinct I and l', 'Il1  Ἰλ  Іі'),
        ('cv03', 'Descending J', 'J Ĵ Ǉ Ǌ'),
        ('cv04', 'Tapered t', 't ť ţ ẗ'),
        ('cv06', 'Straight florin', 'ƒ  ƒ42'),
        ('cv07', 'Flat heel', 'a á ą ấ'),
        ('cv08', 'Closed phi', 'φ φίλη'),
        ('cv09', 'Medial beta', 'ϐ  ϐα'),
        ('dlig', 'Ligatures', 'ff fi fl ffi ffl ſt st'),
        ('smcp', 'Small capitals', 'Az ψή Щи'),
    ]
    for i, (key, label, s) in enumerate(rows):
        y = 385 + i * 102
        p.rule(y)
        t(key, 55, y + 47, 21, 590, color=COLOR)
        t(label, 55, y + 79, 19, 440, color=MUTED)
        for k, x in enumerate((335, 705)):
            t(s, x, y + 72, 54 if i != 7 else 42, face='r', features={key: k}, limit=354)
    p.rule(1303, color=INK)
    p.label('cv05', 55, 1362)
    p.note('Capital Eng', 55, 1405)
    for k in range(4):
        t('Ŋ', 339 + 185 * k, 1416, 106, features={'cv05': k})
        t(str(k), 446 + 185 * k, 1416, 19, color=MUTED)


def rows(p, items, top=360, height=179, baseline=120, size=61):
    for i, (label, s, opts) in enumerate(items):
        y = top + height * i
        p.rule(y)
        p.label(label, 55, y + 43)
        p.text(s, 56, y + baseline, size, limit=982, **opts)


def latin(p):
    p.lead(
        'A small change at the ear or a return on the last stem can distinguish two sounds.',
        'The lines below compare open bowls, turned letters, hooks and marks at different heights.',
    )
    rows(
        p,
        [
            ('LATIN EXTENDED', 'Æ æ Œ œ Ð ð Þ þ ẞ ß Ĳ ĳ Ŋ ŋ Ł ł', {}),
            ('TURNED AND OPEN', 'a ɐ ɑ ꭤ ɒ  e ə ɘ ɛ ɜ ɞ  o ɔ ɤ ɵ ɷ', {}),
            ('HOOKS AND RETURNS', 'ɓ ɗ ɠ ƙ ƥ ʠ  ɱ ᶆ ɲ ɳ  ʃ ʒ ʓ ᶚ', dict(face='i')),
            ('AFFRICATES AND TIES', 't͡ʃ  d͡ʒ  ʦ ʧ ʨ ʣ ʤ ʥ  k͡p  ɡ͡b', {}),
            ('LENGTH AND TONE', 'ˈaː  eˑ  ã  n̩  kʰ  ɹ̥  tʷ  ˥˧˩  ˩˧˥', dict(weight=620)),
            (
                'STACKED ACCENTS     /     VIETNAMESE',
                'Tấm   Tết   Tối   Tổ   Tình   Trường',
                dict(face='i', weight=700, width=76, grade=100, lang='vi'),
            ),
        ],
        height=181,
        baseline=126,
        size=59,
    )


def greek(p):
    t = p.text
    p.lead(
        'High signs can be restored on small capitals with ss06. The iota below the vowel',
        'can stand beside it with ss07. The two features can operate together.',
    )
    t(GREEK_CAPS, 55, 419, 60, 510, limit=1000)
    t(GREEK_LOWER, 55, 516, 60, limit=1000)
    t(GREEK_FORMS, 55, 614, 54, face='i', limit=995)
    p.rule(678, color=INK)
    for i, (caption, features) in enumerate(
        [
            ('Text', {}),
            ('Small capitals', {'smcp': 1}),
            ('smcp  +  ss06', {'smcp': 1, 'ss06': 1}),
            ('smcp  +  ss07', {'smcp': 1, 'ss07': 1}),
            ('All three', {'smcp': 1, 'ss06': 1, 'ss07': 1}),
        ]
    ):
        y = 707 + i * 104
        p.label(caption, 55, y + 60)
        t('ᾀ ᾅ ᾠ ᾗ ᾳ ῇ  ἄ ἔ ᾔ ῥ ᾱ̓́', 303, y + 68, 51, features=features, lang='el', limit=747)
        p.rule(y + 92)
    t('Γραφή  Γλώσσα  Τίτλος  Υπόθεση', 54, 1335, 60, face='i', lang='el', limit=993)
    t('Γραφή  Γλώσσα  Τίτλος  Υπόθεση', 54, 1432, 60, 675, width=82, lang='el', limit=993)


def cyrillic(p):
    t = p.text
    p.lead(
        'The low bowl of о fits below the bar in Го. The stress mark in Го́ needs its own space.',
        'Serbian and Macedonian select local letterforms by language in Italic.',
    )
    t('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ', 55, 426, 49, 560, limit=1000)
    t('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 55, 505, 52, limit=1000)
    p.rule(565, color=INK)
    for i, (lang, label, s) in enumerate(
        [
            ('ru', 'Russian', 'Гравюра   Го́род   Тихо   Тётя'),
            ('uk', 'Ukrainian', 'Ґрунт   Україна   Київ   Їжак'),
            ('bg', 'Bulgarian', 'Гъ̀би   Гъ́лъб   Тъ̀жен'),
            ('sr', 'Serbian', 'б г д п т    Град   Углед   Ђорђе'),
            ('mk', 'Macedonian', 'б г д п т    Ѓорѓи   Утро   Скопје'),
        ]
    ):
        y = 581 + i * 124
        p.label(label, 55, y + 72)
        t(s, 270, y + 78, 53, 440, face='i', lang=lang, limit=774)
        p.rule(y + 110)
    p.label('EXTENDED CYRILLIC', 55, 1270)
    t('Әә  Өө  Үү  Ңң  Ӂӂ  Ҳҳ  Ққ  Ҷҷ  Ѣѣ', 55, 1393, 64, 590, width=84, limit=995)


def devanagari(p):
    t = p.text
    p.lead(
        'The upright Devanagari drawings are shared by both slants. Compare the spaces below',
        'the headline, the clearance of the lower dots and the placement of signs above a cluster.',
    )
    for i, (w, d, g, title) in enumerate(
        [
            (100, 100, 0, 'THIN'),
            (400, 100, 0, 'REGULAR'),
            (700, 75, 0, 'BOLD CONDENSED'),
            (900, 62.5, 150, 'BLACK     /     GRADE +150'),
        ]
    ):
        y = 358 + i * 185
        p.rule(y)
        p.label(title, 55, y + 43)
        t(
            'किताब     शब्द     अक्षर     प्रकाश',
            55,
            y + 142,
            70,
            w,
            width=d,
            grade=g,
            lang='hi',
            limit=986,
        )
    p.rule(1099, color=INK)
    p.label('CONJUNCTS AND VOWEL SIGNS', 55, 1172)
    t('कि की कु कू कृ के कै को कौ कं कः', 55, 1273, 61, lang='hi', limit=980)
    t('क्ष  ज्ञ  श्र  च्छ  स्त्र  द्य  प्र  क्र  त्र  र्क', 55, 1397, 69, lang='hi', limit=980)


def figures(p):
    t = p.text
    p.lead(
        'Read the tabular columns vertically. Oldstyle figures have ascenders and descenders.',
        'The slash in the last line forms a fraction only between two strings of figures.',
    )
    for i, (name, ft) in enumerate(
        [
            ('Lining  ·  Tabular', {'tnum': 1, 'lnum': 1}),
            ('Oldstyle  ·  Tabular', {'onum': 1, 'tnum': 1}),
            ('Lining  ·  Proportional', {'pnum': 1}),
            ('Oldstyle  ·  Proportional', {'onum': 1, 'pnum': 1}),
            ('Slashed zero', {'zero': 1}),
            ('Superiors', {'sups': 1}),
            ('Inferiors', {'subs': 1}),
        ]
    ):
        y = 370 + i * 119
        p.rule(y)
        p.label(name, 55, y + 64)
        t('0123456789' if i != 4 else '0 100 2006 0', 354, y + 78, 70, features=ft, limit=686)
    p.rule(1203, color=INK)
    p.label('PRECOMPOSED', 55, 1285)
    t('¼ ½ ¾ ⅓ ⅔ ⅕ ⅛ ⅝ ⅞', 354, 1296, 56, limit=685)
    p.label('FRACTIONS    /    frac', 55, 1408)
    t('1/2   17/32   125/7   A/B', 354, 1425, 58, features={'frac': 1}, limit=688)


def identifiers(p):
    t = p.text
    p.lead(
        'The upright math alphabet keeps its posture in italic text. The italic a has one storey',
        'and the stroke of f descends below the line. Compare a with α and v with ν.',
    )
    for i, hand in enumerate(
        ('text', 'math-upright', 'math-bold', 'math-italic', 'math-bolditalic')
    ):
        y = 358 + i * 155
        p.rule(y)
        s = 'Aa Bf Gg Jj Rr Vv'
        p.label(
            ('Italic text', 'Upright math', 'Bold math', 'Italic math', 'Bold italic math')[i],
            55,
            y + 84,
        )
        if i:
            s = p.translate(hand, s)
        t(s, 319, y + 103, 70, face='i' if i < 2 else 'r', limit=725)
    p.rule(1133, color=INK)
    p.label('GREEK VARIABLE PAIRS', 55, 1207)
    t('𝑎 𝛼     𝑣 𝜈     𝑓 𝜑     𝑝 𝜌     𝑥 𝜒     𝜃 𝜗', 55, 1318, 73, limit=991)
    t('𝒂 𝜶     𝒗 𝝂     𝒇 𝝋     𝒑 𝝆     𝒙 𝝌     𝜽 𝝑', 55, 1429, 73, limit=991)


HAND_NOTES = {
    8: (
        'A fine rising stroke meets the right leg of A. The descending loop of g has its own eye.',
        'The tail of Q crosses the inside of the oval. Compare its crossing with the lower tail on page 23.',
    ),
    9: (
        'The thick downstrokes carry more pressure while the fine connections stay light.',
        'Look at the depth of the notch in M and the two open spaces beside the middle peak of W.',
    ),
    10: (
        'The inside and outside edges follow the turn of the pen separately. The three shafts of M',
        'have different feet. In Greek, compare the short central stroke of ω with the lower turn of w.',
    ),
    11: (
        'The capital curls and the small spaces within the letter need room in a dark line.',
        'The first counter of W is wider here. The tail of Q drops beneath the right edge of the bowl.',
    ),
    12: (
        'The white channel follows a curve and tapers as it turns horizontal. In W, both downstrokes',
        'are doubled. In X, the single diagonal stops at the near edge of the double stroke.',
    ),
    13: (
        'Every letter and digit has the same advance within a setting. Compare the room beside i',
        'with the spaces inside M. The crossbar of ϴ spans the bowl. In Θ it floats between the sides.',
    ),
    14: (
        'The broad pen turns sharply at the foot. The capitals lean less than in the Script alphabet.',
        'Watch the open tail of g and the low sweep on Q. The lowercase forms have their own cut.',
    ),
}


def alphabet(p, h):
    p.lead(*HAND_NOTES[h])
    p.panel(55, 341, 1010, 266)
    p.hand(h, 'AgQW', x=308, y=515, size=142, color=INK, align='center', limit=434, optical=38)
    p.hand(
        h, 'Δθφω', x=816, y=515, size=142, color=COLOR, align='center', limit=438, optical=38
    )
    p.label(f'LATIN     /     ss{h:02d}', 55, 681)
    name = 'script' if h == 14 else HAND_NAMES[h].lower().replace(' ', '-')
    encoded = p.translate(name, 'ABC')
    access = f'apply ss01 to {encoded}' if h == 14 else f'enter {encoded}'
    p.note(f'Type ABC with ss{h:02d}, or {access}.', 1065, 681, align='right')
    p.hand(h, ascii_uppercase, x=55, y=766, size=57, limit=996)
    p.hand(h, ascii_lowercase, x=55, y=858, size=61, limit=996)
    p.rule(914)
    p.label(f'GREEK     /     ss{h:02d}', 55, 969)
    p.hand(h, GREEK_CAPS, x=55, y=1055, size=59, limit=998)
    p.hand(h, GREEK_LOWER, x=55, y=1142, size=62, limit=995)
    p.hand(h, 'Θϴ θϑ φϕ σς ∇∂   ἄ ἠ ᾧ ῥ ᾱ̓́', x=55, y=1231, size=56, limit=996)
    p.rule(1280)
    for i, caption in enumerate(('BASE', 'SCRIPT SIZE', 'SECOND SCRIPT SIZE')):
        x = 55 + i * 344
        p.label(caption, x, 1338)
        p.hand(h, 'Hg', x=x, y=1431, size=66, features={'ssty': i}, limit=124)
        p.hand(h, 'βμ', x=x + 148, y=1431, size=66, features={'ssty': i}, limit=153)


def math_features(p):
    t = p.text
    p.lead(
        'The same expression appears in both columns. The examples use the actual OpenType',
        'switches, including the vertical stroke on negated signs and the lower crossbar on ℏ.',
    )
    p.label('FEATURE', 55, 366)
    p.label('DEFAULT', 465, 366)
    p.label('ALTERNATE', 798, 366)
    for i, (tag, label, value) in enumerate(
        [
            ('ss02', 'Upright integrals', '∫ ∮ ∭'),
            ('ss03', 'Slanted inequalities', '≤ ≥'),
            ('ss04', 'Compact set signs', '∈ ∉ ∖ ∥'),
            ('ss05', 'Vertical negation', '≠ ∉ ⊄'),
            ('cv01', 'Oval empty set', '∅'),
            ('cv02', 'Low crossbar', 'ℏ'),
        ]
    ):
        y = 402 + i * 172
        p.rule(y)
        p.label(tag, 55, y + 78)
        t(label, 55, y + 121, 27, 430)
        for option, x in enumerate((460, 791)):
            t(value, x, y + 105, 82, features={tag: option}, limit=260)


def variants_and_parts(p):
    """Use MATH records in their printed order, from the bottom piece upwards."""
    p.lead(
        'The top row shows the thirteen fixed sizes of the left parenthesis. The longer signs below',
        'are assembled from their matching pieces. Blue marks the repeatable sections.',
    )
    t = p.text
    p.label('FIXED DRAWINGS', 55, 383)
    f = p.faces['r'].font
    sizes = f.get_math_glyph_variants(f.get_nominal_glyph(ord('(')), 'ttb')
    p.rule(587)
    for i, variant in enumerate(sizes):
        box = f.get_glyph_extents(variant.glyph)
        x = 88 + i * (942 / (len(sizes) - 1))
        p.glyph(variant.glyph, x, 587 + (box.y_bearing + box.height / 2) * 0.078, 78)
        t(str(i + 1), x, 815, 20, 440, align='center', color=MUTED)
    p.rule(854, color=INK)
    p.label('ASSEMBLED DRAWINGS', 55, 922)
    f = p.faces['r'].font
    for i, sign in enumerate('([{}]∫√'):
        code = f.get_nominal_glyph(ord(sign))
        parts = f.get_math_glyph_assembly(code, 'ttb')[0]
        if not parts:
            raise ValueError(f'No construction for {sign}')
        x = 122 + i * 145
        overlap = f.get_math_min_connector_overlap('ttb')
        ext = sum(item.flags.value & 1 for item in parts)
        seq = [
            item
            for item in parts
            for _ in range((2 if ext > 1 else 4) if item.flags.value & 1 else 1)
        ]
        total = sum(part.full_advance - overlap for part in seq) + overlap
        step = 413 / total
        y = 1401
        for part in seq:
            p.glyph(part.glyph, x, y, 1000 * step, color=COLOR if part.flags.value & 1 else INK)
            y -= (part.full_advance - overlap) * step


def arabic(p):
    p.lead(
        'These 141 mathematical letters form six sets. Each letter is an independent identifier.',
        'The two rows of figures at the bottom share a tabular width at every master.',
    )
    encoded = sorted(ord(c) for c in p.maps['matharabic'].values())
    for i, kind in enumerate(
        ('Plain', 'Initial', 'Tailed', 'Stretched', 'Looped', 'Double-struck')
    ):
        y = 361 + i * 148
        p.rule(y)
        chars = ''.join(chr(code) for code in encoded if (code - 0x1EE00) // 32 == i)
        p.label(f'{kind}     /     {len(chars)}', 55, y + 41)
        p.text(chars, 1062, y + 108, 49, align='right', limit=999, lang='ar')
    p.rule(1249, color=INK)
    p.label('ARABIC-INDIC', 55, 1339)
    p.label('EXTENDED ARABIC-INDIC', 55, 1432)
    for y, s in [(1354, '٠١٢٣٤٥٦٧٨٩'), (1447, '۰۱۲۳۴۵۶۷۸۹')]:
        p.text(s, 447, y, 69, lang='ar', direction='ltr')


def symbols(p):
    p.lead(
        'Currency signs, arrows and chess pieces use the same weight range. In the last line',
        'the geometric shapes move from simple outlines to solid and divided forms.',
    )
    rows(
        p,
        [
            ('PUNCTUATION', '“Aa”   „Bb“   «Γδ»   ‹Де›   ¡¿?!   †‡  ¶ §', {}),
            ('CURRENCY', '€ £ $ ¢ ¥ ₹ ₩ ₺ ₽ ₴ ₿ ₫ ₦ ₲', dict(weight=550)),
            ('ARROWS', '← ↖ ↑ ↗ → ↘ ↓ ↙ ↔ ↕ ⇔ ⇒ ⟷ ↦', {}),
            ('RELATIONS', '∈ ∉ ∋ ⊂ ⊃ ⊆ ⊇ ∥ ∦ ≈ ≡ ≠ ⊕ ⊗', {}),
            ('GAMES AND MARKS', '♔ ♕ ♖ ♗ ♘ ♙   ♠ ♢ ♣ ♡   ♭ ♮ ♯', {}),
            ('GEOMETRY', '△ ▲ ▽ ▼  □ ■  ◇ ◆  ○ ●  ◐ ◑', {}),
        ],
        height=181,
        baseline=127,
        size=57,
    )


def colophon(p):
    t = p.text
    p.lead(
        'Open the glyph review beside this proof to inspect individual drawings, components,',
        'measurements and decisions. The sliders move both versions together on the same axes.',
    )
    examples = [
        ('Character', '𝒜', 'Script capital A'),
        ('Code point', 'U+03D5', 'Greek phi symbol'),
        ('Glyph name', 'uni1F80.sc.ad.ss06', 'Greek small capital with adscript iota'),
        ('Glyph index', '#0', 'Missing character box'),
    ]
    for i, (label, s, info) in enumerate(examples):
        y = 376 + i * 112
        p.rule(y)
        p.label(label, 55, y + 65)
        t(s, 276, y + 72, 45 if i != 2 else 31, limit=349)
        t(info, 659, y + 64, 22, 430, color=MUTED, limit=394)
    p.rule(824, color=INK)
    roman, italic = (p.faces[style].face.glyph_count for style in ('r', 'i'))
    t(f'{roman + italic:,}', 47, 1021, 163, 560, optical=60, color=COLOR)
    t('glyph entries', 624, 1016, 51, 440, optical=34)
    p.note(f'{roman:,} in Roman    /    {italic:,} in Italic', 55, 1091)
    p.paragraph(
        'Each drawing has measurements at 72 masters and 18 interpolated settings. An entry can be a base glyph, a composite, a mark, a space, a size variant or part of a mathematical construction.',
        55,
        1182,
        993,
        26,
        38,
    )
    p.rule(1350)
    t(f'Anodyne {VERSION}', 55, 1429, 28, 600)
    t('SIL Open Font License 1.1', 1065, 1429, 23, 440, align='right', color=MUTED)


def booklet(output, faces):
    pages = [
        ('Anodyne', '', cover),
        ('A closer look', 'Reading the proof', guide),
        ('Roman masters', 'Four axes', masters, 'r'),
        ('Italic masters', 'Four axes', masters, 'i'),
        ('Weight', 'Four axes', weights),
        ('Width', 'Four axes', widths),
        ('Optical size and grade', 'Four axes', optical),
        ('Roman', 'Reading sizes', reading, 'r'),
        ('Italic', 'Reading sizes', reading, 'i'),
        ('Text alternates', 'OpenType', variants),
        ('Extended Latin and IPA', 'Text', latin),
        ('Greek', 'Text', greek),
        ('Cyrillic', 'Text', cyrillic),
        ('Devanagari', 'Text', devanagari),
        ('Figures and fractions', 'OpenType', figures),
        ('Identifiers', 'Mathematics', identifiers),
        *((s, f'Alphabet {h - 7}   /   7', alphabet, h) for h, s in HAND_NAMES.items()),
        ('Mathematical alternates', 'OpenType', math_features),
        ('Stretching the signs', 'Mathematics', variants_and_parts),
        ('Mathematical Arabic', 'Mathematics', arabic),
        ('Signs and symbols', 'Repertoire', symbols),
        ('The glyph review', 'Reference', colophon),
    ]
    assert len(pages) == 28
    maps = encodings()
    surface = cairo.PDFSurface(str(output), W * SCALE, HEIGHT * SCALE)
    surface.set_metadata(cairo.PDF_METADATA_TITLE, f'Anodyne {VERSION} — Drawing proof')
    epoch = json.loads((ROOT / 'sources/source-lock.json').read_text())['source_date_epoch']
    stamp = datetime.fromtimestamp(epoch, timezone.utc).isoformat()
    surface.set_metadata(cairo.PDF_METADATA_CREATE_DATE, stamp)
    surface.set_metadata(cairo.PDF_METADATA_MOD_DATE, stamp)
    for number, (title, section, draw, *args) in enumerate(pages, 1):
        p = Proof(surface, faces, maps, number, title, section)
        draw(p, *args)
        p.finish()
    surface.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts', type=Path, default=ROOT / 'fonts')
    parser.add_argument(
        '--originals',
        type=Path,
        help='Use a separate 0.700 distribution for the comparison instead of the archive',
    )
    parser.add_argument('--out', type=Path, default=ROOT / 'images')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    faces = load_faces(args.fonts)
    for key, style in [('r', 'Regular'), ('i', 'Italic')]:
        faces['o' + key] = Font(ROOT / f'review/0.700/Anodyne-{style}.ttf.gz')
    booklet(args.out / 'Anodyne-proof.pdf', faces)
    original = (
        load_faces(args.originals)
        if args.originals
        else {
            k: Font(ROOT / f'review/0.700/Anodyne-{style}.ttf.bin')
            for k, style in [('r', 'Roman'), ('i', 'Italic')]
        }
    )
    if any(f.version != '0.700' for f in original.values()):
        raise ValueError('The comparison requires Anodyne 0.700')
    faces.update({'o' + k: v for k, v in original.items()})
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for name, draw in [('comparison', comparison), ('joins', changes)]:
        draw(Page(surface, faces))
        surface.write_to_png(str(args.out / f'Anodyne-{name}.png'))
    surface.finish()


if __name__ == '__main__':
    main()
