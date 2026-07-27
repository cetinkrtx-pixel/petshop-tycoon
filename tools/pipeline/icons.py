"""Icon drawings.

One function per icon, registered by the `@icon` decorator under the same key
`catalog.ICONS` uses. Each receives a group to draw into and the icon's base
colour, and works on a 512-unit square with content kept inside a 96-unit
margin so nothing clips when the shader adds a contour and contact shadow.

Two rules run through all of them:

* **Chunky silhouettes.** These have to survive 48 px. Thin strokes and small
  interior detail vanish at that size, so forms are built from few, fat, well
  separated masses. If an icon is unreadable as a solid black blob it will be
  unreadable in the HUD.
* **Height is the detail.** Rather than drawing highlights and shadows, shapes
  carry a height profile and the shader lights them. A pupil is `h=None`
  because it is a marking; a coin rim is `Sphere` because it is geometry.
"""

from __future__ import annotations

import math

from . import palette as P
from . import svgkit as S

SIZE = 512
C = SIZE / 2  # centre

_REGISTRY = {}

#: Used by the few icons that depict a person. Kept here rather than pulled
#: from catalog.SKIN_TONES to avoid a circular import; it is that list's first
#: entry and qc.py asserts they still match.
SKIN_DEFAULT = '#F2C9A0'


def icon(key):
    def deco(fn):
        _REGISTRY[key] = fn
        return fn
    return deco


def draw(key, group, color):
    """Dispatch to a registered drawing. Raises for unknown keys."""
    if key not in _REGISTRY:
        raise KeyError(f'no drawing registered for icon {key!r}')
    _REGISTRY[key](group, color)


def registered():
    return sorted(_REGISTRY)


# ---------------------------------------------------------------------------
# Shared building blocks
# ---------------------------------------------------------------------------

def _body(g, path_or_shape, color, h=None, **kw):
    """Standard lit body fill: gradient albedo plus a dome height."""
    return g.path(path_or_shape, fill=S.Grad.lit(color),
                  h=h or S.Dome(0.28, 0.95, 0.35), **kw)


def _disc(g, cx, cy, r, color, base=0.22, peak=1.0, **kw):
    return g.circle(cx, cy, r, fill=S.Grad.lit(color),
                    h=S.Sphere(base, peak), **kw)


def _plate(g, cx, cy, rx, ry, color, n=4.0, **kw):
    """Squircle plate — the base of most system icons."""
    return g.squircle(cx, cy, rx, ry, n, fill=S.Grad.lit(color),
                      h=S.Bevel(0.34, 1.0, 0.74), **kw)


def _shine(g, cx, cy, rx, ry, rot=-24, strength=0.5):
    """A specular streak drawn as albedo only — never embossed."""
    g.ellipse(cx, cy, rx, ry, fill=P.CREAM, h=None, opacity=strength,
              transform=f'rotate({rot} {S._n(cx)} {S._n(cy)})')


def _paw_shape(g, cx, cy, s, color, h_pad=None):
    """Four toes and a pad. The game's signature mark."""
    hp = h_pad or S.Dome(0.46, 0.92, 0.3)
    g.ellipse(cx, cy + 0.30 * s, 0.52 * s, 0.42 * s,
              fill=S.Grad.lit(color), h=hp)
    for dx, dy, r in ((-0.46, -0.30, 0.19), (-0.16, -0.50, 0.21),
                      (0.16, -0.50, 0.21), (0.46, -0.30, 0.19)):
        g.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * 1.14,
                  fill=S.Grad.lit(color), h=S.Sphere(0.44, 0.95))


# ---------------------------------------------------------------------------
# Currency
# ---------------------------------------------------------------------------

@icon('coin')
def _coin(g, c):
    g.circle(C, C, 190, fill=S.Grad.lit(P.darken(c, 0.22)), h=S.Sphere(0.24, 0.88),
             mat='gold')
    g.circle(C, C, 154, fill=S.Grad.lit(c, 0.24, 0.18), h=S.Dome(0.72, 1.0, 0.5),
             mat='gold')
    _paw_shape(g, C, C + 8, 150, P.darken(c, 0.30), S.Dome(0.60, 0.78, 0.3))
    _shine(g, C - 70, C - 78, 62, 30, -28, 0.45)


