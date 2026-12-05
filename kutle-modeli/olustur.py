"""geometri.json'u index.html'e gömer ve Google Earth için 3B KML üretir.

Kullanım:  python olustur.py [--kat 8]
"""
import argparse, json, math, re
from pathlib import Path

HERE = Path(__file__).parent
PODIUM_H, FLOOR_H, SLAB, PARAPET = 4.5, 3.0, 0.32, 0.9


def ruv(T, ua, ub, va, vb, rs, re_, n=8):
    R = T["r"]
    out = []
    if rs:
        out += [(ua + R + R * math.cos(math.pi + math.pi / 2 * i / n), va + R + R * math.sin(math.pi + math.pi / 2 * i / n)) for i in range(n + 1)]
    else:
        out.append((ua, va))
    if re_:
        out += [(ub - R + R * math.cos(1.5 * math.pi + math.pi / 2 * i / n), va + R + R * math.sin(1.5 * math.pi + math.pi / 2 * i / n)) for i in range(n + 1)]
    else:
        out.append((ub, va))
    out += [(ub, vb), (ua, vb)]
    return out


def tower_ring(G):
    T = G["tower"]
    A, ax, nv = T["origin"], T["axis"], T["normal"]
    uv = ruv(T, T["u0"], T["u1"], 0, T["depth"], True, True)
    return [(A[0] + ax[0] * u + nv[0] * v, A[1] + ax[1] * u + nv[1] * v) for u, v in uv]


def to_ll(G, p):
    g = G["geo"]
    return g["lon0"] + p[0] / g["mlon"], g["lat0"] + p[1] / g["mlat"]


def kml_poly(G, name, ring, h, color):
    pts = list(ring) + [ring[0]]
    coords = " ".join("%.8f,%.8f,%.2f" % (*to_ll(G, p), h) for p in pts)
    return f"""  <Placemark><name>{name}</name><styleUrl>#{color}</styleUrl>
    <Polygon><extrude>1</extrude><altitudeMode>relativeToGround</altitudeMode>
      <outerBoundaryIs><LinearRing><coordinates>{coords}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kat", type=int, default=8, help="konut kat sayısı (zemin dükkân hariç)")
    a = ap.parse_args()
    G = json.loads((HERE / "geometri.json").read_text())

    html = (HERE / "index.html").read_text()
    html = re.sub(r"/\*GEO\*/.*?/\*GEO\*/", lambda m: "/*GEO*/" + json.dumps(G, separators=(",", ":")) + "/*GEO*/", html, flags=re.S)
    (HERE / "index.html").write_text(html)

    top = PODIUM_H + a.kat * FLOOR_H
    parcel = [(p[0], p[1]) for p in G["parcel"]]
    parcel_coords = " ".join("%.8f,%.8f,0" % to_ll(G, p) for p in parcel + [parcel[0]])
    kml = f"""<?xml version="1.0" encoding="utf-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
  <name>Odunluk 4632 ada 9 parsel - kütle modeli</name>
  <Style id="dukkan"><LineStyle><color>ff9a8a7a</color></LineStyle><PolyStyle><color>ffd8d2c8</color></PolyStyle></Style>
  <Style id="konut"><LineStyle><color>ff606060</color></LineStyle><PolyStyle><color>fff4f4f4</color></PolyStyle></Style>
  <Style id="parsel"><LineStyle><color>ff1f5aff</color><width>3</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle></Style>
  <Placemark><name>4632/9 parsel</name><styleUrl>#parsel</styleUrl><Polygon><altitudeMode>clampToGround</altitudeMode>
    <outerBoundaryIs><LinearRing><coordinates>{parcel_coords}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>
{kml_poly(G, "Zemin kat dükkânlar (4,5 m)", G["podium"], PODIUM_H, "dukkan")}
{kml_poly(G, f"Konut bloğu ({a.kat} kat, {a.kat * 6} daire, {top:.1f} m)", tower_ring(G), top, "konut")}
</Document></kml>
"""
    (HERE / "kutle_modeli_3d.kml").write_text(kml)
    print("index.html güncellendi, kutle_modeli_3d.kml yazıldı; bina yüksekliği %.2f m" % top)


if __name__ == "__main__":
    main()
