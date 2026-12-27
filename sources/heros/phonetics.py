"""Non-decomposing digraphs, hooked letters and transcriptions.

Terminals that would clash if two letters were simply put side by side
share a vertical or a crossbar. Added curls and hooks are drawn at full
type size. Their seating follows each letter's lower stroke.
"""

from __future__ import annotations

from dataclasses import replace
from math import radians, tan

import accents
import extended
import latin
from drawing import Glyph, bar, bounds, mix, oval, path, rect, ring, transform
from extended import regular, reserve, turn, flip, stem_tail
from geom import Contour, runs_on_line
from proportions import box

# Unicode titlecase letters have distinct lower and upper parts.
DIGRAPHS = dict(
    zip("ǄǅǆǇǈǉǊǋǌǱǲǳ", ("DZ", "Dz", "dz", "LJ", "Lj", "lj", "NJ", "Nj", "nj", "DZ", "Dz", "dz"))
)
TILDES = dict(zip("ᵬᵭᵮᵯᵰᵱᵲᵳᵴᵵᵶɫⱢ", "bdfmnprrstzlL"))
PALATAL = dict(zip("ᶀᶁᶂᶃᶄᶅᶆᶇᶈᶉᶊᶋᶌᶍᶎƫ", "bdfgklmnprsʃvxzt"))
RETRO = dict(zip("ᶏᶐᶒᶓᶔᶕᶖᶗᶘᶙᶚʂⱤ", "aɑeɛɜəiɔʃuʒsR"))
LIGATED = dict(
    zip(
        "ɮʣʤʥʦʧʨʩʪʫᵺỺỻ",
        ("lʒ", "dz", "dʒ", "dz", "ts", "tʃ", "tc", "fŋ", "ls", "lz", "th", "IL", "tt"),
    )
)
CURLS = dict(zip("ȡȴȵȶɕʆʑʓ", "dlntcʃzʒ"))
HOOKS = {'ɚ': 'ə', 'ɝ': 'ɜ'}
SHAPES = {
    'ƕ': 'm',
    'Ƕ': 'M',
    'ƪ': 'ʃ',
    'ƺ': 'ʒ',
    'ƻ': '2',
    'ƾ': 'ʕ',
    'Ȣ': 'O',
    'ȣ': 'o',
    'ᴕ': 'O',
    'ȸ': 'œ',
    'ȹ': 'œ',
    'ȿ': 's',
    'ɀ': 'z',
    'ɞ': 'ε',
    'ɤ': 'ɣ',
    'ɬ': 'ł',
    'ʄ': 'ʃ',
    'ʅ': 'ɩ',
    'ʝ': 'j',
    'ʬ': 'w',
    'ʭ': 'H',
    'ʮ': 'h',
    'ʯ': 'h',
    'ᴤ': 'ʕ',
    'ᴥ': 'o',
    'ᴫ': 'Л',
    'ᵫ': 'œ',
    'ᵷ': 'ɡ',
    'ᵹ': 'ʒ',
    'ᵼ': 'ɩ',
    'ᶑ': 'd',
    'ẚ': 'a',
    'ẜ': 'ſ',
    'ẝ': 'ſ',
    'Ỽ': 'O',
    'ỽ': 'o',
    'Ỿ': 'Y',
    'ỿ': 'y',
    'Ⱡ': 'L',
    'ⱡ': 'ł',
    'Ᵽ': 'P',
    'ⱱ': 'v',
    'Ⱳ': 'W',
    'ⱳ': 'w',
    'ⱴ': 'v',
    'ⱷ': 'φ',
    'ⱸ': 'e',
    'ⱹ': 'ɹ',
}
CHARS = ''.join(DIGRAPHS | TILDES | PALATAL | RETRO | LIGATED | CURLS | HOOKS | SHAPES)


def limited(stroke, limit):
    """Continue to add a little ink after saving space for a tight counter."""
    return stroke - 0.87 * max(0, stroke - limit)


def pair(c, master, level, italic, variant):
    style = 'smallcaps' if variant == 'smallcaps' else 'text'
    first, last = DIGRAPHS[c]
    left = box(first, style, master, level, '', italic)
    right = box(
        last,
        style,
        master,
        level,
        'descender' if last == 'J' and variant == 'descender' else '',
        italic,
    )
    tuck = 0.031 if first == 'D' or last == 'J' else 0.008
    if c == 'Ǉ' and variant == 'descender':
        tuck = 0.006
    x = left.w - round(tuck * left.w)
    cs = regular(first, left)
    tail = regular(last, right)
    cs += transform(tail, x=x)
    if c in 'Ǆǅǆ':
        caron = accents.draw('\u030c', 'compact' if style == 'smallcaps' else '', master)
        t = bounds(tail)[3] + (52 if master[-1] == 6 else 42)
        cs.extend(transform(caron.contours, x=x + right.mid, y=t - caron.bounds()[1]))
    return x + right.w, cs


def abut(c, master, level, italic, variant):
    left, right = LIGATED[c]
    style = 'smallcaps' if variant == 'smallcaps' else 'text'
    a = box(left, style, master, level, '', italic)
    b = box(right, style, master, level, '', italic)
    # Put the join on one side of the bowl. Keep a single continuous
    # white, opening to the baseline on the affricates and to the top on ls.
    aa = box(left, style, (master[0], master[1], 0, master[3]), level, '', italic)
    bb = box(right, style, (master[0], master[1], 0, master[3]), level, '', italic)
    lead = aa.r - bb.l
    t = b.xh
    h = min(0.891 * a.h, 0.193 * t)
    if c == 'Ỻ':
        return pair_direct(left, right, a, b, aa.w)
    if c == 'ỻ':
        x = lead - 0.041 * a.w
        cs = regular(left, a) + transform(regular(right, b), x=x)
        cs.append(rect(a.mid, t - 0.913 * a.h, x + b.mid, t))
        return round(x + b.w), cs
    if c in 'ʣʤʥɮʪʫ':
        x = lead + 52
        cs = regular(left, a)
        bound = bounds(cs[:1])[2]
        if c in 'ʣʥ':
            # Run the head of z into d in a single stroke. Coincident
            # edges on a separate bridge can part between masters.
            join = bound - 0.062 * a.w - x
            tail = curled_z(b, join) if c == 'ʥ' else latin.zed(b, t, join)
            return round(x + b.w), cs + transform(tail, x=x)
        cs += transform(regular(right, b), x=x)
        if c == 'ʪ':
            # Leave space for the entry into s. The descender of l turns
            # into the bottom of the lower bowl instead.
            cs.append(rect(bound - 0.052 * a.w, -b.os, x + b.mid, h - b.os))
        elif c == 'ʫ':
            cs.append(rect(bound - 0.052 * a.w, 0, x + b.mid, min(b.h, 0.236 * t)))
        else:
            height = min(b.h, 0.172 * (t - b.desc))
            cs.append(rect(bound - 0.062 * a.w, t - height, x + b.mid, t))
        return round(x + b.w), cs
    if c == 'ʩ':
        x = lead + 28
        a = replace(a, xh=b.xh)
        cs = regular(left, a) + transform(regular(right, b), x=x)
        cs.append(rect(a.mid, t - 0.901 * a.h, x + b.l + 0.4 * b.v, t))
        return round(x + b.w), cs
    if c == 'ʨ':
        from additional_transcription import curled_bottom

        x = lead + 49
        # Bring the foot level with the rising curl. The ordinary t has
        # a small upturn at the tip which would leave a spur at this join.
        body = regular('t', replace(a, h=min(0.934 * b.h, 0.169 * t)))
        low = -0.51 * a.os
        high = low + min(0.867 * b.h, 0.157 * t)
        p = body[0].pts
        for i, (u, y) in enumerate(p):
            if u == a.r and y < 0.4 * t:
                p[i] = (u, low if y < 0.5 * (low + high) else high)
        tail = curled_bottom(replace(b, cap=t), stretched=True, foot_join=a.r - x - 0.061 * a.span)
        return round(x + b.w), body + transform(tail, x=x)
    if c in 'ʦʧ':
        x = lead + 24 if c == 'ʦ' else aa.r - bb.mid + 43 + aa.v * 0.532
        left_body = regular('t', a)
        if c == 'ʧ':
            # Share the crossbar with the shaft of esh. Its lower terminal
            # turns below the foot of the t.
            b = replace(b, desc=b.desc - 41, h=min(b.h, 112))
            bridge = rect(a.mid, t - 0.913 * a.h, x + b.mid, t)
        else:
            bridge = rect(a.mid, t - h, x + b.mid, t)
        tail = regular(right, b)
        cs = left_body + [bridge] + transform(tail, x=x)
        return round(x + b.w), cs
    # The diagonal passes through the straight of t below the crossbar,
    # then through the left stem of h, leaving both shoulders intact.
    x = lead + 52
    thick = min(0.693 * a.v, 0.143 * t)
    start = (a.l - 0.04 * a.span, 0.247 * t)
    end = (x + b.l + 0.576 * b.span, 0.609 * t)
    return round(x + b.w), regular(left, a) + transform(regular(right, b), x=x) + [
        bar(*start, *end, thick)
    ]


