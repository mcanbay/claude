"""Filmin 11 çekimi. Her fonksiyon seti kurar ve poz(t) döndürür (t: çekim içi saniye)."""
from atolye import *

GUN_GOK = ("#8fc3d6", "#f6e6c8")

def gun_isigi(anahtar=1500, hdr=.42, yer=(-9, -10, 12), hedef=(0, 0, 1), renk="#ffe2b8", kenar=700):
    dunya("photo_studio_01", hdr, 40)
    softbox(yer, hedef, anahtar, 3.2, renk)
    softbox((10, 9, 9), hedef, kenar, 5, "#ffd2a0")
    softbox((9, -12, 6), hedef, anahtar * .16, 8, "#bfdcff")


# 1 ------------------------------------------------------------------------
def sira():
    zemin(M_siva("saha", "#d9b98c")); gok(*GUN_GOK, guc=.95)
    tepeler(20, "#a8b98a", 3.6, 1.6, 4); tepeler(14, "#c9b27a", 2.2, 1.1, 9); tepeler(30, "#8fb0a8", 6, 2.2, 2)
    bulut((-7, 26, 10.5), 1.3, 1); bulut((8, 28, 12), 1.6, 2); bulut((1, 30, 15), 1.0, 3)
    gun_isigi(1500)
    pal = M_ahsap()
    for i in range(3): kutu("pl", (11.4, .5, .16), pal, (0, -.62 + i * .62, .3), r=.03)
    for x in (-4.9, 0, 4.9): kutu("pt", (.5, 1.9, .22), pal, (x, 0, .11), r=.03)
    Z = .39
    # arkadaki istifler
    random.seed(5)
    for sx, sy, h in ((-8.6, 6, 5), (8.8, 5.5, 4), (-3.5, 9, 4), (3.6, 10, 5)):
        for k in range(h):
            for j in range(2): tugla((sx + (j - .5) * 2.05, sy, .5 + k * 1.02), don=(0, 0, random.uniform(-.03, .03)))
    x = [-4.35, -3.1, -1.85, -.6, .65, 1.9, 3.15, 4.4]; yer = 4
    tam = {i: TamTugla((x[i], random.uniform(-.05, .05), Z), i) for i in range(8) if i != yer}
    y = Yarim(); kam = Kamera(58, .22)
    def poz(t):
        a = yum(dilim(t, .55, 1.75)); b = yum(dilim(t, 3.2, 4.7)); c = yum(dilim(t, 4.7, 7.5))
        hed = ara3(ara3((x[yer], 0, 2.4), (x[yer], 0, 1.12), a), (.05, 0, 1.35), b)
        kon = ara3(ara3((x[yer] - .1, -5.3, 2.6), (x[yer] - .15, -5.4, 1.5), a), (.35, -13.2 + c * .5, 2.0), b)
        kam.bak(kon, hed, (hed[0], -.45, hed[2]))
        gurur = yum(dilim(t, 3.7, 4.1)); dik = yum(dilim(t, 6.0, 6.25))
        for i, q in tam.items():
            uyan = yum(dilim(t, .25 + .06 * i, .4 + .06 * i)); yan = 1 if i < yer else -1
            kap = ara(1, .42, uyan) - .12 * gurur; kap = max(kap, goz_kirp(t, 2.6 + (i * .37) % .9, 5.3 + (i * .61) % .5))
            bakx = ara(0, yan * .95, dik); baky = ara(.15 * gurur, -.8, dik)
            q.poz(1 + .045 * sek(dilim(t, 3.7 + i * .035, 4.05 + i * .035)) * (1 - .6 * dik), (0, yan * 2.2 * dik),
                  bak=(bakx, baky), kapak=kap, kas=(.6 * gurur, -.35), agiz=(-.15 - .25 * dik, .24, 0))
        # Yarım: uyanır, sağa sola yukarı bakar, sonra parmak ucunda yetişmeye çalışır
        u = gec(t, (1.0, 1.0), (1.35, .0)); bak = gec(t, (1.7, (0, 0)), (2.0, (0, .1)), (2.55, (-.8, .75)), (2.95, (-.8, .75)), (3.25, (.85, .75)), (3.7, (.85, .75)), (4.2, (0, .2)), (5.1, (0, .3)), (5.3, (-.3, 1)), (6.3, (-.2, 1)), (6.5, (0, 0)), (6.8, (0, -.1)))
        uz = yum(dilim(t, 5.15, 5.5)) - yavasla(dilim(t, 6.35, 6.55))
        titre = .012 if 5.4 < t < 6.35 else 0
        so = yum(dilim(t, 6.5, 6.8))
        kol = ara(.28, 1.25, uz)
        y.poz((x[yer], -.12, Z), 0, (0, 0), 1 + .16 * uz - .13 * math.sin(pi * dilim(t, 6.45, 6.7)), y.BACAK + .3 * uz, None,
              ((-.62 + .12 * uz, -.08, kol), (.62 - .12 * uz, -.08, kol)), titre,
              bak=bak, kapak=max(u, goz_kirp(t, 1.5, 2.3, 4.4, 6.9)), kas=(.7 * uz + .5 * (1 - u) * dilim(t, 1.3, 1.6), ara(.15, .85, so) if t > 5 else .15),
              agiz=gec(t, (1.5, (.15, .2, 0)), (2.0, (.75, .34, 0)), (3.6, (.6, .3, 0)), (5.0, (.4, .28, 0)), (5.4, (-.1, .2, 0)), (6.3, (-.1, .2, 0)), (6.8, (-.55, .26, 0))))
    return poz


# 2 ------------------------------------------------------------------------
def tekerlek(yer, ust, r=.62):
    k = bos("tk", ust, yer)
    silindir("lastik", r, .42, malz("lastik", "#2b2724", "clay_plaster", .4, .8, .3, .3), (0, .21, 0), k, (pi / 2, 0, 0), 32, .1)
    silindir("jant", r * .55, .46, M_boya("jant", "#efe3c8"), (0, .23, 0), k, (pi / 2, 0, 0), 24, .03)
    for a in range(3): kutu("jk", (r * .9, .02, .07), M_koyu_ahsap(), (0, -.245, 0), k, .01, (0, a * pi / 3, 0), 0)
    return k

def kamyon():
    zemin(M_siva("saha", "#d9b98c")); gok(*GUN_GOK, guc=.95)
    tepeler(20, "#a8b98a", 3.4, 1.6, 4, 90); tepeler(13, "#c9b27a", 1.9, 1.0, 11, 90); tepeler(30, "#8fb0a8", 6, 2.2, 2, 120)
    bulut((-9, 26, 10), 1.4, 1); bulut((7, 28, 11.5), 1.7, 2)
    for i, (ax, ay, b) in enumerate(((-9.5, 7, 1.5), (-6.8, 9.5, 1.2), (6, 9, 1.7), (12.5, 7.5, 1.4), (16, 10, 1.6))): agac((ax, ay, 0), b, ["#7f9a55", "#8ea35c", "#6d8b50"][i % 3], i)
    gun_isigi(2300, hedef=(2, 0, 1)); random.seed(3)
    kam_k = bos("kamyon"); kb = bos("kasa", kam_k)
    kir = M_boya("kirmizi", "#c8402f", .35); krem = M_boya("krem", "#efe3c8", .4)
    kutu("sasi", (8.4, 2.0, .3), M_koyu_ahsap(), (0, 0, 1.0), kb, .06)
    kutu("kasa", (5.6, 2.7, .2), M_ahsap(), (-1.3, 0, 1.32), kb, .04)
    for z in (1.68, 2.08):
        for yy in (-1.32, 1.32): kutu("yan", (5.6, .12, .3), M_ahsap(), (-1.3, yy, z), kb, .03)
        kutu("on", (.12, 2.6, .3), M_ahsap(), (1.45, 0, z), kb, .03)
    for xx in (-4.0, -1.3, 1.4):
        for yy in (-1.4, 1.4): kutu("dik", (.16, .1, 1.1), M_ahsap(), (xx, yy, 1.8), kb, .03)
    kutu("kabin", (1.9, 2.5, 2.3), kir, (2.65, 0, 2.35), kb, .28, bol=.3)
    kutu("kaput", (1.3, 2.3, 1.05), kir, (4.0, 0, 1.7), kb, .22, bol=.3)
    kutu("tavan", (1.7, 2.3, .16), krem, (2.6, 0, 3.55), kb, .07)
    kutu("cam1", (1.05, .08, .95), malz("camkoyu", "#35505c", puruz=.08, kat=1), (2.75, -1.25, 2.75), kb, .06)
    kutu("cer1", (1.2, .05, 1.1), krem, (2.75, -1.235, 2.75), kb, .06)
    kutu("tampon", (.22, 2.5, .3), krem, (4.75, 0, 1.15), kb, .08)
    kure("far", .24, M_goz(), (4.62, -.75, 1.85), kb); silindir("egzoz", .09, 1.7, malz("celik", "#9a958c", puruz=.35, metal=1), (1.55, -1.2, 2.3), kb)
    tk = [tekerlek((x, yy, .62), kam_k) for x in (-2.9, -1.4, 3.3) for yy in (-1.15,)] + [tekerlek((x, 1.35, .62), kam_k) for x in (-2.9, -1.4, 3.3)]
    for k in range(2):
        for j in range(2):
            for s in range(2): tugla((-2.45 + j * 2.08, -.6 + s * 1.15, 1.95 + k * 1.03), ust=kb, don=(0, 0, random.uniform(-.02, .02)))
    yolcu = [TamTugla((-3.2 + i * 1.12, -.5, 3.49), i + 1, kb) for i in range(4)]
    toz = [kure("toz", .4, M_pamuk(), titrek=.1, tohum=i, u=20, v=12) for i in range(9)]
    y = Yarim(); kam = Kamera(42, .3)
    def poz(t):
        gx = ara(-.4, 26, hizlan(dilim(t, .1, 4.3)) ** .92); d = gx
        kam_k.location = (gx, 1.2, 0); kb.location = (0, 0, abs(math.sin(t * 13)) * .05); kb.rotation_euler = (0, math.radians(-1.6 * dilim(t, 0, .4) + .7 * math.sin(t * 11)), 0)
        for w in tk: w.rotation_euler = (0, d / .62, 0)
        for i, q in enumerate(yolcu): q.poz(1, (0, 2.5 * math.sin(t * 11 + i)), bak=(-.85, -.75), kapak=max(.35, goz_kirp(t, 1.0 + i * .3)), kas=(.3, -.4), agiz=(.35, .24, 0))
        for i, o in enumerate(toz):
            u = (t * 1.25 + i / 9) % 1; dog = t - u / 1.25; o.hide_render = dog < 0 or t < .15
            gd = ara(-.4, 26, hizlan(dilim(max(0, dog), .1, 4.3)) ** .92)
            o.location = (gd - 4.4 - u * .8, .2 + (i % 3) * .8 - .4, .3 + u * .9); o.scale = ((.35 + u) * 1.0 * (1 - u ** 3),) * 3
        # Yarım koşar, yetişemez, elini indirir
        k = dilim(t, .15, 2.1); xx = ara(-7.4, -.9, k - .12 * math.sin(pi * k) * 0); dur = yum(dilim(t, 2.1, 2.35)); uz = yum(dilim(t, 3.1, 3.7))
        if t < 2.1:
            y.yuru((xx, -1.6, 0), 68, t * 3.1, 1.5, eller=((-.62, -.55, .95 + .12 * math.sin(t * 20)), (.62, -.55, .95 + .12 * math.cos(t * 20))), bak=(.2, .35), kas=(.7, .5), agiz=(.2, .3, .55))
        else:
            sal = math.sin((t - 2.3) * 12) * .22 * (1 - uz)
            y.poz((-.9, -1.6, 0), ara(68, 38, uz), (ara(-9, 0, dur) + 7 * uz, 0), 1 - .06 * uz, None, None,
                  ((-.66, -.08, ara(.4, .2, uz)), (.62 + sal, -.35 * (1 - uz) - .08, ara(1.35, .2, uz))),
                  bak=(ara(.35, .0, uz), ara(.35, -.75, uz)), kapak=max(.0 + .32 * uz, goz_kirp(t, 2.8, 4.0)), kas=(ara(.6, .2, uz), ara(.5, 1.0, uz)), agiz=(ara(.1, -.7, uz), .27, ara(.45, 0, dilim(t, 2.6, 2.9))))
        px = ara(-3.2, 1.6, yum(dilim(t, 0, 2.3))) - 1.6 * yum(dilim(t, 2.8, 4.5)); yk = yum(dilim(t, 2.7, 4.5))
        kam.bak((px, ara(-15, -9.0, yk), ara(2.6, 1.7, yk)), (px + .2, 0, ara(2.35, 1.35, yk)), (px, -1.8, 1.3))
    return poz


