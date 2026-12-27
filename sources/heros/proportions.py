"""Spacing, colour and vertical alignment of the new text and mono masters.

The spacing table describes advance, left bearing and right bearing at the
Heros text and bold sizes. The other corners have their own spacing, stroke
and counter budgets. A heavier grade consumes some white inside AND outside
the letter, without altering the line length.
"""

from functools import lru_cache

from drawing import Box, clamp, mix


# Separate round, diagonal, straight and overhanging edges. In particular
# the capital /I and the ascender /l do not share an advance.
SPACING = {
    'A': (667, 17, 14, 722, 26, 19),
    'B': (667, 79, 44, 722, 82, 56),
    'C': (722, 48, 45, 722, 44, 37),
    'D': (722, 89, 55, 722, 77, 41),
    'E': (667, 90, 54, 667, 79, 43),
    'F': (611, 90, 32, 611, 74, 25),
    'G': (778, 44, 69, 778, 42, 67),
    'H': (722, 83, 78, 722, 68, 65),
    'I': (278, 100, 85, 278, 63, 65),
    'J': (500, 19, 74, 556, 24, 70),
    'K': (667, 79, 13, 722, 74, 14),
    'L': (556, 80, 23, 611, 80, 32),
    'M': (833, 75, 72, 857, 66, 57),
    'N': (722, 76, 76, 722, 68, 61),
    'O': (778, 38, 36, 778, 40, 36),
    'P': (667, 91, 50, 667, 76, 34),
    'Q': (778, 38, 36, 778, 43, 33),
    'R': (722, 93, 43, 722, 80, 45),
    'S': (667, 48, 46, 667, 32, 34),
    'T': (611, 21, 18, 611, 14, 13),
    'U': (722, 85, 77, 722, 76, 68),
    'V': (667, 30, 22, 667, 24, 20),
    'W': (944, 22, 15, 954, 18, 16),
    'X': (667, 22, 18, 667, 22, 17),
    'Y': (667, 15, 13, 667, 27, 17),
    'Z': (611, 28, 28, 611, 30, 33),
    'a': (556, 42, 21, 556, 28, 32),
    'b': (556, 54, 33, 611, 59, 36),
    'c': (500, 31, 23, 556, 34, 34),
    'd': (556, 26, 61, 611, 29, 66),
    'e': (556, 40, 43, 556, 22, 31),
    'f': (278, 18, 20, 333, 14, 20),
    'g': (556, 29, 67, 611, 34, 70),
    'h': (556, 70, 70, 611, 67, 70),
    'i': (222, 60, 58, 278, 67, 69),
    'j': (222, -18, 58, 278, 4, 68),
    'k': (500, 58, 9, 556, 59, 12),
    'l': (222, 68, 71, 278, 67, 71),
    'm': (833, 71, 73, 889, 60, 65),
    'n': (556, 70, 69, 611, 63, 65),
    'o': (556, 36, 46, 611, 35, 42),
    'p': (556, 55, 33, 611, 58, 37),
    'q': (556, 26, 61, 611, 28, 67),
    'r': (333, 70, 12, 389, 63, 19),
    's': (500, 34, 41, 556, 29, 36),
    't': (278, 14, 24, 333, 14, 32),
    'u': (556, 65, 74, 611, 58, 70),
    'v': (500, 12, 14, 556, 14, 20),
    'w': (722, 13, 14, 795, 14, 14),
    'x': (500, 17, 24, 556, 16, 21),
    'y': (500, 20, 22, 556, 13, 18),
    'z': (500, 31, 36, 500, 21, 32),
    '0': (556, 43, 49, 556, 29, 39),
    '1': (556, 87, 113, 556, 59, 80),
    '2': (556, 34, 45, 556, 30, 41),
    '3': (556, 32, 50, 556, 29, 40),
    '4': (556, 28, 36, 556, 24, 34),
    '5': (556, 35, 43, 556, 27, 39),
    '6': (556, 43, 43, 556, 32, 37),
    '7': (556, 46, 36, 556, 29, 28),
    '8': (556, 37, 43, 556, 22, 31),
    '9': (556, 38, 47, 556, 28, 40),
    # Greek. More of the spacing at a straight back than at a round side.
    'Γ': (575, 82, 28, 594, 71, 25),
    'Δ': (715, 24, 24, 760, 28, 28),
    'Θ': (778, 38, 36, 783, 40, 36),
    'Λ': (661, 17, 14, 719, 22, 19),
    'Ξ': (673, 51, 51, 714, 52, 52),
    'Π': (708, 84, 81, 733, 69, 68),
    'Σ': (636, 44, 42, 680, 45, 43),
    'Φ': (792, 42, 42, 857, 38, 38),
    'Ψ': (764, 62, 62, 806, 53, 53),
    'Ω': (760, 42, 42, 789, 38, 38),
    'α': (595, 35, 24, 647, 32, 22),
    'β': (571, 62, 39, 625, 57, 38),
    'γ': (510, 14, 19, 572, 16, 19),
    'δ': (551, 34, 35, 598, 33, 33),
    'ε': (490, 34, 26, 537, 30, 26),
    'ζ': (469, 38, 49, 520, 32, 46),
    'η': (556, 63, 68, 611, 58, 62),
    'θ': (562, 36, 37, 608, 36, 37),
    'ι': (288, 70, 26, 333, 63, 24),
    'κ': (515, 61, 13, 552, 56, 16),
    'λ': (508, 15, 14, 562, 17, 16),
    'μ': (587, 63, 22, 637, 58, 24),
    'ν': (510, 16, 30, 564, 14, 32),
    'ξ': (493, 38, 46, 555, 32, 38),
    'π': (615, 21, 25, 663, 19, 21),
    'ρ': (564, 55, 33, 608, 54, 33),
    'σ': (597, 33, 16, 653, 32, 18),
    'ς': (475, 35, 33, 529, 33, 32),
    'τ': (459, 24, 28, 487, 20, 22),
    'υ': (549, 61, 52, 598, 59, 48),
    'φ': (678, 31, 33, 761, 33, 36),
    'χ': (535, 13, 16, 590, 14, 18),
    'ψ': (690, 54, 54, 758, 52, 52),
    'ω': (750, 37, 37, 824, 37, 37),
    'ϵ': (501, 31, 32, 558, 34, 39),
    'ϑ': (601, 42, 20, 667, 42, 24),
    'ϰ': (555, 44, 26, 601, 43, 26),
    'ϕ': (682, 35, 35, 749, 33, 33),
    'ϱ': (581, 34, 34, 628, 33, 33),
    'ϖ': (762, 22, 23, 837, 22, 23),
    'ϴ': (778, 38, 36, 783, 40, 36),
    '∂': (559, 34, 37, 606, 32, 35),
    '∇': (715, 24, 24, 760, 28, 28),
    'ϝ': (454, 61, 26, 506, 55, 26),
    'ϐ': (549, 44, 35, 605, 44, 36),
    'ϒ': (701, 30, 30, 764, 30, 30),
    '϶': (501, 32, 31, 558, 39, 34),
    # Cyrillic. Longer horizontal runs carry a little more internal white.
    'Б': (663, 79, 42, 717, 74, 40),
    'Д': (727, 22, 22, 775, 22, 22),
    'Ж': (936, 14, 14, 994, 17, 17),
    'З': (621, 40, 44, 660, 36, 40),
    'И': (722, 76, 76, 722, 65, 67),
    'Л': (673, 17, 78, 715, 18, 67),
    'У': (642, 14, 16, 688, 18, 18),
    'Ц': (744, 83, 24, 789, 67, 23),
    'Ч': (687, 63, 78, 721, 58, 66),
    'Ш': (922, 83, 78, 979, 67, 67),
    'Щ': (956, 83, 24, 1050, 67, 25),
    'Ъ': (765, 23, 41, 812, 20, 39),
    'Ы': (883, 80, 78, 938, 72, 68),
    'Ь': (638, 80, 41, 692, 72, 38),
    'Э': (722, 45, 48, 746, 38, 43),
    'Ю': (1007, 82, 40, 1055, 68, 40),
    'Я': (703, 21, 78, 737, 21, 68),
    'б': (556, 36, 35, 610, 36, 38),
    'в': (540, 62, 37, 594, 58, 36),
    'г': (432, 63, 19, 475, 58, 20),
    'д': (587, 15, 15, 643, 18, 18),
    'ж': (730, 12, 12, 831, 15, 15),
    'з': (476, 30, 34, 528, 27, 32),
    'и': (562, 62, 64, 611, 58, 60),
    'к': (502, 60, 14, 561, 58, 14),
    'л': (550, 12, 64, 606, 14, 60),
    'м': (708, 62, 62, 775, 60, 60),
    'н': (557, 63, 64, 611, 59, 60),
    'п': (555, 63, 64, 611, 59, 60),
    'т': (465, 19, 20, 498, 19, 20),
    'ф': (772, 33, 33, 842, 35, 35),
    'ц': (589, 62, 16, 655, 59, 18),
    'ч': (532, 47, 64, 591, 45, 60),
    'ш': (800, 63, 64, 878, 58, 60),
    'щ': (836, 63, 16, 934, 58, 18),
    'ъ': (585, 18, 34, 657, 17, 34),
    'ы': (712, 63, 64, 791, 58, 60),
    'ь': (502, 63, 34, 569, 58, 34),
    'э': (514, 24, 34, 566, 31, 34),
    'ю': (766, 63, 36, 842, 58, 37),
    'я': (550, 20, 64, 609, 19, 60),
    'Һ': (616, 76, 66, 675, 67, 62),
    'Ѳ': (778, 38, 36, 783, 40, 36),
    'ѳ': (566, 36, 39, 616, 34, 39),
    'Ґ': (574, 82, 30, 594, 71, 25),
    'ґ': (428, 63, 18, 470, 58, 19),
    'Џ': (722, 83, 78, 753, 68, 65),
    'џ': (556, 63, 64, 611, 59, 60),
    'Є': (722, 48, 45, 746, 43, 38),
    'є': (514, 34, 24, 566, 34, 31),
    'Њ': (977, 77, 40, 1053, 68, 37),
    'њ': (771, 62, 34, 848, 58, 33),
    'Љ': (965, 16, 40, 1045, 18, 37),
    'љ': (753, 12, 34, 848, 13, 33),
    'Ћ': (733, 23, 61, 796, 21, 59),
    'ћ': (608, 21, 62, 664, 20, 58),
    'Ђ': (733, 23, 54, 796, 21, 50),
    'ђ': (608, 21, 62, 664, 20, 58),
    'Ə': (730, 46, 46, 755, 40, 40),
    'Ә': (730, 46, 46, 755, 40, 40),
    'ә': (556, 43, 40, 556, 31, 22),
    'Ф': (822, 42, 42, 881, 37, 37),
    'Ү': (667, 18, 18, 722, 17, 17),
    'ү': (508, 14, 19, 572, 14, 17),
    'Ұ': (667, 18, 18, 722, 17, 17),
    'ұ': (508, 14, 19, 572, 14, 17),
    'Ө': (778, 38, 36, 783, 40, 36),
    'ө': (566, 36, 39, 616, 34, 39),
}

