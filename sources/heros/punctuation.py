"""Text punctuation and signs for both slants of Anodyne.

Square stops, tapered entries and flat cuts follow the Latin drawings.
Closely spaced elements use the available white as well as pen width, so
the narrow Black master keeps distinct quotes, percent rings and counters.
"""

from __future__ import annotations

from dataclasses import replace
from math import cos, pi, sin, tan

from drawing import Box, bounds, mix, oval, path, rect, ring, transform
from geom import Glyph
from proportions import box, colour
import latin
import punctuation_currency as currency
import punctuation_details as details
from punctuation_details import paired


# Each sign has its own bounds within the shared advance. The two
# columns are the body widths at text Regular and Bold before tracking.
_CELLS = (
    (".,·․‧", 278, 278),
    (":;!¡", 278, 333),
    ("?¿⸮", 556, 611),
    ("‥", 556, 556),
    ("…", 1000, 1000),
    ("•", 350, 380),
    ("'", 191, 238),
    ('"', 355, 474),
    ("‘’‚‛", 222, 278),
    ("“”„‟", 333, 478),
    ("‹›", 333, 350),
    ("«»", 556, 600),
    ("`", 333, 333),
    ("-‐‑", 333, 333),
    ("–", 556, 556),
    ("—―", 1000, 1000),
    ("_‒#", 556, 556),
    ("*", 389, 422),
    ("†‡§", 556, 556),
    ("¶", 537, 556),
    ("%", 889, 907),
    ("‰", 1233, 1258),
    ("‱", 1577, 1609),
    ("&", 667, 722),
    ("@", 1015, 1050),
    ("©®", 737, 763),
    ("™", 1000, 1024),
    ("№", 1005, 1060),
)
_ADVANCE = {
    c: (w, heavy) for chars, w, heavy in _CELLS + currency.CELLS + details.CELLS for c in chars
}
CHARS = ''.join(_ADVANCE)
TABULAR = "#‒" + currency.TABULAR
_TILT = tan(pi / 15)


def _frame(char, master, level, italic):
    i, v, h, xh, cap, desc, dark, over, wide, _, delta = colour(master, 'text', level)
    width, heavy = _ADVANCE[char]
    base = mix(width, heavy, wide)
    if i == 0:
        base -= min(0.055 * base, 32)
    elif i == 3:
        base += 28 if base < 375 else (38 if base < 830 else 51)
    if master[1] == 62.5:
        base *= 0.82
    scale = {6: 1.033, 14: 1, 72: 0.982}[master[3]] + (0, 0.035, 0.057)[level]
    track = {6: 11, 14: 0, 72: -6}[master[3]] + (0, 12, 21)[level]
    w = round(base * scale + 2 * track)
    if char in TABULAR:
        w = box('0', 'text', master, level).w
    # Keep a little more room for letterspacing at positive grades than
    # for the actual stroke. A negative grade withdraws ink at both edges.
    l = track - delta * 0.16
    # These bars and diagonal starts can face another flat terminal. At
    # display size their sidebearings need a floor even at positive grade.
    if char in "#¶€¥₫₩₱₴₳₭₺₦₽₶₯₧₸⃀©®":
        l = max(7, track) - delta * 0.16
    variant = "condensed" if master[1] == 62.5 else ""
    return Box(w, l, w - l, v, h, xh, cap, desc, over, dark, italic=italic, variant=variant)


def _inset(b, left, right=None):
    if right is None:
        right = left
    return replace(b, l=b.l + left * b.span, r=b.r - right * b.span)


def _loop_pressure(b):
    # The loops use their own light and dark drawings. Give their long
    # diagonals a little more ink in the middle weights, especially in
    # Condensed where narrowing the whole drawing takes weight away.
    gain = 0.665 if b.variant else 0.478
    return replace(b, dark=b.dark + gain * b.dark * (1 - b.dark))


