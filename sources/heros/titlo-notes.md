# Cyrillic abbreviation marks

The 55 marks all have zero advance. I compared the 0.700 Roman and Italic
outlines against the new Cyrillic text, including condensed Thin display and
Black caption. The 42 little letters have their own 214-unit Regular body,
pen widths and optical corrections. Small hooks, counters and overshoots
are fitted on that body. A cursive letter can take more space than the
upright letter, especially when it has two shoulders.

## Attachment

Use the top class for the 50 marks in `ABOVE`. Their lowest ink sits at the
same height as the combining accents. Include them on both sides of the
mark-to-mark lookup, including U+0487, U+A66F, U+A67C and U+A67D. This lets
a pokrytie sit above the letter in an abbreviation. The ordinary top gap,
reduced by 15 units on the second tier, leaves space around both layers.
Center the upper attachment of the miniature on its whole ink width. A
single ascender or dot can be well off that center.

The five marks in `ENCLOSING` belonged to the upper class in 0.700. Keep
them exclusively in the overlay class, with base and mark both anchored
at the middle of the ink bounds. I checked the five signs against the
following bases and their capitals using the rounded master outlines and
attachment points in both slants and all three sizes.

> авгдєѕзиѳіклмнѯопчрстѵфхѱѡц

The signs clear the base even after an 18-unit shift in any cardinal
direction. They extend beyond the advance. Leave space around an enclosed
numeral when setting it beside other letters or on close lines.

## Individual review

