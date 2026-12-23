"""A3 pafta seti (PDF). Çalıştır: python3 pafta.py"""
import io, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
from cizim import *
from cizim import _a
ONB=os.environ.get('KARO_ONBELLEK','.onbellek'); os.makedirs(ONB,exist_ok=True)
KN={'cad':'Odunluk Caddesi','yan':'Yan yol','arka':'Arka yol','kom':'Komşu'}
KD={'8':'8 daireli kat','10':'10 daireli kat'}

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
    """sert zemin, yeşil ada, açık otopark"""
    X,v0=z['X'],z['v0']; Z=zemin(z)[0].union(z['T']); yk=LineString([Q[8],Q[9],Q[10],Q[11]]).buffer(5.06)
    if z['avlu'] is not None:
        ic=z['avlu'].buffer(-4.6,join_style=2).buffer(.6); ic=ic.difference(kutu(X,z['v0']+L/2-1.6,60,z['v0']+L/2+1.6))
        on=unary_union([z['avlu'],PARSEL.intersection(LineString([Q[i%13] for i in range(11,16)]).buffer(10.2)),kutu(X,-60,60,60).intersection(PARSEL).difference(Y3)])
        k=irot(kutu(X,-60,60,60).intersection(PARSEL)); on=kutu(X,-60,60,60).intersection(PARSEL)
        ys=[ic] if ic.geom_type=='Polygon' else list(ic.geoms); ck=serit(KUZ,-60,-17.6,40,uv(X,v_hat(KUZ,X))).intersection(PARSEL.buffer(-1)).intersection(kutu(X,z['v0']+L/2+4.5,60,60)); 
        ck=ck.difference(LineString([Q[i%13] for i in range(11,16)]).buffer(7)).difference(Z.buffer(1.5)); ys=[g for g in ys if g.area>20]+[g for g in (ck.geoms if hasattr(ck,'geoms') else [ck]) if g.area>20]
        ac=[g.buffer(-1.6).buffer(1.6) for g in ys]; ys=[h for g in ac for h in (g.geoms if hasattr(g,'geoms') else [g]) if h.area>18]
        return on.union(PARSEL.intersection(yk)).difference(Z),ys,[],None
    yer,yol=acik_oto(z); on=kutu(X,-60,60,60).intersection(PARSEL)
    oto=unary_union(yer+[yol]); T=GUN+D
    cim=kutu(X+7,T+6,60,60).intersection(PARSEL).difference(oto.buffer(1.2,join_style=2)).difference(LineString([Q[i%13] for i in range(11,16)]).buffer(4.5)).difference(kutu(X,v0+L/2-1.6,60,v0+L/2+1.6))
    # otoparkın güneyinde kalan parça
    ys=[g for g in (cim.geoms if hasattr(cim,'geoms') else [cim]) if g.area>14 and irot(g).centroid.y<irot(yol).centroid.y]
    return on.union(PARSEL.intersection(yk)).difference(Z),ys,yer,yol
def bahce(z,ax,detay=True):
    Z,_=zemin(z); ram=unary_union([RS,RE]); X,v0=z['X'],z['v0']; W0=X-DER
    cokgen(ax,PARSEL,1,fc=C['yesil'],ec='none'); sert,ys,yer,oyol=on_alan(z); z['yer']=yer
    cokgen(ax,sert,1.1,fc=C['kal'],ec='#d8d2c4',lw=.3)
    if z['avlu'] is not None: cokgen(ax,z['avlu'],1.4,fc=C['avlu'],ec='#d4bb8d',lw=.4)
    if oyol is not None:
        cokgen(ax,oyol,1.45,fc='#dfe2e4',ec='none')
        for g in yer: cokgen(ax,g,1.46,fc='#fbfbfa',ec='#8a9299',lw=.45)
    for g in ys: cokgen(ax,g,1.5,fc=C['yesil'],ec='#b8c7a2',lw=.4)
    # arka yoldan yan yola, bloğun arkasından geçen servis ve yangın yolu
    yol=unary_union([kutu(W0-3.4,-60,W0-1.6,60),kutu(W0-3.4,v0+L/2-1.5,W0,v0+L/2+1.5)]).intersection(PARSEL).difference(unary_union([Z,ram.buffer(.3)]))
    cokgen(ax,yol,1.6,fc='#efe9dc',ec='#d8d2c4',lw=.3)
    if z['avlu'] is None:
        g=max(ys,key=lambda q:q.area); c=g.centroid; oy=Point(c.x,c.y).buffer(3.6)
    else: oy=Point(uv(W0+2.6,RV1+13.5)).buffer(2.9)
    cokgen(ax,oy,1.7,fc='#ecd9b0',ec='#cdb57f',lw=.4)
    if detay: yaz(ax,oy.centroid.x,oy.centroid.y,'Çocuk\noyun',6)
    cokgen(ax,RS,1.6,fc='#cfd3d6',ec=INK,lw=.4); cokgen(ax,RE.difference(z['T']),1.6,fc=C['ram'],ec=INK,lw=.6)
    A=[]; el=lambda p,r:all(math.dist(p,q)>r for q in A)
    uyg=PARSEL.buffer(-1.6).difference(unary_union([Z.buffer(2.4),z['T'].buffer(3.4),ram.buffer(1.8),yol.buffer(1.5),oy.buffer(1.9)]+[sert.buffer(.8)]))
    uy2=unary_union([g.buffer(-1.1) for g in ys]).difference(oy.buffer(1.8))
    if z['avlu'] is None: uy2=uy2.difference(unary_union(yer+[oyol]).buffer(.6))
    for i in range(-14,15):
        for j in range(-14,15):
            q=uv(i*4.2+(j%2)*2.1,j*3.9)
            if (uyg.contains(Point(q)) or uy2.contains(Point(q))) and el(q,3.7): A.append(q)
    for v in range(-10,38,6):          # cadde boyunca sıra ağaç
        q=uvc(32.2,v)
        if PARSEL.buffer(-1.7).contains(Point(q)) and el(q,3.7) and (oyol is None or oyol.buffer(1.6).disjoint(Point(q))): A.append(q)
    for v in np.arange(v0+1,v0+L,5.0):       # arka sınır boyunca perde ağaç
        pass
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
     'Caddenin karşısı park ve Nilüfer Çayı. Güneybatı sınırı ile yan yol birbirine dik; blok bu köşeye, arka sınıra paralel oturdu.',
     'Planlı Alanlar İmar Yönetmeliği md. 23: planda aksi yazmıyorsa 4 katın üzerindeki her kat için komşu mesafesi 0,50 m artar. 9 katta 3 m yerine 5,50 m gerekir. Blok iki okumada da uyacak şekilde kondu.',
     'KML köşeleri yaklaşık 1 m hassasiyetle yuvarlanmış (KML alanı %s m²). Uygulama öncesi aplikasyon krokisi gerekir.'%tr(PARSEL.area,0)])
    return s.f

