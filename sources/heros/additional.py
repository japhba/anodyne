"""Transcription alphabet from Latin Extended E and G.

The blackletter forms are cut in the same hand as their mathematical
counterparts. The smaller compound vowels have their own junctions, the
long-leg forms share a baseline, and a loop or hook is drawn at the end of
the stroke rather than fitted to the full character bounds.
"""

from __future__ import annotations

from dataclasses import replace
from math import acos, atan2, cos, hypot, pi, radians, sin, tan

from drawing import Glyph, bar, mix, oval, path, rect, ring, transform
from extended import regular, reserve, turn, flip, horizontal, tee_hook
from proportions import box
import accents
import blackletter
import extensions
import latin


FORMS = {
    'ꬰ': 'ɑ',
    'ꬱ': 'æ',
    'ꬲ': 'e',
    'ꬳ': 'e',
    'ꬴ': 'e',
    'ꬵ': 'f',
    'ꬶ': 'g',
    'ꬷ': 'ł',
    'ꬸ': 'ł',
    'ꬹ': 'ł',
    'ꬺ': 'm',
    'ꬻ': 'n',
    'ꬼ': 'ŋ',
    'ꬽ': 'o',
    'ꬾ': 'o',
    'ꬿ': 'c',
    'ꭀ': 'œ',
    'ꭁ': 'œ',
    'ꭂ': 'œ',
    'ꭃ': 'œ',
    'ꭄ': 'œ',
    'ꭅ': 'u',
    'ꭆ': 'R',
    'ꭇ': 'r',
    'ꭈ': 'n',
    'ꭉ': 'r',
    'ꭊ': 'n',
    'ꭋ': 'r',
    'ꭌ': 'n',
    'ꭍ': 'ʃ',
    'ꭎ': 'u',
    'ꭏ': 'u',
    'ꭐ': 'm',
    'ꭑ': 'm',
    'ꭒ': 'u',
    'ꭔ': 'χ',
    'ꭕ': 'χ',
    'ꭖ': 'x',
    'ꭗ': 'x',
    'ꭘ': 'x',
    'ꭙ': 'x',
    'ꭚ': 'y',
    'ꭠ': 'œ',
    'ꭡ': 'œ',
    'ꭢ': 'œ',
    'ꭣ': 'œ',
    'ꭤ': 'ɑ',
    'ꭦ': 'd',
    'ꭧ': 't',
    'ꭨ': 'ɹ',
    '𝼀': 'ŋ',
    '𝼁': 'ɡ',
    '𝼂': 'G',
    '𝼃': 'k',
    '𝼄': 'L',
    '𝼅': 'l',
    '𝼆': 'y',
    '𝼇': 'ŋ',
    '𝼈': 'ɹ',
    '𝼉': 't',
    '𝼊': 'I',
    '𝼋': 'ʃ',
    '𝼌': 'ʃ',
    '𝼍': 't',
    '𝼎': 'ʔ',
    '𝼏': 'C',
    '𝼐': 'K',
    '𝼑': 'l',
    '𝼒': 'd',
    '𝼓': 'ł',
    '𝼔': 'n',
    '𝼕': 'ɹ',
    '𝼖': 'r',
    '𝼗': 't',
    '𝼘': 'ʒ',
    '𝼙': 'd',
    '𝼚': 'i',
    '𝼛': 'o',
    '𝼜': 't',
    '𝼝': 'c',
    '𝼞': 's',
}
CHARS = ''.join(FORMS)


def press(c, master, level, b):
    # The e and o receive a little more height to sit with surrounding
    # Latin. Keep the cuts, entry and exit angles of the Fraktur letters.
    ink = blackletter.draw(FORMS[c], 'fraktur', master, level)
    l, d, r, t = ink.bounds()
    sy = (b.xh + 2 * b.os) / (t - d)
    cs = transform(ink.contours, yy=sy, y=-b.os - d * sy)
    if c == 'ꬾ':
        w = r - l
        v = min(0.621 * b.v, 0.103 * w)
        cs += [bar(l + 0.159 * w, -0.076 * b.xh, l + 0.818 * w, 1.093 * b.xh, v)]
    return ink.width, cs


