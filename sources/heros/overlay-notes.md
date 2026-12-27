# Anodyne and TeX Gyre Heros

[Open the overlays](../../review/heros.html) · [Print the eight lowercase studies](../../images/Anodyne-lowercase.pdf) · [Inspect all Anodyne glyphs](../../review/index.html)

Start with [the lower curve of e](../../review/heros.html#cut=regular&glyph=e&measure=floor).
The two pink segments measure 77 units apiece. In the overlay the
orange crescent shows where Heros extends beyond Anodyne. Blue shows
where Anodyne extends farther. Choose a vertical cut and move it
across the bowl to see which differences come from its position and
which change the thickness of the stroke.

## Pairing the drawings

Each family uses a 1,000-unit em. The two outlines share an origin
and baseline. The sidebearings, italic angles and overshoots remain
as drawn. I paired the four standard cuts of Heros 2.004 and their
condensed counterparts with Anodyne at weights 400 and 700, widths
100 and 62.5, grade 0 and optical size 14. Bold uses the weight on
the user's slider. The build applies its axis mapping when it selects
the corresponding master.

Each cut contains 668 shared Unicode characters. Of these, 429 are
Latin letters, including 341 with canonical decompositions. Another
54 are Greek. Small capitals add 200 distinct matches, with duplicates
from the capital and lowercase switches counted only once. There are
31 additional numeral drawings, covering proportional lining figures,
both sets of oldstyle figures and the slashed zero. Together these
give 899 comparisons per cut and 7,192 across the eight cuts.

The [comparison generator](../compare_heros.py) records the font hashes,
the exact glyph names, any feature used, outlines, advances, filled
areas and intersections. Rebuild the sheets with `make heros-proof`.
The original [Heros files and notices](texgyreheros/README.md) are kept
with the drawing sources. Private character codes and unrelated
substitutions have no reliable one-to-one pairing.

## Where the drawings changed

The earlier measurements below refer to the first 0.800 drawings
before this comparison. The website's separate history control shows
the previous public release, 0.700. Distances are in font units and
areas in square font units.

### Lowercase

- On [a](../../review/heros.html#cut=regular&glyph=a&measure=join), the short path
  from the outer notch to the counter had become too thin. The Regular
  join grew from 36 to 55 units, and the Bold from 42 to 71. Heros
  measures 55 and 71. The open ear and straight heel in `cv07` remain
  a distinct choice.
- The floor of e grew from 66 to 77 units, matching Heros. The bar
  grows more slowly to preserve the eye. The shoulder of
  [n](../../review/heros.html#cut=regular&glyph=n&measure=shoulder) grew from 71 to 73,
  against 72 in Heros. The same turn supports h, both arches of m
  and the returning curve of u.
- In [b](../../review/heros.html#cut=regular&glyph=b), the two joins
  measured 34 and 29. They now measure 61 and 65, near 59 and 64 in
  Heros. The Bold joins grew from 50 and 43 to 77 and 81. I checked d,
  p and q on the opposite side of the stem and carried the reinforcement
  through g without closing the hook.
- On [r](../../review/heros.html#cut=bold&glyph=r) the shoulder needed
  a firmer entry. The Regular neck grew from 35 to 60 and the Bold from
  82 to 114. The corresponding Heros measurements are 56 and 116.
  The curves of c, o, s and ß also needed attention where a broad arc
  turns into a flat terminal.

### Capitals and accents

Long horizontal strokes on E, F, H and L needed enough weight to
balance their stems. The bar of G meets the right stem more firmly.
The outer stems of M support the inner diagonals, with enough room
for the three spaces to remain separate. The change to W carries
through the two central turns. Æ and Œ keep an opening where the
bowl meets the crossbar. In the Bold small capitals the plain I stem
grew from 124 to 135 units, compared with 140 in Heros.

The tail of [ą](../../review/heros.html#cut=bold&glyph=aogonek) attaches
to the foot as it flattens. In [ḯ](../../review/heros.html#cut=regular&glyph=uni1E2F)
and [ǘ](../../review/heros.html#cut=regular&glyph=uni01D8) the acute sits
above the diaeresis. The Greek dialytika with tonos keeps its compact
arrangement. A free combining mark can have a very different origin in
each font, so the complete letter is the better comparison.

### Greek

In [Ω](../../review/heros.html#cut=regular&glyph=uni03A9) the heavier
shoulders carry the round into the feet. The entry and exit of α,
the low link of β and the returning stroke of ρ and ϱ now hold their
weight through the turn. The left arm of [λ](../../review/heros.html#cut=regular&glyph=lambda)
and the fork of γ had lost weight along their diagonals. The crossbars
of Ξ now balance the other flat capitals. The tails of ζ, ξ and ς share
the same depth, with a smoother curve into the exit. The open left
of φ and the projecting arm of σ are deliberate Anodyne shapes.

### Figures, punctuation and signs

The diagonal of [4](../../review/heros.html#cut=bold&glyph=four) used to
widen at its crossbar. A parallel cut opened the Bold counter from
16,159 to 26,850 square units, near 28,028 in Heros. In Regular the
opening was too large. It went from 42,708 to 34,226, near 34,410 in
Heros. The joins of 6 and 9 are fuller and the upper turn of 5 has
more support. The slashed zero keeps the rising direction of the slash.

The short hyphen gained weight in the narrower and heavier cuts.
In Bold it grew from 111 to 134 units, against 135 in Heros. The
question mark and interrobang have a stronger neck. The ampersand
and section sign carry more weight through the middle. Check the
openings of ₦, the single bar of ₩ and the two uprights of ¶ beside
the figures.

A narrow advance squeezed the flag of [♪](../../review/heros.html#cut=regular&glyph=musicalnote)
and the diagonal of [⁒](../../review/heros.html#cut=regular&glyph=uni2052).
Their Regular advances changed from 515 to 597 and from 439 to 526
respectively.

### Spacing across the masters

The unaccented text forms of a, e, n, h, m, u and g kept their advances
at all 72 settings in each slant. Accents that project beyond a narrow
stem need room on one or both sides. A Greek capital with a breathing
mark needs room to its left. Those allowances follow the outlines, as
does the extra space for a horn on Vietnamese ư.

Across the 72 masters, 447 Roman and 485 Italic glyphs changed advance
at least once between the two 0.800 drawings. Marks centred over
narrow stems account for 132 in Roman and 157 in Italic. Asymmetric
marks above Greek iota account for 126 in each. Marks on the left of
Greek capitals account for 183 in Roman and 177 in Italic.

The remaining changes are ♪ and ⁒ in both slants, four sloped indices
in Roman and 17 in Italic, plus six Italic forms of ư.

The six horn adjustments are one unit each. The index adjustments
are at most six units. They keep the projecting return from touching
the preceding character. Tabular figures retain their common advance.

## Reading differences

Ink area measures total colour. A thin join can hide inside a letter
whose total area already matches. Overlap divides the common filled
area by the union of the two silhouettes. A shift in the sidebearing
or a longer mathematical construction can lower it considerably.
Use the ruler to check a local stroke, then inspect the same glyph
across the Anodyne grid. In ⋆ the five points of a star taper to a tip,
while Heros draws five flat-ended arms. The hairlines in ℓ and ℘ share
the contrast of Anodyne’s script alphabet. Both cases can give very
low thickness ratios. A vertical or horizontal cut on a diagonal
is longer than the shortest distance across the stroke.

The [lowercase measurements](../lowercase.py) follow each font's stem
angle. The [outline checks](../../tests/test_heros_overlay.py) also
measure bowl joins, counters, hyphens, attached hooks and stacked marks.
The thin and black extremes, grades and optical sizes have no direct
Heros counterpart. Those drawings are checked against the surrounding
masters and in the [design studies](../../review/studies.html).
