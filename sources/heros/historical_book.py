"""Insular letters and medieval scribal abbreviations."""

from dataclasses import replace

from drawing import bar, mix, oval, path, rect, ring, transform
from extended import regular, reserve, turn
from figures import three
import latin


def is_sign(b, top, base, foot=True):
    """The loop joining the upright and the bar in IS and TUM."""
    l, r, w, v, h = b.l, b.r, b.span, b.v, b.h
    t = top - base
    v = min(v, 0.18 * w + 0.195 * v if foot else 0.235 * w)
    thick = min(v * 0.91, 0.184 * w)
    h = min(0.896 * h, 0.126 * t)
    a = l + 0.349 * w
    x = l + 0.693 * w
    y = top - 0.165 * t
    z = top - 0.361 * t
    if not foot:
        h = 0.913 * b.h
        z = b.xh - h
        y = 0.5 * (top + z)
    u = base + 0.223 * t
    d = l + 0.098 * w
    k = 0.641
    exterior = [
        (l, z + h),
        (a, z + h),
        (a, y),
        (a, mix(y, top, k), mix(a, x, 0.329), top, x, top),
        (mix(x, r, k), top, r, mix(y, top, k), r, y),
        (r, mix(y, z, k), mix(x, r, k), z, x, z),
        (a + v, z),
    ]
    if not foot:
        exterior += [(a + v, base), (a, base)]
    else:
        exterior += [
            (a + v, u),
            (a + v, mix(u, base, k), mix(d, a + v, 0.732), base, d, base),
            (l, base),
            (l, base + h),
            (d, base + h),
            (mix(d, a, 0.716), base + h, a, mix(u, base + h, k), a, u),
        ]
    return [
        path((l, z), *exterior, (a, z)),
        path(
            (a + v, z + h),
            (a + v, y),
            (a + v, mix(y, top - h, k), mix(x, a + v, k), top - h, x, top - h),
            (mix(x, r - thick, k), top - h, r - thick, mix(y, top - h, k), r - thick, y),
            (r - thick, mix(y, z + h, k), mix(x, r - thick, k), z + h, x, z + h),
            hole=True,
        ),
    ]


def broken_eight(b):
    l, r, w, m, t = b.l, b.r, b.span, b.mid, b.cap
    low = -b.os
    v = min(b.v, 0.247 * w)
    h = min(0.854 * b.h, 0.151 * t)
    x = l + 0.489 * w
    z = 0.496 * t
    y = 0.254 * t
    q = 0.768 * t
    p = l + 0.093 * w
    e = r - 0.064 * w
    k = 0.623
    return [
        path(
            (l, low),
            (m, low),
            (mix(m, r, k), low, r, mix(y, low, k), r, y),
            (r, mix(y, z, 0.548), mix(x + 0.632 * v, r, 0.489), z - 0.074 * t, x + 0.632 * v, z),
            (mix(x, e, 0.478), z + 0.083 * t, e, mix(q, z, 0.626), e, q),
            (e, mix(q, t, k), mix(x, e, k), t, x, t),
            (mix(x, p, k), t, p, mix(q, t, k), p, q),
            (p, mix(q, z, 0.587), mix(x, p, 0.438), z + 0.073 * t, x - 0.591 * v, z),
            (l + 0.041 * w, 0.319 * t),
            (l + 0.041 * w + 0.487 * v, 0.319 * t - 0.714 * h),
            (x, z - 0.657 * h),
            (
                mix(x, r - v, 0.489),
                z - 0.657 * h - 0.074 * t,
                r - v,
                mix(y, z - 0.657 * h, 0.548),
                r - v,
                y,
            ),
            (r - v, mix(y, low + h, k), mix(m, r - v, k), low + h, m, low + h),
            (l, low + h),
        ),
        path(
            (x, z + 0.786 * h),
            (mix(x, p + v, k), z + 0.786 * h + 0.074 * t, p + v, mix(q, z, 0.351), p + v, q),
            (p + v, mix(q, t - h, k), mix(x, p + v, k), t - h, x, t - h),
            (mix(x, e - v, k), t - h, e - v, mix(q, t - h, k), e - v, q),
            (
                e - v,
                mix(q, z, 0.382),
                mix(x, e - v, k),
                z + 0.786 * h + 0.081 * t,
                x,
                z + 0.786 * h,
            ),
            hole=True,
        ),
    ]


