"""APL composites, including the tack, vane and tilde families."""

from math import cos, hypot, pi, sin

from drawing import bar, oval, path, rect, transform
from pictorial_layout import disk, spin
from relations_layout import angle, circle, cup, rule, subset, wave
from technical_layout import arrow, delta, diamond, quote


CELLS = (
    ("⌶⍊⍎⍑⍕⍡⍨⍫⍬⍭⍱⍲", 756),
    ("⌽⍉⍜⍥", 672),
    ("⌾⍟", 772),
    ("⌿⍀", 539),
    ("⍅⍆", 704),
    ("⍏⍖", 699),
    ("⍋⍒⍙", 530),
    ("⍘⍛⍮", 440),
    ("⍚", 862),
    ("⍝", 696),
    ("⍢", 600),
    ("⍣", 524),
    ("⍤", 438),
    ("⍦", 682),
    ("⍧", 668),
    ("⍩", 572),
    ("⍪", 344),
)


def _dots(b, high):
    d = b.pen(39, 66)
    a = max(d + 27, 98 * b.scale)
    return [disk(-a, high + d + 58, d), disk(a, high + d + 58, d)]


def _underbar(b):
    h = b.pen(21, 87)
    return rule(0, -428, b.span, h)


def _star(r, t):
    # APL's star is a five-spoke asterisk with flat ends. Its upright
    # arm and broad lower gap remain clear inside the circle.
    points = []
    for i in range(5):
        a = i * 2 * pi / 5
        for x, y in ((-0.5 * t, r), (0.5 * t, r), (0.5 * t, 0.647 * t)):
            points.append((x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)))
    return path(*points)


def _round(ch, b):
    r = b.span / 2
    t = b.pen(23, 101)
    out = circle(0, 0, 2 * r, t)
    if ch == '⌽':
        out.append(rect(-0.453 * t, -416, 0.453 * t, 416))
    elif ch == '⍉':
        x = 0.348 * b.span
        out.append(bar(-x, 409, x, -409, 0.898 * t))
    elif ch == '⌾':
        inner = 0.465 * (r - t) + 0.205 * t
        out += circle(0, 0, 2 * inner, min(0.917 * t, 0.548 * inner))
    elif ch == '⍟':
        d = r - t - b.pen(37, 51)
        out.append(_star(d, min(0.977 * t, 0.459 * d)))
    elif ch == '⍜':
        out.append(_underbar(b))
    else:
        out += _dots(b, r)
    return out


def _tacks(ch, b):
    h = 317 + 0.156 * (b.t - 71)
    t = b.pen(23, 112)
    w = b.span
    out = [rect(-t / 2, -h + 0.423 * t, t / 2, h - 0.423 * t if ch == '⌶' else h)]
    if ch == '⌶':
        out += [rule(0, h - t / 2, w, t)]
    if ch in '⍎⍕':
        r = min(0.632 * h, 0.286 * w)
        out += circle(0, 0, 2 * r, 0.827 * t)
    out.append(rule(0, -h + t / 2, w, t))
    if ch in '⍊⍑':
        out.append(rule(0, -h - b.pen(127, 153), w, b.pen(22, 99)))
    if ch in '⍑⍕⍡':
        out = transform(out, yy=-1)
    if ch == '⍡':
        out += _dots(b, h)
    return out


def _vanes(ch, b):
    # Use the same proportions for the heads on all four vanes. At
    # narrow widths, contract each horizontal part independently.
    t = b.pen(23, 106)
    vertical = ch in '⍏⍖'
    r = b.span / 2
    h = 342 + 0.186 * (b.t - 71)
    a, d = (h, r) if vertical else (r, h)
    wing = min(0.553 * a, 0.648 * d)
    head = 1.048 * wing
    out = [arrow(a, wing, head, t), rect(-t / 2, -d, t / 2, d)]
    return spin(out, '⍅⍖⍆⍏'.index(ch) * pi / 2)


def _slashes(ch, b):
    x = b.span / 2
    t = b.pen(22, 105)
    y = 392 + 0.268 * (b.t - 71)
    offset = 0.795 * x
    v = t * hypot(1, offset / y) / 2
    out = [
        path((-offset - v, -y), (-offset + v, -y), (offset + v, y), (offset - v, y)),
        rule(0, 0, 2 * x, t),
    ]
    return out if ch == '⌿' else transform(out, xx=-1)