METRICS = {
    'ɘ': (556, 43, 40, 556, 31, 22),
    'ɣ': (522, 18, 18, 587, 18, 18),
    'ʾ': (369, 48, 38, 410, 48, 38),
    'ʿ': (369, 38, 48, 410, 38, 48),
    'ʁ': (635, 69, 33, 680, 65, 41),
    'ʃ': (343, 11, 12, 405, 13, 14),
    'ʊ': (556, 37, 37, 611, 36, 36),
    'ʔ': (533, 37, 39, 596, 37, 36),
    'ʕ': (533, 39, 37, 596, 36, 37),
    'ʒ': (500, 31, 36, 556, 27, 34),
    'Ʒ': (642, 42, 38, 701, 44, 41),
    'Æ': (1000, 12, 53, 1022, 23, 42),
    'æ': (889, 37, 29, 949, 30, 31),
    'Œ': (1000, 43, 53, 1025, 38, 44),
    'œ': (944, 34, 32, 984, 31, 34),
    'Ð': (722, 16, 54, 747, 13, 39),
    'ð': (556, 39, 39, 611, 36, 36),
    'Đ': (722, 16, 54, 747, 13, 39),
    'đ': (589, 29, 18, 646, 32, 20),
    'Þ': (667, 85, 40, 722, 73, 43),
    'þ': (556, 56, 33, 611, 57, 38),
    'Ł': (577, 31, 23, 637, 37, 32),
    'ł': (309, 30, 28, 381, 37, 37),
    'Ø': (778, 38, 36, 778, 40, 36),
    'ø': (600, 39, 41, 648, 36, 41),
    'Ŋ': (723, 77, 73, 752, 71, 68),
    'ŋ': (556, 69, 67, 611, 63, 64),
    'ß': (611, 65, 41, 641, 60, 37),
    'ẞ': (712, 78, 46, 761, 72, 41),
    'Ħ': (776, 13, 13, 814, 14, 14),
    'ħ': (584, 14, 62, 654, 14, 65),
    'Ŧ': (611, 21, 18, 611, 14, 13),
    'ŧ': (313, 18, 22, 385, 18, 29),
    'ĸ': (500, 61, 14, 561, 58, 14),
    'ſ': (278, 63, 18, 333, 56, 16),
    'Ŀ': (575, 80, 23, 633, 78, 26),
    'ŀ': (337, 65, 23, 402, 59, 25),
    'ŉ': (694, 23, 60, 746, 22, 62),
    'ƒ': (465, 48, 72, 540, 56, 80),
    'ə': (556, 42, 40, 611, 43, 30),
    'Ɵ': (778, 38, 36, 780, 40, 36),
    'ɵ': (556, 36, 39, 611, 35, 42),
    'ɑ': (556, 29, 62, 611, 34, 64),
    'ɒ': (556, 62, 29, 611, 64, 34),
    'ɡ': (584, 28, 21, 643, 28, 21),
    'ɸ': (666, 35, 35, 715, 33, 33),
    'ʘ': (750, 38, 36, 787, 42, 37),
    'Ɔ': (722, 45, 48, 722, 37, 44),
    'Ɛ': (643, 46, 44, 688, 42, 38),
    'ɔ': (500, 23, 31, 556, 34, 34),
    'ɛ': (490, 34, 26, 537, 30, 26),
    'ɜ': (490, 26, 34, 537, 26, 30),
    'ɥ': (556, 70, 70, 611, 67, 70),
    'ɯ': (833, 72, 71, 889, 65, 60),
    'ɐ': (556, 22, 42, 556, 33, 28),
    'ɹ': (333, 12, 70, 389, 19, 63),
    'ʌ': (500, 14, 12, 556, 20, 14),
    'ʍ': (722, 14, 13, 795, 14, 14),
    'ʎ': (500, 22, 20, 556, 18, 13),
    'ʇ': (278, 24, 14, 333, 32, 14),
    'ʞ': (500, 9, 58, 556, 12, 59),
    'ʉ': (601, 18, 18, 661, 18, 20),
    'ɨ': (314, 25, 26, 356, 21, 22),
    'ɩ': (288, 70, 26, 333, 63, 24),
    'ɟ': (319, 19, 16, 375, 18, 17),
    'Ƶ': (611, 28, 28, 611, 30, 33),
    'ƶ': (500, 31, 36, 500, 21, 32),
    'Ɨ': (351, 26, 26, 425, 22, 22),
}
SPACING.update(METRICS)
for ch in '+−=':
    SPACING[ch] = (590, 46, 46, 608, 42, 42)
