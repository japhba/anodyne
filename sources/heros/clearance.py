"""Additional kerning for adjoining outlines of different inclinations.

A plain-text run can include an upright bracket, an italic variable and
a script capital. Without a maths layout engine their advances need to
work without MATH italic correction. Test the actual profiles at each
height, including the returns of j and q below the baseline.
"""

from collections import defaultdict

import numpy as np
import unicodedata2 as ud
from alphabet import PEN_STYLES, SLANT
from kerning import BACK, BIN, HEIGHT, LOW, PEN_FENCES, pair_value
from punctuation import TABULAR

ALPHABETS = {
    'text',
    'smallcaps',
    'extended',
    'historical',
    'phonetics',
    'additional',
    'slavonic',
    'historicalgreek',
    'punctuation',
    'special',
    'fraktur',
    'bold-fraktur',
    'math-italic',
    'math-bold',
    'math-bolditalic',
    'math-upright',
    'double-struck',
    'double-struck-italic',
    'monospace',
} | set(PEN_STYLES)
SYMBOLS = (
    ''.join(PEN_FENCES) + '∣∥⟨,./\\¿?¡%&∗#@*~^$–—-’”»›‘“«‹‚„⁇⁈⁉≈∑∪∩∈∉⊂⊆∧∨≡∝≃↦∏∐⋂⋃⋀⋁∋∌⊃⊇∼≅↔←→⇒⇔∫∮'
)
# In unformatted text the following glyphs do not get TeX's inter-atom
# glue or italic correction. Keep neighbouring letters out of their ink,
# including cases such as a script capital next to a fraction or arrow.
SIGNS = {
    'relations',
    'pictorial',
    'supplements',
    'technical',
    'arrows',
    'delimiters',
    'integrals',
    'largeops',
    'stretch',
    'fraction',
    'modsigns',
}
Y = (HEIGHT + LOW) * BIN
ZONES = [0, round(24 / BIN) - LOW, round(576 / BIN) - LOW]
# The two signs with dedicated kerning against letters keep their own
# profiles. They share the fixed cell when paired with tabular forms.
COLUMN_FAMILIES = {'figures', 'tabular', *set(SYMBOLS).intersection(TABULAR)}
PEN_RIGHT = ''.join(PEN_FENCES)
PEN_LEFT = '=≠<≤≥±∓×,;'
FENCES = '()[]{}⟨⟩⌈⌉⌊⌋⟦⟧‖|'
ROOTS = '√∛∜'
PUNCTUATION = '’”»›‘“«‹‚„⁇⁈⁉!¡?¿;:.,'


def families(plan):
    """Classify full-size letters, superiors and characters with a fixed cell."""
    out = {}
    encoded = set(plan.cmap.values())
    for n in sorted(plan.plan.keys() | plan.composites.keys()):
        comp = plan.composites.get(n)
        spec = plan.plan[comp.base if comp else n]
        if spec.display:
            continue
        if spec.style == 'mark' and spec.variant.startswith('space'):
            out[n] = ('accent', spec.sloped(plan.italic))
            continue
        if spec.style in SIGNS:
            # Exclude combining marks, extenders and fixed display sizes.
            # Their overlap is deliberate. Optical indices are drawn to
            # different proportions and get independent side profiles.
            stem = n.removesuffix('.ssty1').removesuffix('.ssty2')
            if (stem in encoded or spec.mirror) and n not in plan.extra_marks:
                out[n] = ('operator', False)
            continue
        if spec.style not in ALPHABETS:
            continue
        if (
            spec.level
            and not n.endswith(('.ssty1', '.ssty2'))
            and spec.position not in ('sups', 'subs', 'ord')
        ):
            continue
        if spec.style in PEN_STYLES:
            family = 'chancery' if spec.style == 'chancery' else 'script'
        elif spec.style == 'monospace':
            family = 'mono'
        elif spec.position:
            family = 'reduced'
        elif spec.tabular_figure:
            family = 'figures'
        elif spec.style == 'punctuation' and spec.char in TABULAR:
            family = 'tabular'
        else:
            family = 'letters'
        incline = spec.sloped(plan.italic) or spec.style == 'double-struck-italic'
        out[n] = (family, incline)
    for c in SYMBOLS:
        if n := plan.cmap_name(c):
            out[n] = (c, False)
    return out


