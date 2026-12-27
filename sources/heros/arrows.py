"""Names of the extensible arrows, their marks, and the remaining arrow signs."""

MARKS = '\u034d\u034e\u0350\u0354\u0355\u0356\u0362\u1ab3\u1dfe\u1dff'
MARKS += '\u20d0\u20d1\u20d4\u20d5\u20d6\u20d7\u20e1\u20ea\u20ec\u20ed\u20ee\u20ef'
MODIFIERS = '˂˃˄˅˯˰˱˲˿ꜛꜜ'
STANDALONE = '➛⬀⬁⬂⬃⬄⬎⬏⬐⬑⬰⬱⬲⬳⬴⬵⬶⬷⬸⬹⬺⬻⬼⬽⬾⬿⭀⭁⭂⭃⭄⭅⭆⭇⭈⭉⭊⭋⭌￩￪￫￬'
_CORE = dict(
    zip(
        '←↑→↓↕⇑⇓⇕',
        (
            'arrowleft',
            'arrowup',
            'arrowright',
            'arrowdown',
            'arrowupdn',
            'arrowdblup',
            'arrowdbldown',
            'uni21D5',
        ),
    )
)
CHARS = MARKS + MODIFIERS + ''.join(_CORE) + STANDALONE


def _forms():
    forms = {_CORE.get(c, f'uni{ord(c):04X}'): (c, '') for c in CHARS}
    for c in '\u20d0\u20d1\u20d6\u20d7\u20ec\u20ed\u20ee\u20ef':
        for size in range(1 if c == '\u20d7' else 0, 6):
            forms[f'uni{ord(c):04X}.s0{size}'] = (c, f's0{size}')
    for c in '←↑→↓\u20d7':
        for k in ('ssty1', 'ssty2'):
            forms[_CORE.get(c, 'uni20D7') + '.' + k] = (c, k)
    for c, name in (
        ('←', 'arrowleft.l'),
        ('→', 'arrowright.r'),
        ('←', 'arrowleft.x'),
        ('↑', 'arrowup.x'),
        ('⇑', 'arrowdblup.x'),
        ('\u20d6', 'uni20D6.x'),
        ('\u20ee', 'uni20EE.x'),
    ):
        forms[name] = (c, name.rsplit('.', 1)[1])
    return forms


_FORMS = _forms()
NAMES = set(_FORMS)
MARK_NAMES = {n for n, (c, _) in _FORMS.items() if c in MARKS}
ZERO_WIDTH_NAMES = {n for n in MARK_NAMES if '.' not in n or '.ssty' in n}
PART_NAMES = MARK_NAMES - ZERO_WIDTH_NAMES


def draw(name, master):
    c, variant = _FORMS[name]
    if c in MARKS or c in MODIFIERS:
        from arrows_marks import draw_mark

        return draw_mark(name, c, variant, master)
    if c in _CORE:
        from arrows_assembly import draw_piece

        return draw_piece(name, c, variant, master)
    from arrows_signs import draw_sign

    return draw_sign(name, c, master)