def _ampersand(b):
    # The upper counter moves to the left as the diagonal takes on weight.
    # The lower one drops and loses less width so it remains the larger loop.
    b = _inset(b, 0.078, 0.045)
    bottom = -23
    top = b.cap - 20 + 15 * max(0, (b.dark - 0.39) / 0.61)
    b = _loop_pressure(b)
    fine = (
        (585, 0),
        (484, 129),
        (522, 189, 543, 258, 546, 328),
        (525, 328),
        (521, 263, 504, 205, 470, 147),
        (305, 352),
        (405, 409, 450, 464, 450, 550),
        (450, 644, 386, 709, 290, 709),
        (194, 709, 130, 644, 130, 553),
        (130, 496, 178, 475, 218, 425),
        (266, 364),
        (88, 276, 0, 231, 0, 146),
        (0, 45, 91, -23, 214, -23),
        (323, -23, 405, 24, 470, 110),
        (556, 0),
    )
    broad = (
        (585, 0),
        (482, 130),
        (526, 192, 551, 268, 556, 347),
        (415, 347),
        (409, 311, 402, 280, 388, 252),
        (304, 354),
        (405, 402, 438, 453, 438, 535),
        (438, 643, 357, 709, 238, 709),
        (116, 709, 37, 640, 37, 534),
        (37, 482, 65, 452, 104, 404),
        (133, 368),
        (35, 322, 0, 265, 0, 185),
        (0, 54, 93, -23, 224, -23),
        (296, -23, 354, 0, 393, 38),
        (425, 0),
    )
    loop_light = (
        (286, 376),
        (249, 422),
        (204, 479, 152, 503, 152, 553),
        (152, 634, 206, 690, 290, 690),
        (373, 690, 428, 633, 428, 550),
        (428, 477, 381, 429, 286, 376),
    )
    loop_heavy = (
        (226, 451),
        (209, 472),
        (190, 496, 180, 510, 180, 532),
        (180, 570, 198, 594, 237, 594),
        (275, 594, 299, 570, 299, 533),
        (299, 497, 273, 475, 226, 451),
    )
    bowl_light = (
        (285, 341),
        (454, 128),
        (396, 47, 318, -4, 214, -4),
        (105, -4, 22, 55, 22, 146),
        (22, 217, 109, 263, 285, 341),
    )
    bowl_heavy = (
        (206, 275),
        (325, 126),
        (291, 109, 263, 98, 231, 98),
        (178, 98, 143, 134, 143, 181),
        (143, 220, 157, 248, 206, 275),
    )
    return [
        paired(b, fine, broad, bottom, top),
        paired(b, loop_light, loop_heavy, bottom, top, hole=True),
        paired(b, bowl_light, bowl_heavy, bottom, top, hole=True),
    ]


def _comma(x, y, w, h, fall):
    # Straight shoulder below the head. The return is deliberately curved
    # on both sides, with more mass just where the stroke turns.
    return path(
        (x, y),
        (x, y + h),
        (x + w, y + h),
        (x + w, y + 0.065 * h),
        (x + w, y - 0.56 * fall, x + 0.765 * w, y - 0.91 * fall, x + 0.03 * w, y - fall),
        (x + 0.03 * w, y - 0.667 * fall),
        (x + 0.447 * w, y - 0.583 * fall, x + 0.571 * w, y - 0.354 * fall, x + 0.575 * w, y),
    )


def _stops(ch, b):
    v, h, m, xh = b.v, b.h, b.mid, b.xh
    a = min(37 + 0.807 * v, b.span * 0.715) * (0.932 if b.variant else 1)
    z = 36 + 0.958 * h
    if ch == "•":
        d = min(0.785 * b.span, 210 + 0.495 * v)
        y = 0.477 * b.cap
        return [oval(m - d / 2, y - d / 2, m + d / 2, y + d / 2, 0.5523)]
    y = (xh - 24 - z) / 2 if ch in "·‧" else 0
    count = 3 if ch == '…' else 2 if ch == '‥' else 1
    step = b.span / count
    result = []
    for i in range(count):
        x = m - a / 2 + (i - (count - 1) / 2) * step
        if ch in ',;':
            result.append(_comma(x, y, a, z, 116 + 0.38 * v))
        else:
            result.append(rect(x, y, x + a, y + z))
    if ch in ':;':
        result.append(rect(m - a / 2, xh - z, m + a / 2, xh))
    return result


