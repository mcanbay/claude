"""Reklam filmi kurgusu: render katmanları + çizilen çizgi + yazılar.
python kurgu.py KOK CIKTI kare|a-b[:adım]   (KOK altında: rk/, prs/, vo/, cizgi.pkl, gun/, gece/)"""
import sys,os,json,math,pickle,glob,functools,numpy as np,cairo
import OpenImageIO as oi;from PIL import Image
from scipy import ndimage as nd
KOK,OUT,KR=sys.argv[1:4];W,H=1920,1080;FPS=24;oi.attribute('threads',1)
KG=np.array((232,225,214),'f4')/255;INK=(.13,.17,.26);CZ=(.80,.33,.12);AMB=(1.0,.66,.30)
# --- zaman çizelgesi (kare)
A0=104;AR=168;MK=228;DR=192;SAL,HAV,BAH=84,66,84;PEN,CAD,SON=112,132,170
G=[('cizgi',A0,0),('arazi',AR,0),('maket',MK+DR,14),('salon',SAL,10),('havuz',HAV,10),('bahce',BAH,10),('pencere',PEN,16),('cadde',CAD,14),('son',SON,30)]
BAS={};t=0
for a,n,x in G:t-=x;BAS[a]=t;t+=n
TOP=t
clamp=lambda t,a=0.,b=1.:min(b,max(a,t));sm=lambda t:clamp(t)**2*(3-2*clamp(t));ara=lambda f,a,b:clamp((f-a)/(b-a));ysm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
srgb=lambda r:np.where(r<.0031308,r*12.92,1.055*np.clip(r,1e-9,None)**(1/2.4)-.055)
C=pickle.load(open(KOK+'/cizgi.pkl','rb'));KA=np.array(json.load(open(KOK+'/prs/arazi_kam.json')));KM=np.array(json.load(open(KOK+'/prs/maket_kam.json')))
rg=np.random.default_rng(3);yy,xx=np.mgrid[0:H,0:W].astype('f4')
def gurultu(s,seed,o=5):
    r=np.random.default_rng(seed);O=np.zeros((H,W),'f4');T=0
    for i in range(o):
        k=s/2**i;a=r.random((int(H/k)+4,int(W/k)+4)).astype('f4');O+=nd.map_coordinates(a,[yy/k+1,xx/k+1],order=1)*.6**i;T+=.6**i
    return O/T
@functools.lru_cache(4)
def gur(s,seed):return gurultu(s,seed)
@functools.lru_cache(1)
def doku():   # kâğıt dokusu
    r=np.random.default_rng(9);a=nd.gaussian_filter(r.standard_normal((H,W)).astype('f4'),1.1);b=nd.gaussian_filter(r.standard_normal((H,W)).astype('f4'),(.8,5));c=gur(420,8)-.5;return (1+.020*a/a.std()*.7+.010*b/b.std()+.035*c)[...,None]
