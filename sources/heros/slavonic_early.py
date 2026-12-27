"""Early verticals, open letters, and single-case historical variants."""

from dataclasses import replace

from cyrillic import cyrillic, de, el, sha
from drawing import mix, path, rect, ring, transform
from latin import capital, cup, small


def _open(ch, b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    iota = ch == 'Ѥ'
    a = l + 0.298 * w if iota else l
    v = min(b.thick, 0.307 * (r - a))
    h = min(b.h, 0.212 * t)
    top = t + b.os
    base = -b.os
    x = mix(a, r, 0.592)
    if ch == 'Ҁ':
        x = min(x, r - 0.187 * w - v)
    y = 0.491 * t
    lip = r - 0.017 * w
    k = 0.621
    p = [
        (lip, 0.925 * t),
        (mix(lip, x, 0.27), top - 0.016 * t, mix(lip, x, 0.537), top, x, top),
        (mix(x, a, k), top, a, mix(y, top, 0.64), a, y),
        (a, mix(y, base, 0.65), mix(x, a, k), base, x, base),
    ]
    if ch == 'Ҁ':
        edge = r - 0.134 * w
        p.extend(
            [
                (edge - v, base),
                (edge - v, b.desc),
                (edge, b.desc),
                (edge, 0.093 * t + h),
                (mix(edge, x, 0.237), h + 0.034 * t, mix(edge, x, 0.586), base + h, x, base + h),
            ]
        )
    else:
        p.extend(
            [
                (mix(x, r, 0.474), base, mix(x, r, 0.756), base + 0.027 * t, r, 0.075 * t),
                (r, 0.073 * t + h),
                (mix(r, x, 0.285), base + h + 0.027 * t, mix(r, x, 0.529), base + h, x, base + h),
            ]
        )
    p.extend(
        [
            (mix(x, a + v, k), base + h, a + v, mix(y, base + h, 0.653), a + v, y),
            (a + v, mix(y, top - h, 0.63), mix(x, a + v, k), top - h, x, top - h),
            (
                mix(x, lip, 0.391),
                top - h,
                mix(x, lip, 0.638),
                top - h - 0.021 * t,
                lip - 0.069 * (r - a),
                0.921 * t - h,
            ),
        ]
    )
    if not iota:
        return [path(*p)]
    v = min(b.v, 0.198 * w)
    z = 0.511 * t
    return [
        path(*p),
        path(
            (l, 0),
            (l, t),
            (l + v, t),
            (l + v, z + 0.461 * h),
            (r - 0.134 * w, z + 0.461 * h),
            (r - 0.134 * w, z - 0.461 * h),
            (l + v, z - 0.461 * h),
            (l + v, 0),
        ),
    ]


def _psi(b, upper, cap):
    top = b.cap
    bottom = 0.271 * top if upper else -b.os
    high = top if upper else 0.947 * top
    v = min(b.v, 0.219 * b.span)
    mid = b.mid
    cs = cup(replace(b, v=v), bottom, high)
    return cs + [rect(mid - 0.475 * v, 0 if upper else b.desc, mid + 0.475 * v, cap + 0.21 * b.os)]


def _uk(b, upper):
    l, r, w = b.l, b.r, b.span
    edge = l + (0.574 if upper else 0.493) * w
    start = edge + 0.033 * w
    p = replace(b, r=edge)
    cs = capital('O', p) if upper else small('o', p)
    q = replace(b, l=start, v=min(b.v, 0.306 * (r - start)), xh=b.cap * 0.747 if b.small else b.xh)
    return cs + small('y', q)


def _iota(b, upper):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, (0.394 if upper else 0.591) * w)
    h = min(b.h, 0.199 * t)
    x = l + (0.204 if upper else 0.119) * w
    y = 0.237 * t
    a = x + v
    c = mix(a, r, 0.563)
    base = -b.os
    if upper:
        head = [
            (x, t - 0.822 * h),
            (l, t - 0.57 * h),
            (l, t),
            (r - 0.167 * w, t),
            (r - 0.167 * w, t - 0.569 * h),
            (a, t - 0.828 * h),
        ]
    else:
        head = [(x, t), (a, t)]
    return [
        path(
            (x, y),
            *head,
            (a, y),
            (a, mix(y, base + h, 0.656), mix(c, a, 0.647), base + h, c, base + h),
            (
                mix(c, r, 0.44),
                base + h,
                r - 0.065 * w,
                base + h + 0.007 * t,
                r,
                base + h + 0.02 * t,
            ),
            (r, base + 0.019 * t),
            (r - 0.07 * w, base + 0.007 * t, mix(c, r, 0.449), base, c, base),
            (mix(c, x, 0.662), base, x, mix(y, base, 0.671), x, y),
        )
    ]


