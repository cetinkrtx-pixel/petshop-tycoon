#!/usr/bin/env python3
"""Blender driver — builds the 3D assets by shelling out to Blender headless.

    python tools/gen_3d.py --only pets
    python tools/gen_3d.py --only pets --pet cat_tabby
    python tools/gen_3d.py --blender "C:/.../blender.exe" --only pets

Blender runs as a subprocess rather than as an importable module (`pip install
bpy`) for two reasons: the wheel lags Blender releases and pins a specific
Python minor version, and a crash in a subprocess costs one asset instead of
the whole build. The build scripts communicate back over stdout with
`ASSET|kind|name|path|tris|kb|flags` lines, parsed here into a report.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / 'tools'
BL_DIR = TOOLS / 'blender'

FAMILIES = {
    'pets': ('build_pets.py', ROOT / 'assets' / 'pets'),
    'characters': ('build_characters.py', ROOT / 'assets' / 'characters'),
    'environment': ('build_environment.py', ROOT / 'assets' / 'environment'),
    'props': ('build_props.py', ROOT / 'assets' / 'props'),
}

_BLENDER_CANDIDATES = [
    r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe',
    r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe',
    r'C:\Program Files\Blender Foundation\Blender 4.2\blender.exe',
    '/usr/bin/blender',
    '/Applications/Blender.app/Contents/MacOS/Blender',
]


def find_blender(explicit=None):
    if explicit:
        return explicit
    env = os.environ.get('BLENDER')
    if env and Path(env).exists():
        return env
    for c in _BLENDER_CANDIDATES:
        if Path(c).exists():
            return c
    found = shutil.which('blender')
    if found:
        return found
    # Glob any versioned install rather than giving up on an unlisted version.
    base = Path(r'C:\Program Files\Blender Foundation')
    if base.exists():
        for d in sorted(base.iterdir(), reverse=True):
            exe = d / 'blender.exe'
            if exe.exists():
                return str(exe)
    return None


def run_family(blender, family, target, verbose=False):
    script, out_dir = FAMILIES[family]
    script_path = BL_DIR / script
    if not script_path.exists():
        print(f'{family}: {script} not present, skipped')
        return [], []

    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    # build_*.py import `bl_common` and `pipeline.*`; give Blender both roots.
    env['PST_TOOLS'] = str(TOOLS)
    env['PYTHONPATH'] = os.pathsep.join(
        [str(TOOLS), str(BL_DIR), env.get('PYTHONPATH', '')])

    cmd = [blender, '--background', '--factory-startup',
           '--python', str(script_path), '--',
           str(out_dir), target or 'all']

    proc = subprocess.run(cmd, capture_output=True, text=True, env=env,
                          encoding='utf-8', errors='replace')

    assets, problems = [], []
    completed = False
    for line in (proc.stdout or '').splitlines():
        if line == f'BUILD|{family}|done':
            completed = True
        if line.startswith('ASSET|'):
            _, kind, name, path, tris, kb, flags = line.split('|', 6)
            assets.append(dict(kind=kind, name=name, path=path,
                               tris=int(tris), kb=float(kb), flags=flags))
            mark = 'ok ' if flags == 'OK' else 'OVER'
            print(f'  {mark} {name:22s} {int(tris):>7,} tris  {float(kb):>7.1f} KB'
                  + ('' if flags == 'OK' else f'  [{flags}]'))
            if flags != 'OK':
                problems.append(f'{name}: {flags}')
        elif line.startswith('FAIL|'):
            problems.append(line[5:])
            print(f'  FAIL {line[5:]}')
        elif line.startswith(('NOTE|', 'CLIPS|')) and verbose:
            print(f'  {line}')

    # Blender 5.x exits 0 even when a --python script raises, so the exit code
    # is not a reliable success signal. The build script prints an explicit
    # completion sentinel; its absence means the run died partway and the
    # tracebacks are the only useful output.
    if not completed:
        print(f'  Blender run did not complete (exit {proc.returncode})')
        tail = (proc.stderr or '').strip().splitlines()[-25:] or \
               (proc.stdout or '').strip().splitlines()[-25:]
        for t in tail:
            print(f'    {t}')
        problems.append(f'{family}: build did not reach completion')
    return assets, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', default='', help=f'{",".join(FAMILIES)}')
    ap.add_argument('--pet', default=None, help='build a single asset by id')
    ap.add_argument('--blender', default=None, help='path to blender executable')
    ap.add_argument('--verbose', action='store_true')
    args = ap.parse_args(argv)

    blender = find_blender(args.blender)
    if not blender:
        print('Blender not found. Install it, or pass --blender <path>.\n'
              '  winget install BlenderFoundation.Blender')
        return 2
    print(f'Blender: {blender}')

    want = [f.strip() for f in args.only.split(',') if f.strip()] or list(FAMILIES)
    unknown = [f for f in want if f not in FAMILIES]
    if unknown:
        ap.error(f'unknown family: {", ".join(unknown)}')

    all_assets, all_problems = [], []
    for fam in want:
        print(f'{fam}…')
        a, p = run_family(blender, fam, args.pet, args.verbose)
        all_assets += a
        all_problems += p

    if all_assets:
        tot_kb = sum(a['kb'] for a in all_assets)
        print(f'\n{len(all_assets)} assets, {tot_kb/1024:.1f} MB total')
    if all_problems:
        print(f'{len(all_problems)} problems:')
        for p in all_problems:
            print(f'  - {p}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
