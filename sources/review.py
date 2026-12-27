#!/usr/bin/env python3
"""Measure *filled* ink for every glyph, including unencoded glyphs.

Use HarfBuzz to evaluate the shipped binary, so components, HVAR, IUP and avar
are all in play. Remove overlaps only in the measurement copy. A counter or
island change is a prompt for inspection, not automatically a failure.
"""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from itertools import product
from math import isclose
from pathlib import Path
import sys

from fontTools.misc.fixedTools import floatToFixedToFloat
from fontTools.ttLib import TTFont
from fontTools.varLib.models import normalizeValue
import numpy as np
import pathops
import uharfbuzz as hb


AXES = ("wght", "wdth", "GRAD", "opsz")
DEFAULT = (400, 100, 0, 14)
GRID = list(product((400, 100, 700, 900), (100, 62.5), (0, -100, 150), (14, 6, 72)))
INTERMEDIATE = [
    (200, 80, -80, 48),
    (320, 87.5, 65, 9),
    (550, 75, 0, 22),
    (575, 92, 130, 10),
    (800, 82, -60, 36),
    (850, 68, 105, 8),
]
# Exercise the interior of all 3 x 1 x 2 x 2 four-axis cells. Each of these
# locations interpolates between sixteen corner designs.
CENTRES = list(product((250, 550, 800), (81.25,), (-50, 75), (10, 43)))
SAMPLES = GRID + INTERMEDIATE + CENTRES
TILES = {'block', 'lfblock', 'rtblock', 'dnblock', 'upblock', 'shade', 'ltshade', 'dkshade'}
# Small fragments often turn out to be unintentional reverse curves. Record
# the smallest area separately from the count of substantial components.
FIELDS = (
    "advance",
    "xmin",
    "ymin",
    "xmax",
    "ymax",
    "ink",
    "islands",
    "counters",
    "min_blob",
    "min_hole",
    "raw_ink",
    "cw",
    "error",
)
THRESHOLD = 25  # square design units, 1000 UPM


def master_coordinates(path):
    """Use the precise avar knots for the printed masters.

    At user weight 700, converting through floating point can put the
    instance one F2Dot14 step above the design master at 705. Read the
    encoded locations on both sides of the axis map.
    """
    with TTFont(path, lazy=True) as f:
        axes = f['fvar'].axes
        if tuple(axis.axisTag for axis in axes) != AXES:
            raise ValueError(f'Unexpected axis order in {path}')
        ranges = [(a.minValue, a.defaultValue, a.maxValue) for a in axes]
        maps = f['avar'].segments
        return {
            point: [
                maps[tag][floatToFixedToFloat(normalizeValue(value, bounds), 14)]
                for tag, value, bounds in zip(AXES, point, ranges, strict=True)
            ]
            for point in GRID
        }


def retry_simplify(font, gid):
    """Retry a failed overlap removal with two independent coordinate scales.

    Near a tangency the intersection solver can fail at font scale. Redraw
    from the binary and return to design units before measuring. Require
    agreement on direction, significant components and area for each loop.
    """
    source = pathops.Path()
    font.draw_glyph_with_pen(gid, source.getPen())
    results = []
    for scale in (7, 10):
        trial = source.transform(scale, 0, 0, scale, 0, 0)
        try:
            trial.simplify(clockwise=True)
        except pathops.PathOpsError:
            return None
        result = trial.transform(1 / scale, 0, 0, 1 / scale, 0, 0)
        loops = sorted((c.clockwise, c.area) for c in result.contours)
        results.append((result, loops))
    (_, a), (outline, b) = results
    if not a or len(a) != len(b):
        return None
    for (cw, x), (other_cw, y) in zip(a, b):
        if cw != other_cw or (x > THRESHOLD) != (y > THRESHOLD):
            return None
        if not isclose(x, y, rel_tol=1e-6, abs_tol=0.01):
            return None
    return outline


def measure(font, gid):
    adv = font.get_glyph_h_advance(gid)
    outline = pathops.Path()
    font.draw_glyph_with_pen(gid, outline.getPen())
    if not len(outline):
        return [adv] + [0] * (len(FIELDS) - 1)
    bounds = outline.bounds
    raw_area = outline.area
    clockwise = outline.clockwise
    try:
        outline.simplify(clockwise=True)
    except pathops.PathOpsError:
        outline = retry_simplify(font, gid)
        if outline is None:
            return [adv, *bounds, raw_area, 0, 0, 0, 0, raw_area, clockwise, 1]
    islands = []
    holes = []
    for curve in outline.contours:
        (islands if curve.clockwise else holes).append(curve.area)
    return [
        adv,
        *bounds,
        outline.area,
        sum(a > THRESHOLD for a in islands),
        sum(a > THRESHOLD for a in holes),
        min(islands, default=0),
        min(holes, default=0),
        raw_area,
        clockwise,
        0,
    ]


def scan(path, dest):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    assert font.face.upem == 1000
    data = np.empty((font.face.glyph_count, len(SAMPLES), len(FIELDS)), dtype=np.float32)
    for k, point in enumerate(SAMPLES):
        font.set_variations(dict(zip(AXES, point)))
        for gid in range(len(data)):
            data[gid, k] = measure(font, gid)
        if k % 9 == 8 or k + 1 == len(SAMPLES):
            print(f"{path.name} · {k + 1}/{len(SAMPLES)}", flush=True)
    np.savez_compressed(
        dest,
        samples=np.array(SAMPLES),
        fields=np.array(FIELDS),
        data=data,
        sha256=sha256(path.read_bytes()).hexdigest(),
    )


