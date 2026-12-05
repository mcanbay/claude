"""geometri.json ve arazi verisini index.html'e gömer, Google Earth dosyalarını üretir.

Kullanım:  python olustur.py [--kat 8] [--three-dir KLASOR]
  --three-dir: three.min.js ve OrbitControls.js (r128) bulunan klasör; verilirse
               internet gerektirmeyen kutle_modeli_tek_dosya.html de yazılır.
Google Earth KMZ'si için önce `node disa_aktar.js` ile modeller/kutle.dae üretilmiş olmalı.
"""
import argparse, base64, json, math, re, zipfile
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
    ap.add_argument("--three-dir", help="three.min.js ve OrbitControls.js klasörü")
    a = ap.parse_args()
    G = json.loads((HERE / "geometri.json").read_text())

    html = (HERE / "index.html").read_text()
    html = re.sub(r"/\*GEO\*/.*?/\*GEO\*/", lambda m: "/*GEO*/" + json.dumps(G, separators=(",", ":")) + "/*GEO*/", html, flags=re.S)
    ar = "null"
    if (HERE / "arazi" / "arazi.json").exists():
        M = json.loads((HERE / "arazi" / "arazi.json").read_text())
        img = base64.b64encode((HERE / "arazi" / "uydu.jpg").read_bytes()).decode()
        ar = json.dumps({"bbox": M["bbox"], "capture": M["capture"], "credit": M["credit"],
                         "img": "data:image/jpeg;base64," + img}, ensure_ascii=False, separators=(",", ":"))
    html = re.sub(r"/\*ARAZI\*/.*?/\*ARAZI\*/", lambda m: "/*ARAZI*/" + ar + "/*ARAZI*/", html, flags=re.S)
    (HERE / "index.html").write_text(html)
    if a.three_dir:
        td = Path(a.three_dir)
        one = html.replace('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>',
                           "<script>/* three.js r128, MIT lisansı */\n" + (td / "three.min.js").read_text() + "\n</script>")
        one = one.replace('<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>',
                          "<script>/* three.js OrbitControls r128, MIT lisansı */\n" + (td / "OrbitControls.js").read_text() + "\n</script>")
        (HERE / "kutle_modeli_tek_dosya.html").write_text(one)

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

    dae = HERE / "modeller" / "kutle.dae"
    if dae.exists():
        g = G["geo"]
        setback = " ".join("%.8f,%.8f,0" % to_ll(G, p) for p in G["setback"] + [G["setback"][0]])
        doc = f"""<?xml version="1.0" encoding="utf-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
  <name>Odunluk 4632 ada 9 parsel - 3B kütle</name>
  <open>1</open>
  <LookAt><longitude>{g["lon0"] + 30 / g["mlon"]:.7f}</longitude><latitude>{g["lat0"] - 70 / g["mlat"]:.7f}</latitude><altitude>0</altitude>
    <heading>-20</heading><tilt>62</tilt><range>230</range><altitudeMode>relativeToGround</altitudeMode></LookAt>
  <Style id="parsel"><LineStyle><color>ff1f5aff</color><width>3</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle></Style>
  <Style id="sinir"><LineStyle><color>ccffffff</color><width>1.5</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle></Style>
  <Placemark><name>3B kütle: zemin dükkânlar + {a.kat} kat konut ({a.kat * 6} daire)</name>
    <description>Dükkân kütlesi 4,50 m, konut katları 3,00 m. Çatı kotu {top:.2f} m (zeminden).</description>
    <Model><altitudeMode>relativeToGround</altitudeMode>
      <Location><longitude>{g["lon0"]:.9f}</longitude><latitude>{g["lat0"]:.9f}</latitude><altitude>0</altitude></Location>
      <Orientation><heading>0</heading><tilt>0</tilt><roll>0</roll></Orientation>
      <Scale><x>1</x><y>1</y><z>1</z></Scale>
      <Link><href>modeller/kutle.dae</href></Link></Model></Placemark>
  <Placemark><name>4632/9 parsel (TKGM)</name><styleUrl>#parsel</styleUrl><Polygon><tessellate>1</tessellate><altitudeMode>clampToGround</altitudeMode>
    <outerBoundaryIs><LinearRing><coordinates>{parcel_coords}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>
  <Placemark><name>Yapı yaklaşma sınırı (plandan)</name><styleUrl>#sinir</styleUrl><Polygon><tessellate>1</tessellate><altitudeMode>clampToGround</altitudeMode>
    <outerBoundaryIs><LinearRing><coordinates>{setback}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>
</Document></kml>
"""
        with zipfile.ZipFile(HERE / "kutle_modeli_google_earth.kmz", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("doc.kml", doc)
            z.write(dae, "modeller/kutle.dae")
    print("index.html güncellendi, KML/KMZ yazıldı; bina yüksekliği %.2f m" % top)


if __name__ == "__main__":
    main()
