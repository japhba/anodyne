"""Arrow operators and the straight sections named in MATH assemblies."""

from drawing import rect, transform
from geom import Glyph
from relations_arrows import orient, parallel, shaft
from relations_layout import AXIS, Frame


def _horizontal(name, c, variant, master, level):
    f = Frame(master, level, (1012, 1127, 1208)[level])
    t = f.stroke(0.84)
    h = ((195, 205, 217)[level] + 0.35 * (t - 71)) * (1 - 0.17 * f.narrow)
    if variant == 'x':
        cs = [rect(0, -t / 2, 658, t / 2)]
        return Glyph(name, 658, transform(cs, y=AXIS))
    piece = variant in ('l', 'r')
    width = 910 if piece else f.advance
    span = 910 if piece else f.span
    cs = shaft(-span / 2, span / 2, t, h)
    return Glyph(name, width, transform(cs, x=width / 2, y=AXIS, xx=-1 if c == '←' else 1))


def _vertical(name, c, variant, master, level):
    double = c in '⇑⇓⇕'
    both = c in '↕⇕'
    f = Frame(master, level, 764 if double else (530, 597, 644)[level])
    t = f.stroke(0.72 if double else 0.84)
    h = ((312 if double else (195, 225, 236)[level]) + 0.35 * (t - 71)) * f.scale
    pitch = min(t + f.gap(115), h * 1.5 - t)
    if variant == 'x':
        # The two pieces and their extender start at the same coordinate
        # even when an engine uses origins instead of aligning ink bounds.
        y = AXIS - 455
        xs = (-pitch / 2, pitch / 2) if double else (0,)
        cs = [rect(x - t / 2, y, x + t / 2, y + (788 if double else 600)) for x in xs]
    else:
        span = (1160 if double else 1028) if both else 910
        a = span / 2
        if double:
            row = parallel(-a, a, t, h, pitch, both=both)
        else:
            row = shaft(-a, a, t, h, left=2 if both else 0)
        cs = transform(orient(row, True, c in '↓⇓'), y=AXIS)
    return Glyph(name, f.advance, transform(cs, x=f.advance / 2))


def draw_piece(name, c, variant, master):
    level = int(variant[-1]) if variant.startswith('ssty') else 0
    draw = _horizontal if c in '←→' else _vertical
    return draw(name, c, variant, master, level)
