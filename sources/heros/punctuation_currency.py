"""Currency drawings. The lining zero is the cell for most single signs.

Moving a sign to a wider body is reserved for shapes such as won and baht
whose extra legs or bars need more air at the narrow end of the range.
"""

from dataclasses import replace

from drawing import bar, mix, path, rect, ring, transform
import latin


TABULAR = "$¢£¤¥₣₤₸₺₽₹€"
CELLS = (
    (TABULAR, 556, 556),
    ("฿₿", 667, 722),
    ("₡", 644, 705),
    ("₦", 722, 790),
    ("₩", 940, 970),
    ("₪", 777, 821),
    ("₫", 587, 619),
    ("₭", 667, 722),
    ("₮", 610, 652),
    ("₱", 699, 764),
    ("₵", 622, 666),
    ("⃀", 500, 556),
    ("₧", 842, 911),
    ("₨", 930, 982),
    ("₯", 1000, 1051),
    ("₶", 640, 707),
    ("₲", 750, 783),
    ("₳", 674, 736),
    ("₥", 862, 959),
    ("₴", 585, 626),
    ("₼", 755, 806),
    ("₾", 798, 834),
    ("₠", 612, 676),
    ("₢", 609, 678),
)


def _fit(b, left, right, v=1, h=1):
    return replace(b, l=b.l + b.span * left, r=b.r - b.span * right, v=b.v * v, h=b.h * h)


def _bands(b, centre, separation, thick, rise=0):
    out = []
    for side in (-1, 1):
        y = centre + side * separation / 2 - thick / 2
        out.append(
            path(
                (b.l, y - rise / 2),
                (b.r, y + rise / 2),
                (b.r, y + rise / 2 + thick),
                (b.l, y - rise / 2 + thick),
            )
        )
    return out


def _dollar(b):
    # A continuous bar ties the two bowls together. Give both left-hand
    # counters some extra space by taking weight out of the spine first.
    a = _fit(b, 0.059, 0.067, 0.944, 0.979)
    cs = latin.ess(a, -b.os, b.cap - 15)
    x, d = a.mid, min(0.706 * b.v, 0.103 * a.span + 0.176 * b.v)
    return cs + [rect(x - d / 2, -102, x + d / 2, b.cap + 54)]


def _open_sign(b, ch):
    cent = ch == '¢'
    a = _fit(b, 0.088, 0.08, 0.966, 1)
    t = b.xh + b.os if cent else b.cap - 12
    low = -b.os
    d = min(0.617 * b.v, 0.121 * a.span + 0.106 * b.v)
    out = latin.open_round(a, low, t)
    if ch == '₡':
        # The two diagonal bars follow the axis of the bowl, with the
        # through stroke set slightly right of its mathematical centre.
        d *= 0.768
        run = (0.231 - 0.067 * b.dark) * a.span
        for sign in (-1, 1):
            x = a.mid + (0.035 + sign * (0.134 - 0.028 * b.dark)) * a.span
            out.append(
                path(
                    (x - run / 2 - d / 2, -83),
                    (x - run / 2 + d / 2, -83),
                    (x + run / 2 + d / 2, t + 83),
                    (x + run / 2 - d / 2, t + 83),
                )
            )
    else:
        x = a.mid - 0.013 * a.span
        out.append(rect(x - d / 2, -111 if cent else -83, x + d / 2, t + (98 if cent else 83)))
    return out


def _currency(b):
    a = _fit(b, 0.05, 0.05)
    x, y = a.mid, b.cap * 0.481
    radius = a.span * 0.423
    height = 0.294 * b.cap
    v, h = min(0.881 * b.v, 0.341 * radius + 0.211 * b.v), min(b.h, height * 0.569)
    out = ring(x - radius, y - height, x + radius, y + height, v, h, 0.553)
    wide = 0.839 * v
    for i in (-1, 1):
        for j in (-1, 1):
            out.append(
                bar(
                    x + i * 0.66 * (radius - v / 2),
                    y + j * 0.745 * (height - h / 2),
                    x + i * (0.5 * a.span - 0.32 * wide),
                    y + j * (0.344 * b.cap - 0.32 * wide),
                    wide,
                )
            )
    return out


