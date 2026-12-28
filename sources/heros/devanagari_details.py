"""Drawing corrections for the native Devanagari outlines and stacks."""

import numpy as np

from devanagari_design import DARK, NARROW, PEN, STROKE, blend, points


def stroke(m, coords, index):
    start = m.ends[index - 1] + 1 if index else 0
    return coords[:, start : m.ends[index] + 1]


def translate(part, dx=0, dy=0):
    part[:, :, 0] += np.asarray(dx).reshape(-1, 1)
    part[:, :, 1] += np.asarray(dy).reshape(-1, 1)


def scale(part, x=1, y=1):
    centre = (part.min(axis=1, keepdims=True) + part.max(axis=1, keepdims=True)) * 0.5
    part -= centre
    part[:, :, 0] *= np.asarray(x).reshape(-1, 1)
    part[:, :, 1] *= np.asarray(y).reshape(-1, 1)
    part += centre


def open_body(m, coords, amount):
    """Use a lighter pen below the headline in densely stacked conjuncts."""
    k = blend(PEN - DARK * amount)
    adjusted = points(m.coords, k)
    if m.width[0]:
        adjusted[:, :, 0] *= ((STROKE @ m.width) / (k @ m.width))[:, None]
    # The upper and lower edges must match adjacent letters exactly.
    edges = np.isin(m.coords[0, :, 1], (551, 622))
    adjusted[:, edges, 1] = coords[:, edges, 1]
    coords[:] = adjusted


def underline(name, m, coords):
    bar, bow = [stroke(m, coords, j) for j in (0, 1)]
    if name == "uni097E":
        scale(bar, y=1 - 0.11 * DARK)
        gap = 22 + 8 * DARK
    else:
        # Keep the short rule above the shirorekha. Raise the bottom
        # of the bowl to make room while retaining the cap of the mark.
        delta = 20 * DARK
        low = bow[:, :, 1].min(axis=1, keepdims=True)
        high = bow[:, :, 1].max(axis=1, keepdims=True)
        bow[:, :, 1] += delta[:, None] * (high - bow[:, :, 1]) / (high - low)
        scale(bar, y=1 - 0.23 * DARK)
        gap = 21 + 4 * DARK
    actual = bow[:, :, 1].min(axis=1) - bar[:, :, 1].max(axis=1)
    translate(bar, dy=np.minimum(0, actual - gap))


def dots(m, coords, indices):
    bottom, left, right = [stroke(m, coords, j) for j in indices]
    for dot in (bottom, left, right):
        scale(dot, 1 - 0.139 * DARK, 1 - 0.139 * DARK)
    translate(bottom, dy=-19 * DARK)
    translate(left, dx=-6 * DARK, dy=-9 * DARK)
    translate(right, dx=-3 * DARK, dy=-9 * DARK)


def stacked(name, m, coords):
    # The chevron should float clear of the lower vowel sign. Its centre
    # sits close to the headline of the stack, with the two legs dropping
    # either side of the vowel. Shorten both legs as their weight grows.
    ui = name.startswith("rakar_")
    dotted = name.startswith("uni093C")
    reverse = name == "uni093C094D09300957"
    roof = 0 if ui else 1 if reverse else len(m.ends) - 1
    chevron = stroke(m, coords, roof)
    if dotted:
        translate(stroke(m, coords, roof - 1), dx=-6 - 25 * DARK)
    chevron[:, :, 1] *= (1 - 0.13 * DARK)[:, None]
    if ui:
        vowel = coords[:, 7:]
        dy = 41 + 24 * DARK
    else:
        vowel = (
            coords[:, m.ends[1] + 1 :] if reverse else coords[:, : m.ends[roof - 1 - dotted] + 1]
        )
        letter = name[-4:]
        dy = {
            "0941": 8 + 18 * DARK,
            "0942": 10 + 18 * DARK,
            "0943": 3 + 14 * DARK,
            "0944": 6 + 18 * DARK,
            "0962": 16 + 35 * DARK,
            "0963": 16 + 35 * DARK,
            "0956": 7 + 9 * DARK,
            "0957": 13 + 11 * DARK,
            "094D": 7 + 18 * DARK,
        }[letter]
    # Compress vertically around the top cut, keeping the UI variants
    # shallower than the normal forms.
    top = vowel[:, :, 1].max(axis=1, keepdims=True)
    tight = 0.094 if ui else 0.014
    vowel[:, :, 1] = (
        top - dy[:, None] + (vowel[:, :, 1] - top) * (1 - tight - 0.076 * DARK[:, None])
    )


