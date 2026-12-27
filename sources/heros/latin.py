"""Anodyne's Latin masters. Draw the inside and outside independently.

The primary drawings are parameterised by stem and available white, so a
change in grade never moves the baseline or shortens an ascender. Independent
inner controls keep the arches full at Thin and the paper open at Black.
"""

from dataclasses import replace

from fontTools.misc.bezierTools import curveCurveIntersections, splitCubicAtT, splitCubic

from drawing import mix, oval, path, rect, ring, transform


def triangle(b, top, cross=True, base=False):
    """A, Λ and Δ. The bar drops as the acute white approaches it."""
    l, r, m, w = b.l, b.r, b.mid, b.span
    v = min(b.v * (1.025 + 0.04 * b.dark), w * 0.306)
    apex = min(v * 1.14, w * 0.349)
    left, right = m - apex * 0.52, m + apex * 0.48
    gap = max(28, v * 1.18)
    peak = top - gap
    h = min(b.h * 0.955, top * 0.185)
    y = 0 if base else 0.261 * top - 0.037 * top * b.dark
    if isinstance(cross, tuple):
        y, h = cross

    def inner(k, x):
        return mix(x, m, k / peak)

    if not cross:
        return [path((l, 0), (left, top), (right, top), (r, 0), (r - v, 0), (m, peak), (l + v, 0))]
    if base:
        outer = path((l, 0), (left, top), (right, top), (r, 0))
    else:
        outer = path(
            (l, 0),
            (left, top),
            (right, top),
            (r, 0),
            (r - v, 0),
            (inner(y, r - v), y),
            (inner(y, l + v), y),
            (l + v, 0),
        )
    return [
        outer,
        path((inner(y + h, l + v), y + h), (m, peak), (inner(y + h, r - v), y + h), hole=True),
    ]


def double_v(b, top, *, letter=False):
    l, m, r, w = b.l, b.mid, b.r, b.span
    # Keep both the two inner joins and the taper visible in narrow
    # widths. A sloping limit prevents a plateau in the darkest grades.
    if not letter or b.mono:
        # Composite strokes and fixed cells have their own fitted weight.
        d = min(b.v * (1.103 - 0.13 * b.dark), w * 0.184 + 0.138 * b.v)
        foot, k, joint = 0.25 * w, d * 0.55, 1.08 * d
    else:
        weight = _lowercase_weight(b)
        # The leading legs approach vertical in the oblique. Give them a
        # little more body, especially in the narrow text cut.
        extra = 0.0
        if b.italic:
            extra = (0.057 if b.condensed and top > b.xh else 0.031) * (1 - 0.735 * weight)
        d = min(b.v * (1.144 - 0.133 * weight + extra), w * 0.184 + 0.138 * b.v)
        # Bring the feet towards the centre and raise the two valleys.
        foot = w * (0.265 + 0.022 * weight)
        k = d * (0.511 - 0.044 * weight)
        joint = 1.21 * d
    fl, fr = l + foot, r - foot
    return [
        path(
            (l, top),
            (l + d, top),
            (fl, joint),
            (m - k, top),
            (m + k, top),
            (fr, joint),
            (r - d, top),
            (r, top),
            (fr + k, 0),
            (fr - k, 0),
            (m, top - 1.11 * d),
            (fl + k, 0),
            (fl - k, 0),
        )
    ]


def diagonal_cross(b, top, bottom=0):
    l, m, r, w = b.l, b.mid, b.r, b.span
    d = min(b.v * 1.18, w * 0.355)
    # Shift the intersection up. The top arms are shorter and slightly inset.
    k = 0.035 * w
    cy = mix(bottom, top, 0.513)
    offset = 0.5 * d * (top - bottom) / (w - k - d)
    return [
        path(
            (l, bottom),
            (m - 0.53 * d, cy),
            (l + k, top),
            (l + k + d, top),
            (m, cy + offset),
            (r - k - 0.95 * d, top),
            (r - k, top),
            (m + 0.52 * d, cy),
            (r, bottom),
            (r - d, bottom),
            (m, cy - offset),
            (l + 0.965 * d, bottom),
        )
    ]


def vee(b, top, *, letter=False):
    w = b.span
    weight = _lowercase_weight(b)
    stroke = (1.082 - 0.064 * weight) if letter else 1.04
    v = min(stroke * b.v, w * 0.265 + 0.173 * b.v, w * 0.331)
    foot = ((0.533 - 0.071 * weight) if letter else 0.574) * v
    return [
        path(
            (b.l, top),
            (b.l + v, top),
            (b.mid, 1.21 * v),
            (b.r - v, top),
            (b.r, top),
            (b.mid + foot, 0),
            (b.mid - foot, 0),
        )
    ]


def zed(b, top, join=None):
    l, r = b.l, b.r
    h = min(b.h, top * 0.236)
    d = min((1.355 - 0.142 * b.dark) * b.v, 0.42 * b.span)
    head = l + b.span * 0.033 if join is None else join
    return [
        path(
            (l, 0),
            (l, 0.94 * h),
            (r - d, top - h),
            (head, top - h),
            (head, top),
            (r, top),
            (r, top - 0.94 * h),
            (l + d, h),
            (r, h),
            (r, 0),
        )
    ]


def kay(b, top, stem_top=None):
    l, r, w = b.l, b.r, b.span
    v = min(b.v, 0.314 * w)
    d = min(v * 1.27, 0.395 * w)
    a = l + v
    # In the small k the joint is above the mathematical centre to make
    # room for the foot. The junction stays off the back of the stem.
    j = 0.390 * top if stem_top else 0.35 * top
    cut = mix(a, r, 0.34)
    y = j + (top - j) * (cut - a) / (r - a)
    return [
        path(
            (l, 0),
            (l, stem_top or top),
            (a, stem_top or top),
            (a, min(top - 0.05 * top, j + d * (top - j) / (r - a))),
            (r - 0.017 * w - d, top),
            (r - 0.017 * w, top),
            (cut, y),
            (r, 0),
            (r - 1.01 * d, 0),
            (cut - 0.68 * v, y - 0.79 * v),
            (a, j),
            (a, 0),
        )
    ]


