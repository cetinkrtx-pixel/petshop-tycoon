"""The renderer. Flat vector in, Premium 3D Cartoon render out — no API.

This is the module that answers "how do you get a rendered-looking asset
without a render farm or an image model". The answer is that we do actually
render: `svgkit` hands over a per-pixel height field, this module
differentiates it into surface normals and runs a real shading model over them.

The lighting model, in evaluation order:

1. **Normals** from the height field's gradient. `relief` controls how much
   apparent depth a unit of height buys.
2. **Key** — warm directional light from upper-left, standard Lambert.
3. **Subsurface** — a *wrapped* diffuse term tinted orange. Light that wraps
   past the terminator is what makes an ear or a fin look like it has a warm
   interior instead of being a painted shell. This is the single highest-value
   term in the whole model for a game full of animals.
4. **Fill** — cool sky bounce from the opposite side. Without it shadow
   interiors go muddy and the whole frame reads as cheap.
5. **Specular** — Blinn-Phong, per-material exponent.
6. **Rim** — bright kicker along silhouette edges facing away from the key.
   Separates a subject from its background at phone size better than any
   amount of outline.
7. **Occlusion** — cavity darkening from the height field, plus a contact
   shadow cast from the alpha silhouette.
8. **Grade** — bloom, ACES-style filmic tonemap, warm/cool split-tone, dither.

All lighting happens in **linear light**. Doing it in sRGB is the usual reason
hand-rolled shading looks plasticky: mid-tones bunch up and the terminator goes
chalky. The albedo is linearised on entry and the result is encoded back on
exit.

Blur is three box passes rather than a true Gaussian. It is within a percent of
Gaussian by the third pass, it is O(n) via cumulative sums, and it means this
file has no SciPy dependency.
"""

from __future__ import annotations

import numpy as np

from . import palette as P

EPS = 1e-6


# ---------------------------------------------------------------------------
# Colour space
# ---------------------------------------------------------------------------

def srgb_to_linear(x):
    x = np.asarray(x, dtype=np.float32)
    return np.where(x <= 0.04045, x / 12.92,
                    np.power((x + 0.055) / 1.055, 2.4)).astype(np.float32)


def linear_to_srgb(x):
    x = np.clip(np.asarray(x, dtype=np.float32), 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92,
                    1.055 * np.power(x, 1 / 2.4) - 0.055).astype(np.float32)


def _c3(color):
    """Palette colour → linear-light float32 triple."""
    return srgb_to_linear(np.array(P.hx(color), dtype=np.float32) / 255.0)


# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------

def _box_blur_1d(a, r, axis):
    if r < 1:
        return a
    k = 2 * int(r) + 1
    pad = [(0, 0)] * a.ndim
    pad[axis] = (int(r) + 1, int(r))
    ap = np.pad(a, pad, mode='edge')
    cs = np.cumsum(ap, axis=axis, dtype=np.float32)
    lo = np.take(cs, np.arange(0, a.shape[axis]), axis=axis)
    hi = np.take(cs, np.arange(k, k + a.shape[axis]), axis=axis)
    return ((hi - lo) / float(k)).astype(np.float32)


def blur(a, radius, passes=3):
    """Approximate Gaussian via repeated box blur. Separable, O(n)."""
    if radius <= 0.5:
        return a.astype(np.float32)
    r = max(1, int(round(radius / 2.0)))
    out = a.astype(np.float32)
    for _ in range(passes):
        out = _box_blur_1d(out, r, 0)
        out = _box_blur_1d(out, r, 1)
    return out


def _sobel(h):
    """Central-difference gradient. Sobel-weighted for noise tolerance."""
    gx = np.zeros_like(h)
    gy = np.zeros_like(h)
    hp = np.pad(h, 1, mode='edge')
    gx[:] = ((hp[:-2, 2:] + 2 * hp[1:-1, 2:] + hp[2:, 2:]) -
             (hp[:-2, :-2] + 2 * hp[1:-1, :-2] + hp[2:, :-2])) / 8.0
    gy[:] = ((hp[2:, :-2] + 2 * hp[2:, 1:-1] + hp[2:, 2:]) -
             (hp[:-2, :-2] + 2 * hp[:-2, 1:-1] + hp[:-2, 2:])) / 8.0
    return gx, gy


