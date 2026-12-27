"""The tall common quad and its contents, including the squish quad."""

from math import hypot, pi

from drawing import bar, path, rect, transform
from pictorial_layout import disk, spin
from relations_layout import circle, rule
from technical_layout import arrow, cut, delta, diamond, quote


CELLS = (
    ("⎕⌸⌹⌺⌻⌼⍁⍂⍃⍄⍇⍈⍌⍍⍐⍓⍔⍗⍞⍠⍯⍰", 728),
    ("⌷", 504),
)


def _diagonal(ch, b, x, y):
    # Cut the two spaces out directly, keeping both corners closed.
    d = b.pen(19, 77) * hypot(x, y) / 2
    c = path((-x + d / y, -y), (x, -y), (x, y - d / x), hole=True)
    pair = [c] + transform([c], xx=-1, yy=-1)
    return pair if ch == '⍁' else transform(pair, xx=-1)


def _question(b, x):
    # Two independent turns. The shoulder flattens a little as it darkens.
    a = min(143, x - 34)
    t = min(0.615 * a, b.pen(23, 78))
    shoulder = 136
    high = 260
    end = -103
    inside = a - t
    w = 0.476 * t
    top = high - 0.862 * t
    stem = path(
        (-a, shoulder),
        (-a, 215, -0.569 * a, high, -0.024 * a, high),
        (0.58 * a, high, a, 213, a, 127),
        (a, 17, w, 27, w, -74),
        (w, end),
        (-w, end),
        (-w, -69),
        (-w, 57, inside, 32, inside, 124),
        (inside, 197 - 0.487 * t, 0.532 * inside, top, 0, top),
        (-0.551 * inside, top, -inside, 199 - 0.487 * t, -inside, shoulder),
    )
    return [stem, disk(0, -213, b.pen(39, 59))]


def _mark(ch, b, x, y, t):
    # Strokes intentionally touching the frame end within the rule.
    # Detached marks have their own white allowance on either side.
    a = x + 0.441 * t
    d = y + 0.441 * t
    span = x - b.pen(33, 43)
    v = b.pen(19, 75)
    if ch in '⌸⍯':
        h = v * 0.864 if ch == '⍯' else v
        k = b.pen(72, 91)
        out = [rule(0, i * k, 2 * span, h) for i in (-1, 1)]
        if ch == '⍯':
            out.append(bar(-0.495 * span, -207, 0.495 * span, 207, 0.941 * h))
        return out
    if ch == '⌹':
        p = b.pen(38, 59)
        h = 0.938 * v
        center = p + 0.5 * h + 55
        return [rule(0, 0, 2 * span, h), disk(0, -center, p), disk(0, center, p)]
    if ch == '⌺':
        return diamond(0, 0, span, min(v, 0.347 * span))
    if ch == '⌻':
        return circle(0, 0, 1.54 * span, min(v, 0.382 * span))
    if ch == '⌼':
        # The large circle joins the side rails. The smaller jot does
        # not, even at the heaviest condensed script master.
        return circle(0, 0, 2 * a, v)
    if ch in '⍃⍄':
        h = 0.774 * a
        dy = v * hypot(2 * a, h) / (2 * a) / 2
        k = -a - 1.6 * dy
        mark = path(
            (-a - 0.357 * t, -dy),
            (a, -h - dy),
            (a, -h + dy),
            (k + 4 * a * dy / h, 0),
            (a, h - dy),
            (a, h + dy),
            (-a - 0.357 * t, dy),
        )
        return [mark] if ch == '⍃' else transform([mark], xx=-1)
    if ch in '⍌⍓':
        h = a * 1.472
        u = 0.5 * v * hypot(a, h) / a
        mark = path(
            (-a, h / 2 + u),
            (-a, h / 2 - u),
            (0, -h / 2 - u),
            (a, h / 2 - u),
            (a, h / 2 + u),
            (0, -h / 2 + u),
        )
        return [mark] if ch == '⍌' else transform([mark], yy=-1)
    if ch in '⍍⍔':
        h = min(498, a * 2.347)
        out = delta(0, 0, a, h, v * 0.967)
        return out if ch == '⍍' else transform(out, yy=-1)
    if ch in '⍇⍈⍐⍗':
        upright = ch in '⍐⍗'
        r = d if upright else a
        wing = min(span, 162) if upright else min(176, 0.796 * a)
        head = 1.116 * wing
        shaft = min(v, wing * 0.632)
        return spin([arrow(r, wing, head, shaft)], '⍇⍗⍈⍐'.index(ch) * pi / 2)
    if ch == '⍞':
        return [quote(y - 298, y - 56, b.pen(70, 118))]
    if ch == '⍠':
        p = b.pen(45, 76)
        return [disk(0, -141, p), disk(0, 141, p)]
    if ch == '⍰':
        return _question(b, x)
    raise KeyError(ch)


def draw(ch, b):
    # All the normal quads have the same edges and advance. Only U+2337
    # contracts the body. Align the centre to the math axis throughout.
    r = b.span / 2 - 22
    h = 427 + 0.211 * (b.t - 71) - 13 * b.narrow
    t = b.pen(23, 99)
    x, y = r - t, h - t
    out = [rect(-r, -h, r, h)]
    if ch in '⍁⍂':
        out += _diagonal(ch, b, x, y)
    else:
        out.append(cut(-x, -y, x, y))
        if ch not in '⎕⌷':
            out += _mark(ch, b, x, y, t)
    return b.finish(ch, out)
