# The drawing system

Anodyne keeps the proportions of TeX Gyre Heros at reading sizes.
The drawings live here as compatible curves, explicit measurements,
script-specific forms and positioning rules. Open the [review](../../review/index.html)
to find a glyph by name, Unicode, hand or note. The page links each
drawing to its source. For work in a UFO editor, start with the
[editing guide](../../review/README.md#edit-a-drawing).

[Compare Heros and Anodyne](../../review/heros.html) at the same origin,
scale and baseline. The [measurement notes](overlay-notes.md) cover the
shared Latin, Greek, small capital, figure and symbol drawings.

## The 72 locations

Every weight meets **both widths, all three grades and all three optical
sizes** within each slant. These are the coordinates in the designspace.

| Axis | Design values | Default |
| --- | --- | --- |
| Weight | 100, 400, 705, 900 | 400 |
| Width | 62.5, 100 | 100 |
| Grade | −100, 0, 150 | 0 |
| Optical size | 6, 14, 72 | 14 |

User weight 700 maps to design weight 705. The axis map in the exported
designspace matches `avar` in the fonts. Keep corresponding contours,
control points and components in the same order. Grade changes the ink
within a fixed advance. A wider counter, extra space at a join and a
different length of terminal can all be set independently of advance.

[proportions.py](proportions.py) sets the reference widths and bearings.
[drawing.py](drawing.py) defines the drawing box, paths and transformations.
[alphabet.py](alphabet.py) chooses a design from the character, hand,
variant, optical level, position and slant. The `ssty` level controls
the drawing for a mathematical index. It is independent of page size
on the `opsz` axis. The body's italic, the mathematical italic and
the slant of the Script pen have different rules.

## Where the shapes live

| Drawings | Entry points and records |
| --- | --- |
| Latin, figures, variants and monospace | [latin.py](latin.py), [figures.py](figures.py), [special.py](special.py), [Latin notes](latin-notes.md) |
| Extended Latin and IPA | [extensions.py](extensions.py), [extended.py](extended.py), [phonetics.py](phonetics.py), [historical.py](historical.py), [additional.py](additional.py) |
| Greek and historical Greek | [hellenic.py](hellenic.py), [historicalgreek.py](historicalgreek.py), [Greek notes](greek-notes.md) |
| Cyrillic | [cyrillic.py](cyrillic.py), [slavonic.py](slavonic.py), [titlo.py](titlo.py) |
| Script, Bold Script and Chancery | [roundhand.py](roundhand.py), [pen studies](roundhand-notes.md) |
| Fraktur and Bold Fraktur | [blackletter.py](blackletter.py), [pen studies](blackletter-notes.md) |
| Double-struck | [blackboard.py](blackboard.py), [channel studies](blackboard-notes.md) |
| Arabic mathematical letters and signs | [matharabic.py](matharabic.py), [arabicsigns.py](arabicsigns.py) |
| Devanagari | [devanagari.py](devanagari.py), [joins and mark notes](devanagari-notes.md) |
| Accents, modifier signs and other marks | [accents.py](accents.py), [diacritics.py](diacritics.py), [modsigns.py](modsigns.py) |
| Signs, punctuation, shapes and controls | [punctuation.py](punctuation.py), [supplements.py](supplements.py), [technical.py](technical.py), [pictorial.py](pictorial.py), [boxrules.py](boxrules.py), [controls.py](controls.py) |
| Operators, relations and construction parts | [operators.py](operators.py), [integrals.py](integrals.py), [largeops.py](largeops.py), [relations.py](relations.py), [arrows.py](arrows.py), [delimiters.py](delimiters.py), [stretch.py](stretch.py) |

The tables in `*-notes.md` and the [relations review](../relations-review.tsv)
record decisions about individual forms, groups and size variants. A
composite also inherits links to its actual components. [assessments.py](../assessments.py)
collects those references for [the inventory](../../review/README.md).

## From a recipe to a variable font

1. [finishing.py](finishing.py) opens the compiled layout font. It adds
   the optical axis and uses [selection.py](selection.py) to resolve the
   glyph order, drawing recipes, composites and features. The build stops
   if any glyph is left without a source.
2. [lattice.py](lattice.py) evaluates compatible masters. The conversion
   in [heros_anodyne.py](heros_anodyne.py) approximates corresponding
   cubics together and rounds to TrueType points. [editing.py](editing.py)
   applies any recorded UFO edits. The compiled `gvar` deltas include the
   interactions between axes. Verification compares the decoded result
   to the drawings, including flags and component offsets.
3. [placement.py](placement.py) measures each base and places its dependent
   components. [devanagari.py](devanagari.py) uses the pinned native Noto
   quadratics for the Devanagari repertoire in both slants. [controls.py](controls.py)
   supplies the spaces, visible diagnostic signs and zero-width controls.
4. [positioning.py](positioning.py) updates mark anchors, mathematical
   top accents and italic corrections. [kerning.py](kerning.py) uses
   reference pairs, the drawn profiles and [clearance.py](clearance.py)
   to fit text and mathematical pairs. Graded forms share the pair
   adjustment at each weight, width and size. Sparse kerning pairs give
   a high, sloping quotation mark room before a backslash or prime.
   The same check covers freestanding accents, IPA stress marks and
   the two index sizes. Consecutive en and em dashes still join.
5. The final pass installs `HVAR` and the clipping bounds. The
   [distribution step](../pipeline.py) takes the union of the slants'
   clipping bounds and builds the static and web files. A cache entry
   includes the compiled input, drawing sources, tracked edits and pinned
   dependency versions. The proof and documentation files can change
   without rebuilding the geometry.

The fonts in [texgyreheros](texgyreheros/) are TeX Gyre Heros 2.004
(CTAN `fonts/tex-gyre`). They remain unchanged and retain the
[GUST Font License](texgyreheros/GUST-FONT-LICENSE.txt).
See [Sources and licence](../../README.md#sources-and-licence) for
Anodyne's licence and the permission covering the adaptation.
