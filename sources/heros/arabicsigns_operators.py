"""Arabic roots, ray, mathematical operator MEEM and operator HAH.

Keep the exact MATH measurements. In the first three vertical constructions
the widths respond to the design axes. The last construction grows along
the line. Stretch the flowing join while retaining both pen gestures.
"""

from dataclasses import replace

from arabicsigns_digits import digit
from drawing import mix, path, transform


ROOT_HEIGHT = (1080, 1419, 1781, 2143, 2505)
MEEM_HEIGHT = (644, 901)
HAH_LENGTH = (1375, 1880, 2384, 2889, 3393, 3898)


def _ink(value, limit):
    # Even the darkest grades keep gaining ink after the counters tighten.
    return min(value, 0.678 * limit + 0.236 * value)


def _root(ch, b, ref, size):
    w = 0.978 * ref.w + 1.512 * ref.v
    z = -218
    t = z + ROOT_HEIGHT[size]
    y = 313 + 161 * size
    d = _ink(0.94 * b.v, 0.172 * w)
    h = _ink(0.955 * b.h, 0.184 * w)
    edge = w - 0.038 * w
    k = 0.552 * w
    left = k - 0.467 * d
    right = k + 0.467 * d
    # Intersect the two inner edges. Change their slopes at each size
    # instead of vertically stretching the short radical.
    p = (left + 0.011 * w) / (t - h - z)
    q = (0.814 * w - right) / (y - h - z)
    tip = z + 0.992 * d / (p + q)
    x = left + 1.011 * d - p * (tip - z)
    root = path(
        (-121, t - h),
        (-121, t),
        (left + 1.011 * d - p * (t - z), t),
        (x, tip),
        (right - 0.915 * d + q * (y - z), y),
        (edge, y),
        (edge, y - 0.693 * h),
        (0.814 * w, y - h),
        (right, z),
        (left, z),
        (-0.011 * w, t - h),
    )
    # These are actual figures with their own tiny-size weight and fitting.
    # The index rises with the short arm, preserving the stem below it.
    clearance = t - h - 35
    v = 12 + 0.586 * b.v
    h = 11 + 0.546 * b.h
    body = 0.485 * w if ch == "؆" else 0.402 * w
    m = 0.577 * w + 0.191 * d
    index = replace(
        b, l=m - 0.5 * body, r=m + 0.5 * body, cap=351 - 0.387 * max(0, h - 51), v=v, h=h, os=4
    )
    shape = digit("٣" if ch == "؆" else "٤", index)
    bottom = min(y + 88 - 0.242 * max(0, h - 51), clearance - index.cap)
    return w, [root, *transform(shape, y=bottom)]


