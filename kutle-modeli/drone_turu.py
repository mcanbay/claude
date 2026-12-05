"""Google Earth Pro için dron turu (gx:Tour) ve kat kat manzara noktaları üretir.

Çıktı: kutle_drone_turu.kmz  (3B model + parsel + tur + manzara noktaları)
Kullanım:  python drone_turu.py [--kat 8]
Önce `node disa_aktar.js` ile modeller/kutle.dae üretilmiş olmalı.
"""
import argparse, json, math, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
PODIUM_H, FLOOR_H, SLAB, EYE = 4.5, 3.0, 0.32, 1.6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kat", type=int, default=8)
    a = ap.parse_args()
    G = json.loads((HERE / "geometri.json").read_text())
    g, T = G["geo"], G["tower"]
    A, AX, NV = T["origin"], T["axis"], T["normal"]
    U0, U1, DEP = T["u0"], T["u1"], T["depth"]

    def ll(x, y):
        return g["lon0"] + x / g["mlon"], g["lat0"] + y / g["mlat"]

    def P2(u, v):
        return A[0] + AX[0] * u + NV[0] * v, A[1] + AX[1] * u + NV[1] * v

    def bearing(dx, dy):
        return math.degrees(math.atan2(dx, dy)) % 360

    xs = [p[0] for p in G["podium"]]; ys = [p[1] for p in G["podium"]]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    top = PODIUM_H + a.kat * FLOOR_H
    floor_eye = lambda f: PODIUM_H + (f - 1) * FLOOR_H + SLAB + EYE

    def lookat(x, y, alt, heading, tilt, rng):
        lon, lat = ll(x, y)
        return (f"<LookAt><longitude>{lon:.8f}</longitude><latitude>{lat:.8f}</latitude><altitude>{alt:.1f}</altitude>"
                f"<heading>{heading:.1f}</heading><tilt>{tilt:.1f}</tilt><range>{rng:.1f}</range>"
                f"<altitudeMode>relativeToGround</altitudeMode></LookAt>")

    def camera(x, y, alt, heading, tilt=88):
        lon, lat = ll(x, y)
        return (f"<Camera><longitude>{lon:.8f}</longitude><latitude>{lat:.8f}</latitude><altitude>{alt:.2f}</altitude>"
                f"<heading>{heading:.1f}</heading><tilt>{tilt:.1f}</tilt><roll>0</roll>"
                f"<altitudeMode>relativeToGround</altitudeMode></Camera>")

    def fly(view, dur, mode="smooth"):
        return f"<gx:FlyTo><gx:duration>{dur}</gx:duration><gx:flyToMode>{mode}</gx:flyToMode>{view}</gx:FlyTo>"

    def wait(s):
        return f"<gx:Wait><gx:duration>{s}</gx:duration></gx:Wait>"

    # cephe yönleri: dış cephe (-n), avlu/dere tarafı (+n), kuzey ucu (-axis), güney ucu (+axis)
    um, vm = (U0 + U1) / 2, DEP / 2
    sides = [
        ("batı cephesi (sokak)", P2(um, -1.2), bearing(-NV[0], -NV[1])),
        ("doğu cephesi (avlu, Dere Sk.)", P2(um, DEP + 1.2), bearing(NV[0], NV[1])),
        ("kuzey ucu", P2(U0 - 1.2, vm), bearing(-AX[0], -AX[1])),
        ("güney ucu", P2(U1 + 1.2, vm), bearing(AX[0], AX[1])),
    ]
    tower_mid = P2(um, vm)

    views = []  # (ad, açıklama, Camera)
    floors = sorted({1, max(1, a.kat // 2), a.kat})
    for f in floors:
        for name, (x, y), h in sides:
            views.append((f"{f}. kat, {name}", f"Göz yüksekliği zeminden {floor_eye(f):.1f} m, bakış yönü {h:.0f}°",
                          camera(x, y, floor_eye(f), h)))
    roof_eye = top + SLAB + 8  # çatının ~8 m üstünde süzülen dron
    for h in range(0, 360, 45):
        views.append((f"Çatı üstü panorama {h}°", f"Dron, zeminden {roof_eye:.1f} m",
                      camera(tower_mid[0], tower_mid[1], roof_eye, h, 87)))

    # sokak bakışları: hedef = blok ortası, 20 m yükseklik
    def street(dist, bearing_from_center, label):
        b = math.radians(bearing_from_center)
        x, y = cx + dist * math.sin(b), cy + dist * math.cos(b)
        h = bearing(tower_mid[0] - x, tower_mid[1] - y)
        d = math.hypot(tower_mid[0] - x, tower_mid[1] - y)
        tilt = 90 - math.degrees(math.atan2(14 - EYE, d)) * 0.6
        return (label, "Yaya göz hizası, 1,6 m", camera(x, y, EYE, h, tilt))
    street_views = [street(48, 75, "Dere Sk.'tan bakış"), street(46, 160, "Güneydeki yoldan bakış"),
                    street(52, 300, "Kuzeybatıdaki caddeden bakış")]

    tour = [fly(lookat(cx, cy, 0, 0, 0, 1600), 0.1, "bounce"), wait(1.5),
            fly(lookat(cx, cy, 10, -25, 58, 300), 6), wait(1)]
    for i in range(1, 37):  # 360° yörünge
        tour.append(fly(lookat(cx, cy, 12, -25 + i * 10, 62, 210), 1.1))
    for label, _, cam in street_views:
        tour += [fly(cam, 4), wait(2.5)]
    for name, _, cam in views:
        tour += [fly(cam, 3), wait(2)]
    tour += [fly(lookat(cx, cy, 10, 20, 50, 420), 6), wait(1)]

    vfolder = "\n".join(f"<Placemark><name>{escape(n)}</name><description>{escape(d)}</description>{c}</Placemark>"
                        for n, d, c in street_views + views)
    parcel = " ".join("%.8f,%.8f,0" % ll(*p) for p in G["parcel"] + [G["parcel"][0]])
    doc = f"""<?xml version="1.0" encoding="utf-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2" xmlns:gx="http://www.google.com/kml/ext/2.2"><Document>
  <name>4632/9 dron turu ve manzaralar</name><open>1</open>
  {lookat(cx, cy, 10, -25, 58, 300)}
  <Style id="parsel"><LineStyle><color>ff1f5aff</color><width>3</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle></Style>
  <gx:Tour><name>Dron turu (oynatmak için çift tıklayın)</name><gx:Playlist>
    {"".join(tour)}
  </gx:Playlist></gx:Tour>
  <Placemark><name>3B kütle: zemin dükkânlar + {a.kat} kat konut</name>
    <Model><altitudeMode>relativeToGround</altitudeMode>
      <Location><longitude>{g["lon0"]:.9f}</longitude><latitude>{g["lat0"]:.9f}</latitude><altitude>0</altitude></Location>
      <Orientation><heading>0</heading><tilt>0</tilt><roll>0</roll></Orientation><Scale><x>1</x><y>1</y><z>1</z></Scale>
      <Link><href>modeller/kutle.dae</href></Link></Model></Placemark>
  <Placemark><name>4632/9 parsel (TKGM)</name><styleUrl>#parsel</styleUrl><Polygon><tessellate>1</tessellate><altitudeMode>clampToGround</altitudeMode>
    <outerBoundaryIs><LinearRing><coordinates>{parcel}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>
  <Folder><name>Manzara noktaları (çift tıklayın)</name><open>0</open>
{vfolder}
  </Folder>
</Document></kml>
"""
    with zipfile.ZipFile(HERE / "kutle_drone_turu.kmz", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("doc.kml", doc)
        z.write(HERE / "modeller" / "kutle.dae", "modeller/kutle.dae")
    dur = 0.1 + 1.5 + 6 + 1 + 36 * 1.1 + len(street_views) * 6.5 + len(views) * 5 + 7


    print(f"kutle_drone_turu.kmz: {len(views) + len(street_views)} manzara noktası, tur ≈ {dur / 60:.1f} dk")
    for n, _, h in sides:
        print(f"  {n}: {h:.0f}°")


if __name__ == "__main__":
    main()
