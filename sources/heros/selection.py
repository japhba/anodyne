"""Resolve the family by character and OpenType role instead of by glyph names.

A glyph can stand for several Unicode points, including identical sans and
serif mathematical letters. Preserve these aliases, all pre-existing IDs and
the named switch order. A mark and a whole letter never share a recipe.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from string import ascii_letters
import unicodedata2 as ud

from fontTools.otlLib.builder import buildAlternateSubstSubtable, buildLookup

import accents
from editing import Edits
import alphabet
from alphabet import Recipe
from figures import NAMES
import greekstyles
import punctuation
import extended
import slavonic
import integrals
import largeops
import technical
import operators
import pictorial
import matharabic
import arabicsigns
import arrows
import phonetics
import additional
import boxrules
import controls
import special
import modsigns
import supplements
import stretch
import historicalgreek
import historical
import diacritics
import titlo
import delimiters


def math_recipe(c):
    """Unicode's <font> mapping preserves variants like ϕ. NFKD loses them."""
    if c in 'ℓ℘':
        return Recipe(c, 'script')
    if c == 'ℏ':
        return Recipe(c, 'math-italic')
    if c == 'ℹ':
        return Recipe(c, 'math-upright')
    desc = ud.name(c, '')
    dec = ud.decomposition(c).split()
    if len(dec) != 2 or dec[0] != '<font>':
        return None
    char = chr(int(dec[1], 16))
    bold = 'BOLD' in desc
    italic = 'ITALIC' in desc or c == 'ℎ'
    if 'DOUBLE-STRUCK' in desc:
        style = 'double-struck-italic' if italic else 'double-struck'
    elif 'SCRIPT' in desc:
        style = 'bold-script' if bold else 'script'
    elif 'FRAKTUR' in desc or 'BLACK-LETTER' in desc:
        style = 'bold-fraktur' if bold else 'fraktur'
    elif 'MONOSPACE' in desc:
        style = 'monospace'
    elif bold or italic:
        style = 'math-' + ('bold' if bold else '') + ('italic' if italic else '')
    elif desc.startswith('MATHEMATICAL SANS-SERIF '):
        style = 'math-upright'
    else:
        return None
    # Equal-height mathematical identifiers often appear alone. Read
    # capital I and iota from the crossbars, and l from the curved foot.
    variant = ''
    if style.startswith('math-'):
        variant = {'I': 'serif', 'Ι': 'serif', 'l': 'tail'}.get(char, '')
    return Recipe(char, style, variant)


def math_cells(font):
    """Glyphs sharing sizes and connectors in an extensible construction."""
    mv = font['MATH'].table.MathVariants
    keep = set()
    for cov, cons in (
        (mv.VertGlyphCoverage, mv.VertGlyphConstruction),
        (mv.HorizGlyphCoverage, mv.HorizGlyphConstruction),
    ):
        if not cov:
            continue
        keep.update(cov.glyphs)
        for group in cons:
            keep.update(part.VariantGlyph for part in group.MathGlyphVariantRecord)
            if group.GlyphAssembly:
                keep.update(p.glyph for p in group.GlyphAssembly.PartRecords)
    return keep


@dataclass(frozen=True)
class Composite:
    base: str
    marks: tuple[tuple[str, str], ...]
    root: str

    @property
    def names(self):
        return [self.base] + [name for name, placement in self.marks]


def upper(c):
    return {'ß': 'ẞ', 'ı': 'I', 'ĳ': 'Ĳ', 'ſ': 'S'}.get(c, c.upper())


def decomposition(c):
    parts = ud.normalize('NFD', c)
    if (
        len(parts) > 1
        and (parts[0] in alphabet.TEXT or parts[0] in extended.CHARS or parts[0] in slavonic.CHARS)
        and all(m in accents.COMBINING for m in parts[1:])
    ):
        return parts
    return ''