def pair_direct(left, right, a, b, x):
    return round(x + b.w), regular(left, a) + transform(regular(right, b), x=x)


def ou(b, lower=False):
    """The lowercase has tall horns and a round bowl. The small capital
    has a wider, flatter eye with both horns cut at small-cap height.
    """
    l, r, w, t = b.l, b.r, b.span, b.cap
    high = 0.93 * b.xh if lower else t * 0.632
    v = min(b.v, 0.267 * w)
    h = min(0.95 * b.h, 0.216 * high)
    p = l + 0.069 * w
    q = r - 0.069 * w
    m = b.mid
    # Draw a rounder upper pair than the body of U. Its outside arc
    # crosses each shoulder once, with a continuous white between horns.
    d = 0.938 * v
    z = high + b.os - 0.939 * h
    y = mix(z + h, t, 0.594)
    horns = path(
        (p, t),
        (p, y),
        (p, mix(y, z, 0.589), mix(m, p, 0.608), z, m, z),
        (mix(m, q, 0.608), z, q, mix(y, z, 0.589), q, y),
        (q, t),
        (q - d, t),
        (q - d, y),
        (q - d, mix(y, z + h, 0.602), mix(m, q - d, 0.624), z + h, m, z + h),
        (mix(m, p + d, 0.624), z + h, p + d, mix(y, z + h, 0.602), p + d, y),
        (p + d, t),
    )
    return ring(l, -b.os, r, high + b.os, v, h, 0.602) + [horns]


def lower_stroke(cs, b, xpos):
    """The foot at an optical fraction of the interval, never the dot."""
    x = mix(b.l, b.r, xpos)
    runs = runs_on_line(Glyph('', 0, cs), x=x)
    if not runs:
        return x, 0
    y0, y1 = min(runs)
    return x, y0 + min(34, 0.663 * (y1 - y0))


def tail(b, start, step=None):
    """The return opens to the left when reflected for the palatal series."""
    v = min(0.799 * b.v, 108)
    h = min(0.768 * b.h, 89)
    d = -b.desc * 1.013
    room = min(219, v + 103)
    x = 0.26 * room
    k = 0.641
    # Draw the palatal step and the hook in a single stroke. Coincident
    # corners on separate contours can round apart in the Italic.
    if step:
        edge, depth = step
        finish = [(v, -depth), (edge, -depth), (edge, start)]
    else:
        finish = [(v, start)]
    return [
        path(
            (0, start),
            (0, -0.583 * d),
            (0, -0.837 * d, x, -d, 0.817 * room, -d),
            (room, -d),
            (room, -d + h),
            (0.89 * room, -d + h),
            (mix(0.89 * room, v, k), -d + h, v, -0.457 * d, v, -0.423 * d),
            *finish,
        )
    ]


def retro_ezh(b):
    # The hooked ezh and its affricate share a shallow bowl. Let its
    # lower left lip meet the hook just below the text baseline.
    q = replace(b, desc=-0.104 * b.xh)
    cs = regular('ʒ', q)
    x, y = lower_stroke(cs, q, 0.241)
    return cs + transform(tail(b, 8), x=x - 0.5 * min(0.799 * b.v, 108), y=y)


def palatal_return(b, x):
    # The short horizontal step is essential in m and n. A continuous
    # downward extension would read as a labiodental m or an eng.
    v = min(0.799 * b.v, 108)
    end = x + 1.183 * v + 11
    depth = min(0.736 * b.h, 0.285 * -b.desc)
    return transform(tail(b, 4, (end - x + 0.39 * v, depth)), xx=-1, x=end)


def retro_esh(b):
    # A full retroflex turn grows out of the shallow foot. Attaching
    # another stroke beside the normal descender leaves only a small spur.
    low = -0.074 * b.xh
    esh = regular('ʃ', replace(b, desc=low, h=min(b.h, 0.163 * b.xh)))
    return esh + transform(tail(replace(b, desc=0.874 * b.desc), 12), x=b.l, y=low)


