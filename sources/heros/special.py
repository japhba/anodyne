"""Regional letter designs, modifier letters and signs with separate text cuts."""

from __future__ import annotations

from dataclasses import replace
from math import tan, radians

from drawing import Glyph, mix, path, rect, ring, transform
from extended import reserve
from proportions import box
from relations_layout import Frame as MathFrame
import accents
import delimiters
import extensions
import latin
import punctuation

FENCES = dict(
    zip(
        "()[]{}",
        ("parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright"),
    )
)
SMALL_SIGNS = "(){}[]!?¡¿&‹›«»"
SYMBOLS = "^~¦¬°"
SLOPE = tan(radians(12))


def symbol(c, m, level):
    """Match the horizontal weight and axis of the related math operators."""
    f = MathFrame(m, level, 428 if c == '°' else 368 if c == '¦' else 572)
    a = 0.5 * f.span
    h = f.t
    if c == '¬':
        return f.finish(
            c,
            [
                path(
                    (-a, 86 - h),
                    (-a, 86),
                    (a, 86),
                    (a, -128 - 0.839 * h),
                    (a - h, -128 - 0.839 * h),
                    (a - h, 86 - h),
                )
            ],
        )
    if c == '~':
        height = 92 + 0.736 * h
        return f.finish(c, transform(accents.wave(2 * a, height, 0.944 * h), y=-height * 0.5))
    if c == '^':
        top = 432
        z = -38
        side = min(0.764 * a, 1.065 * h)
        cut = min(0.701 * side, 0.353 * a)
        corner = top - (side - 0.5 * cut) * (top - z) / (a - 0.5 * cut)
        return f.finish(
            c,
            [
                path(
                    (-a, z),
                    (-0.5 * cut, top),
                    (0.5 * cut, top),
                    (a, z),
                    (a - side, z),
                    (0, corner),
                    (-a + side, z),
                )
            ],
        )
    if c == '¦':
        return f.finish(c, [rect(-0.5 * h, y, 0.5 * h, z) for y, z in ((-476, -76), (84, 484))])
    if c == '°':
        # Keep the degree circular. Its upper edge follows the numerals.
        a = min(a, 149 + 0.239 * (h - 62))
        d = min(0.94 * h, 0.628 * a)
        return f.finish(c, ring(-a, 433 - 2 * a, a, 433, d, d, 0.5523))
    raise KeyError(c)


def small_sign(c, master, italic):
    """Centre punctuation on the small-cap line, with open lower returns."""
    if c in FENCES:
        base = delimiters.draw(FENCES[c], master)
        sx, sy = 0.842, 0.738
        y = 40
    else:
        base = punctuation.draw(c, master, level=1)
        sx, sy = (0.795, 0.768)
        y = 24 if c in '‹›«»' else 0
    cs = transform(base.contours, xx=sx, yy=sy, y=y)
    if italic:
        cs = transform(cs, xy=SLOPE, x=-192 * SLOPE)
    return Glyph(c, round(base.width * sx), cs)


def eng(c, b):
    if c == 'Eng.alt1':
        # West African form. A lowercase shoulder raised to cap height.
        return extensions.eng(replace(b, xh=b.cap, os=b.os * 0.7), False)
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    if c == 'Eng.alt2':
        # Extend the descending stem past the diagonal and turn it back
        # under the centre of the N, with a square, rising terminal.
        cs = extensions.eng(b, True)[:-1]
        v, _ = latin.n_strokes(b)
        left = l + 0.218 * w
        low = b.desc - 19
        m = mix(left, r, 0.488)
        h = min(0.948 * h, 0.324 * w)
        y = min(-18, low + 0.334 * w)
        k = 0.63
        d = min(0.891 * v, (r - left) * 0.345)
        return cs + [
            path(
                (r, t * 0.218),
                (r, y),
                (r, mix(y, low, k), mix(m, r, k), low, m, low),
                (mix(m, left, k), low, left, mix(y, low, k), left, y),
                (left + d, y + 0.108 * d),
                (left + d, mix(y, low + h, k), mix(m, left + d, k), low + h, m, low + h),
                (mix(m, r - v, k), low + h, r - v, mix(y, low + h, k), r - v, y),
                (r - v, t * 0.218),
            )
        ]
    # A third regional form, with a gap in its left side and the return
    # completely above the baseline. Echo the n entry at the upper left.
    v = min(v, 0.307 * w)
    h = min(h, 0.208 * t)
    high = 0.485 * t
    low = -b.os
    bend = 0.293 * t
    k = 0.621
    m = b.mid
    y = 0.342 * t
    top = t + 0.83 * b.os
    a = l + 0.949 * v
    x = l + 0.573 * w
    inner = x - 0.147 * v
    spring = t * (0.764 - 0.072 * b.dark)
    z = t * (0.693 - 0.041 * b.dark)
    return [
        path(
            (l, high),
            (l, t),
            (a, t),
            (a, spring),
            (mix(a, x, 0.237), mix(spring, top, 0.673), mix(a, x, 0.527), top, x, top),
            (mix(x, r, 0.65), top, r, mix(z, top, 0.631), r, z),
            (r, bend),
            (r, mix(bend, low, k), mix(m, r, k), low, m, low),
            (mix(m, l, k), low, l, mix(bend, low, k), l, bend),
            (l, y),
            (l + v, y),
            (l + v, bend),
            (l + v, mix(bend, low + h, k), mix(m, l + v, k), low + h, m, low + h),
            (mix(m, r - v, k), low + h, r - v, mix(bend, low + h, k), r - v, bend),
            (r - v, z),
            (r - v, mix(z, top - h, 0.655), mix(inner, r - v, 0.652), top - h, inner, top - h),
            (mix(inner, l + v, 0.654), top - h, l + v, mix(high, top - h, 0.661), l + v, high),
        )
    ]


