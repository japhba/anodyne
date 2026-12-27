"""Block cells, planes, hatch fills and the marked square series."""

from drawing import path, rect, transform
from geom import Glyph
from pictorial_layout import spin
from math import pi


BLOCKS = '▀▄█▌▐░▒▓'
SIZES = {
    '■': 357,
    '□': 357,
    '▪': 131,
    '▫': 131,
    '◻': 296,
    '◼': 296,
    '◽': 209,
    '◾': 209,
    '⬛': 410,
    '⬜': 410,
    '⬝': 93,
    '⬞': 93,
    '🞌': 65,
    '🞍': 165,
}
WEIGHTS = '🞎🞏🞐🞑🞒🞓'
CHARS = BLOCKS + ''.join(SIZES) + WEIGHTS + '▢▣▤▥▦▧▨▩▬▭▮▯▰▱◧◨◩◪◫◰◱◲◳⬒⬓⬔⬕⬚🞔🞕🞖'


def _cut(l, d, r, t):
    return path((l, d), (r, d), (r, t), (l, t), hole=True)


def _blocks(ch):
    """Fixed cells. Weight, grade and tracking leave tile edges intact."""
    if ch in '░▒▓':
        # The same grid at three coverages. Inverting the light screen
        # makes the dark screen its exact complement even after rounding.
        reverse = ch == '▓'
        size = 118 if ch == '▒' else 83
        cs = [rect(0, 0, 1000, 1000)] if reverse else []
        square = _cut if reverse else rect
        for row in range(6):
            y = round((row + 0.5) * 1000 / 6 - size / 2)
            for column in range(6):
                x = round((column + 0.5) * 1000 / 6 - size / 2)
                cs.append(square(x, y, x + size, y + size))
    else:
        cs = [
            rect(
                500 if ch == '▐' else 0,
                500 if ch == '▀' else 0,
                500 if ch == '▌' else 1000,
                500 if ch == '▄' else 1000,
            )
        ]
    return Glyph(ch, 1000, cs)


def _round(r, k, hole=False):
    a = r - k
    m = a + 0.55228475 * k
    return path(
        (-a, r),
        (a, r),
        (m, r, r, m, r, a),
        (r, -a),
        (r, -m, m, -r, a, -r),
        (-a, -r),
        (-m, -r, -r, -m, -r, -a),
        (-r, a),
        (-r, m, -m, r, -a, r),
        hole=hole,
    )


def _square(r, t):
    q = r - t
    return [rect(-r, -r, r, r), _cut(-q, -q, q, q)]


def _simple(ch, b):
    if ch in SIZES:
        r = SIZES[ch]
        t = b.pen(min(21, 0.162 * r), min(118, 0.463 * r))
        out = _square(r, t) if ch in '□▫◻◽⬜⬞' else [rect(-r, -r, r, r)]
        return b.finish(ch, 2 * r + (124 if r > 200 else 106), out)
    r = 357
    if ch in WEIGHTS:
        # Keep Unicode's named stroke weights in their original order,
        # including in a very heavy text master.
        index = WEIGHTS.index(ch)
        t = b.pen((16, 42, 71, 99, 131, 164)[index], (74, 132, 165, 201, 232, 272)[index])
        out = _square(r, t)
    elif ch == '▢':
        t = b.pen(21, 106)
        out = [_round(r, 135), _round(r - t, 135 - 0.746 * t, True)]
    else:
        t = b.pen(19, 81)
        out = _square(r, t)
        if ch == '🞖':
            out += _square(213, t * 0.917) + [rect(-81, -81, 81, 81)]
        else:
            d = {'▣': 154, '🞔': 96, '🞕': 195}[ch] + 0.242 * t
            out += [rect(-d, -d, d, d)]
    return b.finish(ch, 838, out)


def _dotted(b):
    h = b.pen(24, 79) + 0.144 * b.delta
    # Four continuous corners and three dashes along each side.
    r = 357
    d = 92 + 0.158 * h
    w = 92 + 0.278 * h
    parts = [path((r - d, r), (r, r), (r, r - d), (r - h, r - d), (r - h, r - h), (r - d, r - h))]
    parts += [rect(x - w / 2, r - h, x + w / 2, r) for x in (-169, 0, 169)]
    return [c for i in range(4) for c in spin(parts, i * pi / 2)]


def _hatch(ch, b):
    r = 357
    t = b.pen(19, 73)
    q = r - t
    out = _square(r, t)
    # Let the bars run just into the border. Every line through a corner
    # terminates inside the frame, including the two crossing diagonals.
    end = r - 0.427 * t
    if ch in '▤▥▦':
        u = 0.442 * t
        spacing = (q + u) * 0.5
        row = [rect(-end, y - u, end, y + u) for y in (-spacing, 0, spacing)]
        if ch != '▥':
            out += row
        if ch != '▤':
            out += transform(row, xx=0, yy=0, xy=1, yx=1)
    else:
        u = 0.556 * t
        e = end
        strips = [path((-e, -e), (-e + u, -e), (e, e - u), (e, e), (e - u, e), (-e, -e + u))]
        for step in (1, 2):
            s = (2 * q / 3) * step
            line = path((-e, -e + s - u), (-e, -e + s + u), (e - s - u, e), (e - s + u, e))
            strips += [line] + transform([line], xx=-1, yy=-1)
        if ch != '▧':
            out += strips
        if ch != '▨':
            out += transform(strips, xx=-1)
    return out


def _fractions(ch, b):
    r = 357
    t = b.pen(21, 106)
    q = r - t
    out = [rect(-r, -r, r, r)]
    if ch in '◧◨⬒⬓':
        turn = '◧⬓◨⬒'.index(ch)
        out += spin([_cut(0, -q, q, q)], turn * pi / 2)
    elif ch in '◩◪⬔⬕':
        # The diagonal belongs to the filled half. There is only one
        # white triangle and its sharp ends cannot pinch the outer rule.
        turn = '◩⬕◪⬔'.index(ch)
        out += spin([path((-q, -q), (q, -q), (q, q), hole=True)], turn * pi / 2)
    elif ch == '◫':
        out += [_cut(-q, -q, -t * 0.47, q), _cut(t * 0.47, -q, q, q)]
    else:
        turn = '◰◱◲◳'.index(ch)
        u = 0.475 * t
        out += spin(
            [
                _cut(-q, u, -u, q),
                path((-q, -q), (q, -q), (q, q), (u, q), (u, -u), (-q, -u), hole=True),
            ],
            turn * pi / 2,
        )
    return out


def _rectangles(ch, b):
    x, y = 425, 149
    t = b.pen(21, 94)
    out = [rect(-x, -y, x, y)]
    if ch in '▭▯▱':
        out.append(_cut(-x + t, -y + t, x - t, y - t))
    if ch in '▮▯':
        return b.finish(ch, 420, spin(out, pi / 2))
    if ch in '▰▱':
        out = transform(out, xy=0.218)
    return b.finish(ch, 1038 if ch in '▰▱' else 968, out)


def draw(ch, b):
    if ch in BLOCKS:
        return _blocks(ch)
    if ch in '▬▭▮▯▰▱':
        return _rectangles(ch, b)
    if ch == '⬚':
        return b.finish(ch, 838, _dotted(b))
    if ch in '▤▥▦▧▨▩':
        return b.finish(ch, 838, _hatch(ch, b))
    if ch in '◧◨◩◪◫◰◱◲◳⬒⬓⬔⬕':
        return b.finish(ch, 838, _fractions(ch, b))
    return _simple(ch, b)
