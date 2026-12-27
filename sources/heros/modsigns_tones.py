"""Tone letters, turns, level sequences and their upright signs.

One staff defines the five pitch levels in either slant. In a contour
letter the ink at each extremum reaches the same level as a horizontal
bar. The two edges meet the staff in one contour, with no overlapping
ends above or below it.
"""

from functools import lru_cache
from math import hypot

from drawing import bar, mix, oval, path, rect, transform
from modsigns import _ink


@lru_cache(maxsize=432)
def _scale(n, master, italic):
    i, v, h, _, cap, _, _, _, op, gain = _ink(master, 0)
    narrow = master[1] == 62.5
    scale = (1 + 0.028 * op) * (0.838 if narrow else 1)
    # Allow more run for a steep diagonal and keep equal runs for
    # contiguous beats. The extra bearing clears an oblique capital.
    width = (418, 451, 665)[n - 1] + (-27, 0, 65, 108)[i]
    if n == 3:
        width += (-19, 0, 34, 61)[i]
    w = round(width * scale + 16 * op)
    bearing = (66, 60, 60)[n - 1] + (-6, 0, 6, 9)[i]
    edge = bearing * scale + 6 * op - 0.47 * gain
    first, last = ((68, 23) if narrow else (60, 16)) if italic else (0, 0)
    t = cap - 31 + op * 6 + (0, 0, 4, 8)[i]
    return w + first + last, edge + first, w - edge + first, v, h, t


def _unit(a, b):
    d = hypot(a, b)
    return a / d, b / d


def _curve(pitches, l, r, v, h, t):
    # Skip a redundant center vertex on a straight two-beat interval.
    if len(pitches) == 3 and 2 * pitches[1] == pitches[0] + pitches[2]:
        pitches = pitches[0], pitches[2]
    two = len(pitches) == 3
    x = r - v
    low = [p * 0.25 * (t - h) for p in pitches]
    y = [z + 0.5 * h for z in low]
    rising = pitches[0] < pitches[1]
    descending = pitches[-1] < pitches[-2]
    a = l
    for _ in range(10):
        run = (x - a) / (len(y) - 1)
        p, q = _unit(run, y[1] - y[0])
        u, s = _unit(run, y[-1] - y[-2])
        # A normal cut at the entrance, a vertical cut at the staff.
        dx, dy = -0.5 * h * q, 0.5 * h * p
        join = 0.5 * h / u
        a = l + abs(dx)
        y[0] = low[0] + (dy if rising else h - dy)
        y[-1] = low[-1] + (join if descending else h - join)
        if two:
            # Intersect the actual outside and inside edges. Only an
            # extremum needs a vertical correction for the miter.
            k = 0.5 * h / (1 + p * u + q * s)
            bx, by = -k * (q + s), k * (p + u)
            if pitches[1] > max(pitches[0], pitches[2]):
                y[1] = low[1] + h - by
            if pitches[1] < min(pitches[0], pitches[2]):
                y[1] = low[1] + by
    bottom = [] if pitches[-1] == 0 else [(x, y[-1] - join)]
    top = [] if pitches[-1] == 4 else [(x, y[-1] + join)]
    if two:
        m = 0.5 * (a + x)
        bottom.append((m - bx, y[1] - by))
        top.append((m + bx, y[1] + by))
    return [
        path(
            (r, 0),
            (x, 0),
            *bottom,
            (a - dx, y[0] - dy),
            (a + dx, y[0] + dy),
            *reversed(top),
            (x, t),
            (r, t),
        )
    ]


def _bar(p, l, r, v, h, t):
    x = r - v
    y = 0.25 * (t - h) * p
    if p == 0:
        return [path((l, 0), (l, h), (x, h), (x, t), (r, t), (r, 0))]
    if p == 4:
        return [path((l, t - h), (l, t), (r, t), (r, 0), (x, 0), (x, t - h))]
    return [path((l, y), (l, y + h), (x, y + h), (x, t), (r, t), (r, 0), (x, 0), (x, y))]


def tone(c, pitches, master, italic):
    w, l, r, v, h, t = _scale(len(pitches), master, italic)
    if len(pitches) > 1:
        return w, _curve(pitches, l, r, v, h, t)
    p = pitches[0]
    if c in "꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑":
        d = min(45 + 0.883 * v, 0.554 * (r - v - l))
        y = 0.25 * (t - d) * p
        cs = [rect(r - v, 0, r, t), oval(l, y, l + d, y + d, 0.571)]
    else:
        cs = _bar(p, l, r, v, h, t)
    if c in "꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖":
        cs = transform(cs, xx=-1, x=l + r)
    return w, cs


def _departing(c, b):
    l, r = b.l, b.r
    a = l + b.v
    t, z = b.xh + 4, 0.311 * b.xh
    h = b.h
    if c == "˪":
        return [path((l, z), (l, t), (a, t), (a, z + h), (r, z + h), (r, z))]
    y = 0.5 * (t + z - h)
    return [path((l, z), (l, t), (a, t), (a, y + h), (r, y + h), (r, y), (a, y), (a, z))]


