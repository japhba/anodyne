"""Marks spanning a pair of letters, and marks split across two codepoints."""

from drawing import path, transform
from relations_layout import rule
from stretch_accents import _hat, _tilde


def _breve(t, inverted):
    a = 401
    h = 161 + 0.47 * t
    d = 0.91 * t
    k = a - d
    v = h - d
    c = path(
        (-a, h),
        (-0.827 * a, 0.32 * h, -0.483 * a, 0, 0, 0),
        (0.483 * a, 0, 0.827 * a, 0.32 * h, a, h),
        (k, h),
        (0.786 * k, h - 0.706 * v, 0.441 * k, d, 0, d),
        (-0.441 * k, d, -0.786 * k, h - 0.706 * v, -k, h),
    )
    return transform([c], yy=-1 if inverted else 1)


def _half_arc(t, below, right):
    w = 448
    x = 278
    h = 142 + 0.39 * t
    d = 0.727 * t
    k = h - t
    c = path(
        (0, d),
        (0.262 * x, h, 0.769 * x, h, x, h),
        (w, h),
        (w, k),
        (x, k),
        (0.633 * x, k, 0.512 * x, 0.966 * k, 0.81 * t, 0),
    )
    return transform([c], xx=-1 if right else 1, yy=-1 if below else 1)


def _half_wave(t, right):
    # A level section along the shared centreline lets the two halves
    # overlap a little even if the preceding bases have different widths.
    w = 448
    h = 118 + 0.62 * t
    z = (h - t) / 2
    x = 129
    c = path(
        (0, 0),
        (0, 0.608 * h, 0.36 * x, h, x, h),
        (191, h, 202, h - z, 261, h - z),
        (w, h - z),
        (w, z),
        (261, z),
        (197, z, 189, 2 * z, x, 2 * z),
        (116, 2 * z, t, 1.91 * z, t, 0),
    )
    return transform([c], xx=-1, yy=-1) if right else [c]


def _titlo(t, right):
    d = 0.63 * t
    c = path(
        (0, 0),
        (0, t + d),
        (435, t + d),
        (435, d),
        (t, d),
        (t, 0),
        (t, -0.58 * t, 0, -0.58 * t, 0, 0),
    )
    return transform([c], xx=-1, yy=-1) if right else [c]


def spanning(char, b):
    c = ord(char)
    t = 0.909 * b.t
    if c in (0x35C, 0x35D, 0x361, 0x1DFC):
        return _breve(t, c in (0x361, 0x1DFC))
    if c in (0x35E, 0x35F):
        return [rule(0, 0, 711, t)]
    if c == 0x360:
        return _tilde(796, t, 1, False)
    if c == 0x1DCD:
        return _hat(826, t, 1, False)
    if c in (0xFE20, 0xFE21, 0xFE27, 0xFE28):
        return _half_arc(t, c >= 0xFE27, c in (0xFE21, 0xFE28))
    if c in (0xFE22, 0xFE23, 0xFE29, 0xFE2A):
        return _half_wave(t, c in (0xFE23, 0xFE2A))
    if c in (0xFE24, 0xFE25, 0xFE26, 0xFE2B, 0xFE2C, 0xFE2D):
        return [rule(0, 0, 735 if c in (0xFE26, 0xFE2D) else 414, t)]
    if c in (0xFE2E, 0xFE2F):
        return _titlo(t, c == 0xFE2F)
    raise KeyError(char)
