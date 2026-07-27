# AI Görsel Prompt Kütüphanesi

Bu dosya `tools/pipeline/build_prompts.py` tarafından üretilir.
Elle düzenlemeyin — katalog değiştiğinde yeniden üretin:

```bash
python tools/gen_assets.py --only prompts
```

Oyunun asset'leri prosedürel olarak üretiliyor; bu promptlar
konsept keşfi ve dış kaynak brief'leri içindir. Dört lehçe ayrı ayrı
yazılmıştır çünkü modeller farklı şeyler ister: Midjourney kısa isim
öbekleri, Stable Diffusion virgüllü etiketler + negatif prompt, Flux
doğal cümleler, 3B üreticiler ise tek özne ve nötr poz.

## Ortak stil çekirdeği

```text
premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes
```

## Ortak negatif prompt (SD)

```text
photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

## Pet'ler

### Tekir  `cat_tabby`

*Palette:* `coat: #F0A15C`  `eye: #3FBF8A`  `rarity: #9FB0C3`

**Midjourney**
```text
cute cat character, warm ginger orange coat, emerald green eyes, pointed upright ears, long tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute cat character, warm ginger orange coat, emerald green eyes, pointed upright ears, long tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute cat character, warm ginger orange coat, emerald green eyes, pointed upright ears, long tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
cat, stylized cartoon, warm ginger orange fur, pointed upright ears, long tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Van Kedisi  `cat_snow`

*Palette:* `coat: #FBF4EA`  `eye: #4A8FE0`  `rarity: #4FA8F5`

**Midjourney**
```text
cute cat character, snow white coat, sapphire blue eyes, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute cat character, snow white coat, sapphire blue eyes, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute cat character, snow white coat, sapphire blue eyes, pointed upright ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
cat, stylized cartoon, snow white fur, pointed upright ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### British  `cat_char`

*Palette:* `coat: #4A4458`  `eye: #F2A03D`  `rarity: #4FA8F5`

**Midjourney**
```text
cute cat character, soft charcoal grey coat, amber eyes, oversized round head, flat short muzzle, small round ears, short tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute cat character, soft charcoal grey coat, amber eyes, oversized round head, flat short muzzle, small round ears, short tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute cat character, soft charcoal grey coat, amber eyes, oversized round head, flat short muzzle, small round ears, short tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
cat, stylized cartoon, soft charcoal grey fur, oversized round head, flat short muzzle, small round ears, short tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Ragdoll  `cat_lilac`

*Palette:* `coat: #C2AEE6`  `eye: #4A8FE0`  `rarity: #A26BFA`

**Midjourney**
```text
cute cat character, gentle lilac purple coat, sapphire blue eyes, chunky body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute cat character, gentle lilac purple coat, sapphire blue eyes, chunky body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute cat character, gentle lilac purple coat, sapphire blue eyes, chunky body, pointed upright ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
cat, stylized cartoon, gentle lilac purple fur, chunky body, pointed upright ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Golden  `dog_golden`

*Palette:* `coat: #FFD979`  `eye: #A87848`  `rarity: #9FB0C3`

**Midjourney**
```text
cute dog character, sunny yellow coat, hazel eyes, long legs, long muzzle, long floppy ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute dog character, sunny yellow coat, hazel eyes, long legs, long muzzle, long floppy ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute dog character, sunny yellow coat, hazel eyes, long legs, long muzzle, long floppy ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
dog, stylized cartoon, sunny yellow fur, long legs, long muzzle, long floppy ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Labrador  `dog_choco`

*Palette:* `coat: #8A5A3C`  `eye: #A87848`  `rarity: #9FB0C3`

**Midjourney**
```text
cute dog character, rich chocolate brown coat, hazel eyes, long legs, long muzzle, long floppy ears, long tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute dog character, rich chocolate brown coat, hazel eyes, long legs, long muzzle, long floppy ears, long tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute dog character, rich chocolate brown coat, hazel eyes, long legs, long muzzle, long floppy ears, long tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
dog, stylized cartoon, rich chocolate brown fur, long legs, long muzzle, long floppy ears, long tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Husky  `dog_slate`

*Palette:* `coat: #8D9BB0`  `eye: #4A8FE0`  `rarity: #4FA8F5`

**Midjourney**
```text
cute dog character, cool slate grey coat, sapphire blue eyes, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute dog character, cool slate grey coat, sapphire blue eyes, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute dog character, cool slate grey coat, sapphire blue eyes, pointed upright ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
dog, stylized cartoon, cool slate grey fur, pointed upright ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Pomeranian  `dog_caramel`

*Palette:* `coat: #C98A4B`  `eye: #3A3348`  `rarity: #A26BFA`

