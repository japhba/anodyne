"""Radicals and the horizontal MATH constructions other than arrows and Arabic.

All measurements here are in design units. Horizontal size records encode
the distance between the outside edges, independent of the width axis.
The zero-advance forms of four line accents remain available to GPOS.
"""

from drawing import mix
from relations_layout import _at

ROOT_HEIGHT = (1080, 1419, 1781, 2143, 2505, 2867)
DELIMITER_WIDTH = (662, 1330, 1997, 2665, 3332, 4000)
ANGLE_WIDTH = (338, 762, 1186, 1751, 2317, 2600)
TILDE_WIDTH = (367, 812, 1259, 1707, 2153, 2600)
LOW_TILDE_WIDTH = (367, 812, 1260, 1706, 2152, 2600)
ZERO_WIDTH_NAMES = {'uni0305', 'uni0332', 'uni0333', 'uni033F'}


def rule(master):
    """Match the inherited MATH radical, overbar and underbar rules.

    Weight and grade are the two varying dimensions of these constants.
    Keep the plateaus at the light and heavy ends of the grade axis.
    """
    wght, _, grade, _ = master
    middle = _at(wght, (43, 71, 99, 117))
    if grade < 0:
        return mix(middle, _at(wght, (43, 57, 89, 107)), grade / -100)
    return mix(middle, _at(wght, (53, 83, 113, 117)), grade / 150)


def _forms():
    roots = {'radical.ssty1', 'radical.ssty2'}
    for suffix in ('', '.rtlm'):
        for base in ('uni221A', 'uni221B', 'uni221C'):
            roots.add(('radical' if base == 'uni221A' else base) + suffix)
            for k in range(1, 6 if base == 'uni221A' else 5):
                roots.add(f'{base}{suffix}.s0{k}')
        roots.update(('uni23B7' + suffix, 'uni221A' + suffix + '.x', 'uni221A' + suffix + '.t'))
    accents = {n + s for n in ZERO_WIDTH_NAMES for s in ('', '.s00')}
    for n in ('uni0302', 'uni030C', 'tildecomb', 'uni0330'):
        accents.update(f'{n}.s0{k}' for k in range(6))
    brackets = set()
    for c in '⎴⎵⏜⏝⏞⏟⏠⏡':
        n = f'uni{ord(c):04X}'
        brackets.add(n)
        brackets.update(f'{n}.s0{k}' for k in range(1, 6))
        parts = 'lxmr' if c in '⏞⏟' else 'lxr'
        brackets.update(n + '.' + s for s in parts)
    return roots, accents, brackets


ROOTS, ACCENTS, BRACKETS = _forms()
NAMES = ROOTS | ACCENTS | BRACKETS


def draw(name, master):
    if name in ROOTS:
        from stretch_roots import radical

        return radical(name, master)
    if name in ACCENTS:
        from stretch_accents import accent

        return accent(name, master)
    if name in BRACKETS:
        from stretch_brackets import bracket

        return bracket(name, master)
    raise KeyError(name)