def _yen(b):
    a = _fit(b, 0.021, 0.021)
    t, y = a.cap, 0.432 * a.cap
    m, l, r, w = a.mid, a.l, a.r, a.span
    v = min(a.v, 0.309 * w)
    d = min(1.134 * v, 0.365 * w)
    out = [
        path(
            (l, t),
            (l + d, t),
            (m, y + 0.811 * v),
            (r - d, t),
            (r, t),
            (m + v / 2, y),
            (m + v / 2, 0),
            (m - v / 2, 0),
            (m - v / 2, y),
        )
    ]
    h = min(0.755 * b.h, 0.135 * b.cap)
    return out + _bands(_fit(b, 0.131, 0.131), 0.337 * t, 0.197 * t, h)


def _sterling(b, double):
    # A long return at the bottom of the shaft is tangent to the waving
    # foot of the pound. Give the double-bar lira a quiet horizontal base.
    a = _fit(b, 0.049, 0.043)
    l, r, w, t = a.l, a.r, a.span, a.cap
    v, h = min(a.thick, 0.275 * w), min(a.h, 0.178 * t)
    head = l + 0.512 * w
    left, right = l + 0.066 * w, r - 0.04 * w
    y, u = t * 0.731, t * 0.696
    hinge = 0.338 * t
    x = left + 0.222 * w
    dip = 0.55 * h - b.os
    base = 0.51 * h if double else dip + 0.012 * t
    start = l + 0.095 * w
    shaft = path(
        (start, base),
        (l + 0.193 * w, base + 0.048 * t, x, mix(base, hinge, 0.544), x, hinge),
        (x, 0.466 * t, left, 0.514 * t, left, y),
        (left, mix(y, t, 0.61), mix(head, left, 0.62), t, head, t),
        (mix(head, right, 0.63), t, right, mix(u, t, 0.61), right, u),
        (right - v, u),
        (right - v, mix(u, t - h, 0.606), mix(head, right - v, 0.613), t - h, head, t - h),
        (mix(head, left + v, 0.624), t - h, left + v, mix(y, t - h, 0.63), left + v, y),
        (left + v, 0.573 * t, x + v, 0.474 * t, x + v, hinge),
        (x + v, mix(base, hinge, 0.488), l + 0.195 * w + v, base + 0.044 * t, start + v, base),
    )
    a = _fit(b, 0.045, 0.244)
    stroke = min(0.812 * b.h, 0.112 * t)
    if double:
        return [shaft, rect(l, 0, r, h)] + _bands(a, t * 0.451, t * 0.18, stroke)
    rise = dip + 0.04 * t
    x0, x1 = l + 0.318 * w, l + 0.759 * w
    upper, lower = 0.46 * h, -0.54 * h
    d = 0.451 * h
    wave = path(
        (l, dip + 0.006 * t + upper),
        (l + 0.094 * w, rise + upper, x0 - 0.087 * w, rise + upper, x0, rise + upper),
        (x0 + 0.142 * w, rise + upper, x1 - 0.117 * w, dip + upper, x1, dip + upper),
        (
            x1 + 0.061 * w,
            dip + upper,
            r - d - 0.061 * w,
            dip + upper + 0.016 * t,
            r - d,
            dip + 0.047 * t + upper,
        ),
        (r, dip + 0.047 * t + lower),
        (r - 0.056 * w, dip + lower + 0.011 * t, x1 + 0.088 * w, dip + lower, x1, dip + lower),
        (x1 - 0.129 * w, dip + lower, x0 + 0.106 * w, rise + lower, x0, rise + lower),
        (
            x0 - 0.076 * w,
            rise + lower,
            l + d + 0.108 * w,
            rise + lower,
            l + d,
            dip + 0.006 * t + lower,
        ),
    )
    return [shaft, wave, rect(a.l, 0.481 * t - stroke / 2, a.r, 0.481 * t + stroke / 2)]


