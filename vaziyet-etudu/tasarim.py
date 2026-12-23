"""İki vaziyetin parametrik tasarımı ve otomatik kontrolleri."""
import math
from geometri import *

U = 23.95                 # bloğun caddeye en yakın yüzü (10 m çekme hattı)
L = 36.0                  # blok boyu
DD, KOR, DB = 7.9, 1.5, 6.2   # doğu bandı, koridor, batı bandı
DER = DD + KOR + DB       # 15.6
MER, ASN = 2.7, 4.2       # merdiven gözü, asansör gözü
BF = (L - 2*MER - ASN) / 4    # batı 1+1 cephesi = 6.6
HZ, HN = 4.5, 3.0         # zemin / normal kat yüksekliği
BINA_H = HZ + NK*HN       # 28.50

# --- daire tipleri (genişlik, derinlik, ad, oda)
DOGU = {'8': [('A',8.4),('B',9.6),('B',9.6),('A',8.4)], '10': [('C',6.0)]*6}
TIP = {'A':('2+1 köşe',2),'B':('2+1 ara',2),'C':('1+1 doğu',1),'D':('1+1 batı',1)}
def daireler(mod):
    """[(tip, v0, v1, taraf)] v bloğun güney ucundan"""
    r=[]; v=0
    for t,w in DOGU[mod]: r.append((t,v,v+w,'D')); v+=w
    a=[0,BF+MER,2*BF+MER+ASN,3*BF+2*MER+ASN]
    for x in a: r.append(('D',x,x+BF,'B'))
    return r
def alan(d): return (d[2]-d[1])*(DD if d[3]=='D' else DB)
MERD = [(BF,BF+MER),(3*BF+MER+ASN,3*BF+2*MER+ASN)]
ASNS = (2*BF+MER,2*BF+MER+ASN)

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

def vaziyet1():
    v0=-14.0; T=kutu(U-DER,v0,U,v0+L); D=10.2
    c=v0+L/2; g0,g1=c-1.8,c+1.8
    kose=rot(Point(U,v_hat(YAN,U))); K=(kose.x,kose.y)
    t=YAN[1]; p0=K                      # şerit köşeden batıya: s negatif yönde
    S=lambda a,b:serit(YAN,-b,-a,D,p0)
    ic=v_hat(YAN,U-D)+D/abs((irot(Point(t)).x))   # iç köşe v
    s1=6.0; v1=-6.0
    kafe=unary_union([kutu(U-D,ic,U,v1),Polygon([uv(U,ic),uv(U-D,ic),S(0,s1).exterior.coords[3],S(0,s1).exterior.coords[0],K])])
    kafe=kafe.buffer(.01,join_style=2).buffer(-.01,join_style=2).intersection(Y3)
    dk=[('D1 köşe',kafe)]
    dk.append(('D2',kutu(U-D,v1,U,g0)))
    vn=v_hat(KUZ,U-D)-.05; w=(vn-g1)/3
    for i in range(3): dk.append((f'D{3+i}',kutu(U-D,g1+i*w,U,g1+(i+1)*w)))
    ws=7.55
    for i in range(3): dk.append((f'D{6+i}',S(s1+.03+i*ws,s1+.03+(i+1)*ws).difference(kafe)))
    return dict(ad='Vaziyet 1',mod='8',T=T,X=U,v0=v0,dk=dk,gecit=kutu(U-D,g0,U,g1),D=D,avlu=None)

