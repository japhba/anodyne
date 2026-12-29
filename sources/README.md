# Building and editing Anodyne

The editable drawings for Anodyne 0.802 live in [heros](heros/README.md).
The [glyph viewer](../review/index.html) connects the finished outlines to
their drawing modules and [individual assessments](../review/Notes.tsv).
For a compact example, open the Script capital A and its neighbours at
all 72 masters.

```sh
make drawings STYLE=Roman DRAW="--chars 𝒜ℬ𝒞"
```

To include ordinary letters, their Fraktur forms and both index sizes
in the same project, use this command instead.

```sh
make drawings STYLE=Roman DRAW="--chars ABCabcΑΒΓαβγ --features ss10 ssty"
```

Open `build/drawings/Roman/Anodyne-Roman.designspace` in a UFO editor.
You can export from the fonts in a checkout or in the full font package
without first rebuilding the family.
An unpacked source archive needs a first build with `MASTERS=masters`.
Pass `FONTS=build/dist/fonts` to work with a staged build.

## Edit the design

| What you want to change | Where to work |
| --- | --- |
| A single character, a component or one corner of the design | `make drawings`, `make drawing-diff` and `make apply-drawings` |
| A stroke or proportion across several letters or locations | [The drawing functions](heros/README.md) |
| The way a base and its accents meet | [placement.py](heros/placement.py) for composites and [positioning.py](heros/positioning.py) for mark attachment |
| Feature selection or optical forms | [selection.py](heros/selection.py) and [shaping.py](heros/shaping.py) |
| Spacing by pair or class | [kerning.py](heros/kerning.py) and [clearance.py](heros/clearance.py) |
| A table inherited from the earlier layout sources | [Bootstrap masters](#bootstrap-masters) |

```sh
make drawings STYLE=Italic DRAW="--hand script --packed"
# Edit in build/drawings/Italic/, keeping the default project directory.
make drawing-diff STYLE=Italic
make apply-drawings STYLE=Italic
make build
make check FONTS=build/dist/fonts
make catalog FONTS=build/dist/fonts
```

A project records the actual quadratic contours and widths of the selected
glyphs at each source location. It also brings in components. Set
`DRAWING_PROJECT=path/to/project` to work on several independent selections.
Use an empty directory for each export and keep the original variable font
until you have applied your changes. The scripts verify the font digest,
master locations, component order and point compatibility. All three grades
at a given weight, width and optical size need the same advance. Component
placements and kerning are calculated again during the build.

Only changed drawings are stored in `sources/heros/edits/`. Include these
partial UFOs in the commit. An edited master of a particular glyph takes
priority over that glyph's programmed geometry. Check all intervening
weights and sizes after a change. The [editing guide](../review/README.md#edit-a-drawing)
describes the selectors and the [master plan](master-plan.json) records the
axis map. A complete `--set all` export is large. Use `--packed` for UFOZ
files when your editor can read them.

## Build the fonts

Use Python 3.12 with `venv` and a C/C++ toolchain for the optional
quality checks. On Ubuntu install `python3.12-venv` and `build-essential`.
The Make targets install the versions in [requirements.lock](../requirements.lock)
in `build/venv`. For an existing environment, set `PYTHON=path/to/venv/bin/python`.

`make check` installs OpenType Sanitizer 9.2.0 in the same environment.
Run `make sanitizer-setup` in advance if you plan to check the fonts offline.
On Ubuntu 24.04 the system version (8.2.1) fails to decompress both full
math WOFF2 files. The pinned version checks all 46 fonts directly.

```sh
make build                        # stage a distribution in build/dist/
make check FONTS=build/dist/fonts  # regressions and OpenType Sanitizer
make qa FONTS=build/dist/fonts     # also run the FontBakery release profile
make catalog FONTS=build/dist/fonts
make release                      # update fonts/ in this checkout
make sources                      # build/dist/Anodyne-sources.zip
make package                      # fonts, proof, viewer and available reports
```

A clean build prepares the layout sources, compiles each slant, draws
the four-axis designs and writes the desktop and web fonts. Allow several
hours on a small workstation. The compiler works on one slant at a time.
`build/compiled/` caches the layout fonts and `build/final/` caches the
drawings. Cache keys cover the relevant sources, options and dependencies.
Each hit also verifies the output digest. The final packaging step reuses
the static and web fonts when its inputs and all output hashes match.
`make release` only updates this checkout.
Publishing, tagging and deploying are separate steps.

[The source lock](source-lock.json) pins upstream fonts and licences to
revisions and SHA-256 digests. `fetch-sources.sh` checks cached inputs.
`SOURCE_DATE_EPOCH` defaults to the locked timestamp. The Make targets set
`PYTHONHASHSEED=0` for reproducibility. `build/dist/build-info.json` lists
the prepared masters, drawing inputs, generator digests, dependencies and
file hashes. GitHub Actions prints SHA-256 checksums in **Build from editable
masters**. To compare a local build with the same commit, run `make build`
and `make site-font FONTS=build/dist/fonts` and compare the output of
`sha256sum build/dist/fonts/*/* build/dist/OFL.txt assets/anodyne-ui.woff2`
with the log. `sources/archive.py` includes the pinned Noto data needed to
redraw Devanagari from a prepared source archive.

## Bootstrap masters

`make prepare` builds two three-axis designspaces under `build/masters/`.
These 24 masters per slant preserve the upstream repertoire, glyph order,
layout, mathematical constructions and correspondence between features.
The finished designs have a separate fourth axis and **72** masters per
slant. Use `make drawings` to edit those.

For changes to an earlier source table, run `make edit` to unpack the
bootstrap UFOZs and update the designspaces. Each UFO contains editable
XML in `data/com.overlyx.anodyne/tables.ttx`, including `GSUB`, `GPOS`,
`GDEF` and `MATH`. `ufo2ft` compiles the quadratics without outline
optimisation or implied-point removal. `pairing.py` stores large compatible
kerning matrices compactly during the merge. The compiler preserves the
existing source path for tables whose structure differs between masters.

`make build` consumes this directory, or a different one specified by
`MASTERS=path/to/masters`. Bootstrap glyph overrides belong in
`sources/overrides/{Roman,Italic}/{master-name}.ufo` with their reasons in
`sources/overrides/manifest.json`. The drawing step replaces the bootstrap
outlines. Use `sources/heros/edits/` for final drawing changes.

Run `pipeline.py prepare --force` only to refresh unchanged generated
inputs. The preparer refuses to overwrite unpacked UFOs or changed source
hashes. To retain an existing project, use a fresh master directory.
A validated source migration retains the original inputs and records
the successive generator and source hashes in `preparation.json`.

To work from an existing pair of compiled layout fonts, the command below
runs the drawing and distribution steps and updates the checkout. The input
directory is the equivalent of `build/compiled/`.

```sh
PYTHONHASHSEED=0 build/venv/bin/python sources/pipeline.py finish --compiled path/to/compiled-fonts
```

## Desktop, web and mathematical layout

The staged distribution includes two complete variable TTFs, four named
static faces, variable text subsets and full variable WOFF2s with `MATH`
and the necessary variation stores.

For ordinary Latin and Greek, select one numbered set from `ss08` to
`ss14` on the text face. The [substitution code](heros/shaping.py)
maps Latin to the existing mathematical drawings. The same indexed forms
are available through `ssty` in both paths. For Fraktur, apply `ss10`
to `ABC abc · ΑΒΓ αβγ`.

The browser demo also uses companion
fonts for upright integrals, Chancery and the seven Greek hands. The Greek
companions keep Greek Unicode values. In native MathML use
`mathvariant="normal"` with the desired family to keep the character.
The demo converts `\mathcal{\alpha\Gamma}`, `\mathbb{\alpha\Gamma}` and
related commands directly. [The main guide](../README.md#web-use) lists
the feature switches, CSS and TeX examples.

```sh
make instance AXES='--weight 550 --width 75 --grade 50 --opsz 18'
make instance AXES='--weight 700 --width 62.5 --grade -25 --italic'
```

An instance has its own family and PostScript names. Use `--source` for
a variable TTF or WOFF2. FontTools resolves variable positioning and
mathematical metrics. `refresh_math_metrics` measures the final construction
pieces again. `static_kerning.py` encodes the resulting pair adjustments
sparsely to limit expansion in LuaLaTeX. For large matrices it keeps
ordinary text pairs and common mathematical identifiers in shared
PairSets. Currency signs participate in both groups so a simple loader
can apply their spacing in prices and formulas. Contextual rules
handle the rest, with exceptions for pairs
that have a direct adjustment. Both lookups advance the first glyph.
Their adjacency preserves the order of the original lookups.

The Windows clipping bounds cover the complete family, including large
mathematical constructions. Text line spacing uses the `hhea` and OS/2
typographic metrics with `USE_TYPO_METRICS`. Text subsets have their own
clipping envelopes. If older software uses the Windows bounds for spacing,
set an explicit line height or use the text webfonts.

## Proof the result

`make release` also builds `assets/anodyne-ui.woff2` for the site
headings, controls and overlay viewer. Run `make site-font FONTS=build/dist/fonts`
to refresh just this file from a staged build. It keeps all four axes
and the complete notices. Use the distributed text subsets for samples
and type testing, since those include the seven stylistic sets.

`make heros-proof` compares 899 drawings in eight corresponding styles
in the [overlay viewer](../review/heros.html). It also builds the same
viewer for offline use at `build/dist/Anodyne-heros.html` and a
[ZIP with the two licences](../review/Anodyne-heros.zip). Run
`npm run test:heros` for the web version and
`npm run test:heros -- chromium offline` to test the self-contained file
with network requests blocked. Use `make lowercase-proof`
to print the measurements of **a**, **e** and **n** alongside the text
specimens. See [the comparison notes](heros/overlay-notes.md) for the
coordinates, matching rules and design changes.

`make review` measures every glyph. `make verify-drawings` checks the
coordinates against a matching `build/compiled/`. `make catalog` runs both
and updates the tracked inventory. `make verify-viewer` compares the
browser's outline calculations with HarfBuzz and needs Node.js.
`make verify-instances` checks the four static fonts against the variable
masters and tests the fixed dimensions of the mathematical constructions.
It is also part of `make check`. Set `INSTANCE_CHECK=--mixed` on either
target to test additional pairs across alphabets and signs, including
sequences with invisible controls. Add `--encoded` to include every
ordered pair in the character map, using the fixed shaping settings
in the [QA notes](QA-NOTES.md#what-the-checks-measure). This takes
considerably longer. The report in `build/review/instances.json`
identifies all six input files. Run `make verify-web` to check the WOFF2
subsets against the same variable TTFs. The web check reads every glyph
in each subset, even when the file has no glyph names. It checks encoded
forms against the character map and any feature selected by default,
then matches unencoded forms in the order preserved by subsetting.
It also shapes the supported Latin letters and digits in every text subset
and both full math webfonts with each of the seven sets at all three
index levels. This catches missing substitutions and displaced marks.

Run `make check-interpolation` to test 378 further locations between the
masters. This pass only needs the finished variable fonts. To check the
spacing within each of the seven hands, run `make check-alphabets`.
It uses the glyph catalogue, shapes all ordered pairs at three index
levels, and records the intersections in `build/review/*-pairs.json`.
It also compares the three outlines of each letter or symbol with
`ssty` alternates. Run `make check-alphabets ALPHABET_CHECK=--accents`
to add all precomposed Greek letters and the 32 combinations of three
marks. Use `ALPHABET_CHECK="--accents --neighbours"` to also set each
core letter on either side of ordinary text, punctuation, prices,
operators and other mathematical styles. The neighbour count is recorded
separately. All these checks use the same 90 locations.
The [QA notes](QA-NOTES.md) describe the checks and warnings.

Run `make compare-alphabets` for an offline comparison. Open
`build/dist/Anodyne-alphabets.html` directly in a browser. It works
without an HTTP server or installed fonts. The proof compares 0.802
with the archived 0.700 at the same settings, or any two masters of
0.802. The file uses the browser’s `DecompressionStream` API to open four
embedded TrueType subsets. The Accents preset includes Latin and Greek.
Each subset is checked against its source for ordinary letters, 489
accented Latin characters, Greek, and the mathematical Unicode spellings
used for 0.700 at text and both index sizes.
`make package` includes the proof and its report when the hashes match.
To check a local copy with Playwright, install the demo dependencies
and run `node tests/compare-alphabets.cjs chromium`. Replace `chromium`
with `webkit` or `firefox` to test another browser. Each run opens the
HTML file with network access disabled and checks the sample fields,
copied settings and narrow screen layouts.

Run `make offline-review` after `make catalog` to pack the same viewer
into `build/dist/Anodyne-review.html`. Use the same `FONTS` for both
commands. The file is about 152 MB. It includes both full variable
pairs, two static views per release, the 28-page design proof, the
measurements and the drawing sources. The offline viewer reads the
blocks needed for the selected letter. It only uses the files inside
the HTML. Test it with `node tests/offline-review.cjs chromium`. The
last argument can also be `webkit` or `firefox`. This is a separate download
because the main package already carries those fonts and sources.

Run `make inventory` with the same fonts used for `make catalog` to print
the complete glyph and note index. It writes `build/dist/Anodyne-glyphs.pdf`
and a JSON file with the section pages and input hashes. The searchable
labels use the supplied static Regular through Cairo, FreeType and Fontconfig.
The glyphs themselves come from the variable fonts.

Run `make master-proof` with that catalogue to print one A3 sheet for
each slant and master. The book uses the four-axis coordinates recorded
in `avar`. The chosen letters are embedded as searchable subsets,
one per sheet. Each subset is checked against the variable for bounds
and area. The report in `build/dist/Anodyne-masters.json` lists the
location of each sheet, the source hashes and the number of links.
The PDF is also copied to `images/Anodyne-masters.pdf`.

`make proof` exercises mathematical layout with LuaLaTeX. `make specimen`
refreshes the text, settings, math, Greek and 28-page design proofs. Use
`FONTS=build/dist/fonts` to render the staged distribution. The comparison
posters use the 0.700 variable files archived with the viewer. Both releases
share the same point size in each row. The [joins sheet](../images/Anodyne-joins.png)
shows both the default and a selected master in every row. The browser tests
and TeX conversion commands are in [Demo development](../README.md#demo-development).
