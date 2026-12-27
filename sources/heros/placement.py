"""Optical attachment points and component placement at all source masters."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from alphabet import FRAKTUR, HANDS, PEN_STYLES, SLANT
from lattice import GRID, SIZE, Masters, across_grades, contour_samples, shared_width
from roundhand import Pen, extra_left

ZERO = np.zeros(SIZE, dtype=np.float32)
HEAD_SHIFT = {'ι': -45, 'η': -18, 'υ': -27, 'ε': -8, 'Α': 49, 'Ε': 22, 'Ρ': 33}
TEXT_SHIFT = {
    'a': -0.013,
    'c': 0.021,
    'n': 0.021,
    'o': 0,
    'r': -0.05,
    's': 0.011,
    'u': -0.019,
    'w': -0.005,
    'z': -0.014,
    'i': 0,
    'j': 0,
    'α': -0.03,
    'ε': 0.046,
    'ι': 0,
    'υ': -0.004,
    'η': 0.012,
    'ω': 0,
    'Α': 0,
    'Λ': 0,
    'Ω': 0,
    'У': 0.035,
    'б': 0.03,
    # Above Bulgarian ъ the leftward flag is too far from the optical
    # centre. Set a stress mark over the whole letter, as on а and о.
    'ъ': 0,
    'Ъ': 0,
}


@lru_cache(maxsize=32)
def slant_values(style, level):
    pens = [Pen('Α', style, m, level) for m in GRID]
    return np.array([p.slant for p in pens]), np.array([p.scale for p in pens])


def attached_accents(masters, spec):
    """Match the roots of combining marks to the alternate Latin outlines.

    Use the same point on the same curve across all 72 masters. A hook
    follows the foot of a Fraktur A or the bowl of a Script o even where
    the optical centre of the base falls in white space.
    """
    if not spec:
        return None
    c = spec.char
    if spec.style == 'mark' and not spec.variant and c in ('\u0327', '\u0328', '\u031b'):
        # The first edge is the flat end of the hook or the horn. Seat
        # it just inside the other outline to allow for grid rounding.
        x, y = masters.coords[:, :2].mean(axis=1).T
        return {c: (x + 13, y) if c == '\u031b' else (x, y - 11)}
    if spec.style not in HANDS or spec.position or len(c) != 1:
        return None
    if c not in 'AaEeIiıOoUuCcDdGgHhKkLlNnRrSsTt':
        return None
    data = contour_samples(masters, horizontal=True)
    x, y = data[:, :, 0], data[:, :, 1]
    left, low = x.min(axis=1), y.min(axis=1)
    span, height = np.ptp(x, axis=1), np.ptp(y, axis=1)

    def edge(horizontal, vertical, bias):
        dx = x - (left + horizontal * span)[:, None]
        dy = y - (low + vertical * height)[:, None]
        index = (dx * dx + bias * dy * dy).mean(axis=0).argmin()
        return x[:, index].copy(), y[:, index].copy()

    joints = {}
    if c in 'AaEeIiıOoUu':
        # The hook under a round base turns a little right of centre.
        foot = 0.63 if c in 'OoUe' else 0.85
        joints['\u0328'] = edge(foot, -0.035, 5)
    if c in 'Nn':
        # The Marshallese cedilla sits free between the two stems.
        near = y < (low + 0.1 * height)[:, None]
        x0 = np.min(x, where=near, initial=1e5, axis=1)
        x1 = np.max(x, where=near, initial=-1e5, axis=1)
        joints['\u0327'] = ((x0 + x1) / 2, low - 43)
    elif c in 'CcDdEeGgHhKkLlRrSsTt':
        joints['\u0327'] = edge(0.5, -0.04, 5)
    if c in 'OoUu':
        # On a looped o the pen exits high on the right. Place the horn
        # on the bowl, clear of the exit and the beginning of the next n.
        horn_x, horn_y = (
            edge(0.93, 0.99, 1.3) if spec.style in PEN_STYLES else edge(0.84, 1.07, 1.3)
        )
        if c == 'u' and spec.style in FRAKTUR:
            horn_x -= 12  # Clear the diamond of i in a condensed ưi.
        joints['\u031b'] = horn_x, horn_y
    return joints


@dataclass
class Frame:
    width: np.ndarray
    x0: np.ndarray
    y0: np.ndarray
    x1: np.ndarray
    y1: np.ndarray
    top: np.ndarray
    bottom: np.ndarray
    left: np.ndarray
    right: np.ndarray
    foot: np.ndarray
    slant: np.ndarray
    joints: dict | None = None

    @property
    def mid(self):
        return (self.x0 + self.x1) * 0.5

    @property
    def span(self):
        return self.x1 - self.x0

    @property
    def height(self):
        return self.y1 - self.y0

    @classmethod
    def measure(cls, masters, spec=None, italic=False):
        width = masters.width.astype(np.float32)
        coords = masters.coords.astype(np.float32)
        x, y = coords[:, :, 0], coords[:, :, 1]
        x0, y0 = x.min(axis=1), y.min(axis=1)
        x1, y1 = x.max(axis=1), y.max(axis=1)
        height = y1 - y0
        high = y >= (y1 - np.minimum(0.307 * height, 202))[:, None]
        low = y <= (y0 + 0.242 * height)[:, None]
        left = np.min(x, where=high, initial=1e5, axis=1)
        right = np.max(x, where=high, initial=-1e5, axis=1)
        # A polygon edge of A or V can run uninterrupted from baseline
        # to cap. Counting points alone misses the edge beside the accent.
        threshold = (y1 - np.minimum(0.307 * height, 202))[:, None]
        nxt = np.arange(1, x.shape[1] + 1)
        for end, start in zip(masters.ends, (0,) + tuple(k + 1 for k in masters.ends[:-1])):
            nxt[end] = start
        tx, ty = x[:, nxt], y[:, nxt]
        crossing = high != high[:, nxt]
        dx = np.divide((tx - x) * (threshold - y), ty - y, out=np.zeros_like(y), where=crossing)
        left = np.minimum(left, np.min(x + dx, where=crossing, initial=1e5, axis=1))
        right = np.maximum(right, np.max(x + dx, where=crossing, initial=-1e5, axis=1))
        foot = np.max(x, where=low, initial=-1e5, axis=1)
        slope = ZERO
        c = spec.char if spec else ''
        if spec and spec.style in PEN_STYLES:
            slope, scale = slant_values(spec.style, spec.level)
            credit = np.array([extra_left(c, spec.style, m, spec.level) for m in GRID])
            centre_x = 0.5 * (width + credit)
            top = centre_x + slope * (y1 - 230) + scale * HEAD_SHIFT.get(c, 0)
            bot = centre_x + slope * (y0 - 230)
        else:
            if spec and spec.sloped(italic):
                slope = ZERO + SLANT
            elif spec and spec.style == 'double-struck-italic':
                slope = ZERO + 0.205
            u = x - y * slope[:, None]

            def centre(mask):
                return 0.5 * (
                    np.max(u, where=mask, initial=-1e5, axis=1)
                    + np.min(u, where=mask, initial=1e5, axis=1)
                )

            top = centre(high) + slope * y1
            bot = centre(low) + slope * y0
            if spec and spec.style in ('text', 'smallcaps', 'monospace') and c in TEXT_SHIFT:
                body = (u.min(axis=1) + u.max(axis=1)) * 0.5
                top = body + slope * y1 + TEXT_SHIFT[c] * (x1 - x0)
            if c in 'ιıȷїіј' and spec and spec.style == 'text':
                top = centre(high) + slope * y1
            if c == 'ι' and spec and 'fraktur' in spec.style:
                top = width * 0.46
            if c in 'AΑЛΛΔ' and spec and spec.style in ('text', 'smallcaps'):
                top = centre(high) + slope * y1
            if spec and spec.style in ('mark', 'diacritics', 'titlo', 'arrows', 'stretch'):
                top = bot = (x0 + x1) * 0.5
        return cls(
            width,
            x0,
            y0,
            x1,
            y1,
            top,
            bot,
            left,
            right,
            foot,
            slope,
            attached_accents(masters, spec),
        )

    def translated(self, x, y):
        return Frame(
            self.width,
            self.x0 + x,
            self.y0 + y,
            self.x1 + x,
            self.y1 + y,
            self.top + x,
            self.bottom + x,
            self.left + x,
            self.right + x,
            self.foot + x,
            self.slant,
        )

    def union(self, other):
        high = other.y1 > self.y1
        low = other.y0 < self.y0
        return Frame(
            self.width,
            np.minimum(self.x0, other.x0),
            np.minimum(self.y0, other.y0),
            np.maximum(self.x1, other.x1),
            np.maximum(self.y1, other.y1),
            np.where(high, other.top, self.top),
            np.where(low, other.bottom, self.bottom),
            np.minimum(self.left, other.left),
            np.maximum(self.right, other.right),
            np.where(low, other.foot, self.foot),
            self.slant,
        )


GAP = np.array([({6: 52, 14: 46, 72: 40}[o] + (3 if w >= 705 else 0)) for w, d, g, o in GRID])
CAP = np.array([729 if d == 100 else 722 for w, d, g, o in GRID])


def component_frame(master, parts):
    frame = parts[0].translated(*master.coords[:, 0].T)
    for i, part in enumerate(parts[1:], 1):
        frame = frame.union(part.translated(*master.coords[:, i].T))
    frame.width = master.width.astype(np.float32)
    return frame


def position(composite, frames, recipes):
    """Fit the entire cluster, then assign grade-independent advance room."""
    root = composite.root
    base = frames[composite.base]
    spec = recipes[composite.base]
    left = ZERO
    extra = ZERO
    anchored = base
    offsets = [(ZERO, ZERO)]
    for name, kind in composite.marks:
        mark = frames[name]
        char = recipes[name].char
        if kind == 'above':
            y = anchored.y1 + GAP - mark.y0
            if anchored is not base:
                y = anchored.y1 + 30 - mark.y0
            ref = base.top if anchored is base else anchored.top
            x = ref + base.slant * (y + 0.5 * (mark.y0 + mark.y1) - anchored.y1) - mark.mid
            if char in ('\u0301', '\u0300'):
                x += mark.span * (0.087 if char == '\u0301' else -0.087)
            if root in 'iIjıιΙіІјӀӏ' and spec.style in ('text', 'smallcaps'):
                pivot = 192 if spec.style == 'smallcaps' else 236
                shear = base.slant * (y + 0.5 * (mark.y0 + mark.y1) - pivot)
                # If two dots are broader than the stem's cell, clipping
                # alone would push both dots into the preceding letter.
                half = across_grades(np.maximum(0, (mark.span - base.width) * 0.5 + 16))
                left = np.maximum(left, half)
                extra = np.maximum(extra, half)
                x = np.clip(
                    x, 13 - mark.x0 + shear - half, base.width - 13 - mark.x1 + shear + half
                )
            if root == 'ι' and spec.style in ('double-struck', 'fraktur', 'bold-fraktur'):
                left = np.maximum(left, across_grades(np.maximum(0, 14 - mark.x0 - x)))
                extra = np.maximum(
                    extra, across_grades(np.maximum(0, 14 + x + mark.x1 - base.width))
                )
            if root == 'ι' and spec.style in PEN_STYLES:
                # The wider breathing and tone clusters of iota need
                # their own fit even after the mark has been condensed.
                _, scale = slant_values(spec.style, spec.level)
                half = across_grades(np.maximum(0, (mark.span - base.width) * 0.5 + 45 * scale))
                left = np.maximum(left, half)
                extra = np.maximum(extra, half)
            if char.startswith('\u0302') and len(char) == 2 and char[1] != '\u0303':
                x -= 0.104 * mark.span
        elif kind == 'below':
            y = base.y0 - GAP - mark.y1
            x = base.bottom + base.slant * (y + 0.5 * (mark.y0 + mark.y1) - base.y0) - mark.mid
            if char == '\u0345' and root in 'Αα':
                x += 0.023 * base.span
            if char == '\u0345' and root == 'η' and spec.style != 'smallcaps':
                # The iota belongs beside the descender of eta, not below it.
                y = -GAP - mark.y1
                x = (
                    0.384 * base.width
                    + base.slant * (y + 0.5 * (mark.y0 + mark.y1) - 230)
                    - mark.mid
                )
                if spec.style in PEN_STYLES:
                    left = np.maximum(left, 58)
        elif kind in ('ogonek', 'centre-ogonek', 'cedilla'):
            y = base.y0
            x = base.bottom
            if kind == 'ogonek':
                if root in 'AaEe' and (root != 'e' or spec.style == 'smallcaps'):
                    x = base.foot - mark.right + 14
                    if root == 'a' and spec.style == 'text':
                        # The terminal stands on the baseline. Anchoring the
                        # hook to the bowl's overshoot opens a gap in Bold.
                        y = ZERO
                elif root == 'u' and spec.style != 'smallcaps':
                    # Use the flat foot. A hook on the round underside can
                    # bridge the narrow gap between the curve and the stem.
                    x = base.foot - mark.right + 14
                    y = ZERO
                elif root in 'iI':
                    x = base.foot - mark.right + 14
                elif root in 'euU':
                    x = base.bottom + 0.142 * base.span
                    y = base.y0 + 0.047 * base.height
                elif root in 'Oo':
                    x = base.bottom + 0.126 * base.span
                    y = base.y0 + 0.023 * base.height
            elif kind == 'cedilla' and root in 'Nn':
                # The Marshallese cedilla is centred beneath the pair of
                # posts. Separate the hook cleanly from the sloping N leg.
                x = base.bottom - 11
                y = -GAP * 0.683 - mark.y1
            elif kind == 'centre-ogonek' and root == 'a':
                # Navajo ą connects to the bottom of the bowl. Its optical
                # middle is left of the terminal's contribution to the box.
                x = base.bottom - 0.104 * base.span
                y = base.y0 + 3
            x = x - 16 if 'ogonek' in kind else x
        elif kind == 'left':
            # Allow the mark to tuck into the white above a Greek capital's
            # left leg. A swash below the tone must not dictate its spacing.
            y = np.minimum(base.y1, CAP) + 3 - mark.y1
            x = base.left - mark.x1 - 34
            # A tone before a script capital must also clear the overhang
            # of the preceding pen stroke, especially in pairs like ΙῪ.
            overhang = base.slant * 414 + 20 if spec.style in PEN_STYLES else base.slant * 407
            left = across_grades(np.maximum(0, 21 - mark.x0 - x + overhang))
        elif kind == 'post':
            y = CAP - mark.y1
            x = base.right + 40 - mark.x0
            extra = across_grades(np.maximum(0, x + mark.x1 + 20 - base.width))
        elif kind == 'adscript':
            x = base.width - mark.x0 + 8
            y = -mark.y0
            extra = across_grades(x + mark.x1 + 26 + base.slant * 100 - base.width)
        elif kind == 'horn':
            y = base.y1 - mark.y0 - 0.134 * base.height
            attach = 0.812 if root in 'oO' else 0.918
            x = base.x0 + attach * base.span - mark.x0
            extra = across_grades(np.maximum(0, x + mark.x1 + 16 - base.width))
        else:
            raise ValueError(f'Unknown mark placement {kind!r}')
        offsets.append((x, y))
        if kind == 'above':
            anchored = anchored.union(mark.translated(x, y))
    width = shared_width(base.width + np.rint(left) + np.rint(extra))
    values = np.asarray(offsets, dtype=np.float32).transpose(2, 0, 1)
    values[:, :, 0] += np.rint(left)[:, None]
    coords = np.rint(values).astype(np.int16)
    masters = Masters(coords, width, (), b'')
    return masters, component_frame(masters, [frames[n] for n in composite.names])
