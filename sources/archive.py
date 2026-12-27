#!/usr/bin/env python3
"""Bundle editable font sources together with their tests and demo source."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

import masters
import pipeline

ROOT = Path(__file__).resolve().parents[1]


def create_archive(folder, destination):
    folder, destination = Path(folder).resolve(), Path(destination).resolve()
    pipeline.source_archive(folder, destination)
    # The font-only compatibility API remains in pipeline.py. The canonical
    # source release additionally carries everything needed to verify the
    # rebuilt fonts and regenerate/test the self-hosted demo.
    extras = []
    for name in ('tests', 'assets', 'images', 'review', '.github'):
        extras.extend(p for p in (ROOT / name).rglob('*')
                      if p.is_file() and '__pycache__' not in p.parts)
    extras.extend(ROOT / name for name in ('index.html', 'mathfonts.json', 'package.json', 'package-lock.json'))
    with zipfile.ZipFile(destination, 'a', compression=zipfile.ZIP_DEFLATED) as archive:
        included = set(archive.namelist())
        for path in sorted(extras):
            name = str(path.relative_to(ROOT))
            if name not in included:
                archive.write(path, name)
                included.add(name)
        archive.writestr('VERIFY-SOURCES.txt',
            'Build and verify the included editable sources.\n'
            '  make build MASTERS=masters\n'
            '  make check FONTS=build/dist/fonts\n'
            '  make qa FONTS=build/dist/fonts\n'
            '  make catalog FONTS=build/dist/fonts\n'
            '  make verify-viewer FONTS=build/dist/fonts\n'
            '\nThe source-generator fixture tests skip if the optional pinned src/ cache is absent.\n'
            'All compiled-font regression tests run on the staged distribution.\n'
            '\nTo test the demo, run these commands from the archive root.\n'
            '  make release MASTERS=masters\n'
            '  npm ci\n'
            '  npm run build:tex\n'
            '  npx playwright install chromium\n'
            '  npm run test:browser\n'
            '  npm run test:webfonts\n'
            '  npm run test:math-browser\n'
            '  npm run test:greek-converter\n'
            '  npm run test:greek-browser\n'
            '  npm run test:review\n'
            '  make studies\n'
            '  npm run test:studies\n'
            '  make heros-proof\n'
            '  npm run test:heros\n'
            '  npm run test:heros -- chromium offline\n'
            '  make verify-demo\n'
            '\nFor the second browser engine, run npx playwright install webkit\n'
            'followed by npm run test:webkit and make verify-demo DEMO_BROWSER=webkit.\n'
            'For Firefox use npx playwright install firefox, npm run test:firefox\n'
            'and make verify-demo DEMO_BROWSER=firefox.\n')
    masters.deterministic_zip(destination)


def sha(path):
    with path.open('rb') as binary:
        return hashlib.file_digest(binary, 'sha256').hexdigest()


def matching_reports(fonts):
    """Package only measurements and proofs that identify these binaries."""
    from build import VF

    work = ROOT / 'build'
    hashes = {
        str(path.relative_to(fonts)): sha(path)
        for path in fonts.glob('*/*') if path.suffix in ('.ttf', '.woff2')
    }
    for italic, filename in VF.items():
        style = 'Italic' if italic else 'Roman'
        digest = hashes[f'variable/{filename}']
        for kind in ('masters', 'viewer', 'interpolation', 'pairs'):
            path = work / 'review' / f'{style}-{kind}.json'
            if path.exists() and json.loads(path.read_text()).get('sha256') == digest:
                yield path, f'validation/{path.name}'

    instances = work / 'review/instances.json'
    if instances.exists():
        digest_map = {n: v for n, v in hashes.items() if n.endswith('.ttf')}
        if len(digest_map) == 6 and json.loads(instances.read_text()).get('fonts') == digest_map:
            yield instances, 'validation/instances.json'

    web = work / 'review/web.json'
    if web.exists():
        digest_map = {n: v for n, v in hashes.items() if not n.startswith('static/')}
        if len(digest_map) > 2 and json.loads(web.read_text()).get('fonts') == digest_map:
            yield web, 'validation/web.json'

    controls = [work / 'review' / f'controls-{browser}.json' for browser in ('chromium', 'firefox', 'webkit')]
    if any(p.is_file() for p in controls):
        from verify_demo import inputs
        try:
            snapshot = inputs(ROOT, fonts)
        except FileNotFoundError:
            snapshot = {}
        for path in controls:
            if snapshot and path.is_file() and json.loads(path.read_text()).get('inputs') == snapshot:
                yield path, f'validation/{path.name}'

    interactive = work / 'dist/Anodyne-alphabets.html'
    record = interactive.with_suffix('.json')
    if interactive.is_file() and record.is_file():
        from compare_alphabets import inputs as proof_inputs
        data = json.loads(record.read_text())
        try:
            snapshot = proof_inputs(ROOT, fonts)
        except FileNotFoundError:
            snapshot = {}
        if snapshot and data.get('inputs') == snapshot and data.get('sha256') == sha(interactive):
            yield interactive, f'proofs/{interactive.name}'
            yield record, f'validation/{record.name}'

    # The two printable books also depend on Regular for searchable
    # labels. The inventory is optional and carries all three TSV inputs.
    expected = {('Italic' if it else 'Roman'): hashes['variable/' + name]
                for it, name in VF.items()}
    for key in ('masters', 'glyphs'):
        proof = work / 'dist' / f'Anodyne-{key}.pdf'
        record = proof.with_suffix('.json')
        if not record.is_file() or not proof.is_file():
            continue
        data = json.loads(record.read_text())
        if (data.get('sources') != expected or not data.get('labels')
                or data['labels'] != hashes.get('static/Anodyne-Regular.ttf')
                or data.get('sha256') != sha(proof)):
            continue
        if key == 'glyphs':
            inputs = {n: sha(ROOT / 'review' / n)
                      for n in ('Roman.tsv', 'Italic.tsv', 'Notes.tsv')}
            if data.get('inventory') != inputs:
                continue
            yield proof, f'proofs/{proof.name}'
        else:
            printed = ROOT / 'images' / proof.name
            if not printed.is_file() or sha(printed) != data['sha256']:
                continue
        yield record, f'validation/{record.name}'

    check = work / 'qa.json'
    if check.is_file():
        rows = json.loads(check.read_text())['files']
        measured = {str(Path(*Path(r['file']).parts[-2:])): r.get('sha256') for r in rows}
        if measured == hashes:
            yield check, 'validation/qa.json'

    policy = work / 'fontbakery/summary.json'
    if policy.is_file():
        results = json.loads(policy.read_text())['cohorts']
        files = []
        for cohort, row in results.items():
            path = policy.parent / f'{cohort}.json'
            subset = {Path(n).name: v for n, v in hashes.items()
                      if Path(n).parent.name == cohort}
            if (not subset or row.get('fonts') != subset or not path.is_file()
                    or row.get('report_sha256') != sha(path)):
                break
            files.append(path)
        else:
            for path in [policy, *files]:
                yield path, f'validation/fontbakery/{path.name}'

    report = work / 'proofs/formula-checks.json'
    if report.is_file():
        checks = json.loads(report.read_text())
        files = {str(p.relative_to(work)): p for p in (work / 'proofs').glob('*/proof.pdf')}
        roman = hashes[f'variable/{VF[False]}']
        if checks and all(r.get('source_sha256') == roman and r['pdf'] in files and
                          sha(files[r['pdf']]) == r.get('pdf_sha256') for r in checks):
            yield report, 'validation/proofs/formula-checks.json'
            for r in checks:
                yield files[r['pdf']], r['pdf']


def editing_files():
    """Let the unpacked viewer export a glyph without the large bootstrap UFOs."""
    for name in ('sources', 'tests'):
        for path in sorted((ROOT / name).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                yield path
    for name in ('Makefile', 'requirements.in', 'requirements.lock', 'requirements-qa.lock',
                 'requirements-qa-build.lock', 'package.json', 'package-lock.json'):
        yield ROOT / name
    yield from pipeline.native_sources()


def create_binary_archive(fonts, destination):
    fonts, destination = Path(fonts).resolve(), Path(destination).resolve()
    if len(list(fonts.glob('*/*.ttf'))) != 6:
        raise ValueError('The distribution must contain two variable and four static TTFs')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(fonts.rglob('*')):
            if path.is_file():
                archive.write(path, str(Path('fonts') / path.relative_to(fonts)))
        for name in ('review', 'assets', 'images'):
            for path in sorted((ROOT / name).rglob('*')):
                if path.is_file() and '__pycache__' not in path.parts:
                    archive.write(path, str(path.relative_to(ROOT)))
        for path in (ROOT / 'OFL.txt', ROOT / 'README.md', ROOT / 'index.html', ROOT / 'mathfonts.json'):
            archive.write(path, path.name)
        if (fonts.parent / 'build-info.json').exists():
            archive.write(fonts.parent / 'build-info.json', 'build-info.json')
        for path in sorted((ROOT / 'build/compiled').glob('Anodyne-*.cache.json')):
            archive.write(path, str(Path('build-provenance') / path.name))
        for path in editing_files():
            archive.write(path, str(path.relative_to(ROOT)))
        archive.write(ROOT / 'sources/QA-NOTES.md', 'validation/QA-NOTES.md')
        for path, target in matching_reports(fonts):
            archive.write(path, target)
    masters.deterministic_zip(destination)


def desktop_files(fonts):
    """Choose one matched six-face desktop distribution."""
    from fontTools.ttLib import TTFont
    from build import VERSION, VF

    root = Path(fonts)
    faces = [root / 'variable' / f for f in VF.values()]
    faces.extend(root / 'static' / f'Anodyne-{s}.ttf'
                 for s in ('Regular', 'Italic', 'Bold', 'BoldItalic'))
    for path in faces:
        with TTFont(path, lazy=True) as f:
            if (('fvar' in f) != (path.parent.name == 'variable') or
                    f['name'].getDebugName(5) != f'Version {VERSION}'):
                raise ValueError(f'Expected a matching Anodyne {VERSION} font at {path}')
    return faces


def create_desktop(fonts, destination):
    """Include just the installable family, proofs and instructions."""
    from build import VERSION

    faces = desktop_files(fonts)
    guide = (
        f'Anodyne {VERSION} for text and mathematics\n\n'
        'Install one of the two sets. They share family and style names.\n'
        'Remove any earlier version of Anodyne before updating.\n\n'
        'variable/    Roman and Italic. Install both to vary weight, width,\n'
        '             grade and optical size in supporting applications.\n'
        'static/      Regular, Italic, Bold and Bold Italic. Use all four\n'
        '             with a traditional family menu or with LuaLaTeX.\n\n'
        'Every face includes the mathematical alphabets and OpenType MATH.\n'
        'Start with Anodyne-comparison.png for a before-and-after view.\n'
        'Anodyne-joins.png compares one letter in each hand at two settings.\n'
        'Anodyne-proof.pdf shows the masters on pages 3 and 4, text settings\n'
        'on pages 5 to 15 and the seven alphabets on pages 17 to 23.\n'
        'Anodyne-lowercase.pdf compares a, e and n with TeX Gyre Heros.\n'
        'Anodyne-masters.pdf gives each master a separate A3 sheet. Choose\n'
        'a sample on page 1 or use the blue settings to compare masters.\n'
        'Anodyne-alphabets.pdf puts Latin, Greek and index sizes side by side.\n'
        'Install the four static faces to edit Anodyne-alphabets.svg in Inkscape.\n'
        'With ss10 ordinary Latin and Greek letters take the Fraktur shapes.\n'
        'Anodyne-office.odp is editable in LibreOffice Impress. Use the four\n'
        'static fonts there. In Impress 24.2 on Linux the variable set can\n'
        'select Extra Condensed for text marked Regular.\n\n'
        'Linux with the variable set installed and /etc/fonts/fonts.conf:\n'
        'To use normal widths in Impress for one session, close LibreOffice\n'
        'and run this command from the unpacked desktop folder.\n'
        '  FONTCONFIG_FILE="$PWD/Anodyne-Impress.conf" libreoffice --impress Anodyne-office.odp\n'
        'Use statics for a PDF with four embedded TrueType faces.\n\n'
        'Compile Anodyne-example.tex with LuaLaTeX or XeLaTeX after installing\n'
        'the static faces to see the seven alphabets and their commands.\n'
    )
    destination = Path(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in faces:
            archive.write(path, str(path.relative_to(fonts)))
        archive.write(ROOT / 'OFL.txt', 'OFL.txt')
        for name in ('Anodyne-comparison.png', 'Anodyne-joins.png', 'Anodyne-proof.pdf',
                     'Anodyne-masters.pdf', 'Anodyne-lowercase.pdf', 'Anodyne-office.odp',
                     'Anodyne-alphabets.svg', 'Anodyne-alphabets.pdf'):
            archive.write(ROOT / 'images' / name, name)
        for name in ('Anodyne-example.tex', 'Anodyne-Impress.conf'):
            archive.write(ROOT / 'sources/specimen' / name, name)
        archive.writestr('INSTALL.txt', guide)
    masters.deterministic_zip(destination)


def create_alphabets(fonts, destination):
    """Bundle two round-trip checked projects of final quadratic outlines."""
    from build import VERSION, VF
    import drawings

    destination = Path(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    summary = {}
    guide = (
        f'Anodyne {VERSION} editable alphabet masters\n\n'
        'Open Roman/Anodyne-Roman.designspace or Italic/Anodyne-Italic.designspace\n'
        'in an editor with UFOZ support. Each project contains the base letters\n'
        'of the seven alternate alphabets together with text and math letters,\n'
        'digits and components. These are working selections from the final fonts.\n'
        'The complete generator is in the separate source archive.\n\n'
        'To record edits, put Roman/ and Italic/ under build/drawings/ in a\n'
        'matching source checkout. Keep the original variable fonts in\n'
        'fonts/variable/. From the checkout, run these commands for Roman.\n\n'
        '  make drawing-diff STYLE=Roman\n'
        '  make apply-drawings STYLE=Roman\n'
        '  make build\n'
        '  make check FONTS=build/dist/fonts\n\n'
        'Use STYLE=Italic for the other project. To include every accented\n'
        'form and both levels of indices for a hand, export a separate project\n'
        'as described in review/README.md. Keep the point order and component\n'
        'structure compatible across masters. Match advances between grades.\n'
    )
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        folder = Path(tmp)
        for italic, filename in VF.items():
            source = Path(fonts) / 'variable' / filename
            style = 'Italic' if italic else 'Roman'
            path = drawings.export(source, folder / style, group='alphabets', packed=True)
            if drawings.collect(source, path):
                raise ValueError(f'Changed outlines in the {style} project')
            doc = drawings.DesignSpaceDocument.fromfile(path)
            manifest = doc.lib[drawings.KEY]
            summary[style] = {
                'file': source.name, 'sha256': manifest['fontSHA256'],
                'masters': len(doc.sources), 'glyphs': len(manifest['glyphs']),
            }
        candidate = folder / 'alphabets.zip'
        with zipfile.ZipFile(candidate, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for style in summary:
                for p in sorted((folder / style).iterdir()):
                    archive.write(p, str(p.relative_to(folder)))
            archive.write(ROOT / 'OFL.txt', 'OFL.txt')
            archive.writestr('READ-ME.txt', guide)
            archive.writestr('projects.json', json.dumps(summary, indent=2) + '\n')
        masters.deterministic_zip(candidate)
        candidate.replace(destination)
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--masters', type=Path, default=ROOT / 'build/masters')
    parser.add_argument('--output', type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--binary', action='store_true', help='Full font distribution, viewer and proofs')
    modes.add_argument('--desktop', action='store_true', help='Installable desktop fonts with a short proof')
    modes.add_argument('--alphabets', action='store_true', help='Editable alphabet masters in Designspace and UFOZ')
    parser.add_argument('--fonts', type=Path, default=ROOT / 'build/dist/fonts')
    args = parser.parse_args()
    if args.binary or args.desktop or args.alphabets:
        from build import VERSION
        suffix, create = '', create_binary_archive
        if args.desktop:
            suffix, create = '-desktop', create_desktop
        if args.alphabets:
            suffix, create = '-alphabets', create_alphabets
        output = args.output or ROOT / 'build/dist' / f'Anodyne-{VERSION}{suffix}.zip'
        create(args.fonts, output)
        print('Archive:', output)
        return
    if not (args.masters / 'preparation.json').is_file():
        parser.error('prepare compatible sources first')
    output = args.output or ROOT / 'build/dist/Anodyne-sources.zip'
    create_archive(args.masters, output)
    print('Source archive:', output)


if __name__ == '__main__':
    main()