def _normalize(vx, vy, vz):
    n = np.sqrt(vx * vx + vy * vy + vz * vz) + EPS
    return vx / n, vy / n, vz / n


# ---------------------------------------------------------------------------
# Render settings
# ---------------------------------------------------------------------------

class RenderSettings:
    """Tunables for one render. Defaults are the shipping look.

    Deviating from these per-asset is allowed but should be rare — the point of
    a shared light rig is that a coin and a kitten agree about where the sun
    is. `relief` and `outline` are the two that legitimately vary, because
    depth reads differently on a 48 px HUD icon than on a 512 px pet portrait.
    """

    __slots__ = ('relief', 'exposure', 'key', 'fill', 'rim_gain', 'sss_gain',
                 'ao_gain', 'bloom', 'bloom_threshold', 'contact',
                 'contact_offset', 'outline', 'outline_color', 'split_tone',
                 'dither', 'saturation', 'contrast')

    def __init__(self, relief=26.0, exposure=1.06, key=1.15, fill=0.42,
                 rim_gain=1.0, sss_gain=1.0, ao_gain=1.0, bloom=0.18,
                 bloom_threshold=0.78, contact=0.42, contact_offset=0.018,
                 outline=0.0, outline_color=None, split_tone=0.20,
                 dither=0.6, saturation=1.06, contrast=1.05):
        self.relief = relief
        self.exposure = exposure
        self.key = key
        self.fill = fill
        self.rim_gain = rim_gain
        self.sss_gain = sss_gain
        self.ao_gain = ao_gain
        self.bloom = bloom
        self.bloom_threshold = bloom_threshold
        self.contact = contact
        self.contact_offset = contact_offset
        self.outline = outline
        self.outline_color = outline_color or P.INK_DEEP
        self.split_tone = split_tone
        self.dither = dither
        self.saturation = saturation
        self.contrast = contrast


#: HUD icons are small, sit on busy backgrounds, and must survive 48 px. More
#: relief and a real contour; less bloom so they stay crisp.
ICON = RenderSettings(relief=32.0, bloom=0.12, outline=0.055, contact=0.30,
                      rim_gain=1.15, contrast=1.10)

#: Pets and characters. Softer, rounder, subsurface pushed hard.
CREATURE = RenderSettings(relief=24.0, sss_gain=1.35, rim_gain=1.10,
                          bloom=0.22, contact=0.50, outline=0.0)

#: Props and set dressing. Neutral.
PROP = RenderSettings(relief=26.0, bloom=0.16, contact=0.46)

#: Large UI surfaces — panels, buttons. Shallow, wide, low contrast so text
#: placed on top stays readable.
PANEL = RenderSettings(relief=14.0, exposure=1.02, bloom=0.10, contact=0.26,
                       rim_gain=0.85, ao_gain=0.7, contrast=1.0)

#: Brand marks and store art. Everything turned up.
HERO = RenderSettings(relief=28.0, bloom=0.30, bloom_threshold=0.70,
                      rim_gain=1.25, sss_gain=1.2, contact=0.55,
                      saturation=1.10, contrast=1.08)


# ---------------------------------------------------------------------------
# The shader
# ---------------------------------------------------------------------------

def _material_maps(material_idx, materials):
    """Expand the per-pixel material index into per-pixel shading parameters."""
    fields = ('spec', 'shine', 'rough', 'sss', 'rim', 'ao', 'fresnel')
    luts = {
        f: np.array([getattr(P.material(m), f) for m in materials],
                    dtype=np.float32)
        for f in fields
    }
    idx = np.clip(material_idx, 0, len(materials) - 1)
    return {f: luts[f][idx] for f in fields}


