# Sicim Teorisi: anlatım videosu

`sicim-teorisi.mp4`: 1080p, 30 fps, Türkçe seslendirme, gömülü altyazı. `sicim-teorisi.srt` ayrı altyazı dosyasıdır.

- `film.js`: on sahnenin animasyonu (Canvas 2D). `draw(t)` her kareyi yalnızca `t` değerinden üretir.
- `ses/01…10.flac`: sahne seslendirmeleri, `ses/kelimeler.json`: kelime zamanları. Sahneler bu zamanlara göre ilerler.
- `muzik.py`: fon müziğini tamamen kodla sentezler (NumPy).
- `./yap.sh`: videoyu baştan üretir (Node + Playwright, Python 3 + NumPy, ffmpeg gerekir). Yalnızca sesi yenilemek için `SES_YALNIZ=1 ./yap.sh`.
- `node render.js kare 3:9.5`: 3. sahnenin sesinin 9,5. saniyesinden tek kare çıkarır.

Seslendirme VoxCPM2 modeliyle (Apache-2.0, yapay ses) üretildi.
