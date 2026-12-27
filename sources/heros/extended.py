"""African Latin, phonetic letters, insular and historical variants.

Make the stroke, hook or loop part of the design of the letter. At small
sizes an extra stroke needs both additional side space and a lighter pen.
All routines in this file work in the upright frame of the underlying letter.
"""

from __future__ import annotations

from dataclasses import replace
from math import radians, tan
from string import ascii_letters

import cyrillic
import extensions
import extended_strokes as strokes
import figures
import hellenic
import latin
from drawing import Glyph, bar, clamp, mix, path, rect, ring, transform
from proportions import SHARED, box

SHAPES = {
    'ƀ': 'b',
    'Ɓ': 'B',
    'Ƃ': 'Ь',
    'ƃ': 'b',
    'Ƅ': 'Ь',
    'ƅ': 'b',
    'Ƈ': 'C',
    'ƈ': 'c',
    'Ɖ': 'Ð',
    'Ɗ': 'D',
    'Ƌ': 'Ь',
    'ƌ': 'b',
    'ƍ': 'δ',
    'Ƒ': 'F',
    'Ɠ': 'G',
    'Ɣ': 'V',
    'Ɩ': 'ι',
    'Ƙ': 'K',
    'ƙ': 'k',
    'ƚ': 'ł',
    'ƛ': 'λ',
    'Ɲ': 'N',
    'ƞ': 'η',
    'Ƣ': 'O',
    'ƣ': 'o',
    'Ƥ': 'P',
    'ƥ': 'p',
    'Ʀ': 'R',
    'Ʃ': 'Σ',
    'Ƭ': 'T',
    'ƭ': 't',
    'Ʈ': 'T',
    'Ʊ': 'U',
    'Ʋ': 'U',
    'Ƴ': 'Y',
    'ƴ': 'y',
    'Ƹ': 'Ʒ',
    'ƹ': 'ʒ',
    'Ƽ': '5',
    'ƽ': '5',
    'ƿ': 'þ',
    'ǀ': 'I',
    'ǁ': 'I',
    'ǂ': 'I',
    'ǃ': 'I',
    'Ǥ': 'G',
    'ǥ': 'g',
    'Ƿ': 'Þ',
    'Ȝ': '3',
    'ȝ': '3',
    'Ƞ': 'n',
    'Ȥ': 'Z',
    'ȥ': 'z',
    'Ⱥ': 'A',
    'Ȼ': 'C',
    'ȼ': 'c',
    'Ƚ': 'L',
    'Ⱦ': 'T',
    'Ɂ': 'ʔ',
    'ɂ': 'ʔ',
    'Ƀ': 'B',
    'Ʉ': 'U',
    'Ʌ': 'Λ',
    'Ɇ': 'E',
    'ɇ': 'e',
    'Ɉ': 'J',
    'ɉ': 'j',
    'Ɋ': 'O',
    'ɋ': 'q',
    'Ɍ': 'R',
    'ɍ': 'r',
    'Ɏ': 'Y',
    'ɏ': 'y',
    'ɓ': 'b',
    'ɖ': 'd',
    'ɗ': 'd',
    'ɠ': 'g',
    'ɦ': 'h',
    'ɧ': 'h',
    'ɭ': 'l',
    'ɰ': 'm',
    'ɱ': 'm',
    'ɲ': 'n',
    'ɳ': 'n',
    'ɶ': 'Œ',
    'ɷ': 'ω',
    'ɺ': 'r',
    'ɻ': 'r',
    'ɼ': 'r',
    'ɽ': 'r',
    'ɾ': 'r',
    'ɿ': 'r',
    'ʈ': 't',
    'ʋ': 'u',
    'ʐ': 'z',
    'ʖ': 'J',
    'ʗ': 'C',
    'ʚ': 'ε',
    'ʛ': 'G',
    'ʠ': 'q',
    'ʡ': 'ʔ',
    'ʢ': 'ʕ',
    'ẟ': 'δ',
    'ⱥ': 'a',
    'ⱦ': 't',
    'Ⱨ': 'H',
    'ⱨ': 'h',
    'Ⱪ': 'K',
    'ⱪ': 'k',
    'Ⱬ': 'Z',
    'ⱬ': 'z',
    'Ⱶ': 'H',
    'ⱶ': 'h',
    'ⱺ': 'o',
    'ⱻ': 'E',
    'Ɑ': 'ɑ',
    'Ɱ': 'M',
    'Ɐ': 'A',
    'Ɒ': 'ɑ',
    'Ȿ': 'S',
    'Ɀ': 'Z',
    'Ɥ': 'H',
    'Ɡ': 'G',
    'Ɪ': 'I',
    'Ʇ': 'T',
    'Ꭓ': 'X',
    'Ꞵ': 'β',
    'ꞵ': 'β',
    'ꟷ': 'I',
    'ꟻ': 'F',
    'ꟼ': 'P',
    'ꟽ': 'M',
    'ꭓ': 'χ',
    'ᴈ': 'ɛ',
    'ᴒ': 'c',
    'ᴁ': 'Æ',
    'ᴂ': 'æ',
    'ᴃ': 'B',
    'ᴆ': 'Ð',
    'ᴉ': 'i',
    'ᴌ': 'Ł',
    'ᴎ': 'N',
    'ᴐ': 'C',
    'ᴑ': 'o',
    'ᴓ': 'ø',
    'ᴔ': 'œ',
    'ᴖ': 'o',
    'ᴗ': 'o',
    'ᴙ': 'R',
    'ᴚ': 'R',
    'ᴝ': 'u',
    'ᴞ': 'u',
    'ᴟ': 'm',
    'ᴣ': 'Ʒ',
    'ᴦ': 'Γ',
    'ᴧ': 'Λ',
    'ᴨ': 'Π',
    'ᴩ': 'P',
    'ᴪ': 'Ψ',
    'ᵻ': 'I',
    'ᵽ': 'p',
    'ᵾ': 'U',
    'ᵿ': 'ʊ',
}
MINI = 'ⱻᴁᴃᴆᴌᴎᴐᴙᴚᴣᴦᴧᴨᴩᴪᵻᵾʛɶ'
CHARS = ''.join(SHAPES)