def render(passes, settings=None):
    """Shade a `raster.Passes` bundle into a final RGBA uint8 array."""
    st = settings or PROP

    albedo_u8 = passes.albedo
    H, W = albedo_u8.shape[:2]

    alpha = albedo_u8[:, :, 3].astype(np.float32) / 255.0
    base = srgb_to_linear(albedo_u8[:, :, :3].astype(np.float32) / 255.0)

    mats = _material_maps(passes.material, passes.materials)

    # -- normals ------------------------------------------------------------
    height = passes.height.astype(np.float32)
    rough = mats['rough']

    # Every silhouette is a height cliff: the field drops from the shape's base
    # value to zero across a single pixel, which differentiates into a normal
    # lying almost flat in-plane. On a sphere that is the correct answer and
    # reads as a nice dark rim; on a hard-edged shape it is a one-pixel band of
    # blown-out rim light that crawls along the outline. Softening the field by
    # half a supersample turns the cliff into a plausible rounded edge and
    # costs nothing visible after downsampling.
    height = blur(height, max(0.5, 0.5 * getattr(passes, 'ss', 1)))

    # A rough surface should not produce a mirror-sharp normal, and blurring
    # the height is far cheaper than filtering the specular lobe afterwards.
    h_soft = blur(height, float(np.mean(rough)) * 1.6 + 0.6)
    # Blend sharp and softened height by local roughness so a glass eye stays
    # crisp even when it sits inside a furry head.
    t = np.clip(rough / 1.8, 0.0, 1.0)
    height = height * (1.0 - t) + h_soft * t

    scale = st.relief * (max(W, H) / 512.0)
    gx, gy = _sobel(height)
    nx, ny, nz = _normalize(-gx * scale, -gy * scale, np.ones_like(height))

    # -- light vectors ------------------------------------------------------
    L = P.normalize3(P.KEY_DIR)
    F = P.normalize3(P.FILL_DIR)
    R = P.normalize3(P.RIM_DIR)

    ndl = nx * L[0] + ny * L[1] + nz * L[2]
    ndf = nx * F[0] + ny * F[1] + nz * F[2]
    ndr = nx * R[0] + ny * R[1] + nz * R[2]
    ndv = np.clip(nz, 0.0, 1.0)  # view is straight down +Z

    # -- occlusion ----------------------------------------------------------
    # Cavity: where the surface sits below its own neighbourhood average.
    cav_r = max(2.0, min(W, H) * 0.014)
    cavity = np.clip(blur(height, cav_r) - height, 0.0, 1.0)
    cavity = np.clip(cavity * 3.2, 0.0, 1.0)

    # Broad occlusion from the silhouette, so the interior of a dense cluster
    # of shapes darkens the way a real one would.
    broad = 1.0 - np.clip(blur(alpha, max(3.0, min(W, H) * 0.05)), 0.0, 1.0)
    ao = 1.0 - np.clip((cavity * 0.75 + broad * 0.30) * mats['ao'] * st.ao_gain,
                       0.0, 0.92)

    # -- diffuse ------------------------------------------------------------
    key_c = _c3(P.KEY_COLOR)
    fill_c = _c3(P.FILL_COLOR)
    rim_c = _c3(P.RIM_COLOR)
    sss_c = _c3(P.SUBSURFACE)
    shade_c = _c3(P.SHADE_POLE)

    lam = np.clip(ndl, 0.0, 1.0)

    # Wrapped diffuse for subsurface. The wrap pushes light past the geometric
    # terminator; subtracting the hard Lambert isolates just that wrapped band,
    # which is exactly where warm bleed belongs.
    wrap = 0.55
    wrapped = np.clip((ndl + wrap) / (1.0 + wrap), 0.0, 1.0)
    sss_band = np.clip(wrapped - lam, 0.0, 1.0)
    sss = sss_band * mats['sss'] * st.sss_gain

    fillterm = np.clip(ndf * 0.5 + 0.5, 0.0, 1.0) * st.fill

    diffuse = (lam[..., None] * key_c[None, None, :] * st.key
               + fillterm[..., None] * fill_c[None, None, :]
               + sss[..., None] * sss_c[None, None, :] * 0.9)

    # Ambient floor tinted toward the shade pole rather than grey.
    ambient = 0.16 + 0.10 * ndv
    diffuse += ambient[..., None] * shade_c[None, None, :] * 2.2

    lit = base * diffuse * ao[..., None]

    # -- specular -----------------------------------------------------------
    hx_, hy_, hz_ = _normalize(L[0], L[1], L[2] + 1.0)
    ndh = np.clip(nx * hx_ + ny * hy_ + nz * hz_, 0.0, 1.0)
    spec = np.power(ndh, mats['shine']) * mats['spec']
    spec *= np.clip(ndl * 2.0, 0.0, 1.0)  # no highlight on unlit geometry
    lit += spec[..., None] * key_c[None, None, :] * 1.5

    # -- rim ----------------------------------------------------------------
    edge = np.power(np.clip(1.0 - ndv, 0.0, 1.0), 2.2)
    rim = edge * np.clip(ndr, 0.0, 1.0) * mats['rim'] * st.rim_gain
    lit += rim[..., None] * rim_c[None, None, :] * 0.95

    fres = np.power(np.clip(1.0 - ndv, 0.0, 1.0), 5.0) * mats['fresnel']
    lit += fres[..., None] * rim_c[None, None, :] * 0.8

    lit *= st.exposure

    # -- bloom --------------------------------------------------------------
    if st.bloom > 0:
        lum = lit[:, :, 0] * 0.2126 + lit[:, :, 1] * 0.7152 + lit[:, :, 2] * 0.0722
        hot = np.clip(lum - st.bloom_threshold, 0.0, None)
        hot *= alpha
        glow = blur(hot, max(4.0, min(W, H) * 0.035))
        lit += (glow * st.bloom)[..., None] * key_c[None, None, :]

    # -- tone map -----------------------------------------------------------
    lit = _aces(lit)
    lit = _split_tone(lit, st.split_tone)
    lit = _grade(lit, st.saturation, st.contrast)

    out_rgb = linear_to_srgb(lit)
    out_a = alpha.copy()

    # -- contour ------------------------------------------------------------
    if st.outline > 0:
        out_rgb, out_a = _apply_outline(out_rgb, out_a, st, (W, H))

    # -- contact shadow -----------------------------------------------------
    if st.contact > 0:
        out_rgb, out_a = _apply_contact(out_rgb, out_a, st, (W, H))

    # -- dither -------------------------------------------------------------
    if st.dither > 0:
        # Deterministic ordered dither. Smooth gradients over a large panel
        # band visibly at 8 bits; a sub-LSB perturbation removes it without
        # introducing frame-to-frame noise.
        out_rgb = out_rgb + (_bayer(H, W)[..., None] - 0.5) * (st.dither / 255.0)

    rgb8 = np.clip(out_rgb * 255.0 + 0.5, 0, 255).astype(np.uint8)
    a8 = np.clip(out_a * 255.0 + 0.5, 0, 255).astype(np.uint8)
    return np.dstack([rgb8, a8])


