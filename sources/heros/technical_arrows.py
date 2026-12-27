"""Crossed tick, zigzag and the outlined return key."""

from math import hypot

from drawing import path, rect


CELLS = (("⍻", 808), ("⍼", 943), ("⏎", 749))


def _tick(b):
    r = b.span / 2
    t = b.pen(28, 139)
    x = -0.219 * r
    z = 333
    return [
        path(
            (-r, -35),
            (-r + 0.714 * t, -35 + 0.693 * t),
            (x, -z + 1.516 * t),
            (r - 0.817 * t, 366 + 0.566 * t),
            (r, 366),
            (x, -z),
        ),
        rect(-0.147 * r, 116 - t * 0.473, r, 116 + t * 0.473),
    ]


def _zigzag(b):
    # The upper and lower bends of the descending arrow wind around the
    # vertical. Keep their two eyes and the short post above the crossing.
    r = b.span / 2
    t = b.pen(24, 92)
    post = -0.428 * r
    l, u = post - t / 2, post + t / 2
    a, d = post - 0.479 * r, post + 0.515 * r
    floor = -266
    neck = -0.723 * r
    high = 389
    exit_x = u + 1.29 * t
    outer = path(
        (-0.969 * r, -403),
        (-0.899 * r, -204),
        (neck - 0.03 * r - 0.314 * t, -317 + 0.438 * t),
        (l, floor + 0.512 * t),
        (l, 32),
        (a + 0.24 * (l - a), 95, a, 156, a, 212),
        (a, 272, a + 0.29 * (l - a), 310, l, high),
        (l, 461),
        (u, 461),
        (u, high + 0.353 * t),
        (post + 0.352 * r - 0.30 * t, 475 + 0.36 * t),
        (post + 0.352 * r + 0.30 * t, 475 - 0.68 * t),
        (u, high - 0.809 * t),
        (u, 32 + 0.964 * t),
        (u + 0.764 * (d - u), 25, d, -12, d, -82),
        (d, -122, exit_x + 0.398 * (d - exit_x), 0.602 * (floor + t) - 32, exit_x, floor + t),
        (r, floor + t),
        (r, floor),
        (post + 0.067 * r, floor),
        (neck + 0.436 * t, -317 - 0.457 * t),
        (-0.442 * r, -419),
    )
    # A flatter exit on the lower turn reserves room for the foot of the L.
    x = a + t
    above = path(
        (l, high - 1.151 * t),
        (l - 0.764 * (l - x), 293, x, 262, x, 212),
        (x, 166, x + 0.192 * (l - x), 114 + 0.661 * t, l, 32 + 1.171 * t),
        hole=True,
    )
    y = d - t
    below = path(
        (u, 32 - 0.167 * t),
        (u + 0.769 * (y - u), -22, y, -46, y, -87),
        (y, -123, u + 0.386 * (y - u), 0.602 * (floor + t) - 32, u, floor + t + 0.146 * t),
        hole=True,
    )
    return [outer, above, below]


def _return(b):
    r = b.span / 2
    reach = 0.728 * r
    t = min(b.pen(18, 68), 0.293 * reach)
    x = -r + reach
    y = -65
    head = 288
    s = 114

    # The diagonal offset at a tip differs from the offset along the two
    # vertical shoulders. Both cuts must leave the white arrowhead open.
    def profile(h, hole):
        nose = -r + h * hypot(1, reach / head)
        wing = x - h
        d = head - h * (head / reach + hypot(1, head / reach))
        top = 352 - h
        l = r - 2 * s + h
        a = r - h
        k = 83 - 0.84 * h
        z = y - s + h
        return path(
            (nose, y),
            (wing, y + d),
            (wing, y + s - h),
            (l, y + s - h),
            (l, top),
            (a, top),
            (a, z + k),
            (a, z + 0.277 * k, a - 0.277 * k, z, a - k, z),
            (wing, z),
            (wing, y - d),
            hole=hole,
        )

    return [profile(0, False), profile(t, True)]


def draw(ch, b):
    fn = {'⍻': _tick, '⍼': _zigzag, '⏎': _return}[ch]
    return b.finish(ch, fn(b))
