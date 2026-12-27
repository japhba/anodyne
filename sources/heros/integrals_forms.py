"""One- through four-stem integrals, display forms and assembly pieces."""

from drawing import path, rect, transform
from geom import Glyph
from relations_layout import Frame, circle
from integrals_marks import on_stem, pole


def summation(width, height, t, *, point=None):
    """The two diagonals meet slightly above the midline of the arms."""
    a, b = width / 2, height / 2
    m = 0.029 * height
    x = 0.043 * width if point is None else point - 0.69 * t
    # The upper arm is inset slightly. The long lower arm forms the foot.
    return path(
        (-a, -b),
        (-a, -b + 0.77 * t),
        (x - 0.68 * t, m),
        (-0.98 * a, b - 0.78 * t),
        (-0.98 * a, b),
        (0.91 * a, b),
        (0.91 * a, b - t),
        (-0.98 * a + 1.53 * t, b - t),
        (x + 0.69 * t, m),
        (-a + 1.48 * t, -b + t),
        (a, -b + t),
        (a, -b),
    )


def _opposite(nodes):
    return [tuple(-v for v in node) for node in nodes]


class Form:
    """Draw about the centre of the integral, with no change of scale in y."""

    def __init__(self, spec, master):
        self.spec = spec
        self.c = spec.char
        self.big = big = spec.display
        w, d, _, o = master
        f = self.frame = Frame(master, spec.level)
        normal = Frame((w, d, 0, o), spec.level)
        self.normal = normal
        self.scale = f.scale
        self.h = 1158.5 if big else 565.5
        self.centre = 327.5
        if self.c == '⨕' and not big:
            self.h, self.centre = 567, 328
        self.lean = 0 if spec.upright else (0.093 if big else 0.169) * self.scale
        # The grade affects the shape of the hook, but not the pitch of
        # repeated stems or the distance between the outside sidebearings.
        factor = (1.59 if big else 1.26) * (1, 1.10, 1.16)[spec.level]
        self.t = factor * f.stroke(0.89)
        nominal = factor * normal.stroke(0.89)
        reference = 106 if big else 84
        self.nominal = nominal
        length = (371.5 if big else 271) if spec.upright else (475 if big else 367)
        length += (0, 51, 72)[spec.level]
        if self.c == '⨋' and not big:
            length = min(length, 345)
        self.tip = length * self.scale + 0.25 * (self.t - reference)
        self.pitch = (412 if big else 339) * self.scale + 0.85 * (nominal - reference)
        self.spread = (spec.count - 1) * self.pitch
        # An arrow on the rim has to clear the cell, especially in the
        # compact upright alphabet.
        extra = 0
        if self.c in '∱∲∳⨑':
            extra = (94 if big else 155) if spec.upright else 0
            extra += 0.91 * max(0, nominal - reference)
        if self.c == '⨗' and spec.upright:
            extra = 64 if big else 112
        if self.c == '⨋':
            extra = (1050 if big else 718) - 2 * length
        self.advance = round(
            (2 * length + extra) * self.scale
            + self.spread
            + 0.50 * (nominal - reference)
            + 102
            + normal.small * 12
            + (0, 25, 63)[spec.level]
        )

    def correction(self):
        if self.spec.upright or self.spec.part or self.c in '⨊⨋':
            return 0
        if self.big:
            value = (444 if self.c == '⨜' else 500) - (self.spec.count - 1) * 60
        else:
            value = (274, 299, 317)[self.spec.level] - (self.spec.count - 1) * 40
            # At text size tuck the lower limit closer to the descending
            # stem. A repeated integral already has a shorter open side.
            if self.spec.count == 1:
                value += 30
        return round(value * self.scale + self.normal.small * 3)

    def hook(self):
        """One straight stem section and the broad, forward-cut upper hook."""
        s, t, h = self.lean, self.t, self.h
        end = self.tip
        start = 471 if self.big else 222
        a, b = s * start - t / 2, s * start + t / 2
        # Keep the inner end of the cut broad even in a small size.
        turn = (0.89 if self.big else 0.92) * t
        d = (143 if self.big else 107) * self.scale
        drop = (39 if self.big else 27) + 0.014 * (t - 84)
        crest = end - d
        inside = crest + 0.06 * t
        dy = h - start
        y = h - turn
        finish = end - 0.38 * turn
        space = finish - inside
        # The first and last control follow the sloping stem exactly.
        return [
            (a, start),
            (a + 0.56 * s * dy, start + 0.56 * dy, crest - 0.59 * (crest - a), h, crest, h),
            (crest + 0.37 * d, h, end - 0.31 * d, h - 0.42 * drop, end, h - drop),
            (finish, h - drop - 0.83 * turn),
            (finish - 0.31 * space, y - 0.27 * drop, inside + 0.37 * space, y, inside, y),
            (
                inside - 0.63 * (inside - b),
                y,
                b + 0.57 * s * (y - start),
                start + 0.57 * (y - start),
                b,
                start,
            ),
        ]

    def stems(self):
        half = self.hook()
        core = [path(*half, *_opposite(half))]
        return [
            k
            for i in range(self.spec.count)
            for k in transform(core, x=i * self.pitch - self.spread / 2)
        ]

    def assembly(self):
        f = self.frame
        t = 1.26 * f.stroke(0.89)
        nominal = 1.26 * self.normal.stroke(0.89)
        # One period must leave air between the inside hooks. It is
        # common to all three pieces and both writing directions.
        pitch = 259 * self.scale + 0.73 * (nominal - 84)
        spread = (self.spec.count - 1) * pitch
        self.advance = round(
            370 * self.scale + 0.28 * (nominal - 84) + spread + 102 + self.normal.small * 12
        )
        self.centre = 0
        if self.spec.part == 'x':
            core = [rect(-t / 2, 0, t / 2, 1362)]
        else:
            # The straight runs are precisely the length of the MATH
            # connectors. Only the remaining 184 units form the hook.
            h = 1475 if self.spec.part == 't' else 1362
            y = h - 184
            end = 185 * self.scale + 0.14 * (t - 84)
            crest = 0.62 * end
            inside = crest + 0.06 * t
            bar = 0.82 * t
            core = [
                path(
                    (-t / 2, 0),
                    (-t / 2, y),
                    (-t / 2, y + 120, crest - 0.69 * (crest + t / 2), h, crest, h),
                    (crest + 0.17 * end, h, 0.91 * end, h - 4, end, h - 10),
                    (end, h - bar - 10),
                    (0.91 * end, h - bar - 4, inside + 0.14 * end, h - bar, inside, h - bar),
                    (
                        inside - 0.67 * (inside - t / 2),
                        h - bar,
                        t / 2,
                        y + 0.64 * (184 - bar),
                        t / 2,
                        y,
                    ),
                    (t / 2, 0),
                )
            ]
            if self.spec.part == 'b':
                core = transform(core, xx=-1, yy=-1, y=h)
        return [
            k for i in range(self.spec.count) for k in transform(core, x=i * pitch - spread / 2)
        ]

    def modulo(self):
        self.centre = 322
        ratio = 1.4 if self.big else 1
        self.advance = round(969 * ratio * self.scale + self.normal.small * 12)
        width = 848 * ratio * self.scale + 0.55 * (self.frame.t - 71)
        t = 1.21 * ratio * self.frame.stroke(0.63)
        sign = summation(width, 1080 * ratio, t)
        r = 0.268 * width + 0.43 * (t - 81 * ratio)
        return [sign] + circle(0.037 * width, 32 * ratio, 2 * r, 0.90 * t)

    def draw(self, name):
        if self.spec.part:
            cs = self.assembly()
        elif self.c == '⨊':
            cs = self.modulo()
        elif self.c in '⨒⨓⨔⨕':
            cs = pole(self)
        else:
            cs = self.stems()
            if self.c == '⨋':
                h = 1370 if self.big else 738
                t = (1.42 if self.big else 1.16) * self.frame.stroke(0.54)
                cs.append(
                    summation(
                        (1000 if self.big else 694) * self.scale,
                        h,
                        t,
                        point=self.lean * 0.029 * h + 0.18 * t,
                    )
                )
            elif self.c not in '∫∬∭⨌':
                cs.extend(on_stem(self))
        return Glyph(
            name,
            self.advance,
            transform(cs, xx=-1 if self.spec.rtl else 1, x=self.advance / 2, y=self.centre),
        )
