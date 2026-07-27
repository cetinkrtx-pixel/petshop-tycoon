# Kurulum

Sıfırdan çalışır hâle getirmek. Windows üzerinde yazıldı ve orada doğrulandı;
Linux/macOS notları her adımın altında.

---

## 1. Gereksinimler

| Araç | Sürüm | Ne için | Zorunlu mu |
|---|---|---|---|
| **Godot** | 4.7.x | Oyunu çalıştırmak, APK üretmek | Evet |
| **Python** | 3.11+ | 2B asset ve ses üretimi | Asset üretecekseniz |
| **Blender** | 4.2+ / 5.x | 3B mesh, rig, animasyon, GLB | 3B üretecekseniz |
| **JDK** | 17 veya 21 | Android imzalama ve Gradle | Android build için |
| **Android SDK** | build-tools 34+, platform 34+ | APK/AAB | Android build için |

`assets/` deposunda üretilmiş hâlde geldiği için **sadece oynamak/derlemek
isteyenler Python ve Blender kurmak zorunda değil.**

```bash
winget install GodotEngine.GodotEngine
winget install BlenderFoundation.Blender
winget install Python.Python.3.13
```

Linux/macOS: paket yöneticinizden veya godotengine.org / blender.org.

---

## 2. Python bağımlılıkları

```bash
pip install numpy pillow skia-python
```

`skia-python` SVG rasterizer'ı. Kurulamazsa hat otomatik olarak **Chrome
headless**'a düşer — 70× yavaş ama hiçbir ek kurulum istemez. Hangisinin
kullanıldığını görmek için:

```bash
python tools/gen_assets.py --list
```

`backends: skia, chrome` satırı hangi arka uçların bulunduğunu söyler.

---

## 3. Projeyi açmak

```bash
git clone <repo-url> petshop-tycoon
cd petshop-tycoon
godot --headless --path . --import      # ilk import, birkaç dakika
godot --path .                          # editörde aç
```

Ana sahne `scenes/shop.tscn`. Çalıştırınca dükkân kurulur ve müşteri
simülasyonu başlar.

**Klavye:** `1-4` tier · `U/I/P` hız/gelir/personel yükseltme · `T` tier
yükselt · `SPACE` animasyon klibi · `O` kamera dönüşü

---

## 4. Asset'leri yeniden üretmek

Depodaki asset'ler üretilmiş hâlde gelir; bunları çalıştırmanız gerekmez.
Ama paleti, katalogu veya bir çizimi değiştirdiyseniz:

```bash
python tools/gen_assets.py                 # 2B: ikon, UI, ses, prompt, katalog
python tools/gen_assets.py --only icons    # tek aile
python tools/gen_assets.py --ss 4          # daha keskin (yavaş)

python tools/gen_3d.py                     # 3B: pet, karakter, prop, ortam
python tools/gen_3d.py --only pets
python tools/gen_3d.py --only pets --pet cat_tabby
```

Çıktı **deterministik**: aynı girdi her makinede bit-aynı dosya üretir. Bu
yüzden `assets/` commit edilebilir ve diff'i anlamlıdır.

Blender başka bir yerdeyse:

```bash
python tools/gen_3d.py --blender "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
```

veya `BLENDER` ortam değişkenini ayarlayın.

---

## 5. Android APK

### Tek seferlik

1. **Export template'leri.** Godot editöründe
   *Editor → Manage Export Templates → Download and Install*.
   Ya da elle indirip `%APPDATA%\Godot\export_templates\4.7.1.stable\`
   (Linux: `~/.local/share/godot/export_templates/`) altına açın.

2. **Debug keystore.**

   ```bash
   keytool -keyalg RSA -genkeypair -alias androiddebugkey -keypass android \
     -keystore android_debug.keystore -storepass android \
     -dname "CN=Android Debug,O=Android,C=US" -validity 9999 -deststoretype pkcs12
   ```

3. **SDK yollarını Godot'ya söyleyin.** Editörde
   *Editor → Editor Settings → Export → Android*:
   `Android Sdk Path`, `Java Sdk Path`, `Debug Keystore` (+ user
   `androiddebugkey`, pass `android`).

### Derleme

```bash
godot --headless --path . --export-debug "Android" build/android/petshop-tycoon.apk
adb install -r build/android/petshop-tycoon.apk
```

Ayrıntı ve Play Store adımları: [docs/MOBILE_BUILD.md](docs/MOBILE_BUILD.md).

---

## 6. IAP (isteğe bağlı)

Faturalandırma **Gradle build** gerektirir. Depo bunun için hazır geliyor
(`addons/GodotGooglePlayBilling/`, `use_gradle_build=true`), ama build
template'i depoda **yok** — 1 GB'tan büyük.

```bash
# Godot editöründe: Project → Install Android Build Template
```

Bu `android/build/` üretir (gitignore'da). Sonraki export Gradle kullanır.
Satın alma akışının bağlanması hâlâ eksik — [docs/MOBILE_BUILD.md](docs/MOBILE_BUILD.md).

IAP istemiyorsanız `export_presets.cfg` içinde
`gradle_build/use_gradle_build=false` yapın; APK 103 MB yerine 47 MB olur ve
build template gerekmez.

---

## 7. Sorun giderme

**`assets/` boş veya eksik**
`python tools/gen_assets.py && python tools/gen_3d.py` çalıştırın. Godot
konsolunda `missing '...' — run tools/gen_3d.py` uyarıları hangi dosyanın
eksik olduğunu söyler.

**`No SVG backend available`**
`pip install skia-python`, ya da Chrome kurun.

**Blender bulunamadı**
`--blender <yol>` veya `BLENDER` ortam değişkeni.

**Blender çalıştı ama dosya üretmedi**
Blender 5.x, script hata verse bile 0 ile çıkar. `gen_3d.py` bunu yakalar ve
"build did not reach completion" der; tracebacki onun altında basar.

**3B modeller ekranda yok, hata da yok**
`gen_3d.py` çalıştırıldı mı? `assets/pets/*.glb` var mı? Sonra
`godot --headless --path . --import` ile yeniden import edin.

**APK imzalanamıyor**
`JAVA_HOME` ayarlı mı, keystore yolu editör ayarlarında doğru mu.

**Ses yok**
`python tools/gen_assets.py --only audio`. Ayarlar `user://audio.cfg`'de;
silmek varsayılana döndürür.

---

## 8. Proje düzeni

```
assets/     ÜRETİLEN — elle düzenlemeyin, gen_assets/gen_3d üretir
art/svg/    SVG kaynakları — her raster asset'in yazıldığı yer
tools/      üretim hattı (Python + Blender scriptleri)
scripts/    oyun kodu (GDScript). catalog.gd ve palette.gd ÜRETİLEN
scenes/     shop.tscn (ana), main.tscn (asset inceleme galerisi)
docs/       sanat kılavuzu, mobil derleme, AI promptları
```

Tek doğruluk kaynağı `tools/pipeline/catalog.py`. Pet, karakter, prop, tier,
ikon — hepsi orada. Oradan hem Python üreticileri hem `scripts/catalog.gd`
türer, dolayısıyla ikisi asla ayrışmaz.