VG=(1-.10*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)**1.4*.5)[...,None]
@functools.lru_cache(6)
def exr(fn):
    i=oi.ImageInput.open(fn);k=0;K={}
    while i.seek_subimage(k,0):
        n=i.spec().channelnames[0]
        for q in('Combined','Depth','Normal'):
            if '.'+q+'.' in n:K[q]=i.read_image(k,0,0,i.spec().nchannels,oi.FLOAT)
        k+=1
    i.close()
    if K['Combined'].shape[1]!=W:K={q:np.asarray(v).repeat(W//v.shape[1],0).repeat(W//v.shape[1],1) for q,v in K.items()}
    c=K['Combined'];d={'rgb':srgb(np.clip(c[...,:3],0,None)),'a':c[...,3],'z':K['Depth'].reshape(H,W)}
    if 'Normal' in K:d['n']=K['Normal']
    return d
def jpg(fn):
    im=Image.open(fn).convert('RGB');im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS);return np.asarray(im,'f4')/255
class Tuval:
    def __init__(s):s.s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);s.c=cairo.Context(s.s);s.c.set_line_cap(cairo.LINE_CAP_ROUND);s.c.set_line_join(cairo.LINE_JOIN_ROUND)
    def cizgi(s,P,w,r,a=1.):
        if len(P)<2 or a<=0:return
        s.c.set_source_rgba(*r,a);s.c.set_line_width(w);s.c.move_to(*P[0]);[s.c.line_to(*p) for p in P[1:]];s.c.stroke()
    def nokta(s,p,r,k,a=1.):s.c.set_source_rgba(*k,a);s.c.arc(p[0],p[1],r,0,7);s.c.fill()
    def yazi(s,t,x,y,b,r,a=1.,font='Inter Display',kal=cairo.FONT_WEIGHT_NORMAL,ara=0,hiza=.5,ilerle=1.,cep=None):
        c=s.c;c.select_font_face(font,cairo.FONT_SLANT_NORMAL,kal);c.set_font_size(b);w=[c.text_extents(q).x_advance+ara for q in t];X=x-hiza*(sum(w)-ara);n=len(t)
        for i,q in enumerate(t):
            k=sm(ilerle*(n+6)/6-i/6) if ilerle<1 else 1
            if k>0 and cep:c.move_to(X,y);c.text_path(q);c.set_source_rgba(*cep,.16*a*k);[(c.set_line_width(v),c.stroke_preserve()) for v in(34,26,18,12,7)];c.new_path()
            if k>0:c.set_source_rgba(*r,a*k);c.move_to(X,y+(1-k)*b*.12);c.show_text(q)
            X+=w[i]
    def dizi(s):s.s.flush();a=np.ndarray((H,W,4),'u1',s.s.get_data()).astype('f4')/255;return a[...,2::-1],a[...,3:]
    def bindir(s,im,mask=None):
        r,a=s.dizi()
        if mask is not None:r,a=r*mask[...,None],a*mask[...,None]
        return im*(1-a)+r
def kes_uz(P,u):   # çoklu çizginin 0..u oranı
    if u>=1:return P
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];L=d[-1]*u;i=int(np.searchsorted(d,L));
    if i<1:return P[:1]
    q=(L-d[i-1])/max(d[i]-d[i-1],1e-9);return np.r_[P[:i],[P[i-1]+(P[i]-P[i-1])*q]]
def izdus(M,P):
    q=np.c_[P,np.ones(len(P))]@M.T;w=q[:,3];return np.c_[(q[:,0]/w+1)*W/2,(1-q[:,1]/w)*H/2],w
def dunya(M,z):   # piksel -> dünya konumu
    A=M[[0,1,3]];iv=np.linalg.inv(A[:,:3]);nx=(xx+.5)/W*2-1;ny=1-(yy+.5)/H*2;B=np.stack([nx*z-A[0,3],ny*z-A[1,3],z-A[2,3]],-1);return (B@iv.T.astype('f4')).astype('f4')
def ufuk(f):
    d=exr(f'{KOK}/rk/arazi/{f:04d}.exr');a=d['a']>.5;y=np.where(a.any(0),a.argmax(0),H).astype('f4');return nd.gaussian_filter1d(y,1.6)
def kagit():return np.broadcast_to(KG,(H,W,3))*doku()
def buyut(im,k,cx=.5,cy=.5):
    if abs(k-1)<1e-4:return im
    c=Image.fromarray((np.clip(im,0,1)*255).astype('u1'));w,h=W/k,H/k;x,y=(W-w)*cx,(H-h)*cy;return np.asarray(c.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)),'f4')/255
# ------------------------------------------------------------------ sahneler
def s_cizgi(f):
    d=exr(f'{KOK}/rk/arazi/0000.exr');y=ufuk(0);im=kagit();P=np.c_[np.arange(0,W,2.),y[::2]]
    # ilk kare: tek nokta; sonra gerçek Uludağ silueti
    u=ara(f,12,86);u=.5*u+.5*sm(u);k=ara(f,58,A0)
    if k>0:   # arazi çizgiden aşağı mürekkep gibi iner
        m=ysm((k*1.5*H*.9-(yy-y[None])-(gur(150,4)-.5)*420)/170)*(yy>y[None]-1)*sm(k*3);im=im*(1-m[...,None])+d['rgb']*doku()*m[...,None]
    t=Tuval();Q=kes_uz(P[100:],u);t.cizgi(Q,4.2,CZ);t.cizgi(kes_uz(P[:101][::-1],sm(ara(f,12,50))),4.2,CZ);h=Q[-1]
    if f<96:t.nokta(h,5.5+1.2*math.sin(f*.5) if u<1 else 5.5*(1-ara(f,86,95)),CZ,clamp(f/7))
    return t.bindir(im)*VG*1.04
