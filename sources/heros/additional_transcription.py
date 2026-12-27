"""Linked stops, affricates and retroflex transcription forms."""

from dataclasses import replace

from drawing import mix, oval, path, rect, transform
from extended import regular, reserve, flip, horizontal, stem_tail
from proportions import box
from phonetics import tail
import accents
import extensions
import phonetics
import historical_modern


def loop_hook(b, x, y=0):
    """A palatal return on a level arm, clear of the main descender."""
    v = min(b.v * 0.781, 118)
    h = min(0.891 * b.h, 89)
    gap = 124
    end = x + gap + min(227, v + 111)
    arm = rect(x, y, end, y + h)
    return [arm] + transform(tail(b, 18), xx=-1, x=end, y=y)


def affricates(c, master, level, italic):
    first, last = {
        'ꭦ': 'dz',
        'ꭧ': 'ts',
        '𝼀': 'fŋ',
        '𝼅': 'lʒ',
        '𝼒': 'dʒ',
        '𝼙': 'dʒ',
        '𝼗': 'tʃ',
        '𝼜': 'tʃ',
    }[c]

    # Fit side by side using the base grade. Neither hook nor ligature
    # should make a line move during an animated change in grade.
    def letter(k, grade):
        return box(k, 'text', (master[0], master[1], grade, master[3]), level, '', italic)

    a = letter(first, master[2])
    b = letter(last, master[2])
    aa = letter(first, 0)
    bb = letter(last, 0)
    t = a.xh
    v = min(b.v, 0.32 * b.span)
    h = min(b.h, 0.172 * (t - b.desc))
    width = aa.r - bb.l
    x = width + 61
    if first == 'l':
        x = aa.mid + 0.5 * aa.v - bb.l + 61
    if last == 'ʃ':
        x = aa.r - bb.mid + 39 + aa.v * 0.52
    w = round(x + b.w)
    left = regular(first, a)
    right = regular(last, b)
    if c == '𝼅':
        # Raise ezh to leave an exit for the turn below the left stem.
        b = replace(b, desc=-0.105 * t)
        right = regular('ʒ', b)
        h = min(b.h, 0.172 * (t - b.desc))
    if first in 'lt':
        start = a.mid
    else:
        start = a.r - 0.033 * a.span
    if first == 'f':
        # A three-scallop flag is the distinctive part of feng with trill.
        x = width + 29
        w = round(x + b.w)
        start = a.mid
        end = x + b.l + 0.693 * b.span
        top = b.cap + 3
        f = min(0.872 * b.h, 79)
        arc = (end - a.r) / 2
        scallop = [
            path(
                (a.r - 0.129 * a.span, top),
                (a.r, top),
                (
                    a.r + 0.147 * arc,
                    top + 0.033 * t,
                    a.r + 0.714 * arc,
                    top + 0.032 * t,
                    a.r + arc,
                    top,
                ),
                (
                    a.r + 1.226 * arc,
                    top + 0.026 * t,
                    end - 0.329 * arc,
                    top + 0.038 * t,
                    end,
                    top - 0.011 * t,
                ),
                (end - 0.093 * arc, top - f - 0.019 * t),
                (
                    end - 0.371 * arc,
                    top - f + 0.03 * t,
                    a.r + 1.21 * arc,
                    top - f + 0.016 * t,
                    a.r + arc,
                    top - f - 0.045 * t,
                ),
                (
                    a.r + 0.564 * arc,
                    top - f + 0.016 * t,
                    a.r + 0.207 * arc,
                    top - f + 0.022 * t,
                    a.r,
                    top - f,
                ),
                (a.r - 0.129 * a.span, top - f),
            )
        ]
        left += scallop
    bridge = {'ŋ': b.l + 0.443 * v, 'ʒ': b.l + 0.177 * b.span}.get(last, b.mid)
    bar_height = min(b.h, 0.172 * (t * 1.104)) if c == '𝼙' else h if last == 'ʒ' else 0.913 * a.h
    cs = left + [rect(start, t - bar_height, x + bridge, t)]
    if last == 'ʃ':
        b = replace(b, desc=b.desc - 51, h=min(b.h, 112))
        right = regular('ʃ', b)
    if c == 'ꭧ':
        # The bottom of s continues the foot of the t. The return is on
        # their shared stroke, not on the round, to keep its aperture open.
        low = -0.511 * b.os
        cs.append(rect(a.r - 0.112 * a.span, low, x + b.mid, low + 0.884 * b.h))
        cs += transform(tail(b, 24), x=x + 0.144 * b.span, y=low)
    if c == 'ꭦ':
        end = x + b.r - 0.811 * v
        cs += transform(tail(b, 21), x=end)
        w += 94
    if c == '𝼅':
        cs += transform(tail(a, 13), x=a.mid - 0.45 * min(a.v, 108))
    if c == '𝼒':
        cs += loop_hook(b, x + b.r - 0.44 * v, -0.014 * t)
        w += 303
    if c == '𝼙':
        right = phonetics.retro_ezh(b)
    if c in '𝼗𝼜':
        cs.append(rect(a.r - 0.194 * a.span, -0.501 * a.os, x + b.mid, min(0.922 * a.h, 0.26 * t)))
    if c == '𝼗':
        stem = x + b.mid
        cs += loop_hook(b, stem, 0.014 * t)
        w += 184
    if c == '𝼜':
        b = replace(b, desc=-0.212 * t - 0.237 * h)
        right = regular('ʃ', b)
        cs += transform(
            tail(replace(b, desc=-0.265 * t, h=min(h, 0.122 * t)), 16),
            x=x + b.l,
            y=b.desc + min(28, h * 0.611),
        )
    return w, cs + transform(right, x=x)