def attach(b, cs, base, c, palatal):
    # The stroke under a round can sit further out than the stroke under
    # a diagonal. Keep each choice fixed throughout interpolation.
    fraction = {
        'b': 0.624,
        'd': 0.86,
        'f': 0.405,
        'g': 0.907,
        'k': 0.905,
        'l': 0.5,
        'm': 0.903,
        'n': 0.902,
        'p': 0.793,
        'r': 0.154,
        'z': 0.751,
        't': 0.717,
        's': 0.626,
        'x': 0.877,
        'v': 0.504,
        'ɑ': 0.874,
        'a': 0.766,
        'i': 0.5,
        'ɔ': 0.339,
        'ɛ': 0.628,
        'ɜ': 0.377,
        'ə': 0.79,
        'e': 0.673,
        'u': 0.882,
        'ʒ': 0.377,
        'ʃ': 0.5,
        'R': 0.92,
    }.get(base, 0.5)
    x, y = lower_stroke(cs, b, fraction)
    v = min(0.799 * b.v, 108)
    if base in 'lmndgraɑu':
        # Seat a hook exactly on the stem at the baseline.
        if base == 'l':
            x = b.mid
        elif base == 'r':
            x = b.l + 0.5 * min(b.v, 0.458 * b.span)
        else:
            x = b.r - 0.5 * min(b.v, (0.233 if base == 'm' else 0.324) * b.span)
        y = 0.012 * b.xh
    if base in 'fi':
        x = (b.l + 0.258 * b.span + 0.5 * min(b.v, 0.557 * b.span)) if base == 'f' else 0.506 * b.w
        y = 0
    if base in 'gʃ':
        x = b.r - 0.087 * b.span if base == 'g' else b.mid
    if base == 's' and c == 'ʂ':
        x, y = lower_stroke(cs, b, 0.239)
    if base in 'Rkx':
        runs = runs_on_line(Glyph('', 0, cs), y=8)
        x = sum(runs[-1]) / 2
        y = 0
    if base in 'bzvpdtɔɛɜəe':
        y = min(y, 0.142 * b.xh)
    if palatal and base in 'dfklmnrvxtz':
        return cs + palatal_return(b, x)
    if palatal and base in 'gʃ':
        a = b.r + (227 if base == 'g' else 128)
        hook = tail(b, 0.787 * v, (a - x, 0))
        return cs + transform(hook, xx=-1, x=a, y=0.024 * b.xh)
    shift = 0.5 * v if palatal else -0.5 * v
    if base == 'p':
        x, y = lower_stroke(cs, b, 0.821)
    start = min(0.43 * v, 18)
    return cs + transform(tail(b, start), xx=-1 if palatal else 1, x=x + shift, y=y)


def curl(b, key):
    if key == 'l':
        x = b.mid
    elif key == 't':
        x = b.l + 0.467 * b.span
    else:
        x = b.r - 0.5 * min(b.v, 0.34 * b.span)
    d = -0.812 * (135 + 0.211 * b.h) - 21
    return joined_knot(b, x, 0.105 * b.xh, d)


def joined_knot(b, x, top, y):
    # The eye has a common tangent with the descending stem. This avoids
    # a triangular white wedge between two otherwise independent curves.
    w = 153 + 0.18 * b.w
    h = 135 + 0.211 * b.h
    weight = min(0.765 * b.v, 0.281 * w)
    t = min(0.674 * b.h, 0.277 * h)
    l = -0.47 * weight
    a = 0.53 * weight
    z = 0.371 * h
    d = 0.54 * w
    return transform(
        [
            path(
                (l, top - y),
                (a, top - y),
                (a, z),
                (0.216 * w, 0.659 * h, 0.357 * w, 0.812 * h, d, 0.812 * h),
                (0.857 * w, 0.812 * h, w, 0.558 * h, w, 0.254 * h),
                (w, -0.094 * h, 0.89 * w, -0.304 * h, d, -0.304 * h),
                (a, -0.304 * h),
                (l - 0.201 * weight, -0.63 * h),
                (l - 0.167 * w, -0.498 * h),
                (l, 0.037 * h),
            ),
            path(
                (a + 0.075 * w, -0.304 * h + t),
                (d, -0.304 * h + t),
                (0.741 * w, -0.304 * h + t, w - weight, 0.074 * h, w - weight, 0.229 * h),
                (w - weight, 0.472 * h, 0.695 * w, 0.812 * h - t, d, 0.812 * h - t),
                (
                    mix(a, d, 0.331),
                    0.812 * h - t,
                    a + 0.108 * w,
                    0.142 * h,
                    a + 0.075 * w,
                    -0.304 * h + t,
                ),
                hole=True,
            ),
        ],
        x=x,
        y=y,
    )


def curled_z(b, join=None):
    h = min(b.h, 0.228 * b.xh)
    t = b.xh
    w = b.span
    l, r = b.l, b.r
    x = l + 0.249 * w
    y = -0.03 * t
    d = min(1.37 * b.v, 0.421 * w)
    head = l + 0.023 * w if join is None else join
    # Measure the return from the opposite diagonal at the same height.
    # A fixed offset from the side can pinch the Thin stroke to a hair.
    toe = l - 0.017 * w
    inside = mix(toe, r - d, (0.4 * h + 0.063 * t) / (1.063 * t - h))
    bend = max(l + 0.776 * d, inside + 0.67 * d)
    # One contour from the head through the diagonal and around the loop.
    # A shallow fork marks the crossing. The lowest stroke turns out below it.
    a = 169 + 0.189 * b.w
    z = 137 + 0.275 * b.h
    weight = min(0.713 * b.v, 0.281 * a)
    thin = min(0.674 * b.h, 0.273 * z)
    u = min(x + 0.066 * a, x - 0.068 * a + 0.153 * d)
    v = y - 0.145 * z + 0.257 * d
    lift = max(u + 0.164 * a, bend + 0.077 * a)
    rise = min(v + 0.287 * z, 0.4 * h - 0.042 * z)
    low = y - 0.264 * z
    high = y + 0.672 * z
    start = x + 0.17 * a + 0.121 * weight
    return [
        path(
            (toe, -0.063 * t),
            (r - d, t - h),
            (head, t - h),
            (head, t),
            (r, t),
            (r, t - 0.931 * h),
            (bend, 0.4 * h),
            (u, v),
            (lift, rise, max(lift, x + 0.328 * a), high, x + 0.574 * a, high),
            (x + 0.847 * a, high, x + a, y + 0.479 * z, x + a, y + 0.213 * z),
            (x + a, y - 0.055 * z, x + 0.866 * a, low, x + 0.556 * a, low),
            (x + 0.088 * a, low),
            (x + 0.031 * a, y - 0.567 * z),
            (x - 0.139 * a, y - 0.52 * z),
            (x - 0.067 * a, y - 0.254 * z),
            (l + 0.076 * w, -0.126 * t),
        ),
        path(
            (start, low + thin),
            (x + 0.541 * a, low + thin),
            (
                x + 0.674 * a,
                low + thin,
                x + a - weight,
                y + 0.071 * z,
                x + a - weight,
                y + 0.189 * z,
            ),
            (x + a - weight, y + 0.311 * z, x + 0.682 * a, high - thin, x + 0.577 * a, high - thin),
            (x + 0.387 * a, high - thin, x + 0.28 * a, y + 0.36 * z, start, low + thin),
            hole=True,
        ),
    ]


# Optical fitting after the loop, hook, or crossbar has been added.
# Lengths in em units are independent of stroke weight and grade.
FIT = {
    'ᵬ': (48, -23),
    'ᵭ': (-23, 46),
    'ᵮ': (73, 39),
    'ᵱ': (54, -21),
    'ᵴ': (55, 56),
    'ᵲ': (91, 6),
    'ᵳ': (91, 8),
    'ᵵ': (53, 53),
    'ᵶ': (15, 14),
    'ɫ': (58, 58),
    'Ɫ': (44, -24),
    'Ỿ': (0, 6),
    'ᶂ': (32, 0),
    'ᶅ': (27, 14),
    'ƫ': (0, 63),
    'ᶎ': (0, 37),
    'ᶉ': (29, 0),
    'ᶋ': (0, 66),
    'ᶏ': (0, 13),
    'ᶖ': (0, 47),
    'ᵺ': (32, 0),
    'ȡ': (0, 48),
    'ȴ': (0, 61),
    'ȵ': (0, 42),
    'ȶ': (0, 32),
    'ʆ': (12, 9),
    'ɝ': (0, 21),
    'ɬ': (48, 9),
    'ʅ': (-58, 56),
    'ʝ': (101, 12),
    'ᶑ': (0, 56),
    'ẜ': (53, 0),
    'ẝ': (44, 0),
    'ⱱ': (0, 28),
    'Ⱳ': (0, 54),
    'ⱳ': (0, 47),
}


