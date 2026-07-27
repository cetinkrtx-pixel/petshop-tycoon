"""Procedural pet meshes, rigs and animation clips.

Run through gen_3d.py, never directly:

    python tools/gen_3d.py --only pets
    python tools/gen_3d.py --only pets --pet cat_tabby     # single asset

One generator covers every species. A Husky and a Pomeranian differ only by the
proportion multipliers in `catalog.Pet.body`, and a rabbit differs from a cat
mainly by ear shape and leg length. That is deliberate: a roster that shares one
generator, one rig and one animation set can grow by appending a row to the
catalog, whereas a roster of hand-modelled one-offs cannot grow at all.

Fish are the exception and get their own builder — they have no legs, so the
quadruped rig would bind garbage weights to geometry that does not exist.

Anatomy is cartoon, not zoological. Heads run 30-45% of body length and eyes
are roughly a third of head width; both are far past anything real, and both
are what make the silhouette read as appealing rather than as a scale model.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

# Blender ignores PYTHONPATH when launched with --factory-startup, so the
# script has to put its own directory on sys.path before importing its sibling.
_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import bl_common as B  # noqa: E402
from pipeline import catalog, palette as P  # noqa: E402


# ---------------------------------------------------------------------------
# Species profiles
# ---------------------------------------------------------------------------
#
# Baseline geometry per species in metres, before the per-pet multipliers.
# Numbers are eyeballed for silhouette, not measured from an animal.

SPECIES_BASE = {
    # Legs are deliberately short and thick relative to the body — roughly half
    # what the animal actually has. The first pass used near-realistic lengths
    # and the result read as leggy and fragile rather than cuddly; in this style
    # a low, heavy stance is most of what makes a creature look appealing.
    'cat':    dict(body_len=0.44, body_r=0.16, head_r=0.175, leg_len=0.14,
                   leg_r=0.052, neck=0.08, snout=0.075, tail_len=0.36,
                   tail_r=0.034, stance=0.090, height=0.30),
    'dog':    dict(body_len=0.50, body_r=0.185, head_r=0.190, leg_len=0.17,
                   leg_r=0.060, neck=0.09, snout=0.105, tail_len=0.26,
                   tail_r=0.040, stance=0.100, height=0.34),
    'rabbit': dict(body_len=0.32, body_r=0.155, head_r=0.150, leg_len=0.10,
                   leg_r=0.048, neck=0.04, snout=0.055, tail_len=0.07,
                   tail_r=0.055, stance=0.075, height=0.24),
    'bird':   dict(body_len=0.20, body_r=0.105, head_r=0.090, leg_len=0.09,
                   leg_r=0.014, neck=0.04, snout=0.038, tail_len=0.16,
                   tail_r=0.020, stance=0.030, height=0.18),
    'fish':   dict(body_len=0.26, body_r=0.095, head_r=0.075, leg_len=0.0,
                   leg_r=0.0, neck=0.0, snout=0.030, tail_len=0.13,
                   tail_r=0.010, stance=0.0, height=0.10),
}

#: Mesh density. One subdivision level multiplies these by roughly four, so
#: they look far too coarse in isolation and land correctly after smoothing.
#: Tuned against catalog.BUDGET['pet'] by reading the tri count the exporter
#: prints — the first pass at 14x9 came out at 25k, twice the ceiling.
SEG = 9
RING = 6

#: Limbs, ears and tails are thin and always partly occluded, so they get a
#: coarser ring than the body. Most of the saving is here: a quadruped has
#: eight limb capsules and one body.
LIMB_SEG = 8


def _dims(pet):
    """Species baseline scaled by this pet's proportion multipliers."""
    b = dict(SPECIES_BASE[pet.species])
    m = pet.body
    b['head_r'] *= m.get('head', 1.0)
    b['body_r'] *= m.get('body', 1.0)
    b['body_len'] *= m.get('body', 1.0)
    b['leg_len'] *= m.get('leg', 1.0)
    b['snout'] *= m.get('snout', 1.0)
    b['height'] = b['leg_len'] + b['body_r'] * 0.85
    return b


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------

