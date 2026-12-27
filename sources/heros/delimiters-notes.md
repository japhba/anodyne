# Vertical delimiter proof notes

I compared each text size, fixed variant and assembly piece with 0.700,
then checked the new drawings at Regular, Thin condensed display and Black
condensed caption. The 932 drawings cover 61 MATH bases, two fullwidth
braces, 22 script cuts, 752 fixed variants and 95 assembly pieces.
The mathematical forms stay upright in both faces.

I kept the vertical bounds of every complete drawing. At text size the
Regular advances also match 0.700 except for the four diagonal ticks.
The taller mixed braces, flattened parentheses, marked brackets and shells
need more horizontal room. Each extensible delimiter now uses the same
advance for its last fixed drawing and every part of its assembly. Grade
changes the stroke and leaves the advance alone.

## Complete drawings

The size column names the last fixed drawing after the base. The first
variant is `.s01`. In 0.700 the Roman MATH records stopped at `.s07`
(2590 units) for U+27E8 through U+27EB. The new records expose all
36 taller drawings to math layout engines in both faces.

| Character | Code point | Last size | Detail checked in the proofs |
| --- | --- | --- | --- |
| ( | U+0028 | `.s12` | The upper and lower bows share a tangent. The back straightens gently as the height grows so that the last size accepts the full 312-unit overlap. |
| ) | U+0029 | `.s12` | The terminals end 30 units from the inner edge at Regular. The right bow meets the straight join at the exact reflected x position. |
| [ | U+005B | `.s12` | I kept the 329-unit Regular advance and made the two square returns slightly lighter than the stem. |
| ] | U+005D | `.s12` | The foot and cap extend equally to the left. Their weight follows the square corners at all widths. |
| { | U+007B | `.s12` | I narrowed the cut at the middle in the light weights and gave the inside cusp more air as the arms thicken. |
| } | U+007D | `.s12` | The right shoulder turns into a flat terminal. Its stem is centred at the largest size so a mixed brace can borrow either end. |
| &#124; | U+007C | `.s12` | The vertical rule sits on the cell centre. The text bar retains its distinctive 1001-unit height, including 241 units below the line. |
| / | U+002F | `.s12` | The diagonal takes its weight perpendicular to its slope and ends flat on the baseline and cap line. |
| &#92; | U+005C | `.s12` | A reflected cut gives the backslash the same margins as the slash even at high grade. |
| ⁄ | U+2044 | `slash.s12` | The 130-unit advance and intentional overhang on both sides let the diagonal enter a fraction. The large MATH sizes use the solidus. |
| ‖ | U+2016 | `.s12` | I adjusted the pitch around the two lighter stems so a channel remains visible at Black condensed. |
| ⌈ | U+2308 | `.s12` | The long top ledge continues at the first assembly size. Previously it shrank to the breadth of an ordinary square bracket. |
| ⌉ | U+2309 | `.s12` | I kept the same reach to the left at every step and checked the open end where the extender meets the top. |
| ⌊ | U+230A | `.s12` | The open stem has no cap. Its enlarged foot and the ceiling above share one upright. |
| ⌋ | U+230B | `.s12` | I aligned the right edge of the foot with the right ceiling and kept the inner cut square. |
| ⎰ | U+23B0 | `.s12` | The left upper curve runs directly into the right lower curve, with the stem centred between the opposing tips. |
| ⎱ | U+23B1 | `.s12` | The reflected section formerly switched from 368 to 870 units of advance at the first assembly. It now reaches 870 gradually. |
| ❲ | U+2772 | `.s12` | The light shell uses a short single diagonal at each end. The outside tip is slightly thinner than its upright. |
| ❳ | U+2773 | `.s12` | A narrow bevel keeps both joins light when the condensed return approaches the back. |
| ⟅ | U+27C5 | `.s12` | The broad top hook turns into a gently inclined waist. I opened the lower return and cut the end on a slight angle. |
| ⟆ | U+27C6 | `.s12` | The free lower end points left. I kept the one-unit extra height at the top of the last drawing. |
| ⟦ | U+27E6 | `.s12` | Two rails enclose one rectangular counter. The new assembly matches the 876-unit advance of the largest fixed drawing. |
| ⟧ | U+27E7 | `.s12` | I kept the right rail continuous through both mitres and the thinner crossbars projecting inward by equal amounts. |
| ⟨ | U+27E8 | `.s20` | A very short flat controls the outer point. The inside vertex compensates for the increasing steepness in the largest sizes. |
| ⟩ | U+27E9 | `.s20` | I checked the centred inner point and grew the outer bearing through size 20 to preserve the space after the closing sign. |
| ⟪ | U+27EA | `.s12` | A pair of constant-pitch chevrons needs a lighter stroke. Their separation widens gradually through size 12. |
| ⟫ | U+27EB | `.s12` | Both upper cuts lie on one line. The narrow channel stays open all the way through the bend. |
| ⟬ | U+27EC | `.s12` | A second upright meets the two sloping arms. I kept the inner slope parallel to the outside of each arm. |
| ⟭ | U+27ED | `.s12` | The right shell has one tapered opening, including at the tight corners of the Black caption drawing. |
| ⟮ | U+27EE | `.s12` | The shorter turns let a long upright show even at text size. New end pieces keep the flattened silhouette in assemblies. |
| ⟯ | U+27EF | `.s12` | The reflected end caps use the same cut. I replaced the borrowed 946-unit parts with pieces fitted to its own 608-unit final size. |
| ⦀ | U+2980 | `.s12` | Three equal strokes divide the cell into two equal gaps. I retained the bracket depth, distinct from the deeper single and double bars. |
| ⦃ | U+2983 | `.s12` | The cusped stroke follows the left brace. The second rail meets the square terminals and remains clear of the inner cusp. |
| ⦄ | U+2984 | `.s12` | The straight rail stays on the left through the centre and both extenders. I aligned it to the last fixed drawing. |
| ⦅ | U+2985 | `.s12` | I split the inner Béziers where the two walls meet. The pointed ends remain light, even with a very long white opening. |
| ⦆ | U+2986 | `.s12` | The two arcs converge smoothly with equal wall thickness at the tips. The gap stays open in the condensed cut. |
| ⦇ | U+2987 | `.s12` | The inside edge runs straight between the ends. I calculated the turn to meet that edge without a dark knot. |
| ⦈ | U+2988 | `.s12` | The outside bow is on the right. Both sides of the opening continue into the new 782-unit assembly. |
| ⦉ | U+2989 | `.s12` | I flattened the left vertex slightly and shortened the white triangle to leave a full stroke at the two acute corners. |
| ⦊ | U+298A | `.s12` | The binding bar closes the inner left side of the pointed bracket. I checked the triangular opening at maximum grade. |
| ⦋ | U+298B | `.s12` | A detached, lighter rule sits under the foot with a gap that increases slightly through the sizes. |
| ⦌ | U+298C | `.s12` | I set both ends of the underbar flush with the right foot and kept the corner clear of the rule. |
| ⦍ | U+298D | `.s12` | The tick descends from the upper left. I widened the text size by 57 units to keep the diagonal evident at Black. |
| ⦎ | U+298E | `.s12` | The mark rises from the lower right. Its reflection is U+298F and its full-length upright matches the ordinary bracket. |
| ⦏ | U+298F | `.s12` | A light diagonal rises towards the centre from the lower left. It ends inside the reach of the foot. |
| ⦐ | U+2990 | `.s12` | The upper right tick descends to the left. It reflects U+298D without changing vertical position. |
| ⦑ | U+2991 | `.s20` | I shifted the dot away from the point as the stroke thickens. It remains separate from the angle up to size 20. |
| ⦒ | U+2992 | `.s20` | The dot sits on the same centre line as the right vertex. I checked the gap on both sides at caption size. |
| ⦓ | U+2993 | `.s12` | A less-than sign cuts the left arc to form a single white triangle. The angle stays compact at large sizes. |
| ⦔ | U+2994 | `.s12` | The point faces right and the arc crosses both arms. I gave the middle part straight connections above and below the mark. |
| ⦕ | U+2995 | `.s12` | The greater-than sign crosses two left arcs and leaves two windows. The arcs use a finer stroke than the single version. |
| ⦖ | U+2996 | `.s12` | I reversed the direction of both the sign and the arcs. The two gaps between the uprights remain aligned through the assembly. |
| ⦗ | U+2997 | `.s12` | I broadened the black shell through its middle and tapered the ends to the same cut used by the lighter shell. |
| ⦘ | U+2998 | `.s12` | The right stem remains solid at Thin. I increased the pitch of both end cuts to distinguish its silhouette from a square bracket. |
| ⦚ | U+299A | `.s12` | Nine alternating strokes put the top cut on the left and the foot on the right. The folds keep even spacing. |
| ⧘ | U+29D8 | `.s12` | Ten strokes put both ends to the left. I checked the five inward points at all sizes. |
| ⧙ | U+29D9 | `.s12` | The return moves to the right at both ends. The central turn matches the height of the one on the left fence. |
| ⧚ | U+29DA | `.s12` | Two folded lines share the left fence's phase. I kept a clear zigzag channel between them in the condensed weights. |
| ⧛ | U+29DB | `.s12` | Both ends face right. I checked the interval through every turn and gave the longest sizes more separation. |
| ⧼ | U+29FC | `.s12` | The two curved arms run into a short upright face at the centre. The added depth reaches 3779 units in the last drawing. |
| ⧽ | U+29FD | `.s12` | I preserved the inward curve at each terminal and reflected the centre about the vertical axis. |
| ｛ | U+FF5B | — | The short brace retains its cap-line top and 1000-unit Regular cell. I centred it by moving the old ink 50 units to the left. |
| ｝ | U+FF5D | — | The right fullwidth brace shares the new centre. I checked the paired cusp height against the shorter cap-line cut. |