def _stile(ch, b):
    # Subtract both side windows from the upright triangle directly.
    # This leaves one unbroken stroke from the apex through the base.
    a = b.span / 2
    y = 267 + 0.208 * (b.t - 71)
    t = min(b.pen(21, 74), 0.365 * a)
    s = t * 0.462
    h = 2 * y
    x = a - t * (a + hypot(a, h)) / h
    peak = y - t * hypot(a, h) / a
    apex = y - s * h / a
    end = 416
    edge = path(
        (-s, end),
        (s, end),
        (s, apex),
        (a, -y),
        (s, -y),
        (s, -end),
        (-s, -end),
        (-s, -y),
        (-a, -y),
        (-s, apex),
    )
    eye = path((s, -y + t), (x, -y + t), (s, peak - s * h / a), hole=True)
    out = [edge, eye] + transform([eye], xx=-1)
    return out if ch == '⍋' else transform(out, yy=-1)


def _shoes(ch, b):
    a = b.span / 2
    h = 274 + 0.213 * (b.t - 71)
    t = b.pen(23, 99)
    if ch == '⍝':
        out = cup(2 * a, 2 * h + 106, t, cap=True)
        d = min(a - t - 42, 151 + 0.21 * (b.t - 71))
        return out + circle(0, 0, 2 * d, min(t * 0.889, 0.502 * d))
    if ch == '⍦':
        out = cup(2 * a, 2 * h, t)
    else:
        out = [subset(2 * a, 2 * h, t)]
    return out + [rect(-0.467 * t, -412, 0.467 * t, 412)]


def _marks(ch, b):
    a = b.span / 2
    t = b.pen(22, 89)
    if ch == '⍘':
        out = [quote(87, 356, b.pen(77, 139) + 3 * b.small)]
    elif ch == '⍙':
        out = delta(0, 0, a, 528, t)
    elif ch == '⍚':
        out = diamond(0, 67, a, t)
    elif ch == '⍛':
        out = circle(0, 0, 2 * a, min(t, 0.505 * a))
    else:
        d = b.pen(41, 73)
        x = 0.107 * a
        out = [
            path(
                (x - d, -36),
                (x + d, -36),
                (x + 0.685 * d, -123, x + 0.31 * d, -189, x - 0.99 * d, -269),
                (x - 1.812 * d, -269),
                (x - 0.926 * d, -155),
            )
        ]
        if ch == '⍪':
            return out + [rule(0, 104, 2 * a, t)]
        out.append(disk(x, 141, d))
    return out + [_underbar(b)]


def _with_dots(ch, b):
    r = b.span / 2
    t = b.pen(22, 89)
    if ch == '⍢':
        h = 295
        out = transform(delta(0, 0, r, 2 * h, t), yy=-1)
    elif ch == '⍣':
        h = r
        out = [_star(h, min(t, 0.523 * h))]
    elif ch == '⍤':
        h = r
        out = circle(0, 0, 2 * r, min(t, 0.514 * r))
    elif ch == '⍨':
        h = b.pen(81, 136)
        out = [wave(2 * r, 2 * h, t)]
    else:
        h = 219
        out = transform([angle(2 * r, 2 * h, t)], xx=-1)
    return out + _dots(b, h)


def _waves(ch, b):
    r = b.span / 2
    t = b.pen(21, 94)
    h = b.pen(68, 95) if ch in '⍫⍱⍲' else b.pen(71, 119)
    out = [wave(2 * r, 2 * h, t * 0.773)]
    a = r * 0.721
    if ch == '⍬':
        z = 321 + 0.153 * (b.t - 71)
        return out + [
            oval(-a, -z, a, z, 0.582),
            oval(-a + t, -z + t, a - t, z - t, 0.582, hole=True),
        ]
    if ch == '⍭':
        return out + [rect(-t / 2, -409, t / 2, 409)]
    if ch == '⍫':
        return out + transform(delta(0, 17, 0.768 * r, 636, t * 0.741), yy=-1)
    mark = angle(548, 1.88 * r, t * 0.846)
    return out + spin([mark], pi / 2 if ch == '⍱' else -pi / 2)


def draw(ch, b):
    if ch in '⌽⌾⍉⍜⍟⍥':
        out = _round(ch, b)
    elif ch in '⌶⍊⍎⍑⍕⍡':
        out = _tacks(ch, b)
    elif ch in '⍅⍆⍏⍖':
        out = _vanes(ch, b)
    elif ch in '⌿⍀':
        out = _slashes(ch, b)
    elif ch in '⍋⍒':
        out = _stile(ch, b)
    elif ch in '⍝⍦⍧':
        out = _shoes(ch, b)
    elif ch in '⍘⍙⍚⍛⍪⍮':
        out = _marks(ch, b)
    elif ch in '⍢⍣⍤⍨⍩':
        out = _with_dots(ch, b)
    else:
        out = _waves(ch, b)
    return b.finish(ch, out)