def _flatten(ob, sx, sy, sz):
    """Squash an object *relative to* its current scale.

    `add_capsule` encodes its length in the object's scale, so assigning a new
    scale here instead of multiplying wipes that out and leaves a unit-radius
    sphere — which, next to a pet half a metre long, renders as a blob larger
    than the animal. That is exactly what floppy and long ears did until the
    contact sheet showed two dogs as featureless lumps.
    """
    ob.scale = (ob.scale.x * sx, ob.scale.y * sy, ob.scale.z * sz)
    return ob


def _ears(pet, d, mats, hx, hy, hz):
    """Ear geometry by style. The single clearest species read at a glance."""
    out = []
    style = pet.ears
    r = d['head_r']
    if style == 'none':
        return out

    for sx in (-1, 1):
        base = (hx + sx * r * 0.52, hy - r * 0.10, hz + r * 0.72)
        if style == 'pointed':
            tip = (base[0] + sx * r * 0.22, base[1], base[2] + r * 0.92)
            out.append(B.add_cone(f'ear{sx}', base, tip, r * 0.34, LIMB_SEG,
                                  mats['coat']))
        elif style == 'round':
            out.append(B.add_sphere(f'ear{sx}', (base[0], base[1], base[2] + r * 0.28),
                                    (r * 0.34, r * 0.16, r * 0.36), LIMB_SEG, 5,
                                    mats['coat']))
        elif style == 'floppy':
            tip = (base[0] + sx * r * 0.46, base[1] + r * 0.06, base[2] - r * 0.86)
            e = B.add_capsule(f'ear{sx}', base, tip, r * 0.26, LIMB_SEG,
                              mats['coat'])
            _flatten(e, 1.0, 0.5, 1.0)
            out.append(e)
        elif style == 'long':
            tip = (base[0] + sx * r * 0.30, base[1] - r * 0.05, base[2] + r * 2.05)
            e = B.add_capsule(f'ear{sx}', base, tip, r * 0.26, LIMB_SEG,
                              mats['coat'])
            _flatten(e, 0.7, 1.0, 1.0)
            out.append(e)
    return out


def _tail(pet, d, mats, bx, by, bz):
    style = pet.tail
    if style == 'none':
        return []
    L, R = d['tail_len'], d['tail_r']
    if style == 'puff':
        return [B.add_sphere('tail', (bx, by, bz + R * 0.4),
                             (R * 1.5, R * 1.5, R * 1.4), LIMB_SEG, 6,
                             mats['accent'])]
    if style == 'short':
        return [B.add_capsule('tail', (bx, by, bz),
                              (bx - L * 0.34, by, bz + L * 0.30), R, LIMB_SEG,
                              mats['coat'])]
    if style in ('fluffy', 'long'):
        thick = R * (1.9 if style == 'fluffy' else 1.0)
        # Two segments with a slight S so the tail reads as an arc rather than
        # a stick, which matters a lot in the idle pose.
        mid = (bx - L * 0.42, by, bz + L * 0.42)
        tip = (bx - L * 0.62, by, bz + L * 0.86)
        return [B.add_capsule('tail0', (bx, by, bz), mid, thick, LIMB_SEG,
                              mats['coat']),
                B.add_capsule('tail1', mid, tip, thick * 0.72, LIMB_SEG,
                              mats['coat'])]
    if style in ('fan', 'veil'):
        spread = 1.9 if style == 'veil' else 1.2
        t = B.add_sphere('tail', (bx - L * 0.6, by, bz + L * 0.12),
                         (L * 0.62, R * 1.2, L * 0.44 * spread), LIMB_SEG, 6,
                         mats['accent'])
        return [t]
    return []


