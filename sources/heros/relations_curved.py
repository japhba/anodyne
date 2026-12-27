"""Wave shafts, hooked arrows, elbows and arrows on arcs."""

from math import asin, atan2, ceil, cos, hypot, pi, sin, tan

from drawing import bounds, path, transform
from relations_layout import Frame, circle, plus, rule
from relations_arrows import head, orient, shaft

_WAVE = '↜↝↭⇜⇝⟿⤳'
_ELBOW = '↰↱↲↳↴↵⤴⤵⤶⤷'
_ARCS = '↶↷↺↻⟲⟳⤸⤹⤺⤻⤼⤽⤾⤿⥀⥁'
_HOOK = '↩↪↫↬⥼⥽⥾⥿'
CHARS = _WAVE + _ELBOW + _ARCS + _HOOK + '↯'


def _centre(cs):
    l, b, r, top = bounds(cs)
    return transform(cs, x=-(l + r) / 2, y=-(b + top) / 2)


def _hook(c, master, level):
    fish = c in '⥼⥽⥾⥿'
    loop = c in '↫↬'
    up = c in '⥾⥿'
    width = (723 if up else 891) if fish else 1098 if loop else 1046
    f = Frame(master, level, width)
    t = f.stroke(0.70 if loop else 0.82)
    a = 394 if up else f.span / 2
    r = min(0.32 * a, 128 + 0.27 * (t - 71)) * (f.scale if up else 1)
    x = -a + r + t / 2
    outer, inner = r + t / 2, r - t / 2
    if fish:
        cs = [rule((x + a) / 2, 0, a - x, t)]
    else:
        cs = shaft(x, a, t, 190 + 0.29 * (t - 71))
    left = x + (0.318 if loop else 0.41) * a
    if loop:
        # Keep the inner radius positive on the narrow, heavy turn.
        # The descending side continues past the shaft at a right angle.
        top, low = 2 * r + t / 2, 2 * r - t / 2
        outer_x, inner_x = left + t / 2, left - t / 2
        cs.append(
            path(
                (x + 0.4 * t, -t / 2),
                (x, -t / 2),
                (x - 1.333 * outer, -t / 2, x - 1.333 * outer, top, x, top),
                (x + 0.658 * (outer_x - x), top, outer_x, 0.643 * top, outer_x, 0),
                (outer_x, -171),
                (inner_x, -171),
                (inner_x, 0),
                (inner_x, 0.647 * low, x + 0.68 * (inner_x - x), low, x, low),
                (x - 1.333 * inner, low, x - 1.333 * inner, t / 2, x, t / 2),
                (x + 0.4 * t, t / 2),
            )
        )
    else:
        cs.append(
            path(
                (x + 0.4 * t, -t / 2),
                (x, -t / 2),
                (x - 1.333 * outer, -t / 2, x - 1.333 * outer, 2 * r + t / 2, x, 2 * r + t / 2),
                (left, 2 * r + t / 2),
                (left, 2 * r - t / 2),
                (x, 2 * r - t / 2),
                (x - 1.333 * inner, 2 * r - t / 2, x - 1.333 * inner, t / 2, x, t / 2),
                (x + 0.4 * t, t / 2),
            )
        )
    if fish:
        cs.append(transform(cs[-1:], yy=-1)[0])
    return f.finish(c, orient(cs, up, c in '↩↫⥽⥾'))


def _elbow(c, master, level):
    curved = c in '⤴⤵⤶⤷'
    swap = c in '↴⤴⤵'
    f = Frame(master, level, 865 if swap else 897 if curved else 729)
    t = f.stroke(0.82)
    h = (179 + 0.31 * (t - 71)) * (1 - 0.18 * f.narrow)
    w = 635 if swap else f.span
    z = f.span if swap else 697 if curved else 622 if c == '↵' else 901
    x = -w / 2 + t / 2
    b = -0.5 * z + h
    cs, end = head(w / 2, t, h)
    if curved:
        r = 112 + 0.34 * t
        cs.append(
            path(
                (x - t / 2, z / 2),
                (x - t / 2, b + r),
                (x - t / 2, b + r * 0.25, x + r * 0.25, b - t / 2, x + r, b - t / 2),
                (end, b - t / 2),
                (end, b + t / 2),
                (x + r, b + t / 2),
                (x + r * 0.5, b + t / 2, x + t / 2, b + r * 0.5, x + t / 2, b + r),
                (x + t / 2, z / 2),
            )
        )
    else:
        cs.append(
            path(
                (x - t / 2, z / 2),
                (x - t / 2, b - t / 2),
                (end, b - t / 2),
                (end, b + t / 2),
                (x + t / 2, b + t / 2),
                (x + t / 2, z / 2),
            )
        )
    cs = transform(cs[:-1], y=b) + cs[-1:]
    if swap:
        cs = transform(cs, xx=0, xy=-1, yx=1 if c == '⤴' else -1, yy=0)
    else:
        cs = transform(cs, xx=-1 if c in '↰↲↵⤶' else 1, yy=-1 if c in '↰↱' else 1)
    return f.finish(c, cs)


