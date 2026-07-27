# Sanat Kılavuzu — Pet Shop Tycoon

**Premium Mobile 3D Cartoon.** Referans noktası bir Pixar kısa filmi, bir
flat-vector mobil oyun değil. Bu belge, o farkı üreten kuralları yazar.

Buradaki her kural `tools/pipeline/palette.py` içinde kodlanmıştır. Belge ile
kod çeliştiğinde kod doğrudur — belge onu açıklamak için vardır.

---

## 1. Üç temel kural

### Hiçbir şey saf değildir

`#000` yok, `#FFF` yok, tam doygun birincil renk yok. Saf değerler, gölgeli bir
yüzeyin yanına konduğu anda "clip-art" olarak okunur; saf siyah ayrıca OLED'de
bulanır. Bu projedeki her "beyaz" sıcak bir krem (`#FFF6E9`), her "siyah" derin
bir mürekkep-erik (`#1A1128`).

### Gölgeler renk taşır

Gri gölge, bir görselin render edilmek yerine kompozit edildiğinin en yüksek
sesli işaretidir. Bu projede:

- Gölge kutbu erik-mora kayar (`#3A2A4E`)
- Dolgu ışığı gök mavisine kayar (`#96BAEB`)
- İkisinin arasındaki terminatör turuncuya ısınır (`#FF8A5C`)

`shade.py` bu üçlü ayrımı piksel başına yeniden kurar. Tek bir "koyulaştırma"
ile gölgelendirmek dimmer anahtarı gibi görünür; birkaç derecelik ton kayması
farklı bir ışık kaynağı gibi okunur.

### Tek ışık rigi, bütün asset'ler

Bir pet, bir altın ikonu ve bir mağaza duvarı aynı key/fill/rim vektörleriyle
aydınlatılır:

| Işık | Yön (ekran uzayı) | Renk | Rol |
|---|---|---|---|
| Key | sol üst `(-0.55, -0.78, 0.62)` | `#FFF4E2` sıcak | ana form |
| Fill | sağ alt `(0.62, 0.42, 0.44)` | `#96BAEB` soğuk | gölge içi |
| Rim | sağ üst arka `(0.48, -0.62, -0.55)` | `#FFFAF0` | silüet ayrımı |

Bu yüzden birbiriyle alakasız asset'ler bile aynı odada çekilmiş gibi durur.
AAA mobil sanatın "pahalı" görünmesinin asıl sebebi budur.

---

## 2. Palet

Altı ton bütün oyunu taşır. Geniş palet, mobil vitrinlerin ucuz görünmesinin
başlıca sebebidir.

| Rol | Renk | Kullanım |
|---|---|---|
| Tangerine | `#FF8A3D` | marka, birincil aksiyon |
| Mint | `#3ECFB2` | onay, başarı, sakin karşı ağırlık |
| Sky | `#4FA8F5` | bilgi, su, cam |
| Sunny | `#FFC93C` | altın para, vurgu |
| Berry | `#FF6B8A` | sevgi, uyarı-yumuşak |
| Grape | `#A26BFA` | elmas, prestij, premium |

Nötrler krem tabanlıdır: `#FFF6E9` → `#FBEEDC` → `#F0DFC6` → `#DCC7AB` →
`#B9A48C` → `#8A7663` → `#5C4A3D`. Mürekkep kutupları `#2A1F3D` ve `#1A1128`.

`INK` üzerine `CREAM` kontrastı **14.4:1** — WCAG AAA'nın çok üstünde.

### Tier imzası

Mağaza yükseltmesi *farklı bir yer* gibi okunmalı. En ucuz yolu havanın rengini
değiştirmektir:

| Tier | Aksan | His |
|---|---|---|
| 1 Küçük Pet Shop | `#F2A65A` | sıcak tungsten, biraz loş |
| 2 Modern Pet Store | `#4FC3E8` | temiz perakende gün ışığı |
| 3 Premium Pet Center | `#5AD6A8` | ferah, klinik, iyi finanse |
| 4 Luxury Animal World | `#B98BFF` | showroom moru, teatral |

---

## 3. Malzemeler

`palette.MATERIALS` 18 yüzey tanımlar. Her biri hem 2B shader'da hem Blender
Principled BSDF'te aynı anlama gelir.

En yüksek değerli parametre **subsurface**. Kürk, tüy ve deride ışığın
terminatörün ötesine sarması, bir kulağın ya da yüzgecin "sıcak içi olan canlı
bir şey" gibi görünmesini sağlar. Boyalı bir kabuk ile canlı bir hayvan
arasındaki fark budur ve hayvanlarla dolu bir oyunda modelin en önemli terimidir.

| Malzeme | spec | shine | sss | Not |
|---|---|---|---|---|
| fur | 0.16 | 12 | 0.55 | yumuşak, dağıtıcı |
| feather | 0.28 | 26 | 0.42 | biraz daha parlak |
| scale | 0.55 | 54 | 0.30 | fresnel 0.20 |
| nose | 0.72 | 90 | 0.25 | ıslak |
| gem | 1.00 | 180 | 0.35 | fresnel 0.55 |