_DENSE = {
    "uni091B.alt": 0.195,
    "uni091B094D0935": 0.195,
    "uni091A094D091B094D0935": 0.195,
    "uni0919094D0915": 0.258,
    "uni0919094D0916": 0.236,
    "uni092C094D0927": 0.14,
    "marwaridd_ddhadeva": 0.178,
    "uni0926094D092D.alt": 0.14,
    "uni0926094D0927094D092F": 0.152,
    "uni0926094D0927": 0.152,
    "uni091D094D0930": 0.138,
    "uni092D094D0930": 0.193,
    "uni0959094D0930": 0.126,
    "uni0932094D0930.MAR": 0.241,
    "gg_radeva": 0.178,
    "jj_radeva": 0.174,
    "bb_radeva": 0.194,
    "uni091D094D094D0930": 0.138,
    "uni092D094D094D0930": 0.231,
    "gg_rdeva": 0.178,
    "jj_rdeva": 0.174,
    "bb_rdeva": 0.194,
    "uni0915094D0937094D094D0930": 0.167,
    "ayMatradeva": 0.28,
}
_TRIPLE = {
    "uni0979": (0, 2, 1),
    "zh_radeva": (1, 2, 3),
    "zhdeva": (1, 2, 3),
    "zh_rdeva": (4, 2, 3),
}
_CRESCENT = {
    "uni0930094D0901": (1, 2),
    "uni093A0930094D0901": (2, 3),
    "uni09470930094D0901": (2, 3),
    "uni09480930094D0901": (2, 3),
    "uni09460930094D0901": (2, 3),
    "uni09400930094D0901": (1, 2),
    "ayMatra_reph_candraBindudeva": (3, 4),
}


# Index of the upper right corner of each rakar or the lower na arm.
# The two upper corners land inside the bowl stroke, beyond the fork
# where the bowl joins the post. Otherwise a minute triangular counter
# appears for part of the transition from Thin to Regular.
_LOWER_JOINS = {
    # Full and half ka also supply the bodies of qa. At light grades
    # the right corners need to clear the inside turn in the narrow cut.
    "uni0915094D0930": 2,
    "uni0915094D094D0930": 3,
    "uni0918094D0930": 3,
    "uni091A094D0930": 3,
    "uni0925094D0930": 2,
    "uni0927094D0930": 3,
    "uni092A094D0930": 2,
    "uni092B094D0930": 2,
    "uni092C094D0930": 2,
    "uni092F094D0930": 3,
    "uni0932094D0930.MAR": 46,
    "uni0935094D0930": 3,
    "uni0937094D0930": 2,
    "uni092B094D094D0930": 2,
    "bb_radeva": 47,
    "y_ra_heavydeva": 3,
    "uni092A094D0928": 51,
}


def settle_joins(name, coords):
    if name in _LOWER_JOINS:
        tip = _LOWER_JOINS[name]
        coords[:, tip - 1, 1] += 5
        coords[:, tip, 1] += 10
    if name in ("uni092A", "uni092A094D0930"):
        # Stop the inside turn of pa at its stem. The old return
        # retraced the tangent and folded over in the lightest cuts.
        i = 26 if name == "uni092A" else 30
        stem = coords[:, i + 1, 0]
        coords[:, i - 1, 0] = np.minimum(coords[:, i - 1, 0], stem - 5)
        coords[:, i, 1] -= 0.705 * (coords[:, i, 0] - stem)
        coords[:, i, 0] = stem
        coords[:, i + 1, 1] = coords[:, i, 1] + 11
    if name == "uni096E.NEP":
        # Enter the curve of eight from the underside of the top bar.
        coords[:, 21, 0] = np.maximum(coords[:, 21, 0], coords[:, 22, 0] + 4)
        coords[:, 22, 1] = np.minimum(coords[:, 22, 1], coords[:, 21, 1] - 1)
        coords[:, 23, 1] = np.minimum(coords[:, 23, 1], coords[:, 22, 1])
    if name in ("uni091F094D0920", "uni0920094D0920"):
        # The lower ttha counter has a short flat at its crown. Its two
        # ends must keep their order even in a light condensed master.
        i = 58 if name == "uni091F094D0920" else 47
        coords[:, i + 1, 0] = np.minimum(coords[:, i + 1, 0], coords[:, i, 0] - 6)
        coords[:, i + 1, 1] = coords[:, i, 1]
    if name == "uni0937094D0920094D092F":
        coords[:, 71:73, 0] += 7


