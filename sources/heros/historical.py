"""Non-decomposing Latin letters used in manuscripts and transcriptions.

Both halves of a ligature share the ink at their point of contact. The
two sidebearings follow the outer letters. Compound width corrections are
made on the ungraded frame, so the line never changes length under grade.
"""

from __future__ import annotations

from dataclasses import replace
from math import radians, tan

from drawing import Glyph, mix, path, rect, ring, transform
from extended import regular, reserve
from proportions import box
import latin
import extensions


def pairs(chars, keys):
    """The first letter of each pair supplies the capital construction."""
    return dict(zip(chars, ''.join(c + c.lower() for c in keys), strict=True))


EARLY = pairs('ꜢꜣꜤꜥꜦꜧꜨꜩꜪꜫꜬꜭꜮꜯ', 'JCHWƐAA')
MULTI = pairs('ꜲꜳꜴꜵꜶꜷꜸꜹꜺꜻꜼꜽꝎꝏꝠꝡ', 'ÆŒÆWWWWM')
STROKE = pairs('ꜾꜿꝀꝁꝂꝃꝄꝅꝆꝇꝈꝉꝊꝋꝌꝍꝐꝑꝒꝓꝔꝕꝖꝗꝘꝙꝚꝛꝜꝝꝞꝟꝢꝣꝤꝥꝦꝧꝨꝩ', 'CKKKLLOOPPPQQRRVZÞÞV')
STROKE.update({'ꝛ': 'z', 'ꝝ': 'z', 'ꝇ': 'I', 'ꝉ': 'ł'})
BOOK = pairs('ꝪꝫꝬꝭꝮꝯꝹꝺꝻꝼꝽᵹꝾꝿꞀꞁꞂꞃꞄꞅꞆꞇ', 'BBODFFGLLRC')
BOOK.update(dict(zip('ꝰꝱꝲꝳꝴꝵꝶꝷꝸ', 'odłmnrRtS', strict=True)))
BOOK.update(
    {'Ꝼ': 'L', 'ꝼ': 'r', 'Ᵹ': 'O', 'ꝿ': 'o', 'ꞁ': 'ł', 'Ꞃ': 'H', 'ꞃ': 'n', 'Ꞅ': 'L', 'ꞅ': 'r'}
)
BOOK.pop('ᵹ')
MODERN = pairs('ꞋꞌꞐꞑꞒꞓꞖꞗꞘꞙꞚꞛꞜꞝꞞꞟꞠꞡꞢꞣꞤꞥꞦꞧꞨꞩꞶꞷꞸꞹꞺꞻꞼꞽꞾꞿꟀꟁꟂꟃꟇꟈꟉꟊꟐꟑꟖꟗꟘꟙꟵꟶ', 'INCBFBOUGKNRSWUAIUOWDSGSSK')
MODERN.update(
    dict(zip('ꞈ꞉꞊ꞎꞏꞔꞕꞪꞫꞭꞯꞰꞲꟄꟅꟆꟓꟕꟺꟾꟿ', 'zzzłichHƐLQKJC SZþþMIW'.replace(' ', ''), strict=True))
)
MODERN.update({'ꞌ': 'l', 'ꞙ': 'ſ', 'Ꞝ': 'B', 'ꞝ': 'b', 'ꞣ': 'k', 'Ꞽ': 'I', 'ꞽ': 'i', 'ꟶ': 'K'})
BASE = EARLY | MULTI | STROKE | BOOK | MODERN
CHARS = ''.join(sorted(BASE))


