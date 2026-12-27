"""Stacked comparisons, equalities and subset relations.

Rows are listed from the top. Each gets a real vertical extent. An angle
and a parallel sloping underbar are fitted together in one row. A slash
through just the last part is fitted after the white gap above that part.
"""

from drawing import bar, bounds, path, rect, ring, transform
from relations_layout import Frame, angle, circle, dot, negation, plus, rule, star, subset, wave


# Mirrored pairs share a drawing, except for any negation or question mark.
_PAIRS = {
    '<>': 'less',
    '≮≯': 'less',
    '≤≥': 'less rule',
    '≰≱': 'less rule',
    '≦≧': 'less rule rule',
    '≨≩': 'less rule rule',
    '≲≳': 'less wave',
    '≴≵': 'less wave',
    '≶≷': 'less greater',
    '≸≹': 'crossed-less crossed-greater',
    '≺≻': 'precedes',
    '⊀⊁': 'precedes',
    '≼≽': 'sloped-precedes',
    '≾≿': 'precedes wave',
    '⊂⊃': 'set',
    '⊄⊅': 'set',
    '⊆⊇': 'set rule',
    '⊈⊉': 'set rule',
    '⊊⊋': 'set rule',
    '⊏⊐': 'square',
    '⊑⊒': 'square rule',
    '⊲⊳': 'normal',
    '⊴⊵': 'normal rule',
    '⋖⋗': 'less-dot',
    '⋚⋛': 'less rule greater',
    '⋜⋝': 'rule less',
    '⋞⋟': 'over-precedes',
    '⋠⋡': 'sloped-precedes',
    '⋢⋣': 'square rule',
    '⋤⋥': 'square rule',
    '⋦⋧': 'less wave',
    '⋨⋩': 'precedes wave',
    '⋪⋫': 'normal',
    '⋬⋭': 'normal rule',
    '⩹⩺': 'less-ring',
    '⩻⩼': 'less-question',
    '⩽⩾': 'sloped',
    '⩿⪀': 'sloped-dot',
    '⪁⪂': 'sloped-dot-left',
    '⪃⪄': 'dot-right sloped',
    '⪅⪆': 'less wave wave',
    '⪇⪈': 'less rule',
    '⪉⪊': 'less wave wave',
    '⪋⪌': 'less rule rule greater',
    '⪍⪎': 'less wave rule',
    '⪏⪐': 'less wave greater',
    '⪑⪒': 'less greater rule rule',
    '⪓⪔': 'sloped sloped-greater',
    '⪕⪖': 'over',
    '⪗⪘': 'over-dot',
    '⪙⪚': 'rule rule less',
    '⪛⪜': 'double-over',
    '⪝⪞': 'wave less',
    '⪟⪠': 'wave less rule rule',
    '⪦⪧': 'closed',
    '⪨⪩': 'sloped-closed',
    '⪪⪫': 'smaller',
    '⪬⪭': 'smaller rule',
    '⪯⪰': 'precedes rule',
    '⪱⪲': 'precedes rule',
    '⪳⪴': 'precedes rule rule',
    '⪵⪶': 'precedes rule rule',
    '⪷⪸': 'precedes wave wave',
    '⪹⪺': 'precedes wave wave',
    '⪽⪾': 'set-dot',
    '⪿⫀': 'set little-plus',
    '⫁⫂': 'set little-times',
    '⫃⫄': 'dot set rule',
    '⫅⫆': 'set rule rule',
    '⫇⫈': 'set wave',
    '⫉⫊': 'set wave wave',
    '⫋⫌': 'set rule rule',
    '⫍⫎': 'open-box',
    '⫏⫐': 'closed-set',
    '⫑⫒': 'closed-set rule',
    '⫓⫔': 'set superset',
    '⫕⫖': 'set set',
    '⫹⫺': 'double-sloped',
}

