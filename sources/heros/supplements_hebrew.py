"""Upright mathematical alef, bet, gimel and dalet."""

from drawing import mix, path


CELLS = (("ℵ", 631), ("ℶ", 539), ("ℷ", 412), ("ℸ", 492))


def _alef(b):
    # A shallow curve in the diagonal lets the two arms turn at slightly
    # different heights. Finish them inside the broad stroke at both joins.
    t = b.pen(28, 148)
    v = b.pen(25, 132)
    x, y = 0.384 * t, 0.321 * t
    diagonal = path(
        (-229 + x, 573 + y),
        (-61 + x, 419 + y, 84 + x, 180 + y, 222 + x, -3 + y),
        (222 - x, -3 - y),
        (84 - x, 180 - y, -61 - x, 419 - y, -229 - x, 573 - y),
    )

    def point(a, c, d, e, t):
        u = 1 - t
        return u**3 * a + 3 * u * u * t * c + 3 * u * t * t * d + t**3 * e

    def branch(u, l, z, first, second, sign):
        p = point(-229, -61, 84, 222, u)
        q = point(573, 419, 180, -3, u)
        m, n = 0.383 * v, 0.31 * v
        return path(
            (l - v / 2, z),
            (l - v / 2, first, p - m - 62 * sign, second + n, p - m, q + n),
            (p + m, q - n),
            (p + m - 62 * sign, second - n, l + v / 2, first, l + v / 2, z),
        )

    return [diagonal, branch(0.319, -224, 0, 151, 318, 1), branch(0.629, 201, 581, 454, 296, -1)]


def _bet(b):
    # Long foot, square on the left. The short right projection is a
    # useful distinction from the unfooted dalet beside it.
    v, h = b.pen(25, 141), b.pen(24, 128)
    r = 147 + 0.19 * v
    x = r - v
    y = 581
    s = 349
    a = -62
    return [
        path(
            (-226, 0),
            (226, 0),
            (226, h),
            (r, h),
            (r, s),
            (r, mix(s, y, 0.672), mix(a, r, 0.672), y, a, y),
            (-207, y),
            (-207, y - h),
            (a, y - h),
            (mix(a, x, 0.664), y - h, x, mix(s, y - h, 0.664), x, s),
            (x, h),
            (-226, h),
        )
    ]


def _gimel(b):
    # An inclined head, a gently bowed foot to the left, and the shorter
    # straight leg at right. The low notch stays open in the heavy form.
    t = b.pen(24, 118)
    h = b.pen(22, 109)
    x, y = 32 - 0.5 * t, 32 + 0.5 * t
    knee = 164 + 0.172 * t
    a = -16 - 0.265 * t
    shoulder = 593 - h * 1.056 - 0.296 * (124 + a)
    return [
        path(
            (-124, 593),
            (-16, 561),
            (mix(-16, y, 0.713), 561 - 0.211 * (y + 16), y, 498, y, 416),
            (y, 268),
            (163, 0),
            (163 - 0.956 * t, 0),
            (34 + 0.118 * t, knee),
            (25, knee - 63, -52, 32, -156, -23),
            (-156, -23 + h * 1.202),
            (-54 - 0.36 * t, 92 + 0.451 * h, x, 133 + 0.365 * h, x, 238),
            (x, 416),
            (x, 489 - 0.367 * h, mix(a, x, 0.591), shoulder - 0.175 * (x - a), a, shoulder),
            (-124, 593 - 1.056 * h),
        )
    ]


def _dalet(b):
    t, h = b.pen(25, 142), b.pen(24, 129)
    x = 104 - 0.174 * t
    return [
        path(
            (-213, 581),
            (213, 581),
            (213, 581 - h),
            (x + t / 2, 581 - h),
            (x + t / 2, 0),
            (x - t / 2, 0),
            (x - t / 2, 581 - h),
            (-213, 581 - h),
        )
    ]


def draw(ch, b):
    fn = {'ℵ': _alef, 'ℶ': _bet, 'ℷ': _gimel, 'ℸ': _dalet}[ch]
    return b.finish(ch, fn(b), slant=0)
