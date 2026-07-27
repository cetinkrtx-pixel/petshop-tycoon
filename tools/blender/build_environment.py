"""Procedural shop interiors — one room per upgrade tier.

    python tools/gen_3d.py --only environment
    python tools/gen_3d.py --only environment --pet premium

Four rooms, built from one generator driven by `catalog.TIERS`. Each tier gets
its own floor, wall and trim colours plus a signature light colour, because the
upgrade has to read as *a different place* rather than the same room with more
furniture in it. Changing the colour of the air is the cheapest way to sell
that, and it is why `TIER_ACCENT` exists.

The room grows with the tier: a neighbourhood shop is cramped, a Luxury Animal
World is a hall. Floor area is derived from the tier's shelf slot count so the
space and the gameplay capacity cannot drift apart.

Emissive ceiling panels rather than Blender lights: glTF carries emissive
materials reliably across engines, whereas punctual light export is patchy and
Godot wants its own light nodes with its own shadow settings anyway. The panels
give the room its colour; `scenes/main.tscn` supplies the actual lighting.

Rooms are open on the camera side — no fourth wall. A closed box would render
its own interior back-face into the camera on every frame the player orbits.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import bl_common as B  # noqa: E402
from pipeline import catalog, palette as P  # noqa: E402

WALL_T = 0.12
CEIL_H = 3.2


def _room_size(tier):
    """Floor plan in metres, scaled from the tier's shelf capacity."""
    # 6 slots -> 7x5, 32 slots -> 15x11. Square-root growth keeps the room from
    # becoming a corridor as capacity quadruples.
    k = (tier.slots / 6.0) ** 0.5
    return (7.0 * k, 5.0 * k)


def _mats(tier):
    return {
        'floor': B.make_material(f'{tier.key}_floor', tier.floor,
                                 'wood' if tier.index == 0 else 'ceramic'),
        'floor_alt': B.make_material(f'{tier.key}_floor_alt',
                                     P.darken(tier.floor, 0.14),
                                     'wood' if tier.index == 0 else 'ceramic'),
        'wall': B.make_material(f'{tier.key}_wall', tier.wall, 'matte'),
        'trim': B.make_material(f'{tier.key}_trim', tier.trim, 'plastic'),
        'ceiling': B.make_material(f'{tier.key}_ceiling',
                                   P.lighten(tier.wall, 0.10), 'matte'),
        'glass': B.make_material('env_glass', P.SKY_LIGHT, 'glass'),
        'accent': B.make_material(f'{tier.key}_accent', tier.accent, 'plastic'),
    }


def _emissive_panel(tier):
    """Ceiling light. Emission strength rises with tier — a bakkal is dim."""
    name = f'{tier.key}_light'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    col = B.rgba(P.lighten(tier.accent, 0.45))
    bsdf.inputs['Base Color'].default_value = col
    if 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = col
    if 'Emission Strength' in bsdf.inputs:
        bsdf.inputs['Emission Strength'].default_value = 1.4 + tier.index * 0.5
    bsdf.inputs['Roughness'].default_value = 0.6
    return m


def _floor(tier, m, w, d):
    """Checker floor built as two interleaved slabs, not per-tile geometry.

    A real tile grid on a 15x11 room is thousands of quads for a pattern that a
    texture carries for free. Two alternating strips give the same read at a
    fraction of the cost.
    """
    parts = [B.add_box('floor', (0, 0, -0.05), (w, d, 0.10), m['floor'])]
    strips = max(3, int(w / 1.6))
    for i in range(strips):
        if i % 2:
            continue
        x = -w * 0.5 + (i + 0.5) * (w / strips)
        parts.append(B.add_box(f'strip{i}', (x, 0, 0.002),
                               (w / strips, d, 0.004), m['floor_alt']))
    return parts


