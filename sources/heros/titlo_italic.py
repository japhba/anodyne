"""Cursive variants of the miniature Cyrillic letters, before shearing."""

from dataclasses import replace

from drawing import mix, path, rect, transform
from hellenic import partial
from latin import arch, bowl_and_stem, ess
from slavonic_regional import shoulder


def _ve(b):
    # Two lobes as in the upright, with a round instead of a straight back.
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.282 * w)
    h = min(0.933 * b.h, 0.181 * t)
    z, top = -b.os, t + b.os
    y = 0.488 * t
    x = l + 0.523 * w
    a = r - 0.038 * w
    eye = 0.756 * t
    m = 0.242 * t
    lower = y - 0.463 * h
    upper = y + 0.463 * h
    pinch = r - 0.49 * v
    j = l + v
    k = 0.654
    return [
        path(
            (l, y),
            (l, mix(y, top, 0.702), mix(x, l, 0.814), top, x, top),
            (mix(x, a, k), top, a, mix(eye, top, k), a, eye),
            (a, mix(eye, y, 0.554), mix(a, pinch, 0.461), mix(eye, y, 0.841), pinch, y),
            (mix(pinch, r, 0.526), mix(y, m, 0.217), r, mix(m, y, 0.609), r, m),
            (r, mix(m, z, k), mix(x, r, k), z, x, z),
            (mix(x, l, 0.731), z, l, mix(y, z, 0.672), l, y),
        ),
        path(
            (j, upper),
            (x, upper),
            (mix(x, a - v, k), upper, a - v, mix(eye, upper, k), a - v, eye),
            (a - v, mix(eye, top - h, k), mix(x, a - v, k), top - h, x, top - h),
            (mix(x, j, 0.675), top - h, j + 0.084 * w, mix(eye, upper, 0.117), j, upper),
            hole=True,
        ),
        path(
            (j, lower),
            (j + 0.026 * w, mix(m, lower, 0.208), mix(x, j, 0.685), z + h, x, z + h),
            (mix(x, r - v, k), z + h, r - v, mix(m, z + h, k), r - v, m),
            (r - v, mix(m, lower, k), mix(x, r - v, k), lower, x, lower),
            hole=True,
        ),
    ]


def _zhe(b):
    l, r, w, t, m = b.l, b.r, b.span, b.cap, b.mid
    v = min(0.936 * b.v, 0.166 * w)
    u = l + 0.294 * w
    a = u - v
    y = 0.5 * t
    e = min(0.262 * w, 0.976 * v)
    edge = l + 0.014 * w
    half = path(
        (l, 0),
        (l + e, 0),
        (mix(l + e, u, 0.612), 0.112 * t, u, 0.29 * t, u, y),
        (u, 0.718 * t, mix(edge + e, u, 0.566), 0.892 * t, edge + e, t),
        (edge, t),
        (mix(edge, a, 0.646), 0.817 * t, a, 0.662 * t, a, y),
        (a, 0.35 * t, mix(l, a, 0.664), 0.144 * t, l, 0),
    )
    h = 0.46 * b.h
    return [
        half,
        *transform([half], xx=-1, x=l + r),
        rect(m - 0.5 * v, 0, m + 0.5 * v, t),
        rect(u - 0.62 * v, y - h, r - u + 0.62 * v, y + h),
    ]


def _cup(ch, b):
    # One or two shoulders, with a short diagonal exit on tse and shcha.
    l, r, t, w = b.l, b.r, b.xh, b.span
    tail = ch in "ⷰⷳ"
    middle = ch in "ⷲⷳ"
    e = r - (0.083 if middle else 0.119) * w if tail else r
    v = min(b.v, (0.203 if middle else 0.317) * (e - l))
    q = replace(b, r=e, v=v)
    cs = transform(arch(q, 2 if middle else 1), xx=-1, yy=-1, x=l + e, y=t)
    if tail:
        d = 0.845 * v
        h = min(0.933 * b.h, 0.179 * t)
        u = 0.054 * w
        z = -0.301 * t
        cs.append(
            path(
                (e - 0.521 * v, 0),
                (e - 0.521 * v, h),
                (r, h),
                (r - u, z),
                (r - u - d, z),
                (r - d - h * u / (h - z), 0),
            )
        )
    return cs


def cursive(ch, b):
    if ch == "ⷡ":
        return _ve(b)
    if ch == "ⷢ":
        return transform(ess(b, -b.os, b.cap + b.os), xx=-1, x=b.l + b.r)
    if ch == "ⷣ":
        return partial(replace(b, cap=1.368 * b.cap))
    if ch == "ⷤ":
        return _zhe(b)
    if ch == "ⷧ":
        return shoulder(b, b.cap)
    if ch in "ⷫⷮ":
        return arch(b, 2 if ch == "ⷮ" else 1)
    if ch in "ⷰⷲⷳꙵ":
        return _cup(ch, b)
    if ch == "ⷶ":
        return bowl_and_stem(b, right=True)
    return None
