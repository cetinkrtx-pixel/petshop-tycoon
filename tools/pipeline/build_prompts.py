"""Generates the AI prompt library from the catalog.

The pipeline in this repo produces its assets procedurally and offline, so
nothing here is required to build the game. These prompts exist for the other
two jobs a prompt library actually does on a project like this:

* **Concept exploration.** Before committing a species to the generator it is
  much cheaper to look at twenty variations of it than to write twenty
  parameter sets.
* **Outsourcing and replacement.** If a pet needs a hand-modelled hero version,
  the brief handed to a contractor or an image model has to describe the exact
  same art direction the procedural assets already follow. Deriving that text
  from the same catalog and palette that drive the generator is the only way it
  stays true after the fifth revision.

Four dialects are emitted because they want genuinely different things:

    Midjourney        terse noun phrases, `--ar`/`--style` flags, no weights
    Stable Diffusion  comma-separated tags plus an explicit negative prompt
    Flux              natural-language sentences; tag soup degrades it
    3D generators     single subject, neutral pose, plain background

Output: docs/AI_PROMPTS.md, plus art/prompts/*.json for tooling.
"""

from __future__ import annotations

import json

from . import catalog, palette as P

# ---------------------------------------------------------------------------
# Shared style language
# ---------------------------------------------------------------------------

STYLE_CORE = (
    'premium mobile game 3D cartoon, stylized realistic materials, '
    'Pixar-quality character design, soft subsurface scattering, '
    'warm key light from upper left with cool sky bounce, bright rim light, '
    'clean topology, game-ready, appealing oversized expressive eyes'
)

STYLE_MJ = (
    'premium mobile game 3D cartoon character, Pixar quality, '
    'stylized realistic materials, soft subsurface scattering, '
    'warm key light, cool bounce light, bright rim light, expressive eyes, '
    'clean plain background, game ready asset'
)

STYLE_FLUX = (
    'A premium mobile game asset rendered in a stylized 3D cartoon style '
    'reminiscent of a Pixar short. Materials are soft and believable rather '
    'than flat, lit by a warm key light from the upper left, a cool sky-blue '
    'bounce from the lower right, and a bright rim light separating the '
    'subject from the background.'
)

NEGATIVE_SD = (
    'photorealistic, photograph, realistic fur detail, horror, uncanny, '
    'extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, '
    'text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, '
    'muddy grey shadows, dark gritty, cluttered background'
)


def _coat_words(pet):
    """Turn a palette key into words an image model understands."""
    words = {
        'cream': 'creamy off-white', 'ginger': 'warm ginger orange',
        'chocolate': 'rich chocolate brown', 'charcoal': 'soft charcoal grey',
        'snow': 'snow white', 'slate': 'cool slate grey',
        'caramel': 'golden caramel', 'blush': 'pale blush pink',
        'mint': 'pale mint green', 'sky': 'soft sky blue',
        'lilac': 'gentle lilac purple', 'sunny': 'sunny yellow',
        'coral': 'warm coral orange', 'jade': 'jade green',
        'ruby': 'deep ruby red', 'ink': 'near-black ink blue',
    }
    return words.get(pet.coat, pet.coat)


def _eye_words(pet):
    words = {'amber': 'amber', 'emerald': 'emerald green',
             'sapphire': 'sapphire blue', 'hazel': 'hazel',
             'violet': 'violet', 'onyx': 'glossy black'}
    return words.get(pet.eye, pet.eye)


def _build_words(pet):
    """Describe the proportion multipliers in plain language."""
    b = pet.body
    bits = []
    if b.get('head', 1.0) >= 1.12:
        bits.append('oversized round head')
    elif b.get('head', 1.0) <= 0.95:
        bits.append('slightly small head')
    if b.get('leg', 1.0) <= 0.8:
        bits.append('short stubby legs')
    elif b.get('leg', 1.0) >= 1.08:
        bits.append('long legs')
    if b.get('snout', 1.0) >= 1.1:
        bits.append('long muzzle')
    elif b.get('snout', 1.0) <= 0.8:
        bits.append('flat short muzzle')
    if b.get('body', 1.0) >= 1.1:
        bits.append('chunky body')
    elif b.get('body', 1.0) <= 0.9:
        bits.append('slender body')
    ear = {'pointed': 'pointed upright ears', 'round': 'small round ears',
           'floppy': 'long floppy ears', 'long': 'tall upright ears',
           'none': ''}.get(pet.ears, '')
    if ear:
        bits.append(ear)
    tail = {'long': 'long tail', 'fluffy': 'thick fluffy tail',
            'short': 'short tail', 'puff': 'round puff tail',
            'fan': 'fan-shaped tail', 'veil': 'flowing veil tail',
            'none': ''}.get(pet.tail, '')
    if tail:
        bits.append(tail)
    return ', '.join(bits)


