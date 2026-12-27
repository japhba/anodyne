"""Fixed vertical metrics and optical fitting for vertical constructions.

Vertical measurements belong to the MATH size records. The text sizes
also retain their old depths, and grow towards the mathematical axis
at 278. The separate angle sequence extends past the other brackets.
"""

from math import copysign

from drawing import mix, transform
from geom import Glyph
from proportions import colour


_COMMON = (
    (-158, 784),
    (-279, 899),
    (-399, 1014),
    (-520, 1129),
    (-641, 1243),
    (-761, 1358),
    (-882, 1473),
    (-1003, 1588),
    (-1123, 1703),
    (-1244, 1818),
    (-1365, 1932),
    (-1485, 2047),
    (-1606, 2162),
)
_ANGLE = (
    (-158, 784),
    (-277, 900),
    (-397, 1016),
    (-516, 1132),
    (-636, 1248),
    (-755, 1364),
    (-875, 1480),
    (-994, 1596),
    (-1114, 1712),
    (-1234, 1828),
    (-1353, 1944),
    (-1472, 2060),
    (-1592, 2176),
    (-1711, 2292),
    (-1831, 2408),
    (-1950, 2524),
    (-2070, 2640),
    (-2189, 2756),
    (-2309, 2872),
    (-2428, 2988),
    (-2548, 3104),
)
_SWAP = (
    (-158, 784),
    (-276, 902),
    (-393, 1019),
    (-511, 1137),
    (-629, 1255),
    (-747, 1372),
    (-864, 1490),
    (-982, 1608),
    (-1100, 1725),
    (-1218, 1843),
    (-1335, 1961),
    (-1453, 2078),
    (-1571, 2196),
)
_CURVED = (-158, -280, -401, -523, -644, -766, -887, -1009, -1131, -1252, -1374, -1495, -1617)


def extents(ch, size, closing):
    if not size:
        if ch in '/⁄':
            return 0, 714
        if ch in '|‖':
            return -241, 760
        if ch == '｛':
            return -158, 714
    if ch in '⟨⟪⦑':
        return _ANGLE[size]
    if ch == '⎰':
        return _SWAP[size]
    y, z = _COMMON[size]
    if ch == '⟅':
        return y - int(size in (5, 8, 9, 11, 12)), z + int(closing and size == 12)
    if ch == '⧼':
        return _CURVED[size], z
    return y, z


# The Regular widths of the familiar fences preserve their text rhythm.
# Fit the largest bodies and cut their assembly pieces in the very same
# frame. The long tail of the angle sequence continues the increase in
# outer spacing rather than dropping back to the text bearing at size 8.
_ADVANCES = {
    '(': (328, 386, 441, 495, 548, 601, 651, 702, 752, 802, 849, 898, 946),
    '[': (329, 369, 408, 445, 480, 515, 550, 583, 616, 648, 680, 712, 743),
    '{': (380, 431, 478, 523, 567, 608, 648, 688, 726, 763, 800, 835, 870),
    '/': (372, 548, 638, 729, 820, 910, 1001, 1092, 1182, 1273, 1364, 1454, 1545),
    '|': (433, 440, 448, 457, 465, 475, 484, 492, 501, 509, 518, 526, 535),
    '⟦': (449, 484, 521, 556, 591, 627, 663, 698, 734, 769, 805, 841, 876),
    '⟨': (
        410,
        468,
        523,
        577,
        630,
        681,
        731,
        780,
        829,
        877,
        924,
        972,
        1017,
        1063,
        1108,
        1153,
        1197,
        1241,
        1284,
        1327,
        1370,
    ),
    '⟪': (581, 645, 706, 765, 821, 876, 929, 981, 1033, 1084, 1135, 1185, 1234),
}
# advance at text size and at the last complete drawing, followed by
# text-side bearings and growth on each side per 1000 units of height.
_FIT = {
    '(': (328, 946, 40, 30, 88, 0),
    '[': (329, 743, 80, 25, 103, 0),
    '{': (380, 870, 28, 32, 36, 36),
    '/': (372, 1545, 10, 10, 0, 0),
    '|': (433, 535, 180, 180, 15, 15),
    '‖': (551, 653, 129, 129, 15, 15),
    '⦀': (873, 975, 180, 180, 15, 15),
    '⌈': (429, 917, 80, 25, 103, 0),
    '⌊': (429, 917, 80, 25, 103, 0),
    '⎰': (373, 870, 32, 32, 35, 35),
    '❲': (274, 539, 80, 25, 48, 0),
    '⟅': (398, 712, 51, 51, 18, 18),
    '⟦': (449, 876, 80, 25, 103, 0),
    '⟨': (410, 1370, 80, 25, 47, 0),
    '⟪': (581, 1234, 80, 25, 47, 0),
    '⟬': (378, 652, 80, 25, 50, 0),
    '⟮': (330, 608, 80, 25, 52, 0),
    '⦃': (522, 1000, 28, 32, 36, 36),
    '⦅': (403, 903, 51, 25, 54, 0),
    '⦇': (325, 782, 51, 51, 44, 0),
    '⦉': (340, 797, 51, 51, 44, 0),
    '⦋': (329, 743, 80, 25, 103, 0),
    '⦍': (329, 743, 80, 25, 103, 0),
    '⦏': (329, 743, 80, 25, 103, 0),
    '⦑': (410, 1370, 80, 25, 47, 0),
    '⦓': (579, 1062, 80, 25, 39, 0),
    '⦕': (631, 1136, 80, 25, 39, 0),
    '⦗': (339, 619, 80, 25, 46, 0),
    '⦚': (294, 728, 51, 51, 12, 12),
    '⧘': (284, 686, 51, 51, 12, 12),
    '⧚': (454, 966, 51, 51, 12, 12),
    '⧼': (456, 817, 51, 51, 14, 14),
}
_SCRIPT = {
    '(': (417, 466, 40, 30),
    '[': (399, 447, 80, 25),
    '{': (459, 513, 28, 32),
    '/': (466, 522, 10, 10),
    '⟨': (497, 550, 80, 25),
    '|': (489, 528, 180, 180),
}