# 3 ------------------------------------------------------------------------
def kapi():
    zemin(malz("parke", "#b98458", "plank_flooring", .09, .5, .2, .55, kat=.15))
    dv = M_siva("duvarsari", "#e8c37e"); W, H = 3.0, 5.4
    kutu("d1", (14, .4, 12), dv, (-7 - W / 2, .2, 6), r=.02); kutu("d2", (14, .4, 12), dv, (7 + W / 2, .2, 6), r=.02); kutu("d3", (W, .4, 6), dv, (0, .2, H + 3), r=.02)
    ck = M_boya("beyaz", "#f3ead6"); kutu("s1", (.3, .6, H + .3), ck, (-W / 2 - .12, .1, H / 2 + .1), r=.04); kutu("s2", (.3, .6, H + .3), ck, (W / 2 + .12, .1, H / 2 + .1), r=.04); kutu("s3", (W + .8, .6, .32), ck, (0, .1, H + .2), r=.04)
    for x, g in ((-8.6, 13.4), (8.6, 13.4)): kutu("sp", (g, .16, .55), ck, (x, -.06, .28), r=.03)
    # kapının ardı: ışıklı oda
    kutu("arka", (12, .3, 12), M_siva("arka", "#7fa7a0"), (0, 6.5, 6), r=.02)
    softbox((0, 3.5, 8), (0, 3, 0), 420, 3, "#ffd9a0")
    # kedi kapılı kapı
    men = bos("mentese", yer=(-W / 2 + .06, -.04, 0)); mv = M_boya("mavi", "#2f7f8c", .38); G = W - .14; DK = 1.75; DG = 1.5; dx = G / 2
    kutu("k1", ((G - DG) / 2, .2, DK), mv, ((G - DG) / 4, 0, DK / 2 + .04), men, .03); kutu("k2", ((G - DG) / 2, .2, DK), mv, (G - (G - DG) / 4, 0, DK / 2 + .04), men, .03)
    kutu("k3", (G, .2, H - DK - .1), mv, (dx, 0, DK + (H - DK) / 2), men, .03)
    for z, h in ((2.75, 1.3), (4.35, 1.4)):
        for x in (.8, G - .8): kutu("pano", (1.0, .1, h), M_boya("mavi2", "#3b93a0", .38), (x, -.1, z), men, .05)
    kure("kol", .15, M_altin(), (G - .22, -.25, 2.45), men)
    fl = bos("kanat", men, (dx, -.02, DK + .02)); kutu("fk", (DG - .06, .1, DK - .06), M_boya("krem2", "#f0dcb0", .4), (0, 0, -DK / 2), fl, .04)
    kutu("paspas", (3.2, 1.7, .1), M_kece("paspas", "#a8503a"), (.0, -1.55, .05), r=.04)
    # dekor: saksı, tablo
    torna("saksi", [(0, 0), (.5, 0), (.72, 1.0), (.8, 1.0), (.8, 1.18), (.66, 1.18), (.6, 1.0), (0, 1.0)], M_boya("saksi", "#e6e0d2"), (3.5, -.95, 0))
    for i in range(9):
        a = i * 2.4; o = kure("yap", .5, M_kece("yap", "#5f8a55"), (3.5 + .55 * math.cos(a), -.95 + .5 * math.sin(a), 1.7 + .17 * i), None, (.42, .16, 1.15), 18, 10); o.rotation_euler = (0, .55 * math.cos(a), a)
    kutu("tablo", (1.7, .1, 1.3), M_koyu_ahsap(), (-3.7, -.06, 4.3), r=.04); kutu("tuval", (1.45, .06, 1.05), M_kagit("tuval", "#f4ead2"), (-3.7, -.1, 4.3), r=.02)
    kesit("evcik", [(-.4, -.35), (.4, -.35), (.4, .1), (0, .42), (-.4, .1)], .03, M_kagit("evk", "#d9622b"), (-3.7, -.15, 4.28))
    dunya("photo_studio_01", .33, 60); softbox((-7, -9, 9), (0, 0, 2), 1350, 2.6, "#ffe0b4"); softbox((8, -9, 5), (0, 0, 2), 200, 6, "#c6dcff")
    toz = [kure("toz", .2, M_pamuk(), titrek=.05, tohum=i, u=16, v=10) for i in range(8)]
    y = Yarim(); kam = Kamera(46, .25)
    def poz(t):
        KAP = 2.25                                         # çarpma anı
        a0 = 82; aci = a0 - 7 * math.sin(dilim(t, 0, .5) * pi) * 0
        if t < .7: aci = a0
        elif t < 1.65: aci = ara(a0, 58, yum(dilim(t, .7, 1.65)))      # Yarım direniyor
        elif t < KAP: aci = ara(58, 0, hizlan(dilim(t, 1.65, KAP)))
        else: aci = 0
        men.rotation_euler = (0, 0, -math.radians(aci))
        # kapı ucunun önünde itilir: kapının iç yüzüne yaslı
        r = 2.1; th = math.radians(aci); nx, ny = math.sin(th), math.cos(th)
        ex, ey = men.location.x + r * math.cos(th), men.location.y - r * math.sin(th)
        sars = .06 * math.sin(t * 60) * (1 - dilim(t, KAP, KAP + .35)) if t >= KAP else 0
        if t < KAP:
            bs = dilim(t, .7, 1.5)
            y.poz((ex + nx * .66 + .02, ey + ny * .66, 0), 0 + math.degrees(-th) + 270 - 180 + 0, (13 * bs, 0), 1 - .05 * bs, None,
                  ((-.24, .12 * math.sin(t * 30) * bs, 0), (.24, -.12 * math.sin(t * 30) * bs, 0)), ((-.42, -.62, .75), (.42, -.62, .75)), .012 * bs,
                  bak=(0, .4), kapak=max(.25 * bs, goz_kirp(t, .45)), kas=(-.1, -.7 * bs), agiz=(ara(.5, -.3, bs), .3, 0))
            fl.rotation_euler = (0, 0, 0); gizle(y.kok, False)
        else:
            c = sek(dilim(t, 2.95, 3.25)); yy = ara(1.6, -.28, c)
            gizle(y.kok, t < 2.9); y.uzuv(True, True) if t >= 2.9 else None
            y.poz((men.location.x + dx, yy, .02), 0, (0, 0), 1, .2, None, ((-.6, .1, .1), (.6, .1, .1)), 0,
                  bak=gec(t, (3.3, (0, 0)), (3.5, (-.75, .1)), (3.8, (-.75, .1)), (3.95, (0, 0))), kapak=max(goz_kirp(t, 3.4, 4.05), .15), kas=(.2, .9), agiz=(-.6, .24, 0))
            for h in y.kol + y.el: h.hide_render = True
            fl.rotation_euler = (math.radians(-88 * sek(dilim(t, 2.93, 3.2))) if t > 2.9 else math.radians(9 * math.sin(t * 25) * (1 - dilim(t, KAP, KAP + .5))), 0, 0)
        for i, o in enumerate(toz):
            u = dilim(t, KAP, KAP + .65); o.hide_render = not 0 < u < 1
            o.location = (-1.6 + i * .46, -.4 - u * .9, .15 + u * (.5 + .1 * (i % 3))); o.scale = ((.5 + 1.2 * u) * (1 - u ** 2) + .01,) * 3
        z = yum(dilim(t, 2.5, 3.3))
        kam.bak((ara(1.9, .5, z) + sars, ara(-11.5, -8.2, z), ara(2.7, 1.8, z)), (ara(.25, .1, z) + sars, 0, ara(2.15, 1.45, z)), (0, ara(-1.4, -.6, z), 1))
    return poz


