"""Names and features for the integral family and its two summation signs.

EXISTING and EXTRA map the ordinary glyph names to the ss02 drawings.
All parts of an assembly use straight stems. Both features can point to
the same parts without any change to the MATH connector records.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Sign:
    char: str
    rtl: bool = False
    display: bool = False
    upright: bool = False
    level: int = 0
    part: str = ''

    @property
    def count(self):
        return {'∬': 2, '∯': 2, '∭': 3, '∰': 3, '⨌': 4}.get(self.char, 1)


def _forms():
    forms = {}
    old = {}
    extra = {}

    def add(name, spec, *, alternate=True, new=False):
        forms[name] = spec
        if alternate:
            target = name + '.anodyne.upright'
            forms[target] = replace(spec, upright=True)
            (extra if new else old)[name] = target

    for c in '∫∬∭∮∯∰∱∲∳⨊⨋⨌⨍⨎⨏⨐⨑⨒⨓⨔⨕⨖⨗⨘⨙⨚⨛⨜':
        base = f'uni{ord(c):04X}'
        for rtl, suffix in ((False, ''), (True, '.rtlm')):
            name = ('integral' if c == '∫' else base) + suffix
            # Five characters have "circulation function" or
            # "integration" in their Unicode names.
            new = c in '⨐⨑⨒⨓⨔'
            add(name, Sign(c, rtl), alternate=c != '⨊', new=new)
            add(
                base + suffix + '.s01',
                Sign(c, rtl, display=True),
                alternate=c != '⨊',
                new=new or rtl,
            )
            if c in '∫∬∭⨌':
                for part, single in zip('bxt', ('uni2321', 'uni23AE', 'uni2320')):
                    piece = single + suffix if c == '∫' else name + '.' + part
                    add(piece, Sign(c, rtl, part=part), alternate=c == '∫')
    for level in (1, 2):
        add(f'integral.ssty{level}', Sign('∫', level=level), new=True)
    return forms, old, extra


_FORMS, EXISTING, EXTRA = _forms()
UPRIGHT = {**EXISTING, **EXTRA}
NAMES = set(_FORMS)


def correction(name, master):
    """Rightward displacement for scripts on a sloping integral."""
    from integrals_forms import Form

    return Form(_FORMS[name], master).correction()


def draw(name, master):
    from integrals_forms import Form

    return Form(_FORMS[name], master).draw(name)