def s_arazi(f):
    d=exr(f'{KOK}/rk/arazi/{f:04d}.exr');a=d['a'][...,None];M=KA[f];g=np.clip((yy/(H*.36)),0,1)[...,None]
    mv=sm(ara(f,8,60));gok=KG*(1-.0*g)*(1-mv*(1-g)*.5)+np.array((.62,.72,.80))*mv*(1-g)*.5;im=d['rgb']*a+gok*(1-a)
    # uzaklık pusu
    z=np.where(d['a']>.5,d['z'],60.);p=(1-np.exp(-np.maximum(z-9,0)/38))[...,None]*mv*.55;im=im*(1-p*a)+np.array((.80,.83,.84))*p*a;im=im*doku();t=Tuval()
    if f<70:t.cizgi(np.c_[np.arange(0,W,2.),ufuk(f)[::2]],4.2-1.5*ara(f,20,70),CZ,1-sm(ara(f,30,66)))
    # yollar: kâğıda dönerken mürekkep
    k=sm(ara(f,96,140))
    if k>0:
        for s,c in C['yollar']:
            P,w=izdus(M,c*np.array([.001,.001,.0017])+(0,0,.004))
            if w.min()>.05 and (np.abs(P-(W/2,H/2)).min(0)<(1400,900)).all():t.cizgi(P,{'motorway':4.5,'primary':3.6,'secondary':3.,'tertiary':2.4}.get(s,1.5),INK,.62*k*(1-ara(f,146,164)))
    # rota
    u=ara(f,40,122);u=1-(1-u)**2.1
    if u>0:
        P,w=izdus(M,kes_uz(C['rota'],u)*np.array([.001,.001,.0017])+(0,0,.006));ok=w>.08;P=P[ok]
        if len(P)>1:t.cizgi(P,11,(1,.97,.92),.55);t.cizgi(P,5.6,CZ);t.nokta(P[-1],10,(1,.97,.92),.8);t.nokta(P[-1],7,CZ)
    u=ara(f,121,152)
    if u>0:   # çizgi, resmi parsel sınırını dolaşır
        P,w=izdus(M,kes_uz(C['parsel'],sm(u))*np.array([.001,.001,.0017]));t.cizgi(P,9,(1,.97,.92),.6);t.cizgi(P,4.6,CZ)
        if u<1:t.nokta(P[-1],10,(1,.97,.92),.8);t.nokta(P[-1],7,CZ)
    return baslik(t.bindir(im),f)*VG*1.04
def baslik(im,f):   # yer yazısı: haritadan makete kesintisiz geçer
    y=ara(f,124,152);a=1-sm(ara(f,190,202))
    if y<=0 or a<=0:return im
    t=Tuval();k=tuple(KG*.96);t.yazi('DOĞANKÖY MAHALLESİ',112,150,46,INK,a,ara=10,hiza=0,ilerle=y,cep=k);t.yazi('7500 ada 5 parsel  ·  Nilüfer / Bursa',114,196,27,INK,.85*a,ara=2.5,hiza=0,ilerle=ara(f,132,158),cep=k);return t.bindir(im)
@functools.lru_cache(1)
def plan_sira():
    O=[]
    for k,c in C['plan']:
        L=np.hypot(*np.diff(c,axis=0).T).sum();x=clamp((c[0,0]-15)/125);b,s={'yol':(-2,30),'parsel':(4,34),'havuz':(22,16)}.get(k,(16+x*22,min(14,4+L*.8)));O.append((k,np.c_[c,np.full(len(c),.03)],b,s))
    return O
