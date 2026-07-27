"""Brand and UI surfaces: app icon, logo, buttons, panels, splash.

Everything here goes through the same SVG → height → shade path as the icons,
so a button and a pet are lit by one rig. The differences are in intent:

* **App icon** is drawn to survive being cropped. Android masks it to a circle,
  a squircle or a rounded square depending on the launcher, so the mark sits
  inside the 66% safe circle with the background art doing the rest. Adaptive
  icons ship as separate background and foreground layers because the launcher
  parallaxes them against each other.
* **Buttons and panels** use the shallow `PANEL` settings. A button that is as
  volumetric as a pet competes with the pet, and label text placed on a deeply
  shaded surface stops being readable.
* **Nine-patch panels** are exported at a single generous size with their
  stretch margins recorded in `ui_metrics.json`, rather than at every size the
  layout might need.
"""

from __future__ import annotations

import json

from . import catalog, palette as P
from . import raster, shade
from . import svgkit as S

#: Android adaptive icons reserve the outer ~28% for masking and parallax.
#: 66% of the full canvas is the documented safe diameter.
ADAPTIVE_SAFE = 0.66


# ---------------------------------------------------------------------------
# Brand mark
# ---------------------------------------------------------------------------

def _paw(g, cx, cy, s, color, mat='plastic'):
    g.ellipse(cx, cy + 0.30 * s, 0.52 * s, 0.42 * s,
              fill=S.Grad.lit(color), h=S.Dome(0.46, 0.94, 0.30), mat=mat)
    for dx, dy, r in ((-0.46, -0.30, 0.19), (-0.16, -0.50, 0.21),
                      (0.16, -0.50, 0.21), (0.46, -0.30, 0.19)):
        g.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * 1.14,
                  fill=S.Grad.lit(color), h=S.Sphere(0.44, 0.96), mat=mat)


def _house_paw(d, size, inset=1.0):
    """The brand mark: a paw sitting inside a rounded shop roof.

    One readable mass at 48 px — a roof silhouette with a paw punched through
    it. Anything more literal (a whole shopfront, an animal) turns to mush at
    launcher size.
    """
    c = size / 2
    s = size * 0.30 * inset
    g = d.group(mat='plastic')

    # roof
    g.path(f'M {c - s * 1.30},{c - s * 0.10} L {c},{c - s * 1.32} '
           f'L {c + s * 1.30},{c - s * 0.10} Z',
           fill=S.Grad.lit(P.TANGERINE), h=S.Dome(0.34, 0.98, 0.30))
    # body
    g.squircle(c, c + s * 0.52, s * 1.06, s * 0.80, 3.6,
               fill=S.Grad.lit(P.CREAM, 0.08, 0.20),
               h=S.Bevel(0.40, 0.92, 0.74), mat='matte')
    _paw(g, c, c + s * 0.46, s * 1.30, P.TANGERINE_DEEP)
    return d


def build_app_icon(root, rep, ss):
    """Full-bleed icon plus the two adaptive layers Android wants."""
    out = []

    # Full-bleed 512 for stores and for project.godot's config/icon.
    d = S.Doc(512, 512, bg=None)
    bgg = d.group(mat='ui_solid')
    bgg.squircle(256, 256, 250, 250, 4.0,
                 fill=S.Grad([(0.0, P.SUNNY_LIGHT), (0.55, P.TANGERINE),
                              (1.0, P.TANGERINE_DEEP)], 118.0),
                 h=S.Bevel(0.46, 1.0, 0.86))
    _house_paw(d, 512, inset=0.88)
    img = shade.render_doc(d, 512, shade.HERO, ss=ss)
    out.append(raster.save_png(img, root / 'assets' / 'ui' / 'app_icon.png'))

    # Adaptive background: flat brand gradient, no mark. The launcher may
    # translate this layer independently, so anything drawn here can slide out
    # of frame.
    db = S.Doc(432, 432)
    gb = db.group(mat='ui_solid')
    gb.rect(0, 0, 432, 432, 0,
            fill=S.Grad([(0.0, P.SUNNY_LIGHT), (0.6, P.TANGERINE),
                         (1.0, P.TANGERINE_DEEP)], 118.0),
            h=S.Ramp(0.55, 0.75, 118.0))
    imgb = shade.render_doc(db, 432, shade.PANEL, ss=ss)
    out.append(raster.save_png(imgb, root / 'assets' / 'ui' / 'icon_background.png'))

    # Adaptive foreground: mark only, transparent, inside the safe circle.
    df = S.Doc(432, 432)
    _house_paw(df, 432, inset=ADAPTIVE_SAFE * 1.28)
    imgf = shade.render_doc(df, 432, shade.HERO, ss=ss)
    out.append(raster.save_png(imgf, root / 'assets' / 'ui' / 'icon_foreground.png'))

    # Play Store listing icon.
    out.append(raster.save_png(img, root / 'store' / 'icon_512.png'))

    for p in out:
        rep.add(p)
    return out


def build_logo(root, rep, ss):
    """Wordmark lockup for the title screen and the store banner."""
    W, H = 1024, 420
    d = S.Doc(W, H)
    g = d.group(mat='plastic')

    # Mark on the left, generous clear space, then the wordmark plate.
    _paw(g, 190, 210, 210, P.TANGERINE)

    plate = d.group(mat='ui_solid')
    plate.squircle(640, 210, 300, 120, 4.0,
                   fill=S.Grad.lit(P.CREAM, 0.06, 0.16),
                   h=S.Bevel(0.42, 0.94, 0.80), mat='matte')

    # The wordmark itself is set in engine with the game font rather than
    # baked here: baking type into a bitmap makes it impossible to localise,
    # and this project ships Turkish first with more to follow.
    bar = d.group(mat='plastic')
    for i, col in enumerate((P.TANGERINE, P.MINT, P.SKY)):
        bar.rect(420 + i * 150, 300, 120, 22, 11, fill=S.Grad.lit(col),
                 h=S.Dome(0.5, 0.92, 0.4))

    img = shade.render_doc(d, (W, H), shade.HERO, ss=ss)
    p = raster.save_png(img, root / 'assets' / 'ui' / 'logo.png')
    rep.add(p)
    rep.add(raster.save_png(img, root / 'store' / 'logo.png'))
    return p


