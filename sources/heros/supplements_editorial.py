"""Textual criticism and editorial signs from Supplemental Punctuation."""

from math import pi

from drawing import bar, mix, path, rect, transform
from geom import Glyph
from pictorial_layout import disk, spin
from relations_layout import angle, subset, wave
from supplements_layout import SLANT
from technical_layout import cut


CELLS = (
    ("⸀⸁⸂⸃⸄⸅⸆⸇⸈⸉⸊⸋⸌⸍⸜⸝", 500),
    ("⸎", 1080),
    ("⸏⸐⸑", 1000),
    ("⸒", 301),
    ("⸓", 682),
    ("⸔⸕", 737),
    ("⸖", 588),
    ("⸗⹝", 387),
    ("⸙", 729),
    ("⸚", 417),
    ("⸛⸞⸟", 589),
    ("⸠⸡", 501),
    ("⸢⸣⸤⸥", 342),
    ("⸦⸧", 899),
    ("⸨⸩", 571),
    ("ⸯ", 439),
)


def _annotation(ch, b):
    v = b.pen(23, 102)
    r = b.pen(31, 66)
    if ch in '⸀⸁':
        out = [
            path(
                (-146, 276),
                (-146, 716),
                (147, 716),
                (147, 716 - v),
                (-146 + v, 716 - v),
                (-146 + v, 276),
            )
        ]
        if ch == '⸁':
            out += [disk(62, 505, r)]
    elif ch in '⸂⸃⸄⸅':
        out = [
            path(
                (-147, 276),
                (-147, 589),
                (117 - 0.22 * v, 729),
                (117 + 0.25 * v, 729 - 0.87 * v),
                (-147 + v, 589 - 0.593 * v),
                (-147 + v, 276),
            )
        ]
        if ch in '⸄⸅':
            out += [disk(68, 438, r)]
    elif ch in '⸆⸇':
        out = [
            path(
                (-209, 716),
                (209, 716),
                (209, 716 - v),
                (v / 2, 716 - v),
                (v / 2, 276),
                (-v / 2, 276),
                (-v / 2, 716 - v),
                (-209, 716 - v),
            )
        ]
        if ch == '⸇':
            out += [disk(143, 493, r)]
    elif ch in '⸈⸉⸊':
        # The transposition marker is an S tipped on its diagonal,
        # with a deeper opening on the side taking the added point.
        t = b.pen(23, 89)
        x = -17
        a = x - t / 2
        q = x + t / 2
        out = [
            path(
                (-191 - 0.351 * t, 338 - 0.351 * t),
                (-159 - 0.264 * t, 306 - 0.18 * t, -119, 304 - t / 2, -80, 304 - t / 2),
                (9, 304 - t / 2, q + 39, 363 - 0.154 * t, q + 39, 415),
                (q + 39, 472, q, 542, q, 593),
                (q, 647 - 0.337 * t, 61, 703 - t / 2, 112, 703 - t / 2),
                (139, 703 - t / 2, 150, 694 - 0.416 * t, 179 - 0.34 * t, 670 - 0.34 * t),
                (179 + 0.34 * t, 670 + 0.34 * t),
                (159 + 0.24 * t, 694 + 0.416 * t, 139, 703 + t / 2, 112, 703 + t / 2),
                (41, 703 + t / 2, a, 663 + 0.337 * t, a, 593),
                (a, 542, a + 39, 472, a + 39, 415),
                (a + 39, 363 + 0.261 * t, -41, 304 + t / 2, -80, 304 + t / 2),
                (
                    -119,
                    304 + t / 2,
                    -153 + 0.264 * t,
                    307 + 0.54 * t,
                    -191 + 0.351 * t,
                    338 + 0.351 * t,
                ),
            )
        ]
        if ch == '⸈':
            out += [disk(147, 495, r)]
    elif ch == '⸋':
        z = 187 - v
        out = [rect(-187, 338, 187, 712), cut(-z, 525 - z, z, 525 + z)]
    else:
        y = 526 if ch in '⸌⸍' else 106
        a = 187 - 0.19 * v
        out = [bar(-a, y + a, a, y - a, v)]
    return transform(out, xx=-1 if ch in '⸃⸅⸊⸍⸝' else 1)