@icon('gem')
def _gem(g, c):
    top, mid, bot = 96, 214, 452
    pts = [(C, top), (C + 150, mid), (C + 92, bot), (C - 92, bot), (C - 150, mid)]
    g.polygon(pts, fill=S.Grad.lit(c, 0.30, 0.26), h=S.Dome(0.30, 1.0, 0.28),
              mat='gem')
    # facets as pure albedo — geometry stays a single readable mass
    g.polygon([(C, top), (C + 150, mid), (C, mid + 26)],
              fill=P.lighten(c, 0.34), h=None, opacity=0.55, mat='gem')
    g.polygon([(C, top), (C - 150, mid), (C, mid + 26)],
              fill=P.darken(c, 0.22), h=None, opacity=0.45, mat='gem')
    g.polygon([(C, mid + 26), (C + 92, bot), (C - 92, bot)],
              fill=P.lighten(c, 0.16), h=None, opacity=0.35, mat='gem')
    _shine(g, C - 54, 186, 30, 14, -34, 0.7)


@icon('heart')
def _heart(g, c):
    d = ('M 256,436 C 150,352 96,290 96,224 C 96,166 140,126 194,126 '
         'C 226,126 250,142 256,166 C 262,142 286,126 318,126 '
         'C 372,126 416,166 416,224 C 416,290 362,352 256,436 Z')
    g.path(d, fill=S.Grad.lit(c, 0.24, 0.24), h=S.Dome(0.26, 1.0, 0.30))
    _shine(g, 190, 196, 46, 26, -30, 0.55)


@icon('ticket')
def _ticket(g, c):
    g.squircle(C, C, 186, 118, 3.4, fill=S.Grad.lit(c), h=S.Bevel(0.34, 1.0, 0.78))
    # The two notches are drawn as low-height cream discs rather than cut out:
    # a real hole would break the silhouette into three pieces and the contact
    # shadow would leak through it.
    for sx in (-1, 1):
        g.circle(C + sx * 186, C, 34, fill=P.CREAM, h=S.Dome(0.0, 0.22, 0.4))
    for i in range(5):
        g.rect(C - 14, C - 74 + i * 34, 28, 14, 7, fill=P.darken(c, 0.34),
               h=None, opacity=0.6)


@icon('star')
def _star(g, c):
    g.path(S.star_path(C, C, 194, 88, 5), fill=S.Grad.lit(c, 0.26, 0.22),
           h=S.Dome(0.24, 1.0, 0.22), mat='gold')
    _shine(g, C - 44, C - 66, 40, 20, -30, 0.55)


# ---------------------------------------------------------------------------
# Shop
# ---------------------------------------------------------------------------

@icon('shop')
def _shop(g, c):
    g.rect(96, 220, 320, 210, 22, fill=S.Grad.lit(P.CREAM, 0.10, 0.22),
           h=S.Bevel(0.40, 0.86, 0.80), mat='matte')
    # awning
    for i in range(5):
        x = 92 + i * 66
        col = c if i % 2 == 0 else P.CREAM
        g.path(f'M {x},146 L {x+66},146 L {x+66},214 Q {x+33},246 {x},214 Z',
               fill=S.Grad.lit(col), h=S.Dome(0.52, 0.96, 0.4))
    g.rect(88, 122, 336, 34, 14, fill=S.Grad.lit(P.darken(c, 0.28)),
           h=S.Bevel(0.5, 1.0, 0.7))
    # door + window
    g.rect(214, 296, 84, 134, 14, fill=S.Grad.lit(P.SKY_DEEP, 0.16, 0.22),
           h=S.Dome(0.30, 0.52, 0.5), mat='glass')
    g.rect(126, 288, 68, 68, 12, fill=S.Grad.lit(P.SKY_LIGHT, 0.20, 0.20),
           h=S.Dome(0.30, 0.50, 0.5), mat='glass')
    g.rect(318, 288, 68, 68, 12, fill=S.Grad.lit(P.SKY_LIGHT, 0.20, 0.20),
           h=S.Dome(0.30, 0.50, 0.5), mat='glass')