_SINGLE = {
    '−': 'rule',
    '+': 'plus',
    '×': 'times',
    '÷': 'divide',
    '±': 'plus rule',
    '∓': 'rule plus',
    '∔': 'dot plus',
    '∸': 'dot rule',
    '∺': 'two-dots rule two-dots',
    '∻': 'dot wave dot',
    '∼': 'wave',
    '∽': 'reverse',
    '≁': 'wave',
    '≂': 'rule wave',
    '≃': 'wave rule',
    '≄': 'wave rule',
    '≅': 'wave rule rule',
    '≆': 'wave rule rule',
    '≇': 'wave rule rule',
    '≈': 'wave wave',
    '≉': 'wave wave',
    '≊': 'wave wave rule',
    '≋': 'wave wave wave',
    '≌': 'reverse rule rule',
    '≍': 'smile frown',
    '≭': 'smile frown',
    '≎': 'bridge reverse-bridge',
    '≏': 'bridge rule',
    '≐': 'dot rule rule',
    '≑': 'dot rule rule dot',
    '≒': 'dot-left rule rule dot-right',
    '≓': 'dot-right rule rule dot-left',
    '≗': 'ring rule rule',
    '≘': 'frown rule rule',
    '≙': 'hat rule rule',
    '≚': 'inverted-hat rule rule',
    '≛': 'star rule rule',
    '≜': 'delta rule rule',
    '≝': 'def rule rule',
    '≞': 'm rule rule',
    '≟': 'question rule rule',
    '=': 'rule rule',
    '≠': 'rule rule',
    '≡': 'rule rule rule',
    '≢': 'rule rule rule',
    '≣': 'rule rule rule rule',
    '⋍': 'reverse rule',
    '⩦': 'rule rule dot',
    '⩧': 'dot rule rule rule',
    '⩪': 'dot wave',
    '⩫': 'dot-right wave dot-left',
    '⩬': 'wave rule wave',
    '⩭': 'dot wave rule rule',
    '⩮': 'asterisk rule rule',
    '⩯': 'hat wave wave',
    '⩰': 'wave wave rule rule',
    '⩱': 'rule rule plus',
    '⩲': 'plus rule rule',
    '⩳': 'rule rule wave',
    '⩷': 'two-dots rule rule two-dots',
    '⩸': 'four-dots rule rule rule',
    '⪮': 'bridge rule rule',
}
_ROWS = {a: rows.split() for pair, rows in _PAIRS.items() for a in pair}
_ROWS.update({a: rows.split() for a, rows in _SINGLE.items()})
CHARS = ''.join(_ROWS)
_MIRROR = {b for a, b in _PAIRS}
_SLASH = '≠≢≁≄≇≉≭≮≯≰≱≴≵≸≹⊀⊁⊄⊅⊈⊉⋠⋡⋢⋣⋪⋫⋬⋭'
_PARTIAL = '≆≨≩⊊⊋⋤⋥⋦⋧⋨⋩⪇⪈⪉⪊⪱⪲⪵⪶⪹⪺⫋⫌'


def _question(w, h, t):
    """The small, open-backed question above a rule or an inequality."""
    r, a = t * 0.61, w / 2
    b = -h / 2
    y = b + 2 * r + 18 + 0.45 * t
    top = h / 2
    u = 0.21 * h + 0.28 * t
    return [
        dot(0, b + r, 2 * r),
        path(
            (-a, top - u),
            (-a, top - 0.36 * u, -0.67 * a, top, 0.03 * a, top),
            (0.7 * a, top, a, top - 0.38 * u, a, top - 0.97 * u),
            (a, top - 1.73 * u, 0.46 * t, y + 0.86 * t, 0.46 * t, y),
            (-0.46 * t, y),
            (-0.46 * t, y + 1.24 * t, a - t, top - 1.43 * u, a - t, top - 0.97 * u),
            (a - t, top - u + 0.34 * t, 0.32 * a, top - 0.78 * t, 0, top - 0.78 * t),
            (-0.45 * a, top - 0.78 * t, -a + t, top - u + 0.34 * t, -a + t, top - u),
        ),
    ]


