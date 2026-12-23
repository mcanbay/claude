"""4632 ada 9 parsel - parsel, çekme mesafeleri ve iki vaziyetin geometrisi.

Koordinatlar ITRF96 / TM30 (EPSG:5254); OFS çıkarılmış yerel metre.
Blok ekseni (u,v): v güneybatı komşu sınırına paralel, u caddeye doğru.
"""
import math
from pyproj import Transformer
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely.affinity as af

TAPU = 3372.09; KAKS = 1.25; KAT = 9; NK = 8
EMSAL = TAPU * KAKS
LL = [(28.9965,40.20037),(28.9965,40.20041),(28.99645,40.20067),(28.99631,40.20061),(28.99589,40.20046),(28.99577,40.20058),(28.99563,40.20042),(28.9959,40.20015),(28.99609,40.19996),(28.99628,40.20007),(28.99649,40.20018),(28.99651,40.20019),(28.99651,40.2002)]
_t = Transformer.from_crs(4326, 5254, always_xy=True)
E0, N0 = _t.transform(28.9961, 40.2003)
OFS = (round(E0), round(N0))
def ll2xy(lon, lat):
    e, n = _t.transform(lon, lat); return e - OFS[0], n - OFS[1]
Q = [ll2xy(*p) for p in LL]
PARSEL = Polygon(Q)
# kenar -> tür
TUR = {0:'cad',1:'cad',11:'cad',12:'cad',2:'kom',3:'kom',4:'kom',5:'arka',6:'kom',7:'kom',8:'yan',9:'yan',10:'yan'}
CEK = {'cad':10.0,'yan':5.0,'arka':5.0,'kom':3.0}
def yaklasma(kom=3.0):
    p = PARSEL
    for i, t in TUR.items():
        d = kom if t == 'kom' else CEK[t]
        p = p.difference(LineString([Q[i], Q[(i+1) % 13]]).buffer(d, quad_segs=24))
    return p
Y3 = yaklasma(3.0); Y55 = yaklasma(3.0 + 0.5*(KAT-4))

# blok ekseni: güneybatı komşu sınırına paralel (v kuzeybatıya, u caddeye doğru)
TH = math.degrees(math.atan2(Q[6][1]-Q[8][1], Q[6][0]-Q[8][0])) - 90
# cadde ekseni (yalnız çevre çizimi için)
THC = math.degrees(math.atan2(Q[2][1]-Q[12][1], Q[2][0]-Q[12][0])) - 90
def rot(g, a=None): return af.rotate(g, TH if a is None else a, origin=(0,0))
def irot(g): return af.rotate(g, -TH, origin=(0,0))
def kutu(u0,v0,u1,v1): return rot(box(min(u0,u1),min(v0,v1),max(u0,u1),max(v0,v1)))
def uv(u,v):
    p = rot(Point(u,v)); return p.x, p.y
def uvc(u,v):
    p = af.rotate(Point(u,v), THC, origin=(0,0)); return p.x, p.y
if __name__ == '__main__':
    print('TH',TH,'alan',PARSEL.area,'OFS',OFS,'Y3',Y3.area,'Y55',Y55.area)
    for n,g in (('P',PARSEL),('Y3',Y3),('Y55',Y55)):
        print(n,[(round(x,1),round(y,1)) for x,y in irot(g.simplify(.1)).exterior.coords])
