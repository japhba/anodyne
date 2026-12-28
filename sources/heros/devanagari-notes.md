# Devanagari proof notes

I compared the inherited shapes with six native Noto Sans 2.015
masters from the locked source. The earlier overlap removal could cut
a loop at different places in different masters. In च्छ, for example,
the shoulder that carries the second letter needs a firm connection
across the entire range. I kept the original quadratic points through
interpolation and restored their component relationships. Roman and
Italic share the source's upright Devanagari.

The white spaces in a syllable matter as much as its outer silhouette.
I tuned the darkest stacked consonants below the headline, pulled back
long terminals, opened the gaps between low dots and vowel signs, and
set the reph and moon together over the wider arches. The source's
relative positions for above and below marks follow the same stroke
and spacing changes as their bases.

## How to read these proofs

The review covers 129 encoded forms and 501 additional drawings,
including 226 composites across the two groups. U+09F3 is a Bengali
currency sign and appears in the currency proofs. The empty layout
control `NullMark` has no drawing. I checked the Devanagari outlines
in Regular, Thin condensed display and Black condensed caption and
tested interpolation between masters. I also looked at shaped Hindi,
Marathi, Nepali and Sanskrit text and test clusters.

The third column gives the range of advances across all 72 masters in
font units. Grade never changes the advance. The fourth column gives
the leftmost and rightmost ink at Regular, rounded to the closest unit.
A negative left edge or an overhang beyond the advance is deliberate
on marks and joining forms. At text size the headline is at 622. It
rises to 638 at caption size and falls to 616 at display size. The
437 joining left edges and 480 joining right edges match both levels
of the headline throughout the grid.

In all 45,360 master drawings and 11,340 interpolated samples the
number of visible components and counters stayed constant for each
glyph. I also looked for regions below the counting threshold of
25 square units. A shallow fold in the bend of प and tiny gaps where
a rakar joins a bowl were most apparent in Thin. Trimming the fold
and extending the two upper corners of the rakar keeps the joins
solid throughout the transition to Regular. The test in
`tests/test_devanagari.py` also checks the master grid, joining edges,
sensitive stacks and the 1,366 distinct mark or base attachment records.

## Vowels, consonants and initial vowel signs

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `invertedCandrabindudeva` | U+0900 | 0 | -331…45 | The inverted moon arches over its dot. Its ends stay level and clear of the dot. |
| `uni0901` | U+0901 | 0 | -331…45 | The shallow arc cradles a separate dot. Check the narrowest space at the centre. |
| `uni0902` | U+0902 | 0 | -185…-75 | The round anusvara retains a full silhouette above the headline. |
| `uni0903` | U+0903 | 169…234 | 0…217 | Two dots sit below a short detached bar. The gaps stay open in Black. |
| `uni0904` | U+0904 | 500…941 | 29…779 | The short a has a curved upper sign on the right. The left arch keeps its own top. |
| `uni0905` | U+0905 | 500…941 | 29…779 | The left lobe and right vertical are linked below their crowns. Keep the break before the right headline. |
| `uni0906` | U+0906 | 665…1269 | 29…1037 | The extra upright extends the headline. Match the join where the second component starts. |
| `uni0907` | U+0907 | 352…559 | 0…505 | The curved bottom leg projects beyond the lower turn and ends on the diagonal. |
| `uni0908` | U+0908 | 350…559 | 0…505 | The short hook above the stem stays distinct from the waist of the i form. |
| `uni0909` | U+0909 | 371…631 | 0…563 | The bottom sweep opens towards the upper left and has an angled cut. |
| `uni090A` | U+090A | 511…886 | 0…800 | The second lower hook stays clear of the back of the first even at condensed Black. |
| `uni090B` | U+090B | 579…1012 | 0…867 | The diagonal continues through the centre. The little loop on the right has room above the short tail. |
| `uni090C` | U+090C | 470…827 | 0…715 | The two heart-shaped strokes meet above a separate lower turn. |
| `uni090D` | U+090D | 376…664 | 0…568 | Leave daylight between the short independent crescent and the top of the e. |
| `uni090E` | U+090E | 376…664 | 0…568 | The reverse bend of the short e finishes at the headline beside the stem. |
| `uni090F` | U+090F | 376…664 | 0…568 | The open lower e has a long tapered exit below the line. |
| `uni0910` | U+0910 | 376…664 | 0…568 | Preserve the two distinct slopes above the e and their common landing point. |
| `uni0911` | U+0911 | 665…1269 | 29…1037 | The crescent sits above the last shaft. Keep the long bridge between the two stems. |
| `uni0912` | U+0912 | 665…1269 | 29…1037 | The shorter upper stroke turns over the second shaft at its own angle. |
| `uni0913` | U+0913 | 665…1269 | 29…1037 | The long head stroke rises leftward. It returns to the rightmost bar. |
| `uni0914` | U+0914 | 665…1269 | 29…1037 | The double return shares the o base. Check both ends of the top stroke. |
| `uni0915` | U+0915 | 509…900 | 0…783 | The central upright divides the closed left eye and the hook opening on the right. |
| `uni0916` | U+0916 | 545…946 | 0…832 | The curved left stroke passes under the second bowl. Leave a channel between their inner edges. |
| `uni0917` | U+0917 | 378…675 | 0…577 | The hanging left terminal is clear of the lower end of the right stem. |
| `uni0918` | U+0918 | 399…709 | 0…605 | The upper and lower curves meet at a narrow waist on the left of the stem. |
| `uni0919` | U+0919 | 431…737 | -10…657 | The little dot beside the bowl has clear space below the projecting ledge. |
| `uni091A` | U+091A | 429…756 | 0…649 | The flat horizontal return and rounded lower stroke enclose an open shape. |
| `uni091B` | U+091B | 491…824 | 0…715 | Restored the original three overlapping strokes. Both bends stay smooth where the old Thin split. |
| `uni091C` | U+091C | 492…843 | 0…756 | The open lower loop has a decisive square return beneath the long head. |
| `uni091D` | U+091D | 509…879 | 0…770 | The two-stage left hook descends below the cross stroke and ends at a distinct angle. |
| `uni091E` | U+091E | 492…926 | 0…756 | The short inner arm continues towards the right stem with space above it. |
| `uni091F` | U+091F | 347…579 | 0…518 | A straight neck enters the single left loop. Its lower terminal points back towards the neck. |
| `uni0920` | U+0920 | 408…654 | 0…599 | The top stem is on the centre of a clean closed loop. |
| `uni0921` | U+0921 | 362…613 | -10…547 | There is air between the inside horizontal and the top of the lower curve. |
| `uni0922` | U+0922 | 387…652 | 0…577 | A short curling stroke makes a separate eye in the lower right. |
| `uni0923` | U+0923 | 484…887 | 0…737 | The wide left U has both sides attached to the top bar. The right upright descends farther. |
| `uni0924` | U+0924 | 381…675 | 0…584 | The lower arch hangs clear of the headline except at the main vertical. |
| `uni0925` | U+0925 | 428…784 | 58…653 | The upper left loop keeps a separate silhouette ahead of the right head. |
| `uni0926` | U+0926 | 368…603 | 0…543 | Restored a smooth terminal on the joint of the curved stem and its descending tail. |
| `uni0927` | U+0927 | 424…762 | 50…629 | The upper-left lobe remains open at the waist of the lower bowl. |
| `uni0928` | U+0928 | 367…678 | 0…569 | The low horizontal carries a round terminal on the left. |
| `uni0929` | U+0929 | 367…678 | 0…569 | The nukta stays beneath the hanging left terminal of na. |
| `uni092A` | U+092A | 392…668 | 0…583 | The inside of the bowl meets the right stem once. I shortened the return where it doubled back in Thin. |
| `uni092B` | U+092B | 521…900 | 0…786 | A second short hook extends to the right of the stem and clears the lower left bowl. |
| `uni092C` | U+092C | 379…672 | 0…585 | Check the diagonal inside the closed bowl. Its two triangular openings remain legible. |
| `uni092D` | U+092D | 467…861 | 46…717 | The stroke turns back over itself near the top. Keep the inner opening before the stem. |
| `uni092E` | U+092E | 397…711 | 0…612 | The bottom corner of the left terminal is fuller than the one in na. |
| `uni092F` | U+092F | 392…694 | 0…594 | The inner downward turn enters the bowl on a tangent and leaves the top open. |
| `uni0930` | U+0930 | 279…479 | 0…424 | The narrow top shoulder and diagonal lower leg remain distinct at the bend. |
| `uni0931` | U+0931 | 279…479 | 0…424 | The dot sits to the left of the sloping leg of ra. |
| `uni0932` | U+0932 | 452…804 | 0…692 | The inner curve enters the right stem without closing the central notch of the arch. |
| `uni0933` | U+0933 | 526…872 | 0…774 | Two rounded loops share a crossing with a short upward neck. |
| `uni0934` | U+0934 | 526…872 | 0…774 | The nukta clears the two lower edges of the twin loops. |
| `uni0935` | U+0935 | 372…657 | 0…570 | The closed left bowl leaves one clear counter beside the right stem. |
| `uni0936` | U+0936 | 457…838 | 28…694 | The loop on the left falls through a crossing to a free diagonal end. |
| `uni0937` | U+0937 | 396…686 | 0…592 | The diagonal cuts across the hanging bowl. Check the remaining white triangle. |
| `uni0938` | U+0938 | 446…806 | 0…690 | The long lower leg clears the horizontal connection to the vertical. |
| `uni0939` | U+0939 | 366…610 | 0…545 | The inner horizontal separates the upper and lower turns. Leave the low tail open. |
| `uni093A` | U+093A | 0 | -170…-89 | The short vertical descends far enough to meet the headline. Its narrow Thin stroke has its own width. |
| `uni093B` | U+093B | 176…328 | 0…273 | The small head crosses the long vertical below the upper projection. |
| `uni093C` | U+093C | 0 | -338…-228 | The nukta stays round at normal width. The condensed version is slightly narrower, even at Thin. |
| `uni093D` | U+093D | 319…588 | 35…427 | The S-shaped avagraha stands apart. It has no join at either side. |
| `uni093E` | U+093E | 176…328 | 0…273 | The two cuts at the sides of aa define the common shirorekha for every master. |
| `uni093F` | U+093F | 176…328 | 0…738 | The default preposed i has a long arch to the right. Its shaft carries the full headline. |