def rhotic(b):
    # The modifier's left bar overlaps a preceding schwa. The exit of
    # the loop stays clear of the following transcribed sound.
    w = round(0.444 * b.w)
    l, r = -0.32 * w, 0.861 * w
    a = 0.183 * w
    z = 0.489 * b.xh
    peak = z + 0.131 * b.xh
    d = z - 0.223 * b.xh
    h = min(b.h * 0.939, 71 + 0.127 * b.h)
    v = min(0.931 * b.v, 0.277 * w + 0.149 * b.v)
    x = a + 0.56 * v
    m = r - 0.189 * w
    return w, [
        path(
            (l, z - 0.39 * h),
            (l, z + 0.433 * h),
            (a - 0.395 * v, z + 0.433 * h),
            (x - 0.453 * v, peak),
            (x + 0.543 * v, peak),
            (x + 0.753 * v, mix(peak, d + h, 0.723), mix(x + v, m, 0.55), d + h, m, d + h),
            (r, d + 1.11 * h),
            (r, d + 0.095 * h),
            (m, d),
            (mix(m, a, 0.617), d, a + 0.071 * v, d + 0.213 * h, a - 0.518 * v, z - 0.39 * h),
            (l, z - 0.39 * h),
        )
    ]


def riyal(b):
    """Two cut stems with separated feet and three parallel inclined beams."""
    w = round(1.126 * b.w)
    l = 0.066 * w
    r = w - l
    width = r - l
    # Slow the gain across the bars before the counters pinch,
    # leaving a little room to darken the heaviest masters.
    v = min(b.v, 0.132 * width + 0.145 * b.v)
    h = min(b.h * 0.979, 79 + 0.20 * b.h)
    stroke = min(0.261 * h, 0.038 * width)
    x = l + 0.373 * width
    y = l + 0.633 * width
    p = x - 0.5 * v
    q = y - 0.5 * v

    # The left-hand foot lies on the upper of the two lower baselines.
    def step(u):
        return 0.204 * (u - l)

    def beam(a, d, y):
        return path(
            (a, y + step(a)),
            (a + stroke, y + step(a + stroke) + h),
            (d, y + step(d) + h),
            (d - stroke, y + step(d - stroke)),
        )

    low = 15
    lower = -163
    top = 732
    left = path(
        (l, low),
        (l + stroke, low + step(l + stroke) + h),
        (p, low + step(p) + h),
        (p, top - 0.747 * v),
        (p + v, top),
        (p + v, low + step(p + v) + 0.995 * h),
        (p + 0.366 * v, low + step(p + 0.366 * v)),
    )
    right = path(
        (q, low + step(q)), (q, top - 0.747 * v - 41), (q + v, top - 41), (q + v, low + step(q + v))
    )
    return w, [left, right, beam(l + 0.044 * width, r, 203), beam(q, r, low), beam(q, r, lower)]


def draw(c, master, level=0, italic=False):
    if c in SYMBOLS:
        return symbol(c, master, level)
    if c in SMALL_SIGNS:
        return small_sign(c, master, italic)
    if c == 'ᴯ':
        b = reserve(box('B', 'text', master, level), 70, 62)
        w = b.w
        z = 0.522 * b.cap
        h = min(b.h * 0.947, b.cap * 0.222)
        cs = latin.capital('B', b) + [
            rect(b.l - 0.13 * b.span, z - 0.437 * h, b.r + 0.104 * b.span, z + 0.405 * h)
        ]
    elif c == 'ᴻ':
        b = box('N', 'text', master, level)
        w = b.w
        cs = transform(latin.capital('N', b), xx=-1, x=w)
    elif c == '˞':
        w, cs = rhotic(box('o', 'text', master, level))
    elif c == '⃁':
        w, cs = riyal(box('H', 'text', master, level))
    elif c == 'fhook.ss03':
        b = box('ƒ', 'text', master, level, 'straight', italic)
        w = b.w
        cs = extensions.extension('ƒ', b)
    elif c.startswith('Eng.alt'):
        b = box('Ŋ', 'text', master, level)
        w = b.w
        cs = eng(c, b)
    else:
        raise KeyError(c)
    if italic:
        cs = transform(cs, xy=SLOPE, x=-236 * SLOPE)
    return Glyph(c, w, cs)
