# 4632 ada 9 parsel: 3B kütle modeli

Odunluk Mahallesi, Nilüfer / Bursa. TKGM parsel KML'i ve zemin kat dükkân planı (PDF) birleştirilerek
hazırlanmış kütle modeli: zeminde avlulu dükkân kütlesi, sol kanadın üstünde katta 6 daireli 8 katlı konut bloğu.

| Dosya | Ne işe yarar |
|---|---|
| `index.html` | Tarayıcıda açılan etkileşimli 3B model: kat sayısı, güneş/gölge (tarih + saat), bakış açıları, kat planı şeması, alan özeti |
| `kutle_modeli_tek_dosya.html` | İnternet gerektirmeyen tek dosya: indirip çift tıklayınca renkli, döndürülebilir model açılır (three.js içine gömülü) |
| `kutle_modeli.stl` | GitHub'da tıklayınca döndürülebilir 3B görüntüleyicide açılır (renksiz kütle) |
| `kutle_modeli.obj` | SketchUp / Blender / Rhino için model (metre, Y yukarı, X doğu, -Z kuzey). Her kat ve her daire ayrı nesne |
| `kutle_modeli_3d.kml` | Google Earth'te arazinin üstünde 3B kütle |
| `geometri.json` | Parsel, yapı yaklaşma sınırı, zemin kat kütlesi, dükkân ayrımları, avlu, konut bloğu (yerel metre, doğu/kuzey) |
| `plandan_geometri.py` | PDF + KML'den `geometri.json` üretir (pdftocairo gerekir) |
| `obj_to_stl.py` | OBJ'den STL üretir |
| `olustur.py` | `geometri.json`'u `index.html`'e gömer ve KML'i yazar (`--kat 8`) |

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
