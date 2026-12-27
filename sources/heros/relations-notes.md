# Review of mathematical operators and arrows

I checked the 0.700 Roman and Italic inventories against both the character
map and the MATH table. Of the 944 encoded signs in U+2190–22FF, U+27C0–27FF
and U+2900–2AFF, 836 belong here. The other drawings belong to the
constructions or to the Greek alphabet (∂ and ∇). I included + = < > × ÷ ±
to keep the ordinary arithmetic in step, along with 24 Unicode variants
and 22 feature alternates. The same 889 upright drawings serve both faces.

I inspected the signs in order by code point and recorded the drawing
decisions below by family. In the 0.700 interpolation review 162 base
signs in each face changed their number of islands or counters, or their
winding. Together the two lists identify 163 distinct base signs. Ten of the alternate drawings were also flagged. A common
failure was a small rule or arrowhead touching its neighbour at just
one end of an axis. Simply moving the marks apart at Regular can leave
an unacceptable gap at Thin.

The drawings use an axis at 278 in 1000 units. Grade affects the strokes
inside each advance. Small optical sizes and the two levels of subscripts
and superscripts have more room for their finer lines. A busy sign has
a slightly finer stroke, especially in the heavier masters. Its gaps are
measured between the edges of its parts.

## Comparisons and operators

| Signs | Assessment and decisions |
| --- | --- |
| + − = × ÷ ± ∓ < > ≤ ≥ ≠ ≈ ≡ | The one-unit difference in the old comparison widths grew under condensation. All now share a 572-unit cell at normal width and text size. Keep the two halves of ± and ∓ apart. |
| ≔ ≕ ⩴ ⩵ ⩶ | A compound keeps the same width ratio to the ordinary cell across width and grade. Leave four distinguishable dots and two bars in ⩴. |
| ≤ ≥ ≦ ≧ ≨ ≩ ⋚ ⋛ ⪋ ⪌ ⪑ ⪒ | The old rows could touch. Lay out the rows from the bottom up, with progressively shorter angles and lighter rules in a stack. Keep the sloping middle rule of the Unicode alternates clear of both angles. |
| ≼ ≽ ⩽ ⩾ ⩿ ⪀ ⪁ ⪂ ⪃ ⪄ ⪓ ⪔ ⪕ ⪖ ⪗ ⪘ ⫹ ⫺ | Draw the parallel bar against its own arm. A dot may sit inside the angle, between arm and bar or above the top arm. These positions distinguish the related signs. |
| ≮ ≯ ≰ ≱ ≸ ≹ ⋠ ⋡ ⋪ ⋫ ⋬ ⋭ | A centred slash left a tiny triangle on some angles. Move it towards the open side, reduce its slope in the two opposing angles, and fit the vertical alternatives separately. |
| ≆ ≨ ≩ ⊊ ⊋ ⋤ ⋥ ⋦ ⋧ ⋨ ⋩ ⪇ ⪈ ⪉ ⪊ ⪱ ⪲ ⪵ ⪶ ⪹ ⪺ ⫋ ⫌ | A partial cancellation belongs to the lower component. Reserve room above it so that it cannot turn into a cancellation of both rows. Preserve the different cut specified by the Unicode variants. |
| ∼ ∽ ≂ ≃ ≅ ≊ ≋ ≌ ⋍ ⩪ ⩫ ⩬ ⩭ ⩰ ⩳ | Separate the crests and troughs in repeated waves. Reverse the phase in reversed tilde signs. Fit the high and low dots outside the area occupied by the wave. |
| ≍ ≎ ≏ ≐ ≑ ≒ ≓ ≗ ≘ ≙ ≚ ≛ ≜ ≝ ≞ ≟ ⩹ ⩺ ⩻ ⩼ | Give each accent a measured height. Cut the letters in “def” for this one small size, open the e, preserve the counter of d, and keep both question marks reading in the same direction. |
| ⊂ ⊃ ⊆ ⊇ ⊏ ⊐ ⊲ ⊳ ⊴ ⊵ ⪽ ⪾ ⫃ ⫄ ⫅ ⫆ ⫇ ⫈ ⫉ ⫊ ⫓ ⫔ ⫕ ⫖ | Keep round sets, square sets and normal-subgroup triangles distinct. Check both row order and opening direction of each repeated set. |
| ∈ ∉ ∊ ∋ ∌ ∍ ⋲ ⋳ ⋴ ⋵ ⋶ ⋷ ⋸ ⋹ ⋺ ⋻ ⋼ ⋽ ⋾ ⋿ | Fit the middle arm to each bowl. Check small and compact forms, centre strokes, overbars and the little membership suffixes independently. A reversed sign carries a forward slash. |
| ∣ ∤ ∥ ∦ ⊢ ⊣ ⊤ ⊥ ⊦ ⊧ ⊨ ⊩ ⊪ ⊫ ⊬ ⊭ ⊮ ⊯ ⫞–⫵ | The height of the assertion needs to accommodate all double arms and stems. Keep each bar count, direction and form of negation visible. The compact vertical bars retain the stroke of the full bars. |
| ≪ ≫ ⋘ ⋙ ⋐ ⋑ ⪡ ⪢ ⪣ ⪤ ⪥ ⪻ ⪼ ⫗ ⫘ ⫷ ⫸ | Increase the offset of nested shapes in the dark masters. The inner points and the short central rules need real clearance. |
| ∩ ∪ ⊌ ⊍ ⊎ ⊓ ⊔ ⋒ ⋓ ⟃ ⟄ ⩀–⩐ ⫙–⫝ | Choose the depth of the bowl for its contents. Keep the nested union and intersection clear at the bottom of the curve. Preserve round and square distinctions in the variant forms. |
| ∧ ∨ ⊻ ⊼ ⊽ ⋎ ⋏ ⟇ ⟑ ⩑–⩥ | Judge every interior V at the vertex. Open the diamond where the opposed wedges cross in ⩙. A pair of horizontal rules takes a lighter pen than a single one. |
| ⊕–⊝ ⦵–⦿ ⧀–⧃ ⨶–⨸ | Keep the outside circular even at condensed width. The inner mark of ⊕ or ⊗ meets the rim in the base design and clears it in the variation sequence. The distinction is reversed in ⊜. |
| ∅ ⦰–⦴ ⦻ ⊞–⊡ ⧄–⧍ ⨹–⨻ | Give the oval empty-set variant its own proportions. Check corner clearances especially for the superscripts on circles and the inner shapes of triangles. |
| ∟ ∠ ∡ ∢ ⊾ ⊿ ⦛–⦯ | The angle, arc, end dot and arrow must have consistent handedness across the rotations. The right-angle marker in ⦝ needs its own space next to the dot. |
| ⋈–⋌ ⟕–⟗ ⧑–⧗ | Compare the joined centre with the outside posts. Distinguish an open bowtie from its solid and vertically turned relatives. |
| ∀ ∁ ∃ ∄ ∆ ∎ | Adjust the horizontal bar in ∀ to leave a viable eye. Give ∆ exactly the capital delta of the text alphabet. |
| ∝ ∞ ⧜ ⧝ ⧞ | The old ∝ changed its counter at some settings. Keep the right lobe open and the left eye as clear as in ∞. Preserve both eyes when adding the stem in ⧞. |
| ∴ ∵ ∶ ∷ ∹ ⋅ ⋆ ⋮ ⋯ ⋰ ⋱ ⦁ ⦂ ⦙ ⫶ ⨾ | Balance the dots relative to the axis. Keep the spacing of the rows after rotation and allow a separate depth for the tail of ⨾. |
| ⊹ ⊺ ⋇ ⨡–⨵ ⨼ ⨽ ⧾ ⧿ ⋕ ⧣–⧧ ⧺ ⧻ ⩨ ⩩ | Place the small additions above or below the arms according to the particular operator. Open the middle of the two-bar grids and fit the Unicode tails to their own height. |
| ∾ ∿ ≀ ≬ ⊰ ⊱ ⊶ ⊷ ⊸ ⟜ ⧟ | Keep the eye between the crossed curves of ≬ open. Make the short terminal curls distinct from tildes. Put the dark and light circles of mapping signs on the right ends. |
| ⋄ ⟐ ⟠–⟣ ⧪–⧳ | Preserve the curved lozenge sides and the long filled diamond. Keep the error bars separate from the figure's counter and fully join their short central stems. |

