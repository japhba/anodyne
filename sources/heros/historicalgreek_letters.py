"""Construction of straight and round archaic Greek letters."""

from dataclasses import replace

from drawing import path, rect, ring, transform
from hellenic import rho
from latin import capital, open_round


def _heta(b, t):
    l, r = b.l, b.r
    a = l + min(b.v, 0.545 * b.span)
    m = 0.514 * t
    d = 0.499 * b.h
    return [path((l, 0), (l, t), (a, t), (a, m + d), (r, m + d), (r, m - d), (a, m - d), (a, 0))]


def _archaic_sampi(b, upper):
    # The lowercase retains an ascender. Give the side legs less reach
    # than in the cap to accommodate the upward move from x-height.
    l, r, t, m = b.l, b.r, b.cap + (0 if upper else 15), b.mid
    h = min(b.h, 0.198 * t)
    v = min(b.v, 0.269 * b.span)
    d = min(0.867 * v, 0.222 * b.span)
    low = t - max(0.429 * t if upper else 0.321 * t, h + 0.172 * t)
    return [
        path(
            (l, low),
            (l, t),
            (r, t),
            (r, low),
            (r - d, low),
            (r - d, t - h),
            (m + 0.5 * v, t - h),
            (m + 0.5 * v, 0),
            (m - 0.5 * v, 0),
            (m - 0.5 * v, t - h),
            (l + d, t - h),
            (l + d, low),
        )
    ]


def _lunate(char, b, t):
    """Reflect the upright silhouette, including the sidebearings."""
    cs = open_round(b, -b.os, t + b.os)
    if char in "ϾͼϿͽ":
        # Bring the dot into the open side of the bowl. At Black it needs
        # clearances at the two terminals as well as against the back.
        x = b.l + 0.618 * b.span
        y = 0.505 * t
        s = min(0.107 * t, 0.134 * b.span, 17 + 0.402 * b.v)
        cs.append(rect(x - s, y - s, x + s, y + s))
    if char in "ϽͻϿͽ":
        cs = transform(cs, xx=-1, x=b.w)
    return cs


def _archaic_koppa(b, t, upper):
    low = 0.209 * t if upper else -b.os
    z = 0 if upper else b.desc
    top = t + b.os
    h = min(b.h, 0.241 * (top - low))
    v = min(b.thick, 0.315 * b.span)
    d = 0.472 * v
    return [
        *ring(b.l, low, b.r, top, v, h, 0.583, 0.596),
        rect(b.mid - d, z, b.mid + d, low + 0.553 * h),
    ]


def _san(b, t, upper):
    # The central meeting is shallow. The left upright of the lowercase
    # continues down to the Greek descender line.
    l, r, w, m = b.l, b.r, b.span, b.mid
    v = min(0.947 * b.v, 0.196 * w)
    d = min(1.412 * v, 0.257 * w)
    z = 0 if upper else b.desc
    y = (0.314 if upper else 0.347) * t
    tip = y + min(1.336 * v, 0.347 * t)
    high = t - 0.81 * v
    return [
        path(
            (l, z),
            (l, t),
            (l + d, t),
            (m, tip),
            (r - d, t),
            (r, t),
            (r, 0),
            (r - v, 0),
            (r - v, high),
            (m + 0.45 * v, y),
            (m - 0.45 * v, y),
            (l + v, high),
            (l + v, z),
        )
    ]


def _rho(b):
    frame = replace(b, l=b.l + 0.091 * b.span)
    d = min(0.442 * b.h, -0.197 * b.desc)
    y = 0.539 * b.desc
    cross = rect(b.l, y - d, frame.l + 0.612 * frame.span, y + d)
    return [*rho(frame), cross]


def letter(ch, b):
    upper = ch.isupper()
    t = b.cap if upper else b.xh
    if ch in "Ͱͱ":
        return _heta(b, t)
    if ch in "Ͳͳ":
        return _archaic_sampi(b, upper)
    if ch in "Ͷͷ":
        # Pamphylian digamma keeps its rising stroke in both slants.
        cs = capital("N", replace(b, cap=t))
        return transform(cs, xx=-1, x=b.l + b.r)
    if ch in "ϽͻϾͼϿͽ":
        return _lunate(ch, b, t)
    if ch in "Ϙϙ":
        return _archaic_koppa(b, t, upper)
    if ch in "Ϻϻ":
        return _san(b, t, upper)
    if ch == "ϼ":
        return _rho(b)
    raise KeyError(ch)
