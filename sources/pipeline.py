#!/usr/bin/env python3
"""Canonical Anodyne source preparation, compilation and distribution build."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'sources'))
COMPILER_MODULES = ('build.py', 'masters.py', 'pairing.py', 'metadata.py', 'mathfeatures.py',
                    'delimgen.py', 'mathtune.py', 'pipeline.py',
                    'layout_fixes.py', 'layout-fixes.json', 'master_grid.py', 'condense.py', 'greekstyles.py', 'greek_positioning.py', 'mathletters.py', 'zero.py', 'textforms.py')


def signature():
    files = ['source-lock.json', 'build.py', 'masters.py', 'delimgen.py', 'mathtune.py', 'mathfeatures.py',
             'master_grid.py', 'condense.py', 'greekstyles.py', 'greek_positioning.py', 'mathletters.py', 'zero.py', 'textforms.py']
    return {name: hashlib.sha256((ROOT / 'sources' / name).read_bytes()).hexdigest()
            for name in files if (ROOT / 'sources' / name).exists()}


def source_digest(path):
    """Identify both packed sources and unpacked editor changes in provenance."""
    path = Path(path)
    digest = hashlib.sha256()
    files = sorted(p for p in path.rglob('*') if p.is_file()) if path.is_dir() else [path]
    for file in files:
        if path.is_dir():
            digest.update(str(file.relative_to(path)).encode())
            digest.update(b'\0')
        with file.open('rb') as handle:
            while block := handle.read(1024 * 1024):
                digest.update(block)
    return digest.hexdigest()


def prepared_source_hashes(folder):
    return {str(path.relative_to(folder)): source_digest(path)
            for path in sorted(Path(folder).rglob('*'))
            if path.is_file() and path.suffix in ('.ufoz', '.designspace')}


def effective_preparation_inputs(manifest):
    """Follow recorded source migrations without rewriting preparation history."""
    effective = manifest['inputs']
    migrations = manifest.get('source_migrations', [])
    if not migrations:
        return effective
    previous_sources = manifest.get('origin_source_files', manifest['source_files'])
    for migration in migrations:
        if migration['from_inputs'] != effective or migration['source_files_before'] != previous_sources:
            raise RuntimeError('Source migration history is not a continuous input/source hash chain')
        if migration.get('verification', {}).get('status') != 'passed':
            raise RuntimeError('Source migration lacks successful validation evidence')
        effective = migration['to_inputs']
        previous_sources = migration['source_files_after']
    if migrations and previous_sources != manifest['source_files']:
        raise RuntimeError('Current source checksum record differs from its migration history')
    return effective


def record_source_migration(candidate, baseline, *, description, verification, evidence_files=()):
    """Record a validated candidate derived from preserved, unchanged sources.

    The caller performs the drawing, native-source and compatibility checks and
    supplies their concrete results. This function independently checks source
    preservation, complete candidate paths and the checksum lineage. It never
    labels a migrated project as a fresh contour-matching preparation.
    """
    from fontTools.designspaceLib import DesignSpaceDocument
    candidate = Path(candidate).resolve()
    baseline = Path(baseline).resolve()
    if baseline.is_dir():
        original = baseline
        snapshot = {'prepared_manifest': json.loads((baseline / 'preparation.json').read_text())}
    else:
        snapshot = json.loads(baseline.read_text())
        original = Path(snapshot.get('source_root', ROOT / 'build/masters')).resolve()
    previous = snapshot.get('prepared_manifest', snapshot)
    if candidate == original:
        raise ValueError('Migrate into a separate candidate directory; preserve the original sources')
    before = prepared_source_hashes(original)
    if before != previous['source_files']:
        raise RuntimeError('Original sources have unrecorded edits; migration must preserve and inspect them first')
    from_inputs = effective_preparation_inputs(previous)
    if verification.get('status') != 'passed' or not description.strip():
        raise ValueError('A source migration requires a description and successful validation evidence')
    after = prepared_source_hashes(candidate)
    if set(after) != set(before):
        raise RuntimeError('Candidate must preserve the complete source/reference file set')
    for style in ('Roman', 'Italic'):
        document = DesignSpaceDocument.fromfile(candidate / style / f'Anodyne-{style}.designspace')
        if len(document.sources) != 24 or len({source.name for source in document.sources}) != 24:
            raise RuntimeError(f'{style}: expected 24 uniquely named compatible source masters')
        for source in document.sources:
            path = Path(source.path).resolve()
            if not path.is_relative_to(candidate) or not path.is_file():
                raise RuntimeError(f'{style}: candidate designspace refers outside its source project: {path}')
    evidence = {}
    evidence_dir = candidate / 'migration-evidence' / f'{len(previous.get("source_migrations", [])) + 1:03d}'
    for index, path in enumerate(map(Path, evidence_files)):
        evidence_dir.mkdir(parents=True, exist_ok=True)
        destination = evidence_dir / f'{index:02d}-{path.name}'
        if destination.resolve() != path.resolve():
            shutil.copyfile(path, destination)
        evidence[str(destination.relative_to(candidate))] = source_digest(destination)
    migration = {
        'description': description, 'from_inputs': from_inputs, 'to_inputs': signature(),
        'source_files_before': before, 'source_files_after': after,
        'verification': copy.deepcopy(verification), 'evidence_files': evidence,
        'compiler_sources': compiler_fingerprint(),
        'overrides_before_sha256': snapshot.get('override_sha256'),
        'overrides_after_sha256': source_digest(ROOT / 'sources/overrides'),
    }
    manifest = copy.deepcopy(previous)
    manifest.setdefault('origin_source_files', copy.deepcopy(previous['source_files']))
    manifest.setdefault('source_migrations', []).append(migration)
    manifest['source_files'] = copy.deepcopy(after)
    manifest['description'] = 'Compatible editable sources with explicit, validated migration history; original preparation inputs are retained.'
    effective_preparation_inputs(manifest)
    temporary = candidate / 'preparation.json.tmp'
    temporary.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    temporary.replace(candidate / 'preparation.json')
    return manifest


def run(*args):
    print('+', ' '.join(map(str, args)), flush=True)
    subprocess.run(list(map(str, args)), cwd=ROOT, check=True)


def prepare(folder, force=False):
    from fetch_sources import fetch
    manifest = folder / 'preparation.json'
    current = signature()
    previous = json.loads(manifest.read_text()) if manifest.exists() else None
    if previous is not None and effective_preparation_inputs(previous) == current and not force:
        print('Compatible source masters are current; preserving source edits.', flush=True)
        return
    if folder.exists() and any(folder.rglob('*.ufo')):
        raise RuntimeError('Unpacked editable UFOs exist. Back up or move the master folder before re-preparing; source edits will not be overwritten.')
    existing = prepared_source_hashes(folder) if folder.exists() else {}
    if existing:
        if not force:
            raise RuntimeError('Prepared sources already exist and generator inputs changed. Build from the matching generator, or explicitly re-prepare with --force after preserving edits.')
        if previous is None or 'source_files' not in previous:
            raise RuntimeError('Existing prepared sources have no original checksum record. Move or back them up before re-preparing; their edits cannot be verified.')
        if existing != previous['source_files']:
            raise RuntimeError('Prepared sources have been edited. Move or back them up before re-preparing; edited UFOZ/designspace sources will not be overwritten.')
    fetch()
    folder.mkdir(parents=True, exist_ok=True)
    for style in ('roman', 'italic'):
        run(sys.executable, ROOT / 'sources/build.py', '--lisnoti', ROOT / 'src/lisnoti/font-Lisnoti/Lisnoti-ttf',
            '--noto', ROOT / 'src/noto', '--out', ROOT / 'build/bootstrap', '--only', style,
            '--masters', folder, '--prepare-only')
    manifest.write_text(json.dumps({'schema': 1, 'inputs': current,
        'source_files': prepared_source_hashes(folder),
        'description': 'Bootstrap masters for layout, names, character coverage and math constructions. Edit the final four-axis designs with sources/drawings.py or the drawing functions in sources/heros.'}, indent=2) + '\n')


def write_license(path):
    # Canonical release license is shipped with the editable source archive.
    # Compiling prepared sources must not require the upstream binary cache.
    path.write_text((ROOT / 'OFL.txt').read_text())


def package_math_web(flat, destination):
    """MathML needs MATH and GDEF variation stores: keep complete fonts here."""
    from fontTools.ttLib import TTFont
    import masters
    from urllib.parse import quote
    destination.mkdir(parents=True, exist_ok=True)
    css = ['/* Anodyne Math: full variable outlines and mathematical layout data. */']
    import build
    for italic, name in ((False, build.VF[False]), (True, build.VF[True])):
        font = TTFont(flat / name)
        font.flavor = 'woff2'
        masters.normalize_timestamp(font)
        output = 'anodyne-math-italic.woff2' if italic else 'anodyne-math.woff2'
        font.save(destination / output)
        # The complete MATH font cannot be split by Unicode range. Some
        # engines reject WOFF2 at this expanded size but load its TTF source.
        fallback = quote(name, safe=',')
        css.append('@font-face { font-family: "Anodyne Math"; '
                   f'font-style: {"italic" if italic else "normal"}; font-weight: 100 900; '
                   'font-stretch: 62.5% 100%; font-display: swap; '
                   f'src: url("./{output}") format("woff2"), '
                   f'url("../variable/{fallback}") format("truetype"); }}')
    from mathweb import package_feature_fonts
    css.extend(package_feature_fonts(flat, destination))
    (destination / 'anodyne-math.css').write_text('\n'.join(css) + '\n')


def compiler_fingerprint():
    result = {name: source_digest(ROOT / 'sources' / name) for name in COMPILER_MODULES
              if (ROOT / 'sources' / name).exists()}
    result['OFL.txt'] = source_digest(ROOT / 'OFL.txt')
    contract = ROOT / 'assets/greek-math-styles.json'
    if contract.exists():
        result['assets/greek-math-styles.json'] = source_digest(contract)
    return result


def dependency_versions():
    names = [line.partition('==')[0].strip() for line in (ROOT / 'requirements.lock').read_text().splitlines()
             if line.strip() and not line.startswith('#')]
    return {name: importlib.metadata.version(name) for name in names}


def style_cache_inputs(folder, italic=False):
    from fontTools.designspaceLib import DesignSpaceDocument
    import masters
    style = 'Italic' if italic else 'Roman'
    folder = Path(folder)
    source = folder / style / f'Anodyne-{style}.designspace'
    hashes = {source.name: source_digest(source)}
    for descriptor in DesignSpaceDocument.fromfile(source).sources:
        hashes[descriptor.name] = source_digest(descriptor.path)
    overrides = ROOT / 'sources/overrides' / style
    return {'schema': 1, 'style': style, 'sources': hashes,
            'overrides': source_digest(overrides) if overrides.exists() else None,
            'compiler_sources': compiler_fingerprint(), 'dependencies': dependency_versions(),
            'options': {'exclude': ['MVAR'], 'optimize': True, 'source_date_epoch': masters.epoch(),
                        'python': list(sys.version_info[:3]), 'hash_seed_probe': hash('Anodyne source compilation')}}


def style_cache_key(inputs):
    return hashlib.sha256(json.dumps(inputs, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def valid_style_cache(cache_path, font_path, key):
    try:
        cache = json.loads(Path(cache_path).read_text())
        return (cache['key'] == key and Path(font_path).is_file()
                and source_digest(font_path) == cache['output_sha256'])
    except (OSError, ValueError, KeyError):
        return False


def compile_style(folder, flat, italic=False):
    """Compile one style or reuse a verified final-font cache without preparation."""
    import tempfile
    import build
    import masters
    from fontTools.ttLib import TTFont
    folder, flat = Path(folder), Path(flat)
    flat.mkdir(parents=True, exist_ok=True)
    style = 'Italic' if italic else 'Roman'
    filename = build.RAW_VF[italic]
    output, cache_path = flat / filename, flat / f'Anodyne-{style}.cache.json'
    inputs = style_cache_inputs(folder, italic)
    key = style_cache_key(inputs)
    if valid_style_cache(cache_path, output, key):
        print(f'{style}: using verified compiled-font cache', flush=True)
        return TTFont(output, recalcTimestamp=False)
    print(f'{style}: compiling persisted editable sources', flush=True)
    source = folder / style / f'Anodyne-{style}.designspace'
    variable = masters.compile_designspace(source)
    build.set_names(variable, 'Italic' if italic else 'Regular', 'Italic' if italic else 'Regular', True)
    build.stat(variable, italic)
    masters.normalize_timestamp(variable)
    if style_cache_key(style_cache_inputs(folder, italic)) != key:
        raise RuntimeError('Source/compiler inputs changed while compiling; refusing to cache a mixed build')
    with tempfile.NamedTemporaryFile(dir=flat, suffix='.ttf', delete=False) as handle:
        temporary = Path(handle.name)
    try:
        variable.save(temporary)
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    cache = {'key': key, 'inputs': inputs, 'output': filename, 'output_sha256': source_digest(output)}
    temporary = cache_path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(cache, indent=2, sort_keys=True) + '\n')
    temporary.replace(cache_path)
    print(f'{style}: compiled cache saved to {output}', flush=True)
    return variable


HEROS = ROOT / 'sources/heros'


def native_sources():
    """Only these locked inputs are read after the bootstrap. Ship them in source archives."""
    from fetch_sources import fetch
    files = ('noto/NotoSans[wdth,wght].ttf', 'noto/OFL.txt')
    fetch(only=files)
    return [ROOT / 'src' / name for name in files]


def heros_inputs(raw):
    import masters
    files = sorted(p for p in HEROS.rglob('*') if p.is_file()
                   and '__pycache__' not in p.parts and p.suffix != '.md')
    modules = [ROOT / 'sources' / name for name in (
        'build.py', 'pipeline.py', 'masters.py', 'metadata.py', 'mathfeatures.py', 'greekstyles.py')]
    modules.append(ROOT / 'OFL.txt')
    return {'schema': 2, 'raw': source_digest(raw), 'source_date_epoch': masters.epoch(),
            'heros': {str(p.relative_to(ROOT)): source_digest(p) for p in files + modules + native_sources()},
            'dependencies': dependency_versions()}


def redraw_style(raw, output, italic):
    """Draw one style across the four axes, keyed by its input and design sources."""
    import tempfile
    from fontTools.ttLib import TTFont
    import build
    import masters
    raw, output = Path(raw), Path(output)
    cache_path = output.with_name(output.stem + '.heros.json')
    inputs = heros_inputs(raw)
    key = style_cache_key(inputs)
    if valid_style_cache(cache_path, output, key):
        print(f'{raw.name}: using verified drawing cache', flush=True)
        return TTFont(output, recalcTimestamp=False)
    sys.path.insert(0, str(HEROS))
    import heros_anodyne
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        draft = Path(temp) / 'draft.ttf'
        candidate = Path(temp) / output.name
        heros_anodyne.run(str(raw), str(draft), italic)
        with TTFont(draft, recalcTimestamp=False) as font:
            # finishing.run already checked all 72 corners of each four-axis
            # drawing and recorded the envelope. Reuse those bounds instead
            # of unpacking and summing millions of mutually exclusive deltas.
            os2 = font['OS/2']
            font._anodyne_clip_bounds = (-os2.usWinDescent, os2.usWinAscent)
            # Refresh name and licence records when rebuilding an earlier input.
            style = 'Italic' if italic else 'Regular'
            build.set_names(font, style, style, True)
            masters.normalize_timestamp(font)
            font.save(candidate)
        if style_cache_key(heros_inputs(raw)) != key:
            raise RuntimeError('Drawing inputs changed during export. Retry with one revision.')
        cache = {'key': key, 'inputs': inputs, 'output_sha256': source_digest(candidate)}
        record = Path(temp) / cache_path.name
        record.write_text(json.dumps(cache, indent=2, sort_keys=True) + '\n')
        candidate.replace(output)
        record.replace(cache_path)
    return TTFont(output, recalcTimestamp=False)


def publish_checkout(dist):
    """Replace the checkout's distributed font folders with the staged ones."""
    for subdir in ('variable', 'static', 'webfonts', 'mathwebfonts'):
        if (ROOT / 'fonts' / subdir).exists():
            shutil.rmtree(ROOT / 'fonts' / subdir)
    shutil.copytree(dist / 'fonts', ROOT / 'fonts', dirs_exist_ok=True)
    shutil.copyfile(dist / 'OFL.txt', ROOT / 'OFL.txt')
    shutil.copyfile(dist / 'build-info.json', ROOT / 'fonts/build-info.json')