# ---------------------------------------------------------------------------
# Per-asset prompt sets
# ---------------------------------------------------------------------------

def pet_prompts(pet):
    subject = (f'cute {pet.species} character, {_coat_words(pet)} coat, '
               f'{_eye_words(pet)} eyes, {_build_words(pet)}')
    return {
        'id': pet.id,
        'name': pet.name,
        'kind': 'pet',
        'rarity': pet.rarity,
        'palette': {'coat': pet.coat_hex, 'eye': pet.eye_hex,
                    'rarity': pet.rarity_hex},
        'midjourney':
            f'{subject}, {STYLE_MJ}, full body, three-quarter view '
            f'--ar 1:1 --style raw --stylize 250 --v 6',
        'stable_diffusion':
            f'{subject}, {STYLE_CORE}, full body, three-quarter view, '
            f'plain neutral background, centered, soft studio lighting\n'
            f'Negative: {NEGATIVE_SD}',
        'flux':
            f'{STYLE_FLUX} The subject is a {subject}. It stands in a relaxed '
            f'three-quarter view against a plain, softly lit background, '
            f'framed head to toe with a little space around it.',
        'model_3d':
            f'{pet.species}, stylized cartoon, {_coat_words(pet)} fur, '
            f'{_build_words(pet)}, single subject, symmetrical A-pose, '
            f'neutral expression, plain white background, no props, '
            f'even diffuse lighting, full body visible, clean silhouette',
    }


def character_prompts(ch):
    age = {'child': 'young child', 'teen': 'teenager',
           'adult': 'adult', 'senior': 'older adult'}[ch.age]
    build = {'slim': 'slim build', 'regular': 'average build',
             'heavy': 'stocky build'}[ch.build]
    role = {
        'player': 'shop owner in a smart casual outfit',
        'sales': 'pet shop sales assistant in a branded apron',
        'groomer': 'pet groomer in a practical smock with tool pockets',
        'cleaner': 'cleaner in coveralls holding nothing',
        'manager': 'shop manager in a neat blazer',
        'customer': 'casual shopper',
    }[ch.role]
    subject = (f'{age} {role}, {build}, {ch.hair_style} hair, '
               f'friendly warm expression')
    return {
        'id': ch.id,
        'name': ch.name,
        'kind': 'character',
        'palette': {'skin': ch.skin, 'hair': ch.hair, 'outfit': ch.outfit},
        'anims': list(ch.anims),
        'midjourney':
            f'{subject}, {STYLE_MJ}, full body character sheet, T-pose '
            f'--ar 2:3 --style raw --stylize 250 --v 6',
        'stable_diffusion':
            f'{subject}, {STYLE_CORE}, full body, T-pose, character turnaround, '
            f'plain neutral background\nNegative: {NEGATIVE_SD}',
        'flux':
            f'{STYLE_FLUX} The subject is a {subject}, shown full body in a '
            f'relaxed T-pose for a character turnaround, against a plain '
            f'background.',
        'model_3d':
            f'stylized cartoon {age} character, {build}, {ch.hair_style} hair, '
            f'single subject, symmetrical T-pose, arms straight out, '
            f'plain white background, even diffuse lighting, full body, '
            f'game-ready proportions, clean silhouette',
    }


def tier_prompts(tier):
    subject = f'{tier.name} interior, {tier.tagline}'
    return {
        'id': tier.key,
        'name': tier.name,
        'kind': 'environment',
        'palette': {'accent': tier.accent, 'floor': tier.floor,
                    'wall': tier.wall, 'trim': tier.trim},
        'midjourney':
            f'pet shop interior, {subject}, {STYLE_MJ}, wide establishing '
            f'shot, isometric --ar 16:9 --style raw --stylize 250 --v 6',
        'stable_diffusion':
            f'pet shop interior, {subject}, {STYLE_CORE}, isometric view, '
            f'game environment, no people\nNegative: {NEGATIVE_SD}',
        'flux':
            f'{STYLE_FLUX} The scene is the interior of a {subject}, shown '
            f'from a slightly elevated three-quarter angle as a game '
            f'environment, empty of people.',
        'model_3d':
            f'pet shop interior modular kit, {tier.name}, shelving, counter, '
            f'display cases, stylized cartoon, plain background, '
            f'even diffuse lighting, clean topology',
    }


