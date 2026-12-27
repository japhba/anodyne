"""Joined letters built around Cyrillic de, el, er, che, ya and ka."""

from dataclasses import replace

from cyrillic import de, el, ya
from drawing import mix, path, transform
from latin import bowl_and_stem, capital, diagonal_cross, lowercase_e, right_hole


def _lha(b, cursive):
    l, r, w, t = b.l, b.r, b.span, b.cap
    x = l + 0.361 * w
    a = x + 0.03 * (r - x)
    h = min(0.976 * b.h, 0.238 * t)
    v = min(b.v, 0.187 * w)
    d = l + 0.198 * w
    u = 0.94 * v
    base = -0.623 * b.os
    end = a + min(0.866 * v, 0.146 * w)
    if cursive:
        start = [
            (a, t),
            (a - 0.174 * w, t, l + 0.104 * w, mix(base, t, 0.201), l + 0.049 * w, base + h),
            (l, base + h),
            (l, base),
            (l + 0.061 * w, base),
            (l + 0.198 * w, base, l + 0.219 * w + u, t - h, a, t - h),
        ]
    else:
        inside = l + min(0.213 * w, 0.137 * w + 0.711 * u)
        start = [
            (d, t),
            (d - 0.015 * w, mix(base, t, 0.418), l + 0.133 * w, base + h, l + 0.046 * w, base + h),
            (l, base + h),
            (l, base),
            (l + 0.051 * w, base),
            (inside, base, d + 0.942 * u, 0.37 * t, d + u, t - h),
        ]
    return [path(*start, (end, t - h), (end, t)), *diagonal_cross(replace(b, l=x, v=v), t)]


def _rha(b, upper):
    l, r, w, t = b.l, b.r, b.span, b.cap
    edge = l + (0.612 if upper else 0.613) * w
    v = min(b.v, 0.211 * w)
    q = replace(b, r=edge, v=v)
    p = capital('P', q) if upper else bowl_and_stem(q, descender=True)
    y = (0.588 if upper else 0.512) * t
    h = min(0.84 * b.h, 0.167 * t)
    start = edge - 0.523 * v - (0.049 if upper else 0.022) * w
    d = min(v * 1.142, 0.208 * w)
    return p + [
        path(
            (start, y - 0.598 * h),
            (start, y + 0.379 * h),
            (r - 0.015 * w - d, t),
            (r - 0.018 * w, t),
            (start + 0.966 * d, y + 0.052 * h),
            (r, 0),
            (r - d, 0),
        )
    ]


def _yae(b, upper):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.185 * w)
    h = min(b.h, 0.203 * t)
    if upper:
        x = l + 0.55 * w
        p = ya(replace(b, r=x, v=v, h=h))
        return p + capital('E', replace(b, l=x - v, v=v, h=h))
    a = l + 0.458 * w
    y = 0.522 * t
    top = t
    mid = y - 0.461 * h
    d = l + 0.036 * w
    x = mix(l, a, 0.588)
    c = mix(mid, top, 0.513)
    end = a + 0.42 * v
    join = a - 0.417 * v
    k = 0.643
    bowl = path(
        (end, top),
        (x, top),
        (mix(x, d, k), top, d, mix(c, top, k), d, c),
        (d, mix(c, mid, k), mix(x, d, k), mid, x, mid),
        (end, mid),
    )
    hole = right_hole(d + v, mid + 0.924 * h, join, top - h, mix(d + v, join, 0.46), k)
    hole = transform([hole], xx=-1, x=d + v + join)[0]
    # The right edge of the counter must stay inside the central stem.
    body = replace(b, l=a, v=v, h=h)
    if not b.italic:
        leg = path(
            (l, 0),
            (l + min(1.19 * v, 0.22 * w), 0),
            (x + 0.381 * v, mid + 0.25 * h),
            (x - 0.716 * v, mid + 0.25 * h),
        )
        return [bowl, hole, leg, *lowercase_e(body)]
    # A bent lower leg and rolled eye are special to the oblique я+е.
    leg = path(
        (l, 0),
        (l + 0.061 * w, 0),
        (l + 0.232 * w, 0, l + 0.167 * w + 0.599 * v, mid, x + 0.302 * v, mid),
        (x + 0.179 * v, mid + 0.43 * h),
        (x - 0.389 * v, mid + 0.43 * h),
        (l + 0.136 * w, mid + 0.223 * h, l + 0.135 * w, 0.884 * h, l + 0.037 * w, 0.884 * h),
        (l, 0.884 * h),
    )
    top = t + b.os
    z = 0.748 * t
    base = -b.os
    m = mix(a, r, 0.524)
    x = mix(a, r, 0.464)
    cap = min(v, 0.188 * w)
    strike = mid + 0.924 * h
    left = a + cap
    start = a + 0.15 * v
    foot = r - 0.032 * w
    rise = 0.081 * t
    eye = path(
        (start, strike),
        (start, mix(strike, top, k), mix(m, start, k), top, m, top),
        (mix(m, r, k), top, r, mix(z, top, k), r, z),
        (r, mix(z, mid, k), mix(x, r, k), mid, x, mid),
        (left, mid),
        (left, mix(mid, base + h, 0.695), mix(m, left, k), base + h, m, base + h),
        (mix(m, foot, 0.47), base + h, mix(m, foot, 0.777), rise + h - 0.034 * t, foot, rise + h),
        (foot, rise),
        (mix(m, foot, 0.761), rise - 0.071 * t, mix(m, foot, 0.47), base, m, base),
        (mix(m, a, k), base, a, mix(mid, base, k), a, mid),
    )
    hole2 = path(
        (left, strike),
        (left, mix(strike, top - h, k), mix(m, left, k), top - h, m, top - h),
        (mix(m, r - cap, k), top - h, r - cap, mix(z, top - h, k), r - cap, z),
        (r - cap, mix(z, strike, k), mix(x, r - cap, k), strike, x, strike),
        hole=True,
    )
    return [bowl, hole, leg, eye, hole2]