def vaziyet2():
    X=U-15.5; v0=-19.9; T=kutu(X-DER,v0,X,v0+L); D=10.0
    c=v0+L/2; g0,g1=c-1.8,c+1.8
    kose=rot(Point(U,v_hat(YAN,U))); K=(kose.x,kose.y)
    S=lambda a,b:serit(YAN,-b,-a,D,K)
    ty=irot(Point(YAN[1])); vs=v_hat(YAN,X)+D/abs(ty.x)
    tk=irot(Point(KUZ[1])); vn=v_hat(KUZ,X)-D/abs(tk.x)
    dk=[('D1',kutu(X-D,vs,X,g0))]
    w=(vn-g1)/2
    for i in range(2): dk.append((f'D{2+i}',kutu(X-D,g1+i*w,X,g1+(i+1)*w)))
    # kuzey kol: KUZ boyunca; iç köşeden caddeye
    ick=uv(X,vn); q=KUZ[0]; t,n=KUZ[1],KUZ[2]
    s_ic=(ick[0]-q[0])*t[0]+(ick[1]-q[1])*t[1]   # t batıya
    p0=(q[0]+t[0]*s_ic,q[1]+t[1]*s_ic)
    wk=8.5
    for i in range(2): dk.append((f'D{4+i}',serit(KUZ,-(i+1)*wk,-i*wk,D,p0)))
    ws=7.45
    for i in range(3): dk.append((f'D{6+i}',S(i*ws,(i+1)*ws)))
    # güney kolun iç köşede tabana binen parçaları
    alt=unary_union([g for a,g in dk if a in('D6','D7','D8')])
    dk=[(a,(g.difference(alt) if a=='D1' else g)) for a,g in dk]
    ust=unary_union([g for a,g in dk if a in('D4','D5')])
    dk=[(a,(g.difference(ust) if a=='D3' else g)) for a,g in dk]
    cad=irot(Y3); 
    av=kutu(X,-40,U,40).intersection(Y3)
    hepsi=unary_union([g for _,g in dk])
    av=av.difference(hepsi.buffer(.02,join_style=2))
    av=max(av.geoms,key=lambda g:g.area) if av.geom_type!='Polygon' else av
    return dict(ad='Vaziyet 2',mod='10',T=T,X=X,v0=v0,dk=dk,gecit=kutu(X-D,g0,X,g1),D=D,avlu=av)

def zemin(z):
    """Zemin kat kütlesi: dükkanlar + blok altındaki ortak alanlar"""
    X,v0=z['X'],z['v0']; dk=unary_union([g for _,g in z['dk']]+[z['gecit']])
    # güney merdiven + asansör-kuzey merdiven arası (yönetim odası dahil) + arkalarında 1.6 m hol
    arka=unary_union([kutu(X-DER,v0+MERD[0][0],X-z['D'],v0+MERD[0][1]),kutu(X-DER,v0+ASNS[0],X-z['D'],v0+MERD[1][1])]).difference(dk)
    return unary_union([dk,arka]).buffer(.05,join_style=2).buffer(-.05,join_style=2),arka

# --- rampa ve bodrum
def rampa():
    a,b=Q[6],Q[8]; l=math.dist(a,b); t=((b[0]-a[0])/l,(b[1]-a[1])/l); n=(-t[1],t[0])
    f=lambda s,k:(a[0]+t[0]*s+n[0]*k,a[1]+t[1]*s+n[1]*k)
    P=lambda s0,s1,k0=3.2,k1=9.2:Polygon([f(s0,k0),f(s1,k0),f(s1,k1),f(s0,k1)])
    return P(-1,5),P(5,29.0),P(29.0,35),f   # sahanlık, eğimli, iniş
RS,RE,RI,RF=rampa()
BKOT=-3.80
RAMPA_EGIM=abs(BKOT)/24.0

def _bodrum_siniri():
    p=PARSEL
    for i,t in TUR.items():
        d={'cad':3.0,'yan':3.0,'arka':0.0,'kom':1.0}[t]
        if d: p=p.difference(LineString([Q[i],Q[(i+1)%13]]).buffer(d,quad_segs=16))
    # kuzeybatı kolu: yalnız rampa gövdesi yola uzanır
    f=RF; kol=Polygon([f(-3,-3),f(13,-3),f(13,30),f(-3,30)])
    p=p.difference(kol)
    return max(p.geoms,key=lambda g:g.area) if p.geom_type!='Polygon' else p