def _face(pet, d, mats, hx, hy, hz):
    """Eyes, pupils, nose. Oversized on purpose — see module docstring."""
    r = d['head_r']
    out = []
    eye_r = r * 0.34
    # Six spheres for two eyes, and most of each one is buried inside the next.
    # The hidden interiors still cost triangles, so the nested layers run at
    # limb density; the difference is invisible because only the front cap of
    # the iris and pupil is ever on screen.
    for sx in (-1, 1):
        ex = hx + sx * r * 0.42
        ey = hy - r * 0.74
        ez = hz + r * 0.14
        out.append(B.add_sphere(f'eye{sx}', (ex, ey, ez),
                                (eye_r, eye_r * 0.72, eye_r), SEG, RING,
                                mats['eye_white']))
        out.append(B.add_sphere(f'iris{sx}', (ex, ey - eye_r * 0.42, ez),
                                (eye_r * 0.66, eye_r * 0.34, eye_r * 0.66),
                                LIMB_SEG, 5, mats['eye']))
        out.append(B.add_sphere(f'pupil{sx}', (ex, ey - eye_r * 0.60, ez),
                                (eye_r * 0.34, eye_r * 0.22, eye_r * 0.40),
                                LIMB_SEG, 4, mats['pupil']))

    snout_y = hy - r * (0.72 + d['snout'] * 1.2)
    if pet.species in ('cat', 'dog', 'rabbit'):
        out.append(B.add_sphere('muzzle', (hx, hy - r * 0.72, hz - r * 0.34),
                                (r * 0.46, d['snout'] * 1.5, r * 0.32),
                                SEG, RING, mats['muzzle']))
    out.append(B.add_sphere('nose', (hx, snout_y, hz - r * 0.26),
                            (r * 0.15, r * 0.11, r * 0.11), SEG, RING,
                            mats['nose']))
    return out


def _legs(pet, d, mats):
    if d['leg_len'] <= 0:
        return []
    out = []
    L, R, S = d['leg_len'], d['leg_r'], d['stance']
    hip_z = L
    for i, (fx, sx) in enumerate(((d['body_len'] * 0.30, -1),
                                  (d['body_len'] * 0.30, 1),
                                  (-d['body_len'] * 0.30, -1),
                                  (-d['body_len'] * 0.30, 1))):
        top = (fx, sx * S, hip_z)
        knee = (fx, sx * S, hip_z * 0.48)
        foot = (fx, sx * S, 0.0)
        out.append(B.add_capsule(f'leg{i}a', top, knee, R, LIMB_SEG, mats['coat']))
        out.append(B.add_capsule(f'leg{i}b', knee, foot, R * 0.86, LIMB_SEG,
                                 mats['coat']))
        out.append(B.add_sphere(f'paw{i}', (fx + 0.012, sx * S, R * 0.7),
                                (R * 1.3, R * 1.5, R * 0.9), LIMB_SEG, 5,
                                mats['accent']))
    return out


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def _materials(pet):
    return {
        'coat': B.make_material(f'{pet.id}_coat', pet.coat_hex, 'fur'
                                if pet.species in ('cat', 'dog', 'rabbit')
                                else ('feather' if pet.species == 'bird' else 'scale')),
        'accent': B.make_material(f'{pet.id}_accent', P.COAT[pet.accent],
                                  'fur' if pet.species in ('cat', 'dog', 'rabbit')
                                  else 'feather'),
        'muzzle': B.make_material(f'{pet.id}_muzzle',
                                  P.lighten(pet.coat_hex, 0.34), 'fur'),
        'eye_white': B.make_material('eye_white', '#FFFBF2', 'glass'),
        'eye': B.make_material(f'{pet.id}_eye', pet.eye_hex, 'glass'),
        'pupil': B.make_material('pupil', '#1A1128', 'glass'),
        'nose': B.make_material(f'{pet.id}_nose', P.COAT['blush']
                                if pet.species != 'dog' else P.INK, 'nose'),
        'beak': B.make_material(f'{pet.id}_beak', P.SUNNY_DEEP, 'scale'),
    }


