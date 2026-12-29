# Release checks and interpretation

The [design proof](../images/Anodyne-proof.pdf) and the [review](../review/README.md)
cover the final drawings. Use the proof to judge text colour, the
difference between hands and the rhythm of a line. To investigate a
single form, use the glyph name and slant from the review. Some names
refer to unencoded forms or assembly pieces.

The [lowercase proof](../images/Anodyne-lowercase.pdf) pairs the Regular,
Italic, Bold and Bold Italic settings in both widths with the original
TeX Gyre Heros cuts. Run `make lowercase-proof` to print it. For **a**,
the gold segment joins the outer notch to the nearest point of the
counter. For **e** and **n** the segments follow the angle of each
font’s stems. They cross the lower curve halfway across the advance
and the shoulder at 54% of the advance, respectively. All lengths are
in font units, including the sloped segments in Italic.

[The stroke tests](../tests/test_lowercase_built.py) also measure the
floor and head of **a**, the head and bar of **e**, the right turn of
**n** and the flat heel of **a**. The Heros comparisons use grade 0 and
optical size 14. Separate checks cover all 144 design locations,
including the lightest display and darkest caption settings.

The [accent tests](../tests/test_accents_built.py) compare the stroke of
small-cap Ç at y = 235 with the cedilla at y = −146. At sampled weights
through 250 the return stays within a quarter of the stem thickness.
The inside of the Vietnamese hook must rise and fall once, allowing
one unit of rounding. Check the full and narrow hooks and the stacks
with circumflex and breve at all 90 settings per slant.

