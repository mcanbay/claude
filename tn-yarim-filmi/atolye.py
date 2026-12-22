"""Atölye: minyatür setin malzemeleri, yapı parçaları ve kuklalar (Blender / bpy)."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise

KOK = os.path.dirname(os.path.abspath(__file__))
DOKU = os.path.join(KOK, "doku")
pi = math.pi


# ------------------------------------------------------------ zamanlama ----
def sik(x, a=0.0, b=1.0): return max(a, min(b, x))
def dilim(t, a, b): return sik((t - a) / (b - a))
def yum(x): x = sik(x); return x * x * (3 - 2 * x)
def hizlan(x): x = sik(x); return x * x
def yavasla(x): x = sik(x); return 1 - (1 - x) ** 3
def ara(a, b, x): return a + (b - a) * x
def ara3(a, b, x): return tuple(ara(p, q, x) for p, q in zip(a, b))
def sek(x):
    """Hedefi biraz aşıp yerine oturan hareket."""
    x = sik(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def gec(t, *noktalar):
    """[(zaman, değer), ...] arasında yumuşak geçiş; değer sayı ya da demet olabilir."""
    if t <= noktalar[0][0]: return noktalar[0][1]
    for (a, va), (b, vb) in zip(noktalar, noktalar[1:]):
        if t <= b:
            x = yum((t - a) / (b - a))
            return ara3(va, vb, x) if isinstance(va, tuple) else ara(va, vb, x)
    return noktalar[-1][1]
def goz_kirp(t, *anlar):
    """Verilen anlarda göz kırpma: 0 açık, 1 kapalı."""
    return max([0.0] + [1.0 if abs(t - a) < 0.05 else 0.55 if abs(t - a) < 0.12 else 0 for a in anlar])


# --------------------------------------------------------------- sahne ----
def sifirla():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _malz.clear(); _tugla_ag.clear()
    return bpy.context.scene

def ekle(ob, ust=None):
    bpy.context.scene.collection.objects.link(ob)
    if ust: ob.parent = ust
    return ob

def bos(ad="bos", ust=None, yer=(0, 0, 0)):
    o = bpy.data.objects.new(ad, None); o.location = yer
    return ekle(o, ust)

def ag_nesne(ad, ag, malz=None, ust=None, yer=(0, 0, 0), don=(0, 0, 0), olcek=(1, 1, 1), yumusak=True):
    if malz and not ag.materials: ag.materials.append(malz)
    if yumusak and len(ag.polygons): ag.polygons.foreach_set("use_smooth", [True] * len(ag.polygons))
    o = bpy.data.objects.new(ad, ag)
    o.location, o.rotation_euler, o.scale = yer, don, olcek
    return ekle(o, ust)

def gizle(ob, evet=True):
    ob.hide_render = evet
    for c in ob.children: gizle(c, evet)


# ------------------------------------------------------------- malzeme ----
_malz = {}
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def malz(ad, renk, doku=None, olcek=0.25, puruz=0.7, bump=0.35, etki=0.6, cesit=0.0, metal=0.0, gren=0.0,
         kumas=0.0, isik=0.0, sss=0.0, kat=0.0):
    """Renk + fotoğraf dokusunun açıklık/kabartma bilgisi. Doku kutu izdüşümüyle sarılır."""
    if ad in _malz: return _malz[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    r = srgb(renk) if isinstance(renk, str) else renk
    b.inputs["Roughness"].default_value = puruz
    b.inputs["Metallic"].default_value = metal
    if kumas: b.inputs["Sheen Weight"].default_value = kumas
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.08
    if kat: b.inputs["Coat Weight"].default_value = kat; b.inputs["Coat Roughness"].default_value = 0.15
    koor = n.new("ShaderNodeTexCoord"); obj = n.new("ShaderNodeObjectInfo")
    kay = n.new("ShaderNodeVectorMath"); kay.operation = "MULTIPLY_ADD"
    l.new(obj.outputs["Random"], kay.inputs[0]); kay.inputs[1].default_value = (17, 31, 23)
    l.new(koor.outputs["Object"], kay.inputs[2])
    cik = None
    renk_n = n.new("ShaderNodeRGB"); renk_n.outputs[0].default_value = r; cik = renk_n.outputs[0]
    def carp(sock, etiket):
        nonlocal cik
        k = n.new("ShaderNodeVectorMath"); k.operation = "SCALE"
        l.new(cik, k.inputs[0]); l.new(sock, k.inputs["Scale"]); cik = k.outputs[0]
    def esle(sock, a, bb, c, d):
        e = n.new("ShaderNodeMapRange"); l.new(sock, e.inputs[0]); e.clamp = False
        for i, v in enumerate((a, bb, c, d)): e.inputs[i + 1].default_value = v
        return e.outputs[0]
    normal = None
    if doku:
        esleme = n.new("ShaderNodeMapping"); esleme.inputs["Scale"].default_value = (olcek,) * 3
        l.new(kay.outputs[0], esleme.inputs[0])
        def res(tur, ham=True):
            i = n.new("ShaderNodeTexImage"); i.projection = "BOX"; i.projection_blend = 0.25
            i.image = bpy.data.images.load(f"{DOKU}/{doku}_{tur}.jpg", check_existing=True)
            if ham: i.image.colorspace_settings.name = "Non-Color"
            l.new(esleme.outputs[0], i.inputs[0]); return i
        im = res("renk"); bw = n.new("ShaderNodeRGBToBW"); l.new(im.outputs[0], bw.inputs[0])
        ort = _ortalama(im.image)
        carp(esle(bw.outputs[0], ort - 0.25, ort + 0.25, 1 - etki, 1 + etki), "doku")
        nm = n.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump * 2
        nm.space = "OBJECT"
        # kutu izdüşümünde teğet uzayı yok: kabartmayı parlaklıktan üret
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.03
        l.new(bw.outputs[0], bp.inputs["Height"]); normal = bp.outputs[0]
        n.remove(nm)
    if gren:
        g = n.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 26; g.inputs["Detail"].default_value = 5
        g.inputs["Roughness"].default_value = 0.72
        l.new(kay.outputs[0], g.inputs["Vector"])
        carp(esle(g.outputs[0], 0.3, 0.7, 1 - 0.35 * gren, 1 + 0.35 * gren), "gren")
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45 * gren; bp.inputs["Distance"].default_value = 0.025
        l.new(g.outputs[0], bp.inputs["Height"])
        if normal: l.new(normal, bp.inputs["Normal"])
        normal = bp.outputs[0]
    if cesit: carp(esle(obj.outputs["Random"], 0, 1, 1 - cesit, 1 + cesit), "cesit")
    l.new(cik, b.inputs["Base Color"])
    if normal: l.new(normal, b.inputs["Normal"])
    if isik:
        l.new(cik, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = isik
    _malz[ad] = m
    return m

_ort = {}
def _ortalama(im):
    if im.name not in _ort:
        k = im.copy(); k.scale(8, 8); p = list(k.pixels); bpy.data.images.remove(k)
        _ort[im.name] = sum(0.2126 * p[i] + 0.7152 * p[i + 1] + 0.0722 * p[i + 2] for i in range(0, len(p), 4)) / (len(p) // 4)
    return _ort[im.name]

def isikli(ad, renk, guc):
    if ad in _malz: return _malz[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = srgb(renk); e.inputs[1].default_value = guc
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    _malz[ad] = m; return m

def cam(ad="cam", renk="#ffffff", puruz=0.02, ior=1.45):
    if ad in _malz: return _malz[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb(renk); b.inputs["Transmission Weight"].default_value = 1
    b.inputs["Roughness"].default_value = puruz; b.inputs["IOR"].default_value = ior
    _malz[ad] = m; return m

# Sık kullanılanlar
def M_yarim(): return malz("yarim", "#d9622b", "clay_plaster", 0.3, 0.82, 0.3, 0.5, gren=1.0)
def M_tugla(): return malz("tugla", "#b2603f", "clay_plaster", 0.3, 0.85, 0.3, 0.5, cesit=0.22, gren=1.0)
def M_harc(): return malz("harc", "#cfc6b6", "grey_plaster_02", 0.3, 0.95, 0.5, 0.35, gren=0.8)
def M_ahsap(): return malz("ahsap", "#d9a066", "oak_veneer_01", 0.35, 0.55, 0.15, 0.6)
def M_koyu_ahsap(): return malz("koyuahsap", "#7a4a2b", "plywood", 0.3, 0.6, 0.25, 0.6)
def M_ten(): return malz("ten", "#e9b483", "oak_veneer_01", 0.5, 0.45, 0.06, 0.22, kat=0.25)
def M_siyah(): return malz("siyah", "#15110f", puruz=0.35)
def M_goz(): return malz("goz", "#f6f1e6", puruz=0.18, kat=0.6)
def M_pamuk(): return malz("pamuk", "#f7f3ea", "polar_fleece", 0.5, 0.95, 0.6, 0.35, gren=0.5, kumas=0.6, sss=0.25)
def M_altin(): return malz("altin", "#d8a23c", "painted_plaster_wall", 0.3, 0.32, 0.12, 0.3, metal=1.0)
def M_kece(ad, renk): return malz("kece_" + ad, renk, "polar_fleece", 0.35, 0.95, 0.7, 0.8, gren=0.7, kumas=0.35)
def M_kagit(ad, renk, isik=0.0): return malz("kagit_" + ad, renk, "rough_linen", 0.35, 0.9, 0.35, 0.5, gren=0.25, isik=isik)
def M_boya(ad, renk, puruz=0.45): return malz("boya_" + ad, renk, "oak_veneer_01", 0.3, puruz, 0.12, 0.18, kat=0.15)
def M_siva(ad, renk): return malz("siva_" + ad, renk, "painted_plaster_wall", 0.12, 0.9, 0.5, 0.45, gren=0.35)


# -------------------------------------------------------------- şekiller ----
def yuv_kutu(boyut, r=0.06, bol=0.16, titrek=0.0, tohum=0, pah_only=False):
    """Kenarları yuvarlatılmış, el yapımı gibi hafif eğri kutu ağı (merkezi 0)."""
    hx, hy, hz = (s / 2 for s in boyut)
    r = min(r, hx * .98, hy * .98, hz * .98)
    bm = bmesh.new()
    def eksen(h):
        ic = h - r; n = max(1, int(2 * ic / bol)) if bol else 1
        n = min(n, 40)
        return [-h, -h + r * .3, -h + r * .65] + [-ic + 2 * ic * i / n for i in range(n + 1)] + [h - r * .65, h - r * .3, h]
    ax, ay, az = eksen(hx), eksen(hy), eksen(hz)
    v = {}
    def nok(i, j, k):
        if (i, j, k) in v: return v[i, j, k]
        p = Vector((ax[i], ay[j], az[k]))
        q = Vector((sik(p.x, -hx + r, hx - r), sik(p.y, -hy + r, hy - r), sik(p.z, -hz + r, hz - r)))
        d = p - q
        if d.length > 1e-9: p = q + d.normalized() * r
        if titrek:
            s = p * 1.3 + Vector((tohum * 7.1, tohum * 3.3, tohum * 1.7))
            p = p + noise.noise_vector(s) * titrek + noise.noise_vector(s * 4.5) * titrek * 0.45
        v[i, j, k] = bm.verts.new(p); return v[i, j, k]
    nx, ny, nz = len(ax) - 1, len(ay) - 1, len(az) - 1
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((nok(i, j, 0), nok(i, j + 1, 0), nok(i + 1, j + 1, 0), nok(i + 1, j, 0)))
            bm.faces.new((nok(i, j, nz), nok(i + 1, j, nz), nok(i + 1, j + 1, nz), nok(i, j + 1, nz)))
    for i in range(nx):
        for k in range(nz):
            bm.faces.new((nok(i, 0, k), nok(i + 1, 0, k), nok(i + 1, 0, k + 1), nok(i, 0, k + 1)))
            bm.faces.new((nok(i, ny, k), nok(i, ny, k + 1), nok(i + 1, ny, k + 1), nok(i + 1, ny, k)))
    for j in range(ny):
        for k in range(nz):
            bm.faces.new((nok(0, j, k), nok(0, j, k + 1), nok(0, j + 1, k + 1), nok(0, j + 1, k)))
            bm.faces.new((nok(nx, j, k), nok(nx, j + 1, k), nok(nx, j + 1, k + 1), nok(nx, j, k + 1)))
    ag = bpy.data.meshes.new("kutu"); bm.to_mesh(ag); bm.free()
    return ag

def kutu(ad, boyut, m, yer=(0, 0, 0), ust=None, r=0.05, don=(0, 0, 0), titrek=0.006, tohum=0, bol=0.4):
    return ag_nesne(ad, yuv_kutu(boyut, r, bol, titrek, tohum), m, ust, yer, don)

def kure(ad, r, m, yer=(0, 0, 0), ust=None, olcek=(1, 1, 1), u=32, v=16, titrek=0.0, tohum=0):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    if titrek:
        for p in bm.verts: p.co += noise.noise_vector(p.co * 2.2 / r + Vector((tohum * 5.3,) * 3)) * titrek
    ag = bpy.data.meshes.new(ad); bm.to_mesh(ag); bm.free()
    return ag_nesne(ad, ag, m, ust, yer, olcek=olcek)

def yarim_kure(ad, r, m, yer=(0, 0, 0), ust=None, esik=0.0):
    """Kutbu +Z olan yarım küre kabuğu (göz kapağı, baret)."""
    prof = [(r * math.cos(a), r * math.sin(a)) for a in [esik + (pi / 2 - esik) * i / 10 for i in range(11)]]
    return torna(ad, prof, m, yer, ust, 28)

def torna(ad, prof, m, yer=(0, 0, 0), ust=None, u=32, don=(0, 0, 0)):
    """(yarıçap, z) profilini z ekseni etrafında döndürür."""
    bm = bmesh.new(); hal = []
    for r, z in prof:
        hal.append([bm.verts.new((0, 0, z))] if r < 1e-5 else
                   [bm.verts.new((r * math.cos(2 * pi * i / u), r * math.sin(2 * pi * i / u), z)) for i in range(u)])
    for a, b in zip(hal, hal[1:]):
        for i in range(u):
            j = (i + 1) % u
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ag = bpy.data.meshes.new(ad); bm.to_mesh(ag); bm.free()
    return ag_nesne(ad, ag, m, ust, yer, don)

def silindir(ad, r, h, m, yer=(0, 0, 0), ust=None, don=(0, 0, 0), u=24, pah=0.03):
    p = min(pah, r * .5, h * .4)
    return torna(ad, [(0, 0), (r - p, 0), (r, p), (r, h - p), (r - p, h), (0, h)], m, yer, ust, u, don)

def cubuk(ad, r, m, ust=None):
    """p0-p1 arasına gerilecek birim çubuk (tel kol/bacak)."""
    return torna(ad, [(0, 0), (r, 0), (r, .33), (r, .66), (r, 1), (0, 1)], m, ust=ust, u=10)

def ger(ob, p0, p1):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = max(d.length, 1e-4)
    ob.location = p0; ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d / L); ob.scale = (1, 1, L)

def kesit(ad, noktalar, kalinlik, m, yer=(0, 0, 0), ust=None, don=(0, 0, 0), pah=0.015):
    """XZ düzleminde kesilmiş karton/ahşap parça."""
    c = bpy.data.curves.new(ad, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"
    c.extrude = kalinlik / 2; c.bevel_depth = pah
    for halka in (noktalar if isinstance(noktalar[0][0], (tuple, list)) else [noktalar]):
        s = c.splines.new("POLY"); s.points.add(len(halka) - 1); s.use_cyclic_u = True
        for p, (x, z) in zip(s.points, halka): p.co = (x, z, 0, 1)
    c.materials.append(m)
    o = bpy.data.objects.new(ad, c); o.location = yer; o.rotation_euler = (pi / 2 + don[0], don[1], don[2])
    return ekle(o, ust)

def yazi(ad, metin, boy, m, yer=(0, 0, 0), ust=None, font="ExtraBold", kal=0.12, pah=0.02, aralik=1.0, hiza="CENTER"):
    f = next(p for p in (f"/usr/share/fonts/opentype/inter/InterDisplay-{font}.otf", f"/usr/share/fonts/opentype/inter/Inter-{font}.otf") if os.path.exists(p))
    c = bpy.data.curves.new(ad, "FONT"); c.body = metin; c.size = boy; c.font = bpy.data.fonts.load(f, check_existing=True)
    c.extrude = kal / 2; c.bevel_depth = pah; c.bevel_resolution = 3; c.align_x = hiza; c.space_character = aralik
    c.materials.append(m)
    o = bpy.data.objects.new(ad, c); o.location = yer; o.rotation_euler = (pi / 2, 0, 0)
    return ekle(o, ust)


# --------------------------------------------------------------- tuğla ----
TB, TD, TY = 2.0, 0.9, 1.0          # boy, derinlik, yükseklik
DERZ = 0.08
_tugla_ag = {}
def tugla_ag(boy=TB, cesit=0):
    k = (boy, cesit)
    if k not in _tugla_ag:
        a = yuv_kutu((boy, TD, TY), 0.06, 0.11, 0.022, cesit + boy * 3)
        a.polygons.foreach_set("use_smooth", [True] * len(a.polygons)); _tugla_ag[k] = a
    return _tugla_ag[k]

def tugla(yer, boy=TB, ust=None, m=None, don=(0, 0, 0), tohum=None):
    s = random.randrange(5) if tohum is None else tohum % 5
    a = tugla_ag(boy, s)
    m = m or M_tugla()
    o = bpy.data.objects.new("tugla", a); o.location = yer; o.rotation_euler = don
    if not a.materials: a.materials.append(m)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    return ekle(o, ust)


class Yuz:
    """Kil göz, kapak, kaş ve ağız. Ön yüz -Y yönüne bakar; (0, y, z) yüz merkezi."""
    def __init__(s, ust, y, z, m_ten, b=1.0, kas=True):
        s.b, s.y, s.z = b, y, z
        s.R = 0.175 * b; s.gx = 0.205 * b
        s.goz, s.bebek, s.parlak, s.kapak, s.kas, s.kirpik = [], [], [], [], [], []
        for yon in (-1, 1):
            c = (yon * s.gx, y + 0.01, z)
            s.goz.append(kure("goz", s.R, M_goz(), c, ust, u=28, v=14))
            s.bebek.append(kure("bebek", 0.088 * b, M_siyah(), c, ust, u=20, v=10))
            s.parlak.append(kure("parlak", 0.022 * b, isikli("parlak", "#ffffff", 1.6), c, ust, u=10, v=6))
            s.kapak.append(yarim_kure("kapak", s.R * 1.1, m_ten, c, ust))
            kc = bpy.data.curves.new("kirpik", "CURVE"); kc.dimensions = "3D"; kc.bevel_depth = 0.017 * b; kc.bevel_resolution = 3; kc.use_fill_caps = True
            ks = kc.splines.new("POLY"); ks.points.add(16); kc.materials.append(M_siyah())
            for i, p in enumerate(ks.points):                  # kapalı gözün kavisli çizgisi
                az = math.radians(-68 + 136 * i / 16); el = math.radians(-24 + 16 * (az / 1.19) ** 2); q = s.R * 1.1
                p.co = (q * math.sin(az) * math.cos(el), -q * math.cos(az) * math.cos(el), q * math.sin(el), 1)
            o = ekle(bpy.data.objects.new("kirpik", kc), ust); o.location = c; s.kirpik.append(o)
            if kas:
                k = kure("kas", 0.1 * b, M_siyah(), (0, 0, 0), ust, (1.15, .38, .32), u=16, v=8); s.kas.append(k)
        cv = bpy.data.curves.new("agiz", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = 0.022 * b; cv.bevel_resolution = 3
        cv.use_fill_caps = True; sp = cv.splines.new("BEZIER"); sp.bezier_points.add(2); cv.materials.append(M_siyah())
        s.agiz_c = cv; s.agiz = ekle(bpy.data.objects.new("agiz", cv), ust)
        s.acik = kure("agizacik", 0.1 * b, malz("agizici", "#4a120c", puruz=0.6), (0, y, z), ust, u=20, v=10)
        s.poz()
    def poz(s, bak=(0, 0), kapak=0.0, kas=(0, 0), agiz=(0.4, 0.3, 0.0), kapak2=None):
        """bak: x,y (-1..1); kapak 0..1; kas: (yükseklik, üzgünlük); agiz: (kıvrım, genişlik, açıklık)."""
        b, y, z = s.b, s.y, s.z
        for i, yon in enumerate((-1, 1)):
            c = Vector((yon * s.gx, y + 0.01, z))
            ax, az = math.radians(36) * bak[0], math.radians(32) * bak[1]
            d = Vector((math.sin(ax) * math.cos(az), -math.cos(ax) * math.cos(az), math.sin(az)))
            s.bebek[i].location = c + d * (s.R - 0.024 * b)
            s.bebek[i].rotation_mode = "QUATERNION"; s.bebek[i].rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d)
            s.bebek[i].scale = (1, 0.36, 1)
            s.parlak[i].location = c + (d + Vector((0.17, 0, 0.2))).normalized() * (s.R + 0.004 * b)
            k = kapak if (kapak2 is None or i == 0) else kapak2
            th = math.radians(ara(142, 4, sik(k)))
            # kutup (+Z) yönü: th=0 -> -Y (kapalı), 90 -> +Z
            s.kapak[i].rotation_euler = (pi / 2 - th, 0, 0)
            s.parlak[i].hide_render = k > 0.6; s.bebek[i].hide_render = k > 0.85; s.kirpik[i].hide_render = k <= 0.85
            if s.kas:
                s.kas[i].location = (yon * s.gx * 1.04, y - 0.035 * b, z + (0.275 + 0.06 * kas[0]) * b)
                s.kas[i].rotation_euler = (0, yon * 0.42 * kas[1], 0)
        kv, gn, ac = agiz
        az = z - 0.32 * b; w = gn * b / 2; e = 0.16 * kv * b; yy = y - 0.012 * b
        p = s.agiz_c.splines[0].bezier_points
        for q, co in zip(p, ((-w, yy, az + e * .5), (0, yy, az - e * .5), (w, yy, az + e * .5))): q.co = co
        p[0].handle_left = p[0].handle_right = (-w * .62, yy, az - e * .32)
        p[1].handle_left, p[1].handle_right = (-w * .45, yy, az - e * .5), (w * .45, yy, az - e * .5)
        p[2].handle_left = p[2].handle_right = (w * .62, yy, az - e * .32)
        s.agiz.hide_render = ac > 0.05
        s.acik.hide_render = ac <= 0.05
        s.acik.location = (0, y + 0.004, az); s.acik.scale = (max(.3, gn * 3.2), .28, max(.05, ac * 1.5))


class Yarim:
    """Filmin kahramanı: yarım tuğla."""
    BACAK = 0.34
    def __init__(s, ust=None):
        s.kok = bos("yarim", ust); s.gov = bos("yarim_govde", s.kok)
        s.beden = ag_nesne("beden", yuv_kutu((1.0, TD, TY), 0.08, 0.07, 0.022, 3), M_yarim(), s.gov, (0, 0, TY / 2))
        s.yuz = Yuz(s.gov, -TD / 2, 0.6, M_yarim())
        tel = malz("tel", "#2b211c", puruz=0.5)
        s.bacak = [cubuk("bacak", 0.036, tel, s.kok) for _ in (0, 1)]
        s.kol = [cubuk("kol", 0.03, tel, s.kok) for _ in (0, 1)]
        s.ayak = [kure("ayak", 0.12, malz("bot", "#3b2a20", "clay_plaster", .5, .5, .2, .3), ust=s.kok, u=20, v=10) for _ in (0, 1)]
        s.el = [kure("el", 0.082, M_yarim(), ust=s.kok, u=18, v=10) for _ in (0, 1)]
        s.poz()
    def uzuv(s, bacak=True, kol=True):
        for o in s.bacak + s.ayak: o.hide_render = not bacak
        for o in s.kol + s.el: o.hide_render = not kol
    def poz(s, yer=(0, 0, 0), yon=0.0, egim=(0, 0), ez=1.0, boy=None, ayaklar=None, eller=None, titre=0.0, **yuz):
        """yon: z dönüşü (derece). egim: (öne, yana) derece. ez: dikey esneme. boy: bacak boyu."""
        L = s.BACAK if boy is None else boy
        s.kok.location = yer; s.kok.rotation_euler = (0, 0, math.radians(yon))
        s.gov.location = (random.uniform(-1, 1) * titre, 0, L)
        s.gov.rotation_euler = (math.radians(egim[0]), math.radians(egim[1]), 0)
        g = 1 / math.sqrt(max(.2, ez)); s.gov.scale = (g, g, ez)
        R = Matrix.Translation(s.gov.location) @ s.gov.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((g, g, ez, 1))
        ayaklar = ayaklar or ((-.24, 0, 0), (.24, 0, 0))
        eller = eller or ((-.68, -.08, .28), (.68, -.08, .28))        # gövdeye göre
        for i, yonn in enumerate((-1, 1)):
            a = Vector(ayaklar[i]); s.ayak[i].location = a + Vector((0, -.045, .065)); s.ayak[i].scale = (.85, 1.25, .62)
            ger(s.bacak[i], R @ Vector((yonn * .24, 0, .04)), a + Vector((0, 0, .08)))
            h = R @ Vector(eller[i]); s.el[i].location = h
            ger(s.kol[i], R @ Vector((yonn * .48, -.02, .46)), h)
        s.yuz.poz(**yuz)
    def yuru(s, yer, yon, faz, hiz=1.0, **k):
        """faz: adım sayısı. Yürüme/koşma pozu."""
        a = faz * 2 * pi; ad = .2 * hiz
        f = [(x, -math.sin(a + p) * ad, max(0, math.cos(a + p)) * .16 * hiz) for x, p in ((-.22, 0), (.22, pi))]
        zp = abs(math.sin(a)) * .07 * hiz
        k.setdefault("eller", ((-.6, -.05 + math.sin(a) * .22, .3), (.6, -.05 - math.sin(a) * .22, .3)))
        s.poz((yer[0], yer[1], yer[2]), yon, (6 * hiz, math.sin(a) * 6), 1 + .05 * math.sin(2 * a), s.BACAK + zp, f, **k)


class TamTugla:
    """Dikine duran, burnu havada tam tuğla."""
    def __init__(s, yer, tohum=0, ust=None):
        s.kok = bos("tam", ust, yer); s.tohum = tohum; rnd = random.Random(tohum)
        ton = ["#b5654a", "#a95a3f", "#bd7052", "#9f5540", "#b86a45", "#ad6048"][tohum % 6]
        m = malz("tam%d" % (tohum % 6), ton, "clay_plaster", 0.3, 0.85, 0.3, 0.5, gren=1.0)
        s.gov = bos("tamg", s.kok); s.bz = rnd.uniform(-2.5, 2.5)
        ag_nesne("tamb", yuv_kutu((1.0, TD, 2.0), 0.07, 0.09, 0.024, tohum + 20), m, s.gov, (0, 0, 1.0))
        s.yuz = Yuz(s.gov, -TD / 2, 1.5, m, 0.92)
    def poz(s, ez=1.0, egim=(0, 0), **y):
        g = 1 / math.sqrt(ez); s.gov.scale = (g, g, ez)
        s.gov.rotation_euler = (math.radians(egim[0]), math.radians(egim[1]), math.radians(s.bz)); s.yuz.poz(**y)


class Kukla:
    """Ahşap mandal kukla. boy ~ toplam yükseklik."""
    def __init__(s, boy=4.0, giysi="#e8792b", ten=None, sac="#3a2418", ust=None, baret=False, biyik=False, yelek=None, sac_tip="kisa", sac_kapat=False):
        s.kok = bos("kukla", ust); s.gov = bos("kuklag", s.kok); k = boy / 4.0; s.k = k; s.boy = boy
        m = M_boya("g" + giysi, giysi, .55); s.m = m; tn = M_ten()
        torna("govde", [(0, 0), (.62 * k, 0), (.68 * k, .06 * k), (.7 * k, .5 * k), (.62 * k, 1.4 * k), (.44 * k, 2.15 * k), (.3 * k, 2.42 * k), (.22 * k, 2.5 * k), (0, 2.5 * k)], m, ust=s.gov, u=36)
        if yelek:
            for z in (.95, 1.45):
                r = ara(.7, .62, (z - .5) / .9)
                torna("serit", [(r * k * 1.0, z * k), (r * k * 1.03, (z + .02) * k), (r * k * 1.02 - .008, (z + .16) * k), (r * k * .97, (z + .18) * k)], M_boya("serit", yelek, .35), ust=s.gov, u=36)
        s.bas = bos("bas", s.gov, (0, 0, 3.05 * k))
        kure("kafa", .72 * k, tn, (0, 0, 0), s.bas)
        s.gozler = [kure("g", .068 * k, M_siyah(), (x * .24 * k, -.665 * k, .1 * k), s.bas, (1, .6, 1.25), 14, 8) for x in (-1, 1)]
        for x in (-1, 1): kure("yanak", .11 * k, malz("yanak", "#dd7a5c", puruz=.8), (x * .42 * k, -.555 * k, -.12 * k), s.bas, (1, .25, .75), 14, 8)
        s.kas = [kure("ks", .1 * k, malz("sac" + sac, sac, puruz=.8), (x * .25 * k, -.66 * k, .29 * k), s.bas, (1.1, .4, .32), 12, 6) for x in (-1, 1)]
        kure("burun", .085 * k, tn, (0, -.73 * k, -.04 * k), s.bas, (1, 1, .9), 14, 8)
        if biyik:
            for x in (-1, 1):
                b = kure("biyik", .17 * k, malz("sac" + sac, sac, puruz=.8), (x * .14 * k, -.665 * k, -.19 * k), s.bas, (1.15, .45, .48), 16, 8); b.rotation_euler = (0, x * .35, 0)
        else:
            c = bpy.data.curves.new("gul", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .018 * k; sp = c.splines.new("BEZIER"); sp.bezier_points.add(1)
            for q, x in zip(sp.bezier_points, (-1, 1)):
                q.co = (x * .13 * k, -.685 * k, -.2 * k); q.handle_left = (x * .13 * k - .08 * k, -.71 * k, -.26 * k); q.handle_right = (x * .13 * k + .08 * k, -.71 * k, -.26 * k)
            c.materials.append(M_siyah()); ekle(bpy.data.objects.new("gul", c), s.bas)
        if baret:
            mb = M_boya("baret", "#f5b816", .3)
            b = bos("baret", s.bas, (0, .05 * k, .3 * k)); b.rotation_euler = (math.radians(-9), 0, 0); s.baret = b
            yarim_kure("bk", .77 * k, mb, ust=b)
            torna("bs", [(.7 * k, -.02 * k), (.93 * k, -.05 * k), (.95 * k, -.01 * k), (.75 * k, .06 * k)], mb, ust=b, u=36)
            [setattr(yarim_kure("bc", .8 * k, mb, (x * k, 0, .02), b), "scale", (w, .99 - abs(x) * .25, 1.02 - abs(x) * .28)) for x, w in ((0, .11), (-.24, .07), (.24, .07))]
        else:
            ms = malz("sac" + sac, sac, puruz=.8)
            h = yarim_kure("sac", .75 * k, ms, (0, .03 * k, .04 * k), s.bas); h.rotation_euler = (math.radians(-24), 0, 0)
            if sac_tip == "uzun":
                kure("topuz", .3 * k, ms, (0, .5 * k, .62 * k), s.bas, u=18, v=10)
        s.kol = [cubuk("kkol", .1 * k, m, s.gov) for _ in (0, 1)]
        s.el = [kure("kel", .16 * k, tn, ust=s.gov, u=18, v=10) for _ in (0, 1)]
        s.poz()
    def poz(s, yer=(0, 0, 0), yon=0, egim=(0, 0), bas=(0, 0, 0), eller=None, kirp=0.0, kas=0.0, ziplama=0.0):
        """bas: (öne, yana yatış, dönüş) derece. eller: 4 birimlik kuklaya göre gövde koordinatı."""
        k = s.k; s.kok.location = yer; s.kok.rotation_euler = (0, 0, math.radians(yon))
        s.gov.location = (0, 0, ziplama); s.gov.rotation_euler = (math.radians(egim[0]), math.radians(egim[1]), 0)
        s.bas.rotation_euler = tuple(math.radians(a) for a in bas)
        for g in s.gozler: g.scale = (1, .6, max(.15, 1.25 * (1 - kirp)))
        for x, q in zip((-1, 1), s.kas): q.location.z = (.29 + .07 * kas) * k
        eller = eller or ((-.85, -.15, 1.25), (.85, -.15, 1.25))
        for i, x in enumerate((-1, 1)):
            h = Vector(eller[i]) * k; s.el[i].location = h; ger(s.kol[i], Vector((x * .42, 0, 2.08)) * k, h)


# ---------------------------------------------------------- set parçaları ----
def zemin(m, boy=160, z=0.0):
    ag = bpy.data.meshes.new("zemin"); h = boy / 2
    ag.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
    return ag_nesne("zemin", ag, m, yer=(0, 0, z), yumusak=False)

def tepeler(y, renk, taban, genlik, tohum, gen=60, ad=None, kal=.12, isik=0.0):
    r = random.Random(tohum); n = 70; f1, f2 = r.uniform(0, 6), r.uniform(0, 6)
    ust = [(-gen / 2 + gen * i / n, taban + genlik * (.55 * math.sin(i * .16 + f1) + .3 * math.sin(i * .37 + f2) + .04 * r.uniform(-1, 1))) for i in range(n + 1)]
    return kesit("tepe", [(-gen / 2, -1)] + ust + [(gen / 2, -1)], kal, M_kagit(ad or renk, renk, isik), (0, y, 0))

def gok(ust, alt, y=46, guc=0.9, z0=-2, z1=34):
    """Boyalı fon perdesi: dikey degrade."""
    m = bpy.data.materials.new("gok"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    g = N("ShaderNodeNewGeometry"); s = N("ShaderNodeSeparateXYZ"); L(g.outputs["Position"], s.inputs[0])
    mr = N("ShaderNodeMapRange"); L(s.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = z0; mr.inputs[2].default_value = z1
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .22; nz.inputs["Detail"].default_value = 6; L(g.outputs["Position"], nz.inputs["Vector"])
    ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(nz.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .22; L(mr.outputs[0], ad.inputs[2])
    cr = N("ShaderNodeValToRGB"); L(ad.outputs[0], cr.inputs[0]); cr.color_ramp.elements[0].color = srgb(alt); cr.color_ramp.elements[1].color = srgb(ust)
    cr.color_ramp.elements[0].position = .12
    e = N("ShaderNodeEmission"); L(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = guc
    o = N("ShaderNodeOutputMaterial"); L(e.outputs[0], o.inputs[0])
    ag = bpy.data.meshes.new("gok"); ag.from_pydata([(-140, 0, -10), (140, 0, -10), (140, 0, 110), (-140, 0, 110)], [], [(0, 1, 2, 3)])
    return ag_nesne("gok", ag, m, yer=(0, y, 0), yumusak=False)

def bulut(yer, b=1.0, tohum=0, ip=True):
    r = random.Random(tohum); k = bos("bulut", yer=yer)
    for i in range(7):
        x = (i - 3) * .55 * b; q = (1 - abs(i - 3) / 4.2)
        kure("bl", (.45 + .5 * q) * b, M_pamuk(), (x + r.uniform(-.1, .1), r.uniform(-.2, .2), q * .35 * b), k, u=24, v=14, titrek=.09 * b, tohum=tohum * 9 + i)
    if ip:
        for x in (-.7 * b, .8 * b): silindir("ip", .012, 30, malz("ip", "#d8d0c0", puruz=.9), (x, 0, .4 * b), k, u=6)
    return k

def agac(yer, b=1.0, renk="#6f8f4e", tohum=0):
    k = bos("agac", yer=yer); silindir("govde", .13 * b, 1.3 * b, M_ahsap(), ust=k)
    r = random.Random(tohum)
    if tohum % 2:
        for i in range(3): torna("koni", [(0, (.7 + i * .75) * b), ((1.05 - i * .24) * b, (.75 + i * .75) * b), (.03, (2.1 + i * .75) * b), (0, (2.12 + i * .75) * b)], M_kece(renk, renk), ust=k, u=26)
    else:
        kure("yaprak", 1.05 * b, M_kece(renk, renk), (0, 0, 2.1 * b), k, (1, 1, 1.12), titrek=.13 * b, tohum=tohum)
    return k

def pencere(yer, gen, yuk, ust=None, cerceve="#f2ead8", m_cam=None, ad="p"):
    """Duvara gömülü ahşap çerçeveli pencere; (camı, kök) döndürür."""
    k = bos("pencere", ust, yer); m = M_boya("cer" + cerceve, cerceve); c = .13
    for (bx, bz, x, z) in ((gen + c, c, 0, yuk / 2), (gen + c, c, 0, -yuk / 2), (c, yuk, -gen / 2, 0), (c, yuk, gen / 2, 0), (c * .6, yuk, 0, 0), (gen, c * .6, 0, yuk * .12)):
        kutu("ck", (bx, .2, bz), m, (x, -.03, z), k, .025, titrek=.003)
    ag = bpy.data.meshes.new("cam"); ag.from_pydata([(-gen / 2, 0, -yuk / 2), (gen / 2, 0, -yuk / 2), (gen / 2, 0, yuk / 2), (-gen / 2, 0, yuk / 2)], [], [(0, 1, 2, 3)])
    g = ag_nesne("camy", ag, m_cam, k, (0, .06, 0), yumusak=False)
    return g, k


# ----------------------------------------------------------- ışık/kamera ----
def dunya(hdr="photo_studio_01", guc=0.5, don=0.0, renk=None):
    w = bpy.data.worlds.new("dunya"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    b = N("ShaderNodeBackground"); o = N("ShaderNodeOutputWorld"); L(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = guc
    if hdr:
        t = N("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(f"{DOKU}/{hdr}.hdr", check_existing=True)
        m = N("ShaderNodeMapping"); c = N("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value = (0, 0, math.radians(don))
        L(c.outputs["Generated"], m.inputs[0]); L(m.outputs[0], t.inputs[0]); cik = t.outputs[0]
        if renk:
            x = N("ShaderNodeVectorMath"); x.operation = "MULTIPLY"; L(cik, x.inputs[0]); x.inputs[1].default_value = srgb(renk)[:3]; cik = x.outputs[0]
        L(cik, b.inputs[0])
    else: b.inputs[0].default_value = srgb(renk)
    return b

def softbox(yer, hedef, guc, boy=4, renk="#fff1dc", tur="AREA", aci=30):
    l = bpy.data.lights.new("isik", tur); l.energy = guc; l.color = srgb(renk)[:3]
    if tur == "AREA": l.size = boy
    elif tur == "SPOT": l.spot_size = math.radians(aci); l.spot_blend = .6; l.shadow_soft_size = boy
    elif tur == "SUN": l.angle = math.radians(boy)
    else: l.shadow_soft_size = boy
    o = bpy.data.objects.new("isik", l); o.location = yer
    o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler()
    return ekle(o)

class Kamera:
    def __init__(s, mm=50, f=2.8):
        c = bpy.data.cameras.new("kam"); s.c = c; c.lens = mm; c.sensor_width = 36; c.dof.use_dof = True; c.dof.aperture_fstop = f
        c.dof.aperture_blades = 7; c.clip_end = 400; s.o = ekle(bpy.data.objects.new("kam", c)); bpy.context.scene.camera = s.o
    def bak(s, yer, hedef, net=None, mm=None, yat=0.0):
        yer, hedef = Vector(yer), Vector(hedef); s.o.location = yer
        s.o.rotation_euler = ((hedef - yer).to_track_quat("-Z", "Y") @ Euler((0, 0, math.radians(yat))).to_quaternion()).to_euler()
        s.c.dof.focus_distance = (Vector(net if net else hedef) - yer).length
        if mm: s.c.lens = mm
