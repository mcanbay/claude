"""Parsel çevresinin uydu görüntüsünü ve arazi yüksekliklerini indirir.

- Uydu: Esri Wayback arşivinde parselin en güncel tarihli çekimi (dron videosundaki seçimle aynı).
- Yükseklik: AWS Terrain Tiles (terrarium, SRTM/ALOS kaynaklı, ~30 m çözünürlük).
Çıktı: arazi/uydu.jpg ve arazi/arazi.json (kapsam, çekim tarihi, yükseklik ızgarası).

Kullanım:  python arazi_verisi.py [--yaricap 170] [--zoom 19]
"""
import argparse, io, json, math, sys
from pathlib import Path

import numpy as np
import requests
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "arsa-drone-video"))
from drone_video import Proj, choose_wayback, fetch_mosaic  # noqa: E402

TERRAIN = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


def lonlat_of_pixel(px, py, z):
    n = 256 * 2 ** z
    lon = px / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n))))
    return lon, lat


def terrain_grid(lon_w, lat_s, lon_e, lat_n, z=15, steps=41):
    """Kapsam üzerinde steps x steps yükseklik ızgarası (m), çift doğrusal örnekleme."""
    n = 2 ** z
    def frac(lon, lat):
        x = (lon + 180) / 360 * n
        s = math.sin(math.radians(lat))
        y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
        return x, y
    x0, y1 = frac(lon_w, lat_s); x1, y0 = frac(lon_e, lat_n)
    tiles = {}
    for tx in range(int(x0), int(x1) + 1):
        for ty in range(int(y0), int(y1) + 1):
            r = requests.get(TERRAIN.format(z=z, x=tx, y=ty), timeout=30)
            r.raise_for_status()
            a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"), dtype=np.float64)
            tiles[(tx, ty)] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    def h(x, y):
        px, py = x * 256 - 0.5, y * 256 - 0.5
        ix, iy = math.floor(px), math.floor(py); fx, fy = px - ix, py - iy
        def at(gx, gy):
            t = tiles[(gx // 256, gy // 256)]
            return t[gy % 256, gx % 256]
        return ((at(ix, iy) * (1 - fx) + at(ix + 1, iy) * fx) * (1 - fy)
                + (at(ix, iy + 1) * (1 - fx) + at(ix + 1, iy + 1) * fx) * fy)
    rows = []
    for j in range(steps):  # kuzeyden güneye
        lat = lat_n + (lat_s - lat_n) * j / (steps - 1)
        row = []
        for i in range(steps):
            lon = lon_w + (lon_e - lon_w) * i / (steps - 1)
            row.append(round(h(*frac(lon, lat)), 2))
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yaricap", type=float, default=170)
    ap.add_argument("--zoom", type=int, default=19)
    ap.add_argument("--cache", default=str(HERE / ".karo_onbellek"))
    a = ap.parse_args()
    G = json.loads((HERE / "geometri.json").read_text())
    lon0, lat0 = G["geo"]["lon0"], G["geo"]["lat0"]
    proj = Proj(lon0, lat0)
    wb = choose_wayback(lon0, lat0, a.zoom)
    img, origin, st = fetch_mosaic(wb["tile_url"], a.zoom, proj, a.yaricap, a.cache)
    print("karolar:", st)
    out = HERE / "arazi"; out.mkdir(exist_ok=True)
    Image.fromarray(img[..., ::-1]).save(out / "uydu.jpg", quality=84, optimize=True)
    h, w = img.shape[:2]
    lon_w, lat_n = lonlat_of_pixel(origin[0], origin[1], a.zoom)
    lon_e, lat_s = lonlat_of_pixel(origin[0] + w, origin[1] + h, a.zoom)
    cap = wb.get("capture")
    meta = {
        "bbox": [lon_w, lat_s, lon_e, lat_n],
        "release": wb["release"],
        "capture": cap["date"].isoformat() if cap else None,
        "source": cap["source"] if cap else "",
        "credit": "Uydu: Esri Wayback" + (", " + cap["source"] if cap and cap["source"] else ""),
        "terrain": terrain_grid(lon_w, lat_s, lon_e, lat_n),
    }
    (out / "arazi.json").write_text(json.dumps(meta, ensure_ascii=False))
    print("çekim:", meta["capture"], meta["source"], "boyut:", w, h)


if __name__ == "__main__":
    main()
