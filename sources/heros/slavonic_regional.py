"""Regional Cyrillic letters with tails, hooks and crossed stems."""

from dataclasses import replace

from accents import breve
from cyrillic import che, cyrillic, el, soft
from drawing import bar, mix, path, rect, transform
from latin import arch, bowl_and_stem, capital, diagonal_cross


def shoulder(b, top):
    """Cursive л. A curved leading stroke grows into a short horizontal head."""
    l, r, w = b.l, b.r, b.span
    v, h = min(b.v, 0.31 * w), min(b.h, 0.226 * top)
    x = r - 0.407 * w
    y = -0.61 * b.os
    return [
        path(
            (l, y),
            (l + 0.058 * w, y),
            (x - 0.131 * w, y, x - 0.246 * w, top - h, x + 0.124 * v, top - h),
            (r - v, top - h),
            (r - v, 0),
            (r, 0),
            (r, top),
            (x, top),
            (l + 0.102 * w, top, l + 0.291 * w, y + h, l + 0.05 * w, y + h),
            (l, y + h),
        )
    ]


def tail(b, x, angled=False):
    """A low square step followed by the straight or diagonal descender."""
    v = min(0.916 * b.v, 0.245 * b.span)
    h = min(0.848 * b.h, 0.177 * b.cap)
    z = -min(156, 0.265 * b.cap)
    d = min(0.274 * (h - z), 0.134 * b.span) if angled else 0
    return path(
        (x - 0.784 * v, 0),
        (x - 0.784 * v, h),
        (b.r, h),
        (b.r - d, z),
        (b.r - d - v, z),
        (b.r - v - d * h / (h - z), 0),
    )


def short_hook(b, x, angled=False):
    """Ԓ and Ӽ use a compact turn. The foot leaves room for its terminal."""
    v, h = min(0.862 * b.v, 0.237 * b.span), min(0.777 * b.h, 0.165 * b.cap)
    z = 0.867 * b.desc
    d = min(0.842 * b.h, 0.173 * b.cap)
    r = b.r
    a = r - v
    w = max(1.47 * v, 0.307 * b.span)
    end = r - w
    c = end + 0.176 * w
    y = 0.323 * z
    stem = x - (1.14 if angled else 0.52) * v
    return path(
        (stem, 0),
        (stem, d),
        (r, d),
        (r, y),
        (r, mix(y, z, 0.693), mix(c, r, 0.648), z, c, z),
        (end, z + 0.026 * w),
        (end, z + h + 0.026 * w),
        (c - 0.044 * v, z + h),
        (mix(c, a, 0.607), z + h, a, mix(y, z + h, 0.668), a, y),
        (a, 0),
    )


def middle_hook(b, edge, top):
    """An open return beside the stem, with an almost flat top branch."""
    r, z = b.r, b.desc
    w = r - edge
    v = min(b.thick, 0.431 * w)
    h = min(b.h, 0.196 * b.cap, -0.668 * z)
    end = edge + 0.058 * w
    start = edge - 0.54 * b.v
    x = edge + 0.277 * w
    c = edge + 0.269 * w
    y = mix(z, top, 0.498)
    return path(
        (start, top - 0.051 * w),
        (edge + 0.084 * w, top, x - 0.138 * w, top, x, top),
        (mix(x, r, 0.655), top, r, mix(y, top, 0.629), r, y),
        (r, mix(y, z, 0.627), mix(c, r, 0.636), z, c, z),
        (c - 0.092 * w, z, end + 0.083 * w, z + 0.013 * w, end, z + 0.049 * w),
        (end, z + h + 0.056 * w),
        (end + 0.084 * w, z + h + 0.023 * w, c - 0.07 * w, z + h, c, z + h),
        (mix(c, r - v, 0.646), z + h, r - v, mix(y, z + h, 0.654), r - v, y),
        (r - v, mix(y, top - h, 0.655), mix(x, r - v, 0.629), top - h, x, top - h),
        (x - 0.149 * w, top - h, edge + 0.065 * w, top - h, start, top - h - 0.055 * w),
    )