def _quotes(ch, b):
    double = ch in '"“”„‟'
    straight = ch in "'\""
    reach = min(0.426 * b.span if double else 0.66 * b.span, 32 + 0.746 * b.v) * (
        0.931 if b.variant else 1
    )
    step = (0.472 if straight else 0.486) * b.span if double else 0
    out = []
    for x in [b.mid - step / 2, b.mid + step / 2] if double else [b.mid]:
        if straight:
            t = b.cap - 20 + 17 * b.dark
            y = t - 218 - 0.352 * b.v
            e = reach * 0.5
            toe = 0.42 + 0.13 * b.dark
            out.append(
                path(
                    (x - e, t),
                    (x + e, t),
                    (x + e, t - 0.42 * (t - y)),
                    (x + toe * e, y),
                    (x - toe * e, y),
                    (x - e, t - 0.42 * (t - y)),
                )
            )
            continue
        h = 40 + 0.887 * b.h
        t = h if ch in '‚„' else b.cap - 20 + 17 * b.dark
        fall = 111 + 0.21 * b.v
        mark = [_comma(x - reach / 2, t - h, reach, h, fall)]
        if ch in '‘“':
            mark = transform(mark, xx=-1, yy=-1, x=2 * x, y=2 * t - h - fall)
        if ch in '‛‟':
            mark = transform(mark, xx=-1, x=2 * x)
        out.extend(mark)
    return out


def _guillemet(ch, b):
    double = ch in '«»'
    step = b.span * 0.368 if double else 0
    span = (0.275 if double else 0.458) * b.span
    y = b.xh * 0.519
    arm = 115 + 0.618 * b.v
    cut = min(0.78 * arm, 1.311 * b.h)
    flat = min(0.336 * arm, 0.509 * b.h)
    inset = span * (cut - flat) / (arm - flat)
    out = []
    for x in [b.mid - step / 2, b.mid + step / 2] if double else [b.mid]:
        l, r = x - span / 2, x + span / 2
        out.append(
            path(
                (r, y + arm),
                (l, y + flat),
                (l, y - flat),
                (r, y - arm),
                (r, y - arm + cut),
                (l + inset, y),
                (r, y + arm - cut),
            )
        )
    if ch in '›»':
        out = transform(out, xx=-1, x=b.w)
    return out


def _question(b):
    b = _inset(b, 0.126 - 0.031 * b.dark, 0.097 - 0.016 * b.dark)
    l, r, w = b.l, b.r, b.span
    v, h = min(b.v * 1.029, 0.323 * w), min(b.h, 0.195 * b.cap)
    t = b.cap + 0.8 * b.os
    x = l + 0.487 * w
    y = t - (0.25 + 0.061 * b.dark) * b.cap
    mouth = y - 0.053 * b.cap
    end = 0.237 * t + 0.238 * v
    stem = min(v * (1 - 0.101 * b.dark), 0.305 * w)
    root = b.mid - 0.011 * w
    a, d = root - stem / 2, root + stem / 2
    k = 0.626
    knee = min(end + 0.051 * t, y - h - 32)
    # Offset the controls vertically as the stroke turns. Horizontal
    # offsets alone leave a thin diagonal halfway down the neck.
    bend = min(0.228 * v, 0.155 * (y - knee))
    dot = 20 + 0.824 * v
    return [
        path(
            (l, mouth),
            (l, mix(mouth, t, k), mix(x, l, k), t, x, t),
            (mix(x, r, k), t, r, mix(y, t, k), r, y),
            (r, mix(y, knee, 0.529) - bend, d, mix(knee, y, 0.529) - bend, d, knee),
            (d, end),
            (a, end),
            (a, knee),
            (a, mix(knee, y, 0.529) + bend, r - v, mix(y, knee, 0.529) + bend, r - v, y),
            (r - v, mix(y, t - h, k), mix(x, r - v, k), t - h, x, t - h),
            (mix(x, l + v, k), t - h, l + v, mix(mouth, t - h, k), l + v, mouth),
        ),
        rect(root - dot / 2, 0, root + dot / 2, dot * 1.067),
    ]