## Vowel signs, marks, digits and extra letters

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0940` | U+0940 | 176…328 | -220…273 | The long i bends over to the left. The short top of the shaft remains clear of the first bend. |
| `uni0941` | U+0941 | 0 | -456…16 | The small belly of u sits below the origin. Its return points up into the gap. |
| `uni0942` | U+0942 | 0 | -333…131 | The loop of long u faces the stem and the tail ends on the lower right. |
| `uni0943` | U+0943 | 0 | -266…27 | The single open curl is attached at its high right tip. |
| `uni0944` | U+0944 | 0 | -266…50 | The second curl sits directly below the first. Keep both terminals open. |
| `uni0945` | U+0945 | 0 | -331…45 | A short cup floats above the top rule. Check the gap under its lowest point. |
| `uni0946` | U+0946 | 0 | -475…-94 | The reverse curve of short e flattens slightly at the middle. |
| `uni0947` | U+0947 | 0 | -417…-95 | The long falling arc enters the headline at a deliberate angle. |
| `uni0948` | U+0948 | 0 | -427…-95 | The doubled upper stroke keeps a narrow white wedge between its two ends. |
| `uni0949` | U+0949 | 176…328 | -102…274 | Keep the optical centre of the detached cup above the aa stroke. |
| `uni094A` | U+094A | 176…328 | -216…273 | The short bent mark and tall aa share the right end of the top rule. |
| `uni094B` | U+094B | 176…328 | -158…273 | The upper mark projects left beyond the upright. Its root touches the headline. |
| `uni094C` | U+094C | 176…328 | -168…273 | The two arms of the au sign curve in together above the stem. |
| `uni094D` | U+094D | 0 | -179…132 | The small descending virama curves to its lower-right cut. |
| `uni094E` | U+094E | 185…347 | 103…288 | The raised e keeps its upper serif projecting to the right. |
| `uni094F` | U+094F | 176…328 | -208…273 | The ay mark turns twice above the vertical. Its small inner opening has extra room at Black. |
| `uni0950` | U+0950 | 606…1138 | 29…868 | The upper moon and dot remain separate from the main om form. |
| `uni0951` | U+0951 | 0 | -165…-94 | The high stress mark stays upright. I reduced the condensed Thin width slightly. |
| `uni0952` | U+0952 | 0 | -443…-84 | A single straight underbar sits below the base with a gap. |
| `uni0953` | U+0953 | 0 | -266…-87 | The grave slopes down to the right and has level cuts at both ends. |
| `uni0954` | U+0954 | 0 | -178…0 | The acute rises to the right. Its two cuts match the opposite mark. |
| `uni0955` | U+0955 | 0 | -321…35 | Lifted the cup and slimmed its separate lower rule so both remain visible at maximum grade. |
| `uni0956` | U+0956 | 0 | -472…-80 | The low, shallow bow has two short oblique cuts. |
| `uni0957` | U+0957 | 0 | -471…-79 | Two separate bows share a centre. Leave a clear band between them. |
| `uni0958` | U+0958 | 509…900 | 0…783 | Lift the nukta in the darkest qa to clear the lower vowel sign in क़ु. Keep it clear of the previous syllable in बंदूक़. |
| `uni0959` | U+0959 | 545…946 | 0…832 | Set the dot below the left part of the rising sweep. It clears the tail. |
| `uni095A` | U+095A | 378…675 | 0…577 | The dot lies on the hanging left stroke's axis. |
| `uni095B` | U+095B | 492…843 | 0…756 | The dot sits below the loop of ja. At normal width, ease it left as weight increases to clear the short u in ज़ु. |
| `uni095C` | U+095C | 362…613 | -10…547 | The dot hangs under the open lower curve of dda. |
| `uni095D` | U+095D | 387…652 | 0…577 | The closed eye and dot share the right half of the letter. I kept the dot outside the eye. |
| `uni095E` | U+095E | 521…900 | 0…786 | The lower dot remains under the first bowl while the second hook extends right. |
| `uni095F` | U+095F | 392…694 | 0…594 | The dot aligns with the low bend of ya and clears the stem. |
| `uni0960` | U+0960 | 579…1012 | 0…867 | The right tail consists of two curls hanging from the crossing of the long vocalic r. |
| `uni0961` | U+0961 | 470…827 | 0…742 | The additional low turn remains clear of the left arm of the top arch. |
| `uni0962` | U+0962 | 0 | -408…115 | The right side of the small double arch returns in one open curl. |
| `uni0963` | U+0963 | 0 | -408…128 | The second return stays separate from the pointed junction above it. |
| `uni0964` | U+0964 | 312…434 | 194…275 | The single danda has two square cuts and no projecting head. Its pen narrows at the Thin condensed corner. |
| `uni0965` | U+0965 | 472…697 | 194…495 | The matched shafts of the double danda have a uniform clear interval from top to bottom. |
| `uni0966` | U+0966 | 404…606 | 60…460 | The small oval zero remains open with generous room on either side. |
| `uni0967` | U+0967 | 404…606 | 104…422 | The hanging lower leg bends away from the closed high loop. |
| `uni0968` | U+0968 | 404…606 | 68…446 | The diagonal tail starts at the small inner turn of the upper curve. |
| `uni0969` | U+0969 | 404…606 | 65…442 | The two right-facing curves have a common waist and a long downward terminal. |
| `uni096A` | U+096A | 404…606 | 50…470 | The two upper arms cross and close the oval at the foot. |
| `uni096B` | U+096B | 404…606 | 54…470 | The right-hand dot terminal flows into a short straight leg. |
| `uni096C` | U+096C | 404…606 | 78…474 | The small lower turn ends in a descending stroke beyond the first two lobes. |
| `uni096D` | U+096D | 404…606 | 40…480 | The inner spiral and outside sweep have a generous channel. |
| `uni096E` | U+096E | 404…606 | 76…464 | An open diagonal descends to a rounded bottom turn and a raised terminal. |
| `uni096F` | U+096F | 404…606 | 87…434 | A closed oval leads directly to the lower curving stroke. |
| `uni0970` | U+0970 | 285…477 | 64…361 | The abbreviation ring sits higher and is smaller than the digit zero. |
| `uni0971` | U+0971 | 201…355 | 105…222 | The single elevated dot keeps its round outline at caption size. |
| `uni0972` | U+0972 | 500…941 | 29…787 | The crescent is centred over the final upright of a and remains detached. |
| `uni0973` | U+0973 | 500…941 | 29…779 | The upper stroke crosses the partial headline of a with a short projection. |
| `uni0974` | U+0974 | 665…1269 | 29…1037 | The two right uprights share a head with a short rise above the last one. |
| `uni0975` | U+0975 | 665…1269 | 29…1037 | The ay sign lands on the right. I lightened its inner curve in the heaviest cuts. |
| `uni0976` | U+0976 | 500…941 | 29…779 | The single lower bow clears the right upright and the lower left lobe. |
| `uni0977` | U+0977 | 500…941 | 29…779 | Lowered the double bow at heavy weights to clear the last stem. |
| `marwariddadeva` | U+0978 | 375…658 | 0…569 | The narrow left shoulder turns into a deep free curl. Retain the short left entry. |
| `uni0979` | U+0979 | 492…843 | 0…757 | I opened the three-dot cluster below the bowl with a lower central dot and smaller side dots. |
| `yaheavydeva` | U+097A | 392…694 | 0…595 | The diagonal at the top of the bowl keeps a small white triangle distinct from ordinary ya. |
| `uni097B` | U+097B | 378…675 | 0…578 | The added low horizontal returns from the right stem. Keep it clear of the left terminal. |
| `uni097C` | U+097C | 492…843 | 0…757 | The low extension lies under the bowl of ja with a clear interval. |
| `uni097D` | U+097D | 314…544 | 64…423 | The freestanding hook turns into a short descending straight stroke. |
| `uni097E` | U+097E | 367…611 | -10…553 | Moved the broad lower rule below the bottom curve with a grade-dependent gap. |
| `uni097F` | U+097F | 379…672 | 0…585 | The low flat foot extends to the left under the crossed bowl without touching it. |

## Upper signs with dots and crescents

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `eyelashRephdeva` | — | 254…437 | 0…446 | A short horizontal precedes a separate shallow curve. Their distinct thicknesses follow the body pen. |
| `uni09470902` | — | 0 | -417…-4 | The dot sits beyond the bent stroke at the same height as its upper cut. |
| `uni09460902` | — | 0 | -475…-12 | The separate dot clears the second knee of short e. |
| `uni09480902` | — | 0 | -427…-21 | The double slope of ai leaves a triangular space below the dot. |
| `uni09450902` | — | 0 | -331…45 | The dot is inside the cup. Keep both raised ends level. |
| `uni093A0902` | — | 0 | -170…61 | A narrow vertical and a higher dot mark the two distinct origins. |
| `ayMatra_anusvaradeva` | — | 0 | -468…32 | A small split between the two bent strokes leads to a larger gap before the dot. |
| `uni09470901` | — | 0 | -417…132 | The crescent floats to the right of the falling e stroke. |
| `uni09460901` | — | 0 | -475…126 | The second bend of short e clears the nearer tip of the crescent. |
| `uni09480901` | — | 0 | -427…122 | The paired slopes leave the moon and its dot a separate silhouette. |
| `uni09450901` | — | 0 | -479…65 | The small moon shares a side with the larger bowl. Keep the centre dot clear. |
| `uni093A0901` | — | 0 | -170…203 | The top of the right-hand crescent sits above the short vertical. |
| `ayMatra_candraBindudeva` | — | 0 | -467…182 | Both angled returns meet just left of the moon. |
| `uni0930094D0902` | — | 0 | -237…5 | The dot is inset under the short overhang of the reph. |
| `uni0930094D0901` | — | 0 | -237…84 | I shifted the crescent and dot right with weight to preserve the inner channel. |

## Preposed i and i with anusvara

For all 90 drawings in the next three groups I used HarfBuzz to select
a short example of the actual substitution. The test clusters check the
reach of each arch over the consonant or conjunct it covers. Their order
is by substitution class. Some adjacent classes need very similar spans
at individual widths or weights.

| Glyph | Shaped cluster | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni093F.01` | रि | 176…328 | 0…557 | The shortest arch lands at the narrow head of ra. Keep the inside curve high. |
| `uni093F.02` | टि | 176…328 | 0…647 | The compact arc meets the neck of tta directly above the opening of its bowl. |
| `uni093F.03` | ङि | 176…328 | 0…701 | The steeper right side ends over the neck of nga, well before its side dot. |
| `uni093F.04` | कि | 176…328 | 0…722 | The ending touches the central stroke of ka. Leave room for the open arm on the right. |
| `uni093F.05` | घि | 176…328 | 0…738 | The landing follows the upright of gha at both width extremes. |
| `uni093F.06` | चि | 176…328 | 0…797 | The arch spans the full bowl of ca. The return is slightly flatter here. |
| `uni093F.07` | थि | 176…328 | 0…805 | The extra reach over tha is small. The stem of tha stays separate from the arch at its left. |
| `uni093F.08` | लि | 176…328 | 0…857 | The arch over la spans the full inward curl of the letter. |
| `uni093F.09` | भि | 176…328 | 0…877 | The wide shoulder ends above the shaft of bha. The width grows faster at heavy weights. |
| `uni093F.10` | जि | 176…328 | 0…909 | The flat end of the arc reaches the high upright of ja. |
| `uni093F.11` | खि | 176…328 | 0…990 | The arch covers both parts of kha. There is still a small projecting headline to the right. |
| `uni093F.12` | ग्चि | 176…328 | 0…1085 | The longer stroke spans the half ga before a complete ca. |
| `uni093F.13` | क्टि | 176…328 | 0…1147 | The first loop of ka leaves room for the high neck of tta under the second half of the arch. |
| `uni093F.14` | क्कि | 176…328 | 0…1264 | The long arch reaches the second shaft of the repeated ka. Its last open arm remains uncovered. |
| `uni093F.15` | क्खि | 176…328 | 0…1394 | The widest curve rises above the half ka and falls over the bowl of kha. |
| `uni093F0902.01` | रिं | 176…328 | 0…625 | The dot extends just beyond the short arch above ra. |
| `uni093F0902.02` | टिं | 176…328 | 0…711 | The space below the dot lines up with the shoulder of tta. |
| `uni093F0902.03` | ङिं | 176…328 | 0…748 | Keep the upper dot far above the lower dot belonging to nga. |
| `uni093F0902.04` | किं | 176…328 | 0…782 | The dot sits above the point where the arch meets the centre of ka. |
| `uni093F0902.05` | घिं | 176…328 | 0…797 | The single dot and the long stem of gha nearly share a vertical axis. |
| `uni093F0902.06` | चिं | 176…328 | 0…841 | The dot steps out slightly beyond the arch over ca. |
| `uni093F0902.07` | थिं | 176…328 | 0…849 | The narrow positioning above tha leaves a diagonal white channel in Black. |
| `uni093F0902.08` | लिं | 176…328 | 0…897 | The rightward shift keeps the bottom of the dot clear of the arch of la. |
| `uni093F0902.09` | भिं | 176…328 | 0…911 | The mark sits above the sharp landing on bha, separately from its rounded lower terminal. |
| `uni093F0902.10` | जिं | 176…328 | 0…955 | The dot over ja sits high enough to open the long falling curve. |
| `uni093F0902.11` | खिं | 176…328 | 0…1005 | The dot is almost directly over the end of the arch covering kha. |
| `uni093F0902.12` | ग्चिं | 176…328 | 0…1114 | The wide arc crosses both ga and ca. The dot aligns with the latter. |
| `uni093F0902.13` | क्टिं | 176…328 | 0…1172 | The falling stroke leaves a gap beneath the dot at the neck of tta. |
| `uni093F0902.14` | क्किं | 176…328 | 0…1287 | The dot is over the middle of the second ka and clear of its far right edge. |
| `uni093F0902.15` | क्खिं | 176…328 | 0…1427 | The longest dotted arch comes to rest above the bowl of kha. |

