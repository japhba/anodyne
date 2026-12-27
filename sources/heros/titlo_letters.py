"""Small letters used as superscripts in Church Slavonic abbreviations.

Draw on the abbreviation body itself. The stem, bar and overshoot are
those of the small pen. Shoulders, crossings and the width of the body
are fitted to the amount of room remaining after those strokes are drawn.
"""

from dataclasses import replace

from cyrillic import cyrillic
from drawing import mix, path, rect, ring
from latin import arch, small
from slavonic_curved import curved
from slavonic_early import early
from slavonic_omega import omega
from slavonic_yer import yer
from slavonic_yus import yus


CYRILLIC = dict(zip("ⷠⷡⷢⷣⷤⷥⷦⷧⷨⷩⷫⷮⷰⷱⷲⷳⷴⷻꙴꙵꙸꙹꙺ", "бвгджзклмнптцчшщѳюєиъыь", strict=True))
SHARED = dict(zip("ⷪⷬⷭⷯⷶⷷꙷ", "opcxaey", strict=True))


def _este(b):
    # The long upper horizontal runs from the open curve into the tee.
    # In italic, that tee has two joined arches.
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.151 * w)
    h = min(b.h, 0.223 * t)
    a = l + (0.222 if b.italic else 0.265) * w
    e = l + (0.367 if b.italic else 0.439) * w
    x = l + 0.734 * w
    y = 0.483 * t
    z = -b.os
    k = 0.626
    arc = [
        (a, t),
        (mix(a, l, k), t, l, mix(t, y, 0.31), l, y),
        (l, mix(y, z, k), mix(a, l, k), z, a, z),
        (mix(a, e, 0.493), z, e - 0.052 * w, z + 0.011 * t, e, z + 0.054 * t),
        (e, z + h + 0.054 * t),
        (e - 0.057 * w, z + h + 0.021 * t, mix(a, e, 0.38), z + h, a, z + h),
        (mix(a, l + v, k), z + h, l + v, mix(y, z + h, k), l + v, y),
        (l + v, mix(y, t - h, k), mix(a, l + v, k), t - h, a, t - h),
    ]
    if not b.italic:
        return [
            path(
                *arc,
                (x - 0.5 * v, t - h),
                (x - 0.5 * v, 0),
                (x + 0.5 * v, 0),
                (x + 0.5 * v, t - h),
                (r, t - h),
                (r, t),
            )
        ]
    left = e + 0.046 * w
    return [
        path(*arc, (left + 0.536 * v, t - h), (left + 0.536 * v, t)),
        *arch(replace(b, l=left, v=v), 2),
    ]


def _yi(b):
    l, r, t, m = b.l, b.r, b.cap, b.mid
    d = min(19 + 0.686 * b.v, 0.362 * b.span)
    z = t + 0.089 * t + 0.141 * b.h
    return [
        rect(m - 0.5 * b.v, 0, m + 0.5 * b.v, t),
        rect(l, z, l + d, z + d),
        rect(r - d, z, r, z + d),
    ]


def _ef(b):
    l, r, t, w, m = b.l, b.r, b.cap, b.span, b.mid
    v = min(0.953 * b.v, 0.212 * w)
    h = min(0.981 * b.h, 0.235 * t)
    d = 0.454 * v
    return [
        *ring(l, -b.os, r, t + b.os, v, h, 0.603, 0.609),
        rect(m - d, -0.286 * t, m + d, 1.31 * t),
    ]


def miniature(ch, b):
    if b.italic:
        from titlo_italic import cursive

        cs = cursive(ch, b)
        if cs is not None:
            return cs
    t = b.cap
    if ch in CYRILLIC:
        if ch == "ⷠ":
            b = replace(b, cap=1.38 * t)
        if ch == "ⷣ":
            b = replace(b, v=0.924 * b.v)
        if ch == "ⷻ":
            b = replace(b, v=0.929 * b.v)
        return cyrillic(CYRILLIC[ch], b)
    if ch in SHARED:
        if ch == "ⷬ":
            b = replace(b, desc=-0.414 * t)
        if ch == "ꙷ":
            b = replace(b, desc=-0.423 * t)
        return small(SHARED[ch], b)
    if ch == "ⷵ":
        return _este(b)
    if ch == "ⷸ":
        return early("Ꙉ", False, b, t)
    if ch == "ⷹ":
        return curved("Ꙋ", False, b, 1.387 * t)
    if ch == "ⷺ":
        return yer("ᲇ", False, b, 1.369 * t)
    if ch in "ⷼⷽⷾⷿ":
        key = {"ⷼ": "Ꙗ", "ⷽ": "Ѧ", "ⷾ": "Ѫ", "ⷿ": "Ѭ"}[ch]
        return yus(key, False, b)
    if ch == "ꙶ":
        return _yi(b)
    if ch == "ꙻ":
        return omega("Ѡ", b)
    if ch == "ꚞ":
        return _ef(b)
    if ch == "ꚟ":
        return early("Ѥ", False, b, t)
    raise KeyError(ch)
