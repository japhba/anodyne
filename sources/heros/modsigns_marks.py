"""Spacing accent, stress and length signs used in phonetic text."""

from dataclasses import replace

from accents import breve, wave
from drawing import path, rect, ring, transform
from extensions import ipa
from latin import open_round
from punctuation import _emphasis


def _glottal(c, b):
    # Draw with the regular glottal-stop construction and the smaller
    # pen. Both arches need white below the inside of the terminal.
    t = 303 + 0.126 * b.h
    body = replace(b, cap=t, os=0, v=0.862 * b.v, h=0.779 * b.h)
    key = "ʔ" if c == "ˀ" else "ʕ"
    return transform(ipa(key, body), y=b.cap + 39 - t)


def _stress(c, b):
    v = min(1.136 * b.v, b.span)
    t = b.cap + 31
    length = 259 + 0.088 * b.v
    z = t - length
    if c == "ˌ":
        z, t = b.desc + 14, b.desc + 14 + length
    return [rect(b.mid - 0.5 * v, z, b.mid + 0.5 * v, t)]


def _accent(c, b):
    double = c in "˵˶"
    rising = c in "ˏ˶"
    y = -75 if c in "ˎˏ" else 0.62 * b.xh + 75
    z = y - (142 + 0.143 * b.h)
    step = 0.497 * b.span if double else 0
    span = b.span - step
    head = min(0.719 * span, 21 + 1.052 * b.v)
    toe = 0.59 * head
    l = b.l
    r = l + span
    cs = [path((l, y), (l + head, y), (r, z), (r - toe, z))]
    if double:
        cs += transform(cs, x=step)
    return transform(cs, xx=-1, x=b.l + b.r) if rising else cs


def _triangles(c, b):
    # Sharp inward-facing points survive the dark grade by blunting
    # the very tip. Half length uses exactly the upper triangle.
    t = b.xh + 6
    height = 72 + 1.032 * b.v
    span = min(b.span, 69 + 1.619 * b.v)
    tip = 0.123 * b.v
    m = b.mid
    top = [
        path(
            (m - 0.5 * span, t),
            (m + 0.5 * span, t),
            (m + 0.5 * tip, t - height),
            (m - 0.5 * tip, t - height),
        )
    ]
    return top + transform(top, yy=-1, y=t) if c == "ː" else top


def _half_ring(c, b):
    # Align the center of the curve with the middle of the x-height.
    y = 0.5 * b.xh
    radius = 167 + 0.225 * b.h
    body = replace(b, h=min(0.494 * radius, 0.978 * b.h), v=0.91 * b.v)
    arc = open_round(body, y - radius, y + radius)
    return transform(arc, xx=-1, x=b.l + b.r) if c == "˒" else arc


def _tacks(c, b):
    l, r, m = b.l, b.r, b.mid
    v = min(0.431 * b.span, 0.911 * b.v)
    a, u = m - 0.5 * v, m + 0.5 * v
    h = min(0.582 * 160, 0.971 * b.h)
    if c in "˔˕":
        z, t = 232, 392
        tack = [
            path((l, z), (l, z + h), (a, z + h), (a, t), (u, t), (u, z + h), (r, z + h), (r, z))
        ]
        return transform(tack, yy=-1, y=z + t) if c == "˕" else tack
    z, t = 312 - 0.5 * h, 312 + 0.5 * h
    if c == "˗":
        return [rect(l, z, r, t)]
    d = 0.48 * b.span
    return [
        path(
            (l, z),
            (l, t),
            (a, t),
            (a, 312 + d),
            (u, 312 + d),
            (u, t),
            (r, t),
            (r, z),
            (u, z),
            (u, 312 - d),
            (a, 312 - d),
            (a, z),
        )
    ]


def _cross(b):
    # Square ends normal to the diagonals. Keep the four arms identical.
    w = min(b.span, 182 + 0.435 * b.v)
    r = 0.5 * w
    e = min(0.29 * w, 0.664 * b.v)
    a = r - e
    cs = [
        path(
            (-r, a),
            (-a, r),
            (0, e),
            (a, r),
            (r, a),
            (e, 0),
            (r, -a),
            (a, -r),
            (0, -e),
            (-a, -r),
            (-r, -a),
            (-e, 0),
        )
    ]
    return transform(cs, x=b.mid, y=b.xh + 44 + r)


def _caron(b):
    h = 132 + 0.237 * b.h
    d = min(1.117 * b.v, 0.414 * b.span)
    tip = 0.716 * d
    t = -65
    z = t - h
    return [
        path(
            (b.l, t),
            (b.l + d, t),
            (b.mid, z + 0.789 * d),
            (b.r - d, t),
            (b.r, t),
            (b.mid + 0.5 * tip, z),
            (b.mid - 0.5 * tip, z),
        )
    ]


def _ring(b):
    y = -57
    d = 192 + 0.324 * b.h
    v = min(0.319 * b.span, 0.334 * d, 0.806 * b.v)
    h = min(0.309 * d, 0.798 * b.h)
    return ring(b.l, y - d, b.r, y, v, h, 0.566, 0.578)


def _exclamation(c, b):
    t = 523 + 0.175 * b.h
    body = replace(b, cap=t, w=b.w, xh=t, v=0.974 * b.v)
    cs = _emphasis("!" if c == "ꜝ" else "¡", body)
    high = b.cap + 142 if c != "ꜟ" else b.cap - 23
    return transform(cs, y=high - t)


def mark(c, b):
    if c in "ˀˁ":
        return _glottal(c, b)
    if c in "ˈˌ":
        return _stress(c, b)
    if c == "ˍ":
        h = 0.485 * b.h
        return [rect(b.l, -107 - h, b.r, -107 + h)]
    if c in "ˎˏ˴˵˶":
        return _accent(c, b)
    if c in "ːˑ":
        return _triangles(c, b)
    if c in "˒˓":
        return _half_ring(c, b)
    if c in "˔˕˖˗":
        return _tacks(c, b)
    if c in "꭪꭫":
        direction = 1 if c == "꭪" else -1
        return transform(
            _tacks("˔", b),
            xx=0,
            yy=0,
            xy=-direction,
            yx=direction,
            x=b.mid + direction * 312,
            y=312 - direction * b.mid,
        )
    if c == "˟":
        return _cross(b)
    if c == "ˬ":
        return _caron(b)
    if c == "˭":
        h = 0.859 * b.h
        y = b.cap - 37
        gap = 38 + 0.21 * b.h
        return [rect(b.l, y + gap, b.r, y + gap + h), rect(b.l, y - gap - h, b.r, y - gap)]
    if c == "˳":
        return _ring(b)
    if c == "˷":
        t = 93 + 0.37 * b.h
        return transform(wave(b.span, t, 0.918 * b.h), x=b.mid, y=-67 - t)
    if c == "꭛":
        height = 115 + 0.304 * b.h
        gap = 22 + 0.069 * b.v
        mid = b.cap - 147
        cup = breve(b.span, height, 0.968 * b.v)
        return transform(cup, x=b.mid, y=mid + gap) + transform(cup, x=b.mid, yy=-1, y=mid - gap)
    if c in "ꜝꜞꜟ":
        return _exclamation(c, b)
    raise KeyError(c)