def _euro(b):
    # Open, straight-cut terminals on a tall, left-weighted arc. Both bars
    # finish well short of the end of the lower lip.
    a = _fit(b, 0.148, 0.029)
    l, r, w, t = a.l, a.r, a.span, b.cap - 16
    x, y = l + 0.575 * w, 0.499 * t
    v, h = min(a.thick, 0.315 * w), min(1.052 * a.h, 0.191 * t)
    low = -a.os
    lip = t - 0.099 * t
    foot = low + 0.084 * t
    k = 0.656
    slant = min(0.39 * h, 0.115 * w)
    out = [
        path(
            (r, lip),
            (r - 0.113 * w, t - 0.042 * t, mix(x, r, 0.436), t, x, t),
            (mix(x, l, k), t, l, mix(y, t, k), l, y),
            (l, mix(y, low, k), mix(x, l, k), low, x, low),
            (mix(x, r, 0.436), low, r - 0.111 * w, low + 0.02 * t, r, foot),
            (r, foot + h),
            (r - 0.107 * w, foot + h - 0.054 * t, mix(x, r, 0.454), low + h, x, low + h),
            (mix(x, l + v, k), low + h, l + v, mix(y, low + h, k), l + v, y),
            (l + v, mix(y, t - h, k), mix(x, l + v, k), t - h, x, t - h),
            (
                mix(x, r, 0.41),
                t - h,
                r - slant - 0.097 * w,
                lip - h + 0.055 * t,
                r - slant,
                lip - h,
            ),
        )
    ]
    h = min(0.871 * b.h, 0.132 * t)
    for i in (-1, 1):
        z = y + i * 0.101 * t
        left = b.l + 0.017 * b.span
        right = b.l + (0.787 + i * 0.036) * b.span
        out.append(
            path(
                (left, z - h / 2),
                (right - 0.355 * h, z - h / 2),
                (right, z + h / 2),
                (left + 0.355 * h, z + h / 2),
            )
        )
    return out


def _baht(b, bitcoin):
    a = _fit(b, 0.123, 0.076, 0.984, 0.973)
    cs = latin.cap_bowls('B', a)
    m = a.mid - 0.021 * a.span
    if bitcoin:
        v = min(0.639 * b.v, 0.137 * a.span)
        for k in (-1, 1):
            x = m + k * 0.143 * a.span
            cs += [
                rect(x - v / 2, -84, x + v / 2, b.h * 0.533),
                rect(x - v / 2, b.cap - 0.533 * b.h, x + v / 2, b.cap + 84),
            ]
    else:
        v = min(0.592 * b.v, 0.126 * a.span)
        cs += [rect(m - v / 2, -83, m + v / 2, b.cap + 83)]
    return cs


def _rupee(b):
    a = _fit(b, 0.08, 0.056)
    w, t, l, r = a.span, a.cap, a.l, a.r
    h, v = min(0.879 * b.h, 0.146 * t), min(a.thick, 0.29 * w)
    x = l + 0.163 * w
    arc = r - 0.171 * w
    y, z = t * 0.719, t * 0.442
    leg = min(1.283 * a.v, 0.354 * w)
    reach = l + 0.803 * w
    k = 0.628
    bowl = path(
        (l, t),
        (x, t),
        (mix(x, arc, k), t, arc, mix(y, t, k), arc, y),
        (arc, mix(y, z, k), mix(x, arc, k), z, x, z),
        (l, z),
        (l, z + h),
        (x, z + h),
        (mix(x, arc - v, k), z + h, arc - v, mix(y, z + h, k), arc - v, y),
        (arc - v, mix(y, t - h, k), mix(x, arc - v, k), t - h, x, t - h),
        (l, t - h),
    )
    tail = path(
        (l, z),
        (l + 0.073 * w, z + 0.63 * h),
        (l + leg, z + 0.2 * h),
        (reach + 0.43 * leg, 0),
        (reach - 0.57 * leg, 0),
    )
    return [bowl, tail, rect(l, t - h, r, t), rect(l, y - 0.409 * h, r, y + 0.409 * h)]


