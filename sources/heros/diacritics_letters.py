"""Small letters used as marks, including historical abbreviation forms."""

import accents
from alphabet import draw, Recipe
from drawing import bar, bounds, mix, path, rect, ring, transform
from extensions import eth, ligated_e
from geom import Glyph, runs_on_line
from proportions import box


_LETTERS = dict(zip(range(0x363, 0x370), 'aeioucdhmrtvx', strict=True))
_LETTERS.update(
    {
        0x1ABF: 'w',
        0x1AC0: 'w',
        0x1ACC: 'ᵹ',
        0x1DCA: 'r',
        0x1DD4: 'æ',
        0x1DD7: 'c',
        0x1DD9: 'ð',
        0x1DDA: 'g',
        0x1DDB: 'G',
        0x1DDC: 'k',
        0x1DDD: 'l',
        0x1DDE: 'L',
        0x1DDF: 'M',
        0x1DE0: 'n',
        0x1DE1: 'N',
        0x1DE2: 'R',
        0x1DE4: 's',
        0x1DE5: 'ſ',
        0x1DE6: 'z',
        0x1DE7: 'ɑ',
        0x1DE8: 'b',
        0x1DE9: 'β',
        0x1DEA: 'ə',
        0x1DEB: 'f',
        0x1DEC: 'l',
        0x1DED: 'o',
        0x1DEE: 'p',
        0x1DEF: 'ʃ',
        0x1DF0: 'u',
        0x1DF1: 'w',
        0x1DF2: 'a',
        0x1DF3: 'o',
        0x1DF4: 'u',
    }
)


def _ligature(c, m):
    # The common left side is the a of æ. The following o shares its
    # vertical and the final v emerges directly from its foot.
    b = box('æ', 'text', m, 2)
    v = min(b.thick, 0.186 * b.span)
    h = min(b.h, 0.213 * b.xh)
    l, r = b.mid - 0.505 * v, b.r
    cs = ligated_e(b, True)[:2]
    if c == 0x1DD5:
        return cs + ring(l, -b.os, r, b.xh + b.os, v, h, 0.60)
    p = l + v
    # Seat the return inside the shared stem. At heavy grades the
    # start of the diagonal must stay below the end of this return.
    y = b.xh * 0.356
    start = min(1.06 * v, b.xh * 0.311)
    cs.append(
        path(
            (l, 0),
            (l, y),
            (p - 0.15 * v, y),
            (p, start),
            (r - v, b.xh),
            (r, b.xh),
            (p + 0.64 * v, 0),
        )
    )
    return cs


def _insular_r(b):
    # Long left stem and short, lifted terminal at the right shoulder.
    w, t, s = b.span, b.xh, b.desc
    top = t + b.os
    v = min(0.958 * b.v, 0.259 * w)
    h = min(b.h, 0.232 * t)
    a = w * 0.507
    r = w - 0.111 * w
    y = 0.603 * t
    return [
        path(
            (0, s),
            (0, t),
            (0.892 * v, t),
            (0.892 * v, 0.861 * t),
            (mix(v, a, 0.38), 0.94 * t, mix(v, a, 0.53), top, a, top),
            (mix(a, r, 0.71), top, r, mix(y, top, 0.702), r, y),
            (r, 1.124 * h),
            (r, 0.869 * h, mix(r, w, 0.69), h, w, h),
            (w, 0),
            (r - 0.954 * v, -0.074 * t, r - v, 0.381 * h, r - v, 1.212 * h),
            (r - v, y),
            (r - v, mix(y, top - h, 0.693), mix(a, r - v, 0.669), top - h, a, top - h),
            (mix(v, a, 0.422), top - h, v, 0.713 * t, v, 0.461 * t),
            (v, s),
        )
    ]


def _insular_t(b):
    w, t = b.span, b.xh
    h = min(b.h, 0.224 * t)
    v = min(b.v, 0.28 * w)
    a = 0.095 * w
    m = 0.617 * w
    y = 0.443 * t
    return [
        path(
            (0, t),
            (w, t),
            (w, t - h),
            (m, t - h),
            (mix(a + v, m, 0.407), t - h, a + v, mix(y, t - h, 0.68), a + v, y),
            (a + v, mix(y, h, 0.64), mix(a + v, m, 0.399), h, m, h),
            (0.773 * w, h, 0.889 * w, 1.014 * h, 0.935 * w, 1.15 * h),
            (0.935 * w, 0.135 * h),
            (0.824 * w, 0, 0.736 * w, 0, m, 0),
            (mix(a, m, 0.353), 0, a, 0.152 * t, a, y),
            (a, 0.627 * t, 0.167 * w, t - 1.144 * h, 0.293 * w, t - h),
            (0, t - h),
        )
    ]