def icon_prompts(spec):
    return {
        'id': spec.key,
        'name': spec.label,
        'kind': 'icon',
        'group': spec.group,
        'palette': {'base': P.to_hex(spec.color)},
        'midjourney':
            f'{spec.label} game icon, glossy 3D cartoon icon, '
            f'rounded chunky shape, soft shadows, premium mobile UI, '
            f'centered, plain background --ar 1:1 --style raw --v 6',
        'stable_diffusion':
            f'{spec.label} mobile game icon, glossy 3D render, rounded chunky '
            f'silhouette, {STYLE_CORE}, centered, isolated on plain background'
            f'\nNegative: {NEGATIVE_SD}',
        'flux':
            f'A single glossy 3D game icon of a {spec.label.lower()}, with a '
            f'rounded chunky silhouette and soft shadows, centered on a plain '
            f'background, in a premium mobile UI style.',
        'model_3d':
            f'{spec.label} icon prop, stylized cartoon, single object, '
            f'centered, plain white background, even lighting',
    }


# ---------------------------------------------------------------------------
# Emission
# ---------------------------------------------------------------------------

def _md_block(p):
    lines = [f'### {p["name"]}  `{p["id"]}`', '']
    if p.get('palette'):
        sw = '  '.join(f'`{k}: {v}`' for k, v in p['palette'].items())
        lines.append(f'*Palette:* {sw}')
        lines.append('')
    for label, key in (('Midjourney', 'midjourney'),
                       ('Stable Diffusion', 'stable_diffusion'),
                       ('Flux', 'flux'),
                       ('3D generator', 'model_3d')):
        lines.append(f'**{label}**')
        lines.append('```text')
        lines.append(p[key])
        lines.append('```')
        lines.append('')
    return lines


def build(rep, root, ss=2, jobs=1):
    """Entry point called by gen_assets.py."""
    all_prompts = {
        'pets': [pet_prompts(p) for p in catalog.PETS],
        'characters': [character_prompts(c) for c in catalog.CHARACTERS],
        'environment': [tier_prompts(t) for t in catalog.TIERS],
        'icons': [icon_prompts(i) for i in catalog.ICONS],
    }

    out_json = root / 'art' / 'prompts' / 'prompts.json'
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(all_prompts, indent=2, ensure_ascii=False),
                        encoding='utf-8')
    rep.add(out_json)

    md = [
        '# AI Görsel Prompt Kütüphanesi',
        '',
        'Bu dosya `tools/pipeline/build_prompts.py` tarafından üretilir.',
        'Elle düzenlemeyin — katalog değiştiğinde yeniden üretin:',
        '',
        '```bash',
        'python tools/gen_assets.py --only prompts',
        '```',
        '',
        'Oyunun asset\'leri prosedürel olarak üretiliyor; bu promptlar',
        'konsept keşfi ve dış kaynak brief\'leri içindir. Dört lehçe ayrı ayrı',
        'yazılmıştır çünkü modeller farklı şeyler ister: Midjourney kısa isim',
        'öbekleri, Stable Diffusion virgüllü etiketler + negatif prompt, Flux',
        'doğal cümleler, 3B üreticiler ise tek özne ve nötr poz.',
        '',
        '## Ortak stil çekirdeği',
        '',
        '```text',
        STYLE_CORE,
        '```',
        '',
        '## Ortak negatif prompt (SD)',
        '',
        '```text',
        NEGATIVE_SD,
        '```',
        '',
    ]

    titles = {'pets': 'Pet\'ler', 'characters': 'Karakterler',
              'environment': 'Mağaza Ortamları', 'icons': 'İkonlar'}
    for key in ('pets', 'characters', 'environment', 'icons'):
        md.append(f'## {titles[key]}')
        md.append('')
        for p in all_prompts[key]:
            md += _md_block(p)

    out_md = root / 'docs' / 'AI_PROMPTS.md'
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text('\n'.join(md), encoding='utf-8')
    rep.add(out_md)

    total = sum(len(v) for v in all_prompts.values())
    print(f'  {total} assets x 4 dialects = {total * 4} prompts')
