"""Komi letters for the Molodtsov alphabet and the reversed Ze."""

from dataclasses import replace

from cyrillic import el, soft
from drawing import mix, oval, path, transform
from figures import three
from latin import bowl_and_stem, capital
from slavonic_regional import shoulder, tail


def _de(upper, b, cap):
    if upper:
        return transform(soft(b), xx=-1, x=b.l + b.r)
    return bowl_and_stem(replace(b, cap=cap), ascender=True, right=True)


def _turn(b, x, y):
    """The right-hand member of Ԃ, Ԅ, Ԉ, Ԋ and Ԏ.

    Both arcs meet the shared vertical with a continuous tangent. All
    variants use the same return to the halfway line at the right.
    """
    t, r = b.cap, b.r
    v = min(b.v, 0.346 * (r - x))
    h = min(b.h, 0.224 * t)
    m = mix(x, r, 0.501)
    top = 0.581 * t
    base = -b.os
    k = 0.665
    return [
        (x + v, y),
        (x + v, mix(y, base + h, k), mix(m, x + v, k), base + h, m, base + h),
        (mix(m, r - v, k), base + h, r - v, mix(y, base + h, k), r - v, y),
        (r - v, top),
        (r, top),
        (r, y),
        (r, mix(y, base, k), mix(m, r, k), base, m, base),
        (mix(m, x, k), base, x, mix(y, base, k), x, y),
    ]


def _dje(upper, b, cap):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.193 * w), min(b.h, 0.209 * t)
    x = l + 0.454 * w
    y = 0.248 * t + 0.174 * h
    turn = _turn(replace(b, v=v), x, y)
    base = -b.os
    mid = l + 0.285 * w
    low = l + v
    top = 0.584 * t if upper else t + b.os
    c = mix(base, top, 0.49)
    k = 0.63
    tip = x + 0.443 * v
    # Lowercase d retains its full-height bowl. The capital has a low,
    # soft-sign bowl, with its own horizontal ledge.
    if upper:
        start = [(x, top), (mid, top)]
        f = base + h
        z = mix(f, top - h, 0.432)
        u = mix(low, x, 0.489)
        counters = [
            path(
                (x, z),
                (x, top - h),
                (u, top - h),
                (mix(u, low, k), top - h, low, mix(c, top - h, k), low, c),
                (low, mix(c, f, k), mix(u, low, k), f, u, f),
                (mix(u, x, 0.682), f, x, mix(z, f, 0.691), x, z),
                hole=True,
            )
        ]
    else:
        start = [(x, 0.819 * t), (mix(x, mid, 0.147), 0.93 * t, mix(mid, x, 0.667), top, mid, top)]
        counters = [oval(l + v, base + h, x, top - h, k, hole=True)]
    m = mix(x, r, 0.501)
    notch = 0.151 * t - 0.077 * h
    # Follow the outer curve of the return in reverse, meeting the small
    # notch directly so there is no seam where the two bowls touch.
    outer = []
    for i in range(len(turn) - 2, 0, -1):
        p = turn[i]
        end = turn[i - 1][-2:]
        outer.append(p[2:4] + p[:2] + end if len(p) == 6 else end)
    return [
        path(
            (x, cap),
            *start,
            (mix(mid, l, k), top, l, mix(c, top, k), l, c),
            (l, mix(c, base, k), mix(mid, l, k), base, mid, base),
            (mix(mid, tip, 0.573), base, mix(tip, mid, 0.188), base + 0.032 * t, tip, notch),
            (mix(tip, m, 0.191), base + 0.033 * t, mix(m, tip, 0.586), base, m, base),
            *outer,
            (x + v, cap),
        ),
        *counters,
    ]