## Preposed i with candrabindu or reph

| Glyph | Shaped cluster | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni093F0901.01` | रिँ | 176…328 | 0…746 | The compact moon follows the falling stroke on ra. The extra space in Black keeps its left tip open. |
| `uni093F0901.02` | टिँ | 176…328 | 0…831 | The centre of the cup is to the right of tta’s neck. |
| `uni093F0901.03` | ङिँ | 176…328 | 0…875 | There are two distinct dots in the cluster, one in the moon and the other beside nga. |
| `uni093F0901.04` | किँ | 176…328 | 0…899 | The cup extends over the right hook of ka without altering the central landing. |
| `uni093F0901.05` | घिँ | 176…328 | 0…910 | The whole crescent sits beyond the bend in the arch over gha. |
| `uni093F0901.06` | चिँ | 176…328 | 0…952 | The left tip of the moon clears the upper shoulder as the arch spans ca. |
| `uni093F0901.07` | थिँ | 176…328 | 0…962 | The cup needed particular care over tha where the shoulder is close in the darker cuts. |
| `uni093F0901.08` | लिँ | 176…328 | 0…1008 | The moon is set just beyond the high stem of la. |
| `uni093F0901.09` | भिँ | 176…328 | 0…1018 | The tighter vertical position over bha leaves room for the upper dot. |
| `uni093F0901.10` | जिँ | 176…328 | 0…1050 | The moon on ja sits above the right-hand projection of the head. |
| `uni093F0901.11` | खिँ | 176…328 | 0…1115 | The crescent comes close to the longer arc over kha. The heavy cut allows more space to its left. |
| `uni093F0901.12` | ग्चिँ | 176…328 | 0…1221 | The lower rim of the moon clears the flatter end of the arc over ga and ca. |
| `uni093F0901.13` | क्टिँ | 176…328 | 0…1288 | The two horns stay high over tta to finish the half ka combination. |
| `uni093F0901.14` | क्किँ | 176…328 | 0…1391 | The last arm of the second ka lies below the cup. |
| `uni093F0901.15` | क्खिँ | 176…328 | 0…1508 | The shallow arc leaves generous space for the crescent at the far end of kha. |
| `uni093F0930094D.01` | र्रि | 176…328 | 0…691 | The hook grows out of the shortest arch in a single drawing. Its inside turn stays open. |
| `uni093F0930094D.02` | र्टि | 176…328 | 0…774 | The small reph joins the curve at the high neck of tta. |
| `uni093F0930094D.03` | र्ङि | 176…328 | 0…825 | The upper hook of nga leaves its own side dot distinct below. |
| `uni093F0930094D.04` | र्कि | 176…328 | 0…850 | The reph turns up over the upright of ka, with a pronounced notch at its root. |
| `uni093F0930094D.05` | र्घि | 176…328 | 0…861 | The terminal hook extends to the right of gha’s stem. |
| `uni093F0930094D.06` | र्चि | 176…328 | 0…920 | The short horizontal tip contrasts with the longer descent onto ca. |
| `uni093F0930094D.07` | र्थि | 176…328 | 0…928 | The bottom of the reph lands at the stem of tha. |
| `uni093F0930094D.08` | र्लि | 176…328 | 0…979 | A full arc ends at the joint with la and rises into the hook. |
| `uni093F0930094D.09` | र्भि | 176…328 | 0…998 | The return is tight over bha but the inner angle remains distinct. |
| `uni093F0930094D.10` | र्जि | 176…328 | 0…1028 | The growing span over ja keeps the short final curve. |
| `uni093F0930094D.11` | र्खि | 176…328 | 0…1111 | The flattened shoulder over kha meets a nearly vertical reph. |
| `uni093F0930094D.12` | र्ग्चि | 176…328 | 0…1215 | The broad arc spanning ga and ca still has a sharp change of direction at its foot. |
| `uni093F0930094D.13` | र्क्टि | 176…328 | 0…1271 | The reph comes down at the neck of tta after the half ka. |
| `uni093F0930094D.14` | र्क्कि | 176…328 | 0…1386 | The hook lands over the second stem in the repeated ka. |
| `uni093F0930094D.15` | र्क्खि | 176…328 | 0…1517 | A long, shallow fall over ka and kha terminates in an upright little hook. |

## Preposed i with reph and a nasal sign

| Glyph | Shaped cluster | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni093F0930094D0902.01` | र्रिं | 176…328 | 0…689 | The dot is tucked under the reph. The short arch over ra is still open. |
| `uni093F0930094D0902.02` | र्टिं | 176…328 | 0…773 | The right end of the upper hook shelters the dot above tta. |
| `uni093F0930094D0902.03` | र्ङिं | 176…328 | 0…824 | The upper dot sits well clear of the one belonging to nga. |
| `uni093F0930094D0902.04` | र्किं | 176…328 | 0…849 | The joint at the middle stem of ka leaves a triangular notch before the dot. |
| `uni093F0930094D0902.05` | र्घिं | 176…328 | 0…860 | The hook and dot finish the arch on the right side of gha. |
| `uni093F0930094D0902.06` | र्चिं | 176…328 | 0…919 | The little opening below the hook remains clear of the dot above ca. |
| `uni093F0930094D0902.07` | र्थिं | 176…328 | 0…927 | The arc falling on tha stays level with the undersides of the other variants. |
| `uni093F0930094D0902.08` | र्लिं | 176…328 | 0…978 | The hook above la leaves enough room for both the dot and the projecting headline. |
| `uni093F0930094D0902.09` | र्भिं | 176…328 | 0…997 | The inner return and dot sit to the right of bha’s shaft. |
| `uni093F0930094D0902.10` | र्जिं | 176…328 | 0…1027 | The bottom of the dot stays high over the landing point on ja. |
| `uni093F0930094D0902.11` | र्खिं | 176…328 | 0…1107 | The long curve over kha flattens well before meeting the short hook. |
| `uni093F0930094D0902.12` | र्ग्चिं | 176…328 | 0…1214 | The dot aligns with the right edge of ca, clear of the falling arch. |
| `uni093F0930094D0902.13` | र्क्टिं | 176…328 | 0…1266 | The small hook above tta cradles a separate round dot. |
| `uni093F0930094D0902.14` | र्क्किं | 176…328 | 0…1385 | The final dot lies over the open arm of the second ka. |
| `uni093F0930094D0902.15` | र्क्खिं | 176…328 | 0…1514 | The long ka and kha arch rises into a compact head with a detached dot. |
| `uni093F0930094D0901.01` | र्रिँ | 176…328 | 0…748 | The shortest combined arch fits all three shapes. The small moon ends beyond the reph. |
| `uni093F0930094D0901.02` | र्टिँ | 176…328 | 0…832 | The crescent lies beside the hook at the top of tta. |
| `uni093F0930094D0901.03` | र्ङिँ | 176…328 | 0…883 | The small dot inside the cup reads distinctly from the larger side dot on nga. |
| `uni093F0930094D0901.04` | र्किँ | 176…328 | 0…908 | The dip of the crescent lies above the right half of ka. |
| `uni093F0930094D0901.05` | र्घिँ | 176…328 | 0…919 | The hook rises from the stem of gha beside the compact crescent. |
| `uni093F0930094D0901.06` | र्चिँ | 176…328 | 0…978 | The moon extends beyond the upright of ca without lengthening the bow. |
| `uni093F0930094D0901.07` | र्थिँ | 176…328 | 0…986 | The hook is firm at the landing on tha. The small crescent below it has a clear opening. |
| `uni093F0930094D0901.08` | र्लिँ | 176…328 | 0…1037 | The flared end of the reph over la gives the crescent room below it. |
| `uni093F0930094D0901.09` | र्भिँ | 176…328 | 0…1056 | The crescent rests beside the upright of bha, clear of its heavy falling arch. |
| `uni093F0930094D0901.10` | र्जिँ | 176…328 | 0…1086 | The right tip of the moon projects past the stem of ja. |
| `uni093F0930094D0901.11` | र्खिँ | 176…328 | 0…1166 | The opening around the moon stays clear of the upper curve over kha. |
| `uni093F0930094D0901.12` | र्ग्चिँ | 176…328 | 0…1273 | The shallow bend clears both ga and ca, ending in a compact moon and dot. |
| `uni093F0930094D0901.13` | र्क्टिँ | 176…328 | 0…1327 | The left tip of the moon sits under the small hook at the neck of tta. |
| `uni093F0930094D0901.14` | र्क्किँ | 176…328 | 0…1444 | The hook lands near the second ka’s stem and holds a separate crescent just to its right. |
| `uni093F0930094D0901.15` | र्क्खिँ | 176…328 | 0…1574 | The widest combination preserves the small dot above the crescent at the far side of kha. |

