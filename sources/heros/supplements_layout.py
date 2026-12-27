"""Text proportions and spacing for supplementary symbols."""

from dataclasses import replace
from math import copysign, pi, tan

from drawing import bounds, mix, transform
from geom import Glyph
from proportions import box, colour
import figures
import latin
import punctuation


SLANT = tan(pi / 15)


class Frame:
    def __init__(self, master, level, advance, italic):
        i, v, h, xh, cap, desc, dark, over, wide, ops, delta = colour(master, 'text', level)
        self.master, self.level, self.italic = master, level, italic
        self.narrow = master[1] == 62.5
        self.v, self.h, self.cap, self.xh = v, h, cap, xh
        self.delta, self.optical, self.index = delta, ops, i
        self.nominal = advance
        self.pressure = (v - 17) / (160 if self.narrow else 182)
        self.scale = (0.951, 1, 1.052, 1.089)[i] * (0.846 if self.narrow else 1)
        self.scale *= 1 + 0.025 * ops + (0, 0.032, 0.054)[level]
        self.tracking = {1: 11, 0: 0, -1: -6}[ops] + (0, 12, 21)[level]
        self.w = round(advance * self.scale + 2 * self.tracking)
        self.sx = self.scale
        if delta:
            step = max(0.00123 * abs(delta), 1.51 / max(68, advance * 0.5 - 51))
            self.sx *= 1 + copysign(step, delta)
        self.sy = cap / 729

    def pen(self, thin=25, black=148):
        return mix(thin, black, self.pressure)

    def small_frame(self, ch):
        frame = box(ch, 'text', self.master, self.level, italic=self.italic)
        # Scaled text needs a little more ink than the full capitals,
        # particularly in the smaller of the two thin masters.
        gain = 13 * (1 - self.pressure)
        return replace(frame, v=frame.v + gain, h=frame.h + gain)

    def text(self, ch, small=False):
        """Unslanted curves for the lettering inside an abbreviation."""
        if ch in punctuation.CHARS:
            frame = punctuation._frame(ch, self.master, self.level, self.italic)
            return punctuation._outline(ch, frame)
        frame = (
            self.small_frame(ch)
            if small
            else box(ch, 'text', self.master, self.level, italic=self.italic)
        )
        if ch.isdigit():
            return figures.digit(ch, frame)
        return latin.capital(ch, frame) if ch.isupper() else latin.small(ch, frame)

    def finish(self, ch, cs, *, slant=SLANT, pivot=258):
        incline = slant if self.italic else 0
        out = transform(
            cs,
            xx=self.sx,
            xy=incline * self.sy,
            yy=self.sy,
            x=self.w / 2 - incline * pivot * self.sy,
        )
        return Glyph(ch, self.w, out)


def fit(cs, l, b, r, t):
    left, bottom, right, top = bounds(cs)
    sx, sy = (r - l) / (right - left), (t - b) / (top - bottom)
    return transform(cs, xx=sx, yy=sy, x=l - left * sx, y=b - bottom * sy)