# ------------------------------------------------------------------ vaziyet
def p_vaziyet(z,no):
    s=Pafta(no,f"{z['ad']} · Vaziyet planı",'Blok arka sınırda, dükkanlar L düzeninde' if z['mod']=='8' else 'Blok arka sınırda, dükkanlar U avluda',300)
    ax=s.eks(9,9,312,279,300,3,1.5); saha(ax); Z=bahce(z,ax)
    cokgen(ax,PARSEL,7,fc='none',ec=C['par'],lw=1.6); cokgen(ax,Y3,7,fc='none',ec=C['cek'],lw=.8,ls='--')
    cokgen(ax,Z,8,fc=C['dk'],ec=INK,lw=.8)
    for _,g in z['dk']: cokgen(ax,g,8.1,fc='none',ec=INK,lw=.35)
    cokgen(ax,af.translate(z['T'],2.2,-2.2).difference(z['T']),7.9,fc=INK,ec='none',alpha=.18)
    cokgen(ax,z['T'],9,fc=C['kon'],ec=INK,lw=1.3)
    X,v0=z['X'],z['v0']; c=v0+L/2
    balkon(z,ax,8.9)
    cokgen(ax,kutu(X-DER+.3,v0+.3,X-.3,v0+L-.3),9.1,fc='none',ec=INK,lw=.3)
    cokgen(ax,kutu(X-DER+.3,v0+ASNS[0],X-DD-KOR,v0+ASNS[1]),9.2,fc='#7893b0',ec=INK,lw=.4)
    yaz(ax,*uv(X-DER/2+2.6,c-8.5),'Zemin + 8\nh = 28,50 m',9.5,weight='bold',rotation=TH-90); 
    yaz(ax,*uv(X-DER/2+2.6,c+9.5),f"{KD[z['mod']]}\n{ozet(z)['n']} daire",8,rotation=TH-90)
    for a,g in z['dk']:
        d=g.difference(z['T'].buffer(.3))
        if d.area>25: 
            p=d.representative_point() if d.geom_type!='Polygon' else d.centroid; yaz(ax,p.x,p.y,a.split()[0],7,weight='medium')
    if z['avlu'] is not None:
        q=uv(X+2.6,c+4.4); yaz(ax,*q,f"AVLU {tr(z['avlu'].area,0)} m²",8,weight='bold',rotation=TH-90)
    else:
        q=unary_union(z['yer']).centroid; yaz(ax,q.x,q.y,f"Açık müşteri otoparkı · {len(z['yer'])} araç",7,rotation=math.degrees(math.atan2(-KUZ[1][1],-KUZ[1][0])),weight='medium')
    yaz(ax,*uv(X+3.4,c),'◂ Konut girişi',6.5,rotation=TH,weight='medium')
    r=RE.difference(z['T']).centroid; yaz(ax,r.x,r.y,f'Otopark rampası %{tr(RAMPA_EGIM*100,0)} ▸',7,rotation=TH-90,weight='medium')
    g=RS.centroid; yaz(ax,g.x-3.6,g.y+4.6,'Araç\ngirişi',6.3)
    # ölçüler
    olcu(ax,uv(X-DER,v0),uv(X-DER,v0+L),-13.9,'36,00',7); olcu(ax,uv(X-DER,v0+L),uv(X,v0+L),-1.7,'15,60',7)
    from shapely.ops import nearest_points
    def mes(g,i,j=None,t=None):
        e=LineString([Q[i],Q[(i+1)%13]]) if j is None else LineString([Q[k%13] for k in range(i,j)]); a,b=nearest_points(g,e); olcu(ax,(a.x,a.y),(b.x,b.y),0,tr(math.dist((a.x,a.y),(b.x,b.y))),7.2,C['par'],22)
        return a.distance(b)
    mes(z['T'],6); mes(z['T'],11,16); mes(z['dk'][2][1],8,11); mes(z['dk'][0][1],11,16)
    if z['mod']=='10': mes(z['dk'][7][1],2,5); mes(z['dk'][7][1],11,16)
    else: mes(z['T'],3)
    s.kuzey(30,265); s.olcekcubuk(20,16,300)
    o=ozet(z); ih=ihtiyac(z); bd=z['bd']
    s.baslik('Alan özeti'); 
    s.satir('Dükkanlar (8 adet)',tr(o['dukkan'],1)+' m²',C['dk']); s.satir(f"Konut (8 × {tr(o['kat'],1)})",tr(o['kat']*NK,1)+' m²',C['kon'])
    s.satir('Toplam emsal',tr(o['top'],1)+' m²',kalin=True); s.satir('Hak edilen emsal',tr(EMSAL,1)+' m²'); s.satir('Kalan',tr(o['kalan'],1)+' m²')
    T_=unary_union([Z,z['T']]).area; s.satir('Taban oturumu (TAKS)',f"{tr(T_,0)} m² · {tr(T_/TAPU)}")
    s.bosluk(); s.baslik('Bağımsız bölümler'); s.satir('Daire',f"{o['n']} ({o['n1']} × 1+1, {o['n2']} × 2+1)" if o['n2'] else f"{o['n']} (tümü 1+1)"); s.satir('Dükkan','8'); s.satir('Otopark (gereken / çizilen)',f"{ih['top']} / {len(bd['park'])}")
    s.bosluk(); s.baslik('Kurgu')
    s.notlar(NOT_V[z['mod']])
    return s.f
NOT_V={'8':['Blok, çekmeler alındıktan sonra arsanın arkasına, güneybatıdaki 64 m\'lik komşu sınırına paralel oturdu.',
 'Dört dükkan yan yol boyunca caddeye kadar uzanıyor. Dört dükkan bloğun altında, ön meydana bakıyor.',
 'Blok geriye çekilince önde açılan alan müşteri otoparkı, meydan ve yeşil olarak kullanıldı.',
 'Konut araçları arka yoldan bodruma iniyor, müşteri trafiğiyle karışmıyor.'],
 '10':['Blok, çekmeler alındıktan sonra arsanın arkasına, güneybatıdaki 64 m\'lik komşu sınırına paralel oturdu.',
 'U\'nun güney kolu yan yolu, kuzey kolu komşu sınırını izliyor. Avlu arsa gibi caddeye doğru genişliyor.',
 'Konut yalnız orta kolun üstünde; iki kol tek katlı.',
 'Araçlar arka yoldan bodruma iniyor, avluya araç girmiyor.']}
BAL={'A':(4.0,7.4),'B':(.4,3.8),'C':(.5,2.9),'D':(.6,3.2)}
BDD,BDB=1.2,1.0     # balkon derinliği ön / arka
def balkonlar(z):
    ds=daireler(z['mod']); r=[]; X,v0=z['X'],z['v0']
    for d in ds:
        a,b=BAL[d[0]]
        if aynali(d,z): a,b=(d[2]-d[1])-b,(d[2]-d[1])-a
        r.append((kutu(X,v0+d[1]+a,X+BDD,v0+d[1]+b) if d[3]=='D' else kutu(X-DER-BDB,v0+d[1]+a,X-DER,v0+d[1]+b),d,(b-a)*(BDD if d[3]=='D' else BDB)))
    return r
def aynali(d,z):
    if d[0]=='A': return d[1]<1
    if d[0]=='B': return d[1]>L/2-1
    if d[0]=='C': return round(d[1]/6)%2==1
    return round(d[1]/BF)%2==0 if False else d[1]>L/2 
def balkon(z,ax,zz):
    for g,_,_ in balkonlar(z): cokgen(ax,g,zz,fc='#dfe6ee',ec=INK,lw=.4)

# ------------------------------------------------------------------ zemin kat
def p_zemin(z,no):
    s=Pafta(no,f"{z['ad']} · Zemin kat",'Dükkanlar, konut girişi, ortak alanlar',250); 
    b=zemin(z)[0].bounds; ax=s.eks(9,9,312,279,250,(b[0]+b[2])/2+1,(b[1]+b[3])/2)
    saha(ax,False); Z=bahce(z,ax,False); _,ar=zemin(z); X,v0=z['X'],z['v0']; c=v0+L/2
    cokgen(ax,PARSEL,7,fc='none',ec=C['par'],lw=1.4); cokgen(ax,Y3,7,fc='none',ec=C['cek'],lw=.8,ls='--')
    cokgen(ax,Z,8,fc='#4a5056',ec=INK,lw=.8)
    for a,g in z['dk']:
        cokgen(ax,g.buffer(-.13,join_style=2),9,fc='#f6dccb',ec='none')
        # vitrin: yola/avluya bakan kenarlar
        co=list(g.exterior.coords); dis=PARSEL.difference(Z); 
        for p,q in zip(co,co[1:]):
            l=math.dist(p,q)
            if l<2.5: continue
            m=((p[0]+q[0])/2,(p[1]+q[1])/2); n=((q[1]-p[1])/l,-(q[0]-p[0])/l)
            for sg in (1,-1):
                o=Point(m[0]+n[0]*.6*sg,m[1]+n[1]*.6*sg)
                if g.contains(o) or Z.contains(o): continue
                on=(z['avlu'] is not None and z['avlu'].buffer(.7).contains(o)) or (irot(o).x>X-.3 and (z['avlu'] is None or a in z['kol'])) or o.distance(LineString([Q[8],Q[9],Q[10],Q[11]]))<5.4 or o.distance(LineString([Q[i%13] for i in range(11,16)]))<11.5
                if on:
                    e=.5/l; P=(p[0]+(q[0]-p[0])*e,p[1]+(q[1]-p[1])*e);R=(q[0]-(q[0]-p[0])*e,q[1]-(q[1]-p[1])*e)
                    ax.plot([P[0],R[0]],[P[1],R[1]],c='w',lw=2.4,zorder=10); ax.plot([P[0],R[0]],[P[1],R[1]],c=C['cek'],lw=.9,zorder=11)
        q=g.centroid; e,f=oran(g); yaz(ax,q.x,q.y+1.0,a.split()[0],11,weight='bold'); yaz(ax,q.x,q.y-1.3,f'{tr(g.area,1)} m²\n'+(f'{tr(e,1)} × {tr(f,1)} m' if g.area/(e*f)>.97 else 'köşe birim'),7,va='center',bbox=dict(fc='#f6dccb',ec='none',pad=.6))
    # ortak alan
    cokgen(ax,z['gecit'].buffer(-.12,join_style=2).union(kutu(X-z['D']-.4,c-1.68,X-z['D']+.4,c+1.68)),12,fc='#eef1f4',ec='none')
    cokgen(ax,ar.buffer(-.13,join_style=2),9,fc='#eef1f4',ec='none')
    for a,bb in MERD: merdiven(ax,X,v0,a,bb,u1=X-z['D'])
    asansor(ax,X,v0,u1=X-z['D'])
    yaz(ax,*uv(X-z['D']/2,c),'KONUT GİRİŞİ',7.5,weight='bold',rotation=TH); 
    ic=X-z['D']; b0=v0+MERD[0][1]; b1=v0+ASNS[0]; 
    for (p,q,t) in ((v0+ASNS[1],v0+MERD[1][0],'Site yönetimi +\nkargo odası'),):
        cokgen(ax,kutu(X-DER+.13,p+.1,X-z['D']-1.55,q-.1),10,fc='#e2e7ec',ec=INK,lw=.5); yaz(ax,*uv(X-DER+2.0,(p+q)/2),t,6.3,rotation=TH)
    for p,q,t in ((v0,v0+MERD[0][0],'açık,\nkolonlu\ngeçiş'),(b0,b1,'açık geçiş,\nbisiklet'),(v0+MERD[1][1],v0+L,'açık,\nkolonlu\ngeçiş')):
        g=kutu(X-DER,p,X-z['D'],q).difference(Z.buffer(.1))
        if g.area>8: cokgen(ax,g,8.5,fc='#efe9dc',ec=INK,lw=.4,ls=':'); r=g.centroid; yaz(ax,r.x,r.y,t,6.3,color=GRI)
    cokgen(ax,z['T'],13,fc='none',ec=C['kon2'],lw=1.6,ls=(0,(6,2)))
    if z['avlu'] is not None: yaz(ax,*uv(X+3.4,c+5),f"AVLU  {tr(z['avlu'].area,0)} m²",9.5,weight='bold',rotation=TH-90)
    for a in z['on']:
        w=irot(dict(z['dk'])[a]).bounds; olcu(ax,uv(X,w[1]),uv(X,w[3]),-1.5,None,7)
    olcu(ax,uv(X,c-1.8),uv(X,c+1.8),-1.5,None,7)
    for a in z['kol'][1:]:
        w=irot(dict(z['dk'])[a]).bounds; y0=min(v_hat(YAN,w[0]),v_hat(YAN,min(w[2],12.2)))-.2; olcu(ax,uv(w[0],y0),uv(min(w[2],12.2) if a=='D1' else w[2],y0),-1.3,None,7)
    w=irot(dict(z['dk'])[z['kol'][-1]]).bounds; olcu(ax,uv(w[0],w[1]),uv(w[0],w[3]),1.0,None,7)
    for a in z.get('kuzey',[]):
        c_=list(dict(z['dk'])[a].exterior.coords); olcu(ax,c_[0],c_[1],1.2,None,7)
    s.kuzey(30,265); s.olcekcubuk(20,16,250)
    s.baslik('Dükkan listesi')
    for a,g in z['dk']:
        e,f=oran(g); s.satir(a.replace(' köşe',''),f"{CEP[z['mod']][a.split()[0]]}   {tr(g.area,1)} m²",C['dk'])
    da=sum(g.area for _,g in z['dk']); s.satir('Toplam',tr(da,1)+' m²',kalin=True)
    s.bosluk(); s.baslik('Ortak alanlar'); s.satir('Giriş, hol, çekirdek, odalar',tr(zemin(z)[1].area+z['gecit'].area,1)+' m²','#eef1f4')
    s.bosluk(); s.baslik('Notlar')
    s.notlar(['Zemin kat yüksekliği 4,50 m. Hiçbir dükkanda derinlik cephenin 1,5 katını geçmiyor; ince uzun birim yok.',
      'Bitişik iki dükkan aradaki duvar kaldırılarak tek kiracıya verilebilir.','Mavi çizgi vitrin cephesi, kesikli çizgi üstteki konut bloğunun izi.',
      'Merdivenler zeminde doğrudan arka bahçeye tahliye ediliyor.'] if z['mod']=='8' else
      ['Zemin kat yüksekliği 4,50 m. Hiçbir dükkanda derinlik cephenin 1,5 katını geçmiyor; ince uzun birim yok.',
       'Bloğun altındaki D4, D5 ve D6 caddeden içeride kalıyor. Tabela ve aydınlatma avlu ağzında çözülmeli.','Mavi çizgi vitrin cephesi, kesikli çizgi üstteki konut bloğunun izi.','Merdivenler zeminde doğrudan arka bahçeye tahliye ediliyor.'])
    return s.f
