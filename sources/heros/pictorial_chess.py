"""Two Staunton sets on one advance, with individual bases and profiles.

Both armies have the same silhouette. The white pieces carry open bowls
and the black pieces use short engraved lines. Thin down the cuts a little
at the darkest end to protect the small shoulders and collars.
"""

from drawing import bar, mix, oval, path, transform
from pictorial_layout import disk, symmetric

CHARS = '♔♕♖♗♘♙♚♛♜♝♞♟'


def _base(r):
    # The first tier is straight up from the baseline. Its convex shoulder
    # returns to a narrower second tier.
    return [(0, 0), (r, 0), (r, 46), (r, 74, r - 16, 89, r - 41, 95), (r - 41, 121), (r - 62, 121)]


def _foot(r, b, black):
    if black:
        gap = b.pen(36, 23)
        return path((-r + 55, 52), (r - 55, 52), (r - 66, 52 + gap), (-r + 66, 52 + gap), hole=True)
    s = b.pen(24, 46)
    x = r - s
    return symmetric((0, s), (x, s), (x - 2, 76, x - 29, 85, x - 54, 85), (0, 85), hole=True)


def _flank(r):
    return _base(r) + [(155, 165, 144, 238, 140, 313), (190, 330), (190, 383), (156, 402)]


def _body(r, b, black):
    if black:
        gap = b.pen(41, 26)
        y = 356 - gap / 2
        return path((-141, y), (141, y), (134, y + gap), (-134, y + gap), hole=True)
    s = b.pen(22, 67)
    x = 140 - s
    u = r - 68 - 1.6 * s
    y = 117 + 0.48 * s
    return symmetric((0, y), (u, y), (x + 24, y + 47, x + 4, 252, x, 330), (0, 330), hole=True)


def _king(b, black):
    d = b.pen(0, 39)
    r = 294 + d
    # The shaft of the cross continues into the middle of the crown.
    v, h = b.pen(16, 49), b.pen(28, 78)
    cap = symmetric(
        *_flank(r),
        (221, 462, 263 + d, 501, 244 + d, 559),
        (230 + d, 601, 194 + d, 627, 146 + d * 0.28, 622),
        (108, 619, 76, 595, v, 555),
        (v, 675 - h / 2),
        (106, 675 - h / 2),
        (106, 675 + h / 2),
        (v, 675 + h / 2),
        (v, 782),
        (0, 782),
    )
    out = [cap, _foot(r, b, black), _body(r, b, black)]
    if black:
        cut = b.pen(41, 25)
        out.append(
            path((-cut / 2, 411), (cut / 2, 411), (cut / 2, 539), (-cut / 2, 539), hole=True)
        )
    else:
        s = b.pen(24, 74)
        x = 246 + d - s
        y = 622 - s
        slot = path(
            (v, 413),
            (143 - 0.50 * s, 413),
            (x - 46, 451, x, 488, x, 531 - 0.44 * s),
            (x, y - 28, 185 + d * 0.21, y, 148 + d * 0.29, y),
            (82 + d * 0.58, y, v, mix(y, 405, 0.46), v, 442),
            hole=True,
        )
        out += [slot] + transform([slot], xx=-1)
    return out