## Script cuts

Each script cut uses its own pen and spacing at the original vertical bounds.
The advances below are for Regular in units per 1000 em.

| Base glyphs | `.ssty1` | `.ssty2` | Check |
| --- | ---: | ---: | --- |
| parenleft, parenright | 417 | 466 | The bow grows wider to keep the middle open. Each terminal stays clear of the adjacent letter. |
| bracketleft, bracketright | 399 | 447 | I lengthened the square returns with the added width so the bracket remains distinct from the bar. |
| braceleft, braceright | 459 | 513 | The wider centre lets the two inside curves turn sharply into the cusp. |
| slash, backslash | 466 | 522 | Both slants have matching cuts and equal bearings of 22 and 41 units respectively. |
| bar | 489 | 528 | The rule becomes progressively heavier in the scripts and stays centred in the wider cell. |
| uni27E8, uni27E9 | 497 | 550 | The two diagonals flatten slightly with the wider body. I kept the vertex on the centre line. |

## Assembly pieces

Each row lists the MATH part order from bottom to top. The asterisk
marks a repeatable piece. Both appearances of a middle extender grow
together. The first copy of a simple vertical bar is fixed. Twelve new
pieces let the four floor and ceiling signs and the two flattened
parentheses keep their own shapes through the transition.

| Base | Parts in order | Regular advance |
| --- | --- | ---: |
| ( | `uni239D uni239C* uni239B` | 946 |
| ) | `uni23A0 uni239F* uni239E` | 946 |
| [ | `uni23A3 uni23A2* uni23A1` | 743 |
| ] | `uni23A6 uni23A5* uni23A4` | 743 |
| { | `uni23A9 uni23AA* uni23A8 uni23AA* uni23A7` | 870 |
| } | `uni23AD braceright.ext* uni23AC braceright.ext* uni23AB` | 870 |
| &#124; | `bar.x bar.x*` | 535 |
| ‖ | `uni2016.x uni2016.x*` | 653 |
| ⌈ | `uni2308.x* uni2308.t` | 917 |
| ⌉ | `uni2309.x* uni2309.t` | 917 |
| ⌊ | `uni230A.b uni2308.x*` | 917 |
| ⌋ | `uni230B.b uni2309.x*` | 917 |
| ⎰ | `uni23AD uni23AA* uni23A7` | 870 |
| ⎱ | `uni23A9 uni23AA* uni23AB` | 870 |
| ❲ | `uni2772.b uni2772.x* uni2772.t` | 539 |
| ❳ | `uni2773.b uni2773.x* uni2773.t` | 539 |
| ⟦ | `uni27E6.b uni27E6.x* uni27E6.t` | 876 |
| ⟧ | `uni27E7.b uni27E7.x* uni27E7.t` | 876 |
| ⟬ | `uni27EC.b uni27EC.x* uni27EC.t` | 652 |
| ⟭ | `uni27ED.b uni27ED.x* uni27ED.t` | 652 |
| ⟮ | `uni27EE.b uni27EE.x* uni27EE.t` | 608 |
| ⟯ | `uni27EF.b uni27EF.x* uni27EF.t` | 608 |
| ⦀ | `uni2980.x uni2980.x*` | 975 |
| ⦃ | `uni2983.b uni2983.x* uni2983.m uni2983.x* uni2983.t` | 1000 |
| ⦄ | `uni2984.b uni2984.x* uni2984.m uni2984.x* uni2984.t` | 1000 |
| ⦇ | `uni2987.b uni2987.x* uni2987.t` | 782 |
| ⦈ | `uni2988.b uni2988.x* uni2988.t` | 782 |
| ⦋ | `uni298B.b uni23A2* uni23A1` | 743 |
| ⦌ | `uni298C.b uni23A5* uni23A4` | 743 |
| ⦍ | `uni23A3 uni23A2* uni298D.t` | 743 |
| ⦎ | `uni298E.b uni23A5* uni23A4` | 743 |
| ⦏ | `uni298F.b uni23A2* uni23A1` | 743 |
| ⦐ | `uni23A6 uni23A5* uni2990.t` | 743 |
| ⦓ | `uni2993.b uni2993.x* uni2993.m uni2993.x* uni2993.t` | 1062 |
| ⦔ | `uni2994.b uni2994.x* uni2994.m uni2994.x* uni2994.t` | 1062 |
| ⦕ | `uni2995.b uni2995.x* uni2995.m uni2995.x* uni2995.t` | 1136 |
| ⦖ | `uni2996.b uni2996.x* uni2996.m uni2996.x* uni2996.t` | 1136 |
| ⦗ | `uni2997.b uni2997.x* uni2997.t` | 619 |
| ⦘ | `uni2998.b uni2998.x* uni2998.t` | 619 |

