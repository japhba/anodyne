"""Abbreviation signs above Cyrillic text."""

from accents import breve
from drawing import mix, path, transform


def _titlo(b, both):
    # The titlo has a low end and a high end. Both ends of the vzmet
    # turn down. Round each corner separately at the width of the nib.
    w = b.span
    v = min(39 + 1.141 * b.v, 0.328 * w)
    h = min(0.311 * b.cap + 0.36 * b.h, 19 + 1.061 * b.h)
    t = (0.418 if both else 0.637) * b.cap + 0.188 * b.h
    shoulder = 0.407 * v
    y0 = t - h if both else 0.5 * (t - h)
    y1 = y0 + h
    y = 0.49 * y1
    half = [
        (v, y0),
        (v - 0.037 * v, 0.341 * y0, 0.887 * v, 0, 0.487 * v, 0),
        (0.154 * v, 0, 0, 0.152 * y, 0, y),
        (0, mix(y1, y, 0.291), 0.179 * v, y1, shoulder, y1),
    ]

    if both:
        return [
            path(
                *half,
                (w - shoulder, y1),
                (w - 0.179 * v, y1, w, mix(y1, y, 0.291), w, y),
                (w, 0.152 * y, w - 0.154 * v, 0, w - 0.487 * v, 0),
                (w - 0.887 * v, 0, w - 0.963 * v, 0.341 * y0, w - v, y0),
            )
        ]

    def turn(node):
        return tuple((t if i % 2 else w) - coord for i, coord in enumerate(node))

    return [path(*half, *(turn(n) for n in half))]


def _return(b):
    w = b.span
    t = 0.57 * b.cap + 0.124 * b.v
    h = min(0.574 * t, 16 + 1.166 * b.h)
    v = min(0.304 * w, 17 + 1.122 * b.v)
    c = 0.711 * w
    return [
        path(
            (0, 0),
            (0, h),
            (0.284 * w, h, 0.44 * w, t, c, t),
            (mix(c, w, 0.641), t, w, 0.681 * t, w, 0),
            (w - v, 0),
            (w - v, 0.351 * t, mix(c, w - v, 0.497), t - h, c, t - h),
            (0.547 * w, t - h, 0.312 * w, 0, 0, 0),
        )
    ]


def _breathing(b):
    w = 0.755 * b.span + 0.59 * b.v
    t = 0.779 * b.cap + 0.127 * b.h
    c = 0.54 * w
    a = (0.35 + 0.157 * b.dark) * w
    y = 0.619 * t
    lip = 0.953 * w
    z = 0.058 * t
    end = 0.201 * t + 0.541 * b.h
    return [
        path(
            (lip, z),
            (0.319 * w, 0.147 * t, 0, 0.347 * t, 0, y),
            (0, 0.869 * t, 0.213 * w, t, c, t),
            (0.83 * w, t, w, 0.89 * t, w, 0.748 * t),
            (w, 0.697 * t, w - 0.093 * w, 0.641 * t, 0.718 * w, 0.598 * t),
            (mix(a, 0.718 * w, 0.348), 0.57 * t, a, 0.534 * t, a, 0.48 * t),
            (a, mix(0.48 * t, end, 0.549), 0.63 * w, end + 0.024 * t, lip, end),
        )
    ]


def _payerok(b):
    # The two joins lie on the same sloping edge of the downstroke.
    w, t = b.span, 0.824 * b.cap
    v = min(0.299 * w, 0.964 * b.v)
    h = min(0.267 * t, 1.10 * b.h)
    x = 0.36 * w
    y = 0.675 * t
    a = 0.728 * w
    z = 0.304 * t
    upper, lower = 0.405 * t + h, 0.397 * t
    u = a - v + (w - a) * upper / t
    j = a - v + (w - a) * lower / t
    return [
        path(
            (0, t),
            (v, t),
            (v, y),
            (v, mix(y, z + h, 0.624), mix(x, v, 0.546), z + h, x, z + h),
            (mix(x, u, 0.529), z + h, u - 0.019 * w, upper - 0.07 * t, u, upper),
            (w - v, t),
            (w, t),
            (a, 0),
            (a - v, 0),
            (j, lower),
            (mix(j, x, 0.258), lower - 0.067 * t, mix(j, x, 0.693), z, x, z),
            (mix(x, 0, 0.783), z, 0, mix(y, z, 0.673), 0, y),
        )
    ]


def sign(ch, b):
    if ch in "҃꙯":
        return _titlo(b, ch == "꙯")
    if ch in "҄҇":
        cs = _return(b)
        return cs if ch == "҄" else transform(cs, xx=-1, x=b.span)
    if ch in "҅҆":
        cs = _breathing(b)
        return cs if ch == "҅" else transform(cs, xx=-1, x=b.span)
    if ch == "꙼":
        return breve(b.span, 0.546 * b.cap, 12 + 0.84 * b.v)
    if ch == "꙽":
        return _payerok(b)
    raise KeyError(ch)
