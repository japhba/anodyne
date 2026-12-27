"""Card suits, die faces and the marked circles used with them."""

from drawing import mix, path
from pictorial_layout import disk, symmetric


CHARS = '♠♡♢♣♤♥♦♧⚀⚁⚂⚃⚄⚅⚆⚇⚈⚉'


def _heart(b, white):
    m = b.pen(282, 350)

    def heart(s, hole=False):
        r = m - s
        top = 728 - s
        neck = 578 - 1.947 * s
        tip = -8 + 1.864 * s
        return symmetric(
            (0, tip),
            (0.236 * r, mix(tip, top, 0.25), r, mix(tip, top, 0.461), r, 514 - 0.45 * s),
            (r, top - 83, 0.796 * r, top, 0.497 * r, top),
            (0.244 * r, top, 0.087 * r, mix(neck, top, 0.551), 0, neck),
            hole=hole,
        )

    out = [heart(0)]
    if white:
        out.append(heart(b.pen(24, 93), True))
    return out


def _spade(b, white):
    r = b.pen(280, 349)
    s = b.pen(26, 86)
    stem = b.pen(22, 67)
    foot = b.pen(157, 202)
    out = [
        symmetric(
            (0, 0),
            (foot, 0),
            (foot, 2 * stem * 0.85),
            (stem + 34, 2 * stem * 0.85, stem, 138, stem, 207),
            (stem + 56, 161, 0.456 * r, 141, 0.603 * r, 141),
            (0.829 * r, 141, r, 199, r, 301),
            (r, 460, 0.381 * r, 524, 0, 733),
        )
    ]
    if white:
        x = r - s
        y = 257 + 0.994 * s
        out.append(
            symmetric(
                (0, y),
                (0.201 * x, y - 0.46 * s, 0.454 * x, 141 + s, 0.65 * x, 141 + s),
                (0.858 * x, 141 + s, x, 228 + 0.59 * s, x, 306),
                (x, 415, 0.412 * x, 524 - 0.65 * s, 0, 733 - 1.71 * s),
                hole=True,
            )
        )
    return out


def _club(b, white):
    # Three lobes share one cutout. The cusps reach in to join well before
    # the roots of the stems, leaving a broad neck in both versions.
    r = b.pen(332, 398)
    x = b.pen(157, 188)
    s = b.pen(26, 89)
    foot = b.pen(159, 216)
    stem = b.pen(25, 63)
    out = [
        symmetric(
            (0, 0),
            (foot, 0),
            (foot, stem * 1.654),
            (stem + 36, stem * 1.654, stem, 142, stem, 219),
            (stem + 36, 169, r - 208, 142, r - 154, 142),
            (r - 67, 142, r, 203, r, 299),
            (r, 409, r - 77, 483, r - 174, 483),
            (mix(r - 174, 0.7 * x, 0.421), 483, mix(r - 174, 0.7 * x, 0.826), 467, 0.7 * x, 463),
            (0.849 * x, 499, x, 530, x, 565),
            (x, 659, 0.554 * x, 734, 0, 734),
        )
    ]
    if white:
        y = 142 + s
        a = x - s
        u = r - s
        v = r - 161
        waist = max(29, 97 - 1.2 * s)
        out.append(
            symmetric(
                (0, 303 + 0.353 * s),
                (61, 257 + 0.176 * s, v - 0.493 * (u - v), y, v, y),
                (mix(v, u, 0.598), y, u, mix(306, y, 0.615), u, 306),
                (u, mix(306, 483 - s, 0.624), mix(v, u, 0.64), 483 - s, v, 483 - s),
                (v - 52, 483 - s, waist + 48, 441 - s, waist, 423 - 0.524 * s),
                (waist + 8, 473 - 0.39 * s, a - 7, 497, a, 565),
                (a, mix(565, 734 - s, 0.562), 0.543 * a, 734 - s, 0, 734 - s),
                hole=True,
            )
        )
    return out


def _diamond(b, white):
    r = b.pen(224, 287)
    side = b.pen(28, 111)

    def one(x, y, hole=False):
        return path((0, -7 + y), (x, 356), (0, 719 - y), (-x, 356), hole=hole)

    return [one(r, 0)] + ([one(r - side, side * 363 / r, True)] if white else [])


def _die(b, n):
    r = 339
    t = b.pen(21, 86)

    def face(r, k, hole):
        h = r - k
        m = h + 0.5523 * k
        return path(
            (h, r),
            (-h, r),
            (-m, r, -r, m, -r, h),
            (-r, -h),
            (-r, -m, -m, -r, -h, -r),
            (h, -r),
            (m, -r, r, -m, r, -h),
            (r, h),
            (r, m, m, r, h, r),
            hole=hole,
        )

    corners = 67
    out = [face(r, corners, False), face(r - t, corners - 0.417 * t, True)]
    d = 48 + 18 * b.pressure
    step = 173 - 13 * b.pressure
    if n % 2:
        out.append(disk(0, 0, d))
    if n >= 2:
        out += [disk(-step, step, d), disk(step, -step, d)]
    if n >= 4:
        out += [disk(-step, -step, d), disk(step, step, d)]
    if n == 6:
        out += [disk(-step, 0, d), disk(step, 0, d)]
    return out


def _marks(b, k):
    r = 346
    dark = k >= 2
    t = b.pen(28, 104)
    d = b.pen(59, 89) if not dark else b.pen(85, 65)
    out = [disk(0, 0, r)]
    if not dark:
        out.append(disk(0, 0, r - t, hole=True))
    for sign in [1, -1] if k % 2 else [1]:
        out.append(disk(sign * 124, 0, d, hole=dark))
    return out


def draw(ch, b):
    if ch in '⚀⚁⚂⚃⚄⚅':
        return b.finish(ch, 788, _die(b, ord(ch) - 0x267F))
    if ch in '⚆⚇⚈⚉':
        return b.finish(ch, 796, _marks(b, ord(ch) - 0x2686))
    shape, width = ((_spade, 765), (_heart, 767), (_diamond, 647), (_club, 882))[ord(ch) % 4]
    return b.finish(ch, width, shape(b, ch in '♤♡♢♧'), standing=True)
