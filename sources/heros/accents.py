"""Accent shapes for Latin, Greek and Cyrillic. All bearings are optical.

The ink of an above mark starts at zero in this drawing space. Move a copy
to the combining zone only once, after building any paired form. Keep paired
Greek breathings, tones and dialytika short enough for mixed case text.
"""

from drawing import Glyph, clamp, mix, oval, path, rect, ring, transform
from proportions import colour

BELOW = '\u0323\u0324\u0325\u0326\u0327\u0328\u032d\u032e\u0330\u0331\u0345'
ABOVE = (
    '\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u0309\u030a'
    '\u030b\u030c\u030f\u0311\u0313\u0314\u0342'
)
COMBINING = ABOVE + BELOW + '\u031b\u0344'
# Spacing accents and the traditional polytonic combinations.
SPACING = {
    '´': '\u0301',
    '`': '\u0300',
    'ˆ': '\u0302',
    'ˇ': '\u030c',
    '˘': '\u0306',
    '˙': '\u0307',
    '˚': '\u030a',
    '˛': '\u0328',
    '˜': '\u0303',
    '˝': '\u030b',
    '¸': '\u0327',
    '¨': '\u0308',
    'ˉ': '\u0304',
    'ˊ': '\u0301',
    'ˋ': '\u0300',
    '΄': '\u0301',
    '`': '\u0300',
    '´': '\u0301',
    '᾽': '\u0313',
    '᾿': '\u0313',
    '῾': '\u0314',
    'ͺ': '\u0345',
    'ι': 'adscript',
    '῀': '\u0342',
    '΅': '\u0308\u0301',
    '῭': '\u0308\u0300',
    '΅': '\u0308\u0301',
    '῁': '\u0308\u0342',
    '῍': '\u0313\u0300',
    '῎': '\u0313\u0301',
    '῏': '\u0313\u0342',
    '῝': '\u0314\u0300',
    '῞': '\u0314\u0301',
    '῟': '\u0314\u0342',
}
CYRILLIC = {
    'cyrillicbreve': '\u0306',
    'cyrillicbreve.cap': '\u0306',
    'uni0308.loclCYR.cap': '\u0308',
    'uni0308.loclCYR': '\u0308',
    'acutecomb.loclCYR': '\u0301',
    'gravecomb.loclCYR': '\u0300',
    'uni0300.loclCYR': '\u0300',
}
PAIRS = {parts: c for c, parts in SPACING.items() if len(parts) == 2}
# The two Vietnamese stacks sharing tone and base are designed together.
VIET = {a + b for a in '\u0302\u0306' for b in '\u0300\u0301\u0303\u0309'}


def breve(w, t, v):
    a = w / 2
    p = min(1.055 * v, 0.34 * w)
    h = min(v, 0.656 * t)
    return [
        path(
            (-a, t),
            (-a, 0.31 * t, -0.58 * a, 0, 0, 0),
            (0.58 * a, 0, a, 0.31 * t, a, t),
            (a - p, t),
            (a - p, mix(h, t, 0.288), 0.611 * (a - p), h, 0, h),
            (-0.611 * (a - p), h, p - a, mix(h, t, 0.288), p - a, t),
        )
    ]


def wave(w, t, v):
    h = min(t * 0.651, v)
    u = w * 0.5
    a = -0.219 * w
    p = min(0.217 * w, h)
    return [
        path(
            (-u, 0),
            (-u, 0.517 * t, mix(a, -u, 0.704), t, a, t),
            (mix(a, -a, 0.373), t, mix(a, -a, 0.632), h, -a, h),
            (mix(-a, u - p, 0.711), h, u - p, t - 0.342 * h, u - p, t),
            (u, t),
            (u, 0.483 * t, mix(-a, u, 0.704), 0, -a, 0),
            (mix(-a, a, 0.373), 0, mix(-a, a, 0.632), t - h, a, t - h),
            (mix(a, p - u, 0.711), t - h, p - u, 0.342 * h, p - u, 0),
        )
    ]


