"""Vector authoring layer — the source of truth for every 2D asset.

Every icon, UI element, prop and pet portrait in this game starts life here as
SVG. That choice buys three things at once: assets stay resolution-independent
(the brief wants 48/96/256/512 from one source), they stay diffable in git, and
they stay editable in Inkscape/Figma by a human who never touches Python.

The part that is *not* ordinary SVG authoring is height.

A flat vector shape has no form. To get a rendered, three-dimensional result
out of it without a renderer, `shade.py` needs a per-pixel surface normal — and
the only honest way to get one is for the artist to say how tall each shape is.
So every shape here carries an `h` alongside its `fill`, and the document can
serialise itself three times over the same geometry:

    albedo    the real colours, what you would call "the artwork"
    height    the same shapes filled with their height value in greyscale
    material  the same shapes filled with a material index

`shade.py` then differentiates the height pass into a normal map and lights it.

The height ramps matter more than they look. A circle filled with a plain
radial gradient differentiates into a *cone*, not a sphere — the surface normal
of a linear ramp is constant, so it shades like a funnel and the eye reads it
instantly as fake. `Sphere()` and `Cylinder()` below emit multi-stop gradients
that sample the true `sqrt(1 - t^2)` profile, which is why the pets come out
looking inflated rather than pinched.
"""

from __future__ import annotations

import math
import re
from xml.sax.saxutils import escape

from . import palette as P

# ---------------------------------------------------------------------------
# Serialisation helpers
# ---------------------------------------------------------------------------

#: Coordinate precision. Three decimals is well below a pixel at 4x supersample
#: and keeps the files byte-stable across machines.
PREC = 3


def _n(v):
    """Format a number for SVG output: fixed precision, no trailing zeros."""
    if isinstance(v, int):
        return str(v)
    s = f'{float(v):.{PREC}f}'.rstrip('0').rstrip('.')
    return s if s not in ('', '-') else '0'


def _pts(seq):
    return ' '.join(f'{_n(x)},{_n(y)}' for x, y in seq)


def _gray(v):
    """Height value 0..1 → an sRGB grey hex.

    Written as a *linear* grey on purpose. The height pass is data, not
    imagery, so it must not be gamma-corrected; `raster.py` reads it back
    without any transfer curve applied.
    """
    g = max(0, min(255, round(max(0.0, min(1.0, v)) * 255)))
    return f'#{g:02X}{g:02X}{g:02X}'


# ---------------------------------------------------------------------------
# Path geometry
# ---------------------------------------------------------------------------
#
# Every gradient in this file is emitted in `userSpaceOnUse` coordinates, which
# means each one needs the bounding box of the shape it fills. That is
# annoying — SVG's own `objectBoundingBox` default exists precisely so authors
# do not have to do this — but Skia's SVG module silently ignores
# objectBoundingBox and renders the shape black, and Skia is the fast backend.
# userSpaceOnUse is also the more portable of the two, so the workaround costs
# nothing beyond the arithmetic below.

_PATH_CMD = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]')
_PATH_NUM = re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')


def _bezier3(p0, p1, p2, p3, t):
    u = 1 - t
    return (u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
            u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1])


def _bezier2(p0, p1, p2, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])


