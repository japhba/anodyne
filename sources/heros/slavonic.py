"""Spacing and selection for Anodyne's extended Cyrillic and Slavonic.

Upper and lower designs use their own advances and stroke budgets. The local
fit table gives the two text advances and the shapes of the outside edges.
The regular Cyrillic stems and round letters determine the other masters.
"""

from dataclasses import replace
from functools import lru_cache
from math import ceil, radians, tan

from drawing import transform
from geom import Glyph
from proportions import box


# H straight, O round, A diagonal, T projecting crossbar.
REGIONAL = {
    'Ҋ': (794, 629, 'HT'),
    'Ҍ': (672, 590, 'TO'),
    'Ҏ': (651, 585, 'HO'),
    'Ҕ': (656, 560, 'HO'),
    'Ҝ': (701, 569, 'HA'),
    'Ҟ': (719, 603, 'TA'),
    'Ҡ': (724, 618, 'TA'),
    'Ҥ': (859, 721, 'HT'),
    'Ҧ': (1065, 879, 'HO'),
    'Ҩ': (787, 654, 'OO'),
    'Ҵ': (857, 720, 'TT'),
    'Ҹ': (713, 604, 'HH'),
    'Ҽ': (819, 668, 'OO'),
    'Ҿ': (819, 668, 'OO'),
    'Ӄ': (706, 576, 'HO'),
    'Ӆ': (746, 606, 'TT'),
    'Ӈ': (728, 578, 'HH'),
    'Ӊ': (795, 645, 'HT'),
    'Ӌ': (684, 572, 'HH'),
    'Ӎ': (919, 772, 'HT'),
    'Ӡ': (603, 508, 'OO'),
    'Ӷ': (542, 454, 'HT'),
    'Ӻ': (600, 515, 'TT'),
    'Ӽ': (706, 586, 'TT'),
    'Ӿ': (664, 528, 'TT'),
    'Ԓ': (739, 589, 'TT'),
    'Ԟ': (712, 584, 'HA'),
    'Ԡ': (1004, 824, 'TO'),
    'Ԣ': (1077, 891, 'HO'),
    'Ԥ': (785, 636, 'HT'),
    'Ԧ': (755, 633, 'HT'),
    'Ԩ': (836, 685, 'OH'),
    'Ԯ': (740, 594, 'TT'),
}


KOMI = {
    'Ԁ': (625, 552, 'OH'),
    'Ԃ': (899, 845, 'OH'),
    'Ԅ': (898, 779, 'OH'),
    'Ԇ': (633, 551, 'OT'),
    'Ԉ': (999, 854, 'TH'),
    'Ԋ': (1028, 866, 'HH'),
    'Ԍ': (753, 615, 'OO'),
    'Ԏ': (715, 628, 'TH'),
    'Ԑ': (614, 519, 'OO'),
}


LIGATURES = {
    'Ԕ': (966, 806, 'TT'),
    'Ԗ': (851, 797, 'HT'),
    'Ԙ': (951, 892, 'TO'),
    'Ԫ': (1335, 1137, 'TT'),
    'Ԭ': (749, 632, 'TT'),
    'Ꚁ': (715, 614, 'TT'),
    'Ꚇ': (1045, 921, 'HH'),
    'Ꚉ': (892, 753, 'TO'),
}


HISTORICAL = {
    'Ꚃ': (552, 478, 'OO'),
    'Ꚅ': (1178, 959, 'OT'),
    'Ꚋ': (775, 691, 'TH'),
    'Ꚍ': (559, 474, 'TT'),
    'Ꚏ': (772, 663, 'HO'),
    'Ꚑ': (559, 474, 'TT'),
    'Ꚓ': (846, 734, 'TH'),
    'Ꚕ': (693, 565, 'HH'),
    'Ꚗ': (1039, 894, 'HO'),
}


YUS = {
    'Ѧ': (702, 582, 'TT'),
    'Ѩ': (954, 794, 'HT'),
    'Ѫ': (750, 644, 'TT'),
    'Ѭ': (989, 852, 'HT'),
    'Ꙗ': (948, 807, 'HT'),
    'Ꙙ': (699, 562, 'TT'),
    'Ꙛ': (761, 646, 'TT'),
    'Ꙝ': (956, 807, 'HT'),
    'Ꙟ': (686, 571, 'TT'),
}


YER = {
    'Ѣ': (697, 614, 'TO'),
    'Ꙏ': (678, 606, 'OO'),
    'Ꙑ': (946, 799, 'TH'),
    'Ꙓ': (875, 774, 'HO'),
    'ᲆ': (638, 638, 'TO'),
    'ᲇ': (613, 613, 'TO'),
}


EARLY = {
    'Ѥ': (915, 737, 'HO'),
    'Ѱ': (707, 621, 'HH'),
    'Ѹ': (1234, 1019, 'OT'),
    'Ҁ': (644, 511, 'OO'),
    'Ꙇ': (391, 262, 'OT'),
    'Ꙉ': (717, 603, 'HH'),
    'Ꙕ': (1007, 812, 'OH'),
    'Ꙡ': (744, 619, 'TH'),
    'Ꙣ': (931, 786, 'TT'),
    'Ꙥ': (878, 752, 'TT'),
    'Ꙧ': (1082, 915, 'HT'),
    'ᲁ': (598, 598, 'TT'),
    'ᲂ': (440, 440, 'OO'),
    'ᲃ': (632, 632, 'OO'),
    'ᲄ': (456, 456, 'TT'),
    'ᲅ': (875, 875, 'HH'),
}