def n_strokes(b):
    # At small widths a constant *horizontal* diagonal fattening closes
    # the counters on both sides. Work from perpendicular stroke thickness,
    # then limit the amount either stem can take from the remaining white.
    v = min(b.v * 0.966, b.span * 0.296)
    slope = (b.span - v) / b.cap
    d = min(b.span * 0.405, max(1.052 * v, v * (1.04 - 0.149 * b.dark) * (1 + slope**2) ** 0.5))
    return v, d


def cap_straights(ch, b):
    l, r, m, w, t, v, h = b.l, b.r, b.mid, b.span, b.cap, b.v, b.h
    if ch == "A":
        return triangle(b, t)
    if ch in "EFL":
        mid = t * 0.515
        if ch == "L":
            return [path((l, 0), (l, t), (l + v, t), (l + v, h), (r, h), (r, 0))]
        r2 = r - (0.076 if ch == "E" else 0.085) * w
        shoulder = min(t - h - 23, mid + 0.488 * h)
        tail = max(h + 23, mid - 0.488 * h)
        nodes = [
            (l, t),
            (r - 0.018 * w, t),
            (r - 0.018 * w, t - h),
            (l + v, t - h),
            (l + v, shoulder),
            (r2, shoulder),
            (r2, tail),
            (l + v, tail),
        ]
        nodes += [(l + v, h), (r, h), (r, 0)] if ch == "E" else [(l + v, 0)]
        return [path((l, 0), *nodes)]
    if ch == "H":
        lo, hi = t * 0.514 - 0.5 * h, t * 0.514 + 0.5 * h
        return [
            path(
                (l, 0),
                (l, t),
                (l + v, t),
                (l + v, hi),
                (r - v, hi),
                (r - v, t),
                (r, t),
                (r, 0),
                (r - v, 0),
                (r - v, lo),
                (l + v, lo),
                (l + v, 0),
            )
        ]
    if ch == "I":
        if b.mono or b.variant == 'serif':
            x, y = m - v / 2, m + v / 2
            h = min(h * 0.92, t * 0.19)
            return [
                path(
                    (l, 0),
                    (l, h),
                    (x, h),
                    (x, t - h),
                    (l, t - h),
                    (l, t),
                    (r, t),
                    (r, t - h),
                    (y, t - h),
                    (y, h),
                    (r, h),
                    (r, 0),
                )
            ]
        return [rect(m - v / 2, 0, m + v / 2, t)]
    if ch == "K":
        return kay(b, t)
    if ch == "M":
        v = min(0.964 * v, w * 0.209)
        k = min(v * 1.47, w * (0.299 if b.small else 0.285))
        # Reverse diagonals end flat. The inner vertex stays well above
        # baseline even as the side stems move apart.
        tip = 0.044 * t + v * 0.79
        ht = t - min(0.51 * t, 1.32 * v)
        return [
            path(
                (l, 0),
                (l, t),
                (l + k, t),
                (m, tip),
                (r - k, t),
                (r, t),
                (r, 0),
                (r - v, 0),
                (r - v, ht),
                (m + v * 0.49, 0),
                (m - v * 0.49, 0),
                (l + v, ht),
                (l + v, 0),
            )
        ]
    if ch == "N":
        v, d = n_strokes(b)
        outer = t * max(0.15, (w - v - d) / (w - d))
        return [
            path(
                (l, 0),
                (l, t),
                (l + d, t),
                (r - v, t - outer),
                (r - v, t),
                (r, t),
                (r, 0),
                (r - d, 0),
                (l + v, outer),
                (l + v, 0),
            )
        ]
    if ch == "T":
        return [
            path(
                (l, t - h),
                (l, t),
                (r, t),
                (r, t - h),
                (m + v / 2, t - h),
                (m + v / 2, 0),
                (m - v / 2, 0),
                (m - v / 2, t - h),
            )
        ]
    if ch == "V":
        return vee(b, t, letter=True)
    if ch == "W":
        return double_v(b, t, letter=True)
    if ch == "X":
        return diagonal_cross(b, t)
    if ch == "Y":
        d = min((1.216 - 0.095 * _lowercase_weight(b)) * v, w * 0.35)
        y = 0.398 * t
        return [
            path(
                (l, t),
                (l + d, t),
                (m, y + v * 0.94),
                (r - d, t),
                (r, t),
                (m + v / 2, y),
                (m + v / 2, 0),
                (m - v / 2, 0),
                (m - v / 2, y),
            )
        ]
    if ch == "Z":
        return zed(b, t)
    raise KeyError(ch)


def open_round(b, bottom, top, spur=False, slashed=False, lowercase=False, bar_start=None):
    """C / c, or G with an independently cut lower-right spur."""
    l, r, w = b.l, b.r, b.span
    thick, h = _round_frame(b) if lowercase else (b.thick, b.h)
    v = min(thick, w * 0.322)
    height = top - bottom
    y, x = mix(bottom, top, 0.49), b.mid + 0.013 * w
    upper = top - height * (0.273 if slashed else 0.316 if spur else 0.334)
    if lowercase:
        upper -= height * (0.007 + 0.021 * _lowercase_weight(b))
    lower = bottom + height * 0.344
    lip = r - 0.016 * w
    cap = min(v, (0.277 if lowercase else 0.257) * w)
    dx = 0.025 * w
    ytop, ybot = top - h, bottom + h
    k = 0.605
    if spur:
        dx = 0
    drawing = [
        (lip - 0.051 * w, mix(upper, top, 0.665), mix(x, lip, 0.61), top, x, top),
        (mix(x, l, k), top, l, mix(y, top, k), l, y),
        (l, mix(y, bottom, k), mix(x, l, k), bottom, x - dx, bottom),
    ]
    if not spur:
        drawing += [
            (mix(x, r, 0.61), bottom, r - 0.045 * w, mix(lower, bottom, 0.676), r, lower),
            (r - cap, lower),
            (r - cap - 0.05 * w, mix(lower, ybot, 0.653), mix(x, r - cap, 0.61), ybot, x, ybot),
        ]
    else:
        z = bottom + (0.472 if slashed else 0.525) * height
        f = min(h, 0.18 * height)
        start = x + (0.029 + 0.024 * _lowercase_weight(b)) * w
        if bar_start is not None:
            start = bar_start
        inside = r - 0.90 * v
        # The bottom arc ends tangent to the same virtual oval on both
        # sides of the notch. A long tapered spike here is visible at Thin.
        shoulder = 0.64 - 0.209 * b.dark
        arc = splitCubicAtT(
            (x, bottom), (mix(x, r, 0.635), bottom), (r, mix(z, bottom, 0.641)), (r, z), shoulder
        )[0]
        drawing += [
            tuple(value for pt in arc[1:] for value in pt),
            (r - min(0.62 * v, 0.159 * w), bottom + b.os),
            (r, bottom + b.os),
            (r, z),
            (start, z),
            (start, z - f),
            (inside, z - f),
            (inside, mix(z - f, ybot, 0.641), mix(x, inside, 0.635), ybot, x, ybot),
        ]
    drawing += [
        (mix(x, l + v, k), ybot, l + v, mix(y, ybot, k), l + v, y),
        (l + v, mix(y, ytop, k), mix(x, l + v, k), ytop, x, ytop),
        (
            mix(x, lip - cap, 0.58),
            ytop,
            lip - cap - 0.052 * w,
            mix(upper, ytop, 0.674),
            lip - cap,
            upper,
        ),
    ]
    return [path((lip, upper), *drawing)]