## Lower marks and local forms

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni093C0941` | — | 0 | -533…22 | The left dot clears the short pointed tail of the u loop. |
| `uni093C0942` | — | 0 | -482…131 | The round nukta lies beside the broad side of the loop. The open tail extends right. |
| `uni093C0943` | — | 0 | -420…27 | The short terminal of the curl clears the dot to its left. |
| `uni093C0944` | — | 0 | -415…50 | The two bends are vertically aligned with the dot at their waist. |
| `uni093C0962` | — | 0 | -561…115 | The dot is outside the left downward sweep of the double arch. |
| `uni093C0963` | — | 0 | -561…128 | I shifted the dot left at heavy weights to clear the first arm of the double return. |
| `uni093C0956` | — | 0 | -555…-58 | Moved the dot away from the single shallow bow. |
| `uni093C0957` | — | 0 | -555…-59 | The two bows have a clear gap level with the nearby nukta. |
| `uni093C094D` | — | 0 | -331…132 | The dot stands just above the highest point of the falling virama. |
| `uni0919.alt` | — | 425…718 | -10…643 | The shorter neck of nga lifts both the lower curve and side dot. |
| `uni091B.alt` | — | 491…827 | 0…716 | A lighter pen with the small left bowl slightly lower keeps the crossing of chha clear. |
| `uni091F.alt` | — | 353…581 | 0…519 | The short tta bends below its neck and turns upward into a broad opening. |
| `uni0920.alt` | — | 408…655 | 0…600 | The raised oval of ttha has a full counter even under the short neck. |
| `uni0921.alt` | — | 362…618 | -10…554 | The snub lower curve of dda returns below its compact horizontal. |
| `uni0922.alt` | — | 387…654 | 0…578 | The small eye of ddha remains legible inside the larger turn. |
| `uni0933.alt` | — | 526…861 | 0…775 | The twin loops of lla have a diagonal crossing at the centre. |
| `uni0939.alt` | — | 366…610 | 0…545 | The compact ha still has a deep opening between the two low terminals. |
| `uni093C.alt` | — | 0 | -336…-230 | A round low nukta with a compact outline for tight vertical settings. |
| `uni0941.alt` | — | 0 | -426…16 | The flatter u remains open at its left shoulder. |
| `uni0942.alt` | — | 0 | -330…112 | The short long-u sign keeps the free end on the right. |
| `uni0956.alt` | — | 0 | -501…-109 | The shallow bow retains level ends and a low central arc. |
| `uni0957.alt` | — | 0 | -491…-119 | Two compact bows preserve the gap between their centres. |
| `uni0944.alt` | — | 0 | -245…35 | The short pair of curls has a slightly longer lower arm. |
| `uni0962.alt` | — | 0 | -353…68 | The compact first arm hangs below the centre of the heart-shaped top. |
| `uni0963.alt` | — | 0 | -357…72 | Both returns stay visible under the small right shoulder. |
| `uni093C0944.alt` | — | 0 | -385…35 | The dot is aligned with the hollow between the two curves. |
| `uni093C0962.alt` | — | 0 | -501…68 | The round dot sits beside the short first arm of the double arch. |
| `uni093C0963.alt` | — | 0 | -486…72 | Extra clearance on the left protects the dot under compression. |
| `uni0952.alt01` | — | 0 | -443…-84 | A short level stress bar below the line has clean vertical edges. |
| `uni0936.MAR` | — | 462…814 | 0…686 | Marathi sha has a loop with a diagonal leg beside its upright. |
| `uni0932.MAR` | — | 464…817 | 0…714 | Marathi la turns both descending arms inward to an open point. |
| `uni091D.NEP` | — | 611…1111 | 46…939 | Nepali jha has a separate left loop with a cross stroke leading to the open right hook. |
| `uni096B.NEP` | — | 404…606 | 72…447 | The Nepali five has an ascending right stem and a tail descending from the lower dot. |
| `uni096E.NEP` | — | 404…606 | 53…478 | The Nepali eight starts its turn just beneath the top horizontal. The heavy entry now clears the bar before curving towards the low hook. |
| `uni096F.NEP` | — | 404…606 | 78…486 | The Nepali nine has an open top and a long rising right tip. |
| `uni093C.sat` | — | 0 | -338…-228 | The .sat nukta remains distinct at Thin condensed after a slight width adjustment. |

## Consonants with rakar

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0915094D0937` | — | 484…877 | 51…731 | The high loop of ksha sits beside a short, separate headline. The lower leg drops through its own terminal. |
| `uni091C094D091E` | — | 437…786 | 0…655 | The hook of jnya ends in a descending leg. Leave the space below the arm to the right. |
| `uni0930094D` | — | 0 | -242…11 | The reph has a tight inside turn and a firm upper-right cut. |
| `uni0915094D0930` | — | 509…900 | 0…783 | Fit the right corner of the rakar inside the central upright of ka. Keep the loop closed at light weights in the narrow cut. |
| `uni0916094D0930` | — | 545…946 | 0…833 | A long diagonal supports the ascending lower sweep of kha. |
| `uni0917094D0930` | — | 378…675 | 0…578 | The rakar of ga slopes from the upright below the dangling left terminal. |
| `uni0918094D0930` | — | 399…709 | 0…605 | The upper edge of the rakar extends into the lowest turn of gha. The junction stays solid at Thin. |
| `uni091A094D0930` | — | 429…756 | 0…649 | Leave the open arm of ca free to meet the diagonal. Lift the right corner into the stem to close the small pocket at the light grade. |
| `uni091C094D0930` | — | 495…852 | 0…761 | The lower left end stays away from the curved bend of ja. |
| `uni091D094D0930` | — | 557…954 | 0…832 | I moved the tip of the diagonal right to separate it from the long descending arm of jha. |
| `uni091E094D0930` | — | 495…969 | 0…786 | The rakar begins below the short arm of nya and stays clear of its open bowl. |
| `uni0923094D0930` | — | 484…887 | 0…737 | The left-hand U in nna leaves a generous wedge above the sloping foot. |
| `uni0924094D0930` | — | 373…660 | 0…566 | The two slanting arms at the stem of ta form a sharp vertex. |
| `uni0925094D0930` | — | 428…784 | 58…653 | The rakar follows the bottom stroke of tha. Its curled upper end has an open centre. |
| `uni0926094D0930` | — | 368…603 | 0…543 | The lower diagonal of da strikes the round terminal before the tail descends. |
| `uni0927094D0930` | — | 424…762 | 50…629 | The rakar enters the outer turn of dha slightly above its lowest edge, closing the join at intermediate weights. |
| `uni0928094D0930` | — | 367…657 | 0…569 | The lower arm of na points towards the hanging left end with a clear interval. |
| `uni092A094D0930` | — | 392…668 | 0…583 | The inside turn of pa stops at its stem. The rakar enters the bend below without leaving a gap. |
| `uni092B094D0930` | — | 521…900 | 0…786 | The slant below the left bowl of pha balances its outward stroke on the right. |
| `uni092C094D0930` | — | 379…672 | 0…585 | The diagonal inside ba meets the lower arm at a single joint with white above and below it. |
| `uni092D094D0930` | — | 467…861 | 46…717 | A slightly lighter body leaves clear space between the hanging left tip of bha and its slant. |
| `uni092E094D0930` | — | 397…711 | 0…612 | The broad upper terminal of ma sits above a short strong diagonal. |
| `uni092F094D0930` | — | 392…694 | 0…594 | The rakar extends under the deep curve of ya from the base of its stem. |
| `uni0932094D0930` | — | 458…835 | 0…703 | The low slanted arm stays inside the open horizontal span of la. |
| `uni0935094D0930` | — | 372…657 | 0…570 | The rakar meets the rising right side of the oval in va. |
| `uni0936094D0930` | — | 477…867 | 26…722 | The two descending arms of shra are parallel. A clear triangle separates their ends. |
| `uni0937094D0930` | — | 396…686 | 0…592 | Tuck the rakar of ssa into the main vertical just below the diagonal through the hanging bowl. Keep a little overlap as the weight changes. |
| `uni0938094D0930` | — | 470…811 | 0…700 | The short slant sits to the right of the falling leg of sa. |
| `uni0939094D0930` | — | 376…634 | 0…546 | The diagonal lies inside the open lower bowl of ha. |
| `gg_radeva` | — | 378…675 | 0…578 | Lowered the rule under the rakar so that the diagonal and foot remain separate in the interior. |
| `jj_radeva` | — | 495…855 | 0…761 | The rule follows the baseline underneath the broad turn of ja. Its left portion stays clear of the rakar. |
| `bb_radeva` | — | 379…672 | 0…585 | The slant meets the eye of ba firmly, leaving a channel above the low horizontal. |
| `uni0915094D0937094D0930` | — | 503…941 | 46…757 | The short diagonal clears the downward leg of the heavily crossed ksha. |
| `uni091C094D091E094D0930` | — | 467…880 | 0…726 | The sloping foot is clear of the loop and the descending tail of jnya. |
| `marwaridd_radeva` | — | 375…658 | 0…569 | The inset diagonal falls inside the short bottom curve of Marwari dda. |

