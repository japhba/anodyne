# The TeX Gyre Heros step

Since version 0.700 Anodyne's letters are TeX Gyre Heros'. This folder turns the compiled
variable fonts (the output of `pipeline.compile_style`, still Lisnoti's and Noto's drawings) into
the distributed ones. `pipeline.finish_release` runs it for both styles; `make release` and
`python sources/pipeline.py finish --compiled <folder>` both go through it. Results are cached in
`build/final/` by the compiled font, this folder's code and fonts, and the dependency versions.

What it does, per style (`heros_anodyne.run`):

1. **Plan.** Every glyph Heros draws or can be built from Heros is matched to an Anodyne glyph:
   by shaping text with both fonts (letters, figures, punctuation, small capitals), by name
   (figure sets, superiors, fraction figures), by Unicode (Cyrillic, IPA, marks), by Unicode
   decomposition (super- and subscript letters) and by Unicode name (maths alphanumerics:
   bold, italic, bold italic, double-struck and monospace, Latin, Greek and digits). Glyphs
   with MATH size variants, script and fraktur alphabets and other scripts stay as they are.
2. **Draw.** The eight Heros styles (`texgyreheros/`) are made point-compatible
   (`compat.py`). Letters Heros lacks are built in each style from its own parts
   (`construct.py`): Cyrillic from stems, bars, bowls and arms measured or cut from Heros,
   joined with boolean union; Greek lowercase that Heros spaces loosely respaced and narrowed
   with a spacing model fitted on Heros' Latin; double-struck letters as a lightened letter
   whose main stroke is drawn twice; monospace letters fitted into Anodyne's cell; turned,
   barred and small-capital IPA letters; super- and subscripts; Greek breathings and the
   told-apart I and l of `ss15`. Every glyph is then drawn at each of Anodyne's masters
   (weight 100/400/705/900 × width 62.5/100 × grade −100/0/150, plus optical size 6 and 72
   at grade 0) by offsetting the nearest real Heros style (`masters2.py`, `geom.py`),
   calibrated on Anodyne's own stems so the Heros letters keep pace with everything else.
3. **Patch.** Outlines are converted to quadratics with one error budget across masters and
   written with their deltas; the optical-size axis (6–72, default 14) is added to `fvar`,
   `avar` and `STAT`. Glyphs that keep Anodyne's drawings get optical sizes from a share of
   their own grade deltas plus spacing (`variation.py`). Every composite (accented Greek,
   Cyrillic and Latin, fractions, combining marks) is re-seated on its new base at every
   master. Mark anchors, MATH top-accent positions and italic corrections follow the new
   outlines; Heros' kerning replaces Anodyne's for every glyph with a Heros shape, through
   kerning proxies for the constructed ones.

The fonts in `texgyreheros/` are TeX Gyre Heros 2.004 (CTAN `fonts/tex-gyre`), unchanged, with
their licence, the GUST Font License (`texgyreheros/GUST-FONT-LICENSE.txt`, LPPL 1.3c).