def flip(cs, b):
    return transform(cs, xx=-1, x=b.l + b.r)


def turn(cs, b, height):
    return transform(cs, xx=-1, yy=-1, x=b.l + b.r, y=height)


def regular(ch, b):
    key = SHARED.get(ch, ch)
    if key in ascii_letters:
        return (latin.capital if key.isupper() else latin.small)(key, b)
    if key.isdigit():
        return figures.digit(key, b)
    if '\u0370' <= key < '\u0400':
        return hellenic.greek(key, b)
    if '\u0400' <= key < '\u0530':
        return cyrillic.cyrillic(key, b)
    return extensions.extension(key, b)


def reserve(b, left=0, right=0):
    """Extra fit in units, condensed with the letter, independent of grade."""
    scale = b.w / (590 if b.w < 560 else 700)
    a, d = left * scale, right * scale
    return replace(b, l=b.l + a, r=b.r + a, w=round(b.w + a + d))


def tee_hook(b, x, y, limit=None):
    """A hooked return attached to a straight stem at x, including its join."""
    v = min(b.v, 0.36 * b.span)
    t = min(b.h * 0.93, 112)
    a = 111 + 0.45 * v
    depth = max(1.58 * t, 141)
    k = 0.64
    # A continuous turn around a right angle, with a square entry.
    a += 0.093 * v
    if limit is not None:
        a = min(a, limit)
    gap = min(0.674 * a, v * 0.809)
    parts = [
        path(
            (0.36 * v, depth),
            (0, depth),
            (-0.734 * a, depth, -a, 0.722 * depth, -a, 0.338 * depth),
            (-a, 0),
            (-a + gap, 0),
            (-a + gap, 0.283 * depth),
            (
                -a + gap,
                mix(0.283 * depth, depth - t, k),
                mix(0, -a + gap, k),
                depth - t,
                0,
                depth - t,
            ),
            (0.36 * v, depth - t),
        )
    ]
    return transform(parts, x=x, y=y - depth)


def curve_top(b, x, peak, right=True, stem=False, low=None):
    """A hook emerging above the shoulder. It starts on a stem or bowl."""
    v = min(b.v * (0.99 if stem else 0.742), 0.308 * b.span, 128)
    h = min(0.84 * b.h, 89)
    radius = 129 + 0.472 * v
    d = 156 + 0.213 * h
    end = -d - 38 if low is None else low - peak
    edges = [
        path(
            (0, -d),
            (0, -0.331 * d, 0.271 * radius, 0, 0.828 * radius, 0),
            (radius, 0),
            (radius, -h),
            (0.833 * radius, -h),
            (mix(v, 0.833 * radius, 0.352), -h, v, mix(-d, -h, 0.611), v, -d),
            (v, end),
            (0, end),
        )
    ]
    return transform(edges, xx=1 if right else -1, x=x, y=peak)


def stem_tail(b, x, right=True, y=0, width=None, top=42):
    v = min(b.v, 0.336 * b.span, 135) if width is None else width
    d = -b.desc * 0.92
    h = min(b.h, 0.53 * d)
    a = v + 76
    cs = [
        path(
            (0, top),
            (0, -0.454 * d),
            (0, -0.833 * d, 0.279 * a, -d, 0.804 * a, -d),
            (a, -d),
            (a, -d + h),
            (0.891 * a, -d + h),
            (mix(0.891 * a, v, 0.66), -d + h, v, -0.322 * d, v, -0.278 * d),
            (v, top),
        )
    ]
    return transform(cs, xx=1 if right else -1, x=x, y=y)


def horizontal(cs, b, x0, x1, y, ratio=0.84):
    t = min(b.h * ratio, 0.123 * b.cap)
    return cs + [rect(x0, y - 0.5 * t, x1, y + 0.5 * t)]


