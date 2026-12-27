"""Short production names for the post table, independent of drawing keys.

Keep the descriptive names of the source glyphs, including 0.700's Greek
hands. A post mapping changes no glyph ID or layout reference. The same
mapping connects a production UFO edit to its original drawing.
"""

import re

import greekstyles

GREEK_TAGS = {spec['style']: tag for tag, spec in greekstyles.FEATURES.items()}
GREEK_SUFFIX = re.compile(r'\.(?:anodyne\.grk|greek)\.([a-z-]+)(?=\.|$)')
VALID = re.compile(r'[A-Za-z][A-Za-z0-9._]{0,30}')


def production_name(name):
    """Use the actual feature tag for each Greek letter and its fitted marks."""
    if '.anodyne.grk.' in name or '.greek.' in name:
        suffix = GREEK_SUFFIX.search(name)
        if suffix and suffix[1] in GREEK_TAGS:
            return name[: suffix.start()] + '.' + GREEK_TAGS[suffix[1]] + name[suffix.end() :]
    if name.startswith('mark.'):
        return name.replace('.narrow', '.nar')
    if name in ('_con', '_con.sc'):
        return name.replace('_con', 'uniA76F')
    if name.startswith('_Comp_'):
        return name[1:]
    if name == 'kavykawithkavykaaboveinvertedlow':
        return 'uni2E46'
    if 'italicDoubleStruckdotless' in name:
        return name.replace('italicDoubleStruckdotless', 'italicDoubleStruck.dtls')
    if len(name) > 31:
        return name.replace('.anodyne.', '.')
    return name


def drawing_names(order):
    """Return production → drawing keys, refusing invalid or ambiguous names."""
    names = {}
    for key in order:
        name = production_name(key)
        if name not in ('.null', '.notdef') and not VALID.fullmatch(name):
            raise ValueError(f'Invalid PostScript glyph name {name!r} for {key}')
        if name in names:
            raise ValueError(f'PostScript name {name} shared by {names[name]} and {key}')
        names[name] = key
    return names


def install(font):
    """Write format 2 names from scratch so no unused source strings remain."""
    names = drawing_names(font.getGlyphOrder())
    post = font['post']
    post.formatType = 2.0
    post.extraNames = []
    post.mapping = {key: name for name, key in names.items() if name != key}