for ch in '()':
    SPACING[ch] = (336, 57, 38, 395, 48, 38)

SHARED = dict(zip("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧοϜϹϲϳ", "ABEZHIKMNOPTYXoFCcj"))
SHARED.update(dict(zip("АВГЕКМНОПРСТХаеорсухІіЈјЅѕһӀӏ", "ABΓEKMHOΠPCTXaeopcyxIiJjSshIl")))
SHARED.update({"ı": "i", "ȷ": "j", "µ": "μ", "Ω": "Ω", "K": "K"})
SHARED.update(dict(zip("ѴѵԚԛԜԝӔӕ", "VvQqWwÆæ")))
SHARED.update(
    {
        "Ↄ": "C",
        "ↄ": "c",
        "ǝ": "ə",
        "Ǝ": "E",
        "℧": "Ω",
        "Ⅎ": "F",
        "ⅎ": "f",
        "⅁": "G",
        "⅂": "L",
        "⅃": "L",
        "⅄": "Y",
        "Ƨ": "S",
        "ƨ": "s",
        "Ɯ": "M",
    }
)
for _ch, _parent in zip("ҒғҖҗҘҙҚқҢңҪҫҬҭҲҳҶҷ", "ΓгЖжЗзKкHнCcTтXxЧч"):
    _adv, _left, _right, _heavy, _hl, _hr = SPACING[_parent]
    if _ch in "Ғғ":
        SPACING[_ch] = (_adv + 36, 11, _right, _heavy + 41, 13, _hr)
    elif _ch in "ҪҫҘҙҬҭ":
        SPACING[_ch] = SPACING[_parent]
    else:
        SPACING[_ch] = (_adv + 33, _left, 19, _heavy + 48, _hl, 18)

