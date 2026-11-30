# Vaziyet Planı: İrfaniye 169 Ada 1 + 2 Parsel (Tevhit)

**Bursa / Nilüfer / İrfaniye Mahallesi, 169 ada 1 ve 2 parsellerin birleştirilmesiyle** oluşan arsa için 36 adet iki katlı villanın avan vaziyet planı.

| | |
|---|---|
| Tevhit alanı (tapu) | 5.717,80 + 678,70 = **6.396,50 m²** |
| Emsal / TAKS | 0,70 / 0,35 |
| İzin verilen taban / inşaat | 2.238,78 m² / 4.477,55 m² |
| Proje taban / inşaat | **2.230,90 m² / 4.461,80 m²** (TAKS 0,349, emsal 0,698) |
| Konut | 36 adet, 2 kat, taban 8,09 × 7,66 m = 61,97 m², brüt 123,94 m² |
| Blok | 9 adet dörtlü blok (2 × 2 sırt sırta), bloklar arası 6 m |
| Otopark | 43 (40 kapalı otopark + 3 misafir) |
| Özel bahçe | her villada var; en küçüğü 60,8 m², ortalama 84,5 m² |

## Yerleşim

- Parsel yaklaşık 55 m genişliğinde, 115 m uzunluğunda ve kuzey-kuzeydoğu yönünde uzanıyor. Dört konutu yan yana dizen sıralı tipte 9 grup bu parsele sığmıyor. Bu yüzden her blokta dört konut sırt sırta (2 × 2) yerleştirildi ve böylece her konut köşe konut oldu.
- Bloklar iki sıra halinde: doğuda 5 blok (A–E), batıda 4 blok (F–I). Aradaki 11,54 m'lik orta şeridin yüzeyinde 4 m yaya ve acil durum yolu, iki yanında 3,77 m ön bahçeler var.
- Araçlar orta şeridin altındaki tek katlı kapalı otoparka iniyor: 6 m koridor ve tek sıra dik park, 40 araç. Rampa güney girişte, ortak alanın kenarında. Kapalı otopark emsale dahil değil.
- Otopark açıkta kalsaydı yola bakan 14 villanın önü otopark olurdu ve bahçeleri 24 m²'ye düşerdi. Açık otoparkla her villaya bahçe vermek için villa tabanının ~52 m²'ye inmesi gerekirdi; bu da emsalin %17'sini kaybettirirdi.
- Giriş güneyde. Batı sırasının güneyinde havuz, oyun alanı, 3 misafir cebi ve güvenlik kulübesi var.
- Özel bahçeler, her konuta en yakın zemin paylaştırılarak çizildi (Voronoi).

## Seçenek B: şaşırtmalı avlu düzeni (`vaziyet_b.py`, önerilen)

Aynı villa, aynı imar hesabı ve aynı doğu sırası; farklı oturma şekli. Pocket neighborhood (ortak avlu çevresinde toplanan konutlar) ve woonerf (yayaya ayrılmış, kıvrılan paylaşımlı sokak) örneklerinden esinlenildi.

- Batı sırası yarım adım kaydırıldı: her blok karşısında bir blok aralığı görüyor, iki sıra satranç tahtası gibi oturuyor.
- Orta şeritteki 4 m yaya ve itfaiye yolu zikzak çiziyor; her bloğun önünden uzaklaşarak 5,77 m'ye kadar ön bahçe bırakıyor.
- Batıdaki bir blok arası 12 m'ye açıldı: havuz (9 × 4,5 m) ve oyun alanlı avlu.
- Araçlar batı sokağından 22,4 m'lik rampayla kapalı otoparka iniyor (41 yer); sitenin yüzeyinde araç yok.
- En küçük özel bahçe 57,0 m², ortalama 88,8 m² (A'da 60,8 / 84,5 m²).

Çıktılar `cikti/B/` klasöründe. `python sayfa_olustur.py` iki seçeneği tek sayfada karşılaştırır.

## Varsayımlar ve teyit edilmesi gerekenler

- Ada 169'un yalnızca bu iki parselden oluştuğu ve dört yandan yola cepheli olduğu varsayıldı. Bu nedenle tüm cephelerde **5 m çekme** alındı.
- Aynı parseldeki binalar arası mesafe, yan bahçe mesafelerinin toplamı (3 + 3 = **6 m**) olarak alındı.
- TKGM koordinatları yaklaşık ±0,5 m hassasiyette. Bloklar çekme hattına ayrıca **0,50 m pay** bırakılarak yerleştirildi.
- Tevhit sırasında terk (DOP) çıkarsa net alan, taban ve emsal hakları düşer.
- Rampanın ve havuzun bahçe mesafesindeki konumu ile 4 m yaya yolunun itfaiye erişimine yeterliliği belediye ve itfaiyeyle teyit edilmeli.
- Bu çalışma avan önerisidir. Ruhsat projesi için güncel imar durumu belgesi ve aplikasyon krokisi esas alınmalıdır.

## Çalıştırma

```bash
pip install shapely ezdxf pyproj matplotlib
python vaziyet.py         # Seçenek A: cikti/ altına DXF, SVG, PNG ve ozet.json yazar
python vaziyet_b.py       # Seçenek B: cikti/B/ altına aynı çıktıları yazar
python sayfa_olustur.py   # cikti/vaziyet.html: iki seçenekli sunum sayfası
```

`vaziyet.py` başındaki parametreler (çekme, bloklar arası mesafe, yol ve otopark ölçüleri, emsal/TAKS) değiştirilerek yerleşim yeniden hesaplanabilir. Betik konut ölçüsünü ve yerleşim açısını kendisi arar, sonra çekme, bloklar arası mesafe, TAKS, emsal ve otopark kontrollerini yazdırır.

## Çıktılar

- `cikti/vaziyet_plani.dxf`: AutoCAD/NetCAD için, **ITRF96 / 3° TM, DOM 30 (EPSG:5254)** koordinatlarında ve katmanlı (PARSEL, ESKI_PARSEL, CEKME, BLOK, KONUT, YOL, OTOPARK, KAPALI_OTOPARK, RAMPA, BAHCE, ORTAK, HAVUZ, OYUN, OLCU, YAZI). Aplikasyon krokisinin üzerine doğrudan oturur.
- `cikti/vaziyet_plani.svg` ve `.png`: kuzey yukarı plan.
- `cikti/vaziyet.html`: plan, imar hesabı ve konut seçimi olan sunum sayfası.
- `cikti/ozet.json`: alan hesapları, blok köşe koordinatları (TM30) ve kontroller.