| Code and mark | Drawing decisions |
| --- | --- |
| U+0483 Titlo | Keep the two opposing rounded turns and connect them with one continuous bar. Preserve the step in Black. |
| U+0484 Palatalization | Lift the slow entry to the right, then drop the stroke vertically. Keep the low entry clear of the base. |
| U+0485 Dasia | Refine the reversed bulb and open its inner curl in Thin. Taper the lower exit to the right. |
| U+0486 Psili | Match the weight of the dasia. Reflect before applying the slant so both breathings lean with the text. |
| U+0487 Pokrytie | Keep a longer falling arm and a short upright entry. Leave space for a miniature between it and the base. |
| U+0488 Hundred thousands | Round all eight inverted cups with the breve pen. Move the diagonal cups clear of the corners of Д. |
| U+0489 Millions | Rotate eight tapered strokes in one sense and separate the outer tips. Allow more room over the head of Ѯ. |
| U+2DE0 Be | Narrow the upright neck and carry it above the bowl to a level cut with a slight rise. |
| U+2DE1 Ve | Open the two eyes separately. In the cursive the left edge curves around both eyes. |
| U+2DE2 Ghe | The small right-angle form needs a firm cap bar. The cursive takes a longer winding stroke with two open ends. |
| U+2DE3 De | Slightly reduce the stem weight to clear the space above the feet. Use a tall curled ascender over the italic bowl. |
| U+2DE4 Zhe | Preserve the central stem between the arms. In italic, spread the bows and run the crossbar through both joins. |
| U+2DE5 Ze | Echo the new з with two clear openings and a short middle bar. Protect the lower opening at Black. |
| U+2DE6 Ka | Raise the point where the leg branches from the upper arm. Leave both cuts clear of the staff. |
| U+2DE7 El | Keep the left foot short and round. The cursive shoulder starts farther to the left. |
| U+2DE8 Em | Flatten the inner point enough to keep the diagonals distinct in the dark master. |
| U+2DE9 En | A centered bar and two equally weighted uprights need enough width to retain both square recesses. |
| U+2DEA O | Use the small round overshoot and open the inside curve at the four transitions. |
| U+2DEB Pe | Give the upright a level cap and the italic a single shoulder. Preserve equal clear space between the stems. |
| U+2DEC Er | Extend the left stem below the bowl with a shortened descender. Measure the lower anchor from its tip. |
| U+2DED Es | Turn both ends of the bowl towards the opening to agree with the new с. Keep the cuts apart. |
| U+2DEE Te | The upright has one centered staff. The cursive needs almost half as much width again for two arches. |
| U+2DEF Ha | Spread the four ends and balance both diagonals across the crossing. |
| U+2DF0 Tse | Hold the dropped right foot away from the adjacent opening. Give the italic exit its own angle. |
| U+2DF1 Che | Preserve the high left entry and bend smoothly into the longer right stem. |
| U+2DF2 Sha | Equalize the two deep slots. The italic turns around both feet and rises to a square exit. |
| U+2DF3 Shcha | Extend the width beyond ша for the short descender. Keep an identifiable right corner on the cursive. |
| U+2DF4 Fita | Cut the two interior spaces separately above and below a light bar. |
| U+2DF5 Es-te | Carry the upper edge of es through the head of te. Extend the cursive to accommodate both shoulders. |
| U+2DF6 A | Fit the upper aperture and lower eye independently. Preserve the single-storey italic. |
| U+2DF7 Ie | Give the eye more air above the crossbar. Turn the lower end around to match the redesigned е. |
| U+2DF8 Djerv | Keep the little cross high and distinct from the arch, especially where the arms thicken. |
| U+2DF9 Monograph uk | Raise the two splayed ends above the ordinary body. Keep the waist high enough to leave an open lower counter. |
| U+2DFA Yat | Keep a short horizontal crossing high on the ascender and maintain the lower bowl's white space. |
| U+2DFB Yu | Lighten the left staff slightly. Let the bar enter the bowl without filling the eye. |
| U+2DFC Iotified a | Join the staff to a two-storey a in Roman and a single-storey a in Italic. Check the narrowest opening under the upper curve. |
| U+2DFD Little yus | Separate the central foot from both diagonals and open the triangular eye at its base. |
| U+2DFE Big yus | Flatten the sides of the upper triangle near the cap. Give both lower arches space beside the stem. |
| U+2DFF Iotified big yus | Widen the body to accept a separate left stem and short link. Retain the upper eye in Black condensed. |
| U+A66F Vzmet | The broader level bar has two downward ends. Distinguish both from the opposed turns of titlo. |
| U+A670 Ten millions | Place eight individually crossed pairs around the base. Keep the high pair clear of the head of Ѯ. |
| U+A671 Hundred millions | Carry each bracket beyond the widest omega and shorten its returns enough to clear the diagonal feet. |
| U+A672 Thousand millions | Balance the upper cross against the three lower bars. Separate the three bars on each side under heavy grades. |
| U+A674 Ukrainian ie | Keep the middle stroke short enough to leave the bowl open, unlike the closed eye of ie. |
| U+A675 I | Keep the diagonal rising between the two stems in Roman. Round the base into a single cursive turn. |
| U+A676 Yi | Replace the tiny round dots with separate squares to match the text diaeresis. Give each dot air above the stem. |
| U+A677 U | Shorten the lower return and carry the downstroke past the junction without broadening the join. |
| U+A678 Hard sign | Extend the head to the left of the staff and keep that projection visible beside the soft sign. |
| U+A679 Yeru | Allow a full white slot between the bowl and the detached right stroke. |
| U+A67A Soft sign | Draw the lower eye wide and keep its entry into the straight left edge crisp. |
| U+A67B Omega | Echo the curved sides of ѡ. Maintain the two low points and unequal center junction. |
| U+A67C Kavyka | Open a shallow cup with the same curved return used on the breve. Leave a short upright on each side. |
| U+A67D Payerok | Fit both edges of the left cup to the slope of the right staff. Keep the staff distinct from the straight exit of ч. |
| U+A69E Ef | Check both openings either side of the staff and shorten the projecting tips to fit an abbreviation stack. |
| U+A69F Iotified e | Separate the staff from the open bowl with a clear link, leaving the central arm free at the right. |