## Dotted and local forms with rakar

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0958094D0930` | — | 509…900 | 0…783 | The dot below the slanted foot of qa is slightly left of the central upright. |
| `uni0959094D0930` | — | 545…946 | -1…832 | A lighter pen opens the bowl of khha and leaves space for the dot to the left of the slant. |
| `uni095A094D0930` | — | 378…675 | 0…578 | The dot sits on the axis of the hanging stem of ghha just below the diagonal. |
| `uni0918094D0930093C` | — | 399…709 | 0…605 | The lower dot of gha fits between the foot of the stem and the tip of the rakar. |
| `uni091A094D0930093C` | — | 429…756 | 0…649 | The rakar under ca leaves a clear opening above the dot. |
| `uni095B094D0930` | — | 495…852 | 0…761 | The nukta on za is under the open turn of the bowl and left of the rakar. |
| `uni091D094D0930093C` | — | 557…954 | 0…832 | The dot beside the projecting lower arm of jha is clear of both legs. |
| `uni091E094D0930093C` | — | 495…969 | 0…786 | The nukta sits beneath the round, projecting left bowl of nya. |
| `uni0923094D0930093C` | — | 484…887 | 0…737 | The left-hand U in nna shelters a dot. The slant starts just to its right. |
| `uni0924094D0930093C` | — | 373…660 | 0…566 | The dot lies inside the projected width of the fork of ta. |
| `uni0925094D0930093C` | — | 428…784 | 58…653 | The descending rakar leaves vertical space for the dot beneath tha. |
| `uni0926094D0930093C` | — | 368…603 | 0…543 | The two feet of da frame a round dot in the opening below them. |
| `uni0927094D0930093C` | — | 424…762 | 50…629 | The dot is under the central part of the rising foot of dha. |
| `uni0929094D0930` | — | 367…657 | 0…569 | The dot of nnna sits below and just inside the pointed tip of the rakar. |
| `uni092A094D0930093C` | — | 392…668 | 0…583 | The end of the slant of pa passes to the left of the low dot. |
| `uni095E094D0930` | — | 521…900 | 0…786 | The dot of fa sits below the left bowl, well inside the right hook. |
| `uni092C094D0930093C` | — | 379…672 | 0…585 | The dot is aligned beneath the crossing diagonals of ba. |
| `uni092D094D0930093C` | — | 467…861 | 46…717 | The long leg under bha passes just above a separate low dot. |
| `uni092E094D0930093C` | — | 397…711 | 0…612 | The small upper terminal of ma and its lower nukta are easy to tell apart. |
| `uni095F094D0930` | — | 392…694 | 0…594 | The slant under yya leads up from the left of the dot. |
| `uni0932094D0930093C` | — | 458…835 | 0…703 | The nukta lies under the end of the long open curl of la. |
| `uni0935094D0930093C` | — | 372…657 | 0…570 | The dot beneath va sits below the rising part of the rakar. |
| `uni0936094D0930093C` | — | 477…867 | 26…722 | The two diagonal strokes of shra clear the dot under their right half. |
| `uni0937094D0930093C` | — | 396…686 | 0…592 | The nukta remains low beneath the lower corner of ssa. |
| `uni0938094D0930093C` | — | 470…811 | 0…700 | The dot fits outside the long left diagonal leg of sa. |
| `uni0939094D0930093C` | — | 376…634 | 0…546 | I checked the gap between the dot and the outer bend of the bowl in ha. |
| `zh_radeva` | — | 495…905 | 0…747 | I opened all three dots below the long upper bend to clear the added diagonal. |
| `y_ra_heavydeva` | — | 392…694 | 0…595 | The upper diagonal encloses a triangular counter. The rakar sits high enough to meet the lower curve of ya. |
| `uni0932094D0930.MAR` | — | 464…833 | 0…714 | Marathi la is lighter around the crossing. Raise both corners of its inward diagonal into the right arm so a pinhole cannot open at 12 pt. |
| `uni0932094D0930093C.MAR` | — | 464…833 | 0…714 | The dot sits beneath the left arm of the Marathi form, clear of the paired ends above. |
| `uni091D094D0930.NEP` | — | 611…1111 | 46…939 | The rakar of Nepali jha slopes left below its cross arm and is balanced by the hook at right. |
| `uni091D094D0930093C.NEP` | — | 611…1116 | 46…939 | The nukta below Nepali jha sits under the rising diagonal, clear of its long upright. |
| `uni0915094D0924094D0930.SAN` | — | 509…895 | 0…784 | The additional horizontal in Sanskrit ktra is separate from the sloping foot at the left. |
| `uni0915094D0930.SAN` | — | 509…895 | 0…781 | The rakar of Sanskrit kra takes the place of the lower left side of the loop. |
| `uni094D0930` | — | 0 | -409…6 | The standalone rakar has two straight legs. Its apex retains a short flat in Black. |

## Half forms

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0915094D` | — | 396…714 | 0…642 | The loop of ka remains intact. Its right arm has a short upward exit. |
| `uni0916094D` | — | 431…707 | 0…701 | The long undercurve of kha passes below the open upper-right curve. |
| `uni0917094D` | — | 184…339 | 0…296 | The hanging half ga has a very short headline above its round weight. |
| `uni0918094D` | — | 245…427 | 0…464 | Two stacked left turns in half gha end in a rising outer stroke. |
| `uni091A094D` | — | 269…471 | 0…513 | Half ca has a separate bar above its open bowl. |
| `uni091B094D` | — | 491…824 | 0…715 | The two opposed inside turns of chha stay clear of each other and of the separate head. |
| `uni091C094D` | — | 384…660 | 0…587 | I widened the heavy advance to follow the bowl and its projection beneath the headline. |
| `uni091D094D` | — | 348…553 | 0…599 | The elbow of jha extends to the right while its lower loop descends into a short leg. |
| `uni091E094D` | — | 354…640 | 0…593 | The inner opening of nya remains clear below a detached straight bar. |
| `uni0923094D` | — | 317…569 | 0…491 | Each side of the U of nna meets the narrow head on a tangent. |
| `uni0924094D` | — | 232…388 | 0…379 | A single curved stroke hangs below the independent rule of ta. |
| `uni0925094D` | — | 269…490 | 58…513 | Half tha has a free top loop and a broad upward sweep at its foot. |
| `uni0927094D` | — | 264…461 | 50…492 | The curled upper bowl and open lower turn of dha have no head at the left. |
| `uni0928094D` | — | 228…407 | 0…397 | The short arm of na carries its hanging round end below a separate bar. |
| `uni092A094D` | — | 226…374 | 0…433 | The left stroke of pa descends directly from the shirorekha and curves to a clipped tip. |
| `uni092B094D` | — | 408…716 | 0…650 | The upright of pha continues below its bowl and sends a short arm to the right. |
| `uni092C094D` | — | 244…427 | 0…448 | The two ends of the sloping bar of ba meet the left bowl in a small taper. |
| `uni092D094D` | — | 318…559 | 46…539 | The left top loop of bha rises to the height of the detached short head on the right. |
| `uni092E094D` | — | 231…440 | 0…428 | Half ma retains its neck, hanging terminal and short right arm. |
| `uni092F094D` | — | 237…403 | 0…455 | The top turn of ya enters the headline. Its lower arm ends in a slight upward flare. |
| `uni0932094D` | — | 327…599 | 0…551 | The first arch of la has a long free leg. The second arch has space beneath the short head. |
| `uni0935094D` | — | 236…412 | 0…445 | The open right end of the va bowl curves outward under a separate bar. |
| `uni0936094D` | — | 280…513 | 28…394 | The single high loop of sha drops through its round terminal into a strong leg. |
| `uni0937094D` | — | 250…437 | 0…446 | The oblique inside ssa closes the small counter at the end of the bowl. |
| `uni0938094D` | — | 260…527 | 0…500 | Half sa has a short projecting arm above a long oblique lower leg. |
| `uni0939094D` | — | 272…550 | 0…516 | The lower curve of ha stays open below its straight horizontal. |
| `uni0933094D` | — | 496…872 | 0…755 | Two linked bowls of lla sit beneath a common, detached head. |
| `uni0915094D0937094D` | — | 326…585 | 51…590 | The high loop and descending leg of ksha stay joined by a distinct narrow neck. |
| `uni091C094D091E094D` | — | 277…515 | 0…487 | A detached head and small foot preserve both bends of jnya. |
| `uni0926094D092F094D` | — | 268…458 | 0…513 | The double bend of dya finishes in a short upturned foot beneath the head. |
| `ggdeva` | — | 184…341 | 0…316 | The bottom rule beneath half ga remains centred on the hanging stroke. |
| `jjdeva` | — | 394…655 | 0…587 | The headline reaches the new exit of the half ja. Its detached lower rule clears the bowl. |
| `bbdeva` | — | 244…427 | 0…448 | The rule of half ba is a little shorter than the diagonal bowl above it. |
| `uni0958094D` | — | 396…714 | 0…642 | The dot of half qa stands directly below the left loop. |
| `uni0959094D` | — | 431…707 | 0…701 | The left tip of the bottom sweep of khha has a separate dot beneath it. |
| `uni095B094D` | — | 384…660 | 0…587 | The corrected half ja advance carries over to za. The dot is centred beneath the loop. |
| `uni0929094D` | — | 228…407 | 0…397 | The dot of nnna aligns with the hanging terminal below the detached rule. |
| `uni095E094D` | — | 408…716 | 0…650 | The nukta of fa stays inside the left side of its upright. |
| `uni095F094D` | — | 237…403 | 0…455 | The nukta beneath yya sits under the left shoulder of the bowl. |
| `zhdeva` | — | 385…655 | 0…587 | I spaced the three lower dots with the middle one lower to preserve the triangular arrangement. |
| `y_heavydeva` | — | 245…418 | 0…451 | The long diagonal closes the small triangular opening of the heavy half ya. |