def _coronis(b):
    h = b.pen(17, 58)
    r, t = b.pen(58, 65), b.pen(19, 43)
    # Seven lines shorten towards the tips. Closed eyes straddle the
    # longest rule, with identical clearance on either side.
    out = []
    for i, w in enumerate((192, 427, 706, 987, 706, 427, 192)):
        y = (-436, -314, -185, 0, 185, 314, 436)[i]
        out.append(rect(-w / 2, y - h / 2, w / 2, y + h / 2))
    for f in (-1, 1):
        cy = 56 * f
        out += [disk(0, cy, r), disk(0, cy, r - t, hole=True)]
    t = b.pen(31, 87)
    a = path(
        (57, 684),
        (0, 669, -71, 646, -71, 570),
        (-71, 515, -45, 493, -8, 493),
        (44, 493, 58, 555, 4, 581),
        (-6, 587, -3, 635 - 0.32 * t, 57, 684 - 0.484 * t),
    )
    out += [a] + transform([a], yy=-1)
    return transform(out, y=371)


def _paragraphos(ch, b):
    t = b.pen(22, 94) + 0.36 * b.delta
    y = -119
    out = [rect(0, y - t / 2, b.w, y + t / 2)]
    if ch != '⸏':
        w = b.w
        fork = [bar(24, -309, 0.377 * w, y + 0.087 * t, t)]
        if ch == '⸑':
            fork = transform(fork, xx=-1, x=w)
        out.extend(fork)
    return Glyph(ch, b.w, out)


def _obelus(ch, b):
    t = b.pen(24, 105)
    r = b.pen(34, 81)
    if ch == '⸓':
        return [
            path((-203 - t / 2, 0), (-203 + t / 2, 0), (203 + t / 2, 714), (203 - t / 2, 714)),
            disk(-186, 487, r),
            disk(186, 226, r),
        ]
    return transform([angle(437, 439, t)], xx=-1, y=369) + [disk(-70, 92, r), disk(-70, 646, r)]


def _ancora(ch, b):
    t = b.pen(24, 98)
    head = path(
        (-262, 20),
        (-209, -186, 209, -186, 262, 20),
        (261 - 0.934 * t, 20 + 0.36 * t),
        (
            182 - 0.46 * t,
            -177 + 1.23 * t,
            -182 + 0.46 * t,
            -177 + 1.23 * t,
            -261 + 0.934 * t,
            20 + 0.36 * t,
        ),
    )
    out = [head, rect(-t / 2, -119, t / 2, 482)]
    turn = -pi / 4 if ch == '⸔' else pi * 0.75
    x, y = (-102, 182) if ch == '⸔' else (102, 429)
    return spin(out, turn, x=x, y=y)


def _palm(b):
    # Taper the leaves in pairs before turning the whole spray. The
    # last leaf pair is shorter so the bud projects at the tip.
    d = b.pen(23, 51)
    v = b.pen(19, 42)
    out = [path((-d / 2, 0), (-0.273 * d, 691), (0.273 * d, 691), (d / 2, 0))]
    for i in range(6):
        a = i / 5
        y = 98 + 86 * i
        w = 137 - 68 * a
        h = 146 - 57 * a
        t = v * (1 - 0.21 * a)
        leaf = [
            path(
                (0, y - 0.633 * t),
                (
                    w * 0.39,
                    y + 0.185 * h - 0.767 * t,
                    w * 0.902,
                    y + 0.677 * h - 0.584 * t,
                    w + t * 0.365,
                    y + h - 0.23 * t,
                ),
                (
                    w + t * 0.437,
                    y + h + 0.35 * t,
                    w - t * 0.13,
                    y + h + 0.49 * t,
                    w - t * 0.34,
                    y + h + 0.22 * t,
                ),
                (
                    w * 0.69,
                    y + 0.657 * h + 0.499 * t,
                    w * 0.413,
                    y + 0.293 * h + 0.645 * t,
                    0,
                    y + 0.524 * t,
                ),
            )
        ]
        out += leaf + transform(leaf, xx=-1, y=12)
    return spin(out, -0.548, x=-179, y=11)


