"""Small lettering, abbreviations and overprinted capitals."""

from math import pi

from drawing import path, rect, transform
from pictorial_layout import disk, spin
from supplements_layout import fit
import latin


CELLS = (
    ("℀℁", 792),
    ("℅℆", 822),
    ("⅍", 844),
    ("℃", 1091),
    ("℉", 987),
    ("℗", 844),
    ("℠", 852),
    ("℡", 916),
    ("℻", 1426),
    ("℺", 945),
    ("⅋", 717),
    ("℔", 867),
    ("℄", 609),
    ("⅊", 723),
)


def _abreast(ch, b):
    # The letters use the cuts of the text capitals. Small top-aligned
    # abbreviations stay upright in both slants, as does the service mark.
    groups = {
        '℠': (('S', -376, 338, -86, 737), ('M', -27, 345, 376, 729)),
        '℡': (('T', -406, 345, -147, 729), ('E', -100, 345, 122, 729), ('L', 175, 345, 407, 729)),
        '℻': (('F', -631, 0, -268, 729), ('A', -232, 0, 202, 729), ('X', 242, 0, 647, 729)),
    }
    out = []
    for c, l, y, r, t in groups[ch]:
        out += fit(b.text(c, small=True), l, y, r, t)
    if ch == '℻':
        return b.finish(ch, out, pivot=359)
    return b.finish(ch, out, slant=0)


def _fraction(ch, b):
    left, right = {'℀': 'ac', '℁': 'as', '℅': 'co', '℆': 'cu', '⅍': 'AS'}[ch]

    def small(c):
        if c == 'a' and b.italic:
            frame = b.small_frame(c)
            return latin.bowl_and_stem(frame, right=True)
        return b.text(c, small=True)

    z = b.nominal / 2 - 57
    v = b.pen(26, 118)
    k = 207
    out = fit(small(left), -z, 413, -76, 726)
    out += fit(small(right), 76, -6, z, 307)
    out.append(path((-k - v / 2, -5), (k - v / 2, 724), (k + v / 2, 724), (-k + v / 2, -5)))
    return b.finish(ch, out, pivot=359)


def _degree(ch, b):
    c = 'C' if ch == '℃' else 'F'
    r = b.pen(129, 154)
    t = b.pen(21, 71)
    a = b.nominal / 2
    x = -a + 201
    y = 735 - r
    ring = [disk(x, y, r), disk(x, y, r - t, hole=True)]
    letter = fit(b.text(c), -a + 399, -14 if c == 'C' else 0, a - 54, 743 if c == 'C' else 729)
    return b.finish(ch, ring + letter, pivot=377)


def _recording(b):
    r = 367
    t = b.pen(23, 87)
    return [disk(0, 357, r), disk(0, 357, r - t, hole=True)] + fit(
        b.text('P', small=True), -129, 147, 143, 568
    )


def _lb(b):
    # The crossbar joins two ascenders. Its low edge clears the bowl of
    # the b. Turn the l into a short foot that stops before the next stem.
    v, h = b.pen(26, 141), b.pen(24, 118)
    l = -323
    x = l + v
    foot = path(
        (l, 755),
        (x, 755),
        (x, 162),
        (x, 91 + 0.425 * h, x + 0.145 * (x - l), h, -169, h),
        (-154, h + 5),
        (-154, 3),
        (-168, -9, -194, -10, -214, -10),
        (-301, -10, l, 53, l, 141),
    )
    d = b.pen(22, 91)
    return [foot, rect(-377, 670 - d / 2, 116, 670 + d / 2)] + fit(b.text('b'), -104, -10, 359, 743)


def _letter_lines(ch, b):
    if ch == '℄':
        t = b.pen(23, 99)
        a = -44 - t / 2
        out = fit(b.text('C'), -252, 178, 141, 615)
        out.append(path((a, 729), (a + t, 729), (a + t, t), (239, t), (239, 0), (a, 0)))
    else:
        t = b.pen(23, 92)
        a = -48 - t / 2
        # Both halves of the bowl must admit white on either side of L.
        v, h = b.pen(28, 139), b.pen(24, 105)
        p, q = -295 + v, 289 - v
        out = [
            path(
                (-295, 128),
                (-295, 691),
                (78, 691),
                (216, 691, 289, 635, 289, 519),
                (289, 411, 217, 342, 80, 342),
                (p, 342),
                (p, 128),
            ),
            path(
                (p, 691 - h),
                (73, 691 - h),
                (132 - 0.41 * v, 691 - h, q, 581 - 0.46 * h, q, 518),
                (q, 447 + 0.52 * h, 132 - 0.41 * v, 342 + h, 73, 342 + h),
                (p, 342 + h),
                hole=True,
            ),
        ]
        out.append(path((a, 776), (a + t, 776), (a + t, t), (297, t), (297, 0), (a, 0)))
    return out


def draw(ch, b):
    if ch in '℀℁℅℆⅍':
        return _fraction(ch, b)
    if ch in '℃℉':
        return _degree(ch, b)
    if ch in '℠℡℻':
        return _abreast(ch, b)
    if ch == '℗':
        return b.finish(ch, _recording(b), slant=0)
    if ch in '℄⅊':
        return b.finish(ch, _letter_lines(ch, b), slant=0)
    if ch == '℔':
        out = _lb(b)
    elif ch == '℺':
        out = fit(spin(b.text('Q'), pi / 2), -398, 38, 406, 696)
    else:
        out = fit(transform(b.text('&'), xx=-1, yy=-1), -303, -10, 296, 738)
    return b.finish(ch, out, pivot=351)
