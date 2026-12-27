"""Cyrillic text.

The oblique keeps the construction of the upright. Serbian italic switches
to the local forms through locl. Small letters have their own spacing, ink
budgets and baseline turns, even when the structure follows the capital.
"""

from dataclasses import replace

from drawing import mix, oval, path, rect, ring, transform
from figures import three
from hellenic import delta, greek_capital
from latin import arch, capital, hook, kay, lowercase_e, open_round, right_hole, small


def be(b):
    """Lowercase б. The flag grows out of the side of the bowl."""
    l, r, w, t, v, h = b.l, b.r, b.span, b.xh, min(b.thick, 0.322 * b.span), b.h
    x, y = b.mid, 0.474 * t
    top, base = 0.954 * t + b.os, -b.os
    end = r - 0.067 * w
    k = 0.608
    head = b.cap + 0.581 * b.os
    start = l + 0.38 * w
    lip = head - min(h, 0.202 * t)
    head_y = head - 0.092 * t
    # Keep air under the flag in the condensed display and caption cuts.
    a = l + 0.84 * v
    z = 0.743 * t
    return [
        path(
            (l, y),
            (l, head_y - 0.125 * t, l + 0.108 * w, head_y - 0.064 * t, start, head_y),
            (start + 0.188 * w, head_y + 0.046 * t, end - 0.182 * w, head - 0.054 * t, end, head),
            (end, lip),
            (
                end - 0.142 * w,
                lip - 0.046 * t,
                start + 0.253 * w,
                lip - 0.039 * t,
                start + 0.07 * w,
                lip - 0.081 * t,
            ),
            (
                mix(a, start + 0.07 * w, 0.304),
                lip - 0.122 * t,
                a + 0.032 * w,
                mix(z, lip, 0.245),
                a,
                z,
            ),
            (mix(x, a, 0.668), mix(z, top, 0.662), mix(x, a, 0.32), top, x + 0.042 * w, top),
            (mix(x, r, 0.623), top, r, mix(y, top, k), r, y),
            (r, mix(y, base, k), mix(x, r, k), base, x, base),
            (mix(x, l, k), base, l, mix(y, base, k), l, y),
        ),
        oval(l + v, base + h, r - v, top - h, k, hole=True),
    ]


def soft(b, hard=False, head=False):
    """Б Ь Ъ and the right-hand bowl of Љ Њ."""
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    a = l + 0.202 * w if hard else l
    v = min(v, 0.326 * (r - a))
    d = min(b.thick, 0.34 * (r - a))
    z = t * (0.554 if head else 0.594)
    h = min(h, 0.204 * t)
    x = mix(a, r, 0.561)
    k = 0.623
    y = z * 0.502
    e = r - 0.063 * w
    if head:
        upper = [(l, t), (e, t), (e, t - h), (l + v, t - h)]
    elif hard:
        upper = [(a, t - h), (l, t - h), (l, t), (a + v, t)]
    else:
        upper = [(l, t), (l + v, t)]
    return [
        path(
            (a, 0),
            *upper,
            (a + v, z),
            (x, z),
            (mix(x, r, k), z, r, mix(y, z, k), r, y),
            (r, mix(y, 0, k), mix(x, r, k), 0, x, 0),
        ),
        right_hole(a + v, h, r - d, z - 0.947 * h, min(x, r - d - 0.119 * (r - a)), k),
    ]


def ya(b):
    l, r, t, w, v, h = b.l, b.r, b.cap, b.span, b.v, min(b.h, 0.201 * b.cap)
    v = min(v, 0.331 * w)
    a = l + 0.041 * w
    x = r - 0.539 * w
    z = 0.423 * t
    k = 0.61
    y = mix(z, t, 0.505)
    d = min(1.213 * v, w * 0.383)
    shoulder = x + 0.046 * w
    cs = [
        path(
            (r, 0),
            (r, t),
            (x, t),
            (mix(x, a, k), t, a, mix(y, t, k), a, y),
            (a, mix(y, z, k), mix(x, a, k), z, x, z),
            (r - v, z),
            (r - v, 0),
        )
    ]
    join = z + 0.333 * h
    leg = path((l, 0), (l + d, 0), (shoulder + 0.514 * d, join), (shoulder - 0.437 * d, join))
    counter = right_hole(l + v, z + 0.936 * h, r - 0.052 * w - v, t - h, l + 0.509 * w, k)
    return cs + [leg] + transform([counter], xx=-1, x=l + r)


