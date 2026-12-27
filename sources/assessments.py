"""Link the master inventory to the individual drawing notes.

Keep the human-readable tables as the editable source of each observation.
Characters used in several hands need different notes. A composite can
link to a base, a placement decision and one or more mark drawings.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
import html
from pathlib import Path
import re

import unicodedata2 as ud

HERE = Path(__file__).parent
ARTICLES = HERE / 'heros'
NAMED = {'arrows', 'largeops', 'modsigns', 'integrals', 'delimiters', 'stretch'}
PAIRS = {'slavonic', 'cyrillic', 'greek', 'extended', 'extensions', 'historical'}
DIRECT = {'controls', 'devanagari', 'special'}
FAMILIES = {
    'script': 'roundhand',
    'bold-script': 'roundhand',
    'chancery': 'roundhand',
    'fraktur': 'blackletter',
    'bold-fraktur': 'blackletter',
    'double-struck': 'blackboard',
    'double-struck-italic': 'blackboard',
    'additional': 'phonetics',
    'control': 'controls',
    'spaces': 'controls',
    'separator': 'special',
}


@dataclass(frozen=True)
class Note:
    source: str
    line: int
    focus: str
    text: str


def rows(article):
    """Read table cells. Literal pipes and backticks are HTML entities."""
    lines = (ARTICLES / (article + '-notes.md')).read_text().splitlines()
    section = ''
    for i, line in enumerate(lines):
        if line.startswith('## '):
            section = line[3:]
        if not line.startswith('|') or not line.endswith('|'):
            continue
        if re.match(r'^\| *:?-{2}', line) or (
            i + 1 < len(lines) and re.match(r'^\| *:?-{2}', lines[i + 1])
        ):
            continue
        cells = [html.unescape(s.strip().replace(chr(96), '')) for s in line[1:-1].split('|')]
        yield i + 1, section, cells


def unicode_ranges(label):
    for lo, hi in re.findall(r'(?:U\+)?([0-9A-F]{4,5})(?:[–-](?:U\+)?([0-9A-F]{4,5}))?', label):
        yield from map(chr, range(int(lo, 16), int(hi or lo, 16) + 1))


def signs(label):
    """Literal Unicode, including typographic ranges, without annotation text."""
    for token in label.split():
        if len(token) == 3 and token[1] == '–':
            yield from map(chr, range(ord(token[0]), ord(token[2]) + 1))
        elif len(token) == 1:
            yield token
        else:
            yield from (c for c in token if ord(c) > 255 and c not in '–—')


def code_for_tone(steps):
    return 'uni' + ''.join(f'{0x2EA - int(step):04X}' for step in steps)


def load():
    notes = {}
    for path in sorted(ARTICLES.glob('*-notes.md')):
        article = path.name.removesuffix('-notes.md')
        src = 'heros/' + path.name
        for line, section, cells in rows(article):
            label = cells[0]
            text = cells[-1]

            def add(char, detail=text, group=article, focus=section, replace=False):
                if not char or not detail or detail in {'—', '–', '-'}:
                    return
                key = (group, char)
                if replace or key not in notes:
                    notes[key] = Note(src, line, focus or label, detail)

            if article == 'special' and section == 'Small-cap signs':
                for c in signs(label):
                    add(c, group='special.small')
            elif article in DIRECT:
                add(label)
            elif article == 'accents':
                if section == 'Greek accent variants':
                    for hand in label.split():
                        for mark in unicode_ranges(cells[1]):
                            add(mark, group='greek.' + hand)
                else:
                    add(''.join(unicode_ranges(label)) or label)
            elif article == 'matharabic':
                add(chr(0x1EE00 + int(label, 16)), focus=section + ' · ' + cells[1])
            elif article == 'modsigns' and label.isdigit():
                for cell in cells[1:]:
                    if m := re.fullmatch(r'([1-5]{2,3}) (.*)', cell):
                        detail = m[2][0].upper() + m[2][1:].rstrip('.') + '.'
                        add(code_for_tone(m[1]), detail, focus='Tone contour ' + m[1])
            elif article in ('arabicsigns', 'titlo', 'diacritics', 'historicalgreek', 'modsigns'):
                for c in unicode_ranges(' '.join(cells[:-1])):
                    add(c)
            elif article in ('technical', 'pictorial', 'boxrules', 'supplements'):
                for c in unicode_ranges(' '.join(cells[:2])):
                    add(c)
            elif article == 'latin':
                if section == 'Local forms and replacements':
                    add(label)
                elif label.startswith("Ewe "):
                    for c in signs(label[4:]):
                        add(c, group="ewe")
                elif section in ('Capitals', 'Lowercase', 'Figures'):
                    add(label, cells[1])
                    add(label, cells[2], group='monospace')
                else:
                    for c in signs(label):
                        if section.startswith('Monospace'):
                            add(c, group='monospace')
                        elif section.startswith('Alternates'):
                            add(c, group='alternate')
                        else:
                            add(c)
            elif article in PAIRS:
                if article == 'cyrillic' and section.startswith('Local'):
                    add(label[0], group='cyrillic.alternate')
                    continue
                if article == 'historical':
                    label = label.split()[0]
                if article == 'greek':
                    if section == 'Fitted accents':
                        add(label, group='greek.fit', focus=label)
                        continue
                    if section == 'Longer mark clusters':
                        for cluster in label.split():
                            add(ud.normalize("NFD", cluster))
                        continue
                    if label.endswith('with ss07'):
                        add('adscript')
                        continue
                    label = label.split(' and ')[0]
                if len(cells) == 3 and not any('U+' in s for s in cells[:-1]):
                    chars = list(label.split(' · ')[0].replace(' ', ''))
                    for i, c in enumerate(chars):
                        add(c, cells[1 if i == 0 else 2])
                    continue
                for c in signs(label):
                    if c != '·':
                        add(c)
            elif article == 'delimiters':
                if section in ('Complete drawings', 'Encoded assembly pieces'):
                    add(label)
                elif section == 'Script cuts':
                    for name in label.split(', '):
                        add(name, group='fence-index')
            elif article in ('arrows', 'stretch'):
                if label.startswith('U+'):
                    for c in unicode_ranges(label):
                        add(c)
                elif article == 'stretch':
                    for prefix, keys in [
                        ('Circumflex', '\u0302\u030c'),
                        ('Upper', '\u0303\u0330'),
                        ('Two script', '√'),
                        ('Right-to-left', '√∛∜'),
                    ]:
                        if label.startswith(prefix):
                            for c in keys:
                                add(c, group='stretch.' + prefix)
                            break
                    else:
                        for c in signs(label):
                            if ord(c) >= 256:
                                add(c)
                else:
                    for c in signs(label):
                        add(c)
            else:
                for c in signs(label):
                    add(c)

    with (HERE / 'relations-review.tsv').open(encoding='utf-8') as file:
        for i, row in enumerate(csv.DictReader(file, delimiter='\t'), 2):
            notes['relations', row['glyph']] = Note(
                'relations-review.tsv', i, row['focus'], row['assessment']
            )
    return notes


def base_character(name, encoded):
    """MATH sizes and assemblies carry the name of their nominal sign."""
    stem = name.split('.')[0]
    if chars := encoded.get(stem):
        return chars[0]
    if re.fullmatch(r'uni[0-9A-F]{4}', stem):
        return chr(int(stem[3:], 16))
    return stem


def find(notes, encoded, name, spec, composite=None):
    """Link both the drawing and the relevant cross-alphabet comparisons."""
    chosen = _primary(notes, encoded, name, spec, composite)
    # A lowercase IPA form can have a capital in a different chart. A
    # mathematical sign can also belong to a larger construction. Keep
    # the comparison with the directly encoded character. Applying it
    # indiscriminately to derived forms would give e.g. Ewe ligatures
    # the instructions for the normal f connection.
    for char in encoded.get(name, ''):
        groups = []
        if ud.category(char) == 'Ll':
            groups.extend(('extended', 'historical'))
        if not char.isascii():
            groups.append('alternate')
        for comparison, group in (
            ('⁺⁻⁼⁽⁾₊₋₌₍₎', 'latin'),
            ('Ӕӕ', 'extensions'),
            ('ʹʹ͵℩', 'greek'),
            ('𞻰𞻱', 'matharabic'),
            ('⇑⇓', 'relations'),
            ('ꣿ', 'supplements'),
        ):
            if char in comparison:
                groups.append(group)
        for group in groups:
            note = notes.get((group, char))
            if note and note not in chosen:
                chosen.append(note)
    return chosen


def _primary(notes, encoded, name, spec, composite=None):
    """Return one or more drawing notes in order of specificity."""
    chosen = []
    style = spec['style']
    group = FAMILIES.get(style, style)
    char = spec['char']
    chars = encoded.get(name, '')
    variant = spec.get('variant', '')
    root = base_character(name, encoded)
    if style == 'modsigns':
        char = base_character(char, encoded)
    elif style in NAMED:
        char = root

    def first(*keys):
        for key in keys:
            if key in notes:
                note = notes[key]
                if note not in chosen:
                    chosen.append(note)
                return True
        return False

    if style in ('spaces', 'control', 'devanagari'):
        first((group, name))
        return chosen
    if style == 'special' and '.sc' in name and first(('special.small', char)):
        return chosen
    if style == 'mark':
        if first(('accents', name)):
            return chosen
        # The alternate hands may draw the very same combining mark as
        # circles, diamonds or squares. Stacks add an assembly note.
        if variant.startswith('greek.'):
            for mark in char:
                first((variant, mark))
        if not chosen or len(char) > 1:
            first(('accents', char))
        if chars and variant == 'space':
            first(('punctuation', chars[0]))
        return chosen
    if style == 'relations':
        first((group, char))
        return chosen
    if style == 'fraction':
        first(('latin', chars[:1]))
        return chosen
    if style == 'delimiters' and '.ssty' in name:
        first(('fence-index', name.split('.')[0]))
    if style == 'stretch':
        if '.rtlm' in name:
            first(('stretch.Right-to-left', char))
        if '.ssty' in name:
            first(('stretch.Two script', char))
        first(('stretch.Circumflex', char), ('stretch.Upper', char))
    if style.startswith('math-'):
        if char in 'IlΙiıjȷχΘϴ0Jt' or (style.endswith('italic') and char in 'aαf'):
            if first(('identifiers', char)):
                return chosen
    if variant == 'serbian' or '.salt' in name or root in ('ꚜ', 'ꚝ'):
        if first(('cyrillic.alternate', root), ('cyrillic.alternate', char)):
            return chosen
        if root == 'Ϳ' and first(('greek', root)):
            return chosen
    if local := re.search(r'[._](locl(?:NAV|TRK|MAH))\b', name):
        first(('latin', local[1]))
    if composite and ud.name(composite['root'], '').startswith('GREEK'):
        # The actual groups are decisive here. ss06 restores tones which
        # ordinary small capitals omit. ss07 replaces the low iota with a
        # standing one. Do not retain notes for the suppressed forms.
        places = {pos for _, pos in composite['marks']}
        if 'adscript' in places:
            first(('greek', 'adscript'))
        if style == 'smallcaps':
            if not places:
                first(('greek.fit', 'Plain small capital'))
            if 'above' in places:
                first(
                    (
                        'greek.fit',
                        'Restored high signs' if '.ss06' in name else 'Small-cap diaeresis',
                    )
                )
            if 'below' in places:
                first(('greek.fit', 'Iota below ' + char))
            if chosen:
                return chosen
        elif 'left' in places:
            first(('greek.fit', 'Leading signs'))
        elif style == 'monospace' and char.isupper() and 'above' in places:
            first(('greek.fit', 'Fixed cell'))
        if cluster := re.match(r'^uni((?:[0-9A-F]{4}){4})(?:[.]|$)', name):
            seq = ''.join(chr(int(c, 16)) for c in re.findall("....", cluster[1]))
            first(('greek', ud.normalize('NFD', seq)))
        if 'adscript' in places:
            return chosen
    if variant == 'ewe':
        first(('ewe', char))
    if style != 'monospace' and variant in ('taper', 'tail', 'serif', 'descender', 'flat'):
        first(('alternate', char))
    if group == 'blackboard' and char == '∑':
        first((group, '⅀'))
    if style == 'double-struck-italic':
        first(('blackboard', root))
    if style == 'monospace':
        from proportions import SHARED

        if first(('monospace', char), ('monospace', SHARED.get(char, char))):
            return chosen
    if style in ('historical', 'extended', 'phonetics', 'additional', 'text') and spec.get(
        'position'
    ):
        first(
            (group, root),
            ('extended', root),
            ('extensions', root),
            ('phonetics', root),
            ('latin', root),
        )
    if style in (
        'matharabic',
        'titlo',
        'historicalgreek',
        'diacritics',
        'modsigns',
        'slavonic',
        'historical',
        'extended',
        'additional',
        'phonetics',
        'punctuation',
        'special',
        'supplements',
        'pictorial',
        'technical',
        'arabicsigns',
    ):
        first((group, char), (group, root))
    if (
        style not in ('text', 'smallcaps')
        and not style.startswith('math-')
        and style != 'monospace'
    ):
        if first((group, char)) or chosen:
            return chosen
    if composite and style != 'monospace':
        key = root.upper() if style == 'smallcaps' else root
        first(('greek', key), ('cyrillic', key), ('latin', key))
        if chosen:
            return chosen
    if spec.get('position') or (chars and not composite and not style.startswith('math-')):
        for c in chars:
            if first(
                ('special', c),
                ('greek', c),
                ('cyrillic', c),
                ('extensions', c),
                ('phonetics', c),
                ('extended', c),
                ('latin', c),
            ):
                break
    if chosen and not composite:
        return chosen
    if first(
        ('special', char),
        ('greek', char),
        ('cyrillic', char),
        ('latin', char),
        ('extensions', char),
        ('extended', char),
        ('phonetics', char),
        ('historical', char),
        ('slavonic', char),
        ('alternate', char),
        ('punctuation', char),
        ('supplements', char),
        ('delimiters', char),
        ('relations', char),
    ):
        return chosen
    first(('special', root), ('cyrillic', root), ('greek', root), ('extensions', root))
    return chosen
