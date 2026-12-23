"""Vaziyetin parametrik tasarımı ve otomatik kontrolleri.

Blok yerel ekseni: v = bloğun güneydoğu ucundan mesafe, d = ön cepheden arkaya derinlik.
"""
import math
from geometri import *

L = 48.6                        # blok boyu
DD, KOR, CEKD = 9.40, 1.5, 2.7  # daire derinliği, arka koridor, merdiven-asansör bandı
DER = DD + KOR + CEKD           # 13.60
SAC = 1.8                       # zeminde dükkan önü saçak (üst katlar önde)
HZ, HN = 4.5, 3.0
BINA_H = HZ + NK*HN             # 28.50
WE, WF = 6.75, 5.85             # uç daire / ara daire cephesi
UZ = 5.35                       # uç dairenin koridor bandına uzanan boyu
LOB = 3.4                       # konut girişi genişliği

# --- çekme hatları (uv)
def _hat(i):   # kenar i'nin çekme hattı: nokta, yön, iç normal (gerçek koordinat)
    a,b=Q[i],Q[(i+1)%13]; d=CEK[TUR[i]]
    l=math.dist(a,b); t=((b[0]-a[0])/l,(b[1]-a[1])/l); n=(-t[1],t[0])
    return (a[0]+n[0]*d,a[1]+n[1]*d),t,n
def _kes(h1,h2):
    (p,t,_),(q,s,_)=h1,h2; D=t[0]*s[1]-t[1]*s[0]
    k=((q[0]-p[0])*s[1]-(q[1]-p[1])*s[0])/D
    return p[0]+k*t[0],p[1]+k*t[1]
def _birles(i,j):  # i..j kenarlarını tek doğruyla (içte kalan) temsil et
    a,b=Q[i],Q[(j+1)%13]; d=CEK[TUR[i]]; l=math.dist(a,b)
    t=((b[0]-a[0])/l,(b[1]-a[1])/l); n=(-t[1],t[0])
    dd=max(((p[0]-a[0])*n[0]+(p[1]-a[1])*n[1]) for p in (Q[i],Q[(i+1)%13],Q[(j+1)%13]))+d
    return (a[0]+n[0]*dd,a[1]+n[1]*dd),t,n
def _uv(p): g=irot(Point(p)); return g.x,g.y
YAN=_birles(8,9); KUZ=_birles(2,3)
def serit(h,s0,s1,der,p0):
    """h hattı boyunca p0'dan itibaren s0-s1, içeri der derinlikte dikdörtgen"""
    _,t,n=h; f=lambda s,k:(p0[0]+t[0]*s+n[0]*k,p0[1]+t[1]*s+n[1]*k)
    return Polygon([f(s0,0),f(s1,0),f(s1,der),f(s0,der)])

def v_hat(h,u):   # h hattının uv'deki u değerinde v'si
    p=_uv(h[0]); q=_uv((h[0][0]+h[1][0],h[0][1]+h[1][1]))
    return p[1]+(u-p[0])*(q[1]-p[1])/(q[0]-p[0])


TIP = {'E':('2+1 uç',2),'F':('1+1 ara',1)}
def daireler():
    """[(tip, v0, v1)] hepsi ön cephede"""
    r=[]; v=0
    for t,w in [('E',WE)]+[('F',WF)]*6+[('E',WE)]: r.append((t,v,v+w)); v+=w
    return r
def alan(d): return (d[2]-d[1])*DD+(UZ*KOR if d[0]=='E' else 0)

# --- rampa: arka yoldan, bloğun arka bandı hizasında bodruma
ARKA = irot(Y3).bounds[0]+.02           # arka komşudan 3.00 m
X = ARKA+DER                            # ön cephe
V0 = max(v_hat(YAN,ARKA),v_hat(YAN,X))+.05
while not Y3.contains(kutu(ARKA,V0,X,V0+1)): V0+=.02
BKOT=-3.80; RAMPA_EGIM=.18; RU=(ARKA+CEKD+.25,ARKA+CEKD+6.05)
def _yol_v(u):
    a,b=_uv(Q[5]),_uv(Q[6]); return a[1]+(u-a[0])*(b[1]-a[1])/(b[0]-a[0])