def crossed_exit(c, key, b):
    # Three placements. Lowercase rum takes the stroke on the ear, the
    # capital takes it on the leg. The others share the low exit.
    if c == 'ꝶ':
        key = 'R'
    if c == 'ꝲ':
        key = 'l'
    cs = regular(key, b)
    r, w, t, v, h = b.r, b.span, b.xh, b.v, b.h
    v = min(v, 0.327 * w)
    h = min(h, 0.177 * t)
    a = r - 0.567 * v
    z = 0
    dx = 132 + v * 0.488
    if c == 'ꝵ':
        a = r - 0.027 * w
        z = t + b.os - max(b.h, min(b.v, w * 0.506)) * 1.072
        h = t + b.os - z
        dx = 84 + v * 0.672
    if c == 'ꝲ':
        a = b.mid
    if c == 'ꝱ':
        a = r - 0.562 * v
    if c == 'ꝶ':
        a = r - 0.519 * v
    x = a + dx * 0.713
    d = 67 + 0.238 * v
    stroke = min(0.798 * v, 0.127 * b.cap)
    far = a + dx + 0.45 * stroke
    cs += [rect(a, z, far, z + h), bar(x - d * 0.477, z - d, x + d * 0.477, z + h + d, stroke)]
    return cs


def insular_g(b, t, d):
    l, r, w, m = b.l, b.r, b.span, b.mid
    v = min(b.v, 0.306 * w)
    h = min(0.939 * b.h, 0.135 * (t - d))
    unit = t - d
    z = d + 0.592 * unit
    y = d + 0.274 * unit
    p = l + 0.225 * w
    q = l + 0.791 * w
    btm = z - 0.447 * h
    u = t - 0.221 * unit
    k = 0.621
    # A horizontal cap over the open hook and a full descending loop.
    return [
        path(
            (l, t),
            (r, t),
            (r, t - h),
            (m, t - h),
            (mix(m, p + v, 0.646), t - h, p + v, mix(u, t - h, 0.692), p + v, u),
            (p + v, mix(u, z, 0.583), mix(q, p + v, 0.731), z + 0.037 * unit, m + 0.345 * v, z),
            (mix(m, r, 0.715), z - 0.047 * unit, r, mix(y, z, 0.673), r, y),
            (r, mix(y, d, k), mix(m, r, k), d, m, d),
            (mix(m, l, k), d, l, mix(y, d, k), l, y),
            (l, mix(y, btm, k), mix(m, l, 0.655), btm, m - 0.59 * v, btm),
            (p + 0.026 * w, z + 0.025 * unit, p, mix(u, z, 0.492), p, u),
            (p, mix(u, t - h, 0.485), p + 0.031 * w, t - h, p + 0.062 * w, t - h),
            (l, t - h),
        ),
        oval(l + v, d + h, r - v, z - 1.071 * h, k, hole=True),
    ]


def insular_d(b, upper):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    top = t if upper else b.xh + b.os
    v = min(v, 0.301 * w)
    h = min(h, 0.219 * top)
    x = l + 0.557 * w
    base = -b.os
    a = l + 0.096 * w if upper else l
    k = 0.619
    if upper:
        return ring(a, base, r, t, v, h, 0.621) + [rect(l, t - h, x, t)]
    # The long leftward exit is part of the top of the round.
    p = l + 0.164 * w
    return ring(l, base, r, top, v, h, k) + [bar(p, t - 0.019 * t, x, top - 0.512 * h, v * 0.926)]


def insular_t(b, t):
    l, r, w = b.l, b.r, b.span
    h = min(b.h, 0.223 * t)
    v = min(b.v, 0.269 * w)
    q = l + 0.127 * w
    p = l + 0.606 * w
    y = 0.474 * t
    low = -b.os
    k = 0.657
    return [
        path(
            (l, t),
            (r, t),
            (r, t - h),
            (p, t - h),
            (mix(p, q + v, k), t - h, q + v, mix(y, t - h, k), q + v, y),
            (q + v, mix(y, low + h, k), mix(p, q + v, k), low + h, p, low + h),
            (r, low + h),
            (r, low),
            (p, low),
            (mix(p, q, k), low, q, mix(y, low, k), q, y),
            (q, mix(y, t - h, 0.451), mix(p, q, 0.836), t - h, p - 0.223 * w, t - h),
            (l, t - h),
        )
    ]


