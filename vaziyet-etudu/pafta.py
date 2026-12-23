"""A3 pafta seti (PDF). Çalıştır: python3 pafta.py"""
import io, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
from cizim import *
from cizim import _a
ONB=os.environ.get('KARO_ONBELLEK','.onbellek'); os.makedirs(ONB,exist_ok=True)
KN={'cad':'Odunluk Caddesi','yan':'Yan yol','arka':'Arka yol','kom':'Komşu'}

def yon_serit(i,j,d0,d1,uz=60):
    a,b=Q[i],Q[j]; l=math.dist(a,b); t=((b[0]-a[0])/l,(b[1]-a[1])/l); n=(t[1],-t[0])
    f=lambda s,k:(a[0]+t[0]*s+n[0]*k,a[1]+t[1]*s+n[1]*k)
    return Polygon([f(-uz,d0),f(l+uz,d0),f(l+uz,d1),f(-uz,d1)])
YC=yon_serit(11,2,4,20); YCK=yon_serit(11,2,-1.5,4); YS=yon_serit(8,11,1.2,7.5,30); YN=yon_serit(5,6,1.5,10)
def saha(ax,yazi=True,sade=False):
    x0,x1=ax.get_xlim();y0,y1=ax.get_ylim(); W=box(x0,y0,x1,y1); dog=yon_serit(11,2,20,120)
    cokgen(ax,W,0,fc='#f4f3ee',ec='none'); cokgen(ax,dog.intersection(W),0.1,fc='#e3ecd8',ec='none')
    if sade: cokgen(ax,yon_serit(11,2,4,20,200).intersection(W),.3,fc=C['yol'],ec='none'); return W
    kes=yon_serit(11,2,-200,4)
    cokgen(ax,yon_serit(8,11,0,8.5,30).intersection(kes).intersection(W),.2,fc=C['kal'],ec='none'); cokgen(ax,yon_serit(5,6,0,11.5).intersection(kes).intersection(W),.2,fc=C['kal'],ec='none')
    cokgen(ax,YCK.intersection(W),.2,fc=C['kal'],ec='none')
    for g in (YS.intersection(yon_serit(11,2,-200,5)),YN.intersection(kes),YC): cokgen(ax,g.intersection(W),.3,fc=C['yol'],ec='#c4c8cc',lw=.4)
    if yazi:
        a=THC+90
        for v in (-22,14): yaz(ax,*uvc(47,v),'ODUNLUK CADDESİ',8,rotation=a,color=GRI,weight='medium')
        e=lambda i,j,k,s:(lambda p,q:(p[0]+(q[0]-p[0])*s+(q[1]-p[1])/math.dist(p,q)*k,p[1]+(q[1]-p[1])*s-(q[0]-p[0])/math.dist(p,q)*k))(Q[i],Q[j])
        yaz(ax,*e(8,11,4.3,.42),'YAN YOL',7.5,rotation=math.degrees(math.atan2(Q[11][1]-Q[8][1],Q[11][0]-Q[8][0])),color=GRI,weight='medium')
        yaz(ax,*e(5,6,5.7,.5),'ARKA YOL',7,rotation=math.degrees(math.atan2(Q[5][1]-Q[6][1],Q[5][0]-Q[6][0])),color=GRI,weight='medium')
        for p,r in (((0,38),20),((-32,-14),-58)): yaz(ax,*p,'Komşu parsel',6.5,color='#a3a9ae',rotation=r)
    return W
def on_alan(z):
    """ön sert zemin, yeşil adalar, açık müşteri otoparkı"""
    Z=unary_union([zemin(z)[0],z['T']]); yk_=LineString([Q[8],Q[9],Q[10],Q[11]]).buffer(5.6)
    yer,yol=acik_oto(z); oto=unary_union(yer+[yol]); on=unary_union([kutu(X,-60,60,60),yk(L-6,0,L,DD+KOR)]).intersection(PARSEL)
    yu=[V0+(g0+g1)/2-1.7,V0+(g0+g1)/2+1.7]            # konut girişinden caddeye yaya yolu
    cim=kutu(X+PD[1]+2.8,-60,60,60).intersection(PARSEL).difference(oto.buffer(1.3,join_style=2)).difference(kutu(X,yu[0],60,yu[1])).difference(CADDE.buffer(3.6)).difference(yk_.buffer(-1.6))
    ys=[g.buffer(-.8).buffer(.8) for g in (cim.geoms if hasattr(cim,'geoms') else [cim]) if g.area>14 and irot(g).centroid.y<irot(yol).centroid.y]
    return unary_union([on,PARSEL.intersection(yk_).intersection(kutu(ARKA,-60,60,60))]).difference(zemin(z)[0]),[g for g in ys if g.area>12],yer,yol
def pergola(ax,g,zz,dolu=True):
    a,b,c,d=irot(g).bounds; cokgen(ax,g,zz,fc='#f0e2c4',ec='#9a7a45',lw=.8,alpha=.95 if dolu else .5)
    n=round((d-b)/.55)
    for i in range(n+1): v=b+(d-b)*i/n; ax.plot(*zip(uv(a,v),uv(c,v)),c='#b08d54',lw=.45,zorder=zz+.01)
    for u in (a+.12,c-.12): ax.plot(*zip(uv(u,b),uv(u,d)),c='#7f6335',lw=.9,zorder=zz+.02)
    for u in (a+.12,c-.12):
        for v in (b+.12,(b+d)/2,d-.12): cokgen(ax,kutu(u-.12,v-.12,u+.12,v+.12),zz+.03,fc='#5d4824',ec='none')
def bahce(z,ax,detay=True):
    Z,_=zemin(z); ram=unary_union([RS,RE]); cokgen(ax,PARSEL,1,fc=C['yesil'],ec='none'); sert,ys,yer,oyol=on_alan(z); z['yer']=yer
    cokgen(ax,sert,1.1,fc=C['kal'],ec='#d8d2c4',lw=.3); cokgen(ax,oyol,1.45,fc='#dfe2e4',ec='none')
    for g in yer: cokgen(ax,g,1.46,fc='#fbfbfa',ec='#8a9299',lw=.45)
    for g in ys: cokgen(ax,g,1.5,fc=C['yesil'],ec='#b8c7a2',lw=.4)
    yol=kutu(ARKA-2.2,-60,ARKA-.6,60).intersection(PARSEL).difference(ram.buffer(.3))     # arka kaçış ve servis yolu
    cokgen(ax,yol,1.6,fc='#efe9dc',ec='#d8d2c4',lw=.3)
    g=max(ys,key=lambda q:q.area); from shapely.ops import polylabel
    m=polylabel(g,.2); rr=min(4.0,-1+LineString(g.exterior).distance(m)); oy=m.buffer(rr); cokgen(ax,oy,1.7,fc='#ecd9b0',ec='#cdb57f',lw=.4)
    if detay: yaz(ax,m.x,m.y,'Çocuk\noyun',6)
    cokgen(ax,RS,1.6,fc='#cfd3d6',ec=INK,lw=.4); cokgen(ax,RE.difference(z['T']),1.6,fc=C['ram'],ec=INK,lw=.6)
    for q in z['per']: pergola(ax,q,5)
    A=[]; el=lambda q,r:all(math.dist(q,w)>r for w in A)
    uyg=PARSEL.buffer(-1.6).difference(unary_union([Z.buffer(2.6),z['T'].buffer(2.6),ram.buffer(1.8),yol.buffer(1.4),sert.buffer(.8)]))
    uy2=unary_union([g.buffer(-1.0) for g in ys]).difference(oy.buffer(1.5))
    for i in range(-14,15):
        for j in range(-14,15):
            q=uv(i*4.2+(j%2)*2.1,j*3.9)
            if uyg.contains(Point(q)) and el(q,3.7): A.append(q)
    for k in range(5):
        a_=math.radians(TH+20+k*72); q=(m.x+math.cos(a_)*(rr+2.6),m.y+math.sin(a_)*(rr+2.6))
        if uy2.contains(Point(q)): A.append(q)
    for v in range(-12,38,6):
        q=uvc(32.2,v)
        if PARSEL.buffer(-1.7).contains(Point(q)) and el(q,3.7) and oyol.buffer(1.6).disjoint(Point(q)): A.append(q)
    z['agac']=A
    for q in A: agac(ax,*q,r=1.7)
    return Z