def draw(c, master, level=0, italic=False, variant=''):
    mini = variant == 'smallcaps' or c in 'ꝶꞯꟺ'
    key = BASE[c]
    b = box(
        key, 'smallcaps' if mini else 'text', master, level, 'serif' if c in 'Ꞽꟾ' else '', italic
    )
    if c in 'Ꜣꜣ꞉꞊ꞏ':
        w = round(b.w * 1.806) if c == 'ꜣ' else b.w
        b = replace(b, w=w, l=0.18 * w, r=0.82 * w)
    if c in 'Ꜥꜥ':
        b = replace(b, w=round(b.w * 0.713), r=b.r - 0.287 * b.w)
    if c in 'ꝒꝓꞪ':
        # The left turns need increasing clearance as their strokes
        # thicken. Base the allowance on weight alone, so grade stays free.
        n = (100, 400, 705, 900).index(master[0])
        extra = {'Ꝓ': (113, 125, 169, 174), 'ꝓ': (120, 138, 182, 188), 'Ɦ': (121, 132, 161, 164)}[
            c
        ][n]
        if c == 'Ɦ' and (mini or master[1] == 62.5):
            extra += 33
        b = reserve(b, extra)
    if c in MULTI:
        # Fit an explicit width for each pair, independent of grade.
        factor = {
            'Ꜳ': 1.163,
            'ꜳ': 1.052,
            'Ꜵ': 1.193,
            'ꜵ': 1.009,
            'Ꜷ': 1.004,
            'ꜷ': 1.076,
            'Ꜹ': 1.011,
            'ꜹ': 1.096,
            'Ꜻ': 1.011,
            'ꜻ': 1.096,
            'Ꜽ': 1.019,
            'ꜽ': 1.115,
            'Ꝏ': 1.341,
            'ꝏ': 1.187,
            'Ꝡ': 1.271,
            'ꝡ': 1.302,
        }[c]
        b = replace(b, w=round(b.w * factor), r=b.r + round(b.w * factor) - b.w)
    if c in 'ꜹꜻꜽꝏꟂꟃꞷ' and master[0] >= 705 and master[3] == 72:
        # The paired stems have little space inside. Reserve a couple
        # of units at each outer edge to absorb grade at display sizes.
        inset = {-100: 4, 0: 2, 150: 0}[master[2]]
        b = replace(b, l=b.l + inset, r=b.r - inset)
    if c in EARLY:
        if c in 'Ꜧꜧ':
            b = replace(b, w=round(0.98 * b.w), r=b.r - 0.02 * b.w)
        if c in 'Ꜩꜩ':
            b = reserve(b, 19, 44)
        cs = early(c, b)
    elif c in MULTI:
        cs = compound(c, b)
    elif c in STROKE:
        from historical_strokes import strokes

        b, cs = strokes(c, key, b, variant)
    elif c in BOOK:
        from historical_book import scribal

        b, cs = scribal(c, key, b)
    else:
        from historical_modern import late

        b, cs = late(c, key, b, variant, master[1] == 62.5)
    if c in 'ꞺꞻꞼꞽꞾꞿ' and not italic:
        slant = tan(radians(8.7))
        # The high half-ring projects beyond the i in particular. Centre
        # its reach between the straight neighbours of an upright line.
        pivot = {'ꞽ': 462, 'ꞿ': 302}.get(c, 242)
        cs = transform(cs, xy=slant, x=-slant * pivot)
    if italic:
        slant = tan(radians(12))
        cs = transform(cs, xy=slant, x=-slant * (192 if mini else 236))
    return Glyph(c, round(b.w), cs)


