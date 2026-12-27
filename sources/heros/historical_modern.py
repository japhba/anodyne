"""Additional Latin letters for transcription, Volapük and older orthographies."""

from __future__ import annotations

from dataclasses import replace

from drawing import bar, mix, oval, path, rect, transform
from extended import regular, reserve, turn, flip, horizontal, stem_tail
import latin
import phonetics
import hellenic


def block(c, b, narrow):
    # The short stop and the two saltillos sit on the same axis as I.
    t = b.cap if c == 'Ꞌ' else b.xh
    l, r, w, m, v, h = b.l, b.r, b.span, b.mid, b.v, b.h
    if c == 'ꞈ':
        high = -0.079 * t
        d = min(0.886 * v, 0.296 * w)
        depth = 146 + v * 0.176
        return [
            path(
                (l, high - depth),
                (m - 0.423 * d, high),
                (m + 0.423 * d, high),
                (r, high - depth),
                (r - d, high - depth),
                (m, high - 0.881 * d),
                (l + d, high - depth),
            )
        ]
    if c in '꞉ꞏ':
        d = min(46 + 0.854 * v, 0.249 * t + 0.219 * v)
        if narrow:
            d *= 0.92
        if c == 'ꞏ':
            return [oval(m - 0.5 * d, 0.543 * t - 0.5 * d, m + 0.5 * d, 0.543 * t + 0.5 * d, 0.69)]
        return [
            oval(m - 0.5 * d, y - 0.5 * d, m + 0.5 * d, y + 0.5 * d, 0.697)
            for y in (0.202 * t, 0.801 * t)
        ]
    if c == '꞊':
        h = min(0.881 * h, 0.074 * t + 0.343 * h)
        return [rect(l, y - 0.5 * h, r, y + 0.5 * h) for y in (0.351 * t, 0.704 * t)]
    v = min(1.077 * v, 0.339 * b.w + 0.289 * v) * (0.93 if narrow else 1)
    return [
        path(
            (m - 0.5 * v, t),
            (m + 0.5 * v, t),
            (m + 0.278 * v, 0.495 * t),
            (m - 0.278 * v, 0.495 * t),
        )
    ]


def belted(c, b):
    cap = c == 'Ɬ'
    v = min(b.v, 0.272 * b.span if cap else 0.202 * b.span + 0.472 * b.v)
    m = b.l + 0.413 * b.span if cap else b.mid
    a = m - v * 0.5
    width = max(187, v + 119) if cap else max(145, 1.58 * v + 60)
    q = replace(b, l=m - 0.51 * width, r=m + 0.51 * width, v=v)
    cs = phonetics.extra('ɬ', 'ł', q)
    if a < q.l:
        raise ValueError('belt cannot fit')
    if cap:
        return cs + [rect(m - 0.218 * v, 0, b.r, min(b.h, 0.223 * b.cap))]
    return cs + stem_tail(replace(b, l=m - 1.6 * v, r=m + 1.6 * v, v=v), a)