# 4 ------------------------------------------------------------------------
def cay_bardagi(ust, yer):
    k = bos("cay", ust, yer)
    dis = [(0, 0), (.2, 0), (.235, .03), (.25, .1), (.225, .28), (.17, .45), (.175, .56), (.225, .72), (.25, .82)]
    ic = [(.232, .82), (.205, .72), (.153, .56), (.148, .45), (.2, .28), (.222, .12), (.19, .07), (0, .065)]
    torna("bardak", dis + ic, cam("bardakcam"), ust=k, u=40)
    torna("cay", [(0, .07), (.187, .075), (.217, .12), (.196, .28), (.145, .45), (.15, .56), (.19, .68), (0, .68)], cam("caysuyu", "#c8370c", .0, 1.33), ust=k, u=36)
    return k

def masa():
    kare = malz("karo", "#e9dcc0", "painted_plaster_wall", .2, .35, .15, .3, kat=.3); koyu = malz("karo2", "#7d9c97", "painted_plaster_wall", .2, .35, .15, .3, kat=.3)
    zemin(M_harc(), z=-.05)
    for i in range(-6, 7):
        for j in range(-3, 7): kutu("karo", (1.94, 1.94, .1), koyu if (i + j) % 2 else kare, (i * 2 + .4, j * 2, -.05), r=.03, titrek=.003, bol=0)
    kutu("dv", (40, .4, 16), M_siva("kafe", "#c9795a"), (0, 13, 8), r=.02); kutu("lam", (40, .3, 3.4), M_boya("lamb", "#3f6b63"), (0, 12.75, 1.7), r=.03)
    for x in (-7.5, 6.5):
        g, k = pencere((x, 12.7, 7), 4, 4.5, m_cam=isikli("gun", "#ffe9c4", 1.8))
    for x in (-5.2, 6.6):                                   # tabureler
        silindir("tb", 1.0, .25, M_kece("tab", "#c8402f"), (x, 5.5, 2.4))
        for a in range(4): ger(cubuk("ta", .09, M_koyu_ahsap()), (x + .6 * math.cos(a * pi / 2 + .7), 5.5 + .6 * math.sin(a * pi / 2 + .7), 2.4), (x + .95 * math.cos(a * pi / 2 + .7), 5.5 + .95 * math.sin(a * pi / 2 + .7), 0))
    dunya("photo_studio_01", .4, 20); softbox((-8, -8, 10), (0, 0, 2), 1500, 2.6, "#ffe0b4"); softbox((9, 6, 8), (0, 0, 3), 700, 4, "#ffcf96"); softbox((7, -10, 4), (0, 0, 2), 150, 6, "#c6dcff")
    # masa: sağ ön ayağı kısa; pivot sol ayakların dibinde
    TX, H = 2.25, 3.55; piv = bos("masa", yer=(-TX, 0, 0)); ah = M_ahsap()
    silindir("tabla", 3.2, .24, ah, (TX, 0, H), piv, u=64, pah=.07); silindir("tabla2", 2.6, .3, M_koyu_ahsap(), (TX, 0, H - .28), piv, u=48)
    KISA = .75
    for x, yy, kk in ((0, -1.3, 0), (0, 1.3, 0), (2 * TX, 1.3, KISA), (2 * TX, -1.3, KISA)):
        torna("bacak", [(0, kk), (.12, kk), (.15, kk + .05), (.24, H - .3), (0, H - .3)], ah, (x, yy, 0), piv, 20)
    ort = bos("servis", piv); torna("tabak", [(0, .03), (.25, .03), (.44, .1), (.46, .09), (.28, 0), (0, 0)], M_boya("tabak", "#f7f0e2", .15), (0, 0, 0), ort, 40)
    cay = cay_bardagi(ort, (0, 0, .05)); ks = ger
    sek_k = [kutu("seker", (.2, .2, .2), malz("seker", "#fffaf0", "polar_fleece", 1, .8, .3, .2, sss=.4), (x, yy, .16), ort, .03, (0, 0, a)) for x, yy, a in ((.34, -.12, .3), (.33, .13, 1.0))]
    vazo = bos("vazo", piv, (.7, .5, H + .24)); torna("vz", [(0, 0), (.22, 0), (.3, .25), (.2, .55), (.13, .7), (.17, .82)], M_boya("vazo", "#e0b13e", .3), ust=vazo)
    ger(cubuk("sap", .025, M_kece("yap", "#5f8a55"), vazo), (0, 0, .5), (.05, 0, 1.35))
    for i in range(7): a = i * 2 * pi / 7; kure("tac", .15, M_kece("tac", "#f4ead2"), (.05 + .17 * math.cos(a), -.04, 1.4 + .17 * math.sin(a)), vazo, (1, .35, 1), 14, 8)
    kure("gobek", .1, M_kece("gb", "#e8a62e"), (.05, -.08, 1.4), vazo, u=14, v=8)
    dam = [kure("dam", .06, cam("caysuyu"), u=12, v=8) for _ in range(12)]
    y = Yarim(); kam = Kamera(40, .25)
    def poz(t):
        # eğim: önce kısa ayak yüzünden sağa yatık; Yarım altına girince fazla kaldırır
        alt = math.degrees(math.asin(KISA / (2 * TX)))
        gir = yum(dilim(t, .5, .9)); it = sek(dilim(t, .95, 1.35)); tit = .5 * math.sin(t * 38) * dilim(t, 1.35, 1.6) * (1 - dilim(t, 2.7, 3.0))
        kalk = math.degrees(math.asin((1.34 - KISA) / (2 * TX))); eg = ara(alt, -kalk, it) + tit * (1 if it > .5 else 0)
        piv.rotation_euler = (0, math.radians(eg), 0)
        bx = -TX + 2 * TX * math.cos(math.radians(eg)); 
        kay = hizlan(dilim(t, 1.55, 2.45)); sx = ara(TX + .75, -.95, kay)          # çay sola kayar
        ort.location = (sx, -.7, H + .24); dus = dilim(t, 2.45, 2.85)
        if dus > 0: ort.location = (-.95 - 1.1 * dus, -.7, H + .24 - 7 * dus * dus); ort.rotation_euler = (0, -2.4 * dus, 0)
        else: ort.rotation_euler = (0, 0, 0)
        gizle(ort, dus >= 1); vazo.location = (ara(.95, .75, kay), .5, H + .24); vazo.rotation_euler = (0, 0, tit * .1)
        CR = 2.85
        for i, o in enumerate(dam):
            u = dilim(t, CR, CR + .55); o.hide_render = not 0 < u < 1; a = i * .52; h = 1.6 + (i * 7 % 5) * .35
            o.location = (-4.9 + math.cos(a) * u * 1.6 + u * 1.2, -.9 + math.sin(a) * u, .05 + h * 4 * u * (1 - u) * .7)
        sars = .07 * math.sin(t * 60) * (1 - dilim(t, CR, CR + .3)) if t > CR else 0
        hx = ara(5.2, 2 * TX - TX, gir)
        if t < .5: y.yuru((ara(6.6, 3.9, dilim(t, 0, .5)), -1.45, 0), -75, t * 3, 1.3, bak=(-.1, .4), kas=(.4, 0), agiz=(.7, .32, 0))
        else:
            yuk = 1.0 * it; sok = yum(dilim(t, CR - .05, CR + .1)); mah = yum(dilim(t, 3.2, 3.5))
            y.poz((ara(3.9, bx - .02, gir), ara(-1.45, -1.3, gir), 0), ara(-75, 0, gir), (0, 0), ara(.72, 1.0, it) - .05 * sok if gir > .6 else 1, y.BACAK, None,
                  ((-.6, -.1, ara(.3, .92, it)), (.6, -.1, ara(.3, .92, it))), .012 * dilim(t, 1.3, 1.6) * (1 - sok),
                  bak=gec(t, (.9, (0, .5)), (1.5, (-.2, .9)), (1.9, (-.9, .8)), (2.45, (-1, .3)), (2.8, (-1, -.5)), (3.3, (-.9, -.5)), (3.5, (.1, .05)), (4.5, (.1, .05))),
                  kapak=max(1.0 if CR - .05 < t < CR + .25 else 0, goz_kirp(t, 3.55, 4.1), .25 * mah), kas=(ara(.6, .2, mah), ara(0, .8, sok)),
                  agiz=gec(t, (1.2, (.5, .3, 0)), (1.6, (.2, .28, 0)), (2.0, (-.1, .2, 0)), (2.9, (-.2, .34, 0)), (3.3, (-.6, .3, 0))))
        z = yum(dilim(t, 3.0, 4.2)); o2 = yum(dilim(t, 0, 2.6))
        kam.bak((ara(1.4, 1.9, z) + sars, ara(-12.4, -9.6, z), ara(2.7, 1.9, z)), (ara(-.35, 1.1, z) + sars, 0, ara(2.35, 1.75, z)), (1.5, -1.6, 1))
    return poz


