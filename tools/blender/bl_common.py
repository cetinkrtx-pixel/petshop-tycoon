"""Shared Blender helpers: materials, rigging, LODs, GLB export.

Runs inside Blender's bundled Python (`blender --background --python …`), so it
may only import the standard library, `bpy`, and the parts of this project's
`pipeline` package that are themselves dependency-free. `pipeline.catalog` and
`pipeline.palette` qualify, which is the point — the roster, coat colours and
polygon budgets that drive the 2D icons drive these meshes too, from one file.

Modelling approach is **part-based**: each creature is assembled from scaled
primitives, joined, then smoothed with one subdivision level. That is not a
shortcut, it is the standard way stylised mobile characters are built. A single
watertight sculpt would need retopology to be riggable, whereas a part assembly
comes out with predictable quad topology, hits its polygon budget by
construction, and binds cleanly with automatic weights.

Every mesh is authored at LOD0 and decimated for LOD1/LOD2 rather than modelled
three times. The ratios live in `catalog.LOD_DECIMATE`.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

# Make the project's dependency-free pipeline modules importable from inside
# Blender. Set by gen_3d.py; falls back to walking up from this file.
_TOOLS = os.environ.get('PST_TOOLS') or str(Path(__file__).resolve().parent.parent)
if _TOOLS not in sys.path:
    sys.path.insert(0, _TOOLS)

from pipeline import catalog, palette as P  # noqa: E402


# ---------------------------------------------------------------------------
# Scene lifecycle
# ---------------------------------------------------------------------------

def reset_scene():
    """Empty factory scene. Called before every asset so builds don't leak."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    scn.render.fps = 30
    scn.unit_settings.system = 'METRIC'
    scn.unit_settings.scale_length = 1.0
    return scn


def purge():
    """Drop orphaned datablocks so repeated builds keep memory flat."""
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                       do_recursive=True)


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

def _srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgba(color, alpha=1.0):
    """Palette colour → Blender's linear-light RGBA tuple.

    Blender node inputs are linear. Feeding sRGB values straight in is the
    usual reason a Blender render comes out washed out compared to the 2D art
    that was supposed to match it.
    """
    r, g, b = P.hx(color)
    return (_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b), alpha)


#: Maps this project's material vocabulary onto Principled BSDF settings.
#: Names match `palette.MATERIALS` so a 'fur' surface means the same thing to
#: the 2D shader and to the engine.
_BSDF = {
    'fur':      dict(roughness=0.86, metallic=0.0, sss=0.35, sss_r=(0.6, 0.28, 0.16), spec=0.28),
    'feather':  dict(roughness=0.62, metallic=0.0, sss=0.22, sss_r=(0.5, 0.28, 0.20), spec=0.42),
    'skin':     dict(roughness=0.70, metallic=0.0, sss=0.40, sss_r=(0.8, 0.32, 0.20), spec=0.36),
    'scale':    dict(roughness=0.34, metallic=0.05, sss=0.16, sss_r=(0.4, 0.3, 0.4), spec=0.62),
    'nose':     dict(roughness=0.18, metallic=0.0, sss=0.12, sss_r=(0.4, 0.2, 0.2), spec=0.80),
    # Transparent surfaces use alpha blending, not Principled transmission.
    # Real transmission is not carried by baseline glTF (it needs
    # KHR_materials_transmission) and it is expensive on the mobile GPUs this
    # ships to. A blended alpha exports as baseColorFactor.a, which Godot
    # honours everywhere, and at cartoon scale it reads the same.
    'glass':    dict(roughness=0.06, metallic=0.0, sss=0.0, sss_r=(0, 0, 0), spec=0.95, alpha=0.38),
    'plastic':  dict(roughness=0.38, metallic=0.0, sss=0.05, sss_r=(0, 0, 0), spec=0.55),
    'metal':    dict(roughness=0.28, metallic=1.0, sss=0.0, sss_r=(0, 0, 0), spec=0.90),
    'gold':     dict(roughness=0.22, metallic=1.0, sss=0.0, sss_r=(0, 0, 0), spec=0.95),
    'wood':     dict(roughness=0.68, metallic=0.0, sss=0.06, sss_r=(0, 0, 0), spec=0.34),
    'fabric':   dict(roughness=0.92, metallic=0.0, sss=0.18, sss_r=(0.4, 0.3, 0.25), spec=0.16),
    'ceramic':  dict(roughness=0.24, metallic=0.0, sss=0.10, sss_r=(0, 0, 0), spec=0.72),
    'matte':    dict(roughness=0.82, metallic=0.0, sss=0.04, sss_r=(0, 0, 0), spec=0.20),
    'water':    dict(roughness=0.10, metallic=0.0, sss=0.30, sss_r=(0.3, 0.5, 0.6), spec=0.85, alpha=0.62),
    'gem':      dict(roughness=0.05, metallic=0.0, sss=0.25, sss_r=(0.5, 0.3, 0.7), spec=1.0, alpha=0.80),
}