def crossed_loop(b, end, stem, tail='short'):
    """Small, crossed descender of the series g, m, n, eng, r and rr."""
    h = min(0.782 * b.h, 69)
    v = min(stem * 0.842, 97)
    bottom = b.desc * 0.871
    top = 0.096 * b.xh
    a = end - stem
    x = end - 0.5 * stem
    w = 198 + 0.468 * stem
    l = x - w * 0.81
    r = x + w * 0.391
    if tail == 'short':
        l = a - (102 + 0.178 * stem)
    if tail == 'short-m':
        l = a - 0.167 * b.span
        tail = 'short'
    if tail == 'eng':
        bottom = b.desc - 11
        top = -0.023 * b.xh
    elif tail == 'g':
        top = -0.112 * b.xh
        bottom = b.desc - 38
        w = 0.761 * b.span
        l = b.l + 0.07 * b.span
        r = b.r + 0.056 * b.span
    y = 0.475 * (top + bottom)
    m = mix(l, a, 0.524)
    thickness = min(v, (a - l) * 0.405)
    k = 0.647
    if tail == 'short':
        return [
            path(
                (a, top),
                (end, top),
                (end, y),
                (end, mix(y, bottom, k), mix(m, end, k), bottom, m, bottom),
                (mix(m, l, k), bottom, l, mix(y, bottom, k), l, y),
                (l, mix(y, top, k), mix(m, l, k), top, m, top),
                (r, top),
                (r, top - h),
                (m, top - h),
                (
                    mix(m, l + thickness, k),
                    top - h,
                    l + thickness,
                    mix(y, top - h, k),
                    l + thickness,
                    y,
                ),
                (
                    l + thickness,
                    mix(y, bottom + h, k),
                    mix(m, l + thickness, k),
                    bottom + h,
                    m,
                    bottom + h,
                ),
                (mix(m, a, k), bottom + h, a, mix(y, bottom + h, k), a, y),
            )
        ]
    # A descending exit beyond the right edge of the crossing.
    return [
        path(
            (a, 23),
            (end, 23),
            (end, y),
            (end, mix(y, bottom, k), mix(m, end, k), bottom, m, bottom),
            (mix(m, l, k), bottom, l, mix(y, bottom, k), l, y),
            (l, mix(y, top, k), mix(m, l, k), top, m, top),
            (mix(m, r, 0.643), top, r, mix(top, y, 0.532), r, bottom + 0.188 * h),
            (r - 0.826 * v, bottom - 0.13 * h),
            (r - 0.831 * v, mix(top - h, bottom, 0.338), mix(m, r - v, 0.593), top - h, m, top - h),
            (
                mix(m, l + thickness, k),
                top - h,
                l + thickness,
                mix(y, top - h, k),
                l + thickness,
                y,
            ),
            (
                l + thickness,
                mix(y, bottom + h, k),
                mix(m, l + thickness, k),
                bottom + h,
                m,
                bottom + h,
            ),
            (mix(m, a, k), bottom + h, a, mix(y, bottom + h, k), a, y),
        )
    ]


def script_g(b):
    # Shift the full oval in from the descender. The crossed exit must
    # clear the underside of the bowl at positive grade.
    v = min(b.v, 0.288 * b.span)
    b = replace(b, v=v, h=min(b.h, 0.214 * b.xh))
    return regular('ɑ', b) + crossed_loop(b, b.r, v, 'g')