def right_hole(x, y0, r, y1, shoulder, k=0.59):
    cy = (y0 + y1) / 2
    s = mix(shoulder, r, k)
    return path(
        (x, y0),
        (x, y1),
        (shoulder, y1),
        (s, y1, r, mix(cy, y1, k), r, cy),
        (r, mix(cy, y0, k), s, y0, shoulder, y0),
        hole=True,
    )


def cap_bowls(ch, b, descend=False):
    l, r, w, t, v, h = b.l, b.r, b.span, b.cap, b.v, b.h
    v = min(v, w * 0.338)
    thick = min(v * 1.045, w * 0.34)
    if ch == "D":
        s = l + 0.433 * w
        y = t * 0.502
        return [
            path(
                (l, 0),
                (l, t),
                (s, t),
                (l + 0.806 * w, t, r, 0.804 * t, r, y),
                (r, 0.194 * t, l + 0.803 * w, 0, s, 0),
            ),
            right_hole(l + v, h, r - thick, t - h, s, 0.632),
        ]
    if ch == "B":
        z = 0.522 * t
        h = min(h, t * 0.218)
        s, a, end = l + 0.569 * w, r - 0.055 * w, l + 0.561 * w
        notch = r - 0.208 * w
        return [
            path(
                (l, 0),
                (l, t),
                (s, t),
                (l + 0.811 * w, t, a, t - 0.077 * t, a, 0.753 * t),
                (a, 0.658 * t, r - 0.095 * w, 0.584 * t, notch, z),
                (r - 0.064 * w, z - 0.037 * t, r, 0.406 * t, r, 0.283 * t),
                (r, 0.11 * t, r - 0.147 * w, 0, end, 0),
            ),
            right_hole(l + v, z + 0.469 * h, a - thick, t - h, min(s, r - thick - 0.19 * w)),
            right_hole(l + v, h, r - thick, z - 0.489 * h, min(end, r - thick - 0.184 * w)),
        ]
    # A delicate notch above the spring of R's leg. The terminal is a
    # drawn curve, not a second diagonal pasted onto P.
    z = (0.418 - 0.037 * _lowercase_weight(b) if ch == 'P' else 0.443) * t
    h = min(h, t * 0.209)
    a = r if ch == 'P' else r - 0.033 * w
    s = l + 0.548 * w
    outer = [(l, t), (s, t), (l + 0.823 * w, t, a, 0.886 * t, a, 0.708 * t)]
    if ch == "P":
        outer += [(a, 0.538 * t, r - 0.175 * w, z, s, z), (l + v, z), (l + v, 0)]
    else:
        # Trim the lower part of the bowl and the upper bend of the leg
        # at their true intersection. A fixed notch will appear too high
        # at display sizes and will pinch off the join at thin weights.
        e = r - 0.054 * w
        y = 0.177 * t
        k = 0.652
        stem = e - 0.987 * v
        foot = r - v - 0.016 * w
        shoulder = min(s, stem - 0.101 * w)
        bowl = ((a, 0.708 * t), (a, mix(0.708 * t, z, 0.617)), (mix(s, a, 0.632), z), (s, z))
        leg = ((shoulder, z + h), (mix(shoulder, e, k), z + h), (e, mix(y, z + h, k)), (e, y))
        junction = min(curveCurveIntersections(bowl, leg), key=lambda p: p.t1)
        first = splitCubicAtT(*bowl, junction.t1)[0]
        last = splitCubicAtT(*leg, junction.t2)[1]
        outer += [
            (*first[1], *first[2], *junction.pt),
            (*last[1], *last[2], e, y),
        ]
        if descend:
            # Small-cap R with a long right leg. Preserve the tangent at
            # the shoulder, then turn the stem under the baseline.
            low = b.desc
            finish = e + 0.191 * w
            thickness = min(h * 0.917, -0.48 * low)
            mid = 0.312 * low
            outer += [
                (e, mid),
                (
                    e,
                    mix(mid, low + thickness, k),
                    mix(finish, e, k),
                    low + thickness,
                    finish,
                    low + thickness,
                ),
                (finish + 0.074 * w, low + thickness),
                (finish + 0.074 * w, low),
                (finish, low),
                (mix(finish, stem, k), low, stem, mix(mid, low, k), stem, mid),
                (stem, y),
            ]
        else:
            outer += [
                (e, 0.093 * t, e + 0.005 * w, 0.051 * t, r, 0),
                (foot, 0),
                (stem + 0.003 * w, 0.042 * t, stem, 0.1 * t, stem, y),
            ]
        outer += [
            (stem, mix(y, z, k), mix(shoulder, stem, k), z, shoulder, z),
            (l + v, z),
            (l + v, 0),
        ]
    return [
        path((l, 0), *outer),
        right_hole(l + v, z + h, a - thick, t - h, min(s, a - thick - 0.142 * w)),
    ]