# 5 ------------------------------------------------------------------------
def cephe(yer, g, h, renk, kat=2, tohum=0, sut=2, m_cam=None, cati="#a4553c", derin=2.0):
    k = bos("cephe", yer=yer); r = random.Random(tohum)
    kutu("cp", (g, derin, h), M_siva("c" + renk, renk), (0, derin / 2, h / 2), k, .06)
    kutu("sc", (g + .5, derin + .4, .28), M_boya("sacak" + cati, cati), (0, derin / 2, h + .1), k, .08)
    for i in range(kat):
        for j in range(sut):
            x = (j - (sut - 1) / 2) * g / sut * .95; z = h * (i + .62) / (kat + .25) + .5
            pencere((x, -.02, z), 1.2, 1.55, k, m_cam=m_cam or malz("camgun", "#6d97a3", puruz=.1, kat=1))
            for yon in (-1, 1): kutu("pj", (.55, .1, 1.7), M_boya("panjur" + str(tohum % 3), ["#3f7f78", "#c8643c", "#e0b13e"][tohum % 3]), (x + yon * 1.0, -.08, z), k, .03)
    return k

def kale():
    zemin(M_kece("saha", "#86a35a")); gok(*GUN_GOK, guc=.95)
    for i, (x, r, h) in enumerate(((-13, "#e9c18a", 8.5), (-7.4, "#d98a6a", 7), (-1.7, "#efe0bf", 9), (4.2, "#9cbab0", 7.4), (10, "#e3a95e", 8.6), (16, "#d98a6a", 7.5))): cephe((x, 15 + (i % 2) * .5, 0), 5.4, h, r, tohum=i)
    kutu("kald", (60, 2, .3), M_harc(), (0, 13.7, .1), r=.05)
    for x in (-9.5, 7.4): agac((x, 11.8, .2), 1.8, "#6d8b50", 0)
    bulut((-8, 28, 15), 1.6, 1); bulut((8, 30, 16.5), 1.8, 2)
    ip = cubuk("ip", .025, malz("ip", "#d8d0c0", puruz=.9)); ger(ip, (-6.2, 13.2, 6.3), (8.2, 13.2, 6.0))
    for i, rr in enumerate(("#f4ead2", "#c8402f", "#3f7f78", "#e0b13e", "#f4ead2")): kesit("cms", [(-.5, 0), (.5, 0), (.45, -1.2), (-.45, -1.15)] if i % 2 else [(-.75, -.1), (-.4, 0), (.4, 0), (.75, -.1), (.6, -.5), (.42, -.4), (.42, -1.2), (-.42, -1.2), (-.42, -.4), (-.6, -.5)], .05, M_kagit("cms%d" % i, rr), (-3.4 + i * 1.9, 13.15, 6.15))
    gun_isigi(2600, yer=(-10, -9, 13), hedef=(0, 3, 1), kenar=1100)
    # diğer kale direği: üst üste iki taş
    kure("tas", .55, M_harc(), (-3.4, -1.2, .4), None, (1.1, .9, .75), titrek=.08, tohum=3); kure("tas2", .38, M_siva("tas2", "#b9b2a4"), (-3.35, -1.2, 1.05), None, (1.1, .9, .75), titrek=.06, tohum=8)
    kesit("cizgi", [(-3.4, -.08), (2.2, -.08), (2.2, .08), (-3.4, .08)], .012, M_kagit("kirec", "#f7f3ea"), (0, -1.2, .012), don=(-pi / 2, 0, 0), pah=0)
    f = [Kukla(3.3, "#c8402f", sac="#2b1a12"), Kukla(3.0, "#2f7f8c", sac="#7a4a20"), Kukla(2.8, "#e0b13e", sac="#2b1a12", sac_tip="uzun")]
    top = bos("top"); kure("tp", .45, M_boya("topb", "#f7f0e2", .4), ust=top, u=32, v=20)
    fi = (1 + 5 ** .5) / 2
    for v in [Vector(p).normalized() for s1 in (-1, 1) for s2 in (-1, 1) for p in ((0, s1, s2 * fi), (s1, s2 * fi, 0), (s2 * fi, 0, s1))]:
        d = silindir("bn", .15, .03, M_siyah(), v * .435, top, u=5, pah=.008); d.rotation_mode = "QUATERNION"; d.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v)
    toz = [kure("toz", .25, M_pamuk(), titrek=.06, tohum=i, u=16, v=10) for i in range(7)]
    y = Yarim(); kam = Kamera(38, .22); X = 2.2
    def poz(t):
        VUR, CARP = 1.75, 2.3
        kos = yum(dilim(t, .55, VUR)); r0 = Vector((-.6, 9.2, 0)); r1 = Vector((.35, 6.2, 0)); p = r0.lerp(r1, kos)
        adm = abs(math.sin(kos * 9.5)) * .28 * (1 if 0 < kos < 1 else 0); vr = math.sin(pi * dilim(t, VUR - .12, VUR + .35))
        sev = dilim(t, CARP + .3, CARP + .7)
        f[0].poz(p, 8, (ara(0, 14, vr) - 16 * vr, math.sin(kos * 19) * 7 * (kos < 1)), (0, 0, 0), ((-1.05, -.2, 1.5 + .9 * sev), (1.05, .1 - .6 * vr, 1.5 + .9 * sev)), ziplama=adm + .35 * abs(math.sin(t * 9)) * sev)
        f[1].poz((-3.9, 8.0, 0), 25, (0, 3 * math.sin(t * 6)), (0, 0, -10), ((-.95, -.2, 1.4 + 1.4 * sev), (.95, -.2, 1.4 + 1.4 * sev)), ziplama=.3 * abs(math.sin(t * 9 + 1)) * sev)
        f[2].poz((4.6, 8.6, 0), -20, (0, 3 * math.sin(t * 6 + 2)), (0, 0, 10), ((-.95, -.2, 1.4 + 1.4 * sev), (.95, -.2, 1.4 + 1.4 * sev)), ziplama=.3 * abs(math.sin(t * 9 + 2)) * sev)
        b0 = Vector((.35, 5.2, .45)); b1 = Vector((X - .1, -.95, .95)); u = dilim(t, VUR, CARP)
        if t <= CARP: top.location = b0.lerp(b1, u) + Vector((0, 0, 1.0 * 4 * u * (1 - u) * .8))
        else: g = t - CARP; top.location = (b1.x - g * 3.2, b1.y + g * 1.6, .45 + abs(math.cos(g * 6)) * max(0, .75 - g * .6))
        top.rotation_euler = (t * 11 * (t > VUR), t * 3 * (t > VUR), 0)
        uc = dilim(t, CARP, 3.0)
        if t < CARP:
            kor = yum(dilim(t, 1.5, 2.1)); gur = yum(dilim(t, .2, .5))
            y.poz((X, -1.2, 0), ara(0, 0, kor), (-4 * kor, 0), 1 + .06 * gur * (1 - kor) - .08 * kor, None, None, ((-.66, -.1, ara(.42, .55, kor)), (.66, -.1, ara(.42, .55, kor))), .015 * kor,
                  bak=gec(t, (.0, (0, 0)), (1.0, (-.1, .1)), (1.4, (-.8, .3)), (1.8, (-.9, .4)), (2.0, (0, .3))), kapak=max(goz_kirp(t, .7), 1.0 * yum(dilim(t, 2.05, 2.25))),
                  kas=(.5, ara(-.2, .8, kor)), agiz=(ara(.85, -.3, kor), .36, 0))
        else:                                                 # kameraya doğru uçar, objektife yapışır, kayarak iner
            u2 = yavasla(dilim(t, CARP, 2.75)); kay = hizlan(dilim(t, 3.15, 5.55))
            c = Vector((.45, -7.45, 1.72)); s0 = Vector((X, -1.2, .1)); q = s0.lerp(c, u2) + Vector((0, 0, 1.2 * math.sin(pi * u2)))
            q.z -= 1.9 * kay
            yap = yum(dilim(t, 2.72, 2.8)) 
            y.poz(q, 0, (ara(0, 0, u2), 360 * u2 + 7 * yap + 9 * kay), 1 - .04 * yap, .25, ((-.42, -.1, -.1), (.42, -.1, -.15)), ((-.8, -.45, .95), (.8, -.45, .8)), 0,
                  bak=gec(t, (2.7, (0, 0)), (3.1, (.0, .0)), (3.4, (-.6, -.1)), (3.8, (.6, -.1)), (4.2, (0, .1))), kapak=max(1.0 if t < 2.85 else 0, goz_kirp(t, 3.05, 4.1)), kapak2=.45 if t > 2.85 else None, kas=(.3, .8), agiz=(-.45, .3, 0) if t > 2.85 else (0, .3, .7))
        for i, o in enumerate(toz):
            u3 = dilim(t, CARP, CARP + .5); o.hide_render = not 0 < u3 < 1; o.location = (X - .4 + i * .15, -1.1 - .3 * u3, .3 + u3 * (.8 + .2 * (i % 3))); o.scale = ((.4 + u3) * (1 - u3 ** 2) + .01,) * 3
        net = (.45, -7.8, 2.2) if t > 2.55 else (X, -1.6, 1.0)
        sars = .09 * math.sin(t * 60) * (1 - dilim(t, 2.72, 3.0)) if t > 2.72 else 0
        kam.bak((.45 + sars, -11.2, 2.1), (.2 + sars, 0, 2.35), net)
    return poz


# 6 ------------------------------------------------------------------------
def aile(ust_yer, olcek=1.0):
    a = [Kukla(3.7, "#3f6b63", sac="#2b1a12"), Kukla(3.4, "#c8643c", sac="#5a3018", sac_tip="uzun"), Kukla(2.2, "#e0b13e", sac="#2b1a12")]
    return a