def _ray(b, ref):
    margin = 0.037 * b.w
    span = 1.78 * ref.w + 0.62 * ref.v
    v = _ink(1.05 * b.v, 0.106 * span)
    h = _ink(1.082 * b.h, 0.124 * span)
    r = span
    base = -5 - 0.234 * (h - 79)
    u = base + h
    x = 0.776 * span
    l = 0.445 * span
    m = 0.609 * span
    y = 127 + 0.217 * (h - 79)
    top = 334 + 1.093 * (h - 79)
    t = 404 + 0.87 * (h - 79)
    # The loop is deliberately flat where it meets the returning stroke.
    eye = path(
        (x - v, u),
        (
            x - v - 0.079 * (x - m),
            mix(u, top - h, 0.691),
            mix(m, x - v, 0.587),
            top - h,
            m,
            top - h,
        ),
        (mix(m, l + v, 0.554), top - h, l + v, mix(y, top - h, 0.493), l + v, y),
        (l + v, mix(y, u, 0.747), mix(m, l + v, 0.695), u, m, u),
        hole=True,
    )
    low = -272 - 0.186 * (h - 79)
    c = 0.397 * span
    a = 0.12 * span
    rise = 171 + 0.521 * (h - 79)
    end = 0.194 * span
    head = 0.036 * span
    joint = rise - 0.932 * h
    heel = -26 - 0.491 * (h - 79)
    body = path(
        (m, top),
        (mix(m, x, 0.596), top, x - 0.013 * span, mix(u, top, 0.538), x, u),
        (mix(x, r - v, 0.8), u, r - v, 93 + 0.55 * (h - 79), r - v, 165 + 0.342 * (h - 79)),
        (
            r - v,
            235 + 0.546 * (h - 79),
            r - v - 0.028 * span,
            t - 0.285 * v - 66,
            r - v - 0.056 * span,
            t - 0.285 * v,
        ),
        (r - 0.056 * span, t),
        (r - 0.022 * span, t - 99, r, 256 + 0.591 * (h - 79), r, 171 + 0.342 * (h - 79)),
        (r, 42 + 0.32 * (h - 79), mix(x, r, 0.678), base, x - 0.013 * span, base),
        (x - 0.046 * span, mix(base, low, 0.678), mix(c, x, 0.688), low, c, low),
        (mix(c, a, 0.647), low, a, mix(heel, low, 0.631), a, heel),
        (
            a,
            mix(heel, joint - 0.031 * span, 0.391),
            a + 0.005 * span,
            mix(heel, joint - 0.031 * span, 0.626),
            a + 0.018 * span,
            joint - 0.031 * span,
        ),
        (0, joint - 0.087 * span),
        (head * 0.29, rise - 0.069 * span),
        (end, rise),
        (end + 0.842 * v, rise - 0.388 * h),
        (a + v + 0.017 * span, rise - 0.928 * h, a + v, mix(heel, rise, 0.246), a + v, heel),
        (a + v, mix(heel, low + h, 0.642), mix(c, a + v, 0.61), low + h, c, low + h),
        (
            mix(c, x - v, 0.591),
            low + h,
            x - v - 0.025 * span,
            mix(base, low + h, 0.611),
            x - v,
            base,
        ),
        (m, base),
        (mix(m, l, 0.76), base, l, mix(y, base, 0.645), l, y),
        (l, mix(y, top, 0.522), mix(m, l, 0.58), top, m, top),
    )
    return span + 2 * margin, transform([body, eye], x=margin)


def _head(r, axis, width, h, height=None):
    """Sweep from the notch below the crest to its flat right end."""
    l = r - width
    c = mix(l, r, 0.208)
    x = r - 0.218 * width - 0.868 * h
    rise = 0.171 * width if height is None else 0.117 * height
    hi = axis + rise + 0.912 * h
    lo = hi - h
    p = l + 0.182 * h
    low = lo - 0.021 * width
    nodes = [
        (x, axis),
        (mix(x, c, 0.31), mix(axis, lo, 0.622), mix(c, x, 0.411), lo, c, lo),
        (mix(c, p, 0.52), lo, p + 0.037 * width, low + 0.004 * width, p, low),
        (l, low + 0.978 * h),
    ]
    if height is None:
        nodes.append((mix(c, l, 0.69), hi - 0.005 * width, mix(c, l, 0.337), hi, c, hi))
    else:
        # The second branch folds into a small pointed flag. Both edges
        # of the branch must remain clear of the main crest at Black.
        top = axis + 0.663 * height
        toe = r - 0.469 * width
        stop = toe - 0.057 * width
        dot = top - 0.111 * height - 0.252 * h
        nib = 0.061 * width + 0.899 * h
        cut = toe - 0.024 * width + 0.511 * nib
        peak = cut + nib
        hinge = l + min(0.284 * width, 1.374 * h)
        return_y = dot - 0.793 * h
        nodes.extend(
            [
                (
                    l + 0.184 * width,
                    mix(hi, dot, 0.51),
                    mix(l, toe, 0.679),
                    dot - 0.051 * height,
                    toe,
                    dot,
                ),
                (stop, dot + 0.031 * height),
                (cut, top),
                (peak, top - 0.539 * nib),
                (toe + 0.772 * h, return_y),
                (
                    mix(l, toe, 0.679) + 0.451 * h,
                    mix(hi, return_y, 0.832),
                    l + 0.184 * width + 0.847 * h,
                    mix(hi, return_y, 0.469),
                    hinge,
                    hi,
                ),
            ]
        )
    nodes.extend(
        [
            (
                mix(c, r, 0.511),
                hi,
                mix(c, r, 0.607),
                axis + 0.473 * h,
                r - 0.051 * width,
                axis + 0.473 * h,
            ),
            (r - 0.066 * h, axis + 0.473 * h),
            (r, axis - 0.453 * h),
            (r - 0.046 * width, axis - 0.453 * h),
            (
                r - 0.118 * width,
                axis - 0.453 * h,
                r - 0.171 * width,
                axis - 0.523 * h,
                r - 0.218 * width,
                axis - 0.592 * h,
            ),
        ]
    )
    return nodes