def _shekel(b):
    a = _fit(b, 0.082, 0.084)
    l, r, t, w = a.l, a.r, a.cap * 0.862, a.span
    v, h = min(0.949 * b.v, 0.093 * w + 0.201 * b.v), min(0.969 * b.h, 0.164 * t)
    x = l + 0.729 * w
    start = l + 0.418 * w
    end = t * 0.286
    y = 0.603 * t
    top = path(
        (l, 0),
        (l, t),
        (start, t),
        (mix(start, x, 0.683), t, x, mix(t, y, 0.353), x, y),
        (x, end),
        (x - v, end),
        (x - v, y),
        (x - v, mix(y, t - h, 0.604), mix(start, x - v, 0.638), t - h, start, t - h),
        (l + v, t - h),
        (l + v, 0),
    )
    return [top] + transform([top], xx=-1, yy=-1, x=l + r, y=t)


def _dong(b):
    # A lowered x-height keeps room above the bowl for the đ stroke even
    # where caption sizes raise the other lowercase letters.
    a = _fit(b, 0.054, 0.122)
    h = min(0.839 * b.h, 0.134 * b.cap)
    y = 0.864 * b.cap
    a = replace(a, xh=min(b.xh - 0.044 * b.cap, y - 0.5 * h - b.os - 38))
    cs = latin.bowl_and_stem(a, ascender=True, right=True)
    return cs + [
        rect(a.l + 0.426 * a.span, y - h / 2, b.r - 0.016 * b.span, y + h / 2),
        rect(a.l, -73 - h, a.r, -73),
    ]


def _peso(b):
    a = _fit(b, 0.199, 0.182, 0.91, 0.825)
    # Reserve three separate strips of white inside the bowl. At the
    # heaviest grades keep a little adjustment in all three stroke widths.
    a = replace(a, v=min(a.v, 0.173 * a.span + 0.316 * b.v), h=min(a.h, 0.081 * b.cap + 0.15 * b.h))
    cs = latin.cap_bowls('P', a)
    h = min(0.643 * b.h, 0.046 * b.cap + 0.179 * b.h)
    return cs + _bands(_fit(b, 0.023, 0.023), 0.707 * b.cap, 0.156 * b.cap, h)


def _ruble(b):
    a = _fit(b, 0.172, 0.042)
    cs = latin.cap_bowls('P', a)
    y = 0.418 * b.cap
    x = b.l + 0.033 * b.span
    h = min(0.786 * b.h, 0.131 * b.cap)
    return cs + [
        rect(x, y, a.l + a.span * 0.215, y + min(a.h, 0.209 * a.cap)),
        rect(x, 0.22 * b.cap - h / 2, a.l + 0.62 * a.span, 0.22 * b.cap + h / 2),
    ]


def _turkish(b):
    a = _fit(b, 0.25, 0.034)
    l, r, t, w = a.l, a.r, a.cap, a.span
    x = l + 0.226 * w
    v, h = min(b.v, 0.336 * w), min(b.h, 0.19 * t)
    y = 0.458 * t
    cs = [
        path(
            (l, 0),
            (l, t),
            (l + v, t),
            (l + v, h),
            (mix(l + v, r - v, 0.693), h, r - v, mix(y, h, 0.678), r - v, y),
            (r, y),
            (r, mix(y, 0, 0.678), mix(x, r, 0.651), 0, x, 0),
        )
    ]
    return cs + _bands(_fit(b, 0.047, 0.326), 0.596 * t, 0.186 * t, 0.602 * b.h, 0.146 * t)


