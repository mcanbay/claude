"""Bursa / Nilüfer / İrfaniye, 169 ada 1 + 2 parsel (tevhit) için
36 konutlu (9 x dörtlü blok, 2 katlı villa) vaziyet planı üreticisi.

Girdi : TKGM Parsel Sorgu'dan indirilen iki KML dosyası (data/ klasörü).
Çıktı : cikti/ klasörüne
  - vaziyet_plani.dxf   (ITRF96 / TM30, EPSG:5254 koordinatlarında, katmanlı)
  - vaziyet_plani.svg   (kuzey yukarı, metre ölçekli)
  - vaziyet_plani.png   (önizleme)
  - ozet.json           (alan hesapları, blok koordinatları, kontroller)

Çalıştırma:
  pip install shapely ezdxf pyproj matplotlib
  python vaziyet.py
"""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment
from pyproj import Transformer
from shapely import affinity
from shapely.ops import voronoi_diagram
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "cikti"

# --------------------------------------------------------------------------
# İmar ve tasarım parametreleri
# --------------------------------------------------------------------------
EMSAL = 0.70
TAKS = 0.35
KONUT_SAYISI = 36
BLOK_KONUT = 4                # dörtlü blok (2 x 2 sırt sırta)
KAT = 2
CEKME = 5.0                   # tüm cephelerde bahçe mesafesi (ada dört yandan yola cepheli varsayımı)
BLOK_ARASI = 6.0              # aynı parselde binalar arası = yan bahçeler toplamı (3 + 3)
PAY = 0.5                     # çekme hattına bırakılan güvenlik payı (koordinat hassasiyeti ~1 m)
YOL = 5.5                     # site içi iki yönlü araç yolu
OTOPARK_D = 5.0               # dik park derinliği
OTOPARK_G = 2.5               # dik park genişliği
YESIL = 0.5                   # yol bölgesinin iki kenarında bitki/bordür şeridi
YAYA_YOLU = 4.0               # orta şeritte yaya + acil durum (itfaiye) yolu
RAMPA_G = 6.0                 # kapalı otopark rampası genişliği (çift yön)
RAMPA_L = 22.0                # rampa boyu (~%15 eğim, 3 m kot farkı + geçişler)
MISAFIR = 3                   # girişte yüzey misafir otoparkı
HAVUZ = (5.0, 10.0)           # ortak alanda havuz (en x boy)

TM = Transformer.from_crs(4326, 5254, always_xy=True)   # ITRF96 / 3° TM, DOM 30