def _letters(label, w, h, t):
    """Small lettering on ≝ and ≞. The shoulders and eyes stay open."""
    if label == 'm':
        a, b = 0.41 * w, h / 2

        def arch(x):
            return path(
                (x, -b),
                (x, b),
                (x + t * 0.85, b),
                (x + t * 0.85, 0.58 * b),
                (x + 0.4 * a, b, x + 0.57 * a, b, x + 0.68 * a, b),
                (x + a + 0.29 * t, b, x + a + t / 2, 0.54 * b, x + a + t / 2, 0),
                (x + a + t / 2, -b),
                (x + a - t / 2, -b),
                (x + a - t / 2, 0.06 * b),
                (x + a - t / 2, 0.54 * b, x + 0.63 * a, 0.56 * b, x + 0.57 * a, 0.56 * b),
                (x + 0.32 * a, 0.56 * b, x + t, 0.34 * b, x + t, -0.08 * b),
                (x + t, -b),
            )

        return [arch(-a - 0.25 * t), arch(-0.25 * t)]
    a, b = w * 0.166, h * 0.35
    x = -w * 0.352
    y = b - h / 2
    # Draw d and its ascender as one bowl and one overlapping stem.
    cs = ring(x - a, y - b, x + a, y + b, t, t * 0.85)
    cs.append(rect(x + a - t, y, x + a, h / 2))
    x = 0.025 * w
    r = a * 0.94
    u = t * 0.8
    cs.extend(
        [
            path(
                (x + r, y - 0.2 * u),
                (x - r + t, y - 0.2 * u),
                (
                    x - r + t,
                    y - b + u,
                    x + 0.16 * r,
                    y - b + 0.49 * u,
                    x + r - 0.38 * t,
                    y - b + 1.42 * u,
                ),
                (x + r, y - b + 0.64 * u),
                (x + 0.45 * r, y - b - 0.48 * u, x - r, y - b - 0.25 * u, x - r, y),
                (x - r, y + 1.35 * b, x + r, y + 1.35 * b, x + r, y),
            ),
            path(
                (x - r + t, y + 0.55 * u),
                (x + r - t, y + 0.55 * u),
                (x + r - t, y + b - 0.3 * u, x - r + t, y + b - 0.3 * u, x - r + t, y + 0.55 * u),
                hole=True,
            ),
        ]
    )
    x = 0.35 * w
    cs.extend(
        [
            path(
                (x - t / 2, -h / 2),
                (x - t / 2, h / 2 - 1.4 * t),
                (x - t / 2, h / 2, x + 0.35 * t, h / 2, x + 1.53 * t, h / 2),
                (x + 1.53 * t, h / 2 - 0.88 * t),
                (x + 0.55 * t, h / 2 - 0.88 * t, x + t / 2, h / 2 - t, x + t / 2, h / 2 - 1.53 * t),
                (x + t / 2, -h / 2),
            ),
            rule(x, y + b - 0.59 * t, t * 2.7, t * 0.76),
        ]
    )
    return cs