class Plan:
    def __init__(self, font, italic):
        self.font = font
        self.italic = italic
        self.edits = Edits.read(italic)
        self.order = set(font.getGlyphOrder())
        self.cmap = dict(font.getBestCmap())
        # The upright and oblique upstreams have slightly different
        # coverage. Author the missing forms in their own style.
        self.missing = {
            u: n
            for u, n in ((0x10FB, 'uni10FB'), (0x20C0, 'som'), (0x2183, 'uni2183'))
            if u not in self.cmap
        }
        # A mathematical upright has to stay upright in italic paragraphs.
        # Its colour follows the other variables, including at the extremes.
        self.identifiers = {
            u: f'u{u:05X}' for u in self.cmap if 0x1D5A0 <= u <= 0x1D5D3 or 0x1D7E2 <= u <= 0x1D7EB
        }
        self.cmap.update(self.missing)
        self.cmap.update(self.identifiers)
        self.plan = {}
        self.composites = {}
        self.gs = font['GSUB'].table
        self.maps = {
            tag: greekstyles.single_mapping(font, tag)
            for tag in ('c2sc', 'smcp', 'ss01', 'ss06', 'ss07', 'cv03', 'cv04', 'case')
        }
        self.keep = math_cells(font)
        self.apart = {}
        self.chancery = {}
        self.optical = {}
        self.variants = {}
        self.math = set()
        self.accent_names = {}
        self.extra_marks = {}
        self.marks()
        self.text()
        self.smallcap_letters()
        self.complete_case_pairs()
        self.alphabets()
        self.length_stacks = {}
        self.attached()
        self.alternates()
        self.flat = {'a': 'a.ss01', self.cmap_name('𝖺'): self.cmap_name('𝖺') + '.flat'}
        for n, comp in list(self.composites.items()):
            if comp.base == 'a':
                self.composites[n + '.flat'] = replace(comp, base='a.ss01')
                self.flat[n] = n + '.flat'
        self.dotless()
        self.optical_sizes()
        self.tabular_sizes()
        for n in sorted(integrals.NAMES):
            self.put(n, Recipe(n, 'integrals'), n in integrals.EXTRA.values())
            self.keep.add(n)
        for n in sorted(largeops.NAMES):
            self.put(n, Recipe(n, 'largeops'))
            self.keep.add(n)
        for n in sorted(delimiters.NAMES):
            self.put(n, Recipe(n, 'delimiters'), n in delimiters.EXTRA or n == 'braceright.ext')
            self.keep.add(n)
        for c in diacritics.CHARS:
            n = self.cmap_name(c)
            if n:
                self.put(n, Recipe(c, 'diacritics'))
                self.extra_marks[n] = (
                    'under'
                    if c in diacritics.BELOW
                    else 'overlay'
                    if c in diacritics.OVERLAY
                    else 'right'
                    if c in '\u0315\u031a'
                    else 'top'
                )
        if 'uni031A.nonspacing' in self.order:
            self.put('uni031A.nonspacing', Recipe('\u031a', 'diacritics'))
            self.extra_marks['uni031A.nonspacing'] = 'right'
        for c in titlo.CHARS:
            n = self.cmap_name(c)
            if n:
                self.put(n, Recipe(c, 'titlo'))
                self.extra_marks[n] = 'overlay' if c in titlo.ENCLOSING else 'top'
        for n in sorted(stretch.NAMES):
            self.put(n, Recipe(n, 'stretch'), create=n == 'uni030C.s00')
            self.keep.add(n)
        for n in sorted(stretch.ZERO_WIDTH_NAMES):
            self.extra_marks[n] = 'under' if n in ('uni0332', 'uni0333') else 'top'
        for n in sorted(arrows.NAMES):
            self.put(n, Recipe(n, 'arrows'))
        for n in sorted(arrows.ZERO_WIDTH_NAMES):
            c = chr(int(n.split('.')[0][3:], 16))
            self.extra_marks[n] = {1: 'overlay', 220: 'under', 233: 'under'}.get(
                ud.combining(c), 'top'
            )
        self._validate()

    def cmap_name(self, c):
        return self.cmap.get(ord(c))

    def put(self, n, spec, create=False):
        if not n or (not create and n not in self.order and n not in self.missing.values()):
            return
        if n in self.composites:
            raise ValueError(f'Both simple and composite {n}')
        self.plan[n] = spec

    def _validate(self):
        for n, c in self.composites.items():
            if n in self.plan or n in c.names:
                raise ValueError(f'Ambiguous composite {n}')
            for row in c.names:
                if row not in self.plan:
                    raise ValueError(f'{n} has missing component {row}')
        for n, s in self.plan.items():
            if s.style in ('text', 'smallcaps') and s.char not in alphabet.TEXT and not s.position:
                raise ValueError(f'No base for {n} {s}')

    def marks(self):
        for c in accents.COMBINING:
            name = self.cmap_name(c)
            if name:
                self.put(name, Recipe(c, 'mark'))
                self.accent_names[c] = name
        for c, group in accents.SPACING.items():
            n = self.cmap_name(c)
            if n:
                self.put(n, Recipe(group, 'mark', 'space'))
                for suffix in ('.case', '.sc'):
                    self.put(
                        n + suffix,
                        Recipe(group, 'mark', 'space-cap' if suffix == '.case' else 'space'),
                    )
        for c in '΄᾿᾽῾῍῝῎῞῏῟῭΅῁`´῀':
            n = self.cmap_name(c)
            target = n + '.case'
            self.put(target, Recipe(accents.SPACING[c], 'mark', 'space-cap'), True)
            self.maps['case'][n] = target
        for name, c in accents.CYRILLIC.items():
            self.put(name, Recipe(c, 'mark', 'cap' if name.endswith('.cap') else ''))
        for n, s in list(self.plan.items()):
            if s.style == 'mark' and not s.variant:
                self.put(n + '.sc', replace(s, variant='compact'))
        for group, spacing in sorted(accents.PAIRS.items()):
            self.accent_names[group] = self.cmap_name(spacing)
        self.accent_names['\u0308\u0301'] = self.cmap_name('\u0344')
        for group in sorted(accents.VIET):
            n = 'tone.' + '.'.join(f'{ord(c):04X}' for c in group)
            self.put(n, Recipe(group, 'mark'), True)
            self.accent_names[group] = n
        # Extra Greek length/breathing combinations kept in the source
        # ligature repertoire. The source name lists some marks in reverse.
        for length in ('\u0306', '\u0304'):
            for first in ('\u0313', '\u0314', '\u0308'):
                for tone in ('\u0300', '\u0301'):
                    if first == '\u0308':
                        group = first + length + tone
                        mark = 'uni' + ''.join(f'{ord(c):04X}' for c in group[::-1])
                    else:
                        group = length + first + tone
                        mark = 'mark.' + '.'.join(f'{ord(c):04X}' for c in group)
                        pair = first + tone
                        if length == '\u0304':
                            mark_name = 'psili' if first == '\u0313' else 'dasia'
                            mark_name += ('varia' if tone == '\u0300' else 'oxia') + '_macronmod'
                        else:
                            mark_name = f'uni{ord(accents.PAIRS[pair]):04X}0306'
                        self.put(mark_name, Recipe(group, 'mark', 'space'))
                    self.put(mark, Recipe(group, 'mark'), True)
                    self.accent_names[group] = mark
                    self.extra_marks[mark] = 'top'
        self.put('caron.post', Recipe('\u0313', 'mark', 'compact'), True)

    def text(self):
        for c in sorted(alphabet.TEXT):
            self.put(self.cmap_name(c), Recipe(c))
        self.put(self.cmap_name('჻'), Recipe('჻', 'separator'))
        for style, module in (
            ('punctuation', punctuation),
            ('extended', extended),
            ('pictorial', pictorial),
            ('slavonic', slavonic),
            ('technical', technical),
            ('phonetics', phonetics),
            ('additional', additional),
            ('supplements', supplements),
            ('historicalgreek', historicalgreek),
            ('historical', historical),
        ):
            for c in module.CHARS:
                n = self.cmap_name(c)
                if n and n not in self.keep and n not in self.plan and c != '\ua8ff':
                    self.put(n, Recipe(c, style))
        self.put('.notdef', Recipe('.notdef', 'control'))
        for c in controls.CHARS:
            self.put(self.cmap_name(c), Recipe(c, 'control'))
        for c in boxrules.CHARS:
            self.put(self.cmap_name(c), Recipe(c, 'boxrules'))
        for c in special.SYMBOLS:
            self.put(self.cmap_name(c), Recipe(c, 'special'))
        self.put(self.cmap_name('\u00ad'), Recipe('-', 'punctuation'))
        self.put(self.cmap_name('¯'), Recipe('\u0304', 'mark', 'space'))
        self.put('macron.sc', Recipe('\u0304', 'mark', 'space-compact'))
        for c in special.SMALL_SIGNS:
            n = self.cmap_name(c)
            target = self.small(c) or n + '.sc'
            self.put(target, Recipe(c, 'special'), True)
            for tag in ('smcp', 'c2sc'):
                self.maps[tag][n] = target
        for name in modsigns.NAMES:
            self.put(name, Recipe(name, 'modsigns'))
        for c in ('ᴯ', 'ᴻ'):
            self.put(self.cmap_name(c), Recipe(c, 'special', '', 2, 'sups'))
        self.put(self.cmap_name('ᵎ'), Recipe('ᴉ', 'extended', '', 2, 'sups'))
        self.put(self.cmap_name('𐞀'), Recipe('Ꜳ', 'historical', 'smallcaps', 2, 'sups'))
        self.put(self.cmap_name('˞'), Recipe('˞', 'special'))
        self.put(self.cmap_name('⃁'), Recipe('⃁', 'special'))
        for n in ('Eng.alt1', 'Eng.alt2', 'Eng.alt3', 'fhook.ss03'):
            self.put(n, Recipe(n, 'special'))
        self.put('summationDoubleStruck.mir', Recipe('∑', 'double-struck', mirror=True))
        for name, c in zip(('f', 'f_f', 'f_l', 'f_i', 'f_f_i', 'f_f_l'), 'fﬀﬂﬁﬃﬄ'):
            self.put(name + '.ss02', Recipe(c, 'text', 'ewe'))
        self.put('a.ss01', Recipe('a', 'text', 'flat'), True)
        self.put('period.upright', Recipe('.', 'punctuation', 'upright'))
        self.put('uni0338.upright', Recipe('\u0338', 'diacritics', 'upright'))
        self.put('Fstroke.hist', Recipe('Ꞙ', 'historical', 'historical'))
        self.put('uniA733.pcap', Recipe('Ꜳ', 'historical', 'smallcaps'))
        self.put('anoteleia.sc', Recipe('·', 'historicalgreek', 'smallcaps'))
        self.put('uni037F.salt', Recipe('J', 'text', 'descender'))
        self.put('exclamdbl.sc', Recipe('‼.sc', 'supplements'))
        for c in arabicsigns.CHARS:
            n = self.cmap_name(c)
            if n and n not in self.plan:
                self.put(n, Recipe(c, 'arabicsigns'))
                for i in range(1, arabicsigns.SIZES.get(c, 0) + 1):
                    self.put(f'{n}.s{i:02}', Recipe(c, 'arabicsigns', str(i)))
        for i, base in enumerate(NAMES):
            for suffix, variant, position in (
                ('lf', 'prop', ''),
                ('tosf', 'old', ''),
                ('osf', 'oldprop', ''),
                ('numr', '', 'numr'),
                ('dnom', '', 'dnom'),
            ):
                self.put(
                    base + '.' + suffix,
                    Recipe(str(i), 'text', variant, 2 if position else 0, position),
                )
        self.put('zero.slash', Recipe('0', 'text', 'slash'))
        self.put('zero.lf.slash', Recipe('0', 'text', 'propslash'), True)
        self.put('zero.tosf.slash', Recipe('0', 'text', 'oldslash'), True)
        self.put('zero.osf.slash', Recipe('0', 'text', 'oldpropslash'), True)
        for u, n in sorted(self.cmap.items()):
            c = chr(u)
            parts = ud.decomposition(c).split()
            if len(parts) == 2 and parts[0] in ('<super>', '<sub>'):
                base = chr(int(parts[1], 16))
                if (base in alphabet.TEXT and base.isalnum()) or base in '+−=()':
                    position = 'ord' if c in 'ªº' else 'sups' if parts[0] == '<super>' else 'subs'
                    self.put(n, Recipe(base, 'text', '', 2, position))
                elif (source := self.plan.get(self.cmap_name(base))) and source.style in (
                    'extended',
                    'phonetics',
                    'slavonic',
                    'historical',
                    'additional',
                    'modsigns',
                ):
                    position = 'sups' if parts[0] == '<super>' else 'subs'
                    self.put(n, replace(source, level=2, position=position))
            if parts and parts[0] == '<fraction>' and '2044' in parts:
                self.put(n, Recipe(''.join(chr(int(x, 16)) for x in parts[1:]), 'fraction'))
        # U+1D46 already is a modifier at normal size. Its two math
        # indices start from that small design and receive their own fit.
        for level in (0, 1, 2):
            name = 'aeturnedmod' + (f'.ssty{level}' if level else '')
            self.put(name, Recipe('ᴂ', 'extended', '', level, 'sups'))
        for tag in ('smcp', 'c2sc'):
            for c in sorted(alphabet.TEXT):
                cap = upper(c)
                if cap in alphabet.TEXT and (name := self.small(c, tag)):
                    self.put(name, Recipe(cap, 'smallcaps'))
        # A floating bar distinguishes the Greek letter from its symbol.
        # Preserve that distinction through the small-cap substitutions.
        self.put('theta.sc', Recipe('Θ', 'smallcaps'))
        self.put('uni03F4.sc', Recipe('ϴ', 'smallcaps'), True)
        self.maps['c2sc'][self.cmap_name('ϴ')] = 'uni03F4.sc'
        for name, ch in (
            ('uni0431.loclSRB', 'б'),
            ('uni0433.loclSRB', 'г'),
            ('uni0434.loclSRB', 'д'),
            ('uni043F.loclSRB', 'п'),
            ('uni0442.loclSRB', 'т'),
        ):
            self.put(name, Recipe(ch, 'text', 'serbian'))
        self.put('uni03D0.alt', Recipe('ϐ', 'text', 'curved'))
        self.put('uni1FBE', Recipe('adscript', 'mark', 'space'))
        self.put('J', Recipe('J', 'text', 'descender'))
        self.put('J.salt', Recipe('J'))
        for c in 'ǇǊ':
            n = self.cmap_name(c)
            self.put(n, Recipe(c, 'phonetics', 'baseline'))
            self.put(n + '.salt', Recipe(c, 'phonetics', 'descender'), True)
            self.maps['cv03'][n] = n + '.salt'
        self.put('t.anodyne.tapered', Recipe('t', 'text', 'taper'))
        self.put('tbar.anodyne.tapered', Recipe('ŧ', 'text', 'taper'))
        for n in ('I.salt', 'uni0406.salt', 'uni04C0.salt'):
            self.put(n, Recipe('I', 'text', 'serif'))
        self.put('uni04CF.salt', Recipe('l', 'text', 'tail'))
        self.put('uni0408.salt', Recipe('J', 'text', 'descender'))
        self.put('Iota.salt', Recipe('Ι', 'text', 'serif'))
        self.put('phi.salt', Recipe('ϕ'), True)
        self.put('i_sc.salt', Recipe('I', 'smallcaps', 'serif'))
        self.put('ij_sc.salt', Recipe('Ĳ', 'smallcaps', 'serif'))
        self.put('j_sc.salt', Recipe('J', 'smallcaps', 'descender'))
        self.put('uni1D35.salt', Recipe('I', 'text', 'serif', 2, 'sups'))
        self.put('uni1D36.salt', Recipe('J', 'text', 'descender', 2, 'sups'))
        self.put('uniA7F7.salt', Recipe('ꟷ', 'extended', 'serif'))
        self.put('IJ.salt', Recipe('Ĳ', 'text', 'serif'))
        for n, altern in (('I', 'I.serif'), ('l', 'l.tail')):
            self.put(altern, Recipe(n, 'text', altern.split('.')[1]), True)
            self.apart[n] = altern

    def smallcap_letters(self):
        # Match the case pair, not the shape. A Cyrillic letter may share
        # its text drawing with Latin but has its own substitution, anchors
        # and precomposed accents. Preserve every existing target name.
        for u, n in sorted(self.cmap.items()):
            c = chr(u)
            if ud.category(c) not in ('Ll', 'Lt', 'Lu'):
                continue
            cap = upper(c)
            if len(cap) != 1 or cap.lower() == cap or not self.cmap_name(cap):
                continue
            base = decomposition(cap) or cap
            source = self.cmap_name(base[0])
            design = self.plan.get(source)
            if not design or design.style not in (
                'text',
                'extended',
                'slavonic',
                'phonetics',
                'historicalgreek',
                'historical',
            ):
                continue
            lower = cap.lower()
            target = self.small(c) or self.small(cap)
            if not target and len(lower) == 1:
                target = self.small(lower)
            if not target:
                stem = self.cmap_name(lower) if len(lower) == 1 else None
                target = (stem or self.cmap_name(cap)) + '.sc'
            tag = 'c2sc' if c == cap else 'smcp'
            if target not in self.plan and not decomposition(c):
                if len(base) != 1:
                    continue
                spec = (
                    Recipe(cap, 'smallcaps')
                    if design.style == 'text'
                    else Recipe(cap, design.style, 'smallcaps')
                )
                self.put(target, spec, True)
            if len(base) > 1 and not self.small(base[0]):
                continue
            self.maps[tag][n] = target
        for n, s in list(self.plan.items()):
            if s.variant == 'serbian' and (target := self.small(s.char)):
                self.maps['smcp'][n] = target
        if 'i.loclTRK.sc' in self.order and 'i.loclTRK' in self.order:
            self.maps['smcp']['i.loclTRK'] = 'i.loclTRK.sc'

    def complete_case_pairs(self):
        # Polytonic capitals with an iota subscript have two-letter uppercase
        # mappings. The one-character titlecase partner is the GSUB source.
        lower, upper = self.maps['smcp'], self.maps['c2sc']
        for u, n in sorted(self.cmap.items()):
            c = chr(u)
            if ud.category(c) in ('Lu', 'Lt'):
                small = c.lower()
                if len(small) == 1 and (partner := self.cmap_name(small)):
                    if partner in lower:
                        upper.setdefault(n, lower[partner])
                    if n in upper:
                        lower.setdefault(partner, upper[n])
            if c in '·΄΅`´᾽᾿῾῀῁῍῎῏῝῞῟῭΅¯':
                target = self.small(c)
                if target:
                    upper.setdefault(n, target)
                    lower.setdefault(n, target)
        for n in sorted(self.order):
            if n.endswith(('.loclMAH', '.loclNAV', '.loclSRB', '.loclMKD')):
                for mapping in (lower, upper):
                    if target := mapping.get(n.split('.')[0]):
                        mapping[n] = target

    def small(self, c, tag=None):
        n = self.cmap_name(c)
        if tag:
            return self.maps[tag].get(n)
        return self.maps['c2sc'].get(n) or self.maps['smcp'].get(n)

    def alphabets(self):
        self.math.update(self.identifiers.values())
        for u, n in sorted(self.cmap.items()):
            c = chr(u)
            if not (0x1D400 <= u <= 0x1D7FF or 0x2100 <= u <= 0x214F):
                continue
            spec = math_recipe(c)
            if not spec:
                continue
            if spec.style == 'script' and spec.char in ascii_letters:
                alt = self.maps['ss01'].get(n, n + '.chancery')
                self.chancery[n] = alt
                self.put(alt, replace(spec, style='chancery'), True)
                self.math.add(alt)
            self.put(n, spec, u in self.identifiers)
            self.math.add(n)
            if u in self.identifiers and spec.char in 'Jta0':
                tag, variant = {
                    'J': ('cv03', 'descender'),
                    't': ('cv04', 'taper'),
                    'a': ('cv07', 'flat'),
                    '0': ('zero', 'slash'),
                }[spec.char]
                target = n + '.' + variant
                self.put(target, replace(spec, variant=variant), True)
                self.math.add(target)
                if tag in ('cv03', 'cv04'):
                    self.maps[tag][n] = target
        self.put('uni210F.anodyne.lowbar', Recipe('ℏ', 'math-italic', 'lowbar'))
        for c in matharabic.CHARS:
            n = self.cmap_name(c)
            if n and n not in self.keep:
                self.put(n, Recipe(c, 'matharabic'))
                self.math.add(n)
        for style in greekstyles.FEATURES.values():
            kind = style['style']
            for c in greekstyles.BASE_CHARACTERS:
                n = self.greek(c, kind)
                self.put(n, Recipe(c, kind))
                if n in self.order:
                    self.math.add(n)
        for suffix in ('.s01', '.rtlm.s01'):
            self.put(
                'uni2140' + suffix,
                Recipe('∑', 'double-struck', display=True, mirror='rtlm' in suffix),
            )
        # The same sign must remain a reflection in right-to-left math.
        for n, s in list(self.plan.items()):
            self.put(n + '.rtlm', replace(s, mirror=True))

    def relations(self, module):
        for c in module.CHARS:
            n = self.cmap_name(c)
            if n and n not in self.keep:
                self.put(n, Recipe(c, 'relations'))
                self.put(n + '.rtlm', Recipe(c, 'relations', mirror=True))
                for i in (1, 2):
                    self.put(n + f'.ssty{i}', Recipe(c, 'relations', level=i))
        for n, key in module.ALTERNATES.items():
            self.put(n, Recipe(key, 'relations'))

    @staticmethod
    def greek(c, kind):
        return f'uni{ord(c):04X}.anodyne.grk.{kind}'

    def assemble(self, n, parts, base, small=False, full=True, ad=False):
        root = parts[0]
        if n in self.plan or not base or base not in self.plan or base == n:
            return
        greek = root in greekstyles.UPPER + greekstyles.LOWER
        body = self.plan[base]
        groups = []
        seq = parts[1:]
        high = ''.join(c for c in seq if c in accents.ABOVE)
        low = ''.join(c for c in seq if c in accents.BELOW)
        if not small and root in 'ijіїј' and high:
            base = self.cmap_name('ȷ' if root in 'jј' else 'ı')
        if not small and root in 'dltL' and high == '\u030c':
            groups.append(('caron.post', 'post'))
            high = ''
        if not small and root == 'g' and low == '\u0327':
            high = '\u0314'
            low = ''
        if small and greek and not full:
            high = '\u0308' if '\u0308' in high else ''
        if '\u031b' in seq:
            groups.append((self.accent_names['\u031b'], 'horn'))
        left = (
            greek
            and root.isupper()
            and not small
            and body.style != 'monospace'
            and high
            and high[0] in '\u0313\u0314\u0300\u0301'
        )
        # On Latin i and u the tone belongs above the diaeresis. The Greek
        # dialytika forms put it between the dots, too fine over a narrow i.
        stack = root in 'iIuU' and high in ('\u0308\u0300', '\u0308\u0301')
        marks = [high] if not stack and len(high) > 1 and high in self.accent_names else list(high)
        for mark in marks:
            if mark == '\u0306' and 0x400 <= ord(root) <= 0x52F:
                name = 'cyrillicbreve.cap' if root.isupper() else 'cyrillicbreve'
            else:
                name = self.accent_names[mark]
            groups.append((name, 'left' if left else 'above'))
        for mark in low:
            if mark == '\u0345' and ad:
                groups.append(('uni1FBE', 'adscript'))
            else:
                placement = {'\u0327': 'cedilla', '\u0328': 'ogonek'}.get(mark, 'below')
                if placement == 'cedilla' and root in 'GgKkLlNnRr':
                    mark, placement = '\u0326', 'below'
                groups.append((self.accent_names[mark], placement))
        if body.style in alphabet.HANDS or root in 'iIjJıιΙіІїјӀӏ':
            specific = 'greek.' + body.style if body.style in alphabet.HANDS else 'narrow'
            for j, (name, loc) in enumerate(groups):
                if loc in ('above', 'below', 'left'):
                    code = self.plan[name].char
                    if code == '\u0344':
                        code = '\u0308\u0301'
                    suffix = '.'.join(f'{ord(c):04X}' for c in code)
                    target = 'mark.' + suffix + '.' + specific
                    self.put(target, Recipe(code, 'mark', specific), True)
                    groups[j] = (target, loc)
        self.composites[n] = Composite(base, tuple(groups), root)

    def attached(self):
        for u, n in sorted(self.cmap.items()):
            c = chr(u)
            parts = decomposition(c)
            if not parts:
                continue
            root = parts[0]
            base = self.cmap_name(root)
            self.assemble(n, parts, base)
            if root in 'I' + 'l' and base in self.apart:
                alt = n + ('.serif' if root == 'I' else '.tail')
                self.assemble(alt, parts, self.apart[base])
                if alt in self.composites:
                    self.apart[n] = alt
            if n in self.maps['cv03']:
                self.assemble(self.maps['cv03'][n], parts, 'J')
            if n in self.maps['cv04']:
                self.assemble(self.maps['cv04'][n], parts, 't.anodyne.tapered')
            if n in self.maps['ss07']:
                self.assemble(self.maps['ss07'][n], parts, base, ad=True)
            small = self.small(c)
            if small and (scbase := self.small(root)):
                self.assemble(small, parts, scbase, small=True, full=False)
                for tag in ('ss06', 'ss07'):
                    alt = self.maps[tag].get(small)
                    if alt:
                        self.assemble(
                            alt, parts, scbase, small=True, full=tag == 'ss06', ad=tag == 'ss07'
                        )
                        both = self.maps['ss06' if tag == 'ss07' else 'ss07'].get(alt)
                        if both:
                            self.assemble(both, parts, scbase, small=True, full=True, ad=True)
        for style in greekstyles.FEATURES.values():
            kind = style['style']
            for c in greekstyles.ACCENTED_CHARACTERS:
                n = self.greek(c, kind)
                if n not in self.order:
                    continue
                parts = decomposition(c)
                self.assemble(n, parts, self.greek(parts[0], kind))
        for n in sorted(self.order):
            if (
                n.startswith('uni03')
                and len(n) == 19
                and n[3:].isalnum()
                and n[3:7] in ('03B1', '03B9', '03C5')
            ):
                parts = ''.join(chr(int(n[i : i + 4], 16)) for i in range(3, 19, 4))
                self.length_stacks[n] = parts
                self.assemble(n, parts, self.cmap_name(parts[0]))
                small = n + '.sc'
                self.maps['smcp'][n] = small
                self.maps['ss06'][small] = small + '.ss06'
                for full in (False, True):
                    self.assemble(
                        small + ('.ss06' if full else ''),
                        parts,
                        self.small(parts[0]),
                        small=True,
                        full=full,
                    )
                for style in greekstyles.FEATURES.values():
                    kind = style['style']
                    self.assemble(n + '.anodyne.grk.' + kind, parts, self.greek(parts[0], kind))
        self.assemble('i.loclTRK.sc', 'I\u0307', 'i.sc', small=True)
        if 'uni0453.loclMKD' in self.order:
            self.assemble('uni0453.loclMKD', 'г\u0301', 'uni0433.loclSRB')

    def alternates(self):
        for n in sorted(self.order):
            if n.endswith('.loclNAV') and n[:-8] in self.composites:
                comp = self.composites[n[:-8]]
                self.composites[n] = replace(
                    comp,
                    marks=tuple(
                        (a, 'centre-ogonek' if b == 'ogonek' else b) for a, b in comp.marks
                    ),
                )
            if n.endswith('.loclMAH') and n[:-8] in self.composites:
                comp = self.composites[n[:-8]]
                marks = ((self.accent_names['\u0327'], 'cedilla'),)
                self.composites[n] = replace(comp, marks=marks)
        self.assemble('idotaccent_sc.salt', 'I\u0307', 'i_sc.salt', small=True)
        for n in sorted(self.order):
            if not n.endswith('.salt') or n in self.plan or n in self.composites:
                continue
            base = n[:-5].replace('_sc', '.sc').replace('_loclNAV', '.loclNAV')
            if base in self.composites:
                comp = self.composites[base]
                alt = {
                    'I': 'I.serif',
                    'i.sc': 'i_sc.salt',
                    'uni0406': 'uni0406.salt',
                    'Iota': 'Iota.salt',
                    'j.sc': 'j_sc.salt',
                }.get(comp.base, comp.base)
                self.composites[n] = replace(comp, base=alt)
            elif base in self.plan:
                self.put(n, self.plan[base])

        # Complete the alternate family in text, accents, small capitals
        # and raised forms, including the language-specific ogonek.
        for n in sorted(self.order):
            if not n.endswith('.salt'):
                continue
            base = n[:-5].replace('_sc', '.sc').replace('_loclNAV', '.loclNAV')
            if base not in self.plan and base not in self.composites:
                continue
            spec = self.plan.get(n)
            root = self.composites[n].base if n in self.composites else n
            target = self.plan.get(root)
            if target and target.variant in ('serif', 'tail'):
                self.apart.setdefault(base, n)
            elif spec and spec.variant == 'descender' and spec.style == 'text':
                # The small J follows the small-cap feature independently.
                self.maps['cv03'].setdefault(base, n)

    def dotless(self):
        """Share the same dotted and bare stems in ccmp and mathematical dtls.

        The sequence i + combining top mark is resolved before the hand or
        script size is selected. Carry the bare form through those switches.
        """
        self.dot = {}
        for i, lookup in enumerate(self.gs.LookupList.Lookup):
            for wrap in lookup.SubTable:
                sub = getattr(wrap, 'ExtSubTable', wrap)
                mapping = getattr(sub, 'mapping', {})
                if mapping.get('uni03F3') == 'yotdotless':
                    self.dot.update(mapping)
                    self._dot_lookup = i
        if not self.dot:
            raise ValueError('Missing contextual dot-removal lookup')
        for n, target in self.dot.items():
            if n in self.maps['smcp']:
                self.maps['smcp'].setdefault(target, self.maps['smcp'][n])
            if target in self.plan:
                continue
            if n in self.composites:
                comp = self.composites[n]
                self.composites[target] = replace(comp, base=self.cmap_name('ı'))
            else:
                s = self.plan[n]
                bare = (
                    replace(s, char='ı' if s.char == 'i' else 'ȷ')
                    if s.style in alphabet.BOARD
                    else replace(s, variant='dotless')
                )
                self.put(target, bare)
        existing = greekstyles.single_mapping(self.font, 'dtls')
        self.yots = {}
        for n in sorted(self.math):
            s = self.plan[n]
            if s.char not in ('i', 'j', 'ϳ'):
                continue
            c = 'ı' if s.char == 'i' else 'ȷ'
            target = self.dot.get(n) or existing.get(n) or n + '.dtls'
            self.put(target, replace(s, char=c), True)
            self.dot[n] = target
            self.math.add(target)
            if s.char == 'ϳ':
                self.yots[s.style] = target
        for n, alt in list(self.chancery.items()):
            if n in self.dot:
                self.chancery[self.dot[n]] = self.dot[alt]

    def install_dotless(self):
        order = self.font.getReverseGlyphMap()
        # This specific chain has one input class and one top-mark class.
        # Leave unrelated contextual mappings and their order unchanged.
        for lookup in self.gs.LookupList.Lookup:
            for wrapper in lookup.SubTable:
                sub = getattr(wrapper, 'ExtSubTable', wrapper)
                if getattr(sub, 'mapping', {}).get('uni03F3') == 'yotdotless':
                    sub.mapping.update(self.dot)
                if getattr(sub, 'InputGlyphCount', 0) == 1 and any(
                    r.LookupListIndex == self._dot_lookup
                    for r in getattr(sub, 'SubstLookupRecord', ())
                ):
                    cov = sub.InputCoverage[0]
                    cov.glyphs = sorted(set(cov.glyphs) | self.dot.keys(), key=order.__getitem__)
                    top = sub.LookAheadCoverage[0]
                    extra = {n for n, kind in self.extra_marks.items() if kind == 'top'}
                    top.glyphs = sorted(set(top.glyphs) | extra, key=order.__getitem__)
        for fr in self.gs.FeatureList.FeatureRecord:
            tag = fr.FeatureTag
            if tag == 'dtls':
                mapping = self.dot
            elif tag in greekstyles.FEATURES:
                style = greekstyles.FEATURES[tag]['style']
                mapping = {'yotdotless': self.yots[style]}
                mapping.update({n: n + '.anodyne.grk.' + style for n in self.length_stacks})
            else:
                continue
            ix = fr.Feature.LookupListIndex[0]
            wrap = self.gs.LookupList.Lookup[ix].SubTable[0]
            sub = getattr(wrap, 'ExtSubTable', wrap)
            sub.mapping.update(mapping)

    def optical_sizes(self):
        """Apply these after the style switches. Otherwise ssty replaces a
        user-selected hand, or the hand replaces a script size.
        """
        for n, spec in list(self.plan.items()):
            if spec.level or spec.display or spec.position or spec.style == 'mark':
                continue
            # Preserve the established J.ssty* names for the descending J.
            names = [f'{n}.ssty{i}' for i in (1, 2)]
            if n == 't.anodyne.tapered':
                names = [f't.ssty{i}.anodyne.tapered' for i in (1, 2)]
            if (
                n not in self.math
                and n not in ('J.salt', 'I.serif', 'l.tail', 'uni210F.anodyne.lowbar', 'a.ss01')
                # A figure must use the same optical cut whether or not
                # zero is slashed. This includes proportional and oldstyle
                # figures selected before the ssty lookup.
                and not (spec.style == 'text' and spec.char in '0123456789')
                and not n.endswith('.slash')
                and names[0] not in self.order
            ):
                continue
            for i, t in enumerate(names, 1):
                # The tack drawings use the complete name to select their
                # foot length, upstroke and additional side space.
                char = t if spec.style == 'modsigns' else spec.char
                self.put(t, replace(spec, char=char, level=i), True)
            self.optical[n] = names

        # A precomposed accent follows the exact same optical cut as its
        # bare Greek letter. Share each hand's small marks across vowels.
        for n, comp in list(self.composites.items()):
            if (
                comp.base not in self.optical
                or comp.root not in greekstyles.UPPER + greekstyles.LOWER
                or self.plan[comp.base].style == 'smallcaps'
            ):
                continue
            names = [f'{n}.ssty{i}' for i in (1, 2)]
            for i, (name, base) in enumerate(zip(names, self.optical[comp.base], strict=True), 1):
                marks = []
                for mark, loc in comp.marks:
                    spec = self.plan[mark]
                    if spec.style == 'mark':
                        mark = f'{mark}.ssty{i}'
                        self.put(mark, replace(spec, level=i), True)
                    marks.append((mark, loc))
                self.composites[name] = replace(comp, base=base, marks=tuple(marks))
            self.optical[n] = names

    def tabular_sizes(self):
        """Keep signs and blank cells aligned with figures in both index sizes."""
        self.column_names = set()
        signs = [self.cmap_name(c) for c in punctuation.TABULAR]
        for base in [*signs, *controls.MATCH_WIDTHS]:
            if base in self.optical:
                continue
            names = [f'{base}.ssty{i}' for i in (1, 2)]
            self.optical[base] = names
            self.column_names.update(names)
            # Blank cells take their widths from the finished drawings.
            if base not in controls.MATCH_WIDTHS:
                for level, name in enumerate(names, 1):
                    self.put(name, replace(self.plan[base], level=level), True)

    def character_variants(self):
        from mathfeatures import _register

        def register(tag, label, sample, note, mapping):
            _register(
                self.font, tag, mapping, {'name': label, 'sample': sample, 'description': note}
            )

        register(
            'cv05',
            'Eng forms',
            'Ŋ',
            'Choose the regional construction of capital Eng.',
            {'Eng': 'Eng.alt1'},
        )
        opts = ['Eng.alt1', 'Eng.alt2', 'Eng.alt3']
        self.gs.LookupList.Lookup[-1] = buildLookup([buildAlternateSubstSubtable({'Eng': opts})])
        labels = (
            'Rounded capital with a descending stem',
            'Diagonal capital with a long return',
            'Rounded capital with an open left side',
        )
        params = next(
            r.Feature.FeatureParams
            for r in self.gs.FeatureList.FeatureRecord
            if r.FeatureTag == 'cv05'
        )
        params.NumNamedParameters = len(opts)
        ids = [self.font['name'].addName(label, platforms=((3, 1, 0x409),)) for label in labels]
        params.FirstParamUILabelNameID = ids[0]
        register(
            'cv06',
            'Straight florin',
            'ƒ',
            'Set the florin in the text slant.',
            {'fhook': 'fhook.ss03'},
        )
        register(
            'cv07',
            'Flat-footed a',
            'a à á ă ą',
            'Use a flat heel and an open ear on the two-storey a.',
            self.flat,
        )
        register(
            'cv08',
            'Closed phi',
            'φ',
            'Use a continuous oval with a straight staff on phi.',
            {self.cmap_name('φ'): 'phi.salt'},
        )
        register(
            'cv09',
            'Medial beta',
            'ϐ',
            'Use a narrow upper loop over a complete lower bowl.',
            {self.cmap_name('ϐ'): 'uni03D0.alt'},
        )

    def new_names(self):
        # Append the new index sets after the established glyph IDs.
        added = (self.plan.keys() | self.composites.keys()) - self.order
        return sorted(added - self.column_names) + sorted(self.column_names - self.order)

    def install(self):
        from heros_anodyne import add_single_feature, add_glyphs

        new = self.new_names()
        add_glyphs(self.font, new)
        self.install_dotless()
        operators.upright_sizes(self.font)
        delimiters.adjust(self.font)
        for sub in self.font['cmap'].tables:
            if sub.isUnicode() and sub.format in (4, 12):
                sub.cmap.update(self.missing)
                if sub.format == 12:
                    sub.cmap.update(self.identifiers)
        gdef = self.font['GDEF'].table
        for n in self.extra_marks:
            if n in self.plan:
                gdef.GlyphClassDef.classDefs[n] = 3
        for n in new:
            # Some Greek composites use a spacing accent or a standing
            # iota. Their optical variants retain their own advances and
            # must stay outside the nonspacing mark class.
            spec = self.plan.get(n)
            combining = spec and spec.style == 'mark' and not spec.variant.startswith('space')
            gdef.GlyphClassDef.classDefs[n] = 3 if n in self.extra_marks or combining else 1
        for tag in ('smcp', 'c2sc', 'cv03', 'cv04', 'case', 'ss06'):
            missing = set(self.maps[tag].values()) - set(self.font.getGlyphOrder())
            if missing:
                raise ValueError(f'Unresolved {tag} targets: {sorted(missing)}')
            for fr in self.gs.FeatureList.FeatureRecord:
                if fr.FeatureTag != tag:
                    continue
                idx = fr.Feature.LookupListIndex[0]
                sub = self.gs.LookupList.Lookup[idx].SubTable[0]
                st = getattr(sub, 'ExtSubTable', sub)
                if tag == 'case':
                    st.mapping.update(
                        {n: v for n, v in self.maps[tag].items() if v.endswith('.case')}
                    )
                else:
                    st.mapping.update(self.maps[tag])
        for fr in self.gs.FeatureList.FeatureRecord:
            if fr.FeatureTag == 'zero':
                wrap = self.gs.LookupList.Lookup[fr.Feature.LookupListIndex[-1]].SubTable[0]
                sub = getattr(wrap, 'ExtSubTable', wrap)
                sub.mapping.update(
                    {
                        n: n + '.slash'
                        for n in ('zero', 'zero.lf', 'zero.tosf', 'zero.osf', self.cmap_name('𝟢'))
                    }
                )
        self.character_variants()
        add_single_feature(self.font, 'ss15', self.apart, 'Told apart — serifed I and tailed l')
        # Preserve the feature index and script/language registrations.
        # Move only the alphabet entries, so symbol alternates keep their
        # original relation to all other math lookups.
        seen = set()
        for fr in self.gs.FeatureList.FeatureRecord:
            if fr.FeatureTag not in ('ss01', 'ssty'):
                continue
            for ix in fr.Feature.LookupListIndex:
                if ix in seen:
                    continue
                seen.add(ix)
                for sub in self.gs.LookupList.Lookup[ix].SubTable:
                    st = getattr(sub, 'ExtSubTable', sub)
                    if fr.FeatureTag == 'ss01':
                        st.mapping.update(self.chancery)
                    else:
                        for name in self.optical:
                            st.alternates.pop(name, None)
        import shaping

        shaping.stylistic_alternates(self)
        shaping.latin_hands(self)
        lookup = buildLookup([buildAlternateSubstSubtable(self.optical)])
        index = len(self.gs.LookupList.Lookup)
        self.gs.LookupList.Lookup.append(lookup)
        self.gs.LookupList.LookupCount = index + 1
        for fr in self.gs.FeatureList.FeatureRecord:
            if fr.FeatureTag == 'ssty':
                fr.Feature.LookupListIndex.append(index)
                fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        shaping.install(self)