def _wiggle(l, r, t, amplitude):
    """The middle rise and two low turns have horizontal tangents."""
    d = r - l

    def side(x, a, y):
        return [
            (x + 0.084 * a, y, x + 0.097 * a, y - amplitude, x + 0.203 * a, y - amplitude),
            (
                x + 0.337 * a,
                y - amplitude,
                x + 0.359 * a,
                y + amplitude,
                x + 0.50 * a,
                y + amplitude,
            ),
            (
                x + 0.641 * a,
                y + amplitude,
                x + 0.663 * a,
                y - amplitude,
                x + 0.797 * a,
                y - amplitude,
            ),
            (x + 0.903 * a, y - amplitude, x + 0.916 * a, y, x + a, y),
        ]

    return path((l, t / 2), *side(l, d, t / 2), (r, -t / 2), *side(r, -d, -t / 2))


def _wave(c, master, level):
    long = c == '⟿'
    both = c == '↭'
    angular = c in '⇜⇝⟿'
    f = Frame(master, level, 1679 if long else 1221 if both else 1106 if angular else 1012)
    a = f.span / 2
    t = f.stroke(0.63)
    h = (185 + 0.29 * (t - 71)) * (1 - 0.11 * f.narrow)
    cs, r = head(a, t, h)
    l = -a
    if both:
        left, l = head(l, t, h, -1)
        cs += left
    if angular:
        n = 5 if long else 3
        # The entry and exit each climb half the height of a full
        # diagonal. Give them half a step so all peaks have the same angle.
        step = (r - l) / (n * 2 + 1)

        def edge(s):
            return (
                [(l, s * t / 2), (l + 0.625 * step, s * t / 2)]
                + [
                    (l + (i + 1.125) * step, (-1 if i % 2 else 1) * 0.43 * h + s * t * 0.60)
                    for i in range(n * 2 - 1)
                ]
                + [(r - 1.375 * step, s * t / 2), (r, s * t / 2)]
            )

        cs.append(path(*edge(1), *reversed(edge(-1))))
    elif c == '⤳':
        # A rounded crest leading into a level run. Cut the free end
        # across its slope and carry both edges over horizontal tangents.
        x = -0.558 * a
        y = 0.775 * h
        cs.append(
            path(
                (l + 0.637 * t, -0.385 * t),
                (
                    l + 0.637 * t + 0.137 * a,
                    0.504 * y - 0.385 * t,
                    x - 0.118 * a,
                    y - 0.5 * t,
                    x,
                    y - 0.5 * t,
                ),
                (x + 0.213 * a, y - 0.5 * t, -0.12 * a, -0.5 * t, 0.1 * a, -0.5 * t),
                (r, -0.5 * t),
                (r, 0.5 * t),
                (0.1 * a, 0.5 * t),
                (-0.12 * a, 0.5 * t, x + 0.249 * a, y + 0.5 * t, x, y + 0.5 * t),
                (x - 0.163 * a, y + 0.5 * t, l + 0.137 * a, 0.504 * y + 0.385 * t, l, 0.385 * t),
            )
        )
    elif both:
        cs.append(_wiggle(l, r, t, 0.45 * h))
    else:
        # Tilt both head and last part of the wave in the direction
        # of the last rising stroke.
        a0 = 0.57
        u, v = cos(a0), sin(a0)
        wing, end = head(0, t, h)
        cs = transform(wing, xx=u, xy=-v, yx=v, yy=u, x=a - 0.22 * h, y=0.85 * h)
        x, y = a - 0.22 * h + u * end, 0.85 * h + v * end
        dx, dy = -v * t / 2, u * t / 2
        d = (x - l) / 4

        def side(s):
            return [
                (l + s * dx, s * dy),
                (
                    l + 0.68 * d + s * dx,
                    0.57 * h + s * dy,
                    l + 0.77 * d,
                    0.76 * h + s * t / 2,
                    l + 1.35 * d,
                    0.76 * h + s * t / 2,
                ),
                (
                    l + 2.03 * d,
                    0.76 * h + s * t / 2,
                    x - 1.65 * d,
                    -0.31 * h + s * t / 2,
                    x - 1.01 * d,
                    -0.31 * h + s * t / 2,
                ),
                (
                    x - 0.72 * d,
                    -0.31 * h + s * t / 2,
                    x - 0.48 * d + s * dx,
                    y - 0.31 * d + s * dy,
                    x + s * dx,
                    y + s * dy,
                ),
            ]

        top, bottom = side(1), side(-1)
        ns = [bottom[-1][-2:]]
        for j in (3, 2, 1):
            ns.append(bottom[j][2:4] + bottom[j][:2] + bottom[j - 1][-2:])
        cs.append(path(*top, *ns))
        cs = _centre(cs)
    return f.finish(c, transform(cs, xx=-1) if c in '↜⇜' else cs)