def volapuk(c, b):
    t = b.cap if c.isupper() else b.xh
    l, r, w, m = b.l, b.r, b.span, b.mid
    if c in 'ꞚꞛꞜꞝ':
        # Both forms have a closed epsilon with a single winding counter.
        # The extra post on the right distinguishes AE from OE.
        import extended

        cs = extended.latin_diacritic('ʚ', 'ε', replace(b, xh=t))
        if c in 'Ꞝꞝ':
            return cs
        # Start the post with a slight taper and cut a notch above
        # and below the bowl. Retain the same inner contour as OE.
        v = min(0.942 * b.v, 0.224 * w)
        q = r - v
        top = t + b.os
        low = -b.os
        z = 0.493 * t
        x = l + 0.506 * w
        body = path(
            (x, top),
            (mix(x, q, 0.592), top, q - 0.058 * w, 0.952 * t, q, 0.823 * t),
            (q + 0.088 * v, t),
            (r, t),
            (r, 0),
            (q + 0.084 * v, 0),
            (q, 0.139 * t),
            (q - 0.063 * w, 0.037 * t, mix(x, q, 0.61), low, x, low),
            (l + 0.119 * w, low, l, 0.119 * t, l, 0.267 * t),
            (l, 0.37 * t, l + 0.071 * w, z - 0.058 * t, l + 0.193 * w, z),
            (l + 0.086 * w, z + 0.033 * t, l + 0.022 * w, 0.58 * t, l + 0.022 * w, 0.735 * t),
            (l + 0.022 * w, 0.896 * t, l + 0.213 * w, top, x, top),
        )
        return [body, cs[1]]
    # The left ascender turns into the upper edge of a single bowl.
    v = min(b.v, w * 0.294)
    h = min(b.h, 0.164 * t)
    z = 0.576 * t
    y = 0.281 * t
    low = -b.os
    q = l + 0.537 * w
    k = 0.631
    u = 0.821 * t
    a = l + 0.062 * w
    p = m + 0.014 * w
    return [
        path(
            (a, t),
            (a + v, t),
            (a + v, u),
            (a + v, mix(u, z, k), mix(q, a + v, k), z, q, z),
            (q, z - h),
            (mix(q, l + v, k), z - h, l + v, mix(y, z - h, k), l + v, y),
            (l + v, mix(y, low + h, k), mix(p, l + v, k), low + h, p, low + h),
            (mix(p, r - v, k), low + h, r - v, mix(y, low + h, k), r - v, y),
            (r - v, t),
            (r, t),
            (r, 0),
            (r - 0.92 * v, 0),
            (r - 0.92 * v, 0.146 * t),
            (r - 1.167 * v, 0.034 * t, mix(p, r - v, 0.52), low, p, low),
            (mix(p, l, k), low, l, mix(y, low, k), l, y),
            (l, mix(y, z, 0.682), l + 0.131 * w, z - 0.538 * h, l + 0.284 * w, z - 0.448 * h),
            (a + 0.052 * w, z + 0.08 * h, a, mix(u, z, 0.622), a, u),
        )
    ]


def stroke_f(b, upper, historical):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    if historical:
        # The earlier form has a single high crossbar and a hooked foot.
        v = min(v, 0.301 * w)
        h = min(h, 0.146 * t)
        x = l + 0.219 * w
        y = b.xh * 0.837
        return [
            rect(x, 0, x + v, t),
            rect(x + 0.441 * v, t - h, r, t),
            rect(l, y, r - 0.059 * w, y + h),
            latin.hook(l, b.desc, x + v, 0.255 * t, v, h),
        ]
    if upper:
        # Balance both windows between the top and middle arms of F.
        h = min(h, 0.18 * t)
        shoulder = 0.522 * t + 0.456 * h
        gap = t - h - shoulder
        s = min(0.731 * h, 0.448 * gap)
        y = shoulder + 0.5 * (gap - s)
        return regular('F', replace(b, h=h)) + [rect(l - 0.155 * w, y, l + 0.539 * w, y + s)]
    f = replace(b, l=l - 0.249 * w, r=r + 0.039 * w)
    cs = regular('f', f)
    return horizontal(cs, b, f.l, f.r - 0.04 * f.span, t * 0.371, 0.839)


def slanted_bar(c, b, key):
    l, r, w = b.l, b.r, b.span
    z = b.cap if c.isupper() else b.xh
    cs = regular(key, b)
    y = 0.538 * z
    t = min(0.636 * b.v, 0.103 * z)
    dy = 0.224 * w
    # In G the bar must stay above the spur, while the bar of g
    # crosses its round. K and R stop on the shoulder.
    if c == 'Ꞡ':
        cs = latin.open_round(b, -b.os, z + b.os, True, True)
        y = 0.572 * z
        dy = 0.138 * z
        t = min(t, 0.078 * z)
    if c in 'Ꞩꞩ':
        y = 0.505 * z
        dy = 0.146 * z
        t = min(t, 0.108 * z)
    if c == 'ꞧ':
        y = 0.523 * z
        dy = 0.127 * z
    if c == 'Ꞧ':
        cs = regular(key, replace(b, v=min(0.265 * w, b.v), h=min(b.h, 0.156 * z)))
        y = 0.719 * z
        dy = 0.134 * z
        t = min(t, 0.077 * z)
    if c in 'Ꞣꞣ':
        # Bring the two branches back to the stroke at the stem. A bar
        # over a normal K can create a dot of paper below the diagonal.
        v = min(0.296 * w, b.v)
        x = l + v
        d = min(0.366 * w, v * 1.38)
        j = z * (0.495 if c == 'Ꞣ' else 0.498)
        a = x + 0.492 * d
        cs = [
            path(
                (l, 0),
                (l, b.cap),
                (x, b.cap),
                (x, j + 0.597 * v),
                (r - 0.048 * w - d, z),
                (r - 0.048 * w, z),
                (a, j + 0.123 * v),
                (r, 0),
                (r - d, 0),
                (x, j - 0.604 * v),
                (x, 0),
            )
        ]
        dy = 0.247 * z
        y = j + (0.5 - (x - l + 0.081 * w) / (1.119 * w)) * dy
    if c == 'Ꞥ':
        cs = regular(key, replace(b, v=min(0.208 * w, b.v)))
        dy = 0.216 * z
        y = 0.507 * z
        t = min(t, 0.074 * z)
    return cs + [bar(l - 0.081 * w, y - 0.5 * dy, r + 0.038 * w, y + 0.5 * dy, t)]


