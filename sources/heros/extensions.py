"""Non-decomposing Latin letters, IPA shapes and ligatures.

Accented forms reuse these drawings, with the same case, slant and optical
settings as the base letter. All routines here work in the upright frame.
"""

from dataclasses import replace

from drawing import bar, mix, oval, path, rect, ring, transform
from geom import Glyph, runs_on_line
from latin import (
    _cap_horizontal,
    _lowercase_weight,
    _round_frame,
    arch,
    bowl_and_stem,
    capital,
    hook,
    lowercase_e,
    open_round,
    right_hole,
    small,
    n_strokes,
)
from hellenic import greek_small, phi


SMALL = dict(zip("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ", "ABCDEFGH IJKLMNOPRSTUVWYZ".replace(" ", "")))
TURNED = {'ɐ': 'a', 'ɥ': 'h', 'ɯ': 'm', 'ɹ': 'r', 'ʇ': 't', 'ʌ': 'v', 'ʍ': 'w', 'ʎ': 'y', 'ʞ': 'k'}
LIGATURES = dict(zip("ﬀﬁﬂﬃﬄﬅﬆĲĳ", ("ff", "fi", "fl", "ffi", "ffl", "ſt", "st", "IJ", "ij")))


def sharp_s(b, upper):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap + b.os, b.v, b.h
    v = min(v, w * 0.296)
    h = min(h, t * 0.183)
    base = -0.775 * b.os
    x = l + 0.446 * w
    end = r - 0.085 * w
    y = 0.748 * t
    out = r - 0.012 * w
    z = (0.532 if upper else 0.545) * t
    j = 0.274 * t
    a = l + v
    foot = a + 0.101 * w
    m = l + 0.555 * w
    k = 0.626
    jaw = m if upper else l + 0.606 * w
    floor = z - (0.469 if upper else 0.537) * h
    p = [(l, t * 0.678), (l, t * 0.885, mix(x, l, 0.64), t, x, t)]
    if upper:
        p += [(r - 0.103 * w, t), (r - 0.046 * w, t - 0.753 * h), (jaw + 0.413 * v, z + 0.278 * h)]
    else:
        p += [
            (mix(x, end, 0.64), t, end, mix(y, t, 0.596), end, y),
            (end, mix(y, z, 0.551), mix(jaw, end, 0.714), z + 0.069 * t, jaw + 0.477 * v, z),
        ]
    p += [
        (mix(jaw, out, 0.673), z - 0.031 * t, out, mix(j, z, 0.599), out, j),
        (out, mix(j, base, k), mix(m, out, k), base, m, base),
        (foot, base),
        (foot, base + h),
        (m, base + h),
        (mix(m, out - v, k), base + h, out - v, mix(j, base + h, k), out - v, j),
        (
            out - v,
            mix(j, floor, 0.607),
            mix(m, out - v, 0.603),
            floor,
            m,
            floor,
        ),
        (m - 0.522 * v if upper else a + 0.108 * w, floor),
    ]
    if upper:
        p += [(m - 0.522 * v, z + 0.251 * h), (end - 1.035 * v, t - h), (x, t - h)]
    else:
        p += [
            (a + 0.097 * w, z + 0.463 * h),
            (x + 0.043 * w, z + 0.463 * h),
            (mix(x, end - v, 0.64), z + 0.463 * h, end - v, mix(y, z + 0.463 * h, k), end - v, y),
            (end - v, mix(y, t - h, k), mix(x, end - v, k), t - h, x, t - h),
        ]
    p += [(mix(x, a, k), t - h, a, mix(0.68 * t, t - h, k), a, 0.68 * t), (a, 0)]
    return [path((l, 0), *p)]