# The mono body is deliberately re-proportioned per letter. E.g. M and W
# fill the available cell, while I, i, j and l carry their own horizontal bars.
MONO = {
    **dict(
        zip(
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            (
                606,
                502,
                529,
                504,
                464,
                461,
                528,
                488,
                407,
                471,
                512,
                445,
                568,
                501,
                548,
                490,
                552,
                518,
                509,
                514,
                505,
                586,
                630,
                565,
                574,
                499,
            ),
        )
    ),
    **dict(
        zip(
            "abcdefghijklmnopqrstuvwxyz",
            (
                483,
                477,
                459,
                477,
                487,
                425,
                472,
                440,
                367,
                349,
                462,
                368,
                590,
                440,
                495,
                477,
                477,
                409,
                434,
                415,
                440,
                496,
                598,
                481,
                497,
                454,
            ),
        )
    ),
    **dict(zip("0123456789", (466, 421, 454, 463, 509, 456, 470, 469, 469, 470))),
    **dict(zip("ΓΔΘΛΞΠΣΦΨΩ", (446, 598, 548, 590, 476, 488, 490, 574, 526, 560))),
    **dict(
        zip(
            "αβγδεζηθικλμνξπρσςτυφχψω",
            (
                509,
                477,
                502,
                485,
                447,
                415,
                446,
                475,
                362,
                478,
                519,
                496,
                488,
                433,
                540,
                473,
                526,
                438,
                469,
                450,
                553,
                512,
                532,
                595,
            ),
        )
    ),
    **dict(zip("ϵϑϰϕϱϖϴ∂∇ϝϐϒ϶", (459, 511, 494, 561, 486, 594, 548, 473, 598, 434, 478, 576, 459))),
}
MONO_CELL = {100: 470, 400: 510, 705: 548, 900: 574}