def _arc(r, t, start, end, size):
    """Two concentric cubic arcs ending in a head tangent to the shaft."""
    start, end = (a * pi / 180 for a in (start, end))
    direction = 1 if end > start else -1
    n = ceil(abs(end - start) / (pi / 2))

    def curve(radius, x, y):
        step = (y - x) / n
        k = 4 / 3 * tan(step / 4)
        ns = [(radius * cos(x), radius * sin(x))]
        for i in range(n):
            p, q = x + i * step, x + (i + 1) * step
            ns.append(
                (
                    radius * (cos(p) - k * sin(p)),
                    radius * (sin(p) + k * cos(p)),
                    radius * (cos(q) + k * sin(q)),
                    radius * (sin(q) - k * cos(q)),
                    radius * cos(q),
                    radius * sin(q),
                )
            )
        return ns

    cs = [path(*curve(r + t / 2, start, end), *curve(r - t / 2, end, start))]
    wing, join = head(0, t, size)
    u, v = -direction * sin(end), direction * cos(end)
    cs.extend(
        transform(
            wing, xx=u, xy=-v, yx=v, yy=u, x=r * cos(end) - u * join, y=r * sin(end) - v * join
        )
    )
    return cs


def _circular(c, master, level):
    width = (
        1257
        if c in '↶↷'
        else 1187
        if c in '↺↻'
        else 1289
        if c in '⟲⟳'
        else 794
        if c in '⤸⤹'
        else 1329
        if c in '⤺⤻⤼⤽'
        else 1093
        if c in '⤾⤿'
        else 1129
    )
    f = Frame(master, level, width)
    w = f.span
    t = f.stroke(0.78)
    h = min(0.218 * w, 177 + 0.29 * (t - 71))
    if c in '↶↷':
        cs = _arc(0.39 * w, t, 0, 162, h)
    elif c in '↺↻':
        cs = _arc(0.345 * w, t, 133, 393, h)
    elif c in '⟲⟳':
        cs = _arc(0.328 * w, t, 224, 514, h)
    elif c in '⤸⤹':
        cs = _arc(0.66 * w, t, 66, -51, h)
    elif c in '⤺⤻⤼⤽':
        cs = _arc(0.43 * w, t, 17, 144, h)
        if c == '⤼':
            cs.append(rule(0, 0.151 * w, 0.22 * w, t * 0.86))
        if c == '⤽':
            cs.extend(plus(0, 0.142 * w, 0.203 * w, 0.203 * w, t * 0.86))
    elif c in '⤾⤿':
        cs = _arc(0.4 * w, t, 38, -94, h)
    else:
        r = w * 0.376
        cs = circle(0, 0, 2 * r + t, t)
        wing, _ = head(-0.22 * r, t, h, -1)
        cs += transform(wing, y=r)
    cs = _centre(cs)
    return f.finish(c, transform(cs, xx=-1 if c in '↷↻⟳⤹⤻⤼⤿⥁' else 1, yy=-1 if c == '⤻' else 1))


def _zigzag(master, level):
    f = Frame(master, level, 619)
    t = f.stroke(0.76)
    a = 0.5 * f.span
    x, y = -0.04 * a, -459
    # The long sides are parallel. Derive their angle from the width so
    # the head remains tangent to the last leg as the sign narrows.
    alpha = atan2(a - x, 174 - y) - asin(0.5 * t / hypot(a - x, 174 - y))
    u, v = sin(alpha), cos(alpha)
    wing, join = head(0, t, 0.68 * a)
    cs = transform(wing, xx=-u, xy=v, yx=-v, yy=-u, x=x, y=y)
    # The middle stroke fits between the two outside corners. Intersect
    # its parallel edges with the inside edges of the long strokes.
    theta = atan2(212, 2 * a) - asin(t / hypot(2 * a, 212))
    inset = t * tan(0.25 * pi + 0.5 * (alpha + theta))
    dx, dy = t * v + inset * u, -t * u + inset * v
    p = -a + 494 * u / v
    q, s = x - u * join, y - v * join
    cs.append(
        path(
            (p, 456),
            (-a, -38),
            (a - dx, 174 - dy),
            (q - 0.5 * t * v, s + 0.5 * t * u),
            (q + 0.5 * t * v, s - 0.5 * t * u),
            (a, 174),
            (-a + dx, -38 + dy),
            (p + t / v, 456),
        )
    )
    return f.finish('↯', cs)


def draw(char, master, level, variant=''):
    if char in _WAVE:
        return _wave(char, master, level)
    if char in _HOOK:
        return _hook(char, master, level)
    if char in _ELBOW:
        return _elbow(char, master, level)
    if char in _ARCS:
        return _circular(char, master, level)
    return _zigzag(master, level)