In [Devanagari](../index.html?sample=devanagari#try), check **क़ु** and
**ज़ु** at weight 900. The short u needs to join the upright, with space
between its free end and the nukta. The test measures the intersection
after shaping, including the preceding vowel in **बंदूक़**. In **झु**
and **ॹु**, check for a single join at the baseline. The free tip of
the vowel should clear the descending stroke even in condensed text.

For the [IPA sample](../index.html?sample=phonetics#try), compare **ə˞**
with **ɚ** and **ɜ˞** with **ɝ**. Following the [Unicode guidance on
the rhotic hook](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-7/),
the font uses `ccmp` for the schwa sequence. The phonetic subset keeps
U+0259 with U+02DE so the pair reaches the same shaping run. Check the
spaced form **ə ˞** separately. The space should prevent the join.

The [Heros viewer](../review/heros.html) compares 899 drawings in
each of the eight styles, including 200 small capitals and 31 figure
variants. The [overlay notes](../sources/heros/overlay-notes.md)
describe the changes, pairing rules and measurement limits. `make heros-proof`
rebuilds the outlines and their areas. The browser test checks all
7,192 pairs, the movable cut and a link back to each Anodyne drawing.
The eight named strokes of **a**, **e** and **n** give 128 measurements
across the two families and eight styles. Each pink segment must have
the stated length to within 0.06 units, including rounding.

The [licence tests](../tests/test_licenses.py) check the pinned inputs
when available and verify the eight Heros files against CTAN. The font
checks compare OpenType name records 0, 13 and 14 in each TTF and WOFF2
with the release credits, licence and URL.

## What the checks measure

| Check | Coverage |
| --- | --- |
| `make check` | Regression tests, variable metrics, shaping, mathematical constructions, text and math subsets, and OpenType Sanitizer on every shipped font |
| `make verify-instances` | All four named static fonts compared with the variable masters, including outlines, MATH and shaped sequences. Included in `make check`. |
| `make verify-drawings` | Source and decoded outlines, flags, component positions and HarfBuzz advances, at all 72 masters in each slant |
| `make review` | Ink, connected regions, counters, bounds, advances and change across the axes at 72 masters, 12 cell centres and six further settings |
| `make catalog` | Both preceding checks, then generation of the inventory, feature access and links to drawing notes |
| `make check-interpolation` | Filled outlines at a further 378 positions, including isolated axis changes and ten points inside every four-axis cell |
| `make check-alphabets` | Every core letter pair in each hand at three index levels and 90 settings. Options include Greek accents and adjacent text and math signs. |
| `make verify-web` | Points and advances in every WOFF2 against its desktop variable source, including unencoded forms, over 90 settings |
| `make verify-demo` | Individual widths and full lines in the interactive alphabet panel at all 144 masters and both index sizes. Set `DEMO_BROWSER=webkit` to repeat in WebKit. |
| `make verify-viewer` | JavaScript interpolation and curve extrema compared with HarfBuzz at all 90 settings |
| `make qa` | Regression checks and the selected FontBakery profile, with separate static and variable installation sets |
| `make compare-alphabets` | Offline comparison of two masters or two releases, including outlines, advances and shaped lines in all four embedded subsets |
| `make offline-review` | Standalone HTML with the original font files. Checks source hashes, font versions and glyph order before export. |
| `make master-proof` | Searchable letter specimens at all 144 masters, with a round trip through embedded TrueType subsets |
| `make proof` | Pinned mathematical fonts in LuaLaTeX, with missing-character checks and raster previews |
| Browser tests | Actual text, feature switches, native MathML, Greek conversion, fallback, glyph viewer and mobile layouts |

The strict scan reports any missing drawing, unintended empty outline,
advance drift with grade, or loss of ink area between adjacent masters
towards Black, wider settings, darker grade or caption sizes. It flags
ink islands and enclosed spaces at or below 25 square units separately
from changes in the count of larger regions. In the 0.802
inventories eight block and shade tiles per slant have constant ink
area. Their stable coverage keeps neighbouring tiles aligned. The
older 0.700 inventories use the same coordinates. Areas below the
measurement threshold, intended joins and open counters need optical
review. Cross-check a suspected fault at reading size and in context.

There are 20,005 Roman and 20,024 Italic entries. The source check
examines 2,882,088 master instances and the outline scan covers
3,602,610 settings across glyphs. The viewer comparison allows half a
unit of advance rounding and 0.05 units for bounding coordinates. The
source comparison requires matching points at the master locations.
The same viewer check on the 0.700 archive covers 2,043,000 examples.
Four original Roman glyphs require the stored sidebearing to place the
left phantom point. Some original advances reach zero between masters.
The viewer uses the rendered positions for both comparisons.
The optional interpolation pass makes 15,130,962 additional comparisons
and records the locations, font hashes and any issues separately in
`build/review/`. All tests sample a finite set of locations.
The pair test checks 55,289,520 combinations in the seven hands. With
`make check-alphabets ALPHABET_CHECK=--accents` it covers 574,594,020
pairs, including Greek letters with a breathing, a length mark and a
tone. Add `--neighbours` to test 860,662,800 more pairs. Each core
letter appears before and after ordinary letters, punctuation, prices,
operators and encoded mathematical alphabets. The test removes characters
already covered within a hand. Both sides use the same index size.
Feature ranges keep adjacent Latin text in the ordinary face while the
seven sets are active. Use
`make check-alphabets ALPHABET_CHECK="--accents --neighbours"` for both
passes. The JSON reports give the two totals separately.

Every run checks all 3,870 entries in `ssty` per slant. Printed
forms need distinct outlines for text and both index sizes. The two
figure spaces and the punctuation space stay empty and follow the
advance of the corresponding zero or period at each size.

The column test shapes every ordered pair of tabular digits, the
figure space, the number sign, the figure dash and the twelve narrow
currency signs. It repeats the test with oldstyle and slashed figures.
It also checks the clearance of all 36 printed forms against each
other, including a change between lining and oldstyle in one row.

The desktop check compares all 80,058 glyphs across the four static files
to their variable masters at the precise stored axis coordinates. It checks
the points returned by HarfBuzz, advances, mathematical attachments, italic
corrections, kerns, variants, assemblies and constants. It also compares
glyph IDs, clusters and positions for 420,736 text pairs and 307,164
alternate alphabet pairs per static face. A separate set places the soft
hyphen, zero-width joiner and other invisible characters between letters.
Run `make verify-instances INSTANCE_CHECK=--mixed` to extend this check
to 3,075,828 sequences and compare another 3,825,936 pairs across text,
operators and mathematical alphabets per face.

To include every encoded pair, run
`make verify-instances INSTANCE_CHECK="--mixed --encoded"`. For each
of the 5,769 code points, the additional pass pairs it with all 5,769
characters in turn, separating successive pairs with spaces. It fixes
the direction to left-to-right, the script to Latin and the language to
English. It enables kerning and disables `liga`, `clig` and `calt`.
The four files give 133,125,444 ordered pairs. This measures agreement
between builds under the same shaping conditions. Collision checks and
language-specific tests run separately.

Separate measurements check
the 1,278 fixed size variants and 172 assembly pieces per slant against
their ink extents at the 90 settings. The smallest wide caron has a
dedicated 338-unit drawing. The text accent can narrow to fit its letter.

The grade test inspects every advance referenced in `HVAR` and every
horizontal advance adjustment in `GPOS`, including contextual lookups.
None may have a nonzero delta in a region supported by grade. Anchors
for accents can move with the ink. The plaintext tests include high
quotes before backslashes, separate accents against brackets and IPA
stress marks. A continuous rule made of two dashes should have no gap.
Between Thin and Regular the horizontal strokes of brackets can meet
the tips of a sloped letter or currency sign. Check `¥]`, `j⌉` and
`⟦„` at intermediate weights as well as at the masters. At size 10,
check the tail of `𝑗` after a closing bracket in Roman. The plain
text test also checks the first pair in `√[x]`. The radical in a
typeset formula has a separate rule attachment test.

The viewer shows one glyph at a time. To check a decomposed mark or
a language-specific alternate, use the type tester or a shaping test.

### Changes relative to the default drawing

These are counts of glyph names per slant with at least one change at
the 90 settings. The scan removes overlapping outlines first. The same
glyph can contribute to more than one row. An intentional contact can
trigger a flag. The [seven comparisons](../review/README.md#compare-the-seven-alphabets)
show the outlines at the same scale.

| Observation | 0.700 Roman | 0.700 Italic | 0.802 Roman | 0.802 Italic |
| --- | ---: | ---: | ---: | ---: |
| More separate pieces of ink | 1,511 | 1,563 | 0 | 0 |
| Fewer separate pieces of ink | 1,051 | 1,009 | 0 | 0 |
| Fewer enclosed white spaces | 548 | 544 | 0 | 0 |
| More enclosed white spaces | 1,379 | 1,396 | 0 | 0 |

Counting each entry once across these four rows gives 2,880 Roman
and 2,923 Italic in 0.700. None of the 40,029 entries in 0.802
changed its count of parts or counters at the sampled settings.

One comparison needs special care. In the earlier Roman Fraktur
`u1D525.ssty1` at 700 weight, 62.5 width, 0 grade and 72 optical size,
a near tangency can prevent the outline library from removing overlaps.
The scanner retries at two larger scales. It accepts a result only when
the directions, areas and counts agree in design units. This drawing
has one part and one counter at that setting.

For a specific example, use the glyph name and the first matching setting
in the [Roman](../review/0.700/Roman.tsv) or [Italic](../review/0.700/Italic.tsv)
archive. [The summary](../review/summary.json) lists the counts and file hashes.

### Drawings in the seven alternate alphabets

For each slant, match the `hand` entries in the new inventory to the
0.700 inventory by `sourceGlyph`, using `glyph` when the source name
is unchanged. Every matched entry has a different area of filled ink
at the default setting. A change to the advance alone would leave
that measurement unchanged.

| Alphabet | Redrawn from 0.700 | Added in 0.800 | Total |
| --- | ---: | ---: | ---: |
| Script | 914 | 1,438 | 2,352 |
| Bold Script | 710 | 1,630 | 2,340 |
| Fraktur | 916 | 1,424 | 2,340 |
| Bold Fraktur | 710 | 1,630 | 2,340 |
| Double-struck | 956 | 1,482 | 2,438 |
| Monospace | 730 | 1,670 | 2,400 |
| Chancery | 658 | 1,682 | 2,340 |
| **All seven** | **5,594** | **10,956** | **16,550** |

The totals count Roman and Italic separately, including accented
composites and both optical index sizes. A letter can occur in many
entries and share its base drawing across those entries.

## Source links in the review

[source_links.py](../sources/source_links.py) records statements while drawing the
default master for each slant. Lines used by fewer glyphs take priority so
a link can lead straight to a particular letter within a shared function.
A link is an entry point. Drawing helpers, branches for other masters and
manual overrides may also affect a shape. The two Fraktur outlines live in
module data, so their links use the original letter declarations. The
Devanagari links come from the fit across the master grid. Spaces lead to
the width rules. Composites reference their base and the placement code.

The inventory includes the source locations. `review/summary.json` records
the hashes of the drawing modules and note files with LF line endings.
The viewer uses them to detect edits since the last inventory.

## Browser font selection

Loading a font family does not guarantee that each character came from
it. In Linux WPE WebKit 27.2, a build that kept every mathematical
alphabet in one WOFF2 could show ℋ in Anodyne and 𝒜 in a system face.
The combined file expanded to about 37 MB. The text subsets now keep
each alphabet together, including the code points in Letterlike Symbols.
The size check allows 30 MiB per expanded text subset, just above the
size of the tested Italic Greek subset.

FreeType can fit the same outline differently to the screen if a subset
loses its Unicode mapping or the other letters used to estimate heights.
The Latin and mathematical alphabet files retain both encodings of the
letters. They and the Greek subset also keep 20 Cyrillic reference
letters. On Linux, FreeType groups some glyphs reached only through
substitutions with that script. The phonetic subset retains 31 Latin
reference letters so the IPA vowels follow the same baseline and
x-height as in the desktop font. Seven superscripts and 18 subscripts
provide the remaining [reference heights](https://raw.githubusercontent.com/freetype/freetype/VER-2-12-0/src/autofit/afblue.dat).
In FreeType 2.12.0, check the dot on **ʲ** in Condensed at weight 400,
grade −100 and optical size 72 at 16 pixels per em. Compare **ᵢ ᵣ ᵤ ᵦ**
in Regular at 11 and 16 pixels per em. The CSS ranges still select a
single file for each base letter. See the [FreeType auto-hinter properties](https://freetype.org/freetype2/docs/reference/ft2-properties.html#glyph-to-script-map)
and [the code that retains these mappings](../sources/build.py).

The two complete mathematical fonts preserve the joint layout tables.
Their CSS offers the matching TTF when a browser rejects the WOFF2.
Keep the relative path from `mathwebfonts/` to `variable/` intact.
`npm run test:webfonts` checks Chromium against the static reference
fonts, then forces the complete WOFF2 request to fail and checks the
fallback. `npm run test:webkit` runs the normal load path in WebKit.
For Firefox, run `npx playwright install firefox` and
`npm run test:firefox` to check both load paths.

Each check compares 1,618 advances per slant and family at the default
master. These include Latin, accented and mixed-script runs with each
of the seven stylistic sets. The complete face also has 42 short mixed expressions. Their
widths are checked against the static face in both a DOM span and a
single canvas run. Pixel comparisons in the demo exercise substitutions
that preserve advance width. The alphabet panel compares all seven
rows of `ABC abc 07` with their mathematical Unicode equivalents.
The text subset test also checks the actual pixels in both slants. It
compares ordinary letters with mathematical Unicode, and precomposed
accents with the same letters typed as combining sequences.

`make verify-web` also compares the shaped glyphs, advances and offsets
of every supported Latin set input against the desktop face in every
applicable subset. It covers the main line and both indices at the same
90 settings as the outline checks. The Latin subset keeps all 489
accented inputs with their bases and marks. Splitting these between
files changed 26 decomposed spellings. For example, ģ lost its raised
comma and the marks on ệ could stack differently. The check compares
both spellings against the same desktop glyphs and positions.

The test checks every sample against both glyph inventories first.
The Unicode conversion table contains one extra italic ligature,
U+1D6A6. Neither it nor its base U+1DF95 is in 0.700 or 0.802.
Comparing the two fallback widths would measure the system fonts.
The suite checks all 1,025 supported conversions and includes
`ß ẞ ſ ﬅ` as additional samples.

Pair positioning can stop at a font boundary. The text subsets keep
`Tą` together, but `₣]` and `𝒵∥` still cross between files. For short runs
that cross ranges, use [the complete family](../README.md#web-use) for
the entire expression. In Linux WPE WebKit 27.2, a possible line break
could also remove the adjustment in `€–€`, `₾–€` or `⌉𝑗`. The tester and
the span that measures it use `word-break: keep-all` to preserve those
pairs. The panel still allows wrapping at its edge.

An extra comparison covered the same 42 expressions at six locations
in both slants with kerning on and off. With the complete face and
`keep-all`, Chromium matched the HarfBuzz widths to within one design
unit. In WPE, `𝔄𝔄` measured 1,290 units at weight 320, width 87.5,
grade 65 and optical size 9. HarfBuzz measured 1,292. The two-unit
difference was the same in both slants with kerning on and off.

The first view at 1280 × 1000 requests Regular and a 166 kB subset for
headings and controls (about 5.5 MB in total). This keeps the complete
stylistic sets available on the first editable line. The header only needs
ordinary text, kerning and a few symbols, including ℏ. The [site font tests](../tests/test_site_font.py)
compare the outlines and advances of all 120 characters with the Roman
font at its 72 masters and the five intermediate weights used on the site.
The offline Heros viewer embeds this same subset.

The samples are exercised separately with the Unicode-range stylesheet.
The default text, alphabet and math panels
use the 14 pt masters. The controls switch to the full variable files
when another setting is requested. Reusing the same face across the
controls kept WPE WebKit responsive during repeated axis changes.

The browser tests scroll through the page, adjust all four axes and
compare the displayed width to the measured line. The readout stays
busy while the selected face loads. WebKit can briefly report an error
for the WOFF2 while loading the TrueType alternative. The tester waits
for the font set and a layout frame before clearing the notice.
The Chromium and Firefox tests also delay a request, return to the
default master during the download and select Bold again. They then
block both Italic sources to check the warning and recovery at the
default master. A separate test suspends the static Italic download with
`ss10` selected. The tester and the seven-row comparison must indicate
loading, report a fallback on failure and recover when Roman is selected.

### All master selections in the browser

Run `make verify-demo` after installing the browser tools in the
[demo instructions](../README.md#demo-development). Repeat with
`DEMO_BROWSER=webkit` and `DEMO_BROWSER=firefox`. The test enters the Latin
and Greek runs through the two input fields. It compares all 52 Latin
letters, ten digits and 335 Greek characters and mark sequences across
all seven hands. Hands without separate figures keep the text digits.
For each slant it selects 72 masters at the three script levels.

Each browser measures 1,200,528 isolated advances and 6,048 complete
lines. HarfBuzz shapes the same text with the desktop variable font.
At 200 px the limit is 1/32 px per letter and 1/4 px per line, allowing
for rounding along lines that can exceed 60,000 px. The test also reads
the selected axes, since advance widths alone cannot identify grade.
Each report records font, stylesheet, script and sample file hashes.
A changed input keeps a stale report out of the release archive.

The [offline comparison](../sources/compare_alphabets.py) keeps a hand’s Latin
and Greek letters together in the same subset. The proof stores one
TrueType subset per slant and release, compressed with gzip. The browser
decodes each file once. This keeps memory use steady when moving between
masters in WebKit. The check reads the four subsets back, matches each
glyph against the original, then checks the
substitutions and positions on Latin and Greek lines at all 72 settings.
It checks ordinary Latin, 489 accented characters and selected ligatures
with the new stylistic sets, as well as the corresponding mathematical
Unicode used in the 0.700 panel. The three sizes are shown at a common
scale. The 7,560 lines per font include both spellings of the letters.

## Office and graphics applications

In an isolated font configuration on Linux, LibreOffice Impress 24.2.7.2
selected the four static faces correctly and embedded Anodyne in its
PDF. With only the variable files present the same document selected
the extra-condensed width for each weight. Reordering the named
instances did not fix the selection. It worked with a test font
containing only normal-width menu entries. The distributed variable
fonts retain all 36 named styles per slant. For this application the
four static files are the reliable installation choice.

If you already use the two variable fonts on Linux, you can limit the
Impress font menu to the normal widths for one session. Close all
LibreOffice windows first. From the project root, run

```sh
FONTCONFIG_FILE="$PWD/sources/specimen/Anodyne-Impress.conf" libreoffice --impress images/Anodyne-office.odp
```

The [Fontconfig file](../sources/specimen/Anodyne-Impress.conf) loads
`/etc/fonts/fonts.conf` and hides only the 54 condensed Anodyne entries
from processes started by that command. In the five-slide test, the
left and right edges of all 435 words in the exported PDF matched the
static version. Impress used Type 3 for the variable bold faces in
that PDF. Prefer the static set for a PDF with four embedded TrueType
faces. Leave your system configuration unchanged.

To repeat the test, install the static set and open the
[editable specimen](../images/Anodyne-office.odp). Export it to PDF and
check the embedded fonts. The first page uses the four text styles.
Compare the following pages with the seven hands and text settings
in the design proof. On slides 2 and 3 the large Latin and Greek words
share a numbered stylistic set. The smaller letters beside each number
use mathematical Unicode for comparison. The examples on the last two
slides keep OpenType settings on the text itself.

Open the [live alphabet sheet](../images/Anodyne-alphabets.svg) in
Inkscape with the same four static fonts. Both words in a row use ordinary
text with the same numbered stylistic set. The three right columns use
the same font size. The second and third call `ssty` with values 1 and 2.
The [PDF](../images/Anodyne-alphabets.pdf) shows the intended result.
Inkscape 1.2.2 on Linux preserved all 234 requested glyphs across the
four fonts. We compared the 69 text boxes with bounds calculated from
the positioned Bézier curves, including the overshoots of Script.
For Aβ, Inkscape shapes Latin and Greek as separate runs.

The exported PDF used unlabelled glyphs for Greek and the index forms.
We matched the embedded outlines to the original letters in the SVG
and restored their PDF Unicode mappings. Copying any row now gives
Algebra, Θεώρημα and three Aβ pairs. The page instructions and a
2,600-pixel rendering remained identical after this change.

## FontBakery

[qa-policy.json](../sources/qa-policy.json) lists the selected checks. There are
no accepted failure exceptions. In particular, U+2E3C in Italic now
has an advance and the Italic character map includes U+2183. The two
directory checks keep duplicate family names from different installation
options separate. The GPOS type 7 compatibility check walks lookup and
extension records directly. It avoids copying the variation tables.
Raw logs, checks and warnings remain in `build/fontbakery/`. An interrupted
run cannot inherit a report from an earlier build.

The release profile checks unique and valid PostScript names, with a
separate test for the 31-character limit. The export shortens source
names in the `post` table. The viewer, source comparison and drawing
import use [the same mapping](../sources/heros/postscript.py). For example,
`uni03B1.anodyne.grk.fraktur` becomes `uni03B1.ss10`. All six desktop
fonts use Unicode name records for style, feature and axis labels.

Two additional universal diagnostics flag the U+00AD soft hyphen and
unreachable glyphs. Anodyne keeps U+00AD for character coverage.
The 16 Roman and 24 Italic forms outside the encoding, substitution,
math and component paths all have counterparts in 0.700. These include
unused accent components, construction alternatives and the legacy
return glyph. They remain accessible by name in the viewer and UFO
editor. Every one undergoes the same master comparison as a typed letter.

`math_signs_width` checks a wider group than the fourteen basic cells
`+ − = < > ≤ ≥ × ÷ ± ∓ ≠ ≈ ≡`. The basic set has a regression limit
of 1.25 units of advance spread. Compound, membership and geometric
symbols can need different widths to preserve their internal spaces.
The warning for those signs remains in the reports. The tests also
check that the proportions of `≔` and `⩴` relative to `+` survive a
change in width. These checks are independent of grade invariance.

The selected profile omits several resource-intensive universal heuristics.
Use `build/venv/bin/python sources/qa.py --full` for all of them. Allow
additional memory for whole-font contour and interpolation analysis.

## Mathematical layout

The [Latin shaping tests](../tests/test_latin_styles_built.py) use
the Unicode variant table as a second way to select the glyphs. In
both slants and all four static faces, A–Z and a–z with one of
`ss08`–`ss14` must match their mathematical equivalents at all three
sizes. Only `ss12` and `ss13` switch the ten digits. The test compares
glyph IDs, advances and offsets at all 144 variable font masters and in
the four static faces. In Monospace the bowls of P, R, Ρ and Ῥ must
widen at both index steps without changing the advance. Check these at
Black and 6 pt, where the horizontals reach their thickness limit.
A shared decomposition lookup handles accented
inputs only under these sets. It leaves the fitted composites
available for ordinary text.

In each variable font, check all 489 covered characters with a canonical
decomposition into an ASCII letter and marks, including the angstrom
sign. The tests compare precomposed and combining input and exercise
Romanian, Latvian, Marshallese, Navajo and Ewe forms. The hook of ą and
the horn of ơ must meet their base outlines. The acute of ḯ must clear
the diaeresis. For Vietnamese, check ỡ, ữ, ơn and ưi in each hand.

Each of the seven Greek hands has 336 targets before index sizes.
Tests cover the distinct alphabetic forms, composites, marks and the
two `ssty` levels. Some mathematical characters share outlines by
design. Check both the Unicode character and the active substitution
when comparing a pair.

The optional alphabet check shapes each hand as a complete run with
the relevant stylistic sets. It compares all 52 Latin letters, 66 Greek
letters and symbols, and the ten digits in Double-struck and Monospace.
It checks each selected drawing against the catalogue and uses the
actual advances from HarfBuzz. That gives 307,164 ordered pairs per
setting, or 55,289,520 comparisons across the two slants. Disjoint
control bounds rule out most intersections. For the remaining pairs
the test measures shared ink directly on the curves, with a tolerance
of 0.025 square units. This check covers the core alphabets. Running
text, accents and adjacent operators also need separate proofs. The
`--neighbours` option starts from 997 possible neighbours and tests 945
per hand, or 935 for the two hands with digits. Word shapes and a math
engine’s additional spacing still need to be judged in context.

The tests exercise plaintext pairs such as `𝒵∥` and `𝒱¼` without a
math engine's spacing. In a formula the layout engine can add italic
corrections and space for atom classes. For an exact intermediate
construction, `make instance` resolves the variable data and refreshes
the fixed construction measurements. Static kerning uses shared pair
sets and contextual positioning for large classes. This limits the
memory needed to cache a static font in LuaLaTeX. The legacy base
loader can read the pair sets for ordinary text and common mathematical
identifiers with operators. Currency symbols belong to both groups.
Check `€–€` and `₣]` in Italic. The en dash gains 8 units before
the euro. The franc gains 80 units before the closing bracket so its
long top stroke clears the bracket. Both adjustments are available in
LuaTeX base mode.
For the full set of combinations, including stylistic substitutions,
use HarfBuzz or the node renderer. The two forms of positioning treat
invisible controls such as a soft hyphen alike.
The multi-version math specimen disables text pair kerning inside
formulas to avoid copying that data into every size. Text uses HarfBuzz
with kerning.

Check the [root examples](https://japhba.github.io/anodyne/?math=roots#math-lab)
in a superscript, over a fraction and over a nested fraction. Compare
`\sqrt[3]{\frac{x}{y}}` in Regular and Bold. The index should clear
the long stroke. `tests/test_radical_join_built.py` checks this space,
the cap against `RadicalRuleThickness` and both edges of the stems
where an assembled radical joins. It includes mirrored signs and both
script sizes.

The [Chromium MathML painter](https://github.com/chromium/chromium/blob/main/third_party/blink/renderer/core/paint/mathml_painter.cc)
positions the rule separately from the sign. Some versions draw a step
where the two meet. In the demo `sources/math-radicals.js` uses the
difference between the right edges of the base and the root to detect
that layout. The browser continues to size the sign, assemble tall
roots and place indices. The demo reserves space for the rule above
the expression. Check the top of the T in `x^{\sqrt{T}}` at weight 900,
where a compact root can have less space than the thickness of the rule.
A border in the formula’s text colour keeps the join intact in forced
colours and in print, including when printing backgrounds is disabled.
`npm run test:math-browser` checks the rendered ink and clearance when
switching between static and variable faces.

Firefox and WebKit can draw a level join but keep the Regular bar
as the sign changes weight. When the difference approaches a device
pixel, the demo matches the bar to the selected weight and grade on
screen. The browser keeps its own bar for small indexed roots, tall
indices and tight spaces where the correction could touch a letter.
Printing and forced colours also keep the native rule in these browsers.
`npm run test:webfonts`, `npm run test:firefox` and `npm run test:webkit`
measure the bar over x in Thin and Black.

Anodyne's Devanagari uses the upright Noto forms in both slants. The
Arabic mathematical letters are intended for identifiers. General
Arabic prose requires an Arabic text font. None of the sampling tests
can establish the quality of every possible word or continuous setting.