# ---------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------

#: Button variants. `depth` is how far the face sits above the base; the
#: pressed state reuses the same geometry with the face dropped, which is what
#: makes the two frames read as one object rather than two drawings.
BUTTONS = [
    ('primary', P.TANGERINE, P.TEXT_ON_BRAND),
    ('secondary', P.MINT, P.TEXT_ON_BRAND),
    ('info', P.SKY, P.CREAM),
    ('premium', P.GRAPE, P.CREAM),
    ('danger', P.DANGER, P.CREAM),
    ('neutral', P.PUTTY, P.INK),
]

BTN_W, BTN_H = 512, 208
NINE_PATCH_MARGIN = 72


def _button_doc(color, pressed=False, disabled=False):
    d = S.Doc(BTN_W, BTN_H)
    g = d.group(mat='ui_solid')

    base = P.darken(color, 0.42)
    face = P.mix(color, P.STONE, 0.72) if disabled else color

    # Shadow plate: the darker slab the face sits on. Visible only along the
    # bottom edge, which is what sells the button as a physical key.
    g.squircle(BTN_W / 2, BTN_H / 2 + 14, 236, 82, 4.0,
               fill=S.Grad.lit(base, 0.06, 0.26), h=S.Bevel(0.30, 0.60, 0.80))

    drop = 12 if pressed else 0
    g.squircle(BTN_W / 2, BTN_H / 2 - 8 + drop, 232, 76, 4.0,
               fill=S.Grad([(0.0, P.lighten(face, 0.26)), (0.5, face),
                            (1.0, P.darken(face, 0.16))], 100.0),
               h=S.Bevel(0.62 if pressed else 0.72, 1.0, 0.82))

    # Top gloss, albedo only.
    g.squircle(BTN_W / 2, BTN_H / 2 - 34 + drop, 196, 26, 3.0,
               fill=P.CREAM, h=None, opacity=0.10 if pressed else 0.20)
    return d


def build_buttons(root, rep, ss):
    made = []
    for name, color, _fg in BUTTONS:
        for state, kw in (('normal', {}), ('pressed', dict(pressed=True)),
                          ('disabled', dict(disabled=True))):
            d = _button_doc(color, **kw)
            img = shade.render_doc(d, (BTN_W, BTN_H), shade.PANEL, ss=ss)
            p = raster.save_png(
                img, root / 'assets' / 'ui' / 'buttons' / f'btn_{name}_{state}.png')
            rep.add(p)
            made.append(p)
    return made


def build_panels(root, rep, ss):
    """Frosted panels for dialogs, cards and the HUD tray."""
    made = []
    variants = [
        ('glass', P.CREAM, 0.86, 'ui_glass'),
        ('card', P.IVORY, 1.0, 'ui_solid'),
        ('dark', P.INK, 0.92, 'ui_glass'),
    ]
    W = H = 512
    for name, color, alpha, mat in variants:
        d = S.Doc(W, H)
        g = d.group(mat=mat)
        g.squircle(W / 2, H / 2, 236, 236, 4.0,
                   fill=S.Grad.lit(color, 0.10, 0.14),
                   h=S.Bevel(0.44, 0.92, 0.88), opacity=alpha)
        # Inner hairline: a lighter inset edge reads as thickness in glass.
        g.squircle(W / 2, H / 2, 224, 224, 4.0, fill=None,
                   stroke=P.lighten(color, 0.45), stroke_w=3,
                   h=S.Flat(0.94), opacity=0.55)
        img = shade.render_doc(d, (W, H), shade.PANEL, ss=ss)
        p = raster.save_png(img, root / 'assets' / 'ui' / 'panels' / f'panel_{name}.png')
        rep.add(p)
        made.append(p)
    return made


def build_splash(root, rep, ss):
    W, H = 1080, 1920
    d = S.Doc(W, H)
    bg = d.group(mat='ui_solid')
    bg.rect(0, 0, W, H, 0,
            fill=S.Grad([(0.0, P.CREAM), (0.55, P.IVORY), (1.0, P.SAND)], 100.0),
            h=S.Ramp(0.5, 0.62, 100.0))
    _house_paw(d, W, inset=1.05)
    img = shade.render_doc(d, (W, H), shade.HERO, ss=1)
    p = raster.save_png(img, root / 'assets' / 'ui' / 'splash.png')
    rep.add(p)
    return p


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def build(rep, root, ss=2, jobs=1):
    build_app_icon(root, rep, ss)
    build_logo(root, rep, ss)
    build_buttons(root, rep, ss)
    build_panels(root, rep, ss)
    build_splash(root, rep, ss)

    metrics = {
        'button': {
            'size': [BTN_W, BTN_H],
            'nine_patch_margin': NINE_PATCH_MARGIN,
            'variants': [b[0] for b in BUTTONS],
            'text_color': {b[0]: P.to_hex(b[2]) for b in BUTTONS},
        },
        'panel': {'size': [512, 512], 'nine_patch_margin': 96,
                  'variants': ['glass', 'card', 'dark']},
        'app_icon': {'full_bleed': 512, 'adaptive': 432,
                     'safe_fraction': ADAPTIVE_SAFE},
    }
    mp = root / 'assets' / 'ui' / 'ui_metrics.json'
    mp.write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    rep.add(mp)
