"""Procedural shop props — shelves, cages, counters, tanks, decor.

    python tools/gen_3d.py --only props
    python tools/gen_3d.py --only props --pet shelf_wood

One builder per prop key, registered by `@prop`, matching `catalog.PROPS`.
Anything without a builder falls back to a labelled box so a new catalog entry
shows up in the scene as an obvious placeholder rather than as nothing.

These are **hard-surface** assets, so they are beveled rather than subdivided.
Running `smooth()` over a shelf turns it into a cushion; a two-segment bevel
keeps the silhouette rectangular while giving every edge a highlight to catch.

Props are static: no armature, no clips, and a tight 4k triangle ceiling,
because a tier-3 shop puts twenty of them on screen at once.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import bl_common as B  # noqa: E402
from pipeline import catalog, palette as P  # noqa: E402

SEG = 10
RING = 6

_REGISTRY = {}


def prop(key):
    def deco(fn):
        _REGISTRY[key] = fn
        return fn
    return deco


def registered():
    return sorted(_REGISTRY)


# ---------------------------------------------------------------------------
# Shared pieces
# ---------------------------------------------------------------------------

def _mats(spec):
    return {
        'body': B.make_material(f'{spec.key}_body', spec.color, spec.material),
        'dark': B.make_material(f'{spec.key}_dark', P.darken(spec.color, 0.28),
                                spec.material),
        'light': B.make_material(f'{spec.key}_light', P.lighten(spec.color, 0.22),
                                 spec.material),
        'metal': B.make_material('prop_metal', P.STONE, 'metal'),
        'glass': B.make_material('prop_glass', P.SKY_LIGHT, 'glass'),
        'water': B.make_material('prop_water', P.SKY, 'water'),
        'wood': B.make_material('prop_wood', P.BARK, 'wood'),
        'accent_a': B.make_material('prop_acc_a', P.TANGERINE, 'plastic'),
        'accent_b': B.make_material('prop_acc_b', P.MINT, 'plastic'),
        'accent_c': B.make_material('prop_acc_c', P.BERRY, 'plastic'),
    }


def _slab(name, cx, cy, cz, w, d, h, mat):
    return B.add_box(name, (cx, cy, cz), (w, d, h), mat)


def _legs(name, w, d, h, r, mat, inset=0.08):
    out = []
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x = sx * (w * 0.5 - inset)
        y = sy * (d * 0.5 - inset)
        out.append(_slab(f'{name}{i}', x, y, h * 0.5, r, r, h, mat))
    return out


# ---------------------------------------------------------------------------
# Tier 0 — small pet shop
# ---------------------------------------------------------------------------

@prop('shelf_wood')
def _shelf_wood(spec, m):
    w, h, d = spec.size
    parts = []
    for i in range(3):
        z = h * (0.18 + i * 0.33)
        parts.append(_slab(f'board{i}', 0, 0, z, w, d, h * 0.035, m['body']))
    for sx in (-1, 1):
        parts.append(_slab(f'side{sx}', sx * (w * 0.5 - w * 0.02), 0, h * 0.5,
                           w * 0.045, d, h, m['dark']))
    parts.append(_slab('back', 0, d * 0.46, h * 0.5, w * 0.94, d * 0.06, h,
                       m['dark']))
    # stock: a few boxes so the shelf never reads as empty furniture
    for i, mat in enumerate((m['accent_a'], m['accent_b'], m['accent_c'])):
        parts.append(_slab(f'box{i}', -w * 0.28 + i * w * 0.28, 0,
                           h * 0.18 + h * 0.075, w * 0.16, d * 0.55, h * 0.11,
                           mat))
    return parts


@prop('cage_small')
def _cage_small(spec, m):
    w, h, d = spec.size
    parts = [_slab('tray', 0, 0, h * 0.06, w, d, h * 0.12, m['dark'])]
    n = 7
    for i in range(n):
        x = -w * 0.42 + i * (w * 0.84 / (n - 1))
        parts.append(B.add_capsule(f'bar{i}', (x, -d * 0.44, h * 0.12),
                                   (x, -d * 0.44, h * 0.92), w * 0.012,
                                   6, m['metal']))
        parts.append(B.add_capsule(f'barb{i}', (x, d * 0.44, h * 0.12),
                                   (x, d * 0.44, h * 0.92), w * 0.012,
                                   6, m['metal']))
    parts.append(_slab('roof', 0, 0, h * 0.95, w, d, h * 0.06, m['dark']))
    return parts


@prop('counter_wood')
def _counter_wood(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('top', 0, 0, h * 0.94, w, d, h * 0.09, m['light']),
        _slab('body', 0, 0, h * 0.46, w * 0.94, d * 0.90, h * 0.88, m['body']),
        _slab('kick', 0, 0, h * 0.05, w * 0.90, d * 0.84, h * 0.10, m['dark']),
    ]
    # register
    parts.append(_slab('till', w * 0.28, -d * 0.06, h * 1.06, w * 0.20,
                       d * 0.34, h * 0.16, m['metal']))
    return parts


@prop('food_sack')
def _food_sack(spec, m):
    w, h, d = spec.size
    parts = [B.add_sphere('sack', (0, 0, h * 0.46),
                          (w * 0.5, d * 0.5, h * 0.46), SEG, RING, m['body'])]
    parts.append(B.add_sphere('fold', (0, 0, h * 0.92),
                              (w * 0.42, d * 0.14, h * 0.10), SEG, 5,
                              m['dark']))
    parts.append(B.add_sphere('label', (0, -d * 0.44, h * 0.50),
                              (w * 0.26, d * 0.06, h * 0.22), SEG, 5,
                              m['accent_a']))
    return parts


# ---------------------------------------------------------------------------
# Tier 1 — modern pet store
# ---------------------------------------------------------------------------

@prop('shelf_glass')
def _shelf_glass(spec, m):
    w, h, d = spec.size
    parts = []
    for sx in (-1, 1):
        parts.append(_slab(f'post{sx}', sx * w * 0.48, 0, h * 0.5,
                           w * 0.03, d * 0.9, h, m['metal']))
    for i in range(4):
        z = h * (0.12 + i * 0.27)
        parts.append(_slab(f'glass{i}', 0, 0, z, w * 0.94, d * 0.86,
                           h * 0.014, m['glass']))
    parts.append(_slab('base', 0, 0, h * 0.04, w, d, h * 0.08, m['dark']))
    for i, mat in enumerate((m['accent_a'], m['accent_b'])):
        parts.append(B.add_sphere(f'item{i}', (-w * 0.2 + i * w * 0.4, 0,
                                               h * 0.12 + h * 0.06),
                                  (w * 0.09,) * 3, SEG, 5, mat))
    return parts


@prop('counter_modern')
def _counter_modern(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('top', 0, 0, h * 0.93, w, d, h * 0.08, m['light']),
        _slab('body', 0, 0, h * 0.45, w * 0.92, d * 0.88, h * 0.86, m['body']),
        _slab('stripe', 0, -d * 0.45, h * 0.62, w * 0.90, d * 0.03, h * 0.07,
              m['accent_b']),
    ]
    parts.append(_slab('screen', w * 0.26, 0, h * 1.14, w * 0.22, d * 0.05,
                       h * 0.30, m['metal']))
    return parts


@prop('aquarium_small')
def _aquarium_small(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('stand', 0, 0, h * 0.10, w * 0.96, d * 0.96, h * 0.20, m['dark']),
        _slab('tank', 0, 0, h * 0.58, w, d, h * 0.72, m['glass']),
        _slab('water', 0, 0, h * 0.52, w * 0.94, d * 0.94, h * 0.56, m['water']),
        _slab('lid', 0, 0, h * 0.96, w, d, h * 0.06, m['metal']),
    ]
    for i in range(3):
        parts.append(B.add_sphere(f'pebble{i}', (-w * 0.24 + i * w * 0.24, 0,
                                                 h * 0.26),
                                  (w * 0.09, d * 0.22, h * 0.05), 8, 5,
                                  m['light']))
    return parts


@prop('toy_bin')
def _toy_bin(spec, m):
    w, h, d = spec.size
    parts = [_slab('bin', 0, 0, h * 0.46, w, d, h * 0.90, m['body']),
             _slab('rim', 0, 0, h * 0.93, w * 1.06, d * 1.06, h * 0.09,
                   m['dark'])]
    for i, mat in enumerate((m['accent_a'], m['accent_b'], m['accent_c'])):
        a = i * 2.1
        parts.append(B.add_sphere(f'ball{i}',
                                  (math.cos(a) * w * 0.24, math.sin(a) * d * 0.24,
                                   h * 0.98),
                                  (w * 0.16,) * 3, SEG, 5, mat))
    return parts


# ---------------------------------------------------------------------------
# Tier 2 — premium pet center
# ---------------------------------------------------------------------------

@prop('groom_station')
def _groom_station(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('basin', 0, 0, h * 0.62, w, d, h * 0.30, m['body']),
        _slab('water', 0, 0, h * 0.70, w * 0.88, d * 0.86, h * 0.16, m['water']),
    ]
    parts += _legs('leg', w, d, h * 0.48, w * 0.05, m['metal'])
    parts.append(B.add_capsule('tap', (0, d * 0.40, h * 0.78),
                               (0, d * 0.40, h * 1.10), w * 0.035, 8,
                               m['metal']))
    parts.append(B.add_capsule('spout', (0, d * 0.40, h * 1.10),
                               (0, d * 0.06, h * 1.06), w * 0.028, 8,
                               m['metal']))
    return parts


@prop('vet_table')
def _vet_table(spec, m):
    w, h, d = spec.size
    parts = [_slab('top', 0, 0, h * 0.90, w, d, h * 0.07, m['light'])]
    parts += _legs('leg', w, d, h * 0.87, w * 0.045, m['metal'])
    parts.append(_slab('tray', -w * 0.30, 0, h * 0.55, w * 0.34, d * 0.60,
                       h * 0.04, m['metal']))
    parts.append(B.add_sphere('lamp', (w * 0.36, 0, h * 1.22),
                              (w * 0.11, w * 0.11, h * 0.07), SEG, 5,
                              m['light']))
    parts.append(B.add_capsule('arm', (w * 0.36, 0, h * 0.93),
                               (w * 0.36, 0, h * 1.18), w * 0.02, 6,
                               m['metal']))
    return parts


@prop('aquarium_wall')
def _aquarium_wall(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('frame', 0, 0, h * 0.5, w, d, h, m['dark']),
        _slab('glass', 0, -d * 0.10, h * 0.52, w * 0.94, d * 0.55, h * 0.88,
              m['glass']),
        _slab('water', 0, 0, h * 0.50, w * 0.90, d * 0.70, h * 0.82, m['water']),
    ]
    for i in range(5):
        x = -w * 0.34 + i * w * 0.17
        parts.append(B.add_sphere(f'weed{i}', (x, d * 0.10, h * 0.30),
                                  (w * 0.02, d * 0.10, h * 0.24), 8, 5,
                                  m['accent_b']))
    return parts


@prop('play_tower')
def _play_tower(spec, m):
    w, h, d = spec.size
    parts = [_slab('base', 0, 0, h * 0.04, w, d, h * 0.08, m['dark'])]
    parts.append(B.add_capsule('post', (0, 0, h * 0.06), (0, 0, h * 0.86),
                               w * 0.10, SEG, m['body']))
    for i, z in enumerate((0.34, 0.60, 0.88)):
        sx = -1 if i % 2 == 0 else 1
        parts.append(_slab(f'platform{i}', sx * w * 0.22, 0, h * z,
                           w * 0.60, d * 0.60, h * 0.05, m['light']))
    parts.append(B.add_sphere('ball', (w * 0.30, 0, h * 0.96),
                              (w * 0.11,) * 3, SEG, 5, m['accent_c']))
    return parts


# ---------------------------------------------------------------------------
# Tier 3 — luxury animal world
# ---------------------------------------------------------------------------

@prop('bird_dome')
def _bird_dome(spec, m):
    w, h, d = spec.size
    parts = [_slab('base', 0, 0, h * 0.05, w, d, h * 0.10, m['dark'])]
    r = w * 0.5
    n = 10
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = math.cos(a) * r * 0.94, math.sin(a) * r * 0.94
        parts.append(B.add_capsule(f'rib{i}', (x, y, h * 0.10),
                                   (0, 0, h * 0.98), w * 0.012, 5, m['metal']))
    parts.append(B.add_sphere('glass', (0, 0, h * 0.46),
                              (r, r, h * 0.44), SEG, RING, m['glass']))
    parts.append(B.add_capsule('perch', (-r * 0.4, 0, h * 0.42),
                               (r * 0.4, 0, h * 0.42), w * 0.018, 6,
                               m['wood']))
    return parts


@prop('lux_display')
def _lux_display(spec, m):
    w, h, d = spec.size
    parts = [
        _slab('plinth', 0, 0, h * 0.12, w, d, h * 0.24, m['dark']),
        _slab('case', 0, 0, h * 0.62, w * 0.86, d * 0.86, h * 0.72, m['glass']),
        _slab('cap', 0, 0, h * 0.99, w * 0.92, d * 0.92, h * 0.05, m['body']),
    ]
    parts.append(B.add_sphere('pedestal', (0, 0, h * 0.34),
                              (w * 0.18, d * 0.18, h * 0.06), SEG, 5,
                              m['light']))
    return parts


@prop('fountain')
def _fountain(spec, m):
    w, h, d = spec.size
    parts = [
        B.add_sphere('basin', (0, 0, h * 0.20),
                     (w * 0.5, d * 0.5, h * 0.22), SEG, RING, m['light']),
        B.add_sphere('water', (0, 0, h * 0.32),
                     (w * 0.44, d * 0.44, h * 0.06), SEG, 5, m['water']),
    ]
    parts.append(B.add_capsule('stem', (0, 0, h * 0.30), (0, 0, h * 0.72),
                               w * 0.06, SEG, m['light']))
    parts.append(B.add_sphere('bowl', (0, 0, h * 0.76),
                              (w * 0.22, d * 0.22, h * 0.07), SEG, 5,
                              m['light']))
    parts.append(B.add_sphere('spray', (0, 0, h * 0.92),
                              (w * 0.07, d * 0.07, h * 0.14), 8, 5, m['water']))
    return parts


@prop('neon_sign')
def _neon_sign(spec, m):
    w, h, d = spec.size
    parts = [_slab('panel', 0, 0, h * 0.5, w, d, h, m['dark'])]
    # Three glowing bars stand in for lettering — real type is set in engine so
    # the sign can be localised without a rebuild.
    for i, mat in enumerate((m['accent_a'], m['accent_b'], m['accent_c'])):
        parts.append(_slab(f'tube{i}', -w * 0.28 + i * w * 0.28, -d * 0.55,
                           h * 0.5, w * 0.16, d * 0.20, h * 0.44, mat))
    return parts


# ---------------------------------------------------------------------------
# Fallback + orchestration
# ---------------------------------------------------------------------------

def _placeholder(spec, m):
    """Obvious stand-in for a catalog entry with no builder yet."""
    w, h, d = spec.size
    return [_slab('placeholder', 0, 0, h * 0.5, w, d, h, m['body'])]


def build_prop(spec, out_dir, lods=True):
    B.reset_scene()
    m = _mats(spec)
    fn = _REGISTRY.get(spec.key)
    if fn is None:
        print(f'NOTE|no builder for prop {spec.key}, using placeholder box')
        fn = _placeholder

    parts = fn(spec, m)
    mesh = B.join(parts, f'{spec.key}_mesh')
    # Hard surface: bevel, never subdivide. Bevel width scales with the prop so
    # a 4 m aquarium wall and a 0.5 m food sack get proportionally equal edges.
    B.bevel(mesh, width=min(spec.size) * 0.02, segments=2)
    B.fit_to_budget(mesh, 'prop')
    B.uv_project(mesh)

    out_dir = Path(out_dir)
    path = out_dir / f'{spec.key}.glb'
    tris = B.tri_count(mesh)
    B.export_glb(path, [mesh])
    B.report('prop', spec.key, path, tris)

    if lods:
        # Props get one LOD, not two. They are small on screen already and a
        # second decimation of a 1k-triangle box saves nothing worth a file.
        lod = B.make_lod(mesh, catalog.LOD_DECIMATE[1], f'{spec.key}_LOD1')
        lpath = out_dir / f'{spec.key}_LOD1.glb'
        B.export_glb(lpath, [lod])
        B.report('prop', f'{spec.key}_LOD1', lpath, B.tri_count(lod))
        bpy.data.objects.remove(lod, do_unlink=True)
    return path


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = Path(argv[0]) if argv else Path('assets/props')
    only = argv[1] if len(argv) > 1 and argv[1] != 'all' else None

    props = [p for p in catalog.PROPS if p.key == only] if only else catalog.PROPS
    if only and not props:
        print(f'FAIL|{only}|not in catalog')

    missing = [p.key for p in catalog.PROPS if p.key not in _REGISTRY]
    if missing:
        print(f'NOTE|props without builders: {",".join(missing)}')

    print(f'BUILD|props|{len(props)}')
    for p in props:
        try:
            build_prop(p, out_dir)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print(f'FAIL|{p.key}|{exc}')
        B.purge()
    print('BUILD|props|done')


if __name__ == '__main__':
    main()