RV0=_yol_v(RU[0])-3.0; RV1=RV0-abs(BKOT)/RAMPA_EGIM
RS=kutu(RU[0],RV0,RU[1],60).intersection(PARSEL); RE=kutu(RU[0],RV1,RU[1],RV0)
def rampa_kot(v): return -max(0,min(abs(BKOT),(RV0-v)*RAMPA_EGIM))
DKU=RV0-2.65/RAMPA_EGIM-V0              # dükkanların bittiği yer: altında 2.30 m net rampa yüksekliği kalıyor

# --- dükkan aksları ve çekirdek (yerel v)
MERB, ASB, SFB = 6.3, 4.0, 1.4          # merdiven kutusu, iki asansör, şaft
S4 = ASB+SFB+MERB-LOB                   # D4: arkasındaki çekirdekle aynı hizada biter
WS = (DKU-LOB-S4)/4
g0=3*WS; g1=g0+LOB
AKS=[(0,WS),(WS,2*WS),(2*WS,3*WS),(g1,g1+S4),(g1+S4,DKU)]
MERD=[(WS,WS+MERB),(g0+ASB+SFB,g0+ASB+SFB+MERB)]
ASNS=(g0,g0+ASB); SAFT=(g0+ASB,g0+ASB+SFB); COP=(WS+MERB,2*WS)
def yk(a,d0,b,d1): return kutu(X-d1,V0+a,X-d0,V0+b)     # yerel (v,d) -> gerçek
PD=(1.0,6.0)                            # pergola: ön cepheden 1-6 m
def vaziyet():
    dk=[(f'D{i+1}',yk(a,SAC,b,DD+KOR if i in (1,3) else DER)) for i,(a,b) in enumerate(AKS)]
    cek=[yk(a,DD+KOR,b,DER) for a,b in MERD]+[yk(ASNS[0],DD+KOR,SAFT[1],DER)]
    T=unary_union([yk(0,0,L,DD+KOR)]+cek).buffer(.02,join_style=2).buffer(-.02,join_style=2)
    per=[yk(a+.4,-PD[1],b-.4,-PD[0]) for a,b in AKS]
    return dict(T=T,cek=cek,dk=dk,gecit=yk(g0,SAC,g1,DD+KOR),per=per,cop=yk(COP[0],DD+KOR,COP[1],DER))
def zemin(z):
    ortak=unary_union(z['cek']+[z['cop']]); dk=unary_union([g for _,g in z['dk']]+[z['gecit']])
    return unary_union([dk,ortak]).buffer(.05,join_style=2).buffer(-.05,join_style=2),ortak

# --- bodrum
_a=ARKA+CEKD+.1                         # arka şerit (sığınak, çekirdek) burada biter
def _bodrum_siniri():
    p=PARSEL
    for i,t in TUR.items():
        d={'cad':3.0,'yan':3.0,'arka':3.0,'kom':1.0}[t]
        p=p.difference(LineString([Q[i],Q[(i+1)%13]]).buffer(d,quad_segs=16))
    p=p.difference(kutu(_a+.35,25.5,-2.5,60)).difference(kutu(RU[0]+43.1,-60,90,60))
    return max(p.geoms,key=lambda g:g.area) if p.geom_type!='Polygon' else p
BOD=_bodrum_siniri()
_y=RU[0]-.05
YOLLAR=[(_y,_y+5.8),(_y+16.0,_y+21.7),(_y+31.9,_y+37.6)]
SIRA=[(_y+5.9,_y+10.9,-1),(_y+10.9,_y+15.9,1),(_y+21.8,_y+26.8,-1),(_y+26.8,_y+31.8,1),(_y+37.7,_y+42.7,-1)]
def bodrum(z,cv):
    ram=unary_union([RS,RE]); Bi=BOD.buffer(-.35,join_style=2)
    yol=unary_union([kutu(a,-60,b,60) for a,b in YOLLAR]+[kutu(YOLLAR[0][0],cv,YOLLAR[-1][1],cv+5.8)]).intersection(Bi).difference(ram.buffer(.05,join_style=2))
    if yol.geom_type!='Polygon': yol=max(yol.geoms,key=lambda g:g.area)
    return dict(B=BOD,cek=z['cek'],yol=yol,ram=ram,c=(cv,cv+5.8))