def refine(name, source, components, coords):
    if components:
        if name == "uni0958":
            # Keep the nukta clear of a preceding half bba in the middle
            # weights. Raise it between the long vowels in दूक़ and क़ू.
            inset = 60 * DARK * (1 - DARK) ** 2
            coords[:, 1, 0] += inset - 8 * DARK * ~NARROW
            coords[:, 1, 1] += inset + (18 + 6 * NARROW) * DARK
        if name == "uni095B":
            coords[:, 1, 0] -= 18 * DARK * ~NARROW
        if name in ("uni095B094D.alt", "uni092C094D094D0930093C", "uni09400901.03"):
            coords[:, 0, 0] = 0
        if name in ("uni093C0963", "uni093C0963.alt"):
            coords[:, 1, 0] -= 18 * DARK
        if name.startswith(("uni093F0901.", "uni09400901.")):
            # Allow the crescent to clear the shoulder of an i-matra.
            coords[:, 1, 0] += 15 * DARK
        if name == "uni0977":
            coords[:, 1, 1] -= 12 * DARK
        if name == "uni0959094D094D0930":
            coords[:, 1, 0] -= 13 * DARK
            coords[:, 1, 1] -= 7 * DARK
        if name == "uni0933094D094D0930093C":
            coords[:, 1, 1] += 5 + 6 * DARK
        if name == "uni091B094D094D0930":
            coords[:, 1, 1] += 6
        return
    if name == "uMatra_Narrowdeva":
        # Pull the free cut along its tangents to clear the nukta and
        # the leg of jha. In the narrow cut they meet even at text weights.
        trim = np.where(NARROW, 0.60 + 0.30 * np.minimum(PEN, 0), 0.54 * np.sqrt(DARK))
        end = coords[:, 4:6]
        end += (coords[:, (3, 6)] - end) * trim[:, None, None]
    if name in _DENSE:
        open_body(source, coords, _DENSE[name])
    if name in ("uni097E", "uni0955"):
        underline(name, source, coords)
    if name in _TRIPLE:
        dots(source, coords, _TRIPLE[name])
    if name in _CRESCENT:
        dot, arc = _CRESCENT[name]
        translate(stroke(source, coords, dot), dx=22 * DARK, dy=-3 * DARK)
        translate(stroke(source, coords, arc), dx=22 * DARK, dy=-3 * DARK)
    if (
        name.startswith(("uni094D093009", "uni093C094D093009", "rakar_"))
        and name != "uni094D0930092F"
    ):
        open_body(source, coords, 0.204 if name.endswith("0963") or "llVocalic" in name else 0.146)
        stacked(name, source, coords)
    if name == "uni094D09300963":
        # Shorten the innermost terminal above the double turn.
        coords[:, 67:71, 0] -= 9 * DARK[:, None]
    if name in ("uni093C", "uni093C.sat", "uni0964", "uni0965", "uni093A") or name.startswith(
        "uni0951"
    ):
        # Thin condensed and regular use essentially the same stroke in
        # the source. Reduce the narrow cut slightly at the light end.
        narrow = 1 - 0.095 * NARROW * np.maximum(0, -PEN)
        for i in range(len(source.ends)):
            scale(stroke(source, coords, i), narrow)
    if name == "uni093C0956":
        translate(stroke(source, coords, 1), dx=-17 * DARK)
    if name in ("gg_radeva", "jj_radeva", "bb_radeva", "gg_rdeva", "jj_rdeva", "bb_rdeva"):
        # Separate the lower rule from the oblique leg at the foot.
        i = 0 if name in ("jj_radeva", "bb_radeva") else 1
        translate(stroke(source, coords, i), dy=-23 * DARK)
    if name in ("uni091D094D0930", "uni091D094D094D0930"):
        diagonal = stroke(source, coords, int(name == "uni091D094D0930"))
        foot = (0, 1) if name == "uni091D094D0930" else (0, 3)
        diagonal[:, foot, 0] += (19 * DARK)[:, None]
    if name == "uni093C094D0930":
        translate(stroke(source, coords, 1), dx=-20 * DARK, dy=-22 * DARK)
    if name == "zh_rdeva":
        translate(stroke(source, coords, 5), dx=14 * DARK)
    if name in ("uni091B.alt", "uni091B094D0935", "uni091A094D091B094D0935"):
        translate(stroke(source, coords, len(source.ends) - 1), dy=-16 * DARK)
    if name == "uni092C094D0927":
        coords[:, 9:12, 0] -= 24 * DARK[:, None]
        # The control after the cut must turn back into the left bowl.
        coords[:, 12, 0] = np.minimum(coords[:, 12, 0], coords[:, 11, 0] - 6)
    if name == "uni0932094D0930.MAR":
        coords[:, 43:45, 0] += 11 * DARK[:, None]
        coords[:, 43:45, 1] += 13 * DARK[:, None]
    if name in ("uni0926094D0927", "uni0926094D0927094D092F"):
        # The lower curled arm passes between the half da and the bottom bowl.
        arm = stroke(source, coords, len(source.ends) - 1)
        arm[:, 13:17, 0] -= 18 * DARK[:, None]
        # Seat the other end in the diagonal just beneath the small eye.
        arm[:, 29, :] += (7, 5)
    if name == "uni0919094D0915":
        coords[:, 36:40, 0] -= 18 * DARK[:, None]
        # Turn back after the cut. In the compact ka the following
        # control would otherwise double back across the end of the cut.
        coords[:, 40, 0] = np.minimum(coords[:, 40, 0], coords[:, 39, 0] - 4)
    if name == "uni0939094D092E":
        # Maintain the short horizontal tangent at the top of ma. At
        # Black the lower return used to turn through the preceding arc.
        coords[:, 37, 0] = np.maximum(coords[:, 37, 0], coords[:, 36, 0] + 4)
        coords[:, 37, 1] = coords[:, 36, 1]
    if name == "uni0919094D0916":
        # The reduced kha sits below nga with two very narrow interior cuts.
        cx = stroke(source, coords, 2)
        scale(cx, 0.94 - 0.08 * DARK, 0.96 - 0.08 * DARK)
        translate(cx, dx=6 * DARK, dy=-10 * DARK)
        coords[:, 51:57, 0] -= 9 * DARK[:, None]
        coords[:, 9:14, 1] -= 16 * DARK[:, None]
        coords[:, 2:6, 0] -= 13 * DARK[:, None]
    if name == "_Comp_nukta_rakar_matradeva":
        translate(stroke(source, coords, 0), dx=-6 - 25 * DARK)
    if name == "uni0938094D094D0930":
        # The detached rakar formerly met the crossbar at Black.
        leg = stroke(source, coords, 0)
        translate(leg, dx=13 * DARK, dy=coords[:, 4, 1] - coords[:, 2, 1] - 24)
        coords[:, :2, 0] += 36 * DARK[:, None]
    if name == "uni092E094D094D0930":
        translate(stroke(source, coords, 1), dx=5 * DARK, dy=-24 * DARK)
    if name == "uni091A094D091B":
        # Let the short ch stroke run well into the lower bowl of chha.
        coords[:, 4, 0] += 8 + 39 * DARK
        coords[:, 26:28, 0] += 17 + 44 * DARK[:, None]
    settle_joins(name, coords)