## Half forms with rakar

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0915094D094D0930` | — | 396…714 | 0…642 | Lift the upper corners of the rakar into the central stem. Check the narrow cut between grades −100 and 0, where a tiny triangular hole used to open. |
| `uni0916094D094D0930` | — | 431…707 | 0…679 | The long slant of half kha follows the underside of the broad sweep. |
| `uni0917094D094D0930` | — | 218…387 | 0…435 | The rakar of half ga remains detached. A little space separates it from the hanging end. |
| `uni0918094D094D0930` | — | 245…427 | 0…464 | Half gha has an attached slant meeting the end of the lower turn. |
| `uni091A094D094D0930` | — | 269…471 | 0…513 | Half ca connects to a diagonal just past the low curve. |
| `uni091B094D094D0930` | — | 491…824 | 0…715 | I raised the chevron beneath chha to maintain the join in the narrow cuts. |
| `uni091C094D094D0930` | — | 384…713 | 0…647 | The rakar is an independent short diagonal to the right of the hanging bend of ja. |
| `uni091D094D094D0930` | — | 434…698 | 0…691 | Placing the slant farther right opens a gap beside jha’s long tail. |
| `uni091E094D094D0930` | — | 373…716 | 0…642 | The slant under half nya stays off the bottom of the circular turn. |
| `uni0923094D094D0930` | — | 326…598 | 0…594 | The U of nna and its rakar have a clear strip between them. |
| `uni0924094D094D0930` | — | 257…409 | 0…405 | The bend of ta leads directly into the diagonal, with an open angle at the left. |
| `uni0925094D094D0930` | — | 269…511 | 58…513 | The rakar of half tha continues the outside stroke from the base of the curl. |
| `uni0927094D094D0930` | — | 252…467 | 50…492 | An unbroken diagonal under the two open turns of dha gives the foot enough length. |
| `uni0928094D094D0930` | — | 244…438 | 0…426 | The short slant is set below the open space on the right of the half na terminal. |
| `uni092A094D094D0930` | — | 226…374 | 0…436 | The joint below half pa occurs just above the lower turn of the bowl. |
| `uni092B094D094D0930` | — | 408…714 | 0…650 | The diagonal under pha meets the central stem beneath the open right arm. |
| `uni092C094D094D0930` | — | 244…450 | 0…448 | The rakar meets the descending stroke of ba at the bottom of its closed eye. |
| `uni092D094D094D0930` | — | 343…610 | 46…574 | The body of bha is lighter around the hanging terminal to preserve the space above the rakar. |
| `uni092E094D094D0930` | — | 274…455 | 0…469 | I lowered and moved the rakar right to separate it from the low stroke of half ma. |
| `uni092F094D094D0930` | — | 237…403 | 0…455 | The rakar on half ya extends left from the upward turn of the bottom curve. |
| `uni0932094D094D0930` | — | 327…597 | 0…563 | The separate slant of la sits just inside the open end of the arch. |
| `uni0935094D094D0930` | — | 236…418 | 0…445 | The diagonal under half va joins the turn at its right end. |
| `uni0936094D094D0930` | — | 352…612 | 26…552 | The rakar and the trailing arm of half sha form an open angle in the lower left. |
| `uni0937094D094D0930` | — | 250…437 | 0…446 | The diagonal closes a sharp corner at the end of the upper sloping stroke of ssa. |
| `uni0938094D094D0930` | — | 352…617 | 0…595 | I shortened the upper end of the rakar of half sa and set it below the crossbar. |
| `uni0933094D094D0930` | — | 496…872 | 0…755 | A centred chevron meets the right loop at the foot of the paired bowls of lla. |
| `gg_rdeva` | — | 199…347 | 0…425 | The short bottom rule of half ga sits clear of the separate diagonal. |
| `jj_rdeva` | — | 324…575 | 0…614 | The longer rule under half ja now has a safe gap below the rakar. |
| `bb_rdeva` | — | 212…357 | 0…426 | The rakar reaches up to half ba. Its lower edge stays above the bottom rule. |
| `uni0915094D0937094D094D0930` | — | 383…707 | 51…632 | The diagonal of ksha sits beside the shortened lower tail. Its body is slightly lighter here. |
| `uni091C094D091E094D094D0930` | — | 355…627 | 0…587 | The separate right foot clears the round end and leg of jnya. |
| `zh_rdeva` | — | 388…733 | 0…650 | I moved the lower stroke to the right of the three-dot cluster. |
| `y_r_heavydeva` | — | 245…418 | 0…424 | The slope of the rakar reverses the sharper slope inside the heavy form of ya. |

## Half forms with nukta

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni095A094D` | — | 184…339 | 0…296 | The dot of half ghha lies under the narrow, hanging left stem. |
| `uni0918094D093C` | — | 245…427 | 0…464 | A low nukta fits just beneath the left turn of half gha. |
| `uni091A094D093C` | — | 269…471 | 0…513 | The dot lies on the vertical through the left shoulder of ca, underneath its open turn. |
| `uni091B094D093C` | — | 491…824 | 0…715 | The nukta is centred below the two turns of chha. |
| `uni091D094D093C` | — | 348…553 | 0…599 | The dot of half jha is to the left of the extended lower leg. |
| `uni091E094D093C` | — | 354…640 | 0…593 | I matched the dotted half nya advance to its base. The dot sits beneath the round turn. |
| `uni0923094D093C` | — | 307…558 | 0…491 | The dot under the U of half nna leaves both its sides clearly visible. |
| `uni0924094D093C` | — | 232…388 | 0…379 | The dot is just below the free left leg of ta. |
| `uni0925094D093C` | — | 269…511 | 58…513 | The terminal of the upper loop in tha and the dot are on opposite sides of its lower bend. |
| `uni0927094D093C` | — | 252…467 | 50…492 | The open bottom turn of dha has a separate dot under its left side. |
| `uni092A094D093C` | — | 226…374 | 0…433 | The nukta is under the junction of the neck and short bottom bend of pa. |
| `uni092C094D093C` | — | 244…427 | 0…448 | The dot of ba sits below the left part of the slashed eye. |
| `uni092D094D093C` | — | 301…591 | 46…539 | The dot is directly below the suspended round terminal of bha. |
| `uni092E094D093C` | — | 231…440 | 0…428 | The dot follows the short downstroke of ma. |
| `uni0932094D093C` | — | 327…599 | 0…551 | The nukta below the descending stroke of la is outside its inner curve. |
| `uni0935094D093C` | — | 236…412 | 0…445 | The dot is just to the left of the lower turn of half va. |
| `uni0936094D093C` | — | 265…513 | 28…394 | The round dot sits beside the leg of sha and clears the loop above it. |
| `uni0937094D093C` | — | 250…437 | 0…446 | The nukta underneath half ssa lies on the outside of its triangular bowl. |
| `uni0938094D093C` | — | 260…527 | 0…500 | The oblique of sa ends just to the right of the dot. |
| `uni0939094D093C` | — | 272…550 | 0…516 | The dot is beside the lower bend of ha, with air beneath the open stroke. |
| `uni0933094D093C` | — | 496…872 | 0…755 | The small dot under lla is centred between the two loops. |

## Half forms with both marks and local variants

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0958094D094D0930` | — | 396…714 | 0…642 | The dot fits below the rising stroke of half qa, to the left of the upright. |
| `uni0959094D094D0930` | — | 431…707 | 0…679 | I moved the nukta left and down to clear the sweeping slant under khha. |
| `uni095A094D094D0930` | — | 218…387 | 0…435 | The dot under ghha lies below the lower end of the detached diagonal. |
| `uni0918094D094D0930093C` | — | 245…427 | 0…464 | The separate dot of gha sits under the outer arm of the slant. |
| `uni091A094D094D0930093C` | — | 269…471 | 0…513 | The dot is centred beneath the rising rakar of ca. |
| `uni095B094D094D0930` | — | 384…713 | 0…647 | The nukta lies beside the left tip of za’s independent slant. |
| `uni091D094D094D0930093C` | — | 434…698 | 0…691 | The two lowered legs of jha and the left dot retain distinct outlines. |
| `uni091E094D094D0930093C` | — | 373…716 | 0…642 | The low dot of nya sits below the hanging loop, clear of the right-hand diagonal. |
| `uni0923094D094D0930093C` | — | 326…598 | 0…594 | The dot is under the U of half nna and to the left of the rakar. |
| `uni0924094D094D0930093C` | — | 257…409 | 0…405 | The angle of ta is open above a low, round dot. |
| `uni0925094D094D0930093C` | — | 269…511 | 58…513 | The dot sits just below the centre of the base of half tha. |
| `uni0927094D094D0930093C` | — | 252…467 | 50…492 | The upper turn of dha and the slanting arm each have space above the dot. |
| `uni0929094D094D0930` | — | 244…438 | 0…426 | The dot of nnna hangs directly below the bottom corner of the rakar. |
| `uni092A094D094D0930093C` | — | 226…374 | 0…436 | The dot is slightly right of the beginning of the diagonal under pa. |
| `uni095E094D094D0930` | — | 408…716 | 0…650 | The nukta sits beneath the left bowl of fa. The projecting upright is to its right. |
| `uni092C094D094D0930093C` | — | 244…450 | 0…448 | The advance matches half ba with rakar. The low dot clears the slope below its eye. |
| `uni092D094D094D0930093C` | — | 343…610 | 46…574 | The hanging tip of bha and its low dot are separated by a free diagonal. |
| `uni092E094D094D0930093C` | — | 274…455 | 0…469 | The lowered rakar of half ma has a separate dot below its right half. |
| `uni095F094D094D0930` | — | 237…403 | 0…455 | The nukta sits below the junction of yya with the slant. |
| `uni0932094D094D0930093C` | — | 327…597 | 0…563 | The dot hangs below the open left arm. The separate diagonal stays to its right. |
| `uni0935094D094D0930093C` | — | 236…418 | 0…445 | The slant under va reaches back and leaves the dot below the original bowl. |
| `uni0936094D094D0930093C` | — | 361…612 | 26…552 | The dot below the two sloping arms of sha is clear of their upper angle. |
| `uni0937094D094D0930093C` | — | 250…437 | 0…446 | The dot of ssa sits just underneath the outer end of its slant. |
| `uni0938094D094D0930093C` | — | 352…617 | 0…595 | The dot to the left of the main leg of sa balances the detached right rakar. |
| `uni0933094D094D0930093C` | — | 496…872 | 0…755 | Adjusted the chevron to meet the foot of lla. Its dot clears the left leg. |
| `uni0936094D.MAR` | — | 307…503 | 0…445 | The small downward leg of Marathi sha emerges from the round weight at its base. |
| `uni0936094D093C.MAR` | — | 307…503 | 0…445 | The nukta lies below the round end and left of the angled Marathi leg. |
| `uni091D094D.NEP` | — | 498…924 | 46…793 | The compact right arm of Nepali jha stays open beyond the main stem. |
| `uni091D094D093C.NEP` | — | 498…924 | 46…793 | The lower dot of Nepali jha follows the left terminal before the middle shaft. |
| `uni0915094D0924094D.SAN` | — | 455…830 | 0…715 | The hanging left stroke of Sanskrit half kta ends clear of the upright on the right. |

## Conjuncts with nga, ca, retroflexes and da

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0919094D092F` | — | 813…1427 | -10…1204 | The dot of nga hangs just below the bridge into the broad curve of ya. |
| `uni0919094D0915` | — | 431…718 | -10…653 | Keep the compressed ka light. Shorten its right hook and turn the curve cleanly back from the cut even at display sizes. |
| `uni0919094D0916` | — | 431…718 | -10…653 | I reshaped both inside turns of the lower kha. Its two narrow channels stay open under the bowl of nga. |
| `uni0919094D0917` | — | 431…718 | -10…653 | The stem of the small ga and the main upright descend separately beneath nga. |
| `uni0919094D0918` | — | 431…718 | -10…653 | The double turn of the small gha attaches directly beneath the upper sweep. |
| `uni0919094D092E` | — | 431…718 | -10…653 | The short arm of ma rests below the opening of nga. |
| `uni091A094D091B094D0935` | — | 761…1251 | 0…1087 | I reduced the weight inside chha so that its two small turns remain clear between ca and the lower va. |
| `uni091B094D092F` | — | 858…1479 | 0…1265 | The right loop of chha continues into ya with a short horizontal lead. |
| `uni091B094D0935` | — | 491…827 | 0…716 | I lowered the upper left loop of chha slightly. This clears the turn that carries va below it. |
| `uni091A094D091B` | — | 745…1263 | 0…1083 | Run the inner connection from ca well into the lower bowl of chha. Leave overlap at medium weights across the width range. |
| `uni091F094D091F` | — | 339…557 | -10…501 | The two stacked tta bowls have aligned open ends and a short vertical link. |
| `uni091F094D0920` | — | 339…557 | -10…501 | The lower oval of ttha hangs from the short vertical of the upper tta. Keep a flat across the top of its counter even when condensed. |
| `uni091F094D092F` | — | 685…1199 | 0…1029 | The long curve from the neck of tta enters the descending arm of ya. |
| `uni0920094D0920` | — | 402…626 | 0…584 | The two ttha ovals stay open above and below their narrow central link. Keep the corners of the lower counter in order as the stems thicken. |
| `uni0920094D092F` | — | 759…1314 | 0…1143 | The closed oval of ttha projects under the upper arm leading to ya. |
| `uni0921094D0921` | — | 362…618 | -10…554 | The repeat of dda has two distinct open turns to the left of the central neck. |
| `uni0921094D0922` | — | 362…618 | -10…554 | The spiral of ddha retains its own small eye under the large opening of dda. |
| `uni0921094D092F` | — | 737…1275 | -10…1101 | Dda and ya share a bridge with room under it between the two curves. |
| `uni0921094D094D0930092F` | — | 737…1275 | -10…1101 | The additional chevron has a firm attachment under dda. Both legs end left of the upright of ya. |
| `uni0922094D0922` | — | 385…618 | 0…568 | Each of the two small eyes of ddha retains a clean opening. |
| `uni0922094D092F` | — | 735…1311 | 0…1122 | The spiral of ddha runs close to ya but stays open on the outside. |
| `uni0926094D0926094D092F` | — | 687…1208 | 0…1025 | The two turns of da end in a distinct round junction and projecting leg beside ya. |
| `uni0926094D0927094D092F` | — | 869…1581 | 0…1337 | The lower curled arm meets the diagonal beneath the small eye. Its other end leaves two channels under the wide bridge to ya. |
| `uni0926094D0935094D092F` | — | 744…1313 | 0…1135 | The small va below da closes its oval against the descending leg before ya. |
| `uni0926094D0917` | — | 365…603 | 0…547 | The short weight of ga hangs from the low stroke of da opposite its leg. |
| `uni0926094D0918` | — | 474…843 | 0…706 | A smaller left lobe comes to rest beside the terminal and leg of da. |
| `uni0926094D0926` | — | 334…544 | 0…498 | A flat arm divides the two levels of da. The bottom curve finishes in a short diagonal. |
| `uni0926094D0927` | — | 530…938 | 0…811 | The arm of dha joins the diagonal beneath the small eye. I pulled the tip back in Black to clear the lower bowl. |
| `uni0926094D092C` | — | 401…680 | 0…595 | The small diagonal through ba leaves white space on either side under the rounded da. |
| `uni0926094D092D` | — | 542…945 | 0…801 | The hook and descending arm of bha join the diagonal between the two round terminals. |
| `uni0926094D092E` | — | 495…839 | 0…747 | The little vertical ends in a weight just before the upright of ma. |
| `uni0926094D092F` | — | 433…783 | 0…644 | The lower turn of dya joins the stem at an angle that leaves its open side visible. |