def _arc_points(p0, rx, ry, phi_deg, large, sweep, p1, samples):
    """Endpoint-parameterised elliptical arc → sampled points (SVG F.6.5)."""
    if rx == 0 or ry == 0 or (p0[0] == p1[0] and p0[1] == p1[1]):
        return [p1]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(phi_deg)
    cs, sn = math.cos(phi), math.sin(phi)

    dx2, dy2 = (p0[0] - p1[0]) / 2.0, (p0[1] - p1[1]) / 2.0
    x1p = cs * dx2 + sn * dy2
    y1p = -sn * dx2 + cs * dy2

    # Scale up radii that are too small to span the endpoints.
    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1:
        s = math.sqrt(lam)
        rx, ry = rx * s, ry * s

    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        co = -co
    cxp = co * rx * y1p / ry
    cyp = -co * ry * x1p / rx

    cx = cs * cxp - sn * cyp + (p0[0] + p1[0]) / 2.0
    cy = sn * cxp + cs * cyp + (p0[1] + p1[1]) / 2.0

    def ang(ux, uy, vx, vy):
        d = math.sqrt((ux * ux + uy * uy) * (vx * vx + vy * vy))
        if d == 0:
            return 0.0
        c = max(-1.0, min(1.0, (ux * vx + uy * vy) / d))
        a = math.acos(c)
        return -a if (ux * vy - uy * vx) < 0 else a

    th1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry,
              (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dth > 0:
        dth -= 2 * math.pi
    elif sweep and dth < 0:
        dth += 2 * math.pi

    out = []
    for i in range(1, samples + 1):
        th = th1 + dth * i / samples
        ex, ey = rx * math.cos(th), ry * math.sin(th)
        out.append((cs * ex - sn * ey + cx, sn * ex + cs * ey + cy))
    return out


def path_points(d, samples=14):
    """Sample every point along a path `d` string.

    Returns a flat list of points dense enough that min/max over them is within
    a fraction of a pixel of the true bounding box. Control-point hulls were
    the obvious cheaper option but they overshoot badly on the deep curves this
    project uses, which would push the height gradient's rim outside the
    silhouette and flatten the shading.
    """
    toks = []
    pos = 0
    while pos < len(d):
        m = _PATH_CMD.search(d, pos)
        if not m:
            break
        cmd = m.group(0)
        nxt = _PATH_CMD.search(d, m.end())
        chunk = d[m.end():nxt.start() if nxt else len(d)]
        nums = [float(x) for x in _PATH_NUM.findall(chunk)]
        toks.append((cmd, nums))
        pos = nxt.start() if nxt else len(d)

    pts = []
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    prev_c2 = None
    prev_q1 = None

    def take(nums, n):
        for i in range(0, len(nums) - n + 1, n):
            yield nums[i:i + n]

    for cmd, nums in toks:
        rel = cmd.islower()
        c = cmd.upper()

        if c == 'M':
            for i, a in enumerate(take(nums, 2)):
                p = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                cur = p
                if i == 0:
                    start = p
                pts.append(p)
            prev_c2 = prev_q1 = None
        elif c == 'L':
            for a in take(nums, 2):
                cur = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                pts.append(cur)
            prev_c2 = prev_q1 = None
        elif c == 'H':
            for v in nums:
                cur = (cur[0] + v, cur[1]) if rel else (v, cur[1])
                pts.append(cur)
            prev_c2 = prev_q1 = None
        elif c == 'V':
            for v in nums:
                cur = (cur[0], cur[1] + v) if rel else (cur[0], v)
                pts.append(cur)
            prev_c2 = prev_q1 = None
        elif c in ('C', 'S'):
            n = 6 if c == 'C' else 4
            for a in take(nums, n):
                if c == 'C':
                    p1 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                    p2 = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
                    p3 = (cur[0] + a[4], cur[1] + a[5]) if rel else (a[4], a[5])
                else:
                    p1 = (2 * cur[0] - prev_c2[0], 2 * cur[1] - prev_c2[1]) \
                        if prev_c2 else cur
                    p2 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                    p3 = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
                for i in range(1, samples + 1):
                    pts.append(_bezier3(cur, p1, p2, p3, i / samples))
                cur, prev_c2 = p3, p2
            prev_q1 = None
        elif c in ('Q', 'T'):
            n = 4 if c == 'Q' else 2
            for a in take(nums, n):
                if c == 'Q':
                    p1 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                    p2 = (cur[0] + a[2], cur[1] + a[3]) if rel else (a[2], a[3])
                else:
                    p1 = (2 * cur[0] - prev_q1[0], 2 * cur[1] - prev_q1[1]) \
                        if prev_q1 else cur
                    p2 = (cur[0] + a[0], cur[1] + a[1]) if rel else (a[0], a[1])
                for i in range(1, samples + 1):
                    pts.append(_bezier2(cur, p1, p2, i / samples))
                cur, prev_q1 = p2, p1
            prev_c2 = None
        elif c == 'A':
            for a in take(nums, 7):
                p1 = (cur[0] + a[5], cur[1] + a[6]) if rel else (a[5], a[6])
                seg = _arc_points(cur, a[0], a[1], a[2], int(a[3]), int(a[4]),
                                  p1, samples)
                pts.extend(seg)
                cur = p1
            prev_c2 = prev_q1 = None
        elif c == 'Z':
            cur = start
            pts.append(cur)
            prev_c2 = prev_q1 = None

    return pts


def points_bbox(pts):
    if not pts:
        return (0.0, 0.0, 1.0, 1.0)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


# ---------------------------------------------------------------------------
# Height profiles
# ---------------------------------------------------------------------------

class Height:
    """Base class. Subclasses emit an SVG paint for the height pass."""

    def paint(self, doc, shape_bbox):
        raise NotImplementedError

    @staticmethod
    def coerce(h):
        if h is None:
            return None
        if isinstance(h, Height):
            return h
        if isinstance(h, (int, float)):
            return Flat(float(h))
        raise TypeError(f'unsupported height spec: {h!r}')


class Flat(Height):
    """Constant height. Differentiates to a flat surface facing the camera."""

    __slots__ = ('v',)

    def __init__(self, v):
        self.v = float(v)

    def paint(self, doc, bbox):
        return _gray(self.v)


def _profile_stops(lo, hi, samples, fn):
    """Sample an analytic height profile into SVG gradient stops.

    SVG only interpolates linearly between stops, so any curved profile has to
    be approximated piecewise. Twelve samples is the point where the banding
    disappears into the normal map's own noise floor.
    """
    out = []
    for i in range(samples + 1):
        t = i / samples
        v = lo + (hi - lo) * fn(t)
        out.append((t, v))
    return out


class Sphere(Height):
    """Hemispherical dome — the workhorse for heads, bodies, berries, buttons.

    `t` runs 0 at the centre to 1 at the rim, and the profile is the true
    circle equation, so the differentiated normals sweep a full 90 degrees the
    way an actual sphere does.
    """

    __slots__ = ('base', 'peak', 'cx', 'cy', 'samples')

    def __init__(self, base=0.2, peak=1.0, cx=0.5, cy=0.5, samples=12):
        self.base, self.peak = float(base), float(peak)
        self.cx, self.cy = cx, cy
        self.samples = samples

    def paint(self, doc, bbox):
        stops = _profile_stops(self.peak, self.base, self.samples,
                               lambda t: 1.0 - math.sqrt(max(0.0, 1.0 - t * t)))
        return doc._radial_grad([(t, _gray(v)) for t, v in stops],
                                self.cx, self.cy, 0.5, bbox)


class Dome(Height):
    """Flattened dome — a sphere with the top third shaved off.

    Reads as a soft, slightly deflated form. Correct for cushions, bellies,
    bread, and anything that should look like it has weight resting on it.
    """

    __slots__ = ('base', 'peak', 'flat', 'cx', 'cy', 'samples')

    def __init__(self, base=0.25, peak=1.0, flat=0.35, cx=0.5, cy=0.5, samples=12):
        self.base, self.peak, self.flat = float(base), float(peak), float(flat)
        self.cx, self.cy = cx, cy
        self.samples = samples

    def paint(self, doc, bbox):
        f = max(1e-3, min(0.95, self.flat))

        def prof(t):
            if t <= f:
                return 0.0
            u = (t - f) / (1.0 - f)
            return 1.0 - math.sqrt(max(0.0, 1.0 - u * u))

        stops = _profile_stops(self.peak, self.base, self.samples, prof)
        return doc._radial_grad([(t, _gray(v)) for t, v in stops],
                                self.cx, self.cy, 0.5, bbox)


class Cylinder(Height):
    """Circular cross-section along one axis — limbs, tails, bottles, pipes.

    `angle` is the direction of the cylinder's *axis* in degrees; the profile
    runs perpendicular to it.
    """

    __slots__ = ('base', 'peak', 'angle', 'samples')

    def __init__(self, base=0.2, peak=1.0, angle=90.0, samples=12):
        self.base, self.peak = float(base), float(peak)
        self.angle = float(angle)
        self.samples = samples

    def paint(self, doc, bbox):
        def prof(t):
            u = abs(t - 0.5) * 2.0
            return 1.0 - math.sqrt(max(0.0, 1.0 - u * u))

        stops = _profile_stops(self.peak, self.base, self.samples, prof)
        return doc._linear_grad([(t, _gray(v)) for t, v in stops],
                                self.angle + 90.0, bbox)


class Ramp(Height):
    """Straight linear ramp — wedges, ground planes, angled panels."""

    __slots__ = ('lo', 'hi', 'angle')

    def __init__(self, lo=0.0, hi=1.0, angle=90.0):
        self.lo, self.hi, self.angle = float(lo), float(hi), float(angle)

    def paint(self, doc, bbox):
        return doc._linear_grad([(0.0, _gray(self.lo)), (1.0, _gray(self.hi))],
                                self.angle, bbox)


class Bevel(Height):
    """Flat top with a rounded roll-off at the edge — the UI primitive.

    Buttons and panels want a broad flat face (so text sits on something
    readable) with just enough edge curvature to catch a highlight. `inset` is
    the fraction of the radius the flat top occupies.
    """

    __slots__ = ('base', 'top', 'inset', 'cx', 'cy', 'samples')

    def __init__(self, base=0.35, top=1.0, inset=0.78, cx=0.5, cy=0.5, samples=8):
        self.base, self.top, self.inset = float(base), float(top), float(inset)
        self.cx, self.cy = cx, cy
        self.samples = samples

    def paint(self, doc, bbox):
        f = max(1e-3, min(0.98, self.inset))

        def prof(t):
            if t <= f:
                return 0.0
            u = (t - f) / (1.0 - f)
            return u * u * (3 - 2 * u)  # smoothstep roll-off

        stops = _profile_stops(self.top, self.base, self.samples, prof)
        return doc._radial_grad([(t, _gray(v)) for t, v in stops],
                                self.cx, self.cy, 0.5, bbox)


# ---------------------------------------------------------------------------
# Albedo paints
# ---------------------------------------------------------------------------

class Paint:
    """Base class for anything that can fill a shape in the albedo pass."""

    def ref(self, doc, bbox):
        raise NotImplementedError


class Solid(Paint):
    __slots__ = ('color', 'alpha')

    def __init__(self, color, alpha=1.0):
        self.color, self.alpha = color, alpha

    def ref(self, doc, bbox):
        return P.to_hex(self.color)


class Grad(Paint):
    """Linear albedo gradient.

    Even under a full shading pass, a flat base colour reads as plastic. A
    two-stop gradient that shifts hue as well as value — warmer toward the lit
    side, cooler toward the shadow — gives the shader something to work with
    and is the difference between "coloured" and "painted".
    """

    __slots__ = ('stops', 'angle')

    def __init__(self, stops, angle=90.0):
        self.stops = [(float(t), c) for t, c in stops]
        self.angle = angle

    @classmethod
    def lit(cls, base, warm=0.16, cool=0.20, angle=115.0):
        """Standard two-pole body gradient derived from one base colour."""
        hi = P.hue_shift(P.lighten(base, warm), -6)
        lo = P.hue_shift(P.darken(base, cool), 10)
        return cls([(0.0, hi), (0.55, base), (1.0, lo)], angle)

    def ref(self, doc, bbox):
        return doc._linear_grad([(t, P.to_hex(c)) for t, c in self.stops],
                                self.angle, bbox)


class RGrad(Paint):
    """Radial albedo gradient — cheeks, glows, iris rings, vignettes."""

    __slots__ = ('stops', 'cx', 'cy', 'r')

    def __init__(self, stops, cx=0.5, cy=0.5, r=0.5):
        self.stops = [(float(t), c) for t, c in stops]
        self.cx, self.cy, self.r = cx, cy, r

    def ref(self, doc, bbox):
        return doc._radial_grad([(t, P.to_hex(c)) for t, c in self.stops],
                                self.cx, self.cy, self.r, bbox)


def _paint_of(v):
    if v is None:
        return None
    if isinstance(v, Paint):
        return v
    return Solid(v)


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

def catmull_path(points, closed=True, tension=1.0):
    """Catmull-Rom through `points`, emitted as SVG cubic beziers.

    Organic cartoon silhouettes are the whole game in this style, and they are
    miserable to author as raw bezier handles. Specifying the points the curve
    must pass through — the tip of an ear, the widest part of a cheek — and
    letting the spline solve the tangents is how these shapes stay editable.
    """
    pts = [(float(x), float(y)) for x, y in points]
    n = len(pts)
    if n < 3:
        raise ValueError('catmull_path needs at least 3 points')

    def at(i):
        if closed:
            return pts[i % n]
        return pts[max(0, min(n - 1, i))]

    k = tension / 6.0
    d = [f'M {_n(pts[0][0])},{_n(pts[0][1])}']
    last = n if closed else n - 1
    for i in range(last):
        p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        d.append(f'C {_n(c1[0])},{_n(c1[1])} {_n(c2[0])},{_n(c2[1])} '
                 f'{_n(p2[0])},{_n(p2[1])}')
    if closed:
        d.append('Z')
    return ' '.join(d)


def superellipse_path(cx, cy, rx, ry, n=4.0, segments=64):
    """Squircle. `n=2` is an ellipse, `n=4` the iOS-style continuous corner.

    Used for every UI container in the game. A plain rounded rectangle has a
    visible curvature discontinuity where the arc meets the straight edge;
    under a specular highlight that discontinuity shows up as a kink, so the
    panels use this instead.
    """
    pts = []
    for i in range(segments):
        t = 2 * math.pi * i / segments
        ct, st = math.cos(t), math.sin(t)
        x = cx + rx * math.copysign(abs(ct) ** (2.0 / n), ct)
        y = cy + ry * math.copysign(abs(st) ** (2.0 / n), st)
        pts.append((x, y))
    d = [f'M {_n(pts[0][0])},{_n(pts[0][1])}']
    d += [f'L {_n(x)},{_n(y)}' for x, y in pts[1:]]
    d.append('Z')
    return ' '.join(d)


def star_path(cx, cy, r_out, r_in, points=5, rot=-90.0):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / points)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return f'M {_pts(pts[:1])} ' + ' '.join(
        f'L {_n(x)},{_n(y)}' for x, y in pts[1:]) + ' Z'