def ess(b, bottom, top, lowercase=False):
    """S and s. Both sides of the spine run tangent to the central band.

    Close the bowls towards their centres, including the control handles.
    At the light end the two paths still describe parallel curves.
    """
    l, r, w, t = b.l, b.r, b.span, top - bottom
    v = min(b.thick, 0.289 * w)
    h = min(b.h, 0.212 * t)
    if lowercase:
        weight = _lowercase_weight(b)
        shoulder = 0.082 * min(1.0, b.dark / 0.38) - 0.075 * weight + 0.039 * _condensed_gain(b)
        h = min(b.h * (1 + shoulder), 0.212 * t)
    ul, ur = l + 0.042 * w, r - 0.039 * w
    top_x, bot_x = l + 0.486 * w, l + 0.502 * w
    u, d = top - t * 0.285, bottom + t * 0.282
    shoulder, foot = top - t * 0.304, bottom + t * 0.324
    k = 0.626
    slope = 0.21 * t / w

    def turn_top(left, right, y):
        return [
            (right, mix(shoulder, y, k), mix(top_x, right, k), y, top_x, y),
            (mix(top_x, left, k), y, left, mix(u, y, k), left, u),
        ]

    def turn_bottom(left, right, y):
        return [
            (right, mix(d, y, k), mix(bot_x, right, k), y, bot_x, y),
            (mix(bot_x, left, k), y, left, mix(foot, y, k), left, foot),
        ]

    def spine(left, right, offset):
        x, y = l + 0.49 * w, bottom + 0.505 * t + offset
        a, c = 0.63 * (x - left), 0.63 * (right - x)
        return [
            (left, mix(u, y + slope * a, 0.74), x - a, y + slope * a, x, y),
            (x + c, y - slope * c, right, mix(d, y - slope * c, 0.74), right, d),
        ]

    def backwards(start, nodes):
        pts = [start] + [s[4:] for s in nodes]
        return [s[2:4] + s[:2] + p for p, s in reversed(list(zip(pts, nodes)))]

    ksp = min(b.h * 0.568, 0.119 * t) if lowercase else h * 0.553
    it = ur - v * 0.97
    ib = l + v * 0.97
    return [
        path(
            (ur, shoulder),
            *turn_top(ul, ur, top),
            *spine(ul, r - v, -ksp),
            *turn_bottom(ib, r - v, bottom + h),
            (l, foot),
            *backwards((r, d), turn_bottom(l, r, bottom)),
            *backwards((ul + v, u), spine(ul + v, r, ksp)),
            *backwards((it, shoulder), turn_top(ul + v, it, top - h)),
        )
    ]


def cup(b, bottom, top):
    l, r, w, m = b.l, b.r, b.span, b.mid
    y = mix(bottom, top, 0.385)
    v, h = min(b.v, w * 0.34), b.h
    return [
        path(
            (l, top),
            (l, y),
            (l, y - 0.26 * (top - bottom), m - 0.321 * w, bottom, m, bottom),
            (m + 0.313 * w, bottom, r, y - 0.25 * (top - bottom), r, y),
            (r, top),
            (r - v, top),
            (r - v, y),
            (r - v, mix(y, bottom + h, 0.65), mix(m, r - v, 0.637), bottom + h, m, bottom + h),
            (mix(m, l + v, 0.637), bottom + h, l + v, mix(y, bottom + h, 0.65), l + v, y),
            (l + v, top),
        )
    ]


def _cap_horizontal(b):
    # The long flats in Heros keep their strength in the condensed cuts.
    # Withdraw the extra weight as the counters approach their limits.
    gain = min(1, b.dark / 0.38, max(0, (0.31 - b.h / b.cap) / 0.11))
    return b.h * (1 + gain * (0.117 if b.condensed else 0.054))


def capital(ch, b):
    if ch in 'ABDEFGHJLOPQRTUZ':
        b = replace(b, h=_cap_horizontal(b))
    l, r, t, w, v, h = b.l, b.r, b.cap, b.span, b.v, b.h
    if ch in "OQ":
        cs = ring(l, -b.os, r, t + b.os, min(b.thick, 0.33 * w), h, 0.584, 0.60)
        if ch == 'Q':
            # Tight join at four o'clock. Project beyond the rounded bottom
            # while leaving space for the next cap.
            depth = 60 - 17 * b.dark
            x, y = l + (0.607 - 0.042 * b.dark**2) * w, (0.251 + 0.036 * b.dark**2) * t
            end = r - 0.016 * w
            tail = min(v * 0.90, t * 0.207)
            dx, dy = 0.316 * tail, 0.382 * tail
            cs.append(
                path(
                    (x - dx, y - dy),
                    (x + dx, y + dy),
                    (end, -depth + 2 * dy),
                    (end - 2 * dx, -depth),
                )
            )
        return cs
    if ch in 'CG':
        return open_round(b, -b.os, t + b.os, ch == 'G')
    if ch in 'BDPR':
        return cap_bowls(ch, b)
    if ch == 'S':
        return ess(b, -b.os, t + b.os)
    if ch == 'U':
        return cup(b, -b.os, t)
    if ch == 'J':
        d = b.desc * 0.83 if b.variant == 'descender' else -b.os
        v = min(v, 0.376 * w)
        y = mix(d, t, 0.331)
        m = l + 0.489 * w
        cs = [
            path(
                (l, y),
                (l, d + 0.085 * t, l + 0.138 * w, d, m, d),
                (r - 0.17 * w, d, r, d + 0.086 * t, r, y),
                (r, t),
                (r - v, t),
                (r - v, y),
                (r - v, mix(y, d + h, 0.72), mix(m, r - v, 0.67), d + h, m, d + h),
                (mix(m, l + v, 0.69), d + h, l + v, mix(y, d + h, 0.71), l + v, y),
            )
        ]
        if b.mono:
            cs.append(rect(l + 0.11 * w, t - h, r, t))
        return cs
    return cap_straights(ch, b)


def _round_frame(b):
    # Maintain a common weight around the open and closed lowercase bowls.
    # The condensed shoulders lose less weight than their supporting stems.
    weight = _lowercase_weight(b)
    gain = min(1.0, b.dark / 0.38)
    h = b.h * (1 + 0.088 * gain - 0.061 * weight + 0.055 * _condensed_gain(b))
    return b.thick * (1 + 0.008 * gain - 0.036 * weight), h