@icon('cart')
def _cart(g, c):
    g.polyline([(104, 132), (152, 132), (208, 320), (390, 320)], 30,
               P.darken(c, 0.30), h=S.Cylinder(0.34, 0.86, 0))
    g.path('M 168,176 L 424,176 L 396,296 L 204,296 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.36, 0.92, 0.42))
    for x in (232, 292, 352):
        g.polyline([(x, 186), (x - 8, 286)], 12, P.darken(c, 0.34), h=None,
                   opacity=0.55)
    for x in (238, 368):
        g.circle(x, 392, 38, fill=S.Grad.lit(P.INK, 0.30, 0.10),
                 h=S.Sphere(0.36, 0.92), mat='plastic')
        g.circle(x, 392, 15, fill=P.STONE, h=None)


@icon('cage')
def _cage(g, c):
    g.path('M 128,180 Q 256,86 384,180 L 384,404 L 128,404 Z',
           fill=S.Grad.lit(P.SAND, 0.10, 0.22), h=S.Dome(0.16, 0.40, 0.5),
           mat='matte', opacity=0.55)
    for i in range(7):
        x = 140 + i * 39
        y0 = 180 - (1 - abs(i - 3) / 3.2) * 62
        g.polyline([(x, y0), (x, 404)], 15, c, h=S.Cylinder(0.44, 0.98, 90),
                   mat='metal')
    g.path('M 128,180 Q 256,86 384,180', fill=None, stroke=P.darken(c, 0.18),
           stroke_w=19, h=S.Cylinder(0.44, 0.98, 0), mat='metal')
    g.rect(112, 396, 288, 34, 16, fill=S.Grad.lit(P.darken(c, 0.24)),
           h=S.Bevel(0.5, 1.0, 0.7), mat='metal')


@icon('shelf')
def _shelf(g, c):
    for y in (168, 262, 356):
        g.rect(104, y, 304, 30, 10, fill=S.Grad.lit(c),
               h=S.Bevel(0.44, 1.0, 0.8), mat='wood')
    for x in (104, 378):
        g.rect(x, 150, 30, 262, 10, fill=S.Grad.lit(P.darken(c, 0.18)),
               h=S.Bevel(0.44, 1.0, 0.8), mat='wood')
    for i, col in enumerate((P.TANGERINE, P.MINT, P.SKY)):
        g.rect(158 + i * 62, 196, 46, 66, 10, fill=S.Grad.lit(col),
               h=S.Dome(0.44, 0.88, 0.45), mat='plastic')
    for i, col in enumerate((P.BERRY, P.SUNNY)):
        g.rect(180 + i * 84, 292, 56, 64, 10, fill=S.Grad.lit(col),
               h=S.Dome(0.44, 0.88, 0.45), mat='plastic')


@icon('register')
def _register(g, c):
    g.rect(96, 250, 320, 176, 26, fill=S.Grad.lit(c),
           h=S.Bevel(0.36, 0.94, 0.78))
    g.rect(210, 132, 196, 134, 22, fill=S.Grad.lit(P.darken(c, 0.20)),
           h=S.Bevel(0.44, 0.98, 0.74))
    g.rect(232, 154, 152, 78, 12, fill=S.Grad.lit(P.SKY_DEEP, 0.22, 0.18),
           h=S.Dome(0.40, 0.58, 0.5), mat='glass')
    for r in range(2):
        for cix in range(3):
            g.circle(150 + cix * 58, 306 + r * 58, 20,
                     fill=S.Grad.lit(P.CREAM, 0.08, 0.18),
                     h=S.Sphere(0.52, 0.92), mat='plastic')


@icon('bowl')
def _bowl(g, c):
    g.ellipse(C, 372, 176, 40, fill=S.Grad.lit(P.darken(c, 0.28)),
              h=S.Dome(0.30, 0.60, 0.4), mat='ceramic')
    g.path('M 96,270 Q 256,438 416,270 Z', fill=S.Grad.lit(c),
           h=S.Dome(0.34, 0.92, 0.30), mat='ceramic')
    g.ellipse(C, 270, 160, 46, fill=S.Grad.lit(P.darken(c, 0.34), 0.1, 0.2),
              h=S.Dome(0.62, 0.70, 0.6), mat='ceramic')
    for dx, dy, r in ((-56, 258, 26), (0, 250, 30), (58, 260, 25),
                      (-26, 274, 24), (30, 276, 23)):
        g.circle(C + dx, dy, r, fill=S.Grad.lit(P.COCOA, 0.16, 0.22),
                 h=S.Sphere(0.62, 0.98), mat='matte')


@icon('bone')
def _bone(g, c):
    g.rect(150, 226, 212, 60, 30, fill=S.Grad.lit(c), h=S.Cylinder(0.32, 0.96, 0))
    for sx in (-1, 1):
        x = C + sx * 158
        for dy in (-38, 38):
            g.circle(x, 256 + dy, 52, fill=S.Grad.lit(c), h=S.Sphere(0.30, 1.0))
    _shine(g, 214, 236, 48, 14, -8, 0.45)


@icon('fish_food')
def _fish_food(g, c):
    g.path('M 150,168 L 362,168 L 386,412 L 126,412 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.32, 0.92, 0.55), mat='paper')
    g.rect(140, 148, 232, 38, 10, fill=S.Grad.lit(P.darken(c, 0.26)),
           h=S.Bevel(0.5, 1.0, 0.7), mat='paper')
    g.ellipse(C, 300, 92, 58, fill=P.CREAM, h=None, opacity=0.9)
    g.path('M 226,300 Q 256,262 306,300 Q 256,338 226,300 Z',
           fill=P.COAT['coral'], h=None)
    g.path('M 226,300 L 196,276 L 196,324 Z', fill=P.COAT['coral'], h=None)


@icon('toy_ball')
def _toy_ball(g, c):
    g.circle(C, C, 176, fill=S.Grad.lit(c), h=S.Sphere(0.16, 1.0))
    g.path('M 96,232 Q 256,178 416,232', fill=None, stroke=P.CREAM,
           stroke_w=30, h=None, opacity=0.92)
    g.path('M 96,300 Q 256,354 416,300', fill=None, stroke=P.CREAM,
           stroke_w=30, h=None, opacity=0.92)
    _shine(g, 190, 190, 54, 30, -30, 0.5)


@icon('leash')
def _leash(g, c):
    g.path('M 150,150 C 96,250 150,330 240,330 C 340,330 386,254 336,180',
           fill=None, stroke=P.darken(c, 0.12), stroke_w=34,
           h=S.Cylinder(0.32, 0.94, 0), mat='fabric')
    g.circle(336, 168, 46, fill=None, stroke=S.Grad.lit(P.STONE),
             stroke_w=22, h=S.Cylinder(0.4, 0.96, 0), mat='metal')
    g.ring(240, 372, 76, 26, fill=S.Grad.lit(c), h=S.Cylinder(0.34, 0.96, 0),
           mat='fabric')
    g.circle(240, 448, 26, fill=S.Grad.lit(P.SUNNY), h=S.Sphere(0.4, 0.96),
             mat='gold')


# ---------------------------------------------------------------------------
# Upgrades
# ---------------------------------------------------------------------------

@icon('upgrade')
def _upgrade(g, c):
    g.polygon([(256, 92), (416, 262), (330, 262), (330, 420),
               (182, 420), (182, 262), (96, 262)],
              fill=S.Grad.lit(c), h=S.Dome(0.28, 1.0, 0.34))
    _shine(g, 216, 190, 34, 18, -40, 0.5)


@icon('speed')
def _speed(g, c):
    g.polygon([(286, 82), (162, 274), (250, 274), (216, 430), (356, 232),
               (264, 232)],
              fill=S.Grad.lit(c), h=S.Dome(0.28, 1.0, 0.30))
    for i, y in enumerate((176, 246, 316)):
        g.rect(64, y, 76 - i * 14, 22, 11, fill=P.lighten(c, 0.3), h=None,
               opacity=0.55)


@icon('capacity')
def _capacity(g, c):
    g.path('M 128,190 L 384,190 L 356,412 L 156,412 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.30, 0.92, 0.5))
    g.rect(112, 164, 288, 40, 14, fill=S.Grad.lit(P.darken(c, 0.24)),
           h=S.Bevel(0.5, 1.0, 0.72))
    g.polygon([(256, 226), (330, 306), (292, 306), (292, 374),
               (220, 374), (220, 306), (182, 306)],
              fill=P.CREAM, h=None, opacity=0.9)


@icon('income')
def _income(g, c):
    g.polyline([(112, 372), (206, 268), (286, 328), (404, 168)], 32,
               P.darken(c, 0.16), h=S.Cylinder(0.34, 0.96, 0), mat='gold')
    g.polygon([(404, 154), (416, 244), (330, 200)], fill=S.Grad.lit(c),
              h=S.Dome(0.4, 1.0, 0.3), mat='gold')
    for x, y, r in ((206, 268, 30), (286, 328, 26)):
        g.circle(x, y, r, fill=S.Grad.lit(P.SUNNY_LIGHT),
                 h=S.Sphere(0.46, 1.0), mat='gold')


@icon('staff')
def _staff(g, c):
    g.circle(C, 196, 82, fill=S.Grad.lit(SKIN_DEFAULT),
             h=S.Sphere(0.30, 1.0), mat='skin')
    g.path('M 118,432 Q 128,286 256,286 Q 384,286 394,432 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.30, 0.92, 0.36), mat='fabric')
    g.path('M 216,286 Q 256,330 296,286 L 296,300 Q 256,352 216,300 Z',
           fill=P.CREAM, h=None, opacity=0.85)


@icon('clean')
def _clean(g, c):
    g.polyline([(330, 108), (222, 258)], 30, P.BARK,
               h=S.Cylinder(0.32, 0.94, 30), mat='wood')
    g.path('M 236,238 L 316,296 L 210,436 L 122,372 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.34, 0.94, 0.42), mat='fabric')
    for i in range(4):
        g.circle(150 + i * 26, 300 - i * 8, 16, fill=P.CREAM, h=None,
                 opacity=0.5)


# ---------------------------------------------------------------------------
# Pets
# ---------------------------------------------------------------------------

@icon('pet_cat')
def _pet_cat(g, c):
    for sx in (-1, 1):
        g.path(S.teardrop_path(C + sx * 108, 176, 52, 56, -90 + sx * 20),
               fill=S.Grad.lit(c), h=S.Dome(0.22, 0.78, 0.3), mat='fur')
        g.path(S.teardrop_path(C + sx * 108, 184, 32, 34, -90 + sx * 20),
               fill=P.mix(P.COAT['blush'], c, 0.3), h=None, mat='skin')
    g.ellipse(C, 282, 158, 142, fill=S.Grad.lit(c), h=S.Sphere(0.18, 1.0),
              mat='fur')
    for sx in (-1, 1):
        g.ellipse(C + sx * 40, 344, 54, 42, fill=S.Grad.lit(P.lighten(c, 0.32)),
                  h=S.Dome(0.72, 0.96, 0.3), mat='fur')
        g.ellipse(C + sx * 66, 282, 40, 44, fill='#2A1F3D', h=S.Sphere(0.76, 0.99),
                  mat='glass')
        g.circle(C + sx * 66 - 11, 268, 12, fill='#FFFDF6', h=None, mat='glass')
    g.path(S.catmull_path([(256, 336), (278, 314), (234, 314)], tension=0.9),
           fill=S.Grad.lit(P.COAT['blush']), h=S.Dome(0.86, 1.0, 0.25),
           mat='nose')


@icon('pet_dog')
def _pet_dog(g, c):
    for sx in (-1, 1):
        g.ellipse(C + sx * 148, 268, 48, 96, fill=S.Grad.lit(P.darken(c, 0.16)),
                  h=S.Dome(0.20, 0.70, 0.35), mat='fur')
    g.ellipse(C, 262, 152, 140, fill=S.Grad.lit(c), h=S.Sphere(0.18, 1.0),
              mat='fur')
    g.ellipse(C, 348, 92, 68, fill=S.Grad.lit(P.lighten(c, 0.30)),
              h=S.Dome(0.70, 0.98, 0.30), mat='fur')
    for sx in (-1, 1):
        g.ellipse(C + sx * 60, 258, 34, 38, fill='#2A1F3D', h=S.Sphere(0.76, 0.99),
                  mat='glass')
        g.circle(C + sx * 60 - 10, 246, 10, fill='#FFFDF6', h=None, mat='glass')
    g.ellipse(C, 322, 40, 30, fill=S.Grad.lit(P.INK), h=S.Dome(0.86, 1.0, 0.25),
              mat='nose')
    g.path('M 256,352 Q 256,392 216,392', fill=None, stroke=P.darken(c, 0.5),
           stroke_w=9, h=None)
    g.path('M 256,352 Q 256,392 296,392', fill=None, stroke=P.darken(c, 0.5),
           stroke_w=9, h=None)


@icon('pet_rabbit')
def _pet_rabbit(g, c):
    for sx in (-1, 1):
        g.ellipse(C + sx * 62, 158, 40, 108, fill=S.Grad.lit(c),
                  h=S.Dome(0.22, 0.76, 0.34), mat='fur',
                  transform=f'rotate({sx * 10} {S._n(C + sx * 62)} 158)')
        g.ellipse(C + sx * 62, 164, 22, 84, fill=P.mix(P.COAT['blush'], c, 0.3),
                  h=None, mat='skin',
                  transform=f'rotate({sx * 10} {S._n(C + sx * 62)} 164)')
    g.ellipse(C, 322, 146, 128, fill=S.Grad.lit(c), h=S.Sphere(0.18, 1.0),
              mat='fur')
    for sx in (-1, 1):
        g.ellipse(C + sx * 58, 314, 34, 38, fill='#2A1F3D',
                  h=S.Sphere(0.76, 0.99), mat='glass')
        g.circle(C + sx * 58 - 10, 302, 10, fill='#FFFDF6', h=None, mat='glass')
    g.ellipse(C, 372, 26, 20, fill=S.Grad.lit(P.COAT['blush']),
              h=S.Dome(0.86, 1.0, 0.25), mat='nose')
    for sx in (-1, 1):
        g.rect(C + sx * 22 - 14, 392, 28, 44, 12,
               fill=P.CREAM, h=S.Dome(0.7, 0.9, 0.3), mat='matte')


@icon('pet_bird')
def _pet_bird(g, c):
    g.blob([(150, 300), (110, 372), (168, 420), (216, 356)],
           fill=S.Grad.lit(P.darken(c, 0.18)), h=S.Dome(0.24, 0.72, 0.3),
           mat='feather')
    g.ellipse(C + 10, 300, 130, 148, fill=S.Grad.lit(c), h=S.Sphere(0.18, 1.0),
              mat='feather')
    g.ellipse(C + 16, 336, 82, 96, fill=S.Grad.lit(P.COAT['cream']),
              h=S.Dome(0.72, 0.94, 0.35), mat='feather')
    g.path(S.teardrop_path(C, 168, 30, 52, -94), fill=S.Grad.lit(P.SUNNY),
           h=S.Dome(0.3, 0.8, 0.3), mat='feather')
    for sx in (-1, 1):
        g.circle(C + 10 + sx * 44, 250, 30, fill='#2A1F3D',
                 h=S.Sphere(0.74, 0.99), mat='glass')
        g.circle(C + 10 + sx * 44 - 9, 240, 9, fill='#FFFDF6', h=None,
                 mat='glass')
    g.path(S.catmull_path([(266, 316), (296, 278), (236, 278)], tension=0.85),
           fill=S.Grad.lit(P.SUNNY_DEEP), h=S.Dome(0.84, 1.0, 0.22),
           mat='scale')


@icon('pet_fish')
def _pet_fish(g, c):
    g.blob([(146, 256), (86, 176), (72, 256), (86, 336)],
           fill=S.Grad.lit(P.mix(c, P.BERRY, 0.35)), h=S.Dome(0.22, 0.66, 0.3),
           mat='scale')
    g.ellipse(288, 256, 148, 116, fill=S.Grad.lit(c), h=S.Sphere(0.18, 1.0),
              mat='scale')
    g.blob([(276, 142), (338, 158), (248, 178)],
           fill=S.Grad.lit(P.mix(c, P.SUNNY, 0.3)), h=S.Dome(0.3, 0.7, 0.3),
           mat='scale')
    for i in range(3):
        for j in range(3):
            g.circle(266 + i * 44, 224 + j * 38 + (i % 2) * 19, 19,
                     fill=P.lighten(c, 0.24), h=None, opacity=0.3)
    g.circle(372, 230, 32, fill='#FFFDF6', h=S.Sphere(0.78, 1.0), mat='glass')
    g.circle(376, 232, 19, fill='#2A1F3D', h=None, mat='glass')
    g.circle(368, 222, 9, fill='#FFFFFF', h=None, mat='glass')


@icon('paw')
def _paw(g, c):
    _paw_shape(g, C, C + 20, 300, c)


# ---------------------------------------------------------------------------
# Achievements
# ---------------------------------------------------------------------------

@icon('trophy')
def _trophy(g, c):
    g.path('M 160,116 L 352,116 L 336,246 Q 256,320 176,246 Z',
           fill=S.Grad.lit(c), h=S.Dome(0.30, 1.0, 0.34), mat='gold')
    for sx in (-1, 1):
        g.path(f'M {256 + sx * 158},134 q {sx * 62},10 {sx * 52},70 '
               f'q {-sx * 12},46 {-sx * 62},46',
               fill=None, stroke=S.Grad.lit(c), stroke_w=24,
               h=S.Cylinder(0.36, 0.94, 0), mat='gold')
    g.rect(232, 300, 48, 62, 10, fill=S.Grad.lit(P.darken(c, 0.16)),
           h=S.Cylinder(0.4, 0.94, 90), mat='gold')
    g.rect(168, 356, 176, 34, 12, fill=S.Grad.lit(P.darken(c, 0.22)),
           h=S.Bevel(0.44, 1.0, 0.78), mat='gold')
    g.rect(146, 386, 220, 42, 14, fill=S.Grad.lit(P.COCOA),
           h=S.Bevel(0.44, 1.0, 0.8), mat='wood')
    _shine(g, 206, 168, 34, 18, -32, 0.5)


@icon('medal')
def _medal(g, c):
    for sx in (-1, 1):
        g.polygon([(256, 210), (256 + sx * 76, 96), (256 + sx * 140, 96),
                   (256 + sx * 40, 246)],
                  fill=S.Grad.lit(P.SKY if sx < 0 else P.BERRY),
                  h=S.Dome(0.34, 0.82, 0.5), mat='fabric')
    g.circle(C, 320, 118, fill=S.Grad.lit(P.darken(c, 0.2)),
             h=S.Sphere(0.26, 0.86), mat='metal')
    g.circle(C, 320, 88, fill=S.Grad.lit(c, 0.26, 0.16),
             h=S.Dome(0.70, 1.0, 0.5), mat='metal')
    g.path(S.star_path(C, 320, 54, 24, 5), fill=P.darken(c, 0.34), h=None,
           opacity=0.75)


@icon('crown')
def _crown(g, c):
    g.polygon([(96, 168), (168, 268), (256, 132), (344, 268), (416, 168),
               (392, 372), (120, 372)],
              fill=S.Grad.lit(c), h=S.Dome(0.28, 1.0, 0.34), mat='gold')
    g.rect(108, 366, 296, 46, 16, fill=S.Grad.lit(P.darken(c, 0.20)),
           h=S.Bevel(0.44, 1.0, 0.78), mat='gold')
    for x, col in ((160, P.BERRY), (256, P.MINT), (352, P.SKY)):
        g.circle(x, 322, 26, fill=S.Grad.lit(col), h=S.Sphere(0.44, 1.0),
                 mat='gem')
    for x in (96, 256, 416):
        g.circle(x, 150 if x == 256 else 164, 24, fill=S.Grad.lit(P.CREAM),
                 h=S.Sphere(0.44, 1.0), mat='gem')


@icon('badge')
def _badge(g, c):
    g.path(S.star_path(C, C, 200, 160, 12, -90), fill=S.Grad.lit(P.darken(c, 0.2)),
           h=S.Dome(0.26, 0.84, 0.4), mat='metal')
    g.circle(C, C, 132, fill=S.Grad.lit(c, 0.24, 0.18),
             h=S.Dome(0.70, 1.0, 0.55), mat='metal')
    _paw_shape(g, C, C + 14, 130, P.CREAM, S.Dome(0.78, 0.94, 0.3))


@icon('gift')
def _gift(g, c):
    g.rect(112, 224, 288, 208, 22, fill=S.Grad.lit(c),
           h=S.Bevel(0.34, 0.94, 0.8), mat='paper')
    g.rect(96, 176, 320, 74, 18, fill=S.Grad.lit(P.lighten(c, 0.14)),
           h=S.Bevel(0.42, 1.0, 0.74), mat='paper')
    g.rect(226, 176, 60, 256, 0, fill=S.Grad.lit(P.SUNNY),
           h=S.Cylinder(0.60, 0.98, 90), mat='fabric')
    for sx in (-1, 1):
        g.path(f'M 256,176 C {256 + sx * 20},110 {256 + sx * 118},110 '
               f'{256 + sx * 96},164 C {256 + sx * 74},196 {256 + sx * 26},188 256,176 Z',
               fill=S.Grad.lit(P.SUNNY), h=S.Dome(0.4, 0.92, 0.3), mat='fabric')


# ---------------------------------------------------------------------------
# System
# ---------------------------------------------------------------------------

@icon('settings')
def _settings(g, c):
    teeth = 8
    pts = []
    for i in range(teeth * 2):
        r = 196 if i % 2 == 0 else 152
        a = math.radians(i * 180.0 / teeth - 90)
        pts.append((C + math.cos(a) * r, C + math.sin(a) * r))
    g.blob(pts, tension=0.35, fill=S.Grad.lit(c), h=S.Dome(0.30, 0.94, 0.5),
           mat='metal')
    g.circle(C, C, 72, fill=S.Grad.lit(P.darken(c, 0.30)),
             h=S.Dome(0.16, 0.36, 0.6), mat='metal')


@icon('sound_on')
def _sound_on(g, c):
    g.polygon([(110, 210), (188, 210), (270, 130), (270, 382), (188, 302),
               (110, 302)],
              fill=S.Grad.lit(c), h=S.Dome(0.32, 0.96, 0.4))
    for i, r in enumerate((60, 104, 148)):
        g.path(S.arc_path(288, 256, r, -58, 58, 20),
               fill=S.Grad.lit(P.lighten(c, 0.12 * i)),
               h=S.Cylinder(0.4, 0.9, 0))


@icon('sound_off')
def _sound_off(g, c):
    g.polygon([(110, 210), (188, 210), (270, 130), (270, 382), (188, 302),
               (110, 302)],
              fill=S.Grad.lit(c), h=S.Dome(0.32, 0.96, 0.4))
    for d in ((316, 200, 412, 296), (412, 200, 316, 296)):
        g.polyline([(d[0], d[1]), (d[2], d[3])], 30, P.DANGER,
                   h=S.Cylinder(0.4, 0.96, 0))


@icon('close')
def _close(g, c):
    _plate(g, C, C, 190, 190, c, 4.0, mat='plastic')
    for a, b in (((166, 166), (346, 346)), ((346, 166), (166, 346))):
        g.polyline([a, b], 42, P.CREAM, h=S.Cylinder(0.70, 1.0, 45))


@icon('check')
def _check(g, c):
    _plate(g, C, C, 190, 190, c, 4.0, mat='plastic')
    g.polyline([(150, 268), (222, 340), (366, 186)], 44, P.CREAM,
               h=S.Cylinder(0.70, 1.0, 45))


@icon('plus')
def _plus(g, c):
    _plate(g, C, C, 190, 190, c, 4.0, mat='plastic')
    g.polyline([(C, 156), (C, 356)], 46, P.CREAM, h=S.Cylinder(0.70, 1.0, 90))
    g.polyline([(156, C), (356, C)], 46, P.CREAM, h=S.Cylinder(0.70, 1.0, 0))


@icon('lock')
def _lock(g, c):
    g.path('M 176,236 L 176,180 Q 176,104 256,104 Q 336,104 336,180 L 336,236',
           fill=None, stroke=S.Grad.lit(P.darken(c, 0.12)), stroke_w=42,
           h=S.Cylinder(0.34, 0.94, 0), mat='metal')
    g.rect(126, 226, 260, 208, 34, fill=S.Grad.lit(c),
           h=S.Bevel(0.34, 1.0, 0.76), mat='metal')
    g.circle(C, 314, 32, fill=S.Grad.lit(P.darken(c, 0.36)),
             h=S.Dome(0.16, 0.4, 0.5), mat='metal')
    g.rect(240, 330, 32, 62, 16, fill=S.Grad.lit(P.darken(c, 0.36)),
           h=S.Dome(0.2, 0.44, 0.5), mat='metal')


@icon('info')
def _info(g, c):
    _plate(g, C, C, 190, 190, c, 2.2, mat='plastic')
    g.circle(C, 168, 28, fill=P.CREAM, h=S.Sphere(0.72, 1.0))
    g.rect(226, 226, 60, 156, 30, fill=P.CREAM, h=S.Cylinder(0.70, 1.0, 90))


@icon('ad')
def _ad(g, c):
    g.squircle(C, C, 196, 148, 4.0, fill=S.Grad.lit(c),
               h=S.Bevel(0.34, 1.0, 0.76), mat='plastic')
    g.polygon([(214, 178), (348, 256), (214, 334)], fill=P.CREAM,
              h=S.Dome(0.72, 1.0, 0.3))
    g.circle(178, 256, 26, fill=P.CREAM, h=S.Sphere(0.72, 1.0), opacity=0.55)


# Sanity: catalogue and registry must agree, or a build silently skips icons.
def missing_drawings(catalog_icons):
    return [i.key for i in catalog_icons if i.key not in _REGISTRY]