def _tilde(ch, b):
    h = b.pen(27, 87)
    r = b.pen(35, 79)
    out = transform([wave(472, 66 + h, h)], y=346)
    if ch == '⸛':
        a = 91 + 0.21 * r
        t = b.pen(23, 56)
        out += [disk(0, 555, a), disk(0, 555, a - t, hole=True)]
    else:
        out.append(disk(0, 534 if ch == '⸞' else 153, r))
    return out


def _hyphen(ch, b):
    if ch == '⸚':
        a = b.pen(28, 66)
        h = b.pen(24, 112)
        return [
            rect(-145, 271 - h / 2, 145, 271 + h / 2),
            rect(-84 - a, 455 - a, -84 + a, 455 + a),
            rect(84 - a, 455 - a, 84 + a, 455 + a),
        ]
    t = b.pen(24, 105)
    centers = [281] if ch == '⹝' else [189, 374]
    return [bar(-136, y - 91, 136, y + 91, t) for y in centers]


def _bracket(ch, b):
    v = b.pen(24, 112)
    h = b.pen(22, 98)
    if ch in '⸠⸡':
        out = [
            path(
                (-116, -234),
                (-116, 760),
                (-116 + v, 760),
                (-116 + v, 287 + h / 2),
                (121, 287 + h / 2),
                (121, 287 - h / 2),
                (-116 + v, 287 - h / 2),
                (-116 + v, -234),
            )
        ]
    elif ch in '⸢⸣⸤⸥':
        out = [
            path(
                (-108, 278),
                (-108, 717),
                (128, 717),
                (128, 717 - h),
                (-108 + v, 717 - h),
                (-108 + v, 278),
            )
        ]
        if ch in '⸤⸥':
            out = transform(out, yy=-1, y=557)
    elif ch in '⸦⸧':
        out = transform([subset(580, 335, h)], y=354)
    else:
        out = []
        for l in (-235, 5):
            out.append(
                path(
                    (l, 310),
                    (l, 503, l + 62, 677, l + 142, 782),
                    (l + 142 + 0.841 * v, 782),
                    (l + 53 + v, 638, l + v, 499, l + v, 310),
                    (l + v, 121, l + 53 + v, -18, l + 142 + 0.841 * v, -162),
                    (l + 142, -162),
                    (l + 62, -57, l, 117, l, 310),
                )
            )
    return transform(out, xx=-1 if ch in '⸡⸣⸥⸧⸩' else 1)


def hook(x, y, w, h, t):
    """Short rightward turn with squared tips, used below the baseline."""
    a, z = y - h / 2, y + h / 2
    r = x + w - t
    return path(
        (x, z),
        (x + 0.61 * w, z, x + w, y + 0.31 * h, x + w, y),
        (x + w, y - 0.31 * h, x + 0.61 * w, a, x, a),
        (x, a + t),
        (mix(x, r, 0.62), a + t, r, mix(y, a + t, 0.61), r, y),
        (r, mix(y, z - t, 0.61), mix(x, r, 0.62), z - t, x, z - t),
    )


def draw(ch, b):
    if ch in '⸏⸐⸑':
        return _paragraphos(ch, b)
    if ch in '⸀⸁⸂⸃⸄⸅⸆⸇⸈⸉⸊⸋⸌⸍⸜⸝':
        out = _annotation(ch, b)
    elif ch == '⸎':
        out = _coronis(b)
    elif ch == '⸒':
        out = [hook(-63, -118, 126, 218, b.pen(19, 74))]
    elif ch in '⸓⸖':
        out = _obelus(ch, b)
    elif ch in '⸔⸕':
        out = _ancora(ch, b)
    elif ch == '⸙':
        out = _palm(b)
    elif ch in '⸛⸞⸟':
        out = _tilde(ch, b)
    elif ch in '⸗⹝⸚':
        out = _hyphen(ch, b)
    elif ch == 'ⸯ':
        out = spin([wave(347, 74 + b.pen(23, 96), b.pen(23, 96))], pi / 2, y=795)
    else:
        out = _bracket(ch, b)
    return b.finish(ch, out, slant=SLANT if ch in '⸚⸨⸩ⸯ⹝' else 0)