def _queen(b, black):
    r = b.pen(284, 326)
    # Round finials join at the backs of five differently angled prongs.
    # The two deep cuts on each side stop above the inner crown.
    p = b.pressure
    d = b.pen(42, 59)
    edge = 293
    second = 151
    e, f, g = 580, 657, 724
    k = 1.03 * d
    notch = 453 + 46 * p
    a = 12 + 25 * p
    cap = symmetric(
        *_flank(r),
        (edge - 0.57 * d, e - 0.83 * d),
        (edge + 0.21 * d, e - 1.372 * d, edge + k, e - 0.66 * d, edge + k, e),
        (edge + k, e + 0.59 * d, edge + 0.59 * d, e + d, edge, e + d),
        (edge - 1.05 * d, e + d, edge - 1.327 * d, e - 0.29 * d, edge - 0.92 * d, e - 0.47 * d),
        (156 + a, notch - 5),
        (second + 0.59 * d, f - 0.813 * d),
        (second + 1.348 * d, f - 0.292 * d, second + d, f + d, second, f + d),
        (
            second - 0.927 * d,
            f + d,
            second - 1.341 * d,
            f - 0.286 * d,
            second - 0.63 * d,
            f - 0.766 * d,
        ),
        (67 + a * 0.12, notch + 26),
        (a, g - 0.763 * d),
        (d + 0.222 * d, g - 0.437 * d, d, g + d, 0, g + d),
    )
    out = [cap, _foot(r, b, black), _body(r, b, black)]
    if black:
        return out
    t = b.pen(26, 56)
    out.append(
        symmetric(
            (0, 389),
            (148 - 0.51 * t, 389),
            (112 - 0.23 * t, 438),
            (52, 446, 34, 452, 0, 452),
            hole=True,
        )
    )
    radius = b.pen(23, 16)
    for cx, cy in ((-edge, e), (-second, f), (0, g), (second, f), (edge, e)):
        out.append(disk(cx, cy, radius, hole=True))
    return out


def _rook(b, black):
    x = b.pen(159, 216)
    r = b.pen(288, 326)
    a = b.pen(252, 289)
    w = b.pen(38, 57)
    u = b.pen(153, 139)
    top = 699
    profile = symmetric(
        *_base(r),
        (x + 18, 158),
        (x, 425),
        (a, 475),
        (a, top),
        (u, top),
        (u, 610),
        (w, 610),
        (w, top),
        (0, top),
    )
    out = [profile, _foot(r, b, black)]
    if black:
        gap = b.pen(39, 23)
        out.append(
            symmetric((0, 491), (a - 47, 491), (a - 47, 491 + gap), (0, 491 + gap), hole=True)
        )
        out.append(
            symmetric((0, 141), (x - 19, 141), (x - 35, 141 + gap), (0, 141 + gap), hole=True)
        )
    else:
        s = b.pen(27, 79)
        y = 112 + 0.523 * s
        out.append(symmetric((0, y), (x + 15 - s, y), (x - s, 432), (0, 432), hole=True))
        out.append(
            symmetric(
                (0, 467 + 0.23 * s),
                (a - s, 504),
                (a - s, 610 - 0.639 * s),
                (0, 610 - 0.639 * s),
                hole=True,
            )
        )
    return out


def _bishop(b, black):
    r = b.pen(270, 307)
    neck = b.pen(80, 125)
    w = b.pen(179, 222)
    d = b.pen(38, 55)
    profile = symmetric(
        *_base(r),
        (neck + 15, 165, neck, 210, neck, 257),
        (146, 275),
        (146, 308),
        (114, 328),
        (w - 15, 367, w, 412, w, 466),
        (w, 542, w - 24, 579, 0.566 * w, 628),
        (0.306 * w, 667, 0.205 * w, 673, 0.455 * d, 701),
        (1.454 * d, 710, 1.23 * d, 779, 0, 779),
    )
    out = [profile, _foot(r, b, black)]
    if black:
        gap = b.pen(42, 27)
        out += [path((-104, 277), (104, 277), (92, 277 + gap), (-92, 277 + gap), hole=True)]
        cut = bar(-29, 437, 104, 563, b.pen(53, 34))
        cut.reverse()
        out.append(cut)
    else:
        s = b.pen(23, 67)
        x = w - s
        c = neck - 0.776 * s
        out.append(
            symmetric(
                (0, 124 + 0.39 * s),
                (r - 89 - 1.46 * s, 124 + 0.39 * s),
                (c + 26, 170, c, 208, c, 265),
                (0, 265),
                hole=True,
            )
        )
        out.append(
            symmetric(
                (0, 313 + 0.355 * s),
                (67 - 0.35 * s, 313 + 0.355 * s),
                (x - 20, 375, x, 421, x, 466),
                (x, 540, x - 45, 576, 0, 667 - 0.71 * s),
                hole=True,
            )
        )
        out.append(bar(-30, 441, 121, 591, b.pen(24, 57)))
    return out