def early(c, b):
    l, r, w, v, h = b.l, b.r, b.span, b.v, b.h
    t = b.cap if c.isupper() else b.xh

    def X(f):
        return l + f * w

    k = 0.621
    if c in 'ꜢꜣꜤꜥ':
        # The two turned half-rings of alef retain their own vertical
        # centres. Ain is a single, larger ring facing the other way.
        single = c in 'Ꜥꜥ'
        d = t * (0.613 if single else 0.427)
        y = t - d
        v = min(0.926 * v, 0.361 * w + 0.111 * b.v)
        h = min(0.934 * h, 0.255 * d + 0.091 * b.h)
        x = l + 0.297 * w
        q = 0.498 * d
        cs = [
            path(
                (l, d),
                (x, d),
                (mix(x, r, k), d, r, mix(q, d, k), r, q),
                (r, mix(q, 0, k), mix(x, r, k), 0, x, 0),
                (l, 0),
                (l, h),
                (x, h),
                (mix(x, r - v, k), h, r - v, mix(q, h, k), r - v, q),
                (r - v, mix(q, d - h, k), mix(x, r - v, k), d - h, x, d - h),
                (l, d - h),
            )
        ]
        if single:
            return transform(cs, xx=-1, x=l + r, y=y)
        return cs + transform(cs, y=y)
    if c in 'Ꜧꜧ':
        v = min(v, 0.301 * w)
        h = min(h, 0.218 * t)
        desc = b.desc
        if c == 'Ꜧ':
            body = regular('H', replace(b, v=v, h=h))
        else:
            body = latin.arch(replace(b, v=v, h=h), tall=True)
        return body + [latin.hook(l + 0.576 * w, desc, r, 0.342 * t, v, min(h, 0.634 * (-desc)))]
    if c in 'Ꜩꜩ':
        # TZ. A single bar rises from the stem of t. The long tail of
        # the z swings under the right shoulder.
        top = t
        span = mix(l, r, 0.515 if c == 'ꜩ' else 0.602)
        vertical = mix(l, span, 0.487)
        v = min(0.972 * v, 0.195 * w)
        thick = min(h, 0.187 * t)
        z = replace(b, l=vertical + 0.318 * v, r=r, xh=b.xh, v=v, h=thick)
        if c == 'Ꜩ':
            stem = rect(vertical - 0.5 * v, 0, vertical + 0.5 * v, top)
            cap = rect(l, top - thick, span, top)
            z = replace(z, xh=min(b.xh, 0.701 * t))
            return [stem, cap] + regular('ʒ', z) + [rect(vertical, z.xh - thick, z.mid, z.xh)]
        x = vertical - 0.54 * v
        low = 0.267 * t
        tip = X(0.461)
        body = path(
            (l, t),
            (x - 0.279 * v, t),
            (x, t + 0.246 * t),
            (x + v, t + 0.246 * t),
            (x + v, t),
            (z.mid, t),
            (z.mid, t - thick),
            (x + v, t - thick),
            (x + v, low),
            (x + v, mix(low, h, 0.769), mix(tip, x + v, k), h, tip, h),
            (tip, 0),
            (x + 0.81 * v, 0),
            (mix(x, x + v, 0.337), 0, x, mix(low, 0, k), x, low),
            (x, t - thick),
            (l, t - thick),
        )
        return [body] + regular('ʒ', replace(z, l=X(0.48)))
    if c in 'Ꜫꜫ':
        # The upper arm of tresillo is folded. Its lower arm is round.
        top = t + b.os
        h = min(h, 0.182 * t)
        v = min(v, 0.309 * w)
        z = 0.491 * t
        y = 0.249 * t
        p = X(0.476)
        q = X(0.063)
        d = X(0.724)
        return [
            path(
                (r, top - 0.073 * t),
                (r - 0.091 * w, top - 0.024 * t, r - 0.277 * w, top, p, top),
                (q, 0.803 * t),
                (q, 0.754 * t - 0.526 * h),
                (d - 1.159 * v, z + 0.438 * h),
                (X(0.229), z + 0.434 * h, l, mix(y, z, k), l, y),
                (l, mix(y, -b.os, k), mix(p, l, k), -b.os, p, -b.os),
                (mix(p, r, 0.592), -b.os, r - 0.107 * w, 0.034 * t, r, 0.078 * t),
                (r - 0.247 * v, 0.078 * t + 0.892 * h),
                (r - 0.197 * w, h, mix(p, r, 0.473), h - b.os, p, h - b.os),
                (mix(p, l + v, k), h - b.os, l + v, mix(y, h - b.os, k), l + v, y),
                (l + v, mix(y, z - 0.41 * h, k), mix(p, l + v, k), z - 0.41 * h, p, z - 0.41 * h),
                (d, z - 0.41 * h),
                (d, z + 0.506 * h),
                (q + 1.314 * v, 0.776 * t),
                (p, top - h),
                (
                    mix(p, r, 0.473),
                    top - h,
                    r - 0.213 * w,
                    top - h,
                    r - 0.268 * v,
                    top - h - 0.052 * t,
                ),
            )
        ]
    # Cuatrillo. The falling stem continues past the bar into a low
    # turned foot. Its optional comma hangs clear of the main stroke.
    extra = c in 'Ꜯꜯ'
    end = r - (0.253 * w if extra else 0.061 * w)
    v = min(v, 0.319 * (end - l))
    h = min(h, 0.184 * t)
    z = t * 0.294
    y = z + h
    s = end - v
    x = s - 0.135 * v
    p = min(1.491 * v, 0.378 * (end - l))
    low = -0.016 * t
    bottom = 0.184 * t
    d = max(l, end - 0.497 * w)
    cs = [
        path(
            (l, y),
            (x, t),
            (end, t),
            (end, bottom),
            (end, mix(bottom, low, k), mix(d, end, k), low, d, low),
            (d, low + 0.808 * h),
            (mix(d, s, k), low + 0.808 * h, s, mix(bottom, low + 0.808 * h, k), s, bottom),
            (s, z),
            (l, z),
        ),
        path((l + p, y), (s, y), (s, t - (t - y) * p / max(x - l, 1)), hole=True),
    ]
    if extra:
        q = end + 0.054 * w
        d = min(v, 0.154 * w)
        cs += [
            rect(end - 0.277 * v, z, r, y),
            path(
                (r - d, 0.176 * t),
                (r, 0.176 * t),
                (r - 0.103 * w, -0.08 * t),
                (r - d - 0.073 * w, -0.08 * t),
            ),
        ]
    return cs


