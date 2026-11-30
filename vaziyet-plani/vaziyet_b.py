"""Alternatif B: şaşırtmalı avlu düzeni (woonerf + cep avluları).

A düzeniyle aynı parsel, aynı villa ve aynı imar hesabı; farklı oturma şekli:
  - Batı sırası doğu sırasına göre yarım adım kaydırılır: her blok karşısında bir
    blok aralığı görür, iki sıra satranç tahtası gibi oturur.
  - Orta şeritteki yaya ve acil durum yolu düz değil, bloklardan uzaklaşarak
    zikzak çizer; her bloğun önünde derin bir ön bahçe kalır.
  - Batı sırasında bir blok arası 12 m'ye genişletilip havuz ve oyun alanlı
    avlu açılır; kuzeybatıda ortak bahçe kalır. Araçlar batı sokağından rampayla kapalı otoparka iner;
    sitenin yüzeyinde araç yoktur.

Çalıştırma: python vaziyet_b.py   (çıktılar cikti/B/ klasörüne)
"""

from __future__ import annotations

from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import unary_union, voronoi_diagram

import vaziyet as V

AVLU = 12.0          # havuz avlusu olarak genişletilen blok arası
SALINIM = 2.0        # yaya yolunun zikzak genliği (eksenden sapma)
YAYA = 4.0           # yaya + itfaiye yolu genişliği (çim taşı / dokulu zemin)
HAVUZ = (9.0, 4.5)   # avlunun batı ucunda, avlu boyunca
OYUN = (6.0, 7.0)    # avlunun yaya yolu tarafında
OUT = V.HERE / "cikti" / "B"


def chaikin(pts, n=4):
    for _ in range(n):
        yeni = [pts[0]]
        for p, q in zip(pts, pts[1:]):
            yeni.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
            yeni.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
        yeni.append(pts[-1])
        pts = yeni
    return pts