def _rotunda(b):
    # A two-armed r rotunda. Keep its narrow horizontal join intact.
    t, w = b.xh, b.span
    v = min(0.989 * b.v, 0.254 * w)
    h = min(0.97 * b.h, 0.184 * t)
    y = t * 0.29
    z = t - y
    m = w * 0.499
    e = w - 0.06 * w
    u = t - 2 * y
    k = u + h
    return [
        path(
            (0, t),
            (m, t),
            (mix(m, e, 0.644), t, e, z + 0.617 * y, e, z),
            (e, mix(z, u, 0.542), mix(m, e, 0.747), u + 0.063 * y, m + 0.124 * w, u),
            (w, 0),
            (w - v, 0),
            (m - 0.148 * v, u),
            (0.189 * w, u),
            (0.189 * w, k),
            (m, k),
            (mix(m, e - v, 0.606), k, e - v, mix(z, k, 0.607), e - v, z),
            (e - v, mix(z, t - h, 0.606), mix(m, e - v, 0.609), t - h, m, t - h),
            (0.221 * w, t - h),
        )
    ]


def _body(c, m):
    if c in _LETTERS:
        ch = _LETTERS[c]
        style = 'smallcaps' if ch.isupper() else 'phonetics' if ch == 'ᵹ' else 'text'
        return draw(Recipe(ch, style, level=2), m).contours
    if c in (0x1DD5, 0x1DD6):
        return _ligature(c, m)
    if c == 0x1DD8:
        # Without the cross-stroke, the backsloping d of eth is insular d.
        return eth(box('ð', 'text', m, 2))[:2]
    if c == 0x1ACD:
        return _insular_r(box('n', 'text', m, 2))
    if c == 0x1ACE:
        return _insular_t(box('c', 'text', m, 2))
    if c == 0x1DE3:
        return _rotunda(box('o', 'text', m, 2))
    raise KeyError(chr(c))


def _with_stroke(cs, t):
    # Set the end of the diagonal inside the lower-left stroke, even when
    # the bowl changes depth or the upright has been condensed.
    l, low, r, top = bounds(cs)
    y = low + 0.213 * (top - low)
    x0, x1 = runs_on_line(Glyph('', 0, cs), y=y)[0]
    x = mix(x0, x1, 0.462)
    return cs + [bar(x - 63, y - 118, x, y, 0.49 * t)]


def letter(char, b):
    c = ord(char)
    cs = _body(c, b.master)
    # The smallest counters in the heaviest master already constrain
    # their strokes. Allow a little extra body at positive grade.
    gain = 0.014 * max(0, b.master[2]) / 150 if b.master[0] == 900 else 0
    k = (0.402 + 0.012 * b.level) * (1 + gain)
    # The tiny single-stem i and long s have almost the same width
    # at Thin. Leave one unit more space on each side when condensed.
    slender = 0.954 if b.master[1] == 62.5 and c in (0x365, 0x1DE5) else 1
    cs = transform(cs, xx=k * slender, yy=k)
    l, low, r, top = bounds(cs)
    x = (l + r) / 2
    if c == 0x1DDD and b.master[0] == 100:
        # Combining l is centred on zero. Its sides round in pairs,
        # so reserve a full unit on each side for the lighter grade.
        d = {6: 22, 14: 18, 72: 16}[b.master[3]] + {-100: -2, 0: 0, 150: 6}[b.master[2]]
        return transform(cs, xx=d / (r - l))
    if c == 0x1AC0:
        return transform(cs, xx=-1, yy=-1)
    if c == 0x1DD7:
        # The top of the cedilla overlaps the bottom of c slightly.
        return cs + transform(accents.cedilla(1.171 * b.t), xx=0.51, yy=0.438, x=x, y=low + 5)
    if c == 0x1DEC:
        h = 49 + 0.26 * b.t
        w = 151 + 0.35 * b.t
        u = b.t * 0.418
        step = h + 20
        y = (low + top - h - step) / 2
        wave = accents.wave(w, h, u)
        return cs + transform(wave, x=x, y=y) + transform(wave, x=x, y=y + step)
    if c in (0x1DED, 0x1DF0):
        return _with_stroke(cs, b.t)
    if c in (0x1DF2, 0x1DF3, 0x1DF4):
        d = 0.513 * b.dot
        p = 0.5 * d + 20
        cs += [rect(a - d / 2, top + 24, a + d / 2, top + 24 + d) for a in (x - p, x + p)]
    return cs
