# Combining marks

The 190 marks in `diacritics.py` include 52 miniature letters. Each has
zero advance in both faces. U+031A and its nonspacing alternate can share
one drawing. U+0362, the double arrow below, belongs to the arrow family.

## Accent review

The small strokes grow with the text's weight, grade and optical size.
In the condensed masters the short signs narrow more than the large
enclosures. Italic marks use the text inclination except for circular and
geometric frames and the annuity sign. The mark origin lies between the
left and right ink bounds after inclination.

| Unicode | Drawing decisions |
| --- | --- |
| 030D, 030E, 0329, 0348 | Give the single and paired verticals the same square cut above and below. Retain the gap as the two stems thicken. |
| 0310, 0352 | Nest a separate dot in the candrabindu's bowl. Invert the whole group for the fermata. |
| 0312, 0315 | Turn the comma through a half turn in the first sign. Keep the hanging tail in the right-hand mark. |
| 0316, 0317 | Lower the grave and acute without reversing the direction of either stroke. |
| 0318, 0319, 031D, 031E, 1DF5 | Use a single contour for each tack. Make the horizontal pair slightly lighter and keep the upright tack identical above and below. |
| 031A, 0349 | Leave the inside of the angle open. The upper right-hand mark has a longer arm than the centred lower mark. Remove the 313-unit advance of 031A. |
| 031C, 0339, 0351, 0357 | Turn a smooth cup to form the left and right half rings. Use the smaller radius below to clear descenders. |
| 031F, 0320, 1AC8 | Use equal cross arms on the two plus signs and extend the single minus slightly at both ends. |
| 0321, 0322 | Place the straight shank through the baseline, turn left for the palatalized hook and right for the retroflex hook. Attach at the shank. |
| 032A, 033A, 0346 | Keep both square bridge feet visible at the darkest grade. Flip the second bridge vertically. |
| 032B, 033C, 1AC7, 1DD3 | Join the cups along one narrow central stroke, with a notch on the other side. Turn them over for the seagull and spread the lobes of the flattened open a. |
| 032C, 032F | Keep the angular point of the caron distinct from the smooth inverted breve below. |
| 0334, 0335, 0336 | Draw a small tilde across the middle of the body. The short and long horizontal strikes have the same weight but differ in reach by nearly a factor of two. |
| 0337, 0338 | Give the short slash a shallow angle and the long slash a steep one with level ends. |
| 033B | Leave a rectangular opening even in the heaviest condensed master. |
| 033D, 0353 | Balance the crossing diagonals of the upper and lower x, thinning each for the dark centre. |
| 033E | Turn the wave so its long axis runs vertically. Keep the short end turns. |
| 0340, 0341, 0343 | Use the exact outlines of grave, acute and smooth breathing for these canonical aliases. |
| 0347 | Set the two lower rules 67 units apart at their inner edges. |
| 034A, 034B, 034C, 1DFD | Cross a single wave with a diagonal, flank it with two dots, or stack two waves with a visible gap. Use the same pair below for 1DFD. |
| 0358, 1DF8 | Match the right and left dot shapes. The attachment point distinguishes their direction. |
| 0359, 20F0 | Retain five square-ended arms and deep notches in the asterisk. Give the lower sign a shorter radius. |
| 035A | Overlap the two rings enough for one connected figure, preserving two holes. |
| 035B, 1DCF | Place a level stroke between two sharply angled ends above and below. |

## Double marks and paired halves

A single double mark sits over a pair of letters, with its centre displaced
towards the second letter. For the half marks, shift each piece inwards
towards the shared seam. The level join tolerates differing widths when
the two bases are similar in height. A very wide pair or letters with
substantially different ascenders can still separate the halves.

