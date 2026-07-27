"""Colour and lighting authority for Pet Shop Tycoon.

Art direction: **Premium Mobile 3D Cartoon**. The reference point is a Pixar
short, not a flat-vector mobile game — which in practice means three rules that
every other module in this pipeline obeys:

1. **Nothing is pure.** No #000, no #FFF, no fully saturated primary. Pure
   values read as clip-art the instant they sit next to a shaded surface, and
   pure black smears on OLED. Every "white" here is a warm cream and every
   "black" is a deep plum-ink.

2. **Shadows carry hue.** A grey shadow is the single loudest tell that art was
   composited rather than rendered. Shade poles below lean plum-violet; the
   bounce light leans sky-blue; the terminator between them warms toward
   orange. That three-way split is what `shade.py` reconstructs per pixel.

3. **One light rig, every asset.** A pet, a coin icon and a shop wall are all
   lit by the same key/fill/rim vectors. Unrelated assets therefore still look
   like they were photographed in the same room, which is the actual reason
   AAA mobile art reads as expensive.

The palette is deliberately narrow. Six hues carry the whole game; everything
else is a tint, shade or desaturation of those six. Wide palettes are what make
mobile storefronts look cheap.

`export_gdscript()` mirrors this file into `scripts/palette.gd` so the runtime
never hardcodes a colour that the art pipeline does not know about.
"""

from __future__ import annotations

import math

# ---------------------------------------------------------------------------
# Core hues
# ---------------------------------------------------------------------------

# Brand — warm, friendly, high-value. Tangerine leads because a pet shop wants
# appetite and warmth; mint is the calm counterweight that keeps it from
# reading as a fast-food brand.
TANGERINE = '#FF8A3D'
TANGERINE_LIGHT = '#FFA96B'
TANGERINE_DEEP = '#E8621C'

MINT = '#3ECFB2'
MINT_LIGHT = '#6FE3CB'
MINT_DEEP = '#22A78D'

SKY = '#4FA8F5'
SKY_LIGHT = '#84C4FA'
SKY_DEEP = '#2B7FD0'

SUNNY = '#FFC93C'
SUNNY_LIGHT = '#FFDD7A'
SUNNY_DEEP = '#E0A211'

BERRY = '#FF6B8A'
BERRY_LIGHT = '#FF9AAF'
BERRY_DEEP = '#D63F63'

GRAPE = '#A26BFA'
GRAPE_LIGHT = '#C39CFF'
GRAPE_DEEP = '#7A45D0'

# ---------------------------------------------------------------------------
# Neutrals — the substrate everything sits on
# ---------------------------------------------------------------------------

# Warm creams rather than greys. A "white" UI panel here is #FFF6E9; next to a
# rendered pet it reads as lit paper instead of a hole in the screen.
CREAM = '#FFF6E9'
IVORY = '#FBEEDC'
SAND = '#F0DFC6'
PUTTY = '#DCC7AB'
STONE = '#B9A48C'
BARK = '#8A7663'
COCOA = '#5C4A3D'

# Ink poles. Plum-leaning so shadows stay in the same hue family as the
# violet shade pole used by the shader.
INK = '#2A1F3D'
INK_DEEP = '#1A1128'

# ---------------------------------------------------------------------------
# Lighting poles — consumed directly by shade.py
# ---------------------------------------------------------------------------

#: Key light colour. Warm, slightly yellowed sunlight through a shop window.
KEY_COLOR = (255, 244, 226)

#: Fill/bounce colour. Cool sky light from the opposite side; this is what
#: keeps shadow interiors from going muddy.
FILL_COLOR = (150, 186, 235)

#: Rim/kicker colour. Near-white with a touch of warmth, applied to silhouette
#: edges facing away from the key.
RIM_COLOR = (255, 250, 240)

#: Shade pole — where unlit surfaces converge. Deep plum, never grey.
SHADE_POLE = (58, 42, 78)

#: Ambient occlusion / contact shadow colour. Warmer and browner than the
#: shade pole because contact shadows sit against the floor, not the sky.
AO_COLOR = (62, 40, 52)

#: Subsurface tint. Mixed into the terminator band so thin geometry (ears,
#: paws, fins) glows warm where light wraps through it.
SUBSURFACE = (255, 138, 92)

#: Key direction in screen space, upper-left. Normalised on use.
KEY_DIR = (-0.55, -0.78, 0.62)

#: Fill direction, lower-right and slightly behind.
FILL_DIR = (0.62, 0.42, 0.44)

#: Rim direction, upper-right behind the subject.
RIM_DIR = (0.48, -0.62, -0.55)

# ---------------------------------------------------------------------------
# Semantic roles
# ---------------------------------------------------------------------------

