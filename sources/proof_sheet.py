"""Shape specimens with HarfBuzz and draw the actual glyphs, including labels."""

from __future__ import annotations

import csv
import gzip
import hashlib
from html import escape
import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
import uharfbuzz as hb


PAPER = '#fafaf6'
INK = '#142b30'
MUTED = '#4e676c'
FAINT = '#c6d1cf'
COLOR = '#154fd1'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


class Font:
    def __init__(self, path):
        self.path = Path(path)
        data = (
            gzip.decompress(self.path.read_bytes())
            if self.path.suffix == '.gz'
            else hb.Blob.from_file_path(str(self.path))
        )
        self.face = hb.Face(data)
        self.font = hb.Font(self.face)
        self.font.scale = (1000, 1000)
        self.version = self.face.get_name(5).removeprefix('Version ')

    def shape(
        self,
        string,
        weight=400,
        width=100,
        grade=0,
        optical=14,
        features=None,
        lang=None,
        direction=None,
        normalized=None,
    ):
        if normalized is None:
            self.font.set_variations(dict(wght=weight, wdth=width, GRAD=grade, opsz=optical))
        else:
            self.font.set_var_coords_normalized(normalized)
        buf = hb.Buffer()
        buf.add_str(string)
        buf.guess_segment_properties()
        if lang:
            buf.language = lang
        if direction:
            buf.direction = direction
        hb.shape(self.font, buf, features or {})
        if any(not g.codepoint for g in buf.glyph_infos):
            raise ValueError(f'{self.path.name} is missing a character in {string!r}')
        return list(zip(buf.glyph_infos, buf.glyph_positions))


def load_faces(fonts):
    return {
        k: Font(next((Path(fonts) / 'variable').glob('Anodyne' + suffix + '[[]*.ttf')))
        for k, suffix in (('r', ''), ('i', '-Italic'))
    }


def encodings(catalog=None):
    """Use the release map, including alphabet gaps filled by Letterlike Symbols."""
    result = {}
    path = catalog or Path(__file__).resolve().parents[1] / 'review/Roman.tsv'
    with path.open(encoding='utf-8') as file:
        for row in csv.DictReader(file, delimiter='\t', quoting=csv.QUOTE_NONE):
            if row['Unicode'] and row['character']:
                code = int(row['Unicode'].split()[0][2:], 16)
                result.setdefault(row['hand'], {})[row['character']] = chr(code)
    return result


def number(x):
    return str(int(x)) if x == int(x) else f'{x:.4f}'.rstrip('0').rstrip('.')


class Sheet:
    """Self-contained, selectable-size SVG proof with an optional PNG companion."""

    def __init__(self, faces, width, height, title, description='', dark=False):
        self.faces = faces
        versions = {f.version for f in faces.values()}
        if len(versions) != 1:
            raise ValueError(f'Inconsistent input versions {versions}')
        self.version = versions.pop()
        self.width = width
        self.height = height
        self.ink, self.muted, self.faint, self.paper, self.blue = (
            ('#fafaf6', '#b9cbcf', '#446066', '#10262b', '#92b8ff')
            if dark
            else (INK, MUTED, FAINT, PAPER, COLOR)
        )
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img">',
            f'<title>{escape(title)}</title>',
            f'<desc>{escape(description)}</desc>',
        ]
        self.panel(0, 0, width, height, self.paper)

    def panel(self, x, y, w, h, color):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def rule(self, y, x=64, end=None, color=None, width=1):
        self.panel(x, y, (end or self.width - 64) - x, width, color or self.faint)

    def text(
        self, t, x, y, size, weight=400, face='r', color=None, limit=None,
        align='left', require=None, **options
    ):
        """Position by advance and check ink, including overhangs, against the page."""
        f = self.faces[face]
        run = f.shape(t, weight=weight, **options)
        width = sum(p.x_advance for _, p in run)
        factor = min(size / 1000, limit / max(1, width)) if limit else size / 1000
        if align == 'right':
            x -= width * factor
        if align == 'center':
            x -= width * factor / 2
        self.parts.append(f'<g fill="{color or self.ink}" aria-label="{escape(t)}" '
                          f'transform="translate({x:.4f} {y:.4f}) scale({factor:.8f} {-factor:.8f})">')
        pos = 0
        for g, p in run:
            if require:
                name = f.font.glyph_to_string(g.codepoint)
                if require not in name:
                    raise ValueError(f'Expected {require!r} in {t!r}, got {name}')
            px, py = pos + p.x_offset, p.y_offset
            pos += p.x_advance
            ext = f.font.get_glyph_extents(g.codepoint)
            if ext and ext.width:
                l = x + factor * (px + ext.x_bearing)
                u = y - factor * (py + ext.y_bearing)
                r, b = l + factor * ext.width, u - factor * ext.height
                if min(l, self.width - r, u, self.height - b) < 0:
                    raise ValueError(f'Drawing outside sheet in {t!r} at {l, u, r, b}')
            pen = SVGPathPen(None, ntos=number)
            f.font.draw_glyph_with_pen(g.codepoint, pen)
            if path := pen.getCommands():
                self.parts.append(f'<path transform="translate({px} {py})" d="{path}"/>')
        self.parts.append('</g>')
        return x + width * factor

    def svg(self):
        return ('\n'.join([*self.parts, '</svg>']) + '\n').encode('utf-8')

    def write(self, out, stem, **details):
        import cairosvg

        out = Path(out)
        out.mkdir(exist_ok=True, parents=True)
        svg, png = out / (stem + '.svg'), out / (stem + '.png')
        svg.write_bytes(self.svg())
        cairosvg.svg2png(bytestring=self.svg(), write_to=str(png))
        info = {
            'version': self.version,
            'font_sha256': {f.path.name: sha(f.path) for f in self.faces.values()},
            'all_glyphs_drawn_from_font': True,
            'missing_glyphs': False,
            'outputs': {f.name: sha(f) for f in (svg, png)},
            **details,
        }
        (out / (stem + '.json')).write_text(json.dumps(info, indent=2, sort_keys=True) + '\n')
        return info