def b_flourish(b, cap):
    l, w, a = b.l, b.span, b.xh
    v = min(b.v, 0.292 * w)
    h = min(b.h, 0.18 * a)
    x = l + 0.115 * w
    if cap:
        cs = regular('B', b)
        z = 0.493 * b.cap
        top = z + h
        q = l - 0.381 * w
        t = min(0.863 * v, 0.172 * w)
        return cs + [
            path(
                (x, z),
                (l - 0.169 * w, z, q + t, z - 0.043 * a, q + t, z - 0.232 * a),
                (q, z - 0.232 * a),
                (q, z + 0.035 * a, l - 0.212 * w, top, x, top),
            )
        ]
    cs = regular('b', b)
    q = l - 0.462 * w
    low = -max(0.223 * a, h + 0.113 * a)
    y = 0.368 * a
    end = l + 0.262 * w
    e = v * 0.891
    return cs + [
        path(
            (l + 0.37 * v, a),
            (l - 0.284 * w, a, q, mix(y, a, 0.681), q, y),
            (q, mix(y, low, 0.708), mix(l, q, 0.625), low, l, low),
            (end, low),
            (end, low + h),
            (l, low + h),
            (mix(l, q + e, 0.633), low + h, q + e, mix(y, low + h, 0.687), q + e, y),
            (q + e, mix(y, a - h, 0.659), l - 0.183 * w, a - h, l + 0.37 * v, a - h),
        )
    ]


def glottal(c, b, narrow):
    cap = c.isupper()
    l, w, v, h, t, m = b.l, b.span, b.v, b.h, b.cap, b.mid
    a = b.xh
    if c in 'Ꞻꞻ':
        cs = regular('A' if cap else 'ɑ', b)
    elif c in 'Ꞽꞽ':
        cs = regular('I' if cap else 'i', replace(b, variant='serif' if cap else 'dotless'))
    else:
        cs = regular('U' if cap else 'u', b)
    d = 169 + v * 0.275
    if c == 'Ꞻ':
        apex = min(v * 1.196, 0.35 * w)
        shoulder = mix(l, m - apex * 0.52, 1 - 0.74 * d / t)
        x, y = shoulder - d - 39, t
    elif cap:
        x, y = l - d - 48, t
    else:
        x, y = m - 0.565 * d, a + d + 54
    s = min(v * 0.77, 0.348 * d)
    p = 0.326 * d
    side = min(h * 0.712, 0.296 * d)
    k = 0.638
    mark = path(
        (0, 0),
        (p, 0),
        (mix(p, d, k), 0, d, -d * 0.144, d, -0.5 * d),
        (d, -0.856 * d, mix(d, p, 0.427), -d, p, -d),
        (0, -d),
        (0, -d + side),
        (p, -d + side),
        (mix(p, d - s, k), -d + side, d - s, mix(-0.5 * d, -d + side, k), d - s, -0.5 * d),
        (d - s, mix(-0.5 * d, -side, k), mix(p, d - s, k), -side, p, -side),
        (0, -side),
    )
    # Match the spread of the sign to the condensed i, keeping the
    # top and bottom aligned with the half-rings over a and u.
    scale = 0.96 if c == 'ꞽ' and narrow else 1
    return cs + transform([mark], xx=scale, x=x + 0.5 * (1 - scale) * d, y=y)


