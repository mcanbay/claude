# "Yarım" – TN İnşaat reklam filmi

65 saniyelik, stop-motion görünümlü 3B kısa film. Kimsenin almadığı yarım bir tuğla kapı tutmayı, masa ayağı ve kale direği olmayı dener, olmaz.
Sonunda duvardaki tek boşluğun tam kendisi kadar olduğu anlaşılır. **TN İnşaat. Yarım bırakmaz.**

| Dosya | Ne işe yarar |
|---|---|
| `kurgu.py` | Zaman çizelgesi: çekim süreleri, anlatıcı ve müzik girişleri |
| `atolye.py` | Karakterler, malzemeler, dekor, ışık ve kamera |
| `cekimler.py` | 11 çekim; her biri verilen saniyedeki pozu kurar |
| `cek.py` | Kareleri üretir (Blender Cycles) |
| `ses.py` | Anlatıcı, müzik ve efekt miksi |
| `montaj.py` | Kareler + ses → film |

## Yeniden üretmek

```bash
pip install -r requirements.txt     # Python 3.13; ayrıca ffmpeg ve Inter yazı tipi gerekir
python doku_indir.py                # Poly Haven dokuları (CC0)
./cekim_hepsi.sh                    # 4 çekirdekte yaklaşık 6 saat; yarıda kalırsa yeniden çalıştırın
python ses.py
python montaj.py                    # cikti/TN_Insaat_Yarim.mp4
python montaj.py --altyazi --ad TN_Insaat_Yarim_altyazili
```

Tek kareye bakmak için: `python cek.py kapanis --zaman 4.8 --olcek 50 --ornek 12 --cikti deneme`

Anlatıcı sesi, müzik ve bazı efektler ElevenLabs ile üretildi (`ses/`).