def _emphasis(ch, b):
    if ch in '?¿⸮':
        out = _question(b)
    else:
        d = min(b.span * 0.61, b.v + 1)
        dot = 20 + 0.784 * b.v
        top = b.cap
        y = 0.213 * top + 0.436 * d
        throat = d * (0.204 + 0.033 * b.dark)
        l, r = b.mid - d / 2, b.mid + d / 2
        out = [
            path(
                (l, top),
                (r, top),
                (r, 0.566 * top),
                (b.mid + throat, y),
                (b.mid - throat, y),
                (l, 0.566 * top),
            ),
            rect(b.mid - dot / 2, 0, b.mid + dot / 2, 1.04 * dot),
        ]
    if ch in '¡¿':
        out = transform(out, xx=-1, yy=-1, x=b.w, y=b.xh)
    if ch == '⸮':
        out = transform(out, xx=-1, x=b.w)
    return out


def _dashes(ch, b, level):
    y = b.xh * 0.527
    h = b.h * 1.013
    if ch in "-‐‑":
        # A short hyphen needs a heavier cut than a continuous dash.
        gain = min(1, max(0, (b.dark - 0.385) / 0.37))
        # Give the lighter wide hyphens a little more reach to balance
        # the heavier mark in the condensed cuts.
        reach = 0.014 if b.variant else 0.0105 * (1 - gain)
        x = b.span * (0.321 + 0.083 * b.dark + 0.022 * gain + reach)
        # Script sizes already gain stroke weight in their own frames.
        boost = 0.18 if level else 0.249
        h *= 1 + (min(boost, 0.65 * b.dark) if b.variant else 0.21 * gain)
        y -= 0.014 * gain * b.xh
        return [rect(b.mid - x, y - h / 2, b.mid + x, y + h / 2)]
    if ch == '‒':
        x = b.span * 0.415
        y = 0.478 * b.cap
        return [rect(b.mid - x, y - h / 2, b.mid + x, y + h / 2)]
    if ch == '_':
        y = b.desc + 0.09 * (b.xh - b.desc)
        h = 0.71 * b.h
    # Horizontal rules join in a sequence even in caption and script sizes.
    return [rect(-1, y - h / 2, b.w + 1, y + h / 2)]


def _asterisk(b):
    radius = 150 + 0.216 * (b.v - 83)
    y = b.cap - radius
    cut = min(0.362 * radius, 0.388 * b.v)
    pts = []
    for i in range(5):
        a = i * 2 * pi / 5
        for d in (-cut, cut):
            pts.append((b.mid + radius * sin(a) + d * cos(a), y + radius * cos(a) - d * sin(a)))
        u = a + pi / 5
        depth = cut / sin(pi / 5)
        pts.append((b.mid + depth * sin(u), y + depth * cos(u)))
    ratio = 0.383 * b.span / radius
    return transform([path(*pts)], xx=ratio, x=b.mid * (1 - ratio))