def otopark(z,bd,oda):
    """Sıra sıra park yeri (2.50 x 5.00); kolon payı her 3 araçta 0.60 m"""
    Bi=bd['B'].buffer(-.35,join_style=2)
    eng=unary_union([g.buffer(.12,join_style=2) for g in bd['cek']]+[bd['ram'].buffer(.3,join_style=2),bd['yol'].buffer(-.02)]+[g.buffer(.1,join_style=2) for _,g in oda])
    out=[]
    for a,b,yn in SIRA:
        best=[]
        for of in [i*.3 for i in range(27)]:
            v=-45+of; k=0; cur=[]
            while v<45:
                g=kutu(a+.02,v+.01,b-.02,v+2.49)
                if Bi.contains(g) and not eng.intersects(g):
                    m=(b+.9) if yn==1 else (a-.9)
                    if bd['yol'].contains(kutu(m-.3,v+.3,m+.3,v+2.2)): cur.append(g)
                k+=1; v+=2.5+(.6 if k%3==0 else 0)
            if len(cur)>len(best): best=cur
        out+=best
    return out

def ozet(z):
    ds=daireler(); ka=sum(alan(d) for d in ds); da=sum(g.area for _,g in z['dk'])
    n1=sum(TIP[d[0]][1]==1 for d in ds); n2=len(ds)-n1; top=da+ka*NK
    return dict(kat=ka,dukkan=da,top=top,n=len(ds)*NK,n1=n1*NK,n2=n2*NK,kalan=EMSAL-top)
CADDE=LineString([Q[i%13] for i in range(11,16)])
def bahce_alani(z): return PARSEL.area-unary_union([zemin(z)[0],z['T']]).area
def kontrol(z):
    r=[]; Z,ortak=zemin(z); G=[g for _,g in z['dk']]
    r.append(('Zemin kat çekmeler içinde',Z.difference(Y3).area<.05))
    r.append(('Konut bloğu çekmeler içinde (komşu 3 m)',z['T'].difference(Y3).area<.05))
    r.append(('Bütün daireler ön cephede',all(d[2]-d[1]>=5.8 for d in daireler()) and abs(daireler()[-1][2]-L)<.01))
    r.append(('Zemin kütlesi parçaların toplamına eşit',abs(Z.area-sum(g.area for g in G)-z['gecit'].area-ortak.area)<1))
    r.append(('Dükkan derinliği ≤ 1,5 × cephe',all(oran(g)[1]/oran(g)[0]<=1.5 for g in G)))
    r.append(('Toplam ≤ hak edilen emsal',ozet(z)['top']<=EMSAL))
    r.append(('Dükkanlar çakışmıyor',all(G[i].intersection(G[j]).area<.05 for i in range(5) for j in range(i))))
    r.append(('Çekirdek ile dükkan çakışmıyor',all(c.intersection(g).area<.05 for c in z['cek'] for g in G)))
    r.append(('Rampa üstünde net 2,20 m var',-rampa_kot(V0+DKU)-.35>=2.2 and all(RE.intersection(g).area<.05 or irot(g).bounds[1]<V0+DKU for g in G)))
    r.append(('Pergola binadan ayrı, bahçenin %20\'sinden az',all(p.distance(z['T'])>.5 for p in z['per']) and sum(p.area for p in z['per'])<=.2*bahce_alani(z)))
    r.append(('Pergola parsel sınırına ≥ 3 m',all(p.distance(PARSEL.exterior)>=3 for p in z['per'])))
    return r
def acik_oto(z):
    """kuzey sınırına paralel açık müşteri otoparkı"""
    q,t_,n=KUZ[0],KUZ[1],KUZ[2]; q=(q[0]-n[0]*3,q[1]-n[1]*3)
    f=lambda s,k:(q[0]+t_[0]*s+n[0]*k,q[1]+t_[1]*s+n[1]*k); K=lambda a,b,c,d:Polygon([f(a,c),f(b,c),f(b,d),f(a,d)])
    yas=PARSEL.buffer(-1.2).difference(CADDE.buffer(10)); en=kutu(-60,-60,X+PD[1]+2.5,60)
    yer=[]
    for a,b in ((1.5,6.5),(12.5,17.5)):
        s=0
        while s<50:
            g=K(s+.01,s+2.49,a,b)
            if yas.contains(g) and not en.intersects(g): yer.append(g); s+=2.5
            else: s+=.25
    yol=K(-25,60,6.5,12.5).intersection(PARSEL).difference(en)
    yol=max(yol.geoms,key=lambda g:g.area) if yol.geom_type!='Polygon' else yol
    return yer,yol