---

## 4. Karakter anatomisi

Karikatür, zoolojik değil.

- **Kafa** gövde uzunluğunun %30-45'i. Gerçeğin çok ötesinde.
- **Göz** kafa genişliğinin ~1/3'ü. Bu stilin en yük taşıyan özelliği.
- **Catchlight** zorunlu. Gözde parlama olmadan karakter ölü görünür — tek
  başına "bu canlı" sinyalinin en güçlüsü.
- **Yaş farkı** genel ölçekle değil, gövde boyuna oranla kafa büyüklüğüyle
  okunur. Çocuk = `head 1.34, height 0.62`.

Tüm insan karakterler tek mesh topolojisi, tek rig ve tek animasyon setidir;
sadece `AGE_PROPORTIONS` ve `BUILD_PROPORTIONS` çarpanları değişir.

---

## 5. Üretim hattı

```
SVG (renk + yükseklik + malzeme)
  ↓  raster.py — üç geçiş: albedo / height / material
normal map (height'ın Sobel türevi)
  ↓  shade.py — key + subsurface + fill + spec + rim + AO + grade
render edilmiş PNG
  ↓  48 / 96 / 256 / 512
Godot texture
```

3B tarafında aynı katalog Blender'ı sürer:

```
catalog.py → parçalı primitif montaj → subdivision → bütçeye decimate
  → UV → armature (otomatik ağırlık) → klipler → GLB (+ LOD1 / LOD2)
```

### Neden yükseklik alanı

Düz bir vektörün formu yoktur. Render edilmiş sonuç için piksel başına yüzey
normali gerekir; onu dürüstçe elde etmenin tek yolu sanatçının her şeklin ne
kadar yüksek olduğunu söylemesidir. Bu yüzden `svgkit` içindeki her şekil
`fill` ile birlikte bir `h` taşır.

**Kritik ayrıntı:** düz radyal gradyanla doldurulmuş bir daire *koniye*
türevlenir, küreye değil — doğrusal rampanın yüzey normali sabittir, huni gibi
gölgelenir ve göz bunu anında sahte okur. `Sphere()` ve `Cylinder()` gerçek
`sqrt(1 - t²)` profilini çok duraklı gradyanla örnekler. Pet'lerin şişkin
görünmesinin, sıkışmış görünmemesinin sebebi budur.

**Decal ≠ geometri.** Bir gözbebeği, bir kürk lekesi, bir yanak allığı `h=None`
taşır: yüzeyin rengini değiştirir ama kabartma yapmaz. Bunu yanlış yapmak
üretilen sanatı "modele yapıştırılmış çıkartma" gibi gösterir.

---

## 6. Mobil bütçe

`catalog.BUDGET` içinde tanımlı, export sırasında **ölçülerek** doğrulanır —
varsayılmaz.

| Tür | LOD0 üçgen | Texture | GLB |
|---|---|---|---|
| pet | 5.000 – 12.000 | 1024 | 900 KB |
| karakter | 6.000 – 15.000 | 1024 | 1.2 MB |
| prop | 500 – 4.000 | 512 | 400 KB |
| ortam | 3.000 – 20.000 | 1024 | 2 MB |

Üretilen pet'lerin gerçek değerleri: en yüksek 11.520 üçgen, en büyük 575 KB.
Tavan aşıldığında `fit_to_budget()` otomatik decimate uygular — bir üçgen
tavanına tam oturacak şekilde modellemek kaybedilen bir oyundur, çünkü
katalogdaki her oran çarpanı sayıyı kaydırır.

LOD oranları: `1.0 / 0.45 / 0.18`.

---

## 7. İkon kuralları

HUD ikonları 48 px'te hayatta kalmalı.

- **Kalın silüetler.** Az sayıda, şişman, iyi ayrılmış kütle. Bir ikon düz
  siyah leke olarak okunamıyorsa HUD'da da okunamaz.
- **Detay yükseklikte.** Highlight ve gölge çizmek yerine şekil yükseklik
  profili taşır, shader aydınlatır.
- **Kontur sadece ikonlarda.** Render edilmiş bir yaratıkta kontur rim ışığıyla
  kavga eder ve onu düzleştirir; ama 48 px'te rim ışığının okunacak yeri yoktur
  ve kontursuz ikon arkasındaki her şeye karışır.

---

## 8. Bilinen sınırlar

- **Skia SVG `objectBoundingBox` gradyanlarını desteklemez.** Tüm gradyanlar
  `userSpaceOnUse` olarak üretilir; bu yüzden `svgkit` her şeklin bounding
  box'ını hesaplar ve bir path örnekleyicisi taşır. Chrome backend'i doğru
  yapar ve referans olarak `--backend chrome` ile karşılaştırılabilir.
- **Blender 5.x, `--python` script'i hata verse bile 0 ile çıkar.** `gen_3d.py`
  bu yüzden çıkış koduna değil, açık bir tamamlanma sentineline bakar.
- **Pet portrelerindeki kaş çıkıntısı** alın boyunca görünür bir dikiş
  bırakıyor; `_body` yardımcısının yumuşatılması gerekiyor.