def latin_diacritic(c, key, b):
    l, r, t, h, v, w, m = b.l, b.r, b.cap, b.h, b.v, b.span, b.mid
    a = b.xh

    def point(f):
        return l + w * f

    if c == 'ƀ':
        y = 0.5 * (a + b.os + t)
        return horizontal(regular('b', b), b, l - 59, l + 0.573 * w, y, 0.687)
    if c == 'Ƭ':
        # Continue the left arm into a rounded, downturned terminal.
        start = l + 0.057 * w
        stem = min(v * 0.841, 0.214 * w)
        end = max(10, start - 78 - 0.802 * stem)
        low = t - h
        y = low - 0.073 * t
        return [
            path(
                (m - v / 2, 0),
                (m - v / 2, low),
                (start, low),
                (mix(start, end + stem, 0.686), low, end + stem, mix(low, y, 0.297), end + stem, y),
                (end + stem, y - 18),
                (end, y - 18),
                (end, y),
                (end, mix(y, t, 0.676), mix(end, start, 0.314), t, start, t),
                (r, t),
                (r, low),
                (m + v / 2, low),
                (m + v / 2, 0),
            )
        ]
    if c in 'ƁƊƤ':
        letters = regular(key, b)
        return letters + tee_hook(b, l + 0.03 * v, t, l - 11)
    if c in 'ƂƃƋƌ':
        body = regular(key, b)
        cs = body + [rect(l, t - min(0.82 * h, 108), r, t)]
        return flip(cs, b) if c in 'Ƌƌ' else cs
    if c == 'ƍ':
        return turn(regular(key, b), b, a)
    if c in 'ƑƝ':
        stem = v if c == 'Ƒ' else latin.n_strokes(b)[0]
        return regular(key, b) + stem_tail(b, l + stem, False, width=stem)
    if c in 'ƇƈƓʛ':
        return strokes.round_hook(key, b)
    if c in 'ƖƔƱ':
        if c == 'Ɣ':
            # Long, crossing descenders close into a teardrop.
            y = 0.191 * t
            d = -0.25 * t
            v = min(0.98 * v, 0.17 * w + 0.146 * v)
            h = min(0.96 * h, 0.119 * t + 0.096 * h)
            s = 0.162 * w + 0.28 * v
            gap = min(0.09 * w, 0.044 * t)
            radius = s - (0.796 + clamp(0, 0.499 - 2.59 * v / w, 0.389)) * v
            cusp = y - max(v * 0.686, gap)
            bottom = d + h
            cy = mix(bottom, cusp, 0.377)
            return [
                path(
                    (l, t),
                    (l + v, t),
                    (m, y + v * 0.78),
                    (r - v, t),
                    (r, t),
                    (m + 0.521 * v, y),
                    (m + 0.588 * v, 0.051 * t, m + s, -0.013 * t, m + s, -0.073 * t),
                    (m + s, -0.209 * t, m + s * 0.542, d, m, d),
                    (m - s * 0.542, d, m - s, -0.209 * t, m - s, -0.073 * t),
                    (m - s, -0.013 * t, m - 0.588 * v, 0.051 * t, m - 0.521 * v, y),
                ),
                path(
                    (m, cusp),
                    (
                        m - 0.148 * radius,
                        mix(cusp, cy, 0.435),
                        m - radius,
                        mix(cy, cusp, 0.396),
                        m - radius,
                        cy,
                    ),
                    (m - radius, mix(cy, bottom, 0.668), m - 0.559 * radius, bottom, m, bottom),
                    (
                        m + 0.559 * radius,
                        bottom,
                        m + radius,
                        mix(cy, bottom, 0.668),
                        m + radius,
                        cy,
                    ),
                    (
                        m + radius,
                        mix(cy, cusp, 0.396),
                        m + 0.148 * radius,
                        mix(cusp, cy, 0.435),
                        m,
                        cusp,
                    ),
                    hole=True,
                ),
            ]
        if c == 'Ʊ':
            return regular('ʊ', replace(b, xh=t))
        return regular(key, replace(b, xh=t))
    if c in 'Ƙƙɓɗɠɦɧʠƥ':
        cs = strokes.hooked_ascender(c, key, b)
        if c == 'ɧ':
            cs += stem_tail(b, r, False, width=min(v, 0.34 * w))
        return cs
    if c == 'ƚ':
        return horizontal([rect(m - 0.5 * v, 0, m + 0.5 * v, t)], b, l, r, a * 0.55)
    if c == 'ƛ':
        return regular(key, b) + [bar(point(0.102), a * 0.922, point(0.692), a * 1.12, h * 0.696)]
    if c in 'Ƣƣ':
        return strokes.joined_oi(b, c == 'Ƣ')
    if c == 'Ʀ':
        return regular('R', replace(b, cap=0.758 * t)) + [
            rect(l, 0.438 * t, l + min(v, 0.338 * w), t)
        ]
    if c in 'ƭʈ':
        if c == 'ʈ':
            hor = a * 0.813
            v = min(v, 0.404 * w)
            x = l + 0.24 * w
            return [
                path(
                    (l, hor - h),
                    (l, hor),
                    (x, hor, x + 0.275 * v, hor + 0.266 * h, x + 0.367 * v, hor + 0.165 * a),
                    (x + v, hor + 0.165 * a),
                    (x + v, hor),
                    (r, hor),
                    (r, hor - h),
                    (x + v, hor - h),
                    (x + v, 0),
                    (x, 0),
                    (x, hor - h),
                )
            ] + stem_tail(b, x, width=v)
        stem = min(v, 0.522 * w)
        x = l + min(0.274 * w, w - stem - 0.19 * w)
        body = latin.small('t', replace(b, cap=a))
        return body + strokes.high_hook(b, x, stem, a, t + 10, r - x - stem)
    if c == 'Ʈ':
        return regular(key, b) + stem_tail(b, m - 0.5 * v, width=v)
    if c in 'Ʋʋ':
        high = t if c == 'Ʋ' else a
        v = min(v, 0.207 * w + 0.182 * v)
        h = min(h, 0.218 * high)
        low = -b.os
        foot = point(0.348)
        tip = point(0.615)
        inside = r - v
        turn_y = 0.701 * high
        roof = high - h
        base_y = 0.296 * high
        return [
            path(
                (l, high),
                (l + v, high),
                (l + v, base_y),
                (
                    l + v,
                    mix(base_y, low + h, 0.648),
                    mix(foot, l + v, 0.674),
                    low + h,
                    foot,
                    low + h,
                ),
                (
                    mix(foot, inside, 0.564),
                    low + h,
                    inside,
                    mix(turn_y, low + h, 0.592),
                    inside,
                    turn_y,
                ),
                (inside, mix(turn_y, roof, 0.709), mix(tip, inside, 0.742), roof, tip, roof),
                (tip, high),
                (point(0.841), high, r, high * 0.977, r, turn_y),
                (r, 0.326 * high, point(0.699), low, foot, low),
                (l + 0.105 * w, low, l, 0.084 * high, l, 0.302 * high),
            )
        ]
    if c in 'Ƴƴ':
        return strokes.hooked_y(b, c == 'Ƴ')
    if c in 'Ƹƹ':
        return flip(regular(key, b), b)
    if c in 'Ƽƽ':
        z = t if c == 'Ƽ' else a
        h = min(h, 0.181 * z)
        v = min(v, w * 0.307)
        post = point(0.171)
        m1 = point(0.431)
        n = z * 0.639
        y = z * 0.304
        return [
            path(
                (l, z - h),
                (l, z),
                (r, z),
                (r, z - h),
                (post + v, z - h),
                (post + v, n),
                (m1, n),
                (point(0.827), n, r, 0.545 * z, r, y),
                (r, z * 0.114, point(0.813), -b.os, m, -b.os),
                (point(0.315), -b.os, point(0.175), 0.014 * z, l, 0.051 * z),
                (l, 0.051 * z + h),
                (point(0.207), h, point(0.338), h - b.os, m, h - b.os),
                (point(0.729), h - b.os, r - v, 0.177 * z, r - v, y),
                (r - v, 0.439 * z, point(0.71), n - h, m1, n - h),
                (post, n - h),
                (post, z - h),
            )
        ]
    if c in 'ƿǷ':
        cap = c == 'Ƿ'
        high = t if cap else a
        low = 0 if cap else b.desc
        s = min(b.v, 0.323 * w)
        y = high * 0.695
        h = min(h, 0.173 * high + 0.092 * h)
        upper = high - h
        lower = 0.135 * high + h
        peak = mix(lower, upper, 0.687)
        inner = mix(0.655 * high, upper, 0.124)
        x = point(0.427)
        return [
            path(
                (l, low),
                (l, high),
                (l + s, high),
                (l + s, 0.921 * high),
                (l + s + 0.044 * w, high, x, high + b.os, x + 0.077 * w, high + b.os),
                (point(0.859), high + b.os, r, 0.911 * high, r, y),
                (r, 0.432 * high, x + 0.09 * w, 0.22 * high, l + s, 0.135 * high),
                (l + s, low),
            ),
            path(
                (l + s, lower),
                (point(0.534), 0.218 * high + h, r - s, mix(lower, peak, 0.595), r - s, peak),
                (
                    r - s,
                    mix(peak, upper, 0.707),
                    mix(x + 0.088 * w, r - s, 0.618),
                    upper,
                    x + 0.088 * w,
                    upper,
                ),
                (
                    mix(l + s, x + 0.088 * w, 0.294),
                    upper,
                    l + s,
                    mix(inner, upper, 0.678),
                    l + s,
                    inner,
                ),
                hole=True,
            ),
        ]
    if c in 'ǀǁǂǃ':
        # Leave some stroke growth on the confined click measures. A
        # hard limit on the ink would erase grade and weight in Black.
        if c == 'ǃ':
            v = min(v, 0.499 * w + 0.189 * v, 0.172 * t + 0.141 * v)
            d = v + 15
            return [
                path(
                    (m - 0.5 * v, t),
                    (m + 0.5 * v, t),
                    (m + 0.307 * v, 0.287 * t),
                    (m - 0.307 * v, 0.287 * t),
                ),
                rect(m - 0.5 * d, 0, m + 0.5 * d, d),
            ]
        if c == 'ǁ':
            v = min(v, 0.199 * w + 0.384 * v)
            return [rect(x - 0.5 * v, 0, x + 0.5 * v, t) for x in (point(0.251), point(0.749))]
        cs = [rect(m - v / 2, 0, m + v / 2, t)]
        if c == 'ǂ':
            h = min(h, 0.101 * t + 0.132 * h)
            cs.extend(rect(l, y - h / 2, r, y + h / 2) for y in (0.402 * t, 0.621 * t))
        return cs
    if c in 'Ǥǥ':
        hi = t if c == 'Ǥ' else a
        if c == 'Ǥ':
            return horizontal(regular(key, b), b, point(0.676), r + 0.109 * w, 0.319 * hi, 0.51)
        # Keep the cross stroke between the bowl and the descender of g.
        return horizontal(regular(key, b), b, point(0.599), r + 0.186 * w, -0.094 * a, 0.42)
    if c in 'Ȝȝ':
        high = t if c == 'Ȝ' else a
        low = -b.os if c == 'Ȝ' else b.desc
        # Yogh has a diagonal waist and an open, sweeping tail.
        z = high - low
        v = min(v, 0.312 * w)
        h = min(h, 0.181 * z)
        y = low + 0.322 * z
        u = point(0.464)
        j = low + 0.513 * z
        tip = point(0.105)
        notch = point(0.65)
        elbow = r - v - 0.066 * w
        turn_y = high - 0.218 * z - 0.249 * h
        mid_y = j - 0.058 * z + 0.835 * h
        return [
            path(
                (l, high - 0.112 * z),
                (point(0.16), high - 0.053 * z, point(0.349), high, u, high),
                (
                    point(0.819),
                    high,
                    r - 0.066 * w,
                    high - 0.08 * z,
                    r - 0.066 * w,
                    high - 0.217 * z,
                ),
                (r - 0.066 * w, high - 0.331 * z, point(0.76), j + 0.128 * z, notch, j + 0.071 * z),
                (point(0.934), j + 0.032 * z, r, y + 0.112 * z, r, y),
                (r, low + 0.137 * z, point(0.575), low + 0.055 * z, tip, low),
                (tip, low + h),
                (point(0.563), low + h + 0.039 * z, r - v, mix(y, low + h, 0.613), r - v, y),
                (r - v, mix(y, j, 0.454), point(0.659), j, point(0.514), j - 0.022 * z),
                (point(0.31), j - 0.058 * z),
                (point(0.31), mid_y),
                (
                    mix(point(0.31), elbow, 0.479 + 0.049 * b.dark),
                    mix(mid_y, turn_y, 0.572 - 0.132 * b.dark),
                    elbow,
                    mix(turn_y, mid_y, 0.447),
                    elbow,
                    turn_y,
                ),
                (elbow, mix(high - h, turn_y, 0.458), mix(u, elbow, 0.642), high - h, u, high - h),
                (
                    point(0.357),
                    high - h,
                    point(0.266),
                    high - h - 0.014 * z,
                    point(0.038),
                    high - h - 0.11 * z,
                ),
            )
        ]
    if c == 'Ƞ':
        return latin.arch(replace(b, xh=t), down=b.desc)
    if c in 'Ȥȥʐ':
        d = min(v, 0.324 * w)
        return regular(key, b) + (
            stem_tail(b, r, False, width=d) if c != 'ʐ' else stem_tail(b, r - d, width=d)
        )
    if c in 'ⱾⱿ':
        start = point(0.379 if c == 'Ȿ' else 0.264)
        anchor = 0.53 * h - b.os + 0.011 * t if c == 'Ȿ' else 0.584 * h
        end = point(0.872)
        v = min(v * 0.841, 0.237 * w)
        h = min(h * 0.917, 92)
        d = b.desc
        return regular(key, b) + [
            path(
                (start - v * 0.5, anchor),
                (start - v * 0.5, -0.153 * t, mix(start, end, 0.426), d, end, d),
                (r, d + 0.026 * t),
                (r, d + 0.026 * t + h),
                (end, d + h),
                (
                    mix(end, start + v * 0.48, 0.627),
                    d + h,
                    start + v * 0.48,
                    -0.093 * t,
                    start + v * 0.48,
                    anchor,
                ),
            )
        ]
    if c in 'ȺⱥȾⱦɆɇȻȼ':
        return diagonal(c, key, b)
    if c in 'ȽɃɄɈɉɌɍɎɏᴃᵻᵽᵾᵿ':
        high = t if key.isupper() else a
        y = 0.422 * high
        x0, x1 = l - 57, r + 41
        if c == 'ᴃ':
            return horizontal(regular(key, b), b, l - 48, r + 41, 0.513 * high, 0.675)
        if c in 'ɃɌ':
            x1 = point(0.418 if c != 'Ɍ' else 0.442)
            y = 0.252 * high if c != 'Ɍ' else 0.273 * high
        if c in 'Ɏɏ':
            y = 0.826 * high if c == 'Ɏ' else 0.754 * high
            b = replace(b, v=min(v, 0.203 * w + 0.153 * v, 0.173 * high + 0.143 * v))
            x0, x1 = l, r
        if c == 'Ƚ':
            x1 = point(0.721)
        if c == 'Ɉ':
            x0, x1 = point(0.319), r + 91
            y = 0.558 * high
        if c == 'ɉ':
            # Align the arms with the j stem, clear of its left underhang.
            x0, x1 = 0.124 * b.w, 0.928 * b.w
            y = 0.481 * a
        if c == 'ɍ':
            x0, x1 = l - 49, point(0.63)
        if c == 'ᵽ':
            body = replace(b, h=min(h, 0.208 * a))
            return horizontal(regular(key, body), b, l - 48, r + 39, 0.5 * a, 0.615)
        if c == 'ᵿ':
            x0 = max(x0, 8)
        if c == 'ᵻ':
            q = replace(b, variant='serif')
            return horizontal(regular(key, q), b, l, r, 0.49 * high, 0.738)
        return horizontal(
            regular(key, b), b, x0, x1, y, 0.477 if c in 'ɃɌ' else 0.625 if c == 'Ɏ' else 0.827
        )
    if c in 'Ɂɂ':
        return regular(key, replace(b, cap=t if c == 'Ɂ' else a))
    if c in 'Ɋɋɖ':
        stem = min(v, 0.341 * w)
        if c == 'Ɋ':
            # Run the post into the hook in one contour. At the lower
            # right of the round, two separately rounded italic edges
            # can otherwise enclose a sliver of white at the join.
            return regular(key, b) + stem_tail(b, r - stem, width=stem, top=t)
        hook = stem_tail(b, r - stem, width=stem)
        return latin.bowl_and_stem(b, c == 'ɖ', False, True) + hook
    if c == 'ɭ':
        return stem_tail(b, m - 0.5 * v, width=v) + [rect(m - 0.5 * v, 0, m + 0.5 * v, t)]
    if c == 'ɰ':
        return turn(latin.arch(replace(b, cap=a - b.desc), count=2, tall=True), b, a)
    if c in 'ɱɲɳ':
        stem = min(0.957 * v, 0.233 * w) if c == 'ɱ' else min(v, 0.34 * w)
        x = l + stem if c == 'ɲ' else r if c == 'ɱ' else r - stem
        return regular(key, b) + stem_tail(b, x, c == 'ɳ', width=stem)
    if c == 'ɷ':
        return strokes.closed_omega(b)
    if c in 'ɺɻɼɽ':
        src = replace(b, cap=a)
        stem = min(v, 0.506 * w)
        cs = regular('r', src)
        if c in 'ɺɻ':
            cs = turn(cs, b, a)
            if c == 'ɺ':
                return cs + [rect(r - stem, 0.691 * a, r, t)]
            stem *= 0.943
            return cs + stem_tail(b, r - stem, width=stem)
        if c == 'ɼ':
            return cs + [rect(l, b.desc, l + min(v, 0.506 * w), a * 0.415)]
        return cs + stem_tail(b, l, width=stem)
    if c in 'ɾɿ':
        v = min(v, 0.46 * w)
        h = min(h, 0.266 * a)
        y = 0.684 * a
        low = 0 if c == 'ɾ' else b.desc
        cs = [
            path(
                (l, low),
                (l, y),
                (l, 0.883 * a, point(0.201), a, point(0.852), a),
                (r, a),
                (r, a - h),
                (point(0.844), a - h),
                (l + v + 0.061 * w, a - h, l + v, 0.802 * a, l + v, y),
                (l + v, low),
            )
        ]
        return cs if c == 'ɾ' else flip(cs, b)
    if c == 'ʖ':
        return transform(regular('ʔ', b), yy=-1, y=t)
    if c == 'ʗ':
        return transform(regular(key, replace(b, cap=t - b.desc)), y=b.desc)
    if c == 'ʚ':
        # The closed epsilon has one continuous white turning around
        # the end of the bar. Pinch the left join, open the return.
        t = a + b.os
        y = -b.os
        z = 0.493 * a
        v = min(0.976 * v, 0.237 * w)
        h = min(0.95 * h, 0.177 * a)
        xo = point(0.506)
        xi = point(0.469)
        inner = l + v
        x = point(0.621)
        return [
            path(
                (xo, t),
                (point(0.81), t, r, 0.83 * a, r, 0.51 * a),
                (r, 0.176 * a, point(0.864), y, xo, y),
                (point(0.119), y, l, 0.119 * a, l, 0.267 * a),
                (l, 0.37 * a, point(0.071), z - 0.058 * a, point(0.193), z),
                (point(0.086), z + 0.033 * a, point(0.022), 0.58 * a, point(0.022), 0.735 * a),
                (point(0.022), 0.896 * a, point(0.213), t, xo, t),
            ),
            path(
                (xo, t - h),
                (
                    mix(xo, inner, 0.654),
                    t - h,
                    inner + 0.023 * w,
                    0.787 * a,
                    inner + 0.023 * w,
                    0.729 * a,
                ),
                (
                    inner + 0.023 * w,
                    mix(0.729 * a, z + 0.44 * h, 0.697),
                    mix(inner, xi, 0.426),
                    z + 0.44 * h,
                    xi,
                    z + 0.44 * h,
                ),
                (x, z + 0.44 * h),
                (x, z - 0.425 * h),
                (xi, z - 0.425 * h),
                (mix(xi, inner, 0.63), z - 0.425 * h, inner, 0.345 * a, inner, 0.282 * a),
                (inner, mix(0.282 * a, y + h, 0.629), mix(xo, inner, 0.622), y + h, xo, y + h),
                (mix(xo, r - v, 0.686), y + h, r - v, 0.283 * a, r - v, 0.506 * a),
                (r - v, 0.707 * a, mix(xo, r - v, 0.587), t - h, xo, t - h),
                hole=True,
            ),
        ]
    if c in 'ʡʢ':
        return horizontal(regular(key, b), b, point(0.055), point(0.938), t * 0.218, 0.851)
    if c in 'ⱧⱨⱩⱪⱫⱬ':
        foot = min(v * 0.811, 0.237 * w)
        return regular(key, b) + [
            rect(r - 0.609 * foot, 0.539 * b.desc, r + 0.391 * foot, min(h, 83))
        ]
    if c in 'Ⱶⱶ':
        high = t if c == 'Ⱶ' else a
        return horizontal([rect(l, 0, l + v, high)], b, l, r, 0.49 * high, 0.921)
    if c == 'ⱺ':
        v = min(v, 0.262 * w)
        h = min(h, 0.2 * a)
        d = min(0.292 * w, 0.281 * a)
        s = min(0.218 * d, 0.733 * v)
        y = h - b.os - 0.316 * s
        return ring(l, -b.os, r, a + b.os, v, h, 0.571) + ring(
            m - d / 2, y, m + d / 2, y + d, s, s, 0.567
        )
    if c in 'ⱭⱰ':
        cs = regular(key, replace(b, xh=t))
        return cs if c == 'Ɑ' else turn(cs, b, t)
    if c == 'Ɱ':
        stem = min(0.91 * v, 0.209 * w)
        return regular(key, b) + stem_tail(b, r, False, width=stem)
    if c in 'ⱯꞱᴚⱻ':
        return turn(regular(key, b), b, t)
    if c == 'Ɥ':
        z = 0.465 * t
        return [
            path(
                (l, z),
                (l, t),
                (l + v, t),
                (l + v, z + h),
                (r - v, z + h),
                (r - v, t),
                (r, t),
                (r, 0),
                (r - v, 0),
                (r - v, z),
            )
        ]
    if c == 'Ɡ':
        return latin.bowl_and_stem(replace(b, xh=t), right=True, loop=True)
    if c == 'Ɪ':
        return regular(key, replace(b, variant='serif'))
    if c in 'Ꭓꭓ':
        return strokes.latin_chi(b, c == 'Ꭓ')
    if c in 'Ꞵꞵ':
        return regular(key, replace(b, cap=t, xh=0.72 * t, desc=0) if c == 'Ꞵ' else b)
    if c == 'ꟷ':
        if b.variant == 'serif':
            z = 0.372 * a + 0.5 * h
            p = min(0.912 * v, 0.223 * w)
            d = 0.205 * a
            return [
                path(
                    (l, z - d),
                    (l, z + d),
                    (l + p, z + d),
                    (l + p, z + 0.5 * h),
                    (r - p, z + 0.5 * h),
                    (r - p, z + d),
                    (r, z + d),
                    (r, z - d),
                    (r - p, z - d),
                    (r - p, z - 0.5 * h),
                    (l + p, z - 0.5 * h),
                    (l + p, z - d),
                )
            ]
        return [rect(l, a * 0.372, r, a * 0.372 + h)]
    if c in 'ꟻꟼᴐᴎᴙ':
        return flip(regular(key, b), b)
    if c in 'ꟽᴂᴉᴔᴈ':
        return turn(regular(key, b), b, t if key.isupper() else a)
    if c in 'ᴑᴒᴓᴟᴝᴞ':
        return sideways(c, key, b)
    if c in 'ᴖᴗ':
        return strokes.half_o(b, c == 'ᴖ')
    return regular(key, b)