def ae_cap(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    weight = _lowercase_weight(b)
    v, h = min(b.v, 0.217 * w), min(_cap_horizontal(b), 0.223 * t)
    a = l + (0.482 - 0.043 * weight) * w
    stem = a + v
    d = min(v * 1.119, w * 0.163)
    # Continue the roof across the left counter. The leg keeps parallel
    # sides into the roof, with enough space beside the common stem.
    upper = a - 0.169 * w
    slope = (upper - l) / t
    low = t * (0.28 - 0.059 * weight)
    z = t * 0.515
    e = r - 0.044 * w
    return [
        path(
            (l, 0),
            (upper, t),
            (r, t),
            (r, t - h),
            (stem, t - h),
            (stem, z + 0.462 * h),
            (e, z + 0.462 * h),
            (e, z - 0.451 * h),
            (stem, z - 0.451 * h),
            (stem, h),
            (r, h),
            (r, 0),
            (a, 0),
            (a, low),
            (l + d + low * slope, low),
            (l + d, 0),
        ),
        path(
            (a, low + 0.967 * h),
            (l + d + (low + 0.967 * h) * slope, low + 0.967 * h),
            (l + d + (t - h) * slope, t - h),
            (a, t - h),
            hole=True,
        ),
    ]


def oe_cap(b):
    l, w, t = b.l, b.span, b.cap
    v = min(b.v, 0.205 * w)
    x = l + 0.399 * w
    y = t * 0.5
    k = 0.626
    h = _cap_horizontal(b)
    a = l + 0.466 * w
    e = replace(b, l=a, v=v)
    p = [
        path(
            (a + 0.524 * v, t),
            (x, t),
            (mix(x, l, k), t, l, mix(y, t, k), l, y),
            (l, mix(y, 0, k), mix(x, l, k), 0, x, 0),
            (a + 0.524 * v, 0),
        ),
        path(
            (a - v * 0.012, h),
            (x, h),
            (mix(x, l + v, k), h, l + v, mix(y, h, k), l + v, y),
            (l + v, mix(y, t - h, k), mix(x, l + v, k), t - h, x, t - h),
            (a - v * 0.012, t - h),
            hole=True,
        ),
    ]
    return p + capital('E', e)


def ligated_e(b, from_a):
    l, w, t, m = b.l, b.span, b.xh, b.mid
    top, base = t + b.os, -b.os
    v = min(b.thick, 0.186 * w)
    h = min(b.h, t * 0.213)
    a = m - 0.505 * v
    e = replace(b, l=a, v=v)
    left_edge = m + 0.495 * v
    if not from_a:
        h = min(_round_frame(b)[1], t * 0.213)
        return ring(l, base, left_edge, top, v, h, 0.597, 0.61) + lowercase_e(e)
    x = mix(l, left_edge, 0.474)
    y = t * 0.284
    z = 0.527 * t
    corner = 0.703 * t
    d = left_edge
    p = l + 0.038 * w
    k = 0.623
    # The terminal is an independent, curved entry. Its lower arc shares
    # the spring of the e. Use a straight rightmost tangent inside the bowl.
    cs = [
        path(
            (p, corner),
            (p + 0.014 * w, mix(corner, top, 0.712), mix(p, x, 0.346), top, x, top),
            (mix(x, d, 0.659), top, d, mix(corner, top, 0.689), d, corner),
            (d, y),
            (d, mix(y, base, k), mix(x, d, 0.683), base, x, base),
            (mix(x, l, 0.601), base, l, mix(y, base, k), l, y),
            (l, mix(y, z, 0.826), mix(x, l, 0.668), z - 0.04 * t, x, z),
            (mix(x, a, 0.86), z + 0.045 * t, a, mix(z, corner, 0.566), a, corner),
            (a, mix(corner, top - h, 0.655), mix(x, a, 0.631), top - h, x, top - h),
            (mix(x, p + v, 0.561), top - h, p + v, mix(corner, top - h, 0.613), p + v, corner),
        ),
        path(
            (a, z - 0.495 * h),
            (
                mix(x, a, 0.669),
                z + 0.023 * t - 0.879 * h,
                mix(x, a, 0.339),
                z + 0.016 * t - 0.78 * h,
                x,
                z - 0.808 * h,
            ),
            (mix(x, l + v, 0.656), z - 0.949 * h, l + v, mix(y, z - 0.742 * h, 0.612), l + v, y),
            (l + v, mix(y, base + h, k), mix(x, l + v, k), base + h, x, base + h),
            (mix(x, a, 0.68), base + h, a, mix(y, base + h, k), a, y),
            hole=True,
        ),
    ]
    return cs + lowercase_e(e)


def eth(b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    base = -b.os
    top = min(0.91 * b.xh, 0.701 * t - 0.322 * b.h)
    peak = t + b.os
    y = 0.445 * b.xh
    v, h = min(b.thick, w * 0.312), min(b.h, b.xh * 0.205)
    a = l + 0.118 * w
    k = 0.602
    p = r - v
    x = m - 0.026 * w
    j = t * 0.827
    return [
        path(
            (a, peak),
            (a + v * 1.23, peak),
            (l + 0.824 * w, 0.806 * t, r, 0.623 * t, r, y),
            (r, mix(y, base, k), mix(m, r, k), base, m, base),
            (mix(m, l, k), base, l, mix(y, base, k), l, y),
            (l, mix(y, top, k), mix(x, l, k), top, x, top),
            (
                mix(x, p, 0.347),
                top,
                # Keep the shoulder clear of the backsloping stem at
                # index sizes, including the combining insular d.
                min(mix(x, p, 0.692), p - 0.137 * w),
                top - 0.04 * t,
                p - 0.063 * w,
                top - 0.119 * t,
            ),
            (p - 0.133 * w, top + 0.036 * t, mix(a, p, 0.426), 0.87 * t, a, peak),
        ),
        oval(l + v, base + h, p, top - h, k, hole=True),
        bar(l + 0.263 * w, j - 0.056 * t, r - 0.152 * w, j + 0.108 * t, min(0.777 * h, 0.082 * t)),
    ]


def eng(b, upper):
    l, r, w = b.l, b.r, b.span
    if upper:
        v, d = n_strokes(b)
        outer = b.cap * max(0.15, (w - v - d) / (w - d))
        y = b.cap - outer
        cs = [
            path(
                (l, 0),
                (l, b.cap),
                (l + d, b.cap),
                (r - v, y),
                (r - v, b.cap),
                (r, b.cap),
                (r, 0),
                (r - v, 0),
                (r - v, 0.93 * (d - v) * b.cap / (w - d)),
                (l + v, outer),
                (l + v, 0),
            )
        ]
    else:
        # Match the descending post of arch() all the way to its turn.
        v = min(b.v, 0.34 * w)
        cs = arch(b)
    end = r - (0.463 if upper else 0.5) * w
    return cs + [hook(end, b.desc, r, b.xh * 0.421, v, b.h * 0.936)]


def long_s(b):
    l, r, w = b.l, b.r, b.span
    v = min(b.v, 0.629 * w)
    h = b.h
    y = b.cap - max(0.236 * b.xh, h * 1.072)
    z = b.cap + 3
    x = r - 0.095 * w
    return [
        path(
            (l, 0),
            (l, y),
            (l, mix(y, z, 0.665), mix(x, l, 0.724), z, x, z),
            (r, z),
            (r, z - h),
            (x, z - h),
            (mix(x, l + v, 0.669), z - h, l + v, mix(y, z - h, 0.655), l + v, y),
            (l + v, 0),
        )
    ]


def extension(ch, b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    v, h = b.v, b.h
    if ch in 'ɘɣʾʿʁʃʊʔʕʒƷ':
        return ipa(ch, b)
    if ch in 'ßẞ':
        return sharp_s(b, ch == 'ẞ')
    if ch == 'Æ':
        return ae_cap(b)
    if ch == 'Œ':
        return oe_cap(b)
    if ch in 'æœ':
        return ligated_e(b, ch == 'æ')
    if ch == 'þ':
        return bowl_and_stem(b, ascender=True, descender=True)
    if ch == 'Þ':
        z = 0.793 * t
        y = 0.187 * t
        v = min(v, 0.326 * w)
        h = min(h, 0.189 * t)
        x = l + 0.545 * w
        j = (z + y) / 2
        k = 0.61
        return [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, z),
                (x, z),
                (mix(x, r, k), z, r, mix(j, z, k), r, j),
                (r, mix(j, y, k), mix(x, r, k), y, x, y),
                (l + v, y),
                (l + v, 0),
            ),
            right_hole(l + v, y + h, r - v, z - h, x, k),
        ]
    if ch in 'ĐÐ':
        a = l + 0.109 * w
        v = min(v, w * 0.313)
        return capital('D', replace(b, l=a, v=v)) + [
            rect(l, t * 0.505 - h * 0.459, l + w * 0.528, t * 0.505 + h * 0.459)
        ]
    if ch == 'ð':
        return eth(b)
    if ch in 'Øø':
        height = b.cap if ch == 'Ø' else b.xh
        cs = capital('O', b) if ch == 'Ø' else small('o', b)
        # Aim the slash through the sides of the oval and protect the two
        # white wedges in narrow, heavy cuts.
        x, y = 0.45 * w, 0.493 * height
        stroke = (0.616 if ch == 'Ø' else 0.577) * v
        if b.condensed:
            stroke *= 1 - 0.165 * _lowercase_weight(b)
        return cs + [bar(m - x, 0.5 * height - y, m + x, 0.5 * height + y, stroke)]
    if ch in 'Łł':
        v = min(v, 0.566 * w)
        upper = ch == 'Ł'
        a = l + 0.131 * w if upper else m - v * 0.5
        d = l + (0.657 + 0.084 * _lowercase_weight(b)) * w if upper else r
        cs = capital('L', replace(b, l=a)) if upper else [rect(a, 0, a + v, t)]
        stroke = h * (0.893 + 0.064 * _lowercase_weight(b))
        return cs + [bar(l, t * 0.364, d, t * 0.364 + (d - l) * 0.548, stroke)]
    if ch in 'Ħħđ':
        z = max(b.cap * 0.86, b.xh + b.os + min(0.409 * h, 52) + 29)
        if ch == 'Ħ':
            body = capital('H', replace(b, l=l + 0.098 * w, r=r - 0.098 * w))
            z = 0.816 * b.cap
            half = min(0.323 * h, 0.074 * b.cap)
            return body + [rect(l, z - half, r, z + half)]
        if ch == 'ħ':
            body = small('h', replace(b, l=l + 0.116 * w))
            return body + [rect(l, z - min(0.409 * h, 52), l + 0.577 * w, z + min(0.409 * h, 52))]
        body = small('d', replace(b, r=r - 0.101 * w))
        return body + [rect(r - 0.58 * w, z - min(0.409 * h, 52), r, z + min(0.409 * h, 52))]
    if ch in 'Ŋŋ':
        return eng(b, ch == 'Ŋ')
    if ch in 'Ŧŧ':
        up = ch == 'Ŧ'
        cs = capital('T', b) if up else small('t', b)
        z = b.cap * 0.479 if up else b.xh * 0.51
        extra = 0.146 * w if up else 0
        half = min(0.411 * h, 0.079 * b.xh) if up else min(0.369 * h, 0.058 * b.xh)
        return cs + [rect(l + extra, z - half, r - extra, z + half)]
    if ch == 'ſ':
        return long_s(b)
    if ch in 'Ŀŀ':
        up = ch == 'Ŀ'
        cs = capital('L', b) if up else [rect(l, 0, l + min(v, 0.582 * w), t)]
        a = min(v + 9, w * (0.285 if up else 0.374))
        z = 0.51 * t if up else 0.526 * b.xh
        x = r - 0.269 * w if up else r - a * 0.5
        return cs + [rect(x - 0.5 * a, z - 0.5 * a, x + 0.5 * a, z + 0.5 * a)]
    if ch == 'ŉ':
        a = l + 0.236 * w
        h = min(h, t * 0.14)
        d = min(0.181 * w, v + 0.019 * w)
        return arch(replace(b, l=a)) + [
            path((l, t - 0.427 * d), (l, t), (l + d, t), (l + 0.709 * d, t * 0.779), (l, t * 0.779))
        ]
    if ch == 'ĸ':
        return capital('K', replace(b, cap=b.xh))
    if ch == 'ƒ':
        # Leave room for both projecting tips after the florin takes
        # its additional slant. Hold the stem near the same centre.
        inset = 0 if b.variant == 'straight' else min(0.074 * w, 25)
        a = replace(b, l=l + 0.047 * w + 0.44 * inset, r=r - inset)
        # Same shoulder as f, with an extended descending hook.
        v = min(v, 0.605 * a.span)
        x = min(a.l + 0.26 * a.span, a.r - v - 0.158 * a.span)
        cs = small('f', a) + [hook(l + inset, b.desc, x + v, b.xh * 0.472, v, h)]
        return cs if b.variant == 'straight' else transform(cs, xy=0.117, x=-29)
    if ch in 'Ɵɵ':
        z = t if ch == 'Ɵ' else b.xh
        return ring(l, -b.os, r, z + b.os, min(b.thick, 0.322 * w), h, 0.606) + [
            rect(l + 0.51 * v, z * 0.501 - 0.446 * h, r - 0.51 * v, z * 0.501 + 0.446 * h)
        ]
    if ch == 'ə':
        return transform(lowercase_e(b), xx=-1, yy=-1, x=l + r, y=b.xh)
    if ch in 'ɑɒ':
        return bowl_and_stem(b, right=ch == 'ɑ')
    if ch == 'ɡ':
        return small('g', b)
    if ch == 'ɸ':
        return phi(b, -b.os, b.xh + b.os, b.desc, b.cap)
    if ch == 'ʘ':
        x = min(v + 0.074 * w, 0.219 * w)
        return capital('O', b) + [oval(m - x / 2, t * 0.5 - x / 2, m + x / 2, t * 0.5 + x / 2)]
    if ch in 'Ɔɔ':
        cs = open_round(b, -b.os, (t if ch == 'Ɔ' else b.xh) + b.os)
        return transform(cs, xx=-1, x=l + r)
    if ch in 'Ɛɛɜ':
        cs = greek_small('ε', replace(b, xh=t if ch == 'Ɛ' else b.xh))
        return transform(cs, xx=-1, x=l + r) if ch == 'ɜ' else cs
    if ch in TURNED:
        cs = small(TURNED[ch], b)
        # A turned k points its leg into the top of a preceding small
        # capital. The oblique's lower pivot brings those corners closer.
        shift = 6 if ch == 'ʞ' and b.italic else 0
        return transform(cs, xx=-1, yy=-1, x=l + r + shift, y=b.xh)
    if ch in 'ƗɨɟʉƵƶ':
        if ch == 'ʉ':
            cs = small('u', replace(b, l=l + 0.089 * w, r=r - 0.089 * w))
        elif ch == 'Ɨ':
            cs = capital('I', replace(b, variant='serif'))
        elif ch in 'Ƶƶ':
            cs = capital('Z', b) if ch == 'Ƶ' else small('z', b)
        else:
            cs = small('i', b) if ch == 'ɨ' else small('j', replace(b, variant='dotless'))
        z = (t if ch.isupper() else b.xh) * 0.497
        s = min(h * 0.892, 0.153 * b.xh)
        ext = 0.158 * w if ch in 'Ƶƶ' else 0
        return cs + [rect(l + ext, z - 0.5 * s, r - ext, z + 0.5 * s)]
    if ch == 'ɩ':
        return greek_small('ι', b)
    raise KeyError(ch)


def joined_t(asc, tail, long):
    """The long s turns directly into t. The short s has a lighter
    upstroke springing back to the left from its rounded shoulder.
    """
    top = asc.cap + 0.81 * asc.os
    t = asc.xh
    lift = top - t
    h = min(0.918 * asc.h, 0.56 * lift)
    if not long:
        h = min(0.774 * asc.h, 0.469 * lift)
    # Keep the foot and bar of the ordinary t. Its new shoulder
    # descends into the post below, sharing the same two edges.
    foot = transform(small('t', replace(tail, cap=t + 0.203 * lift)), x=asc.w)
    inner, outer = runs_on_line(Glyph('', 0, foot), y=t + 0.082 * lift)[0]
    join = t + 0.178 * lift
    floor = t - 0.41 * tail.h
    k = 0.647
    if long:
        body = []
        a = asc.l
        x = a + min(asc.v, 0.629 * asc.span)
        y = 0.856 * t
        first = [(a, 0), (a, y)]
        last = [(x, 0)]
    else:
        body = small('s', asc)
        outline = Glyph('', 0, body)
        w = asc.span
        v = min(0.763 * asc.v, 0.194 * w)
        a = asc.l + 0.632 * w - 0.203 * v
        x = a + v
        y = t + 0.442 * lift
        p = asc.l + 0.807 * w - 0.55 * v
        q = p + v
        # Enter the upper curve at the same place in all grades.
        l = runs_on_line(outline, x=p)[-1][1] - 0.266 * asc.h
        r = runs_on_line(outline, x=q)[-1][1] - 0.266 * asc.h
        first = [(p, l), (mix(p, a, 0.621), mix(l, y, 0.358), a, mix(y, l, 0.391), a, y)]
        last = [(x, mix(y, r, 0.463), mix(q, x, 0.607), mix(r, y, 0.293), q, r)]
    m = mix(a, outer, 0.51)
    bridge = path(
        *first,
        (a, mix(y, top, k), mix(m, a, k), top, m, top),
        (mix(m, outer, k), top, outer, mix(join, top, k), outer, join),
        (outer, floor),
        (inner, floor),
        (inner, join),
        (inner, mix(join, top - h, k), mix(m, inner, k), top - h, m, top - h),
        (mix(m, x, k), top - h, x, mix(y, top - h, k), x, y),
        *last,
    )
    return body + [bridge] + foot


def ligature(chars, frames, variant=''):
    """Ligatures are drawn as a unit. Counter space is saved at each join,
    and the f crossbars meet, with a clear gap between the top return and
    the following dot, even at bold caption sizes.
    """
    asc, tail = frames[0], frames[-1]
    if chars in ('IJ', 'ij'):
        upper = chars == 'IJ'
        func = capital if upper else small
        fit = round((-0.012 if variant == 'serif' else -0.041) * tail.w) if upper else 0
        lead = asc.w + fit
        return lead + tail.w, func(chars[0], asc) + transform(func(chars[-1], tail), x=lead)
    if chars in ('ſt', 'st'):
        return asc.w + tail.w, joined_t(asc, tail, chars[0] == 'ſ')
    steps = [b.w for b in frames]
    count = chars.count('f')
    inset = round(-0.073 * asc.w if variant == 'ewe' else min(0.047 * asc.w, 16))
    steps[0] -= inset if count > 1 else 0
    origins = [sum(steps[:i]) for i in range(len(steps))]
    cs = []
    for j in range(count):
        b = frames[j]
        if variant == 'ewe':
            b = replace(b, variant='ewe')
        cs.extend(transform(small('f', b), x=origins[j]))
        if j + 1 < len(chars) and variant != 'ewe':
            # One crossbar links all the stems. Keep the two flags,
            # the dot of i and the top of l separate above that bar.
            stop = 0.414 * b.w if j + 1 < count else 0.5 * tail.w
            cs.append(rect(origins[j] + b.mid, b.xh - 0.901 * b.h, origins[j + 1] + stop, b.xh))
    if chars[-1] != 'f':
        cs.extend(transform(small(chars[-1], tail), x=origins[-1]))
    return sum(steps), cs


def esh(b, upper_only=False):
    """Turn both hooks into one uninterrupted stem."""
    l, r, w, t, m = b.l, b.r, b.span, b.xh, b.mid
    top = b.cap + b.os
    v = min(b.v, w * 0.464)
    a = m - 0.5 * v
    x, y = m + 0.356 * w, top - 0.226 * t
    height = min(b.h, 0.208 * t)
    k = 0.612
    upper = [
        (a, y),
        (a, mix(y, top, 0.697), mix(x, a, k), top, x, top),
        (r, top),
        (r, top - height),
        (x, top - height),
        (mix(x, a + v, k), top - height, a + v, mix(y, top - height, k), a + v, y),
    ]
    if upper_only:
        # A separate crossed tail replaces the lower turn of ʆ.
        return [path((a, t * 0.362), *upper, (a + v, t * 0.362))]
    lower = [
        tuple((top + b.desc if i % 2 else l + r) - p for i, p in enumerate(node)) for node in upper
    ]
    return [path(*upper, *lower)]


def ipa(c, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    top = b.cap + b.os
    k = 0.612
    if c == 'ɘ':
        return transform(lowercase_e(b), xx=-1, x=l + r)
    if c == 'ʁ':
        return transform(capital('R', replace(b, cap=t)), yy=-1, y=t)
    if c in 'ʾʿ':
        # Open the half-rings farther than c. Both terminals turn just
        # past the crown, with a square cut at the open side.
        top, base = top - 29, 0.611 * t
        d = top - base
        y = base + 0.5 * d
        v = min(0.793 * v, 0.217 * w + 0.194 * v)
        h = min(0.777 * h, 0.139 * d + 0.186 * h)
        x = l + 0.293 * w
        cs = [
            path(
                (l, top - 0.051 * d),
                (l + 0.073 * w, top - 0.014 * d, l + 0.178 * w, top, x, top),
                (mix(x, r, k), top, r, mix(y, top, k), r, y),
                (r, mix(y, base, k), mix(x, r, k), base, x, base),
                (l + 0.178 * w, base, l + 0.073 * w, base + 0.014 * d, l, base + 0.051 * d),
                (l, base + h + 0.06 * d),
                (l + 0.093 * w, base + h + 0.021 * d, l + 0.182 * w, base + h, x, base + h),
                (mix(x, r - v, k), base + h, r - v, mix(y, base + h, k), r - v, y),
                (r - v, mix(y, top - h, k), mix(x, r - v, k), top - h, x, top - h),
                (l + 0.182 * w, top - h, l + 0.093 * w, top - h - 0.021 * d, l, top - h - 0.06 * d),
            )
        ]
        return cs if c == 'ʾ' else transform(cs, xx=-1, x=l + r)
    if c == 'ʃ':
        return esh(b)
    if c == 'ʊ':
        # The shoulders turn inwards at the head of the horseshoe.
        v = min(v, 0.197 * w + 0.162 * v)
        inset = min(0.057 * w, 0.377 * v)
        h = min(h, 0.219 * t)
        x = l + 0.122 * w
        a = r - 0.122 * w
        y = 0.394 * t
        low = -b.os
        return [
            path(
                (x, t),
                (l + 0.043 * w, t * 0.807, l, t * 0.613, l, y),
                (l, mix(y, low, k), mix(m, l, k), low, m, low),
                (mix(m, r, k), low, r, mix(y, low, k), r, y),
                (r, t * 0.613, r - 0.043 * w, t * 0.807, a, t),
                (a - 0.246 * w, t),
                (a - 0.246 * w, t - h),
                (a - v + inset, t - h),
                (r - v - 0.036 * w, t * 0.677, r - v, t * 0.54, r - v, y),
                (r - v, mix(y, low + h, k), mix(m, r - v, k), low + h, m, low + h),
                (mix(m, l + v, k), low + h, l + v, mix(y, low + h, k), l + v, y),
                (l + v, t * 0.54, l + v + 0.036 * w, t * 0.677, x + v - inset, t - h),
                (x + 0.246 * w, t - h),
                (x + 0.246 * w, t),
            )
        ]
    if c in 'ʔʕ':
        v = min(v, 0.324 * w)
        h = min(h, 0.186 * top)
        z = top * 0.726
        a = m - 0.063 * w - v * 0.5
        d = a + v
        y = top * 0.329
        cs = [
            path(
                (l, z),
                (l, mix(z, top, 0.619), mix(m, l, 0.615), top, m, top),
                (mix(m, r, 0.622), top, r, mix(z, top, 0.638), r, z),
                (r, mix(y, z, 0.514), d, mix(y, z, 0.37), d, y),
                (d, 0),
                (a, 0),
                (a, y),
                (a, mix(y, z, 0.435), r - v, mix(y, z, 0.531), r - v, z),
                (r - v, mix(z, top - h, k), mix(m, r - v, k), top - h, m, top - h),
                (mix(m, l + v, k), top - h, l + v, mix(z, top - h, k), l + v, z),
            )
        ]
        return cs if c == 'ʔ' else transform(cs, xx=-1, x=l + r)
    if c == 'ɣ':
        # Crossing strokes continue into the lower loop, unlike Greek γ.
        v = min(v, 0.207 * w + 0.15 * v)
        low = b.desc
        d = min(v * 1.043, 0.283 * w)
        z = 0.084 * t
        h = min(h, 0.138 * t)
        a = l + 0.168 * w
        e = r - 0.168 * w
        y = 0.561 * low
        tip = z - 0.712 * d
        shoulder = mix(tip, y, 0.302)
        return [
            path(
                (l, t),
                (l + d, t),
                (m, z + 0.934 * d),
                (r - d, t),
                (r, t),
                (m + 0.521 * d, z),
                (mix(m + 0.521 * d, e, 0.653), 0.011 * t, e, mix(y, z, 0.47), e, y),
                (e, mix(y, low, k), mix(m, e, k), low, m, low),
                (mix(m, a, k), low, a, mix(y, low, k), a, y),
                (a, mix(y, z, 0.47), mix(m - 0.521 * d, a, 0.652), 0.011 * t, m - 0.521 * d, z),
            ),
            path(
                (m, tip),
                (
                    mix(m, a + v * 0.767, 0.605),
                    shoulder,
                    a + v * 0.767,
                    mix(y, tip, 0.307),
                    a + v * 0.767,
                    y,
                ),
                (a + v * 0.767, mix(y, low + h, k), mix(m, a + v * 0.767, k), low + h, m, low + h),
                (
                    mix(m, e - v * 0.767, k),
                    low + h,
                    e - v * 0.767,
                    mix(y, low + h, k),
                    e - v * 0.767,
                    y,
                ),
                (e - v * 0.767, mix(y, tip, 0.307), mix(m, e - v * 0.767, 0.605), shoulder, m, tip),
                hole=True,
            ),
        ]
    if c in 'Ʒʒ':
        low = -b.os if c == 'Ʒ' else b.desc
        height = b.cap if c == 'Ʒ' else t
        unit = height - low
        v = min(v, 0.32 * w)
        h = min(h, 0.172 * unit)
        x = l + 0.516 * w
        z = low + 0.568 * unit
        y = low + 0.263 * unit
        d = min(1.402 * v, w * 0.449)
        top = r - 0.018 * w
        # The zigzag has two parallel sides at all weights. Preserve
        # the small flat lower terminal as the stroke grows into the bowl.
        foot = l + 0.267 * w
        join = foot + d
        edge = l + (0.407 if b.variant == 'visigothic' else 0.06) * w
        return [
            path(
                (edge, height - h),
                (edge, height),
                (top, height),
                (top, height - h),
                (join, z),
                (mix(join, r, 0.661), z, r, mix(y, z, 0.643), r, y),
                (r, mix(y, low, k), mix(m, r, k), low, m, low),
                (mix(m, l, k), low, l, mix(y, low, k), l, y),
                (l + v, y),
                (l + v, mix(y, low + h, k), mix(m, l + v, k), low + h, m, low + h),
                (mix(m, r - v, k), low + h, r - v, mix(y, low + h, k), r - v, y),
                (r - v, mix(y, z - h, k), mix(x, r - v, k), z - h, x, z - h),
                (foot, z - h),
                (foot, z),
                (top - d, height - h),
            )
        ]
    raise KeyError(c)


def raised_symbol(c, b):
    """Parentheses and arithmetic signs shared by superscripts and indices."""
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = b.cap - 22
    h = min(0.994 * b.h, t * 0.192)
    z = t * 0.464
    if c in '+−=':
        if c == '=':
            j = t * 0.155
            return [rect(l, z + k * j - h * 0.452, r, z + k * j + h * 0.452) for k in (-1, 1)]
        cs = [rect(l, z - 0.5 * h, r, z + 0.5 * h)]
        if c == '+':
            v = min(b.v, 0.253 * w)
            cs.append(rect(m - 0.5 * v, z - 0.411 * w, m + 0.5 * v, z + 0.411 * w))
        return cs
    v = min(b.v, 0.595 * w)
    top = t + 42
    low = -113
    y = (low + top) * 0.5
    cs = [
        path(
            (r - v * 0.705, top),
            (l + 0.159 * w, mix(y, top, 0.72), l, mix(y, top, 0.414), l, y),
            (l, mix(y, low, 0.414), l + 0.159 * w, mix(y, low, 0.72), r - 0.705 * v, low),
            (r, low),
            (l + v + 0.088 * w, mix(y, low, 0.71), l + v, mix(y, low, 0.381), l + v, y),
            (l + v, mix(y, top, 0.381), l + v + 0.088 * w, mix(y, top, 0.71), r, top),
        )
    ]
    return cs if c == '(' else transform(cs, xx=-1, x=l + r)
