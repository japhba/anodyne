"""A family of six root sizes and a seventh, extensible, shape."""

from math import hypot

from drawing import Box, clamp, mix, path, rect, transform
from figures import digit
from geom import Glyph
from relations_layout import Frame, _at
from stretch import ROOT_HEIGHT, rule

# Each script style has its own wider heel and more space under the index.
_ADVANCE = (
    (679, (481, 500, 524, 537)),
    (800, (559, 589, 625, 646)),
    (884, (618, 651, 691, 714)),
    (866, (613, 638, 668, 685)),
)


def _width(master, level):
    wght, wdth, _, _ = master
    regular, condensed = _ADVANCE[level]
    return round(mix(regular, _at(wght, condensed), (100 - wdth) / 37.5))


def degree_kern(master):
    """Horizontal tuck of a typeset degree over the short arm, in font units."""
    wght, wdth, _, _ = master
    # At the 60% degree baseline the inside edge of the long arm moves
    # left as it thickens. Allow at least 30 units before the closest of
    # the six sizes, including the darkest grade, without reflow on GRAD.
    full = _at(wght, (420, 428, 405, 398))
    narrow = _at(wght, (298, 290, 286, 286))
    return -round(mix(full, narrow, (100 - wdth) / 37.5))


def _index(c, f, width, left, right, y):
    """Use the text figures with a dedicated optical size for the index."""
    span = min((0.354 if c == '3' else 0.384) * width + 8, right - left)
    v = min(span * 0.249, 15 + f.t * 0.511)
    h = min(span * 0.223, 13 + f.t * 0.448)
    b = Box(width, right - span, right, v, h, 272, 378, 0, 5, clamp(0, f.dark * 0.5 + 0.5, 1))
    return transform(digit(c, b), y=y)


def _root(w, f, h, k, level):
    z = -218
    height = ROOT_HEIGHT[k]
    top = z + height
    y = z + 0.489 * height
    bearing = w * (0.034 + 0.009 * level)
    knee = 0.137 * w
    xc = (0.443 + 0.005 * k) * w
    t = 0.70 * h + 0.33 * f.t
    xl, xr = xc - 0.464 * t, xc + 0.464 * t
    # Compute the point at the bottom of the inner V from the slopes
    # and desired stroke widths. Both edges stay parallel at every size.
    p = (xl - knee) / (y - z - 0.87 * t)
    q = (0.974 * w - xr) / (height - h)
    down = 1.032 * t * hypot(1, p)
    up = 0.956 * t * hypot(1, q)
    dy = (xl + down - xr + up) / (p + q)
    overhang = (121 - 12 * level) * f.scale
    cs = [
        path(
            (bearing, y - 0.60 * t),
            (bearing, y),
            (xl + down - p * (y - z), y),
            (xl + down - p * dy, z + dy),
            (xr - up + q * height, top),
            (w + overhang, top),
            (w + overhang, top - h),
            (0.974 * w, top - h),
            (xr, z),
            (xl, z),
            (knee, y - 0.87 * t),
        )
    ]
    # A rectangle inscribed between the short stroke and the inner edge
    # of the long one. The index never has to touch or cross that edge.
    low = y + 93 + 0.136 * (f.t - 71)
    right = min(0.584 * w, xr - up + q * (low - z) - 43)
    return cs, (bearing, right, low)


def _assembly(w, f, h, part):
    t = 0.70 * h + 0.33 * f.t
    r = 0.844 * w
    l = r - t
    if part == 'x':
        return [rect(l, 0, r, 1070)]
    if part == 't':
        u = w + 139 * f.scale
        return [path((l, 0), (l, 1069), (u, 1069), (u, 1069 - h), (r, 1069 - h), (r, 0))]
    y = 1376
    bearing = 0.055 * w
    knee = 0.115 * w
    p = (l - knee) / (y - 0.87 * t)
    down = 1.015 * t * hypot(1, p)
    return [
        path(
            (bearing, y - 0.60 * t),
            (bearing, y),
            (l + down - p * y, y),
            (l, down / p),
            (l, 1538),
            (r, 1538),
            (r, 0),
            (l, 0),
            (knee, y - 0.87 * t),
        )
    ]


def radical(name, master):
    mirror = '.rtlm' in name
    plain = name.replace('.rtlm', '')
    base, _, suffix = plain.partition('.')
    level = int(suffix[-1]) if suffix.startswith('ssty') else 0
    f = Frame(master, level)
    h = rule(master)
    part = base == 'uni23B7' or suffix in ('x', 't')
    w = _width(master, 3 if part else level)
    if part:
        cs = _assembly(w, f, h, suffix)
    else:
        size = int(suffix[-1]) if suffix.startswith('s0') else 0
        cs, room = _root(w, f, h, size, level)
    if mirror:
        cs = transform(cs, xx=-1, x=w)
    if base in ('uni221B', 'uni221C'):
        # The root moves to the right in RTL. Its 3 or 4 must still read
        # as an ordinary figure, so reflect its position only.
        index = _index('3' if base == 'uni221B' else '4', f, w, *room)
        if mirror:
            a, _, b, _ = Glyph('', 0, index).bounds()
            index = transform(index, x=w - b - a)
        cs += index
    return Glyph(name, w, cs)
