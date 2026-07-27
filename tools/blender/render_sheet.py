"""Renders built GLBs to a contact sheet for art review.

    python tools/gen_3d.py --only sheet          # once wired into FAMILIES
    blender --background --python tools/blender/render_sheet.py -- out.png cat_tabby,dog_golden

A folder of .glb files cannot tell you whether twenty pets still read as one
family. This imports them back through Godot's own exchange format — so what
gets rendered is exactly what ships, not the pre-export scene — and lights them
with the same three-point rig the 2D shader uses.

Uses EEVEE rather than Cycles: this is a silhouette and proportion check, and
waiting minutes per frame for path-traced fur that the mobile renderer will
never produce is time spent on the wrong question.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
_TOOLS = os.environ.get('PST_TOOLS') or str(Path(_HERE).parent)
if _TOOLS not in sys.path:
    sys.path.insert(0, _TOOLS)

import bl_common as B  # noqa: E402
from pipeline import palette as P  # noqa: E402

TILE = 320


def setup_world():
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in \
        {e.identifier for e in
         bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} \
        else 'BLENDER_EEVEE'
    scn.render.resolution_x = TILE
    scn.render.resolution_y = TILE
    scn.render.film_transparent = True
    scn.render.image_settings.file_format = 'PNG'
    scn.render.image_settings.color_mode = 'RGBA'

    # Blender defaults to the AgX view transform, which deliberately desaturates
    # to protect highlights on photographic footage. On flat cartoon albedo it
    # just drains the colour — a ginger cat renders as pale tan. Standard keeps
    # the palette the art direction actually specifies.
    try:
        scn.view_settings.view_transform = 'Standard'
        scn.view_settings.look = 'None'
    except (AttributeError, TypeError):
        pass

    world = bpy.data.worlds.new('W')
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs[0].default_value = B.rgba(P.FILL_COLOR)
    bg.inputs[1].default_value = 0.55
    scn.world = world


def add_lights():
    """The same key / fill / rim rig palette.py defines for the 2D shader."""
    for name, direction, color, energy in (
            ('Key', P.KEY_DIR, P.KEY_COLOR, 4.0),
            ('Fill', P.FILL_DIR, P.FILL_COLOR, 1.4),
            ('Rim', P.RIM_DIR, P.RIM_COLOR, 2.6)):
        data = bpy.data.lights.new(name, 'SUN')
        data.energy = energy
        data.color = B.rgba(color)[:3]
        data.angle = math.radians(18)
        ob = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(ob)
        # Screen-space direction -> world: x right, y depth, z up.
        d = Vector((direction[0], direction[2], -direction[1])).normalized()
        ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()


def frame_object(obs, camera):
    """Fit the camera to the union bounding box of the imported objects."""
    # Measured from evaluated vertices, not from `ob.bound_box`. A mesh under
    # an armature modifier reports a bound_box that does not match what renders
    # — the first pass framed some pets at ten percent of the frame and others
    # cropped inside their own silhouette, from the same code.
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for ob in obs:
        if ob.type != 'MESH':
            continue
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        mw = ob.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            lo = Vector((min(lo[i], w[i]) for i in range(3)))
            hi = Vector((max(hi[i], w[i]) for i in range(3)))
        ev.to_mesh_clear()
    if lo.x > hi.x:
        return
    center = (lo + hi) * 0.5
    radius = max((hi - lo).length * 0.5, 0.05)

    # Three-quarter view: front-left, slightly above. A pure side or front
    # elevation hides exactly the proportions this sheet exists to check.
    direction = Vector((0.72, -1.0, 0.46)).normalized()
    # Derive the distance from the camera's real field of view. Deriving it
    # from an assumed angle while separately setting a focal length is how the
    # first pass ended up with subjects occupying a tenth of the frame.
    camera.data.angle = math.radians(34)
    dist = radius / math.tan(camera.data.angle * 0.5) * 1.18
    camera.location = center + direction * dist
    camera.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()


def render_one(glb_path, out_png):
    B.reset_scene()
    setup_world()
    add_lights()

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    imported = [o for o in bpy.data.objects if o not in before]
    if not imported:
        print(f'FAIL|{glb_path}|nothing imported')
        return False

    # The importer assigns one of the file's actions and the scene evaluates it
    # at the current frame, so without this the sheet renders whichever clip
    # happened to land first — a roster of staff all frozen mid-celebrate with
    # their arms above their heads. A review sheet has to show the rest pose.
    for ob in imported:
        if ob.type == 'ARMATURE':
            B.clear_pose(ob)

    cam_data = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cam_data)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    frame_object(imported, cam)

    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f'RENDER|{out_png}')
    return True


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = Path(argv[0]) if argv else Path('art/turntable')
    names = argv[1].split(',') if len(argv) > 1 and argv[1] else []

    src = Path(argv[2]) if len(argv) > 2 else Path('assets/pets')
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = [src / f'{n}.glb' for n in names] if names else \
        sorted(p for p in src.glob('*.glb') if '_LOD' not in p.name)

    print(f'BUILD|sheet|{len(targets)}')
    for glb in targets:
        if not glb.exists():
            print(f'FAIL|{glb}|missing')
            continue
        render_one(glb, out_dir / f'{glb.stem}.png')
        B.purge()
    print('BUILD|sheet|done')


if __name__ == '__main__':
    main()