def build_quadruped(pet):
    """Cat / dog / rabbit. Also the base for birds, with legs shortened."""
    d = _dims(pet)
    mats = _materials(pet)
    parts = []

    bz = d['leg_len'] + d['body_r'] * 0.80
    parts.append(B.add_sphere('body', (0, 0, bz),
                              (d['body_len'] * 0.56, d['body_r'], d['body_r'] * 0.96),
                              SEG, RING, mats['coat']))
    parts.append(B.add_sphere('chest', (d['body_len'] * 0.26, 0, bz + d['body_r'] * 0.06),
                              (d['body_r'] * 0.86, d['body_r'] * 0.92,
                               d['body_r'] * 0.90), SEG, RING, mats['coat']))

    hx = d['body_len'] * 0.46 + d['neck'] * 0.5
    hz = bz + d['body_r'] * 0.52 + d['head_r'] * 0.42
    parts.append(B.add_capsule('neck', (d['body_len'] * 0.30, 0, bz + d['body_r'] * 0.3),
                               (hx, 0, hz), d['body_r'] * 0.50, SEG,
                               mats['coat']))
    parts.append(B.add_sphere('head', (hx, 0, hz),
                              (d['head_r'], d['head_r'] * 0.94, d['head_r']),
                              SEG, RING, mats['coat']))

    parts += _legs(pet, d, mats)
    parts += _ears(pet, d, mats, hx, 0, hz)
    parts += _face(pet, d, mats, hx, 0, hz)
    parts += _tail(pet, d, mats, -d['body_len'] * 0.52, 0, bz + d['body_r'] * 0.34)
    return parts, d


def build_bird(pet):
    d = _dims(pet)
    mats = _materials(pet)
    parts = []
    bz = d['leg_len'] + d['body_r'] * 0.9

    parts.append(B.add_sphere('body', (0, 0, bz),
                              (d['body_r'] * 0.94, d['body_r'] * 0.86,
                               d['body_len'] * 0.78), SEG, RING, mats['coat']))
    parts.append(B.add_sphere('belly', (0, -d['body_r'] * 0.24, bz - d['body_r'] * 0.18),
                              (d['body_r'] * 0.72, d['body_r'] * 0.66,
                               d['body_len'] * 0.56), SEG, RING, mats['accent']))
    for sx in (-1, 1):
        w = B.add_sphere(f'wing{sx}', (sx * d['body_r'] * 0.80, 0, bz),
                         (d['body_r'] * 0.28, d['body_r'] * 0.62,
                          d['body_len'] * 0.60), SEG, RING, mats['coat'])
        w.rotation_euler = (0, math.radians(sx * -8), 0)
        parts.append(w)

    hz = bz + d['body_len'] * 0.70 + d['head_r'] * 0.30
    parts.append(B.add_sphere('head', (0, 0, hz),
                              (d['head_r'], d['head_r'] * 0.94, d['head_r']),
                              SEG, RING, mats['coat']))
    parts += _face(pet, d, mats, 0, 0, hz)
    # beak replaces the mammal nose
    parts.append(B.add_cone('beak', (0, -d['head_r'] * 0.70, hz - d['head_r'] * 0.10),
                            (0, -d['head_r'] * 1.42, hz - d['head_r'] * 0.20),
                            d['head_r'] * 0.28, SEG, mats['beak']))
    for i, sx in enumerate((-1, 1)):
        parts.append(B.add_capsule(f'leg{i}', (sx * d['stance'], 0, d['leg_len']),
                                   (sx * d['stance'], 0, 0), d['leg_r'], 8,
                                   mats['beak']))
    parts += _tail(pet, d, mats, 0, 0, bz - d['body_len'] * 0.62)
    return parts, d