def middles(ch, cursive, b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.19 * w) if ch in 'ԠԢҦ' else min(b.v, 0.323 * w)
    h = min(b.h, 0.223 * t)
    top = 0.559 * t + 0.061 * h
    if ch in 'ҦԠԢ':
        edge = l + 0.575 * w
        p = replace(b, r=edge, v=v)
        if ch == 'Ԡ':
            cs = shoulder(p, t) if cursive else el(p)
        elif ch == 'Ҧ':
            cs = arch(p) if cursive else cyrillic('П', p)
        else:
            cs = capital('H', p)
    elif ch == 'Ҕ':
        edge = l + v
        end = r - 0.146 * w
        cs = [path((l, 0), (l, t), (end, t), (end, t - h), (edge, t - h), (edge, 0))]
    else:  # Ӄ
        edge = l + v
        end = r - 0.05 * w
        d = min(1.333 * v, 0.381 * w)
        y = top - 0.408 * h
        cs = [
            path(
                (l, 0),
                (l, t),
                (edge, t),
                (edge, y),
                (end - d, t),
                (end, t),
                (edge + 0.126 * w, y - 0.279 * h),
                (edge, y - 0.529 * h),
                (edge, 0),
            )
        ]
    return cs + [middle_hook(b, edge, top)]


def _with_tail(ch, upper, b, cap):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.285 * w)
    h = min(b.h, 0.222 * t)
    cursive = b.italic and not upper
    dx = min(0.137 * w, 0.74 * v + 18)
    edge = r - dx
    q = replace(b, r=edge, v=v, h=h)
    if ch == 'Ҋ':
        if cursive:
            cs = transform(arch(q), xx=-1, yy=-1, x=l + edge, y=t)
        else:
            cs = cyrillic('И', q)
        mark = breve(min(0.787 * q.span, 0.531 * t), 0.174 * t + 21, min(v, 0.176 * t))
        cs += transform(mark, x=q.mid, y=t + 0.077 * t + 9)
    elif ch in 'ӅԮԒ':
        cs = shoulder(q, t) if cursive else el(q)
        if ch == 'Ԓ':
            return cs + [short_hook(b, edge)]
    elif ch == 'Ԥ':
        cs = arch(q) if cursive else cyrillic('П', q)
    elif ch == 'Ӊ':
        cs = capital('H', q)
    elif ch == 'Ӎ':
        cs = capital('M', q)
    elif ch == 'Ӌ':
        cs = che(b)
        return cs + transform([tail(replace(b, l=l + dx, r=r + dx), r)], xx=-1, x=r + r - v)
    elif ch == 'Ҵ':
        d = l + 0.274 * w
        q = replace(q, l=d, v=min(v, 0.311 * (edge - d)))
        if cursive:
            cs = transform(arch(q), xx=-1, yy=-1, x=d + edge, y=t)
        else:
            cs = [
                path(
                    (d, 0),
                    (d, t),
                    (d + q.v, t),
                    (d + q.v, h),
                    (edge - q.v, h),
                    (edge - q.v, t),
                    (edge, t),
                    (edge, 0),
                )
            ]
        cs.append(rect(l, t - h, min(d + q.v + 0.164 * w, edge - q.v - 0.101 * w), t))
    else:  # Ԧ
        q = replace(q, cap=cap, xh=0.624 * t if upper else t, h=min(h, 0.19 * t))
        cs = arch(q, tall=True)
    return cs + [tail(b, edge, ch in 'ҊӅӉӍ')]


def _with_hook(ch, b):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v = min(b.v, 0.314 * w)
    h = min(b.h, 0.23 * t)
    if ch in 'ӇԨ':
        # A continuous stem and turn. The ordinary Н torso is shared.
        y = b.desc * 0.041
        z = b.desc
        h = min(h, -0.623 * z)

        def drop(end):
            m = end + 0.176 * (edge - end)
            a = edge - v
            return path(
                (edge, 0.344 * t),
                (edge, y),
                (edge, mix(y, z, 0.712), mix(m, edge, 0.664), z, m, z),
                (m - 0.093 * (edge - end), z, end, z + 0.019 * t, end, z + 0.019 * t),
                (end, z + h + 0.023 * t),
                (
                    end + 0.079 * (edge - end),
                    z + h + 0.015 * t,
                    m - 0.066 * (edge - end),
                    z + h,
                    m,
                    z + h,
                ),
                (mix(m, a, 0.669), z + h, a, mix(y, z + h, 0.628), a, y),
                (a, 0.344 * t),
            )

        if ch == 'Ӈ':
            edge = r
            return capital('H', replace(b, v=v)) + [drop(r - 0.654 * w)]
        x = l + 0.217 * w
        edge = x + v
        return capital('H', replace(b, l=x, v=v)) + [drop(l)]
    dx = min(0.137 * w, 0.74 * v + 18)
    if ch == 'Ӽ':
        end = r - dx
        return diagonal_cross(replace(b, r=end), t) + [short_hook(b, end, True)]
    x = l if ch == 'Ӷ' else l + 0.17 * w
    edge = x + v
    p = [path((x, 0), (x, t), (r, t), (r, t - h), (edge, t - h), (edge, 0))]
    q = replace(b, l=edge + dx - w, r=edge + dx)
    if ch == 'Ӷ':
        return p + [tail(q, edge)]
    return p + [
        short_hook(q, edge),
        rect(l, 0.489 * t - 0.444 * h, r - 0.135 * w, 0.489 * t + 0.444 * h),
    ]


