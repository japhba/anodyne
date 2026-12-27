"""Arabic punctuation, number separators and the three rate signs."""

from arabicsigns_digits import diamond
from drawing import bar, mix, path, transform


def _comma(b, ref):
    w = 0.492 * ref.w + 0.58 * ref.v
    d = 0.096 * b.w + 0.966 * b.v
    h = 0.982 * d
    x = 0.481 * w
    l, r = x - 0.514 * d, x + 0.486 * d
    z = -0.47 * b.os
    y = z + 0.442 * h
    t = 0.25 * b.cap + 0.825 * b.h
    neck = min(0.854 * b.v, 0.554 * d)
    return w, [
        path(
            (l, y),
            (l, mix(y, t, 0.377), x - 0.141 * d, t - 0.358 * d, x + 0.043 * d, t),
            (x + 0.043 * d + neck, t - 0.31 * neck),
            (
                x - 0.144 * d + neck,
                mix(t, z + 0.753 * h, 0.39),
                x - 0.297 * d + neck,
                mix(t, z + 0.753 * h, 0.758),
                x - 0.358 * d + neck,
                z + 0.753 * h,
            ),
            (x + 0.368 * d, z + 0.739 * h, r, z + 0.584 * h, r, y),
            (r, z + 0.166 * h, x + 0.271 * d, z, x, z),
            (x - 0.333 * d, z, l, z + 0.165 * h, l, y),
        )
    ]


def _separator(b, ref, high):
    # The low decimal sign and high group separator are inverted cuts
    # from one pen. More room at the end approached by a neighbour's stem.
    w = 0.352 * ref.w + 0.554 * ref.v
    l = 0.047 * w
    r = 0.882 * w
    span = r - l
    d = min(0.617 * b.v, 0.521 * span)
    h = 0.725 * b.h
    t = 0.216 * b.cap + 0.407 * b.h
    z = -0.19 * b.cap - 0.255 * b.h
    y = t - 0.359 * (t - z)
    nodes = [
        (l, z + 0.872 * h),
        (mix(l, r - d, 0.61), z + 0.872 * h + 0.208 * (y - z), r - d, mix(z, y, 0.645), r - d, y),
        (r - d - 0.327 * span, y + 0.243 * (t - y)),
        (r - d - 0.327 * span + 0.42 * d, t),
        (r - 0.178 * span, t - 0.135 * (t - y), r, t - 0.448 * (t - y), r, y),
        (r, mix(y, z, 0.404), mix(l, r, 0.684), z + 0.243 * (y - z), l + 0.524 * d, z),
    ]
    contours = [path(*nodes)]
    if high:
        contours = transform(contours, xx=-1, yy=-1, x=w, y=0.751 * b.cap)
    return w, contours


def _rate(b, ref, n):
    # Set the pitch from the nominal nib so grade never changes advance.
    # A thin diamond and a heavy diamond each get their own clearance.
    base = 0.655 * ref.w + 1.24 * ref.v
    pitch = 0.211 * ref.w + 0.841 * ref.v
    w = base + (n - 1) * pitch
    d = min(74 + 0.969 * b.v, 0.849 * pitch, 0.341 * base)
    height = 72 + 0.993 * b.v
    t = 0.974 * b.cap
    z = -0.013 * b.cap
    x = 0.297 * base
    edge = 0.169 * base + 0.085 * (ref.v - b.v)
    slash = bar(edge, z, base - edge, t, 0.891 * b.v)
    dots = [diamond(x, t - 0.491 * height, d, height)]
    for i in range(n):
        dots.append(diamond(base - x + pitch * i, z + 0.491 * height, d, height))
    return w, [slash, *dots]


def mark(ch, b, ref):
    if ch == "،":
        return _comma(b, ref)
    if ch in "٫٬":
        return _separator(b, ref, ch == "٬")
    return _rate(b, ref, "٪؉؊".index(ch) + 1)