def _bracket(c, b):
    l, r = b.l, b.r
    v, h = 0.791 * b.v, 0.823 * b.h
    length = 0.302 * b.cap + 0.096 * b.h
    t = b.cap - 31
    cs = [path((l, 0), (l, length), (r, length), (r, length - h), (l + v, length - h), (l + v, 0))]
    if c in "˺˼":
        cs = transform(cs, xx=-1, x=l + r)
    return transform(cs, y=t - length) if c in "˹˺" else transform(cs, yy=-1, y=length)


def _shelf(c, b):
    l, r = b.l, b.r
    z = b.desc + 7
    t = -43
    v, h = 0.85 * b.v, 0.931 * b.h
    if c == "˾":
        return [path((l, z), (l, t), (l + v, t), (l + v, z + h), (r, z + h), (r, z))]
    return [
        path((l, z), (l, t), (l + v, t), (l + v, z + h), (r - v, z + h), (r - v, t), (r, t), (r, z))
    ]


def _chinese(c, b):
    # The four stations reflect horizontally and move between two heights.
    # A separate lower line distinguishes yang in each of the four pairs.
    l, r, w = b.l, b.r, b.span
    m = b.cap - 169 if c in "꜂꜃꜄꜅" else 34
    d = 126 + 0.126 * b.h
    t, z = m + d, m - d
    v = min(0.308 * w, 3 + 0.731 * b.v)
    h = min(0.586 * d, 2 + 0.736 * b.h)
    x = l + 0.512 * w
    k = 0.588
    cs = [
        path(
            (r, t),
            (x, t),
            (mix(x, l, k), t, l, mix(m, t, k), l, m),
            (l, mix(m, z, k), mix(x, l, k), z, x, z),
            (r, z),
            (r, z + h),
            (x, z + h),
            (mix(x, l + v, k), z + h, l + v, mix(m, z + h, k), l + v, m),
            (l + v, mix(m, t - h, k), mix(x, l + v, k), t - h, x, t - h),
            (r, t - h),
        )
    ]
    if c in "꜁꜃꜅꜇":
        y = z - 59 - 0.135 * b.v
        cs.append(rect(l + 0.031 * w, y - h, r, y))
    return transform(cs, xx=-1, x=l + r) if c in "꜄꜅꜆꜇" else cs


def _dot(c, b):
    l, r, w = b.l, b.r, b.span
    y = b.cap + 46
    d = min(0.489 * w, 49 + 0.821 * b.v)
    x = b.mid - 0.5 * d if c == "ꜙ" else l
    dot = oval(x, y - 0.5 * d, x + d, y + 0.5 * d, 0.571)
    if c == "ꜗ":
        v = min(0.36 * w, 1.067 * b.v)
        half = 123 + 0.249 * b.v
        line = rect(r - v, y - half, r, y + half)
    elif c == "ꜘ":
        v = min(0.355 * w, 1.046 * b.v)
        cap = 0.35355339 * v
        a = l + 0.179 * w + cap
        line = bar(a, y - r + a, r - cap, y - cap, v)
    else:
        z = y - 0.5 * d - 42 - 0.11 * b.v
        line = rect(l, z - 1.071 * b.h, r, z)
    return [dot, line]


def _stress(c, b):
    # Both rails descend to the right. The two teeth change sides.
    l, r, w = b.l, b.r, b.span
    v = min(0.262 * w, 0.813 * b.v)
    a = b.mid - 0.5 * v
    high = c == "꜠"
    start = b.cap - 15 if high else 0.382 * w
    sign = -1 if high else 1
    h = 0.938 * b.h
    one = h + 102 + 0.308 * b.v
    two = h + 89 + 0.325 * b.v

    def point(x, d):
        return x, start - 0.382 * (x - l) + sign * d

    return [
        path(
            point(l, 0),
            point(r, 0),
            point(r, h),
            point(a + v, h),
            point(a + v, two),
            point(a, two),
            point(a, h),
            point(l + v, h),
            point(l + v, one),
            point(l, one),
        )
    ]


def symbol(c, b):
    if c in "˪˫":
        return _departing(c, b)
    if c in "˹˺˻˼":
        return _bracket(c, b)
    if c in "˽˾":
        return _shelf(c, b)
    if c in "꜀꜁꜂꜃꜄꜅꜆꜇":
        return _chinese(c, b)
    if c in "ꜗꜘꜙ":
        return _dot(c, b)
    if c == "ꜚ":
        l, r = b.l, b.r
        t, z = b.cap + 34, b.cap - 131
        x, y = r - 0.807 * b.v, z + 0.895 * b.h
        return [path((l, z), (l, y), (x, y), (x, t), (r, t), (r, z))]
    if c in "꜠꜡":
        return _stress(c, b)
    raise KeyError(c)