def draw(c, master, level=0, italic=False, variant=''):
    mini = variant == 'smallcaps' or c in 'ᴫᴕ'
    if c in DIGRAPHS:
        w, cs = pair(c, master, level, italic, variant)
    elif c in LIGATED:
        w, cs = abut(c, master, level, italic, variant)
    else:
        key = (TILDES | PALATAL | RETRO | CURLS | HOOKS | SHAPES)[c]
        b = box(
            key,
            'smallcaps' if mini else 'text',
            master,
            level,
            'dotless' if variant == 'dotless' else '',
            italic,
        )
        if c == 'ᶅ' and level and master[1] == 62.5:
            # Give the short index enough distinction from its wider cut.
            b = replace(b, v=0.966 * b.v)
        left = right = 0
        if c in 'ȡȴȵȶ':
            right = 239
        if c == 'ʆ':
            left = 174
        if c == 'ʑ':
            right = 18
        if c in TILDES:
            left = 66
            right = 66
        if c in RETRO:
            right = 24 if c in 'ᶚᶘ' else 108
        if c in PALATAL:
            if key in 'gʃ':
                right = 264 if key == 'g' else 163
            elif key in 'frl':
                left = 74
                right = 56
            elif key in 'dkmnx':
                right = 79
        if c in HOOKS:
            right = 243
        if c == 'ᶑ':
            right = 111
        if c in 'ʝʮʯɬⱠⱡʅ':
            left = 206 if c == 'ʝ' else 131
            right = 101 if c != 'ʝ' else 78
        if c in 'ȿɀⱱⱲⱳⱸ':
            right = 89
        if c == 'ƪ':
            left, right = 138, 75
        if c == 'ⱴ':
            left = 131
        if c in 'ẚⱣẜẝᵼ':
            left = 65
            right = 73
        b = reserve(b, left, right)
        w = b.w
        if c == 'ᶚ':
            cs = retro_ezh(b)
        elif c == 'ᶘ':
            cs = retro_esh(b)
        elif c in PALATAL or c in RETRO:
            cs = attach(b, regular(key, b), key, c, c in PALATAL)
        elif c in CURLS:
            from additional_transcription import curled_bottom, esh

            if key == 'z':
                cs = curled_z(b)
            elif key == 'ʒ':
                cs = curled_bottom(b, ezh=True)
            elif key == 'c':
                cs = curled_bottom(replace(b, cap=b.xh), stretched=True)
            elif key == 'ʃ':
                cs = esh(b, True, barred=False)
            else:
                cs = regular(key, b) + curl(b, key)
        elif c in 'Ȣȣᴕ':
            cs = ou(b, c == 'ȣ')
        else:
            cs = extra(c, key, b)
    if c in FIT:
        start, end = FIT[c]
        cs = transform(cs, x=start)
        w += start + end
    if italic:
        slant = tan(radians(12))
        cs = transform(cs, xy=slant, x=-slant * (192 if mini else 236))
    return Glyph(c, round(w), cs)


def stroke_wave(c, key, b):
    # The long wave on m and n passes clear of the arch of both shoulders.
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    cs = regular(key, b)
    width = min(0.747 * w + 191, 385)
    extent = 122 + 0.319 * h
    d = min(v * 0.633, 0.443 * extent)
    if key in 'bd':
        x = l + 0.468 * min(v, 0.337 * w) if key == 'b' else r - 0.474 * min(v, 0.337 * w)
        y = 0.527 * (b.cap - t) + t
        extent = min(extent, 0.601 * (b.cap - t))
        d = min(d, 0.471 * extent)
        width = 0.637 * width + 32
    elif key in 'mn':
        x = m
        y = t * 0.343
        # At Bold the back of a wave can become tangent to the left
        # edge of m or the right edge of n. Hold its tip beyond the post.
        width = w + 2 * max(69, d + 18)
    elif key in 'r':
        x = l + 0.487 * min(v, 0.469 * w)
        y = t * 0.322
        if c == 'ᵳ':
            cs += stem_tail(b, l + min(v, 0.458 * w), False, y=7)
    elif key == 'p':
        post = min(v, 0.341 * w)
        x = l + 0.5 * post
        y = 0.544 * b.desc
        # The tips turn back toward the descender. Give the italic
        # return the same clear gap at display and reading sizes.
        width = max(0.708 * width + 18, post + 2 * (d + 17))
    elif key == 'f':
        y = 0.344 * t
        left, right = runs_on_line(Glyph('', 0, cs), y=y)[0]
        x = 0.5 * (left + right)
        width = max(width, right - left + 2 * (d + 17))
    elif key == 'L':
        x = l + 0.474 * v
        y = b.cap * 0.532
        # Keep the inside tips clear of the vertical even on a broad L.
        width = max(304, 266 + 0.692 * v)
    elif key == 'l':
        x, y = m, 0.51 * b.cap
        # The heavier index stem can reach the small returns of the
        # tilde before the full-size stem does. Leave air at both tips.
        width = max(width, w + 115, v + 2 * (d + 21))
    elif key == 't':
        x = m
        extent = min(extent, 0.166 * t)
        y = 0.425 * t
    else:
        x = m
        y = 0.483 * t
        width = max(width, w + 115)
    if c == 'ᵴ':
        # A shallow rising wave crosses the descending spine once.
        # Its ends turn clear of the two openings.
        extent = min(extent, 0.205 * t)
        d = min(d, 0.463 * extent)
        width = w + 2 * (36 + d)
        return cs + transform(
            accents.wave(width, extent, d), x=x, yy=-1, y=0.505 * t + 0.5 * extent
        )
    if c == 'ᵶ':
        width = max(width, w + 0.106 * w)
    return cs + transform(accents.wave(width, extent, d), x=x, y=y - 0.5 * extent)


def rhotic(c, key, b):
    # The hook continues the central stroke of schwa or the waist of
    # turned epsilon. It is never a separate modifier character.
    l, r, t, v, w = b.l, b.r, b.xh, b.v, b.span
    cs = regular(key, b)
    z = t * (0.507 if c == 'ɝ' else 0.493)
    h = min(0.852 * b.h, 0.152 * t)
    a = l + (0.574 if c == 'ɝ' else 0.873) * w
    start = r - (0.233 if c == 'ɝ' else 0.04) * w
    x = r + 0.139 * w
    end = r + 182
    gap = min(0.818 * v, 0.179 * w)
    y = z + 0.103 * t + 0.51 * h
    d = z - 0.077 * t - 0.451 * h
    q = end - 0.198 * (end - start)
    peak = x + 0.344 * gap
    return cs + [
        path(
            (a, z + 0.413 * h),
            (start, z + 0.413 * h),
            (peak - 0.169 * gap, y),
            (peak + 0.381 * gap, y),
            (peak + 0.542 * gap, mix(y, d + h, 0.825), mix(peak, q, 0.635), d + h, q, d + h),
            (end, d + h + 0.163 * h),
            (end, d + 0.081 * h),
            (q, d),
            (
                mix(q, peak, 0.743) - 0.361 * gap,
                d,
                x - 0.716 * gap,
                d + 0.216 * h,
                peak - 1.156 * gap,
                y - 1.139 * h,
            ),
            (start, z - 0.452 * h),
            (a, z - 0.452 * h),
        )
    ]