def draw(ch, b):
    if ch == '$':
        return _dollar(b)
    if ch in '¢₡₵':
        return _open_sign(b, ch)
    if ch == '¤':
        return _currency(b)
    if ch == '¥':
        return _yen(b)
    if ch in '£₤':
        return _sterling(b, ch == '₤')
    if ch == '€':
        return _euro(b)
    if ch in '฿₿':
        return _baht(b, ch == '₿')
    if ch == '₹':
        return _rupee(b)
    if ch == '₪':
        return _shekel(b)
    if ch == '₫':
        return _dong(b)
    if ch == '₱':
        return _peso(b)
    if ch == '₽':
        return _ruble(b)
    if ch == '₺':
        return _turkish(b)
    if ch == '₣':
        a = _fit(b, 0.181, 0.031)
        y = 0.215 * b.cap
        h = min(0.804 * b.h, 0.128 * b.cap)
        return latin.cap_straights("F", a) + [
            rect(b.l + 0.05 * b.span, y - h / 2, b.l + 0.647 * b.span, y + h / 2)
        ]
    if ch == '₦':
        a = _fit(b, 0.11, 0.11)
        a = replace(a, v=min(a.v, 0.16 * a.span + 0.121 * b.v))
        return latin.cap_straights('N', a) + _bands(
            _fit(b, 0.027, 0.027), 0.5 * b.cap, 0.185 * b.cap, min(0.709 * b.h, 0.115 * b.cap)
        )
    if ch == '₩':
        a = _fit(b, 0.034, 0.034, 1.061)
        a = replace(a, v=min(a.v, 0.117 * a.span + 0.252 * b.v))
        y = 0.501 * b.cap
        return latin.double_v(a, a.cap) + [
            rect(b.l + 0.018 * b.span, y - 0.453 * b.h, b.r - 0.018 * b.span, y + 0.453 * b.h)
        ]
    if ch == '₭':
        a = _fit(b, 0.16, 0.031)
        l, r, w, t = a.l, a.r, a.span, a.cap
        v, h = min(a.v, 0.31 * w), 0.816 * b.h
        d = min(1.235 * v, 0.343 * w)
        y = 0.498 * t
        return [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, y + 0.38 * h),
                (r - d, t),
                (r, t),
                (l + v + d, y),
                (r, 0),
                (r - d, 0),
                (l + v, y - 0.38 * h),
                (l + v, 0),
            ),
            rect(b.l + 0.042 * b.span, y - h / 2, b.r - 0.099 * b.span, y + h / 2),
        ]
    if ch == '₮':
        return latin.cap_straights("T", _fit(b, 0.046, 0.046)) + _bands(
            _fit(b, 0.153, 0.153), 0.436 * b.cap, 0.209 * b.cap, 0.758 * b.h, 0.241 * b.cap
        )
    if ch == '₸':
        a = _fit(b, 0.046, 0.046)
        h = min(b.h, 0.166 * b.cap)
        return latin.cap_straights('T', replace(a, cap=0.763 * b.cap, h=h)) + [
            rect(a.l, b.cap - h, a.r, b.cap)
        ]
    if ch == '⃀':
        a = _fit(b, 0.068, 0.056)
        cs = latin.open_round(a, -a.os, a.xh + a.os)
        return cs + [rect(a.l, -72 - 0.895 * b.h, a.r, -72)]
    return _historic(ch, b)


def _ligatures(ch, b):
    if ch == "₧":
        a = _fit(b, 0.08, 0.426, 0.922, 0.973)
        t = _fit(b, 0.636, 0.03, 0.883, 0.956)
        return latin.cap_bowls('P', a) + latin.stem_letter('t', t)
    if ch == "₨":
        a = _fit(b, 0.067, 0.451, 0.922, 0.937)
        s = _fit(b, 0.588, 0.043, 0.818, 0.842)
        return latin.cap_bowls('R', a) + latin.ess(s, -b.os, b.xh + b.os)
    if ch == "₯":
        from hellenic import rho

        a = _fit(b, 0.062, 0.46, 0.932, 0.94)
        p = _fit(b, 0.61, 0.077, 0.823, 0.866)
        p = replace(p, xh=0.488 * b.cap, h=min(0.211 * b.cap, p.h))
        # A distinct stroke angle in Roman identifies the joined abbreviation.
        tilt = 0.166 if not b.italic else 0.017
        return transform(latin.cap_bowls('D', a) + rho(p), xy=tilt, x=-0.244 * b.cap * tilt)
    a = _fit(b, 0.036, 0.048)
    l, r, t, w = a.l, a.r, a.cap, a.span
    v, h = min(0.91 * a.v, 0.138 * w + 0.26 * a.v), min(0.933 * a.h, 0.087 * t + 0.362 * a.h)
    start = l + 0.123 * w
    y = 0.696 * t
    hook = latin.hook(l, 0, l + 0.418 * w, 0.958 * t, v, h)
    hook = transform([hook], xx=-1, x=l + r)
    return [rect(start, 0, start + v, 0.958 * t), rect(l, y - h, r, y)] + hook