def comma(v, rev=False):
    """Short hooked comma. A narrow exit and full top distinguish breathing
    from tonos at small sizes, without relying on a circular speck.
    """
    t = 166
    w = min(119, 54 + 0.622 * v)
    onset = min(88, 39 + 0.43 * v)
    x = w / 2
    cs = [
        path(
            (-x, t - onset),
            (-x, t),
            (x, t),
            (x, t - onset * 0.856),
            (x, 0.273 * t, 0.342 * w, 0.1 * t, -0.329 * w, 0),
            (-0.45 * w, 0.177 * t),
            (0.032 * w, 0.237 * t, 0.053 * w, 0.386 * t, 0.056 * w, t - onset),
        )
    ]
    return transform(cs, xx=-1) if rev else cs


def ogonek(v):
    h = min(v, 54 + 0.144 * v)
    t = min(61 + 0.170 * v, v * 0.991)
    x = -106
    root = min(0.913 * v, 59 + 0.17 * v)
    return [
        path(
            (35 - 0.5 * root, 11),
            (-57, -36, x, -78, x, -141),
            (x, -195, -63, -225, 3, -225),
            (49, -225, 87, -211, 107, -192),
            (96, -192 + 0.685 * h),
            (67, -204 + 0.741 * h, 42, -225 + 0.914 * h, 7, -225 + h),
            (mix(7, x + t, 0.68), -225 + h, x + t, -184 + 0.51 * h, x + t, -134),
            (x + t, -93, 2, -40, 35 + 0.5 * root, 11),
        )
    ]


def cedilla(v):
    h = min(v * 0.831, 39 + 0.099 * v)
    k = min(v * 0.969, 55 + 0.16 * v)
    a = -0.45 * k
    # Open the small return in Thin, keeping both ends of the attachment,
    # the outer bend and the depth fixed. Ease back to the full shoulder
    # before the lightest Regular master.
    t = clamp(0, min((64 - v) / 36, (48.8 - v) / 12), 1)
    return [
        path(
            (a + 13, 12),
            (a - 26 + 9 * t, -75 + 14 * t),
            (a + 1 + 9 * t, -72 + 16 * t, 9 + 33 * t, -66 + 18 * t, 28 + 44 * t, -80 + 12 * t),
            (54 + 42 * t, -98 + 16 * t, 61 + 37 * t, -122 + 5 * t, 43 + 36 * t, -143),
            (22 + 28 * t, -170 - 10 * t, -46 + 11 * t, -168 - 12 * t, -89, -151),
            (-99, -151 - h),
            (-51, -185 - h, 119, -199 - h, 119, -99),
            (119, -54, 74 - 5 * t, -29, 26 - 18 * t, -32),
            (a + k + 13, 12),
        )
    ]


def hook(v):
    h = min(v * 0.89, 46 + 0.087 * v)
    d = min(v * 0.992, 51 + 0.214 * v)
    t = 156
    # Shorten the handles with the space inside the hook. At heavy weights
    # fixed handles pushed the two shoulders above the inside of the crown.
    rise = t - h - 92
    return [
        path(
            (-91, 92),
            (-83, 137, -48, t, 6, t),
            (64, t, 96, 134, 96, 95),
            (96, 51, 60, 37, 29, 25),
            (13, 19, 10, 12, 10, 0),
            (10 - d * 0.706, 0),
            (10 - d * 0.706, 43, 9, 47, 19, 55),
            (36, 66, 96 - d, 74, 96 - d, 92),
            (96 - d, 92 + min(16, 0.64 * rise), min(20, 0.64 * (96 - d)), t - h, 0, t - h),
            (-min(13, 0.64 * (91 - d)), t - h, -91 + d, 92 + min(18, 0.64 * rise), -91 + d, 92),
        )
    ]


def tone(code, v):
    t = 143
    d = min(96 + 0.29 * v, 1.121 * v)
    a = 54 + 0.278 * v
    p = [path((-a, 0), (0.439 * a, t), (0.439 * a + d, t), (-a + 0.846 * d, 0))]
    if code == '\u0300':
        p = transform(p, xx=-1)
    return centred(p)


