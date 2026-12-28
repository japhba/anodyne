# Anodyne glyph review

[Open the viewer](index.html) · [Master studies](studies.html) · [Heros overlays](heros.html) · [Print the proof](../images/Anodyne-proof.pdf) · [Set a line of type](../index.html)

If you have the single-file edition, open `Anodyne-review.html` directly
in a browser. The measurements, both versions of the drawings and all
linked source files are inside. **Specimen** saves the 28-page proof.
**Save file** in a drawing note or source view saves the original text.
Use `make offline-review` to build this edition in `build/dist/`.

For the web edition, start a server from the root of the repository
or the unpacked font distribution.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local review](http://127.0.0.1:8000/review/). The page reads
the static fonts first and requests variable outlines when you move off
the default setting. A server without byte ranges may send both complete
variable fonts. No installed copy of Anodyne is needed.

## Follow a curve

The [master studies](studies.html) compare 0.700 and 0.801 at the same
scale. Start with [lowercase a, e and n](studies.html#lowercase). Move
the Roman slider towards Black to follow the joins as the strokes gain
weight. Move the Italic slider towards Extra Condensed to see how the
curves fit into a narrower space. In [Script B](studies.html#script),
watch the fine entry stroke as the weight approaches Thin.

Each slider has 31 measured positions. Use the arrow keys to step through
them, or select either endpoint by name. **Inspect** opens the glyph viewer
at the same coordinates with both versions overlaid. **Print all studies**
uses the current positions and prints one Roman and Italic pair per sheet.
In a saved PDF the inspection links open the public viewer, so they still
work when the PDF is copied to another computer.

Run `make studies` after rebuilding the fonts. Use
`make studies FONTS=build/dist/fonts` to sample a local build. Both
commands write `review/studies.html` and `build/dist/Anodyne-studies.html`.
Both editions work offline. For the standalone edition, keep
`Anodyne-review.html` in the same folder to follow the inspection links.
With Playwright and its Chromium browser installed, run
`node tests/studies.cjs chromium` to check both editions.

## Compare TeX Gyre Heros

[Open the overlays](heros.html) to compare eight styles at 1,000 units
per em. Each style has 668 shared characters, 200 distinct pairs of small
capitals and 31 figure variants. The fonts share a baseline and an origin.
Blue shows Anodyne alone, orange shows Heros alone and dark ink shows
where the shapes coincide. The dotted lines mark the advance widths.

For a local copy, unpack [Anodyne-heros.zip](Anodyne-heros.zip) and
open `Anodyne-heros.html` in a browser. All 7,192 comparisons and both
licences are in the file. The links to other proofs open online.

To check a particular stroke, choose the [join of a](heros.html#cut=regular&glyph=a&measure=join),
the [lower curve of e](heros.html#cut=regular&glyph=e&measure=floor)
or the [shoulder of n](heros.html#cut=regular&glyph=n&measure=shoulder).
The two pink lines follow the outlines of the respective fonts, including
the stem angle in Italic. **Measure strokes** also offers the upper and
lower curves of a, the bar and upper curve of e and the right turn of n.

Try a vertical cut across [the bowl of e](heros.html#cut=regular&glyph=e&measure=vertical&at=500).
The numbers under the drawings give the thickness of each stroke along
that line. Select another style to check the same letter. The address
bar follows your selection, so a link reopens the same measurement.
The letter buttons jump to **a**, **e** and **n** in any style. Use the
left and right arrows to step through the drawings in search order.

Use `make heros-proof` to rebuild the eight sheets from the variable
fonts and the pinned [Heros originals](../sources/heros/texgyreheros/README.md).
`npm run test:heros` checks the viewer in Chromium. See the
[drawing notes](../sources/heros/overlay-notes.md) for the comparison
method and the reasons for differences in the two families.

## Find a drawing

Press `/` to search. Try `𝒜`, `U+03D5`, `uni1F80.sc.ad.ss06`, `#0`
or a word from a note, such as `counter`. Clear the filters to see
unencoded glyphs, extenders and marks. The arrow keys step between
results. A glyph ID belongs to one slant of one release. Use **Copy link**
to save the name, slant, coordinates and current view together.

Select `ss10` in the feature menu and search for `A` to see
[Fraktur A](index.html#face=Roman&glyph=u1D504). The Latin sets reuse
the mathematical Unicode drawings. Searching for `C` with the same
filter finds [ℭ](index.html#face=Roman&glyph=uni212D) in Letterlike
Symbols.

Greek alternates use the OpenType feature as a suffix. For example,
[Fraktur α](index.html#face=Roman&glyph=uni03B1.ss10) is `uni03B1.ss10`.
Add `.ssty1` or `.ssty2` to select its index drawing. The original source
key `uni03B1.anodyne.grk.fraktur` works in search, saved links and
`make drawings` too. **Export editable masters** shows both names when
they differ. The UFOs use the same short names as the desktop fonts.

- [Thin Ç](index.html#face=Roman&glyph=Ccedilla&wght=100&wdth=62.5&GRAD=-100&opsz=72) shows how the turn of the cedilla follows the stroke of the letter.
- [Vietnamese hook](index.html#face=Italic&glyph=hookabovecomb&wght=700) shows the arch under the crown. Compare it with the [stack above ẩ](index.html#face=Italic&glyph=tone.0302.0309&wght=700).
- [Script A](index.html#face=Roman&glyph=u1D49C) has a fine rising line meeting a weighted leg.
- [Condensed black W](index.html#face=Italic&glyph=W&wght=900&wdth=62.5&GRAD=150&opsz=6) shows the space between the inner strokes.
- [Greek small capital](index.html#face=Roman&glyph=uni1F80.sc.ad.ss06) shows a breathing mark and a standing iota. Follow the component buttons to inspect their outlines.
- [Blackboard I](index.html#face=Roman&glyph=u1D540) shows the channel between the uprights.

The two panes use a common scale and follow the same four axes. Turn off
**Match 0.700 axes** to keep the reference at its default. Use this to
compare against the earlier Regular or Italic as you move the sliders.
For each slant the viewer uses original drawing names first,
then falls back to the earlier encoding where a new glyph has taken
over a character. A missing earlier drawing leaves the reference empty.
**Overlay** colours the older drawing orange. **Points** marks on-curve
points with squares and quadratic controls with circles. The guides show
the baseline, default x-height and cap height, origin and advance.
The grid thumbnails always use the default setting.

Open **Compare all 72 masters** below the sliders. Each group fixes
the optical size and width. Weights run across the columns, grades down
the rows. Select a cell to inspect it at full size or choose **Print
this sheet** for the selected slant, a common scale and the first design
note. The full set of notes stays available in the main view.
**Inspect extreme settings** below the measurements takes you to the
least ink, smallest counter and closest sidebearings among the samples.
If the earlier drawing changes its joins, counters or winding, **Inspect
a change in 0.700** shows how many samples are affected. Pick a row to
open the first example in both versions, with matched axes.

A letter and a combining accent can be separate glyphs in running text.
The viewer isolates one glyph, including the components of a composite.
Below the notes you can open a component at its own origin. **Used in**
shows every drawing that uses it directly. For example, search for
`uses:uni093C` to see the Devanagari forms built with a nukta. The
**By name only** filter lists internal and retained forms without
a character code, recorded feature, MATH construction or parent glyph.
Use the [type tester](../index.html) to see the effect of shaping, language
choice, spacing and OpenType features.

## Follow a drawing into the sources

Under **Drawing notes**, choose a line number to open the original note
in context. **Drawing source** opens the code for the selected form at
a highlighted line. For example, [Script A](index.html#face=Roman&glyph=u1D49C)
leads to the rising stroke in `roundhand_caps.py`. The two Fraktur weights
lead to the two outlines stored together in `blackletter.py`. Use the
component buttons to inspect the marks of an accented letter.

The viewer loads a source file only when you open it. Press Escape to return
to the drawing. On localhost and HTTPS, the viewer checks the file against
the review and warns if the indicated line may have moved. After changing
the drawings, rebuild the font and run `make catalog` on the updated files.

## Compare the seven alphabets

Each row shows the same character at the default and at one of the
other 71 masters. For example, at weight 100 the edges of Fraktur V used
to thin to a point and separate. The new joins retain a visible shoulder.
At the other extreme, the new Chancery ἆ has room for both marks even
in a narrow, dark caption.

![Seven pairs of default and selected masters in each release](../images/Anodyne-joins.png)

Open a comparison at the selected master and move one axis at a time.

| Drawing | Inspect |
| --- | --- |
| [Script A](index.html#face=Roman&glyph=u1D49C&GRAD=-100) | The hairline where the rising stroke meets the right leg |
| [Bold script A](index.html#face=Roman&glyph=u1D4D0&wdth=62.5&GRAD=150) | The white triangle above the bar |
| [Fraktur V](index.html#face=Roman&glyph=u1D519&wght=100) | The top shoulder and the pointed foot |
| [Bold Fraktur Q](index.html#face=Roman&glyph=u1D57C&wght=100) | The turn into the left stroke and the exit of the tail |
| [Double-struck x](index.html#face=Roman&glyph=u1D569&wght=700&GRAD=-100&opsz=72) | The continuous white diagonal through the crossing |
| [Monospace M](index.html#face=Roman&glyph=u1D67C&wght=700&opsz=72) | The two notches inside the uprights |
| [Chancery ἆ](index.html#face=Roman&glyph=uni1F06.ss14&wdth=62.5&GRAD=150&opsz=6) | The gap between the smooth breathing and the perispomeni |

## Read the measurements

[Roman.tsv](Roman.tsv) has 20,005 entries and [Italic.tsv](Italic.tsv)
has 20,024. Both include nonprinting controls, ligatures, unencoded forms,
script sizes, fixed operator sizes and parts of larger constructions. Each
slant maps 5,769 code points. Several characters can share a drawing.

Each row links to one or more of the 4,775 records in [Notes.tsv](Notes.tsv).
An entry for a composite includes notes on its actual base and marks.
Homographs, case pairs and repeated size variants can share observations.
The source path and line in the notes refer to the tables in
[the drawing sources](../sources/heros/) or the relations review.
The files are UTF-8 with literal tabs between columns. Read quotes as data.

| Column | Meaning |
| --- | --- |
| `glyph`, `sourceGlyph` | Production name and, when different, the original drawing name used to find the corresponding form in 0.700. |
| `advance`, `bounds` | Default advance and bounding box in units of 1/1000 em. Bounds run from lower left to upper right. |
| `minLSB`, `minRSB` | Smallest sidebearings in the sample. Overhangs are common in italic, script and attached marks. |
| `ink`, `minInk`, `maxInk` | Filled area in square units at the default and at the smallest and largest observations. |
| `islands`, `counters` | Ranges of connected ink shapes and enclosed white spaces after removing overlaps. The count excludes areas of 25 square units or less. |
| `minIsland`, `minCounter` | Area of the smallest measured ink island and counter, when present. |
| `minAdvance`, `maxAdvance` | Range of advances over all sampled locations. |
| `gradeDrift` | Largest advance difference between grades with the other axes held fixed. |
| `features` | Shaping or math access. A contextual feature can need surrounding text. |
| `parts`, `offsets` | Component names in drawing order with any named anchors, and the corresponding x,y offsets at the default setting. |
| `hand`, `source` | Drawing group and first linked drawing module. |
| `sites` | Source locations as space-separated `module:line` pairs. Each line is one-based. Composites also link to placement. |
| `notes` | Space-separated identifiers in the notes table. |
| Fields ending in `At` | Zero-based index of the first matching setting in `summary.json` before rounding. Blank when the relevant shape is absent or the total area is constant. |

[summary.json](summary.json) lists the 72 masters, 12 cell centres and
six additional intermediate settings. The scan inspects 3,602,610 glyph
instances across both slants. A separate comparison checks all 2,882,088
master instances against the source coordinates, flags, components and
advances. An optional `make check-interpolation` run covers 378 further
locations. It records tiny islands and counters, even when the number of
larger pieces stays constant. Run `make check-alphabets` to shape
all ordered pairs of core letters within each hand at all 90 settings,
including mixed Latin and Greek and both index sizes. The test also
compares the three drawings of every glyph with an `ssty` alternate.
Add `ALPHABET_CHECK=--accents` to include accented Greek and three-mark
combinations in the pairs. Use `ALPHABET_CHECK="--accents --neighbours"`
to check spacing beside ordinary letters, punctuation and mathematical
signs too. Sampling cannot establish the appearance of every possible
interpolation or word.

The [master book](../images/Anodyne-masters.pdf) takes the opposite view
from a single glyph’s sheet. It shows all seven hands together at one
location. The blue numbers and slant names link to the same layout at
another master. The two slants occupy facing pages.

The only current flags in each face are eight fixed-area block and
shading tiles. Their geometry keeps neighbouring tiles aligned. The
older results in [0.700](0.700/) use the same sample coordinates.
In those two TSV files, `firstAt` and `occurrences` follow the order of
`observations`. Each space-separated pair of corresponding entries gives
the zero-based index of the first matching setting and the number of
matching settings, relative to the default. Several observations may
apply at the same coordinate.
Each archive file ending in `.ttf.bin` contains an unmodified 0.700
variable font from the commit recorded in that folder. Each `.ttf.gz`
is the corresponding compressed static face. These are comparison files.
Install the new fonts from the [fonts directory](../fonts/) instead.

A flag points to a drawing worth inspecting. Several flags can refer to
one glyph, and some contacts or overhangs are intentional.

## Read offline

The optional `make inventory` target creates a searchable A3 proof at
`build/dist/Anodyne-glyphs.pdf`. Select a section in the contents or
a bookmark, or search for a full glyph name. A cell shows the default
Roman and Italic, Thin Roman at narrow width and display size, and
Black Italic at narrow width and caption size. The blue numbers take
you to the notes. Each note has a link back to a representative glyph.
The 28-page proof is a shorter selection for reading and comparison.

## Edit a drawing

Use the source checkout or the unpacked source archive with matching
compiled fonts. The viewer’s **Export editable masters** section prints
commands specific to the selected glyph and slant. These two examples
open independent projects.

```sh
make drawings STYLE=Roman DRAWING_PROJECT=build/drawings/alpha DRAW="--glyphs uni1F80.sc.ad.ss06"
make drawings STYLE=Italic DRAWING_PROJECT=build/drawings/script DRAW="--hand script --packed"
```

The first includes the necessary components. The second includes every
Script drawing, accented Greek and both levels of script size. The
`--packed` option stores one UFOZ per master. Omit it for editors that
need UFO directories. Use `--hand script bold-script chancery` for a
combined project. The identifiers come from the `hand` column. For a
compact selection of base letters from every alphabet use `--set alphabets`.

Open `Anodyne-Roman.designspace` or `Anodyne-Italic.designspace`
inside your project. Keep corresponding points, contour order and
component order compatible. A width change needs the same advance at
all three grades of that weight, width and optical size. For MATH variants
and construction parts, keep the same extent along the stretch direction
in all 72 masters. The MATH table records a single length there. Save without
removing overlaps. To inspect edits before recording them, use the same
project directory.

```sh
make drawing-diff STYLE=Roman DRAWING_PROJECT=build/drawings/alpha
make apply-drawings STYLE=Roman DRAWING_PROJECT=build/drawings/alpha
make build
make check FONTS=build/dist/fonts
make catalog FONTS=build/dist/fonts
```

`apply-drawings` records changes under `sources/heros/edits/`.
It checks the source font hash, master locations and point structure.
Keep the original variable font until you have applied your changes.
A new export needs an empty destination. After building, use the new
font and a fresh project for the next round.

For the generated designspace, coordinates and build steps see
[Building and editing Anodyne](../sources/README.md).