def crossed_tail(b, dotted):
    m = b.mid
    v = min(b.v, 0.537 * b.span + 0.17 * b.v)
    t = b.xh
    l = m - 112 - 0.932 * v
    z = b.desc
    d = min(0.894 * b.h, 0.327 * (-z))
    a = m - v * 0.5
    r = m + v * 0.5
    end = r + 71
    x = mix(l, a, 0.524)
    y = 0.512 * z
    w = min(0.793 * v, (a - l) * 0.459)
    cs = [
        path(
            (a, t),
            (r, t),
            (r, d),
            (end, d),
            (end, 0),
            (r, 0),
            (r, y),
            (r, mix(y, z, 0.699), mix(x, r, 0.672), z, x, z),
            (mix(x, l, 0.626), z, l, mix(y, z, 0.625), l, y),
            (l, mix(y, d, 0.636), mix(x, l, 0.602), d, x, d),
            (a, d),
        ),
        path(
            (a, 0),
            (x, 0),
            (mix(x, l + w, 0.624), 0, l + w, mix(y, 0, 0.63), l + w, y),
            (l + w, mix(y, z + d, 0.678), mix(x, l + w, 0.676), z + d, x, z + d),
            (mix(x, a, 0.634), z + d, a, mix(y, z + d, 0.621), a, y),
            hole=True,
        ),
    ]
    if dotted:
        a = min(v + 26 * (1 - b.dark) + 5, 0.599 * (b.cap - t) + 0.233 * v)
        y = b.cap
        cs.append(rect(m - 0.5 * a, y - a, m + 0.5 * a, y))
    return cs


def double_bowl(b, swap=False):
    """db and qp share a central ascender or descender."""
    v = min(b.v, 0.182 * b.span)
    h = min(b.h, 0.242 * b.xh)
    stem = b.mid
    part = replace(b, r=stem + 0.5 * v, v=v, h=h)
    left, first = regular('d', part)
    right, second = flip([left, first], b)
    # From the left foot to the top of the post, then down the right bowl.
    # A single outer contour avoids coincident edges at the two tangencies.
    body = Contour(left.pts[1:-1] + right.pts[2:], left.on[1:-1] + right.on[2:])
    cs = [body, first, second]
    return turn(cs, b, b.xh) if swap else cs