# ---------------------------------------------------------------------------
# Grading
# ---------------------------------------------------------------------------

def _aces(x):
    """Narkowicz ACES fit. Rolls highlights off instead of clipping them."""
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0)


def _split_tone(x, amount):
    """Warm the highlights, cool the shadows.

    Every colourist does this and it is most of why graded footage reads as
    "cinematic" while ungraded footage reads as "a render". Cheap, and it makes
    the flat mid-tones of cartoon albedo far less monotonous.
    """
    if amount <= 0:
        return x
    lum = (x[:, :, 0] * 0.2126 + x[:, :, 1] * 0.7152 + x[:, :, 2] * 0.0722)
    warm = np.array([1.0, 0.965, 0.90], dtype=np.float32)
    cool = np.array([0.90, 0.955, 1.06], dtype=np.float32)
    t = np.clip(lum, 0.0, 1.0)[..., None]
    tint = cool[None, None, :] * (1.0 - t) + warm[None, None, :] * t
    return x * (1.0 - amount) + x * tint * amount


def _grade(x, saturation, contrast):
    if saturation != 1.0:
        lum = (x[:, :, 0] * 0.2126 + x[:, :, 1] * 0.7152 +
               x[:, :, 2] * 0.0722)[..., None]
        x = np.clip(lum + (x - lum) * saturation, 0.0, 1.0)
    if contrast != 1.0:
        x = np.clip((x - 0.5) * contrast + 0.5, 0.0, 1.0)
    return x