def regional(ch, upper, b, cap):
    cursive = b.italic and not upper
    if ch in 'ҦҔԠԢӃ':
        return middles(ch, cursive, b)
    if ch in 'ҊӅԮԒԤӉӍӋҴԦ':
        return _with_tail(ch, upper, b, cap)
    if ch in 'ӇԨӼӶӺ':
        return _with_hook(ch, b)
    if ch in 'ҜҞԞҠ':
        return _ka(ch, upper, b, cap)
    if ch in 'ӾҸҤҎҌ':
        return _crossed(ch, upper, b, cap)
    if ch == 'Ӡ':
        return _dze(upper, b)
    if ch in 'ҼҾ':
        return _abkhaz_che(ch == 'Ҿ', b)
    if ch == 'Ҩ':
        return _abkhaz_ha(b)
    raise KeyError(ch)


def _ka(ch, upper, b, cap):
    """Four forks. Leave a flat behind the new joint to house each stroke."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    y = 0.512 * t
    x = l + 0.135 * w if ch in 'ҞҠ' else l
    v = min(b.v, 0.267 * (r - x))
    h = min(0.916 * b.h, 0.192 * t)
    a = x + v
    top = cap if not upper and ch == 'Ҟ' else t
    j = mix(a, r, 0.171 if ch == 'Ҝ' else 0.152)
    d = min(1.254 * v, (0.267 if ch == 'Ԟ' else 0.327) * (r - x))
    e = r - 0.028 * w
    arm = e - d
    left, right = y - 0.5 * h, y + 0.5 * h
    base = path(
        (x, 0),
        (x, top),
        (a, top),
        (a, right),
        (j, right),
        (arm, t),
        (e, t),
        (j + 0.827 * d, y + 0.05 * h),
        (r, 0),
        (r - d, 0),
        (j, left),
        (a, left),
        (a, 0),
    )
    if ch == 'Ҟ':
        z = top - 46 - 0.472 * h if not upper else 0.815 * t
        ext = rect(l, z - 0.462 * h, a + 0.142 * w, z + 0.462 * h)
    elif ch == 'Ҝ':
        edge = a + 0.101 * w
        ext = rect(edge, 0.188 * t, edge + 0.721 * v, 0.836 * t)
    elif ch == 'Ԟ':
        # The slash belongs on the upper arm and crosses it at right angles.
        u = mix(j, arm, 0.568) + 0.384 * d
        z = mix(right, t, 0.568) - 0.209 * h
        dx = min(0.188 * w, (e - u) * 0.915)
        dy = min(dx * (arm - j) / (t - right), 0.137 * t)
        ext = bar(u - dx, z + dy, u + dx, z - dy, min(0.753 * v, 0.146 * w))
    else:
        ext = rect(l, t - h, a - 0.282 * v, t)
    return [base, ext]


def _crossed(ch, upper, b, cap):
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.v, 0.287 * w), min(b.h, 0.212 * t)
    if ch == 'Ӿ':
        return diagonal_cross(b, t) + [
            rect(l + 0.101 * w, 0.512 * t - 0.438 * h, r - 0.101 * w, 0.512 * t + 0.438 * h)
        ]
    if ch == 'Ҹ':
        # Through the middle of the bowl, with light at each side of the tick.
        return che(b) + [rect(b.mid - 0.371 * v, 0.177 * t, b.mid + 0.371 * v, 0.803 * t)]
    if ch == 'Ҥ':
        e = r - 0.234 * w
        return capital('H', replace(b, r=e, v=min(v, 0.232 * w))) + [
            rect(e - 0.504 * v, t - h, r, t)
        ]
    if ch == 'Ҏ':
        if upper:
            root = capital('P', b)
            x, y = 0.47, 0.639
            u, z = 0.825, 0.283
        else:
            root = bowl_and_stem(b, descender=True)
            x, y = 0.475, 0.305
            u, z = 0.827, -0.144
        tick = bar(l + x * w, y * t, l + u * w, z * t, 0.754 * v)
        return root + [tick]
    # Semisoft sign. Both cases have a high crossbar, leaving a little
    # daylight between the crossbar and the high end of the bowl.
    x = l + 0.125 * w
    top = t if upper else cap
    q = replace(b, l=x, cap=top)
    y = 0.822 * top
    return soft(q) + [rect(l, y - 0.421 * h, l + 0.531 * w, y + 0.421 * h)]


def _dze(upper, b):
    """Abkhazian dze. A diagonal, then one swelling bowl from the elbow."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    v, h = min(b.thick, 0.282 * w), min(b.h, 0.222 * t)
    a = l + 0.033 * w
    e = r - 0.052 * w
    x = l + 0.245 * w
    y = 0.583 * t if upper else 0.432 * t
    z = -b.os if upper else b.desc
    top = y - 0.144 * h
    d = min(0.37 * w, 1.482 * v)
    c = mix(x, r, 0.256)
    m = l + 0.434 * w
    mid = mix(z, top, 0.491)
    turn = mix(z, top, 0.116)
    return [
        path(
            (a, t),
            (e, t),
            (e, t - 0.864 * h),
            (x + d, top),
            (mix(c, r, 0.722), top, r, mix(mid, top, 0.593), r, mid),
            (r, mix(mid, z, 0.686), mix(m, r, 0.607), z, m, z),
            (mix(m, l, 0.396), z, mix(l, m, 0.187), mix(z, turn, 0.35), l, turn),
            (l, turn + h),
            (mix(l, m, 0.223), mix(turn + h, z + h, 0.614), mix(m, l, 0.456), z + h, m, z + h),
            (mix(m, r - v, 0.617), z + h, r - v, mix(mid, z + h, 0.662), r - v, mid),
            (r - v, mix(mid, top - h, 0.614), mix(c, r - v, 0.644), top - h, c, top - h),
            (x, top - h),
            (x, top),
            (e - d, t - h),
            (a, t - h),
        )
    ]


