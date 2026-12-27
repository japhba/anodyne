"""Triangles, diamonds, lozenges and regular polygons."""

from math import cos, hypot, pi, sin, sqrt

from drawing import path, transform
from pictorial_layout import disk, spin


UPRIGHT = '▲△▶▷▼▽◀◁'
SMALL = '▴▵▸▹▾▿◂◃'
CORNERS = '◢◣◤◥◸◹◿◺'
DIAMONDS = {
    '◆': 456,
    '◇': 456,
    '⬥': 309,
    '⬦': 309,
    '⬩': 154,
    '🞗': 83,
    '🞘': 119,
    '🞙': 217,
}
LOZENGES = {
    '◊': 449,
    '⬧': 331,
    '⬨': 331,
    '⬪': 172,
    '⬫': 172,
    '🞝': 95,
    '🞞': 131,
    '🞟': 234,
}
CHARS = (
    UPRIGHT
    + SMALL
    + CORNERS
    + ''.join(DIAMONDS)
    + ''.join(LOZENGES)
    + '◈◬◭◮⬖⬗⬘⬙🞚🞛🞜🞠►▻◄◅⬟⬠⬡⬢⬣⭓⭔🞀🞁🞂🞃'
)


def _triangle(ch, b):
    # Draw an upright triangle around its incenter. The same normal offset
    # on all three sides leaves the small sizes with three equal strokes.
    half = ch in '◭◮'
    marked = half or ch == '◬'
    ratio = 0.396 if ch in SMALL else 1
    height = 694 * ratio
    x = height / sqrt(3)
    y = height / 2
    turn = 0 if marked else (SMALL if ch in SMALL else UPRIGHT).index(ch) // 2
    out = [path((-x, -y), (0, y), (x, -y))]
    if ch in '△▷▽◁▵▹▿◃' or marked:
        t = b.pen(16, 54) if ch in SMALL else b.pen(23, 93 if marked else 114)
        k = 1 - 3 * t / height
        a = x * k
        tip, foot = y - 2 * t, t - y
        out.append(
            path((0 if ch == '◭' else -a, foot), (0, tip), (0 if ch == '◮' else a, foot), hole=True)
        )
        if ch == '◬':
            out.append(disk(0, -y / 3, b.pen(46, 75)))
    advance = (height if turn % 2 else 2 * x) + (120 if ratio == 1 else 88)
    return b.finish(ch, advance, spin(out, -pi / 2 * turn))


def _pointer(ch, b):
    # These four are longer than the ordinary sideways triangles.
    x, y = 311, 157
    out = [path((-x, -y), (x, 0), (-x, y))]
    if ch in '▻◅':
        radius = (2 * x * y) / (y + hypot(2 * x, y))
        t = b.pen(18, 70)
        v = (1 - t / radius) * y
        out += [path((-x + t, -v), (x - t * hypot(2 * x, y) / y, 0), (-x + t, v), hole=True)]
    return b.finish(ch, 753, transform(out, xx=-1) if ch in '◄◅' else out)


def _corners(ch, b):
    r = 357
    out = [path((-r, -r), (r, -r), (r, r))]
    if ch in '◸◹◺◿':
        turn = '◿◺◸◹'.index(ch)
        t = b.pen(21, 100)
        e = r - t
        d = e - sqrt(2) * t
        out.append(path((-d, -e), (e, -e), (e, d), hole=True))
    else:
        turn = '◢◣◤◥'.index(ch)
    return b.finish(ch, 838, spin(out, -turn * pi / 2))


def _half(ch, b):
    r = 380
    out = [path((-r, -r / 2), (0, r / 2), (r, -r / 2))]
    turn = '🞁🞂🞃🞀'.index(ch)
    return b.finish(ch, 2 * r + 114 if turn % 2 == 0 else r + 114, spin(out, -turn * pi / 2))


def _diamond(x, y, hole=False):
    return path((-x, 0), (0, y), (x, 0), (0, -y), hole=hole)


def _rhombus(ch, b):
    if ch in DIAMONDS or ch in LOZENGES:
        y = DIAMONDS.get(ch) or LOZENGES[ch]
        x = y if ch in DIAMONDS else 0.603 * y
        out = [_diamond(x, y)]
        if ch in '◇⬦◊⬨⬫':
            t = b.pen(min(21, 0.155 * x), min(106, 0.511 * x))
            k = 1 - t * hypot(x, y) / (x * y)
            out.append(_diamond(x * k, y * k, True))
        return b.finish(ch, 2 * x + 114, out)
    if ch == '🞠':
        x, y = 241, 402
        k = 1 - b.pen(21, 70) * hypot(x, y) / (x * y)
        inner = b.pen(0.352, 0.438)
        return b.finish(
            ch,
            2 * x + 115,
            [_diamond(x, y), _diamond(x * k, y * k, True), _diamond(x * inner, y * inner)],
        )
    r = 408
    q = r - b.pen(21, 81) * sqrt(2)
    out = [_diamond(r, r)]
    if ch in '⬖⬗⬘⬙':
        turn = '⬖⬙⬗⬘'.index(ch)
        out += spin([path((0, -q), (q, 0), (0, q), hole=True)], turn * pi / 2)
    else:
        out.append(_diamond(q, q, True))
        if ch == '🞜':
            u = 204 - b.pen(29, 102)
            out += [_diamond(204, 204), _diamond(u, u, True)]
        else:
            d = {'◈': 172, '🞚': 116, '🞛': 221}[ch] + b.pen(0, 18)
            out.append(_diamond(d, d))
    return b.finish(ch, 938, out)


def _polygon(ch, b):
    n = 5 if ch in '⬟⬠⭓⭔' else 6
    r = 401
    turn = pi / 2 if ch in '⬣⭓⭔' else 0
    shape = [(sin(turn + 2 * i * pi / n), cos(turn + 2 * i * pi / n)) for i in range(n)]
    xs, ys = zip(*shape)
    dx = r * (max(xs) + min(xs)) / 2
    dy = r * (max(ys) + min(ys)) / 2

    def poly(k, hole):
        return path(*[(k * x - dx, k * y - dy) for x, y in shape], hole=hole)

    out = [poly(r, False)]
    if ch in '⬠⬡⭔':
        out.append(poly(r - b.pen(22, 109) / cos(pi / n), True))
    return b.finish(ch, (max(xs) - min(xs)) * r + 114, out)


def draw(ch, b):
    if ch in UPRIGHT or ch in SMALL or ch in '◬◭◮':
        return _triangle(ch, b)
    if ch in CORNERS:
        return _corners(ch, b)
    if ch in '►▻◄◅':
        return _pointer(ch, b)
    if ch in '🞀🞁🞂🞃':
        return _half(ch, b)
    if ch in '⬟⬠⬡⬢⬣⭓⭔':
        return _polygon(ch, b)
    return _rhombus(ch, b)