def distribution_key(cache):
    """Fingerprint the finished variable fonts and all packaging inputs."""
    import build
    import masters
    return style_cache_key({
        'schema': 1,
        'drawings': {name: source_digest(cache / name) for name in build.VF.values()},
        'license': source_digest(ROOT / 'OFL.txt'),
        'source_date_epoch': masters.epoch(),
        'compiler': compiler_fingerprint(),
        'packaging': {name: source_digest(ROOT / 'sources' / name)
                      for name in ('mathweb.py', 'static_kerning.py')},
        'dependencies': dependency_versions(),
        'python': list(sys.version_info[:3]),
        'hash_seed_probe': hash('Anodyne source compilation'),
    })


def distribution_stamp(key, outputs):
    """Hash complete output sets, including the staged TeX and web files."""
    return {'key': key, 'outputs': [source_digest(path) for path in outputs]}


def valid_distribution_cache(record, key, outputs):
    try:
        stored = json.loads(record.read_text())
        return (isinstance(stored, dict) and stored.get('key') == key
                and stored == distribution_stamp(key, outputs))
    except (OSError, ValueError):
        return False


def stage_distribution(variables, final, dist):
    import build
    # A family needs one Windows clipping envelope. Derive it from both
    # styles, keeping the typographic line metrics and subset bounds intact.
    ascent = max(font['OS/2'].usWinAscent for font in variables.values())
    descent = max(font['OS/2'].usWinDescent for font in variables.values())
    for italic, variable in variables.items():
        variable['OS/2'].usWinAscent = ascent
        variable['OS/2'].usWinDescent = descent
        variable.save(final / build.VF[italic])
        # Use the same variable MATH data for named and arbitrary instances.
        # The instancer folds VariationIndex values and refreshes geometry.
        for weight, name, ps in ((400, 'Italic' if italic else 'Regular', 'Italic' if italic else 'Regular'),
                                 (700, 'Bold Italic' if italic else 'Bold', 'BoldItalic' if italic else 'Bold')):
            build.static(variable, weight, None, str(final / f'Anodyne-{ps}.ttf'), name, ps)
    write_license(final / 'OFL.txt')
    distribution = dist / 'fonts'
    for subdir in ('variable', 'static', 'webfonts', 'mathwebfonts'):
        if (distribution / subdir).exists():
            shutil.rmtree(distribution / subdir)
        (distribution / subdir).mkdir(parents=True, exist_ok=True)
    for italic in (False, True):
        shutil.copyfile(final / build.VF[italic], distribution / 'variable' / build.VF[italic])
    for ps in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
        shutil.copyfile(final / f'Anodyne-{ps}.ttf', distribution / 'static' / f'Anodyne-{ps}.ttf')
    # Reuse one canonical subset/range implementation for OverLyX and this repo.
    served = ROOT / 'build/served'
    build.install(str(final), str(served))
    # The serving folder can also hold older files or client-specific
    # resources. Only the sets built for this release belong in the family.
    web = [f'anodyne-{style}-{part}.woff2'
           for style in ('roman', 'italic') for part, _ in build.WEB_RANGES]
    for name in ['anodyne.css', *web]:
        shutil.copyfile(served / 'web' / name, distribution / 'webfonts' / name)
    package_math_web(final, distribution / 'mathwebfonts')
    shutil.copyfile(final / 'OFL.txt', dist / 'OFL.txt')