def describe(data):
    q = {name: data[:, :, i] for i, name in enumerate(FIELDS)}
    adv = q["advance"]
    grade = adv[:, : len(GRID)].reshape(len(data), 4, 2, 3, 3)
    q["drift"] = np.ptp(grade, axis=3).max(axis=(1, 2, 3))
    return q


def changes_in_ink(ink):
    """Report shrinking silhouettes between adjacent masters of the same glyph."""
    grid = ink[:, :len(GRID)].reshape(-1, 4, 2, 3, 3)
    # From Thin to Black, narrow to normal, light to dark grade, and
    # display to caption. Rule thicknesses can stay fixed by design.
    directions = ((1, 0, 2, 3), (1, 0), (1, 0, 2), (2, 0, 1))
    return {
        axis: np.diff(np.take(grid, order, axis=i), axis=i).min(axis=(1, 2, 3, 4))
        for i, (axis, order) in enumerate(zip(AXES, directions), 1)
    }


def report(path, dest, data, strict=False):
    with TTFont(path, lazy=True) as font:
        names = font.getGlyphOrder()
        kinds = [
            "composite"
            if font["glyf"][g].isComposite()
            else "outline"
            if font["glyf"][g].numberOfContours
            else "empty"
            for g in names
        ]
        codes = font["cmap"].buildReversed()
    q = describe(data)
    ink = q["ink"]
    change = changes_in_ink(ink)
    failures = 0
    counts = {}
    with dest.open("w", newline="", encoding="utf-8") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "gid",
                "glyph",
                "Unicode",
                "type",
                "advance",
                "bounds",
                "ink",
                "minInk",
                "maxInk",
                "islands",
                "counters",
                "minLSB",
                "minRSB",
                "gradeDrift",
                "observations",
            ]
        )
        for i, name in enumerate(names):
            flags = []
            if q["error"][i].any():
                flags.append("outline arithmetic")
            if q["drift"][i]:
                flags.append("grade advance")
            if kinds[i] != "empty" and ink[i].min() < 1:
                flags.append("no ink")
            point = data[i, 0]
            islands, holes = q["islands"][i], q["counters"][i]
            if islands.max() > islands[0]:
                flags.append("islands separate")
            if islands.min() < islands[0]:
                flags.append("islands merge")
            if holes.min() < holes[0]:
                flags.append("counter closes")
            if holes.max() > holes[0]:
                flags.append("extra counter")
            for field, label in (("min_blob", "tiny island"), ("min_hole", "tiny counter")):
                areas = q[field][i]
                if ((areas > 0) & (areas <= THRESHOLD)).any():
                    flags.append(label)
            for axis, delta in change.items():
                if delta[i] < 0:
                    flags.append(f"ink decreases along {axis}")
            if np.ptp(q["cw"][i]):
                flags.append("winding changes")
            if ink[i, 0] > 0 and np.ptp(ink[i]) < 1:
                flags.append("constant ink area")
            if strict:
                if flags and not (name in TILES and flags == ['constant ink area']):
                    failures += 1
            elif any(s in flags for s in ('outline arithmetic', 'grade advance', 'no ink')):
                failures += 1
            for flag in flags:
                counts[flag] = counts.get(flag, 0) + 1
            out.writerow(
                [
                    i,
                    name,
                    " ".join(f"U+{u:04X}" for u in sorted(codes.get(name, []))),
                    kinds[i],
                    int(point[0]),
                    " ".join(str(round(x)) for x in point[1:5]),
                    round(point[5]),
                    round(ink[i].min()),
                    round(ink[i].max()),
                    f"{int(islands.min())}..{int(islands.max())}",
                    f"{int(holes.min())}..{int(holes.max())}",
                    round(q["xmin"][i].min()),
                    round((q["advance"][i] - q["xmax"][i]).min()),
                    int(q["drift"][i]),
                    ", ".join(flags),
                ]
            )
    print(f"{dest} · {len(names)} glyphs · {failures} errors · {counts}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=Path("fonts"))
    parser.add_argument("--out", type=Path, default=Path("build/review"))
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Require stable components, counters and winding across every sample",
    )
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    paths = sorted((args.fonts / "variable").glob("*.ttf"), reverse=True)
    if not paths:
        parser.error("No variable TTFs in the distribution")
    failed = False
    for path in paths:
        stem = "Italic" if "-Italic" in path.name else "Roman"
        cache = args.out / (stem + ".npz")
        data = None
        if cache.exists():
            with np.load(cache) as f:
                if (
                    str(f["sha256"]) == sha256(path.read_bytes()).hexdigest()
                    and np.array_equal(f["samples"], SAMPLES)
                    and list(f["fields"]) == list(FIELDS)
                ):
                    data = f["data"]
        # Revisit unresolved geometry even when the binary has not changed.
        if data is None or data[:, :, FIELDS.index("error")].any():
            data = None
            scan(path, cache)
            with np.load(cache) as f:
                data = f["data"]
        if report(path, args.out / (stem + ".tsv"), data, args.strict):
            failed = True
    sys.exit(int(failed))


if __name__ == "__main__":
    main()
