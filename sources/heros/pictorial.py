"""Upright games, pictorial signs and geometric marks."""

from pictorial_layout import Frame
import pictorial_chess
import pictorial_games
import pictorial_misc
import pictorial_signs
import pictorial_squares
import pictorial_triangles
import pictorial_circles
import pictorial_stars


_MODULES = (
    pictorial_chess,
    pictorial_games,
    pictorial_signs,
    pictorial_misc,
    pictorial_squares,
    pictorial_triangles,
    pictorial_circles,
    pictorial_stars,
)
_MODULE = {c: mod for mod in _MODULES for c in mod.CHARS}
CHARS = ''.join(_MODULE)


def draw(char, master, level=0):
    return _MODULE[char].draw(char, Frame(master, level))
