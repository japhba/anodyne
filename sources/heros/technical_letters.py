"""Upright APL letterforms with a common low bar and full text x-height."""

from drawing import mix, oval, path
from pictorial_layout import symmetric
from technical_apl import _underbar


CELLS = (("⍳⍸", 346), ("⍴", 605), ("⍵⍹", 782), ("⍺⍶", 615), ("⍷", 495))


def _iota(a, v, h, low, high):
    l, r = -0.818 * a, a
    x = l + v
    foot = x + 0.384 * (r - x)
    rise = 127 + 0.51 * h
    return [
        path(
            (l, high - 10),
            (x, high - 10),
            (x, low + rise),
            (x, low + h + 28, x + 0.263 * (r - x), low + h, foot, low + h),
            (mix(foot, r, 0.43), low + h, mix(foot, r, 0.73), low + 1.108 * h, r, low + 1.214 * h),
            (r, low + 0.202 * h),
            (0.783 * a, low + 0.047 * h, 0.674 * a, low, 0.479 * a, low),
            (l + 0.408 * (1.297 * a), low, l, low + 0.385 * rise, l, low + rise),
        )
    ]


def _rho(a, v, h, low, high):
    mid = (low + high) / 2
    tail = -485
    x = -a + v
    u = low + h
    z = 34 + 0.322 * h
    outer = path(
        (-a, tail),
        (-a, mid),
        (-a, mid + 161, -0.618 * a, high, 0.017 * a, high),
        (0.677 * a, high, a, mid + 149, a, mid),
        (a, mid - 168, 0.659 * a, low, 0.042 * a, low),
        (mix(0.042 * a, x, 0.485), low, x + 0.197 * v, low + 0.436 * z, x, low + z),
        (x, tail),
    )
    inner = path(
        (x, u + z),
        (x, mid),
        (x, mid + 132 - 0.55 * h, 0.638 * x, high - h, 0.026 * a, high - h),
        (0.674 * (-x), high - h, -x, mid + 128 - 0.38 * h, -x, mid),
        (-x, mid - 151 + 0.42 * h, -0.723 * x, u, 0.028 * a, u),
        (0.503 * x, u, 0.763 * x, u + 0.374 * z, x, u + z),
        hole=True,
    )
    return [outer, inner]


def _omega(a, v, h, low, high):
    # A shorter centre stem leaves the top open across the two lobes.
    w = 0.492 * v
    x = 0.468 * a
    q = a - v
    p = (q + w) / 2
    y = high - 10
    s = 0.141 * a
    return [
        symmetric(
            (0, low + 85 + 0.173 * h),
            (0.164 * x, low + 0.294 * h, 0.473 * x, low, x, low),
            (mix(x, a, 0.703), low, a, -171, a, -16),
            (a, 91, a - 0.336 * s, 183, a - s, y),
            (q - s, y),
            (q - 0.26 * s, 165, q, 87, q, -18),
            (q, -159 + 0.423 * h, mix(p, q, 0.679), low + h, p, low + h),
            (mix(w, p, 0.316), low + h, w, -147 + 0.396 * h, w, -73),
            (w, 71),
            (0, 71),
        )
    ]


def _alpha(a, v, h, low, high):
    # A slightly flared entry on the right, ending in a short upturn.
    post = 0.731 * a
    q = post - v
    l = -a
    x = 0.5 * (l + post)
    m = (low + high) / 2
    cap = high - 10
    z = 63 + 0.47 * h
    outside = path(
        (l, m),
        (l, m + 174, mix(l, x, 0.308), high, x, high),
        (mix(x, q, 0.57), high, q - 0.039 * a, high - 0.453 * z, q + 0.077 * v, high - z),
        (q + 0.1 * v, cap - 0.626 * z, q + 0.171 * v, cap - 0.181 * z, q + 0.276 * v, cap),
        (post + 0.213 * v, cap),
        (post + 0.047 * v, cap - 44, post, cap - 114, post, m + 37),
        (post, low + 1.53 * h),
        (post, low + 1.177 * h, mix(post, a, 0.186), low + h, mix(post, a, 0.475), low + h),
        (mix(post, a, 0.805), low + h, a - 0.121 * v, low + 1.063 * h, a, low + 1.143 * h),
        (a, low + 0.133 * h),
        (a - 0.168 * v, low + 0.064 * h, a - 0.229 * v, low, post, low),
        (post - 0.673 * v, low, post - 0.842 * v, low + 0.467 * z, q + 0.026 * v, low + z),
        (q - 0.045 * a, low + 0.521 * z, mix(x, q, 0.651), low, x, low),
        (mix(l, x, 0.343), low, l, m - 156, l, m),
    )
    return [outside, oval(l + v, low + h, q, high - h, 0.586, hole=True)]


def _epsilon(a, v, h, low, high):
    m = (low + high) / 2
    q = -a + v
    k = a * 0.198
    z = 0.457 * h
    return [
        path(
            (a, high - 0.452 * h),
            (0.755 * a, high - 0.131 * h, 0.525 * a, high, k, high),
            (-0.594 * a, high, -a, m + 161, -a, m),
            (-a, m - 159, -0.566 * a, low, k, low),
            (0.495 * a, low, 0.826 * a, low + 0.172 * h, a, low + 0.364 * h),
            (a, low + 1.37 * h),
            (0.741 * a, low + 1.103 * h, 0.583 * a, low + h, k, low + h),
            (mix(q, k, 0.34), low + h, q + 4, m - 118, q, m - z),
            (0.752 * a, m - z),
            (0.752 * a, m + z),
            (q, m + z),
            (q + 5, m + 121, mix(q, k, 0.34), high - h, k, high - h),
            (0.521 * a, high - h, 0.661 * a, high - 1.063 * h, a - 0.228 * h, high - 1.368 * h),
        )
    ]


def draw(ch, b):
    f = {
        '⍳': _iota,
        '⍴': _rho,
        '⍵': _omega,
        '⍺': _alpha,
        '⍷': _epsilon,
        '⍶': _alpha,
        '⍸': _iota,
        '⍹': _omega,
    }[ch]
    a = b.span / 2
    v = b.pen(28, 146)
    h = b.pen(25, 117)
    if f is _iota:
        v = min(v, 0.872 * a)
    low = -288
    high = b.pen(243, 280)
    out = f(a, v, h, low, high)
    if ch in '⍶⍷⍸⍹':
        out.append(_underbar(b))
    return b.finish(ch, out)