def _comparison(tag, w, h, t, gap):
    """Angles, parallel strokes, and the dot or ring in an open angle."""
    curved = 'precedes' in tag
    extra = 2 if 'double' in tag else int('sloped' in tag or 'over' in tag)
    above = 'over' in tag
    normal = tag == 'normal'
    closed = 'closed' in tag
    a, b = w / 2, h / 2
    span = w - (t * 0.54 if normal else 0.17 * w if closed else 0)
    cs = [angle(span, h, t, curved)]
    if normal:
        cs.append(rect(span / 2 - t * 0.46, -b, a, b))
    if closed:
        x = span / 2
        cs.append(
            path(
                (x, b),
                (a + 0.17 * w, 0.48 * b, a + 0.17 * w, -0.48 * b, x, -b),
                (x - 0.52 * t, -b + 0.91 * t),
                (
                    a + 0.17 * w - 1.22 * t,
                    -0.46 * b,
                    a + 0.17 * w - 1.22 * t,
                    0.46 * b,
                    x - 0.52 * t,
                    b - 0.91 * t,
                ),
            )
        )
    if tag == 'smaller':
        cs.append(rule(0.34 * t, 0, w - 0.68 * t, 0.87 * t))
    for i in range(extra):
        start = 0.43 * t + (i + 1) * (t + gap)
        end = b + (i + 1) * (t + gap)
        if curved:
            cs.append(
                path(
                    (-a, -start + t),
                    (-0.28 * a, -start + t - 0.05 * h, 0.61 * a, -end + t + 0.16 * h, a, -end + t),
                    (a, -end),
                    (0.61 * a, -end + 0.16 * h, -0.28 * a, -start - 0.05 * h, -a, -start),
                )
            )
        else:
            cs.append(
                path(
                    (-span / 2, -start + t),
                    (-span / 2, -start),
                    (span / 2, -end),
                    (span / 2, -end + t),
                )
            )
    if above:
        cs = transform(cs, yy=-1)
    if tag.endswith('-dot'):
        cs.append(dot(0.36 * w, 0, 0.154 * w + 0.24 * t))
    if tag == 'less-ring':
        cs.extend(circle(a - 0.06 * w, 0, 0.342 * w, 0.44 * t))
    if tag.endswith('-dot-left'):
        cs.append(dot(-0.32 * w, 0.84 * b, 0.17 * w + 0.29 * t))
    if tag == 'less-question':
        cs += transform(_question(w * 0.35, h * 0.54, 18 + t * 0.28), x=-w * 0.32, y=1.02 * b)
    if tag.endswith('greater'):
        cs = transform(cs, xx=-1)
    return cs


