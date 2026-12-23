# 4632 ada 9 parsel · vaziyet etüdü

Bursa / Nilüfer / Odunluk. Emsal 1,25 · zemin + 8 kat · çekmeler: cadde 10 m, yan ve arka yol 5 m, komşu 3 m.
Blok arka sınıra dayalı, bütün daireler ön cephede, zeminde beş dükkan ve önlerinde pergola.

| Dosya | İçerik |
|---|---|
| `4632-9-vaziyet-etudu.pdf` | 10 paftalık A3 set |
| `4632-9-vaziyet.dxf` | Katmanlı çizim, ITRF96 / TM30 (EPSG:5254), metre |
| `geometri.py` | Parsel köşeleri, çekme hatları |
| `tasarim.py` | Vaziyetin ölçüleri ve kontroller (`python3 tasarim.py`) |
| `cizim.py`, `pafta.py`, `dxf.py` | PDF ve DXF üretimi |

```bash
pip install shapely pyproj matplotlib ezdxf pillow numpy
python3 pafta.py && python3 dxf.py
```

Ölçüler `geometri.py` (çekmeler) ve `tasarim.py` (blok, dükkan) içinden değişir; paftalar ve alan hesabı kendiliğinden güncellenir.
Ön etüttür; teyit edilecek kabuller PDF'in 10. paftasındadır.