OMEGA = {
    'Ѡ': (933, 785, 'TT'),
    'Ѿ': (933, 785, 'TT'),
    'Ѽ': (1019, 854, 'OO'),
    'Ꙍ': (1019, 854, 'OO'),
}


CURVED = {
    'Ѯ': (612, 529, 'OO'),
    'ᲀ': (584, 584, 'OO'),
    'ᲈ': (592, 592, 'OO'),
    'Ꙁ': (578, 493, 'TO'),
    'Ꙃ': (578, 493, 'TO'),
    'Ꙅ': (568, 489, 'OO'),
    'Ꙋ': (775, 506, 'OO'),
}


METRICS = {
    **CURVED,
    **OMEGA,
    **EARLY,
    **YER,
    **YUS,
    **HISTORICAL,
    **LIGATURES,
    **KOMI,
    **REGIONAL,
    # Ocular letters, signs and spacing marks.
    'Ѻ': (775, 585, 'OO'),
    'Ꙩ': (778, 568, 'OO'),
    'Ꙫ': (795, 618, 'OO'),
    'Ꙭ': (1298, 1022, 'OO'),
    'ꙮ': (932, 932, 'OO'),
    'Ꚙ': (1324, 998, 'OO'),
    'Ꚛ': (783, 589, 'OO'),
    '҂': (620, 620, 'OO'),
    '꙳': (547, 547, 'HH'),
    '꙾': (520, 520, 'HH'),
    'ꙿ': (417, 417, 'HH'),
}

CHARS = "".join(sorted(set(METRICS).union(c.lower() for c in METRICS)))
SLANT = tan(radians(12))


@lru_cache(maxsize=384)
def _body(upper, master, level, italic, smallcaps):
    def fit(ref):
        return box(
            ref if upper else ref.lower(),
            'smallcaps' if smallcaps else 'text',
            master,
            level,
            italic=italic,
        )

    b = fit('H' if upper else 'Н')
    edges = {'H': b, 'O': fit('O'), 'A': fit('A'), 'T': fit('T' if upper else 'Т')}
    return b, edges


def frame(char, master, level, italic, smallcaps):
    """Match the colour and edge spacing of adjacent Cyrillic letters."""
    w, d, _, size = master
    key = char if char in METRICS else char.upper()
    upper = char == key and not char.islower()
    body, edges = _body(upper, master, level, italic, smallcaps)
    u, s, pair = METRICS[key]
    nominal = u if upper else s
    delta = {100: -min(32, 0.055 * nominal), 400: 0, 705: 52, 900: 94}[w]
    width = (nominal + delta) * (0.82 if d == 62.5 else 1)
    if smallcaps:
        width = width * 0.785 + 15
    scale = {6: 1.033, 14: 1, 72: 0.982}[size] + (0, 0.035, 0.057)[level]
    tracking = {6: 11, 14: 0, 72: -6}[size] + (0, 12, 21)[level]
    advance = round(width * scale + 2 * tracking)
    left, right = (edges[e] for e in pair)
    # Dense letters approach their internal stroke limits in Black. Leave
    # a few units of each sidebearing available for a heavier grade.
    limit = min(3.9, 0.007 * advance) if w == 900 else 0
    gain = limit * max(master[2], 0) / 150
    # Projecting ends in ѠѢ and ѠѠ came within two units in Black.
    # Reserve sidebearings at the densest grade. Move the entire drawing
    # with its left allowance so that the counters and joins stay fixed.
    before = after = 0
    if w >= 705 and level == 0:
        _, dense = _body(upper, (w, d, 150, size), level, italic, smallcaps)
        first, last = (dense[e] for e in pair)
        before = max(0, ceil(9 + limit - first.l))
        after = max(0, ceil(9 + limit - (last.w - last.r)))
    b = replace(
        body,
        w=advance + before + after,
        l=before + left.l - gain,
        r=before + advance - (right.w - right.r) + gain,
    )
    t = b.cap if upper else b.xh
    v = min(b.v, 0.229 * t + 0.194 * b.v)
    h = min(b.h, 0.169 * t + 0.231 * b.h)
    return key, upper, replace(b, cap=t, v=v, h=h), b.cap


def draw(char, master, level=0, italic=False, smallcaps=False):
    """Draw a fresh upright or oblique master, including optional small caps."""
    import slavonic_signs

    form = char.upper() if smallcaps and char.upper() in METRICS else char
    key, upper, b, cap = frame(form, master, level, italic, smallcaps)
    if key in CURVED:
        from slavonic_curved import curved

        cs = curved(key, upper, b, cap)
    elif key in OMEGA:
        from slavonic_omega import omega

        cs = omega(key, b)
    elif key in EARLY:
        from slavonic_early import early

        cs = early(key, upper, b, cap)
    elif key in YER:
        from slavonic_yer import yer

        cs = yer(key, upper, b, cap)
    elif key in YUS:
        from slavonic_yus import yus

        cs = yus(key, upper, b)
    elif key in HISTORICAL:
        from slavonic_historical import historical

        cs = historical(key, upper, b, cap)
    elif key in LIGATURES:
        from slavonic_ligatures import ligature

        cs = ligature(key, upper, b)
    elif key in KOMI:
        from slavonic_komi import komi

        cs = komi(key, upper, b, cap)
    elif key in REGIONAL:
        from slavonic_regional import regional

        cs = regional(key, upper, b, cap)
    else:
        cs = slavonic_signs.symbol(key, upper, b, cap)
    if italic:
        cs = transform(cs, xy=SLANT, x=-SLANT * (192 if smallcaps else 236))
    return Glyph(char, b.w, cs)