def turning_branch(b, x, y, top, tail):
    """Right leg of the shared AV and AY. The y runs out of the junction."""
    r, w, t = b.r, b.span, top
    v = min(1.039 * b.v, 0.213 * w)
    height = t - y
    dx = x + 0.53 * v
    p = x - 0.51 * v
    tilt = (r - dx) / height
    if not tail:
        return [path((p, y), (r - v, t), (r, t), (dx, y))]
    d = b.desc
    h = min(0.955 * b.h, -d * 0.548)
    q = x - min(0.317 * w, 0.85 * (-d) * tilt + 0.843 * v + 31)
    end = q - 0.102 * w
    return [
        path(
            (p, y),
            (r - v, t),
            (r, t),
            (dx, y),
            (dx + 0.683 * tilt * d, d * 0.683, mix(dx, q, 0.538), d, q, d),
            (end, d),
            (end, d + h),
            (q, d + h),
            (mix(q, p, 0.51), d + h, p + tilt * 0.664 * (d + h), (d + h) * 0.664, p, y),
        )
    ]


def compound(c, b):
    l, r, w, t, v, h, m = b.l, b.r, b.span, b.cap if c.isupper() else b.xh, b.v, b.h, b.mid

    def X(f):
        return l + f * w

    low = -b.os
    k = 0.618
    diagonal = min(v, 0.104 * w + 0.139 * v)
    v = min(v, 0.191 * w)
    h = min(h, 0.218 * t)
    b = replace(b, v=v, h=h)
    if c == 'Ꜳ':
        x = m + 0.422 * v
        return latin.triangle(replace(b, r=x), t) + latin.triangle(replace(b, l=m - 0.422 * v), t)
    if c in 'Ꝏꝏ':
        v = min(b.thick, 0.177 * w)
        return ring(l, low, m + 0.467 * v, t + b.os, v, h, 0.603) + ring(
            m - 0.467 * v, low, r, t + b.os, v, h, 0.603
        )
    if c in 'Ꝡꝡ':
        v = min(0.973 * v, 0.157 * w)
        left = l + 0.233 * w
        p = m + 0.014 * w
        x = r - 0.248 * w
        stem = path(
            (l, t),
            (l + v, t),
            (left, 1.55 * v),
            (p - 0.56 * v, t),
            (p + 0.56 * v, t),
            (x + 0.5 * v, 0),
            (x - 0.5 * v, 0),
            (p, t - 1.566 * v),
            (left + 0.61 * v, 0),
            (left - 0.612 * v, 0),
        )
        return [stem] + turning_branch(replace(b, v=v), x, 0, t, True)
    if c == 'Ꜵ':
        # The diagonal finishes inside the left return of O. The
        # horizontal starts inside A and continues to the same arc.
        from geom import runs_on_line

        xb = X(0.449)
        v = min(v, 0.17 * w)
        o = ring(xb, low, r, t + b.os, v, h, 0.604)
        glyph = Glyph('O', b.w, o)
        z = 0.252 * t
        f = 1.021 * v
        p = X(0.279) + 0.11 * v
        y = z + 0.882 * h
        end = runs_on_line(glyph, y=y)[0][0]
        mid = sum(runs_on_line(glyph, y=0.5 * (y + z))[0]) / 2
        cut = t - min(1.122 * v, t * 0.298)
        foot = mix(l + f, p, z / cut)
        return o + [
            path(
                (l, 0),
                (p - 0.579 * v, t),
                (p + 0.574 * v, t),
                (end + 0.915 * v, y),
                (mid, y),
                (mid, z),
                (foot, z),
                (l + f, 0),
            ),
            path((p, cut), (end - 0.137 * v, y), (mix(l + f, p, y / cut), y), hole=True),
        ]
    if c == 'Ꜷ':
        # The right side of A becomes the left slope of U and turns
        # through two corresponding curves into the vertical.
        peak = X(0.291)
        base = X(0.741)
        v = min(v, 0.156 * w)
        thick = 1.036 * v
        high = 0.372 * t
        cut = t - min(1.271 * v, 0.321 * t)
        p = peak - 0.533 * v
        top = peak + 0.533 * v
        z = 0.242 * t
        q = X(0.477) - 0.211 * v
        d = q + thick
        u = 0.942 * h
        # Start the inner turn farther up the diagonal. Let each arc
        # pick up the exact slope of the side that enters it.
        y = low + u + 0.215 * t
        x = mix(d, top, (y - z) / (t - z))
        inner = 0.653 * (y - low - u)
        outer = 0.715 * (z - low)
        return [
            path(
                (l, 0),
                (p, t),
                (top, t),
                (x, y),
                (
                    x + inner * (d - top) / (t - z),
                    y - inner,
                    mix(base, x, 0.526),
                    low + u,
                    base,
                    low + u,
                ),
                (mix(base, r - v, k), low + u, r - v, mix(high, low + u, k), r - v, high),
                (r - v, t),
                (r, t),
                (r, high),
                (r, mix(high, low, k), mix(base, r, k), low, base, low),
                (mix(base, q, 0.56), low, q + outer * (q - peak) / (cut - z), z - outer, q, z),
                (mix(l + thick, peak, z / cut), z),
                (l + thick, 0),
            ),
            path(
                (mix(l + thick, peak, (z + u) / cut), z + u),
                (peak, cut),
                (mix(q, peak, u / (cut - z)), z + u),
                hole=True,
            ),
        ]
    if c in 'ꜸꜺꜼ':
        x = X(0.641 if c == 'Ꜻ' else 0.656)
        h = min(0.821 * h, 0.136 * t)
        b = replace(b, v=diagonal if c == 'Ꜻ' else min(v, 0.175 * w))
        a = replace(b, r=x + 0.53 * b.v)
        if c == 'Ꜻ':
            # One level crossbar on both sides of the common diagonal.
            z = 0.413 * t
            cs = latin.triangle(a, t, cross=(z, h))
            x0 = mix(x, a.mid, (z + 0.5 * h) / t)
            x1 = mix(x, r - 0.5 * b.v, (z + 0.5 * h) / t)
            cs.append(rect(x0, z, x1, z + h))
        else:
            cs = latin.triangle(a, t)
        return cs + turning_branch(b, x, 0, t, c == 'Ꜽ')
    if c in 'ꜳꜵꜷ':
        # In aa and ao there is a shared upright, like that of ae.
        v = min(b.thick, w * (0.155 if c == 'ꜳ' else 0.183))
        a = replace(b, v=v / (1.055 - 0.045 * b.dark))
        cs = extensions.ligated_e(a, True)[:2]
        x = m - 0.505 * v
        if c == 'ꜳ':
            # The diagonal of the second a branches directly out of
            # the first vertical. Both eyes become a little wider in Black.
            d = x + v
            y = 0.238 * t
            z = 0.511 * t
            u = 0.733 * t
            end = r - 0.037 * w
            a = end - v
            p = mix(d, a, 0.468)
            q = mix(d, a, 0.447)
            high = t + b.os
            h = min(h, 0.183 * t)
            cs += [
                path(
                    (m, 0.756 * t),
                    (m, mix(high, u, 0.25), mix(m, q, 0.356), high, q, high),
                    (mix(q, end, k), high, end, mix(u, high, k), end, u),
                    (end, h + 0.033 * t),
                    (end, h, r - 0.026 * w, h, r, h),
                    (r, 0),
                    (end - 0.176 * v, 0),
                    (end - 0.629 * v, 0, a, 0.052 * t, a, 0.136 * t),
                    (a - 0.032 * w, 0.045 * t, mix(p, a, 0.548), low, p, low),
                    (mix(p, x, k), low, x, mix(y, low, k), x, y),
                    (x, mix(y, z, k), mix(p, x, 0.615), z - 0.045 * t, p, z),
                    (mix(p, a, 0.72), z + 0.025 * t, a, mix(z, u, 0.436), a, u),
                    (a, mix(u, high - h, k), mix(q, a, k), high - h, q, high - h),
                    (mix(q, d, k), high - h, d, mix(u, high - h, 0.52), d, 0.64 * t),
                    (m, 0.64 * t),
                ),
                path(
                    (a, z - 0.463 * h),
                    (
                        mix(p, a, 0.732),
                        z - 0.812 * h,
                        mix(p, a, 0.418),
                        z - 0.77 * h,
                        p,
                        z - 0.827 * h,
                    ),
                    (mix(p, d, k), z - 0.873 * h, d, mix(y, z - h * 0.8, 0.582), d, y),
                    (d, mix(y, low + h, k), mix(p, d, k), low + h, p, low + h),
                    (mix(p, a, k), low + h, a, mix(y, low + h, k), a, y),
                    hole=True,
                ),
            ]
        elif c == 'ꜵ':
            cs += ring(x, low, r, t + b.os, v, h, 0.607)
        else:
            u = replace(b, l=x, v=v)
            cs += regular('u', u)
        return cs
    # Lowercase av and ay. Let the falling post of a become the bottom
    # tip of v. The y exit turns left beneath the pair.
    v = min(v, (0.129 if c == 'ꜻ' else 0.186) * w)
    q = X(0.55 if c == 'ꜻ' else 0.571)
    x = q - 0.552 * v
    cap = t + b.os
    peak = X(0.287)
    z = 0.475 * t
    y = 0.242 * t
    u = 0.728 * t
    top = 0.672 * t
    p = l + 0.022 * w
    middle = X(0.244)
    head = q + 0.51 * v
    cs = [
        path(
            (p, top),
            (p, mix(top, cap, k), mix(peak, p, k), cap, peak, cap),
            (mix(peak, head, k), cap, head, mix(u, cap, k), head, u),
            (head, 0),
            (x, 0),
            (x, 0.119 * t),
            (x - 0.064 * w, 0.042 * t, mix(middle, x, 0.432), low, middle, low),
            (mix(middle, l, k), low, l, mix(y, low, k), l, y),
            (l, mix(y, z, k), mix(middle, l, 0.674), z - 0.046 * t, middle, z),
            (mix(middle, x, 0.761), z + 0.04 * t, x, mix(z, u, 0.634), x, u),
            (x, mix(u, cap - h, k), mix(peak, x, k), cap - h, peak, cap - h),
            (mix(peak, p + v, k), cap - h, p + v, mix(top, cap - h, k), p + v, top),
        ),
        path(
            (x, z + 0.034 * t - h * 0.493),
            (
                mix(middle, x, 0.674),
                z - h * 0.735,
                mix(middle, x, 0.237),
                z - h * 0.68,
                middle,
                z - h * 0.793,
            ),
            (mix(middle, l + v, k), z - h * 0.879, l + v, mix(y, z - 0.74 * h, k), l + v, y),
            (l + v, mix(y, low + h, k), mix(middle, l + v, k), low + h, middle, low + h),
            (mix(middle, x, k), low + h, x, mix(y, low + h, k), x, y),
            hole=True,
        ),
    ]
    if c == 'ꜻ':
        z = 0.53 * t
        cs.append(rect(q, z, mix(q, r - 0.517 * v, z / t + 0.052), z + 0.706 * h))
    return cs + turning_branch(replace(b, v=v), q, 0, t, c == 'ꜽ')