def scribal(c, key, b):
    if c == 'ꝵ':
        # Even on the narrow r, the oblique through the ear needs its
        # full reach. Scale only the part that follows the shoulder.
        b = replace(b, w=round(1.258 * b.w + 94))
    if c in 'ꝱꝲꝳꝴꝶ':
        b = reserve(b, 0, 130 if c == 'ꝳ' else 205)
    if c in 'Ꝭꝭ':
        b = replace(b, l=0.062 * b.w, r=0.932 * b.w)
    if c in 'ꝪꝫꝮꝯꝰ':
        b = replace(b, r=b.r - 0.117 * b.w, w=round(0.883 * b.w))
    if c == 'ꝷ':
        b = replace(b, w=round(2.366 * b.w), r=b.r + b.w * 1.366)
    if c in 'Ꞃꞃ':
        b = reserve(b, 0, 111)
    l, r, w, a, m, v, h = b.l, b.r, b.span, b.xh, b.mid, b.v, b.h
    t = b.cap if c.isupper() else a
    if c in 'Ꝫꝫ':
        return b, three(b, b.desc if c == 'ꝫ' else -b.os, t + b.os)
    if c in 'Ꝭꝭ':
        return b, is_sign(b, b.cap, -b.os if c == 'Ꝭ' else b.desc)
    if c in 'Ꝯꝯꝰ':
        base = b.desc if c == 'ꝯ' else -b.os
        cs = con(b, base, t + b.os)
        if c == 'ꝰ':
            cs = transform(cs, xx=0.701, yy=0.763, y=b.cap - 0.754 * a)
            b = replace(b, w=round(0.712 * b.w))
        return b, cs
    if c in 'ꝱꝲꝳꝴꝵꝶ':
        return b, crossed_exit(c, key, b)
    if c == 'ꝷ':
        # The crossbar unites the t with the loop of a shorter IS.
        body = replace(b, r=l + 0.4 * w)
        post = replace(b, l=l + 0.427 * w)
        cs = regular('t', body) + is_sign(post, b.cap, 0, False)
        return b, cs + [rect(body.mid, a - 0.913 * h, post.mid, a)]
    if c == 'ꝸ':
        return b, broken_eight(b)
    if c in 'Ꝺꝺ':
        return b, insular_d(b, c == 'Ꝺ')
    if c in 'ꝻꝼꞄꞅ':
        v = min(v, 0.365 * w)
        s = replace(b, xh=t, v=v)
        depth = b.desc if c in 'Ꝼꝼ' else 0
        cs = regular('r', s) + [rect(l, depth, l + v, 0.251 * t)]
        if depth:
            cs += [rect(l + 0.379 * v, 0.314 * t, r - 0.095 * w, 0.314 * t + min(h, 0.196 * t))]
        return b, cs
    if c in 'ꝽꝾꝿ':
        base = -b.os if c != 'ꝿ' else b.desc
        cs = insular_g(b, t, base)
        if c in 'Ꝿꝿ':
            cs = turn(cs, b, t if c != 'ꝿ' else b.xh)
        return b, cs
    if c in 'Ꞁꞁ':
        if c == 'Ꞁ':
            return b, turn(regular('L', b), b, t)
        return b, [rect(m - min(v * 0.5, w * 0.329), b.desc, m + min(v * 0.5, w * 0.329), a)]
    if c in 'Ꞃꞃ':
        v = min(v, 0.312 * w)
        body = replace(b, xh=t, v=v)
        cs = latin.arch(body, down=0.14 * t)
        foot = latin.hook(l - 0.157 * w, -b.os, l + v, 0.284 * t, v, min(h, 0.184 * t))
        return b, cs + transform([foot], xx=-1, x=l + r) + [rect(l, b.desc, l + v, 0.012 * t)]
    if c in 'Ꞇꞇ':
        return b, insular_t(b, t)
    raise KeyError(c)


def con(b, base, top):
    """The terminal of CON turns inward but stops short of the bowl."""
    l, r, w, t, v, h = b.l, b.r, b.span, top - base, b.v, b.h
    v = min(v, 0.273 * w)
    h = min(h, 0.173 * t)
    x = l + 0.477 * w
    y = base + 0.697 * t
    z = base + 0.384 * t
    q = l + 0.343 * w
    a = r - v
    k = 0.632
    return [
        path(
            (r, y),
            (r, mix(y, top, k), mix(x, r, k), top, x, top),
            (mix(x, l, k), top, l, mix(y, top, k), l, y),
            (l, mix(y, z, k), mix(x, l, k), z, x, z),
            (l + 0.603 * w, z),
            (l + 0.603 * w, z + h),
            (x, z + h),
            (mix(x, l + v, k), z + h, l + v, mix(y, z + h, k), l + v, y),
            (l + v, mix(y, top - h, k), mix(x, l + v, k), top - h, x, top - h),
            (mix(x, a, k), top - h, a, mix(y, top - h, k), a, y),
            (a, base + 0.24 * t, mix(q, a, 0.626), base + h, q, base + h),
            (q, base),
            (mix(q, r, 0.734), base, r, base + 0.213 * t, r, y),
        )
    ]