def sideways(c, key, b):
    # The advance is held to a common measure with extra room for U+1D1E.
    l, r, w, t, v, h = b.l, b.r, b.span, b.xh, b.v, b.h
    body = replace(b, xh=w, l=0, r=0.86 * t, v=min(v, 0.301 * t), h=min(h, 0.261 * w))
    if c == 'ᴟ':
        body = replace(body, r=t, xh=w)
    cs = regular(key, body)
    bottom = 0.081 * t
    if c in 'ᴝᴞ':
        result = transform(cs, xx=0, yy=0, xy=-1, yx=1, x=r, y=bottom)
        if c == 'ᴞ':
            d = min(v + 13, 128, l - 60)
            result += [
                rect(l - 49 - d, y - d / 2, l - 49, y + d / 2) for y in (0.352 * t, 0.68 * t)
            ]
        return result
    return transform(cs, xx=0, yy=0, xy=1, yx=-1, x=l, y=0.926 * t)


def diagonal(c, key, b):
    l, t, h, v, w = b.l, b.cap, b.h, b.v, b.span
    hi = t if key.isupper() else b.xh
    # The pitch varies independently of the edge slopes of A, C, E and T.
    # A crossing should meet a line cleanly at each end of the bar.
    if c == 'Ⱥ':
        b = replace(b, v=min(v, w * 0.224), h=min(b.h, t * 0.144))
    if c == 'Ⱦ':
        b = replace(b, v=min(v, w * 0.166 + 0.219 * v), h=min(h, t * 0.138 + 0.207 * h))
    if c == 'ɇ':
        b = replace(b, v=min(v, w * 0.248), h=min(h, hi * 0.169))
    if c == 'ⱥ':
        b = replace(b, v=min(v, w * 0.235), h=min(b.h, hi * 0.158))
    xy = {
        'Ⱥ': (0.38, -0.074, 0.701, 1.07),
        'ⱥ': (0.196, -0.063, 0.758, 1.093),
        'Ȼ': (0.262, -0.06, 0.742, 1.078),
        'ȼ': (0.249, -0.096, 0.76, 1.117),
        'Ⱦ': (0.321, -0.101, 0.937, 1.091),
        'ⱦ': (0.039, -0.093, 0.926, 1.266),
        'Ɇ': (0.438, -0.059, 0.827, 1.065),
        'ɇ': (0.229, -0.081, 0.703, 1.108),
    }
    x, y, a, d = xy[c]
    thickness = min(v * 0.64, 0.141 * w, hi * 0.105)
    if c == 'ɇ':
        thickness = min(thickness, 0.08 * hi)
    if c in 'Ⱥⱥ':
        thickness = min(thickness, 0.068 * w)
    if c == 'ⱦ':
        # The slash crosses the centre of the transverse stroke, leaving
        # neither a pinhole nor an extra fleck below the bar.
        vv = min(v, 0.522 * w)
        mid = l + min(0.274 * w, w - vv - 0.19 * w) + 0.5 * vv
        cross = hi - 0.455 * h
        y = -0.236 * hi
        d = 1.328 * hi
        slope = min(0.689 * w / hi, (mid - 0.51 * thickness - 8) / (cross - y))
        return regular(key, b) + [
            bar(mid + (y - cross) * slope, y, mid + (d - cross) * slope, d, thickness)
        ]
    # The crossed A already uses a limited horizontal to separate its two eyes.
    body = latin.triangle(b, hi) if c == 'Ⱥ' else regular(key, b)
    return body + [bar(l + w * x, hi * y, l + w * a, hi * d, thickness)]