@lru_cache(maxsize=None)
def colour(master, style, level):
    weight, wdth, grade, opsz = master
    narrow = wdth == 62.5
    i = (100, 400, 705, 900).index(weight)
    # Vertical / horizontal stroke and two independent grade allowances.
    if style in ("math-bold", "math-bolditalic"):
        v = (91, 119, 145, 166)[i] if narrow else (109, 144, 167, 195)[i]
        h = (83, 104, 124, 145)[i] if narrow else (89, 112, 131, 151)[i]
        lighter, heavier = (12, 17, 14, 9)[i], (18, 16, 11, 7)[i]
        wide = (0.50, 1, 1, 1)[i]
    elif style in ("math-italic", "math-upright"):
        v = (43, 73, 102, 126)[i] if narrow else (49, 84, 119, 145)[i]
        h = (43, 68, 89, 111)[i] if narrow else (45, 71, 96, 118)[i]
        lighter, heavier = (9, 18, 18, 15)[i], (17, 22, 19, 15)[i]
        wide = (0, 0, 0.60, 1)[i]
    else:
        v = (27, 72, 118, 147)[i] if narrow else (28, 83, 141, 177)[i]
        h = (26, 68, 104, 126)[i] if narrow else (27, 71, 110, 139)[i]
        lighter, heavier = (3, 21, 20, 17)[i], (17, 22, 18, 6)[i]
        if narrow:
            lighter *= 0.86
            heavier *= 0.84
        wide = (0, 0, 1, 1)[i]
    if style == "monospace":
        v *= 0.94 if weight < 705 else 0.85
        h *= 0.97 if weight < 705 else 0.90
    if style == "smallcaps":
        # The small I should carry the weight of the lowercase stem.
        # Taper the gain at Black to leave the tighter bowls open.
        v *= (0.966, 0.966, 0.956, 0.904)[i]
        h *= (0.96, 0.96, 0.954, 0.886)[i]
    optical = {6: 1, 14: 0, 72: -1}[opsz]
    optical_change = (9 if optical > 0 else 6) * optical
    optical_change *= clamp(0.47, v / 64, 1) if optical < 0 else clamp(0.56, (184 - v) / 55, 1)
    # Script sizes open up horizontally, with capped ink gain at Black.
    gain = (0, 12, 19)[level] * clamp(0.38, (182 - v) / 76, 1)
    nominal = v + optical_change + gain
    delta = lighter * grade / 100 if grade < 0 else heavier * grade / 150
    v = nominal + delta
    h += (0.86 if optical >= 0 else 1.10) * optical_change + 0.79 * gain + 0.82 * delta
    xh = (514, 524, 540, 547)[i] if not style.startswith("math-") else mix(524, 540, wide)
    if style == "monospace":
        xh += 7
    cap = 722 if narrow else 729
    xh += {6: 15, 14: 0, 72: -6}[opsz] + (0, 12, 20)[level]
    if style == "smallcaps":
        cap = xh + 1
    desc = -218 + 7 * narrow + 4 * optical + 2 * level
    dark = clamp(0, (v - 24) / (126 if narrow else 153), 1)
    over = (15, 15, 11, 10)[i] if not style.startswith('math-bold') else 11
    return i, v, h, xh, cap, desc, dark, over, wide, optical, delta


