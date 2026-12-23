"""İki vaziyetin parametrik tasarımı ve otomatik kontrolleri."""
import math
from geometri import *

L = 36.0                  # blok boyu
DD, KOR, DB = 7.9, 1.5, 6.2   # doğu bandı, koridor, batı bandı
DER = DD + KOR + DB       # 15.6
MER, ASN = 2.7, 4.2       # merdiven gözü, asansör gözü
BF = (L - 2*MER - ASN) / 4    # batı 1+1 cephesi = 6.6
HZ, HN = 4.5, 3.0         # zemin / normal kat yüksekliği
BINA_H = HZ + NK*HN       # 28.50

# --- daire tipleri (genişlik, derinlik, ad, oda)
DOGU = {'8': [('A',8.4),('B',9.6),('B',9.6),('A',8.4)], '10': [('C',6.0)]*6}
TIP = {'A':('2+1 köşe',2),'B':('2+1 ara',2),'C':('1+1 ön',1),'D':('1+1 arka',1)}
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

ARKA = irot(Y55).bounds[0]+.02      # arka komşudan 5.50 m
D = 9.8                            # dükkan derinliği
GUN = max(v_hat(YAN,-20.3),v_hat(YAN,12.0)) # yan yol çekme hattı (yaklaşık yatay)
def _blok():
    X=ARKA+DER
    ust=min(p[1] for p in _ust(X)); v0=ust-L
    return X,v0,kutu(X-DER,v0,X,v0+L)
def _ust(X):
    """blok kuzey ucunun Y55 içinde kalabileceği en yüksek v"""
    v=30.0
    while not Y55.buffer(.01).contains(kutu(X-DER,v-1,X,v)): v-=.05
    return [(X,v)]
def _guney(u0,bol,top):
    """yan yol kolu: u0'dan caddeye, bol = ara duvar u'ları; son birim cadde çizgisini izler"""
    k=[u0]+bol+[60]
    return [kutu(k[i],-60,k[i+1],top).intersection(Y3) for i in range(len(k)-1)]
def _coz(hedef,f,a,b):
    for _ in range(50):
        m=(a+b)/2
        if f(m)>hedef: a=m
        else: b=m
    return (a+b)/2
HEDEF_DK=EMSAL-3.0-448.08*NK        # dükkana kalan emsal, 3 m² pay
def vaziyet1():
    X,v0,T=_blok(); c=v0+L/2; g0,g1=c-1.8,c+1.8; top=GUN+D
    w=(g0-top)/2
    dk=[(None,kutu(X-D,top+i*w,X,top+(i+1)*w)) for i in range(2)]+[(None,kutu(X-D,g1+i*w,X,g1+(i+1)*w)) for i in range(2)]
    on=sum(g.area for _,g in dk)
    u0=_coz(HEDEF_DK-on,lambda u:_guney(u,[],top)[0].area,-20.2,5)
    s=(8.6-u0)/3
    kol=_guney(u0,[u0+s,u0+2*s,8.6],top)
    # adlar: caddeden başlayıp köşeden bloğa dolanır
    L_=[kol[3],kol[2],kol[1],kol[0]]+[g for _,g in dk]
    dk=[(f'D{i+1}',g) for i,g in enumerate(L_)]
    return dict(ad='Vaziyet 1',mod='8',T=T,X=X,v0=v0,dk=dk,gecit=kutu(X-D,g0,X,g1),D=D,avlu=None,on=['D5','D6','D7','D8'],kol=['D1','D2','D3','D4'])

def vaziyet2():
    X,v0,T=_blok(); c=v0+L/2; g0,g1=c-1.8,c+1.8; top=GUN+D
    w=(g0-top)/2
    tk=irot(Point(KUZ[1])); vn=v_hat(KUZ,X)-10.0/abs(tk.x)
    taban=[kutu(X-D,top+i*w,X,top+(i+1)*w) for i in range(2)]+[kutu(X-D,g1,X,vn)]
    ick=uv(X,vn); q=KUZ[0]; t,n=KUZ[1],KUZ[2]
    s_ic=(ick[0]-q[0])*t[0]+(ick[1]-q[1])*t[1]; p0=(q[0]+t[0]*s_ic,q[1]+t[1]*s_ic)
    wk=8.4; kuz=[serit(KUZ,-(i+1)*wk,-i*wk,10.0,p0) for i in range(2)]
    on=sum(g.area for g in taban+kuz)
    u0=_coz(HEDEF_DK-on,lambda u:_guney(u,[],top)[0].area,-20.2,10)
    s=(9.0-u0)/2
    gun=_guney(u0,[u0+s,9.0],top)
    dk=[(f'D{i+1}',g) for i,g in enumerate([gun[2],gun[1],gun[0]]+taban+kuz)]
    av=kutu(X,-60,60,60).intersection(Y3).difference(unary_union([g for _,g in dk]).buffer(.02,join_style=2))
    # avlu ağzı: iki kolun cadde uçlarını birleştiren çizgi
    ga=max(gun[2].exterior.coords,key=lambda p:_uv(p)[0]+_uv(p)[1]*.01); kb=min(kuz[1].exterior.coords,key=lambda p:_uv(p)[1]-_uv(p)[0]*.5)
    A,B=_uv(ga),_uv(kb); kes=rot(Polygon([(X-1,A[1]-.01),A,B,(X-1,B[1]+8)]))
    av=av.intersection(kes); av=max(av.geoms,key=lambda g:g.area) if av.geom_type!='Polygon' else av
    return dict(ad='Vaziyet 2',mod='10',T=T,X=X,v0=v0,dk=dk,gecit=kutu(X-D,g0,X,g1),D=D,avlu=av,on=['D4','D5','D6'],kol=['D1','D2','D3'],kuzey=['D7','D8'])