def s_maket(f):
    if f>=MK+100:return s_gercek(f-MK)
    d=exr(f'{KOK}/rk/maket/{f:04d}.exr');M=KM[f];im=d['rgb']*doku();z=d['z'];n=d['n'];w=dunya(M,z)
    dz=np.maximum(np.abs(np.roll(z,1,0)+np.roll(z,-1,0)-2*z),np.abs(np.roll(z,1,1)+np.roll(z,-1,1)-2*z));dn=np.maximum(np.abs(n-np.roll(n,1,0)).sum(-1),np.abs(n-np.roll(n,1,1)).sum(-1))
    e=np.clip(dz/z*160-.25,0,1);e=np.maximum(e,np.clip((dn-.35)*.9,0,1)*.8);e[0]=e[-1]=0;e[:,0]=e[:,-1]=0;e=(e*.50)[...,None];im=im*(1-e)+np.array(INK)*e
    t=Tuval()
    for k,c,b,s in plan_sira():
        u=ara(f,b,b+s)
        if u<=.03:continue
        q=1-ara(f,b+s+4,b+s+26);r=tuple(np.array(INK)*(1-q)+np.array(CZ)*q);a={'duvar':1-.85*ara(f,70,120),'cam':.7*(1-ara(f,60,90))}.get(k,1-.55*ara(f,90,170))
        P,ww=izdus(M,kes_uz(c,sm(u)))
        if ww.min()>1:t.cizgi(P,{'yol':3.,'parsel':2.6,'duvar':2.4}.get(k,1.6),r,a*.95)
    if f<40:P,_=izdus(M,np.c_[C['parsel_model'],np.zeros(len(C['parsel_model']))]);t.cizgi(P,4.6,CZ,1-sm(ara(f,16,40)))
    im=t.bindir(im,np.clip(1-(w[...,2]-.12)/.25,0,1))
    im=baslik(im,f+AR-14)
    if f>=MK+18:   # kâğıttan gerçeğe
        T=ara(f,MK+18,MK+98);g=s_gercek(f-MK);r=np.hypot(w[...,0]-78,(w[...,1]-181)*1.15)+w[...,2]*.9;r=np.where(z>2500,2600,r);R=2600**(T**.62)-1 if T<1 else 1e9
        q=np.log1p(r)-np.log1p(max(R,0))+(gur(120,6)-.5)*1.5;m=ysm(.5-q*2.4)[...,None];kn=np.exp(-(q*7)**2)[...,None]*(T<.98)*sm(T*8)
        im=im*(1-m)+g*m;im=im*(1-kn*.55)+np.array((1.,.95,.86))*kn*.55
    return im*VG*(1.04-.04*ara(f,MK+18,MK+98))
def s_gercek(f):
    a=jpg(f'{KOK}/vo/a_drone/{min(f,DR-1):04d}.jpg');return isle(a)
def isle(a,s=1.06,k=.06):   # hafif renk düzeltme
    a=np.clip(a,0,1);g=a.mean(-1,keepdims=True);a=g+(a-g)*s;a=a+k*(a-a*a)*(a-.5)*4;return a*np.array((1.012,1.,.975))
@functools.lru_cache(2)
def ayrinti(ad):   # sabit kamera: tam çözünürlüklü ana karelerdeki ince ayrıntı / aynı karenin küçük hali
    R=[]
    for x in sorted(glob.glob(f'{KOK}/gun/{ad}/*.png')):
        y=f'{KOK}/gun/{ad}_k/{os.path.basename(x)}'
        if os.path.exists(y):R.append((jpg(x)+.02)/(jpg(y)+.02))
    if not R:return 1.
    R=np.log(np.clip(np.stack(R),.4,2.5));return np.exp(np.median(R,0)) if len(R)>2 else np.exp(np.take_along_axis(R,np.abs(R).argmin(0)[None],0)[0])
def gunkare(ad,i):return np.clip((jpg(f'{KOK}/gun/{ad}_k/{i:04d}.png')+.02)*ayrinti(ad)-.02,0,1)
def gun(ad,n,f,k0,k1,cx,cy):
    F=sorted(int(os.path.basename(x)[:4]) for x in glob.glob(f'{KOK}/gun/{ad}_k/*.png'));i=max([q for q in F if q<=f]);j=min([q for q in F if q>=f],default=i);a=gunkare(ad,i)
    if j!=i:t=(f-i)/(j-i);a=np.sqrt(a*a*(1-t)+gunkare(ad,j)**2*t)
    return buyut(isle(a),k0+(k1-k0)*f/n,cx,cy)*VG