def _pawn(b, black):
    r = b.pen(242, 282)
    head = b.pen(112, 146)
    y = 490
    neck = 0.398 * head
    x = r - 74
    profile = symmetric(
        *_base(r),
        (x, 214, x - 29, 247, neck, 294),
        (98, 303),
        (98, 348),
        (neck, y - 0.915 * head),
        (head * 0.769, y - 0.762 * head, head, y - 0.455 * head, head, y),
        (head, y + 0.556 * head, 0.556 * head, y + head, 0, y + head),
    )
    out = [profile, _foot(r, b, black)]
    if black:
        h = b.pen(29, 22)
        out += [path((-57, 315), (57, 315), (52, 315 + h), (-52, 315 + h), hole=True)]
    else:
        t = b.pen(25, 70)
        x = x - t
        u = 128 + 0.329 * t
        out += [
            symmetric((0, u), (x, u), (x, u + 49, x - 22, 235, 0, 268), hole=True),
            disk(0, y, head - t, hole=True),
        ]
    return out


def draw(ch, b):
    i = CHARS.index(ch)
    pieces = (_king, _queen, _rook, _bishop, _knight, _pawn)
    return b.finish(ch, 962, pieces[i % 6](b, i >= 6), standing=True)


def _knight(b, black):
    # The jaw rises above a long concave throat. Keep the two ears and
    # the small eye clear of the return along the mane.
    d = b.pen(0, 39)
    r = 298 + d
    u = r - 62
    m = 307 + d
    body = path(
        (-r, 0),
        (r, 0),
        (r, 46),
        (r, 74, r - 16, 89, r - 41, 95),
        (r - 41, 121),
        (u, 121),
        (u, 439, 145 + d, 607, 0, 668),
        (-8, 714, -36, 751, -81, 774),
        (-73, 733, -74, 709, -80, 684),
        (-102, 719, -139, 735, -168, 742),
        (-150, 686, -158, 668, -170, 639),
        (-225, 623, -244, 599, -247, 545),
        (-m, 405),
        (-m - 12, 381, -m - 5, 367, -m + 6, 357),
        (-249, 310),
        (-220, 291, -198, 304, -173, 327),
        (-117 - 0.5 * d, 378),
        (-96 - 0.6 * d, 385, -68 - 0.9 * d, 391, -46 - d, 411),
        (-65 - d, 356, -195 - d, 242, -u + 64, 121),
        (-r + 41, 121),
        (-r + 41, 95),
        (-r + 16, 89, -r, 74, -r, 46),
    )
    out = [body, _foot(r, b, black)]
    if not black:
        t = b.pen(25, 63)
        a = u - t
        left = -m + t
        right = -34 - d + t
        out.append(
            path(
                (-a + 61, 115 + 0.48 * t),
                (a, 115 + 0.48 * t),
                (a, 416, 128 + d - t, 600 - t, -65, 667 - 0.94 * t),
                (-159, 630 - t * 0.79, -209, 594 - t, -247 + t, 542),
                (left, 393),
                (-221, 308 + t),
                (-130 + 0.264 * t, 381 + t),
                (-51 + t, 389 + t, right - 3, 420 + t, right, 441 + t),
                (right + 37, 383, right, 337, -51 - d, 290),
                (-107 - d, 239, -a + 66, 174, -a + 61, 115 + 0.48 * t),
                hole=True,
            )
        )
    # A softly tapered white engraving in black, a dark brush stroke in
    # white. The face remains legible even with the thinnest eye.
    swish = b.pen(32, 23) if black else b.pen(18, 33)
    x = u - (49 if black else b.pen(77, 127))
    out.append(
        path(
            (x, 174),
            (x, 387, x - 46, 493, 9, 546),
            (x - 68 - swish, 468, x - swish, 374, x - swish, 174),
            hole=black,
        )
    )
    out.append(
        path(
            (-170, 518),
            (-162, 544, -115, 554, -90, 547),
            (-104, 517, -143, 507, -170, 518),
            hole=black,
        )
    )
    out.append(oval(-229, 404, -201, 438, 0.576, hole=black))
    return out
