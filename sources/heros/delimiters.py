"""Vertical math fences and their extensible constructions."""

from fontTools.ttLib.tables import otTables as ot

from delimiters_layout import Frame, extents


_PAIRS = (
    "()",
    "[]",
    "{}",
    "/\\",
    "|",
    "‖",
    "⁄",
    "⌈⌉",
    "⌊⌋",
    "⎰⎱",
    "❲❳",
    "⟅⟆",
    "⟦⟧",
    "⟨⟩",
    "⟪⟫",
    "⟬⟭",
    "⟮⟯",
    "⦀",
    "⦃⦄",
    "⦅⦆",
    "⦇⦈",
    "⦉⦊",
    "⦋⦌",
    "⦍⦐",
    "⦏⦎",
    "⦑⦒",
    "⦓⦔",
    "⦕⦖",
    "⦗⦘",
    "⦚",
    "⧘⧙",
    "⧚⧛",
    "⧼⧽",
    "｛｝",
)
_NAMES = dict(
    zip(
        "()[]{}/\\|⁄",
        (
            "parenleft",
            "parenright",
            "bracketleft",
            "bracketright",
            "braceleft",
            "braceright",
            "slash",
            "backslash",
            "bar",
            "fraction",
        ),
    )
)


def base(c):
    return _NAMES.get(c, f'uni{ord(c):04X}')


def _forms():
    forms = {}
    for pair in _PAIRS:
        key = pair[0]
        last = 0 if key in '⁄｛' else 20 if key in '⟨⦑' else 12
        for side, c in enumerate(pair):
            n = base(c)
            for i in range(last + 1):
                name = n if i == 0 else f'{n}.s{i:02}'
                forms[name] = (key, side, i, 0, '', 0)
            if key in '([{⟨/|':
                for i in (1, 2):
                    forms[f'{n}.ssty{i}'] = (key, side, 0, i, '', 0)
    return forms


# Bottom-to-top order. FullAdvance is independent of the width axis.
# For a taper or curve the connector length cannot extend beyond the
# straight section. The middle part has a connector at each end.
_ENDS = {
    '(': (1884, 312),
    '[': (1884, 1530),
    '⌈': (1884, 1530),
    '⟮': (1884, 1120),
    '❲': (1069, 478),
    '⟦': (1069, 813),
    '⟬': (1069, 456),
    '⦃': (1069, 732),
    '⦇': (1069, 156),
    '⦓': (1069, 528),
    '⦕': (1069, 528),
    '⦗': (1069, 434),
    '⦋': (1069, 536),
    '⦍': (1069, 536),
    '⦏': (1069, 536),
}
_MIDDLES = {'⦃': 259, '⦓': 270, '⦕': 270}