def extra(c, key, b):
    l, r, t, a, h, v, w, m = b.l, b.r, b.cap, b.xh, b.h, b.v, b.span, b.mid

    def P(z):
        return l + z * w

    if c in TILDES:
        return stroke_wave(c, key, b)
    if c in HOOKS:
        return rhotic(c, key, b)
    if c in 'ȸȹ':
        return double_bowl(b, c == 'ȹ')
    if c == 'ᵫ':
        body = replace(b, r=m + 0.5 * v, v=min(v, 0.211 * w))
        return regular('u', body) + regular('e', replace(body, l=m - 0.5 * body.v, r=r))
    if c == 'ᴫ':
        return regular(key, b)
    if c == 'ᵷ':
        return transform(regular(key, b), xx=-1, yy=-1, x=b.w, y=a)
    if c in 'ȿɀ':
        cs = regular(key, b)
        x, y = lower_stroke(cs, b, 0.38)
        d = b.desc
        q = P(0.87)
        v = min(0.831 * v, 0.24 * w)
        h = min(0.892 * h, 95)
        return cs + [
            path(
                (x - 0.5 * v, y),
                (x - 0.56 * v, -0.121 * a, P(0.409), d, q, d),
                (r, d + 0.029 * a),
                (r, d + 0.029 * a + h),
                (q, d + h),
                (P(0.531), d + h, x + 0.466 * v, -0.105 * a, x + 0.5 * v, y),
            )
        ]
    if c == 'ɞ':
        return flip(extended.latin_diacritic('ʚ', 'ε', b), b)
    if c == 'ɤ':
        return ramshorn(b)
    if c in 'ⱠⱡⱣᵼ':
        if c == 'Ᵽ':
            return extended.horizontal(regular(key, b), b, l - 0.12 * w, P(0.478), 0.685 * t, 0.636)
        if c == 'ᵼ':
            return extended.horizontal(regular(key, b), b, l - 0.17 * w, P(0.872), 0.496 * a, 0.811)
        high = c == 'Ⱡ'
        v = min(v, 0.477 * w)
        x = l if high else m - v / 2
        y = 0.499 * t
        h = min(0.624 * h, 0.109 * t)
        cs = regular('L', b) if high else [rect(x, 0, x + v, t)]
        for k in (-1, 1):
            cs += [
                rect(
                    x - 0.112 * t,
                    y + k * 0.092 * t - 0.5 * h,
                    x + v + 0.112 * t,
                    y + k * 0.092 * t + 0.5 * h,
                )
            ]
        return cs
    if c == 'ɬ':
        z = 0.461 * t
        v = min(v, 0.544 * w)
        x = m - 0.5 * v
        s = 0.494 * w + 22
        h = min(0.804 * h, 0.095 * t)
        y = z + 0.222 * t
        j = 0.5 * (y + z)
        d = min(0.84 * v, 0.422 * s)
        q = x - 0.405 * s
        # The belt strikes the left side of the upright with a flat join.
        return [
            path(
                (x, 0),
                (x, z),
                (q, z),
                (mix(q, x - s, 0.657), z, x - s, mix(j, z, 0.637), x - s, j),
                (x - s, mix(j, y, 0.658), mix(q, x - s, 0.655), y, q, y),
                (x, y),
                (x, t),
                (x + v, t),
                (x + v, z + h),
                (r + 21, z + h),
                (r + 21, z),
                (x + v, z),
                (x + v, 0),
            ),
            path(
                (x, z + h),
                (x, y - h),
                (q, y - h),
                (mix(q, x - s + d, 0.665), y - h, x - s + d, mix(j, y - h, 0.622), x - s + d, j),
                (x - s + d, mix(j, z + h, 0.643), mix(q, x - s + d, 0.643), z + h, q, z + h),
                hole=True,
            ),
        ]
    if c == 'ʄ':
        return extended.horizontal(regular('ʃ', b), b, l, r, a * 0.566, 0.781)
    if c == 'ʅ':
        v = min(v, 0.512 * w)
        h = min(h, 0.218 * a)
        bottom = b.desc * 0.862
        end = r + 0.425 * w
        x = r - 0.809 * w
        u = a - 0.416 * a
        y = bottom + 0.344 * a
        return [
            path(
                (l, a),
                (x, a),
                (mix(x, r, 0.684), a, r, mix(a, u, 0.321), r, u),
                (r, y),
                (r, mix(y, bottom + h, 0.76), mix(end, r, 0.646), bottom + h, end, bottom + h),
                (end, bottom),
                (r - 0.034 * w, bottom),
                (r - 0.694 * v, bottom, r - v, mix(y, bottom, 0.676), r - v, y),
                (r - v, u),
                (r - v, mix(u, a - h, 0.657), mix(x, r - v, 0.675), a - h, x, a - h),
                (l, a - h),
            )
        ]
    if c == 'ʝ':
        return crossed_tail(b, b.variant != 'dotless')
    if c == 'ʬ':
        q = replace(b, v=min(0.817 * v, w * 0.184))
        high = t * 0.451
        cs = latin.double_v(q, high)
        return cs + transform(cs, y=t - high)
    if c == 'ʭ':
        v = min(v, w * 0.286)
        y = 0.385 * t
        h = min(h, 0.631 * y)
        cs = [
            path(
                (l, 0),
                (l, y),
                (r, y),
                (r, 0),
                (r - v, 0),
                (r - v, y - h),
                (l + v, y - h),
                (l + v, 0),
            )
        ]
        return cs + transform(cs, y=t - y)
    if c in 'ʮʯ':
        body = replace(b, cap=a + 8) if c == 'ʯ' else b
        cs = turn(latin.arch(body, tall=True, down=0.22 * a), b, a)
        fillet = min(v, 0.34 * w)
        y = a * 0.762
        h = min(h, 0.159 * a)
        end = l - 0.227 * w
        cs += [
            path(
                (end, a),
                (l - 0.015 * w, a),
                (l + 0.65 * fillet, a, l + fillet, mix(y, a, 0.78), l + fillet, y),
                (l, y),
                (l, mix(y, a - h, 0.72), mix(l, end, 0.58), a - h, end, a - h),
            )
        ]
        if c == 'ʯ':
            cs += stem_tail(b, r - min(v, 0.336 * w))
        return cs
    if c == 'ᴤ':
        return laryngeal(b)
    if c == 'ᴥ':
        # The full tear narrows into two curved exits. The feet become
        # lighter than the head, especially at text and display sizes.
        v = limited(v, 0.315 * w)
        top = a + b.os
        peak = 0.263 * a
        side = 0.127 * w - 0.17 * v
        foot = 0.036 * a + 0.70 * v
        neck = 0.021 * w + 0.423 * v
        y = 0.751 * a
        z = 0.384 * a
        p = m - neck
        q = m + neck
        return [
            path(
                (l, 0),
                (l + 0.193 * w, 0, m - 0.108 * w, 0.114 * a, m, peak),
                (m + 0.108 * w, 0.114 * a, r - 0.193 * w, 0, r, 0),
                (r, foot),
                (r - 0.138 * w, foot, q + 0.093 * w, mix(foot, z, 0.736), q, z),
                (q + 0.136 * w, z + 0.089 * a, r - side, y - 0.137 * a, r - side, y),
                (r - side, mix(y, top, 0.611), mix(m, r - side, 0.642), top, m, top),
                (mix(m, l + side, 0.642), top, l + side, mix(y, top, 0.611), l + side, y),
                (l + side, y - 0.137 * a, p - 0.136 * w, z + 0.089 * a, p, z),
                (p - 0.093 * w, mix(foot, z, 0.736), l + 0.138 * w, foot, l, foot),
            )
        ]
    if c in 'ẜẝ':
        cs = regular('ſ', b)
        x = l + 0.411 * v
        t = 0.761 * a if c == 'ẜ' else min(1.026 * a, b.cap - h - 0.5 * min(h, 0.325 * w) - 28)
        shift = t * 0.191 if c == 'ẜ' else 0
        return cs + [bar(x - 0.62 * w, t - shift, x + 0.724 * w, t + shift, min(h, 0.325 * w))]
    if c == 'ẚ':
        return regular('a', b) + transform(
            regular('ʾ', replace(b, l=0, r=0.433 * w)), xx=0.862, yy=0.611, x=P(0.715), y=a - 132
        )
    if c in 'ⱱⱲⱳ':
        z = t if c == 'Ⱳ' else a
        d = min(v, 0.225 * w)
        s = min(0.821 * d, 0.131 * z)
        return regular(key, b) + [
            path(
                (r - 0.926 * d, z - 14),
                (r - 0.822 * d, z + 42, r + 0.073 * w, z + 52, r + 0.128 * w, z + 52),
                (r + 0.167 * w, z + 52),
                (r + 0.167 * w, z + 52 - s),
                (r + 0.133 * w, z + 52 - s),
                (r + 0.05 * w, z + 52 - s, r, z - 0.051 * s, r - 0.14 * d, z - 17),
            )
        ]
    if c == 'ⱷ':
        # A tailless phi has the inward head of the cursive variant.
        return regular('φ', replace(b, desc=-b.os))
    if c == 'ⱸ':
        y = -0.037 * a
        x, z = lower_stroke(regular('e', b), b, 0.732)
        h = min(0.684 * h, 0.105 * a)
        v = min(v * 0.633, 0.194 * w)
        d = r + 0.124 * w
        return regular('e', b) + [
            path(
                (x - v * 0.92, z),
                (x - v * 0.886, y + h * 0.343, x - 0.225 * v, y, x + 0.453 * v, y),
                (d - 0.01 * w, y, d, y + h * 0.477, d, y + 0.176 * a),
                (d - v, y + 0.176 * a),
                (d - v, y + 1.175 * h, d - 1.192 * v, y + h, x + 0.633 * v, y + h),
                (x + 0.196 * v, y + h, x + 0.131 * v, z + 0.22 * h, x + 0.103 * v, z + 0.539 * h),
            )
        ]
    if c == 'ⱹ':
        return regular('ɹ', b) + extended.curve_top(b, r, t, False, True, low=a - 35)
    if c == 'ᶑ':
        stem = min(v, 0.341 * w)
        return extended.latin_diacritic('ɗ', 'd', b) + stem_tail(b, r - stem, width=stem)
    return unusual(c, key, b)


def ramshorn(b):
    l, r, t, m, w = b.l, b.r, b.xh, b.mid, b.span
    v = limited(b.v, 0.211 * w)
    d = 0.994 * v
    h = limited(0.913 * b.h, 0.13 * t)
    z = 0.387 * t
    y = 0.161 * t
    q = l + 0.262 * w
    p = r - 0.262 * w
    cut = min(1.171 * d, 0.23 * t)
    turn = z - 0.517 * (p - m - 0.569 * d) * t / w
    eye = z - 0.621 * d
    # The outcurves on top are common tangents to both diagonals. At
    # the crossing their inside contours return as a small teardrop.
    return [
        path(
            (l, t - h),
            (l, t),
            (l + 0.046 * w, t),
            (l + 0.254 * w, t, l + 0.271 * w, 0.866 * t, m, z + cut),
            (r - 0.271 * w, 0.866 * t, r - 0.254 * w, t, r - 0.046 * w, t),
            (r, t),
            (r, t - h),
            (r - 0.109 * w, t - h, r - 0.142 * w, 0.81 * t, m + 0.569 * d, z),
            (mix(m + 0.569 * d, p, 0.398), turn, p, mix(y, z, 0.374), p, y),
            (p, 0.047 * t, mix(m, p, 0.816), -b.os, m, -b.os),
            (mix(m, q, 0.816), -b.os, q, 0.047 * t, q, y),
            (q, mix(y, z, 0.374), mix(m - 0.569 * d, q, 0.398), turn, m - 0.569 * d, z),
            (l + 0.142 * w, 0.81 * t, l + 0.109 * w, t - h, l, t - h),
        ),
        path(
            (m, eye),
            (
                mix(m, q + 0.634 * v, 0.491),
                mix(eye, y, 0.412),
                q + 0.634 * v,
                y + 0.062 * t,
                q + 0.634 * v,
                y,
            ),
            (
                q + 0.634 * v,
                mix(y, h - b.os, 0.753),
                mix(m, q + 0.634 * v, 0.711),
                h - b.os,
                m,
                h - b.os,
            ),
            (
                mix(m, p - 0.634 * v, 0.711),
                h - b.os,
                p - 0.634 * v,
                mix(y, h - b.os, 0.753),
                p - 0.634 * v,
                y,
            ),
            (
                p - 0.634 * v,
                y + 0.062 * t,
                mix(m, p - 0.634 * v, 0.491),
                mix(eye, y, 0.412),
                m,
                eye,
            ),
            hole=True,
        ),
    ]