def late(c, key, b, variant, narrow):
    cap = c.isupper()
    if c in 'ꞈ꞉꞊Ꞌꞌꞏ':
        if c in '꞉꞊':
            b = replace(b, r=b.r - 0.221 * b.w, w=round(0.779 * b.w))
        return b, block(c, b, narrow)
    if c == 'ꞎ':
        b = reserve(b, 201, 133)
    if c in 'ꞐꞑꞔꟄꟅꟆ':
        b = reserve(b, 0, 84)
    if c in 'ꞒꞓꞘꞙꞠꞡꞢꞣꞤꞥꞦꞧꞨꞩ':
        b = reserve(b, 81, 49)
    if c in 'Ꞗꞗ':
        b = reserve(b, 254 if cap else 288, 0)
    if c == 'Ʝ':
        b = reserve(b, 45, 67)
    if c in 'ꞼꞾꞺ':
        advance = {'Ꞻ': 149, 'Ꞽ': 237, 'Ꞿ': 214}[c] - (11 if narrow else 0)
        gap = {'Ꞻ': 18, 'Ꞽ': 101, 'Ꞿ': 60}[c]
        b = replace(b, l=b.l + advance, r=b.r + advance, w=b.w + advance + gap)
    if c == 'ꞻ':
        b = replace(b, w=b.w + 61)
    if c == 'ꞽ':
        b = reserve(b, 152, 162)
    l, r, w, a, m, v, h, t = b.l, b.r, b.span, b.xh, b.mid, b.v, b.h, b.cap
    top = t if cap else a
    if c in 'ꞎꞭ':
        return b, belted(c, b)
    if c in 'Ꞑꞑ':
        s = min(v, 0.301 * w)
        return b, regular(key, b) + [rect(r - 0.518 * s, -0.223 * a, r + 0.491 * s, 0.493 * h)]
    if c in 'Ꞓꞓ':
        return b, horizontal(regular(key, b), b, l - 0.091 * w, m + 0.161 * w, 0.5 * top, 0.882)
    if c == 'ꞕ':
        return b, regular('h', b) + transform(phonetics.tail(b, 12), xx=-1, x=r)
    if c in 'ꞔꟄꟅꟆ':
        cs = regular(key, b)
        return b, phonetics.attach(b, cs, key.lower(), c, c != 'Ʂ')
    if c in 'Ꞗꞗ':
        return b, b_flourish(b, cap)
    if c in 'Ꞙꞙ':
        return b, stroke_f(b, cap, variant == 'historical')
    if c in 'ꞚꞛꞜꞝꞞꞟ':
        return b, volapuk(c, b)
    if c in 'ꞠꞡꞢꞣꞤꞥꞦꞧꞨꞩ':
        return b, slanted_bar(c, b, key)
    if c == 'Ɦ':
        from extended import tee_hook

        return b, regular('H', b) + tee_hook(b, l, t)
    if c == 'Ɜ':
        return b, flip(regular('Ɛ', b), b)
    if c == 'ꞯ':
        return b, regular('Q', b)
    if c == 'Ʞ':
        return b, turn(regular('K', b), b, t)
    if c == 'Ʝ':
        # The right end of the loop crosses the stem on its way out.
        d = -0.968 * b.desc
        v = min(0.944 * v, 0.281 * w)
        h = min(0.891 * h, 0.412 * d)
        x = l + 0.661 * w
        y = -0.34 * d
        end = r + 0.077 * w
        return b, [
            path(
                (x, t),
                (x + v, t),
                (x + v, y),
                (x + v, -0.828 * d, m + 0.12 * w, -d, m, -d),
                (l + 0.19 * w, -d, l, -0.861 * d, l, y),
                (l, 0.127 * d, l + 0.179 * w, 0.364 * d, m, 0.364 * d),
                (m + 0.273 * w, 0.364 * d, end, -0.091 * d, end + 0.178 * v, -0.798 * d),
                (end - 0.524 * v, -0.963 * d),
                (end - 0.798 * v, -0.283 * d, m + 0.154 * w, 0.364 * d - h, m, 0.364 * d - h),
                (l + 0.344 * w, 0.364 * d - h, l + 0.779 * v, -0.034 * d, l + 0.779 * v, y),
                (l + 0.779 * v, -0.635 * d, l + 0.29 * w, -d + h, m, -d + h),
                (m + 0.128 * w, -d + h, x, mix(y, -d + h, 0.49), x, y),
            )
        ]
    if c in 'Ꞷꞷ':
        return b, hellenic.omega(replace(b, xh=top))
    if c in 'Ꞹꞹ':
        return b, regular(key, b) + [
            bar(l - 0.02 * w, -0.037 * top, r + 0.02 * w, 1.044 * top, min(0.779 * v, 0.142 * w))
        ]
    if c in 'ꞺꞻꞼꞽꞾꞿ':
        return b, glottal(c, b, narrow)
    if c in 'Ꟁꟁ':
        cs = regular(key, b)
        d = min(v * 0.796, 0.197 * w)
        for z, y in ((-0.167 * top, 0.075 * top), (0.918 * top, 1.142 * top)):
            cs.append(rect(m - 0.5 * d, z, m + 0.5 * d, y))
        return b, cs
    return last(c, b, key)