def arc_path(cx, cy, r, a0, a1, width=None):
    """Open arc, or an annular wedge when `width` is given."""
    a0r, a1r = math.radians(a0), math.radians(a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    x0, y0 = cx + r * math.cos(a0r), cy + r * math.sin(a0r)
    x1, y1 = cx + r * math.cos(a1r), cy + r * math.sin(a1r)
    if width is None:
        return (f'M {_n(x0)},{_n(y0)} A {_n(r)},{_n(r)} 0 {large} 1 '
                f'{_n(x1)},{_n(y1)}')
    ri = r - width
    xi0, yi0 = cx + ri * math.cos(a0r), cy + ri * math.sin(a0r)
    xi1, yi1 = cx + ri * math.cos(a1r), cy + ri * math.sin(a1r)
    return (f'M {_n(x0)},{_n(y0)} A {_n(r)},{_n(r)} 0 {large} 1 {_n(x1)},{_n(y1)} '
            f'L {_n(xi1)},{_n(yi1)} A {_n(ri)},{_n(ri)} 0 {large} 0 '
            f'{_n(xi0)},{_n(yi0)} Z')


def teardrop_path(cx, cy, r, tip_len, angle=-90.0, tension=1.0):
    """Circle pulled to a point — ears, leaves, flame, water drops."""
    a = math.radians(angle)
    tip = (cx + math.cos(a) * (r + tip_len), cy + math.sin(a) * (r + tip_len))
    side = 78.0
    pl = (cx + math.cos(a - math.radians(side)) * r,
          cy + math.sin(a - math.radians(side)) * r)
    pr = (cx + math.cos(a + math.radians(side)) * r,
          cy + math.sin(a + math.radians(side)) * r)
    back = (cx - math.cos(a) * r, cy - math.sin(a) * r)
    return catmull_path([tip, pr, back, pl], closed=True, tension=tension)


# ---------------------------------------------------------------------------
# Shape records
# ---------------------------------------------------------------------------

class Shape:
    """One drawable. Carries paint, height and material together.

    `h=None` means "does not exist in the height pass" — the right choice for
    markings, decals and painted detail, which should change the colour of a
    surface without embossing it. Getting that wrong is what makes generated
    art look like stickers glued onto a model.
    """

    __slots__ = ('kind', 'attrs', 'fill', 'h', 'mat', 'opacity', 'stroke',
                 'stroke_w', 'transform', 'emissive')

    def __init__(self, kind, attrs, fill=None, h=None, mat=None, opacity=1.0,
                 stroke=None, stroke_w=0.0, transform=None, emissive=0.0):
        self.kind = kind
        self.attrs = attrs
        self.fill = _paint_of(fill)
        self.h = Height.coerce(h)
        self.mat = mat
        self.opacity = opacity
        # Strokes take the same paints as fills. Outlined shapes that carry a
        # gradient are common here — a cage bar or a trophy handle is a lit
        # cylinder, and a flat stroke colour would flatten it.
        self.stroke = _paint_of(stroke)
        self.stroke_w = stroke_w
        self.transform = transform
        self.emissive = emissive

    def bbox(self):
        """Geometric bounding box in this element's own user space.

        Includes half the stroke width, because a stroked path's painted
        extent is what a gradient has to cover — filling only the geometric
        box leaves the outer half of a thick stroke clamped to the last stop.
        """
        a = self.attrs
        k = self.kind
        if k == 'rect':
            x, y = float(a['x']), float(a['y'])
            box = (x, y, x + float(a['width']), y + float(a['height']))
        elif k == 'circle':
            cx, cy, r = float(a['cx']), float(a['cy']), float(a['r'])
            box = (cx - r, cy - r, cx + r, cy + r)
        elif k == 'ellipse':
            cx, cy = float(a['cx']), float(a['cy'])
            rx, ry = float(a['rx']), float(a['ry'])
            box = (cx - rx, cy - ry, cx + rx, cy + ry)
        elif k == 'polygon':
            pts = [tuple(float(v) for v in p.split(','))
                   for p in str(a['points']).split()]
            box = points_bbox(pts)
        elif k == 'path':
            box = points_bbox(path_points(str(a['d'])))
        else:
            box = (0.0, 0.0, 1.0, 1.0)

        if self.stroke and self.stroke_w:
            m = self.stroke_w * 0.5
            box = (box[0] - m, box[1] - m, box[2] + m, box[3] + m)
        return box


class Group:
    """Container with an optional transform and inherited material."""

    __slots__ = ('children', 'transform', 'mat', 'opacity', 'clip')

    def __init__(self, transform=None, mat=None, opacity=1.0, clip=None):
        self.children = []
        self.transform = transform
        self.mat = mat
        self.opacity = opacity
        self.clip = clip

    # -- primitives ---------------------------------------------------------

    def add(self, shape):
        self.children.append(shape)
        return shape

    def group(self, transform=None, mat=None, opacity=1.0, clip=None):
        g = Group(transform, mat, opacity, clip)
        self.children.append(g)
        return g

    def rect(self, x, y, w, h_, r=0, **kw):
        a = {'x': x, 'y': y, 'width': w, 'height': h_}
        if r:
            a['rx'] = r
            a['ry'] = r
        return self.add(Shape('rect', a, **kw))

    def circle(self, cx, cy, r, **kw):
        return self.add(Shape('circle', {'cx': cx, 'cy': cy, 'r': r}, **kw))

    def ellipse(self, cx, cy, rx, ry, **kw):
        return self.add(Shape('ellipse',
                              {'cx': cx, 'cy': cy, 'rx': rx, 'ry': ry}, **kw))

    def path(self, d, **kw):
        return self.add(Shape('path', {'d': d}, **kw))

    def polygon(self, points, **kw):
        return self.add(Shape('polygon', {'points': _pts(points)}, **kw))

    def line(self, x0, y0, x1, y1, w, color, cap='round', **kw):
        kw.setdefault('fill', None)
        s = self.add(Shape('path', {'d': f'M {_n(x0)},{_n(y0)} L {_n(x1)},{_n(y1)}'},
                           stroke=color, stroke_w=w, **kw))
        s.attrs['stroke-linecap'] = cap
        return s

    def polyline(self, points, w, color, cap='round', join='round', **kw):
        d = f'M {_n(points[0][0])},{_n(points[0][1])} ' + ' '.join(
            f'L {_n(x)},{_n(y)}' for x, y in points[1:])
        kw.setdefault('fill', None)
        s = self.add(Shape('path', {'d': d}, stroke=color, stroke_w=w, **kw))
        s.attrs['stroke-linecap'] = cap
        s.attrs['stroke-linejoin'] = join
        return s

    # -- composites ---------------------------------------------------------

    def blob(self, points, closed=True, tension=1.0, **kw):
        return self.path(catmull_path(points, closed, tension), **kw)

    def squircle(self, cx, cy, rx, ry, n=4.0, **kw):
        return self.path(superellipse_path(cx, cy, rx, ry, n), **kw)

    def star(self, cx, cy, r_out, r_in, points=5, rot=-90.0, **kw):
        return self.path(star_path(cx, cy, r_out, r_in, points, rot), **kw)

    def teardrop(self, cx, cy, r, tip, angle=-90.0, **kw):
        return self.path(teardrop_path(cx, cy, r, tip, angle), **kw)

    def ring(self, cx, cy, r, width, **kw):
        return self.path(
            arc_path(cx, cy, r, 0, 359.999, width), **kw)


class Doc(Group):
    """A full SVG document that can serialise itself in three passes."""

    def __init__(self, w, h, bg=None, pad=0):
        super().__init__()
        self.w, self.h = float(w), float(h)
        self.bg = bg
        self.pad = pad
        self._defs = []
        self._seen = {}
        self._counter = 0
        self._materials = ['ui_solid']

    # -- defs ---------------------------------------------------------------

    def _uid(self, prefix):
        self._counter += 1
        return f'{prefix}{self._counter}'

    def _dedup(self, key, build):
        """Gradients repeat constantly across an icon set; emit each once."""
        if key in self._seen:
            return self._seen[key]
        gid = self._uid('g')
        self._defs.append(build(gid))
        self._seen[key] = f'url(#{gid})'
        return self._seen[key]

    @staticmethod
    def _box(bbox):
        """Normalise a bbox into (x0, y0, w, h, cx, cy) with non-zero extent."""
        x0, y0, x1, y1 = bbox if bbox else (0.0, 0.0, 1.0, 1.0)
        w = max(1e-4, x1 - x0)
        h = max(1e-4, y1 - y0)
        return x0, y0, w, h, x0 + w * 0.5, y0 + h * 0.5

    def _linear_grad(self, stops, angle, bbox=None):
        x0, y0, w, h, cx, cy = self._box(bbox)
        key = ('lin', tuple(stops), round(angle, 2),
               round(x0, 2), round(y0, 2), round(w, 2), round(h, 2))

        def build(gid):
            a = math.radians(angle)
            dx, dy = math.cos(a), math.sin(a)
            # Support function of the bounding box along the gradient axis —
            # the distance from centre to the box boundary in direction d.
            # Using it means the ramp spans exactly the shape at any angle
            # instead of running out early on the diagonals.
            ext = abs(dx) * w * 0.5 + abs(dy) * h * 0.5
            body = ''.join(
                f'<stop offset="{_n(t)}" stop-color="{c}"/>' for t, c in stops)
            return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
                    f'x1="{_n(cx - dx * ext)}" y1="{_n(cy - dy * ext)}" '
                    f'x2="{_n(cx + dx * ext)}" y2="{_n(cy + dy * ext)}">'
                    f'{body}</linearGradient>')

        return self._dedup(key, build)

    def _radial_grad(self, stops, cx=0.5, cy=0.5, r=0.5, bbox=None):
        x0, y0, w, h, _, _ = self._box(bbox)
        key = ('rad', tuple(stops), round(cx, 3), round(cy, 3), round(r, 3),
               round(x0, 2), round(y0, 2), round(w, 2), round(h, 2))

        def build(gid):
            ux, uy = x0 + cx * w, y0 + cy * h
            rad = r * w
            body = ''.join(
                f'<stop offset="{_n(t)}" stop-color="{c}"/>' for t, c in stops)
            # A userSpaceOnUse radial gradient is circular. Squashing it by the
            # box aspect reproduces what objectBoundingBox would have done, so
            # a dome on a wide ellipse stays a dome instead of a circular patch
            # with flat shoulders.
            tf = ''
            if abs(h - w) > 1e-3:
                sy = h / w
                tf = (f' gradientTransform="translate({_n(ux)},{_n(uy)}) '
                      f'scale(1,{_n(sy)}) translate({_n(-ux)},{_n(-uy)})"')
            return (f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" '
                    f'cx="{_n(ux)}" cy="{_n(uy)}" r="{_n(rad)}"{tf}>'
                    f'{body}</radialGradient>')

        return self._dedup(key, build)

    def _mat_index(self, name):
        if name not in self._materials:
            self._materials.append(name)
        return self._materials.index(name)

    # -- serialisation ------------------------------------------------------

    def _shape_xml(self, s, mode, inherited_mat):
        mat = s.mat or inherited_mat
        # Computed lazily and shared by both paints: path bbox sampling is the
        # most expensive thing in serialisation and every shape needs it twice.
        bbox = None

        if mode == 'albedo':
            if s.fill or s.stroke:
                bbox = s.bbox()
            fill = s.fill.ref(self, bbox) if s.fill else 'none'
            stroke = s.stroke.ref(self, bbox) if s.stroke else None
            op = s.opacity
        elif mode == 'height':
            if s.h is None:
                return ''  # decal: colour only, no form
            if not s.fill and not s.stroke:
                return ''
            bbox = s.bbox()
            paint = s.h.paint(self, bbox)
            fill = paint if s.fill else 'none'
            stroke = paint if s.stroke else None
            op = 1.0
        else:  # material
            if s.h is None:
                return ''
            idx = self._mat_index(mat or P.DEFAULT_MATERIAL)
            # Index straight into the 8-bit channel; raster.py reads it back
            # with nearest-neighbour so the value survives resampling intact.
            g = f'#{idx:02X}{idx:02X}{idx:02X}'
            fill = g if s.fill else 'none'
            stroke = g if s.stroke else None
            if not s.fill and not s.stroke:
                return ''
            op = 1.0

        parts = []
        for k, v in s.attrs.items():
            parts.append(f'{k}="{_n(v) if isinstance(v, (int, float)) else escape(str(v))}"')
        parts.append(f'fill="{fill}"')
        if stroke:
            parts.append(f'stroke="{stroke}"')
            parts.append(f'stroke-width="{_n(s.stroke_w)}"')
        if op < 1.0:
            parts.append(f'opacity="{_n(op)}"')
        if s.transform:
            parts.append(f'transform="{escape(s.transform)}"')
        return f'<{s.kind} {" ".join(parts)}/>'

    def _group_xml(self, g, mode, inherited_mat):
        mat = g.mat or inherited_mat
        body = []
        for c in g.children:
            if isinstance(c, Group):
                body.append(self._group_xml(c, mode, mat))
            else:
                body.append(self._shape_xml(c, mode, mat))
        inner = ''.join(body)
        if not inner:
            return ''
        attrs = []
        if g.transform:
            attrs.append(f'transform="{escape(g.transform)}"')
        if g.opacity < 1.0 and mode == 'albedo':
            attrs.append(f'opacity="{_n(g.opacity)}"')
        if g.clip:
            attrs.append(f'clip-path="{escape(g.clip)}"')
        if not attrs:
            return inner
        return f'<g {" ".join(attrs)}>{inner}</g>'

    def render(self, mode='albedo', px=None):
        """Serialise one pass. `mode` in {'albedo', 'height', 'material'}.

        `px` overrides the document's pixel width/height while leaving the
        viewBox at authoring scale, which is how supersampling is requested.
        It has to be an explicit attribute rather than a renderer-side scale:
        Skia honours an SVG's intrinsic width/height over its container size,
        so a 256-unit document asked to fill a 768 px surface draws at 256 px
        in the corner and silently wastes the other 89% of the canvas.
        """
        assert mode in ('albedo', 'height', 'material')
        # Body must be built before defs: gradient definitions are registered
        # as a side effect of serialising the shapes that reference them.
        self._defs = []
        self._seen = {}
        self._counter = 0
        body = self._group_xml(self, mode, None)

        if mode == 'albedo':
            bg = f'<rect width="100%" height="100%" fill="{P.to_hex(self.bg)}"/>' \
                if self.bg else ''
        else:
            # Height and material passes need a defined "nothing here" value.
            # Black = ground level for height, index 0 for material.
            bg = '<rect width="100%" height="100%" fill="#000000"/>'

        defs = f'<defs>{"".join(self._defs)}</defs>' if self._defs else ''
        pw, ph = (px if px else (self.w, self.h))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{_n(pw)}" height="{_n(ph)}" '
                f'viewBox="0 0 {_n(self.w)} {_n(self.h)}">'
                f'{defs}{bg}{body}</svg>')

    def materials(self):
        """Material table, index-aligned with the material pass greyscale."""
        self.render('material')
        return list(self._materials)

    def save(self, path, mode='albedo', px=None):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(mode, px), encoding='utf-8')
        return path
