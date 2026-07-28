#!/usr/bin/env python3
"""Pexels-sourced assets: store art, surface textures, modelling reference.

    python tools/gen_pexels.py --only store
    python tools/gen_pexels.py --only textures
    python tools/gen_pexels.py --only reference
    python tools/gen_pexels.py --dry-run

Separate from `gen_assets.py` on purpose. That script is offline and
deterministic and its output is safe to trust blindly; this one hits a network,
returns different photos as the Pexels library grows, and produces art that a
human should look at before committing. Keeping them apart means "regenerate
the assets" never silently means "go download things".

Needs `PEXELS_API_KEY` in `.env` (see `.env.example`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from pipeline import catalog, palette as P, pexels  # noqa: E402

FAMILIES = ['store', 'textures', 'reference']


# ---------------------------------------------------------------------------
# Textures
# ---------------------------------------------------------------------------

#: Queries chosen for *flat, fine-grained, evenly lit* surfaces. The tiling
#: trick blends a seam across the middle of the image, so anything with strong
#: large-scale structure (brick courses, floorboard runs) shows a visible break
#: no matter how wide the feather.
TEXTURES = [
    ('wood_floor', 'light wood texture close up', P.BARK, 0.50),
    ('wood_dark', 'dark walnut wood grain texture', P.COCOA, 0.55),
    ('wall_plaster', 'white plaster wall texture', P.SAND, 0.62),
    ('fabric', 'linen fabric texture close up', P.PUTTY, 0.58),
    ('tile', 'white ceramic tile texture', P.IVORY, 0.60),
    ('concrete', 'smooth concrete surface texture', P.STONE, 0.58),
    ('straw', 'dry straw hay texture', P.SUNNY_DEEP, 0.52),
    ('water', 'clear water surface texture', P.SKY, 0.55),
]

TEXTURE_SIZE = 512


def build_textures(client, out_dir, dry=False):
    from PIL import Image
    made = []
    for name, query, tint, strength in TEXTURES:
        photos = client.search(query, per_page=4, orientation='square',
                               size='medium')
        if not photos:
            print(f'  {name:14s} no results for {query!r}')
            continue
        if dry:
            print(f'  {name:14s} would use photo {photos[0]["id"]} '
                  f'by {photos[0]["photographer"]}')
            continue

        raw = client.download(photos[0], client.cache / f'_{name}_src.jpg')
        with Image.open(raw) as im:
            seamless = pexels.tile(im, TEXTURE_SIZE)
        graded = pexels.grade(seamless, tint, strength)

        path = Path(out_dir) / f'{name}.png'
        path.parent.mkdir(parents=True, exist_ok=True)
        graded.save(path, 'PNG', optimize=True)
        made.append(path)
        print(f'  {name:14s} {TEXTURE_SIZE}px tileable  '
              f'({path.stat().st_size/1024:.0f} KB)  '
              f'photo {photos[0]["id"]}')
    return made


# ---------------------------------------------------------------------------
# Store art
# ---------------------------------------------------------------------------

#: Play Store surfaces. Sizes are Google's, not invented: a feature graphic
#: that is not exactly 1024x500 is rejected at upload.
STORE = [
    ('feature_graphic', 1024, 500, 'happy golden retriever puppy studio'),
    ('promo_wide', 1920, 1080, 'pet shop interior bright'),
    ('promo_square', 1200, 1200, 'kitten and puppy together white background'),
]


def build_store(client, out_dir, dry=False):
    from PIL import Image, ImageFilter
    made = []
    logo_path = ROOT / 'assets' / 'ui' / 'logo.png'

    for name, w, h, query in STORE:
        orientation = ('landscape' if w > h else
                       'square' if w == h else 'portrait')
        photos = client.search(query, per_page=6, orientation=orientation)
        if not photos:
            print(f'  {name:18s} no results for {query!r}')
            continue
        if dry:
            print(f'  {name:18s} would use photo {photos[0]["id"]} '
                  f'by {photos[0]["photographer"]}')
            continue

        raw = client.download(photos[0], client.cache / f'_{name}_src.jpg')
        with Image.open(raw) as im:
            im = im.convert('RGB')
            # Cover-fit, then blur and desaturate toward the palette. The photo
            # is a backdrop, not the subject — the game's own art has to read
            # first or the listing sells someone else's photograph.
            sw, sh = im.size
            scale = max(w / sw, h / sh)
            im = im.resize((int(sw * scale) + 1, int(sh * scale) + 1),
                           Image.Resampling.LANCZOS)
            left = (im.width - w) // 2
            top = (im.height - h) // 2
            im = im.crop((left, top, left + w, top + h))
            im = im.filter(ImageFilter.GaussianBlur(max(2, w * 0.006)))

        bg = pexels.grade(im, P.TANGERINE, 0.32)
        bg = bg.convert('RGBA')

        # Warm scrim so overlaid artwork keeps contrast against any photo.
        scrim = Image.new('RGBA', (w, h), P.hx(P.CREAM) + (74,))
        bg = Image.alpha_composite(bg, scrim)

        if logo_path.exists():
            with Image.open(logo_path) as lg:
                lg = lg.convert('RGBA')
                target_w = int(w * 0.62)
                lg = lg.resize(
                    (target_w, int(lg.height * target_w / lg.width)),
                    Image.Resampling.LANCZOS)
                bg.alpha_composite(lg, ((w - lg.width) // 2,
                                        (h - lg.height) // 2))
        else:
            print('    (no logo yet — run tools/gen_assets.py --only ui)')

        path = Path(out_dir) / f'{name}.png'
        path.parent.mkdir(parents=True, exist_ok=True)
        bg.convert('RGB').save(path, 'PNG', optimize=True)
        made.append(path)
        print(f'  {name:18s} {w}x{h}  ({path.stat().st_size/1024:.0f} KB)  '
              f'photo {photos[0]["id"]}')
    return made


# ---------------------------------------------------------------------------
# Reference
# ---------------------------------------------------------------------------

def build_reference(client, out_dir, dry=False):
    """Anatomy and pose plates. Never shipped; art/reference/ is gitignored."""
    jobs = []
    for species in catalog.SPECIES:
        jobs.append((f'pet_{species}', f'{species} full body side view'))
    for role, query in (
            ('staff', 'shop assistant apron standing'),
            ('customer_child', 'child standing full body'),
            ('customer_senior', 'elderly person standing full body')):
        jobs.append((f'char_{role}', query))
    jobs.append(('shop_interior', 'pet shop interior shelves'))

    made = []
    for name, query in jobs:
        photos = client.search(query, per_page=3)
        if not photos:
            print(f'  {name:18s} no results')
            continue
        if dry:
            print(f'  {name:18s} would fetch {len(photos)} plates')
            continue
        for i, p in enumerate(photos):
            path = Path(out_dir) / name / f'{i:02d}_{p["id"]}.jpg'
            client.download(p, path)
            made.append(path)
        print(f'  {name:18s} {len(photos)} plates')
    return made


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', default='', help=','.join(FAMILIES))
    ap.add_argument('--dry-run', action='store_true',
                    help='search but download nothing')
    args = ap.parse_args(argv)

    want = [f.strip() for f in args.only.split(',') if f.strip()] or FAMILIES
    unknown = [f for f in want if f not in FAMILIES]
    if unknown:
        ap.error(f'unknown family: {", ".join(unknown)}')

    try:
        client = pexels.Client(root=ROOT)
    except pexels.PexelsError as e:
        print(f'{e}')
        return 2

    print(f'Pexels asset fetch{"  (dry run)" if args.dry_run else ""}')

    if 'textures' in want:
        print('textures…')
        build_textures(client, ROOT / 'assets' / 'textures' / 'photo',
                       args.dry_run)
    if 'store' in want:
        print('store…')
        build_store(client, ROOT / 'store', args.dry_run)
    if 'reference' in want:
        print('reference…')
        build_reference(client, ROOT / 'art' / 'reference', args.dry_run)

    if not args.dry_run:
        credits = client.credits()
        if credits:
            path = ROOT / 'docs' / 'PHOTO_CREDITS.md'
            path.write_text(
                '# Fotoğraf kaynakları\n\n'
                'Bu dosya `tools/gen_pexels.py` tarafından üretilir.\n\n'
                'Tüm görseller [Pexels](https://www.pexels.com/license/) '
                'lisansı altında: ticari kullanım serbest, atıf zorunlu '
                'değil. Yine de kaydediliyor — kullandığınız bir görselin '
                'kaynağını gösterememek, ileride onu kullanma hakkınızı '
                'kanıtlayamamak demek.\n\n'
                'Dokular tekrarlanabilir hâle getirilip projenin paletine '
                'göre renklendirildi; store görselleri bulanıklaştırılıp '
                'üzerine oyunun kendi markası bindirildi. Hiçbiri '
                'değiştirilmeden dağıtılmıyor.\n\n'
                + '\n'.join(credits) + '\n',
                encoding='utf-8')
            print(f'\ncredits -> {path.relative_to(ROOT)} '
                  f'({len(credits)} photos)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