COIN = SUNNY
COIN_DEEP = SUNNY_DEEP
GEM = GRAPE
GEM_DEEP = GRAPE_DEEP
HEART = BERRY

SUCCESS = MINT
WARNING = SUNNY
DANGER = '#FF5C5C'
INFO = SKY

MOOD_HAPPY = MINT
MOOD_NEUTRAL = SUNNY
MOOD_SAD = '#8FA6C4'
MOOD_ANGRY = '#FF5C5C'

TEXT_PRIMARY = INK
TEXT_SECONDARY = '#5B4C72'
TEXT_MUTED = '#8B7CA3'
TEXT_ON_DARK = CREAM
TEXT_ON_BRAND = '#3D1A00'

RARITY = {
    'common': '#9FB0C3',
    'rare': SKY,
    'epic': GRAPE,
    'legendary': '#FFB020',
    'mythic': '#FF5FA2',
}

#: Per-tier signature light. The shop upgrade has to *read* as a different
#: place, and the cheapest way to sell that is to change the colour of the air.
TIER_ACCENT = [
    '#F2A65A',  # 1 Small Pet Shop      — warm tungsten, cosy and a bit dim
    '#4FC3E8',  # 2 Modern Pet Store    — clean retail daylight
    '#5AD6A8',  # 3 Premium Pet Center  — fresh, clinical, well-funded
    '#B98BFF',  # 4 Luxury Animal World — showroom violet, theatrical
]

TIER_AMBIENT = [
    '#4A3324',
    '#1E3A4C',
    '#1C4438',
    '#33204F',
]

# ---------------------------------------------------------------------------
# Fur / feather / scale ramps for the pet roster
# ---------------------------------------------------------------------------

#: Named coat colours. Kept as a shared table so a "ginger" cat and a "ginger"
#: rabbit are literally the same hue — species vary by shape, not by palette,
#: which is what makes a roster look art-directed rather than assembled.
COAT = {
    'cream': '#F6E3C8',
    'ginger': '#F0A15C',
    'chocolate': '#8A5A3C',
    'charcoal': '#4A4458',
    'snow': '#FBF4EA',
    'slate': '#8D9BB0',
    'caramel': '#C98A4B',
    'blush': '#F3C4C0',
    'mint': '#A8DCC9',
    'sky': '#9BC4EE',
    'lilac': '#C2AEE6',
    'sunny': '#FFD979',
    'coral': '#FF9E7D',
    'jade': '#6FBF9A',
    'ruby': '#E0576B',
    'ink': '#3A3348',
}

#: Eye colours. Big expressive eyes are the single most load-bearing feature of
#: this style, so they get their own restricted set — high chroma, mid value.
EYE = {
    'amber': '#F2A03D',
    'emerald': '#3FBF8A',
    'sapphire': '#4A8FE0',
    'hazel': '#A87848',
    'violet': '#9B6FE0',
    'onyx': '#3A3348',
}


# ---------------------------------------------------------------------------
# Colour maths
# ---------------------------------------------------------------------------

def hx(c):
    """Accept '#RRGGBB', '#RGB' or an (r, g, b[, a]) tuple; return (r, g, b)."""
    if isinstance(c, str):
        s = c.lstrip('#')
        if len(s) == 3:
            s = ''.join(ch * 2 for ch in s)
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    return (int(c[0]), int(c[1]), int(c[2]))


def to_hex(c):
    r, g, b = hx(c)
    return f'#{r:02X}{g:02X}{b:02X}'


def mix(a, b, t):
    """Linear blend in sRGB. Fine for tints; `mix_linear` for light maths."""
    t = max(0.0, min(1.0, t))
    ra, ga, ba = hx(a)
    rb, gb, bb = hx(b)
    return (round(ra + (rb - ra) * t),
            round(ga + (gb - ga) * t),
            round(ba + (bb - ba) * t))


def _srgb_to_linear_c(v):
    v /= 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _linear_to_srgb_c(v):
    v = 1.055 * (v ** (1 / 2.4)) - 0.055 if v > 0.0031308 else v * 12.92
    return max(0, min(255, round(v * 255)))


def mix_linear(a, b, t):
    """Blend in linear light. Use when the blend represents actual photons."""
    t = max(0.0, min(1.0, t))
    ca = [_srgb_to_linear_c(v) for v in hx(a)]
    cb = [_srgb_to_linear_c(v) for v in hx(b)]
    return tuple(_linear_to_srgb_c(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))


def lighten(c, k):
    """Toward the cream pole, not toward white — keeps highlights warm."""
    return mix(c, CREAM, k)