def build_fish(pet):
    d = _dims(pet)
    mats = _materials(pet)
    parts = []
    bz = d['height']

    parts.append(B.add_sphere('body', (0, 0, bz),
                              (d['body_len'] * 0.62, d['body_r'] * 0.52,
                               d['body_r'] * 1.10), SEG, RING, mats['coat']))
    # dorsal + pectoral fins, flattened spheres so they stay one smooth mass
    dor = B.add_sphere('dorsal', (0, 0, bz + d['body_r'] * 1.05),
                       (d['body_len'] * 0.28, d['body_r'] * 0.06,
                        d['body_r'] * 0.52), 10, 6, mats['accent'])
    parts.append(dor)
    for sx in (-1, 1):
        f = B.add_sphere(f'fin{sx}', (0, sx * d['body_r'] * 0.42, bz - d['body_r'] * 0.2),
                         (d['body_len'] * 0.20, d['body_r'] * 0.34,
                          d['body_r'] * 0.06), 10, 6, mats['accent'])
        f.rotation_euler = (math.radians(sx * 18), 0, 0)
        parts.append(f)

    t = B.add_sphere('tail', (-d['body_len'] * 0.70, 0, bz),
                     (d['tail_len'] * 0.70, d['body_r'] * 0.05,
                      d['body_r'] * 0.90), 10, 6, mats['accent'])
    parts.append(t)

    hx = d['body_len'] * 0.40
    for sx in (-1, 1):
        er = d['head_r'] * 0.46
        parts.append(B.add_sphere(f'eye{sx}', (hx, sx * d['body_r'] * 0.40, bz + d['body_r'] * 0.22),
                                  (er, er, er), SEG, RING, mats['eye_white']))
        parts.append(B.add_sphere(f'pupil{sx}', (hx + er * 0.30, sx * d['body_r'] * 0.52,
                                                 bz + d['body_r'] * 0.22),
                                  (er * 0.5, er * 0.5, er * 0.5), SEG, RING,
                                  mats['pupil']))
    return parts, d


# ---------------------------------------------------------------------------
# Rig
# ---------------------------------------------------------------------------

def rig_for(pet, d):
    """Skeleton matched to the built geometry.

    Deliberately small — 10 to 14 bones. Mobile GPUs pay for every bone in the
    skinning matrix palette, and a stylised pet with big soft masses gets
    nothing from a dense spine.
    """
    rig = B.Rig(f'{pet.id}_rig')
    if pet.species == 'fish':
        bz = d['height']
        rig.bone('root', (0, 0, 0), (0, 0, bz * 0.5))
        rig.bone('spine', (d['body_len'] * 0.4, 0, bz),
                 (0, 0, bz), 'root')
        rig.bone('tail', (0, 0, bz),
                 (-d['body_len'] * 0.9, 0, bz), 'spine', connect=True)
        rig.bone('head', (d['body_len'] * 0.4, 0, bz),
                 (d['body_len'] * 0.75, 0, bz), 'spine')
        return rig.build()

    bz = d['leg_len'] + d['body_r'] * 0.80
    hx = d['body_len'] * 0.46 + d['neck'] * 0.5
    hz = bz + d['body_r'] * 0.52 + d['head_r'] * 0.42

    rig.bone('root', (0, 0, 0), (0, 0, bz * 0.4))
    rig.bone('hips', (-d['body_len'] * 0.30, 0, bz), (0, 0, bz), 'root')
    rig.bone('spine', (0, 0, bz), (d['body_len'] * 0.30, 0, bz), 'hips',
             connect=True)
    rig.bone('neck', (d['body_len'] * 0.30, 0, bz), (hx, 0, hz), 'spine',
             connect=True)
    rig.bone('head', (hx, 0, hz), (hx + d['head_r'] * 0.9, 0, hz), 'neck',
             connect=True)

    if pet.ears != 'none':
        for sx, tag in ((-1, 'L'), (1, 'R')):
            rig.bone(f'ear{tag}', (hx + sx * d['head_r'] * 0.5, 0, hz + d['head_r'] * 0.7),
                     (hx + sx * d['head_r'] * 0.8, 0, hz + d['head_r'] * 1.5),
                     'head')

    if d['leg_len'] > 0:
        S = d['stance']
        for i, (fx, sx, tag) in enumerate((
                (d['body_len'] * 0.30, -1, 'FL'), (d['body_len'] * 0.30, 1, 'FR'),
                (-d['body_len'] * 0.30, -1, 'BL'), (-d['body_len'] * 0.30, 1, 'BR'))):
            parent = 'spine' if fx > 0 else 'hips'
            rig.bone(f'leg{tag}', (fx, sx * S, d['leg_len']),
                     (fx, sx * S, d['leg_len'] * 0.48), parent)
            rig.bone(f'foot{tag}', (fx, sx * S, d['leg_len'] * 0.48),
                     (fx, sx * S, 0), f'leg{tag}', connect=True)

    if pet.tail != 'none':
        rig.bone('tail', (-d['body_len'] * 0.52, 0, bz + d['body_r'] * 0.34),
                 (-d['body_len'] * 0.52 - d['tail_len'] * 0.6, 0,
                  bz + d['body_r'] * 0.34 + d['tail_len'] * 0.5), 'hips')
    return rig.build()