def insular_closed(b, t, d):
    """The cap forms the flat upper edge of a small oval. Its right side
    returns into the spine of a descending S, open just under the neck."""
    l, r, w, m = b.l, b.r, b.span, b.mid
    unit = t - d
    v = min(b.v, 0.253 * w)
    h = min(0.933 * b.h, 0.135 * unit)
    q = l + 0.131 * w
    p = r - 0.092 * w
    top = t - h
    y = d + 0.771 * unit
    z = d + 0.54 * unit
    a = d + 0.226 * unit
    x = m + 0.019 * w
    k = 0.643
    u = d + 0.37 * unit
    f = m - 0.089 * w
    e = m + 0.131 * w
    # The upper counter is fuller on the left. The lower bowl sits a
    # little farther right, so the neck leans in the direction of writing.
    return [
        path(
            (l, t),
            (r, t),
            (r, top),
            (p - 0.065 * w, top),
            (p - 0.018 * w, mix(y, top, 0.761), p, mix(y, top, 0.468), p, y),
            (p, mix(z, y, 0.514), mix(e, p, 0.528), mix(z, y, 0.155), e, z),
            (mix(e, r, 0.632), z - 0.046 * unit, r, mix(a, z, 0.643), r, a),
            (r, mix(a, d, k), mix(x, r, k), d, x, d),
            (mix(x, l, k), d, l, d + 0.093 * unit, l, u),
            (l + v, u),
            (l + v, mix(u, d + h, 0.688), mix(l + v, x, 0.328), d + h, x, d + h),
            (mix(x, r - v, k), d + h, r - v, mix(a, d + h, k), r - v, a),
            (r - v, mix(a, z, 0.574), mix(r - v, f, 0.218), z - 0.089 * unit, f, z - 0.528 * h),
            (mix(f, q, 0.688), z + 0.025 * unit, q, mix(y, z, 0.617), q, y),
            (q, mix(y, top, 0.431), q + 0.021 * w, mix(y, top, 0.773), q + 0.071 * w, top),
            (l, top),
        ),
        path(
            (x, top),
            (mix(x, q + v, k), top, q + v, mix(y, top, k), q + v, y),
            (q + v, mix(y, z + 0.486 * h, 0.581), m - 0.071 * w, z + 0.486 * h, x, z + 0.486 * h),
            (mix(x, p - v, 0.669), z + 0.486 * h, p - v, mix(y, z + 0.486 * h, 0.596), p - v, y),
            (p - v, mix(y, top, k), mix(x, p - v, k), top, x, top),
            hole=True,
        ),
    ]


def scots(b, cap):
    # The tall shoulder turns into a broken diagonal for Scots s. Keep
    # a visible return both at the waist and at the bottom of the stroke.
    l, r, w, m, t = b.l, b.r, b.span, b.mid, b.cap + b.os
    d = 0 if cap else b.desc
    bottom = 0.061 * t
    v = min(0.989 * b.v, 0.282 * w)
    h = min(0.946 * b.h, 0.154 * t)
    k = 0.65
    a = l + 0.538 * w
    p = l + 0.661 * w
    y = 0.679 * t
    z = t * 0.55
    u = 0.22 * t
    return [
        path(
            (l, d),
            (l, y),
            (l, mix(y, t, k), mix(m, l, k), t, m, t),
            (m + 0.204 * w, t, r - 0.103 * w, t - 0.046 * t, r, t - 0.171 * t),
            (mix(p, r, 0.424), mix(z, t, 0.275), p + 0.616 * v, z + 0.096 * t, p + 0.616 * v, z),
            (p + 0.616 * v, z - 0.087 * t, r, mix(u, z, 0.594), r, u),
            (r, 0.146 * t, r - 0.044 * w, 0.073 * t, r - 0.113 * w, 0),
            (r - 0.113 * w - v, 0),
            (r - 0.189 * w - v, bottom, r - v, 0.128 * t, r - v, u),
            (r - v, mix(u, z, 0.619), p - 0.443 * v, z - 0.105 * t, p - 0.443 * v, z),
            (
                p - 0.443 * v,
                z + 0.092 * t,
                mix(p, r, 0.546) - v,
                t - h - 0.186 * t,
                r - v - 0.024 * w,
                t - h - 0.102 * t,
            ),
            (r - v - 0.064 * w, t - h - 0.05 * t, mix(a, r - v, 0.436), t - h, m, t - h),
            (mix(m, l + v, k), t - h, l + v, mix(y, t - h, k), l + v, y),
            (l + v, d),
        )
    ]