## Other conjuncts and shorter half forms

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni0926094D0935` | — | 399…659 | 0…589 | The closed lower oval of va meets da at its round terminal and diagonal leg. |
| `uni094D0930092F` | — | 645…1114 | 0…957 | The diagonal leg of ra stays to the left of the inward curl of ya. |
| `marwaridd_ddadeva` | — | 515…894 | 0…793 | Two weighted strokes of Marwari dda are offset vertically under the short left stem. |
| `marwaridd_ddhadeva` | — | 451…782 | 0…673 | A lightened spiral leaves the counter open in ddha below the short Marwari form. |
| `marwaridd_yadeva` | — | 565…959 | 0…828 | The left terminal hangs from a short neck beside an open arm leading to ya. |
| `uni0937094D091F` | — | 400…670 | 0…599 | The triangle in ssa leaves room for the open round bottom of tta. |
| `uni0937094D0920` | — | 410…697 | 0…604 | The triangular counter and round bottom counter of ttha meet at a short neck. |
| `uni0937094D091F094D092F` | — | 727…1278 | 0…1115 | The lower turn opens towards the stem of ya underneath the ssa triangle. |
| `uni0937094D0920094D092F` | — | 750…1336 | 0…1141 | A stronger join between the oval and triangle closes a gap in Thin. The lower curve still clears the inward curl of ya. |
| `uni0939094D0923` | — | 437…766 | 0…637 | The narrow U of nna hangs inside the shoulder of ha and leaves space on both sides. |
| `uni0939094D0928` | — | 428…732 | 0…636 | The short arm of na turns down inside the open loop of ha. |
| `uni0939094D092E` | — | 546…915 | 0…815 | The round end of ma turns along a short flat inside the descending arm of ha. Keep this tangent level in the heaviest widths. |
| `uni0939094D092F` | — | 529…920 | 0…801 | The open lower stroke of ha runs beside the smaller inside turn of ya. |
| `uni0939094D0932` | — | 444…740 | 0…650 | The paired curves of la sit inside the tall lower arch. |
| `uni0939094D0935` | — | 441…750 | 0…657 | A small, closed oval of va fits inside the outer curve of ha. |
| `uni0939094D092E094D092F` | — | 750…1285 | 0…1124 | The horizontal through the terminal of ma continues into the right curve of ya. |
| `uni0928094D.alt` | — | 186…280 | 0…424 | This short na has its arm extending beyond the length of the upper rule. |
| `uni091C094D.alt` | — | 375…713 | 0…594 | The alternate ja uses the wider advance to let its separate bar meet the next head. |
| `uni095B094D.alt` | — | 375…713 | 0…594 | I aligned the dotted form to the same origin as alternate ja for a reliable top joint. |
| `uni092E094D.alt` | — | 231…440 | 0…499 | The extended middle arm on ma projects past the top of the abbreviated stem. |
| `uni0924094D0924` | — | 467…790 | 0…705 | The short inner bar over the descending curve distinguishes the repeated ta. |
| `uni0924094D0924094D` | — | 317…502 | 0…500 | The half form of repeated ta keeps both rules clear across the whole width. |
| `uni0928094D0928` | — | 392…683 | -6…584 | The lower stroke of the repeated na descends diagonally and ends in a second weight. |
| `uni092A094D0928` | — | 392…680 | 0…583 | The low arm of na turns up into the bowl of pa. I raised the junction to keep it closed between Thin and Regular. |
| `uni092C094D0927` | — | 616…1091 | 0…943 | I moved the inner arm left, then pulled the first control inside the cut to keep the tip from doubling back in Black. |
| `uni0935094D092F` | — | 605…1044 | 0…936 | The bowl of va meets the rising curve under the upper turn of ya. |
| `uni0936094D0932` | — | 737…1293 | 26…1104 | The loop of sha is separate from the bar of la. The descending arm curves into the first arch. |
| `uni0936094D0928` | — | 477…867 | 28…721 | The two sloping arms come together above the round low terminal of na. |
| `uni0936094D0932.MAR` | — | 733…1306 | 26…1105 | The loop of sha connects to the two curved arms of Marathi la. |
| `uni0915094D0924.SAN` | — | 560…983 | 0…850 | The open leg of ta and the right hook of ka balance the upright in the Sanskrit form. |

## Upper marks and reph combinations

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni093A0930094D` | — | 0 | -251…133 | The vertical OE sign and the reph hook to its right have a clear gap. |
| `uni093A0930094D0902` | — | 0 | -251…114 | The dot lies inside the turn of the reph, separate from the slim vertical on the left. |
| `uni093A0930094D0901` | — | 0 | -251…193 | I shifted the little crescent and dot right with weight to clear the inside of the reph. |
| `uni09470930094D` | — | 0 | -417…49 | The ends of e and the reph turn out in opposite directions from the common stem. |
| `uni09470930094D0902` | — | 0 | -417…47 | The short arm of the reph shelters the dot to the right of e. |
| `uni09470930094D0901` | — | 0 | -417…126 | The moon and dot move right as the common e and reph stroke becomes heavier. |
| `uni09480930094D` | — | 0 | -427…42 | The two arms of ai lead into the reph with a white wedge between them. |
| `uni09480930094D0902` | — | 0 | -427…40 | The dot stays high under the right tip, clear of the paired left turns of ai. |
| `uni09480930094D0901` | — | 0 | -427…126 | The widest top cluster has a narrow channel between the reph and the inside of the moon. |
| `uni09450930094D` | — | 0 | -530…11 | The cupped mark bends into the small hook on the right, with the cap of the tip raised. |
| `uni09450930094D0902` | — | 0 | -530…5 | The round dot sits to the right of the large cup and beneath the hook. |
| `uni09450930094D0901` | — | 0 | -530…84 | The two crescents differ in size and curvature. The centre dot stays inside the smaller one. |
| `uni09460930094D` | — | 0 | -475…41 | The double bend at the left of the reph distinguishes short e. |
| `uni09460930094D0902` | — | 0 | -475…33 | The dot sits beside the second knee of short e with space beneath the top hook. |
| `uni09460930094D0901` | — | 0 | -475…112 | The small moon and dot move away from the rising end of the short e group at Black. |
| `uni09400902` | — | 176…328 | -220…273 | A dot sits alongside the top of the right-hand stem of long i, clear of its backward bend. |
| `uni09400901` | — | 176…328 | -220…404 | The detached crescent clears the long i as it descends to the upright. |
| `uni09400930094D` | — | 176…328 | -220…300 | The hook grows out of the backward arch of long i just before it enters the stem. |
| `uni09400930094D0902` | — | 176…328 | -220…300 | The small dot is clear of the hook overhead and the short headline below. |
| `uni09400930094D0901` | — | 176…328 | -220…380 | I moved the small moon and dot to the right of the joint of the reph with long i. |
| `ayMatra_rephdeva` | — | 0 | -487…54 | The two bends of ay have a narrow gap before the reph enters its upward turn. |
| `ayMatra_reph_anusvaradeva` | — | 0 | -487…57 | The small dot sits inside the right hook of the three angled arms. |
| `ayMatra_reph_candraBindudeva` | — | 0 | -487…136 | The left horn of the crescent clears the hook. Its dot stays separate at heavy weights. |
| `uni0902.alt` | — | 0 | -185…-75 | The alternate anusvara retains its small round silhouette and high position. |