CEP={'8':dict(D1='üç cephe',D2='yan yol + meydan',D3='yan yol',D4='yan yol',D5='meydan',D6='meydan',D7='meydan',D8='meydan'),
     '10':dict(D1='üç cephe',D2='yan yol + avlu',D3='yan yol',D4='avlu',D5='avlu',D6='avlu',D7='avlu',D8='avlu')}
def merdiven(ax,X,v0,a,b,duvar=True,f=None,u0=None,u1=None):
    """çekirdek gözü: güvenlik holü + çift kollu merdiven (uv)"""
    K=f or (lambda u0,w0,u1,w1:kutu(u0,w0,u1,w1)); u0=X-DER if u0 is None else u0; u1=X-DD-KOR if u1 is None else u1
    a,b=v0+a,v0+b; cokgen(ax,K(u0,a,u1,b),10,fc='#4a5056',ec='none'); cokgen(ax,K(u0+.2,a+.15,u1-1.65,b-.15),10.1,fc='#fff',ec='none'); cokgen(ax,K(u1-1.5,a+.15,u1-.15,b-.15),10.1,fc='#e9eef3',ec='none')
    m=(a+b)/2; n=int((u1-1.65-1.15-(u0+1.35))/.28)
    for i in range(n+1): cokgen(ax,K(u0+1.4+i*.28,a+.15,u0+1.4+i*.28+.01,b-.15),10.2,fc='none',ec='#8a9299',lw=.3)
    cokgen(ax,K(u0+1.4,m-.05,u0+1.4+n*.28,m+.05),10.3,fc='#4a5056',ec='none')
def asansor(ax,X,v0,f=None,zm=False,u0=None,u1=None):
    K=f or (lambda a,b,c,d:kutu(a,b,c,d)); u0=X-DER if u0 is None else u0; u1=X-DD-KOR if u1 is None else u1; a,b=v0+ASNS[0],v0+ASNS[1]
    cokgen(ax,K(u0,a,u1,b),10,fc='#4a5056',ec='none')
    cokgen(ax,K(u1-1.7,a+.15,u1+.05,b-.15),10.1,fc='#eef1f4',ec='none')
    for i in (0,1): 
        p=a+.15+i*2.0; q=K(u1-3.95,p,u1-1.9,p+1.9); cokgen(ax,q,10.1,fc='#fff',ec=INK,lw=.4)
        c=list(q.exterior.coords); ax.plot([c[0][0],c[2][0]],[c[0][1],c[2][1]],c=GRI,lw=.35,zorder=10.2); ax.plot([c[1][0],c[3][0]],[c[1][1],c[3][1]],c=GRI,lw=.35,zorder=10.2)
    if u1-4.1-(u0+.2)>.5: cokgen(ax,K(u0+.2,a+.15,u1-4.1,b-.15),10.1,fc='#e2e7ec',ec='none')

# ------------------------------------------------------------------ normal kat
ODA={
'A':dict(o=[('Salon',3.3,.25,8.3,4.25),('Mutfak',3.7,4.2,5.3,6.6),('E. yatak',.1,.25,3.2,4.25),('Yatak',5.4,4.35,8.3,7.8),('Hol',2.3,4.35,3.6,7.8),('',3.5,6.7,5.3,7.8),('Banyo',.1,4.35,2.2,6.5),('WC',.1,6.6,2.2,7.8)],
  k=[('h',7.9,2.5,3.5,-1),('h',4.3,2.35,3.15,-1),('v',2.25,5.2,6.0,-1),('v',2.25,6.85,7.6,-1),('v',5.35,6.8,7.6,1),('a',3.65,4.45,5.5)],p=[(.8,2.5),(3.9,7.5)],y=[(1.0,3.4),(5.2,7.0)],
  m=[('yatak',.7,.45,1.7,2.0),('yatak',6.0,4.5,1.4,1.9),('koltuk',6.9,.5,1.2,2.6),('tezgah',4.7,4.35,.6,2.2),('masa',3.7,2.9,1.5,.9),('kuvet',.15,4.4,1.5,.75),('klozet',.2,7.2,.55,.4)]),
'B':dict(o=[('Salon + mutfak',.1,.25,4.0,7.8),('E. yatak',4.1,.25,6.9,4.5),('Yatak',7.0,.25,9.5,4.5),('Hol',4.1,4.6,5.5,7.8),('',5.4,4.6,9.5,5.7),('Banyo',5.6,5.8,7.8,7.8),('WC',7.9,5.8,9.5,7.8)],
  k=[('h',7.9,4.3,5.3,-1),('v',4.05,4.9,5.8,-1),('h',4.55,5.9,6.7,-1),('h',4.55,7.2,8.0,-1),('h',5.75,6.3,7.1,1),('h',5.75,8.3,9.05,1)],p=[(.5,3.6),(4.7,6.4),(7.5,9.1)],y=[],
  m=[('yatak',4.3,.6,2.0,1.7),('yatak',8.1,.4,1.3,1.9),('koltuk',.2,.7,.95,2.6),('masa',1.6,3.9,1.0,1.5),('tezgah',.1,7.15,3.6,.6),('tezgah',.1,5.4,.6,1.8),('kuvet',5.65,7.0,1.6,.75),('klozet',8.6,7.2,.4,.55)]),
'C':dict(o=[('Salon',.1,.25,3.2,5.25),('Mutfak',.1,5.2,1.9,7.8),('Hol',1.85,5.2,3.2,7.8),('Yatak',3.3,.25,5.9,4.4),('',3.3,4.5,4.3,5.5),('dolap',4.4,4.5,5.9,5.5),('Banyo',3.3,5.6,5.9,7.8)],
  k=[('h',7.9,2.1,3.1,-1),('a',3.25,4.6,5.4),('h',4.45,3.4,4.2,-1),('h',5.55,3.4,4.2,1)],p=[(.4,3.0),(3.8,5.5)],y=[],
  m=[('yatak',3.75,.6,1.9,1.6),('koltuk',.2,.7,.95,2.4),('masa',1.9,3.7,.9,1.1),('tezgah',.1,5.3,.6,2.5),('kuvet',4.2,7.0,1.65,.75),('klozet',5.3,5.9,.55,.4)]),
'D':dict(o=[('Salon + mutfak',.1,.25,3.6,6.1),('Yatak',3.7,.25,6.5,3.85),('Hol',3.7,3.95,4.7,6.1),('Banyo',4.8,3.95,6.5,6.1)],
  k=[('h',6.2,3.75,4.65,-1),('h',3.9,3.8,4.6,-1),('v',4.75,4.6,5.4,1),('a',3.65,4.2,5.2)],p=[(.5,3.2),(4.2,6.0)],y=[],
  m=[('yatak',4.3,.6,1.9,1.6),('koltuk',.3,.6,.95,2.2),('masa',1.5,3.0,.9,1.2),('tezgah',.1,5.45,3.2,.6),('kuvet',4.9,5.3,1.55,.72),('klozet',5.95,4.1,.5,.4)])}