def box(ch, style, master, level=0, variant="", italic=False):
    key = SHARED.get(ch, ch)
    i, v, h, xh, cap, desc, dark, over, bold, optical, delta = colour(master, style, level)
    weight, wdth, grade, opsz = master
    narrow = wdth == 62.5
    mono = style == "monospace"
    small = style == "smallcaps"
    upper = key.isupper() or key in "∇"
    if upper and not small:
        v *= 1.10 - 0.048 * dark
        h *= 1.125 - 0.077 * dark
        over += 3
    if mono:
        w = MONO_CELL[weight] if narrow else 680
        envelope = w - (35 if narrow else 42)
        ratio = (MONO[key] - 350) / 285
        scale = mix(0.70, 0.83, i / 3) if narrow else 1
        body = MONO[key] * scale + (0, 0, 22, 40)[i] * (1 - ratio)
        body += (6 * optical + delta * 0.57) * (1 - 0.7 * ratio)
        # At Black these tightly packed forms reach their stroke limits.
        # Grade still needs a little room at the sides of each interior.
        if grade > 0 and weight == 900 and (key in 'Mωϒ' or (level and key in 'ΛX')):
            body += 3
        body = min(body, envelope)
        if key in 'AKMNPRWXΔΛ∇Ψϐϒ':
            # Where the joins already limit stroke weight, let the two
            # index cuts use more of the cell. At Black the horizontal
            # strokes of P, R and Greek rho reach the same limit in both
            # sizes. Give the bowls room to grow, as for the vertex of M
            # and the waist of ϐ. Keep each bearing at least 13 units.
            body += (0, 0.4, 0.75)[level] * min(15, w - body - 26)
        a = b = (w - body) / 2
    else:
        adv, left, right, heavy, hl, hr = SPACING[key]
        if variant == 'serif':
            adv, left, right, heavy, hl, hr = 360, 33, 33, 413, 32, 32
        if variant == 'tail':
            adv, left, right, heavy, hl, hr = 297, 66, 26, 352, 62, 27
        if 'prop' in variant:
            # Different fitting on both open and closed figures.
            cut = (9, 125, 24, 12, 0, 13, 5, 20, 7, 5)[int(key)]
            adv -= cut
            heavy -= round(0.8 * cut)
            if key == '1':
                left, right, hl, hr = 46, 58, 37, 47
            else:
                left -= 0.5 * cut
                right -= 0.5 * cut
                hl -= 0.4 * cut
                hr -= 0.4 * cut
        a, b = mix(left, hl, bold), mix(right, hr, bold)
        w = mix(adv, heavy, bold)
        if not style.startswith('math-'):
            if i == 0:
                w -= min(0.055 * w, 32)
                a += 4
                b += 4
            if i == 3:
                w += (51 if key in 'mMWwЖжЩщШшЮю' else 38) if w > 375 else 28
                a += 1
                b += 1
        else:
            # Give bold-italic enough room for both shoulders of m. The
            # weight movement stays inside that frame for all maths glyphs.
            if 'bold' in style:
                w, a, b = heavy + (-2, 14, 34, 61)[i], hl + 3, hr + 3
            else:
                w, a, b = adv + (-6, 17, 45, 73)[i], left + 4, right + 4
        if narrow:
            w *= 0.82
            a, b = a * 0.77, b * 0.77
        if small:
            w = w * 0.785 + 15
            a, b = a * 0.82 + 4, b * 0.82 + 4
        # Grade and the small-size adjustments must be independent. Do not
        # use v or dark when computing w, even when imposing a minimum gap.
        width_scale = {6: 1.033, 14: 1, 72: 0.982}[opsz] + (0, 0.035, 0.057)[level]
        tracking = {6: 11, 14: 0, 72: -6}[opsz] + (0, 12, 21)[level]
        w = w * width_scale + 2 * tracking
        a = a * width_scale + tracking
        b = b * width_scale + tracking
        if key.isdigit() and 'prop' not in variant:
            # Equivalent to the above arithmetic for 0. Keep tabular
            # advances even for figures that have very different sidebearings.
            assert adv == heavy
        a = max(min(9, a), a - delta * (0.37 if a > 32 else 0.20))
        b = max(min(9, b), b - delta * (0.37 if b > 32 else 0.20))
    return Box(
        round(w), a, round(w) - b, v, h, xh, cap, desc, over, dark, mono, italic, small, variant,
        condensed=narrow,
    )