# --------------------------------------------------------------------------
# KML okuma
# --------------------------------------------------------------------------
def tr_sayi(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def kml_oku(path: Path) -> dict:
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    root = ET.parse(path).getroot()
    pm = root.find(".//k:Placemark", ns)
    veri = {d.get("name"): d.find("k:value", ns).text for d in pm.findall(".//k:Data", ns)}
    coords = pm.find(".//k:coordinates", ns).text.split()
    ll = [tuple(map(float, c.split(",")[:2])) for c in coords]
    tm = [TM.transform(lon, lat) for lon, lat in ll]
    return {"veri": veri, "tm": Polygon(tm)}


# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------
def dikey_aralik(poly: Polygon, x0: float, x1: float, n: int = 60) -> tuple[float, float]:
    """[x0, x1] şeridinin tamamı boyunca poligon içinde kalan en geniş y aralığı."""
    lo, hi = -1e9, 1e9
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        seg = poly.intersection(LineString([(x, -1e4), (x, 1e4)]))
        ys = [c[1] for c in seg.coords] if seg.geom_type == "LineString" else \
             [c[1] for g in seg.geoms for c in g.coords]
        lo, hi = max(lo, min(ys)), min(hi, max(ys))
    return lo, hi


def yatay_aralik(poly: Polygon, y0: float, y1: float, n: int = 120) -> tuple[float, float]:
    lo, hi = -1e9, 1e9
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        seg = poly.intersection(LineString([(-1e4, y), (1e4, y)]))
        xs = [c[0] for c in seg.coords] if seg.geom_type == "LineString" else \
             [c[0] for g in seg.geoms for c in g.coords]
        lo, hi = max(lo, min(xs)), min(hi, max(xs))
    return lo, hi


def kenarlar(poly: Polygon):
    c = list(poly.exterior.coords)
    return [(c[i], c[i + 1], math.dist(c[i], c[i + 1])) for i in range(len(c) - 1)]


# --------------------------------------------------------------------------
# Ana hesap
# --------------------------------------------------------------------------
def hesapla() -> dict:
    p1 = kml_oku(DATA / "169-ada-1-parsel.kml")
    p2 = kml_oku(DATA / "169-ada-2-parsel.kml")
    tapu_alan = tr_sayi(p1["veri"]["Alan"]) + tr_sayi(p2["veri"]["Alan"])
    parsel_tm = unary_union([p1["tm"], p2["tm"]]).buffer(0.01, join_style=2).buffer(-0.01, join_style=2)
    parsel_tm = parsel_tm.simplify(0.02)

    # Yerel çerçeve: parselin uzun ekseni düşey (v), kısa ekseni yatay (u)
    O = parsel_tm.centroid
    mrr = list(parsel_tm.minimum_rotated_rectangle.exterior.coords)
    sides = [(mrr[i], mrr[i + 1]) for i in range(4)]
    a_, b_ = max(sides, key=lambda s: math.dist(*s))
    phi = math.degrees(math.atan2(b_[1] - a_[1], b_[0] - a_[0]))
    if phi < 0:
        phi += 180
    rot0 = 90 - phi                      # TM -> yerel döndürme açısı (derece), başlangıç

    taks_sinir = TAKS * tapu_alan
    emsal_sinir = EMSAL * tapu_alan
    F = min(taks_sinir / KONUT_SAYISI, emsal_sinir / (KONUT_SAYISI * KAT))
    F = math.floor(F * 10) / 10 - 0.1                 # konut başına taban alanı (pay bırakılmış)
    RZ = YESIL + YOL + OTOPARK_D + YESIL               # iki sütun arası yol bölgesi

    # Yerleşim açısı ve beşli sütun tarafı arayışı. Konut ölçüsü:
    # a = yola dik derinlik, b = yola paralel genişlik; a, yol bölgesinden sonra kalan genişlikten çıkar.
    adaylar = []
    for k in range(-30, 31):
        rot_ = rot0 + k * 0.1
        P_ = affinity.rotate(affinity.translate(parsel_tm, -O.x, -O.y), rot_, origin=(0, 0))
        Bp_ = P_.buffer(-(CEKME + PAY), join_style=2)
        xw0_, xe1_ = yatay_aralik(Bp_, Bp_.bounds[1] + 12, Bp_.bounds[3] - 12)
        a = math.floor((xe1_ - xw0_ - RZ) / 4 * 100) / 100
        b = math.ceil(F / a * 100) / 100 if False else math.floor(F / a * 100) / 100
        bw = 2 * a
        wlo, whi = dikey_aralik(Bp_, xw0_, xw0_ + bw, 24)
        elo, ehi = dikey_aralik(Bp_, xe1_ - bw, xe1_, 24)
        gerek = lambda n: n * 2 * b + (n - 1) * BLOK_ARASI
        for besli in ("dogu", "bati"):
            n_w, n_e = (4, 5) if besli == "dogu" else (5, 4)
            fw = (whi - wlo) - gerek(n_w)
            fe = (ehi - elo) - gerek(n_e)
            adaylar.append((min(fw, fe), rot_, besli, a, b))
    adaylar.sort(reverse=True)
    artik, rot, besli, a, b = adaylar[0]
    if artik < 0:
        raise SystemExit(f"Bu parametrelerle 9 dörtlü blok sığmıyor (eksik {-artik:.2f} m).")

    def yerel(g):
        return affinity.rotate(affinity.translate(g, -O.x, -O.y), rot, origin=(0, 0))

    def tmye(g):
        return affinity.translate(affinity.rotate(g, -rot, origin=(0, 0)), O.x, O.y)

    P = yerel(parsel_tm)
    B = P.buffer(-CEKME, join_style=2)                 # yapı yaklaşma sınırı
    Bp = P.buffer(-(CEKME + PAY), join_style=2)        # paylı yerleşim sınırı
    xw0, xe1 = yatay_aralik(Bp, Bp.bounds[1] + 12, Bp.bounds[3] - 12)
    F = a * b
    bw, bl = 2 * a, 2 * b

    # Sütunlar
    xw1 = xw0 + bw
    xe0 = xe1 - bw
    wlo, whi = dikey_aralik(Bp, xw0, xw1)
    elo, ehi = dikey_aralik(Bp, xe0, xe1)

    bloklar = []
    harf = iter("ABCDEFGHI")

    def sutun(x0, x1, lo, hi, n, hizala):
        uzun = n * bl + (n - 1) * BLOK_ARASI
        if hizala == "orta":
            y = lo + ((hi - lo) - uzun) / 2
        else:  # kuzeye yasla (güneyde, girişte ortak alan kalsın)
            y = hi - uzun
        out = []
        for _ in range(n):
            out.append(box(x0, y, x1, y + bl))
            y += bl + BLOK_ARASI
        return out

    if besli == "dogu":
        bati = sutun(xw0, xw1, wlo, whi, 4, "kuzey")
        dogu = sutun(xe0, xe1, elo, ehi, 5, "orta")
        bes, dort = dogu, bati
    else:
        bati = sutun(xw0, xw1, wlo, whi, 5, "orta")
        dogu = sutun(xe0, xe1, elo, ehi, 4, "kuzey")
        bes, dort = bati, dogu

    # Blok adlandırma: beşli sütun güneyden kuzeye (A-E), dörtlü sütun kuzeyden güneye (F-I)
    sirali = sorted(bes, key=lambda g: g.bounds[1]) + sorted(dort, key=lambda g: -g.bounds[1])
    no = 1
    konutlar = []
    for g in sirali:
        h = next(harf)
        x0, y0, x1, y1 = g.bounds
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        units = [box(x0, y0, cx, cy), box(cx, y0, x1, cy), box(cx, cy, x1, y1), box(x0, cy, cx, y1)]
        ulist = []
        for u in units:
            ulist.append({"no": no, "geom": u, "blok": h})
            no += 1
        bloklar.append({"ad": h, "geom": g, "sutun": "bati" if g in bati else "dogu", "konutlar": ulist})
        konutlar.extend(ulist)

    tum_bloklar = [bl_["geom"] for bl_ in bloklar]
    kuzey_ust = max(g.bounds[3] for g in tum_bloklar)

    # Orta şerit (iki blok sırası arası). Yüzeyde yalnız yaya ve acil durum yolu,
    # iki yanında ön bahçeler; araçlar şeridin altındaki kapalı otoparka iner.
    zx0, zx1 = xw1, xe0
    zc = (zx0 + zx1) / 2
    rx0, rx1 = zc - YAYA_YOLU / 2, zc + YAYA_YOLU / 2
    yol_alt = P.bounds[1] - 1
    yol_ust = kuzey_ust
    yol = box(rx0, yol_alt, rx1, yol_ust).intersection(P)
    yesil_seritler = []
    yaya_gecitleri = []

    # Ortak alan: dörtlü sütunun güneyinde kalan boşluk (son bloğa 3 m bahçe payı)
    dort_alt = min(g.bounds[1] for g in dort)
    if besli == "dogu":
        ortak = box(P.bounds[0] - 1, P.bounds[1] - 1, zx0, dort_alt - BLOK_ARASI / 2).intersection(P)
        ramp_x = (zx0 - 0.5 - RAMPA_G, zx0 - 0.5)
        mis_x = (rx0 - 2.5, rx0)
    else:
        ortak = box(zx1, P.bounds[1] - 1, P.bounds[2] + 1, dort_alt - BLOK_ARASI / 2).intersection(P)
        ramp_x = (zx1 + 0.5, zx1 + 0.5 + RAMPA_G)
        mis_x = (rx1, rx1 + 2.5)

    # Rampa: parsel sınırından içeri, ortak alanın yol tarafında; dibinde garaja bağlanır
    ry0 = dikey_aralik(P, *ramp_x)[0]
    ry1 = ry0 + RAMPA_L
    rampa = box(ramp_x[0], ry0, ramp_x[1], ry1).intersection(P)

    # Kapalı otopark: orta şeridin altında, yapı yaklaşma hattı içinde, tek sıra dik park + 6 m koridor
    gy0, gy1 = dikey_aralik(B, zx0, zx1)
    gy0 += 0.5
    gy1 = min(gy1 - 0.5, kuzey_ust)
    baglanti = box(min(ramp_x[0], zx0), ry1 - 6.0, max(ramp_x[1], zx1), ry1)
    garaj = unary_union([box(zx0, gy0, zx1, gy1), baglanti])
    if besli == "dogu":
        px0, px1 = zx1 - OTOPARK_D, zx1
    else:
        px0, px1 = zx0, zx0 + OTOPARK_D
    parklar = []
    y = gy0
    while y + OTOPARK_G <= gy1 + 1e-6:
        parklar.append(box(px0, y, px1, y + OTOPARK_G))
        y += OTOPARK_G

    # Misafir otoparkı: girişte, yaya yolunun yanında yola paralel cepler (6.0 x 2.5)
    misafir = []
    my = dikey_aralik(B, *mis_x)[0] + 0.5
    while my + 6.0 <= dort_alt - BLOK_ARASI / 2 - 0.5 and len(misafir) < MISAFIR:
        misafir.append(box(mis_x[0], my, mis_x[1], my + 6.0))
        my += 6.0
    ortak = ortak.difference(rampa.buffer(0.01))
    if misafir:
        ortak = ortak.difference(unary_union(misafir).buffer(0.01))

    # Havuz ve oyun alanı: ortak alanın içinde, rampa, otopark ve sınırdan uzak
    engel = unary_union([rampa, *misafir]).buffer(1.5, join_style=2)
    ic = ortak.buffer(-1.0, join_style=2).intersection(P.buffer(-3.0, join_style=2)).difference(engel)
    if ic.geom_type == "MultiPolygon":
        ic = max(ic.geoms, key=lambda g: g.area)
    ox0, oy0, ox1, oy1 = ic.bounds

    def yerlestir(w, h, tercih):
        en_iyi, secim = None, None
        for i in range(0, 60):
            for j in range(0, 60):
                cx_ = ox0 + (ox1 - ox0) * i / 59
                cy_ = oy0 + (oy1 - oy0) * j / 59
                g = box(cx_ - w / 2, cy_ - h / 2, cx_ + w / 2, cy_ + h / 2)
                if ic.contains(g):
                    s = tercih(cx_, cy_)
                    if en_iyi is None or s > en_iyi:
                        en_iyi, secim = s, g
        return secim

    havuz = yerlestir(HAVUZ[0], HAVUZ[1], lambda x, y: y) or Polygon()
    if not havuz.is_empty:
        ic = ic.difference(havuz.buffer(1.5, join_style=2))
        if ic.geom_type == "MultiPolygon":
            ic = max(ic.geoms, key=lambda g: g.area)
        ox0, oy0, ox1, oy1 = ic.bounds
    oyun = Polygon()
    for w_, h_ in ((7.0, 9.0), (6.0, 8.0), (6.0, 6.0), (5.0, 6.0), (5.0, 5.0)):
        g = yerlestir(w_, h_, lambda x, y: -y)
        if g is not None:
            oyun = g
            break
    # Güvenlik kulübesi: girişte, yaya yolunun rampa olmayan tarafında
    giris_y = dikey_aralik(P, rx0, rx1)[0]
    kx0 = rx1 + 0.5 if besli == "dogu" else rx0 - 3.5
    kulube = box(kx0, giris_y + 1.0, kx0 + 3.0, giris_y + 4.0)

    # Özel bahçeler: konut merkezlerine göre Voronoi; yaya yolu, ortak alan ve rampa dışındaki zemin
    bahce_zemin = P.difference(yol).difference(ortak).difference(rampa).difference(kulube.buffer(0.5))
    for m_ in misafir:
        bahce_zemin = bahce_zemin.difference(m_)
    merkezler = MultiPoint([u["geom"].centroid for u in konutlar])
    vor = voronoi_diagram(merkezler, envelope=P.envelope.buffer(50))
    for u in konutlar:
        c = u["geom"].centroid
        hucre = next(cell for cell in vor.geoms if cell.contains(c))
        # konut, kendi bloğunun dışına taşmayacak şekilde: blok içindeki diğer konutları çıkar
        bahce = hucre.intersection(bahce_zemin).difference(unary_union(tum_bloklar))
        if bahce.geom_type == "MultiPolygon":
            parcalar = sorted(bahce.geoms, key=lambda g: g.area)
            bahce = parcalar[-1]
            ortak = unary_union([ortak, *parcalar[:-1]])
        u["bahce"] = bahce

    # ---------------- Kontroller ----------------
    kontroller = []
    for bl_ in bloklar:
        ok = B.buffer(1e-6).contains(bl_["geom"])
        kontroller.append((f"{bl_['ad']} bloğu çekme hattı içinde", ok))
    min_ara = min(g1.distance(g2) for i, g1 in enumerate(tum_bloklar) for g2 in tum_bloklar[i + 1:])
    kontroller.append((f"Bloklar arası en az mesafe {min_ara:.2f} m ≥ {BLOK_ARASI:.2f} m", min_ara >= BLOK_ARASI - 1e-6))
    taban = KONUT_SAYISI * F
    insaat = taban * KAT
    kontroller.append((f"TAKS {taban:.2f} ≤ {taks_sinir:.2f} m²", taban <= taks_sinir))
    kontroller.append((f"Emsal {insaat:.2f} ≤ {emsal_sinir:.2f} m²", insaat <= emsal_sinir))
    kontroller.append((f"Otopark {len(parklar) + len(misafir)} ≥ {KONUT_SAYISI} konut", len(parklar) + len(misafir) >= KONUT_SAYISI))
    min_cekme = min(P.exterior.distance(g) for g in tum_bloklar)
    en_kucuk = min(u["bahce"].area for u in konutlar)
    kontroller.append((f"Her villanın özel bahçesi var, en küçüğü {en_kucuk:.1f} m²", en_kucuk >= 50))
    kontroller.append((f"Parsel sınırına en yakın blok {min_cekme:.2f} m ≥ {CEKME:.2f} m", min_cekme >= CEKME))

    return dict(
        p1=p1, p2=p2, tapu_alan=tapu_alan, P=P, B=B, rot=rot, O=(O.x, O.y), tmye=tmye,
        a=a, b=b, F=F, bloklar=bloklar, konutlar=konutlar, yol=yol, yesil_seritler=yesil_seritler,
        yaya_gecitleri=yaya_gecitleri, oyun=oyun, rx=(rx0, rx1), px=(rx1, zx1), artik=artik,
        rampa=rampa, garaj=garaj, zx=(zx0, zx1),
        parklar=parklar, misafir=misafir, ortak=ortak, havuz=havuz, kulube=kulube,
        taks_sinir=taks_sinir, emsal_sinir=emsal_sinir, taban=taban, insaat=insaat,
        kontroller=kontroller, min_ara=min_ara, besli=besli,
        p1_tm=yerel(p1["tm"]), p2_tm=yerel(p2["tm"]),
    )


# --------------------------------------------------------------------------
# DXF
# --------------------------------------------------------------------------
KATMANLAR = {
    "PARSEL": 7, "ESKI_PARSEL": 8, "CEKME": 1, "BLOK": 5, "KONUT": 4, "YOL": 9, "YESIL": 3, "OYUN": 40,
    "OTOPARK": 3, "KAPALI_OTOPARK": 30, "RAMPA": 8, "BAHCE": 82, "ORTAK": 62, "HAVUZ": 150, "YAZI": 7, "OLCU": 2, "KUZEY": 7,
}


def dxf_yaz(r: dict, path: Path):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.M
    for k, c in KATMANLAR.items():
        doc.layers.add(k, color=c, linetype="DASHED" if k == "KAPALI_OTOPARK" else "Continuous")
    msp = doc.modelspace()
    T = r["tmye"]
    yazi_aci = -r["rot"]

    def poly(g, layer, hatch=None):
        geoms = g.geoms if hasattr(g, "geoms") else [g]
        for gg in geoms:
            if gg.is_empty or gg.geom_type != "Polygon":
                continue
            pts = list(T(gg).exterior.coords)[:-1]
            msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
            if hatch is not None:
                h = msp.add_hatch(color=hatch, dxfattribs={"layer": layer})
                h.paths.add_polyline_path(pts, is_closed=True)
                h.set_solid_fill(color=hatch)
                h.transparency = 0.6

    def yazi(txt, p, h, layer="YAZI", aci=None):
        q = T(Point(p))
        t = msp.add_text(txt, dxfattribs={"layer": layer, "height": h,
                                          "rotation": yazi_aci if aci is None else aci})
        t.set_placement((q.x, q.y), align=TextEntityAlignment.MIDDLE_CENTER)

    poly(r["P"], "PARSEL")
    poly(r["p1_tm"], "ESKI_PARSEL")
    poly(r["p2_tm"], "ESKI_PARSEL")
    poly(r["B"], "CEKME")
    poly(r["yol"], "YOL", hatch=9)
    for g in r["yesil_seritler"]:
        poly(g, "YESIL")
    poly(r["oyun"], "OYUN")
    for g in r["yaya_gecitleri"]:
        poly(g, "YOL")
    poly(r["ortak"], "ORTAK")
    poly(r["havuz"], "HAVUZ", hatch=150)
    poly(r["kulube"], "BLOK")
    for p in r["misafir"]:
        poly(p, "OTOPARK")
    poly(r["rampa"], "RAMPA")
    poly(r["garaj"], "KAPALI_OTOPARK")
    for p in r["parklar"]:
        poly(p, "KAPALI_OTOPARK")
    for u in r["konutlar"]:
        poly(u["bahce"], "BAHCE")
        poly(u["geom"], "KONUT")
        c = u["geom"].centroid
        yazi(f"K{u['no']}", (c.x, c.y + 0.9), 1.1)
        yazi(f"{r['F']:.1f} m²", (c.x, c.y - 0.9), 0.6)
    for bl_ in r["bloklar"]:
        poly(bl_["geom"], "BLOK", hatch=5)
        x0, y0, x1, y1 = bl_["geom"].bounds
        yazi(f"{bl_['ad']} BLOK", ((x0 + x1) / 2, y1 + 1.2), 1.4)

    # Parsel kenar ölçüleri
    for p, q, L in kenarlar(T(r["P"])):
        if L < 3:
            continue
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        if ang > 90:
            ang -= 180
        if ang < -90:
            ang += 180
        t = msp.add_text(f"{L:.2f}", dxfattribs={"layer": "OLCU", "height": 1.2, "rotation": ang})
        t.set_placement((mx, my), align=TextEntityAlignment.BOTTOM_CENTER)

    # Bloklar arası ve çekme ölçüleri (yerel çerçevede çizip TM'ye çevir)
    def olcu(p, q, txt):
        line = T(LineString([p, q]))
        msp.add_lwpolyline(list(line.coords), dxfattribs={"layer": "OLCU"})
        m = line.interpolate(0.5, normalized=True)
        (ax, ay), (bx, by) = line.coords
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        if ang > 90:
            ang -= 180
        if ang < -90:
            ang += 180
        t = msp.add_text(txt, dxfattribs={"layer": "OLCU", "height": 0.8, "rotation": ang})
        t.set_placement((m.x, m.y), align=TextEntityAlignment.BOTTOM_CENTER)

    for d in olculer(r):
        olcu(*d)

    # Kuzey oku
    xmin, ymin, xmax, ymax = T(r["P"]).bounds
    nx, ny = xmax + 10, ymax - 5
    msp.add_lwpolyline([(nx, ny), (nx - 2, ny - 6), (nx, ny - 4.5), (nx + 2, ny - 6)], close=True,
                       dxfattribs={"layer": "KUZEY"})
    t = msp.add_text("K", dxfattribs={"layer": "KUZEY", "height": 2})
    t.set_placement((nx, ny + 1.5), align=TextEntityAlignment.BOTTOM_CENTER)

    # Bilgi bloğu
    satirlar = [
        "VAZİYET PLANI  ·  BURSA / NİLÜFER / İRFANİYE  ·  169 ADA 1+2 PARSEL (TEVHİT)",
        f"Tevhit parsel alanı (tapu): {r['tapu_alan']:.2f} m²   Emsal {EMSAL:.2f}   TAKS {TAKS:.2f}",
        f"Taban alanı: 36 x {r['F']:.2f} = {r['taban']:.2f} m² (sınır {r['taks_sinir']:.2f})",
        f"İnşaat alanı: 36 x {r['F'] * KAT:.2f} = {r['insaat']:.2f} m² (sınır {r['emsal_sinir']:.2f})",
        f"9 x dörtlü blok, 2 kat. Konut taban ölçüsü {r["a"]:.2f} x {r["b"]:.2f} m. Bloklar arası {BLOK_ARASI:.0f} m, çekme {CEKME:.0f} m. Kapalı otopark (-1) orta şeridin altında.",
        "Koordinat sistemi: ITRF96 / 3° TM, DOM 30 (EPSG:5254). Ölçü birimi: metre.",
    ]
    for i, s in enumerate(satirlar):
        t = msp.add_text(s, dxfattribs={"layer": "YAZI", "height": 1.4 if i == 0 else 1.0})
        t.set_placement((xmin, ymin - 6 - i * 2.2), align=TextEntityAlignment.LEFT)
    doc.saveas(path)


def olculer(r):
    """Planda gösterilecek ölçü çizgileri, yerel çerçevede (p, q, metin)."""
    if "olculer" in r:
        return r["olculer"]
    out = []
    blk = r["bloklar"]
    for s in ("bati", "dogu"):
        col = sorted([b["geom"] for b in blk if b["sutun"] == s], key=lambda g: g.bounds[1])
        g1, g2 = col[0], col[1]
        x = g1.bounds[0] + 1.5 if s == "dogu" else g1.bounds[2] - 1.5
        out.append(((x, g1.bounds[3]), (x, g2.bounds[1]), f"{g2.bounds[1] - g1.bounds[3]:.2f}"))
        g = col[2]
        out.append(((g.bounds[0], g.bounds[1] - 1.2), (g.bounds[2], g.bounds[1] - 1.2), f"{g.bounds[2] - g.bounds[0]:.2f}"))
    g = sorted([b["geom"] for b in blk if b["sutun"] == "bati"], key=lambda g: g.bounds[1])[1]
    out.append(((g.bounds[2] + 1.2, g.bounds[1]), (g.bounds[2] + 1.2, g.bounds[3]), f"{g.bounds[3] - g.bounds[1]:.2f}"))
    # çekme mesafesi: batı ve doğu sınırına
    for s in ("bati", "dogu"):
        g = sorted([b["geom"] for b in blk if b["sutun"] == s], key=lambda g: g.bounds[1])[2]
        cy = (g.bounds[1] + g.bounds[3]) / 2 + 3
        if s == "bati":
            edge = r["P"].exterior
            p = (g.bounds[0], cy)
            q = edge.interpolate(edge.project(Point(p)))
        else:
            edge = r["P"].exterior
            p = (g.bounds[2], cy)
            q = edge.interpolate(edge.project(Point(p)))
        out.append((p, (q.x, q.y), f"{Point(p).distance(q):.2f}"))
    # yol genişliği
    g = sorted([b["geom"] for b in blk if b["sutun"] == "dogu"], key=lambda g: g.bounds[1])[1]
    y = (g.bounds[1] + g.bounds[3]) / 2 + 2
    rx0, rx1 = r["rx"]
    px0, px1 = r["px"]
    out.append(((rx0, y), (rx1, y), f"{rx1 - rx0:.2f}"))
    out.append(((px0, y - 4), (px1, y - 4), f"{px1 - px0:.2f}"))
    return out


# --------------------------------------------------------------------------
# SVG (kuzey yukarı) – web sayfası ve önizleme için
# --------------------------------------------------------------------------
def svg_yaz(r: dict, path: Path) -> str:
    T = r["tmye"]
    Ptm = T(r["P"])
    xmin, ymin, xmax, ymax = Ptm.bounds
    pad = 8
    W, H = xmax - xmin + 2 * pad, ymax - ymin + 2 * pad
    ox, oy = xmin - pad, ymax + pad

    def pt(x, y):
        return x - ox, oy - y

    def d_of(g):
        geoms = g.geoms if hasattr(g, "geoms") else [g]
        parts = []
        for gg in geoms:
            if gg.is_empty or gg.geom_type != "Polygon":
                continue
            for ring in [gg.exterior, *gg.interiors]:
                cs = [pt(*c) for c in T(Polygon(ring)).exterior.coords]
                parts.append("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in cs) + "Z")
        return " ".join(parts)

    aci = r["rot"]          # SVG'de y aşağı: TM'de -rot olan dönüş SVG'de +rot olur

    def text(txt, p, size, cls, rot=True, aci_ek=0):
        q = T(Point(p))
        x, y = pt(q.x, q.y)
        tr = f' transform="rotate({aci - aci_ek:.2f} {x:.2f} {y:.2f})"' if rot else ""
        return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" class="{cls}"'
                f' text-anchor="middle" dominant-baseline="central"{tr}>{txt}</text>')

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" class="plan" '
         f'role="img" aria-label="169 ada 1+2 parsel vaziyet planı">']
    s.append(f'<path d="{d_of(r["P"])}" class="parsel"/>')
    s.append(f'<path d="{d_of(r["B"])}" class="cekme"/>')
    for u in r["konutlar"]:
        s.append(f'<path d="{d_of(u["bahce"])}" class="bahce" data-k="{u["no"]}"/>')
    s.append(f'<path d="{d_of(r["ortak"])}" class="ortak"/>')
    for g in r["yesil_seritler"]:
        s.append(f'<path d="{d_of(g)}" class="serit"/>')
    s.append(f'<path d="{d_of(r["oyun"])}" class="oyun"/>')
    s.append(f'<path d="{d_of(r["yol"])}" class="yol"/>')
    for p in r["misafir"]:
        s.append(f'<path d="{d_of(p)}" class="park"/>')
    s.append(f'<path d="{d_of(r["rampa"])}" class="rampa"/>')
    s.append(f'<path d="{d_of(r["garaj"])}" class="garaj"/>')
    for p in r["parklar"]:
        s.append(f'<path d="{d_of(p)}" class="garajpark"/>')
    s.append(f'<path d="{d_of(r["havuz"])}" class="havuz"/>')
    s.append(f'<path d="{d_of(r["kulube"])}" class="kulube"/>')
    s.append(f'<path d="{d_of(r["p2_tm"])}" class="eski"/>')
    for bl_ in r["bloklar"]:
        s.append(f'<g class="blok" data-blok="{bl_["ad"]}">')
        for u in bl_["konutlar"]:
            s.append(f'<path d="{d_of(u["geom"])}" class="konut" data-k="{u["no"]}"/>')
        s.append(f'<path d="{d_of(bl_["geom"])}" class="blokcer"/>')
        s.append("</g>")
    for u in r["konutlar"]:
        c = u["geom"].centroid
        s.append(text(f"{u['no']}", (c.x, c.y), 2.2, "kno"))
    for bl_ in r["bloklar"]:
        x0, y0, x1, y1 = bl_["geom"].bounds
        q = T(Point((x0 + x1) / 2, (y0 + y1) / 2))
        X, Y = pt(q.x, q.y)
        s.append(f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="1.9" class="badc"/>')
        s.append(text(bl_["ad"], ((x0 + x1) / 2, (y0 + y1) / 2), 2.3, "bad"))
    # ölçüler
    for p, q, txt in olculer(r):
        line = T(LineString([p, q]))
        (ax, ay), (bx, by) = [pt(*c) for c in line.coords]
        s.append(f'<line x1="{ax:.2f}" y1="{ay:.2f}" x2="{bx:.2f}" y2="{by:.2f}" class="olcu"/>')
        for X, Y in ((ax, ay), (bx, by)):
            s.append(f'<circle cx="{X:.2f}" cy="{Y:.2f}" r="0.35" class="olcuuc"/>')
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        if ang > 90:
            ang -= 180
        if ang < -90:
            ang += 180
        s.append(f'<text x="{mx:.2f}" y="{my - 0.7:.2f}" font-size="1.5" class="olcut" text-anchor="middle"'
                 f' transform="rotate({ang:.2f} {mx:.2f} {my:.2f})">{txt}</text>')
    # parsel kenar uzunlukları
    for p, q, L in kenarlar(Ptm):
        if L < 4:
            continue
        (ax, ay), (bx, by) = pt(*p), pt(*q)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        # dışa doğru kaydır
        nx, ny = (by - ay) / math.hypot(bx - ax, by - ay), -(bx - ax) / math.hypot(bx - ax, by - ay)
        c = pt(*Ptm.centroid.coords[0])
        if (mx + nx - c[0]) ** 2 + (my + ny - c[1]) ** 2 < (mx - c[0]) ** 2 + (my - c[1]) ** 2:
            nx, ny = -nx, -ny
        if ang > 90:
            ang -= 180
        if ang < -90:
            ang += 180
        tx, ty = mx + nx * 2.2, my + ny * 2.2
        s.append(f'<text x="{tx:.2f}" y="{ty:.2f}" font-size="1.7" class="kenar" text-anchor="middle"'
                 f' dominant-baseline="central" transform="rotate({ang:.2f} {tx:.2f} {ty:.2f})">{L:.2f}</text>')
    # alan etiketleri
    oc = r["havuz"].centroid
    s.append(text("HAVUZ", (oc.x, oc.y), 1.6, "etiket"))
    oy_ = r["ortak"]
    g = r["kulube"].centroid
    s.append(text("G", (g.x, g.y), 1.5, "etiket"))
    yb = r["yol"].bounds
    rcx = sum(r["rx"]) / 2
    gD = sorted([b_["geom"] for b_ in r["bloklar"] if b_["sutun"] == "dogu"], key=lambda g: g.bounds[1])[3]
    s.append(text("YAYA VE ACİL DURUM YOLU", r.get("yol_etiket", (rcx, (gD.bounds[1] + gD.bounds[3]) / 2 + 4)), 1.3, "etiket2", aci_ek=90))
    gy = dikey_aralik(r["P"], *r["rx"])[0]
    s.append(text("GİRİŞ", (rcx, gy - 3.0), 2.0, "giris"))
    rc = r["rampa"].centroid
    s.append(text("RAMPA ↓", (rc.x, rc.y), 1.4, "etiket", aci_ek=r.get("rampa_aci", 90)))
    gC = sorted([b_["geom"] for b_ in r["bloklar"] if b_["sutun"] == "bati"], key=lambda g: g.bounds[1])[1]
    s.append(text("KAPALI OTOPARK (−1)", (r.get("garaj_etiket_x", (r["zx"][0] + r["zx"][1]) / 2), (gC.bounds[1] + gC.bounds[3]) / 2), 1.3, "etiket3", aci_ek=90))
    oc_ = r["oyun"].centroid
    if not r["oyun"].is_empty:
        s.append(text("OYUN ALANI", (oc_.x, oc_.y), 1.5, "etiket"))
    # kuzey oku
    nx_, ny_ = W - 6, 9
    s.append(f'<g class="kuzey"><path d="M{nx_},{ny_ - 5} L{nx_ - 2.2},{ny_ + 2.5} L{nx_},{ny_ + 1} '
             f'L{nx_ + 2.2},{ny_ + 2.5} Z"/><text x="{nx_}" y="{ny_ - 6.5}" font-size="2.4" '
             f'text-anchor="middle">K</text></g>')
    # ölçek çubuğu
    sx, sy = 4, H - 4
    s.append(f'<g class="olcek"><rect x="{sx}" y="{sy - 0.6}" width="10" height="1.2"/>'
             f'<rect x="{sx + 10}" y="{sy - 0.6}" width="10" height="1.2" class="bos"/>'
             f'<text x="{sx}" y="{sy - 1.6}" font-size="1.5">0</text>'
             f'<text x="{sx + 10}" y="{sy - 1.6}" font-size="1.5" text-anchor="middle">10</text>'
             f'<text x="{sx + 20}" y="{sy - 1.6}" font-size="1.5" text-anchor="middle">20 m</text></g>')
    s.append("</svg>")
    svg = "\n".join(s)
    path.write_text(svg, encoding="utf-8")
    return svg


def png_yaz(r: dict, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = r["tmye"]
    fig, ax = plt.subplots(figsize=(8, 12), dpi=150)

    def fill(g, **kw):
        geoms = g.geoms if hasattr(g, "geoms") else [g]
        for gg in geoms:
            if gg.is_empty or gg.geom_type != "Polygon":
                continue
            x, y = T(gg).exterior.xy
            ax.fill(x, y, **kw)

    fill(r["P"], fc="#eef1e6", ec="#222", lw=1.2)
    for u in r["konutlar"]:
        fill(u["bahce"], fc="#cfe0b8", ec="#9db487", lw=0.4)
    fill(r["ortak"], fc="#b9d79a", ec="#7fa260", lw=0.5)
    for g in r["yesil_seritler"]:
        fill(g, fc="#9fc27f", ec="none")
    fill(r["oyun"], fc="#e8d9a8", ec="#b49a52", lw=0.4)
    fill(r["yol"], fc="#9a9a9a", ec="#666", lw=0.5)
    for p in r["misafir"]:
        fill(p, fc="#c4c4c4", ec="#fff", lw=0.6)
    fill(r["rampa"], fc="#8c8c8c", ec="#555", lw=0.4)
    for p in r["parklar"]:
        x, y = T(p).exterior.xy
        ax.plot(x, y, color="#555", lw=0.4, ls=":")
    x, y = T(r["garaj"]).exterior.xy
    ax.plot(x, y, color="#333", lw=0.8, ls="--")
    fill(r["havuz"], fc="#7cc3e8", ec="#3b88b5", lw=0.6)
    fill(r["kulube"], fc="#555", ec="#222", lw=0.5)
    x, y = T(r["B"]).exterior.xy
    ax.plot(x, y, color="#c0392b", lw=0.8, ls="--")
    for bl_ in r["bloklar"]:
        for u in bl_["konutlar"]:
            fill(u["geom"], fc="#e9d9c0", ec="#5b4a35", lw=0.6)
            c = T(u["geom"].centroid)
            ax.text(c.x, c.y, str(u["no"]), ha="center", va="center", fontsize=6, rotation=-r["rot"])
        fill(bl_["geom"], fc="none", ec="#2c1f10", lw=1.3)
        c = T(bl_["geom"].centroid)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    r = hesapla()
    cikti_yaz(r, OUT)


def cikti_yaz(r: dict, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    dxf_yaz(r, out / "vaziyet_plani.dxf")
    svg_yaz(r, out / "vaziyet_plani.svg")
    png_yaz(r, out / "vaziyet_plani.png")
    T = r["tmye"]
    ozet = {
        "parsel": {
            "ada": "169", "parseller": ["1", "2"],
            "tapu_alanlari_m2": [tr_sayi(r["p1"]["veri"]["Alan"]), tr_sayi(r["p2"]["veri"]["Alan"])],
            "tevhit_alani_m2": round(r["tapu_alan"], 2),
            "koordinattan_hesaplanan_alan_m2": round(r["P"].area, 2),
            "kenarlar_m": [round(L, 2) for _, _, L in kenarlar(T(r["P"]))],
        },
        "imar": {"emsal": EMSAL, "taks": TAKS, "cekme_m": CEKME, "bloklar_arasi_m": BLOK_ARASI,
                 "taban_siniri_m2": round(r["taks_sinir"], 2), "insaat_siniri_m2": round(r["emsal_sinir"], 2)},
        "konut": {"adet": KONUT_SAYISI, "kat": KAT, "taban_olcu_m": [r["a"], r["b"]],
                  "taban_alani_m2": round(r["F"], 2), "brut_alan_m2": round(r["F"] * KAT, 2)},
        "toplam": {"taban_m2": round(r["taban"], 2), "insaat_m2": round(r["insaat"], 2),
                   "taks_kullanim": round(r["taban"] / r["tapu_alan"], 4),
                   "emsal_kullanim": round(r["insaat"] / r["tapu_alan"], 4),
                   "otopark": len(r["parklar"]), "misafir_otopark": len(r["misafir"]),
                   "yol_m2": round(r["yol"].area, 1), "ortak_alan_m2": round(r["ortak"].area, 1),
                   "havuz_m2": round(r["havuz"].area, 1),
                   "on_bahce_m": round(r["px"][1] - r["px"][0], 2),
                   "en_kucuk_bahce_m2": round(min(u["bahce"].area for u in r["konutlar"]), 1),
                   "ozel_bahce_toplam_m2": round(sum(u["bahce"].area for u in r["konutlar"]), 1)},
        "bloklar": [{"ad": b["ad"], "sutun": b["sutun"],
                     "konutlar": [{"no": u["no"], "bahce_m2": round(u["bahce"].area, 1)} for u in b["konutlar"]],
                     "koseler_tm30": [[round(x, 3), round(y, 3)] for x, y in list(T(b["geom"]).exterior.coords)[:-1]]}
                    for b in r["bloklar"]],
        "kontroller": [{"madde": m, "uygun": bool(ok)} for m, ok in r["kontroller"]],
    }
    (out / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")
    for m, ok in r["kontroller"]:
        print(("✔" if ok else "✘"), m)
    print(f"Konut: {r['a']:.2f} x {r['b']:.2f} m = {r['F']:.2f} m² taban, {r['F'] * KAT:.2f} m² brüt;"
          f" beşli sütun: {r['besli']}")


if __name__ == "__main__":
    main()