**Midjourney**
```text
cute dog character, golden caramel coat, glossy black eyes, oversized round head, short stubby legs, flat short muzzle, slender body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute dog character, golden caramel coat, glossy black eyes, oversized round head, short stubby legs, flat short muzzle, slender body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute dog character, golden caramel coat, glossy black eyes, oversized round head, short stubby legs, flat short muzzle, slender body, pointed upright ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
dog, stylized cartoon, golden caramel fur, oversized round head, short stubby legs, flat short muzzle, slender body, pointed upright ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Hollanda  `rab_cream`

*Palette:* `coat: #F6E3C8`  `eye: #3A3348`  `rarity: #9FB0C3`

**Midjourney**
```text
cute rabbit character, creamy off-white coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute rabbit character, creamy off-white coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute rabbit character, creamy off-white coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
rabbit, stylized cartoon, creamy off-white fur, short stubby legs, flat short muzzle, tall upright ears, round puff tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Rex  `rab_ink`

*Palette:* `coat: #3A3348`  `eye: #3A3348`  `rarity: #4FA8F5`

**Midjourney**
```text
cute rabbit character, near-black ink blue coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute rabbit character, near-black ink blue coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute rabbit character, near-black ink blue coat, glossy black eyes, short stubby legs, flat short muzzle, tall upright ears, round puff tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
rabbit, stylized cartoon, near-black ink blue fur, short stubby legs, flat short muzzle, tall upright ears, round puff tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Angora  `rab_blush`

*Palette:* `coat: #F3C4C0`  `eye: #F2A03D`  `rarity: #A26BFA`

**Midjourney**
```text
cute rabbit character, pale blush pink coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute rabbit character, pale blush pink coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute rabbit character, pale blush pink coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
rabbit, stylized cartoon, pale blush pink fur, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Muhabbet  `bird_sky`

*Palette:* `coat: #9BC4EE`  `eye: #3A3348`  `rarity: #9FB0C3`

**Midjourney**
```text
cute bird character, soft sky blue coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute bird character, soft sky blue coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute bird character, soft sky blue coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
bird, stylized cartoon, soft sky blue fur, short stubby legs, flat short muzzle, slender body, fan-shaped tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Kanarya  `bird_sunny`

*Palette:* `coat: #FFD979`  `eye: #3A3348`  `rarity: #9FB0C3`

**Midjourney**
```text
cute bird character, sunny yellow coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute bird character, sunny yellow coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute bird character, sunny yellow coat, glossy black eyes, short stubby legs, flat short muzzle, slender body, fan-shaped tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
bird, stylized cartoon, sunny yellow fur, short stubby legs, flat short muzzle, slender body, fan-shaped tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Papağan  `bird_jade`

*Palette:* `coat: #6FBF9A`  `eye: #F2A03D`  `rarity: #A26BFA`

**Midjourney**
```text
cute bird character, jade green coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, fan-shaped tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute bird character, jade green coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, fan-shaped tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute bird character, jade green coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, fan-shaped tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
bird, stylized cartoon, jade green fur, oversized round head, short stubby legs, flat short muzzle, fan-shaped tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Japon Balığı  `fish_coral`

*Palette:* `coat: #FF9E7D`  `eye: #3A3348`  `rarity: #9FB0C3`

**Midjourney**
```text
cute fish character, warm coral orange coat, glossy black eyes, short stubby legs, flat short muzzle, fan-shaped tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute fish character, warm coral orange coat, glossy black eyes, short stubby legs, flat short muzzle, fan-shaped tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute fish character, warm coral orange coat, glossy black eyes, short stubby legs, flat short muzzle, fan-shaped tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
fish, stylized cartoon, warm coral orange fur, short stubby legs, flat short muzzle, fan-shaped tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Beta  `fish_sky`

*Palette:* `coat: #9BC4EE`  `eye: #3A3348`  `rarity: #4FA8F5`

**Midjourney**
```text
cute fish character, soft sky blue coat, glossy black eyes, slightly small head, short stubby legs, flat short muzzle, flowing veil tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute fish character, soft sky blue coat, glossy black eyes, slightly small head, short stubby legs, flat short muzzle, flowing veil tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute fish character, soft sky blue coat, glossy black eyes, slightly small head, short stubby legs, flat short muzzle, flowing veil tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
fish, stylized cartoon, soft sky blue fur, slightly small head, short stubby legs, flat short muzzle, flowing veil tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Diskus  `fish_ruby`

*Palette:* `coat: #E0576B`  `eye: #F2A03D`  `rarity: #A26BFA`