def _assemblies(forms):
    parts = {}
    groups = {}
    extras = set()
    for pair in _PAIRS:
        key = pair[0]
        for side, c in enumerate(pair):
            n = base(c)

            def register(role, name, length, connector):
                if not name:
                    name = n + '.' + role
                spec = (key, side, 12, 0, role, length)
                if name in parts:
                    assert forms[name] == spec
                forms[name] = spec
                parts[name] = (length, connector, role)
                return name

            if key == '{':
                if side:
                    ends = ('uni23AD', 'braceright.ext', 'uni23AC', 'uni23AB')
                    lengths = (942, 1884, 942)
                else:
                    ends = ('uni23A9', 'uni23AA', 'uni23A8', 'uni23A7')
                    lengths = (1084, 1601, 1083)
                bottom = register('b', ends[0], lengths[0], 566)
                ext = register('x', ends[1], 600, 600)
                middle = register('m', ends[2], lengths[1], 474)
                top = register('t', ends[3], lengths[2], 566)
                groups[n] = (bottom, ext, middle, ext, top)
            elif key in '|‖⦀':
                bar = register('x', None, 1069, 1069)
                groups[n] = (bar, bar)
            elif key == '⎰':
                groups[n] = (
                    ('uni23A9', 'uni23AA', 'uni23AB') if side else ('uni23AD', 'uni23AA', 'uni23A7')
                )
            elif key in '⌈⌊':
                height, connector = _ENDS['⌈']
                cap = register('t' if key == '⌈' else 'b', None, height, connector)
                extras.add(cap)
                if key == '⌈':
                    ext = register('x', None, 600, 600)
                    extras.add(ext)
                    groups[n] = (ext, cap)
                else:
                    ext = base('⌈⌉'[side]) + '.x'
                    groups[n] = (cap, ext)
            elif key in '⦋⦍⦏':
                # The diagonal marks are paired by reflection, preserving
                # their vertical position even if Unicode order alternates.
                bottom, ext, top = groups[base('[]'[side])]
                if key == '⦍':
                    top = register('t', None, *_ENDS[key])
                else:
                    bottom = register('b', None, *_ENDS[key])
                groups[n] = (bottom, ext, top)
            elif key in _ENDS:
                if key in '([':
                    code = (0x239B if key == '(' else 0x23A1) + 3 * side
                    bt, x, tt = [f'uni{code + j:04X}' for j in (2, 1, 0)]
                else:
                    bt, x, tt = None, None, None
                h = 600 if key in '([⟮' else 1069
                bottom = register('b', bt, *_ENDS[key])
                ext = register('x', x, h, h)
                top = register('t', tt, *_ENDS[key])
                if key in _MIDDLES:
                    mid = register('m', None, 1069, _MIDDLES[key])
                    groups[n] = (bottom, ext, mid, ext, top)
                else:
                    groups[n] = (bottom, ext, top)
                if key == '⟮':
                    extras.update(groups[n])
    return groups, parts, extras


_FORMS = _forms()
ASSEMBLIES, PARTS, EXTRA = _assemblies(_FORMS)
NAMES = set(_FORMS)


def adjust(font):
    """Align the upright and italic assembly records to the new pieces.

    Roman previously stopped at the eighth angle bracket, despite the
    presence of taller drawings. Link the complete graduated sequences.
    """
    mv = font['MATH'].table.MathVariants
    groups = dict(zip(mv.VertGlyphCoverage.glyphs, mv.VertGlyphConstruction))
    for pair, last in (('⟨⟩', 20), ('⟪⟫', 12)):
        for side, c in enumerate(pair):
            n = base(c)
            construction = groups[n]
            records = construction.MathGlyphVariantRecord
            for i in range(len(records), last + 1):
                record = ot.MathGlyphVariantRecord()
                record.VariantGlyph = f'{n}.s{i:02}'
                bottom, top = extents(pair[0], i, side)
                record.AdvanceMeasurement = top - bottom
                records.append(record)
            construction.VariantCount = len(records)
    for base_name, order in ASSEMBLIES.items():
        construction = groups.get(base_name)
        if not construction or not construction.GlyphAssembly:
            continue
        records = construction.GlyphAssembly.PartRecords
        for i, (p, name) in enumerate(zip(records, order, strict=True)):
            h, connector, role = PARTS[name]
            p.glyph = name
            p.FullAdvance = h
            p.PartFlags = int(
                role == 'x' and not (i == 0 and base_name in ('bar', 'uni2016', 'uni2980'))
            )
            p.StartConnectorLength = connector if role in 'tmx' and (i or p.PartFlags) else 0
            p.EndConnectorLength = connector if role in 'bmx' else 0


def draw(name, master):
    f = Frame(master, *_FORMS[name])
    if f.ch in '({｛⎰⦃⟮⦅⦇⦓⦕⟅':
        from delimiters_round import round_fence

        cs = round_fence(f)
    elif f.ch in '[⌈⌊⦋⦍⦏⟦❲⟬⦗|‖⦀':
        from delimiters_square import square_fence

        cs = square_fence(f)
    else:
        from delimiters_diagonal import diagonal

        cs = diagonal(f)
    return f.finish(name, cs)
