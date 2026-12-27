"""Slashes, angles of four kinds and the folded vertical strokes."""

from math import hypot

from drawing import mix, path, transform
from pictorial_layout import disk


def _slash(b):
    h, w = b.h, b.span
    v = b.pen(20, 104) if b.ch == '⁄' else b.pen(29, 162)
    v *= hypot(1, (w - v) / h)
    return [path((0, 0), (v, 0), (w, h), (w - v, h))]


def _zigzag(b):
    # Nine folds in the oblique bar, ten in the fences. Vary stroke
    # thickness around the fold line so a heavy pair still has a channel.
    n = 9 if b.ch == '⦚' else 10
    double = b.ch == '⧚'
    interval = 170 + 41 * (b.grow - 1) if double else 0
    nominal = 85 + 11 * (b.grow - 1)
    t = b.pen(44, 128) + 12 * (1 - b.pressure)
    run = b.span - interval - nominal
    a = 0.5 * (nominal - t)
    left = [(a + (run if (n - i) % 2 else 0), i * b.h / n) for i in range(n + 1)]
    right = [(x + t, y) for x, y in reversed(left)]
    out = [path(*left, *right)]
    return out + transform(out, x=interval) if double else out


def _angle(b):
    w, z = b.span, b.h
    m = z / 2
    double = b.ch == '⟪'
    pitch = 171 + 46 * (b.grow - 1) if double else 0
    width = w - pitch
    t = b.pen(26, 119 if double else 128 if b.ch == '⦑' else 145)
    v = t * hypot(1, (width - t) / m)
    lip = t * 0.182
    out = [
        path(
            (0, m - lip),
            (0, m + lip),
            (width - v, z),
            (width, z),
            (v + lip * (width - v) / m, m),
            (width, 0),
            (width - v, 0),
        )
    ]
    if double:
        out += transform(out, x=pitch)
    if b.ch == '⦑':
        r = b.pen(35, 62)
        x = max(v + 1.38 * r + 39, 0.479 * width)
        out.append(disk(x, m, r))
    return out


def _barred(b):
    w, z = b.span, b.h
    m = z / 2
    v = b.pen(26, 82)
    t = 1.095 * v
    r = w - v
    x = t + 0.17 * v
    side = (m - 0.148 * v) * v / (w - t)
    return [
        path((0, m - 0.148 * v), (0, m + 0.148 * v), (w - t, z), (w, z), (w, 0), (w - t, 0)),
        path((x, m), (r, z - side), (r, side), hole=True),
    ]


def _curved(b):
    w, z = b.span, b.h
    m = z / 2
    t = b.pen(26, 144)
    a = w - t
    lip = t * 0.308
    x = t + 0.636 * lip
    return [
        path(
            (0, m + lip),
            (0.431 * a, mix(m, z, 0.223) + lip, 0.823 * a, mix(m, z, 0.631), a, z),
            (w, z),
            (mix(x, w, 0.827), mix(m, z, 0.592), mix(x, w, 0.463), mix(m, z, 0.195), x, m),
            (mix(x, w, 0.463), mix(m, 0, 0.195), mix(x, w, 0.827), mix(m, 0, 0.592), w, 0),
            (a, 0),
            (0.823 * a, mix(m, 0, 0.631), 0.431 * a, mix(m, 0, 0.223) - lip, 0, m - lip),
        )
    ]


def diagonal(b):
    if b.ch in '/⁄':
        return _slash(b)
    if b.ch in '⧘⧚⦚':
        return _zigzag(b)
    if b.ch == '⧼':
        return _curved(b)
    if b.ch == '⦉':
        return _barred(b)
    return _angle(b)
