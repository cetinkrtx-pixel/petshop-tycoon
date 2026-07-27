"""SVG → pixels, with no network and no API key.

Two backends, picked at import time:

**Skia** (`pip install skia-python`) is the fast path — in-process, ~8 ms for a
512x512 render, which matters because every asset is rasterised three times
(albedo, height, material) and the roster runs to hundreds of files.

**Chrome headless** is the fallback. Around 600 ms per render because it pays
process startup each time, but it needs nothing installed beyond a browser and
it is the reference implementation for SVG correctness — if the Skia output
ever looks wrong, render the same file through `--backend chrome` and compare.

Two things here were found by measurement rather than documentation, and both
will silently produce garbage if reintroduced:

* skia-python's ``with surface as canvas:`` context manager yields a canvas
  that draws nothing for SVG DOMs. ``surface.getCanvas()`` is the working path.
* ``Image.toarray()`` hands back **BGRA**, not RGBA. Drawing pure red and
  reading ``[0, 0, 255, 255]`` is how that surfaced.

Supersampling is applied here rather than in the shader. Rendering the height
pass at 1x and differentiating it produces stair-stepped normals along every
diagonal edge; rendering at 2-4x, shading there, and only then downsampling is
ordinary supersampling and it is what keeps the specular highlights from
crawling.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Backend detection
# ---------------------------------------------------------------------------

try:
    import skia  # type: ignore
    _HAS_SKIA = True
except Exception:  # pragma: no cover - environment dependent
    skia = None
    _HAS_SKIA = False


_CHROME_CANDIDATES = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
]


def _find_chrome():
    for c in _CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    for name in ('chrome', 'chromium', 'msedge'):
        found = shutil.which(name)
        if found:
            return found
    return None


def available_backends():
    out = []
    if _HAS_SKIA:
        out.append('skia')
    if _find_chrome():
        out.append('chrome')
    return out


# ---------------------------------------------------------------------------
# Rasterizer
# ---------------------------------------------------------------------------

class Rasterizer:
    """Renders SVG source text to an RGBA uint8 array."""

    def __init__(self, backend='auto'):
        avail = available_backends()
        if not avail:
            raise RuntimeError(
                'No SVG backend available. Install one of:\n'
                '  pip install skia-python      (fast, recommended)\n'
                '  or install Google Chrome     (slower fallback)')
        if backend == 'auto':
            backend = avail[0]
        if backend not in avail:
            raise RuntimeError(
                f'backend {backend!r} unavailable; have: {", ".join(avail)}')
        self.backend = backend
        self._chrome = _find_chrome() if backend == 'chrome' else None

    # -- public -------------------------------------------------------------

    def render(self, svg_text, w, h):
        """Render `svg_text` into an (h, w, 4) uint8 RGBA array."""
        if self.backend == 'skia':
            return self._render_skia(svg_text, int(w), int(h))
        return self._render_chrome(svg_text, int(w), int(h))

    # -- backends -----------------------------------------------------------

    def _render_skia(self, svg_text, w, h):
        data = svg_text.encode('utf-8')
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(data))
        if dom is None:
            raise ValueError('Skia could not parse the SVG document')

        surface = skia.Surface(w, h)
        # getCanvas(), not the `with surface as canvas` context manager — the
        # latter yields a canvas that SVGDOM.render() draws nothing into.
        canvas = surface.getCanvas()
        canvas.clear(skia.ColorTRANSPARENT)
        dom.setContainerSize(skia.Size(w, h))
        dom.render(canvas)

        arr = surface.makeImageSnapshot().toarray()
        # BGRA -> RGBA. Verified empirically: ColorRED reads back as [0,0,255].
        return np.ascontiguousarray(arr[:, :, [2, 1, 0, 3]])

    def _render_chrome(self, svg_text, w, h):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            src = tdp / 'in.svg'
            out = tdp / 'out.png'
            src.write_text(svg_text, encoding='utf-8')
            cmd = [
                self._chrome, '--headless', '--disable-gpu',
                '--hide-scrollbars', '--no-sandbox',
                '--default-background-color=00000000',
                '--force-device-scale-factor=1',
                f'--window-size={w},{h}',
                f'--screenshot={out}',
                src.as_uri(),
            ]
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
            if not out.exists():
                raise RuntimeError('Chrome produced no screenshot')
            from PIL import Image
            with Image.open(out) as im:
                im = im.convert('RGBA')
                if im.size != (w, h):
                    im = im.resize((w, h), Image.Resampling.LANCZOS)
                return np.array(im, dtype=np.uint8)


# ---------------------------------------------------------------------------
# Multi-pass document rendering
# ---------------------------------------------------------------------------

class Passes:
    """The three coordinated renders of one document.

    All three share identical geometry, so they register pixel-for-pixel and
    `shade.py` can index them together without any resampling.
    """

    __slots__ = ('albedo', 'height', 'material', 'materials', 'size', 'ss')

    def __init__(self, albedo, height, material, materials, size, ss):
        self.albedo = albedo        # (H, W, 4) uint8 RGBA
        self.height = height        # (H, W)    float32 0..1
        self.material = material    # (H, W)    int32 index into `materials`
        self.materials = materials  # list[str]
        self.size = size            # (w, h) at supersampled resolution
        self.ss = ss


def render_passes(doc, size, ss=2, rasterizer=None):
    """Rasterise a `svgkit.Doc` into its albedo, height and material passes.

    `size` is the *final* output size; rendering happens at `size * ss`.
    """
    r = rasterizer or Rasterizer()
    w, h = (size, size) if isinstance(size, (int, float)) else size
    W, H = int(round(w * ss)), int(round(h * ss))

    px = (W, H)
    albedo = r.render(doc.render('albedo', px), W, H)

    # Height: greyscale where the shape's alpha is set. Outside the silhouette
    # height is meaningless, so it is forced to zero rather than left as
    # whatever the background painted.
    hr = r.render(doc.render('height', px), W, H)
    height = hr[:, :, 0].astype(np.float32) / 255.0
    height *= (albedo[:, :, 3].astype(np.float32) / 255.0 > 0.004)

    materials = doc.materials()
    mr = r.render(doc.render('material', px), W, H)
    raw = mr[:, :, 0].astype(np.int32)
    # Antialiasing blends neighbouring indices into values that name no real
    # material (a 2/5 edge averages to 3). Snapping to the nearest index that
    # actually exists confines the error to a one-pixel rim.
    valid = np.arange(len(materials), dtype=np.int32)
    material = valid[np.abs(raw[:, :, None] - valid[None, None, :]).argmin(axis=2)]

    return Passes(albedo, height, material, materials, (W, H), ss)


def downsample(arr, factor):
    """Box-average an RGBA array down by an integer factor.

    Averaging in premultiplied alpha. Straight-alpha averaging pulls the colour
    of fully transparent pixels into the edge, which shows up as a dark halo
    around every icon on a light background.
    """
    if factor == 1:
        return arr
    f = int(factor)
    H, W = arr.shape[:2]
    H2, W2 = H // f, W // f
    a = arr[:H2 * f, :W2 * f].astype(np.float32)

    alpha = a[:, :, 3:4] / 255.0
    rgb = a[:, :, :3] * alpha

    rgb = rgb.reshape(H2, f, W2, f, 3).mean(axis=(1, 3))
    al = alpha.reshape(H2, f, W2, f, 1).mean(axis=(1, 3))

    out = np.zeros((H2, W2, 4), dtype=np.float32)
    np.divide(rgb, np.maximum(al, 1e-6), out=out[:, :, :3])
    out[:, :, 3:4] = al * 255.0
    return np.clip(out, 0, 255).astype(np.uint8)


def save_png(arr, path, optimize=True):
    """Write an RGBA array as PNG."""
    from PIL import Image
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, 'RGBA').save(path, 'PNG', optimize=optimize)
    return path