| Unicode | Drawing decisions |
| --- | --- |
| 035C, 035D, 0361, 1DFC | Shape four shallow arcs across a pair, with equal depth above and below. The concave and convex pairs have the same terminal slope. |
| 035E, 035F | Use a single 711-unit rule at normal width for each double macron. |
| 0360, 1DCD | Borrow the long tilde and peaked hat construction from the wider mathematical accents. |
| FE20, FE21, FE27, FE28 | Ease the ligature arch into a level section on the inner end of each half. Reflect the full drawing below the line. |
| FE22, FE23, FE29, FE2A | Meet the two tilde halves at mid-height. Use a short horizontal overlap between the crest and trough. |
| FE24, FE25, FE26, FE2B, FE2C, FE2D | Centre the conjoining macrons on intermediate letters. Shorten both end pieces to keep the overhang modest above and below. |
| FE2E, FE2F | Give the titlo a descending left hook and ascending right hook. Align the horizontal rules accounting for those unequal bounds. |

## Tone and abbreviation review

| Unicode | Drawing decisions |
| --- | --- |
| 1AB0 | Draw both peaks in a single stroke with an open central notch. |
| 1AB1, 1AB2 | Keep a circular hole between detached square dots in the diaeresis-ring. Link two sloping loops to make the infinity sign. |
| 1AB4, 1AB5 | Set a third dot above the midpoint of the lower two. Retain clear space between the two diagonal crosses below. |
| 1AB6 | Ease the curves of the long lower wave into short vertical ends. |
| 1AB7, 1AB8 | Turn the lower end to the right, with a smaller inner radius. Leave a 61-unit opening between the paired forms. |
| 1AB9, 1ABA | Keep the centralization stroke attached. The stronger form carries a round terminal sharing the diagonal. |
| 1ABB, 1ABC, 1ABD, 1ABE | Fit upper and lower parenthesis pairs around an open centre. Offset a second pair for 1ABC and widen the overlay to flank a whole base. |
| 1AC5 | Separate the bracket arms and limit the thickness of the two corner returns. |
| 1AC9, 1ACA | Reduce the arms of both plus signs so the inner ends stay clear in the narrow face. |
| 1ACB | The triple acute used to merge. Derive the pitch from the width of one fitted accent and leave all three strokes distinct. |
| 1DC0, 1DC1 | Place the dots on opposite sides and at opposite heights, following the slope of each accent. |
| 1DC2 | Form a slender snake from two successive vertical waves. |
| 1DC3 | Draw the suspension mark as a small cup running into a rising, level-ended stroke. |
| 1DC4, 1DC5, 1DC6, 1DC7 | Make the four changes of direction at the midpoint. Read left to right as level-rise, fall-level, level-fall and rise-level. |
| 1DC8, 1DC9 | Fit three alternating slopes at equal intervals, beginning down or up respectively. |
| 1DCB, 1DCC | The macron could separate from the breve. Extend the shoulder of the bowl directly into the rule at either side. |
| 1DCE | Turn the ogonek above the base, leaving the narrow end available for attachment. |
| 1DD0 | The old Italic abbreviation for *is* could reverse winding and form a spurious hole. Draw the lower sweep and right return in a single open contour. |
| 1DD1 | Continue the first curl through a half turn into the second to make the horizontal *ur*. |
| 1DD2 | Leave space between the inner end of the *us* loop and the descending tail. |
| 1DF6, 1DF7 | Use the same low curved kavyka at either side of the base. |
| 1DF9, 20E9 | Angle the feet of the wide inverted bridge. Keep the uprights of the upper bridge parallel. |
| 1DFB | Retain three long inclined strokes with distinct flat ends. |

## Miniature letters

The underlying letters use the family's smallest script-size proportions,
with enlarged apertures. Scale their bodies to 40.2, 41.4 and 42.6 percent
for the three sizes. A small allowance at the heaviest positive grade
keeps the letters responsive where further thickening would close the
counters. Apply the inclination after assembling each letter and its marks.