def accent_stroke(code, v, double=False):
    """Single and double acute or grave. Keep the wide cut at the top.

    Greek breathings and stacked tones use the shorter, fitted tone instead.
    The two strokes of a double acute share the same baseline and headroom.
    """
    t = 143 + 0.118 * (v - 41)
    w = min(81 + 1.714 * v, 158 + 0.614 * v)
    tip = min(1.48 * v, 117 + 0.296 * v)
    foot = 0.908 * v
    if double:
        w *= 0.952
        tip = min(1.495 * v, 66 + 0.578 * v)
        foot *= 0.923
    cut = [path((0, 0), (w - tip, t), (w, t), (foot, 0))]
    if code in ('\u0300', '\u030f'):
        cut = transform(cut, xx=-1)
    cut = centred(cut)
    if double:
        dx = 52 + 0.41 * v
        return transform(cut, x=-dx) + transform(cut, x=dx)
    return cut


def centred(cs):
    l, bot, r, top = Glyph("", 0, cs).bounds()
    return transform(cs, x=-0.5 * (l + r), y=-bot)


def simple(code, v):
    d = min(79 + 0.417 * v, 0.853 * v + 34)
    if code in '\u0300\u0301':
        return tone(code, v)
    if code in '\u0302\u030c\u032d':
        t = 142
        w = 132 + 0.252 * v
        s = min(v * 1.164, 0.744 * w)
        tip = min(66 + 0.436 * v, 1.106 * v)
        inside = t - 0.829 * s
        cs = [
            path((-w, 0), (-tip / 2, t), (tip / 2, t), (w, 0), (w - s, 0), (0, inside), (s - w, 0))
        ]
        return transform(cs, yy=-1, y=t) if code == '\u030c' else cs
    if code in '\u0303\u0330\u0342':
        return wave(285 + 0.42 * v, 94 + 0.404 * v, v * 0.837)
    if code in '\u0304\u0331':
        a = 123 + 0.211 * v
        return [rect(-a, 0, a, min(v * 0.96, 46 + 0.338 * v))]
    if code in '\u0306\u0311\u032e':
        cs = breve(290 + 0.24 * v, 131 + 0.1 * v, 0.843 * v)
        return transform(cs, yy=-1, y=131 + 0.1 * v) if code == '\u0311' else cs
    if code in '\u0307\u0323':
        d *= 1.064
        return [rect(-d * 0.5, 0, d * 0.5, d)]
    if code in '\u0308\u0324':
        x = 72 + 0.257 * v
        return [rect(-x - 0.5 * d, 0, -x + 0.5 * d, d), rect(x - 0.5 * d, 0, x + 0.5 * d, d)]
    if code == '\u0309':
        return hook(v)
    if code in '\u030a\u0325':
        a = 79 + 0.23 * v
        s = min(0.542 * a, 0.72 * v)
        return ring(-a, 0, a, 2 * a, s, s * 0.95, 0.554)
    if code in '\u030b\u030f':
        return accent_stroke(code, v, double=True)
    if code in '\u0313\u0314\u0326':
        return comma(v, code == '\u0314')
    if code == '\u031b':
        s = min(64 + 0.188 * v, v)
        return [
            path(
                (-82, 0),
                (38, 0, 82, 52, 82, 133),
                (82, 182),
                (82 - s, 182),
                (82 - s, 137),
                (82 - s, 74 + v * 0.211, -6, s, -82, s),
            )
        ]
    if code == '\u0327':
        return cedilla(v)
    if code == '\u0328':
        return ogonek(v)
    if code == '\u0345' or code == 'adscript':
        x = -68
        s = min(68 + 0.229 * v, v * 1.072)
        t = 189 if code == '\u0345' else 346
        k = 93 + 0.345 * s
        # Curl the inner edge as well. A diagonal here cuts through
        # the outer bowl in the lightest subscript iota.
        return [
            path(
                (x, t),
                (x, k),
                (x, 0.291 * k, -34, 0, 39, 0),
                (72, 3),
                (72, 3 + 0.916 * s),
                (40, 0.916 * s),
                (x + s + 0.34 * (108 - s), 0.916 * s, x + s, 0.50 * k + 0.458 * s, x + s, k),
                (x + s, t),
            )
        ]
    raise KeyError(code)


