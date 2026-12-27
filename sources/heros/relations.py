"""Upright mathematical signs outside the MATH constructions.

CHARS lists the base characters. ALTERNATES maps font glyph names to
the alternate drawing keys used by draw(), such as "∉.compact.vertical".
"""

import relations_compare
import relations_marks
import relations_curved
import relations_arrowforms
import relations_arrows
import relations_geometry
import relations_ops
import relations_logic
import relations_enclosed
import relations_sets

_MODULES = (
    relations_compare,
    relations_sets,
    relations_marks,
    relations_curved,
    relations_arrowforms,
    relations_arrows,
    relations_geometry,
    relations_ops,
    relations_logic,
    relations_enclosed,
)
_MODULE = {c: mod for mod in _MODULES for c in mod.CHARS}
CHARS = ''.join(_MODULE)
_NAMED = {
    '≠': 'notequal',
    '∉': 'notelement',
    '⊄': 'notsubset',
    '∅': 'emptyset',
    '∩': 'intersection',
    '∪': 'union',
    '⊕': 'circleplus',
    '⊗': 'circlemultiply',
}


def _name(c):
    return _NAMED.get(c, f'uni{ord(c):04X}')


ALTERNATES = {
    **{
        f'{_name(c)}.anodyne.{suffix}': f'{c}.{suffix}'
        for suffix, chars in [
            ('slanted', '≰≱'),
            ('compact', '∉∌∖∣∥'),
            ('vertical', '≠∉∌≮≯≰≱⊄⊅⊈⊉'),
            ('compact.vertical', '∉∌'),
            ('slanted.vertical', '≰≱'),
        ]
        for c in chars
    },
    **{f'{_name(c)}.uv001': c + '.uv001' for c in '∅∩∪≨≩≲≳⊊⊋⊓⊔⊕⊗⊜⋚⋛⨼⨽⪝⪞⪬⪭⫋⫌' if c in CHARS},
}


def draw(char, master, level=0):
    c, _, variant = char.partition('.')
    return _MODULE[c].draw(c, master, level, variant)
