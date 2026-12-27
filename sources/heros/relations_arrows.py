"""Arrow heads, harpoons, dashes and the long implications.

A local x axis follows the shaft. Its positive normal is up for horizontal
arrows and right for vertical arrows. This keeps the barb polarity explicit
for the harpoons, including the paired and opposing forms.
"""

from drawing import path, rect, transform
from relations_layout import Frame, circle, negation, plus, rule

_SIMPLE = '↔↚↛↞↟↠↡↢↣↤↥↦↧↨↮⇞⇟⇠⇡⇢⇣⇤⇥⇴⇷⇸⇹⇺⇻⇼⇽⇾⇿⟴⟵⟶⟷⟻⟼⤀⤁⤅⤈⤉⤌⤍⤎⤏⤐⤑⤒⤓⤔⤕⤖⤗⤘⤙⤚⤛⤜⤝⤞⤟⤠⥅⥆⥇⥈⥉'
_HARPOONS = '↼↽↾↿⇀⇁⇂⇃⥊⥋⥌⥍⥎⥏⥐⥑⥒⥓⥔⥕⥖⥗⥘⥙⥚⥛⥜⥝⥞⥟⥠⥡'
_PARALLEL = '⇍⇎⇏⇐⇒⇔⇚⇛⟰⟱⟸⟹⟺⟽⟾⤂⤃⤄⤆⤇⤊⤋'
_PAIRS = '↹⇄⇅⇆⇇⇈⇉⇊⇋⇌⇵⇶⥂⥃⥄⥢⥣⥤⥥⥦⥧⥨⥩⥪⥫⥬⥭⥮⥯'
CHARS = _SIMPLE + _HARPOONS + _PARALLEL + _PAIRS


def orient(cs, vertical, reverse=False):
    k = -1 if reverse else 1
    if vertical:
        return transform(cs, xx=0, xy=1, yx=k, yy=0)
    return transform(cs, xx=k) if reverse else cs


def head(x, t, h, direction=1, barb=0, *, wide=1):
    """Point, flared tips and the short flat across the apex.

    Return the head and the x coordinate where the shaft reaches solid
    ink inside it. Wings on the same side of several arrows can share
    a height while their shafts take independent thicknesses.
    """
    d = 1.415 * h * wide
    p = min(0.775 * d, 0.27 * d + 1.47 * t)
    y = t / 2
    tail = min(0.33 * d, 0.82 * t)
    n = 0.18 * t
    side = [
        (-p, y),
        (-p - 0.37 * (d - p), 0.39 * h, -0.91 * d, 0.70 * h, -d, h),
        (-d + tail, h),
        (-0.63 * d + tail, 0.62 * h, -0.26 * d, 0.29 * h, 0, n),
    ]
    if barb:
        nodes = side + [(0, -y), (-p, -y)]
    else:
        nodes = side + [
            (0, -n),
            (-0.26 * d, -0.29 * h, -0.63 * d + tail, -0.62 * h, -d + tail, -h),
            (-d, -h),
            (-0.91 * d, -0.70 * h, -p - 0.37 * (d - p), -0.39 * h, -p, -y),
        ]
    cs = transform([path(*nodes)], xx=direction, yy=barb or 1, x=x)
    return cs, x - direction * (p - 0.15 * t)


def shaft(l, r, t, h, *, left=0, right=2, dashes=1):
    """A number 2 requests both barbs. A sign requests one barb."""
    cs = []
    if left:
        side, l = head(l, t, h, -1, 0 if left == 2 else left)
        cs += side
    if right:
        side, r = head(r, t, h, 1, 0 if right == 2 else right)
        cs += side
    gap = min((r - l) / dashes * 0.47, 52 + 0.14 * t) if dashes > 1 else 0
    d = (r - l - gap * (dashes - 1)) / dashes
    for i in range(dashes):
        cs.append(rule(l + d / 2 + i * (d + gap), 0, d, t))
    return cs