s_salon=lambda f:gun('salon',SAL,f,1.0,1.06,.35,.6)
s_havuz=lambda f:gun('havuz',HAV,f,1.06,1.0,.6,.7)
s_bahce=lambda f:gun('bahce',BAH,f,1.0,1.06,.4,.4)
# --- akşam: ışık grupları doğrusal toplanır, AgX ile ton eşlenir
@functools.lru_cache(1)
def agx():
    import PyOpenColorIO as oc;p=[x for x in glob.glob(KOK+'/venv/lib/python3*/site-packages/bpy/**/colormanagement/config.ocio',recursive=True)][0];c=oc.Config.CreateFromFile(p)
    v=oc.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX');q=oc.LegacyViewingPipeline();q.setDisplayViewTransform(v);q.setLooksOverrideEnabled(True);q.setLooksOverride('AgX - Medium High Contrast');return q.getProcessor(c,c.getCurrentContext()).getDefaultCPUProcessor()
def ton(L,ev):r=np.ascontiguousarray((L*2**ev).astype('f4'));agx().applyRGB(r);return r
@functools.lru_cache(2)
def gruplar(s):
    O={}
    for x in glob.glob(f'{KOK}/gece/{s}/*.exr'):
        a=oi.ImageBuf(x).get_pixels(oi.FLOAT)[...,:3];a=a if a.shape[1]==W else a.repeat(W//a.shape[1],0).repeat(W//a.shape[1],1);O[os.path.basename(x)[:-4]]=a.astype('f2')
    return O
def yan(f,b,titre=True):   # lamba yanışı: hızlı, hafif kırpışma
    k=f-b
    if k<0:return 0.
    return clamp([.35,.2,.75,.9,1.][min(int(k/1.5),4)] if titre else k/8)
def s_pencere(f):
    R=gruplar('pencere');g=1-.35*ara(f,0,PEN);L=R['gok']*np.float32(g*.95);Y={'salon':yan(f,53)*1.,'led':.0}
    for k,q in R.items():
        if k!='gok' and Y.get(k,0)>0:L=L+q*np.array((1.,.84,.62),'f4')*np.float32(.72*Y[k])
    return buyut(ton(L,1.2),1.0+.10*sm(f/PEN),.55,.45)*VG
def cadde_isik():
    r=np.random.default_rng(12);K=[k for k in sorted(gruplar('cadde')) if k[0] in'ABC' and k[1:2].isdigit()];r.shuffle(K);Z={'salon':-9}
    for i,k in enumerate(K):Z[k]=int(14+62*(i/len(K))**.8)
    Z.update({'kovaC':30,'kovaB':44,'kovaA':52,'led':70,'dukkan':78,'bahce':62,'sokak':86,'havuz':66,'diger':50});return Z
def s_cadde(f):
    R=gruplar('cadde');Z=cadde_isik();L=R['gok']*np.float32(.62-.27*ara(f,0,CAD))
    for k,q in R.items():
        if k!='gok':
            y=yan(f,Z.get(k,60),k not in('led','dukkan','sokak','salon'))
            if y>0:L=L+q*np.array((1.,.95,.86) if k in('dukkan','sokak') else (1.,.86,.66),'f4')*np.float32(y)
    return buyut(ton(L,1.4),1.07-.07*sm(f/CAD),.3,.4)*VG
def s_son(f):
    g=np.array((.055,.075,.125));im=np.broadcast_to(g*(1.25-.5*(yy/H)[...,None]),(H,W,3))*doku()
    t=Tuval();S=C['siluet'];U=C['ufuk'];ol=11.2;x0,yb=W/2-78.5*ol,652
    # tek çizgi: ufuk -> bina silueti -> ufuk
    hx=np.arange(0,W+1,3.);az=np.interp(hx,[0,W],[84,176]);uf=yb-np.interp(az,U[:,0],nd.gaussian_filter1d(U[:,1],3))*72-26
    t.cizgi(np.c_[hx,uf],1.8,(.62,.70,.84),.55*sm(ara(f,48,100)))
    X=x0+S[:,0]*ol;Yk=yb-S[:,1]*ol*1.;P=[(0,yb)];P+=[(X[0],yb)]
    for i in range(len(X)):
        if i and abs(Yk[i]-Yk[i-1])>6:P.append((X[i],Yk[i-1]))
        P.append((X[i],Yk[i]))
    P+=[(X[-1],yb),(W,yb)];P=np.array(P,float);t.c.move_to(*P[0]);[t.c.line_to(*q) for q in P];t.c.line_to(W,H);t.c.line_to(0,H);t.c.close_path();t.c.set_source_rgba(.052,.068,.112,sm(ara(f,78,100)));t.c.fill();u=ara(f,8,92);u=.4*u+.6*sm(u);Q=kes_uz(P,u)
    for w,a in((22,.06),(12,.12),(4,1.)):t.cizgi(Q,w,AMB,a)
    if u<1:t.nokta(Q[-1],16,AMB,.25);t.nokta(Q[-1],6,(1,.9,.7))
    # pencereler: yer yer yanan ışıklar
    r=np.random.default_rng(4)
    for bx,k0,n in((27.6,.5,6),(52.3,.5,6),(87.2,5.1,5)):
        for i in range(n):
            for dx in(-6.2,-3.6,3.6,6.2):
                b=60+r.integers(0,60)
                if r.random()<.5 and f>b:
                    t.c.set_source_rgba(*AMB,.85*yan(f,b));t.c.rectangle(x0+(bx+dx-.55)*ol,yb-(k0+i*3+2.35)*ol,1.1*ol,1.9*ol);t.c.fill()
    t.yazi('DOĞANKÖY',W/2,800,96,(.97,.94,.89),1,font='Inter Display Light',ara=40,ilerle=ara(f,64,104))
    t.yazi('Çizgi, ev olur.',W/2,866,34,AMB,1,ara=2,ilerle=ara(f,88,118))
    k=sm(ara(f,104,128));t.yazi('Doğanköy Mahallesi  ·  7500 ada 5 parsel  ·  Nilüfer / Bursa',W/2,926,25,(.80,.84,.90),.95*k,ara=1.5)
    t.yazi('Görüntüler bilgisayar canlandırmasıdır.  Uydu: Copernicus Sentinel-2 verisi 2025  ·  Harita: © OpenStreetMap katkıcıları, Overture Maps  ·  Parsel sınırı: TKGM  ·  Yükseklik: Mapzen Terrain Tiles  ·  Ses: yapay zekâ',W/2,1040,15,(.62,.68,.78),.85*k,ara=.3)
    return t.bindir(im)*(1-sm(ara(f,SON-16,SON-1)))
FN={a:globals()['s_'+a] for a,_,_ in G}
def kare(n):
    im=None
    for i,(a,u,x) in enumerate(G):
        f=n-BAS[a]
        if 0<=f<u:
            b=FN[a](f)
            if im is None:im=b
            else:
                k=sm((f+1)/(x+1));im=np.sqrt(np.clip(im,0,1)**2*(1-k)+np.clip(b,0,1)**2*k)
    r=np.random.default_rng(n).standard_normal((H//2,W//2)).astype('f4');r=np.repeat(np.repeat(r,2,0),2,1)[...,None]*.006   # ince film greni
    return Image.fromarray((np.clip(im+r,0,1)*255+.5).astype('u1'))
def isci(n):
    fn=f'{OUT}/{n:05d}.jpg'
    if not os.path.exists(fn):kare(n).save(fn+'.t',format='JPEG',quality=96,subsampling=0);os.replace(fn+'.t',fn)
    return n
if __name__=='__main__':
    print('BAS',BAS,'TOPLAM',TOP,round(TOP/FPS,2),'sn')
    if KR!='bilgi':
        os.makedirs(OUT,exist_ok=True);L=[]
        for q in KR.split(','):
            if '-' in q:a,b=q.split('-');b,s=(b.split(':')+['1'])[:2];L+=range(int(a),min(int(b),TOP-1)+1,int(s))
            else:L.append(int(q))
        if len(sys.argv)>4 and int(sys.argv[4])>1:
            import multiprocessing as mp
            with mp.Pool(int(sys.argv[4])) as p:
                for _ in p.imap_unordered(isci,L,chunksize=4):pass
        else:[isci(n) for n in L]
