"""White arrows, diagonals and arrows used with an additional relation."""

from math import sqrt

from drawing import bounds, path, rect, transform
from relations_layout import Frame, angle, rule, subset, wave
from relations_arrows import parallel, shaft

_WHITE = '⇦⇧⇨⇩⇪⇫⇬⇭⇮⇯⇰⇳'
_DIAGONAL = '↖↗↘↙↸⇖⇗⇘⇙⇱⇲⤡⤢⤣⤤⤥⤦'
_CROSSED = '⤧⤨⤩⤪⤫⤬⤭⤮⤯⤰⤱⤲'
_RELATIONS = '⥰⥱⥲⥳⥴⥵⥶⥷⥸⥹⥺⥻'
CHARS = _WHITE + _DIAGONAL + _CROSSED + _RELATIONS
_K = sqrt(0.5)


def _white(c, master, level):
    horizontal = c in '⇦⇨⇰'
    doubled = c in '⇮⇯'
    pedestal = c in '⇫⇬⇭⇯⇰'
    opposite = c == '⇳'
    f = Frame(master, level, (926 if pedestal else 839) if horizontal else 710)
    t = 0.79 * f.stroke(0.59)
    a = 304 + 0.32 * (t - 49) if horizontal else f.span / 2
    b = (
        f.span / 2
        if horizontal
        else 473
        if doubled
        else 445
        if opposite
        else 412
        if pedestal or c == '⇪'
        else 369
    )
    s = 0.45 * a + 0.24 * (t - 49)
    q = a - 2.414 * t
    gap = (86 + 0.89 * t) if doubled else 0
    z = b - a - gap
    foot = -b + (203 if c == '⇪' else 0)

    def half(u, v, inset):
        # Trace from the point along the right side down to the centre
        # of the foot. A second chevron shares the shoulder.
        side = [(0, b - 1.414 * inset)]
        if doubled and not inset:
            side.extend([(a, z + gap), (a - gap, z + gap)])
        if doubled and inset:
            side[0] = (0, b - gap - 1.414 * inset)
        side.extend([(u, z + inset), (v, z + inset)])
        if opposite:
            side.extend([(v, -z - inset), (u, -z - inset), (0, -b + 1.414 * inset)])
        elif pedestal:
            y = foot + 174 - inset
            side.extend([(v, y), (a * 0.94 - inset, y), (a * 0.94 - inset, foot + inset)])
        else:
            side.append((v, foot + inset))
        return side

    cs = []
    for u, v, ins in ((a, s, 0), (q, s - t, t)):
        side = half(u, v, ins)
        rest = side[1:-1] if opposite else side[1:]
        cs.append(path(*side, *((-x, y) for x, y in reversed(rest)), hole=bool(ins)))
    if doubled:
        y = z + gap + t
        k = b - gap - y
        cs.append(
            path((-q, y), (0, b - 1.414 * t), (q, y), (k, y), (0, b - gap), (-k, y), hole=True)
        )
    if c == '⇪':
        cs += [
            rect(-s, -b, s, -b + 151),
            path(
                (-s + t, -b + t),
                (s - t, -b + t),
                (s - t, -b + 151 - t),
                (-s + t, -b + 151 - t),
                hole=True,
            ),
        ]
    if c == '⇬':
        cs.append(rule(0, b - 0.65 * a, 1.30 * a - 1.23 * t, t))
    if c == '⇭':
        cs.append(rect(-0.49 * t, -b + 0.45 * t, 0.49 * t, b - 0.54 * t))
    if horizontal:
        cs = transform(cs, xx=0, xy=-1 if c == '⇦' else 1, yx=1, yy=0)
    elif c == '⇩':
        cs = transform(cs, yy=-1)
    return f.finish(c, cs)


def _rotate(cs, x=1, y=1):
    return transform(cs, xx=x * _K, xy=-x * _K, yx=y * _K, yy=y * _K)