def net(t): return unary_union([box(*o[1:]) for o in ODA[t]['o']]).area
def daire_ciz(ax,d,z):
    t,a0,a1,tr_=d; w=a1-a0; ay=aynali(d,z); o=ODA[t]; UC=a0<.1 or a1>L-.1
    def M(a,b):
        a=w-a if ay else a; return (a0+a, b if tr_=='D' else DER-b)
    def R(a,b,c,e): p,q=M(a,b),M(c,e); return box(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]))
    sh=box(0,0,L,DER).buffer(-.25,join_style=2)
    D_=R(0,0,w,DD if tr_=='D' else DB); cokgen(ax,D_,2,fc='#3e454c',ec='none')
    for ad,*k in o['o']: cokgen(ax,R(*k).intersection(sh),3,fc='#fff' if ad not in('Banyo','WC') else '#eaf1f5',ec='none')
    for m,a,b,ww,hh in o['m']:
        cokgen(ax,R(a,b,a+ww,b+hh),3.4,fc='#f2f0ea' if m!='tezgah' else '#dcd8cd',ec='#a39c8c',lw=.35)
        if m=='yatak':
            if ww>1.45 or hh<1.9: cokgen(ax,R(a+.05,b+.1,a+.5,b+hh-.1) if ww>=1.6 else R(a+.1,b+.05,a+ww-.1,b+.5),3.5,fc='#fff',ec='#a39c8c',lw=.3)
    for k in o['k']:
        if k[0]=='h':
            _,b,p,q,y=k; cokgen(ax,R(p,b-.11,q,b+.11),4,fc='#fff',ec='none'); s0=M(p,b); s1=M(p,b+y*(q-p)); s2=M(q,b)
        else:
            _,a,p,q=k[:4]; y=k[4] if k[0]=='v' else 0; cokgen(ax,R(a-.11,p,a+.11,q),4,fc='#fff',ec='none'); s0=M(a,p); s1=M(a+y*(q-p),p); s2=M(a,q)
            if k[0]=='a': continue
        ax.plot([s0[0],s1[0]],[s0[1],s1[1]],c=INK,lw=.55,zorder=5); r=math.dist(s0,s1)
        A1=math.atan2(s1[1]-s0[1],s1[0]-s0[0]);A2=math.atan2(s2[1]-s0[1],s2[0]-s0[0]); df=(A2-A1+math.pi)%(2*math.pi)-math.pi; T_=np.linspace(A1,A1+df,14)
        ax.plot(s0[0]+r*np.cos(T_),s0[1]+r*np.sin(T_),c=GRI,lw=.35,zorder=5)
    for p,q in o['p']: g=R(p,.0,q,.25); cokgen(ax,g,4.5,fc='#fff',ec=C['cek'],lw=.6)
    if UC:
        ys=o['y'] or [(1.0,2.8)]
        for p,q in ys:
            x=0 if a0<.1 else L-.25; g=box(x,p if tr_=='D' else DER-q,x+.25,q if tr_=='D' else DER-p); cokgen(ax,g,4.5,fc='#fff',ec=C['cek'],lw=.6)
    a,b=BAL[t]; de=BDD if tr_=='D' else BDB; cokgen(ax,R(a,-de,b,0),1.8,fc='#eef0ea',ec=INK,lw=.5)
    for ad,*k in o['o']:
        if not ad or ad=='dolap': continue
        g=R(*k); al=g.area
        if ad=='Salon' and t=='A': xo=-.8
        else: xo=0
        c=g.centroid; yaz(ax,c.x+(xo if not ay else -xo),c.y,ad+('' if ad in('Hol','WC') else f'\n{tr(al,1)}'),5.3 if al>5 else 4.7,z=8,linespacing=1.15)
def p_kat(z,no):
    m=z['mod']; s=Pafta(no,f"{z['ad']} · Normal kat",f"1.–8. katlar aynı · {KD[m]}",125)
    ax=s.eks(9,76,312,212,125,L/2+.6,7.35); ds=daireler(m)
    cokgen(ax,box(0,0,L,DER),1,fc='#3e454c',ec=INK,lw=1); cokgen(ax,box(.25,DD+.05,L-.25,DD+KOR-.05),3,fc='#eef1f4',ec='none')
    for d in ds: daire_ciz(ax,d,z)
    KK=lambda u0,w0,u1,w1:box(w0,min(-u0,-u1),w1,max(-u0,-u1))
    for a,b in MERD:
        merdiven(ax,0,0,a,b,f=KK,u0=-DER,u1=-DD-KOR); cokgen(ax,box((a+b)/2-.5,DD+KOR-.05,(a+b)/2+.5,DD+KOR+.17),12,fc='#fff',ec=C['par'],lw=.5); cokgen(ax,box((a+b)/2-.45,DD+KOR+1.48,(a+b)/2+.45,DD+KOR+1.67),12,fc='#fff',ec=C['par'],lw=.5)
        yaz(ax,(a+b)/2,DD+KOR+.8,'YGH',5.2,z=14); cokgen(ax,box((a+b)/2-.6,DER-.25,(a+b)/2+.6,DER),12,fc='#fff',ec=C['cek'],lw=.6)
    asansor(ax,0,0,f=KK,u0=-DER,u1=-DD-KOR); yaz(ax,sum(ASNS)/2,DD+KOR+.8,'Asansör holü',5.2,z=14); yaz(ax,sum(ASNS)/2,DER-1.2,'Elektrik · şaft · çöp',5,z=14)
    yaz(ax,L/2,DD+KOR/2,'KORİDOR  1,50 m',6.2,z=14); 
    for x in (0,L-.25): cokgen(ax,box(x,DD+.35,x+.25,DD+KOR-.35),12,fc='#fff',ec=C['cek'],lw=.6)
    # ölçüler
    zd=-2.6
    for i,d in enumerate([d for d in ds if d[3]=='D']):
        olcu(ax,(d[1],zd),(d[2],zd),0,None,6.5); yaz(ax,(d[1]+d[2])/2,zd-1.35,f"No {i+1} · {TIP[d[0]][0]} · {tr(alan(d),1)} m²",7,weight='bold',z=20)
    olcu(ax,(0,zd-3),(L,zd-3),0,'36,00',7)
    yy=DER+2.4; xs=[0]
    for i,d in enumerate([d for d in ds if d[3]=='B']):
        olcu(ax,(d[1],yy),(d[2],yy),0,None,6.5); yaz(ax,(d[1]+d[2])/2,yy+1.6,f"No {len(DOGU[m])+i+1} · 1+1 · {tr(alan(d),1)} m²",7,weight='bold')
    for a,b in MERD+[ASNS]: olcu(ax,(a,yy),(b,yy),0,None,6.5)
    for a,b in ((0,DD),(DD,DD+KOR),(DD+KOR,DER)): olcu(ax,(L+1.1,a),(L+1.1,b),0,None,6.5)
    yaz(ax,L/2,-1.75,'ÖN (kuzeydoğu)  ·  Cadde, park ve çay yönü',7.5,color=GRI,weight='medium'); yaz(ax,L/2,DER+1.0,'ARKA (güneybatı)  ·  Komşu, 5,50 m',7.5,color=GRI,weight='medium')
    s.kuzey(296,60,90+TH); s.olcekcubuk(262,18,125,6)
    # alt tablo
    A=s.a; tip=[t for t in 'ABCD' if any(d[0]==t for d in ds)]; bl={b[1][0]:b[2] for b in balkonlar(z)}
    A.text(20,71,'Daire tipleri',fontsize=10,weight='bold',va='top')
    kol=[20,62,92,122,158,192,222]; H=['Tip','Oda','Kat başına','Emsal alanı (brüt)','Net kullanım','Balkon','Toplam adet']
    y=63
    for x,h in zip(kol,H): A.text(x,y,h,fontsize=7,color=GRI,va='top')
    A.plot([20,250],[y-4]*2,c=INK,lw=.6); y-=6.4
    for t in tip:
        n=sum(d[0]==t for d in ds); w=[d for d in ds if d[0]==t][0]
        for x,h in zip(kol,[{'A':'Ön köşe','B':'Ön ara','C':'Ön','D':'Arka'}[t],TIP[t][0].split()[0],str(n),tr(alan(w),1)+' m²',tr(net(t),1)+' m²',tr(bl[t],1)+' m²',str(n*NK)]): A.text(x,y,h,fontsize=8,va='top')
        A.plot([20,250],[y-4.6]*2,c=ACIK,lw=.35); y-=6.6
    o=ozet(z)
    for x,h in zip(kol,['Toplam','',str(len(ds)),tr(o['kat'],1)+' m²','','',str(o['n'])]): A.text(x,y,h,fontsize=8,va='top',weight='bold')
    alt=('Aynı kabukta 10 daire de olur: ön bant 6 × 6,00 m bölünür, tümü 1+1, 80 daire.' if m=='8' else 'Aynı kabukta 8 daire de olur: ön bant 4 × 2+1 bölünür (66–76 m²), 64 daire.')
    A.text(20,y-9,alt+' Çekirdek, dış duvar ve emsal değişmez.',fontsize=8,va='top',color='#3b4249')
    s.baslik('Kat bilançosu'); s.satir('Daireler (emsal)',tr(o['kat'],1)+' m²',C['kon']); s.satir('Koridor',tr(KOR*L,1)+' m²'); s.satir('Merdiven, asansör, şaft',tr((2*MER+ASN)*DB,1)+' m²'); s.satir('Kat brüt alanı',tr(DER*L,1)+' m²',kalin=True); s.satir('Emsal / brüt',f"%{tr(o['kat']/(DER*L)*100,0)}")
    s.bosluk(); s.baslik('Kurgu')
    n=['Arka dairelerin tümü 1+1; güneybatıya bakıyor, öğleden sonra güneş alıyor. Komşuyla arası 5,50 m.','İki korunumlu merdiven koridorun iki ucuna yakın; kapıları arasında 20 m var. Bodrum dahil yapı yüksekliği 30,50 m\'yi geçtiği için iki kaçış merdiveni öngörüldü.','20\'den fazla daire için iki asansör; biri sedye ölçüsünde olmalı.','YGH: yangın güvenlik holü. Banyo ve WC\'ler şaftla havalandırılır.']
    s.notlar((['Dört 2+1 daire ön cephede, cadde ve park yönünde; köşe daireler iki cepheli.'] if m=='8' else ['Altı 1+1 daire ön cephede, avlu ve park yönünde. 6,00 m aks: 3,10 m salon + 2,60 m yatak odası.'])+n)
    s.bosluk(); s.baslik('Daire büyüklüğü'); s.notlar(['Emsal, 8 katta kat başına yaklaşık 450 m² konuta izin veriyor. 8 dairede ortalama 56 m², 10 dairede 45 m² çıkar. 3+1 istenirse kat başına 4–5 daireye inmek gerekir.'])
    return s.f