def combine(group, v):
    first, second = group
    if first in '\u0313\u0314' and second in '\u0300\u0301':
        cs = transform(comma(v, first == '\u0314'), xx=0.925, yy=0.951, x=-82)
        accent = transform(tone(second, v), xx=0.747, yy=1.032, x=53 + 0.412 * v, y=5)
        return centred(cs + accent)
    if first == '\u0308' and second in '\u0300\u0301':
        # The tone sits between the two dots. The group has no stacked
        # ascender, crucial above a narrow Greek iota.
        x = 114 + 0.47 * v
        d = min(73 + 0.164 * v, 36 + 0.6 * v)
        return [
            rect(-x - d * 0.5, 0, -x + d * 0.5, d),
            rect(x - d * 0.5, 0, x + d * 0.5, d),
        ] + transform(tone(second, v), xx=0.557, yy=1.056, y=8)
    if second == '\u0342':
        cs = transform(simple(first, v), xx=0.894, yy=0.641)
        y = Glyph('', 0, cs).bounds()[3] + 27
        return cs + transform(simple(second, v), xx=0.922, yy=0.684, y=y)
    if first == '\u0302' and second != '\u0303':
        cs = transform(simple(first, v), xx=0.929, yy=0.85)
        # A rising acute leans back towards the shoulder of the hat.
        # Move it up and out with the pen weight.
        offset = 143 + 0.34 * v
        if second == '\u0301':
            offset += 0.16 * v
        return cs + transform(simple(second, v), xx=0.715, yy=0.792, x=offset, y=95)
    cs = transform(simple(first, v), xx=0.946, yy=0.753)
    y = Glyph('', 0, cs).bounds()[3] + 25
    return cs + transform(simple(second, v), xx=0.829, yy=0.691, y=y)


def triple(group, v):
    """Breathing and tone share the top tier above a length mark.

    In a hiatus cluster, put the two dots below the length mark. Give
    the upper two strokes less height so a third tier fits the line.
    """
    if group[0] == '\u0308':
        dots = transform(simple(group[0], v), xx=0.944, yy=0.665)
        y = Glyph('', 0, dots).bounds()[3] + 23
        length = transform(simple(group[1], v), xx=0.919, yy=0.614, y=y)
        y = Glyph('', 0, length).bounds()[3] + 24
        tone_sign = transform(simple(group[2], v), xx=0.773, yy=0.683, y=y)
        return dots + length + tone_sign
    length = transform(simple(group[0], v), xx=0.962, yy=0.786)
    y = Glyph('', 0, length).bounds()[3] + 26
    return length + transform(combine(group[1:], v), xx=0.946, yy=0.797, y=y)