def bowl_and_stem(b, ascender=False, descender=False, right=False, loop=False):
    """b d p q and g. A real stem, not a tapered offset through the joint."""
    l, r, w = b.l, b.r, b.span
    v = min(b.v, 0.341 * w)
    weight = _lowercase_weight(b)
    thick, h = _round_frame(b)
    thick = min(thick, 0.354 * w)
    h = min(h * (1 + 0.012 * min(1, b.dark / 0.38) + 0.022 * weight), 0.233 * b.xh)
    up = b.cap if ascender else b.xh
    down = b.desc if descender else 0
    base = -b.os
    top = b.xh + b.os
    y = (base + top) / 2
    # Shorten the cuts at both ends of the stem as the bowl grows, leaving
    # enough black across the two oblique joins. Thin keeps a deeper cut.
    gain = min(1.0, b.dark / 0.38)
    x = l + (0.535 - 0.016 * gain + 0.038 * weight) * w
    k = 0.604
    narrow = _condensed_gain(b)
    upper = 0.259 - gain * (0.101 if ascender else 0.088) - 0.011 * weight + 0.009 * narrow
    lower = 0.259 - gain * (0.099 if ascender else 0.113) + 0.011 * narrow
    if ascender:
        lower -= 0.021 * weight * (1 - 0.58 * narrow)
    hi, lo = top - (top - base) * upper, base + (top - base) * lower
    stem = l + v
    post = stem - v * (0 if ascender else 0.055 * (1 - 0.75 * weight))
    foot = stem - v * (0.071 * (1 - weight) if ascender else 0)
    gap = x - post
    reach = x - foot
    outside = [
        (l, up),
        (post, up),
        (post, hi),
        (post + 0.238 * gap, mix(hi, top, 0.659), x - 0.449 * gap, top, x, top),
        (mix(x, r, k), top, r, mix(y, top, k), r, y),
        (r, mix(y, base, k), mix(x, r, k), base, x, base),
        (x - 0.44 * reach, base, foot + 0.246 * reach, mix(lo, base, 0.671), foot, lo),
    ]
    if not loop:
        outside.append((foot, down))
        outer = path((l, down), *outside)
    else:
        # Draw this reflected along with the right stem. The inside of the
        # descending arc has a shorter return when the body becomes very dark.
        low = b.desc
        xg = l + 0.518 * w
        yj = min(0.063 * b.xh, (lo + low) * 0.135)
        hg = min(h * (0.922 - 0.12 * weight), 0.476 * (base - low))
        cut = low + min(0.76 * (base - low), max(1.38 * hg, 0.289 * b.xh))
        # The oblique needs extra reach below the baseline after shearing.
        cs = r - (0.042 if b.italic else 0.049) * w
        end = cs - min(v, 0.278 * w)
        inside = low + hg
        outside += [
            (stem, yj),
            (stem, mix(yj, inside, 0.694), mix(xg, stem, 0.67), inside, xg, inside),
            (mix(xg, end, 0.652), inside, end - 0.014 * w, mix(cut, inside, 0.78), end, cut),
            (cs, cut),
            (cs - 0.01 * w, mix(cut, low, 0.68), mix(xg, cs, 0.617), low, xg, low),
            (mix(xg, l, 0.655), low, l, mix(yj, low, 0.605), l, yj),
        ]
        outer = path((l, yj), *outside)
    inner = oval(stem, base + h, r - thick, top - h, 0.601, hole=True)
    cs = [outer, inner]
    return transform(cs, xx=-1, x=l + r) if right else cs


def _lowercase_weight(b):
    """Progress between the regular and bold Heros proportions."""
    return min(1.0, max(0.0, (b.dark - 0.38) / 0.385))


def _condensed_gain(b):
    # Condensing reduces the posts more than the horizontals in Heros.
    # Fade the difference at Thin where the strokes are close to monoline.
    return min(1.0, b.dark / 0.38) if b.condensed else 0.0


def arch(b, count=1, tall=False, down=0):
    """A high outer shoulder flows into a slightly longer inner curve."""
    l, r, w = b.l, b.r, b.span
    weight = _lowercase_weight(b)
    v = min(b.v * (0.979 if count == 2 else 1), w * (0.233 if count == 2 else 0.34))
    top = b.xh + b.os
    h = b.h * (1.041 + 0.037 * weight + 0.069 * _condensed_gain(b))
    a = (0.935 + 0.056 * weight) * v
    p = [(l, b.cap if tall else b.xh), (l + a, b.cap if tall else b.xh)]
    root = b.xh * (0.552 + 0.046 * weight if count == 1 else 0.612 - 0.009 * weight)
    widths = [(l, r)] if count == 1 else [(l, b.mid + 0.488 * v), (b.mid - 0.512 * v, r)]
    # The two tangencies on the right post sit at different heights.
    # Moving the outer one up keeps the turn full just below the crown.
    y = (0.747 - (0.074 if count == 1 else 0.043) * weight) * b.xh
    inner_y = y - min(0.055 * b.xh, 0.335 * v)
    falling = None
    summits = []
    for i, (left, right) in enumerate(widths):
        join = left + a
        x = mix(left, right, (0.601 if i == 0 else 0.588) + 0.022 * weight)
        summits.append(x)
        hidden = left + v * min(0.755, 0.265 + 0.67 * b.dark)
        outside = (
            (x, top),
            (mix(x, hidden, 0.629), top),
            (hidden, mix(root, top, 0.636)),
            (hidden, root),
        )
        if falling is not None:
            # Cut both halves at the same tangent meeting, rather than
            # extending a sliver of backtracking contour down the stem.
            cut = min(curveCurveIntersections(falling, outside), key=lambda p: p.t1)
            half = splitCubicAtT(*falling, cut.t1)[0]
            p[-1] = (*half[1], *half[2], *cut.pt)
            arc = splitCubicAtT(*outside, cut.t2)[0]
        else:
            arc = splitCubic(*outside, join, False)[0]
            p.append((join, arc[-1][1]))
        falling = ((x, top), (mix(x, right, 0.606), top), (right, mix(top, y, 0.362)), (right, y))
        p += [(*arc[2], *arc[1], x, top), (*falling[1], *falling[2], *falling[3])]
    p.append((r, down))
    for i, (left, right) in reversed(list(enumerate(widths))):
        u, a1 = right - v, left + v
        x = summits[i] - (0.29 + 0.045 * weight) * v
        h1 = top - h
        p += [
            (u, down if i == count - 1 else 0),
            (u, inner_y),
            (u, mix(inner_y, h1, 0.626), mix(u, x, 0.38), h1, x, h1),
            (mix(x, a1, 0.603), h1, a1, mix(root, h1, 0.607), a1, root),
            (a1, 0),
        ]
    return [path((l, 0), *p)]


