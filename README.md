# Pet Shop Tycoon

Godot 4.7 tabanlı mobil 3B pet shop tycoon oyunu ve onun **tamamen çevrimdışı,
API'siz, deterministik** asset üretim hattı.

Bu depoda asset'ler elle çizilmiş dosyalar değil, **kod**. `assets/` altındaki
her PNG ve her GLB, `tools/` altındaki üreticilerden çıkar. Katalogdaki bir
rengi değiştirip yeniden çalıştırdığınızda ikon, 3B model ve mağaza kartı
birlikte hareket eder.

```bash
python tools/gen_assets.py     # 2B: ikonlar, UI, ses, promptlar, katalog
python tools/gen_3d.py         # 3B: pet, karakter, prop, ortam + rig + LOD
godot --headless --path . --export-debug "Android" build/android/app.apk
```

Sıfırdan kurulum, gereksinimler ve sorun giderme: **[SETUP.md](SETUP.md)**.
Lisans: tescilli, [LICENSE](LICENSE).

---

## Şu an ne var

| | Durum |
|---|---|
| Godot projesi | 4.7.1, mobile renderer, portrait 1080×1920 |
| **Android APK** | **47.0 MB, imzalı, kurulabilir** — `com.cea.petshoptycoon` |
| iOS | Preset hazır; Team ID + macOS gerekiyor ([detay](docs/MOBILE_BUILD.md)) |
| İkonlar | 41 ikon × 4 boyut = 164 PNG + 41 SVG kaynak |
| 3B pet'ler | 20 pet × 3 LOD = 60 GLB, 5 animasyon klibi |
| 3B karakterler | 10 karakter × 3 LOD = 30 GLB, 13 klipten rol bazlı seçim |
| 3B prop'lar | 16 prop × 2 LOD = 32 GLB |
| 3B mağazalar | 4 tier × 2 LOD = 8 GLB, tier'a özel palet ve ışık |
| 3B toplam | 130 GLB, 18.8 MB |
| Mağaza sahnesi | 4 tier kuruluyor — oda + prop + pet + personel yerleşimi |
| Ses | 19 WAV — 9 UI, 5 hayvan, 4 ortam döngüsü, 1 müzik; tamamı sentez |
| Oyun mantığı | Ekonomi + müşteri simülasyonu + kayıt; motora bağlı ve çalışıyor |
| UI | app icon (adaptive dahil), logo, 18 buton, 3 panel, splash |
| AI promptları | 75 asset × 4 lehçe = 300 prompt |
| Belgeler | [Sanat Kılavuzu](docs/ART_BIBLE.md), [Mobil Derleme](docs/MOBILE_BUILD.md), [AI Promptları](docs/AI_PROMPTS.md) |

---

## Nasıl görünüyor

Aşağıdaki her görsel bu depodaki kodun çıktısı. Hiçbiri indirilmiş bir asset,
stok görsel veya bir görsel modelin ürünü değil.

**Oyun** — HUD, 3B mağaza ve müşteri simülasyonu birlikte:

![Oynanış](docs/images/gameplay.png)

**İkon seti** — 41 ikon, tek ışık rigi, 48 px'te okunabilir siluetler:

![İkonlar](docs/images/icons.png)

**2B pet portresi** — SVG'den render edildi: kubbe formu, cam malzemeli gözler,
kenarlarda sıcak subsurface, temas gölgesi:

![Pet portresi](docs/images/pet-portrait.png)

**3B pet'ler** — tek üreticiden, katalogdaki oran çarpanlarıyla farklılaşıyor:

![3B pet'ler](docs/images/pets-3d.png)

**Karakterler** — 10 kişi, tek mesh topolojisi, tek 19 kemikli rig:

![Karakterler](docs/images/characters-3d.png)

**Prop'lar** — hard-surface, bevel'li; cam gerçekten saydam:

![Prop'lar](docs/images/props-3d.png)

**Dört mağaza tier'ı** — boyut ve palet birlikte büyüyor:

![Mağazalar](docs/images/shops-3d.png)

---

## Üretim hattı nasıl çalışıyor

Sorulması gereken soru şu: bir görsel modeli olmadan, çevrimdışı, nasıl
"render edilmiş" görünen asset üretirsiniz? Cevap: gerçekten render ediyoruz.

```
svgkit.py    her şekil renk + YÜKSEKLİK + malzeme taşır
   ↓
raster.py    aynı geometri üç kez rasterize: albedo / height / material
   ↓
shade.py     height'ın Sobel türevi = normal map
             → key + subsurface + fill + Blinn-Phong + rim + AO + filmic grade
   ↓
PNG          48 / 96 / 256 / 512
```

Düz bir vektörün formu yoktur. Piksel başına yüzey normali gerekir ve onu
dürüstçe elde etmenin tek yolu, sanatçının her şeklin ne kadar yüksek olduğunu
söylemesidir.

**Kritik ayrıntı:** düz radyal gradyanla doldurulmuş bir daire *koniye*
türevlenir, küreye değil — doğrusal rampanın normali sabittir. `Sphere()` ve
`Cylinder()` gerçek `sqrt(1-t²)` profilini örnekler. Pet'lerin şişkin
görünmesinin sebebi budur.

3B tarafında aynı katalog Blender'ı sürer: parçalı primitif montaj →
subdivision → bütçeye decimate → UV → armature → klipler → GLB + LOD.

---

## Dizin yapısı

```
petshop-tycoon/
├── project.godot            Godot 4.7, mobile renderer
├── export_presets.cfg       Android (çalışıyor) + iOS (Team ID bekliyor)
├── assets/                  ÜRETİLEN — elle düzenlemeyin
│   ├── icons/               41 ikon × 4 boyut
│   ├── pets/                60 GLB (20 pet × LOD0/1/2)
│   └── ui/                  app icon, logo, butonlar, paneller, splash
├── art/svg/                 SVG kaynakları — bunlar commit edilir, diff'lenir
├── scenes/main.tscn         Pet galerisi (asset inceleme sahnesi)
├── scripts/
│   ├── catalog.gd           ÜRETİLEN — catalog.py'nin aynası
│   ├── palette.gd           ÜRETİLEN — palette.py'nin aynası
│   ├── pet_view.gd          GLB yükler, AnimationTree durum makinesi kurar
│   └── pet_gallery.gd       İnceleme sahnesi
├── tools/
│   ├── gen_assets.py        2B orkestratör
│   ├── gen_3d.py            Blender sürücüsü
│   ├── pipeline/            palette, svgkit, raster, shade, catalog, icons…
│   └── blender/             bl_common, build_pets, render_sheet
└── docs/
```

---

## Katalog: tek doğruluk kaynağı

`tools/pipeline/catalog.py` oyundaki her şeyi listeler: 4 tier, 20 pet,
10 karakter, 41 ikon, 16 prop. Buradan türeyen her şey senkron kalır.

Yeni bir pet eklemek:

```python
Pet('cat_ruby', 'cat', 'Ateş Kedisi', 'ruby', 'amber', 'legendary', 320_000,
    body=dict(head=1.12, body=1.0, leg=0.9, snout=0.85),
    ears='pointed', tail='fluffy')
```

Sonra `python tools/gen_3d.py --only pets --pet cat_ruby`. Mesh, rig, 5 klip,
3 LOD ve bütçe kontrolü otomatik.

---

## Mobil bütçe

Export sırasında **ölçülerek** doğrulanır, varsayılmaz. Tavan aşılırsa
`fit_to_budget()` otomatik decimate uygular.

| Tür | LOD0 tavan | Gerçekleşen |
|---|---|---|
| pet | 12.000 üçgen / 900 KB | en yüksek 11.520 / 575 KB |

---

## Bilinen sınırlar ve eksikler

Dürüst liste — brief'in tamamı değil, bir kısmı yapıldı.

**Yapıldı:** 2B ikon/UI hattı, tüm 3B içerik (20 pet, 10 karakter, 16 prop,
4 mağaza — mesh + rig + animasyon + LOD + bütçe kontrolü), Godot entegrasyonu,
imzalı Android APK, AI prompt kütüphanesi, belgeler.

**Yapılmadı:**

- **IAP satın alma akışı bağlı değil.** Altyapı kuruldu ve doğrulandı: Gradle
  build çalışıyor, Google Play Billing kütüphanesi APK'ya linklendi
  (`res/raw/com_android_billingclient_*`). Kalan tek adım `iap.gd` içindeki
  `_connect_store()` / `_begin_purchase()` stub'larını eklentinin API'sine
  bağlamak — [detay](docs/MOBILE_BUILD.md). Stub release build'de reddediyor,
  yani eklenti unutulursa ücretli içerik kazara dağıtılmıyor.
- **Kamera biraz alçak** — üst yarıda boş duvar kalıyor. Sahne doğru
  çerçeveleniyor ama dikey kompozisyon iyileştirilebilir.
- **iOS .ipa üretilmedi** — Apple Team ID ve macOS gerekiyor.

### Oyun mantığı

Üç autoload: [Audio](scripts/audio.gd), [Economy](scripts/economy.gd),
[IAP](scripts/iap.gd). Simülasyon mağaza sahnesine bağlı.

**Ekonomi.** Maliyetler geometrik, gelir satın alma başına doğrusal — türün
standart eğrisi ve döngüyü ayakta tutan şey: her yükseltme bir öncekinden kısa
süre sonra ulaşılabilir ama hiçbir zaman bedava değil. Para `float`, `int`
değil; idle oyunlar 2^53'ü rutin olarak geçer.

**Müşteri akışı.** `ENTER → BROWSE → QUEUE → PAY → LEAVE`. Her durumun konumu,
animasyon klibi ve çıkış koşulu var. Ziyaretçilerin %22'si satın almadan
çıkıyor — her ziyaretçinin dönüştüğü bir dükkân tablo gibi okunur, dükkân gibi
değil. Doğum hızı personel kapasitesiyle sınırlı: sınırsız kuyruk, oyuncuya
sadece kızgın müşteri duvarı gösterir.

**Kayıt.** 20 saniyede bir otomatik, ayrıca kapanış ve Android'de arka plana
alma bildiriminde. Doğrulanmış: ikinci çalıştırma 63.1K coin ve luxury tier ile
başlıyor.

Klavye: `1-4` tier, `U/I/P` hız/gelir/personel yükseltme, `T` tier yükselt,
`SPACE` klip, `O` orbit.

### Ses

Örnek kütüphanesi yok: her ses NumPy'da osilatör, gürültü ve zarftan
sentezleniyor, 16-bit PCM WAV olarak yazılıyor. Sanat hattıyla aynı gerekçe —
deterministik, lisans yok, palet değişince yeniden üretilebilir.

- **FM sentez** madeni para ve elmas gibi metalik seslerde. Tam sayı olmayan
  oran, armonik olmayan bileşenler üretiyor; düz sinüs bip'ten farkı bu.
- **Formant filtreleme** hayvanlarda. Kedi miyavı, iki rezonans tepesinden
  geçirilen testere dişi — kabaca ses yolunun yaptığı şey. Kulağın onu ton
  değil ses olarak duymasının sebebi.
- **Filtrelenmiş gürültü** ortam ve darbelerde.
- Ortam döngüleri son yarım saniyeyi başa çapraz geçişle bindiriyor; sekiz
  saniyede bir tıklayan bir oda tonu sessizlikten kötüdür.

Ortam dosyaları sıkıştırılmamış (646 KB × 4). Godot'nun import ayarlarından
Ogg Vorbis'e çevirmek APK'dan ~2 MB düşürür.

Mağaza sahnesi ([scenes/shop.tscn](scenes/shop.tscn)) artık ana sahne. Yerleşim
`catalog.py`'de **normalize** koordinatlarla tanımlı (-0.5..+0.5), yani tek bir
tanım dört odayı da kapsıyor — odalar tier'la iki kat büyüdüğü hâlde.

```bash
# tek tier'ı headless doğrula
godot --headless --path . --quit-after 60 res://scenes/shop.tscn -- --tier=3
```

Doğrulanan çıktı:

```
Shop 'small'  :  7.0x 5.0 m, 6 prop,  4 canlı
Shop 'modern' :  9.9x 7.1 m, 7 prop,  6 canlı
Shop 'premium': 12.8x 9.1 m, 8 prop,  8 canlı
Shop 'luxury' : 16.2x11.5 m, 9 prop, 10 canlı
```

Klavye: `1-4` tier, `SPACE` animasyon klibi, `O` orbit aç/kapa.
Eski pet galerisi [scenes/main.tscn](scenes/main.tscn) olarak duruyor.

**Bilinen kusurlar:**

- `render_sheet.py` kadrajı tutarsız; özneler karenin ~%20'sini kaplıyor.
  Sadece inceleme aracını etkiler, üretilen modeller doğru.
- 2B pet portrelerinde kaş çıkıntısı alında görünür bir dikiş bırakıyor.
- `ticket` ikonu yastık gibi okunuyor, `cage` ikonu donuk.

---

## Ortam notları

Kurulum sırasında bu makinede yapılan değişiklikler:

- `winget install GodotEngine.GodotEngine` (4.7.1)
- `winget install BlenderFoundation.Blender` (5.2.0 LTS)
- `pip install skia-python`
- Godot export template'leri indirildi (1.28 GB) →
  `%APPDATA%\Godot\export_templates\4.7.1.stable\`
- `%APPDATA%\Godot\editor_settings-4.7.tres` **baştan yazıldı** (Android SDK ve
  JDK yollarını yazmak için). Godot yeni kurulmuş ve hiç interaktif
  açılmamıştı, bu yüzden kaybolan ayar yok.
- `android_debug.keystore` üretildi (`.gitignore`'da).
