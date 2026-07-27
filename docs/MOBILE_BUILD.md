# Mobil Derleme — Android ve iOS

Bu dosya, projenin gerçek bir mobil uygulamaya nasıl dönüştüğünü anlatır.
Android bu makinede uçtan uca çalışıyor ve imzalı APK üretildi. iOS'un son
adımı macOS gerektiriyor; nedeni ve tam olarak ne yapılacağı aşağıda.

---

## Ortam

Bu makinede kurulu ve doğrulanmış:

| Bileşen | Sürüm | Konum |
|---|---|---|
| Godot | 4.7.1 stable | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*\Godot_v4.7.1-stable_win64_console.exe` |
| Export templates | 4.7.1.stable | `%APPDATA%\Godot\export_templates\4.7.1.stable\` |
| Android SDK | build-tools 36.0.0, platform 36 | `C:\Users\CEA\android-toolchain\sdk` |
| JDK | Temurin 21.0.11 LTS | `C:\Users\CEA\android-toolchain\jdk` |
| Blender | 5.2.0 LTS | `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` |

Godot'nun Android yollarını nereden okuduğu: `%APPDATA%\Godot\editor_settings-4.7.tres`.

> **Not:** Bu dosya kurulum sırasında baştan yazıldı. Godot yeni kurulmuş ve
> hiç interaktif açılmamış olduğu için kaybolan bir ayar yok, ancak ileride
> editörde ayar değiştirirseniz bu dosyayı elle ezmeyin — sadece
> `export/android/*` anahtarlarını güncelleyin.

---

## Android — çalışıyor

### Tek seferlik kurulum

Debug keystore üretimi (zaten yapıldı, yeniden gerekirse):

```bash
"C:/Users/CEA/android-toolchain/jdk/bin/keytool.exe" -keyalg RSA -genkeypair -alias androiddebugkey -keypass android -keystore android_debug.keystore -storepass android -dname "CN=Android Debug,O=Android,C=US" -validity 9999 -deststoretype pkcs12
```

### Derleme

```bash
godot --headless --path . --export-debug "Android" build/android/petshop-tycoon.apk
```

Release AAB (Play Store için) — önce `gradle_build/export_format=1` yapın:

```bash
godot --headless --path . --export-release "Android" build/android/petshop-tycoon.aab
```

### Doğrulanmış çıktı

```
package: com.cea.petshoptycoon   versionCode 1   versionName 0.1.0
minSdk 24   targetSdk 36   arm64-v8a
imza: CN=Android Debug (SHA-256 fe4283fb…)
boyut: 43.16 MB     asset girdisi: 519     GLB kaydı: 120
```

### Cihaza kurma

```bash
"C:/Users/CEA/android-toolchain/sdk/platform-tools/adb.exe" install -r build/android/petshop-tycoon.apk
```

### Play Store'a çıkmadan önce

Debug keystore ile Play'e yükleyemezsiniz. Release keystore üretin ve
`export_presets.cfg` içinde değil, **ayrı bir gizli dosyada** tutun:

```bash
keytool -genkeypair -v -keystore release.keystore -alias petshop -keyalg RSA -keysize 2048 -validity 10000
```

Sonra Godot editöründe Export penceresinden release keystore yolunu ve
parolalarını girin. `.gitignore` `*.keystore` ve `key.properties` dosyalarını
zaten dışarıda tutuyor — bunları asla commit etmeyin.

Ayrıca:

- `version/code` her yüklemede artmalı (Play aynı kodu iki kez kabul etmez).
- `gradle_build/export_format=1` → AAB. Play artık APK kabul etmiyor.
- Reklam / IAP eklentisi eklerseniz `gradle_build/use_gradle_build=true`
  yapmanız ve Android source template'ini kurmanız gerekir.

---

## Gerçek IAP (Google Play Billing)

`scripts/iap.gd` SKU kataloğunu, hak yönetimini ve tek bir `purchase()` girişini
sağlıyor. Gerçek faturalandırma bağlı **değil** ve stub yalnızca debug build'de
veriyor, release'de `store_unavailable` döndürüyor — eklenti unutulursa ücretli
içerik kazara dağıtılmasın diye.

### Altyapı kuruldu ve doğrulandı

Gradle build çalışıyor ve faturalandırma kütüphanesi APK'ya linklendi:

```
entries: 897        dex: 3        arm64-v8a libgodot: var
res/raw/com_android_billingclient_heterodyne_info      <- Android Billing Client
assets/addons/GodotGooglePlayBilling/BillingClient.gdc <- eklenti
imza: CN=Android Debug (SHA-256 fe4283fb…)
boyut: 103 MB (Gradle debug build; prebuilt template APK 47 MB idi)
```

Yapılanlar:

- `android/build/` — build template `android_source.zip`'ten elle çıkarıldı.
  Godot'nun **Project → Install Android Build Template** menüsünün yaptığı da
  tam olarak bu. Headless `--install-android-build-template` bu makinede asıldı
  (editör bağlamı bekliyor), elle çıkarma sorunsuz çalıştı.
- `addons/GodotGooglePlayBilling/` — eklenti 3.3.0. **Not:** eski `.gdap`
  formatı değil; Godot 4.2+ eklentiyi `addons/` altında bir
  `EditorExportPlugin` olarak bekliyor.
- `project.godot` içinde `[editor_plugins] enabled=...`
- `export_presets.cfg` içinde `gradle_build/use_gradle_build=true`

### Kalan tek adım: satın alma akışını bağlamak

`scripts/iap.gd` içinde `_connect_store()` ve `_begin_purchase()` hâlâ stub.
Eklentinin API'si `addons/GodotGooglePlayBilling/BillingClient.gd` içinde —
singleton'ı alıp sinyallerine bağlanmak, SKU detaylarını sorgulamak ve ancak
detaylar döndükten sonra `available = true` yapmak gerekiyor.

Ayrıca:

- Play Console'da ürünleri `IAP.PRODUCTS` anahtarlarıyla **birebir aynı** id
  ile tanımlayın; eşleşmeyen id "unavailable" döner.
- Play için `gradle_build/export_format=1` (AAB).
- Lisanslı test hesabıyla gerçek para çekilmeden akış test edilebilir.

> İlk Gradle export bağımlılıkları indirir ve uzun sürer; sonrakiler
> önbellekten çalışır.

---

## iOS — preset hazır, son adım macOS'ta

`export_presets.cfg` içindeki iOS preset'i eksiksiz: bundle id, ikonlar,
launch storyboard, arm64, min iOS 14.0. Ancak export şu anda **kasıtlı olarak**
başarısız oluyor:

```
ERROR: Cannot export project with preset "iOS" due to configuration errors:
App Store Ekip Kimliği belirtilmemiş.
```

### Neden uydurulamaz

`application/app_store_team_id`, Apple Developer hesabınıza ait 10 karakterlik
gerçek Team ID'dir (developer.apple.com → Membership). Rastgele bir değer
yazmak export'u geçirir ama üretilen proje imzalanamaz. Bu yüzden alan boş
bırakıldı — sizin gerçek kimliğinizle doldurulmalı.

### Yapılacaklar

1. `export_presets.cfg` içinde doldurun:

   ```ini
   application/app_store_team_id="ABCDE12345"
   application/code_sign_identity_debug="Apple Development"
   application/code_sign_identity_release="Apple Distribution"
   ```

2. Godot'nun iOS export'u **doğrudan .ipa üretmez** — bir Xcode projesi üretir.
   Windows'ta bu proje oluşturulabilir, ancak derlenemez.

3. macOS'ta (Xcode kurulu):

   ```bash
   godot --headless --path . --export-debug "iOS" build/ios/
   cd build/ios
   xcodebuild -project petshop-tycoon.xcodeproj -scheme petshop-tycoon \
              -configuration Release -archivePath build/app.xcarchive archive
   xcodebuild -exportArchive -archivePath build/app.xcarchive \
              -exportOptionsPlist ExportOptions.plist -exportPath build/ipa
   ```

Bu, Godot'nun mimarisinden kaynaklanan bir sınır; projede eksik olan bir şey
değil. Aynı kısıt Unity ve Unreal için de geçerlidir.

---

## Asset boyutu

APK'nın 43 MB'ının büyük kısmı Godot'nun kendi motoru:

| Bileşen | Boyut |
|---|---|
| `libgodot_android.so` (arm64) | 72.6 MB açılmış, sıkıştırılmış ~35 MB |
| Oyun asset'leri (60 GLB + ikonlar + UI) | ~16 MB |

Motoru küçültmek isterseniz Godot'yu özel derleyip kullanılmayan modülleri
(`module_*_enabled=no`) çıkarabilirsiniz — tipik olarak %30-40 kazandırır.
Oyun asset'leri tarafında ETC2/ASTC sıkıştırma `project.godot` içinde zaten
açık.

---

## Hızlı komut özeti

```bash
# Asset üretimi (2D)
python tools/gen_assets.py

# Asset üretimi (3D — Blender gerekir)
python tools/gen_3d.py --only pets

# Godot import
godot --headless --path . --import

# Android APK
godot --headless --path . --export-debug "Android" build/android/petshop-tycoon.apk

# Cihaza kur
adb install -r build/android/petshop-tycoon.apk
```
