# Controls, blanks and the missing character

I inspected the unencoded glyph IDs as well as the character map. The visible
direction indicators have a zero advance. A normal shaper hides these default
ignorable marks, so the glyph inspector selects each drawing directly.

## Diagnostic forms

| Glyph | Detail checked in the proofs |
| --- | --- |
| .notdef | Retain two open triangular counters on opposite sides of the slash. Match the cap height and keep the enclosing frame substantial at Thin. |
| uni034F | Sixteen dots surround the centre. Break the outer square at regular intervals so that the joiner reads differently from the dotted circle. |
| uni200E | Join the rightward arrow to a long vertical stem. Leave a sharp point and a clear lower barb. |
| uni200F | Reflect the entire arrow and stem around the zero-width origin. Its long barb points into the preceding run. |
| uni202A | A short horizontal projects to the right of a single tall stem. Distinguish the straight end from the point of the left-to-right mark. |
| uni202B | The left-facing top arm and stem share a square corner. The arm is the exact counterpart of the left-to-right embedding sign. |
| uni202C | A solid square caps the central shaft. Its uninterrupted edges distinguish the end of an embedding from the open override flags. |
| uni202D | Two open right-facing shelves share a vertical back. Keep the space between them visible above the shaft. |
| uni202E | Reverse the two shelves and their corner joins. The centre of the shaft remains on the origin. |
| uni206A | Keep one short upper arm and one long lower arm. The asymmetric outline identifies the inhibit flag. |
| uni206B | A hollow square above the stem separates the activate flag from the filled end-of-embedding sign. |
| uni206C | A solid downward triangle meets the stem without a gap. The point remains visible beside the shaft. |
| uni206D | The horizontal edge of the upright triangle lands on the stem. The point is above the other control flags. |
| uni206E | Leave a diamond-shaped opening inside the head. Extend the stem just inside the bottom point. |
| uni206F | Fill the head of the matching diamond. This numeral marker previously duplicated the inhibit-symmetric flag. |

## Spacing

| Glyph | Detail checked in the proofs |
| --- | --- |
| .null | Preserve the empty, zero-width null slot immediately after the missing-character glyph. |
| nonmarkingreturn | Match the current word space without adding contours to the legacy return glyph. |
| NULL | Keep the encoded U+0000 empty and at zero advance. Check it independently of the unencoded null slot. |
| CR | Use the same advance as the nonmarking return at all locations. Leave the outline empty. |
| NullMark | Keep the internal marking placeholder at zero width and with no ink. |
| space | A little under half a figure at Regular. Open the word gap at caption size and reduce it at display size. Grade leaves it alone. |
| uni00A0 | Match the ordinary word space through all four axes. Line breaking is the only intended difference. |
| uni2000 | Keep the en quad at half an em through the width changes. |
| uni2001 | Keep the em quad at a full em in the condensed cuts as well as the normal ones. |
| uni2002 | Match the en quad at 500 units, with no sidebearing movement. |
| uni2003 | Match the em quad at 1000 units. |
| uni2004 | Use the nearest whole unit to one third of the 1000-unit em. |
| uni2005 | Hold the four-per-em space at exactly 250 units. |
| uni2006 | Round a sixth of an em to 167 units in every master. |
| uni2007 | Track the current tabular zero so that a blank digit keeps the column aligned. |
| uni2007.ssty1 | Leave one first-index digit blank between adjacent runs. The space grows with that size’s wider zero. |
| uni2007.ssty2 | Reserve a full second-index cell even in the condensed faces. Check both edges against a pair of lining figures. |
| uni2007.tosf | Take the advance of the oldstyle tabular zero at the same master. |
| uni2007.tosf.ssty1 | Match the oldstyle index zero so a blank place lines up beside the low returns of 3 and 9. |
| uni2007.tosf.ssty2 | Follow the smallest oldstyle zero through the change in sidebearings and leave the entire cell clear. |
| uni2008 | Follow the period's advance even where the width and optical size change together. |
| uni2008.ssty1 | Align the digits on either side of an omitted decimal point using the first-index stop. |
| uni2008.ssty2 | Match the wider second-index period. Preserve that advance beside both sloping and upright figures. |
| uni2009 | Keep the thin space at the family's established 166 units. |
| uni200A | Leave a tenth of an em in the hair space, including at the narrowest width. |
| uni200B | A break opportunity must contribute no advance and no visible rule. |
| uni200C | The non-joiner remains inkless and introduces no gap of its own. |
| uni200D | The joiner stays at the same origin as the adjoining letter and adds no image. |
| uni2028 | Leave a zero-width line separator for the layout engine. |
| uni2029 | Keep the paragraph separator empty with no extra advance. |
| uni202F | Use the same 166 units as the breakable thin space. |
| uni205F | Hold the medium mathematical space at 222 units, close to four eighteenth-em units. |
| uni2060 | Remove the visible advance from the word joiner. An unbreakable boundary must keep the original measure. |
| uni2061 | Function application contributes no separate glyph width between the name and argument. |
| uni2062 | An invisible multiplication sign must leave the measure of the factors unchanged. |
| uni2063 | Keep the invisible separator at zero so it cannot mimic an explicit thin space. |
| uni2064 | An invisible plus contributes no ink or gap beside a fraction. |
| uni2066 | Do not allocate a cell to the start of a left-to-right isolate. |
| uni2067 | The right-to-left isolate starts without a gap, just like its left-to-right counterpart. |
| uni2068 | Keep the first-strong isolate direction-neutral in the drawing and spacing. |
| uni2069 | Give the closing isolate zero width so that it cannot add a trailing gap. |
| uniFE00 | The variation selector itself is empty. The selected zero supplies the visible stroke. |
| uniFEFF | The byte order mark and zero-width nonbreaking space remain blank and unmeasured. |