BOD=_bodrum_siniri()
YOLLAR=[(-.5,5.2),(15.9,21.5),(31.5,37.2)]
SIRA=[(-5.5,-.5,1),(5.2,10.2,-1),(10.9,15.9,1),(21.5,26.5,-1),(26.5,31.5,1),(37.2,42.2,-1),(42.2,47.2,0)]
def bodrum(z):
    X,v0=z['X'],z['v0']; o=U-X          # çekirdek gözleri, batıdaki sürüş yoluna açılır
    a0=(10.9,15.9) if z['mod']=='8' else (26.5,31.5)
    cek=[kutu(U-a0[1],v0+a,U-a0[0],v0+b) for a,b in MERD+[ASNS]]
    c0,c1=(v0+MERD[0][1]+.35,v0+ASNS[0]-.35)
    ram=unary_union([RS,RE]); Bi=BOD.buffer(-.35,join_style=2)
    yol=unary_union([kutu(U-b,-60,U-a,60) for a,b in YOLLAR]+[kutu(U-37.2,c0,U+.5,c1),RI]).intersection(Bi).difference(ram.buffer(.2,join_style=2))
    if yol.geom_type!='Polygon': yol=max(yol.geoms,key=lambda g:g.area)
    return dict(B=BOD,cek=cek,yol=yol,ram=ram,c=(c0,c1))

def otopark(z,bd,oda):
    """Sıra sıra park yeri (2.50 x 5.00); kolon payı her 3 araçta 0.60 m"""
    Bi=bd['B'].buffer(-.35,join_style=2)
    eng=unary_union([g.buffer(.12,join_style=2) for g in bd['cek']]+[bd['ram'].buffer(.3,join_style=2),bd['yol'].buffer(-.02)]+[g.buffer(.2,join_style=2) for _,g in oda])
    out=[]
    for a,b,yn in SIRA:
        if yn==0: continue
        best=[]
        for of in [i*.3 for i in range(27)]:
            v=-45+of; k=0; cur=[]
            while v<45:
                g=kutu(U-b+.02,v+.01,U-a-.02,v+2.49)
                if Bi.contains(g) and not eng.intersects(g):
                    m=(U-b-.9) if yn==1 else (U-a+.9)
                    if bd['yol'].contains(kutu(m-.3,v+.3,m+.3,v+2.2)): cur.append(g)
                k+=1; v+=2.5+(.6 if k%3==0 else 0)
            if len(cur)>len(best): best=cur
        out+=best
    return out

def ozet(z):
    ds=daireler(z['mod']); ka=sum(alan(d) for d in ds); da=sum(g.area for _,g in z['dk'])
    n1=sum(TIP[d[0]][1]==1 for d in ds); n2=len(ds)-n1
    top=da+ka*NK
    return dict(kat=ka,dukkan=da,top=top,n=len(ds)*NK,n1=n1*NK,n2=n2*NK,kalan=EMSAL-top)

def kontrol(z):
    r=[]; Z,arka=zemin(z)
    r.append(('Zemin kat 3 m / 5 m / 10 m hatları içinde',Z.difference(Y3).area<.05))
    ok=all(z['T'].difference(yaklasma(3+.5*max(0,k-4))).area<.05 for k in range(2,KAT+1))
    r.append(('Konut bloğu kat başına +0,50 m artışlı hat içinde',ok))
    r.append(('Emsal ≤ %.2f'%EMSAL,ozet(z)['top']<=EMSAL))
    G=[g for _,g in z['dk']]
    r.append(('Dükkanlar çakışmıyor',all(G[i].intersection(G[j]).area<.05 for i in range(len(G)) for j in range(i))))
    r.append(('Çekirdek ile dükkan çakışmıyor',all(kutu(z['X']-DER,z['v0']+a,z['X']-z['D'],z['v0']+b).intersection(g).area<.05 for a,b in MERD+[ASNS] for g in G)))
    return r
def oran(g):
    c=list(g.minimum_rotated_rectangle.exterior.coords); a,b=math.dist(c[0],c[1]),math.dist(c[1],c[2]); return min(a,b),max(a,b)