def lowercase_a(b):
    l, r, w, top = b.l, b.r, b.span, b.xh + b.os
    y0 = -b.os
    weight = _lowercase_weight(b)
    # Tuck the tail in as strokes get heavier, leaving the bowl its width.
    spout = w * (0.085 if b.variant == 'flat' else 0.163 - 0.097 * b.dark - 0.015 * weight)
    right = r - spout
    v = min(b.v * (1 - 0.022 * weight), 0.32 * (right - l))
    post = right - v
    h = min(b.h * (1.084 - 0.056 * weight + 0.032 * _condensed_gain(b)), 0.217 * top)
    u = l + (0.469 + 0.021 * weight) * w
    y = top * (0.735 - 0.036 * weight)
    lip = l + (0.047 - 0.022 * weight) * w
    lip_y = top * (0.685 - 0.026 * weight)
    end = y0 * 0.47 * (1 - weight)
    htail = min(b.h * (0.986 - 0.624 * weight), top * 0.15)
    heel = post + (0.033 - 0.021 * weight) * v
    k = 0.65
    # Carry the underside back to a low spring. The rising inner wall
    # has a higher tangent on the stem, especially in the heavy weights.
    spring = top * (0.114 + 0.009 * weight)
    floor = l + w * (0.353 - 0.018 * weight)
    rise = top * (0.336 + 0.071 * weight)
    inner_l = l + v * (1.044 - 0.023 * weight)
    inner_y = y0 + h * (0.948 + 0.05 * weight)
    # The spine has its own weight so the small counter stays open.
    cx = max(mix(l, post, 0.556), mix(inner_l, post, 0.38))
    cy = top * (0.256 + 0.018 * weight)
    band = min(b.h * (0.984 - 0.16 * weight), top * 0.174)
    c2 = top * (0.488 + 0.012 * weight) - 0.479 * band
    spine = c2 + band
    angle = 0.152 * top / w

    def arc(x, z):
        x1 = mix(x, cx, 0.311)
        return (x1, z - (cx - x1) * angle, x, mix(cy, z, 0.723), x, cy)

    tail = right + (0.72 - 0.29 * weight) * spout
    # Flatten the underside at Bold so the shortened tail sits firmly
    # on the baseline, without producing a spindly projecting spur.
    seat = mix(tail - 0.08 * spout, heel + 0.178 * v, weight)
    small = end + htail
    outside = path(
        (r, small + min(0.06 * h, 0.067 * spout) - 0.356 * weight * spout),
        (tail, small),
        (
            mix(right, tail, 0.33),
            small + 0.016 * weight * top,
            right,
            small + 0.036 * top,
            right,
            small + 0.089 * top,
        ),
        (right, y),
        (right, mix(y, top, 0.65), mix(u, right, k), top, u, top),
        (mix(u, lip, k), top, lip + 0.012 * w, mix(top, lip_y, 0.274), lip, lip_y),
        (lip + 1.01 * v, lip_y),
        (
            lip + 1.074 * v,
            mix(lip_y, top - h, 0.697),
            mix(u, lip + v, k),
            top - h,
            u,
            top - h,
        ),
        (mix(u, post, k), top - h, post, mix(y, top - h, 0.626), post, y - 0.018 * top),
        (
            post,
            mix(y, spine, 0.77),
            mix(post, cx, 0.399),
            spine + angle * 0.601 * (post - cx),
            cx,
            spine,
        ),
        arc(l, spine),
        (l, mix(cy, y0, 0.63), l + 0.131 * w, y0, floor, y0),
        (
            mix(floor, heel, 0.39),
            y0,
            mix(floor, heel, 0.729),
            mix(y0, spring, 0.348),
            heel,
            spring,
        ),
        (mix(heel, seat, 0.068), mix(spring, end, 0.604), mix(heel, seat, 0.514), end, seat, end),
        (mix(seat, r, 0.39), end, r, end + 0.015 * htail, r, end + 0.111 * htail),
    )
    if b.variant == 'flat':
        # The alternate has an upright heel, opened head and short cut
        # on the ear. The counter keeps its diagonal stress.
        ear = l + 0.096 * w
        outside = path(
            (right, 0),
            (right, y),
            (right, mix(y, top, 0.662), mix(u, right, k), top, u, top),
            (mix(u, ear, 0.459), top, ear + 0.161 * w, top - 0.019 * top, ear, top - 0.091 * top),
            (ear + 0.261 * h, top - 0.097 * top - 0.901 * h),
            (ear + 0.158 * w, top - 0.021 * top - h, mix(u, ear, 0.462), top - h, u, top - h),
            (mix(u, post, k), top - h, post, mix(y, top - h, 0.626), post, y - 0.018 * top),
            (
                post,
                mix(y, spine, 0.77),
                mix(post, cx, 0.419),
                spine + angle * 0.601 * (post - cx),
                cx,
                spine,
            ),
            arc(l, spine),
            (l, mix(cy, y0, 0.63), l + 0.131 * w, y0, floor, y0),
            (
                mix(floor, post, 0.398),
                y0,
                mix(floor, post, 0.735),
                mix(y0, spring, 0.354),
                post,
                spring,
            ),
            (post, 0),
        )
    p = arc(inner_l, c2)
    inner = path(
        (post, rise),
        (post, mix(rise, inner_y, 0.615), mix(cx, post, 0.507 + 0.096 * weight), inner_y, cx, inner_y),
        (mix(cx, inner_l, 0.64), inner_y, inner_l, mix(cy, inner_y, 0.702), inner_l, cy),
        p[2:4] + p[:2] + (cx, c2),
        (
            mix(cx, post, 0.523),
            c2 + angle * 0.523 * (post - cx),
            mix(cx, post, 0.791),
            c2 + 0.027 * top,
            post,
            c2 + (0.055 - 0.011 * weight) * top,
        ),
        hole=True,
    )
    return [outside, inner]