def finish_release(raws, dist, source_info=None):
    """From the compiled variable fonts (before the four-axis drawings) to the distribution: the four-axis drawings,
    named static faces, web subsets, maths web fonts and build information."""
    import build
    import masters
    cache = ROOT / 'build/final'
    final = cache / 'release'
    final.mkdir(parents=True, exist_ok=True)
    variables = {italic: redraw_style(raws[italic], cache / name, italic)
                 for italic, name in build.VF.items()}
    # A release after a build or a proof edit should be quick. A missing,
    # modified or extra file in any generated output forces a fresh export.
    key = distribution_key(cache)
    record = cache / 'distribution.json'
    distribution = dist / 'fonts'
    outputs = [final, distribution, dist / 'OFL.txt', ROOT / 'build/served']
    try:
        if valid_distribution_cache(record, key, outputs):
            print('Using verified static and web font cache', flush=True)
        else:
            stage_distribution(variables, final, dist)
            if distribution_key(cache) != key:
                raise RuntimeError('Packaging inputs changed during export. Retry with one revision.')
            stamp = distribution_stamp(key, outputs)
            temporary = record.with_suffix('.json.tmp')
            temporary.write_text(json.dumps(stamp, indent=2, sort_keys=True) + '\n')
            temporary.replace(record)
    finally:
        for variable in variables.values():
            variable.close()
    packages = {name: importlib.metadata.version(name) for name in ('fonttools', 'fontmake', 'ufoLib2', 'ufo2ft', 'brotli', 'uharfbuzz')}
    hashes = {str(path.relative_to(dist)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in sorted(distribution.rglob('*')) if path.is_file()}
    info = {'version': build.VERSION, 'source_date_epoch': masters.epoch(),
            'drawing_inputs': {str(p.relative_to(ROOT)): source_digest(p)
                               for p in native_sources() + sorted((HEROS / 'texgyreheros').glob('*.otf'))},
            'compiled_variable_fonts': {build.RAW_VF[i]: source_digest(raws[i]) for i in (False, True)},
            'compiler_sources': {str(path.relative_to(ROOT)): source_digest(path)
                                 for path in sorted((ROOT / 'sources').rglob('*.py'))
                                 if '__pycache__' not in path.parts}
                                | {'assets/greek-math-styles.json': source_digest(ROOT / 'assets/greek-math-styles.json')},
            'tracked_overrides': source_digest(ROOT / 'sources/overrides'),
            'drawing_edits': {str(p.relative_to(ROOT)): source_digest(p)
                              for p in sorted((HEROS / 'edits').glob('*/*.ufo'))},
            'master_plan': source_digest(ROOT / 'sources/master-plan.json'),
            'dependencies': packages, 'files': hashes}
    info.update(source_info or {})
    (dist / 'build-info.json').write_text(json.dumps(info, indent=2, sort_keys=True) + '\n')


def compile_release(folder, dist):
    import build
    from fontTools.designspaceLib import DesignSpaceDocument
    source_hashes = {}
    flat = ROOT / 'build/compiled'
    flat.mkdir(parents=True, exist_ok=True)
    for italic, style in ((False, 'Roman'), (True, 'Italic')):
        source = folder / style / f'Anodyne-{style}.designspace'
        source_hashes[f'{style}/{source.name}'] = source_digest(source)
        for descriptor in DesignSpaceDocument.fromfile(source).sources:
            source_hashes[f'{style}/{descriptor.name}'] = source_digest(descriptor.path)
        compile_style(folder, flat, italic)
    finish_release({False: flat / build.RAW_VF[False], True: flat / build.RAW_VF[True]}, dist,
                   {'source_preparation': json.loads((folder / 'preparation.json').read_text()),
                    'editable_sources': source_hashes})


def source_archive(folder, destination):
    """Ship prepared editable sources, generator sources, overrides and licenses."""
    import masters
    destination.parent.mkdir(parents=True, exist_ok=True)
    paths = list((ROOT / 'sources').rglob('*')) + list(folder.rglob('*'))
    paths += [ROOT / p for p in ('requirements.in', 'requirements.lock', 'requirements-qa.lock', 'requirements-qa-build.lock', 'Makefile', 'OFL.txt', 'README.md')]
    paths += [ROOT / 'assets/greek-math-styles.json', *native_sources()]
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(paths):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            name = Path('masters') / path.relative_to(folder) if path.is_relative_to(folder) else path.relative_to(ROOT)
            archive.write(path, str(name))
        archive.writestr('BUILD-SOURCES.txt',
            'Run make build MASTERS=masters to rebuild the included sources.\n'
            'Run make drawings FONTS=build/dist/fonts to edit the finished masters.\n'
            'Run make edit MASTERS=masters only to open the earlier bootstrap UFOs.\n'
            'See sources/README.md for formats, overrides and provenance.\n')
    masters.deterministic_zip(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['prepare', 'build', 'release', 'sources', 'finish'])
    parser.add_argument('--compiled', type=Path, help='finish: folder with the compiled variable fonts (before the four-axis drawings)')
    parser.add_argument('--masters', type=Path, default=ROOT / 'build/masters')
    parser.add_argument('--dist', type=Path, default=ROOT / 'build/dist')
    parser.add_argument('--force', action='store_true', help='refresh generated sources; refuses to overwrite unpacked edits')
    args = parser.parse_args()
    args.masters = args.masters.resolve()
    args.dist = args.dist.resolve()
    lock = json.loads((ROOT / 'sources/source-lock.json').read_text())
    os.environ.setdefault('SOURCE_DATE_EPOCH', str(lock['source_date_epoch']))
    os.environ.setdefault('PYTHONHASHSEED', '0')
    if args.operation == 'sources':
        if not (args.masters / 'preparation.json').exists():
            raise RuntimeError('Run make prepare first')
        source_archive(args.masters, args.dist / 'Anodyne-sources.zip')
        return
    if args.operation == 'finish':
        # the distribution from already compiled variable fonts, without preparing or compiling sources
        import build
        folder = (args.compiled or ROOT / 'build/compiled').resolve()
        finish_release({False: folder / build.RAW_VF[False], True: folder / build.RAW_VF[True]}, args.dist)
        publish_checkout(args.dist)
        return
    prepare(args.masters, args.force)
    if args.operation == 'prepare':
        return
    compile_release(args.masters, args.dist)
    if args.operation == 'release':
        publish_checkout(args.dist)


if __name__ == '__main__':
    main()