def draw(
    c, master, level=0, italic=False, smallcaps=False, dotless=False, serif=False, *, modifier=False
):
    key = SHAPES[c]
    mini = smallcaps or c in MINI
    variant = 'serif' if c in 'ᵻꞮ' else 'dotless' if dotless else ''
    b = box(key, 'smallcaps' if mini else 'text', master, level, variant, italic)
    if c == 'ᴂ' and modifier:
        # The raised æ is already small before a math engine scales it.
        # Let both eyes gain room as the smaller cuts gain weight.
        small = box(key, 'text', master, 2, variant, italic)
        gain = (0, 5, 9)[level]
        b = replace(
            small,
            w=small.w + 9 * gain,
            l=small.l + gain,
            r=small.r + 8 * gain,
            v=small.v + gain,
            h=small.h + 0.76 * gain,
            xh=small.xh + 1.8 * gain,
        )
    left, right = 0, 0
    if c in 'ⱭⱰʗ':
        b = box(
            'c' if c == 'ʗ' else 'O',
            'smallcaps' if mini else 'text',
            master,
            level,
            variant,
            italic,
        )
    if c in 'ƁƊƤ':
        left = 149
    if c == 'Ƭ':
        left = 147
    if c in 'ƑƝɲ':
        left = 71
    if c in 'Ƴƴɗɠʠ':
        right = 115
    if c in 'Ƈƈʛ':
        right = 71
    if c == 'Ɠ':
        right = 38
    if c in 'ɖɳɊɋ':
        right = 69
    if c in 'ǀǁǂǃ':
        b = replace(b, l=34, r=b.w - 34)
        if c in 'ǁǂ':
            extra = 187 if master[1] == 100 else 162
            b = replace(b, r=b.r + extra, w=b.w + extra, v=b.v * (1 if master[1] == 100 else 0.938))
    if c in 'Ƣƣ':
        b = replace(b, w=b.w * 1.45, r=b.r + b.w * 0.45)
    if c == 'ƀ':
        left = 43
    if c in 'ƚɄʡʢᵾᵿ':
        left = 42
        right = 39
    if c in 'ȽɃɌɍᴃᴌᵽ':
        left = 46
    if c in 'ɈɉǤǥᴃᵽ':
        right = 62
    if c == 'ɉ':
        left = 36
    if c in 'ɾɿ':
        b = replace(b, r=b.r - 57, w=b.w - 35)
    if c == 'ⱦ':
        left = 172
        right = 35
    if c in 'Ʉⱥ':
        right += 29
    if c in 'ɺɻɿƋƌꟻꟼᴙᴚⱻⱰ':
        b = replace(b, l=b.w - b.r, r=b.w - b.l)
    if c in 'ɻʐ':
        right += 105
    if c == 'ʈ':
        right = 31
    if c == 'ɭ':
        right = 146
    if c == 'Ɩ':
        b = replace(b, r=b.r + 87, w=b.w + 87)
    if c == 'ꟷ':
        b = replace(box('o', 'text', master, level), variant='serif' if serif else '')
    if c in 'ᴑᴒᴓᴟᴝᴞ':
        b = box('o', 'text', master, level)
        b = replace(b, r=b.r + 91, w=b.w + 91)
        if c == 'ᴞ':
            left = 179
        if c == 'ᴓ':
            left = right = 52
    if c in 'ⱧⱨⱩⱪⱫⱬ':
        right = 57
    b = reserve(b, left, right)
    cs = latin_diacritic(c, key, b)
    if italic:
        slant = tan(radians(12))
        cs = transform(cs, xy=slant, x=-slant * (192 if mini else 236))
    return Glyph(c, round(b.w), cs)
