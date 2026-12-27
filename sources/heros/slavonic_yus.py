"""Little, big, closed and blended yuses. Joined and plain forms."""

from dataclasses import replace

from drawing import mix, path
from latin import bowl_and_stem, lowercase_a


def _pointed(ch, b, y, h):
    """Little yus and closed little yus have two different lower spaces."""
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    small = ch in 'ѦѨ'
    closed = ch in 'ꙘꙜ'
    v = min(1.052 * b.v, (0.174 if small else 0.218) * w + 0.064 * b.v)
    inner = min(0.927 * b.v, 0.171 * w)
    flat = min(v * 1.099, 0.266 * w)
    peak = t - min(1.161 * v, 0.281 * t)
    z = y + h
    outer = [(l, 0), (m - 0.518 * flat, t), (m + 0.482 * flat, t), (r, 0)]

    def edge(abs_y):
        return mix(l + v, m, abs_y / peak)

    top = path((edge(z), z), (m, peak), (l + r - edge(z), z), hole=True)
    a = edge(y)
    if closed:
        step = 0.936 * h
        return [
            path(*outer),
            top,
            path((edge(step), step), (a, y), (l + r - a, y), (l + r - edge(step), step), hole=True),
        ]
    arm = [(r - v, 0), (l + r - a, y)]
    if small:
        arm.extend(
            [(m + 0.5 * inner, y), (m + 0.5 * inner, 0), (m - 0.5 * inner, 0), (m - 0.5 * inner, y)]
        )
    return [path(*outer, *arm, (a, y), (l + v, 0)), top]


def _big(ch, b, y, h):
    """Farther apart at the base than at the shoulders. The blended form
    takes a second horizontal bar below the triangle and a short middle leg.
    """
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    blend = ch == 'Ꙛ'
    v = min(0.976 * b.v, 0.178 * w + 0.056 * b.v)
    d = min(0.927 * v, 0.171 * w)
    g = min(0.84 * h, 0.131 * t) if blend else h
    top = 0.569 * t if blend else y + h
    a = l + 0.111 * w
    e = r - 0.111 * w
    x = l + 0.348 * w
    low = 0.178 * t
    upper = low + 0.863 * g
    knee = m - 0.464 * d
    z = 0.353 * t
    k = min(0.209 * t, 1.214 * d)
    p = [
        (l, 0),
        (l + 0.101 * w, z),
        (l + 0.148 * w, mix(z, top, 0.761), mix(x, l, 0.23), top, x, top),
        (knee, top),
        (a, t - g * 0.856),
        (a, t),
        (e, t),
        (e, t - g * 0.856),
        (l + r - knee, top),
        (l + r - x, top),
        (r - 0.276 * w, top, r - 0.149 * w, mix(z, top, 0.759), r - 0.101 * w, z),
        (r, 0),
        (r - v, 0),
    ]
    inside = top - g
    peak = top + k * 0.634
    edge = a + 1.251 * d
    hole = path((edge, t - g), (e - 1.251 * d, t - g), (m, peak), hole=True)
    if blend:
        p.extend(
            [
                (r - v - 0.052 * w, low),
                (m + 0.5 * d, low),
                (m + 0.5 * d, 0),
                (m - 0.5 * d, 0),
                (m - 0.5 * d, low),
                (l + v + 0.052 * w, low),
                (l + v, 0),
            ]
        )
        side = l + v + 0.103 * w
        counter = path(
            (side, upper),
            (side + 0.022 * w, mix(upper, inside, 0.669), mix(m, side, 0.781), inside, m, inside),
            (
                mix(m, l + r - side, 0.781),
                inside,
                l + r - side - 0.022 * w,
                mix(upper, inside, 0.669),
                l + r - side,
                upper,
            ),
            hole=True,
        )
        return [path(*p), hole, counter]
    post = m - 0.5 * d
    z = 0.25 * t
    p += [
        (r - v - 0.071 * w, z),
        (
            r - v - 0.111 * w,
            inside - 0.035 * t,
            l + r - post + 0.083 * w,
            inside,
            l + r - post,
            inside,
        ),
        (l + r - post, 0),
        (post, 0),
        (post, inside),
        (post - 0.083 * w, inside, l + v + 0.111 * w, inside - 0.035 * t, l + v + 0.071 * w, z),
        (l + v, 0),
    ]
    return [path(*p), hole]


def _yn(b, upper):
    l, r, w, t = b.l, b.r, b.span, b.cap
    m = l + 0.53 * w
    v = min(b.v, 0.196 * w)
    d = min(1.047 * v, 0.204 * w)
    lip = -0.644 * b.os
    lower = -0.186 * t if upper else b.desc
    top = t - min(0.477 * t, 1.699 * v)
    a = m - 0.5 * v
    e = m + 0.5 * v
    h = min(0.941 * b.h, 0.225 * t)
    return [
        path(
            (l, lip),
            (l + 0.062 * w, lip),
            (l + 0.184 * w + 0.434 * v, lip, m - 0.159 * w + 0.19 * v, 0.262 * t, a, top),
            (a, lower),
            (e, lower),
            (e, top),
            (r - d, 0),
            (r, 0),
            (m + 0.521 * d, t),
            (m - 0.578 * d, t),
            (m - 0.151 * w - 0.714 * v, 0.341 * t, l + 0.169 * w, lip + h, l + 0.063 * w, lip + h),
            (l, lip + h),
        )
    ]


def yus(ch, upper, b):
    if ch == 'Ꙟ':
        return _yn(b, upper)
    link = ch in 'ѨѬꙜꙖ'
    if link:
        left = b.l + (0.309 if ch == 'Ꙗ' and not upper else 0.26) * b.span
        b1 = replace(b, l=left)
    else:
        b1 = b
    t = b.cap
    h = min(0.933 * b.h, (0.164 if ch in 'ѪѬ' else 0.169) * t)
    y = 0.512 * t - 0.5 * h
    if ch == 'Ꙗ' and not upper:
        # A true italic single-storey a and a roman double-storey a.
        b1 = replace(b1, r=b.r - 0.05 * b.span)
        if b.italic:
            glyph = bowl_and_stem(b1, right=True)
            reach = b1.l + 0.461 * b1.v
        else:
            glyph = lowercase_a(b1)
            y = 0.487 * (t + b.os) - 0.464 * min(b.h, 0.213 * (t + b.os))
            reach = b1.l + 0.402 * b1.span
    elif ch in 'ѪѬꙚ':
        glyph = _big(ch, b1, y, h)
        reach = b1.mid
    else:
        glyph = _pointed(ch, b1, y, h)
        reach = b1.mid
    if link:
        v = min(b.v, 0.191 * b.span)
        glyph.append(
            path(
                (b.l, 0),
                (b.l, t),
                (b.l + v, t),
                (b.l + v, y + h),
                (reach, y + h),
                (reach, y),
                (b.l + v, y),
                (b.l + v, 0),
            )
        )
    return glyph
