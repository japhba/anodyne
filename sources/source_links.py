"""Locate the drawing statements behind a glyph for the review.

Record the outline path at the default master. Each link points to a
starting line in the code. A single glyph can use several modules.
More specific statements (those shared by fewer drawings) come first.
"""

from __future__ import annotations

import ast
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

import alphabet
import blackletter
import controls
import devanagari
import placement
from lattice import GRID

HEROS = Path(__file__).resolve().parent / 'heros'
# These modules handle the whole family. A path or curve helper does not
# identify where a particular glyph was constructed.
COMMON = {'drawing', 'geom', 'lattice', 'variation', 'proportions'}


@lru_cache(maxsize=None)
def statements(file):
    """Select statement starts, omitting failed tests in if/elif chains."""
    path = Path(file)
    if path.parent != HEROS or path.stem in COMMON:
        return {}
    tree = ast.parse(path.read_text(encoding='utf-8'), filename=file)
    return {
        node.lineno: (path.stem, node.lineno)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr, ast.Return))
    }


def executed(action, *args):
    """Return unique statements in drawing functions, ignoring module imports."""
    found = set()

    def calls(frame, event, arg):
        # Skip import-time construction and unrelated helpers, including
        # classes initialized on the first lazy import of a drawing module.
        code = frame.f_code
        if frame.f_back.f_code != executed.__code__ and frame.f_back.f_trace is None:
            return None
        if code.co_name == '<module>' or not (lines := statements(code.co_filename)):
            return None

        def local(frame, event, arg):
            if event == 'line' and (site := lines.get(frame.f_lineno)):
                found.add(site)
            return local

        return local

    previous = sys.gettrace()
    try:
        sys.settrace(calls)
        value = action(*args)
    finally:
        sys.settrace(previous)
    return value, found


@lru_cache(maxsize=1)
def blackletter_sites():
    """Fraktur stores its two compatible drawings together as module data."""
    path = HEROS / 'blackletter.py'
    positions = {}
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if not (
            isinstance(node, ast.Subscript)
            and isinstance(node.ctx, ast.Store)
            and isinstance(node.value, ast.Name)
            and node.value.id == 'LETTERS'
        ):
            continue
        if isinstance(node.slice, ast.Constant):
            chars = [node.slice.value]
        elif isinstance(node.slice, ast.Name) and node.slice.id == 'dotted':
            chars = 'ij'
        else:
            continue
        for char in chars:
            positions[blackletter.LETTERS[char]] = ('blackletter', node.lineno)
    # Homographs have a single Letter object and lead to the same strokes.
    return {char: positions[letter] for char, letter in blackletter.LETTERS.items()}


def definition(function):
    return function.__module__, function.__code__.co_firstlineno


def native_sites():
    """Capture the per-glyph changes while fitting the native quadratics."""
    with TTFont(devanagari.SOURCE, lazy=True) as source:
        drawings = devanagari.drawings(source)
        while True:
            result, sites = executed(next, drawings, None)
            if result is None:
                break
            yield result[0], sites


def catalogue(specs, italic):
    """Return source locations for each name in the released glyph order."""
    paths = {}
    if any(s['style'] == 'devanagari' for s, _ in specs.values()):
        paths.update((n, sites) for n, sites in native_sites() if n in specs)
    for name, (spec, composite) in specs.items():
        if composite or name in paths:
            continue
        if spec['style'] == 'spaces':
            paths[name] = {definition(controls.install_spaces)}
        elif spec['style'] in alphabet.FRAKTUR:
            paths[name] = {blackletter_sites()[spec['char']]}
        else:
            _, sites = executed(alphabet.draw, alphabet.Recipe(**spec), GRID[0], italic)
            paths[name] = sites
        if not paths[name]:
            raise ValueError(f'No drawing source for {name}')

    usage = Counter(site for sites in paths.values() for site in sites)

    # Common initialization code can precede a branch by hundreds of
    # lines. Prefer a statement that occurs in as few drawings as possible
    # and keep the original dispatcher only when the shape lives there.
    def priority(site):
        # Break ties in favour of a section (e.g. roundhand_caps) over
        # the parent module where the pen itself is constructed.
        module, _ = site
        return module == 'alphabet', usage[site], '_' not in module, site

    result = {}
    for name, (_, composite) in specs.items():
        sites = paths[composite['base'] if composite else name]
        anchors = {}
        for module, line in sorted(sites, key=priority):
            if module != 'alphabet' or not anchors:
                anchors.setdefault(module, line)
        if not anchors:
            raise ValueError(f'No drawing source for {name}')
        choices = list(anchors.items())[:2]
        if composite:
            choices.append(definition(placement.position))
        result[name] = ' '.join(f'{module}:{line}' for module, line in choices)
    return result