def lowercase_e(b):
    l, r, w, x = b.l, b.r, b.span, b.mid
    y0, top, y = -b.os, b.xh + b.os, b.xh * 0.49
    weight = _lowercase_weight(b)
    v = min(b.thick * (1.013 - 0.032 * weight), w * 0.334)
    # Let the lower curve carry the same weight as the top of the eye.
    # The crossbar grows more slowly so the small opening stays legible.
    narrow = _condensed_gain(b)
    h = min(b.h * (1.087 - 0.114 * weight + (0.049 + 0.055 * weight) * narrow), 0.225 * b.xh)
    bar = min(b.h * (0.959 - 0.108 * weight + (0.057 - 0.029 * weight) * narrow), 0.199 * b.xh)
    m = b.xh * 0.519
    bar_top = m + 0.5 * bar
    bar_bottom = m - 0.5 * bar
    y = max(y, bar_bottom + 4)
    end = r - 0.022 * w
    opening = b.xh * (0.304 - 0.021 * weight)
    k = 0.60
    low = y0 + h
    tip = end - 0.966 * v
    outside = path(
        (r, bar_bottom),
        (r, y),
        (r, mix(y, top, 0.661), mix(x, r, k), top, x, top),
        (mix(x, l, k), top, l, mix(y, top, k), l, y),
        (l, mix(y, y0, 0.631), mix(x, l, k), y0, x, y0),
        (mix(x, end, 0.534), y0, end - 0.046 * w, mix(y0, opening, 0.39), end, opening),
        (tip, opening),
        (
            tip - 0.045 * w,
            mix(opening, low, 0.706),
            mix(x, tip, 0.477),
            low,
            x,
            low,
        ),
        (mix(x, l + v, 0.579), low, l + v + 0.005 * w, mix(bar_bottom, low, 0.675), l + v, bar_bottom),
    )
    iy = top - h
    inner = path(
        (l + v, bar_top),
        (l + v + 0.019 * w, mix(bar_top, iy, 0.61), mix(x, l + v, 0.548), iy, x, iy),
        (mix(x, r - v, 0.566), iy, r - v - 0.014 * w, mix(bar_top, iy, 0.647), r - v, bar_top),
        hole=True,
    )
    return [outside, inner]


def hook(left, bottom, right, top, v, h, terminal=0):
    """J-shaped turned under-stroke, with a square entry."""
    s = right - left
    v = min(v, s * 0.699)
    x = left + 0.187 * s
    y = bottom + max(1.386 * h, 0.581 * s)
    a, d = right - v, bottom + h
    return path(
        (right, top),
        (right, y),
        (right, mix(y, bottom, 0.664), mix(x, right, 0.63), bottom, x, bottom),
        (left, bottom + terminal),
        (left, d + terminal),
        (x, d),
        (mix(x, a, 0.64), d, a, mix(y, d, 0.61), a, y),
        (a, top),
    )


def stem_letter(ch, b):
    l, r, w, m, x, v, h = b.l, b.r, b.span, b.mid, b.xh, b.v, b.h
    if ch == "f":
        edge = r if not b.mono else r - 0.025 * w
        v = min(v, w * 0.605)
        a = l + w * (0.26 if not b.mono else 0.315)
        a = min(a, edge - v - 0.158 * w)
        top = b.cap + 3
        # Keep the counter under the flag open at script sizes. Ease
        # the shoulder into a vertical before beginning the crossbar.
        y1 = max(x + 16, top - max(0.221 * b.xh, 1.093 * h))
        ctr = edge - 0.142 * w
        it = max(y1 + 11, top - h * 0.9)
        # The Ewe f has a tapered entry on the left arm. It remains
        # visible in an ff pair, so this cut does not use a connecting bar.
        entry = x - 0.626 * h if b.variant == 'ewe' else x
        return [
            path(
                (a, 0),
                (a, x - 0.901 * h),
                (l, x - 0.901 * h),
                (l, entry),
                (a, x),
                (a, y1),
                (a, mix(y1, top, 0.667), mix(ctr, a, 0.662), top, ctr, top),
                (edge, top),
                (edge, it),
                (ctr, it),
                (mix(ctr, a + v, 0.62), it, a + v, mix(it, y1, 0.34), a + v, y1),
                (a + v, x),
                (r - 0.053 * w, x),
                (r - 0.053 * w, x - 0.901 * h),
                (a + v, x - 0.901 * h),
                (a + v, 0),
            )
        ]
    if ch in 'tl' and (ch == 't' or b.mono or b.variant == 'tail'):
        v = min(v, (0.522 if ch == 't' else 0.68) * w)
        start = l if ch == 'l' and not b.mono else l + min(0.274 * w, w - v - 0.19 * w)
        low = -b.os * 0.51
        y = max(0.208 * x, 1.18 * h)
        end = r - 0.205 * (r - start)
        shoulder = b.cap if ch == 'l' else mix(x, b.cap, 0.708)
        stem = [
            (start, y),
            (start, mix(y, low, 0.75), mix(end, start, 0.664), low, end, low),
            (r, low + 0.09 * h),
            (r, low + h * 0.997),
            (end, low + h * 0.929),
            (
                mix(end, start + v, 0.63),
                low + h * 0.929,
                start + v,
                mix(y, low + h * 0.929, 0.682),
                start + v,
                y,
            ),
        ]
        if ch == 'l':
            return (
                [path((start, shoulder), *stem, (start + v, shoulder))]
                if not b.mono
                else [
                    path(
                        (l, shoulder),
                        (l, shoulder - h),
                        (start, shoulder - h),
                        *stem,
                        (start + v, shoulder),
                    )
                ]
            )
        a = x - 0.913 * h
        back = (
            [(start, shoulder)]
            if b.variant != 'taper'
            else [
                (start + v * 0.54, shoulder),
                (start + v * 0.514, mix(x, shoulder, 0.407), l + 0.143 * w, x, l, x),
            ]
        )
        finish = [(start, x), (l, x)] if b.variant != 'taper' else []
        return [
            path(
                (start, a),
                *stem,
                (start + v, a),
                (r, a),
                (r, x),
                (start + v, x),
                (start + v, shoulder),
                *back,
                *finish,
                (l, a),
            )
        ]
    if ch == 'l':
        return [rect(m - v / 2, 0, m + v / 2, b.cap)]
    centre = b.w * 0.506 if not b.mono else m
    if ch == 'j':
        centre = b.w * 0.526 if not b.mono else l + 0.701 * w
        cs = [hook(l, b.desc, centre + v / 2, x, v, h * 0.931)]
    else:
        cs = [rect(centre - v * 0.5, 0, centre + v * 0.5, x)]
    if b.mono:
        cs.append(rect(l + (0 if ch == 'j' else 0.028 * w), x - h * 0.92, centre, x))
        if ch == 'i':
            cs.append(rect(l, 0, r, h * 0.92))
    if b.variant != 'dotless':
        a = min(v + 26 * (1 - b.dark) + 5, 0.766 * (b.cap - x))
        y = max(b.cap - 20 + a * 0.117, x + a + min(91, 0.99 * (b.cap + 12 - x - a)))
        cs.append(rect(centre - a / 2, y - a, centre + a / 2, y))
    return cs