# ---------------------------------------------------------------------------
# Animation
# ---------------------------------------------------------------------------
#
# Clips are authored as sparse keyframes on a small set of bones and let
# Blender's interpolation do the rest. Every cycle's first and last frame are
# identical so Godot can loop it without a visible pop.

LEGS = ('FL', 'FR', 'BL', 'BR')
#: Diagonal pairs move together — the standard quadruped trot. Getting this
#: wrong (adjacent legs in phase) reads as a limp even to people who could not
#: say why.
LEG_PHASE = {'FL': 0.0, 'BR': 0.0, 'FR': 0.5, 'BL': 0.5}


def _has(arm, name):
    return name in arm.pose.bones


def anim_idle(arm, pet):
    act = B.new_action(arm, 'idle')
    n = 60
    for f in range(0, n + 1, 10):
        t = f / n
        breathe = math.sin(t * 2 * math.pi) * 2.2
        pose = {
            'spine': {'rot': (0, breathe * 0.5, 0)},
            'head': {'rot': (0, math.sin(t * 2 * math.pi + 0.6) * 2.6, 0)},
        }
        if _has(arm, 'tail'):
            pose['tail'] = {'rot': (math.sin(t * 4 * math.pi) * 9.0, 0, 0)}
        for side in ('L', 'R'):
            if _has(arm, f'ear{side}'):
                pose[f'ear{side}'] = {
                    'rot': (0, math.sin(t * 2 * math.pi + 1.2) * 4.0, 0)}
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_walk(arm, pet):
    act = B.new_action(arm, 'walk')
    n = 24
    for f in range(0, n + 1, 4):
        t = f / n
        pose = {
            'spine': {'rot': (0, math.sin(t * 4 * math.pi) * 3.0, 0)},
            'head': {'rot': (0, math.sin(t * 4 * math.pi + 0.9) * 3.4, 0)},
        }
        for tag in LEGS:
            if not _has(arm, f'leg{tag}'):
                continue
            ph = (t + LEG_PHASE[tag]) % 1.0
            swing = math.sin(ph * 2 * math.pi) * 26.0
            lift = max(0.0, math.sin(ph * 2 * math.pi)) * 18.0
            pose[f'leg{tag}'] = {'rot': (0, swing, 0)}
            if _has(arm, f'foot{tag}'):
                pose[f'foot{tag}'] = {'rot': (0, -lift, 0)}
        if _has(arm, 'tail'):
            pose['tail'] = {'rot': (math.sin(t * 4 * math.pi) * 14.0, 0, 0)}
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_run(arm, pet):
    act = B.new_action(arm, 'run')
    n = 16
    for f in range(0, n + 1, 4):
        t = f / n
        bound = math.sin(t * 2 * math.pi)
        pose = {
            'root': {'loc': (0, 0, max(0.0, bound) * 0.05)},
            'spine': {'rot': (0, bound * 9.0, 0)},
            'head': {'rot': (0, -bound * 5.0, 0)},
        }
        for tag in LEGS:
            if not _has(arm, f'leg{tag}'):
                continue
            ph = (t + (0.0 if tag in ('FL', 'FR') else 0.35)) % 1.0
            pose[f'leg{tag}'] = {'rot': (0, math.sin(ph * 2 * math.pi) * 44.0, 0)}
        if _has(arm, 'tail'):
            pose['tail'] = {'rot': (0, -14.0 - bound * 8.0, 0)}
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_happy(arm, pet):
    """Bounce with a tail wag. Played on purchase and on petting."""
    act = B.new_action(arm, 'happy')
    n = 30
    for f in range(0, n + 1, 5):
        t = f / n
        hop = abs(math.sin(t * 3 * math.pi))
        pose = {
            'root': {'loc': (0, 0, hop * 0.075)},
            'spine': {'rot': (0, -hop * 8.0, 0)},
            'head': {'rot': (0, -hop * 12.0, 0)},
        }
        if _has(arm, 'tail'):
            pose['tail'] = {'rot': (math.sin(t * 10 * math.pi) * 26.0, -12.0, 0)}
        for side in ('L', 'R'):
            if _has(arm, f'ear{side}'):
                pose[f'ear{side}'] = {'rot': (0, -hop * 16.0, 0)}
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_interact(arm, pet):
    """Head tilt and lean toward the camera — the 'notice you' beat."""
    act = B.new_action(arm, 'interact')
    n = 40
    keys = [(0, 0.0), (10, 1.0), (26, 1.0), (40, 0.0)]
    for f, amt in keys:
        pose = {
            'head': {'rot': (18.0 * amt, -10.0 * amt, 0)},
            'neck': {'rot': (0, -6.0 * amt, 0)},
        }
        if _has(arm, 'tail'):
            pose['tail'] = {'rot': (0, -10.0 * amt, 0)}
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_swim(arm, pet):
    act = B.new_action(arm, 'swim')
    n = 30
    for f in range(0, n + 1, 5):
        t = f / n
        pose = {
            'spine': {'rot': (0, 0, math.sin(t * 2 * math.pi) * 5.0)},
            'tail': {'rot': (0, 0, math.sin(t * 2 * math.pi + 1.1) * 22.0)},
            'head': {'rot': (0, 0, math.sin(t * 2 * math.pi + 2.0) * 6.0)},
        }
        B.set_pose(arm, f + 1, pose)
    return act, n