def draw(group, variant, master, italic=False, level=0):
    i, v, h, xh, cap, desc, dark, over, bold, optic, delta = colour(master, 'text', level)
    if variant.startswith('greek.'):
        return alternate(group, variant[6:], master, level)
    # Let the stroke keep growing in the Black masters, with less gain
    # above Bold so the little apertures still have room. A hard cut-off
    # made whole clusters stop responding to grade in these masters.
    nominal = 0.461 * v + 0.361 * h + 10
    strength = min(nominal, 51.5 + 0.438 * nominal)
    if group == '\u0344':
        group = '\u0308\u0301'
    if group in ('\u0300', '\u0301'):
        cs = accent_stroke(group, strength)
    elif group == '\u0309':
        # The isolated hook has room for a deeper shoulder and a full return.
        cs = transform(hook(strength), xx=1.145, yy=1.257)
    elif group == '\u0326':
        # Lengthen the comma below independently of the shorter breathing.
        cs = transform(comma(strength), yy=1.189 + 0.00193 * strength)
    elif len(group) == 3:
        cs = triple(group, strength)
    else:
        cs = combine(group, strength) if len(group) == 2 else simple(group, strength)
    # Let filled tips gain vertically where a narrow cell prevents
    # lateral movement. Keep the attachment edge in its original zone.
    if master[0] >= 705:
        cs = transform(cs, yy=1 + 0.00014 * master[2])
    if group in ('\u0327', '\u0328'):
        y = 0
    elif group in BELOW:
        y = -max(c.pts[j][1] for c in cs for j in range(len(c.pts))) - 51
    elif group == 'adscript':
        y = 0
    else:
        y = (cap if 'cap' in variant else xh) + over + 47
    scale = (0.917, 1, 1.039, 1.074)[i] * (0.859 if master[1] == 62.5 else 1)
    scale *= {6: 1.027, 14: 1, 72: 0.973}[master[3]]
    if 'compact' in variant:
        scale *= 0.78
        if group in ('\u0300', '\u0301') and master[0] == 100:
            # At the smallest Thin widths a slanted grave can round to
            # identical tips at grades −100 and 0. Let its reach vary too.
            scale *= 1 + 0.00032 * master[2]
    if 'narrow' in variant:
        # Keep a generous gap around adjacent i/j accents without increasing
        # tracking or allowing accents to collide at display size.
        narrow = clamp(
            142,
            {100: 162, 400: 175, 705: 223, 900: 251}[master[0]]
            + (15 if master[3] == 6 else -8 if master[3] == 72 else 0),
            268,
        )
        if master[1] == 62.5:
            narrow *= 0.802
        bounds = Glyph('', 0, cs).bounds()
        scale = min(scale, narrow / (bounds[2] - bounds[0]))
        cs = transform(cs, yy=0.904)
    if 'cap' in variant:
        cs = transform(cs, yy=0.897)
    spacing = variant == 'space' and group in (
        '\u0301',
        '\u0300',
        '\u0313',
        '\u0314',
        '\u0342',
        '\u0345',
        '\u0308\u0301',
        '\u0308\u0300',
        '\u0308\u0342',
        '\u0313\u0300',
        '\u0313\u0301',
        '\u0313\u0342',
        '\u0314\u0300',
        '\u0314\u0301',
        '\u0314\u0342',
    )
    adv = 0
    if variant.startswith('space'):
        width = (
            210
            if group in ('adscript', '\u0345')
            else 405
            if len(group) == 3
            else 365
            if len(group) == 2
            else 333
        )
        if spacing:
            width = {'\u0308\u0301': 429, '\u0308\u0300': 429, '\u0342': 392, '\u0345': 246}.get(
                group, 384 if len(group) == 2 else 333
            )
        adv = round(width * scale)
    cs = transform(cs, xx=scale, x=adv / 2, y=y)
    if italic:
        # Standalone Greek breathing and tone signs continue the writing
        # line of the preceding letter. Combining marks take their slant
        # displacement from the actual height of the attached cluster.
        ymid = (
            236
            if spacing
            else y
            if group in ('\u0327', '\u0328')
            else 0.5 * sum(Glyph("", 0, cs).bounds()[1::2])
        )
        cs = transform(cs, xy=0.21256, x=-ymid * 0.21256)
    return Glyph(group, adv, cs)


