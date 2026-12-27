"""Circular marks on a common axis, from open quadrants to nested targets."""

from math import cos, pi, sin, sqrt

from drawing import oval, path, rect, transform
from geom import Glyph
from pictorial_layout import arc, disk, spin


SIZES = {'◦': 123, '○': 367, '●': 367, '◯': 498, '⚪': 303, '⚫': 303, '⚬': 210, '⬤': 419, '🞄': 151}
WEIGHTS = '🞅🞆🞇🞈🞉'
CHARS = ''.join(SIZES) + WEIGHTS + '◉◌◍◎◐◑◒◓◔◕◖◗◘◙◚◛◜◝◞◟◠◡◴◵◶◷⬬⬭⬮⬯🞊🞋'


def _ring(r, t):
    return [disk(0, 0, r), disk(0, 0, r - t, hole=True)]


def _simple(ch, b):
    if ch in SIZES:
        r = SIZES[ch]
        t = b.pen(25, 82) if ch == '◦' else b.pen(min(22, 0.157 * r), min(118, 0.469 * r))
        out = _ring(r, t) if ch in '◦○◯⚪⚬' else [disk(0, 0, r)]
        return b.finish(ch, 2 * r + 104, out, centre=0.477 * b.cap if ch == '◦' else None)
    if ch == '◌':
        # Leave room to attach marks both above and below the placeholder.
        d = b.pen(28, 53)
        r = 396 - d
        dots = [disk(r * cos(i * pi / 8), r * sin(i * pi / 8), d) for i in range(16)]
        return b.finish(ch, 894, dots)
    if ch in WEIGHTS:
        i = WEIGHTS.index(ch)
        t = b.pen((43, 73, 102, 134, 168)[i], (136, 169, 206, 238, 277)[i])
        out = _ring(367, t)
    else:
        t = b.pen(20, 82)
        out = _ring(367, t)
        if ch == '◎':
            out += _ring(185, t * 0.964)
        elif ch == '🞋':
            out += _ring(218, t * 0.913) + [disk(0, 0, b.pen(73, 89))]
        elif ch == '◍':
            u = 0.433 * t
            step = (367 - t + u) * 0.5
            # The two ends of each rule follow the chord at its own x.
            # Even the outside corners of a thick rule stay in the rim.
            for x in (-step, 0, step):
                l, h = x - u, x + u
                a = sqrt((367 - 0.47 * t) ** 2 - l * l)
                z = sqrt((367 - 0.47 * t) ** 2 - h * h)
                out.append(path((l, a), (h, z), (h, -z), (l, -a)))
        else:
            d = b.pen(99, 154) if ch == '◉' else b.pen(174, 209)
            out.append(disk(0, 0, d))
    return b.finish(ch, 838, out)


def _fractions(ch, b):
    # The white sector and the outer rim have the same polar centre.
    # A single closed counter also avoids seams along radial cuts.
    r = 367
    t = b.pen(22, 109)
    q = r - t
    if ch in '◖◗':
        out = [path((0, r), *arc(0, 0, r, pi / 2, pi, 2))]
        turn = 0 if ch == '◖' else 2
    elif ch in '◐◑◒◓':
        out = [disk(0, 0, r), path((0, -q), *arc(0, 0, q, -pi / 2, pi, 2), hole=True)]
        turn = '◐◒◑◓'.index(ch)
    elif ch in '◔◕':
        n = 3 if ch == '◔' else 1
        out = [disk(0, 0, r), path((0, 0), (0, q), *arc(0, 0, q, pi / 2, n * pi / 2, n), hole=True)]
        turn = 0
    else:
        out = _ring(r, t)
        d = 0.451 * t
        e = r - 0.445 * t
        out.append(path((-e, d), (-d, d), (-d, e), (d, e), (d, -d), (-e, -d)))
        turn = '◴◵◶◷'.index(ch)
    return b.finish(ch, 838, spin(out, turn * pi / 2))


def _arcs(ch, b):
    n = 1 if ch in '◜◝◞◟' else 2
    angle = pi / 2 * n
    r = 367
    q = r - b.pen(22, 118)
    edge = path(
        (r, 0),
        *arc(0, 0, r, 0, angle, n),
        (q * cos(angle), q * sin(angle)),
        *arc(0, 0, q, angle, -angle, n),
    )
    turn = '◝◜◟◞'.index(ch) if n == 1 else 2 * '◠◡'.index(ch)
    return b.finish(ch, 838, spin([edge], turn * pi / 2))


def _inverse(ch, b):
    # Inverse cells have no sidebearings. The white cuts recede as the
    # type darkens. Their enclosing tiles always share the same edges.
    w = round((306 if ch == '◘' else 838) * b.scale + b.space)
    r = round(838 * b.scale + b.space) / 2
    if ch == '◘':
        out = [
            rect(-w / 2, -r, w / 2, r),
            disk(0, 0, r * b.pen(0.242, 0.157) - 0.225 * b.delta, hole=True),
        ]
    else:
        q = r * b.pen(0.902, 0.804)
        p = q - r * b.pen(0.212, 0.116)
        if ch == '◙':
            out = [rect(-r, -r, r, r), disk(0, 0, q, hole=True), disk(0, 0, p)]
        else:
            out = [
                path((-r, 0), (-r, r), (r, r), (r, 0), (q, 0), *arc(0, 0, q, 0, pi, 2)),
                path((p, 0), *arc(0, 0, p, 0, pi, 2)),
            ]
            if ch == '◛':
                out = transform(out, yy=-1)
    return Glyph(ch, w, transform(out, x=w / 2, y=b.y))


def _ellipse(ch, b):
    x, y = (367, 233) if ch in '⬬⬭' else (233, 367)
    t = b.pen(22, 106)
    out = [oval(-x, -y, x, y, 0.5523)]
    if ch in '⬭⬯':
        out.append(oval(-x + t, -y + t, x - t, y - t, 0.5523, hole=True))
    return b.finish(ch, 2 * x + 104, out)


def draw(ch, b):
    if ch in '◐◑◒◓◔◕◖◗◴◵◶◷':
        return _fractions(ch, b)
    if ch in '◘◙◚◛':
        return _inverse(ch, b)
    if ch in '◜◝◞◟◠◡':
        return _arcs(ch, b)
    if ch in '⬬⬭⬮⬯':
        return _ellipse(ch, b)
    return _simple(ch, b)