def oran(g):
    c=list(g.minimum_rotated_rectangle.exterior.coords); a,b=math.dist(c[0],c[1]),math.dist(c[1],c[2]); return min(a,b),max(a,b)

# --- bodrum odaları ve otopark ihtiyacı
def ihtiyac(z):
    o=ozet(z); kon=math.ceil(o['n']/3); dk=math.ceil(o['dukkan']/50); kisi=o['n1']*2+o['n2']*3; tk=math.ceil(o['dukkan']/20)
    return dict(konut=kon,dukkan=dk,top=kon+dk,kisi=kisi,tkisi=tk,siginak=kisi+tk,engelli=max(1,math.ceil((kon+dk)/30)),ev=max(1,math.ceil((kon+dk)*.05)))
def odalar(z,bd):
    """arka şeritte, çekirdeklerin arasında üç bölmeli sığınak; rampanın yanında teknik oda"""
    Bi=BOD.buffer(-.35,join_style=2); ser=lambda a,b:kutu(-60,V0+a,_a-.25,V0+b).intersection(Bi)
    r=[('Sığınak 1',ser(-9,MERD[0][0]-.3)),('Sığınak 2',ser(MERD[0][1]+.3,ASNS[0]-.3)),('Sığınak 3',ser(MERD[1][1]+.3,60))]
    tek=kutu(YOLLAR[0][1]+.3,RV1+1.5,YOLLAR[1][0]-.4,60).intersection(Bi)
    return r+[('Su deposu + hidrofor\n+ mekanik',max(tek.geoms,key=lambda q:q.area) if tek.geom_type!='Polygon' else tek)]
def _tam(z,cv):
    bd=bodrum(z,cv); od=odalar(z,bd); bd['oda']=od; bd['ham']=otopark(z,bd,od); return bd
def bodrum_tam(z):
    # çapraz yolun yeri: en çok araç alan konum
    cv=max((-21.25+i*1.5 for i in range(20)),key=lambda c:len(_tam(z,c)['ham'])); bd=_tam(z,cv); P=bd['ham']
    b=[irot(g).bounds for g in P]; m=irot(bd['cek'][-1]).centroid; best=None
    for i in range(len(P)-2):
        if abs(b[i][0]-b[i+2][0])<.05 and abs(b[i+2][3]-b[i][1]-7.48)<.05:
            d=math.hypot((b[i][0]+b[i][2])/2-m.x,(b[i][1]+b[i+2][3])/2-m.y)
            if best is None or d<best[0]: best=(d,i)
    i=best[1]; u0,v0_,u1=b[i][0],b[i][1],b[i][2]
    bd['engelli']=[kutu(u0,v0_,u1,v0_+3.5),kutu(u0,v0_+3.52,u1,v0_+7.02)]
    bd['park']=P[:i]+bd['engelli']+P[i+3:]; return bd

V=vaziyet()
if __name__=='__main__':
    print('EMSAL',EMSAL,'blok',L,DER,'ARKA %.2f X %.2f V0 %.2f DKU %.2f WS %.2f S4 %.2f'%(ARKA,X,V0,DKU,WS,S4),'rampa',round(RV0,1),round(RV1,1))
    print({k:round(v,1) for k,v in ozet(V).items()})
    for a,g in V['dk']: print('  ',a,round(g.area,1),'%.1fx%.1f'%oran(g),'cadde %.1f'%g.distance(CADDE))
    for a in kontrol(V): print('  ',a)
    print('  blok-komşu',round(min(V['T'].distance(LineString([Q[i],Q[(i+1)%13]])) for i,t in TUR.items() if t=='kom'),2),'daire bandı-arka komşu',round(X-DD-irot(PARSEL).bounds[0],2),'cadde',round(V['T'].distance(CADDE),1),'pergola',round(sum(p.area for p in V['per'])),'bahçe',round(bahce_alani(V)),'açık oto',len(acik_oto(V)[0]))
    bd=bodrum_tam(V); print('  çapraz',bd['c'],'park',len(bd['park']),'bodrum',round(BOD.area),[(a,round(g.area)) for a,g in bd['oda']],ihtiyac(V))
