# Radicals and horizontal constructions

This group covers 40 square, cube and fourth-root forms and 106
horizontal marks and brackets. The original forms keep their default
advances. The first wide caron has a new spacing glyph. A horizontal construction now occupies its stated length
at every width. The old condensed extenders could fall short of that
length by more than the minimum overlap.

## Radical review

| Form | Decisions |
| --- | --- |
| √ and its five larger sizes | Preserve the 1080, 1419, 1781, 2143, 2505 and 2867 unit heights. Change both slopes with height. Solve for the inside join from the thickness of each stroke so the inner and outer edges stay parallel. |
| Two script roots | Retain their extra width and size-specific foot. Use the same rule as the text-size cap. |
| ∛ and ∜, including the four larger sizes | Fit the family’s 3 and 4 above the short arm. Leave a gap to the long arm and an open triangular counter in the 4. |
| Right-to-left forms | The old 3 and 4 were reflected. Mirror the sign, move the index to the opposite side and draw the digits in their normal orientation. |
| ⎷, vertical stem, top, and RTL forms | Start every part at zero. Keep 1070 straight units available at the top of the foot and 952 at the bottom of the cap. The thickest horizontal rule needs the remaining 117 units. |

The cap uses the weight and grade values of the inherited MATH rule.
The horizontal stroke extends past the advance so the renderer can
continue it without a seam. The small negative bearing on the RTL cap
serves the same purpose. In plain text a literal root sign can sit
next to a bracket. For example, in `√[x]` the cap would otherwise
touch the top of the opening bracket at a heavy grade. The extra space
belongs to that pair. The root used on its own keeps its advance.

An index in `\sqrt[3]{x}` is a separate glyph placed by the math
engine. The fixed-size roots change slope with height, while
`RadicalKernAfterDegree` supplies one horizontal adjustment for all six
sizes. Measure the inside edge of the long stroke at the index baseline
(60% of the sign height). Fit the adjustment to the closest approach
across the six sizes and the three grades. Interpolate it in weight and
width so a change of grade leaves the index in place. The encoded signs
∛ and ∜ keep their own drawn indices.

## Horizontal review

| Form | Decisions |
| --- | --- |
| Circumflex and caron | Four old carons, sizes 1–4, split at the apex. Draw both arms of each hat or caron together. A wider apex and shallower sides keep the large sizes visible. The 338-unit first caron has its own shoulders and a level apex opposite the first hat. Keep the text accent free to narrow with its base letter. |
| Upper and lower tilde | Set the outer cuts to follow the changing tangent. Keep the original one-unit differences in the two ladders of widths. |
| U+0305 and U+0332 | Keep a zero-width combining mark and a 417-unit rule. Allow a full connection at either end of each repeat. |
| U+0333 and U+033F | Leave an open channel even at the heaviest grade. Repeat both rules in the same piece. |
| ⎴ ⎵ | Give the vertical ends room to turn in 100 units. Keep all the remaining length available for the long joins. |
| ⏜ ⏝ | Let the depth rise gradually with length. Match the terminal cuts to the tangent. The ends of the extended forms reach a level tangent before the 250-unit connector. |
| ⏞ ⏟ | Give the end turns and the central pinch their own curves. Keep a flatter section either side of the pinch even in the shortest form. Use the same rise for the center of the assembled form. |
| ⏠ ⏡ | Fit the sloping arms inside the 153 units left by each connector. Retain the 662-unit left piece of the upper shell and 800 units on the other ends. |

## Checks

Quadratic outlines were checked at the 72 masters and another 66
locations. The first 145 shapes retained their ink and counter counts.
The new first caron was checked separately at 6,908 settings per slant.
It keeps its 338-unit width, including at the narrowest settings.
After accounting for the axis mapping, 4968 cap measurements agreed
with the HarfBuzz rule to within half a design unit. At all 16
assemblies the ink covered exactly the expected area after subtracting
the overlap of adjacent pieces. This covered 17,664 combinations of
location, repeat count and overlap with the revised connector lengths.