def _abkhaz_che(desc, b):
    """A hooked bar runs right through a broad e. The oblique has a loop."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    a = l + 0.205 * w
    top, base = t + b.os, -b.os
    v, h = min(b.thick, 0.235 * w), min(0.952 * b.h, 0.215 * t)
    x = mix(a, r, 0.521)
    y = 0.522 * t - 0.434 * h
    high = y + h
    end = r - 0.044 * w
    opening = 0.082 * t
    q = min(0.762 * v, 0.14 * w)
    foot = y + 0.246 * t
    rise = y + 0.053 * t
    k = 0.608
    joint = l + 0.169 * w
    cap = min(0.968 * v, 0.204 * w)
    # A slight bow at the lower terminal and a rising hairline at the left.
    start = [
        (joint, y),
        (joint - 0.135 * w, y, l, mix(y, foot, 0.338), l, mix(y, foot, 0.743)),
        (l, foot),
        (l + q, foot),
        (l + q, mix(foot, high, 0.677), joint - 0.043 * w, high, joint, high),
        (a, high),
        (a, mix(high, top, 0.622), mix(x, a, k), top, x, top),
    ]
    if b.italic:
        c = mix(y, top, 0.492)
        xe = mix(a, r, 0.451)
        branch = [
            (mix(x, r, 0.645), top, r, mix(c, top, 0.643), r, c),
            (r, mix(c, y, 0.719), mix(xe, r, 0.607), y, xe, y),
            (a + v, y),
        ]
        hole = path(
            (a + v, high),
            (a + v, mix(high, top - h, k), mix(x, a + v, 0.53), top - h, x, top - h),
            (mix(x, r - cap, 0.61), top - h, r - cap, mix(c, top - h, 0.639), r - cap, c),
            (r - cap, mix(c, high, 0.67), mix(xe, r - cap, k), high, xe, high),
            hole=True,
        )
    else:
        branch = [(mix(x, r, 0.647), top, r, mix(rise, top, 0.647), r, rise), (r, y), (a + v, y)]
        hole = path(
            (a + v, high),
            (a + v, mix(high, top - h, k), mix(x, a + v, 0.551), top - h, x, top - h),
            (mix(x, r - v, 0.602), top - h, r - v, mix(high, top - h, 0.64), r - v, high),
            hole=True,
        )
    z = x + 0.034 * w
    tail = [
        (a + v, mix(y, base + h, 0.671), mix(z, a + v, 0.638), base + h, z, base + h),
        (
            mix(z, end, 0.454),
            base + h,
            mix(end, z, 0.182),
            mix(opening + h, base + h, 0.422),
            end,
            opening + h,
        ),
        (end, opening),
        (mix(end, z, 0.217), mix(opening, base, 0.62), mix(z, end, 0.483), base, z, base),
        (mix(z, a, 0.671), base, a, mix(y, base, 0.63), a, y),
    ]
    cs = [path(*start, *branch, *tail), hole]
    if desc:
        cs.append(rect(z - 0.438 * v, -min(0.268 * t, 156), z + 0.438 * v, 0.477 * h))
    return cs


def _abkhaz_ha(b):
    """Two turns of different radii interlace at the lower right."""
    l, r, w, t = b.l, b.r, b.span, b.cap
    top, base = t + b.os, -b.os
    v, h = min(b.thick, 0.179 * w), min(0.972 * b.h, 0.193 * t)
    y = 0.489 * t
    c = l + 0.423 * w
    z = (0.795 - 0.063 * b.dark) * t
    a = l + 0.427 * w
    e = r - 0.07 * w
    x = mix(a, e, 0.508)
    m = 0.375 * t
    low = base - 0.046 * t
    end = mix(x, r, 0.716)
    tip = l + 0.592 * w
    inner = l + v
    u = base + h
    upper = top - h
    # The four corners of the crossing grow with its diagonals.
    join = max(0.106 * t + 0.256 * h, u + 0.029 * t)
    d = 0.751 * v
    k = 0.706 * h
    before = x - d
    after = x + d
    rise = min(0.052 * t, 0.553 * (join - u))
    drop = min(0.07 * t, 0.662 * (join - k - base))
    p = [
        (tip, top - 0.026 * t),
        (tip - 0.066 * w, top, mix(c, tip, 0.412), top, c, top),
        (mix(c, l, 0.631), top, l, mix(y, top, 0.619), l, y),
        (l, mix(y, base, 0.655), mix(c, l, 0.627), base, c, base),
        (mix(c, x, 0.479), base, x - drop, join - k - drop, x, join - k),
        (x + drop, join - k - drop, mix(x, end, 0.554), low, end, low),
        (end + 0.053 * w, low, r - 0.047 * w, low + 0.011 * t, r, low + 0.031 * t),
        (r, low + h + 0.039 * t),
        (mix(r, end, 0.45), low + h + 0.01 * t, mix(r, end, 0.802), low + h, end, low + h),
        (mix(end, after, 0.411), low + h, after + rise, join - rise, after, join),
        (after + 0.092 * w, join + 0.096 * w, e, mix(m, join, 0.48), e, m),
        (e, mix(m, z, 0.654), mix(x, e, 0.634), z, x, z),
        (mix(x, a, 0.64), z, a, mix(m, z, 0.657), a, m),
        (a, mix(m, join, 0.52), before - 0.092 * w, join + 0.096 * w, before, join),
        (before - rise, join - rise, mix(c, before, 0.644), u, c, u),
        (mix(c, inner, 0.621), u, inner, mix(y, u, 0.644), inner, y),
        (inner, mix(y, upper, 0.647), mix(c, inner, 0.644), upper, c, upper),
        (mix(c, tip, 0.401), upper, tip - 0.073 * w, upper, tip - 0.022 * w, upper - 0.028 * t),
    ]
    stroke = min(0.948 * v, 0.165 * w)
    btm = join + k
    mid = mix(btm, z - h, 0.409)
    loop = path(
        (x, btm),
        (
            mix(x, e - stroke, 0.599),
            mix(btm, mid, 0.316),
            e - stroke,
            mix(mid, btm, 0.424),
            e - stroke,
            mid,
        ),
        (e - stroke, mix(mid, z - h, 0.682), mix(x, e - stroke, 0.627), z - h, x, z - h),
        (mix(x, a + stroke, 0.638), z - h, a + stroke, mix(mid, z - h, 0.664), a + stroke, mid),
        (a + stroke, mix(mid, btm, 0.427), mix(x, a + stroke, 0.594), mix(btm, mid, 0.312), x, btm),
        hole=True,
    )
    return [path(*p), loop]