**Midjourney**
```text
cute fish character, deep ruby red coat, amber eyes, short stubby legs, flat short muzzle, chunky body, fan-shaped tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute fish character, deep ruby red coat, amber eyes, short stubby legs, flat short muzzle, chunky body, fan-shaped tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute fish character, deep ruby red coat, amber eyes, short stubby legs, flat short muzzle, chunky body, fan-shaped tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
fish, stylized cartoon, deep ruby red fur, short stubby legs, flat short muzzle, chunky body, fan-shaped tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Kutup Tavşanı  `exo_mint`

*Palette:* `coat: #A8DCC9`  `eye: #4A8FE0`  `rarity: #FFB020`

**Midjourney**
```text
cute rabbit character, pale mint green coat, sapphire blue eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute rabbit character, pale mint green coat, sapphire blue eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute rabbit character, pale mint green coat, sapphire blue eyes, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
rabbit, stylized cartoon, pale mint green fur, oversized round head, short stubby legs, flat short muzzle, tall upright ears, round puff tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Orman Kedisi  `exo_jade`

*Palette:* `coat: #6FBF9A`  `eye: #3FBF8A`  `rarity: #FFB020`

**Midjourney**
```text
cute cat character, jade green coat, emerald green eyes, long legs, chunky body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute cat character, jade green coat, emerald green eyes, long legs, chunky body, pointed upright ears, thick fluffy tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute cat character, jade green coat, emerald green eyes, long legs, chunky body, pointed upright ears, thick fluffy tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
cat, stylized cartoon, jade green fur, long legs, chunky body, pointed upright ears, thick fluffy tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

### Ateş Kuşu  `exo_ruby`

*Palette:* `coat: #E0576B`  `eye: #F2A03D`  `rarity: #FF5FA2`

**Midjourney**
```text
cute bird character, deep ruby red coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, flowing veil tail, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body, three-quarter view --ar 1:1 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
cute bird character, deep ruby red coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, flowing veil tail, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, three-quarter view, plain neutral background, centered, soft studio lighting
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a cute bird character, deep ruby red coat, amber eyes, oversized round head, short stubby legs, flat short muzzle, flowing veil tail. It stands in a relaxed three-quarter view against a plain, softly lit background, framed head to toe with a little space around it.
```

**3D generator**
```text
bird, stylized cartoon, deep ruby red fur, oversized round head, short stubby legs, flat short muzzle, flowing veil tail, single subject, symmetrical A-pose, neutral expression, plain white background, no props, even diffuse lighting, full body visible, clean silhouette
```

## Karakterler

### Oyuncu (Kadın)  `player_f`

*Palette:* `skin: #E0A97B`  `hair: #4A2E20`  `outfit: #FF8A3D`

**Midjourney**
```text
adult shop owner in a smart casual outfit, slim build, ponytail hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult shop owner in a smart casual outfit, slim build, ponytail hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult shop owner in a smart casual outfit, slim build, ponytail hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, slim build, ponytail hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Oyuncu (Erkek)  `player_m`

*Palette:* `skin: #C08552`  `hair: #2E2018`  `outfit: #FF8A3D`

**Midjourney**
```text
adult shop owner in a smart casual outfit, average build, short hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult shop owner in a smart casual outfit, average build, short hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult shop owner in a smart casual outfit, average build, short hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, average build, short hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Satış Elemanı  `staff_sales`

*Palette:* `skin: #F2C9A0`  `hair: #6B3F22`  `outfit: #3ECFB2`

**Midjourney**
```text
adult pet shop sales assistant in a branded apron, average build, bob hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult pet shop sales assistant in a branded apron, average build, bob hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult pet shop sales assistant in a branded apron, average build, bob hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, average build, bob hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Pet Bakıcısı  `staff_groomer`

*Palette:* `skin: #8D5A3B`  `hair: #1F1A16`  `outfit: #4FA8F5`

**Midjourney**
```text
adult pet groomer in a practical smock with tool pockets, slim build, bun hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult pet groomer in a practical smock with tool pockets, slim build, bun hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult pet groomer in a practical smock with tool pockets, slim build, bun hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, slim build, bun hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Temizlikçi  `staff_cleaner`

*Palette:* `skin: #C08552`  `hair: #3A2A1E`  `outfit: #FFC93C`