def double_bowl(b, wynn):
    t = b.xh
    l, w = b.l, b.span
    v = min(b.v, 0.255 * w)
    h = min(0.935 * b.h, 0.149 * t)
    # Share the join with B but continue the stem to the line below.
    # In the wynn the second bowl sweeps upward into the first.
    q = replace(b, cap=t, v=v, h=h)
    cs = regular('B', q)
    if wynn:
        cs = transform(cs, yx=0.158, y=-0.158 * l)
    stem = t if wynn else b.cap
    return cs + [rect(l, b.desc, l + v, stem)]


def anglicana(b, cap):
    l, w = b.l, b.span
    t = b.cap if cap else b.xh
    v = min(b.v, 0.153 * w)
    h = min(b.h, 0.159 * t)
    # Interlace a deep V with a B resting on a rounded left edge.
    q = replace(b, l=l + 0.472 * w, cap=t, h=h, v=0.919 * v)
    z = q.l + 0.066 * w
    d = min(v * 1.063, 0.151 * w)
    peak = 0.427 * w + l
    base = 0.259 * w + l
    top = 1.159 * t
    cs = regular('B', q)
    cs += [
        path(
            (l, t),
            (l + d, t),
            (base, 1.088 * d),
            (peak, t - 0.117 * t),
            (peak + 0.033 * w, t + 0.055 * t, peak + 0.075 * w, top, z + 0.056 * w, top),
            (z + 0.056 * w, top - 0.871 * h),
            (
                peak + 0.071 * w + d * 0.601,
                t - 0.126 * h,
                peak + d,
                t - 0.214 * t,
                peak + d,
                t - 0.24 * t,
            ),
            (base + 0.534 * d, 0),
            (base - 0.54 * d, 0),
        )
    ]
    return cs


def last(c, b, key):
    cap = c.isupper()
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.cap if cap else b.xh, b.v, b.h, b.mid
    if c in 'Ꟃꟃ':
        return b, anglicana(b, cap)
    if c in 'Ꟈꟈ':
        # The short stroke is confined entirely to the bowl.
        if cap:
            return b, horizontal(regular('D', b), b, l + 0.621 * v, r - 0.574 * v, t * 0.502, 0.896)
        z = 0.483 * t
        q = replace(b, v=min(0.274 * w, v), h=min(h, 0.173 * t))
        return b, horizontal(regular('d', q), q, l + 0.571 * q.v, r - 0.341 * q.v, z, 0.886)
    if c in 'Ꟊꟊ':
        return b, horizontal(regular(key, b), b, l, r, t * 0.505, 0.753)
    if c in 'Ꟑꟑ':
        return b, insular_closed(b, t, -b.os if cap else b.desc)
    if c in 'ꟓꟕ':
        return b, double_bowl(b, c == 'ꟕ')
    if c in 'Ꟗꟗ':
        return b, scots(b, cap)
    if c in 'Ꟙꟙ':
        return b, hellenic.delta(replace(b, cap=t, xh=0.685 * t))
    if c in 'Ꟶꟶ':
        v = min(0.326 * w, v)
        z = 0.482 * t
        return b, [rect(r - v, 0, r, t), rect(l, z - 0.487 * h, r - 0.551 * v, z + 0.487 * h)]
    if c == 'ꟺ':
        t = b.cap
        v = min(v, 0.211 * w)
        h = min(h, 0.232 * t)
        return b, [
            rect(l, 0, l + v, t),
            rect(l, 0.0, r, h),
            rect(r - v, 0, r, t),
            rect(m - 0.494 * v, 0.558 * h, m + 0.494 * v, t),
        ]
    if c == 'ꟾ':
        return b, regular('I', replace(b, cap=1.118 * b.cap))
    if c == 'ꟿ':
        # This uncased epigraphic M stands on the capital line.
        t = b.cap
        # A double chevron with an extra entrance stroke at the left.
        # Both strokes continue gaining weight after the diagonals
        # reach the tightest part of the central notch.
        q = replace(b, l=l + 0.184 * w, v=min(v, 0.098 * w + 0.267 * v))
        d = 0.91 * q.v
        return b, [path((l, 0), (q.l, t), (q.l + d, t), (l + d, 0))] + latin.double_v(q, t)
    raise ValueError(c)