def adjacent(edge, strips=1):
    """Include neighbouring strips above and below each measured height."""
    out = edge.copy()
    for i in range(1, strips + 1):
        out[:, i:] = np.minimum(out[:, i:], edge[:, :-i])
        out[:, :-i] = np.minimum(out[:, :-i], edge[:, i:])
    return out


def partition(profiles, kinds, mixed):
    """Classify by the envelope, then fit each side at each master."""

    def bearing(n, side):
        edge = profiles[n][side]
        if mixed:
            # At Thin a bracket shelf may just miss the arm of ¥ or
            # the dot of j, then run into it on the way to Regular.
            # Cover the open side, including optical sizes grouped
            # with other operators. Low quotes can catch the foot.
            stem = n.removesuffix('.ssty1').removesuffix('.ssty2')
            if kinds.get(stem, kinds[n])[0] in (']⌉⌋}⟧', '[⌈⌊{⟦')[side]:
                return adjacent(edge, 2)
            # A leftward return, as in 𝑗, can rise past the bottom
            # of the preceding bracket between caption and text sizes.
            # Protect only the part that projects below the baseline.
            if side == 0 and kinds[n][1] and edge[:, Y < -57].min() < 0:
                edge = edge.copy()
                edge[:, Y < -57] = adjacent(edge[:, Y < -57], 2)
        return edge

    sides = (defaultdict(list), defaultdict(list))
    for n, (family, incline) in sorted(kinds.items()):
        hand = family in ('script', 'chancery')
        symbol = len(family) == 1
        index = n.endswith(('.ssty1', '.ssty2'))
        if not mixed and (symbol or hand or family in ('operator', 'accent')):
            continue
        for i, groups in enumerate(sides):
            edge = profiles[n][i].min(axis=0)
            if symbol:
                key = ()
            elif mixed:
                # The upper and lower bearings are independent. Distinguish
                # e.g. an upright with a descender from one ending at zero.
                bottom = int(edge[Y < 160].min())
                top = int(edge[Y >= 160].min())
                step = 36 if hand else 26 if family == 'operator' else 29
                key = (
                    max(-7, min(3, (bottom + 10) // step)),
                    max(-7, min(3, (top + 10) // step)),
                    edge[Y < -52].min() < 1000,
                    edge[Y > 587].min() < 1000,
                )
            else:
                # Classify two obliques along their common writing angle.
                # A higher ascender by itself does not shorten that gap.
                shift = (Y - 236) * SLANT if incline else 0
                measured = edge + (shift if i else -shift)
                bands = np.minimum.reduceat(measured, ZONES)
                flag = edge[Y < -52 if i else Y > 586].min() < 1000
                key = (*np.searchsorted([-54, -19, 0, 9, 32, 72, 360], bands), flag)
            groups[family, incline, key, index].append(n)
    return [
        [
            (key[0], key[1], tuple(names), np.minimum.reduce([bearing(n, i) for n in names]))
            for key, names in side.items()
        ]
        for i, side in enumerate(sides)
    ]


def allowed(a, ia, b, ib, mixed):
    hands = ('script', 'chancery')
    if a in COLUMN_FAMILIES and b in COLUMN_FAMILIES:
        return False
    if a == b and a in (*hands, 'mono'):
        return False
    sign_a = len(a) == 1 or a in ('operator', 'accent')
    sign_b = len(b) == 1 or b in ('operator', 'accent')
    if sign_a and sign_b:
        # A sloping high quote can cross a straight bracket in Italic.
        # Leave consecutive rules, in particular en and em dashes, alone.
        return mixed and ((a in FENCES and b in PUNCTUATION) or (a in PUNCTUATION and b in FENCES))
    # The pen has an authored fit within each hand and against its fences.
    if (a in hands and b in PEN_RIGHT) or (b in hands and a in PEN_LEFT):
        return False
    boundary = ia != ib or sign_a or sign_b or a in hands or b in hands
    return boundary == mixed


def pairs(profiles, kinds, positions, mixed):
    left, right = partition(profiles, kinds, mixed)
    out = {}
    if not left:
        return out
    limits = np.stack([r[-1] for r in left])
    for a, ia, names, edge in right:
        if mixed and a in ('script', 'chancery'):
            # A high diagonal exit can graze an upright letter in an
            # adjacent strip even with room at each matching height.
            edge = adjacent(edge)
        gaps = (limits + edge).min(axis=2)
        clearance = 34 if a in FENCES + PUNCTUATION else (15 if mixed else 7)
        for j in np.flatnonzero(gaps.min(axis=1) < clearance):
            b, ib, next_names, _ = left[j]
            if not allowed(a, ia, b, ib, mixed):
                continue
            symbols = len(a) == len(b) == 1
            if not symbols and gaps[j].min() >= (15 if mixed else 7):
                continue
            amount = np.maximum(0, (34 if symbols else 18 if mixed else 12) - gaps[j])
            if mixed and a == b == 'letters':
                # Interlocking descenders like 𝔔𝚥 need room for the tip
                # of the lower turn at a slightly different height.
                below = (limits[j] + edge)[:, Y < -57].min(axis=1)
                amount = np.maximum(amount, 34 - below)
            values = 4 * ((amount + 3) // 4)
            out[names, next_names] = pair_value(positions, values[BACK])
    return out


def sign_adjustments(plan, profiles, kinds, positions):
    """Fit individual printed signs, including spacing accents and high quotes.

    A slanted quote can reach deep into a following backslash. Retain the
    unmodified fit for continuous rules, fractions and pairs of ordinary
    operators. Allow space after a literal root in a run such as √[x].
    Its projecting cap still joins the rule in a MATH construction.
    """
    printed = {}
    levels = defaultdict(int)
    text = set()
    for u, n in sorted(plan.cmap.items()):
        if n not in kinds or n not in profiles:
            continue
        c = chr(u)
        kind = kinds[n][0]
        if len(kind) != 1 and kind not in ('operator', 'accent'):
            continue
        if ud.category(c).startswith('M') or c in '⁄⅟':
            continue
        ordinary = (
            len(kind) == 1
            or kind == 'accent'
            or c in ROOTS
            or plan.plan[n].style in ('modsigns', 'supplements')
        )
        # Some signs change under ssty, others retain their main-line
        # form. Test only pairs seen together at the same optical size.
        for level in range(3):
            index = n + f'.ssty{level}'
            name = index if level and index in plan.plan else n
            if name not in kinds or name not in profiles:
                continue
            family = kinds[name][0]
            if len(family) != 1 and family not in ('operator', 'accent'):
                continue
            printed[name] = c
            levels[name] |= 1 << level
            if ordinary:
                text.add(name)
    if not text:
        return {}
    # Reject pairs with enough space between their bounding boxes.
    # The profiles already include the most crowded of the three grades.
    names = sorted(printed)
    left = np.stack([profiles[n][0] for n in names])
    minimum = left.min(axis=(1, 2))
    pairs = {}
    for first in names:
        edge = profiles[first][1]
        if printed[first] in ROOTS:
            edge = adjacent(edge, 2)
        candidates = np.flatnonzero(minimum + edge.min() < 6)
        gaps = (left[candidates] + edge).min(axis=2)
        for j in np.flatnonzero(gaps.min(axis=1) < 6):
            second = names[candidates[j]]
            if not (levels[first] & levels[second]):
                continue
            if first not in text and second not in text:
                continue
            if allowed(*kinds[first], *kinds[second], True):
                continue
            a, b = printed[first], printed[second]
            if b in ROOTS or (a in ROOTS and b not in FENCES):
                continue
            if a in TABULAR and b in TABULAR:
                continue
            if (a in '–—⸺⸻' and b in '–—⸺⸻') or (a == b and a in '‗‾⎯⸏⸐⸑⹏'):
                continue
            amount = 4 * ((np.maximum(0, 22 - gaps[j]) + 3) // 4)
            pairs[first, second] = pair_value(positions, amount[BACK])
    return pairs
