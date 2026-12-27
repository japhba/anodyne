# Integral review

I checked 210 glyphs in the Roman and Italic release of 0.700. In each
face, 64 of these changed their number of components, number of counters
or winding across the sampled locations. The most visible defects were
the broken hooks of ∰, the thin diagonal left inside the bold ∲, the
collapsed arrows of ∱ and ⨑, and the crossed strokes of ⨎. Several
upright alternates still leaned, sometimes in the opposite direction.

The new forms share one drawing of each hook. The curves follow a
straight middle section. The slope is about 0.17 in text and 0.09 in
display at normal width. The upright hand has a genuinely vertical
middle. Around it I drew each ornament independently. Condensation
shortens the horizontal reach of the hooks and reduces their slope.
Grade changes the weight of the stem and the breadth of the cut while
holding both the advance and the spacing of repeated stems fixed.

## Individual checks

Each row includes both directions and sizes. The upright alternates use
the same ornaments, with allowance for the shorter span of their hooks.

| Sign | Drawing decision |
| --- | --- |
| ∫ | Keep the straight middle and the forward cut at both ends. The upper and lower hooks turn at the same rate. Give the two script sizes broader stems, longer hooks and extra side space. |
| ∬ | Fit each tip against the next outside curve. Allow the pitch to increase independently of the ink added by grade. |
| ∭ | The middle integral has open space on both sides at the top and the bottom. Keep the two intervals identical. |
| ∮ | Two open eyes divide the circular path. The earlier upright form still had the slope of an ordinary integral. |
| ∯ | Use a wider, flatter oval. The two outside eyes have to survive the bold stroke just as the larger middle one does. |
| ∰ | Preserve the three whole hooks at both ends. The old condensed heavy form lost part of the upper left hook. A flatter oval leaves room for four counters. |
| ∱ | Keep the clockwise upper arc and its tip separate from the stem on the right. Increase the cell when the end of the arrow needs more room. |
| ∲ | A clockwise arrow sits on the right of a complete ring. Use a slightly finer ring so its inner barb reads in Black. Keep the shaft at full weight through the ring. |
| ∳ | The tip points up. Its reach into the ring is the same as in ∲. In the reflected forms the complete arrow turns with the integral. |
| ⨊ | The sum has a high internal joint like ∑. Both the interior wedge and the counter to its right stay open inside the circle. |
| ⨋ | Shorten the sum to clear the inside return of each hook. Set its middle point into the stem, with a triangular opening above and below. |
| ⨌ | Four identical stems at a regular pitch. The outer hooks have the same weight as the inner ones. The longer row needs less italic correction. |
| ⨍ | A single horizontal bar meets the stem at its midpoint. Its weight is close to that of a minus. |
| ⨎ | Keep the two parallel bars absolutely horizontal. Their gap is explicit, so the two ends cannot turn into opposing spikes. |
| ⨏ | Keep the slash at 45 degrees even when the stem stands upright. In the original small upright drawing the stem bent sharply backwards. |
| ⨐ | The opening of the C faces right. Extend its tips far enough past the stem to distinguish it from the closed circulation sign. |
| ⨑ | A separate upward point ends the lower arc. In the heavy 0.700 design the point disappeared against the stem. |
| ⨒ | A square detour takes the stem around the right of the pole. Leave enough room between the dot and the two horizontal portions. |
| ⨓ | The detour is curved, with an open left side. Keep the stroke broad through the turn and the centre dot separate. |
| ⨔ | Turn the previous path halfway round, preserving the inclination of the two ends. The dot is on the open right side. |
| ⨕ | Complete the loop around the pole. The split in the stem is deliberate. Neither side of the circle touches the dot. |
| ⨖ | Two counters survive in the square, with extra care for the narrow corners on either side of the slant. The box stays level in both styles. |
| ⨗ | Point the arrow to the left and turn the other end down. Shorten its return and move the free end away from the stem. |
| ⨘ | Centre the cross on the shaft. Its arms keep the same angles as the multiplication sign. |
| ⨙ | The intersection mark opens down. The inside of the curve and the vertical ends leave an open interval on both sides of the stem. |
| ⨚ | Match the previous curve inverted. The lower turn meets the stem with neither an extra counter nor an interruption. |
| ⨛ | The rule above the upper terminal shares its rightmost edge. Leave extra space underneath the rule in the heavy weights. |
| ⨜ | The lower bar aligns with the low hook. Keep its different MATH height and slightly shorter display correction. |

## Construction and positioning

The two standard heights are 1131 and 2317 units around y = 327.5. The
height of the small ⨕ is 1134. The bars on ⨛ and ⨜ retain their original
larger heights. The modulo sum ⨊ follows ∑ at 1080 and 1512 around y = 322.
These heights describe the MATH variants. The ordinary relation signs
use the separate axis at 278.

The bottom piece is 1362 units high with a straight run of 1178 at its
top. The top piece is 1475 units high with a straight run of 1291 at its
bottom. Each hook therefore has 184 units for its turn. The extender is
straight for all 1362 units. I tested the connectors with ordinary and
repeated extenders, including an overlap of 100 and an overlap of 1178.
The pieces of ∬, ∭ and ⨌ now stay apart even at the outermost tips.

In addition to the 72 original upright substitutions, the 44 new ss02
drawings cover 22 reflected display signs, both script sizes of ∫ and
all four sizes and directions of ⨐ through ⨔. Their names are listed
by the source mapping in integrals.py. Upright integrals have zero italic
correction. The sloping single integral takes a little more correction in
text to bring the lower limit in. Multiple and display integrals retain
the original text-width corrections. The correction follows the reach
of the inclined stem as the width changes.

## Encoded assembly pieces

| Part | Detail checked in the proofs |
| --- | --- |
| ⌠ | The upper hook turns through the final 184 units. The long lower section aligns with the extender, including the upright and reflected assemblies. |
| ⌡ | At the lower end carry the end of the straight run into the returning hook. The terminal points away from the adjacent stem of a multiple integral. |
| ⎮ | A completely straight stroke joins the two hooks. Test more than one repetition to expose a cumulative shift along either edge of the stem. |