def _simple(c, master, level):
    vertical = c in '↟↡↥↧↨↾↿⇂⇃⇞⇟⇡⇣⤈⤉⤒⤓⥉⥌⥍⥏⥑⥔⥕⥘⥙⥜⥝⥠⥡'
    reverse = c in '↚↞↡↢↤↧↼↽⇂⇃⇟⇠⇣⇤⇷⇺⇽⟵⟻⤈⤌⤎⤓⤙⤛⤝⤟⥆⥒⥕⥖⥙⥚⥝⥞⥡'
    both = c in '↔↨↮⇹⇼⇿⟷⥈'
    repeat = c in '↞↟↠↡⤀⤁⤅⤐⤖⤗⤘⥉'
    to_bar = c in '↹⇤⇥⤒⤓⥒⥓⥔⥕⥖⥗⥘⥙'
    from_bar = c in '↤↥↦↧↨⟻⟼⤅⤟⤠⥚⥛⥜⥝⥞⥟⥠⥡'
    to_diamond = c in '⤝⤞⤟⤠'
    # U+2910 has a fork at the start of its first dash.
    tail = c in '↢↣⤐⤔⤕⤖⤗⤘'
    tail_only = c in '⤙⤚⤛⤜'
    long = c in '⟵⟶⟷⟻⟼'
    width = (
        547
        if vertical
        else 1678
        if c == '⟷'
        else 1558
        if long
        else 1260
        if c in '⤐⤖⤗⤘'
        else 1220
        if c in '⇿⥈⟴⤀⤁'
        else 1151
        if both or to_diamond or c in '⤔⤕'
        else 1012
    )
    f = Frame(master, level, width)
    t = f.stroke(
        0.58
        if c in '⤘⤕⥇⇴'
        else 0.60
        if c in '⇽⇾⇿'
        else 0.70
        if repeat or to_diamond or tail or both or c in '⇠⇡⇢⇣⤑'
        else 0.84
    )
    a = ((515 if c in '↨⥉' else 455) + 0.27 * (t - 71)) if vertical else f.span / 2
    h = (195 + 0.35 * (t - 71)) * (f.scale if vertical else 1 - 0.17 * f.narrow)
    if both or repeat or to_diamond:
        h *= 0.91
    if c in '⤘⤕':
        h *= 0.91
    if c in '⇞⇟':
        h *= 0.83
        a *= 0.83
        t *= 0.84
    dashes = 2 if c in '⤌⤍' else 3 if c in '⤎⤏⤐' else 4 if c in '⇠⇡⇢⇣' else 1
    cs = []
    l, r = -a, a
    if to_bar:
        cs.append(rule(r - 0.5 * t, 0, t, h * 2))
        r -= 0.82 * t
    if to_diamond:
        b = 0.83 * h
        cs.append(path((r - 2 * b, 0), (r - b, b), (r, 0), (r - b, -b)))
        r -= 2 * b + f.gap(42)
        h *= 0.85
    if c == '⥉':
        radius = 0.98 * h
        cs.extend(circle(l + radius, 0, 2 * radius, 0.76 * t))
        l += 2 * radius - 0.36 * t
    if from_bar:
        cs.append(rule(l + 0.5 * t, 0, t, 2 * h))
        l += 0.82 * t
    if repeat:
        wing, join = head(r, t, h)
        cs += wing
        r -= 1.265 * h
        cs.append(rect(r - 0.53 * t, -t / 2, join, t / 2))
    if tail or tail_only:
        for i in range(2 if c in '⤛⤜' else 1):
            start = l
            notch = start + 0.67 * h
            end = notch + 0.98 * t
            cs.append(
                path((start, h), (start + t, h), (end, 0), (start + t, -h), (start, -h), (notch, 0))
            )
            if i:
                cs.append(rule(notch - 0.56 * h + 0.36 * t, 0, 1.12 * h, t))
            l += h * 1.12
        l = notch + 0.4 * t
    left, right = 2 if both else 0, 0 if tail_only else 2
    if c in _HARPOONS:
        right = -1 if c in '↽↿⇁⇃⥊⥍⥐⥑⥖⥗⥘⥙⥞⥟⥠⥡' else 1
        left = 1 if c in '⥊⥍⥎⥏' else -1 if c in '⥋⥌⥐⥑' else 0
    if c == '⤑':
        # Leave air between all five square dots and the arrowhead.
        wing, end = head(r, t, h)
        cs += wing
        d = min(0.126 * (end - l), max(1.05 * t, 39)) + 0.82 * f.small
        pitch = (end - l - 0.5 * d) / 5
        cs += [rule(l + 0.5 * d + i * pitch, 0, d, d) for i in range(5)]
    elif c in '⇽⇾⇿':
        d = 1.40 * h
        u = 0.62 * t
        tri = [
            path((r, 0), (r - d, h), (r - d, -h)),
            path(
                (r - 1.65 * u, 0), (r - d + u, h - 1.93 * u), (r - d + u, -h + 1.93 * u), hole=True
            ),
        ]
        cs += tri
        if both:
            cs += transform(tri, xx=-1)
            l += d - 0.45 * u
        cs.append(rect(l, -t / 2, r - d + 0.45 * u, t / 2))
    else:
        cs.extend(shaft(l, r, t, h, left=left, right=right, dashes=dashes))
    if c in '↚↛↮':
        cs.append(negation(0, 2 * h, t, lean=-0.49 if reverse else 0.49))
    if c in '⇞⇟⇷⇸⇹⇺⇻⇼⤀⤁⤈⤉⤔⤕⤗⤘':
        n = 2 if c in '⇞⇟⇺⇻⇼⤁⤕⤘' else 1
        x = (l + r) / 2
        if not both:
            x -= 0.48 * h if tail else 0.22 * h
        pitch = t + f.gap(78)
        for i in range(n):
            cs.append(rule(x + (i - (n - 1) / 2) * pitch, 0, t, 2 * h))
    if c in '⇴⟴⥈':
        x = 0 if c == '⥈' else -0.16 * a
        radius = 0.235 * f.span if c == '⟴' else 0.198 * f.span
        cs += circle(x, 0, 2 * radius, 0.76 * t)
        if c == '⟴':
            cs.append(rule(x, 0, 0.85 * t, 2 * radius - 0.63 * t))
    if c in '⥅⥆⥇':
        x = -0.57 * a
        if c == '⥇':
            cs += plus(x, 0, 0.83 * a, 0.83 * a, t, True)
        else:
            cs += plus(x, -h - 0.48 * t, 0.57 * a, 0.57 * a, t * 0.89)
    return f.finish(c, orient(cs, vertical, reverse))