# ------------------------------------------------------------------ bodrum
def p_bodrum(z,no):
    s=Pafta(no,f"{z['ad']} · Bodrum",'Otopark, sığınak, teknik alanlar',300); ax=s.eks(9,9,312,279,300,3,1.5); saha(ax,False); bd=z['bd']
    cokgen(ax,PARSEL,1,fc='#eceee9',ec=C['par'],lw=1.6); cokgen(ax,bd['B'],2,fc='#fff',ec=INK,lw=2); cokgen(ax,bd['yol'],2.2,fc='#eaecee',ec='none')
    cokgen(ax,RS,3,fc='#cfd3d6',ec=INK,lw=.5); cokgen(ax,RE,3,fc=C['ram'],ec=INK,lw=1)
    ih=ihtiyac(z); P=bd['park']; X,v0=z['X'],z['v0']; ck=unary_union(bd['cek']).centroid
    ens=sorted(range(len(P)),key=lambda i:P[i].centroid.distance(ck)); en={i for i in range(len(P)) if any(P[i] is e for e in bd['engelli'])}; ens=[i for i in ens if i not in en]; ev=set(ens[:max(3,ih['ev'])])
    for i,g in enumerate(P):
        cokgen(ax,g,4,fc='#bcd4ea' if i in en else '#cfe3c2' if i in ev else '#fff',ec='#6c757d',lw=.5); c=g.centroid; yaz(ax,c.x,c.y,str(i+1),5.5,color='#59616a')
    for a,g in bd['oda']:
        cokgen(ax,g,4,fc='#e8dcc8' if 'Sığ' in a else C['su'],ec=INK,lw=1.6); c=g.centroid
        yaz(ax,c.x+(0 if 'Sığ' in a else .5),c.y,(a.replace('Sığınak','SIĞINAK')+f' · {tr(g.area,0)} m²' if 'Sığ' in a else f'Su deposu\nmekanik\n{tr(g.area,0)} m²'),7 if 'Sığ' in a else 6,weight='bold',rotation=TH-90 if 'Sığ' in a else 0)
    for a,b in MERD: merdiven_ters(ax,_a,_a+5,v0+a,v0+b)
    asansor_ters(ax,_a,_a+5,v0+ASNS[0],v0+ASNS[1])
    cokgen(ax,zemin(z)[0].union(z['T']),12,fc='none',ec=C['kon2'],lw=.8,ls=(0,(5,3)))
    q=uv(YOLLAR[1][0]-10,(bd['c'][0]+bd['c'][1])/2); yaz(ax,*q,'sürüş yolu ≥ 5,70 m',6.2,rotation=TH,color=GRI)
    r=RE.centroid; yaz(ax,r.x,r.y,f'Rampa 5,80 × {tr(RV0-RV1,1)} m · %{tr(RAMPA_EGIM*100,0)} ▸',6.5,rotation=TH-90)
    s.kuzey(30,265); s.olcekcubuk(20,16,300)
    s.baslik('Otopark ihtiyacı'); hk=ih
    if z['mod']=='8': s.satir('48 daire < 80 m² (3 daireye 1)','16'); s.satir('16 daire 80–120 m² (2 daireye 1)','8')
    else: s.satir('80 daire < 80 m² (3 daireye 1)','27')
    s.satir(f"Dükkan {tr(ozet(z)['dukkan'],0)} m² (50 m²'ye 1)",str(ih['dukkan'])); s.satir('Gereken',str(ih['top']),kalin=True); s.satir('Çizilen',str(len(P)),kalin=True); s.satir('Daire başına, dükkan payı sonrası',tr((len(P)-ih['dukkan'])/ozet(z)['n'],2))
    s.satir('Engelli (3,50 m)',str(len(en)),'#bcd4ea'); s.satir('Elektrikli araç şarjlı',str(len(ev)),'#cfe3c2')
    s.bosluk(); s.baslik('Sığınak'); s.satir('Konut kişi kabulü',str(ih['kisi'])); s.satir("Ticaret (20 m²'ye 1 kişi)",str(ih['tkisi'])); s.satir('Gereken (kişi başı 1 m²)',f"{ih['siginak']} m²"); s.satir('Çizilen',tr(sig(bd),0)+' m²',kalin=True)
    s.bosluk(); s.baslik('Notlar')
    s.notlar([f"Bodrum {tr(bd['B'].area,0)} m². Cadde ve yan yoldan 3 m, komşudan 1 m içeride: otopark ön ve yan bahçe altına uzatıldı (Bursa BB İmar Yön. md. 23). Komşu sınırında iksa gerekir.",
       'Park yeri 2,50 × 5,00 m, kolon payı her üç araçta 0,60 m. Döşeme kotu −3,80.','Kişi sayısı kabulü: 1+1 için 2, 2+1 için 3. Sığınak Yönetmeliği\'nin güncel cetveliyle doğrulanmalı.'])
    return s.f
def sig(bd): return sum(g.area for a,g in bd['oda'] if 'Sığ' in a)
def merdiven_ters(ax,u0,u1,a,b):
    cokgen(ax,kutu(u0,a,u1,b),10,fc='#4a5056',ec='none'); cokgen(ax,kutu(u1-1.35,a+.15,u1-.15,b-.15),10.1,fc='#e9eef3',ec='none'); cokgen(ax,kutu(u0+.15,a+.15,u1-1.5,b-.15),10.1,fc='#fff',ec='none')
    for i in range(8): cokgen(ax,kutu(u0+.8+i*.28,a+.15,u0+.81+i*.28,b-.15),10.2,fc='none',ec='#8a9299',lw=.3)
def asansor_ters(ax,u0,u1,a,b):
    cokgen(ax,kutu(u0,a,u1,b),10,fc='#4a5056',ec='none'); cokgen(ax,kutu(u1-1.9,a+.15,u1,b-.15),10.1,fc='#e9eef3',ec='none')
    for i in (0,1): cokgen(ax,kutu(u0+.6,a+.15+2*i,u1-2.05,a+2.05+2*i),10.1,fc='#fff',ec=INK,lw=.4)