## Lower vowels, rakar and nukta

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uni09300941` | — | 406…700 | 0…610 | The rising right curve of ru leaves an open triangular gap beside the diagonal. |
| `uni09300942` | — | 527…914 | 0…792 | The lower arm of long u turns back inside the second bend and ends beyond the stroke of ra. |
| `uni09300941093C` | — | 385…680 | 0…610 | The dot sits on the low left of ru and clears the diagonal. |
| `uni09300942093C` | — | 527…914 | 0…792 | The wider advance of dotted long ru follows the parent’s long right arm. The dot stays on the left. |
| `uni09260941` | — | 368…603 | 0…575 | The loop of u hangs from da’s short leg and opens up to the left. |
| `uni09260942` | — | 368…603 | 0…690 | The long-u return extends to the right of the short downstroke of da. |
| `uni09260943` | — | 368…603 | 0…578 | A compact single curl continues from the foot of the leg of da. |
| `uni09360943` | — | 471…861 | 15…723 | The curl hangs from the full vertical beside the high loop of sha. |
| `uni09390941` | — | 366…610 | 0…545 | The lower turn of short u opens towards the end of the falling stroke of ha. |
| `uni09390942` | — | 366…610 | 0…566 | The long-u tail swings right beyond the edge of the head of ha. |
| `uni09390943` | — | 376…628 | 0…565 | A single curl sits inside the opening of the lower arm of ha. |
| `uni09390944` | — | 376…628 | 0…599 | Both curls are visible under the descending right side of the bowl of ha. |
| `uni09390941093C` | — | 366…610 | 0…545 | The dot sits to the left of the bend where the u loop begins. |
| `uni09390942093C` | — | 366…610 | 0…606 | The low dot clears the first curve of the long u under ha. |
| `uni0939094D09300941` | — | 376…634 | 0…546 | The angled arm sits above the u loop, inside the middle bowl of ha. |
| `uni0939094D09300942` | — | 376…634 | 0…576 | The rakar stays inside the upper turn while long u has room to the right of the lower one. |
| `uni094D09300941` | — | 0 | -407…0 | I shortened the legs of the chevron and lowered the short u to keep its opening clear. |
| `uni094D09300942` | — | 0 | -395…17 | The tip of long u falls beyond the right foot of the shortened chevron. |
| `uni094D09300943` | — | 0 | -395…0 | The single curl hangs below the high centre of the rakar, with a clear upper tip. |
| `uni094D09300944` | — | 0 | -395…0 | The paired curls have a little extra space below both feet of the rakar. |
| `uni094D09300962` | — | 0 | -395…19 | I lowered the paired arches as the rakar gains weight. Their centre remains open. |
| `uni094D09300963` | — | 0 | -395…16 | The shorter innermost terminal clears the second curl of vocalic ll. A lighter pen preserves the top arch. |
| `uni094D09300956` | — | 0 | -399…0 | The short bow below the rakar retains its thin band of white at the ends. |
| `uni094D09300957` | — | 0 | -388…-16 | The twin bows clear the shortened feet of the rakar and remain distinct at the centre. |
| `uni094D0930094D` | — | 0 | -395…1 | The virama drops towards the right below the open space in the chevron. |
| `uni093C094D0930` | — | 0 | -420…23 | I moved the nukta left and down from the nearer diagonal of the rakar. |
| `uni093C094D09300941` | — | 0 | -435…12 | The lower loop of u stays clear of the dot and the shortened left arm of the rakar. |
| `uni093C094D09300942` | — | 0 | -435…51 | The nukta balances the rightward sweep of long u. Neither end touches the rakar. |
| `uni093C094D09300943` | — | 0 | -435…12 | The single curl points up to the open interval between the left dot and right leg. |
| `uni093C094D09300944` | — | 0 | -435…12 | I opened the upper gap above the double turn so the little dot stays distinct from the rest. |
| `uni093C094D09300962` | — | 0 | -435…55 | The small dot sits to the left of the descending leg above the double arch. |
| `uni093C094D09300963` | — | 0 | -435…58 | I kept the double turn of vocalic ll light. The nukta clears the left end of the rakar. |
| `uni093C094D09300956` | — | 0 | -435…31 | The dot and left leg are clear of the upward turn on the short bow below. |
| `uni093C094D09300957` | — | 0 | -423…20 | The two shallow bows stay separated below a chevron with its dot offset to the left. |
| `uni093C094D0930094D` | — | 0 | -435…47 | The falling virama begins under the open chevron, leaving space on the left for the dot. |

## Compact variants, stress positions and long i

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `uMatra_Narrowdeva` | — | 0 | -392…22 | Bring the tip back along its tangents to clear the nukta in क़ु and the leg of झ in झु. Keep the loop and the join to the upright. |
| `uni0939094D0930.alt` | — | 367…634 | 0…546 | A compact ha carries the slanted rakar inside the reduced lower bend. |
| `uni0926094D092D.alt` | — | 549…939 | 0…805 | I lightened the small left turn of bha below the compressed form of da. |
| `uni0926094D0926.alt` | — | 334…518 | 0…498 | The compact repeated da still has two distinct turns and a short falling leg. |
| `rakar_rrVocalicMatra_UIdeva` | — | 0 | -383…-16 | The paired lower curls move down and compress vertically to clear the narrower chevron. |
| `rakar_lVocalicMatra_UIdeva` | — | 0 | -383…38 | A shallow heart-shaped double arm sits under the rakar, clear of its two legs. |
| `rakar_llVocalicMatra_UIdeva` | — | 0 | -386…43 | A lighter pen keeps the double return inside the short space beneath the rakar. |
| `ha_uMatra_UIdeva` | — | 366…610 | 0…545 | The lower loop fits below the lifted ha curve and stays open at the left. |
| `ha_uuMatra_UIdeva` | — | 366…610 | 0…576 | A flatter lower turn gives long u the same depth as the short vowel despite its wider tail. |
| `h_ra_uMatra_UIdeva` | — | 376…634 | 0…546 | The small diagonal of the rakar fits in the middle opening above the low sweep of u. |
| `h_ra_uuMatra_UIdeva` | — | 376…634 | 0…576 | The upper edge of long u turns outwards clear of the compact inside diagonal of ha. |
| `uni0951.alt01` | — | 0 | -107…-36 | The vertical stress stroke ends just left of the origin. A slightly finer pen maintains the Thin weight. |
| `uni0951.alt02` | — | 0 | 13…84 | The second stress stroke sits just to the right of the origin and retains square cuts. |
| `uni0951.alt03` | — | 0 | 109…180 | The same height as the first two strokes, placed farther to the right. |
| `uni0951.alt04` | — | 0 | 75…146 | The fourth position places the vertical stress between the second and third origins. |
| `uni0951.alt05` | — | 0 | 113…184 | The fifth stress position is just beyond the third. The hairline stays as wide as its neighbours. |
| `uni0903.alt` | — | 209…328 | 70…192 | The two round weights of the alternate visarga remain separate with no bar over them. |
| `uni0940.01` | — | 176…328 | -273…273 | The short left overhang bends quickly back from the central stem. |
| `uni09400902.01` | — | 176…328 | -273…273 | The dot lies inside the width of the headline beside the short overhang. |
| `uni09400901.01` | — | 176…328 | -273…387 | The crescent projects past the right edge of the headline. I moved it out a little more in Black. |
| `uni09400930094D.01` | — | 176…328 | -273…300 | The short backward bend meets the reph above the right stem. |
| `uni09400930094D0902.01` | — | 176…328 | -273…300 | The dot has a clear gap above the head and below the small reph. |
| `uni09400930094D0901.01` | — | 176…328 | -273…380 | The short reph shelters the left side of the crescent and its dot. |
| `uni0940.02` | — | 176…328 | -295…273 | The second arch extends 22 units farther to the left at Regular. Its height remains the same. |
| `uni09400902.02` | — | 176…328 | -295…273 | A high dot sits on the outside of the bend over the upright. |
| `uni09400901.02` | — | 176…328 | -295…384 | The crescent shifts right to keep the near tip clear of the second arch in Black. |
| `uni09400930094D.02` | — | 176…328 | -295…300 | The reph meets the broader second arch with a sharp departure at its left side. |
| `uni09400930094D0902.02` | — | 176…328 | -295…300 | The dot sits in the white between the second reph tip and the headline. |
| `uni09400930094D0901.02` | — | 176…328 | -295…385 | The crescent extends beyond the reph. Its centre sits directly below the small dot. |
| `uni0940.03` | — | 176…328 | -430…273 | The widest arch reaches well back over the previous consonant and descends into the same short head. |
| `uni09400902.03` | — | 176…328 | -430…273 | The dot on the right balances the long projection of the arch to the left. |
| `uni09400901.03` | — | 176…328 | -430…358 | I reset the origin of the parent stem to keep its headline aligned and allowed space beside the crescent. |
| `uni09400930094D.03` | — | 176…328 | -430…300 | The wide bend enters a compact short reph at the right side. |
| `uni09400930094D0902.03` | — | 176…328 | -430…300 | A small dot is clear of the right turn of the reph above the widely curving arm. |
| `uni09400930094D0901.03` | — | 176…328 | -430…374 | The compact moon and dot project past the wide arch while the hook stays over the upright. |

## Ay and shared components

| Glyph | Code point | Advance | Ink span | Detail checked in the proofs |
| --- | --- | --- | --- | --- |
| `ayMatradeva` | U+A8FF | 0 | -467…-72 | I gave the two bends of ay a lighter pen to preserve the inner channel at caption size. |
| `_Comp_anusvaradeva` | — | 0 | -185…-75 | The small dot keeps its high position alongside the bent upper marks. |
| `_Comp_candraBindudeva.01` | — | 0 | -206…65 | The first crescent has a wide cup with a high dot. Both tips stay at the same height. |
| `_Comp_candraBindudeva.02` | — | 0 | -118…90 | The second crescent is shallower, with a smaller dot to fit below a reph. |
| `_Comp_rephdeva` | — | 205…330 | 13…257 | The hook shared by the wider arches extends down just far enough to join their ends. |
| `_Comp_reph_anusvaradeva` | — | 205…330 | 14…256 | The small reph has a higher top bend above its inset dot. |
| `_Comp_reph_candraBindudeva` | — | 257…402 | 14…315 | The end of the reph shelters the smaller crescent. Its dot clears both curves. |
| `_Comp_nga_Shortdeva` | — | 431…718 | -10…653 | Short nga has room underneath its raised lower curve for consonants in a stack. |
| `_Comp_rakar_matradeva` | — | 0 | -395…0 | The chevron is centred over the width reserved for a lower mark. |
| `_Comp_nukta_rakar_matradeva` | — | 0 | -435…12 | I moved the small dot to the left of the chevron to maintain room as the legs thicken. |