def _mill(b):
    a = _fit(b, 0.093, 0.069, 0.94, 0.93)
    post = a.l + (0.388 + 0.082 * b.dark) * a.span
    run = 0.387 * a.span
    bottom, top = -0.213 * a.xh, 1.235 * a.xh
    v = min(0.732 * b.v, 0.113 * a.span)
    return latin.arch(a, 2) + [
        path(
            (post - run / 2 - v / 2, bottom),
            (post - run / 2 + v / 2, bottom),
            (post + run / 2 + v / 2, top),
            (post + run / 2 - v / 2, top),
        )
    ]


def _manat(b):
    a = _fit(b, 0.077, 0.077)
    x, w, l, r = a.mid, a.span, a.l, a.r
    t, y = 0.693 * b.cap, 0.279 * b.cap
    v, h = min(0.973 * b.v, 0.262 * w), min(b.h, 0.203 * b.cap)
    k = 0.639
    return [
        path(
            (l, 0),
            (l, y),
            (l, mix(y, t, k), mix(x, l, k), t, x, t),
            (mix(x, r, k), t, r, mix(y, t, k), r, y),
            (r, 0),
            (r - v, 0),
            (r - v, y),
            (r - v, mix(y, t - h, k), mix(x, r - v, k), t - h, x, t - h),
            (mix(x, l + v, k), t - h, l + v, mix(y, t - h, k), l + v, y),
            (l + v, 0),
        ),
        rect(x - v / 2, 0.222 * b.cap, x + v / 2, b.cap),
    ]


def _lari(b):
    a = _fit(b, 0.067, 0.066)
    x, w, l, r = a.mid, a.span, a.l, a.r
    t, y = 0.982 * b.cap, 0.441 * b.cap
    v, h = min(0.972 * b.v, 0.243 * w), min(b.h, 0.178 * b.cap)
    k = 0.619
    cs = [
        path(
            (r, y),
            (r, mix(y, t, k), mix(x, r, k), t, x, t),
            (mix(x, l, k), t, l, mix(y, t, k), l, y),
            (l, mix(y, 0, k), mix(x, l, k), 0, x, 0),
            (x, h),
            (mix(x, l + v, k), h, l + v, mix(y, h, k), l + v, y),
            (l + v, mix(y, t - h, k), mix(x, l + v, k), t - h, x, t - h),
            (mix(x, r - v, k), t - h, r - v, mix(y, t - h, k), r - v, y),
        ),
        rect(l + 0.011 * w, 0, r - 0.036 * w, h),
    ]
    for sign in (-1, 1):
        m = x + sign * 0.118 * w
        d = min(0.72 * b.v, 0.141 * w)
        cs.append(rect(m - d / 2, 0.461 * b.cap, m + d / 2, t + 91))
    return cs