# ------------------------------------------------------------------ 02 parsel
def uydu(x0,y0,x1,y1,px):
    zz=19; from geometri import _t
    H=int(px*(y1-y0)/(x1-x0)); X,Y=np.meshgrid(np.linspace(x0,x1,px),np.linspace(y1,y0,H))
    lo,la=_t.transform(X+OFS[0],Y+OFS[1],direction='INVERSE'); n=2**zz*256
    gx=(lo+180)/360*n; gy=(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*n
    a0,b0,a1,b1=int(gx.min()//256),int(gy.min()//256),int(gx.max()//256),int(gy.max()//256)
    M=Image.new('RGB',((a1-a0+1)*256,(b1-b0+1)*256))
    def al(t):
        i,j=t; f=f'{ONB}/{zz}_{i}_{j}.jpg'
        if not os.path.exists(f):
            open(f,'wb').write(urllib.request.urlopen(f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{zz}/{j}/{i}',timeout=25).read())
        return i,j,Image.open(f).convert('RGB')
    with ThreadPoolExecutor(8) as ex:
        for i,j,im in ex.map(al,[(i,j) for i in range(a0,a1+1) for j in range(b0,b1+1)]): M.paste(im,((i-a0)*256,(j-b0)*256))
    A=np.asarray(M); return A[np.clip(gy-b0*256,0,A.shape[0]-1).astype(int),np.clip(gx-a0*256,0,A.shape[1]-1).astype(int)]
def p_parsel():
    s=Pafta(2,'Parsel analizi','Yollar, çekme mesafeleri ve\nyapılaşabilir alan',300)
    ax=s.eks(9,9,312,279,300,3,2.6); x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim()
    try: ax.imshow(uydu(x0,y0,x1,y1,1900),extent=(x0,x1,y0,y1),zorder=0,alpha=.62); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
    except Exception as e: print('uydu yok',e); saha(ax)
    cokgen(ax,PARSEL,1,fc=(1,1,1,.45),ec=C['par'],lw=1.8); cokgen(ax,Y3,2,fc=(.56,.66,.77,.40),ec=C['cek'],lw=1.2,ls='--'); cokgen(ax,Y55,3,fc=(.31,.44,.57,.28),ec=C['kon2'],lw=1,ls=':')
    # kenar ölçüleri: birleşik kenarlar
    for a,b,t in ((2,5,None),(0,2,None),):pass
    ken=[(11,2,'cad'),(2,4,'kom'),(4,5,'kom'),(5,6,'arka'),(6,8,'kom'),(8,11,'yan')]
    for a,b,t in ken:
        l=sum(math.dist(Q[i%13],Q[(i+1)%13]) for i in range(a,b if b>a else b+13)); olcu(ax,Q[a],Q[b],-3.2 if t!='cad' else -2.6,f'{KN[t]}  {tr(l,1)} m',7.5,C['par'])
    for p,t in ((uvc(29.3,-3),'10 m'),(uvc(29.3,20),'10 m')): yaz(ax,*p,t,8,weight='bold',color=C['cek'])
    m=lambda a,b,k,f=.5:(Q[a][0]+(Q[b][0]-Q[a][0])*f-(Q[b][1]-Q[a][1])/math.dist(Q[a],Q[b])*k,Q[a][1]+(Q[b][1]-Q[a][1])*f+(Q[b][0]-Q[a][0])/math.dist(Q[a],Q[b])*k)
    for a,b,k,t in ((8,10,2.5,'5 m'),(5,6,2.5,'5 m'),(6,8,1.5,'3 m'),(2,4,1.5,'3 m')): yaz(ax,*m(a,b,k),t,8,weight='bold',color=C['cek'])
    for i,p in enumerate(Q):
        if i in(0,1,3,9,10,12): continue
        ax.plot(*p,'o',ms=4,mfc='w',mec=C['par'],zorder=9)
    yaz(ax,-2,4,f'Yapılaşabilir alan\n{tr(Y3.area,0)} m²',12,weight='bold'); yaz(ax,-2,-3,f'9. katta (komşu 5,50 m): {tr(Y55.area,0)} m²',8)
    yaz(ax,*uvc(41.5,-4),'ODUNLUK CADDESİ',9,rotation=THC+90,weight='bold'); 
    yaz(ax,x1-1,y0+1,'Uydu: Esri World Imagery, Maxar',5.5,ha='right',va='bottom',bbox=dict(fc='w',ec='none',alpha=.7,pad=1))
    s.kuzey(30,265); s.olcekcubuk(20,16,300)
    s.baslik('Parsel'); 
    for a,b in (('Tapu alanı','3.372,09 m²'),('Emsal (KAKS)','1,25'),('Emsale esas inşaat alanı',tr(EMSAL)+' m²'),('Kat adedi','9 (zemin + 8)'),('Cadde cephesi',tr(sum(math.dist(Q[i%13],Q[(i+1)%13]) for i in range(11,15)),1)+' m')): s.satir(a,b)
    s.bosluk(); s.baslik('Çekme mesafeleri')
    s.satir('Ön, Odunluk Caddesi','10 m'); s.satir('Yan yol ve arka yol','5 m'); s.satir('Komşu, zemin–4. kat','3 m'); s.satir('Komşu, 9. kat (kat başı +0,50)','5,50 m')
    s.bosluk(); s.baslik('Okuma')
    s.notlar(['Parselin üç yola cephesi var: doğuda Odunluk Caddesi, güneydoğuda yan yol, kuzeybatıda kısa kenardan arka yol. Arka yol da "yan yol" sayılarak 5 m alındı.',
     'Caddenin karşısı park ve Nilüfer Çayı. Güneybatı sınırı ile yan yol birbirine dik; blok bu köşeye, arka sınıra dayalı ve paralel oturdu.',
     'Planlı Alanlar İmar Yönetmeliği md. 23: planda aksi yazmıyorsa 4 katın üzerindeki her kat için komşu mesafesi 0,50 m artar. 9 katta 3 m yerine 5,50 m gerekir. Çizimde sizin verdiğiniz 3 m alındı; imar durumundan teyit edilmeli.',
     'KML köşeleri yaklaşık 1 m hassasiyetle yuvarlanmış (KML alanı %s m²). Uygulama öncesi aplikasyon krokisi gerekir.'%tr(PARSEL.area,0)])
    return s.f

# ------------------------------------------------------------------ 03 vaziyet
BAL={'E':(4.0,6.2),'F':(.3,2.9)}; BDD=1.2
def aynali(d): return d[1]>L/2-.1 if d[0]=='E' else round((d[1]-WE)/WF)%2==1
def balkonlar(z):
    r=[]
    for d in daireler():
        a,b=BAL[d[0]]; w=d[2]-d[1]
        if aynali(d): a,b=w-b,w-a
        r.append((yk(d[1]+a,-BDD,d[1]+b,0),d,(b-a)*BDD))
    return r
def p_vaziyet():
    s=Pafta(3,'Vaziyet planı','Blok en arkada, dükkanlar altta,\nönlerinde pergolalı alan',300)
    ax=s.eks(9,9,312,279,300,3,1.5); saha(ax); Z=bahce(V,ax); T=V['T']
    cokgen(ax,PARSEL,7,fc='none',ec=C['par'],lw=1.6); cokgen(ax,Y3,7,fc='none',ec=C['cek'],lw=.8,ls='--')
    cokgen(ax,V['cop'],8,fc=C['ort'],ec=INK,lw=.5)
    cokgen(ax,T,9,fc=C['kon'],ec=INK,lw=1.3)
    for b,_,_ in balkonlar(V): cokgen(ax,b,8.9,fc='#dfe6ee',ec=INK,lw=.4)
    cokgen(ax,yk(.3,.3,L-.3,DD+KOR-.3),9.1,fc='none',ec=INK,lw=.3)
    for c in V['cek']: cokgen(ax,c,9.2,fc='#7893b0',ec=INK,lw=.4)
    for i,(a,b) in enumerate(AKS): yaz(ax,*uv(X-1.3,V0+(a+b)/2),f'D{i+1}',7.5,weight='bold',color='#7a3d1c',rotation=TH-90)
    f=lambda v,d:uv(X-d,V0+v)
    yaz(ax,*f(12,5.6),'Zemin + 8 · h = 28,50 m',9.5,weight='bold',rotation=TH-90); yaz(ax,*f(36,5.6),'8 daire / kat · hepsi öne bakıyor',8.5,rotation=TH-90)
    yaz(ax,*f((ASNS[0]+SAFT[1])/2,DD+KOR+1.3),'asansör',5.8,color='w',rotation=TH-90)
    for a,b in MERD: yaz(ax,*f((a+b)/2,DD+KOR+1.3),'merdiven',5.8,color='w',rotation=TH-90)
    yaz(ax,*f(8.9,-PD[1]-1.3),f"Pergola · 5 adet · {tr(sum(q.area for q in V['per']),0)} m²",7.5,weight='bold',rotation=TH-90,color='#6b5228')
    yaz(ax,*f((g0+g1)/2,-3.6),'◂ Konut girişi',6.2,rotation=TH,weight='medium')
    q=unary_union(V['yer']).centroid; yaz(ax,q.x,q.y,f"Açık müşteri otoparkı · {len(V['yer'])} araç",7,rotation=math.degrees(math.atan2(-KUZ[1][1],-KUZ[1][0])),weight='medium')
    r=RE.difference(T).centroid; yaz(ax,r.x,r.y,f'Rampa %{tr(RAMPA_EGIM*100,0)} ▸',7,rotation=TH-90,weight='medium'); g=RS.centroid; yaz(ax,g.x,g.y,'Araç\ngirişi',6,rotation=TH-90)
    olcu(ax,f(0,8.2),f(L,8.2),0,tr(L),7); olcu(ax,f(L-.9,DD+KOR),f(L-.9,0),0,tr(DD+KOR),6.5)
    from shapely.ops import nearest_points
    def mes(g,e):
        a,b=nearest_points(g,e); olcu(ax,(a.x,a.y),(b.x,b.y),0,tr(a.distance(b)),7.2,C['par'],22)
    kn=lambda i,j:LineString([Q[k%13] for k in range(i,j+1)])
    mes(V['cek'][0],kn(6,8)); mes(yk(17.5,DD,20,DD+KOR),kn(6,8)); mes(T,CADDE); mes(T,kn(8,11)); mes(T,kn(3,5))
    s.kuzey(30,265); s.olcekcubuk(20,16,300); o=ozet(V); ih=ihtiyac(V)
    s.baslik('Alan özeti'); s.satir('Dükkanlar (5 adet)',tr(o['dukkan'],1)+' m²',C['dk']); s.satir(f"Konut (8 × {tr(o['kat'],1)})",tr(o['kat']*NK,1)+' m²',C['kon'])
    s.satir('Toplam emsal',tr(o['top'],1)+' m²',kalin=True); s.satir('Hak edilen emsal',tr(EMSAL,1)+' m²'); s.satir('Kalan',tr(o['kalan'],1)+' m²')
    T_=unary_union([Z,T]).area; s.satir('Taban oturumu (TAKS)',f"{tr(T_,0)} m² · {tr(T_/TAPU)}"); s.satir('Pergola (emsal dışı)',tr(sum(q.area for q in V['per']),0)+' m²','#f0e2c4')
    s.bosluk(); s.baslik('Bağımsız bölümler'); s.satir('Daire',f"{o['n']} ({o['n1']} × 1+1, {o['n2']} × 2+1)"); s.satir('Dükkan','5'); s.satir('Bodrum otoparkı (gereken / çizilen)',f"{ih['top']} / {len(V['bd']['park'])}")
    s.bosluk(); s.baslik('Kurgu')
    s.notlar(['Blok çekmelerden sonra en arkaya dayandı. Arka komşuya 3 m\'de yalnız merdiven ve asansör kutuları var; koridor duvarı 5,70 m\'de.',
      'Arkada daire yok. Koridor, merdiven ve asansör arkada; 64 dairenin hepsi öne, cadde ve park yönüne bakıyor.',
      'Avlu kalktı. Altta yan yana beş dükkan, önlerinde 1,80 m saçak ve 5 m derinliğinde pergola var.',
      'Konut araçları arka yoldan bodruma iniyor, pergolalı alana araç girmiyor.'])
    return s.f

# ------------------------------------------------------------------ çekirdek çizimi  K(v0,d0,v1,d1)
def cekirdek(ax,K,zemin_kat=False,bod=False):
    a0,a1=DD+KOR,DER
    for a,b in MERD:
        cokgen(ax,K(a,a0,b,a1),10,fc='#4a5056',ec='none'); cokgen(ax,K(a+.15,a0+.15,a+1.55,a1-.2),10.1,fc='#e9eef3',ec='none'); cokgen(ax,K(a+1.7,a0+.15,b-.15,a1-.2),10.1,fc='#fff',ec='none')
        m=(a0+a1)/2
        for i in range(9): x=a+2.75+i*.28; cokgen(ax,K(x,a0+.15,x+.01,a1-.2),10.2,fc='none',ec='#8a9299',lw=.3)
        cokgen(ax,K(a+2.75,m-.05,a+2.75+8*.28,m+.05),10.3,fc='#4a5056',ec='none')
        cokgen(ax,K(a+1.5,a0+.9,a+1.75,a0+1.8),10.4,fc='#fff',ec=C['par'],lw=.5)
        cokgen(ax,K(a+.35,a0-.02,a+1.3,a0+.17),10.4,fc='#fff',ec=C['par'],lw=.5) if not zemin_kat else None
        if zemin_kat: cokgen(ax,K(a+.35,a1-.22,a+1.3,a1+.02),10.4,fc='#fff',ec=C['par'],lw=.6)
        elif not bod: cokgen(ax,K(a+3.4,a1-.22,a+4.9,a1+.0),10.4,fc='#fff',ec=C['cek'],lw=.6)
    a,b=ASNS; cokgen(ax,K(a,a0,SAFT[1],a1),10,fc='#4a5056',ec='none'); cokgen(ax,K(SAFT[0]+.05,a0+.15,SAFT[1]-.15,a1-.2),10.1,fc='#e2e7ec',ec='none')
    for i in (0,1):
        p=a+.15+i*1.9; q=K(p,a0+.15,p+1.75,a1-.2); cokgen(ax,q,10.1,fc='#fff',ec=INK,lw=.4); c=list(q.exterior.coords)
        ax.plot([c[0][0],c[2][0]],[c[0][1],c[2][1]],c=GRI,lw=.35,zorder=10.2); ax.plot([c[1][0],c[3][0]],[c[1][1],c[3][1]],c=GRI,lw=.35,zorder=10.2)
        cokgen(ax,K(p+.4,a0-.02,p+1.35,a0+.17),10.4,fc='#fff',ec=INK,lw=.5)

# ------------------------------------------------------------------ 04 zemin kat
CEP=dict(D1='pergola + yan yol',D2='pergola',D3='pergola, giriş yanı',D4='pergola, giriş yanı',D5='pergola')
def p_zemin():
    s=Pafta(4,'Zemin kat','Dükkanlar, pergolalar, konut girişi',250); f=lambda v,d:uv(X-d,V0+v)
    m=f(L/2-1,2); ax=s.eks(9,9,312,279,250,m[0]+3,m[1]+.5); saha(ax,False); Z=bahce(V,ax,False); zm=.13
    cokgen(ax,PARSEL,7,fc='none',ec=C['par'],lw=1.4); cokgen(ax,Y3,7,fc='none',ec=C['cek'],lw=.8,ls='--')
    cokgen(ax,yk(DKU,0,L,DD+KOR).difference(RE),7.5,fc='#efe9dc',ec='none'); cokgen(ax,RE.intersection(yk(DKU,0,L,DER)),7.6,fc=C['ram'],ec=INK,lw=.4)
    cokgen(ax,yk(0,0,DKU,SAC),7.5,fc='#ece3d2',ec='none')
    cokgen(ax,Z,8,fc='#4a5056',ec=INK,lw=.8)
    for i,(a,g) in enumerate(V['dk']):
        cokgen(ax,g.buffer(-zm,join_style=2),9,fc='#f6dccb',ec='none'); v0,v1=AKS[i]; cz=[(yk(v0+.45,SAC-.02,v1-.45,SAC+.16))]
        if i==0: cz.append(yk(-.02,SAC+.5,.16,DER-3))
        for q in cz: cokgen(ax,q,10,fc='#fff',ec=C['cek'],lw=.9)
        e,h=oran(g); dm=SAC+4.6; q=f((v0+v1)/2,dm); yaz(ax,q[0],q[1]+.95,a,12,weight='bold'); yaz(ax,q[0],q[1]-1.2,f'{tr(g.area,1)} m²\n{tr(v1-v0,1)} × {tr(irot(g).bounds[2]-irot(g).bounds[0],1)} m',7.2)
    cokgen(ax,yk(g0+zm,SAC-.02,g1-zm,DD+KOR+.02),12,fc='#eef1f4',ec='none'); cokgen(ax,V['cop'].buffer(-zm,join_style=2),12,fc='#e2e7ec',ec='none')
    cekirdek(ax,yk,True)
    yaz(ax,*f((g0+g1)/2,6.2),'KONUT GİRİŞİ',7.5,weight='bold',rotation=TH); q=V['cop'].centroid; yaz(ax,q.x,q.y,'çöp',5.8,rotation=TH)
    yaz(ax,*f((DKU+L)/2,2.8),'açık geçiş,\nbisiklet',6,color=GRI,rotation=TH); r=RE.intersection(yk(DKU,0,L,DER)).centroid; yaz(ax,r.x,r.y,'altta\nrampa',6,rotation=TH)
    for i in range(9):            # ön saçağı taşıyan kolonlar
        v=[.25]+[a for a,_ in AKS[1:3]]+[g0,g1,AKS[4][0],DKU,L-.25]
        if i<len(v): cokgen(ax,yk(v[i]-.2,.05,v[i]+.2,.55),13,fc='#4a5056',ec='none')
    cokgen(ax,V['T'],13,fc='none',ec=C['kon2'],lw=1.5,ls=(0,(6,2)))
    for i,q in enumerate(V['per']): c=q.centroid; yaz(ax,c.x,c.y,f'Pergola\n{tr(q.area,0)} m²',7.2,weight='medium',color='#4f3b17',bbox=dict(fc='#f0e2c4',ec='none',pad=1.2))
    for a,b in AKS+[(g0,g1),(DKU,L)]: olcu(ax,f(a,-PD[1]),f(b,-PD[1]),-1.2,None,7)
    olcu(ax,f(0,-PD[1]),f(L,-PD[1]),-3.0,tr(L),7.5)
    for a,b in ((SAC,DER),(0,SAC),(-PD[0],0),(-PD[1],-PD[0])): olcu(ax,f(0,b),f(0,a),-1.2,tr(b-a) if b-a>1.2 else '1,0',6.6)
    s.kuzey(30,265); s.olcekcubuk(20,16,250)
    s.baslik('Dükkan listesi')
    for a,g in V['dk']: s.satir(a,f"{CEP[a]}   {tr(g.area,1)} m²",C['dk'])
    s.satir('Toplam',tr(ozet(V)['dukkan'],1)+' m²',kalin=True)
    s.bosluk(); s.baslik('Diğer'); s.satir('Pergola, 5 adet',tr(sum(q.area for q in V['per']),1)+' m²','#f0e2c4'); s.satir('Giriş, hol, çekirdek, çöp',tr(zemin(V)[1].area+V['gecit'].area,1)+' m²','#eef1f4')
    s.bosluk(); s.baslik('Notlar')
    s.notlar(['Hiçbir dükkanda derinlik cephenin 1,5 katını geçmiyor; ince uzun birim yok. Kat yüksekliği 4,50 m.',
      'D2 ve D4\'ün arkasında merdiven ve asansör var, bu yüzden daha kısalar.',
      'Bitişik dükkanlar aradaki duvar kaldırılarak birleştirilebilir: D1 + D2 = '+tr(V['dk'][0][1].area+V['dk'][1][1].area,0)+' m².',
      'Üst katlar dükkanların 1,80 m önüne çıkıyor; yağmurda kuru yürüyüş hattı. Pergola bundan sonra başlıyor, binaya bağlı değil.',
      'Merdivenler arka bahçeye doğrudan tahliye ediliyor.'])
    return s.f

# ------------------------------------------------------------------ 05 normal kat  (x=v, y=d)
_K=DD-.1; _U=DD+KOR-.2
ODA={
'E':dict(o=[('Salon + mutfak',.25,.25,3.65,7.5),('E. yatak',3.75,.25,6.65,4.4),('Yatak',.25,7.6,3.65,_U),('Hol',3.75,4.5,4.75,_U),('',4.7,DD+.12,UZ-.1,_U),('Banyo',4.85,4.5,6.65,7.1),('WC',4.85,7.2,6.65,8.2),('Depo',4.85,8.3,6.65,_K)],
  k=[('v',UZ-.02,DD+.35,DD+1.25,-1),('h',4.45,3.85,4.65,-1),('v',3.7,8.0,8.8,-1),('v',4.8,5.9,6.7,1),('v',4.8,7.3,8.05,1),('v',4.8,8.4,9.1,1),('a',3.7,5.6,7.0)],p=[(.6,3.3),(4.3,6.1)],y=[(1.0,3.6),(5.4,6.9),(8.3,10.1)],
  m=[('yatak',4.55,.6,2.0,1.7),('yatak',.4,9.0,2.0,1.5),('koltuk',.35,1.0,.95,2.6),('masa',1.7,3.5,1.0,1.6),('tezgah',.25,6.9,3.0,.6),('tezgah',.25,5.2,.6,1.7),('kuvet',4.95,4.6,1.6,.75),('klozet',6.05,6.3,.5,.45)]),
'F':dict(o=[('Salon',.1,.25,3.1,5.6),('Mutfak',.1,5.55,2.0,_K),('Hol',1.95,5.55,3.1,_K),('Yatak',3.2,.25,5.75,4.6),('',3.2,4.7,4.2,5.8),('dolap',4.3,4.7,5.75,5.8),('Banyo',3.2,5.9,5.75,7.9),('Depo',3.2,8.0,5.75,_K)],
  k=[('h',DD,2.0,3.0,-1),('a',3.15,4.8,5.7),('h',4.65,3.3,4.1,-1),('v',3.15,6.2,7.0,1),('v',3.15,8.2,9.0,1)],p=[(.4,2.8),(3.6,5.4)],y=[],
  m=[('yatak',3.65,.6,1.9,1.6),('koltuk',.2,.8,.95,2.5),('masa',1.6,3.9,1.0,1.3),('tezgah',.1,5.9,.6,3.3),('kuvet',4.05,7.1,1.6,.75),('klozet',5.2,6.0,.5,.45)])}
def net(t): return unary_union([box(*o[1:]) for o in ODA[t]['o']]).area
def daire_ciz(ax,d):
    t,a0,a1=d; w=a1-a0; ay=aynali(d); o=ODA[t]
    M=lambda a,b:(a0+(w-a if ay else a),b)
    def R(a,b,c,e): p,q=M(a,b),M(c,e); return box(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]))
    cokgen(ax,R(0,0,w,DD) if t=='F' else unary_union([R(0,0,w,DD),R(0,DD,UZ,DD+KOR)]),2.5,fc='#3e454c',ec='none')
    for ad,*k in o['o']: cokgen(ax,R(*k),3,fc='#fff' if ad not in('Banyo','WC') else '#eaf1f5',ec='none')
    for m,a,b,ww,hh in o['m']:
        cokgen(ax,R(a,b,a+ww,b+hh),3.4,fc='#f2f0ea' if m!='tezgah' else '#dcd8cd',ec='#a39c8c',lw=.35)
        if m=='yatak': cokgen(ax,R(a+.05,b+.1,a+.5,b+hh-.1),3.5,fc='#fff',ec='#a39c8c',lw=.3)
    for k in o['k']:
        if k[0]=='h':
            _,b,p,q,y=k; cokgen(ax,R(p,b-.13,q,b+.13),4,fc='#fff',ec='none'); s0=M(p,b); s1=M(p,b+y*(q-p)); s2=M(q,b)
        else:
            _,a,p,q=k[:4]; y=k[4] if k[0]=='v' else 0; cokgen(ax,R(a-.13,p,a+.13,q),4,fc='#fff',ec='none'); s0=M(a,p); s1=M(a+y*(q-p),p); s2=M(a,q)
            if k[0]=='a': continue
        ax.plot([s0[0],s1[0]],[s0[1],s1[1]],c=INK,lw=.55,zorder=5); r=math.dist(s0,s1)
        A1=math.atan2(s1[1]-s0[1],s1[0]-s0[0]);A2=math.atan2(s2[1]-s0[1],s2[0]-s0[0]); df=(A2-A1+math.pi)%(2*math.pi)-math.pi; T_=np.linspace(A1,A1+df,14)
        ax.plot(s0[0]+r*np.cos(T_),s0[1]+r*np.sin(T_),c=GRI,lw=.35,zorder=5)
    for p,q in o['p']: cokgen(ax,R(p,.0,q,.25),4.5,fc='#fff',ec=C['cek'],lw=.6)
    for p,q in o['y']: cokgen(ax,R(0,p,.25,q),4.5,fc='#fff',ec=C['cek'],lw=.6)
    a,b=BAL[t]; cokgen(ax,R(a,-BDD,b,0),1.8,fc='#eef0ea',ec=INK,lw=.5)
    for ad,*k in o['o']:
        if not ad or ad=='dolap': continue
        g=R(*k); al=g.area; c=g.centroid; yaz(ax,c.x,c.y-(1.2 if ad=='Salon + mutfak' else 0),ad+('' if ad in('Hol','WC','Depo') else f'\n{tr(al,1)}'),5.2 if al>5 else 4.5,z=8,linespacing=1.15,rotation=90 if ad=='Hol' else 0)
def p_kat():
    s=Pafta(5,'Normal kat','1.–8. katlar aynı · katta 8 daire, hepsi ön cephede',175); ax=s.eks(9,86,312,202,175,L/2+.8,4.2); ds=daireler(); BX=lambda a,b,c,d:box(a,b,c,d)
    cokgen(ax,unary_union([box(0,0,L,DD+KOR)]+[box(a,DD+KOR-.1,b,DER) for a,b in MERD+[(ASNS[0],SAFT[1])]]),1,fc='#3e454c',ec=INK,lw=1); cokgen(ax,box(UZ+.1,DD+.12,L-UZ-.1,DD+KOR-.2),3,fc='#eef1f4',ec='none')
    for d in ds: daire_ciz(ax,d)
    cekirdek(ax,BX); yaz(ax,(ASNS[1]+SAFT[1])/2,DER-1.35,'şaft',4.6,z=14)
    for a,b in MERD: yaz(ax,a+.85,DER-1.35,'YGH',4.4,z=14,rotation=90)
    for a,b in ((UZ+.8,MERD[0][0]-.4),(MERD[0][1]+.8,ASNS[0]-.8),(MERD[1][1]+.8,L-UZ-.8)): cokgen(ax,box(a,DD+KOR-.2,b,DD+KOR),12,fc='#fff',ec=C['cek'],lw=.6)
    yaz(ax,20.5,DD+KOR/2-.05,'KORİDOR 1,50 m (arkada, pencereli)',6,z=14)
    for i,d in enumerate(ds): olcu(ax,(d[1],-2.8),(d[2],-2.8),0,None,6.8); yaz(ax,(d[1]+d[2])/2,-4.6,f"No {i+1}\n{TIP[d[0]][0].split()[0]} · {tr(alan(d),1)} m²",7.2,weight='bold')
    olcu(ax,(0,-6.6),(L,-6.6),0,tr(L),7)
    for a,b in ((0,DD),(DD,DD+KOR),(DD+KOR,DER)): olcu(ax,(L+1.2,a),(L+1.2,b),0,None,6.3)
    yaz(ax,L/2,-1.95,'ÖN (kuzeydoğu)  ·  Cadde, park ve çay yönü  ·  bütün daireler',7.5,color=GRI,weight='medium'); yaz(ax,L/2,DER+1.2,'ARKA (güneybatı)  ·  Komşu: merdiven ve asansör 3,00 m, koridor 5,70 m',7.5,color=GRI,weight='medium')
    s.kuzey(296,62,90+TH); s.olcekcubuk(262,18,175,8); A=s.a; bl={b[1][0]:b[2] for b in balkonlar(V)}
    A.text(20,79,'Daire tipleri',fontsize=10,weight='bold',va='top'); kol=[20,62,92,122,158,192,222]; y=71
    for x,h in zip(kol,['Tip','Oda','Kat başına','Emsal alanı (brüt)','Net kullanım','Balkon','Toplam adet']): A.text(x,y,h,fontsize=7,color=GRI,va='top')
    A.plot([20,250],[y-4]*2,c=INK,lw=.6); y-=6.4
    for t in 'EF':
        w=[d for d in ds if d[0]==t]
        for x,h in zip(kol,[{'E':'Uç daire (iki cepheli)','F':'Ara daire'}[t],TIP[t][0].split()[0],str(len(w)),tr(alan(w[0]),1)+' m²',tr(net(t),1)+' m²',tr(bl[t],1)+' m²',str(len(w)*NK)]): A.text(x,y,h,fontsize=8,va='top')
        A.plot([20,250],[y-4.6]*2,c=ACIK,lw=.35); y-=6.6
    o=ozet(V)
    for x,h in zip(kol,['Toplam','',str(len(ds)),tr(o['kat'],1)+' m²','','',str(o['n'])]): A.text(x,y,h,fontsize=8,va='top',weight='bold')
    A.text(20,y-10,'Katta 10 daire bu kurguda sığmıyor: hepsi önde olunca daire başına 4,86 m cephe düşer,\nsalon ve yatak odası yan yana en az 5,85 m ister.',fontsize=8,va='top',color='#3b4249',linespacing=1.4)
    kb=KOR*(L-2*UZ); cb=sum(c.area for c in V['cek'])
    s.baslik('Kat bilançosu'); s.satir('Daireler (emsal)',tr(o['kat'],1)+' m²',C['kon']); s.satir('Koridor',tr(kb,1)+' m²'); s.satir('Merdiven, asansör, şaft',tr(cb,1)+' m²'); s.satir('Kat brüt alanı',tr(V['T'].area,1)+' m²',kalin=True); s.satir('Emsal / brüt',f"%{tr(o['kat']/V['T'].area*100,0)}")
    s.bosluk(); s.baslik('Kurgu')
    s.notlar(['Salon ve ana yatak odalarının hepsi ön cephede. Arkada yalnız koridor, merdiven ve asansör var.','Uç dairelerin yan cephesi de var: mutfak ve ikinci yatak odası yandan ışık alıyor.',
      'İki korunumlu merdivenin kapıları arasında %s m var. Bodrum dahil yapı yüksekliği 30,50 m\'yi geçtiği için iki kaçış merdiveni öngörüldü.'%tr(MERD[1][0]-MERD[0][0],0),'20\'den fazla daire için iki asansör; biri sedye ölçüsünde olmalı.','YGH: yangın güvenlik holü. Banyo ve WC\'ler şaftla havalandırılır.'])
    s.bosluk(); s.baslik('Bilinmesi gereken'); s.notlar(['Ön cephe kuzeydoğu. Ara daireler 21 Aralık\'ta sabah 9\'a, 21 Mart\'ta 10\'a kadar doğrudan güneş alır. Buna karşılık manzara ve cadde cephesi bütün dairelerde var.'])
    return s.f

# ------------------------------------------------------------------ 06 bodrum
def p_bodrum():
    z=V; s=Pafta(6,'Bodrum','Otopark, sığınak, teknik alanlar',300); ax=s.eks(9,9,312,279,300,3,1.5); saha(ax,False); bd=z['bd']
    cokgen(ax,PARSEL,1,fc='#eceee9',ec=C['par'],lw=1.6); cokgen(ax,bd['B'],2,fc='#fff',ec=INK,lw=2); cokgen(ax,bd['yol'],2.2,fc='#eaecee',ec='none')
    cokgen(ax,RS,3,fc='#cfd3d6',ec=INK,lw=.5); cokgen(ax,RE,3,fc=C['ram'],ec=INK,lw=1)
    ih=ihtiyac(z); P=bd['park']; ck=unary_union(bd['cek']).centroid
    ens=sorted(range(len(P)),key=lambda i:P[i].centroid.distance(ck)); en={i for i in range(len(P)) if any(P[i] is e for e in bd['engelli'])}; ens=[i for i in ens if i not in en]; ev=set(ens[:max(3,ih['ev'])])
    for i,g in enumerate(P):
        cokgen(ax,g,4,fc='#bcd4ea' if i in en else '#cfe3c2' if i in ev else '#fff',ec='#6c757d',lw=.5); c=g.centroid; yaz(ax,c.x,c.y,str(i+1),5.5,color='#59616a')
    for a,g in bd['oda']:
        cokgen(ax,g,4,fc='#e8dcc8' if 'Sığ' in a else C['su'],ec=INK,lw=1.6); c=g.centroid
        yaz(ax,c.x+(0 if 'Sığ' in a else .5),c.y,(a.replace('Sığınak','SIĞINAK')+f' · {tr(g.area,0)} m²' if 'Sığ' in a else f'Su deposu\nmekanik\n{tr(g.area,0)} m²'),7 if 'Sığ' in a else 6,weight='bold',rotation=TH-90 if 'Sığ' in a else 0)
    cekirdek(ax,yk,bod=True)
    for q in (4.5,(MERD[0][1]+ASNS[0])/2,MERD[1][1]+.85): cokgen(ax,kutu(_a-.45,V0+q-.5,_a+.05,V0+q+.5),13,fc='#fff',ec=C['par'],lw=.6)
    cokgen(ax,zemin(z)[0].union(z['T']),12,fc='none',ec=C['kon2'],lw=.8,ls=(0,(5,3)))
    q=uv(YOLLAR[1][0]-8,(bd['c'][0]+bd['c'][1])/2); yaz(ax,*q,'sürüş yolu ≥ 5,70 m',6.2,rotation=TH,color=GRI)
    r=RE.centroid; yaz(ax,r.x,r.y,f'Rampa 5,80 × {tr(RV0-RV1,1)} m · %{tr(RAMPA_EGIM*100,0)} ▸',6.5,rotation=TH-90)
    s.kuzey(30,265); s.olcekcubuk(20,16,300)
    s.baslik('Otopark ihtiyacı'); hk=ih
    s.satir('64 daire < 80 m² (3 daireye 1)',str(ih['konut']))
    s.satir(f"Dükkan {tr(ozet(z)['dukkan'],0)} m² (50 m²'ye 1)",str(ih['dukkan'])); s.satir('Gereken',str(ih['top']),kalin=True); s.satir('Çizilen',str(len(P)),kalin=True); s.satir('Daire başına, dükkan payı sonrası',tr((len(P)-ih['dukkan'])/ozet(z)['n'],2))
    s.satir('Engelli (3,50 m)',str(len(en)),'#bcd4ea'); s.satir('Elektrikli araç şarjlı',str(len(ev)),'#cfe3c2')
    s.bosluk(); s.baslik('Sığınak'); s.satir('Konut kişi kabulü',str(ih['kisi'])); s.satir("Ticaret (20 m²'ye 1 kişi)",str(ih['tkisi'])); s.satir('Gereken (kişi başı 1 m²)',f"{ih['siginak']} m²"); s.satir('Çizilen',tr(sig(bd),0)+' m²',kalin=True)
    s.bosluk(); s.baslik('Notlar')
    s.notlar([f"Bodrum {tr(bd['B'].area,0)} m². Cadde ve yan yoldan 3 m, komşudan 1 m içeride: otopark ön ve yan bahçe altına uzatıldı (Bursa BB İmar Yön. md. 23). Komşu sınırında iksa gerekir.",
       'Park yeri 2,50 × 5,00 m, kolon payı her üç araçta 0,60 m. Döşeme kotu −3,80.',f"Yönetmelik için {ih['top']} araç yeter. Çizilen {len(P)} araç yaklaşık her daireye bir yer demek; maliyet için bodrum küçültülebilir.",'Kişi sayısı kabulü: 1+1 için 2, 2+1 için 3. Sığınak Yönetmeliği\'nin güncel cetveliyle doğrulanmalı.'])
    return s.f
def sig(bd): return sum(g.area for a,g in bd['oda'] if 'Sığ' in a)
# ------------------------------------------------------------------ 07 kesit
def p_kesit():
    z=V; s=Pafta(7,'Kesit','Arka komşudan caddeye, bloğa dik',250); vk=V0+(MERD[1][0]+MERD[1][1])/2
    ks=lambda g:[(irot(q).bounds[0],irot(q).bounds[2]) for q in (lambda h:h.geoms if hasattr(h,'geoms') else [h])(g.intersection(LineString([uv(-70,vk),uv(80,vk)]))) if not q.is_empty]
    p0,p1=ks(PARSEL)[0]; ax=s.eks(9,40,312,240,250,(p0+p1)/2+1.0,10.5); x0,x1=ax.get_xlim(); DU='#4a5056'
    cokgen(ax,box(x0,-13,x1,0),1,fc='#e4dccb',ec='none'); ax.plot([x0,x1],[0,0],c=INK,lw=1.4,zorder=5)
    b0,b1=ks(BOD)[0]; cokgen(ax,box(b0,BKOT-.5,b1,-.0),2,fc=DU,ec='none'); cokgen(ax,box(b0+.35,BKOT,b1-.35,-.6),3,fc='#fff',ec='none'); yaz(ax,(b0+b1)/2,-2.2,'OTOPARK',8,weight='bold')
    T0,T1=ARKA,X; c0=T0+CEKD
    cokgen(ax,box(T0,BKOT,c0,BINA_H+2.6),4,fc=DU,ec='none'); cokgen(ax,box(T0+.2,BKOT,c0-.2,BINA_H+2.4),4.1,fc='#e9eef3',ec='none')
    for k in range(-1,NK+1):
        y=HZ+k*HN if k>=0 else 0; cokgen(ax,box(T0,y-.18,c0,y),4.2,fc=DU,ec='none')
        h=(HN if k>=0 else HZ)
        if k<NK: ax.plot([T0+.35,c0-.35],[y,y+h/2],c=GRI,lw=.7,zorder=4.3); ax.plot([c0-.35,T0+.35],[y+h/2,y+h-.18],c=GRI,lw=.7,zorder=4.3)
    yaz(ax,(T0+c0)/2,BINA_H+3.3,'merdiven',5.8,color=GRI)
    cokgen(ax,box(c0,0,T1-SAC,HZ),4,fc=DU,ec='none'); cokgen(ax,box(c0+.1,0,T1-SAC-.2,HZ-.35),4.1,fc='#f6dccb',ec=INK,lw=.4); yaz(ax,(c0+T1-SAC)/2,2.1,'DÜKKAN  D4',7.5,weight='bold')
    cokgen(ax,box(T1-.45,0,T1-.1,HZ),4,fc='#8a9299',ec='none')
    for k in range(NK):
        y=HZ+k*HN; cokgen(ax,box(c0-.01,y-.35 if k==0 else y,T1,y+HN),3.9,fc=DU,ec='none')
        for a,b in ((T1-DD+.1,T1-.25),(c0+.05,T1-DD-.1)): cokgen(ax,box(a,y,b,y+HN-.2),4.1,fc='#fff' if b-a>2 else '#eef1f4',ec='none')
        yaz(ax,T1-DD/2,y+1.35,'DAİRE  ▸ öne bakıyor' if k in (0,7) else 'daire',6.8)
        cokgen(ax,box(T1,y-.2,T1+BDD,y),4,fc=DU,ec='none'); ax.plot([T1+BDD-.05]*2,[y,y+1.1],c=INK,lw=.6,zorder=5)
    yaz(ax,c0+KOR/2,HZ+HN*3+1.35,'koridor',5.5,rotation=90,z=22)
    cokgen(ax,box(c0,BINA_H,T1,BINA_H+.25),4,fc=DU,ec='none'); cokgen(ax,box(T1-.25,BINA_H,T1,BINA_H+1.1),4,fc=DU,ec='none')
    P0,P1=T1+PD[0],T1+PD[1]                                # pergola
    for x in (P0+.12,P1-.12): cokgen(ax,box(x-.09,0,x+.09,3),6,fc='#7f6335',ec='none')
    cokgen(ax,box(P0-.25,3,P1+.25,3.18),6,fc='#7f6335',ec='none')
    for x in np.arange(P0,P1,.45): cokgen(ax,box(x,3.18,x+.1,3.36),6,fc='#b08d54',ec='none')
    yaz(ax,(P0+P1)/2,1.5,'PERGOLA',6.8,weight='bold',color='#6b5228')
    kx=x1-4.9
    for k,t in [(BKOT,'Bodrum'),(0,'Zemin'),(HZ,'1. kat')]+[(HZ+i*HN,f'{i+1}. kat') for i in range(1,NK)]+[(BINA_H,'Çatı')]:
        ax.plot([T1+2,kx],[k,k],c=ACIK,lw=.35,zorder=1.5); yaz(ax,kx+.4,k+.15,('±' if k==0 else '+' if k>0 else '−')+tr(abs(k)),7,ha='left',va='bottom',weight='bold'); yaz(ax,kx+.4,k-.15,t,5.8,ha='left',va='top',color=GRI)
    for x in (p0,p1): ax.plot([x,x],[-6,33],c=C['par'],lw=.9,ls='-.',zorder=6); yaz(ax,x,34.2,'Parsel\nsınırı',6.5,color=C['par'])
    ce=ks(Y3)[0][1]; ax.plot([ce]*2,[0,31],c=C['cek'],lw=.8,ls='--',zorder=6); yaz(ax,ce,32,'çekme hattı',6.5,color=C['cek'])
    yy=-7.5
    for a,b in ((p0,T0),(T0,c0),(c0,T1),(P0,P1),(T1,p1)): olcu(ax,(a,yy if (a,b)!=(T1,p1) else yy-2),(b,yy if (a,b)!=(T1,p1) else yy-2),0,None,7)
    olcu(ax,(P1+1.1,0),(P1+1.1,3.0),0,'3,00',6.3); olcu(ax,(p0-1.2,0),(p0-1.2,HZ),0,'4,50',7); olcu(ax,(p0-1.2,HZ),(p0-1.2,BINA_H),0,'8 × 3,00 = 24,00',7)
    ot=ks(unary_union(z['yer']+[acik_oto(z)[1]]))
    for x in np.arange(P1+5,p1-1.8,5.2):
        if any(a-1.5<x<b+1.5 for a,b in ot): continue
        cokgen(ax,box(x-.12,0,x+.12,2.2),3,fc='#8d7a5e',ec='none'); ax.add_patch(Circle((x,3.6),1.8,fc=C['agac'],ec=C['agac2'],lw=.5,zorder=3))
    if ot: a,b=ot[0][0],ot[-1][1]; yaz(ax,(a+b)/2,.9,'açık müşteri otoparkı',6.3,color=GRI)
    s.olcekcubuk(20,24,250); s.a.text(20,36,'◂ GÜNEYBATI (komşu)',fontsize=8,color=GRI); s.a.text(314,36,'KUZEYDOĞU (cadde, park) ▸',fontsize=8,color=GRI,ha='right')
    s.baslik('Kotlar')
    for a,b in (('Zemin kat yüksekliği','4,50 m'),('Normal kat yüksekliği','3,00 m'),('Bina yüksekliği','28,50 m'),('Pergola yüksekliği','3,00 m'),('Bodrum döşemesi','−3,80 m'),('Yapı yüksekliği (bodrum dahil)',tr(BINA_H-BKOT)+' m')): s.satir(a,b)
    s.bosluk(); s.baslik('Notlar'); s.notlar(['Üst katlar dükkanların 1,80 m önünde. Bu saçak ile pergola arasında 1 m boşluk var; pergola binadan bağımsız duruyor.','Kesit merdivenden geçiyor. Merdivenlerin dışında arka cephe 5,70 m\'de, koridor pencereli.','Arazi düz kabul edildi. Kaba uydu yükseklik verisinde parsel içi fark 1–2 m görünüyor; ±0,00 kotu plankoteyle belirlenmeli.','Nilüfer Çayı yakın. Yeraltı suyu bodrum maliyetini doğrudan etkiler; zemin etüdü bodrum kararından önce alınmalı.'])
    return s.f

# ------------------------------------------------------------------ aksonometri
def akson(ax,z,az=84,el=36):
    """az: bakış yönünün kuzeyden saat yönü açısı (kameranın bulunduğu yön)"""
    a=math.radians(az); e=math.radians(el); d=(math.sin(a),math.cos(a)); sg=(-d[1],d[0])   # sg: ekranda sağ
    sg=(-math.cos(a),math.sin(a)) ; 
    pr=lambda x,y,h=0:(x*sg[0]+y*sg[1],-(x*d[0]+y*d[1])*math.sin(e)+h*math.cos(e)); der=lambda x,y:x*d[0]+y*d[1]
    G=lambda g,zz,h=0,**k:[cokgen(ax,Polygon([pr(x,y,h) for x,y in q.exterior.coords],[[pr(x,y,h) for x,y in r.coords] for r in q.interiors]),zz,**k) for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and not q.is_empty]
    W=Point(2,2).buffer(62)
    G(W,.1,fc='#f4f3ee',ec='none'); G(yon_serit(11,2,20,120).intersection(W),.2,fc='#dfe9d3',ec='none')
    k_=yon_serit(11,2,-200,4)
    for g in (YS.intersection(yon_serit(11,2,-200,5)),YN.intersection(k_),YC): G(g.intersection(W),.3,fc='#dfe1e3',ec='none')
    G(PARSEL,.5,fc=C['yesil'],ec=C['par'],lw=1.1); Z,_=zemin(z)
    sert,ys,yer,oyol=on_alan(z); G(sert,.6,fc='#f3efe5',ec='none')
    if oyol is not None:
        G(oyol,.71,fc='#d9dcdf',ec='none')
        for g in yer: G(g,.72,fc='#fff',ec='#9aa1a7',lw=.3)
    for g in ys: G(g,.75,fc=C['yesil'],ec='none')
    G(RE.difference(z['T']),.8,fc='#9aa1a7',ec=INK,lw=.3)
    # gölge (21 Mart 10:00 yönünde yumuşak)
    for g,h in [(yk(0,0,L,DER),BINA_H)]: G(golge(g,h*.55,*gunes(80,10)).intersection(W),.9,fc='#2b333a',ec='none',alpha=.10)
    isik=(math.sin(math.radians(120)),math.cos(math.radians(120)))
    def ton(c,n):
        import matplotlib.colors as mc
        r=np.array(mc.to_rgb(c)); k=.80+.24*max(-1,min(1,n[0]*isik[0]+n[1]*isik[1])); return tuple(np.clip(r*k,0,1))
    def prizma(g,h0,h1,renk,zz,cati=None,cizgi=None):
        c=list(Polygon(g.exterior).exterior.coords); 
        if not g.exterior.is_ccw: c=c[::-1]
        for i,(p,q) in enumerate(zip(c,c[1:])):
            l=math.dist(p,q)
            if l<.05: continue
            n=((q[1]-p[1])/l,-(q[0]-p[0])/l)
            if n[0]*d[0]+n[1]*d[1]<=0.01: continue
            F=lambda s,h:pr(p[0]+(q[0]-p[0])*s/l,p[1]+(q[1]-p[1])*s/l,h)
            ax.add_patch(MP([F(0,h0),F(l,h0),F(l,h1),F(0,h1)],fc=ton(renk,n),ec=INK,lw=.45,zorder=zz))
            if cizgi: cizgi(F,l,n,zz)
        G(g,zz+.05,h1,fc=cati or renk,ec=INK,lw=.5)
    def vit(F,l,n,zz):
        k=max(1,round(l/2.6)); w=l/k
        if l<2: return
        for i in range(k): ax.add_patch(MP([F(i*w+.2,.15),F((i+1)*w-.2,.15),F((i+1)*w-.2,3.3),F(i*w+.2,3.3)],fc='#5f7f97',ec='w',lw=.35,zorder=zz+.01))
    def pen(F,l,n,zz):
        k=max(2,round(l/3.0)); w=l/k
        for f in range(NK):
            h=HZ+f*HN
            ax.plot(*zip(F(0,h),F(l,h)),c='#ffffff',lw=.5,zorder=zz+.01)
            for i in range(k): ax.add_patch(MP([F(i*w+.55,h+.35),F((i+1)*w-.55,h+.35),F((i+1)*w-.55,h+2.55),F(i*w+.55,h+2.55)],fc='#4d6b86',ec='w',lw=.25,zorder=zz+.02))
    def agc(x,y,zz):
        p=pr(x,y,0);q=pr(x,y,2.4); ax.plot([p[0],q[0]],[p[1],q[1]],c='#8d7a5e',lw=.9,zorder=zz); t=pr(x,y,4.0); ax.add_patch(Circle(t,1.9,fc=C['agac'],ec=C['agac2'],lw=.4,zorder=zz+.001)); ax.add_patch(Circle((t[0]-.4,t[1]+.5),1.1,fc='#bdd3aa',ec='none',zorder=zz+.002))
    td=der(z['T'].centroid.x,z['T'].centroid.y)
    zs=lambda x,y:(3 if der(x,y)<td else 12.5)+(der(x,y)+80)/200
    for x,y in z['agac']: agc(x,y,zs(x,y))
    B=[g for _,g in z['dk']]+[z['gecit'],zemin(z)[1]]
    B=[q for g in B for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.area>1]
    for g in sorted(B,key=lambda g:der(g.centroid.x,g.centroid.y)): prizma(g,0,HZ,'#e3a17c',4+(der(g.centroid.x,g.centroid.y)+80)/200,cati='#efc6ae',cizgi=vit)
    for v in [.25]+[a for a,_ in AKS[1:3]]+[g0,g1,AKS[4][0],DKU,L-.25]: prizma(yk(v-.2,.1,v+.2,.5),0,HZ,'#f7f8f9',9)
    prizma(z['T'],HZ,BINA_H,'#d7e0ea',10,cati='#eef2f6',cizgi=pen)
    for bl,dd,_ in balkonlar(z):
        for f in range(NK):
            h=HZ+f*HN; g=bl; zq=11+f*.02+(der(bl.centroid.x,bl.centroid.y)+80)/20000
            prizma(g,h-.15,h+1.0,'#f7f8f9',zq,cati='#ffffff')
    for q in z['cek']: prizma(q,BINA_H,BINA_H+2.6,'#b9c6d3',11.0,cati='#dfe6ed')
    for q in z['per']:                                  # pergolalar
        a_,b_,c_,e_=irot(q).bounds; zz=12.3
        G(q,12.25,fc='#e7d5ae',ec='none',alpha=.6)
        D3=lambda u,v,h:pr(*uv(u,v),h)
        for u in (a_,c_):
            for v in (b_,(b_+e_)/2,e_): ax.plot(*zip(D3(u,v,0),D3(u,v,3)),c='#7f6335',lw=1.3,zorder=zz)
            ax.plot(*zip(D3(u,b_,3),D3(u,e_,3)),c='#7f6335',lw=1.5,zorder=zz+.02)
        n=round((e_-b_)/.55)
        for i in range(n+1): v=b_+(e_-b_)*i/n; ax.plot(*zip(D3(a_-.25,v,3.15),D3(c_+.25,v,3.15)),c='#b08d54',lw=.9,zorder=zz+.03)
    return pr
# güneş ve gölge
def gunes(gun,saat):
    """güneş saati; (yükseklik, kuzeyden saat yönü azimut) derece"""
    f=math.radians(40.2); dk=math.radians(23.45*math.sin(math.radians(360*(284+gun)/365))); H=math.radians(15*(saat-12))
    al=math.asin(math.sin(f)*math.sin(dk)+math.cos(f)*math.cos(dk)*math.cos(H))
    az=math.degrees(math.atan2(math.sin(H),math.cos(H)*math.sin(f)-math.tan(dk)*math.cos(f)))+180
    return math.degrees(al),az
def golge(g,h,al,az):
    k=h/math.tan(math.radians(al)); a=math.radians(az); g=g.convex_hull
    return unary_union([g,af.translate(g,-math.sin(a)*k,-math.cos(a)*k)]).convex_hull
def golgeler(z,gun,sa): return golge(yk(0,0,L,DER),BINA_H,*gunes(gun,sa))
def p_golge():
    s=Pafta(8,'Gölge çalışması','Güneş saati ile'); G=[(355,'21 Aralık'),(80,'21 Mart'),(172,'21 Haziran')]; z=V; per=unary_union(z['per']); Z=unary_union([zemin(z)[0],z['T']])
    for j,(gun,ga) in enumerate(G):
        for i,sa in enumerate((9,12,15)):
            ax=s.eks(11+i*103.5,12+(2-j)*92,102,90,1000,3,14); saha(ax,False,True); cokgen(ax,PARSEL,1,fc='#fff',ec=C['par'],lw=.9)
            W=box(ax.get_xlim()[0],ax.get_ylim()[0],ax.get_xlim()[1],ax.get_ylim()[1])
            for q in z['per']: cokgen(ax,q,1.5,fc='#f0e2c4',ec='#9a7a45',lw=.6)
            cokgen(ax,golgeler(z,gun,sa).difference(Z).intersection(W),2,fc='#28323b',ec='none',alpha=.42); cokgen(ax,z['T'],4,fc=C['kon'],ec=INK,lw=.8)
            ax.text(.03,.965,f'{ga} · {sa}:00',transform=ax.transAxes,fontsize=8,weight='bold',va='top',zorder=30)
    s.baslik('Pergolalarda güneş alan alan')
    for gun,ga in G:
        for sa in (9,10,11,12,13):
            y=1-golgeler(z,gun,sa).intersection(per).area/per.area; AV[(gun,sa)]=y; s.satir(f'{ga} {sa}:00',f'%{tr(y*100,0)}')
    s.bosluk(); s.baslik('Okuma'); s.notlar(OKU)
    return s.f
AV={}
OKU=['Blok pergolaların güneybatısında. Pergolalar sabah güneşli, öğleden sonra bloğun gölgesinde kalıyor: yazın avantaj, kışın dezavantaj.','Ön cephedeki daireler 21 Aralık\'ta saat 9\'a, 21 Mart\'ta 10\'a, 21 Haziran\'da 11\'e kadar doğrudan güneş alıyor.','Çevre binalar hesaba katılmadı.']

# ------------------------------------------------------------------ özet, hesap, kabuller
def tablo(s,x,y,kol,sat,b=8,ad=7.2,kalin=(),gen=None):
    A=s.a
    for i,r in enumerate(sat):
        nl=max(str(c).count('\n') for c in r)
        for (k,h),c in zip(kol,r): A.text(x+k,y,c,fontsize=b if i else 7.5,va='top',ha=h,weight='bold' if i==0 or i in kalin else 'normal',color=INK,linespacing=1.35)
        hh=ad+nl*b*.48; A.plot([x,x+(gen or kol[-1][0])],[y-hh+2.0]*2,c=INK if i==0 else ACIK,lw=.7 if i==0 else .35); y-=hh
    return y
def p_ozet():
    s=Pafta(1,'Vaziyet etüdü','Blok en arkada, bütün daireler önde,\naltta dükkan, önünde pergola'); ax=s.eks(9,100,312,188,360,1,6.5); akson(ax,V)
    o=ozet(V); ih=ihtiyac(V); a=[g.area for _,g in V['dk']]
    sat=[['Bina',''],['Dükkan',f"5 adet, {tr(o['dukkan'],0)} m² ({tr(min(a),0)}–{tr(max(a),0)} m²)"],['Daire',f"{o['n']} (katta 8): {o['n1']} × 1+1, {o['n2']} × 2+1"],['Bakış','64 dairenin 64\'ü öne'],['Emsal',f"{tr(o['top'],0)} / {tr(EMSAL,0)} m²"],['Blok',f"{tr(L)} × {tr(DER)} m, zemin + 8"]]
    sa2=[['Otopark ve açık alan',''],['Pergola',f"5 adet, {tr(sum(q.area for q in V['per']),0)} m², emsal dışı"],['Bodrum otoparkı',f"{len(V['bd']['park'])} araç (gereken {ih['top']})"],['Açık müşteri otoparkı',f"{len(V['yer'])} araç"],['Arka komşuya mesafe','3,00 m (koridor duvarı 5,70 m)'],['Bloktan caddeye',tr(V['T'].distance(CADDE),1)+' m']]
    for x,q in ((16,sat),(170,sa2)): tablo(s,x,82,[(0,'left'),(44,'left')],q,8.8,10,gen=142)
    s.baslik('Sonuç'); s.notlar(['Blok, çekmelerden sonra en arkaya dayandı ve 64 m\'lik arka sınıra paralel oturdu.','Koridor, merdiven ve asansör arkaya alındı. Daireler tek sıra; hepsi öne bakıyor.','Avlu kalktı, yerine boydan boya beş dükkan geldi. Her dükkanın önünde kendi pergolası var.','Ön taraf açık kaldı: pergola, yaya yolu, yeşil ve müşteri otoparkı.'])
    s.bosluk(); s.baslik('Bu kararların bedeli'); s.notlar(['Hepsi önde olunca katta 8 daire sığıyor; 10 sığmıyor.','Dükkan alanı %s m². Tek sıra daire ve arkadaki merdivenler zeminden yer alıyor; kalan emsal konuta gitti.'%tr(o['dukkan'],0),'Ön cephe kuzeydoğu: kışın güneş yalnız sabah.'])
    s.bosluk(); s.baslik('Önce netleşmesi gerekenler'); s.notlar(['1. Komşu mesafesi: planda 3 m açıkça yazıyor mu? Yazmıyorsa 9 katta 5,50 m gerekir. O durumda blok 2,5 m öne gelir ve kuzey ucundan yaklaşık %s m kısalır.'%tr(KISAL,0),'2. 48,60 m blok boyu için plan notlarında veya belediye yönetmeliğinde üst sınır var mı?','3. Kuzeybatıdaki yolun plandaki statüsü (rampa girişi oradan).'])
    s.bosluk(); s.baslik('Paftalar'); s.notlar(['02 Parsel · 03 Vaziyet · 04 Zemin · 05 Normal kat · 06 Bodrum · 07 Kesit · 08 Gölge · 09 Alan hesabı · 10 Kabuller'])
    return s.f
def _kisal():
    x=irot(Y55).bounds[0]+DER; v=V0+L
    while not Y55.buffer(.02).contains(kutu(x-DER,v-1,x,v)): v-=.05
    return V0+L-v
KISAL=_kisal()
def p_hesap():
    z=V; s=Pafta(9,'Alan ve emsal hesabı','Çizimden ölçülen değerler'); o=ozet(z); x,y=18,280; bs=lambda x,y,t:s.a.text(x,y,t,fontsize=8.5,weight='bold',va='top',color=C['kon2']); K=[(0,'left'),(136,'right')]
    bs(x,y,'Emsale giren'); sat=[['Kalem','Alan (m²)']]+[[f'{a}  ({CEP[a]})',tr(g.area,1)] for a,g in z['dk']]+[['Dükkan toplamı',tr(o['dukkan'],1)]]
    for t in 'EF': w=[alan(d) for d in daireler() if d[0]==t]; sat.append([f'{TIP[t][0]}: {len(w)} × {NK} kat × {tr(w[0],1)}',tr(len(w)*NK*w[0],1)])
    sat+=[['Konut toplamı',tr(o['kat']*NK,1)],['Toplam emsal',tr(o['top'],1)],['Hak edilen (3.372,09 × 1,25)',tr(EMSAL,1)],['Kalan',tr(o['kalan'],1)]]
    tablo(s,x,y-6,K,sat,8.5,8,(6,9,10)); x=172; bs(x,y,'Emsal harici (%30 sınırı içinde sayılanlar)')
    bal=sum(b[2] for b in balkonlar(z))*NK; kor=KOR*(L-2*UZ)*NK; ck=sum(c.area for c in z['cek'])*NK; zg=zemin(z)[1].area+z['gecit'].area; top=bal+kor+ck+zg
    y=tablo(s,x,y-6,K,[['Kalem','Alan (m²)'],['Balkonlar',tr(bal,1)],['Kat koridorları',tr(kor,1)],['Merdiven, asansör, şaft',tr(ck,1)],['Zemin giriş, hol, çekirdek, çöp',tr(zg,1)],['Toplam',tr(top,1)],['Sınır: emsalin %30\'u',tr(EMSAL*.3,1)]],8.5,8,(5,))-8
    pg=sum(q.area for q in z['per']); bh=bahce_alani(z); bs(x,y,'Pergola'); y=tablo(s,x,y-6,K,[['Kalem','Alan (m²)'],['Çizilen, 5 adet',tr(pg,1)],['Bahçe alanı',tr(bh,1)],['Emsal dışı sınırı: bahçenin %20\'si',tr(bh*.2,1)]],8.5,8)-8
    bs(x,y,'İnşaat alanı'); tablo(s,x,y-6,K,[['Kalem','Alan (m²)'],['Zemin üstü (emsal + harici)',tr(o['top']+top,0)],['Bodrum',tr(BOD.area,0)],['Toplam inşaat alanı',tr(o['top']+top+BOD.area,0)]],8.5,8,(3,))
    s.baslik('Otomatik kontroller')
    for a,k in kontrol(z)+[('Emsal harici ≤ %30',top<=EMSAL*.3),('Otopark ≥ gereken',len(z['bd']['park'])>=ihtiyac(z)['top']),('Sığınak ≥ gereken',sig(z['bd'])>=ihtiyac(z)['siginak'])]:
        assert k,a
        s.satir(a.replace('Pergola binadan ayrı, bahçenin %20\'sinden az','Pergola ayrı, bahçenin ≤ %20\'si'),'uygun')
    s.bosluk(); s.baslik('Not'); s.notlar(['Bodrumdaki otopark, sığınak ve teknik alanlar zorunlu ihtiyacı aştığı ölçüde emsal harici sayılmayabilir. Fazla otoparkın durumu belediyeyle görüşülmeli.','Pergola kuralı 1 Temmuz 2026 değişikliğinin özetinden alındı. Üstü camla veya kalıcı örtüyle kapatılırsa emsale girebilir.','Dükkan önündeki 1,80 m\'lik saçak altı açık alan emsale katılmadı; belediyeyle teyit edilmeli.'])
    return s.f
def p_kabul():
    s=Pafta(10,'Kabuller ve teyit listesi','Ruhsat projesinden önce kapatılacak konular')
    D='Doğrulandı'; I='İkincil kaynaktan'; T='Teyit gerekli'
    sat=[['Konu','Çizimde alınan','Durum','Kimden / nereden'],
     ['Emsal 1,25 ve 9 kat','Emsal 4.215,11 m², zemin + 8','Sizin verdiğiniz','Güncel imar durumu belgesi'],
     ['Çekmeler 10 / 5 / 3 m','Verdiğiniz gibi; merdivenler komşudan 3 m','Sizin verdiğiniz','İmar durumu, plan notları'],
     ['4 kat üstü +0,50 m / kat','Uygulanmadı; 3 m esas alındı',T,'PAİY md. 23, Nilüfer Belediyesi'],
     ['Blok boyu 48,60 m','Üst sınır bulunamadı, serbest sayıldı',T,'Plan notları, Bursa BB İmar Yönetmeliği'],
     ['Pergola','5 bağımsız pergola, bahçenin %20\'sinden az',I,'PAİY, 1.7.2026 değişikliği'],
     ['Kuzeybatı yolu','5 m çekme, otopark girişi buradan',T,'1/1000 uygulama imar planı'],
     ['Parsel köşeleri','KML, yaklaşık 1 m yuvarlama',T,'LİHKAB veya kadastro aplikasyonu'],
     ['Arazi kotu','Düz, ±0,00 = cadde kotu',T,'Harita mühendisi, plankote ve yol kotu'],
     ['Asgari daire büyüklüğü, ticaret oranı','Sınır yok sayıldı',T,'Plan notları'],
     ['Emsal harici %30','Balkon, koridor, tüm çekirdek içinde sayıldı',I,'PAİY md. 5/8 ve 22'],
     ['Otopark: 80 m² altı 3 daireye 1,\n80–120 m² 2 daireye 1, dükkan 50 m²\'ye 1',f"{ihtiyac(V)['top']} araç gerekli, {len(V['bd']['park'])} çizildi",I,'Otopark Yönetmeliği Ek-1'],
     ['Otopark rampası','%18 eğim, 5,80 m genişlik (sınır %20 ve 2,75 m)',I,'Otopark Yönetmeliği'],
     ['Öndeki açık otopark','24 araç, girişi Odunluk Caddesi\'nden',T,'Nilüfer Belediyesi, UKOME giriş izni'],
     ['Bodrumun bahçe altına uzaması','Yollardan 3 m, komşudan 1 m',I,'Bursa BB İmar Yönetmeliği md. 23'],
     ['Sığınak','1+1 için 2, 2+1 için 3 kişi; kişi başı 1 m²',T,'Sığınak Yönetmeliği (7.11.2025 değişikliği)'],
     ['İki korunumlu merdiven, YGH',f'Kapılar arası {tr(MERD[1][0]-MERD[0][0],0)} m',T,'Yangın Yönetmeliği md. 48, yangın danışmanı'],
     ['İki asansör','Biri sedye ölçüsünde',I,'PAİY md. 34'],
     ['Balkon çıkması','Önde 1,20 m, arkada yok',I,'PAİY md. 41 (yol cephesinde en çok 1,50 m)'],
     ['Taşıyıcı sistem','Çizilmedi; bodrumda kolon payı bırakıldı',T,'Statik proje, zemin etüdü'],
     ['Trafo ve doğalgaz','Yer ayrılmadı',T,'UEDAŞ ve Bursagaz görüşü']]
    tablo(s,16,280,[(0,'left'),(80,'left'),(176,'left'),(216,'left')],sat,7.8,12.1,gen=296)
    s.baslik('Durum ne demek'); s.notlar(['PAİY: Planlı Alanlar İmar Yönetmeliği.','İkincil kaynaktan: kural, yönetmeliği aktaran kaynaklardan alındı. Resmî metin bu çalışmada açılamadığı için madde madde okunmadı.','Teyit gerekli: çizimde makul bir kabul yapıldı, dayanağı doğrulanmadı.'])
    s.bosluk(); s.baslik('Sıradaki adımlar'); s.notlar(['1. Güncel imar durumu ve plan notlarını alın.','2. Aplikasyon krokisi ve plankoteyi çizdirin; DXF aynı koordinat sisteminde (ITRF96 TM30), üst üste gelir.','3. Komşu mesafesi ve blok boyu cevabına göre bloğu kesinleştirin.','4. Zemin etüdüyle bodrum kararını kesinleştirin.'])
    return s.f
def main(cikti='4632-9-vaziyet-etudu.pdf',png=None):
    V['bd']=bodrum_tam(V); f,a=plt.subplots(); a.olc=300; bahce(V,a); plt.close(f)
    F=[p_ozet,p_parsel,p_vaziyet,p_zemin,p_kat,p_bodrum,p_kesit,p_golge,p_hesap,p_kabul]
    sec=[int(x) for x in os.environ.get('PAFTA','').split(',') if x]
    with PdfPages(cikti) as P:
        for i,f in enumerate(F,1):
            if sec and i not in sec: continue
            g=f(); P.savefig(g,dpi=200)
            if png: g.savefig(f'{png}/p{i:02d}.png',dpi=95)
            plt.close(g)
        d=P.infodict(); d['Title']='4632 ada 9 parsel vaziyet etüdü'
    if AV: print({k:round(v,2) for k,v in AV.items()})
if __name__=='__main__': main(png=sys.argv[1] if len(sys.argv)>1 else None)