def darken(c, k):
    """Toward the plum shade pole, not toward black — keeps shadows alive."""
    return mix(c, SHADE_POLE, k)


def saturate(c, k):
    """k > 1 boosts chroma, k < 1 drains it. Luma-preserving."""
    r, g, b = hx(c)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return tuple(max(0, min(255, round(lum + (v - lum) * k))) for v in (r, g, b))


def hue_shift(c, deg):
    """Rotate hue in HSV without touching S or V.

    Used for the "shadows shift cool, highlights shift warm" trick: shading a
    surface by darkening alone looks like a dimmer switch, whereas a few
    degrees of hue rotation reads as a different light source.
    """
    r, g, b = (v / 255.0 for v in hx(c))
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if d == 0:
        h = 0.0
    elif mx == r:
        h = ((g - b) / d) % 6
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    h = (h * 60.0 + deg) % 360.0
    s = 0.0 if mx == 0 else d / mx
    v = mx
    i = int(h // 60) % 6
    f = h / 60.0 - int(h // 60)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    rgb = [(v, t, p), (q, v, p), (p, v, t),
           (p, q, v), (t, p, v), (v, p, q)][i]
    return tuple(max(0, min(255, round(x * 255))) for x in rgb)


def rgba_css(c, a=1.0):
    r, g, b = hx(c)
    return f'rgba({r},{g},{b},{a:.4f})' if a < 1.0 else f'#{r:02X}{g:02X}{b:02X}'


def normalize3(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return (v[0] / n, v[1] / n, v[2] / n)


def contrast_ratio(a, b):
    """WCAG contrast ratio — used by qc.py to gate UI text colours."""
    def lum(c):
        r, g, bl = (_srgb_to_linear_c(v) for v in hx(c))
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------------------
# Material presets — how a surface responds to the shared light rig
# ---------------------------------------------------------------------------

class Material:
    """Shading response for one class of surface.

    `shade.py` reads these; `bl_common.py` maps the same names onto Blender
    Principled BSDF inputs, so a "fur" surface behaves consistently whether it
    was rendered as a 2D icon or as a 3D mesh in engine.
    """

    __slots__ = ('name', 'spec', 'shine', 'rough', 'sss', 'rim', 'ao', 'fresnel')

    def __init__(self, name, spec, shine, rough, sss, rim, ao, fresnel=0.0):
        self.name = name
        self.spec = spec        # specular intensity
        self.shine = shine      # Blinn-Phong exponent — higher = tighter highlight
        self.rough = rough      # softens the normal map before shading
        self.sss = sss          # subsurface wrap amount at the terminator
        self.rim = rim          # rim light intensity
        self.ao = ao            # ambient occlusion strength
        self.fresnel = fresnel  # extra edge brightening, for glass and liquid

    def as_dict(self):
        return {s: getattr(self, s) for s in self.__slots__}


MATERIALS = {
    # Soft, light-scattering surfaces. High SSS is what sells "this is a warm
    # living animal" rather than "this is a painted statue".
    'fur':      Material('fur',      spec=0.16, shine=12,  rough=1.5, sss=0.55, rim=0.62, ao=0.55),
    'feather':  Material('feather',  spec=0.28, shine=26,  rough=1.0, sss=0.42, rim=0.70, ao=0.50),
    'skin':     Material('skin',     spec=0.22, shine=20,  rough=1.2, sss=0.60, rim=0.55, ao=0.52),
    'scale':    Material('scale',    spec=0.55, shine=54,  rough=0.6, sss=0.30, rim=0.78, ao=0.45, fresnel=0.20),
    'nose':     Material('nose',     spec=0.72, shine=90,  rough=0.4, sss=0.25, rim=0.50, ao=0.40),

    # Hard goods.
    'plastic':  Material('plastic',  spec=0.48, shine=48,  rough=0.7, sss=0.10, rim=0.55, ao=0.48),
    'matte':    Material('matte',    spec=0.14, shine=10,  rough=1.2, sss=0.05, rim=0.35, ao=0.55),
    'metal':    Material('metal',    spec=0.92, shine=120, rough=0.3, sss=0.00, rim=0.90, ao=0.40, fresnel=0.30),
    'gold':     Material('gold',     spec=0.98, shine=150, rough=0.25, sss=0.00, rim=0.95, ao=0.38, fresnel=0.35),
    'gem':      Material('gem',      spec=1.00, shine=180, rough=0.20, sss=0.35, rim=1.00, ao=0.30, fresnel=0.55),
    'glass':    Material('glass',    spec=0.85, shine=140, rough=0.25, sss=0.20, rim=0.95, ao=0.22, fresnel=0.60),
    'water':    Material('water',    spec=0.80, shine=110, rough=0.5, sss=0.40, rim=0.85, ao=0.25, fresnel=0.50),
    'wood':     Material('wood',     spec=0.30, shine=24,  rough=0.9, sss=0.12, rim=0.42, ao=0.58),
    'fabric':   Material('fabric',   spec=0.12, shine=8,   rough=1.6, sss=0.28, rim=0.40, ao=0.60),
    'ceramic':  Material('ceramic',  spec=0.68, shine=76,  rough=0.5, sss=0.18, rim=0.66, ao=0.46),
    'paper':    Material('paper',    spec=0.10, shine=8,   rough=1.3, sss=0.22, rim=0.32, ao=0.50),

    # UI-specific. Flatter on purpose: an icon competing with the 3D scene for
    # depth cues just makes the HUD hard to read.
    'ui_glass': Material('ui_glass', spec=0.55, shine=90,  rough=0.6, sss=0.15, rim=0.80, ao=0.20, fresnel=0.45),
    'ui_solid': Material('ui_solid', spec=0.38, shine=42,  rough=0.8, sss=0.14, rim=0.52, ao=0.38),
}

DEFAULT_MATERIAL = 'ui_solid'


def material(name):
    return MATERIALS.get(name, MATERIALS[DEFAULT_MATERIAL])


# ---------------------------------------------------------------------------
# Godot mirror
# ---------------------------------------------------------------------------

_GD_EXPORT = [
    ('TANGERINE', TANGERINE), ('TANGERINE_LIGHT', TANGERINE_LIGHT),
    ('TANGERINE_DEEP', TANGERINE_DEEP),
    ('MINT', MINT), ('MINT_LIGHT', MINT_LIGHT), ('MINT_DEEP', MINT_DEEP),
    ('SKY', SKY), ('SKY_LIGHT', SKY_LIGHT), ('SKY_DEEP', SKY_DEEP),
    ('SUNNY', SUNNY), ('SUNNY_LIGHT', SUNNY_LIGHT), ('SUNNY_DEEP', SUNNY_DEEP),
    ('BERRY', BERRY), ('GRAPE', GRAPE),
    ('CREAM', CREAM), ('IVORY', IVORY), ('SAND', SAND), ('PUTTY', PUTTY),
    ('STONE', STONE), ('BARK', BARK), ('COCOA', COCOA),
    ('INK', INK), ('INK_DEEP', INK_DEEP),
    ('COIN', COIN), ('GEM', GEM), ('HEART', HEART),
    ('SUCCESS', SUCCESS), ('WARNING', WARNING), ('DANGER', DANGER), ('INFO', INFO),
    ('MOOD_HAPPY', MOOD_HAPPY), ('MOOD_NEUTRAL', MOOD_NEUTRAL),
    ('MOOD_SAD', MOOD_SAD), ('MOOD_ANGRY', MOOD_ANGRY),
    ('TEXT_PRIMARY', TEXT_PRIMARY), ('TEXT_SECONDARY', TEXT_SECONDARY),
    ('TEXT_MUTED', TEXT_MUTED), ('TEXT_ON_DARK', TEXT_ON_DARK),
    ('TEXT_ON_BRAND', TEXT_ON_BRAND),
]


def export_gdscript(path):
    """Write scripts/palette.gd so engine code shares this exact palette."""
    lines = [
        '# GENERATED by tools/pipeline/palette.py — do not edit by hand.',
        '# Re-run: python tools/gen_assets.py --only palette',
        'class_name Palette',
        'extends RefCounted',
        '',
    ]
    for name, value in _GD_EXPORT:
        lines.append(f'const {name} := Color("{to_hex(value)}")')

    lines.append('')
    lines.append('const RARITY := {')
    for k, v in RARITY.items():
        lines.append(f'\t"{k}": Color("{to_hex(v)}"),')
    lines.append('}')

    lines.append('')
    lines.append('const TIER_ACCENT: Array[Color] = [')
    for v in TIER_ACCENT:
        lines.append(f'\tColor("{to_hex(v)}"),')
    lines.append(']')

    lines.append('')
    lines.append('const TIER_AMBIENT: Array[Color] = [')
    for v in TIER_AMBIENT:
        lines.append(f'\tColor("{to_hex(v)}"),')
    lines.append(']')

    lines.append('')
    lines.append('const COAT := {')
    for k, v in COAT.items():
        lines.append(f'\t"{k}": Color("{to_hex(v)}"),')
    lines.append('}')

    lines.append('')
    lines.append('const EYE := {')
    for k, v in EYE.items():
        lines.append(f'\t"{k}": Color("{to_hex(v)}"),')
    lines.append('}')
    lines.append('')

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines), encoding='utf-8')
    return path