**Midjourney**
```text
adult cleaner in coveralls holding nothing, stocky build, cap hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult cleaner in coveralls holding nothing, stocky build, cap hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult cleaner in coveralls holding nothing, stocky build, cap hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, stocky build, cap hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Müdür  `staff_manager`

*Palette:* `skin: #E0A97B`  `hair: #8A8A8A`  `outfit: #A26BFA`

**Midjourney**
```text
older adult shop manager in a neat blazer, average build, short hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
older adult shop manager in a neat blazer, average build, short hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a older adult shop manager in a neat blazer, average build, short hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon older adult character, average build, short hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Çocuk Müşteri  `cust_child`

*Palette:* `skin: #F2C9A0`  `hair: #C56A2E`  `outfit: #FF6B8A`

**Midjourney**
```text
young child casual shopper, slim build, short hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
young child casual shopper, slim build, short hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a young child casual shopper, slim build, short hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon young child character, slim build, short hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Genç Müşteri  `cust_teen`

*Palette:* `skin: #8D5A3B`  `hair: #241A33`  `outfit: #4FA8F5`

**Midjourney**
```text
teenager casual shopper, slim build, ponytail hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
teenager casual shopper, slim build, ponytail hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a teenager casual shopper, slim build, ponytail hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon teenager character, slim build, ponytail hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Yetişkin Müşteri  `cust_adult`

*Palette:* `skin: #C08552`  `hair: #4A2E20`  `outfit: #3ECFB2`

**Midjourney**
```text
adult casual shopper, average build, bob hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
adult casual shopper, average build, bob hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a adult casual shopper, average build, bob hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon adult character, average build, bob hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

### Yaşlı Müşteri  `cust_senior`

*Palette:* `skin: #5C3A24`  `hair: #B8B8B8`  `outfit: #DCC7AB`

**Midjourney**
```text
older adult casual shopper, stocky build, short hair, friendly warm expression, premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, full body character sheet, T-pose --ar 2:3 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
older adult casual shopper, stocky build, short hair, friendly warm expression, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, full body, T-pose, character turnaround, plain neutral background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The subject is a older adult casual shopper, stocky build, short hair, friendly warm expression, shown full body in a relaxed T-pose for a character turnaround, against a plain background.
```

**3D generator**
```text
stylized cartoon older adult character, stocky build, short hair, single subject, symmetrical T-pose, arms straight out, plain white background, even diffuse lighting, full body, game-ready proportions, clean silhouette
```

## Mağaza Ortamları

### Küçük Pet Shop  `small`

*Palette:* `accent: #F2A65A`  `floor: #8A7663`  `wall: #F0DFC6`  `trim: #5C4A3D`

**Midjourney**
```text
pet shop interior, Küçük Pet Shop interior, Tek vitrin, ahşap raflar, mahalle sıcaklığı., premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, wide establishing shot, isometric --ar 16:9 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
pet shop interior, Küçük Pet Shop interior, Tek vitrin, ahşap raflar, mahalle sıcaklığı., premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, isometric view, game environment, no people
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The scene is the interior of a Küçük Pet Shop interior, Tek vitrin, ahşap raflar, mahalle sıcaklığı., shown from a slightly elevated three-quarter angle as a game environment, empty of people.
```

**3D generator**
```text
pet shop interior modular kit, Küçük Pet Shop, shelving, counter, display cases, stylized cartoon, plain background, even diffuse lighting, clean topology
```

### Modern Pet Store  `modern`

*Palette:* `accent: #4FC3E8`  `floor: #DCC7AB`  `wall: #FFF6E9`  `trim: #4FA8F5`

**Midjourney**
```text
pet shop interior, Modern Pet Store interior, Cam vitrinler, aydınlık koridorlar, gerçek trafik., premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, wide establishing shot, isometric --ar 16:9 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
pet shop interior, Modern Pet Store interior, Cam vitrinler, aydınlık koridorlar, gerçek trafik., premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, isometric view, game environment, no people
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The scene is the interior of a Modern Pet Store interior, Cam vitrinler, aydınlık koridorlar, gerçek trafik., shown from a slightly elevated three-quarter angle as a game environment, empty of people.
```

**3D generator**
```text
pet shop interior modular kit, Modern Pet Store, shelving, counter, display cases, stylized cartoon, plain background, even diffuse lighting, clean topology
```

### Premium Pet Center  `premium`