QUAD_CLIPS = (anim_idle, anim_walk, anim_run, anim_happy, anim_interact)
FISH_CLIPS = (anim_swim, anim_happy, anim_interact)


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def build_pet(pet, out_dir, lods=True):
    B.reset_scene()

    if pet.species == 'fish':
        parts, d = build_fish(pet)
    elif pet.species == 'bird':
        parts, d = build_bird(pet)
    else:
        parts, d = build_quadruped(pet)

    mesh = B.join(parts, f'{pet.id}_mesh')
    B.smooth(mesh, levels=1)
    B.fit_to_budget(mesh, 'pet')
    B.uv_project(mesh)

    arm = rig_for(pet, d)
    B.select_only([mesh, arm])
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    clips = FISH_CLIPS if pet.species == 'fish' else QUAD_CLIPS
    made = []
    for fn in clips:
        act, n = fn(arm, pet)
        made.append(act.name)

    B.clear_pose(arm)

    tris = B.tri_count(mesh)
    exported = []

    out_dir = Path(out_dir)
    path = out_dir / f'{pet.id}.glb'
    B.export_glb(path, [mesh, arm])
    B.report('pet', pet.id, path, tris)
    exported.append(path)

    if lods:
        for i, ratio in enumerate(catalog.LOD_DECIMATE[1:], start=1):
            lod = B.make_lod(mesh, ratio, f'{pet.id}_LOD{i}')
            lpath = out_dir / f'{pet.id}_LOD{i}.glb'
            B.export_glb(lpath, [lod])
            B.report('pet', f'{pet.id}_LOD{i}', lpath, B.tri_count(lod))
            bpy.data.objects.remove(lod, do_unlink=True)
            exported.append(lpath)

    print(f'CLIPS|{pet.id}|{",".join(made)}')
    return exported


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = Path(argv[0]) if argv else Path('assets/pets')
    only = argv[1] if len(argv) > 1 and argv[1] != 'all' else None

    pets = [catalog.pet(only)] if only else catalog.PETS
    print(f'BUILD|pets|{len(pets)}')
    for p in pets:
        try:
            build_pet(p, out_dir)
        except Exception as exc:  # keep going; one bad pet must not kill a build
            import traceback
            traceback.print_exc()
            print(f'FAIL|{p.id}|{exc}')
        B.purge()
    print('BUILD|pets|done')


if __name__ == '__main__':
    main()