## Arrows

| Signs | Assessment and decisions |
| --- | --- |
| ↔ ↞–↨ ↮ ⇠–⇥ ⇷–⇿ ⟴–⟷ ⟻ ⟼ ⤀–⤁ ⤅ ⤈ ⤉ ⤌–⤠ | Use one flared head with a short flat at its apex. End each shaft inside solid ink. Give double heads extra length and fit dashes between the tail and the join. Keep all five dots of ⤑ square and separated. Keep the end bars and diamond marks clear of the tips. |
| ↼–⇃ ⥊–⥡ | Check the barb and the direction independently. The top barb of a horizontal harpoon corresponds to the right barb of the upright design. Distinguish a tail bar from a stop in front of the point. |
| ⇍–⇔ ⇚ ⇛ ⟰ ⟱ ⟸–⟺ ⟽ ⟾ ⤂–⤄ ⤆ ⤇ ⤊ ⤋ | Put the channel between parallel shafts on the axis and continue it into the head. Extra rules, negations and repeated heads take progressively finer strokes. |
| ↹ ⇄–⇌ ⇵ ⇶ ⥂–⥄ ⥢–⥯ | Compare every row and direction. Keep the opposed barbs and the heavy opposing arrows clear at the centre, including the two vertical harpoon pairs. |
| ⇦–⇰ ⇳ | In ⇮ and ⇯ the small pedestals met the side slopes in the old heavy drawings. Fit each pedestal and stem around its own white counter. |
| ↖–↙ ↸ ⇖–⇙ ⇱ ⇲ ⤡–⤦ | Use a diagonal writing axis and then position the corner or horizontal tick. The enclosing square has to leave room for the point at both ends. |
| ⤧–⤲ | At a continuous crossing join the shafts. At an overpass leave a gap on each side of the upper shaft. Several old signs changed from one reading to the other. |
| ⥰–⥻ | Reserve a separate row for each tilde, comparison or subset and fit its width to the arrow above or below. |
| ↜ ↝ ↭ ⇜ ⇝ ⟿ ⤳ | Carry the wave into the head without a break or cusp. The short two-headed form has a separate wavelength. |
| ↯–↷ ↺ ↻ ⟲ ⟳ ⤴–⥁ | Use separate turns for the square elbows and the sweeping arcs. Check which end carries the point, especially the curved arrow pairs. Match the head to the tangent of the arc. |
| ↩–↬ ⥼–⥿ | Preserve the open hook and the closed loop. Check the upright fish-tail pair by rotating the whole tail including its short return. |

The pairs ∖ and ⧵, ⊥ and ⟂, and ⋮ and ⫶ intentionally share drawings. The glyphs remain
distinct in the character map.