def parallel(l, r, t, h, pitch, n=2, both=False):
    """Two, three or four rules entering a common pointed head.

    Terminate both edges of each rule *inside* the sloping arm so the
    channels are white right up to the join, regardless of grade.
    """
    d = 0.91 * h + 0.69 * t
    p = 1.90 * t
    tip = 0.22 * t
    u = d - 0.83 * t
    wing = [path((r, tip), (r - u, h), (r - d, h), (r - p, 0), (r - d, -h), (r - u, -h), (r, -tip))]
    cs = list(wing)
    if both:
        cs += transform(wing, xx=-1)

    def inset(y):
        return 0.72 * (p + (d - p) * abs(y) / h) + 0.28 * u * max(0, abs(y) - tip) / (h - tip)

    for i in range(n):
        y = (i - (n - 1) / 2) * pitch
        if n % 2 and i == n // 2:
            high = low = p * 0.68
        else:
            high, low = inset(y + t / 2), inset(y - t / 2)
        cs.append(
            path(
                (l + low if both else l, y - t / 2),
                (r - low, y - t / 2),
                (r - high, y + t / 2),
                (l + high if both else l, y + t / 2),
            )
        )
    return cs


def _parallel(c, master, level):
    n = 4 if c in '⟰⟱' else 3 if c in '⇚⇛⤊⤋' else 2
    vertical = c in '⤊⤋⟰⟱'
    both = c in '⇎⇔⟺⤄'
    reverse = c in '⇍⇐⇚⟱⟸⟽⤂⤆⤋'
    long = c in '⟸⟹⟺⟽⟾'
    width = (
        (994 if n == 4 else 915)
        if vertical
        else (1678 if both else 1558)
        if long
        else 1262
        if both
        else 1012
    )
    f = Frame(master, level, width)
    t = f.stroke(0.58 if n > 2 else 0.72)
    h = (
        f.span / 2
        if vertical
        else (312 if n == 2 else 387) * (1 - 0.18 * f.narrow) + 0.33 * (t - 71)
    )
    a = 455 if vertical else f.span / 2
    pitch = min(t + f.gap(115), (h * 1.50 - t) / (n - 1))
    cs = parallel(-a, a, t, h, pitch, n=n, both=both)
    if c in '⇍⇎⇏':
        cs.append(
            negation(0, 1.71 * h, t, x=0 if both else -0.21 * a, lean=-0.42 if reverse else 0.42)
        )
    if c in '⤂⤃⤄':
        cs.append(rule(0 if both else -0.18 * a, 0, t, 1.67 * h))
    if c in '⤆⤇⟽⟾':
        cs.append(rule(-a + t / 2, 0, t, 2 * h))
    return f.finish(c, orient(cs, vertical, reverse))