def _open_monogram(b, ch):
    # Both abbreviations start as an open bowl, with the C ending at the
    # centre of the following E or resting below the stem of a lowercase r.
    a = _fit(b, 0.058, 0.052)
    european = ch == '₠'
    l, r, w, t = a.l, a.r, a.span, a.cap
    v, h = min(0.896 * b.v, 0.253 * w), min(0.872 * b.h, 0.126 * t)
    low = 0.297 * t if european else -b.os
    x = l + 0.506 * w
    y = (t + low) / 2
    k = 0.642
    end = t - 0.063 * (t - low)
    reach = x + 0.034 * w if european else r - 0.018 * w
    cs = [
        path(
            (r, end),
            (r - 0.109 * w, t - 0.013 * t, x + 0.179 * w, t, x, t),
            (mix(x, l, k), t, l, mix(y, t, k), l, y),
            (l, mix(y, low, k), mix(x, l, k), low, x, low),
            (reach, low),
            (reach, low + h),
            (x, low + h),
            (mix(x, l + v, k), low + h, l + v, mix(y, low + h, k), l + v, y),
            (l + v, mix(y, t - h, k), mix(x, l + v, k), t - h, x, t - h),
            (x + 0.18 * w, t - h, r - 0.127 * w, end - h + 0.044 * t, r - 0.321 * h, end - h),
        )
    ]
    if european:
        post = x - 0.078 * w
        cs += [
            rect(post, 0, post + v, 0.626 * t),
            rect(post, 0, r, h),
            rect(post, low, r - 0.043 * w, low + h),
            rect(post, 0.626 * t - h, r, 0.626 * t),
        ]
    else:
        stem = replace(a, l=x - 0.071 * w, v=v, h=h, xh=0.559 * t, os=0.84 * a.os)
        cs += latin.small('r', stem)
    return cs


def _hryvnia(b):
    # Two opposed turns meet a rising central diagonal. The counters stay
    # open to either side between the terminals and the currency bars.
    a = _fit(b, 0.034, 0.034)
    l, r, x, w, t = a.l, a.r, a.mid, a.span, a.cap
    v, h = min(0.976 * b.v, 0.278 * w), min(0.965 * b.h, 0.162 * t)
    u, low = t - 0.008 * t, -b.os
    hinge = (u + low) / 2
    d = 0.538 * h
    right = r - 0.038 * w
    y = u - 0.237 * t

    def top():
        return [
            (l + 0.099 * w, u - 0.053 * t),
            (l + 0.19 * w, u - 0.016 * t, x - 0.12 * w, u, x, u),
            (mix(x, right, 0.63), u, right, mix(y, u, 0.624), right, y),
            (right, mix(y, hinge, 0.625), x + 0.249 * w, hinge + 0.058 * t - d, x, hinge - d),
        ]

    def back():
        inside = right - v
        return [
            (
                x + 0.238 * (w - v),
                hinge + 0.044 * t + d,
                inside,
                mix(y, hinge + d, 0.566),
                inside,
                y,
            ),
            (inside, mix(y, u - h, 0.627), mix(x, inside, 0.608), u - h, x, u - h),
            (
                x - 0.119 * w,
                u - h,
                l + 0.198 * w,
                u - h - 0.02 * t,
                l + 0.099 * w + 0.235 * h,
                u - h - 0.054 * t,
            ),
        ]

    def rev(seq):
        return [tuple(2 * (x if j % 2 == 0 else hinge) - q for j, q in enumerate(pt)) for pt in seq]

    high = top()
    inner = back()
    half = high + rev(inner)
    outer = path(*half, *rev(half))
    return [outer] + _bands(a, hinge, 0.179 * t, min(0.745 * b.h, 0.11 * t))


def _historic(ch, b):
    if ch in '₧₨₯₶':
        return _ligatures(ch, b)
    if ch == '₥':
        return _mill(b)
    if ch == '₼':
        return _manat(b)
    if ch == '₾':
        return _lari(b)
    if ch in '₠₢':
        return _open_monogram(b, ch)
    if ch == '₴':
        return _hryvnia(b)
    if ch == '₲':
        a = _fit(b, 0.057, 0.073, 0.958, 0.992)
        d = min(0.703 * b.v, 0.136 * a.span)
        x = a.mid + 0.012 * a.span
        # Extend the inboard arm to the currency stroke at every weight.
        return latin.open_round(a, -b.os, b.cap, True, bar_start=x) + [
            rect(x - d / 2, -80, x + d / 2, b.cap + 78)
        ]
    if ch == '₳':
        a = _fit(b, 0.049, 0.049, 0.967, 0.963)
        a = replace(a, v=min(a.v, 0.234 * a.span))
        return latin.triangle(a, a.cap, cross=False) + _bands(
            _fit(b, 0.024, 0.024), 0.375 * b.cap, 0.186 * b.cap, 0.583 * b.h
        )
    raise KeyError(ch)