def hesapla_b() -> dict:
    r = V.hesapla()                       # aynı çerçeve, villa ölçüsü ve doğu sırası
    P, B = r["P"], r["B"]
    Bp = P.buffer(-(V.CEKME + V.PAY), join_style=2)
    a, b = r["a"], r["b"]
    bw, bl = 2 * a, 2 * b
    zx0, zx1 = r["zx"]
    xw0 = zx0 - bw
    zc = (zx0 + zx1) / 2

    dogu = sorted([x["geom"] for x in r["bloklar"] if x["sutun"] == "dogu"], key=lambda g: g.bounds[1])
    bosluk_orta = [(g1.bounds[3] + g2.bounds[1]) / 2 for g1, g2 in zip(dogu, dogu[1:])]
    blok_orta = [(g.bounds[1] + g.bounds[3]) / 2 for g in dogu]

    # Batı sırası: blok merkezleri doğudaki blok aralarının karşısında; ortadaki ara avluya açılır
    kayma = [0.0, 0.0, AVLU - V.BLOK_ARASI, AVLU - V.BLOK_ARASI]
    wlo, whi = V.dikey_aralik(Bp, xw0, zx0)
    merk = [c + k for c, k in zip(bosluk_orta, kayma)]
    t = 0.0
    if merk[-1] + bl / 2 > whi:
        t = whi - (merk[-1] + bl / 2)
    if merk[0] + t - bl / 2 < wlo:
        raise SystemExit("Şaşırtmalı batı sırası sığmıyor.")
    bati = [box(xw0, c + t - bl / 2, zx0, c + t + bl / 2) for c in merk]

    # Blokları ve konutları yeniden kur (A–E doğu güneyden kuzeye, F–I batı kuzeyden güneye)
    bloklar, konutlar = [], []
    no = 1
    for h, g, s in zip("ABCDEFGHI", dogu + sorted(bati, key=lambda g: -g.bounds[1]), ["dogu"] * 5 + ["bati"] * 4):
        x0, y0, x1, y1 = g.bounds
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ulist = []
        for u in (box(x0, y0, cx, cy), box(cx, y0, x1, cy), box(cx, cy, x1, y1), box(x0, cy, cx, y1)):
            ulist.append({"no": no, "geom": u, "blok": h})
            no += 1
        bloklar.append({"ad": h, "geom": g, "sutun": s, "konutlar": ulist})
        konutlar.extend(ulist)
    tum = [x["geom"] for x in bloklar]
    bati_ust = max(g.bounds[3] for g in bati)
    kuzey_ust = max(g.bounds[3] for g in tum)

    # Avlular
    bati_s = sorted(bati, key=lambda g: g.bounds[1])
    a0, a1 = bati_s[1].bounds[3], bati_s[2].bounds[1]          # genişletilmiş ara
    havuz_avlu = box(P.bounds[0] - 1, a0 + 1.5, zx0, a1 - 1.5).intersection(P)
    cy = (a0 + a1) / 2
    cx0 = V.yatay_aralik(P, a0 + 1.5, a1 - 1.5)[0] + 1.5
    cx1 = zx0 - 1.5
    havuz = box(cx0, cy - HAVUZ[1] / 2, cx0 + HAVUZ[0], cy + HAVUZ[1] / 2)
    oyun = box(cx1 - OYUN[0], cy - OYUN[1] / 2, cx1, cy + OYUN[1] / 2)
    if oyun.bounds[0] - havuz.bounds[2] < 1.5:
        raise SystemExit("Havuz avlusuna havuz ve oyun alanı birlikte sığmıyor.")
    # Rampa: batı sokağından doğuya iner, orta şeridin altındaki garaja bağlanır
    ry0 = bati_ust + 3.0
    ry1 = ry0 + V.RAMPA_G
    rampa = box(P.bounds[0] - 1, ry0, zx0, ry1).intersection(P)
    rampa_boy = zx0 - V.yatay_aralik(P, ry0, ry1)[0]
    oyun_avlu = box(P.bounds[0] - 1, ry1 + 1.5, zx0, P.bounds[3] + 1).intersection(P)
    ortak = unary_union([havuz_avlu, oyun_avlu])

    # Kapalı otopark: orta şeridin altı, rampa ağzına kadar
    gy0, gy1 = V.dikey_aralik(B, zx0, zx1)
    gy0 += 0.5
    gy1 = max(min(gy1 - 0.5, kuzey_ust), ry1)
    garaj = box(zx0, gy0, zx1, gy1)
    parklar = []
    y = gy0
    while y + V.OTOPARK_G <= gy1 + 1e-6:
        parklar.append(box(zx1 - V.OTOPARK_D, y, zx1, y + V.OTOPARK_G))
        y += V.OTOPARK_G

    # Zikzak yaya yolu: doğu bloğunun önünde batıya, doğu aralığının önünde doğuya kayar
    y_giris = V.dikey_aralik(P, zc - 2, zc + 2)[0] - 1.0
    noktalar = [(zc, y_giris), (zc, dogu[0].bounds[1] - 2.0)]
    olaylar = sorted([(y_, -SALINIM) for y_ in blok_orta] + [(y_, SALINIM) for y_ in bosluk_orta])
    noktalar += [(zc + s, y_) for y_, s in olaylar]
    y_son = gy1 + 2.0
    noktalar += [(zc, y_son)]
    eksen = LineString(chaikin(noktalar))
    yol = eksen.buffer(YAYA / 2, cap_style=2).intersection(P)
    # rampa ağzından gelen yaya bağlantısı yok; giriş meydanı
    giris_y = V.dikey_aralik(P, zc - 2, zc + 2)[0]
    meydan = box(zc - 4.0, giris_y - 1, zc + 4.0, giris_y + 4.0).intersection(P)
    yol = unary_union([yol, meydan]).intersection(P)
    kulube = box(zc + 2.5, giris_y + 0.8, zc + 5.0, giris_y + 3.3)

    # Özel bahçeler (Voronoi)
    zemin = P.difference(yol).difference(ortak).difference(rampa).difference(kulube.buffer(0.5))
    vor = voronoi_diagram(MultiPoint([u["geom"].centroid for u in konutlar]), envelope=P.envelope.buffer(50))
    for u in konutlar:
        c = u["geom"].centroid
        hucre = next(cell for cell in vor.geoms if cell.contains(c))
        bahce = hucre.intersection(zemin).difference(unary_union(tum))
        if bahce.geom_type == "MultiPolygon":
            parcalar = sorted(bahce.geoms, key=lambda g: g.area)
            bahce = parcalar[-1]
            ortak = unary_union([ortak, *parcalar[:-1]])
        u["bahce"] = bahce

    # Kontroller
    kontroller = []
    blok_ok = all(B.buffer(1e-6).contains(g) for g in tum)
    kontroller.append(("9 bloğun tamamı 5 m çekme hattı içinde", blok_ok))
    min_ara = min(g1.distance(g2) for i, g1 in enumerate(tum) for g2 in tum[i + 1:])
    kontroller.append((f"Bloklar arası en az mesafe {min_ara:.2f} m ≥ {V.BLOK_ARASI:.2f} m", min_ara >= V.BLOK_ARASI - 1e-6))
    kontroller.append((f"TAKS {r['taban']:.2f} ≤ {r['taks_sinir']:.2f} m²", r["taban"] <= r["taks_sinir"]))
    kontroller.append((f"Emsal {r['insaat']:.2f} ≤ {r['emsal_sinir']:.2f} m²", r["insaat"] <= r["emsal_sinir"]))
    kontroller.append((f"Kapalı otopark {len(parklar)} ≥ {V.KONUT_SAYISI} konut", len(parklar) >= V.KONUT_SAYISI))
    en_kucuk = min(u["bahce"].area for u in konutlar)
    kontroller.append((f"Her villanın özel bahçesi var, en küçüğü {en_kucuk:.1f} m²", en_kucuk >= 50))
    min_cekme = min(P.exterior.distance(g) for g in tum)
    kontroller.append((f"Parsel sınırına en yakın blok {min_cekme:.2f} m ≥ {V.CEKME:.2f} m", min_cekme >= V.CEKME))
    kontroller.append((f"Rampa boyu {rampa_boy:.1f} m ≥ 20 m (%15 eğimle 3 m kot)", rampa_boy >= 20))
    kontroller.append((f"Yaya ve itfaiye yolu {YAYA:.2f} m genişlikte", YAYA >= 4.0))

    # Ölçüler (yerel çerçevede)
    from shapely.geometry import Point
    blk = {x["ad"]: x["geom"] for x in bloklar}
    A_, B_, C_, D_, G_, H_ = (blk[h] for h in "ABCDGH")
    yD = (D_.bounds[1] + D_.bounds[3]) / 2
    olculer = [
        ((A_.bounds[0] + 1.5, A_.bounds[3]), (A_.bounds[0] + 1.5, B_.bounds[1]), f"{B_.bounds[1] - A_.bounds[3]:.2f}"),
        ((zx0 - 0.4, H_.bounds[3]), (zx0 - 0.4, G_.bounds[1]), f"{G_.bounds[1] - H_.bounds[3]:.2f}"),
        ((C_.bounds[0], C_.bounds[1] - 1.2), (C_.bounds[2], C_.bounds[1] - 1.2), f"{C_.bounds[2] - C_.bounds[0]:.2f}"),
        ((zc - SALINIM - YAYA / 2, yD), (zc - SALINIM + YAYA / 2, yD), f"{YAYA:.2f}"),
        ((zc - SALINIM + YAYA / 2, yD), (zx1, yD), f"{zx1 - (zc - SALINIM + YAYA / 2):.2f}"),
    ]
    for g, kenar in ((G_, 0), (C_, 2)):
        cy_ = (g.bounds[1] + g.bounds[3]) / 2 + 3
        p_ = (g.bounds[kenar], cy_)
        q_ = P.exterior.interpolate(P.exterior.project(Point(p_)))
        olculer.append((p_, (q_.x, q_.y), f"{Point(p_).distance(q_):.2f}"))

    r.update(
        olculer=olculer, garaj_etiket_x=zx1 - V.OTOPARK_D / 2,
        yol_etiket=(zc + SALINIM, bosluk_orta[1]),
        bloklar=bloklar, konutlar=konutlar, yol=yol, yesil_seritler=[], yaya_gecitleri=[],
        oyun=oyun, havuz=havuz, ortak=ortak, rampa=rampa, garaj=garaj, parklar=parklar, misafir=[],
        kulube=kulube, kontroller=kontroller, min_ara=min_ara,
        rx=(zc - SALINIM - YAYA / 2, zc - SALINIM + YAYA / 2), px=(zc - SALINIM + YAYA / 2, zx1),
        rampa_aci=0, avlu=(a0, a1), rampa_boy=rampa_boy,
    )
    return r


def main():
    r = hesapla_b()
    V.cikti_yaz(r, OUT)


if __name__ == "__main__":
    main()