def _djerv(b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    v = min(b.v, 0.272 * w)
    h = min(b.h, 0.171 * t)
    top = 0.612 * t
    z = 0.274 * t
    y = 0.802 * t
    d = 0.852 * v
    k = 0.662
    return [
        path(
            (l, 0),
            (l, z),
            (l, mix(z, top, k), mix(m, l, k), top, m, top),
            (mix(m, r, k), top, r, mix(z, top, k), r, z),
            (r, 0),
            (r - v, 0),
            (r - v, z),
            (r - v, mix(z, top - h, k), mix(m, r - v, k), top - h, m, top - h),
            (mix(m, l + v, k), top - h, l + v, mix(z, top - h, k), l + v, z),
            (l + v, 0),
        ),
        rect(m - 0.5 * d, top - 0.539 * h, m + 0.5 * d, t),
        rect(l + 0.105 * w, y - 0.451 * h, r - 0.105 * w, y + 0.451 * h),
    ]


def _soft(ch, b):
    edge = b.r - (0.199 if ch == 'Ꙧ' else 0.241) * b.span
    body = replace(b, r=edge)
    end = b.r
    t = b.cap
    if ch == 'Ꙣ':
        cs = de(body)
        h = min(b.h, 0.216 * t)
    elif ch == 'Ꙥ':
        cs = el(body)
        h = min(b.h, 0.241 * t)
    else:
        cs = capital('M', body)
        h = min(b.h, 0.216 * t)
    # Continue the top horizontal of the existing contour. This keeps
    # the long edge straight through quadratic rounding in small caps.
    stem = cs[0]
    index = max((i for i, p in enumerate(stem.pts) if p[1] == t), key=lambda i: stem.pts[i][0])
    x = stem.pts[index][0]
    stem.pts[index : index + 1] = [[end, t], [end, t - h], [x, t - h]]
    stem.on[index : index + 1] = [True, True, True]
    return cs


def _single(ch, b, cap):
    l, r, w, t = b.l, b.r, b.span, b.cap
    if ch == 'ᲁ':
        cs = de(b)
        for c in cs:
            for p in c.pts:
                if p[1] < 0:
                    p[1] = b.desc
        return cs
    if ch == 'ᲂ':
        v = min(b.thick, 0.333 * w)
        return ring(l, -b.os, r, t + b.os, v, b.h, 0.643, 0.668)
    if ch == 'ᲃ':
        return _open(ch, b)
    if ch == 'ᲄ':
        v = min(b.v, 0.354 * w)
        h = min(b.h, 0.202 * cap)
        return [
            path(
                (l, cap),
                (r, cap),
                (r - 0.265 * w, 0),
                (r - 0.265 * w - v, 0),
                (r - v - 0.265 * w * h / cap, cap - h),
                (l, cap - h),
            )
        ]
    if ch == 'ᲅ':
        return transform(sha('Ш', b), yy=-1, y=t)
    raise KeyError(ch)


def early(ch, upper, b, cap):
    if ch in 'ѤҀ':
        return _open(ch, b)
    if ch == 'Ѱ':
        return _psi(b, upper, cap)
    if ch == 'Ѹ':
        return _uk(b, upper)
    if ch == 'Ꙇ':
        return _iota(b, upper)
    if ch == 'Ꙉ':
        return _djerv(b)
    if ch == 'Ꙕ':
        return transform(cyrillic('Ю', b), xx=-1, x=b.l + b.r)
    if ch == 'Ꙡ':
        return transform(sha('Ц', b), xx=-1, x=b.l + b.r)
    if ch in 'ꙢꙤꙦ':
        return _soft(ch, b)
    return _single(ch, b, cap)