def zemin(z):
    """Zemin kat kütlesi: dükkanlar + blok altındaki ortak alanlar"""
    X,v0=z['X'],z['v0']; dk=unary_union([g for _,g in z['dk']]+[z['gecit']])
    # güney merdiven + asansör-kuzey merdiven arası (yönetim odası dahil) + arkalarında 1.6 m hol
    arka=unary_union([kutu(X-DER,v0+MERD[0][0],X-z['D'],v0+MERD[0][1]),kutu(X-DER,v0+ASNS[0],X-z['D'],v0+MERD[1][1])]).difference(dk)
    return unary_union([dk,arka]).buffer(.05,join_style=2).buffer(-.05,join_style=2),arka

# --- rampa ve bodrum
BKOT=-3.80; RU=(ARKA+6.2,ARKA+12.0)     # rampa, bodrumdaki 1. sürüş yolunun doğrultusunda
def _yol_v(u):  # arka yol kenarının v'si
    a,b=_uv(Q[5]),_uv(Q[6]); return a[1]+(u-a[0])*(b[1]-a[1])/(b[0]-a[0])
RV0=_yol_v(RU[0])-3.0; RAMPA_EGIM=.17; RV1=RV0-abs(BKOT)/RAMPA_EGIM
RS=kutu(RU[0],RV0,RU[1],60).intersection(PARSEL); RE=kutu(RU[0],RV1,RU[1],RV0); RI=kutu(RU[0],RV1-6,RU[1],RV1)
def rampa_kot(v): return -max(0,min(abs(BKOT),(RV0-v)*RAMPA_EGIM))
def _bodrum_siniri():
    p=PARSEL
    for i,t in TUR.items():
        d={'cad':3.0,'yan':3.0,'arka':0.0,'kom':1.0}[t]
        if d: p=p.difference(LineString([Q[i],Q[(i+1)%13]]).buffer(d,quad_segs=16))
    p=p.difference(kutu(-60,25.5,-2.5,60))
    return max(p.geoms,key=lambda g:g.area) if p.geom_type!='Polygon' else p
BOD=_bodrum_siniri()
_a=ARKA+1.0                             # çekirdek bandı başlangıcı
YOLLAR=[(_a+5.2,_a+10.9),(_a+21.3,_a+27.0),(_a+37.4,_a+43.1)]
SIRA=[(_a,_a+5,1),(_a+11.1,_a+16.1,-1),(_a+16.1,_a+21.1,1),(_a+27.2,_a+32.2,-1),(_a+32.2,_a+37.2,1),(_a+43.3,_a+48.3,-1)]
def bodrum(z,cv):
    X,v0=z['X'],z['v0']
    cek=[kutu(_a,v0+a,_a+5,v0+b) for a,b in MERD+[ASNS]]
    ram=unary_union([RS,RE]); Bi=BOD.buffer(-.35,join_style=2)
    yol=unary_union([kutu(a,-60,b,60) for a,b in YOLLAR]+[kutu(YOLLAR[0][0],cv,YOLLAR[2][1],cv+5.8)]).intersection(Bi).difference(ram.buffer(.05,join_style=2))
    if yol.geom_type!='Polygon': yol=max(yol.geoms,key=lambda g:g.area)
    return dict(B=BOD,cek=cek,yol=yol,ram=ram,c=(cv,cv+5.8))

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
    ds=daireler(z['mod']); ka=sum(alan(d) for d in ds); da=sum(g.area for _,g in z['dk'])
    n1=sum(TIP[d[0]][1]==1 for d in ds); n2=len(ds)-n1
    top=da+ka*NK
    return dict(kat=ka,dukkan=da,top=top,n=len(ds)*NK,n1=n1*NK,n2=n2*NK,kalan=EMSAL-top)

