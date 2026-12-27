"""Upright technical signs and APL on Anodyne's mathematical axis."""

import technical_quad
import technical_apl
import technical_letters
import technical_marks
import technical_parts
import technical_engineering
import technical_arrows
from technical_layout import Frame


_MODULES = (
    technical_quad,
    technical_apl,
    technical_letters,
    technical_marks,
    technical_parts,
    technical_engineering,
    technical_arrows,
)
_WIDTHS = {c: (mod, w) for mod in _MODULES for group, w in mod.CELLS for c in group}
CHARS = ''.join(_WIDTHS)


def draw(char, master, level=0):
    module, width = _WIDTHS[char]
    return module.draw(char, Frame(master, level, width))