The two ordinary parenthesis tips each provide a 312-unit straight
connector. The four crossed parentheses have 528 units at either end
and 270 on either side of the centre. This leaves 1596 units of available
overlap in the first five-piece assembly, enough to reach 3769 units
without a jump. I measured both strokes at each join in hollow and
double forms, and all three strokes for the triple bar.

I checked the rounded TrueType outlines at all 72 masters and at 18
interior positions per glyph. Counters and separate marks kept their
counts. For the assemblies I compared the complete straight areas at
each join with zero through three copies of each extender, giving
31,824 comparisons. With the 100-unit minimum overlap, the permitted
height intervals cover the range from each last fixed size through
15 em in both faces.

## Encoded assembly pieces

The same short part can belong to several larger signs. Here the check is
about the shape at the seam, independently of the size of the whole fence.

| Part | Detail checked in the proofs |
| --- | --- |
| ⎛ | At the head of the left parenthesis the diagonal descends into a vertical segment. Leave the last 312 units available for overlap with either the extender or foot. |
| ⎜ | Centre the straight run under the lower edge of the opening parenthesis head. Both sides align with the upper edge of its foot. |
| ⎝ | Begin with the full vertical overlap at the upper left. Soften the turn into the long ending at the right. |
| ⎞ | Preserve the reach of the inside tip at the upper left. The outer contour straightens into the same flat ending as the following extender. |
| ⎟ | Align the right parenthesis stem on the reflected centre line. Keep the same advance as the two curved parts. |
| ⎠ | The opening on the left is as deep as that of the head. The vertical stroke at the top reaches the joint at its full weight. |
| ⎡ | Keep an uninterrupted square corner and a level top. The descending stem also fits the bracket with a tick under its foot. |
| ⎢ | Check both upright edges against the upper horizontal of the ceiling and the lower horizontal of the floor. |
| ⎣ | A lighter foot projects right from the long stem. The inside angle stays square, including where it continues a marked bracket. |
| ⎤ | Check the exposed end of the left-facing rule. The right edge remains exactly upright across a run of extenders. |
| ⎥ | Match the width and position of the right bracket stroke. Its cap and foot both end flush with the extender at the outside. |
| ⎦ | End the bracket at a clean right angle. The reach of the foot equals that of the cap through all weights. |
| ⎧ | At the top of the left brace carry the taper smoothly into the upright. The stem is centred for the opposing curves of the mixed brace. |
| ⎨ | Balance two turns around a narrow left point. Leave a straight section at both ends of the centre piece for a short assembly. |
| ⎩ | Retain a smooth transition from the middle straight into the bottom hook. Its end points right at the same height as the opposite foot. |
| ⎪ | Reuse the central straight section on both sides of the brace. Check its thickness against the narrowest parts of both cusps. |
| ⎫ | Reflect the upper hook and keep a straight lower edge on the centre line. Check against the bottom of the mixed left brace. |
| ⎬ | Both curves reach the right cusp at equal distances from the centre. Preserve the inside notch as grade increases. |
| ⎭ | Carry the central upright into a left-facing turn without a corner on the outside. Match its full width to the head. |