def kontrol(z):
    r=[]; Z,arka=zemin(z)
    r.append(('Zemin kat 3 m / 5 m / 10 m hatları içinde',Z.difference(Y3).area<.05))
    ok=all(z['T'].difference(yaklasma(3+.5*max(0,k-4))).area<.05 for k in range(2,KAT+1))
    r.append(('Konut bloğu kat başına +0,50 m artışlı hat içinde',ok))
    r.append(('Zemin kütlesi parçaların toplamına eşit',abs(Z.area-sum(g.area for _,g in z['dk'])-z['gecit'].area-arka.area)<1))
    r.append(('Dükkan derinliği ≤ 1,5 × cephe',all(oran(g)[1]/oran(g)[0]<=1.5 for _,g in z['dk'])))
    r.append(('Emsal ≤ %.2f'%EMSAL,ozet(z)['top']<=EMSAL))
    G=[g for _,g in z['dk']]
    r.append(('Dükkanlar çakışmıyor',all(G[i].intersection(G[j]).area<.05 for i in range(len(G)) for j in range(i))))
    r.append(('Çekirdek ile dükkan çakışmıyor',all(kutu(z['X']-DER,z['v0']+a,z['X']-z['D'],z['v0']+b).intersection(g).area<.05 for a,b in MERD+[ASNS] for g in G)))
    return r
def acik_oto(z):
    """Vaziyet 1: kuzey sınırına paralel açık müşteri otoparkı (gerçek koordinat)"""
    q,t_,n=KUZ[0],KUZ[1],KUZ[2]; q=(q[0]-n[0]*3,q[1]-n[1]*3)   # parsel kenarı
    f=lambda s,k:(q[0]+t_[0]*s+n[0]*k,q[1]+t_[1]*s+n[1]*k); K=lambda a,b,c,d:Polygon([f(a,c),f(b,c),f(b,d),f(a,d)])
    yas=PARSEL.buffer(-1.2).difference(LineString([Q[i%13] for i in range(11,16)]).buffer(10)); en=z['T'].buffer(3.5)
    yer=[]
    for a,b in ((1.5,6.5),(12.5,17.5)):
        s=0
        while s<50:
            g=K(s+.01,s+2.49,a,b)
            if yas.contains(g) and not en.intersects(g): yer.append(g); s+=2.5
            else: s+=.25
    yol=K(-25,60,6.5,12.5).intersection(PARSEL).difference(z['T'].buffer(3.0))
    yol=max(yol.geoms,key=lambda g:g.area) if yol.geom_type!='Polygon' else yol
    return yer,yol
def oran(g):
    c=list(g.minimum_rotated_rectangle.exterior.coords); a,b=math.dist(c[0],c[1]),math.dist(c[1],c[2]); return min(a,b),max(a,b)

# --- bodrum odaları ve otopark ihtiyacı
def ihtiyac(z):
    ds=daireler(z['mod']); k80=sum(d[0]=='B' for d in ds)*NK; az=len(ds)*NK-k80
    kon=math.ceil(az/3)+math.ceil(k80/2); da=sum(g.area for _,g in z['dk']); dk=math.ceil(da/50)
    o=ozet(z); kisi=o['n1']*2+o['n2']*3; tk=math.ceil(da/20)
    return dict(konut=kon,dukkan=dk,top=kon+dk,kisi=kisi,tkisi=tk,siginak=kisi+tk,engelli=max(1,math.ceil((kon+dk)/30)),ev=max(1,math.ceil((kon+dk)*.05)))
def odalar(z,bd):
    """arka komşu tarafındaki 5 m'lik şerit: iki bölmeli sığınak; kuzey ucunda teknik oda"""
    Bi=BOD.buffer(-.35,join_style=2); g0=ihtiyac(z)['siginak']*1.03
    ser=lambda a,b:kutu(-60,a,_a-.25,b).intersection(Bi)
    alt=irot(Bi).bounds[1]; ust=alt+10
    while ser(alt,ust).area<g0+1.5: ust+=.1
    o=(alt+ust)/2
    tek=kutu(-60,z['v0']+MERD[1][1]+.5,RU[0]-.5,60).intersection(Bi).difference(kutu(-60,-60,_a-.25,ust+.3)).difference(bd['ram'].buffer(.4,join_style=2))
    tek=max(tek.geoms,key=lambda q:q.area) if tek.geom_type!='Polygon' else tek
    return [('Sığınak 1',ser(alt,o-.15)),('Sığınak 2',ser(o+.15,ust)),('Su deposu + hidrofor\n+ mekanik',tek)]
def _tam(z,cv):
    bd=bodrum(z,cv); od=odalar(z,bd); bd['oda']=od; P=otopark(z,bd,od); bd['ham']=P; return bd
_BEL={}
def bodrum_tam(z):
    # çapraz yolun yeri: en çok araç alan konum (blok aynıysa sonuç da aynı)
    k=(round(z['X'],3),round(z['v0'],3),ihtiyac(z)['siginak'])
    if k not in _BEL: _BEL[k]=max((-21.25+i*1.5 for i in range(22)),key=lambda c:len(_tam(z,c)['ham']))
    bd=_tam(z,_BEL[k]); P=bd['ham']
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
        if True:
            print('  blok-komşu mesafe',round(min(z['T'].distance(LineString([Q[i],Q[(i+1)%13]])) for i,t in TUR.items() if t=='kom'),2))
        bd=bodrum_tam(z); print('  çapraz',bd['c'],'rampa bitiş',round(RV1,1),'blok ucunda rampa kotu',round(rampa_kot(z['v0']+L),2)); print('  park',len(bd['park']),'bodrum',round(bd['B'].area),[(a,round(g.area)) for a,g in bd['oda']],ihtiyac(z))