def make_material(name, color, kind='matte', alpha=None):
    """One Principled BSDF material. Reused by name if it already exists.

    `alpha=None` takes the material class's own default, so a caller asking for
    'glass' gets transparent glass without having to know the number.
    """
    if name in bpy.data.materials:
        return bpy.data.materials[name]

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    cfg = _BSDF.get(kind, _BSDF['matte'])
    if alpha is None:
        alpha = cfg.get('alpha', 1.0)

    bsdf.inputs['Base Color'].default_value = rgba(color, alpha)
    bsdf.inputs['Roughness'].default_value = cfg['roughness']
    bsdf.inputs['Metallic'].default_value = cfg['metallic']

    # Input names differ across Blender generations; set what exists rather
    # than assuming, so this survives a version bump instead of dying on a
    # KeyError mid-build.
    def setif(key, value):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = value

    setif('Subsurface Weight', cfg['sss'])
    setif('Subsurface Radius', Vector(cfg['sss_r']) if cfg['sss'] else Vector((0, 0, 0)))
    setif('Specular IOR Level', cfg['spec'])
    setif('Alpha', alpha)

    if alpha < 1.0:
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else m.blend_method
    return m


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def add_sphere(name, loc, scale, segments=16, rings=10, material=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                         radius=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    if material:
        ob.data.materials.append(material)
    return ob


def add_capsule(name, p0, p1, radius, segments=12, material=None):
    """Elongated ellipsoid between two points — limbs, tails, ears.

    One stretched sphere, not a cylinder with two cap spheres. The cylinder
    version is the obvious construction and it looks wrong after subdivision:
    Catmull-Clark pulls a low-segment cylinder's radius in by roughly a third
    while barely touching a sphere, so every cap bulges and a leg renders as a
    string of beads. A single ellipsoid has no join to bulge, uses about a
    third of the triangles, and for stylised cartoon limbs is indistinguishable
    from a true capsule.
    """
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    length = d.length or 1e-4
    mid = (p0 + p1) * 0.5

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=max(6, segments // 2 + 2),
        radius=1.0, location=mid)
    ob = bpy.context.active_object
    ob.name = name
    # Half-length plus a little so the ends round off past the endpoints
    # instead of stopping flat at them.
    ob.scale = (radius, radius, length * 0.5 + radius * 0.55)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')

    if material:
        ob.data.materials.append(material)
    return ob


def add_cone(name, base, tip, radius, segments=12, material=None):
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    bpy.ops.mesh.primitive_cone_add(vertices=segments, radius1=radius,
                                    radius2=0.0, depth=d.length or 1e-4,
                                    location=(base + tip) * 0.5)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    if material:
        ob.data.materials.append(material)
    return ob


def add_box(name, loc, scale, material=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = scale
    if material:
        ob.data.materials.append(material)
    return ob


# ---------------------------------------------------------------------------
# Mesh operations
# ---------------------------------------------------------------------------

def select_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    objs = objs if isinstance(objs, (list, tuple)) else [objs]
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    return objs[0]


def join(objs, name):
    """Join meshes into the first one, applying each object's transform."""
    for o in objs:
        select_only(o)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    select_only(objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name
    return ob


def smooth(ob, levels=1, angle_deg=50.0):
    """Subdivide once and shade smooth with an auto-smooth crease angle.

    One level, not two. Two looks marginally rounder and costs four times the
    triangles, which is the entire mobile budget spent on a difference nobody
    sees at phone size.
    """
    select_only(ob)
    if levels > 0:
        mod = ob.modifiers.new('Subdiv', 'SUBSURF')
        mod.levels = levels
        mod.render_levels = levels
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    # Blender 4.1+ replaced mesh.use_auto_smooth with a modifier; support both.
    if hasattr(ob.data, 'use_auto_smooth'):
        ob.data.use_auto_smooth = True
        ob.data.auto_smooth_angle = math.radians(angle_deg)
    else:
        try:
            bpy.ops.object.modifier_add(type='SMOOTH_BY_ANGLE')
        except Exception:
            pass
    return ob


def bevel(ob, width=0.008, segments=2, angle_deg=40.0, smooth=True):
    """Round hard-surface edges slightly and shade smooth.

    The right tool for shelves, counters and cages, where `smooth()` is wrong:
    subdividing a box turns it into a pillow. A perfectly sharp edge reads as
    untextured programmer art because nothing real has one — a two-segment
    bevel catches the key light along every edge and is most of what separates
    a premium-looking prop from a grey box.
    """
    select_only(ob)
    mod = ob.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(angle_deg)
    mod.harden_normals = False
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if smooth:
        bpy.ops.object.shade_smooth()
        try:
            bpy.ops.object.modifier_add(type='SMOOTH_BY_ANGLE')
        except Exception:
            pass
    return ob


def tri_count(ob):
    """Triangle count of the evaluated mesh, modifiers included."""
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    n = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
    ev.to_mesh_clear()
    return n


def uv_project(ob):
    """Smart UV unwrap. Needed for glTF export to carry usable texture coords."""
    select_only(ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob


# ---------------------------------------------------------------------------
# Rigging
# ---------------------------------------------------------------------------

class Rig:
    """Thin wrapper over an armature under construction."""

    def __init__(self, name='Armature'):
        self.arm_data = bpy.data.armatures.new(name)
        self.obj = bpy.data.objects.new(name, self.arm_data)
        bpy.context.collection.objects.link(self.obj)
        self._pending = []

    def bone(self, name, head, tail, parent=None, connect=False):
        self._pending.append((name, tuple(head), tuple(tail), parent, connect))
        return name

    def build(self):
        select_only(self.obj)
        bpy.ops.object.mode_set(mode='EDIT')
        eb = self.arm_data.edit_bones
        for name, head, tail, parent, connect in self._pending:
            b = eb.new(name)
            b.head = head
            b.tail = tail
            if parent and parent in eb:
                b.parent = eb[parent]
                b.use_connect = connect
        bpy.ops.object.mode_set(mode='OBJECT')
        return self.obj

    def bind(self, mesh):
        """Bind with automatic weights (heat diffusion)."""
        select_only([mesh, self.obj])
        bpy.context.view_layer.objects.active = self.obj
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        return mesh


def set_pose(arm, frame, pose):
    """Key a pose. `pose` maps bone name → dict of rotation/location tuples.

    Rotations are Euler XYZ in degrees, which is far easier to author by hand
    than quaternions and is converted here rather than at every call site.
    """
    for bone_name, ch in pose.items():
        pb = arm.pose.bones.get(bone_name)
        if pb is None:
            continue
        if 'rot' in ch:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = tuple(math.radians(v) for v in ch['rot'])
            pb.keyframe_insert('rotation_euler', frame=frame)
        if 'loc' in ch:
            pb.location = tuple(ch['loc'])
            pb.keyframe_insert('location', frame=frame)
        if 'scale' in ch:
            pb.scale = tuple(ch['scale'])
            pb.keyframe_insert('scale', frame=frame)


def new_action(arm, name):
    """Start a fresh action on the armature and return it."""
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    # Fake user keeps the action alive through the export even when it is not
    # the one currently assigned — without it, glTF exports a single clip.
    act.use_fake_user = True
    arm.animation_data.action = act
    return act


def clear_pose(arm):
    """Unassign the active action and return every bone to rest.

    Must run before export. `new_action()` leaves the last clip it created
    assigned to the armature, and the glTF exporter writes the *current* node
    transforms as the scene's default pose — so a character whose last authored
    clip was `celebrate` ships with its arms permanently above its head until
    something plays an animation over it. The clips themselves are unaffected;
    it is the bind-time pose that goes wrong.
    """
    if arm.animation_data:
        arm.animation_data.action = None
    select_only(arm)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.transforms_clear()
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def finish_action(act, frame_end, loop=True):
    act.frame_range  # touch so Blender recomputes the range
    if loop:
        # glTF has no loop flag; Godot reads the clip name. Anything the
        # AnimationTree drives as a cycle gets its first and last frame
        # matched by the caller, so playback is seamless without one.
        pass
    return act


# ---------------------------------------------------------------------------
# LOD + export
# ---------------------------------------------------------------------------

def fit_to_budget(ob, kind, headroom=0.96):
    """Decimate down to the catalog budget if the mesh overshoots it.

    Modelling to land exactly on a triangle ceiling is a losing game — every
    proportion multiplier in the catalog moves the count, so a density tuned
    for a cat puts a Labrador 29% over. Building at a comfortable density and
    then collapsing to the ceiling is what an art pipeline actually does, and
    it means a new pet can be added to the catalog with any proportions at all
    and still ship inside budget.

    Applied *before* skinning: decimating a bound mesh has to redistribute
    vertex weights and the result is visibly worse around the joints.

    Returns (final_tris, ratio_applied).
    """
    lo, hi = catalog.BUDGET.get(kind, {}).get('tris', (0, 10 ** 9))
    tris = tri_count(ob)
    if tris <= hi:
        return tris, 1.0

    ratio = (hi * headroom) / float(tris)
    select_only(ob)
    mod = ob.modifiers.new('BudgetFit', 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    final = tri_count(ob)
    print(f'NOTE|budget fit {ob.name}: {tris} -> {final} tris '
          f'(ratio {ratio:.3f}, ceiling {hi})')
    return final, ratio


def make_lod(mesh, ratio, name):
    """Duplicate and decimate. Returns the new object."""
    select_only(mesh)
    bpy.ops.object.duplicate()
    lod = bpy.context.active_object
    lod.name = name
    if ratio < 1.0:
        mod = lod.modifiers.new('Decimate', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
    return lod


def export_glb(path, objects, apply_modifiers=True):
    """Export the given objects to a single GLB.

    `export_animation_mode='ACTIONS'` exports every action with a fake user as
    its own clip, which is what makes one file carry idle/walk/happy for Godot's
    AnimationPlayer to find.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    select_only(objects if isinstance(objects, (list, tuple)) else [objects])

    wanted = dict(
        filepath=str(path),
        export_format='GLB',
        use_selection=True,
        export_apply=apply_modifiers,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_bake_animation=True,
        export_optimize_animation_size=True,
        export_skins=True,
    )
    # glTF exporter flags get renamed between Blender releases. Ask the
    # operator which properties it actually has and drop the rest, rather than
    # try/excepting a TypeError — a failed call still writes a partial file.
    valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    kwargs = {k: v for k, v in wanted.items() if k in valid or k == 'filepath'}
    dropped = sorted(set(wanted) - set(kwargs))
    if dropped:
        print(f'NOTE|gltf exporter ignored unsupported flags: {",".join(dropped)}')

    bpy.ops.export_scene.gltf(**kwargs)
    return path


def report(kind, name, path, tris):
    """One machine-readable line per asset, consumed by gen_3d.py."""
    size_kb = Path(path).stat().st_size / 1024 if Path(path).exists() else 0
    budget = catalog.BUDGET.get(kind, {})
    lo, hi = budget.get('tris', (0, 10 ** 9))
    cap = budget.get('glb_kb', 10 ** 9)
    flags = []
    if tris > hi:
        flags.append(f'TRIS_OVER({tris}>{hi})')
    if size_kb > cap:
        flags.append(f'SIZE_OVER({size_kb:.0f}KB>{cap}KB)')
    print(f'ASSET|{kind}|{name}|{path}|{tris}|{size_kb:.1f}|'
          f'{",".join(flags) or "OK"}')
    return not flags
