"""The Devanagari pen, optical spacing and headline across the grid."""

from itertools import product

import numpy as np

from lattice import GRID, Masters, shared_width


# Native locations are normalized coordinates. The two faces have
# identical Devanagari outlines, including each corner of this rectangle.
CORNERS = tuple(product((0, -1, 1), (0, -1)))


def profile(master):
    weight, width, grade, size = master
    i = (100, 400, 705, 900).index(weight)
    # Use the source's native Thin and Black stroke trajectories.
    # Leave space for grade at both ends, especially in the bottom stacks.
    spacing = (-1, 0, 0.61, 1)[i]
    pen = (-0.961, 0, 0.577, 0.852)[i]
    if grade < 0:
        pen -= (0.046, 0.307, 0.171, 0.142)[i]
    if grade > 0:
        pen += (0.238, 0.207, 0.158, 0.067)[i]
    if size == 6:
        pen += (0.142, 0.083, 0.061, 0.043)[i]
        return spacing, pen, 1.036, 638 / 622
    if size == 72:
        pen -= (0.039, 0.093, 0.064, 0.048)[i]
        return spacing, pen, 0.983, 616 / 622
    return spacing, pen, 1, 1


def blend(weights):
    """Interpolate either side of Regular, keeping the native width master."""
    return np.array(
        [
            [
                (1 - abs(t) if w == 0 else max(0, t * w)) if (width == 100) == (d == 0) else 0
                for w, d in CORNERS
            ]
            for t, (_, width, _, _) in zip(weights, GRID)
        ]
    )


SPACING, PEN, X, Y = np.array([profile(m) for m in GRID]).T
ADVANCE = blend(SPACING)
STROKE = blend(PEN)
DARK = np.maximum(0, PEN)
NARROW = np.array([d == 62.5 for w, d, g, o in GRID])


# Parent and child need one common advance when the child carries the
# entire headline. In the native Black the half ja's own advance shrank
# below that of the Regular while the dotted version widened by 65 units.
_ADVANCES = {
    "uni091C094D": (572, 418, 524, 391, 637, 489),
    "uni095B094D": (572, 418, 524, 391, 637, 489),
    "uni091C094D.alt": (572, 433, 524, 381, 688, 490),
    "jjdeva": (572, 418, 516, 401, 632, 489),
    "uni091E094D093C": (530, 403, 489, 360, 618, 485),
    "uni092C094D094D0930093C": (401, 292, 329, 248, 434, 331),
    "uni0935094D094D0930093C": (392, 278, 319, 240, 403, 301),
    "uni09300942093C": (777, 609, 711, 536, 882, 718),
}
_LOWER = np.array((551, 554, 596, 596, 484, 489))
_BOTTOM = np.rint((STROKE @ _LOWER) * Y)
_TOP = np.rint(622 * Y)


def headline(name, source, coords, width):
    """Align the top and underside. Keep open the intentional breaks
    before independent vowels and letterforms with a separate left loop.
    """
    if not width[0] or name == "uni093D":
        return
    x, y = source.coords[0].T
    if not (y == 622).any() or not (y == 551).any():
        return
    for level, line in ((_BOTTOM, _LOWER), (_TOP, np.full(len(CORNERS), 622))):
        at = np.max(np.abs(source.coords[:, :, 1] - line[:, None]), axis=0) <= 2
        coords[:, at, 1] = level[:, None]
    # At a vertical cut the top and bottom points share an x. Project
    # the outgoing edge at least 12 units into the next advance.
    start = 0
    for end in source.ends:
        for i in range(start, end + 1):
            j = i + 1 if i < end else start
            if {y[i], y[j]} != {551, 622} or abs(x[i] - x[j]) > 1:
                continue
            if x[i] < 15:
                coords[:, [i, j], 0] = np.minimum(coords[:, i, 0], 0)[:, None]
            elif x[i] >= source.width[0] - 10:
                right = np.maximum(width + 12, coords[:, i, 0])
                coords[:, [i, j], 0] = right[:, None]
        start = end + 1


def scales(name, advance):
    advance = _ADVANCES.get(name, advance)
    width = shared_width((ADVANCE @ advance) * X)
    sx = width / (STROKE @ advance) if width[0] else X
    return width, sx


def points(coords, matrix=STROKE):
    return (matrix @ coords.reshape(len(CORNERS), -1)).reshape(len(GRID), -1, 2)


def fit(name, source, components):
    from devanagari_details import refine

    width, sx = scales(name, source.width)
    coords = points(source.coords)
    refine(name, source, components, coords)
    coords[:, :, 0] *= sx[:, None]
    coords[:, :, 1] *= Y[:, None]
    if not components:
        headline(name, source, coords, width)
    return Masters(np.rint(coords).astype(np.int16), width, source.ends, source.flags)