*Palette:* `accent: #5AD6A8`  `floor: #FBEEDC`  `wall: #E8F4F0`  `trim: #3ECFB2`

**Midjourney**
```text
pet shop interior, Premium Pet Center interior, Bakım salonu, veteriner köşesi, klinik ferahlık., premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, wide establishing shot, isometric --ar 16:9 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
pet shop interior, Premium Pet Center interior, Bakım salonu, veteriner köşesi, klinik ferahlık., premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, isometric view, game environment, no people
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The scene is the interior of a Premium Pet Center interior, Bakım salonu, veteriner köşesi, klinik ferahlık., shown from a slightly elevated three-quarter angle as a game environment, empty of people.
```

**3D generator**
```text
pet shop interior modular kit, Premium Pet Center, shelving, counter, display cases, stylized cartoon, plain background, even diffuse lighting, clean topology
```

### Luxury Animal World  `luxury`

*Palette:* `accent: #B98BFF`  `floor: #2E2440`  `wall: #3A2C52`  `trim: #A26BFA`

**Midjourney**
```text
pet shop interior, Luxury Animal World interior, Akvaryum duvarı, kuş kubbesi, şehrin gösteri merkezi., premium mobile game 3D cartoon character, Pixar quality, stylized realistic materials, soft subsurface scattering, warm key light, cool bounce light, bright rim light, expressive eyes, clean plain background, game ready asset, wide establishing shot, isometric --ar 16:9 --style raw --stylize 250 --v 6
```

**Stable Diffusion**
```text
pet shop interior, Luxury Animal World interior, Akvaryum duvarı, kuş kubbesi, şehrin gösteri merkezi., premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, isometric view, game environment, no people
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A premium mobile game asset rendered in a stylized 3D cartoon style reminiscent of a Pixar short. Materials are soft and believable rather than flat, lit by a warm key light from the upper left, a cool sky-blue bounce from the lower right, and a bright rim light separating the subject from the background. The scene is the interior of a Luxury Animal World interior, Akvaryum duvarı, kuş kubbesi, şehrin gösteri merkezi., shown from a slightly elevated three-quarter angle as a game environment, empty of people.
```

**3D generator**
```text
pet shop interior modular kit, Luxury Animal World, shelving, counter, display cases, stylized cartoon, plain background, even diffuse lighting, clean topology
```

## İkonlar

### Altın  `coin`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Altın game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Altın mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a altın, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Altın icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Elmas  `gem`

*Palette:* `base: #A26BFA`

**Midjourney**
```text
Elmas game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Elmas mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a elmas, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Elmas icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Sevgi  `heart`

*Palette:* `base: #FF6B8A`

**Midjourney**
```text
Sevgi game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Sevgi mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a sevgi, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Sevgi icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Bilet  `ticket`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Bilet game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Bilet mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a bilet, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Bilet icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Yıldız  `star`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Yıldız game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Yıldız mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a yıldız, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Yıldız icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Mağaza  `shop`

*Palette:* `base: #FF8A3D`

**Midjourney**
```text
Mağaza game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Mağaza mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a mağaza, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Mağaza icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Sepet  `cart`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Sepet game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Sepet mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a sepet, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Sepet icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kafes  `cage`

*Palette:* `base: #B9A48C`

**Midjourney**
```text
Kafes game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kafes mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kafes, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kafes icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Raf  `shelf`

*Palette:* `base: #8A7663`

**Midjourney**
```text
Raf game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Raf mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a raf, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Raf icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kasa  `register`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Kasa game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kasa mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kasa, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kasa icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Mama Kabı  `bowl`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Mama Kabı game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Mama Kabı mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a mama kabı, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Mama Kabı icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kemik  `bone`

*Palette:* `base: #FBEEDC`

**Midjourney**
```text
Kemik game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kemik mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kemik, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kemik icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Balık Yemi  `fish_food`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Balık Yemi game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Balık Yemi mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a balık yemi, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Balık Yemi icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Oyuncak  `toy_ball`

*Palette:* `base: #FF6B8A`

**Midjourney**
```text
Oyuncak game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Oyuncak mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a oyuncak, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Oyuncak icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Tasma  `leash`

*Palette:* `base: #FF8A3D`

**Midjourney**
```text
Tasma game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Tasma mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a tasma, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Tasma icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Geliştirme  `upgrade`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Geliştirme game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Geliştirme mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a geliştirme, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Geliştirme icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Hız  `speed`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Hız game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Hız mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a hız, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Hız icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kapasite  `capacity`

*Palette:* `base: #FF8A3D`

