# RİCA

Yaklaşık on dakikalık, sesli, etkileşimli bir kısa film. Soru: *Yapay zekâ insanlığa hükmetseydi dünya nasıl olurdu?*
Film soruyu anlatmaz, izleyicinin üzerinde dener. (Sürprizi bozmamak için önce izle, sonra koda bak.)

Çalıştırmak için: `python3 -m http.server` ve tarayıcıda `http://localhost:8000`.

| Dosya | Ne yapar |
|---|---|
| `index.html` | Sayfa, yazılar, düğmeler, son karne |
| `film.js` | Akış: her sahne bir `async` işlev, yukarıdan aşağı okunur |
| `sekiller.js` | Bütün görüntüler: yüz, şehir, fener... hepsi 110 bin noktadan (telefonda 62 bin) |
| `motor.js` | WebGL2 nokta bulutu motoru |
| `ses.js` | Ses yolları, döngüler, telsiz etkisi; filmin saati de burada |
| `replik.js` | Altyazılar ve süreler (`kaynak/konusma_isle.py` üretir) |
| `ses/` | Müzik, efekt ve konuşma kayıtları |
| `kaynak/` | Senaryo (`replikler.json`), beste (`muzik.py`), veri hazırlama |

**Müzik** kodla bestelendi: tek bir ninni iki kere yazıldı. Yapay zekânın "düzelttiği" hali majör ve metronomda, Nermin'inki uşşak ve nefesli. Finalde ninni sahibine döner.

**Kaynaklar:** konuşma VoxCPM2 (Apache 2.0, yazılı tariften tasarlanmış sesler), yüz ağı MediaPipe canonical face model (Apache 2.0), kıyılar Natural Earth (kamu malı), çalgı örnekleri MuseScore General (MIT).