# ------------------------------------------------------------------ kesit
def p_kesit(z,no):
    s=Pafta(no,f"{z['ad']} · Kesit",'Arka komşudan caddeye, bloğa dik',250); X,v0=z['X'],z['v0']; c=v0+L/2; vk=c+5.5
    ks=lambda g:[(irot(q).bounds[0],irot(q).bounds[2]) for q in (lambda h:h.geoms if hasattr(h,'geoms') else [h])(g.intersection(LineString([uv(-70,vk),uv(80,vk)]))) if not q.is_empty]
    p0,p1=ks(PARSEL)[0]; ax=s.eks(9,40,312,240,250,(p0+p1)/2+2.9,10.5); x0,x1=ax.get_xlim()
    cokgen(ax,box(x0,-13,x1,0),1,fc='#e4dccb',ec='none'); ax.plot([x0,x1],[0,0],c=INK,lw=1.4,zorder=5)
    b0,b1=ks(z['bd']['B'])[0]; cokgen(ax,box(b0,BKOT-.5,b1,-.0),2,fc='#4a5056',ec='none'); cokgen(ax,box(b0+.35,BKOT,b1-.35,-.6),3,fc='#fff',ec='none')
    rk=[]
    dkk=ks(unary_union([g for _,g in z['dk']])); zz=ks(zemin(z)[0])
    if z['avlu'] is not None:      # arkada görünen kuzey kol
        w=[irot(g).bounds for a,g in z['dk'] if a in z['kuzey']]; cokgen(ax,box(X,0,max(b[2] for b in w),HZ),3,fc='#f1dccf',ec=GRI,lw=.6); yaz(ax,(X+max(b[2] for b in w))/2,2.2,'Avlu\n(arkada kuzey kol)',7)
    for a,b in zz: cokgen(ax,box(a,0,b,HZ),4,fc='#4a5056',ec='none'); 
    dB=[(a,b) for a,b in dkk]
    for a,b in zz: cokgen(ax,box(a+.25,.0,b-.25,HZ-.35),4.1,fc='#eef1f4',ec='none')
    for a,b in dB: cokgen(ax,box(a,.0,b-.25,HZ-.35),4.2,fc='#f6dccb',ec=INK,lw=.4); yaz(ax,(a+b)/2,2.1,'DÜKKAN',7.5,weight='bold')
    T0,T1=X-DER,X
    for k in range(NK):
        y=HZ+k*HN; cokgen(ax,box(T0,y,T1,y+HN),4,fc='#4a5056',ec='none')
        for a,b in ((T1-DD+.1,T1-.25),(T1-DD-KOR+.05,T1-DD-.1),(T0+.25,T0+DB-.1)): cokgen(ax,box(a,y+.0,b,y+HN-.2),4.1,fc='#fff' if b-a>2 else '#eef1f4',ec='none')
        yaz(ax,T1-DD/2,y+1.35,'2+1' if z['mod']=='8' else '1+1',7); yaz(ax,T0+DB/2,y+1.35,'1+1',7)
        cokgen(ax,box(T1,y-.2,T1+BDD,y),4,fc='#4a5056',ec='none'); cokgen(ax,box(T0-BDB,y-.2,T0,y),4,fc='#4a5056',ec='none')
        ax.plot([T1+BDD-.05]*2,[y,y+1.1],c=INK,lw=.6,zorder=5); ax.plot([T0-BDB+.05]*2,[y,y+1.1],c=INK,lw=.6,zorder=5)
    cokgen(ax,box(T0,BINA_H,T1,BINA_H+.0+.25),4,fc='#4a5056',ec='none'); cokgen(ax,box(T0,BINA_H,T0+.25,BINA_H+1.1),4,fc='#4a5056',ec='none'); cokgen(ax,box(T1-.25,BINA_H,T1,BINA_H+1.1),4,fc='#4a5056',ec='none')
    if z['avlu'] is None or True:
        for a,b in zz:
            if b<=T1+.1 and a>=T0-.1: continue
    kx=x1-5.2
    for k,t in [(BKOT,'Bodrum'),(0,'Zemin'),(HZ,'1. kat')]+[(HZ+i*HN,f'{i+1}. kat') for i in range(1,NK)]+[(BINA_H,'Çatı')]:
        ax.plot([T1+2,kx],[k,k],c=ACIK,lw=.35,zorder=1.5); yaz(ax,kx+.4,k+.15,('±' if k==0 else '+' if k>0 else '−')+tr(abs(k)),7,ha='left',va='bottom',weight='bold'); yaz(ax,kx+.4,k-.15,t,5.8,ha='left',va='top',color=GRI)
    for x,t in ((p0,'Parsel\nsınırı'),(p1,'Parsel\nsınırı')): ax.plot([x,x],[-6,33],c=C['par'],lw=.9,ls='-.',zorder=6); yaz(ax,x,34.2,t,6.5,color=C['par'])
    cek=ks(Y3)[0][1]; ax.plot([cek]*2,[0,31],c=C['cek'],lw=.8,ls='--',zorder=6); yaz(ax,cek,32,'10 m',6.5,color=C['cek'])
    olcu(ax,(T0,30.6),(T1,30.6),0,'15,60',7); olcu(ax,(T1,-1.5-6),(p1,-7.5),0,tr(p1-T1),7); olcu(ax,(p0,-7.5),(T0,-7.5),0,tr(T0-p0),7); olcu(ax,(T0,-7.5),(T1,-7.5),0,'15,60',7)
    olcu(ax,(T0-2.4,0),(T0-2.4,HZ),0,'4,50',7); olcu(ax,(T0-2.4,HZ),(T0-2.4,BINA_H),0,'8 × 3,00 = 24,00',7); olcu(ax,(T0-4.2,0),(T0-4.2,BINA_H),0,'28,50',7.5)
    yaz(ax,(b0+b1)/2,-2.2,'OTOPARK',8,weight='bold'); cokgen(ax,box(_a-.25,BKOT,_a,-.6),3.2,fc='#4a5056',ec='none'); yaz(ax,(b0+.35+_a-.25)/2,-2.2,'SIĞINAK',5.5,weight='bold');
    for x in [q for q in np.arange(T1+(9 if z['mod']=='8' else 20),cek-2,5.2)]:
        cokgen(ax,box(x-.12,0,x+.12,2.2),3,fc='#8d7a5e',ec='none'); ax.add_patch(Circle((x,3.6),1.9,fc=C['agac'],ec=C['agac2'],lw=.5,zorder=3))
    x=p1-3.2; cokgen(ax,box(x-.12,0,x+.12,2.2),3,fc='#8d7a5e',ec='none'); ax.add_patch(Circle((x,3.6),1.8,fc=C['agac'],ec=C['agac2'],lw=.5,zorder=3))
    s.olcekcubuk(20,24,250)
    s.a.text(20,36,'◂ GÜNEYBATI (komşu)',fontsize=8,color=GRI); s.a.text(314,36,'KUZEYDOĞU (cadde, park) ▸',fontsize=8,color=GRI,ha='right')
    s.baslik('Kotlar'); 
    for a,b in (('Zemin kat yüksekliği','4,50 m'),('Normal kat yüksekliği','3,00 m'),('Bina yüksekliği','28,50 m'),('Bodrum döşemesi','−3,80 m'),('Yapı yüksekliği (bodrum dahil)',tr(BINA_H-BKOT)+' m')): s.satir(a,b)
    s.bosluk(); s.baslik('Notlar'); s.notlar(['Arazi düz kabul edildi. Kaba uydu yükseklik verisinde parsel içi fark 1–2 m görünüyor; ±0,00 kotu plankoteyle belirlenmeli.',
      'Kat yükseklikleri yönetmelik üst sınırlarının altında: zeminde 4,50 m, konutta 3,60 m.','Nilüfer Çayı yakın. Yeraltı suyu bodrum maliyetini doğrudan etkiler; zemin etüdü bodrum kararından önce alınmalı.'])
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
    if z['avlu'] is not None: G(z['avlu'],.7,fc=C['avlu'],ec='#d4bb8d',lw=.4)
    if oyol is not None:
        G(oyol,.71,fc='#d9dcdf',ec='none')
        for g in yer: G(g,.72,fc='#fff',ec='#9aa1a7',lw=.3)
    for g in ys: G(g,.75,fc=C['yesil'],ec='none')
    G(RE.difference(z['T']),.8,fc='#9aa1a7',ec=INK,lw=.3)
    # gölge (21 Mart 10:00 yönünde yumuşak)
    for g,h in [(q,HZ) for _,q in z['dk']]+[(z['T'],BINA_H)]: G(golge(g,h*.55,*gunes(80,10)).intersection(W),.9,fc='#2b333a',ec='none',alpha=.10)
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
    zs=lambda x,y:(3 if der(x,y)<td else 12)+(der(x,y)+80)/200
    for x,y in z['agac']: agc(x,y,zs(x,y))
    B=[g for _,g in z['dk']]+[z['gecit'],zemin(z)[1]]
    B=[q for g in B for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.area>1]
    for g in sorted(B,key=lambda g:der(g.centroid.x,g.centroid.y)): prizma(g,0,HZ,'#e3a17c',4+(der(g.centroid.x,g.centroid.y)+80)/200,cati='#efc6ae',cizgi=vit)
    prizma(z['T'],HZ,BINA_H,'#d7e0ea',10,cati='#eef2f6',cizgi=pen)
    X,v0=z['X'],z['v0']
    for bl,dd,_ in balkonlar(z):
        c0=irot(bl).bounds; on=(dd[3]=='D')
        if not on: continue
        for f in range(NK):
            h=HZ+f*HN; g=bl; zq=11+f*.02+(der(bl.centroid.x,bl.centroid.y)+80)/20000
            prizma(g,h-.15,h+1.0,'#f7f8f9',zq,cati='#ffffff')
    prizma(kutu(X-DER+1,v0+ASNS[0],X-DD-KOR,v0+ASNS[1]),BINA_H,BINA_H+2.6,'#b9c6d3',11.8,cati='#dfe6ed')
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
def golgeler(z,gun,sa):
    r=[golge(z['T'],BINA_H,*gunes(gun,sa))]+[golge(q,HZ,*gunes(gun,sa)) for _,g in z['dk'] for q in (g.geoms if hasattr(g,'geoms') else [g])]
    return unary_union(r)