def _bayer(H, W):
    """8x8 ordered dither matrix tiled to (H, W), normalised to 0..1."""
    m = np.array([
        [0, 32, 8, 40, 2, 34, 10, 42],
        [48, 16, 56, 24, 50, 18, 58, 26],
        [12, 44, 4, 36, 14, 46, 6, 38],
        [60, 28, 52, 20, 62, 30, 54, 22],
        [3, 35, 11, 43, 1, 33, 9, 41],
        [51, 19, 59, 27, 49, 17, 57, 25],
        [15, 47, 7, 39, 13, 45, 5, 37],
        [63, 31, 55, 23, 61, 29, 53, 21],
    ], dtype=np.float32) / 64.0
    return np.tile(m, (H // 8 + 1, W // 8 + 1))[:H, :W]


# ---------------------------------------------------------------------------
# Silhouette treatments
# ---------------------------------------------------------------------------

def _apply_outline(rgb, alpha, st, size):
    """Dark contour hugging the silhouette.

    Only used on HUD icons. A contour on a rendered creature would fight the
    rim light and flatten it, but at 48 px an icon has no room for a rim light
    to read, and without a contour it dissolves into whatever is behind it.
    """
    W, H = size
    w = max(1.0, st.outline * min(W, H))
    grown = np.clip(blur(alpha, w) * 2.6, 0.0, 1.0)
    ring = np.clip(grown - alpha, 0.0, 1.0)

    oc = srgb_to_linear(np.array(P.hx(st.outline_color), dtype=np.float32) / 255.0)
    oc = linear_to_srgb(oc)

    a_new = np.clip(alpha + ring, 0.0, 1.0)
    # Composite the contour behind the artwork so it never eats the edge pixels
    # of the subject itself.
    src_w = alpha[..., None]
    rgb_new = rgb * src_w + oc[None, None, :] * (1.0 - src_w)
    return rgb_new, a_new


def _apply_contact(rgb, alpha, st, size):
    """Soft ground shadow offset along the key direction.

    Baked into the asset rather than left to the engine because these are
    billboard sprites sitting on a 3D floor; a real shadow caster would cost a
    draw call per icon and would not match the 2D light rig anyway.
    """
    W, H = size
    L = P.normalize3(P.KEY_DIR)
    off_x = int(round(-L[0] * st.contact_offset * W))
    off_y = int(round(-L[1] * st.contact_offset * H))

    sh = np.roll(alpha, (off_y, off_x), axis=(0, 1))
    if off_y > 0:
        sh[:off_y, :] = 0
    elif off_y < 0:
        sh[off_y:, :] = 0
    if off_x > 0:
        sh[:, :off_x] = 0
    elif off_x < 0:
        sh[:, off_x:] = 0

    sh = blur(sh, max(3.0, min(W, H) * 0.030)) * st.contact
    sh = np.clip(sh - alpha, 0.0, 1.0)

    ac = np.array(P.hx(P.AO_COLOR), dtype=np.float32) / 255.0

    a_new = np.clip(alpha + sh, 0.0, 1.0)
    src_w = alpha[..., None]
    rgb_new = rgb * src_w + ac[None, None, :] * (1.0 - src_w)
    return rgb_new, a_new


# ---------------------------------------------------------------------------
# Convenience
# ---------------------------------------------------------------------------

def render_doc(doc, size, settings=None, ss=2, rasterizer=None):
    """Rasterise, shade and downsample a document in one call."""
    from . import raster
    passes = raster.render_passes(doc, size, ss=ss, rasterizer=rasterizer)
    shaded = render(passes, settings)
    return raster.downsample(shaded, ss)