**Midjourney**
```text
Kapasite game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kapasite mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kapasite, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kapasite icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Gelir  `income`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Gelir game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Gelir mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a gelir, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Gelir icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Personel  `staff`

*Palette:* `base: #A26BFA`

**Midjourney**
```text
Personel game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Personel mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a personel, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Personel icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Temizlik  `clean`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Temizlik game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Temizlik mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a temizlik, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Temizlik icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kedi  `pet_cat`

*Palette:* `base: #F0A15C`

**Midjourney**
```text
Kedi game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kedi mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kedi, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kedi icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Köpek  `pet_dog`

*Palette:* `base: #C98A4B`

**Midjourney**
```text
Köpek game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Köpek mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a köpek, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Köpek icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Tavşan  `pet_rabbit`

*Palette:* `base: #F6E3C8`

**Midjourney**
```text
Tavşan game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Tavşan mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a tavşan, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Tavşan icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kuş  `pet_bird`

*Palette:* `base: #9BC4EE`

**Midjourney**
```text
Kuş game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kuş mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kuş, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kuş icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Balık  `pet_fish`

*Palette:* `base: #FF9E7D`

**Midjourney**
```text
Balık game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Balık mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a balık, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Balık icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Pati  `paw`

*Palette:* `base: #FF8A3D`

**Midjourney**
```text
Pati game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Pati mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a pati, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Pati icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kupa  `trophy`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Kupa game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kupa mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kupa, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kupa icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Madalya  `medal`

*Palette:* `base: #FF8A3D`

**Midjourney**
```text
Madalya game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Madalya mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a madalya, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Madalya icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Taç  `crown`

*Palette:* `base: #FFC93C`

**Midjourney**
```text
Taç game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Taç mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a taç, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Taç icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Rozet  `badge`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Rozet game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Rozet mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a rozet, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Rozet icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Hediye  `gift`

*Palette:* `base: #FF6B8A`

**Midjourney**
```text
Hediye game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Hediye mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a hediye, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Hediye icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Ayarlar  `settings`

*Palette:* `base: #B9A48C`

**Midjourney**
```text
Ayarlar game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Ayarlar mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a ayarlar, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Ayarlar icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Ses Açık  `sound_on`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Ses Açık game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Ses Açık mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a ses açık, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Ses Açık icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Ses Kapalı  `sound_off`

*Palette:* `base: #B9A48C`

**Midjourney**
```text
Ses Kapalı game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Ses Kapalı mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a ses kapalı, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Ses Kapalı icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kapat  `close`

*Palette:* `base: #FF5C5C`

**Midjourney**
```text
Kapat game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kapat mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kapat, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kapat icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Onay  `check`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Onay game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Onay mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a onay, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Onay icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Ekle  `plus`

*Palette:* `base: #3ECFB2`

**Midjourney**
```text
Ekle game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Ekle mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a ekle, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Ekle icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Kilit  `lock`

*Palette:* `base: #B9A48C`

**Midjourney**
```text
Kilit game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Kilit mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a kilit, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Kilit icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Bilgi  `info`

*Palette:* `base: #4FA8F5`

**Midjourney**
```text
Bilgi game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Bilgi mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a bilgi, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Bilgi icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```

### Reklam  `ad`

*Palette:* `base: #A26BFA`

**Midjourney**
```text
Reklam game icon, glossy 3D cartoon icon, rounded chunky shape, soft shadows, premium mobile UI, centered, plain background --ar 1:1 --style raw --v 6
```

**Stable Diffusion**
```text
Reklam mobile game icon, glossy 3D render, rounded chunky silhouette, premium mobile game 3D cartoon, stylized realistic materials, Pixar-quality character design, soft subsurface scattering, warm key light from upper left with cool sky bounce, bright rim light, clean topology, game-ready, appealing oversized expressive eyes, centered, isolated on plain background
Negative: photorealistic, photograph, realistic fur detail, horror, uncanny, extra limbs, deformed, blurry, low quality, jpeg artifacts, watermark, text, signature, flat vector, 2d illustration, cel shaded, harsh shadows, muddy grey shadows, dark gritty, cluttered background
```

**Flux**
```text
A single glossy 3D game icon of a reklam, with a rounded chunky silhouette and soft shadows, centered on a plain background, in a premium mobile UI style.
```

**3D generator**
```text
Reklam icon prop, stylized cartoon, single object, centered, plain white background, even lighting
```