def p_golge(no):
    s=Pafta(no,'Gölge çalışması','Güneş saati ile'); G=[(355,'21 Aralık'),(80,'21 Mart')]; SA=(10,12,14); sira=0
    for j,z in enumerate((V1,V2)):
        Z=zemin(z)[0].union(z['T'])
        for g,(gun,ga) in enumerate(G):
            for i,sa in enumerate(SA):
                x=10+i*51.5+j*156; y=14+(1-g)*136
                ax=s.eks(x,y+4,50.5,122,1700,2,18); saha(ax,False,True); cokgen(ax,PARSEL,1,fc='#fff',ec=C['par'],lw=.9)
                if z['avlu'] is not None: cokgen(ax,z['avlu'],1.2,fc=C['avlu'],ec='none')
                sh=golgeler(z,gun,sa).difference(Z); W=box(*[ax.get_xlim()[0],ax.get_ylim()[0],ax.get_xlim()[1],ax.get_ylim()[1]])
                cokgen(ax,sh.intersection(W),2,fc='#28323b',ec='none',alpha=.42); cokgen(ax,Z,3,fc=C['dk'],ec=INK,lw=.5); cokgen(ax,z['T'],4,fc=C['kon'],ec=INK,lw=.8)
                ax.text(.04,.975,f'{ga} · {sa}:00',transform=ax.transAxes,fontsize=7.5,weight='bold',va='top',zorder=30)
    s.a.text(10,284,'Vaziyet 1',fontsize=9,weight='bold',va='top'); s.a.text(166,284,'Vaziyet 2',fontsize=9,weight='bold',va='top')
    s.baslik('Avluda güneş alan alan (Vaziyet 2)')
    for gun,ga in G:
        for sa in (9,10,11,12,13,14): 
            y=1-golgeler(V2,gun,sa).intersection(V2['avlu']).area/V2['avlu'].area; AV[(gun,sa)]=y; s.satir(f'{ga} {sa}:00',f'%{tr(y*100,0)}')
    s.bosluk(); s.baslik('Okuma')
    s.notlar(['Blok arkada, güneybatıda durduğu için avluyu öğleden sonra gölgeliyor. Martta sabah avlunun dörtte üçü güneşli, öğlen üçte biri. Aralıkta en çok %37.',
      'Ön cephedeki daireler (kuzeydoğu) 21 Aralık\'ta saat 9\'a, 21 Mart\'ta 10\'a kadar doğrudan güneş alıyor. Arka cephe (güneybatı) kışın 10\'dan gün batımına kadar güneşli.',
      'Gölge çoğunlukla kendi ön alanımıza ve kuzeydeki komşuya düşüyor.','Çevre binalar hesaba katılmadı.'])
    return s.f
AV={}

# ------------------------------------------------------------------ özet, hesap, kabuller
def tablo(s,x,y,kol,sat,b=8,ad=7.2,kalin=(),gen=None):
    A=s.a
    for i,r in enumerate(sat):
        nl=max(str(c).count('\n') for c in r)
        for (k,h),c in zip(kol,r): A.text(x+k,y,c,fontsize=b if i else 7.5,va='top',ha=h,weight='bold' if i==0 or i in kalin else 'normal',color=INK,linespacing=1.35)
        hh=ad+nl*b*.48; A.plot([x,x+(gen or kol[-1][0])],[y-hh+2.0]*2,c=INK if i==0 else ACIK,lw=.7 if i==0 else .35); y-=hh
    return y
def p_ozet():
    s=Pafta(1,'Vaziyet etüdü','İki seçenek, aynı emsal, aynı blok')
    for z,x in ((V1,9),(V2,165)):
        ax=s.eks(x,128,156,152,560,0,4); pr=akson(ax,z); s.a.text(x+6,282,z['ad'],fontsize=13,weight='bold',va='top'); s.a.text(x+6,275,'Blok arkada, L dükkan, önde açık otopark' if z is V1 else 'Blok arkada, U dükkan, önde avlu',fontsize=8.5,color=GRI,va='top')
    a,b=ozet(V1),ozet(V2); A1,A2=(zemin(V1)[0],zemin(V2)[0]); i1,i2=ihtiyac(V1),ihtiyac(V2)
    f=lambda o:f"{o['n']} daire" 
    mn=lambda z:f"8 adet, {tr(ozet(z)['dukkan'],0)} m² ({tr(min(g.area for _,g in z['dk']),0)}–{tr(max(g.area for _,g in z['dk']),0)} m²)"
    cl=LineString([Q[i%13] for i in range(11,16)]); ms=lambda z:tr(z['T'].distance(cl),1)+' m'
    sat=[['','Vaziyet 1','Vaziyet 2'],
     ['Dükkan',mn(V1),mn(V2)],
     ['Daire',"64 (kat başına 8): 32 × 2+1, 32 × 1+1","80 (kat başına 10): tümü 1+1"],
     ['Toplam emsal / hak edilen',f"{tr(a['top'],0)} / {tr(EMSAL,0)} m²",f"{tr(b['top'],0)} / {tr(EMSAL,0)} m²"],
     ['Bodrum otoparkı / gereken',f"{len(V1['bd']['park'])} / {i1['top']}, ayrıca önde {len(acik_oto(V1)[0])} açık",f"{len(V2['bd']['park'])} / {i2['top']}"],
     ['Dükkanların baktığı yer','4 birim yan yol boyunca, 4 birim ön meydana','3 birim yan yol boyunca, 5 birim avluya'],
     ['Konutun caddeye mesafesi',ms(V1),ms(V2)],
     ['Güçlü yanı','Müşteri aracıyla dükkanın önüne gelir','Araçsız, korunaklı avlu; kafe ve restoran için uygun'],
     ['Zayıf yanı','Meydandaki 4 dükkan caddeden 28–42 m içeride','Avludaki 5 dükkan 27–38 m içeride; kışın avlu gölgeli']]
    tablo(s,16,122,[(0,'left'),(62,'left'),(176,'left')],sat,8.8,9.8,gen=296)
    s.baslik('Sonuç')
    s.notlar(['Blok çekmelerden sonra arkaya, güneybatı komşu sınırına paralel oturdu (5,50 m). Dükkan kolları yan yolu ve kuzey sınırını izliyor. Emsal iki vaziyette de tam kullanılıyor.',
      'Önerim Vaziyet 1. Blok geriye çekilince dükkanlar caddeden uzaklaşıyor; önlerindeki açık otopark bunu dengeliyor.',
      'Ön cephe kuzeydoğuya baktığı için kışın az güneş alıyor. Büyük daireler güneşli arka cepheye de alınabilir; bu kez manzara yerine 5,50 m ötedeki komşuya bakar.',
      'Blok ikisinde de 15,60 × 36,00 m; 8 ve 10 daireli plan iki vaziyete de oturuyor.'])
    s.bosluk(); s.baslik('Bu emsalin söylediği')
    s.notlar(['4.215 m² emsalden dükkanlar çıkınca kat başına yaklaşık 450 m² konut kalıyor. 8 dairede ortalama 56 m², 10 dairede 45 m². 8–10 daire hedefi 1+1 ve kompakt 2+1 demek; 3+1 sığmaz.'])
    s.bosluk(); s.baslik('Önce netleşmesi gerekenler')
    s.notlar(['1. Komşu mesafesi: planda 3 m açıkça yazıyor mu? Yazmıyorsa 9 katta 5,50 m gerekir. Çizimler ikisine de uyuyor.','2. Kuzeybatıdaki yolun plandaki statüsü (rampa girişi oradan).','3. Plan notlarında asgari daire büyüklüğü veya ticaret oranı şartı olup olmadığı.'])
    s.bosluk(); s.baslik('Paftalar'); s.notlar(['02 Parsel · 03–07 Vaziyet 1 · 08–12 Vaziyet 2 · 13 Gölge · 14 Alan hesabı · 15 Kabuller'])
    return s.f