def _hash(b):
    m, w = b.mid, b.span
    t, bottom = b.cap - 32, -20
    h = min(0.917 * b.h, (t - bottom) * 0.091 + 0.327 * b.h)
    v = min(b.v * 0.789, 0.129 * w + 0.28 * b.v)
    rise = 0.232 * w
    step = 0.354 * w
    out = []
    for z in (-1, 1):
        x = m + 0.5 * z * step - rise / 2
        out.append(
            path(
                (x - v / 2, bottom),
                (x + v / 2, bottom),
                (x + v / 2 + rise, t),
                (x - v / 2 + rise, t),
            )
        )
        x = m + 0.142 * z * rise
        y = mix(bottom, t, 0.5 + 0.146 * z)
        out.append(rect(x - 0.438 * w, y - h / 2, x + 0.438 * w, y + h / 2))
    return out


def _percent(ch, b):
    n = '%‰‱'.index(ch)
    w = b.span / (1 + n * 0.387)
    bottom, t = -b.os * 1.31, b.cap - 20
    d = 0.337 * w
    height = 0.419 * (t - bottom) + 0.043 * b.v
    v, h = min(0.76 * b.v, 0.209 * d + 0.212 * b.v), min(0.842 * b.h, 0.207 * height + 0.319 * b.h)
    a = b.l + 0.207 * w
    out = ring(a - d / 2, t - height, a + d / 2, t, v, h, 0.571)
    for k in range(n + 1):
        a = b.l + (0.793 + 0.387 * k) * w
        out += ring(a - d / 2, bottom, a + d / 2, bottom + height, v, h, 0.571)
    x = b.l + 0.5 * w
    thickness = min(0.833 * b.v, 0.078 * w + 0.372 * b.v)
    out.append(
        path(
            (x - 0.222 * w - thickness / 2, bottom),
            (x - 0.222 * w + thickness / 2, bottom),
            (x + 0.222 * w + thickness / 2, t),
            (x + 0.222 * w - thickness / 2, t),
        )
    )
    return out


def _at(b):
    # The a and the spiral share a single boundary. The long final stroke
    # returns almost horizontally under it, leaving the exit open at Black.
    b = _inset(b, 0.034, 0.057)
    grid = (917, -142, 741)
    light = (
        (689, -101),
        (615, -128, 537, -142, 453, -142),
        (195, -142, 0, 40, 0, 288),
        (0, 540, 209, 741, 471, 741),
        (719, 741, 917, 579, 917, 358),
        (917, 198, 791, 65, 677, 65),
        (616, 65, 587, 100, 603, 163),
        (558, 97, 487, 61, 420, 61),
        (322, 61, 252, 131, 252, 242),
        (252, 398, 381, 554, 515, 554),
        (603, 554, 655, 509, 659, 435),
        (688, 533),
        (711, 533),
        (628, 204),
        (607, 123, 620, 85, 677, 85),
        (780, 85, 895, 211, 895, 358),
        (895, 568, 707, 721, 471, 721),
        (221, 721, 22, 529, 22, 288),
        (22, 52, 207, -122, 453, -122),
        (536, -122, 613, -108, 682, -82),
    )
    dark = (
        (700, -97),
        (620, -129, 524, -142, 427, -142),
        (168, -142, 0, 23, 0, 284),
        (0, 545, 202, 741, 469, 741),
        (741, 741, 917, 586, 917, 367),
        (917, 180, 773, 43, 638, 43),
        (569, 43, 529, 64, 507, 107),
        (469, 67, 415, 43, 357, 43),
        (248, 43, 178, 118, 178, 237),
        (178, 392, 293, 522, 442, 522),
        (494, 522, 527, 497, 544, 452),
        (556, 493),
        (686, 493),
        (626, 218),
        (616, 170, 643, 158, 675, 158),
        (733, 158, 798, 260, 798, 369),
        (798, 520, 661, 631, 462, 631),
        (266, 631, 116, 484, 116, 284),
        (116, 93, 241, -32, 443, -32),
        (519, -32, 603, -19, 662, 7),
    )
    open_eye = (
        (420, 81),
        (531, 81, 640, 205, 640, 369),
        (640, 472, 597, 534, 515, 534),
        (393, 534, 274, 387, 274, 242),
        (274, 145, 333, 81, 420, 81),
    )
    close_eye = (
        (395, 167),
        (461, 167, 511, 250, 511, 331),
        (511, 383, 488, 408, 451, 408),
        (387, 408, 330, 339, 330, 254),
        (330, 201, 356, 167, 395, 167),
    )
    return [
        paired(b, light, dark, -142, b.cap + 12, grid=grid),
        paired(b, open_eye, close_eye, -142, b.cap + 12, grid=grid, hole=True),
    ]