def _diagonal(c, master, level):
    hooked = c in '⤣⤤⤥⤦'
    both = c in '⤡⤢'
    double = c in '⇖⇗⇘⇙'
    corner = c in '↸⇱⇲'
    reverse = c in '↖↙↸⇖⇙⇱⤡⤣⤦'
    below = c in '↘↙⇘⇙⇲⤥⤦'
    width = 961 if corner else 846 if hooked else 882
    f = Frame(master, level, width)
    t = f.stroke(0.78)
    h = 0.217 * f.span
    a = (0.52 if corner or hooked else 0.576 if double else 0.637) * f.span
    if double:
        cs = parallel(-a, a, t, 1.57 * h, 0.27 * f.span)
    elif hooked:
        r = 132 * f.scale
        cs = shaft(-a + r, a, t, h)
        u = r - t / 2
        v = r + t / 2
        x = -a + r
        cs.append(
            path(
                (x + 0.4 * t, t / 2),
                (x, t / 2),
                (x - 1.34 * u, t / 2, x - 1.34 * u, 2 * r - t / 2, x, 2 * r - t / 2),
                (x + r, 2 * r - t / 2),
                (x + r, 2 * r + t / 2),
                (x, 2 * r + t / 2),
                (x - 1.34 * v, 2 * r + t / 2, x - 1.34 * v, -t / 2, x, -t / 2),
                (x + 0.4 * t, -t / 2),
            )
        )
        # In the north-east drawing the free hook ends below the shaft.
        # Reflect that orientation with the full arrow for the other three.
        cs = transform(cs, yy=-1)
    else:
        cs = shaft(-a, a, t, h, left=2 if both else 0)
    cs = _rotate(cs)
    if corner:
        v = f.span / 2
        cs = transform(cs, x=0 if c == '↸' else -0.084 * f.span, y=-0.086 * f.span)
        cs.append(rule(0.077 * v, v - t / 2, 1.846 * v, t))
        if c != '↸':
            cs.append(rule(v - t / 2, 0, t, 2 * v))
    l, b, r, y = bounds(cs)
    cs = transform(cs, x=-(l + r) / 2, y=-(b + y) / 2)
    return f.finish(c, transform(cs, xx=-1 if reverse else 1, yy=-1 if below else 1))


def _crossed(c, master, level):
    """The interrupted shaft leaves a separate gap on each side.

    Work along the local diagonal so that the clearance is measured
    normal to the uninterrupted stroke in every master.
    """
    f = Frame(master, level, 880)
    a = 0.635 * f.span
    t = f.stroke(0.73)
    h = 0.197 * f.span
    g = t / 2 + f.gap(50)
    # First draw the rising diagonal, then the falling one.
    cs = []
    for sign, lost, left, right in (
        (1, c in '⤬⤭⤯⤲', c in '⤩⤪', c in '⤧⤨⤭⤮⤯⤱⤲'),
        (-1, c in '⤫⤮⤰⤱', c in '⤧⤪⤱⤲', c in '⤨⤩⤭⤮⤰'),
    ):
        d1, d2 = 2 if left else 0, 2 if right else 0
        if lost:
            half = shaft(-a, -g, t, h, left=d1, right=0)
            half += shaft(g, a, t, h, right=d2)
        else:
            half = shaft(-a, a, t, h, left=d1, right=d2)
        cs += _rotate(half, y=sign)
    return f.finish(c, cs)


def _relations(c, master, level):
    small = c in '⥶⥸'
    included = c in '⥹⥻'
    through = c in '⥷⥺'
    width = 572 if small else 679 if included else 1112 if through else 1012
    f = Frame(master, level, width)
    t = f.stroke(0.69)
    w = f.span
    h = 0.24 * w if small or included else 194 + 0.25 * (t - 71)
    a = w / 2
    if c == '⥰':
        cs = [subset(w * 0.87, 349 + 0.48 * t, t)]
        return f.finish(c, transform(cs, xx=-1))
    cs = shaft(-a, a, t, h)
    if c in '⥶⥷⥸⥹⥺⥻':
        d = w if not through else 0.5 * w
        set_form = c in '⥹⥺⥻'
        symbol = subset(d, 456, t) if set_form else angle(d, 435, t)
        if c in '⥸⥻':
            symbol = transform([symbol], xx=-1)[0]
        if through:
            cs = transform(cs, xx=-1)
            cs += transform([symbol], x=0.258 * w)
        else:
            y = 228 if set_form else 217.5
            z = f.gap(68) / 2
            cs = transform(cs, xx=-1 if c in '⥶⥻' else 1, y=-y - z)
            cs += transform([symbol], y=h + z)
    else:
        cs = annotated(c, f, cs, t)
    return f.finish(c, cs)


def annotated(c, f, cs, t):
    """Distinguish a mirrored arrow from a reversed tilde on the same arrow."""
    left = c in '⥳⭀⭁⭂⭉⭊⭋'
    if left:
        cs = transform(cs, xx=-1)
    w = f.span
    d = 0.352 * w
    x = (0.16 if left else -0.16) * w
    step = t + f.gap(57)
    first = 0.5 * t + f.gap(76)
    if c in '⥱⭀':
        return cs + [rule(x, first + 0.5 * t + i * step, d, t) for i in range(2)]
    height = 0.84 * t + 57
    phase = -1 if c in '⭁⭂⭇⭈⭋⭌' else 1
    for i in range(2 if c in '⥵⭂⭈⭊' else 1):
        y = first + height / 2 + i * (height + f.gap(42))
        cs += transform([wave(d, height, t * 0.84)], xx=phase, x=x, y=y if c in '⥲⭁⭇⭉' else -y)
    return cs


def draw(char, master, level, variant=''):
    if char in _WHITE:
        return _white(char, master, level)
    if char in _DIAGONAL:
        return _diagonal(char, master, level)
    if char in _CROSSED:
        return _crossed(char, master, level)
    return _relations(char, master, level)