def p_hesap(no):
    s=Pafta(no,'Alan ve emsal hesabı','Çizimden ölçülen değerler'); y0=280
    for z,x in ((V1,18),(V2,172)):
        o=ozet(z); y=y0; s.a.text(x,y,z['ad'],fontsize=12,weight='bold',va='top'); y-=9
        s.a.text(x,y,'Emsale giren',fontsize=8.5,weight='bold',va='top',color=C['kon2']); y-=6
        sat=[['Kalem','Alan (m²)']]+[[f"{a.split()[0]}  ({CEP[z['mod']][a.split()[0]]})",tr(g.area,1)] for a,g in z['dk']]+[['Dükkan toplamı',tr(o['dukkan'],1)]]+[[f'{TIP[t][0]}: {n} × {NK} kat × {tr(w,1)}',tr(n*NK*w,1)] for t,n,w in [(t,sum(d[0]==t for d in daireler(z['mod'])),[alan(d) for d in daireler(z['mod']) if d[0]==t][0]) for t in 'ABCD' if any(d[0]==t for d in daireler(z['mod']))]]+[['Konut toplamı',tr(o['kat']*NK,1)],['Toplam emsal',tr(o['top'],1)],['Hak edilen (3.372,09 × 1,25)',tr(EMSAL,1)],['Kalan',tr(o['kalan'],1)]]
        n=len(sat); y=tablo(s,x,y,[(0,'left'),(136,'right')],sat,8,6.6,(9,n-4,n-3)); y-=4
        s.a.text(x,y,'Emsal harici (%30 sınırı içinde sayılanlar)',fontsize=8.5,weight='bold',va='top',color=C['kon2']); y-=6
        bal=sum(b[2] for b in balkonlar(z))*NK; kor=KOR*L*NK; ck=(2*MER+ASN)*DB*NK; zg=zemin(z)[1].area+z['gecit'].area; top=bal+kor+ck+zg; z['har']=top
        y=tablo(s,x,y,[(0,'left'),(136,'right')],[['Kalem','Alan (m²)'],['Balkonlar',tr(bal,1)],['Kat koridorları',tr(kor,1)],['Merdiven, asansör, şaft',tr(ck,1)],['Zemin giriş, hol, ortak odalar',tr(zg,1)],['Toplam',tr(top,1)],['Sınır: emsalin %30\'u',tr(EMSAL*.3,1)]],8,6.6,(5,)); y-=4
        s.a.text(x,y,'İnşaat alanı',fontsize=8.5,weight='bold',va='top',color=C['kon2']); y-=6
        bb=z['bd']['B'].area; tablo(s,x,y,[(0,'left'),(136,'right')],[['Kalem','Alan (m²)'],['Zemin üstü (emsal + harici)',tr(o['top']+top,0)],['Bodrum',tr(bb,0)],['Toplam inşaat alanı',tr(o['top']+top+bb,0)]],8,6.6,(3,))
    s.baslik('Otomatik kontroller')
    for z in (V1,V2):
        for a,k in kontrol(z)+[('Emsal harici ≤ %30',z['har']<=EMSAL*.3),('Otopark ≥ gereken',len(z['bd']['park'])>=ihtiyac(z)['top']),('Sığınak ≥ gereken',sig(z['bd'])>=ihtiyac(z)['siginak'])]:
            assert k,a
            s.satir(('V1  ' if z is V1 else 'V2  ')+a.replace('Zemin kat 3 m / 5 m / 10 m hatları içinde','Zemin kat çekmeler içinde').replace('Konut bloğu kat başına +0,50 m artışlı hat içinde','Blok, artışlı çekme içinde').replace('4215.11','4.215,11'),'uygun')
    s.bosluk(); s.baslik('Not'); s.notlar(['Bodrumdaki otopark, sığınak ve teknik alanlar zorunlu ihtiyacı aştığı ölçüde emsal harici sayılmayabilir. Fazla otoparkın durumu belediyeyle görüşülmeli.','Balkonlar bu yüzden küçük tutuldu. İkinci (yangın) merdiveni sınır dışında sayılırsa yaklaşık 130 m² ek balkon alanı açılır; belediyeye sorulmalı.','2+1 ara dairenin brüt alanı balkonla 80 m²\'yi geçtiği için otoparkta üst dilimden hesaplandı.'])
    return s.f
def p_kabul(no):
    s=Pafta(no,'Kabuller ve teyit listesi','Ruhsat projesinden önce kapatılacak konular')
    D='Doğrulandı'; I='İkincil kaynaktan'; T='Teyit gerekli'
    sat=[['Konu','Çizimde alınan','Durum','Kimden / nereden'],
     ['Emsal 1,25 ve 9 kat','Emsal 4.215,11 m², zemin + 8','Sizin verdiğiniz','Güncel imar durumu belgesi'],
     ['Çekmeler 10 / 5 / 3 m','Verdiğiniz gibi; blok komşudan en az 5,50 m','Sizin verdiğiniz','İmar durumu, plan notları'],
     ['4 kat üstü +0,50 m / kat','Blok bu kurala da uyuyor',I,'PAİY md. 23, Nilüfer Belediyesi'],
     ['Kuzeybatı yolu','5 m çekme, otopark girişi buradan',T,'1/1000 uygulama imar planı'],
     ['Parsel köşeleri','KML, yaklaşık 1 m yuvarlama',T,'LİHKAB veya kadastro aplikasyonu'],
     ['Arazi kotu','Düz, ±0,00 = cadde kotu',T,'Harita mühendisi, plankote ve yol kotu'],
     ['Asgari daire büyüklüğü, ticaret oranı','Sınır yok sayıldı',T,'Plan notları'],
     ['Emsal harici %30','Balkon, koridor, tüm çekirdek içinde sayıldı',I,'PAİY md. 5/8 ve 22'],
     ['Otopark: 80 m² altı 3 daireye 1,\n80–120 m² 2 daireye 1, dükkan 50 m²\'ye 1','V1 37, V2 40 araç',I,'Otopark Yönetmeliği Ek-1'],
     ['Otopark rampası','%17 eğim, 5,80 m genişlik (sınır %20 ve 2,75 m)',I,'Otopark Yönetmeliği'],
     ['Öndeki açık otopark (Vaziyet 1)','24 araç, girişi Odunluk Caddesi\'nden',T,'Nilüfer Belediyesi, UKOME giriş izni'],
     ['Bodrumun bahçe altına uzaması','Yollardan 3 m, komşudan 1 m',I,'Bursa BB İmar Yönetmeliği md. 23'],
     ['Sığınak','1+1 için 2, 2+1 için 3 kişi; kişi başı 1 m²',T,'Sığınak Yönetmeliği (7.11.2025 değişikliği)'],
     ['İki korunumlu merdiven, YGH','Kapılar arası 20 m',T,'Yangın Yönetmeliği md. 48, yangın danışmanı'],
     ['İki asansör','Biri sedye ölçüsünde',I,'PAİY md. 34'],
     ['Balkon çıkması','Önde 1,20 m, arkada 1,00 m',I,'PAİY md. 41 (yol cephesinde en çok 1,50 m)'],
     ['Taşıyıcı sistem','Çizilmedi; bodrumda kolon payı bırakıldı',T,'Statik proje, zemin etüdü'],
     ['Trafo ve doğalgaz','Yer ayrılmadı',T,'UEDAŞ ve Bursagaz görüşü']]
    tablo(s,16,280,[(0,'left'),(80,'left'),(176,'left'),(216,'left')],sat,7.9,13.4,gen=296)
    s.baslik('Durum ne demek'); s.notlar(['PAİY: Planlı Alanlar İmar Yönetmeliği.','İkincil kaynaktan: kural, yönetmeliği aktaran kaynaklardan alındı. Resmî metin bu çalışmada açılamadığı için madde madde okunmadı.','Teyit gerekli: çizimde makul bir kabul yapıldı, dayanağı doğrulanmadı.'])
    s.bosluk(); s.baslik('Sıradaki adımlar'); s.notlar(['1. Güncel imar durumu ve plan notlarını alın.','2. Aplikasyon krokisi ve plankoteyi çizdirin; DXF aynı koordinat sisteminde (ITRF96 TM30), üst üste gelir.','3. Vaziyet ve kat planı seçimini yapın.','4. Zemin etüdüyle bodrum kararını kesinleştirin.'])
    return s.f
def main(cikti='4632-9-vaziyet-etudu.pdf',png=None):
    for z in (V1,V2): z['bd']=bodrum_tam(z)
    # ağaç konumları için bir kez bahçe çiz
    for z in (V1,V2): f,a=plt.subplots(); a.olc=300; bahce(z,a); plt.close(f)
    F=[p_ozet,p_parsel]
    for z,n in ((V1,3),(V2,8)): F+=[lambda z=z,n=n:p_vaziyet(z,n),lambda z=z,n=n:p_zemin(z,n+1),lambda z=z,n=n:p_kat(z,n+2),lambda z=z,n=n:p_bodrum(z,n+3),lambda z=z,n=n:p_kesit(z,n+4)]
    F+=[lambda:p_golge(13),lambda:p_hesap(14),lambda:p_kabul(15)]
    sec=[int(x) for x in os.environ.get('PAFTA','').split(',') if x]
    with PdfPages(cikti) as P:
        for i,f in enumerate(F,1):
            if sec and i not in sec: continue
            g=f(); P.savefig(g,dpi=200)
            if png: g.savefig(f'{png}/p{i:02d}.png',dpi=95)
            plt.close(g)
        d=P.infodict(); d['Title']='4632 ada 9 parsel vaziyet etüdü'
    print({k:round(v,2) for k,v in AV.items()})
if __name__=='__main__': main(png=sys.argv[1] if len(sys.argv)>1 else None)
