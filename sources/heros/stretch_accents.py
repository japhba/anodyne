"""One-piece wide hats, carons, tildes, and repeatable single and double bars."""

from math import hypot

from drawing import mix, path, rect, transform
from geom import Glyph
from relations_layout import Frame
from stretch import ANGLE_WIDTH, LOW_TILDE_WIDTH, TILDE_WIDTH, ZERO_WIDTH_NAMES, rule


def _hat(w, t, k, caron):
    # Lower the curvature and broaden the inside shoulder on short marks.
    # Both arms and the apex belong to one outline even at 2600 units.
    p = (0, 0.34, 0.57, 0.75, 0.90, 1)[k]
    a = w / 2
    height = 153 + 64 * p + 0.30 * (t - 65)
    inner = height - 0.96 * t
    flat = min(0.32 * a, 0.65 * t + 0.009 * w)
    foot = min(0.71 * a, (0.99 - 0.21 * p) * t + 0.025 * w)
    cut = (0.04 + 0.37 * p) * t
    near = height - cut
    outer = a - flat
    run = a - foot
    cs = [
        path(
            (0, cut),
            (0.31 * outer, cut + 0.21 * near, 0.70 * outer, cut + 0.52 * near, outer, height),
            (a + flat, height),
            (w - 0.70 * outer, cut + 0.52 * near, w - 0.31 * outer, cut + 0.21 * near, w, cut),
            (w - foot, 0),
            (a + 0.66 * run, 0.22 * inner, a + 0.28 * run, 0.62 * inner, a, inner),
            (a - 0.28 * run, 0.62 * inner, a - 0.66 * run, 0.22 * inner, foot, 0),
        )
    ]
    if caron:
        return transform(cs, yy=-1, y=height + 606 - 36 * p)
    return transform(cs, y=606 - 20 * p)


def _tilde(w, t, k, low):
    p = k / 5
    height = 129 + 45 * p + 0.61 * (t - 62)
    # End the wave on two level cuts. As the wave spreads, extend the
    # cut to maintain the same apparent weight on the rising stroke.
    cut = min(0.197 * w, 0.90 * t * hypot(1, 0.185 * w / height))
    x = 0.244 * w
    rise = x - cut
    d = 0.19 * w
    c = path(
        (0, 0),
        (0.27 * x, 0.72 * height, 0.56 * x, height, x, height),
        (x + d, height, w - x - d, t, w - x, t),
        (w - x + 0.51 * rise, t, w - cut - 0.18 * rise, mix(t, height, 0.333), w - cut, height),
        (w, height),
        (w - 0.27 * x, 0.28 * height, w - 0.56 * x, 0, w - x, 0),
        (w - x - d, 0, x + d, height - t, x, height - t),
        (x - 0.51 * rise, height - t, cut + 0.18 * rise, 0.667 * (height - t), cut, 0),
    )
    return transform([c], y=-55 - height if low else 606 - 9 * p)


def _bars(name, base, master):
    mark = name == base
    below = base in ('uni0332', 'uni0333')
    pair = base in ('uni0333', 'uni033F')
    x = -208 if mark else 0
    if mark:
        y = {'uni0305': 771, 'uni033F': 762, 'uni0332': -90, 'uni0333': -30}[base]
    else:
        y = -60 if below else 606
    t = rule(master)
    if pair:
        t *= 0.91
    step = t + 78 - 0.13 * (t - 65)
    cs = [rect(x, i * step, x + 417, i * step + t) for i in range(2 if pair else 1)]
    return Glyph(name, 0 if mark else 417, transform(cs, yy=-1 if below else 1, y=y))


def accent(name, master):
    n = name.partition('.')[0]
    if n in ZERO_WIDTH_NAMES:
        return _bars(name, n, master)
    k = int(name[-1])
    f = Frame(master, 0)
    if n in ('uni0302', 'uni030C'):
        w = ANGLE_WIDTH[k]
        cs = _hat(w, f.stroke(0.78), k, n == 'uni030C')
    else:
        below = n == 'uni0330'
        w = (LOW_TILDE_WIDTH if below else TILDE_WIDTH)[k]
        cs = _tilde(w, f.stroke(0.74), k, below)
    return Glyph(name, w, cs)