def _turn(nodes):
    # Repeat a half turn without shifting the first on-curve point.
    return nodes + tuple(
        tuple((464 if j % 2 == 0 else 516) - x for j, x in enumerate(node)) for node in nodes
    )


def _section(b):
    b = _inset(b, 0.078 - 0.015 * b.dark, 0.09 - 0.025 * b.dark)
    grid = (464, -213, 729)
    b = _loop_pressure(b)
    fine = (
        (428, 519),
        (428, 653, 354, 729, 243, 729),
        (134, 729, 61, 662, 61, 566),
        (61, 514, 86, 471, 133, 440),
        (46, 408, 0, 354, 0, 287),
        (0, 246, 35, 238, 106, 193),
        (312, 63),
        (360, 32, 381, -9, 381, -50),
        (381, -135, 318, -192, 221, -192),
        (121, -192, 58, -126, 58, -3),
    )
    broad = (
        (446, 529),
        (446, 664, 371, 729, 235, 729),
        (102, 729, 20, 660, 20, 550),
        (20, 498, 38, 461, 76, 428),
        (24, 393, 0, 346, 0, 285),
        (0, 211, 33, 157, 122, 107),
        (250, 36),
        (295, 11, 312, -6, 312, -40),
        (312, -76, 285, -98, 235, -98),
        (184, -98, 160, -73, 160, -13),
    )
    eye_light = ((153, 427), (69, 397, 22, 349, 22, 287), (22, 258, 60, 252, 118, 214))
    eye_dark = ((159, 353), (140, 341, 130, 325, 130, 305), (130, 277, 146, 269, 180, 246))
    return [
        paired(b, _turn(fine), _turn(broad), b.desc + 5, b.cap, grid=grid),
        paired(b, _turn(eye_light), _turn(eye_dark), b.desc + 5, b.cap, hole=True, grid=grid),
    ]


def _editorial(ch, b):
    y = b.desc + 41
    if ch == '¶':
        a = _inset(b, 0.089 - 0.026 * b.dark, 0.033)
        w, r, l = a.span, a.r, a.l
        v = min(0.775 * b.v, 0.126 * w + 0.161 * b.v)
        h = min(b.h, 0.20 * b.cap)
        t = b.cap
        x = l + 0.433 * w
        foot = t - 0.617 * t
        cya = (t + foot) / 2
        lip = r - 0.121 * w
        return [
            path(
                (x, t),
                (r, t),
                (r, t - h),
                (lip, t - h),
                (lip, y),
                (lip - v, y),
                (lip - v, t - h),
                (x + v, t - h),
                (x + v, y),
                (x, y),
                (x, foot),
                (mix(x, l, 0.626), foot, l, mix(cya, foot, 0.605), l, cya),
                (l, mix(cya, t, 0.615), mix(x, l, 0.626), t, x, t),
            )
        ]
    v, h = b.v, 1.074 * b.h
    t = b.cap - 20
    a = _inset(b, 0.071, 0.071)
    out = [rect(a.mid - v / 2, y, a.mid + v / 2, t)]
    for arm in (0.735, 0.265) if ch == '‡' else (0.735,):
        c = mix(y, t, arm)
        out.append(rect(a.l, c - h / 2, a.r, c + h / 2))
    return out


