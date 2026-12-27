"""Contours and symbols fitted to the stems of the integrals."""

from drawing import bar, path, rect, ring, transform
from relations_layout import cup, dot, plus, rule
from relations_arrows import head


_K = 0.55228475


def _radii(form):
    f = form.frame
    size = 1.35 if form.big else 1
    t = (0.99 if form.big else 0.92) * f.stroke(0.74)
    a = 222 * size * f.scale + 0.48 * (t - 60)
    b = 194 * size + 0.27 * (t - 60)
    return a, b, t


def _contour(form):
    a, b, t = _radii(form)
    a += form.spread / 2
    # Flatten the top and bottom of the longer ovals slightly, so that
    # the outer two stems in the volume integral have generous eyes.
    k = (_K, 0.64, 0.70)[form.spec.count - 1]
    return ring(-a, -b, a, b, t, t, k)


def _half(a, b, t):
    l, h = a - t, b - t
    k = _K
    return path(
        (-a, 0),
        (-a, k * b, -k * a, b, 0, b),
        (k * a, b, a, k * b, a, 0),
        (l, 0),
        (l, k * h, k * l, h, 0, h),
        (-k * l, h, -l, k * h, -l, 0),
    )


def _turn(form):
    a, b, t = _radii(form)
    # Reserve room for the inside barb in the darkest settings.
    a += 0.26 * t + 0.71 * max(0, t - 56)
    whole = form.c in '∲∳'
    if whole:
        t = (0.99 if form.big else 0.92) * form.frame.stroke(0.60)
    cs = ring(-a, -b, a, b, t, t, _K) if whole else [_half(a, b, t)]
    x = a - (0.46 if whole else 0.38) * t
    h = 0.357 * a + 0.20 * t
    y = 0.095 * h if whole else 0
    tip = x - 0.096 * a if whole else x
    # A short point and two flared barbs on the right of the ellipse.
    cs.append(
        path(
            (x - h, y + 0.57 * h),
            (x - 0.72 * h, y + 0.48 * h, x - 0.52 * h, y + 0.41 * h, x, y + 0.41 * h),
            (x + 0.55 * h, y + 0.41 * h, x + 0.79 * h, y + 0.49 * h, x + h, y + 0.57 * h),
            (tip + 0.10 * t, y - 1.23 * h),
            (tip - 0.10 * t, y - 1.23 * h),
        )
    )
    if form.c in '∳⨑':
        cs = transform(cs, yy=-1)
    return cs


def _circulation(form):
    a, b, t = _radii(form)
    l, h = a - t, b - t
    k = _K
    return [
        path(
            (0.81 * a, 0.61 * b),
            (0.61 * a, 0.86 * b, 0.31 * a, b, 0, b),
            (-k * a, b, -a, k * b, -a, 0),
            (-a, -k * b, -k * a, -b, 0, -b),
            (0.31 * a, -b, 0.61 * a, -0.86 * b, 0.81 * a, -0.61 * b),
            (0.81 * l, -0.61 * h),
            (0.60 * l, -0.86 * h, 0.31 * l, -h, 0, -h),
            (-k * l, -h, -l, -k * h, -l, 0),
            (-l, k * h, -k * l, h, 0, h),
            (0.31 * l, h, 0.60 * l, 0.86 * h, 0.81 * l, 0.61 * h),
        )
    ]


def _hooked_arrow(form):
    a, b, t = _radii(form)
    a += 0.31 * t
    b *= 0.72
    u = 0.85 * t
    y = 0.34 * b
    cs, end = head(-a * 1.14, u, 0.47 * a, -1)
    k = _K
    # Bring the short terminal to the right of the sloping stem.
    x = 0.45 * a
    l = 0.43 * a
    r = b - u
    cs.append(
        path(
            (end, u / 2),
            (x, u / 2),
            (x + k * b, u / 2, x + b, u / 2 + (k - 1) * b, x + b, u / 2 - b),
            (x + b, u / 2 - (k + 1) * b, x + k * b, u / 2 - 2 * b, x, u / 2 - 2 * b),
            (l, u / 2 - 2 * b),
            (l, u * 1.5 - 2 * b),
            (x, u * 1.5 - 2 * b),
            (x + k * r, u * 1.5 - 2 * b, x + r, u / 2 - b - k * r, x + r, u / 2 - b),
            (x + r, u / 2 - b + k * r, x + k * r, -u / 2, x, -u / 2),
            (end, -u / 2),
        )
    )
    return transform(cs, y=y)


def _rule(form):
    sign = 1 if form.c == '⨛' else -1
    addition = (141 if form.big else 136) if sign > 0 else (149 if form.big else 145)
    height = 0.96 * form.frame.stroke(0.70)
    length = (432 if form.big else 370) * form.scale
    return [
        rule(
            sign * (form.tip - length / 2), sign * (form.h + addition - height / 2), length, height
        )
    ]


def on_stem(form):
    c = form.c
    if c in '∮∯∰':
        return _contour(form)
    if c in '∱∲∳⨑':
        return _turn(form)
    if c == '⨐':
        return _circulation(form)
    if c == '⨗':
        return _hooked_arrow(form)
    if c in '⨛⨜':
        return _rule(form)
    a, b, t = _radii(form)
    if c == '⨖':
        return [
            rect(-a, -b, a, b),
            path((t - a, t - b), (a - t, t - b), (a - t, b - t), (t - a, b - t), hole=True),
        ]
    if c in '⨙⨚':
        return cup(2 * a, 2 * b, 1.11 * t, cap=c == '⨙')
    if c == '⨘':
        size = 2.37 * a
        return plus(0, 0, size, size, 1.05 * t, True)
    if c == '⨏':
        u = 0.74 * a
        return [bar(-u, -u, u, u, 1.07 * t)]
    if c == '⨎':
        dy = 0.52 * t + 0.19 * b
        return [rule(0, y, 1.74 * a, t) for y in (-dy, dy)]
    if c == '⨍':
        return [rule(0, 0, 1.74 * a, 1.07 * t)]
    raise KeyError(c)


def pole(form):
    """The path takes the place of the middle of the integral stroke."""
    a, b, t = _radii(form)
    s = form.lean
    v = form.t / 2
    half = form.hook()
    other = [tuple(-z for z in node) for node in half]
    point = dot(0, 0, 0.50 * b + 0.33 * t)
    if form.c == '⨕':
        h = b - 0.64 * t
        top = path(*half, (s * h + v, h), (s * h - v, h))
        return [top, *transform([top], xx=-1, yy=-1), *ring(-a, -b, a, b, t, t, _K), point]
    x, y = s * b + v, v - s * b
    h, l = b - t, a - t
    u, w = -s * h - v, s * h - v
    k = _K
    if form.c == '⨒':
        outside = [(x, b), (a, b), (a, -b), (y, -b)]
        inside = [(u, -h), (l, -h), (l, h), (w, h)]
    else:
        outside = [
            (x, b),
            (x + k * (a - x), b, a, k * b, a, 0),
            (a, -k * b, y + k * (a - y), -b, y, -b),
        ]
        inside = [
            (u, -h),
            (u + k * (l - u), -h, l, -k * h, l, 0),
            (l, k * h, w + k * (l - w), h, w, h),
        ]
    stroke = path(*half, *outside, *other, *inside)
    if form.c == '⨔':
        stroke = transform([stroke], xx=-1, yy=-1)[0]
    return [stroke, point]