def yagmur():
    zem = malz("islak", "#3c4a68", "asphalt_floor", .16, .32, .45, .5); b = next(n for n in zem.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nt = zem.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .55; nz.inputs["Detail"].default_value = 3
    g = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .58; mr.inputs[3].default_value = .04; mr.inputs[4].default_value = .42
    nt.links.new(nz.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    zemin(zem); gok("#142350", "#41558c", guc=.8)
    ev = bos("ev", yer=(2.2, 5.0, 0)); dv = M_siva("gece", "#7d6a78"); PW, PH, PZ = 5.0, 3.5, 3.55; DW, DH = 13.0, 10.0
    for (gx, gz, x, z) in (((DW - PW) / 2, DH, -(DW + PW) / 4, DH / 2), ((DW - PW) / 2, DH, (DW + PW) / 4, DH / 2), (PW, PZ - PH / 2, 0, (PZ - PH / 2) / 2), (PW, DH - PZ - PH / 2, 0, (DH + PZ + PH / 2) / 2)): kutu("dv", (gx, .5, gz), dv, (x, 0, z), ev, .02)
    kutu("cat", (DW + 1, 3, .4), M_boya("catig", "#5a3038"), (0, .6, DH + .1), ev, .1)
    # oda: sıcak ışık, aile sofrada
    kutu("oda", (8, .2, 8), M_siva("oda", "#f0b768"), (0, 5.2, 4), ev, .02); kutu("odaz", (8, 5, .2), M_ahsap(), (0, 2.7, .7), ev, .02)
    for x in (-4, 4): kutu("oday", (.2, 5, 8), M_siva("oda", "#f0b768"), (x, 2.7, 4), ev, .02)
    kutu("odat", (8, 5, .2), M_siva("oda", "#f0b768"), (0, 2.7, 7), ev, .02)
    lm = softbox((2.2, 7.3, 4.75), (2.2, 7.6, 0), 1100, .3, "#ffc27a", "POINT")
    torna("abajur", [(.75, 0), (.4, .55), (.38, .55), (.72, 0)], malz("abajur", "#e8792b", puruz=.8, isik=.8), (2.2, 7.6, 4.95)); silindir("abi", .02, 2, M_siyah(), (2.2, 7.6, 5.5), u=8)
    silindir("sofra", 1.5, .15, M_ahsap(), (2.2, 7.3, 2.45), u=40)
    pencere((2.2, 4.86, PZ), PW, PH, None, "#f2ead8", M_siyah())[0].hide_render = True
    for x in (-1, 1):
        for i in range(4): silindir("perde", .2, PH + .3, M_kece("perde", "#c8543c"), (2.2 + x * (PW / 2 - .15 - i * .28), 5.35, PZ - PH / 2 - .1), u=16)
    a = [Kukla(3.6, "#3f6b63", sac="#2b1a12"), Kukla(3.4, "#c8643c", sac="#5a3018", sac_tip="uzun"), Kukla(2.5, "#e0b13e", sac="#2b1a12")]
    # sokak lambası
    silindir("direk", .11, 7.4, malz("dmr", "#1d2430", puruz=.4, metal=.6), (-4.3, -.6, 0)); ger(cubuk("dk", .07, _malz_al("dmr")), (-4.3, -.6, 7.3), (-3.3, -4.6, 7.7))
    torna("lmb", [(.5, 0), (.18, .4), (0, .45)], _malz_al("dmr"), (-2.7, .6, 7.3)); kure("amp", .2, isikli("amp", "#ffd890", 14), (-2.7, .6, 7.3))
    softbox((-3.3, -4.6, 6.4), (-2.3, -1.7, .4), 2600, .12, "#ffcf88", "SPOT", 44)
    for i, x in enumerate((-16, -10.5, 13.5)): cephe((x, 9 + i % 2, 0), 5.4, 8 + i % 2, "#4a4a68", tohum=i, cati="#3a2a3c", m_cam=malz("camgece", "#1a2440", puruz=.1, kat=1))
    dunya("photo_studio_01", .16, 0, "#8ea6ff"); softbox((-10, -9, 14), (0, 0, 2), 1700, 6, "#7d9bee"); softbox((9, 0, 9), (-2, -1.7, .8), 2600, 3, "#8fa8ff"); softbox((3, 3.8, 5), (-2.3, -1.7, .6), 420, 2.5, "#ffb865")
    # yağmur: ince cam iplikler; her pozda yeniden dizilir
    md = isikli("damla", "#b9cdf5", .55); ag = None; dm = []
    for i in range(150): dm.append(cubuk("dm", random.Random(i).uniform(.008, .014), md))
    hal = [torna("hl", [(.93, .0), (1.0, .02), (1.0, .0)], isikli("halka", "#8ea6dd", .35), u=24) for _ in range(16)]
    sic = [kure("sc", .03, md, u=8, v=6) for _ in range(8)]
    y = Yarim(); kam = Kamera(45, .2)
    for m in (M_yarim(),): bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); bs.inputs["Coat Weight"].default_value = .55; bs.inputs["Coat Roughness"].default_value = .18
    P = (-2.3, -1.7, 0)
    def poz(t):
        kr = int(round(t * 12)); r = random.Random(kr * 7 + 1)
        for o in dm:
            x, yy, z = r.uniform(-8, 9), r.uniform(-8.5, 4.2), r.uniform(-.5, 9); L = r.uniform(.45, .95); ger(o, (x, yy, z), (x + .05, yy, z + L))
        for i, o in enumerate(hal):
            rr = random.Random(i * 31 + (kr + i) // 4); u = ((kr + i) % 4 + 1) / 4.5; o.location = (rr.uniform(-6, 6), rr.uniform(-6, 3), .006); o.scale = (.42 * u, .42 * u, 1)
        a[0].poz((.95, 7.9, .8), 25, (0, 2 * math.sin(t * 2)), (6, 4 * math.sin(t * 2.2), 25)); a[1].poz((3.45, 7.9, .8), -25, (0, 2 * math.sin(t * 2 + 1)), (4, 4 * math.sin(t * 2 + 2), -25)); a[2].poz((2.2, 8.6, 1.35), 0, bas=(8, 5 * math.sin(t * 3), 0), ziplama=.06 * abs(math.sin(t * 5)))
        don = yum(dilim(t, 1.3, 2.0)); so = yum(dilim(t, 4.3, 5.0)); nf = .02 * math.sin(t * 3.2)
        DM = 3.35                                            # kafasına damla
        for i, o in enumerate(sic):
            u = dilim(t, .75, 1.15); o.hide_render = not 0 < u < 1; an = i * pi / 4; o.location = (P[0] + math.cos(an) * u * .6, P[1] + math.sin(an) * u * .6, 1.35 + 1.4 * u * (1 - u))
        y.poz(P, ara(-8, 148, don) if False else ara(-10, 30, don), (4 + 3 * so, 0), .95 + nf - .06 * math.sin(pi * dilim(t, .7, 1.0)), .2, ((-.26, -.42, .0), (.26, -.42, 0)), ((-.5, -.42, .16), (.5, -.42, .16)), 0,
              bak=gec(t, (.6, (0, -.6)), (.85, (0, .9)), (1.2, (0, -.3)), (1.4, (.2, -.2)), (2.0, (.95, .75)), (4.3, (.95, .75)), (4.9, (.1, -.75))),
              kapak=max(gec(t, (.0, .4), (1.5, .3), (2.0, .08), (4.3, .12), (5.0, .48)), goz_kirp(t, .8, 2.6, 3.9), yum(dilim(t, 5.6, 6.1))), kas=(gec(t, (1.4, .0), (2.0, .7), (4.4, .6), (5.0, .1)), 1.0),
              agiz=gec(t, (1.4, (-.6, .24, 0)), (2.4, (.25, .24, 0)), (4.2, (.25, .24, 0)), (5.0, (-.7, .22, 0))))
        z = yum(t / 6.5)
        kam.bak((ara(-1.6, -1.2, z), ara(-14.6, -11.8, z), ara(2.0, 1.7, z)), (ara(-.2, -.35, z), 0, ara(2.55, 2.0, z)), (-2.3, -2.1, 1))
    return poz

def _malz_al(ad):
    import atolye; return atolye._malz[ad]


# 7-9 ---------------------------------------------------------------------- duvar seti
KOL, SIRA, BS = 4, 7, 5                     # tuğla adedi, sıra adedi, boşluk sırası (0'dan)
MX, MZ = TB + DERZ, TY + DERZ
GEN = KOL * MX
def bosluk_yeri(): return (GEN - MX / 4, 0, 3 * MZ + DERZ + TY / 2)      # sağ uç, 4. sıra
def duvar_dizisi():
    d = []
    for r in range(SIRA):
        z = r * MZ + DERZ + TY / 2
        if r % 2 == 0: d += [(r, MX * (i + .5), z, TB) for i in range(KOL)]
        else: d += [(r, MX / 4, z, 1.0)] + [(r, MX * (i + 1), z, TB) for i in range(KOL - 1)] + [(r, GEN - MX / 4, z, 1.0)]
    return d

def santiye(aks=False):
    zemin(M_siva("santiye", "#d2b48a")); gok("#8dbfd4", "#fbe3b6", guc=1.0)
    tepeler(26, "#a8b98a", 3.4, 1.5, 6, 90); tepeler(34, "#8fb0a8", 6.4, 2, 3, 120)
    bulut((-3, 30, 14), 1.7, 1); bulut((14, 32, 12), 1.5, 2)
    # betonarme karkas
    bt = malz("beton", "#b9b3a8", "grey_plaster_02", .14, .9, .5, .6, gren=.3); H = SIRA * MZ + .12
    for x in (-.62, GEN + .62): kutu("kolon", (1.1, 1.15, H + .9), bt, (x, 0, (H + .9) / 2), r=.05)
    kutu("kiris", (GEN + 2.4, 1.2, 1.0), bt, (GEN / 2, 0, H + .55), r=.05); kutu("temel", (GEN + 4, 2.2, .2), bt, (GEN / 2, 0, -.06), r=.05)
    for x in (-.62, GEN + .62):
        for a, b in ((-.3, -.3), (.3, -.3), (-.3, .3), (.3, .3)): silindir("fil", .045, 1.6, malz("demir", "#8a5a3c", puruz=.6, metal=.7), (x + a, b, H + 1), u=8)
    # vinç (ahşap oyuncak) ve arka bina iskeleti
    s = M_boya("vinc", "#e0a92e")
    for z in range(14): kutu("vk", (.7, .7, .12), s, (-5.5, 15, 1.2 * z), r=.02); 
    for a, b in ((-.3, -.3), (.3, -.3), (-.3, .3), (.3, .3)): kutu("vd", (.1, .1, 17), s, (-5.5 + a, 15 + b, 8.5), r=.02)
    kutu("vb", (15, .4, .35), s, (-1, 15, 17), r=.04)
    for i in range(3):
        kutu("dos", (8, 4, .3), bt, (15.5, 14, 3 + i * 3.2), r=.04)
        for x in (12, 15.5, 19): kutu("kl", (.45, .45, 3), bt, (x, 12.4, 1.4 + i * 3.2), r=.04)
    kutu("tekne", (2.0, 1.3, .5), M_ahsap(), (-3.0, -1.4, .25), r=.05); kure("hrc", .8, M_harc(), (-3.0, -1.4, .42), None, (1.05, .65, .35), titrek=.09)
    return bt

def harc_dolgu(kapali_sira=SIRA, bosluk=True):
    """Tuğlaların ardındaki harç yatağı; sıra sıra görünür."""
    o = []
    for r in range(SIRA):
        g = GEN - (MX / 2 if (bosluk and r == 3) else 0)
        o.append(kutu("harc", (g + .1, .78, MZ + .02), M_harc(), (g / 2 - .02, 0, r * MZ + MZ / 2 + DERZ / 2), r=.02, titrek=.012))
    return o

def usta_yap(): return Kukla(4.3, "#e8792b", sac="#3a2a20", baret=True, biyik=True, yelek="#f4e04a")

def mala(ust=None):
    k = bos("mala", ust); kesit("ml", [(-.32, 0), (0, -.75), (.32, 0), (.12, .1), (-.12, .1)], .03, malz("celik", "#b5b0a8", puruz=.25, metal=1), ust=k, don=(-pi / 2, 0, 0)); silindir("sp", .07, .55, M_koyu_ahsap(), (0, .12, .05), k, (-pi / 2, 0, 0)); return k

def duvar():
    santiye(); random.seed(11); D = duvar_dizisi(); hr = harc_dolgu(); BY = bosluk_yeri()
    D = [d for d in D if not (d[0] == 3 and abs(d[1] - BY[0]) < .1)]
    ob = [tugla((x, 0, z), b, m=M_tugla(), don=(0, 0, 0)) for r, x, z, b in D]
    dunya("photo_studio_01", .4, 40); softbox((-8, -12, 11), (4, 0, 3.5), 3000, 2.4, "#ffd49a"); softbox((16, 6, 11), (4, 0, 3), 1400, 5, "#ffc587"); softbox((14, -12, 6), (4, 0, 3), 400, 8, "#c6dcff")
    us = usta_yap(); ml = mala(); n = len(ob); T0, T1 = .25, 4.05
    # hızlanarak örülür
    zam = [T0 + (T1 - T0) * (1 - (1 - i / (n - 1)) ** 1.0) ** .8 for i in range(n)]
    isk = [kutu("isk", (3.2, 1.5, .18), M_ahsap(), (0, 0, 0), r=.03)]; ayk = [cubuk("ia", .08, M_ahsap()) for _ in range(4)]
    kam = Kamera(38, .3)
    def poz(t):
        son = 0
        for i, (o, (r, x, z, b)) in enumerate(zip(ob, D)):
            u = dilim(t, zam[i] - .17, zam[i] + .02); o.hide_render = u <= 0
            q = sek(u); o.location = (x, -.0 - .7 * (1 - u), z + 1.7 * (1 - yavasla(u))); o.rotation_euler = (0, .35 * (1 - u) * (1 if i % 2 else -1), 0)
            if u > 0: son = i
        for r, h in enumerate(hr):
            ilk = min(zam[i] for i in range(n) if D[i][0] == r); u = dilim(t, ilk - .1, ilk + .35); h.hide_render = u <= 0
            g = GEN - (MX / 2 if r == 3 else 0); h.scale = (max(.02, u), 1, 1); h.location.x = g / 2 * u
        r, x, z, _ = D[son]; bit = yum(dilim(t, 4.15, 4.6)); cik = yum(dilim(t, 4.6, 5.2))
        yk = gec(t, (1.7, 0.0), (2.1, 1.5), (3.05, 1.5), (3.3, 2.6), (4.2, 2.6), (4.65, 0.0))
        ux = ara(sik(x + (.5 if son % 2 else -.1), .6, GEN - .8), 1.9, bit)
        isk[0].location = (ux, -1.95, yk - .1); gizle(isk[0], yk < .2)
        for i, o in enumerate(ayk): sx, sy = (-1.4, 1.4)[i % 2], (-.6, .6)[i // 2]; ger(o, (ux + sx, -1.95 + sy, yk - .12), (ux + sx * 1.12, -1.95 + sy * 1.1, 0)); o.hide_render = yk < .2
        vur = abs(math.sin(t * 15)) * (1 - bit); nef = yum(dilim(t, 4.9, 5.2)) - yum(dilim(t, 5.4, 5.7))
        gor = yum(dilim(t, 5.8, 6.15))
        us.poz((ux, -1.95, yk), ara(180 - 20 * math.sin(t * 5), 12 + 50 * gor, bit), (0, 4 * math.sin(t * 15) * (1 - bit)), (-10 * nef + 0, 8 * gor, 25 * gor),
               ((ara(-.75, -.8, bit), ara(-.7, -.15, bit), ara(1.9 + .5 * vur, 1.15, bit)), (ara(.75, ara(.8, .5, nef), bit), ara(-.8, ara(-.2, -.75, nef), bit), ara(2.2 - .5 * vur, ara(1.15, 2.9, nef), bit))), kas=gor)
        gizle(ml, bit > .5); ml.location = (ux - .75, -1.2, yk + 2.2 + .5 * vur); ml.rotation_euler = (.4, 0, pi)
        z = yum(dilim(t, 5.0, 7.0)); ac = yum(dilim(t, 0, 4.5))
        kam.bak(ara3((3.6, -16.8 + 1.2 * ac, 3.3), (5.3, -11.8, 3.9), z), ara3((4.1, 0, 4.05), (5.5, 0, 3.75), z), ara3((4.1, -.6, 3), (7, -.5, 3.8), z))
    return poz


def duvar_sabit(yarim_yok=True):
    random.seed(11); BY = bosluk_yeri(); harc_dolgu()
    for r, x, z, b in duvar_dizisi():
        if r == 3 and abs(x - BY[0]) < .1: continue
        tugla((x, 0, z), b)
    return BY

def bosluk():
    santiye(); BY = duvar_sabit()
    dunya("photo_studio_01", .4, 40); softbox((-6, -11, 11), (6, 0, 3), 2600, 2.2, "#ffd49a"); softbox((15, 7, 9), (7, 0, 3), 1500, 4, "#ffc587"); softbox((14, -11, 6), (6, 0, 3), 350, 8, "#c6dcff")
    softbox((BY[0] + .6, 5, 6.2), BY, 1500, 1.2, "#ffdf9f", "SPOT", 26)
    us = usta_yap(); tt = tugla((0, 0, 0), m=M_tugla(), tohum=2); y = Yarim(); kam = Kamera(44, .25); bx, _, bz = BY
    def poz(t):
        # usta tam tuğlayı dener: sığmaz. Kaskını kaşır. Yarım çıkagelir.
        yak = yum(dilim(t, .35, .85)); d1 = math.sin(pi * dilim(t, 1.0, 1.3)); d2 = math.sin(pi * dilim(t, 1.45, 1.75)); in_ = yum(dilim(t, 2.0, 2.5))
        it = max(d1, d2) * .32; tx, ty, tz = bx - .42, -1.55 + it, bz + .0
        ux, uy = bx - 2.25, -2.75
        kas_ = yum(dilim(t, 2.6, 2.9)) * (1 - yum(dilim(t, 4.05, 4.3))); gor = yum(dilim(t, 4.75, 5.1)); eg = yum(dilim(t, 5.5, 5.9))
        q = Vector((tx, ty, tz)).lerp(Vector((ux - .1, uy - .75, 1.15)), in_); q = Vector((ux, uy - .6, 1.3)).lerp(q, yak) if t < 1 else q
        if t > 2.5: q = Vector((bx - 4.9, -1.5, .5)) 
        tt.location = q; tt.rotation_euler = (0, .0, .0) if t < 2.0 or t > 2.5 else (0, .1 * in_, 0)
        yon = gec(t, (2.4, 155.0), (2.85, 22.0), (4.7, 22.0), (5.05, 40.0), (7, 40.0))
        def yerel(p):                                        # dünya -> kukla (4 birimlik) koordinatı
            a = math.radians(-yon); v = Vector(p) - Vector((ux, uy, 0)); k = us.k; return ((v.x * math.cos(a) - v.y * math.sin(a)) / k, (v.x * math.sin(a) + v.y * math.cos(a)) / k, v.z / k)
        if t <= 2.5: el = (yerel(q + Vector((.75, -.35, -.2))), yerel(q + Vector((-.75, -.35, -.2))))
        else: el = ((-.85, -.2, 1.25), ara3((.85, -.2, 1.25), (.62, -.15, 3.95 + .12 * math.sin(t * 16)), kas_))
        us.poz((ux, uy, 0), yon, (3 * it / .32 + 10 * eg, 0), (ara(-4, 0, in_) + 26 * gor, 9 * kas_, 42 * yum(dilim(t, 3.0, 3.25)) * (1 - yum(dilim(t, 3.75, 3.95)))), el, kirp=goz_kirp(t, 2.95, 3.6, 5.3), kas=ara(.0, 1, max(kas_, gor)))
        # Yarım soldan zıplayarak gelir
        g = dilim(t, 3.7, 4.75); zp = abs(math.sin(g * 4 * pi)) * .42 * (g < 1); px = ara(bx - 7.2, bx + .75, g); PY = -4.0
        if t < 3.6: y.poz((-30, 0, 0))
        else:
            hay = yum(dilim(t, 4.8, 5.15)); sv = yum(dilim(t, 5.6, 5.95)); hop = abs(math.sin((t - 6.0) * 8)) * .16 * dilim(t, 6.0, 6.1)
            y.poz((px, PY, zp + hop), ara(55, 24 * 1 - 60 * sv * 0, hay) + 0, (-9 * hay, 0), 1 + .08 * math.sin(g * 8 * pi) * (g < 1) + .06 * hay, None, None, ((-.64, -.12, ara(.35, .85 + .2 * math.sin(t * 16) * sv, hay)), (.64, -.12, ara(.35, .85 - .2 * math.sin(t * 16) * sv, hay))), 0,
                  bak=gec(t, (4.6, (.2, .2)), (4.95, (.5, 1.0)), (5.5, (.5, 1.0)), (5.75, (-.75, .8)), (6.2, (-.75, .8)), (6.45, (0, .35))), kapak=goz_kirp(t, 4.7, 5.25, 6.35), kas=(ara(.3, 1, hay), .15), agiz=gec(t, (4.7, (.4, .28, 0)), (4.95, (.2, .2, .5)), (5.5, (.2, .2, .5)), (5.7, (.9, .4, 0))))
        z1 = yum(dilim(t, 0, 3.4)); z2 = yum(dilim(t, 2.5, 4.2))
        k0, h0 = (bx - 2.2, -11.6, 4.2), (bx - 1.0, 0, 3.75); k1, h1 = (bx - 2.0, -10.6, 4.2), (bx - .9, 0, 3.8); k2, h2 = (bx - 1.7, -15.6, 3.1), (bx - .95, 0, 2.35)
        kam.bak(ara3(ara3(k0, k1, z1), k2, z2), ara3(ara3(h0, h1, z1), h2, z2), ara3((bx, -1.4, 3.5), (bx, -3.4, 2.2), z2))
    return poz


def tik():
    santiye(); BY = duvar_sabit(); bx, _, bz = BY
    dunya("photo_studio_01", .36, 40); softbox((-3, -10, 9), (bx, 0, bz), 1500, 1.9, "#ffd49a"); softbox((15, 5, 9), (7, 0, 3), 1300, 4, "#ffc587")
    ks = softbox((bx - 1.5, -7, 6), BY, 0, 1.0, "#ffe2a0", "SPOT", 22)
    y = Yarim(); el = [kure("ustael", .42, M_ten(), olcek=(1.15, 1.0, .62)) for _ in (0, 1)]; kl = [cubuk("kl", .3, M_boya("g#e8792b", "#e8792b", .55)) for _ in (0, 1)]
    toz = [kure("toz", .1, M_pamuk(), titrek=.03, tohum=i, u=14, v=8) for i in range(14)]
    kam = Kamera(60, .2); alt = bz - TY / 2
    def poz(t):
        TIK = 2.15
        cik = sek(dilim(t, .0, .75)); one = yum(dilim(t, 1.15, TIK - .05)); cek = yum(dilim(t, 1.0, 1.3)); yer = dilim(t, TIK - .05, TIK + .2)
        x = bx; yy = ara(-2.3, 0.0, one) ; zz = ara(alt - 3.2, alt + .04, cik) + .05 * math.sin(pi * one)
        boy = ara(.24, 0, cek); ez = 1 - .1 * math.sin(pi * yer)
        y.uzuv(cek < .9, one < .35)
        mut = yum(dilim(t, TIK + .55, TIK + .95)); ic = yum(dilim(t, 2.3, 2.6))
        y.poz((x, yy, zz), 0, (0, 0), ez, boy, ((-.24, 0, 0), (.24, 0, 0)), None, 0,
              bak=gec(t, (.5, (0, .5)), (.9, (.1, .1)), (1.4, (0, .1)), (2.25, (0, .1)), (2.45, (-.8, .15)), (2.65, (-.8, .15)), (2.8, (.8, .15)), (3.0, (.8, .15)), (3.2, (0, .05))),
              kapak=max(goz_kirp(t, .8, 3.12), 1.0 if TIK - .1 < t < TIK + .12 else 0, yum(dilim(t, 3.55, 3.85)) - yum(dilim(t, 4.2, 4.45)) * .0), kas=(ara(.8, .7, ic), ara(.35, -.05, mut)),
              agiz=gec(t, (.8, (.5, .3, 0)), (2.1, (.1, .22, 0)), (2.3, (.1, .22, 0)), (2.95, (.95, .42, 0)), (3.6, (1.1, .46, 0))))
        for i, s in enumerate((-1, 1)):
            git = yum(dilim(t, 1.35, 1.9)); p = Vector((x + s * (.42 + .3 * git), ara(yy - .1, -2.9, git), zz - .17 - 3.0 * git)); el[i].location = p; el[i].rotation_euler = (0, s * -.25, 0); ger(kl[i], p + Vector((s * .25, -.25, -.1)), p + Vector((s * 1.2, -1.6, -3.4)))
        for i, o in enumerate(toz):
            u = dilim(t, TIK, TIK + .6); o.hide_render = not 0 < u < 1; a = i / 14 * 2 * pi
            o.location = (x + math.cos(a) * (.55 + .35 * u), -.55 - .35 * u, bz + math.sin(a) * (.55 + .3 * u) - .15 * u); o.scale = ((.5 + 1.1 * u) * (1 - u ** 2) + .01,) * 3
        ks.data.energy = 900 * yum(dilim(t, 2.6, 3.7)); z = yum(dilim(t, 0, 4.5))
        kam.bak(ara3((bx - .9, -8.4, bz + .5), (bx - .1, -5.6, bz + .1), z), ara3((bx - .45, 0, bz - .05), (bx - .1, 0, bz), z), (bx, ara(-2.6, -.5, one), bz))
    return poz


# 10 ----------------------------------------------------------------------- bina
T_ = ["111", "010", "010", "010", "010"]; N_ = ["1001", "1101", "1011", "1001", "1001"]
def bina():
    # 10 sütun x 7 kat; her kat 4 tuğla sırası; pencere 1 tuğla eninde, 2 sıra boyunda
    KT, ST, SB = 7, 10, 2; G = ST * SB * MX; KH = 4 * MZ; x0 = -G / 2; random.seed(21)
    zemin(M_siva("aksamz", "#5d5a6e")); gok("#1c2450", "#e98a5b", y=70, guc=.75, z0=-4, z1=60)
    tepeler(48, "#3d3a63", 9, 3, 6, 200, isik=.05); tepeler(38, "#2f2f52", 5.5, 2, 3, 200, isik=.03)
    for i, x in enumerate((-46, -38, -31, 31, 38.5, 46, 54)): cephe((x, 12 + i % 3 * 2, 0), 6.6, 13 + (i * 5) % 7, "#4b476c", 4, i, cati="#38305a", m_cam=malz("camu", "#f3b45e", puruz=.4, isik=.7) if i % 2 else malz("camgece", "#26305a", puruz=.1, kat=1), derin=5)
    for i, (x, yy, b) in enumerate(((-25.5, -3, 3.4), (-30, 2, 4.2), (25.5, -2.5, 3.6), (30, 3, 4.4))): agac((x, yy, 0), b, "#3f5f58", i)
    bulut((-26, 60, 41), 3.6, 1); bulut((29, 62, 36), 4.2, 2)
    kesit("ay", [(3.1 * math.cos(a), 3.1 * math.sin(a)) for a in [i * 2 * pi / 40 for i in range(40)]], .3, M_kagit("ay", "#fff0c4", 1.1), (38, 58, 46))
    for i in range(34): r = random.Random(i + 50); q = r.uniform(.16, .34); kesit("yl", [((q if j % 2 == 0 else q * .42) * math.sin(j * pi / 5), (q if j % 2 == 0 else q * .42) * math.cos(j * pi / 5)) for j in range(10)], .05, M_kagit("yildiz", "#ffe9b0", 1.6), (r.uniform(-52, 52), 63, r.uniform(28, 56)), pah=0)
    kat = [bos("kat%d" % k) for k in range(KT + 1)]
    yak, sn, camlar = {}, isikli("yanik", "#ff9a30", 1.25), []
    yk2 = malz("camson", "#1d2747", puruz=.12, kat=1); glif = {}
    for r in range(5):
        for c, ch in enumerate(T_[r]): glif[(5 - r, 1 + c)] = ch == "1"
        for c, ch in enumerate(N_[r]): glif[(5 - r, 5 + c)] = ch == "1"
    yx, yz = None, None
    KAPI = 5
    for k in range(KT):
        ob = kat[k]; z0 = k * KH
        kutu("harc", (G, .74, KH), malz("harcaksam", "#b9ab9c", "grey_plaster_02", .3, .95, .5, .35), (0, .03, z0 + KH / 2), ob, .02, titrek=0, bol=0)
        for r in range(4):
            z = z0 + r * MZ + DERZ / 2 + TY / 2; ofs = 0 if r % 2 == 0 else MX / 2; dolu = []
            pen = r in (1, 2)
            for c in range(ST * SB + 1):
                a = x0 + c * MX - ofs; bb = a + MX; a, bb = max(a, x0), min(bb, -x0)
                if bb - a < .3: continue
                if pen:                                       # pencere: sütunun ortasındaki 2.4 birim boş
                    parca = [(a, bb)]
                    for s in range(ST):
                        m = x0 + (s + .5) * SB * MX; w0, w1 = m - 1.12, m + 1.12; yeni = []
                        for p, q in parca:
                            if q <= w0 or p >= w1: yeni.append((p, q))
                            else:
                                if w0 - p > .2: yeni.append((p, w0))
                                if q - w1 > .2: yeni.append((w1, q))
                        parca = yeni
                else: parca = [(a, bb)]
                for p, q in parca:
                    w = q - p - DERZ; bx = (p + q) / 2
                    if w < .1: continue
                    if k == 0 and r == 3 and yx is None and abs(w - 1.0) < .06 and a <= x0 + .01: pass
                    if k == 0 and r == 3 and abs(bx - (x0 + 6 * MX)) < .1: yx, yz = bx - .52, z; w = 1.0; bx = None
                    if bx is None: continue
                    if k == 0 and r == 3 and yx is not None and abs(bx - (x0 + 7 * MX)) < .1:      # Yarım'ın sağındaki iki tuğla
                        s0 = yx + .5 + DERZ; w2 = (q - DERZ / 2 - s0 - DERZ) / 2
                        for i2 in (0, 1): tugla((s0 + w2 / 2 + i2 * (w2 + DERZ), 0, z), TB, ob).scale.x = w2 / TB
                        continue
                    o = tugla((bx, 0, z), TB if w > 1.5 else 1.0, ob); o.scale.x = w / (TB if w > 1.5 else 1.0)
        for s in range(ST):
            m = x0 + (s + .5) * SB * MX; zc = z0 + 2 * MZ + DERZ / 4
            g, p = pencere((m, -.42, zc), 1.98, 1.92, ob, "#f2ead8", yk2); g.location.y = .02; camlar.append((k, s, g))
            kutu("denizlik", (2.7, .5, .14), M_boya("denz", "#f2ead8"), (m, -.55, zc - 1.16), ob, .03, titrek=0)
        if k: kutu("silme", (G + .5, 1.0, .16), M_boya("denz", "#f2ead8"), (0, -.08, z0 + .02), ob, .03, titrek=0, bol=0)
    ct = kat[KT]; kutu("cati", (G + 1.6, 3, .7), M_boya("catia", "#c8643c"), (0, .8, KT * KH + .35), ct, .12); 
    for x in (-13, 9): kutu("baca", (1.6, 1.4, 2.4), M_tugla(), (x, .8, KT * KH + 1.8), ct, .06); kutu("bacak", (1.9, 1.7, .25), M_boya("denz", "#f2ead8"), (x, .8, KT * KH + 3.0), ct, .05)
    kutu("govde", (G - .4, 6, KT * KH), M_siva("govde", "#8a5a48"), (0, 3.5, KT * KH / 2 - .1), kat[0], .05).hide_render = True
    for i in range(24): agac((-22 + i * 1.95, -1.6 - (i % 2) * .4, -.55), .55, "#4c6b55", 0) if abs(-22 + i * 1.95 - yx) > 3 else None
    for m in (M_tugla(),): pass
    dunya("brown_photostudio_02", .3, 0, "#aab4ff"); softbox((-45, -52, 42), (0, 0, 14), 52000, 12, "#ff9d62"); softbox((40, -50, 40), (0, 0, 14), 11000, 25, "#7f8fff"); softbox((-6, -9, 8), (yx, 0, yz), 900, 1.2, "#ffd49a", "SPOT", 32)
    y = Yarim(); y.uzuv(False, False); kam = Kamera(40, .25)
    pisik = [Kukla(3.2, "#3f6b63", sac="#2b1a12")]; pisik[0].poz((0, -400, 0))
    sira_ = {}
    r = random.Random(4); yanacak = [(k, s) for (k, s), v in glif.items() if v]
    for k, s in yanacak: sira_[(k, s)] = 3.35 + (s - 1) * .11 + (5 - k) * .05
    def poz(t):
        for k in range(1, KT + 1):
            b = .55 + (k - 2) * .4; u = dilim(t, b, b + .3) if k > 1 else 1; gizle(kat[k], u <= 0)
            kat[k].location = (0, 0, 14 * (1 - hizlan(u))); s2 = math.sin(pi * dilim(t, b + .3, b + .5)); kat[k].scale = (1 + .004 * s2, 1, 1 - .02 * s2)
        for k, s, g in camlar:
            on = t >= sira_.get((k, s), 99); g.material_slots[0].link = "OBJECT"; g.material_slots[0].material = sn if on else yk2
        y.poz((yx, 0, yz - .5), 0, (0, 0), 1, 0, bak=gec(t, (.4, (0, 0)), (.8, (0, .9)), (3, (0, .9))), kapak=goz_kirp(t, .35), kas=(.7, -.05), agiz=(1.05, .44, 0))
        z = yum(dilim(t, .15, 3.7)) ** 1.15; w = yum(dilim(t, 3.7, 7))
        q = 5.7 * (76 / 5.7) ** z
        kam.bak((ara(yx, 0, z), -q - 3 * w, ara(yz + .1, 14.5, z)), (ara(yx, 0, z), 0, ara(yz, 16.6, z)), (ara(yx, 0, z), -.45, ara(yz, 15, z)))
        kam.c.dof.aperture_fstop = ara(.25, .06, z)
    return poz


# 11 ----------------------------------------------------------------------- kapanış
def kapanis():
    kom = malz("komur", "#2a2d36", "clay_plaster", .3, .8, .35, .5, cesit=.3, gren=1.0); hm = malz("harckoyu", "#1c1e25", "grey_plaster_02", .3, .95, .5, .35, gren=.6)
    random.seed(8); NX, NZ = 13, 13; YR = 4; YC = None; xs = []
    yerler = []
    for r in range(NZ):
        for c in range(NX + 1):
            x = (c - NX / 2) * MX + (MX / 2 if r % 2 else 0); yerler.append((r, x, (r - NZ / 2 + .5) * MZ))
    hed = min((q for q in yerler if q[0] == YR), key=lambda q: abs(q[1] - 5.2)); YX, YZ = hed[1] - MX / 4, hed[2]
    for r, x, z in yerler:
        if (r, x, z) == hed: tugla((x + MX / 4, 0, z), 1.0, m=kom); continue
        tugla((x, 0, z), m=kom)
    kutu("hd", (40, .7, 20), hm, (0, .04, 0), r=.02, titrek=0, bol=0)
    dunya("brown_photostudio_02", .22, 30); anah = softbox((-9, -11, 9), (0, 0, 0), 4600, 2.2, "#ffdcae"); softbox((11, -9, 3), (2, 0, 0), 900, 5, "#8fa8e0")
    sp = softbox((YX - 2, -9, 4), (YX, 0, YZ), 0, .6, "#ffe0b0", "SPOT", 17)
    alt = M_altin(); kr = malz("kremyazi", "#f7ecd6", "oak_veneer_01", .3, .5, .1, .2, kat=.2)
    tn = [yazi("T", "T", 4.6, alt, (.1, -.62, 1.25), font="Black", kal=.45, pah=.05), yazi("N", "N", 4.6, alt, (3.1, -.62, 1.25), font="Black", kal=.45, pah=.05)]
    ins = [yazi("i%d" % i, h, 1.02, kr, (0, -.55, -.2), font="Bold", kal=.16, pah=.025) for i, h in enumerate("İNŞAAT")]
    bpy.context.view_layer.update(); w = [o.dimensions.x for o in ins]; bs = (5.6 - sum(w)) / 5; x = 1.6 - 2.8
    for o, g in zip(ins, w): o.location.x = x + g / 2; x += g + bs
    slog = yazi("slog", "Yarım bırakmaz", 1.12, kr, (YX - .8, -.55, YZ - .4), font="SemiBold", kal=.14, pah=.01, aralik=1.09, hiza="RIGHT")
    y = Yarim(); y.uzuv(False, False); kam = Kamera(50, .3)
    bpy.context.view_layer.update()
    def poz(t):
        for i, o in enumerate(tn): u = dilim(t, .05 + i * .22, .3 + i * .22); o.hide_render = u <= 0; o.location.y = -.62 - 2.6 * (1 - hizlan(u)); o.rotation_euler = (pi / 2, 0, .3 * (1 - u) * (1 if i else -1))
        for i, o in enumerate(ins): u = dilim(t, .7 + i * .09, .9 + i * .09); o.hide_render = u <= 0; o.location.z = -.2 + .9 * (1 - sek(u)); 
        u = sek(dilim(t, 1.95, 2.35)); slog.hide_render = t < 1.95; slog.scale = (1, max(.01, u), 1); slog.location.z = YZ - .4
        sp.data.energy = 700 * yum(dilim(t, 2.4, 3.0))
        gz = yum(dilim(t, 2.75, 3.05)); goz = 4.55
        y.poz((YX, -.0 - .06 * math.sin(pi * dilim(t, 2.7, 2.95)), YZ - .5), 0, (0, 0), 1, 0,
              bak=gec(t, (3.1, (0, 0)), (3.35, (-1, .35)), (3.95, (-1, .35)), (4.2, (0, 0))), kapak=max(1 - gz, goz_kirp(t, 4.05)), kapak2=max(1 - gz, goz_kirp(t, 4.05), 1.0 if goz < t < goz + .38 else 0),
              kas=(.5 * gz, -.05), agiz=gec(t, (3.0, (.3, .24, 0)), (3.4, (.8, .38, 0)), (4.4, (.8, .38, 0)), (4.6, (1.15, .46, 0))))
        z = yum(t / 6.5); kam.bak((ara(.2, 1.3, z), ara(-22.4, -20.6, z), ara(1.5, 1.0, z)), (1.62, 0, .95), (1.6, -.5, .9))
        anah.data.energy = ara(1100, 4600, yum(dilim(t, 0, .6)))
    return poz

TUM = dict(sira=sira, kamyon=kamyon, kapi=kapi, masa=masa, kale=kale, yagmur=yagmur, duvar=duvar, bosluk=bosluk, tik=tik, bina=bina, kapanis=kapanis)