def laryngeal(b):
    l, r, t, w, m = b.l, b.r, b.cap, b.span, b.mid
    top = t + b.os
    v = min(b.v, 0.292 * w)
    h = min(b.h, 0.169 * t)
    u = t * 0.761
    z = 0.512 * t
    a = m - v * 0.477
    q = a + v
    # Like two opposed glottal stops, with steep open terminals.
    cs = [
        path(
            (l + 0.034 * w, t * 0.892),
            (l + 0.152 * w, t * 0.981, l + 0.273 * w, top, m, top),
            (r - 0.183 * w, top, r, 0.922 * t, r, u),
            (r, 0.598 * t, q, 0.611 * t, q, z),
            (q, 0.483 * t),
            (a, 0.483 * t),
            (a, z),
            (a, 0.627 * t, r - v, 0.641 * t, r - v, u),
            (r - v, mix(u, top - h, 0.672), mix(m, r - v, 0.641), top - h, m, top - h),
            (
                m - 0.201 * w,
                top - h,
                l + 0.211 * w,
                top - h - 0.039 * t,
                l + 0.034 * w + 0.461 * v,
                t * 0.892 - 0.799 * h,
            ),
        )
    ]
    return cs + transform(cs, xx=-1, yy=-1, x=a + q, y=t)


def hwair(b, cap):
    """H and V fused. The first upright terminates on the baseline and
    the second flows through an unbroken bend into the final upright."""
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    v = min(v, 0.211 * w)
    h = min(h, 0.219 * t)
    x = b.mid + 0.028 * v
    s = x - v * 0.5
    z = x + v * 0.5
    a = b.xh
    peak = a + b.os
    u = 0.356 * a
    q = l + 0.302 * w
    if cap:
        y = 0.458 * t
        cs = [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, y + h),
                (z, y + h),
                (z, u),
                (s, u),
                (s, y),
                (l + v, y),
                (l + v, 0),
            )
        ]
    else:
        stem = l + v
        root = 0.578 * a
        y = 0.672 * a
        cs = [
            path(
                (l, 0),
                (l, t),
                (l + 0.961 * v, t),
                (l + 0.961 * v, 0.837 * a),
                (l + v + 0.071 * w, 0.97 * a, mix(stem, q, 0.455), peak, q, peak),
                (mix(q, z, 0.662), peak, z, mix(y, peak, 0.661), z, y),
                (z, u),
                (s, u),
                (s, y),
                (s, mix(y, peak - h, 0.639), mix(q, s, 0.612), peak - h, q, peak - h),
                (mix(q, stem, 0.68), peak - h, stem, mix(root, peak - h, 0.665), stem, root),
                (stem, 0),
            )
        ]
    height = t if cap else a
    # Carry the right side of the U up to its full height while truncating
    # the left at the shoulder.
    low = -b.os
    p = mix(s, r, 0.49)
    k = 0.646
    return cs + [
        path(
            (s, u + 0.022 * a),
            (s, u),
            (s, mix(u, low, k), mix(p, s, k), low, p, low),
            (mix(p, r, k), low, r, mix(u, low, k), r, u),
            (r, height),
            (r - v, height),
            (r - v, u),
            (r - v, mix(u, low + h, k), mix(p, r - v, k), low + h, p, low + h),
            (mix(p, z, k), low + h, z, mix(u, low + h, k), z, u),
            (z, u + 0.022 * a),
        )
    ]


def welsh_v(b, cap):
    l, r, w, a, m = b.l, b.r, b.span, b.cap, b.mid
    t = a if cap else b.xh
    top = 0.612 * t
    y = t * 0.303
    v = min(b.v, 0.324 * w)
    h = min(b.h, 0.203 * t)
    u = l + 0.484 * w
    q = t * (0.997 if cap else 1.091)
    base = -b.os
    k = 0.608
    return [
        path(
            (u, q),
            (l + 0.149 * w, 0.899 * t, l, 0.658 * t, l, y),
            (l, mix(y, base, k), mix(m, l, k), base, m, base),
            (mix(m, r, k), base, r, mix(y, base, k), r, y),
            (r, mix(y, top, k), mix(m, r, k), top, m, top),
            (m - 0.093 * w, top),
            (m - 0.093 * w, top - h),
            (m, top - h),
            (mix(m, r - v, k), top - h, r - v, mix(y, top - h, k), r - v, y),
            (r - v, mix(y, base + h, k), mix(m, r - v, k), base + h, m, base + h),
            (mix(m, l + v, k), base + h, l + v, mix(y, base + h, k), l + v, y),
            (l + v, 0.632 * t, l + 0.149 * w + 0.972 * v, 0.826 * t, u + 0.707 * v, q - 0.746 * h),
        )
    ]


def loop_y(b, cap):
    l, r, w = b.l, b.r, b.span
    a = b.cap if cap else b.xh
    t = -b.os if cap else b.desc
    d = a - t
    z = t + 0.358 * d
    v = limited(b.v, 0.225 * w)
    h = limited(0.89 * b.h, 0.11 * d)
    p = l + 0.234 * w
    y = t + 0.147 * d
    q = l + 0.576 * w
    dx = 1.031 * v
    k = 0.656
    outer = q + 0.5 * dx
    inner = q - 0.5 * dx
    apex = dx / (w - dx)
    right = (r - outer) / (a - z)
    x = inner - h * right
    side = l + 0.762 * v
    return [
        path(
            (l, a),
            (l + dx, a),
            (inner + (r - outer) * apex, z + (a - z) * apex),
            (r - dx, a),
            (r, a),
            (outer, z),
            (outer - 0.241 * d * right, t + 0.117 * d, mix(p, outer, 0.434), t, p, t),
            (mix(p, l, k), t, l, mix(y, t, k), l, y),
            (l, mix(y, z, 0.601), mix(l, inner, 0.391), z, inner, z),
        ),
        path(
            (x, z - h),
            (x - 0.129 * d * right, t + 0.229 * d - h, mix(p, x, 0.431), t + h, p, t + h),
            (mix(p, side, k), t + h, side, mix(y, t + h, k), side, y),
            (side, mix(y, z - h, k), mix(side, x, 0.482), z - h, x, z - h),
            hole=True,
        ),
    ]