def _walls(tier, m, w, d):
    parts = []
    # Back wall and two sides. The camera-facing side is intentionally open.
    parts.append(B.add_box('wall_back', (0, d * 0.5, CEIL_H * 0.5),
                           (w + WALL_T * 2, WALL_T, CEIL_H), m['wall']))
    for sx in (-1, 1):
        parts.append(B.add_box(f'wall_side{sx}',
                               (sx * (w * 0.5 + WALL_T * 0.5), 0, CEIL_H * 0.5),
                               (WALL_T, d, CEIL_H), m['wall']))

    # Baseboard — a strip of trim where wall meets floor. Small, and the single
    # cheapest thing that stops an interior looking like an untextured box.
    parts.append(B.add_box('base_back', (0, d * 0.5 - WALL_T * 0.4, 0.09),
                           (w, WALL_T * 0.5, 0.18), m['trim']))
    for sx in (-1, 1):
        parts.append(B.add_box(f'base_side{sx}',
                               (sx * (w * 0.5 - WALL_T * 0.2), 0, 0.09),
                               (WALL_T * 0.5, d, 0.18), m['trim']))

    # Shop window in the back wall, bigger and cleaner as the tier rises.
    win_w = w * (0.34 + tier.index * 0.10)
    parts.append(B.add_box('window', (0, d * 0.5 - WALL_T * 0.1, CEIL_H * 0.60),
                           (win_w, WALL_T * 0.6, CEIL_H * 0.42), m['glass']))
    parts.append(B.add_box('window_frame', (0, d * 0.5 - WALL_T * 0.2,
                                            CEIL_H * 0.60),
                           (win_w + 0.16, WALL_T * 0.5, CEIL_H * 0.46),
                           m['trim']))
    return parts


def _ceiling(tier, m, w, d):
    parts = [B.add_box('ceiling', (0, 0, CEIL_H + 0.05),
                       (w + WALL_T * 2, d, 0.10), m['ceiling'])]
    lamp = _emissive_panel(tier)
    rows = 1 if tier.index == 0 else 2
    cols = 2 + tier.index
    for r in range(rows):
        for c in range(cols):
            x = (-w * 0.30 + c * (w * 0.60 / max(1, cols - 1))) if cols > 1 else 0
            y = (-d * 0.22 + r * (d * 0.44 / max(1, rows - 1))) if rows > 1 else 0
            parts.append(B.add_box(f'lamp{r}_{c}', (x, y, CEIL_H - 0.06),
                                   (w * 0.16, d * 0.10, 0.06), lamp))
    return parts


def _fixtures(tier, m, w, d):
    """Built-in structure that is part of the room, not a placeable prop."""
    parts = []
    # Wall shelving along the back — the visual anchor of a pet shop.
    tiers_n = 2 + tier.index
    for i in range(tiers_n):
        z = 0.55 + i * 0.52
        if z > CEIL_H - 0.6:
            break
        parts.append(B.add_box(f'wallshelf{i}', (0, d * 0.5 - 0.32, z),
                               (w * 0.72, 0.42, 0.05), m['trim']))
    # Counter island, offset so it never blocks the shop door.
    parts.append(B.add_box('island', (-w * 0.22, -d * 0.18, 0.50),
                           (w * 0.30, 0.70, 1.00), m['trim']))
    parts.append(B.add_box('island_top', (-w * 0.22, -d * 0.18, 1.03),
                           (w * 0.33, 0.76, 0.07), m['accent']))
    return parts


def build_tier(tier, out_dir, lods=True):
    B.reset_scene()
    m = _mats(tier)
    w, d = _room_size(tier)

    parts = []
    parts += _floor(tier, m, w, d)
    parts += _walls(tier, m, w, d)
    parts += _ceiling(tier, m, w, d)
    parts += _fixtures(tier, m, w, d)

    mesh = B.join(parts, f'shop_{tier.key}_mesh')
    B.bevel(mesh, width=0.012, segments=2)
    B.fit_to_budget(mesh, 'environment')
    B.uv_project(mesh)

    out_dir = Path(out_dir)
    path = out_dir / f'shop_{tier.key}.glb'
    tris = B.tri_count(mesh)
    B.export_glb(path, [mesh])
    B.report('environment', f'shop_{tier.key}', path, tris)

    if lods:
        lod = B.make_lod(mesh, catalog.LOD_DECIMATE[1], f'shop_{tier.key}_LOD1')
        lpath = out_dir / f'shop_{tier.key}_LOD1.glb'
        B.export_glb(lpath, [lod])
        B.report('environment', f'shop_{tier.key}_LOD1', lpath,
                 B.tri_count(lod))
        bpy.data.objects.remove(lod, do_unlink=True)

    print(f'ROOM|{tier.key}|{w:.1f}x{d:.1f}m|slots={tier.slots}')
    return path


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = Path(argv[0]) if argv else Path('assets/environment')
    only = argv[1] if len(argv) > 1 and argv[1] != 'all' else None

    tiers = [t for t in catalog.TIERS if t.key == only] if only else catalog.TIERS
    if only and not tiers:
        print(f'FAIL|{only}|not a tier key')

    print(f'BUILD|environment|{len(tiers)}')
    for t in tiers:
        try:
            build_tier(t, out_dir)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print(f'FAIL|{t.key}|{exc}')
        B.purge()
    print('BUILD|environment|done')


if __name__ == '__main__':
    main()
