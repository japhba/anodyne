"""Supplemental punctuation, editorial signs and letterlike symbols."""

from supplements_layout import Frame
import supplements_hebrew
import supplements_letters
import supplements_lettermarks
import supplements_points
import supplements_marks
import supplements_editorial
import supplements_historic
import supplements_other


_MODULES = (
    supplements_hebrew,
    supplements_letters,
    supplements_lettermarks,
    supplements_points,
    supplements_marks,
    supplements_editorial,
    supplements_historic,
    supplements_other,
)
_WIDTHS = {c: (mod, w) for mod in _MODULES for group, w in mod.CELLS for c in group}
CHARS = ''.join(_WIDTHS)


def draw(char, master, level=0, italic=False):
    module, width = (supplements_marks, 417) if char == "‼.sc" else _WIDTHS[char]
    return module.draw(char, Frame(master, level, width, italic))