| Unicode | Drawing decisions |
| --- | --- |
| 0363, 0364, 0365 | Preserve the a's bowl, the e's aperture and the small detached dot over i. |
| 0366, 0367, 0368 | Keep the o closed. Distinguish the straight right stem of u from the open terminals of c. |
| 0369, 036A, 036B | Retain full ascenders on d and h. Leave room for both shoulders of m. |
| 036C, 036D, 036E, 036F | Separate the r's shoulder from the t's crossbar in silhouette. Check the v's inner angle and x's diagonal crossing. |
| 1ABF, 1AC0, 1DF1 | Keep the two inner joins of w clear. Turn the second lower mark completely around and repeat the upright form above. |
| 1ACC, 1ACD, 1ACE | Use the family's insular g. Draw a long-stemmed r with a lifted terminal and a round t with a broad head. |
| 1DCA | Match the shoulder and stem of 036C below the line. |
| 1DD4, 1DD5, 1DD6 | Share the initial a of æ across the three ligatures. Join o to its central stem. Set the rising diagonal of v into that stem so the italic join remains solid. |
| 1DD7 | The cedilla below c could detach in Italic. Fit its head just inside the lower curve of c. |
| 1DD8, 1DD9 | Retain the insular d's backsloping stem. Ease the shoulder away from the stem to keep the join open at small sizes. Add the short diagonal crossbar for eth. |
| 1DDA, 1DDB | Preserve the descender of lowercase g and the spur of small-cap G. |
| 1DDC, 1DDD, 1DDE, 1DDF | Keep the fork of k and the ascender of l. Use the small-cap foot on L and fit both diagonals inside M. |
| 1DE0, 1DE1, 1DE2 | Retain the curved shoulder of n, the diagonal of N and the bowl and leg of R. Check the small-cap R counter at positive grade. |
| 1DE3 | Draw r rotunda with two left arms, a curved upper right and a diagonal leg. |
| 1DE4, 1DE5, 1DE6 | Keep the lower aperture of s, the tall hooked long s and the straight diagonal in z. |
| 1DE7, 1DE8, 1DE9, 1DEA | Retain the simple bowl of alpha, b's ascender, both bowls of beta and the reversed e aperture of schwa. |
| 1DEB, 1DEC | Keep f's crossbar and run two separate waves across the middle of l. |
| 1DED, 1DF0 | Intersect each small centralization stroke with the lower left of the o or u. Measure the overlap on the actual curve at every master. |
| 1DEE, 1DEF | Retain p's descender and the opposing hooks of esh. |
| 1DF2, 1DF3, 1DF4 | Place the paired dots 24 units above the measured tops of a, o and u. |

## Mathematical marks

| Unicode | Drawing decisions |
| --- | --- |
| 20D2, 20D3, 20E6 | Use distinct long and short vertical strokes. Thin the two tall strokes of the double overlay and preserve their separation. |
| 20D8, 20D9, 20DA | Keep all rings round in Italic. Point the arrowhead clockwise on the upper right, then reflect it across the horizontal diameter for the reverse. |
| 20DB, 20DC, 20E8 | The upper three and four dots and lower triple dots could merge. Set a constant 58-unit gap before width fitting. |
| 20DD | Preserve a circular opening around the base. Expand the outside as the ring darkens. |
| 20DE | Hold the square's inner height fixed. Narrow its sides less than ordinary letter strokes. |
| 20DF | Derive the outer vertices from the inner diamond and the perpendicular stroke width. |
| 20E4 | Set the enclosed character below the triangle's geometric centre. Offset the inner sides along their normals so the corners meet evenly. |
| 20E5, 20EB | Reverse the long solidus for the first mark. Leave a constant horizontal gap between the parallel strokes of the second. |
| 20E7 | Put the annuity's roof above the cap height and give its right leg enough length to flank a full letter. |

The four enclosing marks used to carry positive advances. With zero
advance they centre on a base via positioning, so they cannot reserve
space beside it. Leave extra space in running text. In a placement proof
all ten figures and A fit each opening in both faces. Broad letters can
cross a fixed boundary, particularly at the sloping top of a triangle.

## Checks

The review compared the 0.700 drawings with Roman and Italic proofs.
It covered the 72 masters and 66 additional design locations at each
of the three sizes, or 157,320 samples. The rounded TrueType outlines
kept their winding and counts of connected regions and counters. The
eight old alerts at 1ACB, 1DCB, 1DCC, 1DD0, 1DD7, 20DB, 20DC and
20E8 no longer occurred. The three canonical aliases matched their
counterparts point for point in both faces at every master.
