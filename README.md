# Anodyne 0.802

[Try the typeface](https://japhba.github.io/anodyne/) · [Compare masters](https://japhba.github.io/anodyne/review/studies.html) · [Heros overlays](https://japhba.github.io/anodyne/review/heros.html) · [Inspect a glyph](https://japhba.github.io/anodyne/review/) · [Print the 28-page proof](images/Anodyne-proof.pdf) · [Edit the masters](sources/README.md)

Anodyne is a sans serif for text and mathematics, designed for the
[OverLyX](https://overlyx.app) editor and the documents made with it.
Roman and Italic each have four variable axes. The desktop fonts include
OpenType `MATH` tables. The same family can set a paragraph, label a
diagram and typeset an equation.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/specimen-dark.png">
  <img src="images/specimen.png" alt="Anodyne in Roman and Italic, with paired Latin and Greek letters from the seven mathematical alphabets">
</picture>

## Install

Choose one desktop set. The two sets share family and style names, so
installing both can make the font menu ambiguous.

| Files | Use |
| --- | --- |
| [Two variable fonts](fonts/variable/) | Roman and Italic, each with continuous control of all four axes |
| [Four static fonts](fonts/static/) | Regular, Bold, Italic and Bold Italic for desktop software and TeX |
| [Text webfonts](fonts/webfonts/) | Variable WOFF2 subsets by Unicode range and `anodyne.css` |
| [Math webfonts](fonts/mathwebfonts/) | Variable WOFF2 with `MATH`, companion feature fonts and `anodyne-math.css` |

The [editable office specimen](images/Anodyne-office.odp) has five
slides of live type. In LibreOffice Impress, install the four static
files. Impress 24.2 on Linux can select Extra Condensed for Regular when
using the variable files. If you have those installed, there is a
[per-session setting for Impress](sources/QA-NOTES.md#office-and-graphics-applications).
On slides 2 and 3, type ordinary Latin or Greek letters in either column.
The row’s stylistic set applies to both scripts. Slides 4 and 5 let you
type over the feature examples.

The [single-page alphabet proof](images/Anodyne-alphabets.pdf) puts
Latin and Greek words beside the two index sizes in each hand. To try it
in Inkscape, install the four static fonts and open the
[editable SVG](images/Anodyne-alphabets.svg). Replace either word
with ordinary text. Both columns use the same stylistic set, including
`ss10` for Fraktur.

For an intermediate desktop style, build a named static font from the
variable file. The command prints its path and family name.

```sh
make instance AXES='--weight 550 --width 75 --grade 50 --opsz 18'
```

Add `--italic` for Italic or `--output path/to/font.ttf` to name the file.

## What changed in 0.802

Indexed roots now leave room between the index and the rising stroke.
The spacing follows weight and width. In Bold, try `\sqrt[3]{\frac{x}{y}}`
and look at the gap beside the 3. The sign and its cap keep their shapes.

[Try square and indexed roots](https://japhba.github.io/anodyne/?math=roots#math-lab)
in the formula editor. The example includes a superscript, nested roots
and a fraction tall enough to need a sign built from several pieces.
The editor aligns the bar with the cap when the browser draws a step.
It also matches the bar to the selected weight and grade when there
is room above the expression. Other applications use their own math
layout engines.

## What changed in 0.801

The cedilla on **Ç, Ş and Ţ** follows the thin stems more closely.
In **ả, ẩ and ẳ**, the underside of the Vietnamese hook forms one smooth
arch as the strokes thicken. [Try both in Roman and Italic](https://japhba.github.io/anodyne/?sample=accents#try).
Set the weight to 100 for the cedilla and 700 for the hook.

In [Devanagari](https://japhba.github.io/anodyne/?sample=devanagari#try),
the dot below the consonant stays clear of the vowel stroke in **क़ु**
and **ज़ु** at heavy weights. The short u in condensed **झु** joins
the upright once and leaves the descending stroke clear.

In [phonetic text](https://japhba.github.io/anodyne/?sample=phonetics#try),
typing **ə˞** gives the same joined form as **ɚ**. The two characters
remain separate in the underlying text. The existing **ɜ˞** and **ɝ**
match in the same way.

## What changed in 0.800

The drawings cover 72 locations in each slant. Each location combines
one of four weights, two widths, three grades and three optical sizes.
Pages 3 and 4 of the [proof](images/Anodyne-proof.pdf) show them at a
common scale. Pages 5–9 show how the spacing reads in words and paragraphs.

The [master book](images/Anodyne-masters.pdf) gives every master a full
A3 sheet. Choose a sample on the first page, then click any of the blue
settings above the letters to change just that axis. Pages 12 and 13 are
the default Roman and Italic. Pages 96 and 97 show condensed Black at
caption size and the darkest grade.

| Axis | Range | Master locations | What to look for |
| --- | --- | --- | --- |
| `wght` | 100–900 | 100, 400, 700, 900 | Thin joins, the waist of B and the lower counter of a in Black |
| `wdth` | 62.5–100 | 62.5, 100 | Space between the legs of M and the two shoulders of m |
| `GRAD` | −100–150 | −100, 0, 150 | Darker or lighter strokes with the same advances |
| `opsz` | 6–72 | 6, 14, 72 | Larger lowercase, sturdier upstrokes and more side space at caption sizes |

The default is 400 weight, 100 width, 0 grade and 14 optical size.
Roman keeps the text proportions of TeX Gyre Heros. The new construction
lets the insides and outsides of a turn move separately. This matters at
the extremes, particularly where a fine stem meets a curve or two thick
diagonals meet at a point. The Italic has its own bearings, joins and
language forms.

[Overlay the two families](https://japhba.github.io/anodyne/review/heros.html)
to inspect 668 shared characters, 200 small capitals and 31 figure
variants in each of eight styles. Slide a cut through the strokes or
sort by ink area and spacing. The [drawing notes](sources/heros/overlay-notes.md)
explain where the designs differ. To work offline, [download the overlays](https://japhba.github.io/anodyne/review/Anodyne-heros.zip)
and open `Anodyne-heros.html` after extracting the ZIP.

The [lowercase proof](images/Anodyne-lowercase.pdf) puts **a, e and n**
beside the eight matching cuts of TeX Gyre Heros. Inspect the
[join of a](https://japhba.github.io/anodyne/review/heros.html#cut=regular&glyph=a&measure=join),
[lower curve of e](https://japhba.github.io/anodyne/review/heros.html#cut=regular&glyph=e&measure=floor)
or [shoulder of n](https://japhba.github.io/anodyne/review/heros.html#cut=regular&glyph=n&measure=shoulder)
online. The pink segments mark the measurements in the proof. Each
printed page shows the outlines, an overlay and two lines of type.
The [interactive comparison](https://japhba.github.io/anodyne/review/studies.html#lowercase)
shows how the letters change with weight and width. You can also
[try them in running text](https://japhba.github.io/anodyne/?sample=lowercase#try).

The seven alternate alphabets have new Latin and Greek drawings.
Both Script weights have a pointed-pen contrast. Chancery has a broader
pen, a more upright stance and a complete lowercase. The two Fraktur
weights use distinct inside and outside turns. In Double-struck the
white channel follows the curve. Monospace keeps a common cell across
Latin, Greek and digits. Compare all seven on pages 17–23 or look at
[joins and counters in two masters of each hand](review/README.md#compare-the-seven-alphabets).

![Anodyne 0.700 and 0.802 at matching settings](images/Anodyne-comparison.png)

The work also covers polytonic Greek, extended Cyrillic, IPA and historical
Latin, Devanagari, Arabic mathematical symbols, punctuation, operators,
arrows and the pieces used to build long signs. Devanagari preserves the
native Noto quadratic models, with adjusted joins, dots, marks and spacing.
Its upright drawings are shared by both slants. The Arabic alphabetic
symbols are separate mathematical identifiers. Anodyne does not support
general Arabic text shaping.

## Review a glyph

[Roman](review/Roman.tsv) contains 20,005 glyphs and [Italic](review/Italic.tsv)
contains 20,024. Each slant maps 5,769 code points. Counts include combining
marks, composites, ligatures, unencoded alternatives, script sizes and
mathematical constructions. No previously encoded character was dropped.

The [review](review/README.md) connects each entry to [drawing notes](review/Notes.tsv),
component drawings and measurements across 90 settings. Compare the old
and new outlines, inspect the control points and try the four axes.
Select **Drawing source** to see where a letter is constructed. The viewer
opens the local file at the relevant line. Follow a mark or base component
to see how an accented letter is built.

Open **Compare all 72 masters** to print an entire sheet for any glyph
or select a master to inspect its details. For a single offline file,
run `make offline-review`. Open `build/dist/Anodyne-review.html` in
a browser. It contains both releases, the measurements and the files
linked by the viewer.

To use the viewer and the type tester together, serve the repository
and open
[the glyph viewer](http://127.0.0.1:8000/review/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

The two versions follow the same coordinates. Turn off **Match 0.700 axes**
to hold the earlier drawing at Regular or Italic. Use the main
[type tester](http://127.0.0.1:8000/) to see shaping in a line.

For a printable index, run `make inventory` with the matching fonts.
It writes `build/dist/Anodyne-glyphs.pdf` with searchable names, four
drawings per cell and links to the notes. For a shorter overview, start
with the [28-page design proof](images/Anodyne-proof.pdf).
Run `make master-proof` to rebuild the linked master book.

## Text features

![Text defaults and variants](images/text-settings.png)

| Feature | Choice |
| --- | --- |
| `ss15` | Barred capital I and tailed lowercase l, with related forms |
| `cv03` | Descending J, including accented and compound forms |
| `cv04` | Tapered t shoulder |
| `cv05` | Three alternatives to capital Eng. Select values 1, 2 or 3. |
| `cv06` | Straight florin |
| `cv07` | Flat heel and open ear on the two-storey a, including accents |
| `cv08` | Closed φ with a straight staff |
| `cv09` | Alternate medial beta ϐ |
| `smcp`, `c2sc` | Small capitals from lowercase or capitals |
| `ss06`, `ss07` | Restore Greek small-cap accents or set the iota alongside the vowel |
| `ss08`–`ss14` | [Seven alphabets for Latin and Greek](#mathematical-alphabets), including Fraktur on `ss10` |
| `dlig` | Optional ff, fi, fl, ffi, ffl, ſt and st ligatures |
| `onum`, `lnum`, `pnum`, `tnum` | Oldstyle, lining, proportional and tabular figures |
| `zero` | Slashed zero. Mathematical monospace has its own dotted zero. |
| `frac`, `numr`, `dnom` | Contextual fractions or explicit numerator and denominator forms |
| `sups`, `subs` | Superscripts and subscripts |

For a missing place in a column, use figure space (U+2007). For an
omitted decimal point, use punctuation space (U+2008). At both math
index sizes (`ssty` 1 and 2), these spaces follow the selected zero
and period. The figure dash (‒), number sign and the twelve narrow
currency signs keep the same advance as the tabular figures.

Set the correct language to select local forms, including Serbian and
Macedonian italic Cyrillic. `salt` exposes individual choices in editors
with an alternate-glyph menu.

## Mathematical alphabets

Choose one stylistic set for ordinary Latin and Greek text.
[Try Fraktur in the type tester](https://japhba.github.io/anodyne/?sample=alphabets&style=ss10#try).
With `ss10`, **ABC abc** takes the same shapes as **𝔄𝔅ℭ 𝔞𝔟𝔠**.
Copying or searching the text still works with the original letters.

```html
<span style="font-family: Anodyne; font-feature-settings: 'ss10' 1">ABC abc · ΑΒΓ αβγ</span>
```

All seven sets cover A–Z, a–z, dotless ı and ȷ, and accents on those
base letters. Composed and combining spellings of René give the same
result. Letters without a corresponding mathematical base, such as Æ,
Ø and ß, keep their text forms. Double-struck and Monospace also
switch the digits 0–9.

Existing mathematical Unicode still works, including ℋ and ℬ in
Letterlike Symbols and 𝒜 in Mathematical Alphanumeric Symbols.
Use `ss01` to change those Script letters to Chancery. For ordinary
text, select Chancery directly with `ss14`.

For an offline comparison, open `proofs/Anodyne-alphabets.html` in the
full package or run `make compare-alphabets` to create the file in
`build/dist/`. Enter a word, then choose **0.802 with 0.700** or **Two
0.802 masters**. Choose **Copy A** to start with matching settings and
change just one axis. The file embeds the required fonts.

To try a word in all seven hands online, type ordinary letters in the
[alphabet comparison](https://japhba.github.io/anodyne/#alphabets).
Choose a master, slant and index size. **Compare 0.700** adds the older
drawing under each new one at the same scale. The earlier variable font
loads on request, about 26–27 MB per slant. You can compare a passage
the same way in the [type tester](https://japhba.github.io/anodyne/#try).

| Latin and Greek switch | Alphabet | Equivalent mathematical input |
| --- | --- | --- |
| `ss08` | Script | 𝒜ℬ𝒞 𝒶𝒷𝒸 |
| `ss09` | Bold script | 𝓐𝓑𝓒 𝓪𝓫𝓬 |
| `ss10` | Fraktur | 𝔄𝔅ℭ 𝔞𝔟𝔠 |
| `ss11` | Bold Fraktur | 𝕬𝕭𝕮 𝖆𝖇𝖈 |
| `ss12` | Double-struck | 𝔸𝔹ℂ 𝕒𝕓𝕔 |
| `ss13` | Monospace | 𝙰𝙱𝙲 𝚊𝚋𝚌 |
| `ss14` | Chancery | Script letters with `ss01` |

Each hand has 336 Greek base forms, including final sigma, symbol
variants, dotless forms and combinations of a length mark, breathing
and tone. `ssty` selects two additional optical drawings for indices.
The upright mathematical sans alphabet stays upright even in Italic
text. Some serif and sans mathematical character codes intentionally
share Anodyne’s bold or italic drawings.

[All seven Greek alphabets](images/greek-math-styles.png) · [SVG](images/greek-math-styles.svg) · [PDF](images/greek-math-styles.pdf)

## Operators and formulas

| Feature | Choice | Examples |
| --- | --- | --- |
| `ss02` | Upright integrals, including display sizes and mirrored forms | ∫ ∮ ∭ |
| `ss03` | Slanted inequalities | ≤ ≥ |
| `ss04` | Compact set symbols | ∈ ∉ ∋ ∖ ∣ ∥ |
| `ss05` | Vertical negation strokes | ≠ ∉ ⊄ |
| `cv01` | Oval empty set | ∅ |
| `cv02` | Lowered bar on the reduced Planck constant | ℏ |

![Default and alternate mathematical glyphs](images/math-features.svg)

The variable fonts carry adjustments for accents, italic corrections
and rule thicknesses. Grade preserves text advances. A formula can still
change length as a math engine adjusts to new bounds. Some `MATH` fields,
including the advances used to assemble large delimiters, are fixed
integers. For exact measurements at an intermediate setting, use
`make instance`. It resolves the variable layout data and refreshes the
construction measurements from the pinned outlines.

![Mathematical outlines at different settings](images/math-variations.svg)

[Formula specimen](images/math.png) · [SVG](images/math.svg) · [PDF](images/math.pdf)

The formulas follow [Henri Menke’s Stack Exchange example](https://tex.stackexchange.com/q/425098),
also used in [OverLyX’s font preview](https://github.com/japhba/overlyx/blob/90cd4e50844dbc713d9ce0345900deec242d6ed8/packages/client/src/app/Settings.tsx#L155).
The explanatory wording, layout and additional examples are new.
The adapted specimen is [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
and the original is [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

## Web use

Copy `fonts/webfonts/` to your site root and link its stylesheet. Text
subsets load by Unicode range. For MathML, copy `fonts/mathwebfonts/`
and `fonts/variable/` alongside `webfonts/` and link the second stylesheet.
It supplies the complete `MATH` table and companion fonts. A browser that
cannot decode the full mathematical WOFF2 can load its matching variable
TrueType file (86–90 MB). Both sources keep all four axes.

```html
<link rel="stylesheet" href="/webfonts/anodyne.css">
<link rel="stylesheet" href="/mathwebfonts/anodyne-math.css">
```

```css
body {
  font-family: Anodyne, sans-serif;
  font-optical-sizing: auto;
  text-rendering: geometricPrecision;
}
.fraktur {
  font-feature-settings: "ss10" 1;
}
.caption {
  font-weight: 450;
  font-stretch: 87.5%;
  font-variation-settings: "GRAD" 30;
  font-feature-settings: "ss15" 1;
}
.mixed {
  font-family: "Anodyne Math", Anodyne, sans-serif;
  font-kerning: normal;
  word-break: keep-all;
}
math {
  font-family: "Anodyne Math";
  font-variation-settings: "wght" 550, "wdth" 75, "GRAD" 50, "opsz" 16;
  font-feature-settings: "ss03" 1;
}
math mo.upright-integral { font-family: "Anodyne Math Upright"; }
math mi.chancery { font-family: "Anodyne Math Chancery"; }
math mi.greek-script { font-family: "Anodyne Greek Script", "Anodyne Math"; }
```

The Latin subset keeps letters such as `ą`, `ģ` and `ệ` with their base
letters and combining marks. You can type the marks separately or use
the precomposed letters with any of the seven sets.

Browsers can lose a kerning adjustment between characters from different
subset files. Use the complete family for a word or expression that
crosses ranges, such as `<span class="mixed">₣]</span>` or
`<span class="mixed">𝒵∥</span>`. This loads a larger font. Apply the class
to the whole run so its characters can share one kerning table. For a
short span, `word-break: keep-all` also preserves spacing across marks
such as the dash in `€–€` in WebKit.

A browser can select large operators or remap a mathematical alphabet
before applying OpenType substitutions. Use the companion families
for those tokens. The [demo](index.html) applies them automatically.
Use `mathvariant="normal"` with Greek to preserve the original character.

```html
<math><mi class="greek-script" mathvariant="normal">Ααἄ</mi></math>
```

## TeX use

Install the four static faces and compile the [one-page example](sources/specimen/Anodyne-example.tex)
with LuaLaTeX or XeLaTeX. It sets all seven alphabets. If the document uses
`amsmath`, load it before `unicode-math`. Set the calligraphic range
after the bold version to use `\symcal` for Chancery alongside
`\symscr` for Script.

```latex
\usepackage{unicode-math}
\setmainfont{Anodyne}
\setsansfont{Anodyne}
\setmathfont{Anodyne}[Kerning=Off]
\setmathfont{Anodyne Bold}[version=bold,Kerning=Off]
\setmathfont{Anodyne}[range=cal,StylisticSet=1,Kerning=Off]
```

In a line of text, `{\addfontfeatures{StylisticSet=10}ABC abc · ΑΒΓ αβγ}`
sets both alphabets in Fraktur. The braces keep the selection local.
Numbers 8 through 14 correspond to the seven hands in the table above.

Use `\setmathfont{Anodyne}[StylisticSet={2,3}]` for upright integrals
and slanted inequalities. To select a Greek hand, specify the ranges.

```latex
\setmathfont{Anodyne}[
  range={"0370-"03FF,"1D6A8-"1D7CB}, StylisticSet=8]
% $\alpha+\Gamma+\acute{\alpha}+\ddot{\iota}$
```

Use sets 9–14 for the other hands. Structured accents such as
`\acute{\alpha}` work where `unicode-math` has no mathcode for a
precomposed Greek literal. For a particular axis combination, pass
the file produced by `make instance` to `\setmathfont{path/to/font.ttf}`.

With several math versions, LuaLaTeX can spend substantial memory
copying text kerning into every formula size. The [full specimen](sources/specimen/math.tex)
uses `Renderer=HarfBuzz` for text and `Kerning=Off` on each
`\setmathfont` line. The math engine still uses Anodyne’s MATH table
for accent positions, corrections and larger constructions.

## Build and edit

[Build instructions](sources/README.md) · [Drawing system](sources/heros/README.md) · [Validation](sources/QA-NOTES.md)

```sh
make drawings STYLE=Roman DRAW="--hand script --packed"
make drawing-diff STYLE=Roman
# After editing, record the changed glyphs.
make apply-drawings STYLE=Roman
make build
make check FONTS=build/dist/fonts
make catalog FONTS=build/dist/fonts
```

The export reads the final quadratic masters from the current variable
font. A single glyph, a whole alphabet or the entire designspace can
be opened in a UFO editor. See the [editing guide](review/README.md#edit-a-drawing)
for project paths and grade constraints. `make build` writes to
`build/dist/`. `make release` updates the font files in this checkout.

| Archive command | Contents in `build/dist/` |
| --- | --- |
| `make desktop` | Installable sets, two comparison posters, the design proof, master book and editable SVG, TeX and office specimens |
| `make alphabets` | Two editable Designspace projects with a UFOZ per master and a selection from every alphabet |
| `make compare-alphabets` | A stand-alone HTML comparison with both versions of the seven alphabets embedded |
| `make studies` | Interactive comparisons for the website and an offline companion to the glyph viewer |
| `make heros-proof` | Regenerate all 7,192 overlays in the [Heros viewer](review/heros.html) |
| `make lowercase-proof` | An eight-page proof against the original TeX Gyre Heros cuts |
| `make offline-review` | The interactive glyph review, with both releases and all linked sources in one HTML file |
| `make package` | Staged fonts, demo, glyph viewer, drawing tools and matching validation reports |
| `make sources` | Prepared source files, generators, licences, demo and tests |

`make desktop` and `make alphabets` read the current `fonts/`. Use
`FONTS=build/dist/fonts` to package a staged build. Both projects in
the alphabet archive are checked against the originating variable files.

## Demo development

The browser demo compares up to four fonts at a shared size. A local
MathJax input bundle converts TeX to native MathML. Anodyne supplies the
outlines and math layout data. No runtime font service is required.

The tester starts at the 14 pt text master. Its default samples use the
same static fonts as the desktop package. Choose **Auto** to match the
optical size to the sample, or select a master in the alphabet panel.
Changing axes loads the complete variable font for that slant. When
hosting the demo, keep the static, variable and both webfont directories
together under `fonts/`. Keep `assets/anodyne-ui.woff2` alongside the
other files in `assets/`. This small font supplies headings and controls
so the title can render before the full alphabets load.

```sh
npm ci
npm run build:tex
npx playwright install chromium
npm run test:browser
npm run test:webfonts
npm run test:math-browser
npm run test:greek-converter
npm run test:greek-browser
npm run test:review
```

`test:webfonts` compares the browser’s text and math letters to the
static desktop fonts. It also checks the TrueType fallback. To repeat
the comparisons with WebKit or Firefox, run `npx playwright install webkit firefox`,
then `npm run test:webkit` and `npm run test:firefox`.

For a complete pass through the alphabet controls, run `make verify-demo`
in Chromium. Add `DEMO_BROWSER=webkit` or `DEMO_BROWSER=firefox` to
choose another installed browser. Each pass
selects all 144 masters at three script levels, measures each letter and
each line, and compares them with HarfBuzz. It tests the files served
from this checkout and writes a report under `build/review/`.

## Sources and licence

Anodyne began with Tim Gordon’s [Lisnoti](https://github.com/Lisnoti/Lisnoti),
based on [Noto Sans and Noto Sans Math](https://fonts.google.com/noto).
Lisnoti contributed the text and math repertoire, layout and distinctions
for technical writing. Its math layout builds on Khaled Hosny’s work.
Anodyne uses the text proportions of
[TeX Gyre Heros](https://www.gust.org.pl/projects/e-foundry/tex-gyre/heros)
and a new four-axis drawing system. The inputs are Lisnoti 2.006, Noto
Sans 2.015, Noto Sans Math 3.000 and TeX Gyre Heros 2.004. Pinned upstream
versions and checksums are in [source-lock.json](sources/source-lock.json).

Anodyne is distributed under the SIL Open Font License 1.1 ([OFL.txt](OFL.txt)).
[The project records permission from GUST vice president Jerzy Ludwichowski](https://github.com/japhba/anodyne/commit/8890c7ff95c21e637be03a0e44ce1fa29dbab012)
to distribute the adaptation of TeX Gyre Heros 2.004, combined with
Lisnoti and Noto, under OFL 1.1. “Lisnoti” and “Source” are Reserved
Font Names of upstream projects. Anodyne reserves no name. The desktop
and web fonts include the copyright notices and licence text.

The unmodified TeX Gyre Heros 2.004 originals in `sources/heros/texgyreheros/`
retain their [GUST Font License](sources/heros/texgyreheros/GUST-FONT-LICENSE.txt)
and original copyright notices. The [Heros source list](sources/heros/texgyreheros/README.md)
points to the complete distribution. The [build notes](sources/heros/README.md)
document how Anodyne adapts the designs.

The site ships a local MathJax bundle with its [Apache 2.0 licence](assets/vendor/MathJax-LICENSE.txt)
and [notices](assets/vendor/MathJax-NOTICE.txt), plus the [Unicode licence](assets/vendor/Unicode-LICENSE.txt).
The [formula specimen](sources/specimen/math.tex) credits Henri Menke’s
[original example](https://tex.stackexchange.com/q/425098) and identifies
the adaptation under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