def fitting(ch, n, level):
    if level:
        w1, w2, l, r = _SCRIPT[ch]
        add = (12, 31)[level - 1]
        return (w1, w2)[level - 1], l + add, r + add
    if ch == '⁄':
        return 158, -141, -141
    if ch == '｛':
        return 1000, 340, 340
    if ch == '⎰' and n == 12:
        ch = '{'
    if ch in '⦋⦍⦏':
        tick = ch in '⦍⦏'
        w, l, r = fitting('[', n, 0)
        return w + (round(57 * (1 - n / 12)) if tick else 0), l, r
    if ch == '⦑':
        ch = '⟨'
    first, last, l, r, g1, g2 = _FIT[ch]
    if ch in _ADVANCES:
        width = _ADVANCES[ch][n]
    else:
        width = round(mix(first, last, (n / 12) ** (0.84 if ch in '⌈⌊⎰⦃⦅⦇⦉⦓⦕' else 1)))
    d = n * 0.2355
    return width, l + round(g1 * d), r + round(g2 * d)


class Frame:
    def __init__(self, master, ch, closing, size, level, piece, height):
        self.ch = ch
        self.closing = closing
        self.n = size
        self.level = level
        self.piece = piece
        self.bottom, self.top = extents(ch, size, closing)
        self.h = height or self.top - self.bottom
        self.grow = (1 + 0.25 * size) ** 0.5
        w, l, r = fitting(ch, size, level)
        i, v, h, xh, cap, desc, dark, over, wide, ops, delta = colour(master, 'text', level)
        narrow = master[1] == 62.5
        self.pressure = (v - 17) / (160 if narrow else 182)
        if ch == '⁄':
            # Increase the white only. Keep the slope of a fraction bar
            # stable as the left edge of an adjacent 7 gains weight.
            gain = (0, 0, 18, 36)[i]
            w += gain
            l += gain * 0.5
            r += gain * 0.5
        if ch in '[⦋⦍⦏':
            w += (0, 0, 21, 44)[i]
        self.span = w - l - r
        scale = (0.944, 1, 1.079, 1.138)[i] * (0.825 if narrow else 1)
        scale *= 1 + 0.025 * ops
        tracking = {-1: -5, 0: 0, 1: 11}[ops]
        self.w = round(scale * w + 2 * tracking)
        self.sx = scale
        if delta:
            step = max(0.00123 * abs(delta), 1.53 / max(77, self.span / 2))
            if ch == '/':
                step = min(step, 2.4 / self.span)
            self.sx *= 1 + copysign(step, delta)
        self.x = (self.w - self.sx * self.span + scale * (l - r)) / 2
        if ch in '{⎰' and (size == 12 or piece):
            # A paired mixed brace reuses the tips of opposite braces.
            # Both stems must land on the exact centre of the cell.
            self.x = (self.w - self.sx * self.span) / 2

    def pen(self, thin=27, heavy=166):
        return mix(thin, heavy, self.pressure) * (1 + 0.177 * (self.grow - 1))

    def finish(self, name, cs):
        bottom = 0 if self.piece else self.bottom
        if self.closing:
            outlines = transform(cs, xx=-self.sx, x=self.w - self.x, y=bottom)
        else:
            outlines = transform(cs, xx=self.sx, x=self.x, y=bottom)
        return Glyph(name, self.w, outlines)