def el(b, join=False):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.326 * w)
    h = min(b.h, 0.241 * t)
    d = l + 0.204 * w
    u = min(v * 0.961, 0.291 * w)
    x = l + 0.039 * w
    low = -0.476 * b.os
    if join:
        return [
            path(
                (l, 0),
                (l + 0.115 * w, 0.193 * t, d, 0.558 * t, d, t),
                (r, t),
                (r, 0),
                (r - v, 0),
                (r - v, t - h),
                (d + u, t - h),
                (d + u, 0.562 * t, l + 0.123 * w + u, 0.193 * t, l + 1.062 * u, 0),
            )
        ]
    return [
        path(
            (l, low),
            (x, low),
            (d + 0.657 * u, low, d + 0.833 * u, t * 0.225, d + u, t - h),
            (r - v, t - h),
            (r - v, 0),
            (r, 0),
            (r, t),
            (d, t),
            (d - 0.034 * w, t * 0.317, d - 0.051 * w, low + 0.962 * h, x, low + 0.962 * h),
            (l, low + 0.962 * h),
        )
    ]


def de(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    h = min(b.h, 0.216 * t)
    tail = max(b.desc, -min(156, 0.265 * t))
    v = min(b.v * 0.947, w * 0.21)
    a, d = l + 0.1 * w, r - 0.109 * w
    body = replace(b, l=a, r=d, v=min(b.v, 0.284 * w))
    return el(body, True) + [
        path(
            (l, tail),
            (l, h),
            (r, h),
            (r, tail),
            (r - v, tail),
            (r - v, 0),
            (l + v, 0),
            (l + v, tail),
        )
    ]


def zhe(b):
    """Two diagonal pairs, with a small flat in the waist of each."""
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    v = min(b.v * 0.958, 0.209 * w)
    d = min(v * 1.193, w * 0.225)
    h = min(0.879 * b.h, 0.206 * t)
    z = 0.523 * t
    a = m + 0.037 * w + 0.407 * v
    s = m + 0.31 * v
    arm = path(
        (s, z - h * 0.5),
        (a, z - h * 0.5),
        (r - d, 0),
        (r, 0),
        (a + d * 0.83, z + 0.044 * h),
        (r - 0.018 * w, t),
        (r - 0.018 * w - d, t),
        (a, z + h * 0.5),
        (s, z + h * 0.5),
    )
    return [arm, rect(m - v / 2, 0, m + v / 2, t), *transform([arm], xx=-1, x=l + r)]


def sha(ch, b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    middle = ch in 'ШЩ'
    tail = ch in 'ЩЦ'
    d = r - (0.092 if middle else 0.117) * w if tail else r
    depth = max(b.desc, -min(156, 0.265 * t))
    h = min(b.h, 0.241 * t)
    v = min(b.v, (d - l) * (0.245 if middle else 0.338))
    x = (l + d) * 0.5
    p = [(l, t), (l + v, t), (l + v, h)]
    if middle:
        p.extend([(x - 0.5 * v, h), (x - 0.5 * v, t), (x + 0.5 * v, t), (x + 0.5 * v, h)])
    p.extend([(d - v, h), (d - v, t), (d, t)])
    if tail:
        p.extend([(d, h), (r, h), (r, depth), (r - 0.946 * v, depth), (r - 0.946 * v, 0)])
    elif ch == 'Џ':
        p.extend(
            [
                (r, 0),
                (m + 0.481 * v, 0),
                (m + 0.481 * v, depth),
                (m - 0.481 * v, depth),
                (m - 0.481 * v, 0),
            ]
        )
    else:
        p.append((r, 0))
    return [path((l, 0), *p)]


def che(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, w * 0.331)
    h = min(b.h, 0.215 * t)
    x = l + 0.442 * w
    y = 0.69 * t
    edge = r - v
    lower = 0.389 * t
    z = lower + 0.071 * t
    return [
        path(
            (l, t),
            (l, y),
            (l, mix(y, lower, 0.702), mix(x, l, 0.729), lower, x, lower),
            (mix(x, edge, 0.41), lower, mix(x, edge, 0.776), mix(z, lower, 0.476), edge, z),
            (edge, 0),
            (r, 0),
            (r, t),
            (edge, t),
            (edge, z + h),
            (
                mix(x, edge, 0.732),
                mix(z, lower, 0.452) + h,
                mix(x, edge, 0.455),
                lower + h,
                x + 0.026 * v,
                lower + h,
            ),
            (mix(x, l + v, 0.684), lower + h, l + v, mix(y, lower + h, 0.641), l + v, y),
            (l + v, t),
        )
    ]


def u_cap(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    d = min(b.v * 1.096, 0.311 * w)
    h = min(b.h, 0.224 * t)
    bottom = -0.482 * b.os
    a = l + 0.058 * w
    x = l + 0.166 * w
    y = (0.174 + 0.108 * b.dark) * t
    j = l + 0.449 * w - 0.346 * d
    outer = j + d
    slope = (r - outer) / (t - y)
    # Intersect the two straight inside edges before the leg turns into
    # a hook. The fork moves up as the two diagonals get thicker.
    rise = d / (w - d) * (0.995 - 0.143 * b.dark)
    fork = mix(j, r - d, rise)
    # Match the slope of the right-hand diagonal at the outside join.
    # There is less vertical space in the turn on the inside of the leg.
    reach = min(0.697 * (outer - x), 0.664 * (y - bottom) * slope)
    inner = min(0.626 * (j - x), 0.691 * (y - bottom - h) * slope)
    return [
        path(
            (l, t),
            (l + d, t),
            (fork, mix(y, t, rise)),
            (r - d, t),
            (r, t),
            (outer, y),
            (outer - reach, y - reach / slope, mix(x, outer, 0.408), bottom, x, bottom),
            (a, bottom),
            (a, bottom + h),
            (x, bottom + h),
            (mix(x, j, 0.466), bottom + h, j - inner, y - inner / slope, j, y),
        )
    ]


def ef(b, cap):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    wide = t > b.xh
    v = min(b.v, 0.243 * w)
    h = min(b.h, t * 0.207)
    a = m - 0.483 * v
    d = m + 0.483 * v
    base = t * 0.091 if wide else -b.os
    top = t * 0.908 if wide else t + b.os
    lo = -0.034 * t if wide else b.desc
    hi = t * 1.038 if wide else cap
    if wide:
        # A single outer sweep, with a stroke through the counter. This
        # keeps the joins light and flat on both sides of the stem.
        return ring(l, base, r, top, min(b.thick, 0.237 * w), h, 0.637, 0.624) + [
            rect(a, lo, d, hi)
        ]
    # The lowercase has independent bowls. Branch each just inside the
    # upright, leaving a notch at both shoulders and beside both feet.
    v = min(b.v, 0.199 * w)
    d = m + 0.5 * v
    x = m + 0.216 * w
    top = t + b.os
    base = -b.os
    h = min(0.959 * b.h, t * 0.213)
    v1 = min(b.thick, 0.207 * w)
    k = 0.608
    join = 0.289 - 0.052 * b.dark
    hi = top - (top - base) * join
    bot = base + (top - base) * join
    y = 0.488 * t
    side = [
        path(
            (d - 0.247 * v, hi),
            (d - 0.247 * v, bot),
            (d + 0.269 * (x - d), mix(bot, base, 0.663), x - 0.638 * (x - d), base, x, base),
            (mix(x, r, k), base, r, mix(y, base, k), r, y),
            (r, mix(y, top, k), mix(x, r, k), top, x, top),
            (x - 0.581 * (x - d), top, d + 0.273 * (x - d), mix(hi, top, 0.65), d - 0.247 * v, hi),
        ),
        oval(d, base + h, r - v1, top - h, 0.601, hole=True),
    ]
    return [rect(m - 0.5 * v, b.desc, d, cap), *side, *transform(side, xx=-1, x=l + r)]


def djerv(b, upper, tail):
    l, r, w = b.l, b.r, b.span
    x = l + (0.231 if upper else 0.139) * w
    v = min(b.v, 0.271 * w)
    h = min(b.h, 0.177 * b.cap)
    # The small cap shares its top line with the x-height. Its arch must
    # sit independently below the overhanging arm, even in heavy grades.
    t = (
        min(0.868 * b.xh, b.cap - h - b.os - 0.072 * b.cap)
        if upper
        else min(0.907 * b.xh, b.cap - 2.27 * min(97, b.h * 0.902) - 68)
    )
    body = replace(b, l=x, v=v, xh=t)
    if upper:
        bar = rect(l, b.cap - h, r - 0.182 * w, b.cap)
    else:
        z = 0.832 * b.cap
        half = min(0.414 * h, 49)
        shift = 0.064 * b.cap
        bar = path(
            (l, z - half - shift),
            (l, z + half - shift),
            (x + 0.458 * w, z + half),
            (x + 0.458 * w, z - half),
        )
    if tail:
        end = r - 0.441 * w
        low = b.desc
        base = 0.33 * min(v, 0.172 * t)
        p = arch(body, tall=True, down=base)
        p.append(hook(end, low, r, t * 0.371, v, h))
    else:
        p = arch(body, tall=True)
    return p + [bar]


def cyrillic(ch, b):
    upper = ch.isupper()
    c = ch.upper()
    l, r, w, m = b.l, b.r, b.span, b.mid
    t = b.cap if upper else b.xh
    v = min(b.v, 0.341 * w)
    h = min(b.h, 0.239 * t)
    q = replace(b, cap=t, v=v, h=h)
    if c == 'Б':
        if upper:
            return soft(q, head=True)
        return delta(b) if b.variant == 'serbian' else be(b)
    if c in 'ГҐ':
        cs = greek_capital('Γ', q)
        if c == 'Ґ':
            cs.append(rect(r - v, t - 0.49 * h, r, t + min(141, 0.284 * t)))
        return cs
    if c == 'Д':
        return de(q)
    if c == 'Ж':
        return zhe(q)
    if c == 'З':
        return three(b, -b.os, t + b.os)
    if c == 'И':
        return transform(capital('N', q), xx=-1, x=l + r)
    if c == 'К':
        return kay(q, t)
    if c == 'Л':
        return el(q)
    if c == 'У':
        return u_cap(q)
    if c in 'ЦШЩЏ':
        return sha(c, q)
    if c == 'Ч':
        return che(q)
    if c in 'ЬЪ':
        return soft(q, hard=c == 'Ъ')
    if c == 'Ы':
        a = replace(q, r=r - 0.284 * w)
        v = min(v, 0.224 * w)
        return soft(a) + [rect(r - v, 0, r, t)]
    if c in 'ЄЭ':
        cs = open_round(q, -q.os, t + q.os) + [
            rect(l + 0.639 * v, 0.506 * t - 0.474 * h, l + 0.623 * w, 0.506 * t + 0.474 * h)
        ]
        return transform(cs, xx=-1, x=l + r) if c == 'Э' else cs
    if c == 'Ю':
        v = min(v, 0.225 * w)
        a = l + 0.289 * w
        z = 0.505 * t
        return [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, z + 0.5 * h),
                (a + 0.533 * v, z + 0.5 * h),
                (a + 0.533 * v, z - 0.5 * h),
                (l + v, z - 0.5 * h),
                (l + v, 0),
            )
        ] + ring(a, -b.os, r, t + b.os, min(q.thick, (r - a) * 0.325), h, 0.597, 0.604)
    if c == 'Я':
        return ya(q)
    if c == 'В':
        return capital('B', q)
    if c == 'М':
        return capital('M', q)
    if c == 'Н':
        return capital('H', q)
    if c == 'П':
        return greek_capital('Π', q)
    if c == 'Т':
        return capital('T', q)
    if c == 'Ф':
        return ef(q, b.cap)
    if c in 'ЉЊ':
        v = min(v, 0.212 * w)
        j = l + 0.491 * w
        first = replace(q, r=j + 0.452 * v, v=v)
        last = replace(q, l=j - 0.548 * v, v=v)
        cs = el(first) if c == 'Љ' else capital('H', first)
        return cs + soft(last)
    if c in 'ЂЋ':
        return djerv(b, upper, c == 'Ђ')
    if c == 'Һ':
        return arch(replace(q, xh=0.704 * t), tall=True)
    if c in 'ӨѲ':
        g = ring(l, -b.os, r, t + b.os, min(b.thick, 0.331 * w), h, 0.587, 0.595)
        if c == 'Ө':
            return g + [
                rect(l + 0.654 * v, 0.503 * t - 0.449 * h, r - 0.654 * v, 0.503 * t + 0.449 * h)
            ]
        # The old Cyrillic fita has a sinuous crossbar. Let its ends
        # disappear into the bowl before the stroke turns sharply.
        z = 0.503 * t
        a = min(t * (0.058 - 0.017 * b.dark), 0.081 * (w - 1.6 * v))
        p, qx = l + 0.548 * v, r - 0.548 * v
        s = mix(p, qx, 0.238)
        e = l + r - s
        lo = z - 0.429 * h
        hi = z + 0.429 * h
        d = 0.613 * (s - p)
        c1 = mix(s, e, 0.364)
        c2 = mix(s, e, 0.636)
        return g + [
            path(
                (p, hi - 0.22 * a),
                (p + d, hi + a, s - d * 0.61, hi + a, s, hi + a),
                (c1, hi + a, c2, hi - a, e, hi - a),
                (e + 0.61 * d, hi - a, qx - d, hi - a, qx, hi + 0.22 * a),
                (qx, lo + 0.22 * a),
                (qx - d, lo - a, e + 0.61 * d, lo - a, e, lo - a),
                (c2, lo - a, c1, lo + a, s, lo + a),
                (s - 0.61 * d, lo + a, p + d, lo + a, p, lo - 0.22 * a),
            )
        ]
    if c in 'ƏӘ':
        return transform(lowercase_e(replace(q, xh=t)), xx=-1, yy=-1, x=l + r, y=t)
    if c in 'ҮҰ':
        v = min(v, 0.309 * w)
        d = min(1.117 * v, w * 0.329)
        y = 0.367 * t if upper else -0.052 * t
        bottom = 0 if upper else b.desc
        cs = [
            path(
                (l, t),
                (l + d, t),
                (m, y + v * 0.93),
                (r - d, t),
                (r, t),
                (m + v / 2, y),
                (m + v / 2, bottom),
                (m - v / 2, bottom),
                (m - v / 2, y),
            )
        ]
        if c == 'Ұ':
            z = mix(bottom, y, 0.795)
            cs.append(rect(l + 0.226 * w, z - 0.423 * h, r - 0.226 * w, z + 0.423 * h))
        return cs
    raise KeyError(ch)


def extended(ch, b):
    """Descender and stroke shapes of the modern regional alphabets."""
    root = dict(zip("ҒғҖҗҘҙҚқҢңҪҫҬҭҲҳҶҷ", "ΓΓЖжЗзKкHнCcTтXxЧч"))[ch]
    t = b.cap if ch.isupper() else b.xh
    l, r, w, v, h = b.l, b.r, b.span, b.v, b.h
    v = min(v, w * 0.274)
    tail = -min(156, 0.265 * t)
    if ch in "Ғғ":
        a = l + 0.142 * w
        y = 0.483 * t
        return greek_capital('Γ', replace(b, l=a, cap=t)) + [
            rect(l, y - 0.433 * h, r - 0.212 * w, y + 0.433 * h)
        ]
    if ch in 'ҪҫҘҙ':
        cs = open_round(b, -b.os, t + b.os) if ch in 'Ҫҫ' else three(b, -b.os, t + b.os)
        return cs + [rect(b.mid - v * 0.462, -min(152, 0.27 * t), b.mid + v * 0.462, 0.541 * h)]
    dx = min(0.128 * w, 0.789 * v + 18)
    if ch in 'Ҭҭ':
        cs = capital('T', replace(b, cap=t))
        x = b.mid + v * 0.5
    else:
        body = replace(b, r=r - dx)
        if root in 'KHX':
            cs = capital(root, body)
        elif root == 'x':
            cs = small(root, body)
        else:
            cs = cyrillic(root, body)
        x = r - dx
    y = min(0.841 * h, 0.118 * t + 0.18 * h) if ch == 'ҳ' else min(0.841 * h, 0.16 * t)
    edge = x + dx
    if ch in 'ҖҗҚқҲҳ':
        ext = path(
            (x - 1.11 * v, y),
            (edge, y),
            (edge, tail),
            (edge - 0.891 * v, tail),
            (edge - 0.891 * v, 0),
            (x - 0.615 * v, 0),
        )
    else:
        ext = path(
            (x - 0.536 * v, y),
            (edge, y),
            (edge, tail),
            (edge - 0.891 * v, tail),
            (edge - 0.891 * v, 0),
            (x - 0.536 * v, 0),
        )
    return cs + [ext]


def serbian(ch, b):
    if ch == 'б':
        return delta(b)
    if ch == 'д':
        return small('g', b)
    if ch == 'г':
        cs = small('i', replace(b, variant='dotless'))
    else:
        # Serbian italic п and т turn their arches under the line.
        cs = transform(arch(b, 2 if ch == 'т' else 1), xx=-1, yy=-1, x=b.l + b.r, y=b.xh)
    z = (b.xh + b.cap) * 0.5
    half = min(0.417 * b.h, 0.282 * (b.cap - b.xh))
    left = b.l if ch != 'г' else b.mid - 0.416 * b.w
    return cs + [rect(left, z - half, b.w - left, z + half)]