def turned_y_belt(b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    high = b.cap + b.os
    v = phonetics.limited(v, 0.26 * w)
    h = phonetics.limited(0.876 * h, 0.103 * t)
    y = 0.849 * t
    finish = r - 0.023 * w
    a = m - 0.391 * v
    z = l + 0.124 * w
    d = 0.318 * t
    p = z + 0.416 * (m - z)
    # The upper branch is a continuous return, from the left point
    # through the juncture and into the ascending hook.
    s = min(v * 0.718, 0.291 * (a - z))
    k = 0.656
    return [
        path(
            (l, 0),
            (l + 1.062 * v, 0),
            (m, y - 1.09 * v),
            (r - v, 0),
            (r, 0),
            (m + 0.494 * v, y - 0.387 * h),
            (finish, y - 0.387 * h),
            (finish, y + 0.591 * h),
            (m + 0.504 * v, y + 0.591 * h),
            (
                m + 0.109 * w,
                mix(y, high - h, 0.693),
                mix(m, finish, 0.527),
                high - h,
                finish,
                high - h,
            ),
            (finish, high),
            (
                mix(m, finish, 0.338),
                high,
                m - 0.367 * v,
                high - 0.126 * t,
                m - 0.451 * v,
                y + d * 0.411,
            ),
            (m - 0.698 * v, y + d * 0.872, mix(p, a, 0.629), y + d, p, y + d),
            (mix(p, z, k), y + d, z, mix(y, y + d, 0.757), z, y + 0.502 * d),
            (
                z,
                mix(y - 0.387 * h, y + 0.502 * d, 0.327),
                mix(p, z, k),
                y - 0.387 * h,
                p,
                y - 0.387 * h,
            ),
            (a - 0.161 * v, y - 0.387 * h),
        ),
        path(
            (a - 0.035 * v, y + 0.591 * h),
            (p, y + 0.591 * h),
            (mix(p, z + s, k), y + 0.591 * h, z + s, y + 0.563 * d, z + s, y + 0.602 * d),
            (z + s, y + 0.71 * d, p - 0.349 * s, y + d - h, p, y + d - h),
            (mix(p, a, k), y + d - h, a - 0.035 * v, y + 0.246 * d, a - 0.035 * v, y + 0.591 * h),
            hole=True,
        ),
    ]


def hook_t(b):
    l, r, m, v, t, h = b.l, b.r, b.mid, b.v, b.xh, b.h
    v = min(v, 0.309 * b.span + 0.331 * v)
    x = m - 0.448 * v
    h = min(h, 0.159 * t)
    high = b.cap + b.os
    y = 0.982 * t
    p = m + 0.263 * b.span
    k = 0.678
    return [
        path(
            (x, 0),
            (x, t),
            (x, mix(t, high, k), mix(p, x, k), high, p, high),
            (r, high),
            (r, high - h),
            (p, high - h),
            (mix(p, x + v, k), high - h, x + v, mix(t, high - h, k), x + v, t),
            (x + v, 0),
        ),
        rect(l, y - h, r, y),
    ] + stem_tail(replace(b, v=v), x)


def click(b):
    t, m = b.cap, b.mid
    v = min(1.116 * b.v, 0.521 * b.w)
    d = min(v * 1.065 + 13, 0.214 * t)
    x = m - 0.189 * d
    return [
        path(
            (m - 0.5 * v, t),
            (m + 0.5 * v, t),
            (m + 0.304 * v, 0.318 * t),
            (m - 0.304 * v, 0.318 * t),
        ),
        oval(m - 0.5 * d, 0, m + 0.5 * d, d, 0.618),
    ] + transform(tail(b, 0.372 * d), x=x)


def esh(b, knot, barred=True):
    l, r, t, w = b.l, b.r, b.xh, b.span
    z = t * (0.718 if knot else 0.284)
    v = min(b.v, 0.464 * w)
    h = min(0.794 * b.h, 0.102 * t)
    cs = extensions.esh(b, upper_only=knot)
    if knot:
        cs += phonetics.crossed_tail(replace(b, xh=0.592 * t, v=v), False)
    if barred:
        cs += [rect(l, y - 0.5 * h, r, y + 0.5 * h) for y in (z - 0.108 * t, z + 0.108 * t)]
    return cs


def transcription(c, b, master, level, italic, variant):
    if c in 'ꭦꭧ𝼀𝼅𝼒𝼙𝼗𝼜':
        return affricates(c, master, level, italic)
    if c in '𝼈𝼉𝼊':
        b = reserve(b, 0, 142)
    if c == '𝼌':
        b = reserve(b, 174)
    if c == '𝼊':
        b = reserve(b, 0, 131)
    if c == 'ꭨ':
        b = reserve(b, 100, 258)
    r, w, t, v = b.r, b.span, b.xh, b.v
    if c == 'ꭨ':
        body = regular('ɹ', b)
        x = r - 0.527 * min(v, 0.495 * w)
        height = 0.219 * t
        width = 213 + 0.621 * w
        d = min(0.723 * v, 0.402 * height)
        cs = body + transform(accents.wave(width, height, d), x=x, y=0.471 * t)
    elif c in '𝼁𝼃𝼇':
        # Reflect the bearings with the outline. In particular k needs
        # more room on the side of the full-height upright.
        key = {'𝼁': 'g', '𝼃': 'k', '𝼇': 'ŋ'}[c]
        cs = transform(regular(key, b), xx=-1, x=b.w)
    elif c in '𝼂𝼐':
        key = 'G' if c == '𝼂' else 'K'
        cs = transform(regular(key, b), xx=-1, yy=-1, x=b.w, y=b.cap)
    elif c == '𝼄':
        cs = historical_modern.belted('Ɬ', b)
    elif c == '𝼆':
        cs = turned_y_belt(b)
    elif c == '𝼈':
        x = r - min(v, 0.506 * w)
        cs = regular('ɹ', b) + stem_tail(b, x)
        cs += [rect(x, 0.548 * t, r, b.cap)]
    elif c == '𝼉':
        cs = hook_t(b)
    elif c == '𝼊':
        cs = click(b)
    elif c in '𝼋𝼌':
        cs = esh(b, c == '𝼌')
    else:
        b, cs = second(c, b, variant)
    return b.w, cs


def curled_bottom(b, stop=False, stretched=False, ezh=False, foot_join=None):
    """Different upper entries on one continuous loop. Both edges share a
    tangent where the straight becomes the bottom stroke."""
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.xh, b.v, b.h, b.mid
    y = 0.357 * t
    top = 0.389 * t
    low = -b.os
    a = l + 0.032 * w
    v = min(v, 0.26 * w)
    h = min(0.862 * h, 0.131 * t)
    k = 0.622
    u = 0.189 * t
    q = l + 0.377 * w
    if stretched:
        q = l + 0.456 * w
        y = 0.422 * t
    j = r - 0.045 * w
    foot = (-0.16 if stop or b.cap > t and not ezh else -0.099) * t
    d = 0.915 * v
    e = 0.762 * v
    # The crossing stays dark without a bulb even at the thinnest cut.
    loop = [
        (r, y),
        (r, mix(y, low, 0.686), mix(m, r, k), low, m, low),
        (mix(m, a, 0.669), low, a, mix(u, low, k), a, u),
        (a, mix(u, top, k), mix(q, a, k), top, q, top),
        (mix(q, j, 0.632), top, j - 0.064 * w, 0.211 * t, j, foot),
        (j - d, foot - 0.244 * v),
        (j - 0.064 * w - d, 0.21 * t - 0.333 * h, mix(q, j - d, 0.652), top - h, q, top - h),
        (mix(q, a + e, k), top - h, a + e, mix(u, top - h, k), a + e, u),
        (a + e, mix(u, low + h, k), mix(m, a + e, 0.685), low + h, m, low + h),
        (mix(m, r - v, k), low + h, r - v, mix(y, low + h, 0.665), r - v, y),
    ]
    if ezh:
        # Keep the curl inside the usual descent of ezh. The lower bowl
        # of a plain ezh would leave no room for a second loop under it.
        base = 0.308 * t
        z = 0.429 * t + base
        h1 = min(b.h, 0.175 * t)
        elbow = l + 0.25 * w
        x = l + 0.516 * w
        rise = min(1.402 * v, w * 0.435)
        edge = r - 0.018 * w
        cap = t + base
        end = [
            (r - v, mix(y, z - h1, k), mix(x, r - v, k), z - h1, x, z - h1),
            (elbow, z - h1),
            (elbow, z),
            (edge - rise, cap - h1),
            (l + 0.059 * w, cap - h1),
            (l + 0.059 * w, cap),
            (edge, cap),
            (edge, cap - h1),
            (elbow + rise, z),
            (mix(elbow + rise, r, 0.661), z, r, mix(y, z, 0.643), r, y),
        ]
        return transform([path(*loop, *end)], y=-base)
    if stretched:
        if foot_join is not None:
            # In tc the rising diagonal grows out of the foot of the t.
            # Draw the return in reverse here, before reflecting the c.
            corner = l + r - foot_join
            floor = -0.45 * b.os
            bridge = floor + min(b.h * 0.867, 0.157 * t)
            loop[4:7] = [
                (mix(q, r, 0.516), top, mix(r, corner, 0.146) - 0.28 * d, bridge, corner, bridge),
                (corner, floor),
                (mix(r, corner, 0.524), floor, mix(q, j - d, 0.692), top - h, q, top - h),
            ]
        t = b.cap + b.os
        x = l + 0.069 * w
        end = [
            (r - v, mix(y, t - h, 0.713), mix(m, r - v, 0.712), t - h, m, t - h),
            (
                mix(m, x, 0.387),
                t - h,
                x + 0.108 * w,
                t - h - 0.014 * t,
                x + 0.31 * v,
                t - h - 0.047 * t,
            ),
            (x, t - 0.051 * t),
            (x + 0.072 * w, t - 0.02 * t, m - 0.179 * w, t, m, t),
            (mix(m, r, 0.703), t, r, mix(y, t, 0.73), r, y),
        ]
        return flip([path(*loop, *end)], b)
    if stop:
        head = m - 0.076 * w
        z = 0.836 * t
        end = [
            (r - v, 0.606 * t - 0.487 * v, mix(head, r, 0.338), z - h - 0.087 * t, head, z - h),
            (head, b.cap),
            (head + v, b.cap),
            (head + v, z - 0.024 * v),
            (mix(head + v, r, 0.627), z - 0.124 * t, r, 0.619 * t, r, y),
        ]
    else:
        z = 0.762 * t
        top = t + b.os
        h1 = min(b.h, 0.188 * t)
        p = r - 0.042 * w
        end = [
            (r - v, 0.681 * t - 0.884 * h1, l, 0.378 * t, l, z),
            (l, mix(z, top, k), mix(m, l, k), top, m, top),
            (mix(m, p, k), top, p, mix(0.728 * t, top, k), p, 0.728 * t),
            (p - 0.916 * v, 0.728 * t),
            (
                p - 0.924 * v,
                mix(0.728 * t, top - h1, k),
                mix(m, p - 0.916 * v, k),
                top - h1,
                m,
                top - h1,
            ),
            (mix(m, l + v, k), top - h1, l + v, mix(z, top - h1, k), l + v, z),
            (l + v, 0.554 * t + 0.129 * h1, r, 0.694 * t, r, y),
        ]
    return [path(*loop, *end)]


def stem_with_curl(b):
    l, r, w, t, v, m, h = b.l, b.r, b.span, b.xh, b.v, b.mid, b.h
    v = min(v, 0.273 * w + 0.312 * v)
    x = m - 0.5 * v
    z = 0.226 * t
    # A low transverse bar above the loop and a high left-facing hook.
    a = x + v
    p = l + 0.138 * w
    y = b.cap - 0.241 * t
    h = min(h, 0.173 * t)
    k = 0.697
    cs = [
        path(
            (x, z),
            (x, y),
            (x, mix(y, b.cap - h, k), mix(p, x, k), b.cap - h, p, b.cap - h),
            (l, b.cap - h),
            (l, b.cap),
            (p, b.cap),
            (mix(p, a, k), b.cap, a, mix(y, b.cap, k), a, y),
            (a, z),
        ),
        rect(l, z, r, z + h),
    ]
    return cs + phonetics.crossed_tail(replace(b, xh=0.316 * t, v=v), False)


def second(c, b, variant):
    if c in '𝼍𝼓':
        b = reserve(b, 249 if c == '𝼍' else 148, 91)
    if c == '𝼑':
        b = reserve(b, 367, 227)
    if c in '𝼔𝼘':
        b = reserve(b, 0, 293 if c == '𝼔' else 363)
    if c == '𝼚':
        b = reserve(b, 297, 321)
    if c == '𝼕':
        b = reserve(b, 104, 94)
    if c == '𝼖':
        b = reserve(b, 6, 82)
    if c == '𝼝':
        b = reserve(b, 42, 63)
    if c == '𝼞':
        b = reserve(b, 21, 52)
    r, w, t, v, h, m = b.r, b.span, b.xh, b.v, b.h, b.mid
    if c == '𝼍':
        return b, stem_with_curl(b)
    if c in '𝼎𝼏𝼞':
        return b, curled_bottom(b, c == '𝼎', c == '𝼏')
    if c == '𝼑':
        bw = b.w
        left = 0.117 * bw
        s = phonetics.limited(v, 0.274 * bw)
        end = bw - 0.077 * bw
        x = left + s + 0.101 * bw
        y = 0.584 * t
        head = t + 0.012 * t
        q = phonetics.limited(0.82 * h, 0.19 * t)
        cs = [
            rect(left, 0, left + s, t),
            rect(x, 0, x + s, b.cap),
            path(
                (x + 0.38 * s, y),
                (x + 0.48 * s, 0.927 * t, mix(x, end, 0.522), head, end, head),
                (end, head - q),
                (mix(x, end, 0.631), head - q, x + s, 0.809 * t, x + s, y),
            ),
        ]
        return b, cs
    if c == '𝼓':
        v = min(v, 0.207 * w + 0.49 * v)
        width = max(148, 1.58 * v + 60)
        q = replace(b, l=m - 0.51 * width, r=m + 0.51 * width, v=v)
        return b, phonetics.extra('ɬ', 'ł', q) + phonetics.palatal_return(b, m)
    if c == '𝼔':
        return b, regular('ŋ', b) + loop_hook(b, r - 0.518 * min(v, 0.315 * w), 0.015 * t)
    if c == '𝼕':
        x = r - 0.455 * min(v, 0.506 * w)
        return b, regular('ɹ', b) + phonetics.palatal_return(b, x)
    if c == '𝼖':
        v = min(v, 0.479 * w)
        x = m - 0.541 * v
        high = t + b.os
        h = min(h, 0.213 * t)
        p = r - 0.104 * w
        y = t * 0.717
        k = 0.71
        return b, [
            path(
                (x, 0),
                (x, y),
                (x, mix(y, high, k), mix(p, x, k), high, p, high),
                (r, high),
                (r, high - h),
                (p, high - h),
                (mix(p, x + v, k), high - h, x + v, mix(y, high - h, k), x + v, y),
                (x + v, 0),
            )
        ] + phonetics.palatal_return(b, x + 0.5 * v)
    if c == '𝼘':
        return b, regular('ʒ', b) + loop_hook(b, r - 0.44 * min(v, 0.32 * w), -0.014 * t)
    if c == '𝼚':
        q = replace(b, w=m / 0.506, variant=variant)
        cs = regular('i', q)
        width = v * 0.99 + 165
        cs = horizontal(cs, b, m - 0.5 * width, m + 0.5 * width, 0.495 * t)
        return b, cs + transform(tail(b, 13), x=m - 0.443 * min(v, 111))
    if c in '𝼛𝼝':
        body = regular('c' if c == '𝼝' else 'o', b)
        x, y = phonetics.lower_stroke(body, b, 0.663 if c == '𝼝' else 0.457)
        return b, body + transform(tail(b, 14), x=x - 0.418 * min(v, 111), y=y)
    raise ValueError(c)