def hooked_l(c, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.cap, b.v, b.h, b.mid
    v = min(v, 0.431 * w + 0.106 * v)
    z = 0.489 * t
    cs = [rect(m - 0.5 * v, 0, m + 0.5 * v, t)]
    if c == 'ꬹ':
        width = w + 0.051 * t
        height = 0.391 * t
        return cs + ring(
            m - 0.5 * width,
            z - 0.5 * height,
            m + 0.5 * width,
            z + 0.5 * height,
            min(v * 0.789, 0.177 * width),
            min(0.821 * h, 0.283 * height),
        )
    if c == 'ꬸ':
        height = 98 + 0.288 * h
        width = w + 64
        d = min(v * 0.69, 0.394 * height)
        return cs + sum(
            (
                transform(accents.wave(width, height, d), x=m, y=y)
                for y in (z + 0.083 * t, z - 0.083 * t - height)
            ),
            [],
        )
    # The lazy S has vertical terminals and a flat centre.
    width = w + 99
    l = m - width * 0.5
    r = m + width * 0.5
    z = 0.496 * t
    d = 0.217 * t
    h = min(0.781 * h, 0.643 * d)
    p = l + 0.094 * width
    q = l + 0.351 * width
    x = r - 0.329 * width
    a = min(v * 0.794, 0.215 * width)
    cs.append(
        path(
            (p, z - d),
            (l - 0.103 * a, z - 0.681 * d, l - 0.12 * a, z + 0.5 * h, q, z + 0.5 * h),
            (x, z + 0.5 * h),
            (r - 0.875 * a, z + 0.5 * h, r - 0.67 * a, z + 0.803 * d, r - a - 0.051 * width, z + d),
            (r - 0.078 * width, z + 1.141 * d),
            (r + 0.176 * a, z + 0.812 * d, r + 0.091 * a, z - 0.468 * h, x, z - 0.468 * h),
            (q, z - 0.468 * h),
            (
                l + 0.913 * a,
                z - 0.468 * h,
                l + 0.68 * a,
                z - 0.612 * d,
                p + 0.852 * a,
                z - d + 0.146 * h,
            ),
        )
    )
    return cs


def inverted_alpha(b):
    # The bowl of a sans serif alpha is almost vertically symmetrical.
    # A rising ear at the head identifies the inverted form. It becomes
    # a returning foot in the barred alpha.
    l, r, w, t = b.l, b.r, b.span, b.xh
    v = min(b.v, 0.341 * w)
    thick = min(b.thick, 0.354 * w)
    h = min(b.h, 0.233 * t)
    low, high = -b.os, t + b.os
    y = 0.5 * t
    x = l + 0.465 * w
    k = 0.608
    join = 0.273 - 0.061 * b.dark
    hi, lo = high - (high - low) * join, low + (high - low) * join
    stem = r - v
    post = r - 0.942 * v
    gap = post - x
    end = r + 0.187 * w
    crown = r + 0.116 * w
    top = t + 0.54 * b.os
    inner = top - 0.88 * h
    z = min(hi, inner - 0.033 * t)
    outer = path(
        (r, z),
        (r, 0),
        (post, 0),
        (post, lo),
        (post - 0.236 * gap, mix(lo, low, 0.64), x + 0.573 * gap, low, x, low),
        (mix(x, l, k), low, l, mix(y, low, k), l, y),
        (l, mix(y, high, k), mix(x, l, k), high, x, high),
        (x + 0.552 * gap, high, stem - 0.188 * gap, mix(hi, high, 0.73), stem, hi),
        (stem, mix(hi, top, 0.728), mix(crown, stem, 0.679), top, crown, top),
        (end, top - 0.009 * t),
        (end, inner - 0.013 * t),
        (crown, inner),
        (mix(crown, r, 0.563), inner, r, mix(z, inner, 0.645), r, z),
    )
    return [outer, oval(l + thick, low + h, stem, high - h, 0.601, hole=True)]


def first(c, b):
    if c == 'ꬰ':
        b = reserve(b, 52, 121)
    if c == 'ꬳ':
        b = reserve(b, 53, 53)
    if c == 'ꬴ':
        b = reserve(b, 298, 0)
    if c in 'ꬷꬸꬹ':
        b = reserve(b, 127, 127)
    if c in 'ꬺꬻꬼ':
        b = reserve(b, 0, 85)
    if c == 'ꬿ':
        b = reserve(b, 31, 42)
    l, r, w, m, t, v, h = b.l, b.r, b.span, b.mid, b.xh, b.v, b.h
    if c == 'ꬰ':
        cs = transform(inverted_alpha(b), yy=-1, y=t)
        return b, horizontal(cs, b, l - 0.092 * w, r + 0.15 * w, 0.494 * t, 0.848)
    if c == 'ꬱ':
        cs = extensions.ligated_e(b, True)
        return b, cs[:2] + transform(cs[2:], yy=-1, y=t)
    if c == 'ꬳ':
        # Two parallel strokes and an explicit horizontal slit between.
        h = min(0.762 * h, 0.121 * t)
        v = min(v, 0.303 * w)
        q = replace(b, v=v, h=h)
        cs = regular('e', q)
        z = 0.328 * t
        # The second line sits in the opening, clear of the terminal.
        cs[0] = path(
            (r, 0.521 * t - 0.435 * h),
            (r, 0.516 * t),
            (r, 0.846 * t, m + 0.273 * w, t + b.os, m, t + b.os),
            (m - 0.302 * w, t + b.os, l, 0.804 * t, l, 0.492 * t),
            (l, 0.179 * t, m - 0.288 * w, -b.os, m, -b.os),
            (m + 0.273 * w, -b.os, r - 0.107 * w, 0.028 * t, r - 0.044 * w, 0.202 * t),
            (r - 0.044 * w - v, 0.202 * t),
            (r - v - 0.076 * w, 0.131 * t, m + 0.149 * w, h - b.os, m, h - b.os),
            (m - 0.188 * w, h - b.os, l + v, 0.212 * t, l + v, 0.521 * t - 0.435 * h),
        )
        return b, cs + [rect(l - 0.103 * w, z - 0.5 * h, r + 0.103 * w, z + 0.5 * h)]
    if c == 'ꬴ':
        # The swash joins the crossbar at the height of the eye.
        z = 0.521 * t
        q = l - 0.448 * w
        x = l - 0.213 * w
        y = 0.316 * t
        d = 0.144 * t
        v = min(0.853 * v, 0.141 * w)
        h = min(0.877 * h, 0.117 * t)
        k = 0.63
        return b, regular('e', b) + [
            path(
                (l + 0.071 * w, z + 0.484 * h),
                (x, z + 0.484 * h),
                (mix(x, q, k), z + 0.484 * h, q, mix(y, z + 0.484 * h, k), q, y),
                (q, mix(y, d, k), mix(x, q, k), d, x, d),
                (l - 0.103 * w, d),
                (l - 0.103 * w, d + h),
                (x, d + h),
                (mix(x, q + v, k), d + h, q + v, mix(y, d + h, k), q + v, y),
                (
                    q + v,
                    mix(y, z - 0.482 * h, k),
                    mix(x, q + v, k),
                    z - 0.482 * h,
                    x,
                    z - 0.482 * h,
                ),
                (l + 0.071 * w, z - 0.482 * h),
            )
        ]
    if c == 'ꬵ':
        # A longer foot and the low, short crossbar distinguish lenis f.
        x = l + 0.253 * w
        v = min(v, 0.499 * w)
        y = b.cap - 0.223 * t
        high = b.cap + b.os * 0.37
        z = 0.834 * t
        thick = min(h, 0.173 * t)
        p = r - 0.146 * w
        return b, [
            path(
                (x, -0.137 * t),
                (x, y),
                (x, mix(y, high, 0.694), mix(p, x, 0.654), high, p, high),
                (r, high),
                (r, high - thick),
                (p, high - thick),
                (mix(p, x + v, 0.654), high - thick, x + v, mix(y, high - thick, 0.657), x + v, y),
                (x + v, -0.137 * t),
            ),
            rect(l, z - 0.864 * h, r - 0.112 * w, z),
        ]
    if c == 'ꬶ':
        return b, script_g(b)
    if c in 'ꬷꬸꬹ':
        return b, hooked_l(c, b)
    if c in 'ꬺꬻꬼ':
        count = 2 if c == 'ꬺ' else 1
        stem = min(v * (0.957 if count == 2 else 1), w * (0.233 if count == 2 else 0.34))
        cs = latin.arch(b, count)
        return b, cs + crossed_loop(b, r, stem, {'ꬼ': 'eng', 'ꬺ': 'short-m'}.get(c, 'short'))
    if c == 'ꬿ':
        v = min(0.676 * v, 0.112 * w)
        return b, flip(regular('c', b), b) + [
            bar(l + 0.092 * w, -0.061 * t, r - 0.136 * w, 1.081 * t, v)
        ]
    raise ValueError(c)


def draw(c, master, level=0, italic=False, variant=''):
    mini = c in 'ꭆ𝼂𝼄𝼐'
    b = box(FORMS[c], 'smallcaps' if mini else 'text', master, level, '', italic)
    if c in 'ꬲꬽꬾ':
        width, cs = press(c, master, level, b)
    elif c < 'ꭀ':
        b, cs = first(c, b)
        width = b.w
    elif c < 'ꭥ':
        b, cs = vowel_or_consonant(c, b)
        width = b.w
    else:
        from additional_transcription import transcription

        width, cs = transcription(c, b, master, level, italic, variant)
    if italic:
        slant = tan(radians(12))
        cs = transform(cs, xy=slant, x=-slant * (192 if mini else 236))
    return Glyph(c, round(width), cs)


def double_vowels(c, b):
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    top = t + b.os
    d = -b.os
    v = min(b.v, 0.166 * w)
    h = min(b.h, 0.204 * t)
    b = replace(b, v=v, h=h)
    if c == 'ꭀ':
        return transform(regular('œ', b), yy=-1, y=t)
    if c in 'ꭁꭂ':
        cs = turn(regular('œ', b), b, t)
        if c == 'ꭁ':
            cs += [
                bar(m + 0.015 * w, -0.08 * t, r - 0.044 * w, t * 1.082, min(0.68 * v, 0.093 * t))
            ]
        else:
            height = t - 0.521 * t
            cs += [rect(m - 0.061 * w, height - 0.475 * h, r - 0.377 * v, height + 0.416 * h)]
        return cs
    if c in 'ꭃꭄ':
        # The upper lip of open o turns back just before the right oval.
        a = m - 0.5 * v
        p = l + 0.273 * w
        y = 0.499 * t
        z = l + 0.391 * w
        q = l + 0.373 * w
        cs = ring(a, d, r, top, v, h, 0.604, 0.624)
        # Intersect the actual outside of the right-hand oval. End a
        # fraction into the pen so integer rounding cannot open a crack.
        from fontTools.misc.bezierTools import cubicPointAtT

        x0 = 0.5 * (a + r)
        curve = ((x0, d), (mix(x0, a, 0.604), d), (a, mix(0.5 * t, d, 0.604)), (a, 0.5 * t))
        x, y1 = cubicPointAtT(*curve, 0.433)
        x2, y2 = cubicPointAtT(*curve, 0.433 + 0.316 * h / (0.204 * t))
        x += 0.24 * v
        x2 += 0.24 * v
        cs += [
            path(
                (z, top - 0.026 * t),
                (mix(z, p, 0.393), top - 0.01 * t, mix(z, p, 0.769), top, p, top),
                (mix(p, l, 0.637), top, l, mix(y, top, 0.657), l, y),
                (l, mix(y, d, 0.614), mix(p, l, 0.587), d, p, d),
                (mix(p, x, 0.667), d, x - 0.061 * w, y1 - 0.044 * t, x, y1),
                (x2, y2),
                (mix(p, x2, 0.698), y2 - 0.045 * t, mix(p, x2, 0.386), d + h, p, d + h),
                (mix(p, l + v, 0.62), d + h, l + v, mix(y, d + h, 0.631), l + v, y),
                (l + v, mix(y, top - h, 0.612), mix(p, l + v, 0.601), top - h, p, top - h),
                (
                    mix(p, q, 0.325),
                    top - h,
                    mix(p, q, 0.582),
                    top - h - 0.013 * t,
                    z - 0.173 * v,
                    top - h - 0.033 * t,
                ),
            )
        ]
        if c == 'ꭄ':
            cs += [
                bar(m + 0.025 * w, -0.071 * t, r - 0.049 * w, t * 1.076, min(0.64 * v, 0.09 * t))
            ]
        return cs
    if c == 'ꭠ':
        x = m
        z = t * 0.59
        k = 0.652
        q = m + 0.209 * w
        return [
            path(
                (l, 0),
                (l, t),
                (x + 0.5 * v, t),
                (x + 0.5 * v, z),
                (q, z),
                (mix(q, r, k), z, r, mix(z, 0, 0.224), r, 0.5 * z),
                (r, mix(0, z, 0.203), mix(q, r, k), 0, q, 0),
                (x - 0.5 * v, 0),
                (x - 0.5 * v, t - h),
                (l + v, t - h),
                (l + v, 0),
            ),
            latin.right_hole(m + 0.5 * v, h, r - v, z - h, q, k),
        ]
    q = replace(b, l=l + 0.4 * w)
    if c == 'ꭡ':
        return regular('e', q) + [
            rect(l, 0, l + v, t),
            rect(l + 0.514 * v, 0.521 * t - 0.426 * h, q.l + 0.65 * v, 0.521 * t + 0.471 * h),
        ]
    if c == 'ꭢ':
        q = replace(b, r=m + 0.5 * v)
        return flip(regular('c', q), q) + regular('e', replace(b, l=m - 0.5 * v))
    if c == 'ꭣ':
        q = replace(b, r=m + 0.5 * v)
        return latin.cup(q, d, t) + ring(m - 0.5 * v, d, r, top, v, h, 0.613)
    raise ValueError(c)


def r_series(c, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    if c == 'ꭅ':
        v = min(v, 0.273 * w)
        centre = 0.668 * t
        return transform(
            latin.cup(replace(b, v=v, h=min(h, 0.225 * t)), 0, centre), yy=-1, y=centre
        ) + [rect(m - 0.471 * v, centre - 0.512 * h, m + 0.471 * v, t)]
    if c == 'ꭆ':
        # Extend the straight portion beyond the baseline, before it
        # coils out to an angled terminal.
        return latin.cap_bowls('R', b, True)
    if c in 'ꭇꭈꭉꭊ':
        double = c in 'ꭈꭊ'
        v = min(v, w * (0.281 if double else 0.478))
        h = min(h, 0.203 * t)
        p = l + 0.435 * w if double else r
        q = l + 0.671 * w
        y = 0.567 * t
        high = t + b.os
        a = l + v
        x = mix(a, p, 0.883)
        cs = [
            path(
                (l, 0),
                (l, t),
                (l + 0.903 * v, t),
                (l + 0.903 * v, t * 0.781),
                (mix(a, x, 0.283), t * 0.964, mix(a, x, 0.553), high, x, high),
                (p, high),
                (p, high - h),
                (x, high - h),
                (mix(a, x, 0.401), high - h, a, mix(y, high - h, 0.651), a, y),
                (a, 0),
            )
        ]
        if c == 'ꭇ':
            # Leave off the projecting upper handle. Let the shoulder
            # rise straight out of the stem into a clipped, angled tip.
            a = l + v
            low = 0.438 * t
            notch = 0.651 * t
            end = r - 0.047 * w
            cs = [
                path(
                    (l, 0),
                    (l, t),
                    (l + 0.903 * v, t),
                    (l + 0.903 * v, notch),
                    (mix(a, end, 0.197), 0.923 * t, mix(a, end, 0.642), high, end, high),
                    (r, high),
                    (r - 0.046 * w, high - h),
                    (mix(a, end, 0.472), high - h, a, mix(low, high - h, 0.51), a, low),
                    (a, 0),
                )
            ]
        if double:
            # Draw the pair as a single arch with one very shallow notch.
            # The notch belongs to the silhouette even in the finest cut.
            p = l + 0.583 * w
            x = mix(a, p, 0.749)
            cs = [
                path(
                    (l, 0),
                    (l, t),
                    (l + 0.903 * v, t),
                    (l + 0.903 * v, t * 0.803),
                    (mix(a, x, 0.198), t * 0.952, mix(a, x, 0.568), high, x, high),
                    (
                        mix(x, p, 0.43),
                        high,
                        mix(x, p, 0.823),
                        high - 0.012 * t,
                        p,
                        high - 0.054 * t,
                    ),
                    (
                        p + 0.113 * w,
                        high + 0.022 * t,
                        r - 0.121 * w,
                        high + 0.011 * t,
                        r,
                        high - 0.014 * t,
                    ),
                    (r - 0.027 * w, high - h - 0.021 * t),
                    (
                        r - 0.161 * w,
                        high - h + 0.051 * t,
                        q,
                        high - h + 0.008 * t,
                        p - 0.009 * w,
                        high - h - 0.093 * t,
                    ),
                    (
                        mix(x, p, 0.671),
                        high - h - 0.031 * t,
                        mix(x, p, 0.201),
                        high - h,
                        x,
                        high - h,
                    ),
                    (mix(a, x, 0.41), high - h, a, mix(y, high - h, 0.672), a, y),
                    (a, 0),
                )
            ]
        if c in 'ꭉꭊ':
            cs += crossed_loop(b, a, v)
        return cs
    if c in 'ꭋꭌ':
        v = min(v, 0.159 * w if c == 'ꭌ' else 0.391 * w)
        x = m - 0.118 * w if c == 'ꭌ' else r - v
        h = min(h, 0.188 * t)
        end = t - 0.061 * t
        a = mix(l, x, 0.591)
        stem = 0.259 * t if c == 'ꭌ' else 0
        cs = [
            path(
                (l, t),
                (mix(l, x, 0.351), end, mix(a, x, 0.413), end, x + v, t),
                (x + v, stem),
                (x, stem),
                (x, t - h - 0.039 * t),
                (mix(x, l, 0.626), t - h - 0.071 * t, mix(l, x, 0.142), t - h - 0.06 * t, l, t - h),
            )
        ]
        if c == 'ꭌ':
            radius = 0.546 * t
            cs += ring(x, -b.os, r, radius, v, min(h, 0.156 * t), 0.566)
        else:
            # Right-facing stem, left-facing tip. Exchange the bearings
            # of the ordinary r so the stem sits evenly beside a post.
            cs = transform(cs, x=b.w - l - r)
        return cs
    raise ValueError(c)


def short_leg(b, barred):
    l, r, t, w = b.l, b.r, b.xh, b.span
    v = min(b.v, 0.289 * w)
    h = min(b.h, 0.198 * t)
    q = replace(b, v=v, h=h)
    cs = regular('u', q)
    # The right stem of u is the left one of a reflected n. Trim only
    # the flat two on-curve points and leave the shoulder intact.
    for i, (x, y) in enumerate(cs[0].pts):
        if abs(y - t) < 0.1 and x > b.mid:
            cs[0].pts[i] = (x, 0.682 * t)
    if barred:
        cs = horizontal(cs, q, l - 0.147 * w, r + 0.143 * w, 0.528 * t, 0.912)
    return cs


def diphthong(b, turned):
    l, r, w, m, t = b.l, b.r, b.span, b.mid, b.xh
    v = min(b.v, 0.201 * w)
    h = min(b.h, 0.204 * t)
    high = 0.625 * t
    dot = min(0.246 * t, v + 32)
    k = 0.632
    d = -b.os
    x = l + 0.264 * w
    y = 0.334 * t
    # In ui the second vertical starts lower, leaving space for the dot.
    body = [
        path(
            (l, t),
            (l, y),
            (l, mix(y, d, k), mix(x, l, k), d, x, d),
            (mix(x, m, 0.636), d, m - 0.077 * w, d + 0.072 * t, m, 0.175 * t),
            (m + 0.056 * w, 0.036 * t, m + 0.141 * w, d, r - 0.214 * w, d),
            (r - 0.092 * w, d, r - 0.052 * w, 0.013 * t, r - 0.915 * v, 0.146 * t),
            (r - 0.915 * v, 0),
            (r, 0),
            (r, t),
            (r - v, t),
            (r - v, y),
            (r - v, mix(y, d + h, k), mix(r - v, r - 0.24 * w, 0.338), d + h, r - 0.24 * w, d + h),
            (
                mix(m + 0.5 * v, r - 0.24 * w, 0.399),
                d + h,
                m + 0.5 * v,
                mix(y, d + h, k),
                m + 0.5 * v,
                y,
            ),
            (m + 0.5 * v, high),
            (m - 0.5 * v, high),
            (m - 0.5 * v, y),
            (m - 0.5 * v, mix(y, d + h, k), mix(x, m - 0.5 * v, k), d + h, x, d + h),
            (mix(x, l + v, k), d + h, l + v, mix(y, d + h, k), l + v, y),
            (l + v, t),
        ),
        oval(m - 0.5 * dot, t - dot, m + 0.5 * dot, t, 0.768),
    ]
    return turn(body, b, t) if turned else body


def vowel_or_consonant(c, b):
    if c in 'ꭆꭏ':
        b = reserve(b, 87 if c == 'ꭏ' else 0, 118)
    if c in 'ꭉꭊ':
        b = reserve(b, 108 if c == 'ꭊ' else 183)
    if c == 'ꭒ':
        b = reserve(b, 184)
    if c == 'ꭤ':
        b = reserve(b, 0, 121)
    if c in 'ꭔꭖꭘ':
        b = reserve(b, 0, 234)
    if c in 'ꭕꭙ':
        b = reserve(b, 147, 75 if c == 'ꭕ' else 33)
    if c in 'ꭗꭘ':
        b = reserve(b, 109, 40 if c == 'ꭗ' else 0)
    l, w, m, t, v = b.l, b.span, b.mid, b.xh, b.v
    if c in 'ꭀꭁꭂꭃꭄꭠꭡꭢꭣ':
        return b, double_vowels(c, b)
    if c in 'ꭅꭆꭇꭈꭉꭊꭋꭌ':
        return b, r_series(c, b)
    if c == 'ꭍ':
        return b, regular('ʃ', replace(b, desc=0))
    if c in 'ꭎꭏ':
        return b, short_leg(b, c == 'ꭏ')
    if c in 'ꭐꭑ':
        return b, diphthong(b, c == 'ꭑ')
    if c == 'ꭒ':
        return b, regular('u', b) + tee_hook(b, l, t)
    if c == 'ꭤ':
        return b, inverted_alpha(b)
    if c == 'ꭚ':
        pad = 0.083 * max(0, 1.046 * v - 0.324 * w)
        cs = regular('y', replace(b, l=l - pad, r=b.r + pad))
        for i, (x, y) in enumerate(cs[0].pts):
            if y == t and x > m:
                cs[0].pts[i] = (x - 0.129 * w, 0.722 * t)
        return b, cs
    return b, extended_x(c, b)


def extended_x(c, b):
    # The long left stroke continues on its axis below the x-height.
    # In chi both terminals turn. The x with low ring has a square head.
    l, r, w, t, v, h = b.l, b.r, b.span, b.xh, b.v, b.h
    chi = c in 'ꭔꭕ'
    ringed = c in 'ꭔꭖꭘ'
    serif = c in 'ꭕꭙ'
    low = b.desc if c != 'ꭖ' else 0
    base = b.desc if chi else 0
    v = min(1.102 * v, (0.219 if chi else 0.228) * w + 0.245 * v)
    h = min(0.832 * h, 0.177 * t)
    a = l - 0.117 * w if low and not chi else l
    p = l + 0.073 * w if chi else l + 0.052 * w
    e = r - 0.038 * w
    y = low + 0.154 * t
    if serif:
        q = 0.865 * h
        z = a - 0.088 * w
        x = mix(a, e, (y - low) / (t - low))
        side = min(0.675 * v, 0.132 * w)
        rising = path(
            (x, y),
            (e - v, t),
            (e, t),
            (x + v, y),
            (x + 0.726 * v, low + 0.062 * t, a + 0.782 * v, low, z, low),
            (z, low + 0.296 * t),
            (z + side, low + 0.296 * t),
            (z + side, low + q),
            (mix(z + side, x, 0.571), low + q, x - 0.022 * w, y - 0.052 * t, x, y),
        )
    else:
        rising = path((a, low), (e - v, t), (e, t), (a + v, low))
    u = mix(t, base, 0.168)
    z = mix(t, base, 0.792)
    if chi:
        p = l
        q = l + 0.132 * w
        x = r - 0.109 * w
        head = [(p, t), (q + 0.761 * v, t, q + 0.87 * v, t - 0.082 * t, q + v, u)]
        back = [(q, u), (q - 0.064 * w, t - h, p + 0.069 * w, t - h, p, t - h)]
        end = [
            (x, z),
            (x + v * 0.338, base + 0.062 * t, r - v * 0.159, base + h, r + 0.065 * w, base + h),
            (r + 0.065 * w, base),
            (r - 0.034 * w, base),
            (r - 0.547 * v, base, x - 0.606 * v, base + 0.046 * t, x - v, z),
        ]
    else:
        head = [(p, t), (p + v, t)]
        end = [(r, base), (r - v, base)]
        back = [(p, t)]
    if not ringed:
        return [rising, path(*head, *end, *back)]
    radius = 93 + 0.226 * v
    x = r + 0.633 * radius - 0.143 * v
    y = base + radius
    width = min(0.813 * v, 0.592 * radius)
    # The lower edge is tangent to the circular terminal. Intersect the
    # parallel upper edge with the same circle. Four compatible cubics
    # describe the arc, even when only a short return is visible at Black.
    dx = x - back[0][0]
    dy = back[0][1] - y
    tangent = acos(radius / hypot(dx, dy)) - atan2(dy, dx)
    stop = tangent - pi
    start = tangent + pi - acos(1 - v * cos(tangent) / radius)
    step = (stop - start) / 4
    k = 4 / 3 * tan(step / 4)

    def point(angle, s=0):
        return (
            x + radius * (cos(angle) - s * sin(angle)),
            y + radius * (sin(angle) + s * cos(angle)),
        )

    arc = [point(start)]
    for i in range(4):
        angle = start + step * i
        arc.append((*point(angle, k), *point(angle + step, -k), *point(angle + step)))
    inner = radius - width
    cs = [
        rising,
        path(*head, *arc, *back),
        oval(x - inner, y - inner, x + inner, y + inner, hole=True),
    ]
    return cs
