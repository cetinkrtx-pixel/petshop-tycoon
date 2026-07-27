#!/usr/bin/env python3
"""Asset build entry point.

    python tools/gen_assets.py                     # everything
    python tools/gen_assets.py --only icons        # one family
    python tools/gen_assets.py --only icons,ui --ss 4
    python tools/gen_assets.py --list              # what would be built

Deterministic by construction: no timestamps, no randomness that is not seeded
from the asset's own key, and no network. Two runs on two machines produce the
same bytes, which is what makes the generated `assets/` tree safe to commit and
diffable in review.

The heavy families are parallelised across processes. Shading is pure NumPy on
one core per asset, so a build scales close to linearly with core count; the
serial path is kept available with `--jobs 1` because a traceback from a worker
process is considerably less useful than one from the main thread.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from pipeline import catalog, icons, palette, raster, shade, svgkit as S  # noqa: E402

ASSETS = ROOT / 'assets'
ART = ROOT / 'art'
SCRIPTS = ROOT / 'scripts'

FAMILIES = ['palette', 'icons', 'ui', 'pets', 'audio', 'prompts', 'godot', 'qc']


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

class Report:
    def __init__(self):
        self.files = []
        self.warnings = []
        self.t0 = time.time()

    def add(self, path):
        self.files.append(Path(path))

    def warn(self, msg):
        self.warnings.append(msg)
        print(f'  ! {msg}')

    def finish(self, label):
        total = sum(f.stat().st_size for f in self.files if f.exists())
        print(f'  {label}: {len(self.files)} files, {total/1024:.0f} KB, '
              f'{time.time()-self.t0:.1f}s')


# ---------------------------------------------------------------------------
# Icons
# ---------------------------------------------------------------------------

def _icon_doc(spec):
    """Build the SVG document for one icon."""
    d = S.Doc(icons.SIZE, icons.SIZE)
    g = d.group(mat=spec.material)
    icons.draw(spec.key, g, spec.color)
    return d


def _build_one_icon(args):
    """Worker: render one icon at every size. Returns (key, [paths])."""
    key, ss = args
    spec = next(i for i in catalog.ICONS if i.key == key)
    doc = _icon_doc(spec)

    written = []
    svg_path = ART / 'svg' / 'icons' / f'{spec.key}.svg'
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(doc.render('albedo'), encoding='utf-8')
    written.append(str(svg_path))

    r = raster.Rasterizer()
    # Render once at the largest size and resample down. Re-shading per size
    # would light small icons differently from large ones — the relief scales
    # with resolution — and the set has to look like one family across the HUD.
    big = max(catalog.ICON_SIZES)
    passes = raster.render_passes(doc, big, ss=ss, rasterizer=r)
    shaded = raster.downsample(shade.render(passes, shade.ICON), ss)

    from PIL import Image
    src = Image.fromarray(shaded, 'RGBA')
    for size in catalog.ICON_SIZES:
        img = src if size == big else src.resize(
            (size, size), Image.Resampling.LANCZOS)
        out = ASSETS / 'icons' / spec.group / f'{spec.key}_{size}.png'
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, 'PNG', optimize=True)
        written.append(str(out))
    return spec.key, written


def build_icons(rep, ss, jobs):
    print('icons…')
    missing = icons.missing_drawings(catalog.ICONS)
    if missing:
        rep.warn(f'{len(missing)} icons in the catalog have no drawing: '
                 f'{", ".join(missing)}')
    todo = [i.key for i in catalog.ICONS if i.key not in missing]

    if jobs == 1:
        results = [_build_one_icon((k, ss)) for k in todo]
    else:
        with cf.ProcessPoolExecutor(max_workers=jobs) as ex:
            results = list(ex.map(_build_one_icon, [(k, ss) for k in todo]))

    for _, paths in results:
        for p in paths:
            rep.add(p)
    rep.finish('icons')


# ---------------------------------------------------------------------------
# Palette mirror
# ---------------------------------------------------------------------------

def build_palette(rep):
    print('palette…')
    out = palette.export_gdscript(SCRIPTS / 'palette.gd')
    rep.add(out)
    rep.finish('palette')


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', default='',
                    help=f'comma-separated families: {",".join(FAMILIES)}')
    ap.add_argument('--ss', type=int, default=3,
                    help='supersample factor (2 fast, 4 crisp)')
    ap.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 4) - 1),
                    help='parallel workers; 1 for readable tracebacks')
    ap.add_argument('--list', action='store_true', help='inventory and exit')
    args = ap.parse_args(argv)

    print(f'Pet Shop Tycoon asset build')
    print(f'  {catalog.summary()}')
    print(f'  backends: {", ".join(raster.available_backends()) or "NONE"}')

    if args.list:
        for fam in FAMILIES:
            print(f'  - {fam}')
        missing = icons.missing_drawings(catalog.ICONS)
        print(f'  icon drawings: {len(catalog.ICONS) - len(missing)}'
              f'/{len(catalog.ICONS)}')
        if missing:
            print(f'  missing: {", ".join(missing)}')
        return 0

    want = [f.strip() for f in args.only.split(',') if f.strip()] or FAMILIES
    unknown = [f for f in want if f not in FAMILIES]
    if unknown:
        ap.error(f'unknown family: {", ".join(unknown)}')

    rep = Report()
    if 'palette' in want:
        build_palette(rep)
    if 'icons' in want:
        build_icons(rep, args.ss, args.jobs)

    # Families below are implemented in their own modules and registered here
    # as they land, so a partial checkout still builds what it has.
    for fam in ('ui', 'pets', 'audio', 'prompts', 'godot', 'qc'):
        if fam not in want:
            continue
        try:
            mod = __import__(f'pipeline.build_{fam}', fromlist=['build'])
        except ImportError:
            print(f'{fam}… (not implemented yet, skipped)')
            continue
        print(f'{fam}…')
        mod.build(rep, ROOT, ss=args.ss, jobs=args.jobs)
        rep.finish(fam)

    print(f'\nDone. {len(rep.files)} files, {len(rep.warnings)} warnings, '
          f'{time.time()-rep.t0:.1f}s')
    return 1 if rep.warnings else 0


if __name__ == '__main__':
    raise SystemExit(main())