def _marks(ch, b):
    if ch in "©®":
        m = b.mid
        d = b.span * 0.944
        t = b.cap - 46
        y = -14
        height = t - y
        v = min(0.534 * b.v, 0.064 * d + 0.19 * b.v)
        h = min(0.61 * b.h, 0.071 * height + 0.216 * b.h)
        cs = ring(m - d / 2, y, m + d / 2, t, v, h, 0.552)
        hgt = height * (0.548 if ch == "©" else 0.485)
        r = (t + y + hgt) / 2
        a = replace(
            b,
            v=min(0.758 * b.v, 0.226 * hgt),
            h=min(0.795 * b.h, 0.193 * hgt),
            l=m - 0.21 * d,
            r=m + 0.207 * d,
            cap=hgt,
        )
        core = latin.open_round(a, 0, hgt) if ch == '©' else latin.cap_bowls('R', a)
        return cs + transform(core, y=r - hgt)
    if ch == "™":
        y = 0.455 * b.cap
        a = replace(b, cap=b.cap - y, v=min(0.718 * b.v, 0.262 * (b.cap - y)), h=0.762 * b.h)
        left = latin.cap_straights("T", _inset(a, 0.068, 0.554))
        right = latin.cap_straights("M", _inset(a, 0.515, 0.068))
        return transform(left + right, y=y)
    a = _inset(b, 0.055, 0.407)
    cs = latin.cap_straights("N", replace(a, v=1.037 * b.v))
    c = _inset(b, 0.683, 0.04)
    t = b.xh + 0.017 * b.cap
    y = 0.214 * b.cap
    v, h = min(0.872 * b.v, 0.325 * c.span), min(0.907 * b.h, 0.287 * (t - y))
    return cs + ring(c.l, y, c.r, t, v, h, 0.586) + [rect(c.l, 0, c.r, 0.923 * h)]


def _outline(ch, b, level=0):
    if ch in '.,:;·․‧‥…•':
        return _stops(ch, b)
    if ch in "'\"‘’‚‛“”„‟":
        return _quotes(ch, b)
    if ch in '‹›«»':
        return _guillemet(ch, b)
    if ch in '!¡?¿⸮':
        return _emphasis(ch, b)
    if ch in '-‐‑‒–—―_':
        return _dashes(ch, b, level)
    if ch == '`':
        t = b.xh + 174 + 0.378 * b.v
        d = min(0.514 * b.span, 1.12 * b.v + 37) * (0.91 if b.variant else 1)
        x = b.l + 0.272 * b.span
        return [
            path(
                (x - 0.8 * d, t),
                (x + 0.2 * d, t),
                (x + 0.808 * d, b.xh + 57),
                (x + 0.209 * d, b.xh + 57),
            )
        ]
    if ch == '*':
        return _asterisk(b)
    if ch == '#':
        return _hash(b)
    if ch in '%‰‱':
        return _percent(ch, b)
    if ch == '@':
        return _at(b)
    if ch == '§':
        return _section(b)
    if ch in '¶†‡':
        return _editorial(ch, b)
    if ch in '©®™№':
        return _marks(ch, b)
    if ch == '&':
        return _ampersand(b)
    if ch in "৳₰₻₷":
        return details.draw(ch, b)
    return currency.draw(ch, b)


def draw(char, master, level=0, italic=False):
    """Return one compatible text drawing at a design-space vertex."""
    b = _frame(char, master, level, italic)
    cs = _outline(char, b, level)
    if italic:
        slant = 0.122 if char in "@#" else _TILT
        cs = transform(cs, xy=slant, x=-236 * slant)
        if char == "&":
            l, _, r, _ = bounds(cs)
            width = 0.841 * b.span
            cs = transform(cs, xx=width / (r - l), x=b.l + 0.0495 * b.span - l * width / (r - l))
    return Glyph(char, b.w, cs)