# Directions and barbs in reading order, left to right or top to bottom.
# A zero direction is a plain horizontal rule.
_ROWS = {
    '↹': ((-1, 2), (1, 2)),
    '⇄': ((1, 2), (-1, 2)),
    '⇅': ((1, 2), (-1, 2)),
    '⇆': ((-1, 2), (1, 2)),
    '⇇': ((-1, 2), (-1, 2)),
    '⇈': ((1, 2), (1, 2)),
    '⇉': ((1, 2), (1, 2)),
    '⇊': ((-1, 2), (-1, 2)),
    '⇋': ((-1, 1), (1, -1)),
    '⇌': ((1, 1), (-1, -1)),
    '⇵': ((-1, 2), (1, 2)),
    '⇶': ((1, 2), (1, 2), (1, 2)),
    '⥂': ((1, 2), (-1, 2)),
    '⥃': ((-1, 2), (1, 2)),
    '⥄': ((1, 2), (-1, 2)),
    '⥢': ((-1, 1), (-1, -1)),
    '⥣': ((1, -1), (1, 1)),
    '⥤': ((1, 1), (1, -1)),
    '⥥': ((-1, -1), (-1, 1)),
    '⥦': ((-1, 1), (1, 1)),
    '⥧': ((-1, -1), (1, -1)),
    '⥨': ((1, 1), (-1, 1)),
    '⥩': ((1, -1), (-1, -1)),
    '⥪': ((-1, 1), (0, 0)),
    '⥫': ((0, 0), (-1, -1)),
    '⥬': ((1, 1), (0, 0)),
    '⥭': ((0, 0), (1, -1)),
    '⥮': ((1, -1), (-1, 1)),
    '⥯': ((-1, -1), (1, 1)),
}


def _pairs(c, master, level):
    rows = _ROWS[c]
    vertical = c in '⇅⇈⇊⇵⥣⥥⥮⥯'
    f = Frame(master, level, (920 if rows[0][1] == 2 else 826) if vertical else 1012)
    t = f.stroke(0.71 if c != '⇶' else 0.62)
    a = 455 if vertical else f.span / 2
    h = (155 if c == '⇶' else 188) + 0.21 * (t - 71)
    if vertical:
        h = f.span * 0.223 if rows[0][1] == 2 else f.span * 0.272
        pitch = f.span - 2 * h
    elif c in '⇋⇌':
        pitch = 218 + 0.48 * (t - 71)
    elif c in '⥢⥤':
        pitch = 294 + 0.48 * (t - 71)
    elif rows[0][1] == 2:
        pitch = 2 * h + f.gap(53)
    else:
        pitch = h + t / 2 + f.gap(82)
    cs = []
    for i, (direction, barb) in enumerate(rows):
        l, r = -a, a
        if (c in '⥂⥃' and i == 1) or (c == '⥄' and i == 0):
            l = 0
        y = ((len(rows) - 1) / 2 - i) * pitch
        if c == '↹':
            cs.append(rule(direction * (a - 0.5 * t), y, t, h * 2))
            r -= 0.82 * t
        row = shaft(l, r, t, h, right=barb)
        cs.extend(transform(row, xx=direction or 1, y=-y if vertical else y))
    return f.finish(c, orient(cs, vertical))


def draw(char, master, level, variant=''):
    if char in _PARALLEL:
        return _parallel(char, master, level)
    if char in _PAIRS:
        return _pairs(char, master, level)
    return _simple(char, master, level)