def unusual(c, key, b):
    l, r, m, w, t, a, h, v = b.l, b.r, b.mid, b.span, b.cap, b.xh, b.h, b.v

    def P(z):
        return l + z * w

    if c in 'ƕǶ':
        return hwair(b, c == 'Ƕ')
    if c in 'Ỽỽ':
        return welsh_v(b, c == 'Ỽ')
    if c in 'Ỿỿ':
        return loop_y(b, c == 'Ỿ')
    if c == 'ƪ':
        # The loop closes against the stem at ascender height. Its foot
        # makes a long turn to the right, clear of the eye.
        k = 0.63
        x = m - 0.11 * w
        v = min(v, 0.321 * w + 0.096 * b.v)
        h = min(h, 0.106 * t + 0.111 * b.h)
        p = l - 0.192 * w
        y = t * 0.838
        z = t * 0.681
        q = mix(p, x, 0.538)
        thick = min(0.814 * v, 0.23 * w)
        u = b.desc + 0.247 * a
        e = r + 0.1 * w
        return [
            path(
                (x, z),
                (q, z),
                (mix(q, p, k), z, p, mix(y, z, k), p, y),
                (p, mix(y, t, k), mix(q, p, k), t, q, t),
                (mix(q, x + v, k), t, x + v, mix(y, t, k), x + v, y),
                (x + v, u),
                (x + v, mix(u, b.desc + h, k), mix(e, x + v, k), b.desc + h, e, b.desc + h),
                (e, b.desc),
                (r - 0.018 * w, b.desc),
                (mix(r, x, k), b.desc, x, mix(u, b.desc, k), x, u),
            ),
            path(
                (x, z + h),
                (x, y),
                (x, mix(y, t - h, k), mix(q, x, k), t - h, q, t - h),
                (mix(q, p + thick, k), t - h, p + thick, mix(y, t - h, k), p + thick, y),
                (p + thick, mix(y, z + h, k), mix(q, p + thick, k), z + h, q, z + h),
                hole=True,
            ),
        ]
    if c == 'ƺ':
        # Reverse the lower bowl of ezh into a third, narrow curl.
        d = b.desc
        v = min(v, 0.28 * w)
        h = min(h, 0.197 * a)
        u = 0.574 * a
        z = 0.286 * a
        q = P(0.264)
        x = P(0.495)
        p = P(0.208)
        low = 0.517 * d
        dx = min(1.279 * v, 0.4 * w)
        return [
            path(
                (l + 0.071 * w, a),
                (r, a),
                (r, a - 0.811 * h),
                (x + 0.197 * dx, u),
                (r - 0.104 * w, u, r, mix(z, u, 0.575), r, z),
                (r, 0.067 * a, P(0.797), 0, x, 0),
                (mix(x, l + v, 0.74), 0, l + v, low + 0.612 * h, l + v, low),
                (l + v, mix(low, d + h, 0.682), mix(x, l + v, 0.712), d + h, x, d + h),
                (P(0.765), d + h, r - 0.126 * w, d + h + 0.031 * a, r, d + h + 0.096 * a),
                (r, d + 0.061 * a),
                (r - 0.121 * w, d, P(0.732), d, x, d),
                (mix(x, l, 0.641), d, l, mix(low, d, 0.589), l, low),
                (l, mix(low, h, 0.661), mix(x, l, 0.684), h, x, h),
                (mix(x, r - v, 0.69), h, r - v, mix(z, h, 0.71), r - v, z),
                (r - v, mix(z, u - h, 0.674), mix(x, r - v, 0.583), u - h, x, u - h),
                (q, u - h),
                (q, u - 0.166 * h),
                (r - dx, a - h),
                (l + 0.071 * w, a - h),
            )
        ]
    if c == 'ƻ':
        return extended.horizontal(regular('2', b), b, l, r, 0.471 * t, 0.819)
    if c == 'ƾ':
        return extended.horizontal(turn(regular('ʕ', b), b, t), b, l, r, 0.766 * t, 0.91)
    if c == 'ᵹ':
        # Insular g has a diagonal waist between its top bar and a
        # closed round. The two diagonal edges are parallel in Thin.
        v = min(b.v, 0.294 * w)
        h = min(h, 0.173 * a)
        d = b.desc
        z = 0.431 * a
        y = (z + d) * 0.5
        q = l + 0.123 * w
        k = 0.615
        dx = min(v * 1.272, 0.412 * w)
        # The lower arm of the zig-zag runs directly into the right flank.
        x = r - 0.081 * w
        p = l + 0.583 * w
        return [
            path(
                (l, a),
                (x, a),
                (x, a - 0.948 * h),
                (q + dx, z + 0.421 * h),
                (p, z - 0.066 * h),
                (mix(p, r, 0.594), z - 0.263 * h, r, mix(y, z, 0.711), r, y),
                (r, mix(y, d, k), mix(m, r, k), d, m, d),
                (mix(m, l, k), d, l, mix(y, d, k), l, y),
                (
                    l,
                    mix(y, z, 0.616),
                    mix(m, l, 0.659),
                    z - h * 0.336,
                    m - 0.201 * dx,
                    z - h * 0.26,
                ),
                (q, z + 0.079 * h),
                (q, z + 0.819 * h),
                (x - dx, a - h),
                (l, a - h),
            ),
            oval(l + v, d + h, r - v, z - h * 1.237, 0.589, hole=True),
        ]
    if c == 'ⱴ':
        # Small loop at the entrance. The two sides of the diagonal keep
        # a constant separation below it as the form becomes narrow.
        v = min(v, 0.165 * w + 0.116 * b.v)
        h = min(h, 0.121 * a + 0.103 * b.h)
        x = l + 0.184 * w
        peak = a + 0.038 * a
        y = 0.829 * a
        z = 0.613 * a
        q = l + 0.428 * w
        d = 1.042 * v
        k = 0.631
        finish = l - 0.107 * w
        bottom = l + 0.557 * w
        u = bottom - 0.517 * d
        slope = (u - l) / y
        ab = l + slope * (y - z)
        tip = d / (slope + (r - u - d) / a)
        left = l + v * 0.763
        right = q - 0.812 * v
        return [
            path(
                (finish, z + h),
                (ab - slope * h, z + h),
                (l, y),
                (l, mix(y, peak, k), mix(x, l, k), peak, x, peak),
                (mix(x, q, k), peak, q, mix(y, peak, k), q, y),
                (q, mix(y, z, 0.576), mix(q, ab + d, 0.621), z, ab + d, z),
                (u + d - slope * tip, tip),
                (r - d, a),
                (r, a),
                (u + d, 0),
                (u, 0),
                (ab, z),
                (finish, z),
            ),
            path(
                (left + slope * (y - z - h), z + h),
                (
                    mix(left + slope * (y - z - h), right, 0.648),
                    z + h,
                    right,
                    mix(y, z + h, k),
                    right,
                    y,
                ),
                (right, mix(y, peak - h, k), mix(x, right, k), peak - h, x, peak - h),
                (mix(x, left, k), peak - h, left, mix(y, peak - h, k), left, y),
                hole=True,
            ),
        ]
    raise KeyError(c)