def _row(tag, f, t, n, width):
    """Draw a row at its own local centre."""
    a = width / 2
    if tag == 'rule':
        return [rule(0, 0, width, t)]
    if tag in ('wave', 'reverse'):
        cs = [wave(width, t + 62, t)]
        return transform(cs, xx=-1) if tag == 'reverse' else cs
    if tag in ('smile', 'frown'):
        y = 31 + t / 2
        cs = [
            path(
                (-a, y),
                (-0.36 * a, y - 85, 0.36 * a, y - 85, a, y),
                (a - t * 0.4, y - t),
                (0.34 * a, y - t - 85, -0.34 * a, y - t - 85, -a + t * 0.4, y - t),
            )
        ]
        return transform(cs, yy=-1) if tag == 'frown' else cs
    if tag in ('bridge', 'reverse-bridge'):
        r = 91 + 0.51 * t
        cs = [
            path(
                (-a, 0),
                (-r, 0),
                (-r, 40),
                (-r, 40 + 1.31 * r, r, 40 + 1.31 * r, r, 40),
                (r, 0),
                (a, 0),
                (a, -t),
                (r - t, -t),
                (r - t, 40),
                (r - t, 40 + 1.31 * (r - t), t - r, 40 + 1.31 * (r - t), t - r, 40),
                (t - r, -t),
                (-a, -t),
            )
        ]
        return transform(cs, yy=-1) if tag.startswith('reverse') else cs
    if tag in ('plus', 'times', 'little-plus', 'little-times'):
        cross = 'times' in tag
        if tag.startswith('little'):
            d = min(250, 0.55 * width)
            return plus(0, 0, d, d, min(d * 0.34, 0.84 * t), cross)
        if cross:
            d = width * 1.34 - t
            return plus(0, 0, d, d, t * 1.04, True)
        return plus(0, 0, width, width * 0.35 + 319, t)
    if tag == 'divide':
        d = 72 + 0.72 * t
        return [rule(0, 0, width, t)] + [dot(0, i * (0.48 * t + 135), d) for i in (-1, 1)]
    if 'dot' in tag:
        if tag == 'four-dots':
            d = min(0.182 * width, 47 + 0.50 * t)
            return [dot(width * i * 0.137, 0, d) for i in (-3, -1, 1, 3)]
        if tag == 'two-dots':
            return [dot(0.235 * width * i, 0, 61 + 0.62 * t) for i in (-1, 1)]
        if tag.startswith('dot'):
            side = int('right' in tag) - int('left' in tag)
            return [dot(side * 0.36 * width, 0, 71 + 0.69 * t)]
    if tag == 'ring':
        return circle(0, 0, 144 + 1.31 * t, 0.77 * t)
    if tag in ('question', 'm', 'def'):
        if tag == 'question':
            return _question(143 + 0.52 * t, 204 + 0.71 * t, 21 + 0.32 * t)
        if tag == 'def':
            return _letters('def', width, 233 + 0.54 * t, min(0.095 * width, 24 + 0.31 * t))
        return _letters('m', min(width, 230 + 0.92 * t), 144 + 0.72 * t, 23 + 0.33 * t)
    if tag in ('hat', 'inverted-hat'):
        return transform(
            [angle(190 + 0.39 * t, 289 + 0.69 * t, 0.89 * t)],
            xx=0,
            xy=1,
            yx=1 if tag == 'inverted-hat' else -1,
            yy=0,
        )
    if tag == 'delta':
        b = 90 + 0.31 * t
        d = 1.16 * b
        return [
            path((-d, -b), (d, -b), (0.24 * t, b), (-0.24 * t, b)),
            path(
                (0, b - 0.94 * t),
                (d - 0.90 * t, -b + 0.61 * t),
                (-d + 0.90 * t, -b + 0.61 * t),
                hole=True,
            ),
        ]
    if tag == 'star':
        return [star(0, 0, 302 + 0.66 * t, inside=0.36 + 0.0014 * t)]
    if tag == 'asterisk':
        r = 107 + 0.47 * t
        return [
            bar(-r * u, -r * v, r * u, r * v, t * 0.65)
            for u, v in ((0, 1), (0.866, 0.5), (0.866, -0.5))
        ]
    if tag in ('set', 'superset', 'set-dot', 'square', 'closed-set', 'open-box'):
        h = (482 if n < 3 else 416) + 0.5 * (t - 71)
        cs = [subset(width, h, t, tag in ('square', 'open-box'))]
        if tag == 'closed-set':
            cs.append(rect(a - t, -h / 2, a, h / 2))
        if tag == 'set-dot':
            cs.append(dot(0.062 * width, 0, 95 + 0.64 * t))
        if tag == 'open-box':
            cs = [
                path(
                    (-a, h / 2),
                    (a, h / 2),
                    (a, h / 2 - t),
                    (-a + t, h / 2 - t),
                    (-a + t, -h / 2 + t),
                    (0, -h / 2 + t),
                    (0, -h / 2),
                    (-a, -h / 2),
                )
            ]
        return transform(cs, xx=-1) if tag == 'superset' else cs
    h = (440 if 'precedes' in tag else 417 if 'sloped' in tag else 477) if n < 2 else 376
    if tag in ('sloped-dot', 'over-dot'):
        h = 455
    if n == 2 and tag in ('less', 'greater', 'precedes') and f.wide == 572:
        h = 409
    if n >= 3:
        h = 346 if n == 3 else 319
    if tag in ('crossed-less', 'crossed-greater'):
        # Leave space for the cut in both eyes of the opposed angles.
        h = 433
    if tag == 'normal':
        h = 416
    elif tag in ('smaller', 'closed', 'less-ring'):
        h = 512
    h += 0.61 * (t - 71)
    return _comparison(tag, width, h, t, f.gap(67))