def small(ch, b):
    l, r, w, t, v, h = b.l, b.r, b.span, b.xh, b.v, b.h
    if ch == 'a':
        return lowercase_a(b)
    if ch in 'bdgpq':
        return bowl_and_stem(b, ch in 'bd', ch in 'pq', ch in 'dgq', ch == 'g')
    if ch == 'c':
        return open_round(b, -b.os, t + b.os, lowercase=True)
    if ch == 'e':
        return lowercase_e(b)
    if ch in 'fijlt':
        return stem_letter(ch, b)
    if ch in 'hmn':
        return arch(b, 2 if ch == 'm' else 1, ch == 'h')
    if ch == 'k':
        return kay(b, t, b.cap)
    if ch == 'o':
        thick, h = _round_frame(b)
        return ring(l, -b.os, r, t + b.os, min(thick, w * 0.337), h, 0.597, 0.608)
    if ch == 'r':
        v = min(v, w * 0.506)
        # Raise the outer join and lift its tangent to carry the
        # stem weight through the short turn at the top of the arm.
        weight = _lowercase_weight(b)
        gain = min(1, b.dark / 0.38)
        y = t * (0.735 + 0.083 * gain - 0.012 * weight)
        x = r - (0.11 if b.mono else 0.064) * w
        z = b.xh + b.os
        a = l + (0.153 * w if b.mono else 0)
        edge = a + v * (0.928 + 0.067 * weight)
        p = (
            [(a, t), (edge, t), (edge, y)]
            if not b.mono
            else [(a, t - 0.917 * h), (l, t - 0.917 * h), (l, t), (edge, t), (edge, y)]
        )
        arm = 1.055 - 0.045 * weight + 0.122 * _condensed_gain(b)
        low = z - min(0.386 * t, max(h, v) * arm)
        result = [
            path(
                (a, 0),
                *p,
                (mix(edge, x, 0.275), mix(y, z, 0.749), mix(edge, x, 0.508), z, x, z),
                (r, z),
                (r, low),
                (x, low),
                (mix(a + v, x, 0.383), low, a + v, mix(t * 0.523, low, 0.625), a + v, t * 0.523),
                (a + v, 0),
            )
        ]
        if b.mono:
            result.append(rect(l, 0, l + 0.795 * w, h * 0.904))
        return result
    if ch == 's':
        return ess(b, -b.os, t + b.os, lowercase=True)
    if ch == 'u':
        return transform(arch(b), xx=-1, yy=-1, x=l + r, y=t)
    if ch == 'v':
        return vee(b, t, letter=True)
    if ch == 'w':
        return double_v(b, t, letter=True)
    if ch == 'x':
        return diagonal_cross(b, t)
    if ch == 'y':
        # Let the sides gain some grade even when the narrow master
        # can no longer grow towards the edges of its advance.
        d = min(v * 1.046, w * 0.261 + 0.191 * v)
        inside = r - d
        low = b.desc
        x = l + 0.185 * w
        end = l + 0.071 * w
        y = low + min(h, 0.527 * abs(low))
        j = b.mid - 0.5 * d
        slope = (j - l) / t
        bend = max(-56, 0.26 * low)
        right = j + d + bend * slope
        return [
            path(
                (l, t),
                (l + d, t),
                (b.mid, 0.5 * d / slope),
                (inside, t),
                (r, t),
                (right, bend),
                (
                    right + 0.744 * (low - bend) * slope,
                    mix(bend, low, 0.744),
                    mix(x, right, 0.49),
                    low,
                    x,
                    low,
                ),
                (end, low),
                (end, y),
                (x, y),
                (mix(x, j, 0.677), y, j + 0.681 * y * slope, 0.681 * y, j, 0),
            )
        ]
    if ch == 'z':
        return zed(b, t)
    raise KeyError(ch)


def math_f(b):
    l, r, w, t = b.l, b.r, b.span, b.xh
    v = min(b.v, 0.323 * w + 0.277 * b.v)
    h = min(0.934 * b.h, 0.226 * t, b.cap + 6 - t - 40)
    x = b.mid - 0.5 * v
    k = 0.647
    top = b.cap + 6
    low = 0.858 * b.desc
    # An open top and return, with a lightly falling cut on the two flags.
    upper = top - max(0.535 * (r - x), 1.18 * h)
    lower = low + max(0.61 * (x + v - l), 1.19 * h)
    xu = r - 0.139 * w
    xl = l + 0.142 * w
    bottom = low + h
    head = top - h
    # Leave room for the white above both sides of the crossbar.
    upper = max(upper, t + 14)
    return [
        path(
            (x, lower),
            (x, t - h),
            (l + 0.044 * w, t - h),
            (l + 0.044 * w, t),
            (x, t),
            (x, upper),
            (x, mix(upper, top, 0.64), mix(xu, x, k), top, xu, top),
            (r, top - 0.026 * h),
            (r, head - 0.099 * h),
            (xu, head),
            (mix(xu, x + v, 0.62), head, x + v, mix(upper, head, 0.45), x + v, upper),
            (x + v, t),
            (r - 0.042 * w, t),
            (r - 0.042 * w, t - h),
            (x + v, t - h),
            (x + v, lower),
            (x + v, mix(lower, low, 0.68), mix(xl, x + v, k), low, xl, low),
            (l, low + 0.111 * h),
            (l, bottom + 0.136 * h),
            (xl, bottom),
            (mix(xl, x, k), bottom, x, mix(lower, bottom, 0.62), x, lower),
        )
    ]
