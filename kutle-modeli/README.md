# 4632 ada 9 parsel: 3B kütle modeli

Odunluk Mahallesi, Nilüfer / Bursa. TKGM parsel KML'i ve zemin kat dükkân planı (PDF) birleştirilerek
hazırlanmış kütle modeli: zeminde avlulu dükkân kütlesi, sol kanadın üstünde katta 6 daireli 8 katlı konut bloğu.

| Dosya | Ne işe yarar |
|---|---|
| `index.html` | Tarayıcıda açılan etkileşimli 3B model: kat sayısı, güneş/gölge (tarih + saat), bakış açıları, kat planı şeması, alan özeti |
| `kutle_modeli_tek_dosya.html` | İnternet gerektirmeyen tek dosya: indirip çift tıklayınca renkli, döndürülebilir model açılır (three.js içine gömülü) |
| `kutle_modeli.stl` | GitHub'da tıklayınca döndürülebilir 3B görüntüleyicide açılır (renksiz kütle) |
| `kutle_modeli.obj` | SketchUp / Blender / Rhino için model (metre, Y yukarı, X doğu, -Z kuzey). Her kat ve her daire ayrı nesne |
| `kutle_modeli_google_earth.kmz` | **Google Earth'te gerçek şehrin içinde renkli 3B model** (COLLADA), parsel ve yapı yaklaşma sınırıyla |
| `kutle_drone_turu.kmz` | **Google Earth Pro dron turu** + kat kat manzara noktaları |
| `kutle_modeli_3d.kml` | Basit sürüm: iki yükseltilmiş çokgen (Google Earth web'de model açılmazsa) |
| `arazi/` | Parselin en güncel uydu görüntüsü (Esri Wayback, Vantor, 3 Kasım 2025) ve arazi yükseklikleri |
| `geometri.json` | Parsel, yapı yaklaşma sınırı, zemin kat kütlesi, dükkân ayrımları, avlu, konut bloğu (yerel metre, doğu/kuzey) |
| `plandan_geometri.py` | PDF + KML'den `geometri.json` üretir (pdftocairo gerekir) |
| `obj_to_stl.py` | OBJ'den STL üretir |
| `arazi_verisi.py` | Uydu görüntüsünü ve yükseklikleri indirir (dron videosunun Wayback seçimini kullanır) |
| `disa_aktar.js` | Sahneden OBJ ve Google Earth için COLLADA (`modeller/kutle.dae`) üretir |
| `drone_turu.py` | Google Earth Pro turu ve manzara noktalarını üretir |
| `olustur.py` | `geometri.json`'u `index.html`'e gömer ve KML'i yazar (`--kat 8`) |

## Google Earth'te gerçek arsada görmek

- **Google Earth Pro (bilgisayar, ücretsiz):** `kutle_modeli_google_earth.kmz` dosyasını indirip çift tıklayın. Kamera parsele uçar; bina, çevredeki gerçek 3B binalarla birlikte görünür. Sol alttaki "Katmanlar"dan "3B Binalar" açık olmalı.
- **Google Earth web (earth.google.com):** Sol menüde Projeler → Yeni proje → "Bilgisayardan KML dosyası içe aktar" → KMZ dosyasını seçin.

## Dron turu ve kat kat manzaralar (Google Earth Pro)

`kutle_drone_turu.kmz` (`python drone_turu.py` ile üretilir): model + parsel + yaklaşık 3 dakikalık tur + 23 manzara noktası.

1. Dosyayı indirip Google Earth Pro'da açın (çift tıklayın). Katmanlar bölümünde "3B Binalar" açık olmalı.
2. Soldaki Yerler panelinde **"Dron turu"** öğesine çift tıklayın; tur oynar (alt köşedeki oynat/duraklat düğmeleriyle kontrol edilir).
3. **"Manzara noktaları"** klasöründeki her öğe bir bakıştır: 1., 4. ve 8. katlardan batı (sokak), doğu (avlu, Dere Sk.), kuzey ve güney yönleri; üç sokaktan yaya bakışı; çatı üstü 8 yönlü panorama.
4. Video için: Araçlar → Film Yapıcı (Movie Maker), kaynak olarak bu turu seçin; MP4 olarak kaydeder.

Tur rotası: yüksekten iniş → parsel etrafında 360° yörünge → yaya bakışları → kat kat manzaralar → çatı panoraması → uzaklaşma. Turlar Google Earth web sürümünde oynamaz; Pro (ücretsiz, bilgisayar) gerekir. Pro'daki uçuş simülatörüyle (Araçlar → Uçuş Simülatörüne Gir) elle de uçulabilir; tur ise aynı rotayı her seferinde tekrarlar.

## GitHub'da görüntüleme

- **Renkli model, ayar gerektirmez:** `kutle_modeli_tek_dosya.html` dosyasını açın, sağ üstteki indirme (Download raw file) düğmesine basın, inen dosyaya çift tıklayın. Bilgisayarda Chrome, Edge, Firefox veya Safari'de açılır.
- **Hızlı bakış:** `kutle_modeli.stl` dosyasına tıklayın. GitHub modeli 3B görüntüleyicide açar; fareyle döndürülür, tekerlekle yakınlaşılır.
- **Tam etkileşimli sayfa (renkler, kat sayısı, gölge):** GitHub Pages açılmalı. Repo sayfasında Settings → Pages → Source: "Deploy from a branch", Branch: bu dal, klasör `/ (root)` → Save. Birkaç dakika sonra sayfa `https://mcanbay.github.io/claude/kutle-modeli/` adresinde açılır.

## Kabuller

- PDF'teki dış sınır KML parseliyle %98,8 örtüşüyor; çizim kuzeye göre 34,1° dönük, ölçek 1 m = 6,10 pt, uyum hatası 0,28 m (RMS).
- Kesikli çizgi yapı yaklaşma sınırıdır (2.227 m²).
- Zemin kat dükkân kütlesi 1.412 m², 4,50 m yükseklik. Plandan 13 dükkân; sol üstteki isimsiz alan konut girişi kabul edildi.
- Konut bloğu: 44,1 × 12,0 m, normal kat brüt ≈ 527 m², 6 daire (daire içi ≈ 66 m², ortak alan payıyla ≈ 88 m²), orta çekirdek ve avlu tarafında galeri koridor.
- "8 katlı" = zemin dükkân + 8 konut katı, kat yüksekliği 3,00 m → çatı kotu 28,50 m, 48 daire.
- Toplam brüt alan ≈ 5.625 m² (brüt alan / parsel ≈ 1,67). İmar emsali hesabı plan notlarına göre ayrıca yapılmalıdır.
