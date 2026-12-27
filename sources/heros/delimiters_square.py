"""Straight fences, marked square brackets and tortoise shells."""

from drawing import bar, path, rect, transform


def _bars(b):
    n = {'|': 1, '‖': 2, '⦀': 3}[b.ch]
    v = b.pen(28, 154 if n == 1 else 120)
    span = b.span
    if n == 1:
        return [rect((span - v) / 2, 0, (span + v) / 2, b.h)]
    pitch = (span - v) / (n - 1)
    return [rect(i * pitch, 0, i * pitch + v, b.h) for i in range(n)]


def _bracket(b):
    w, z, role = b.span, b.h, b.piece
    t = b.pen(27, 159)
    h = b.pen(24, 141)
    if role == 'x':
        return [rect(0, 0, t, z)]
    top = role != 'b' and b.ch != '⌊'
    foot = role != 't' and b.ch != '⌈'
    marked = b.ch == '⦋' and foot
    d = 0.76 * h
    low = d + 62 * b.grow**0.41 if marked else 0
    a = [(0, low), (0, z)]
    if top:
        a += [(w, z), (w, z - h), (t, z - h)]
    else:
        a += [(t, z)]
    if foot:
        a += [(t, low + h), (w, low + h), (w, low)]
    else:
        a += [(t, low)]
    out = [path(*a)]
    if marked:
        out.append(rect(0, 0, w, d))
    if (b.ch == '⦍' and top) or (b.ch == '⦏' and foot):
        tick = bar(0.759 * t, 0.735 * h, t + 0.724 * (w - t), h + 0.64 * (w - t), b.pen(21, 83))
        out += transform([tick], yy=-1, y=z) if top and b.ch == '⦍' else [tick]
    return out


def _white(b):
    # The single counter is continuous between the two rails. Cut it
    # open at the assembly joins, retaining a through-channel.
    w, z = b.span, b.h
    v = b.pen(24, 118)
    h = b.pen(23, 103)
    x = 0.638 * (w - v)
    if b.piece == 'x':
        return [rect(0, 0, v, z), rect(x, 0, x + v, z)]
    if b.piece:
        out = [
            path(
                (0, z),
                (0, 0),
                (w, 0),
                (w, h),
                (x + v, h),
                (x + v, z),
                (x, z),
                (x, h),
                (v, h),
                (v, z),
            )
        ]
        return transform(out, yy=-1, y=z) if b.piece == 't' else out
    return [
        path((0, 0), (0, z), (w, z), (w, z - h), (x + v, z - h), (x + v, h), (w, h), (w, 0)),
        path((v, h), (v, z - h), (x, z - h), (x, h), hole=True),
    ]


def _shell(b):
    # The heavy tortoise shell has a solid black upright and genuinely
    # tapering ends. The light one keeps a slim diagonal of even colour.
    heavy = b.ch == '⦗'
    w, z = b.span, b.h
    v = b.pen(26, 136)
    t = 0.571 * w + 0.358 * v if heavy else v
    tip = 0.845 * v
    d = (279 if heavy else 198) * (1 + 0.413 * (b.grow - 1))
    if b.piece == 'x':
        return [rect(0, 0, t, z)]
    if b.piece:
        out = [path((0, z), (0, d), (w - tip, 0), (w, 0), (t, d + 0.064 * v), (t, z))]
        return transform(out, yy=-1, y=z) if b.piece == 't' else out
    return [
        path(
            (0, d),
            (0, z - d),
            (w - tip, z),
            (w, z),
            (t, z - d - 0.064 * v),
            (t, d + 0.064 * v),
            (w, 0),
            (w - tip, 0),
        )
    ]


def _hollow_shell(b):
    v = b.pen(25, 99)
    w, z = b.span, b.h
    d = 199 * (1 + 0.422 * (b.grow - 1))
    x = 0.691 * w - 0.441 * v
    tip = v * 0.972
    j = (w - x - v) * d / (w - tip)

    def edge(y):
        return d * (1 - y / (w - tip)) + v * 0.879

    p, q = edge(v), edge(x)
    if b.piece == 'x':
        return [rect(0, 0, v, z), rect(x, 0, x + v, z)]
    if b.piece:
        out = [
            path(
                (0, z),
                (0, d),
                (w - tip, 0),
                (w, 0),
                (x + v, j),
                (x + v, z),
                (x, z),
                (x, q),
                (v, p),
                (v, z),
            )
        ]
        return transform(out, yy=-1, y=z) if b.piece == 't' else out
    return [
        path(
            (0, d),
            (0, z - d),
            (w - tip, z),
            (w, z),
            (x + v, z - j),
            (x + v, j),
            (w, 0),
            (w - tip, 0),
        ),
        path((v, p), (x, q), (x, z - q), (v, z - p), hole=True),
    ]


def square_fence(b):
    if b.ch in '|‖⦀':
        return _bars(b)
    if b.ch == '⟦':
        return _white(b)
    if b.ch in '❲⦗':
        return _shell(b)
    if b.ch == '⟬':
        return _hollow_shell(b)
    return _bracket(b)