def _ze(b, tail_only):
    """Z-shaped head and a lower stroke which turns to a straight stem."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = r - 0.139 * w if tail_only else l + 0.464 * w
    v, h = min(b.v, (0.261 if tail_only else 0.189) * w), min(b.h, 0.198 * t)
    x -= v if tail_only else 0
    q = replace(b, v=v)
    edge = x + v
    a = x + 0.879 * v
    c = mix(l, a, 0.486)
    d = mix(l, a, 0.268)
    mid = 0.521 * t
    z = 0.214 * t + 0.19 * h
    top = t + b.os
    lower = mid - 0.461 * h
    high = mid + 0.473 * h
    y = mix(high, top, 0.436)
    notch = a - (0.28 - 0.114 * b.dark) * (a - l)
    k = 0.645
    foot = [(edge, 0), (x, 0), (x, z)] if tail_only else _turn(q, x, z)[1:]
    cs = [
        path(
            (l, 0.922 * t),
            (mix(l, c, 0.247), 0.984 * t, mix(l, c, 0.642), top, c, top),
            (mix(c, a, k), top, a, mix(y, top, k), a, y),
            (a, mix(y, mid, 0.477), mix(notch, a, 0.652), mid + 0.041 * t, notch, mid),
            (mix(notch, edge, 0.673), mid - 0.044 * t, edge, mix(z, mid, 0.613), edge, z),
            *foot,
            (x, mix(z, lower, 0.679), mix(c, x, 0.65), lower, c, lower),
            (d, lower),
            (d, high),
            (c, high),
            (mix(c, a - v, 0.631), high, a - v, mix(y, high, 0.663), a - v, y),
            (a - v, mix(y, top - h, 0.672), mix(c, a - v, 0.654), top - h, c, top - h),
            (
                mix(l, c, 0.681),
                top - h,
                mix(l, c, 0.321),
                0.987 * t - h,
                l + 0.108 * (a - l),
                0.92 * t - h,
            ),
        )
    ]
    return cs + [tail(q, edge)] if tail_only else cs


def _komi_sje(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.thick, 0.282 * w), min(b.h, 0.216 * t)
    base, top = -b.os, t + b.os
    x, y = l + 0.532 * w, 0.491 * t
    lip = r - 0.073 * w
    z = 0.514 * t
    d = 0.909 * h
    k = 0.607
    j = x + 0.028 * w
    return [
        path(
            (lip, 0.927 * t),
            (mix(x, lip, 0.721), top - 0.014 * t, mix(x, lip, 0.39), top, x, top),
            (mix(x, l, 0.641), top, l, mix(y, top, k), l, y),
            (l, mix(y, base, 0.636), mix(x, l, k), base, x, base),
            (mix(x, r, 0.638), base, r, mix(z, base, k), r, z),
            (j, z),
            (j, z - d),
            (r - v, z - d),
            (r - v, mix(z - d, base + h, k), mix(x, r - v, 0.635), base + h, x, base + h),
            (mix(x, l + v, k), base + h, l + v, mix(y, base + h, 0.631), l + v, y),
            (l + v, mix(y, top - h, 0.628), mix(x, l + v, 0.62), top - h, x, top - h),
            (
                mix(x, lip, 0.357),
                top - h,
                mix(x, lip, 0.588),
                top - h - 0.013 * t,
                lip - 0.056 * w,
                0.924 * t - h,
            ),
        )
    ]


def _turned(ch, b, cursive):
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = l + (0.331 if ch == 'Ԏ' else 0.49) * w
    v = min(b.v, 0.321 * (r - x), 0.354 * (x - l))
    h = min(b.h, 0.222 * t)
    q = replace(b, v=v, h=h)
    y = 0.248 * t + 0.193 * h
    turn = _turn(q, x, y)
    if ch == 'Ԏ':
        end = r - 0.115 * w
        p = [(x, t - h), (l, t - h), (l, t), (end, t), (end, t - h), (x + v, t - h)]
        return [path(*p, *turn)]
    left = replace(q, r=x + v)
    if ch == 'Ԋ':
        stem = capital('H', left)[0]
    else:
        stem = (shoulder(left, t) if cursive else el(left))[0]
    for pt in stem.pts:
        if pt[0] >= x - 0.001 and abs(pt[1]) < 0.001:
            pt[1] = y + 0.044 * t
    join = path((x, y + 0.226 * t), (x + v, y + 0.226 * t), *turn)
    return [stem, join]


def komi(ch, upper, b, cap):
    if ch == 'Ԁ':
        return _de(upper, b, cap)
    if ch == 'Ԃ':
        return _dje(upper, b, cap)
    if ch in 'ԄԆ':
        return _ze(b, ch == 'Ԇ')
    if ch in 'ԈԊԎ':
        return _turned(ch, b, b.italic and not upper)
    if ch == 'Ԍ':
        return _komi_sje(b)
    if ch == 'Ԑ':
        return transform(three(b, -b.os, b.cap + b.os), xx=-1, x=b.l + b.r)
    raise KeyError(ch)
