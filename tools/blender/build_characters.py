"""Procedural humanoid meshes, rigs and animation clips.

Run through gen_3d.py:

    python tools/gen_3d.py --only characters
    python tools/gen_3d.py --only characters --pet staff_sales

Everyone in this game — the player, four staff roles and four customer ages —
is the same mesh topology, the same 19-bone rig and the same animation library.
A child is not a separate model; it is `age='child'`, which is a set of
proportion multipliers in `catalog.AGE_PROPORTIONS`. That is what makes a cast
of ten affordable on mobile, and what lets an eleventh be added by appending a
row to the catalog.

**Built in A-pose, not T-pose.** Arms hang at about 40 degrees from vertical.
A T-pose binds slightly more predictably with automatic weights, but it puts
the shoulder deltoid at a full 90-degree extreme, so every idle and walk pose
is a large rotation away from bind and the shoulder collapses. A-pose sits near
the middle of the range the animations actually use.

Cartoon proportions, not anatomy: an adult here is about 5.2 heads tall against
a real 7.5, and the age read comes almost entirely from head size relative to
body height rather than from overall scale.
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

SEG = 9
RING = 6
LIMB_SEG = 8

#: Adult standing height in metres before age scaling.
BASE_HEIGHT = 1.70

#: Heads-tall for a stylised adult. Real humans are 7.5; going anywhere near
#: that makes the head too small to carry an expression at phone size.
HEADS_TALL = 5.2

#: Arm angle from vertical, degrees. See module docstring.
A_POSE = 40.0


# ---------------------------------------------------------------------------
# Proportions
# ---------------------------------------------------------------------------

def _dims(ch):
    age = catalog.AGE_PROPORTIONS[ch.age]
    build = catalog.BUILD_PROPORTIONS[ch.build]

    h = BASE_HEIGHT * age['height']
    head_h = (h / HEADS_TALL) * age['head']
    head_r = head_h * 0.5

    d = dict(
        height=h,
        head_r=head_r,
        neck_r=head_r * 0.34,
        # Landmark heights as fractions of total height. These are the numbers
        # that make a silhouette read as a person; everything else hangs off
        # them.
        hip_z=h * 0.50,
        chest_z=h * 0.70,
        shoulder_z=h * 0.78,
        neck_z=h * 0.82,
        head_z=h - head_r,
        # Chunkier than life. A realistically proportioned limb next to a head
        # this size reads as a stick figure, and the first pass looked exactly
        # like one.
        torso_r=h * 0.125 * build['width'] * age['torso'],
        torso_d=h * 0.092 * build['depth'] * age['torso'],
        hip_r=h * 0.126 * build['width'],
        shoulder_w=h * 0.128 * build['width'],
        arm_r=h * 0.050 * build['width'],
        leg_r=h * 0.064 * build['width'],
        limb=age['limb'],
    )
    d['hand_r'] = d['arm_r'] * 1.25
    d['foot_l'] = h * 0.075
    return d


def _arm_points(d, sx):
    """Shoulder, elbow, wrist in world space for one side, in A-pose."""
    a = math.radians(A_POSE)
    sh = (sx * d['shoulder_w'], 0.0, d['shoulder_z'])
    upper = (d['height'] * 0.165) * d['limb']
    lower = (d['height'] * 0.155) * d['limb']
    el = (sh[0] + math.sin(a) * upper * sx,
          0.0,
          sh[2] - math.cos(a) * upper)
    wr = (el[0] + math.sin(a * 0.72) * lower * sx,
          0.0,
          el[2] - math.cos(a * 0.72) * lower)
    return sh, el, wr


def _leg_points(d, sx):
    hip = (sx * d['hip_r'] * 0.52, 0.0, d['hip_z'])
    knee = (sx * d['hip_r'] * 0.50, 0.0, d['hip_z'] * 0.50)
    ankle = (sx * d['hip_r'] * 0.48, 0.0, d['leg_r'] * 0.9)
    return hip, knee, ankle


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

def _materials(ch):
    return {
        'skin': B.make_material(f'{ch.id}_skin', ch.skin, 'skin'),
        'hair': B.make_material(f'{ch.id}_hair', ch.hair, 'fur'),
        'outfit': B.make_material(f'{ch.id}_outfit', ch.outfit, 'fabric'),
        'accent': B.make_material(f'{ch.id}_accent', ch.accent, 'fabric'),
        'shoe': B.make_material(f'{ch.id}_shoe', P.COCOA, 'matte'),
        'eye': B.make_material('char_eye', '#1A1128', 'glass'),
        'eye_white': B.make_material('char_eye_white', '#FFFBF2', 'glass'),
    }


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------

def _hair(ch, d, mats):
    """Hair as a shell over the skull, plus a style-specific mass."""
    out = []
    r = d['head_r']
    z = d['head_z']
    style = ch.hair_style

    if style == 'cap':
        out.append(B.add_sphere('cap', (0, 0, z + r * 0.16),
                                (r * 1.06, r * 1.06, r * 0.78), SEG, RING,
                                mats['accent']))
        # peak
        out.append(B.add_sphere('peak', (0, -r * 0.92, z + r * 0.10),
                                (r * 0.62, r * 0.52, r * 0.12), LIMB_SEG, 5,
                                mats['accent']))
        return out

    # Skull cap common to every hairstyle.
    out.append(B.add_sphere('hair', (0, r * 0.06, z + r * 0.12),
                            (r * 1.05, r * 1.05, r * 0.92), SEG, RING,
                            mats['hair']))
    if style == 'short':
        pass
    elif style == 'bob':
        out.append(B.add_sphere('bob', (0, r * 0.16, z - r * 0.34),
                                (r * 1.10, r * 1.02, r * 0.72), SEG, RING,
                                mats['hair']))
    elif style == 'ponytail':
        out.append(B.add_capsule('tail', (0, r * 0.86, z + r * 0.10),
                                 (0, r * 1.35, z - r * 0.95), r * 0.30,
                                 LIMB_SEG, mats['hair']))
    elif style == 'bun':
        out.append(B.add_sphere('bun', (0, r * 0.90, z + r * 0.52),
                                (r * 0.44, r * 0.44, r * 0.44), LIMB_SEG, 5,
                                mats['hair']))
    return out


def _face(d, mats):
    out = []
    r = d['head_r']
    z = d['head_z']
    eye_r = r * 0.24
    for sx in (-1, 1):
        ex = sx * r * 0.38
        out.append(B.add_sphere(f'eye{sx}', (ex, -r * 0.80, z + r * 0.06),
                                (eye_r, eye_r * 0.62, eye_r), LIMB_SEG, 5,
                                mats['eye_white']))
        out.append(B.add_sphere(f'pupil{sx}', (ex, -r * 0.92, z + r * 0.06),
                                (eye_r * 0.52, eye_r * 0.34, eye_r * 0.58),
                                LIMB_SEG, 4, mats['eye']))
    out.append(B.add_sphere('nose', (0, -r * 0.96, z - r * 0.12),
                            (r * 0.11, r * 0.10, r * 0.10), LIMB_SEG, 5,
                            mats['skin']))
    return out


def _outfit(ch, d, mats):
    """Role-specific clothing, built as thin shells over the torso."""
    out = []
    role = ch.role
    if role in ('sales', 'manager'):
        # apron / blazer front panel
        out.append(B.add_sphere('apron', (0, -d['torso_d'] * 0.52,
                                          d['hip_z'] + (d['chest_z'] - d['hip_z']) * 0.45),
                                (d['torso_r'] * 0.86,
                                 d['torso_d'] * 0.30,
                                 (d['chest_z'] - d['hip_z']) * 0.72),
                                SEG, RING, mats['accent']))
    elif role == 'groomer':
        out.append(B.add_sphere('smock', (0, 0, d['hip_z'] +
                                          (d['chest_z'] - d['hip_z']) * 0.5),
                                (d['torso_r'] * 1.06, d['torso_d'] * 1.08,
                                 (d['chest_z'] - d['hip_z']) * 0.80),
                                SEG, RING, mats['accent']))
    elif role == 'cleaner':
        # high-vis band across the chest
        out.append(B.add_sphere('band', (0, 0, d['chest_z'] - d['head_r'] * 0.20),
                                (d['torso_r'] * 1.04, d['torso_d'] * 1.06,
                                 d['head_r'] * 0.22), SEG, RING, mats['accent']))
    return out


def build_body(ch):
    d = _dims(ch)
    mats = _materials(ch)
    parts = []

    # -- torso: hips, waist, chest as three stacked masses ------------------
    parts.append(B.add_sphere('hips', (0, 0, d['hip_z']),
                              (d['hip_r'], d['torso_d'] * 1.02, d['hip_r'] * 0.82),
                              SEG, RING, mats['outfit']))
    parts.append(B.add_sphere('waist', (0, 0, (d['hip_z'] + d['chest_z']) * 0.5),
                              (d['torso_r'] * 0.90, d['torso_d'] * 0.92,
                               (d['chest_z'] - d['hip_z']) * 0.56),
                              SEG, RING, mats['outfit']))
    parts.append(B.add_sphere('chest', (0, 0, d['chest_z']),
                              (d['torso_r'] * 1.04, d['torso_d'], d['torso_r'] * 0.80),
                              SEG, RING, mats['outfit']))

    # -- head ---------------------------------------------------------------
    parts.append(B.add_capsule('neck', (0, 0, d['neck_z'] - d['head_r'] * 0.20),
                               (0, 0, d['head_z'] - d['head_r'] * 0.55),
                               d['neck_r'], LIMB_SEG, mats['skin']))
    parts.append(B.add_sphere('head', (0, 0, d['head_z']),
                              (d['head_r'] * 0.94, d['head_r'] * 0.92, d['head_r']),
                              SEG, RING, mats['skin']))
    parts += _face(d, mats)
    parts += _hair(ch, d, mats)

    # -- arms ---------------------------------------------------------------
    for sx in (-1, 1):
        sh, el, wr = _arm_points(d, sx)
        parts.append(B.add_sphere(f'shoulder{sx}', sh,
                                  (d['arm_r'] * 1.30,) * 3, LIMB_SEG, 5,
                                  mats['outfit']))
        parts.append(B.add_capsule(f'upperarm{sx}', sh, el, d['arm_r'],
                                   LIMB_SEG, mats['outfit']))
        parts.append(B.add_capsule(f'forearm{sx}', el, wr, d['arm_r'] * 0.86,
                                   LIMB_SEG, mats['skin']))
        parts.append(B.add_sphere(f'hand{sx}', wr,
                                  (d['hand_r'], d['hand_r'] * 0.62,
                                   d['hand_r'] * 1.05), LIMB_SEG, 5,
                                  mats['skin']))

    # -- legs ---------------------------------------------------------------
    for sx in (-1, 1):
        hip, knee, ankle = _leg_points(d, sx)
        parts.append(B.add_capsule(f'thigh{sx}', hip, knee, d['leg_r'],
                                   LIMB_SEG, mats['outfit']))
        parts.append(B.add_capsule(f'shin{sx}', knee, ankle, d['leg_r'] * 0.84,
                                   LIMB_SEG, mats['outfit']))
        parts.append(B.add_sphere(f'foot{sx}',
                                  (ankle[0], -d['foot_l'] * 0.30, d['leg_r'] * 0.62),
                                  (d['leg_r'] * 0.96, d['foot_l'] * 0.62,
                                   d['leg_r'] * 0.60), LIMB_SEG, 5,
                                  mats['shoe']))

    parts += _outfit(ch, d, mats)
    return parts, d


# ---------------------------------------------------------------------------
# Rig
# ---------------------------------------------------------------------------

def rig_for(ch, d):
    """19 bones. Enough for readable body language, cheap enough for mobile.

    No fingers, no toes, no twist bones. At the scale these characters appear
    on screen a hand is four pixels wide, and every extra bone costs skinning
    matrix palette space on the phones this has to run on.
    """
    rig = B.Rig(f'{ch.id}_rig')
    rig.bone('root', (0, 0, 0), (0, 0, d['hip_z'] * 0.35))
    rig.bone('hips', (0, 0, d['hip_z']),
             (0, 0, (d['hip_z'] + d['chest_z']) * 0.5), 'root')
    rig.bone('spine', (0, 0, (d['hip_z'] + d['chest_z']) * 0.5),
             (0, 0, d['chest_z']), 'hips', connect=True)
    rig.bone('chest', (0, 0, d['chest_z']), (0, 0, d['neck_z']), 'spine',
             connect=True)
    rig.bone('neck', (0, 0, d['neck_z']),
             (0, 0, d['head_z'] - d['head_r'] * 0.5), 'chest', connect=True)
    rig.bone('head', (0, 0, d['head_z'] - d['head_r'] * 0.5),
             (0, 0, d['head_z'] + d['head_r']), 'neck', connect=True)

    for sx, tag in ((-1, 'L'), (1, 'R')):
        sh, el, wr = _arm_points(d, sx)
        rig.bone(f'shoulder{tag}', (0, 0, d['shoulder_z']), sh, 'chest')
        rig.bone(f'upperarm{tag}', sh, el, f'shoulder{tag}', connect=True)
        rig.bone(f'forearm{tag}', el, wr, f'upperarm{tag}', connect=True)
        rig.bone(f'hand{tag}', wr,
                 (wr[0], wr[1], wr[2] - d['hand_r'] * 1.6), f'forearm{tag}',
                 connect=True)

        hip, knee, ankle = _leg_points(d, sx)
        rig.bone(f'thigh{tag}', hip, knee, 'hips')
        rig.bone(f'shin{tag}', knee, ankle, f'thigh{tag}', connect=True)
        rig.bone(f'foot{tag}', ankle,
                 (ankle[0], ankle[1] - d['foot_l'], ankle[2]), f'shin{tag}',
                 connect=True)
    return rig.build()


# ---------------------------------------------------------------------------
# Animation
# ---------------------------------------------------------------------------
#
# Every cycle's first and last keyframe match so Godot loops it without a pop.
# Arms and legs run in opposition — the contralateral gait. Swinging the same
# side arm and leg together reads as deeply wrong even to viewers who cannot
# name what they are seeing.

def _sym(pose, bone, rot_l, rot_r):
    pose[f'{bone}L'] = {'rot': rot_l}
    pose[f'{bone}R'] = {'rot': rot_r}


def anim_idle(arm, ch):
    act = B.new_action(arm, 'idle')
    n = 72
    for f in range(0, n + 1, 8):
        t = f / n
        b = math.sin(t * 2 * math.pi)
        pose = {
            'root': {'loc': (0, 0, b * 0.006)},
            'spine': {'rot': (b * 1.6, 0, 0)},
            'chest': {'rot': (b * 1.2, 0, 0)},
            'head': {'rot': (math.sin(t * 2 * math.pi + 0.8) * 2.2, 0,
                             math.sin(t * math.pi) * 2.0)},
        }
        _sym(pose, 'upperarm', (b * 2.2, 0, 3.0), (b * 2.2, 0, -3.0))
        _sym(pose, 'forearm', (b * 1.4, 0, 0), (b * 1.4, 0, 0))
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_walk(arm, ch):
    act = B.new_action(arm, 'walk')
    n = 32
    for f in range(0, n + 1, 4):
        t = f / n
        s = math.sin(t * 2 * math.pi)
        c = math.cos(t * 2 * math.pi)
        pose = {
            # Two bobs per stride — the body rises on each leg's mid-stance.
            'root': {'loc': (0, 0, abs(math.sin(t * 2 * math.pi)) * 0.022)},
            'hips': {'rot': (0, 0, s * 4.0)},
            'chest': {'rot': (2.0, 0, -s * 5.0)},
            'head': {'rot': (-1.5, 0, s * 2.0)},
        }
        _sym(pose, 'thigh', (s * 26.0, 0, 0), (-s * 26.0, 0, 0))
        _sym(pose, 'shin', (max(0.0, -s) * 34.0, 0, 0),
             (max(0.0, s) * 34.0, 0, 0))
        _sym(pose, 'foot', (max(0.0, c) * 12.0, 0, 0),
             (max(0.0, -c) * 12.0, 0, 0))
        _sym(pose, 'upperarm', (-s * 22.0, 0, 4.0), (s * 22.0, 0, -4.0))
        _sym(pose, 'forearm', (max(0.0, -s) * 20.0 + 8.0, 0, 0),
             (max(0.0, s) * 20.0 + 8.0, 0, 0))
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_run(arm, ch):
    act = B.new_action(arm, 'run')
    n = 20
    for f in range(0, n + 1, 4):
        t = f / n
        s = math.sin(t * 2 * math.pi)
        pose = {
            'root': {'loc': (0, 0, abs(math.sin(t * 2 * math.pi)) * 0.05)},
            'hips': {'rot': (6.0, 0, s * 6.0)},
            'spine': {'rot': (10.0, 0, 0)},   # forward lean
            'chest': {'rot': (6.0, 0, -s * 8.0)},
            'head': {'rot': (-12.0, 0, 0)},
        }
        _sym(pose, 'thigh', (s * 46.0, 0, 0), (-s * 46.0, 0, 0))
        _sym(pose, 'shin', (max(0.0, -s) * 62.0, 0, 0),
             (max(0.0, s) * 62.0, 0, 0))
        _sym(pose, 'upperarm', (-s * 42.0, 0, 6.0), (s * 42.0, 0, -6.0))
        _sym(pose, 'forearm', (52.0, 0, 0), (52.0, 0, 0))
        B.set_pose(arm, f + 1, pose)
    return act, n


def _hold(arm, name, keys, pose_fn):
    """Author a one-shot clip from (frame, amount) keys."""
    act = B.new_action(arm, name)
    last = keys[-1][0]
    for f, amt in keys:
        B.set_pose(arm, f + 1, pose_fn(amt))
    return act, last


def anim_interact(arm, ch):
    def pose(a):
        p = {
            'spine': {'rot': (a * 8.0, 0, 0)},
            'head': {'rot': (a * 10.0, 0, 0)},
        }
        p['upperarmR'] = {'rot': (-a * 62.0, 0, -a * 14.0)}
        p['forearmR'] = {'rot': (a * 30.0, 0, 0)}
        p['handR'] = {'rot': (a * 12.0, 0, 0)}
        return p
    return _hold(arm, 'interact', [(0, 0.0), (12, 1.0), (30, 1.0), (46, 0.0)],
                 pose)


def anim_happy(arm, ch):
    def pose(a):
        p = {
            'root': {'loc': (0, 0, a * 0.10)},
            'spine': {'rot': (-a * 8.0, 0, 0)},
            'head': {'rot': (-a * 12.0, 0, 0)},
        }
        _sym(p, 'upperarm', (-a * 150.0, 0, a * 18.0),
             (-a * 150.0, 0, -a * 18.0))
        _sym(p, 'forearm', (-a * 24.0, 0, 0), (-a * 24.0, 0, 0))
        _sym(p, 'thigh', (a * 16.0, 0, 0), (a * 16.0, 0, 0))
        return p
    return _hold(arm, 'happy',
                 [(0, 0.0), (8, 1.0), (16, 0.55), (24, 1.0), (38, 0.0)], pose)


def anim_sad(arm, ch):
    def pose(a):
        p = {
            'root': {'loc': (0, 0, -a * 0.035)},
            'spine': {'rot': (a * 14.0, 0, 0)},
            'chest': {'rot': (a * 10.0, 0, 0)},
            'head': {'rot': (a * 26.0, 0, 0)},
        }
        _sym(p, 'upperarm', (a * 14.0, 0, -a * 6.0), (a * 14.0, 0, a * 6.0))
        return p
    return _hold(arm, 'sad', [(0, 0.0), (18, 1.0), (54, 1.0), (72, 0.0)], pose)


def anim_buy(arm, ch):
    """Reach out, hand over, nod. Used at the register."""
    def pose(a):
        p = {
            'spine': {'rot': (a * 6.0, 0, 0)},
            'head': {'rot': (a * 14.0, 0, 0)},
        }
        p['upperarmR'] = {'rot': (-a * 74.0, 0, -a * 10.0)}
        p['forearmR'] = {'rot': (a * 18.0, 0, 0)}
        return p
    return _hold(arm, 'buy', [(0, 0.0), (14, 1.0), (26, 1.0), (42, 0.0)], pose)


def anim_look_around(arm, ch):
    act = B.new_action(arm, 'look_around')
    n = 72
    for f in range(0, n + 1, 9):
        t = f / n
        turn = math.sin(t * 2 * math.pi) * 34.0
        B.set_pose(arm, f + 1, {
            'head': {'rot': (math.sin(t * 4 * math.pi) * 4.0, 0, turn)},
            'chest': {'rot': (0, 0, turn * 0.28)},
        })
    return act, n


def anim_pick_pet(arm, ch):
    """Crouch and reach down — the customer choosing an animal."""
    def pose(a):
        p = {
            'root': {'loc': (0, 0, -a * 0.16)},
            'spine': {'rot': (a * 22.0, 0, 0)},
            'head': {'rot': (a * 16.0, 0, 0)},
        }
        _sym(p, 'thigh', (-a * 46.0, 0, 0), (-a * 46.0, 0, 0))
        _sym(p, 'shin', (a * 62.0, 0, 0), (a * 62.0, 0, 0))
        _sym(p, 'upperarm', (-a * 44.0, 0, 0), (-a * 44.0, 0, 0))
        _sym(p, 'forearm', (a * 26.0, 0, 0), (a * 26.0, 0, 0))
        return p
    return _hold(arm, 'pick_pet',
                 [(0, 0.0), (16, 1.0), (40, 1.0), (58, 0.0)], pose)


def anim_pay(arm, ch):
    def pose(a):
        p = {'head': {'rot': (a * 10.0, 0, 0)}}
        p['upperarmR'] = {'rot': (-a * 58.0, 0, -a * 22.0)}
        p['forearmR'] = {'rot': (a * 34.0, 0, 0)}
        p['handR'] = {'rot': (0, a * 40.0, 0)}
        return p
    return _hold(arm, 'pay', [(0, 0.0), (12, 1.0), (24, 1.0), (38, 0.0)], pose)


def anim_celebrate(arm, ch):
    act = B.new_action(arm, 'celebrate')
    n = 48
    for f in range(0, n + 1, 6):
        t = f / n
        hop = abs(math.sin(t * 3 * math.pi))
        wave = math.sin(t * 6 * math.pi)
        # Arms ramp up over the first fifth and back down over the last fifth
        # rather than snapping to a held pose. Written as a constant -150 the
        # clip began and ended with the arms already up, so blending into it
        # from idle teleported them.
        raise_amt = min(1.0, t / 0.20, max(0.0, (1.0 - t) / 0.20))
        pose = {
            'root': {'loc': (0, 0, hop * 0.085)},
            'spine': {'rot': (-hop * 6.0, 0, 0)},
            'head': {'rot': (-hop * 10.0, 0, wave * 5.0)},
        }
        _sym(pose, 'upperarm',
             (-150.0 * raise_amt, 0, (16.0 + wave * 10.0) * raise_amt),
             (-150.0 * raise_amt, 0, (-16.0 - wave * 10.0) * raise_amt))
        _sym(pose, 'forearm', (-20.0 * raise_amt, 0, 0),
             (-20.0 * raise_amt, 0, 0))
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_leave(arm, ch):
    """A walk with the head turned back — reads as departing, not passing."""
    act = B.new_action(arm, 'leave')
    n = 32
    for f in range(0, n + 1, 4):
        t = f / n
        s = math.sin(t * 2 * math.pi)
        pose = {
            'root': {'loc': (0, 0, abs(s) * 0.020)},
            'hips': {'rot': (0, 0, s * 4.0)},
            'chest': {'rot': (2.0, 0, -s * 5.0)},
            'head': {'rot': (0, 0, -22.0 + s * 3.0)},
        }
        _sym(pose, 'thigh', (s * 22.0, 0, 0), (-s * 22.0, 0, 0))
        _sym(pose, 'shin', (max(0.0, -s) * 30.0, 0, 0),
             (max(0.0, s) * 30.0, 0, 0))
        _sym(pose, 'upperarm', (-s * 18.0, 0, 4.0), (s * 18.0, 0, -4.0))
        B.set_pose(arm, f + 1, pose)
    return act, n


def anim_work(arm, ch):
    """Repetitive two-handed task at waist height — stocking, grooming, tidying."""
    act = B.new_action(arm, 'work')
    n = 40
    for f in range(0, n + 1, 5):
        t = f / n
        s = math.sin(t * 2 * math.pi)
        pose = {
            'spine': {'rot': (12.0 + s * 4.0, 0, 0)},
            'chest': {'rot': (6.0, 0, s * 6.0)},
            'head': {'rot': (14.0, 0, s * 4.0)},
        }
        _sym(pose, 'upperarm', (-52.0 - s * 12.0, 0, 10.0),
             (-52.0 + s * 12.0, 0, -10.0))
        _sym(pose, 'forearm', (40.0 + s * 16.0, 0, 0), (40.0 - s * 16.0, 0, 0))
        B.set_pose(arm, f + 1, pose)
    return act, n


#: Clip name -> builder. The role's list in `catalog` selects from this, so a
#: clip named there but missing here fails loudly at build rather than at
#: runtime.
CLIP_BUILDERS = {
    'idle': anim_idle, 'walk': anim_walk, 'run': anim_run,
    'interact': anim_interact, 'happy': anim_happy, 'sad': anim_sad,
    'buy': anim_buy, 'look_around': anim_look_around,
    'pick_pet': anim_pick_pet, 'pay': anim_pay, 'celebrate': anim_celebrate,
    'leave': anim_leave, 'work': anim_work,
}


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def build_character(ch, out_dir, lods=True):
    B.reset_scene()

    parts, d = build_body(ch)
    mesh = B.join(parts, f'{ch.id}_mesh')
    B.smooth(mesh, levels=1)
    B.fit_to_budget(mesh, 'character')
    B.uv_project(mesh)

    arm = rig_for(ch, d)
    B.select_only([mesh, arm])
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    # Every character carries idle even when its role list omits it: the
    # AnimationTree falls back to idle after any one-shot clip.
    wanted = list(dict.fromkeys(('idle',) + tuple(ch.anims)))
    made, missing = [], []
    for name in wanted:
        fn = CLIP_BUILDERS.get(name)
        if fn is None:
            missing.append(name)
            continue
        act, _ = fn(arm, ch)
        made.append(act.name)
    if missing:
        print(f'FAIL|{ch.id}|no builder for clips: {",".join(missing)}')

    B.clear_pose(arm)

    out_dir = Path(out_dir)
    tris = B.tri_count(mesh)
    path = out_dir / f'{ch.id}.glb'
    B.export_glb(path, [mesh, arm])
    B.report('character', ch.id, path, tris)

    if lods:
        for i, ratio in enumerate(catalog.LOD_DECIMATE[1:], start=1):
            lod = B.make_lod(mesh, ratio, f'{ch.id}_LOD{i}')
            lpath = out_dir / f'{ch.id}_LOD{i}.glb'
            B.export_glb(lpath, [lod])
            B.report('character', f'{ch.id}_LOD{i}', lpath, B.tri_count(lod))
            bpy.data.objects.remove(lod, do_unlink=True)

    print(f'CLIPS|{ch.id}|{",".join(made)}')
    return path


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = Path(argv[0]) if argv else Path('assets/characters')
    only = argv[1] if len(argv) > 1 and argv[1] != 'all' else None

    chars = [c for c in catalog.CHARACTERS if c.id == only] if only \
        else catalog.CHARACTERS
    if only and not chars:
        print(f'FAIL|{only}|not in catalog')

    print(f'BUILD|characters|{len(chars)}')
    for c in chars:
        try:
            build_character(c, out_dir)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print(f'FAIL|{c.id}|{exc}')
        B.purge()
    print('BUILD|characters|done')


if __name__ == '__main__':
    main()