def _dzzhe(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    base = l + 0.512 * w
    left = replace(b, r=base)
    v = min(b.v, 0.136 * w)
    x = l + 0.621 * w
    y = 0.522 * t
    h = min(b.h, 0.204 * t)
    j = x + 0.436 * v + 0.051 * w
    d = min(v * 1.167, 0.151 * w)
    start = base - 0.109 * left.span - 0.508 * min(left.v, 0.284 * left.span)
    p = path(
        (start, y - 0.5 * h),
        (x - 0.5 * v, y - 0.5 * h),
        (x - 0.5 * v, 0),
        (x + 0.5 * v, 0),
        (x + 0.5 * v, y - 0.5 * h),
        (j, y - 0.5 * h),
        (r - d, 0),
        (r, 0),
        (j + 0.824 * d, y + 0.052 * h),
        (r - 0.01 * w, t),
        (r - 0.01 * w - d, t),
        (j, y + 0.5 * h),
        (x + 0.5 * v, y + 0.5 * h),
        (x + 0.5 * v, t),
        (x - 0.5 * v, t),
        (x - 0.5 * v, y + 0.5 * h),
        (start, y + 0.5 * h),
    )
    return de(left) + [p]


def _dche(b):
    """Run the che through a curved de with a separately drawn crossing."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.169 * w + 0.064 * b.v), min(b.h, 0.161 * t + 0.061 * b.h)
    a = l + 0.088 * w
    d = r - 0.121 * w
    edge = d - v
    x = l + 0.435 * w
    y = 0.374 * t
    z = 0.691 * t
    c = l + 0.482 * w
    k = l + 0.138 * w
    low = -min(156, 0.265 * t)
    de = path(
        (l, low),
        (l, h),
        (k, h),
        (k + 0.163 * w, 0.37 * t, x, 0.732 * t, x, t),
        (d, t),
        (d, h),
        (r, h),
        (r, low),
        (r - 0.913 * v, low),
        (r - 0.913 * v, 0),
        (l + 0.916 * v, 0),
        (l + 0.916 * v, low),
    )
    counter = path(
        (k + 1.092 * v, h),
        (k + 1.092 * v + 0.141 * w, 0.349 * t, x + 0.879 * v, 0.681 * t, x + 0.879 * v, t - h),
        (edge, t - h),
        (edge, h),
        hole=True,
    )
    che = path(
        (a, t),
        (a, z),
        (a, mix(z, y, 0.679), mix(c, a, 0.694), y, c, y),
        (mix(c, edge, 0.49), y, mix(c, edge, 0.841), y + 0.052 * t, edge + 0.36 * v, y + 0.102 * t),
        (edge + 0.36 * v, y + 0.102 * t + h),
        (mix(c, edge, 0.866), y + 0.043 * t + h, mix(c, edge, 0.453), y + h, c, y + h),
        (mix(c, a + v, 0.674), y + h, a + v, mix(z, y + h, 0.67), a + v, z),
        (a + v, t),
    )
    return [de, counter, che]


def _dwe(b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.219 * w), min(b.h, 0.217 * t)
    a = l + 0.256 * w
    d = r - 0.12 * w
    depth = -min(156, 0.265 * t)
    top = t + 0.27 * t
    c = l + 0.123 * w
    return [
        path(
            (l, depth),
            (l, h),
            (c, h),
            (a, mix(h, t, 0.352), a, mix(h, t, 0.724), a, t),
            (a, top),
            (a + v, top),
            (a + v, t),
            (d, t),
            (d, h),
            (r, h),
            (r, depth),
            (r - 0.917 * v, depth),
            (r - 0.917 * v, 0),
            (l + 0.917 * v, 0),
            (l + 0.917 * v, depth),
        ),
        path(
            (c + 1.089 * v, h),
            (a + v, mix(h, t - h, 0.346), a + v, mix(h, t - h, 0.647), a + v, t - h),
            (d - v, t - h),
            (d - v, h),
            hole=True,
        ),
    ]


def _cche(b, cursive):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.19 * w), min(b.h, 0.206 * t)
    z = 0.68 * t
    y = 0.386 * t
    j = b.mid - 0.5 * v
    edge = r - v
    c = l + 0.246 * w
    e = r - 0.239 * w
    a = 0.21 * t if cursive else 0.085 * t
    k = 0.727
    return [
        path(
            (l, t),
            (l, z),
            (l, mix(z, y, k), mix(c, l, k), y, c, y),
            (mix(c, j, 0.466), y, mix(c, j, 0.747), y + 0.155 * a, j + 0.126 * v, y + a),
            (mix(j, e, 0.227), y + 0.152 * a, mix(j, e, 0.56), y, e, y),
            (mix(e, edge, 0.368), y, mix(e, edge, 0.774), y + 0.233 * a, edge, y + a),
            (edge, 0),
            (r, 0),
            (r, t),
            (edge, t),
            (edge, y + h + a * 1.12),
            (mix(e, edge, 0.797), y + h + 0.341 * a, mix(e, edge, 0.368), y + h, e, y + h),
            (mix(e, j + v, k), y + h, j + v, mix(z, y + h, k), j + v, z),
            (j + v, t),
            (j, t),
            (j, y + h + a * 0.92),
            (mix(c, j, 0.779), y + h + 0.336 * a, mix(c, j, 0.389), y + h, c, y + h),
            (mix(c, l + v, k), y + h, l + v, mix(z, y + h, k), l + v, z),
            (l + v, t),
        )
    ]


def _dzze(b):
    """A small Ze joins the baseline at its upper terminal."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.208 * w), min(b.h, 0.209 * t)
    a = l + 0.063 * w
    edge = l + 0.689 * w
    j = l + 0.756 * w
    q = replace(b, l=a, r=edge, v=v)
    tip = -min(156, 0.265 * t)
    top = 0.028 * t + h
    z = b.desc
    y = mix(z, top, 0.509)
    x = mix(j, r, 0.36)
    u = top - 0.239 * (top - z)
    d = z + 0.259 * (top - z)
    g = min(0.691 * v, 0.294 * (r - j))
    height = min(0.689 * h, 0.195 * (top - z))
    notch = mix(x, r, 0.585)
    end = j + 0.047 * w
    p = path(
        (l, tip),
        (l, h),
        (j, h),
        (mix(j, x, 0.486), top, x - 0.024 * w, top, x, top),
        (mix(x, r, 0.612), top, r - 0.021 * w, mix(u, top, 0.661), r - 0.021 * w, u),
        (r - 0.021 * w, mix(u, y, 0.516), mix(r, notch, 0.281), y + 0.026 * t, notch, y),
        (mix(r, notch, 0.319), y - 0.022 * t, r, mix(d, y, 0.581), r, d),
        (r, mix(d, z, 0.671), mix(x, r, 0.637), z, x, z),
        (mix(x, j, 0.615), z, j - 0.006 * w, z + 0.017 * t, j - 0.047 * w, z + 0.046 * t),
        (j - 0.047 * w, z + height + 0.046 * t),
        (j - 0.012 * w, z + height + 0.022 * t, mix(x, j, 0.61), z + height, x, z + height),
        (mix(x, r - g, 0.642), z + height, r - g, mix(d, z + height, 0.641), r - g, d),
        (
            r - g,
            mix(d, y - 0.433 * height, 0.687),
            mix(x, r - g, 0.666),
            y - 0.433 * height,
            x,
            y - 0.433 * height,
        ),
        (end, y - 0.433 * height),
        (end, y + 0.46 * height),
        (x, y + 0.46 * height),
        (
            mix(x, r - g, 0.651),
            y + 0.46 * height,
            r - g - 0.021 * w,
            mix(u, y + 0.46 * height, 0.661),
            r - g - 0.021 * w,
            u,
        ),
        (
            r - g - 0.021 * w,
            mix(u, top - height, 0.64),
            mix(x, r - g, 0.622),
            top - height,
            x,
            top - height,
        ),
        (mix(j, x, 0.394), top - height, j + 0.017 * w, h - height, j, h - height),
        (j, 0),
        (l + 0.919 * v, 0),
        (l + 0.919 * v, tip),
    )
    return [*el(q, True), p]


def ligature(ch, upper, b):
    if ch == 'Ԕ':
        return _lha(b, b.italic and not upper)
    if ch == 'Ԗ':
        return _rha(b, upper)
    if ch == 'Ԙ':
        return _yae(b, upper)
    if ch == 'Ԫ':
        return _dzzhe(b)
    if ch == 'Ԭ':
        return _dche(b)
    if ch == 'Ꚁ':
        return _dwe(b)
    if ch == 'Ꚇ':
        return _cche(b, b.italic and not upper)
    if ch == 'Ꚉ':
        return _dzze(b)
    raise KeyError(ch)