def _sweep(head, axis, h, z, m, stretch=False):
    """Follow the lower edge around the pen turn, maintaining the contrast."""
    x, y = head[0]
    p = mix(m, x, 0.511 if stretch else 0.393)
    q = mix(m, x, 0.762)
    height = mix(axis, z + h, 0.508)
    return [
        (p, z + h, q, height, x, y),
        *head[1:],
        (q + 0.67 * h, height - 0.901 * h, p + 0.174 * h, z, m, z),
    ]


def _meem(b, ref, size):
    margin = 0.0892 * ref.w
    w = (2.054 + size * 0.822) * ref.w
    s = (1, 1.291)[size]
    t = (681, 714)[size]
    z = t - MEEM_HEIGHT[size]
    m = 0.412 * w
    e = 68 * s
    axis = z + 0.337 * (t - z)
    h = _ink(s * 1.058 * b.h, 0.183 * (t - z))
    head = _head(w, axis, min(0.448 * w, 0.763 * (t - z)), h, t - z)
    body = path(
        (0, z + e),
        (0.278 * h, z + e + 0.935 * h),
        (
            mix(m, 0.278 * h, 0.622),
            z + h + 0.017 * (t - z),
            mix(m, 0.278 * h, 0.288),
            z + h,
            m,
            z + h,
        ),
        *_sweep(head, axis, h, z, m),
        (0.638 * m, z, 0.233 * m, z + 0.496 * e, 0, z + e),
    )
    return w + 2 * margin, transform([body], x=margin)


def _hah(b, ref, size):
    margin = 0.0892 * ref.w
    w = HAH_LENGTH[size]
    v = _ink(1.032 * b.v, 156)
    h = _ink(1.046 * b.h, 141)
    z = -9 - 8 * size
    m = 0.514 * w
    axis = 194 + 0.59 * (h - 76)
    t = 469 + 0.52 * (h - 76)
    width = 431 + 0.76 * h
    head = _head(w, axis, width, h)
    k = 397 + 0.689 * (v - 81)
    c = 0.44 * k
    start = k - 139
    base = -6
    notch = k - 0.397 * v
    ankle = 161 + 0.432 * (h - 76)
    low = ankle - min(0.841 * h + 0.11 * v, 0.178 * t)
    hook = k - v
    body = path(
        (0, base + 51),
        (0.46 * v, base + 46 + 0.911 * h),
        (
            0.46 * v + 0.243 * (c - 0.46 * v),
            base + h + 14,
            mix(c, 0.46 * v, 0.519),
            base + h,
            c,
            base + h,
        ),
        (mix(c, hook, 0.682), base + h, hook, mix(ankle, base + h, 0.612), hook, ankle),
        (
            hook,
            mix(ankle, t, 0.181),
            mix(start - 0.842 * v, hook, 0.568),
            t - 0.532 * v - 121,
            start - 0.842 * v,
            t - 0.532 * v,
        ),
        (start, t),
        (
            mix(start, k, 0.406),
            t - 0.309 * (t - ankle),
            k - 0.431 * v,
            mix(ankle, t, 0.284),
            k,
            ankle + 0.19 * h,
        ),
        (k + 0.327 * v, mix(ankle, z + h, 0.551), mix(k, m, 0.242), z + h, m, z + h),
        *_sweep(head, axis, h, z, m, True),
        (
            mix(k, m, 0.242) - 0.179 * h,
            z,
            k + 0.327 * v - 0.537 * h,
            mix(ankle, z + h, 0.551) - h,
            notch,
            low,
        ),
        (mix(c, notch, 0.834), base + 28, mix(c, notch, 0.576), base, c, base),
        (0.586 * c, base, 0.259 * c, base + 19, 0, base + 51),
    )
    return w + 2 * margin, transform([body], x=margin)


def operator(ch, b, ref, size):
    if ch in "؆؇":
        return _root(ch, b, ref, size)
    if ch == "؈":
        return _ray(b, ref)
    if ch == "𞻰":
        return _meem(b, ref, size)
    if ch == "𞻱":
        return _hah(b, ref, size)
    raise KeyError(ch)