def draw(char, master, level, variant=''):
    keys = _ROWS[char]
    if 'slanted' in variant:
        keys = ['sloped']
    w = 572
    if any(k in ('set', 'superset', 'set-dot', 'square', 'closed-set') for k in keys):
        w = 679
    elif 'open-box' in keys:
        w = 1055
    elif 'smaller' in keys:
        w = 681
    elif 'normal' in keys:
        w = 578
    elif any('closed' in k for k in keys):
        w = 760
    elif char in '⩹⩺':
        w = 651
    elif char == '≝':
        w = 649
    f = Frame(master, level, w)
    n = len(keys)
    depth = min(4, n + int(any(k.startswith(('sloped', 'over', 'double-')) for k in keys)))
    density = (1, 1, 0.83, 0.72, 0.62)[depth]
    if char in '+−×÷=≠±∓∔∸':
        density = 1
    if char in _SLASH or char in _PARTIAL:
        density = min(density, 0.80 if char not in '≠≢' else density)
    if char in '≶≷≸≹⊲⊳⊴⊵⋪⋫⋬⋭⪓⪔':
        density = min(density, 0.69)
    if char in '⪪⪫⪬⪭':
        density = 0.76
    if char in '⪽⪾':
        density = 0.89
    if char in '⩹⩺⩻⩼⩿⪀⪗⪘⋖⋗':
        density = 0.67
    if char in '≮≯≰≱≴≵⊀⊁⋠⋡':
        density = 0.68
    if char in '⋪⋫⋬⋭≸≹':
        density = 0.52
    t = f.stroke(density)
    width = f.span
    if char in '⩹⩺':
        width *= 0.8
    if char in '≶≷≸≹':
        width *= 0.99
    rows = [_row(key, f, t, n, width) for key in keys]
    # The reflected angle still sits beside a normal tilde. Reflect its
    # row once in advance to preserve the wave's reading direction.
    if char in _MIRROR:
        rows = [transform(row, xx=-1) if key == 'wave' else row for key, row in zip(keys, rows)]
    # Fit the bottom row first. The thin clearances in very tall stacks
    # are still absolute distances, never percentages of stroke width.
    gap = f.gap(
        118 if char in '=≠' else 95 if char in '≡≢≈≉' else 70 if n <= 2 else 58 if n == 3 else 52
    )
    if char in '±∓':
        gap = f.gap(57)
    cs = []
    top = mid = 0
    for i, row in reversed(list(enumerate(rows))):
        l, b, r, y = bounds(row)
        cs.extend(transform(row, y=top - b))
        top += y - b
        mid = top if i == 1 else mid
        if i:
            top += gap + (85 if char in _PARTIAL and i == 1 else 0)
    if variant == 'uv001' and char in '≲≳⪝⪞⋚⋛⪬⪭':
        # Unicode requests a parallel tilde or rule in the open space.
        reverse = char in '⪝⪞'
        i = len(cs) - 1 if reverse else 1 if char in '⋚⋛' else 0
        c = cs[i]
        sign = 1 if reverse else -1
        incline = 0.33 * width if char in '⋚⋛⪬⪭' else 0.23 * width
        cs[i] = transform([c], yx=sign * incline / width)[0]
    if char in _MIRROR:
        if char == '⩼':
            # Move the annotation without reversing its question mark.
            cs = transform(cs[:-2], xx=-1) + transform(cs[-2:], x=0.64 * width)
        else:
            cs = transform(cs, xx=-1)
    if char in _SLASH:
        upright = 'vertical' in variant
        shift = 0
        lean = 0.32
        if char in '≸≹':
            lean = 0.052
        if char in '≮≯≰≱≴≵⊀⊁⋠⋡⋪⋫⋬⋭':
            normal = char in '⋪⋫⋬⋭'
            lean = 0.21 if normal else 0.23
            shift = width * (0.052 if normal else 0.12)
            if char in _MIRROR:
                shift = -shift
            if not upright:
                shift -= lean * (mid + gap) / 2 if n > 1 else 0
                if char in '⋠⋡' or 'slanted' in variant:
                    shift -= 0.5 * lean * (gap + t)
        cs.append(negation(top / 2, max(536, top + 132), t, vertical=upright, x=shift, lean=lean))
    if char in _PARTIAL:
        if variant == 'uv001' and char in '⊊⊋⫋⫌':
            cut = mid + gap + t
            cs.append(negation(cut / 2 + 27, cut + 191, t, lean=0.27, x=-0.09 * width))
        else:
            cs.append(negation(mid / 2, mid + 153, t, vertical=variant == 'uv001', lean=0.44))
    left, _, right, _ = bounds(cs)
    return f.finish(char, transform(cs, x=-(left + right) / 2, y=-top / 2))