# --- bodrum odaları ve otopark ihtiyacı
def ihtiyac(z):
    ds=daireler(z['mod']); k80=sum(d[0]=='B' for d in ds)*NK; az=len(ds)*NK-k80
    kon=math.ceil(az/3)+math.ceil(k80/2); da=sum(g.area for _,g in z['dk']); dk=math.ceil(da/50)
    o=ozet(z); kisi=o['n1']*2+o['n2']*3; tk=math.ceil(da/20)
    return dict(konut=kon,dukkan=dk,top=kon+dk,kisi=kisi,tkisi=tk,siginak=kisi+tk,engelli=max(1,math.ceil((kon+dk)/30)),ev=max(1,math.ceil((kon+dk)*.05)))
def odalar(z,bd):
    Bi=BOD.buffer(-.35,join_style=2); g0=ihtiyac(z)['siginak']*1.04
    def kis(ust,u0,u1):
        g=kutu(u0,-45,u1,ust).intersection(Bi).difference(unary_union([c.buffer(.3,join_style=2) for c in bd['cek']]))
        return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
    if z['mod']=='8':
        v=-30
        while kis(v,U-31.3,U-21.7).area<g0: v+=.1
        sg=kis(v,U-31.3,U-21.7)
    else:
        a=U-15
        while kis(bd['c'][0]-.4,U-26.3,a).area<g0: a+=.1
        sg=kis(bd['c'][0]-.4,U-26.3,a)
    tek=kutu(U-50,3.2,U-37.4,40).intersection(Bi).difference(bd['ram'].buffer(.5,join_style=2)).difference(bd['yol'])
    tek=max(tek.geoms,key=lambda q:q.area) if tek.geom_type!='Polygon' else tek
    return [('Sığınak',sg),('Su deposu + hidrofor\n+ mekanik',tek)]
def bodrum_tam(z):
    bd=bodrum(z); od=odalar(z,bd)
    y=bd['yol'].difference(unary_union([g.buffer(.2,join_style=2) for _,g in od]))
    bd['yol']=max(y.geoms,key=lambda g:g.area) if y.geom_type!='Polygon' else y
    bd['oda']=od; P=otopark(z,bd,od)
    b=[irot(g).bounds for g in P]; m=irot(bd['cek'][-1]).centroid; best=None
    for i in range(len(P)-2):
        if abs(b[i][0]-b[i+2][0])<.05 and abs(b[i+2][3]-b[i][1]-7.48)<.05:
            d=math.hypot((b[i][0]+b[i][2])/2-m.x,(b[i][1]+b[i+2][3])/2-m.y)
            if best is None or d<best[0]: best=(d,i)
    i=best[1]; u0,v0_,u1=b[i][0],b[i][1],b[i][2]
    bd['engelli']=[kutu(u0,v0_,u1,v0_+3.5),kutu(u0,v0_+3.52,u1,v0_+7.02)]
    bd['park']=P[:i]+bd['engelli']+P[i+3:]; return bd

V1=vaziyet1(); V2=vaziyet2()
if __name__=='__main__':
    print('EMSAL',EMSAL,'rampa eğim',RAMPA_EGIM,'blok',DER,L,DER*L)
    for z in (V1,V2):
        print('=====',z['ad'],{k:round(v,1) for k,v in ozet(z).items()})
        for a,g in z['dk']: print('  ',a,g.geom_type,round(g.area,1),'%.1fx%.1f'%oran(g))
        for a in kontrol(z): print('  ',a)
        Z,ar=zemin(z); print('  zemin',round(Z.area,1),'ortak',round(ar.area,1),'TAKS',round(unary_union([Z,z['T']]).area/TAPU,3))
        if z['avlu'] is not None: print('  avlu',round(z['avlu'].area,1))
        for f in (3,): 
            print('  blok-komşu mesafe',round(min(z['T'].distance(LineString([Q[i],Q[(i+1)%13]])) for i,t in TUR.items() if t=='kom'),2))
        bd=bodrum_tam(z); print('  park',len(bd['park']),'bodrum',round(bd['B'].area),[(a,round(g.area)) for a,g in bd['oda']],ihtiyac(z))