def alternate(group, style, master, level=0):
    """Match the pen, terminal cut and inclination of a Greek alternate.
    The marks are separate glyphs so the contours survive subsetting and
    variation without a special-purpose transform on the component.
    """
    from roundhand import Pen

    i, v, h, xh, cap, desc, dark, over, bold, optic, delta = colour(master, 'text', level)
    broad = style in ('fraktur', 'bold-fraktur', 'chancery')
    pointed = style in ('script', 'bold-script')
    mono = style == 'monospace'
    double = style == 'double-struck'
    if style in ('script', 'bold-script', 'chancery'):
        pen = Pen('α', style, master, level)
        lean = pen.slant
        nominal = 12 + 0.548 * pen.major
        s = min(nominal, 42 + 0.464 * nominal)
        ratio = clamp(0.81, pen.scale, 1.08)
    else:
        lean = 0
        ratio = 0.85 if master[1] == 62.5 else 1
        nominal = (
            0.341 * v + 32
            if double
            else 0.558 * v + 14
            if mono
            else 0.386 * v + (48 if style == 'bold-fraktur' else 24)
        )
        s = min(nominal, 38.4 + 0.52 * nominal)

    # Control this small stroke through both light and dark ends of the
    # pen's pressure range. Small round marks need extra optical gain.
    s += 0.014 * master[2] + 1.5 * optic

    def dot(cx, d):
        a = d * 0.5
        if broad:
            return path((cx - a * 1.12, a), (cx, d * 1.08), (cx + a * 1.12, a), (cx, -d * 0.08))
        if mono:
            return rect(cx - a, 0, cx + a, d)
        return oval(cx - a, 0, cx + a, d, 0.563)

    def stroke(code):
        # The steep acute has a flat cut on the left for mono, a rhombic
        # entry for the broad pen and a long tapered exit in roundhand.
        if code in '\u0300\u0301':
            a = min(0.518 * s, 54)
            u = 41 if pointed or broad else 54
            if pointed:
                cs = [
                    path(
                        (-u, 0),
                        (-u + 0.137 * s, -4),
                        (u * 0.438, 31, u + a, 82, u + a, 117),
                        (u + a, 144, u - a * 0.124, 149, u - 0.632 * a, 119),
                        (u - 0.997 * a, 97, -u + 0.211 * s, 37, -u, 0),
                    )
                ]
            elif broad:
                cs = [
                    path(
                        (-u - a * 0.389, 17),
                        (-u + a * 0.203, 0),
                        (u + a * 1.02, 114),
                        (u, 151),
                        (u - 0.793 * a, 125),
                    )
                ]
            else:
                cs = tone(code, s)
                return cs
            return centred(transform(cs, xx=-1) if code == '\u0300' else cs)
        if code in '\u0313\u0314':
            if mono:
                cs = comma(s)
            else:
                d = min(47 + s * 0.603, 112)
                a = d * 0.5
                t = 148
                # A continuous comma, without a join at the turning point.
                cs = [
                    path(
                        (-a * 0.59, 0),
                        (a * 1.411, 41, a * 1.172, t - 24, a * 0.656, t - 6),
                        (a * 0.176, t + 13, -a, t - 12, -a, t - 0.557 * d),
                        (-a, t - 0.961 * d, -a * 0.501, t - d, a * 0.196, t - d),
                        (a * 0.295, 62, -a * 0.452, 33, -a * 0.972, 17),
                    )
                ]
            return centred(transform(cs, xx=-1, yy=-1) if code == '\u0314' else cs)
        if code == '\u0308':
            x = 66 + 0.174 * s
            d = 44 + 0.575 * s
            return [dot(-x, d), dot(x, d)]
        if code == '\u0345':
            v = 0.704 * s
            if mono:
                return simple(code, v)
            # Descending, with a returned end which tucks under the bowl.
            x = -21
            return [
                path(
                    (x - 0.437 * v, 172),
                    (x + 0.545 * v, 172),
                    (x + 0.545 * v, 94),
                    (x + 0.533 * v, 52, x + 0.72 * v, 29, 25, 29),
                    (43, 29, 53, 36, 65, 56),
                    (79, 40),
                    (61, 6, 40, -4, 12, -4),
                    (-21, -4, x - 0.437 * v, 22, x - 0.437 * v, 81),
                )
            ]
        if code == '\u0342':
            return wave(258 + 0.335 * s, 76 + 0.324 * s, s * 0.632)
        return simple(code, s)

    def pair(first, last):
        if last == '\u0342':
            cs = transform(stroke(first), yy=0.673, xx=0.937)
            y = Glyph('', 0, cs).bounds()[3] + 24
            cs += transform(stroke(last), yy=0.736, y=y)
        elif first == '\u0308':
            a = (97 if mono or double else 86) + 0.35 * s
            d = 37 + 0.337 * s
            cs = [dot(-a, d), dot(a, d)] + transform(stroke(last), xx=0.623, y=7)
        else:
            cs = transform(stroke(first), xx=0.868, x=-81 if mono else -70)
            cs += transform(stroke(last), xx=0.804, x=(72 if mono else 66) + 0.206 * s, y=8)
        return cs

    if len(group) == 1:
        cs = stroke(group)
    elif len(group) == 2:
        cs = pair(*group)
    elif group[0] == '\u0308':
        cs = transform(stroke(group[0]), xx=0.948, yy=0.665)
        y = Glyph('', 0, cs).bounds()[3] + 25
        cs += transform(stroke(group[1]), xx=0.906, yy=0.614, y=y)
        y = Glyph('', 0, cs).bounds()[3] + 25
        cs += transform(stroke(group[2]), xx=0.811, yy=0.714, y=y)
    else:
        cs = transform(stroke(group[0]), xx=0.962, yy=0.786)
        y = Glyph('', 0, cs).bounds()[3] + 26
        cs += transform(pair(*group[1:]), xx=0.946, yy=0.797, y=y)
    cs = centred(transform(cs, xx=ratio, xy=lean))
    y = -(Glyph('', 0, cs).bounds()[3] + 44) if group == '\u0345' else xh + 47
    return Glyph(group, 0, transform(cs, y=y))
