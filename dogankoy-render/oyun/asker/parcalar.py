# asker.py içinden çalışır: üniforma, yelek, kask, bot ve teçhizat
# --- gövdeden görünen parçalar: başlık (kar maskesi) ve eldivenler
dom=A.argmax(1);kafa=A[:,ad['kafa']]+A[:,ad['boyun']];elw=A[:,ad['elL']]+A[:,ad['elR']]
def parca(sec,n,m,sis,dus,alt=1):
    f=[q for q in F if all(sec[i] for i in q)];u=np.unique([i for q in f for i in q]);y=-np.ones(len(V),int);y[u]=np.arange(len(u));o=nesne(V[u],[[y[i] for i in q] for q in f],n,m,None,dus)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    for v in bm.verts:v.co+=v.normal*sis
    bm.to_mesh(o.data);bm.free();q=o.modifiers.new('u','SUBSURF');q.levels=q.render_levels=alt;return o
parca((kafa>.5)&(V[:,2]>j('boyun')[2]-.03),'maske','maske',.0035,.10)
for s,y in(('L',-1),('R',1)):t_=((V-j('onkol'+s))@(j('el'+s)-j('onkol'+s)))/np.sum((j('el'+s)-j('onkol'+s))**2);parca((A[:,ad['el'+s]]>.35)|((A[:,ad['onkol'+s]]>.5)&(t_>.76)),'eldiven'+s,'eldiven',.0028,.16)
# --- üniforma: kumaş simülasyonu
bilek=lambda s:j('el'+s)*.86+j('onkol'+s)*.14
def ic():
    m=(V[:,2]<j('boyun')[2]+.035)&(V[:,2]>.222)
    for s in'LR':
        a=j('onkol'+s);c=j('el'+s);t=((V-a)@(c-a))/((c-a)@(c-a));kl=A[:,[ad['el'+s],ad['onkol'+s]]].sum(1)>.5;m&=~(kl&(t>.93))
    return m
m_=ic();f=[q for q in F if all(m_[i] for i in q)];u=np.unique([i for q in f for i in q]);y=-np.ones(len(V),int);y[u]=np.arange(len(u));uni=nesne(V[u],[[y[i] for i in q] for q in f],'uniforma','kumas',None,.10);bm=bmesh.new();bm.from_mesh(uni.data)
for _ in range(1):bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=2,use_grid_fill=True,smooth=.5)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.normal_update();kenar=[v.is_boundary for v in bm.verts];N0=[v.normal.copy() for v in bm.verts];C0=np.array([v.co for v in bm.verts]);W0=ag_(C0)
bacak=W0[:,[ad[k] for k in('ustL','altL','ustR','altR')]].sum(1);kol=W0[:,[ad[k] for k in('kolL','onkolL','kolR','onkolR')]].sum(1)
for i,v in enumerate(bm.verts):v.co+=N0[i]*(.009+.021*bacak[i]+.011*kol[i])*(.3 if kenar[i] else 1)
bm.edges.ensure_lookup_table();E1=np.array([[v.index for v in e.verts] for e in bm.edges]);Eq=[]
for q in bm.faces:
    w=[v.index for v in q.verts]
    if len(w)==4:Eq+=[(w[0],w[2]),(w[1],w[3])]
E2=[]  # bükülme: kenarın iki yanındaki karşı köşeler
for v in bm.verts:
    k=[e.other_vert(v) for e in v.link_edges]
    if len(k)==4:
        for i in range(4):
            for l in range(i+1,4):
                if not any(k[l] in q.verts for q in k[i].link_faces if v in q.verts):E2.append((k[i].index,k[l].index))
bm.to_mesh(uni.data);bm.free();z=C0[:,2];zb=j('kalca')[2]+.085
sb=np.zeros(len(C0));sb[np.array(kenar)]=1;sb=np.maximum(sb,np.where(kol<.2,1-np.abs(z-zb)/.022,0));sb=np.maximum(sb,1-np.abs(z-.248)/.020)
for s in'LR':sb=np.maximum(sb,1-np.linalg.norm(C0-bilek(s),axis=1)/.055)
sb=np.clip(sb,0,1);X0=np.array([v.co for v in uni.data.vertices]);X=X0.copy();rg=np.random.default_rng(4);Eq,E2=np.array(Eq),np.array(E2)
# bolluk: kol ve bacakta fazla, gövdede az; boyuna kıvrımlar için uzunluk yönünde ek pay
bol=1.04+.135*bacak+.095*kol;S_=[(E1,1.,1.),(Eq,.35,1.),(E2,.30,1.0)];C_=[]
for e,g,m in S_:
    l=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1);C_.append((e,l*(1+(bol[e].mean(1)-1)*m),g))
say_=np.zeros(len(X));[np.add.at(say_,e.ravel(),g) for e,_,g in C_];ser=1-sb;X+=rg.normal(0,.0012,X.shape)*ser[:,None];Hz=np.zeros_like(X)
TB=cKDTree(BV);ALT=.0055+.0165*np.clip((.285-z)/.03,0,1);UZ=.028+.032*bacak+.006*kol;UZ=np.where((kol<.25)&(z>zb+.03)&(z<j('kolL')[2]-.03)&(np.abs(C0[:,0])<.2),.013,UZ)
def dar(c,u,w,dd_,yari):
    global UZ;q=C0-c;t=np.abs(q@u)/w;UZ=np.where((t<1.6)&(np.linalg.norm(q,axis=1)<yari),np.minimum(UZ,dd_+.02*np.clip(t-1,0,1)),UZ)
for s in'LR':
    a_,k_,f_=j('ust'+s),j('alt'+s),j('ayak'+s);u_=(k_-a_)/np.linalg.norm(k_-a_);v_=(f_-k_)/np.linalg.norm(f_-k_);w_=j('onkol'+s)-j('kol'+s);w_/=np.linalg.norm(w_)
    for t in(.030,.085):dar(k_+v_*t,v_,.018,.0095,.12)
    if s=='R':
        for t in(.13,.255):dar(a_+u_*t,u_,.020,.0095,.14)
    dar(j('kol'+s)+w_*.112,w_,.036,.0085,.11)
    q_=C0-(k_+np.array([0,.045,-.005]));UZ=np.where((np.linalg.norm(q_*[1.25,1,.95],axis=1)<.115)&(C0[:,1]>k_[1]-.03),np.minimum(UZ,.013),UZ)
IT=int(os.environ.get('ADIM','260'))
for it in range(IT):
    Hz=Hz*.90;Hz[:,2]-=.00006;Hz+=(nn*(.00022*(bacak+kol))[:,None] if it else 0);X=X+Hz*ser[:,None];Xo=X.copy()
    for _ in range(4):
        dX=np.zeros_like(X)
        for e,l,g in C_:
            q=X[e[:,1]]-X[e[:,0]];n=np.linalg.norm(q,axis=1)+1e-9;c=(q*((n-l)/n*.5*g)[:,None])
            for k in range(3):dX[:,k]+=np.bincount(e[:,0],c[:,k],len(X))-np.bincount(e[:,1],c[:,k],len(X))
        X+=dX/say_[:,None]*1.5*ser[:,None]
    if it%2==0:
        r_,i_=TB.query(X,k=4,workers=2);w=1/(r_+.003)**2;w/=w.sum(1,keepdims=True);nn=(BN[i_]*w[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1)[:,None];pp=(BV[i_]*w[...,None]).sum(1)
    dd=((X-pp)*nn).sum(1);it_=np.maximum(ALT-dd,0);X+=nn*it_[:,None];ds=np.maximum(dd-UZ,0);X-=nn*ds[:,None]*np.where(UZ<.02,1.,.3)[:,None];X=X*(ser[:,None])+X0*(1-ser[:,None]);Hz=Hz+(X-Xo)*.25
uni.data.vertices.foreach_set('co',X.astype(np.float32).ravel())
# kemik ağırlığı kumaşın ilk (gövdeye oturan) hâlinden gelir, kumaş üzerinde yumuşatılır
Wk=W0.copy();dg_=np.bincount(E1.ravel(),minlength=len(X)).astype(float)
for _ in range(10):
    T_=np.zeros_like(Wk);np.add.at(T_,E1[:,0],Wk[E1[:,1]]);np.add.at(T_,E1[:,1],Wk[E1[:,0]]);Wk=.5*Wk+.5*T_/dg_[:,None]
np.savez(CK+'/kumas.npz',X=X,W=Wk);uni.data.update();q=uni.modifiers.new('s','SMOOTH');q.factor=.4;q.iterations=2;q=uni.modifiers.new('u','SUBSURF');q.levels=q.render_levels=1
UV_=X;print('kumas',len(X),'d',np.percentile(d(X),[0,5,50,95,100]).round(4),'icte',(d(X)<0).mean(),flush=True)
# --- çelik yelek
zg=j('gogus')[2];zk=j('kolL')[2];zu=zk-.035;za=zb+.055;zo=(zu+za)/2+.01
def yelek(P):
    x,y,z=P.T;D=d(P);pl=np.maximum(np.abs(D-.031)-.013,yk(np.abs(x)-0,z-zo,.148-.035*np.clip((z-zo-.06)/.11,0,1),(zu-za)/2,.03));pl=np.where(np.abs(y+.0)<.03,np.maximum(pl,.03-np.abs(y)),pl)
    ku=np.maximum(np.abs(D-.0245)-.0065,np.abs(z-(za+.075))-.062);ku=np.maximum(ku,.0-(.25-np.abs(x)))
    om=np.maximum(np.abs(D-.022)-.008,np.maximum(np.abs(np.abs(x)-.098)-.029,zu-.06-z));return np.minimum(yb(pl,om,.008),ku)
yuzey(yelek,(-.27,-.24,za-.03),(.27,.26,zk+.12),'yelek','yelek','gogus',.0042,.035)
# MOLLE şeritleri ve cepler
for i,x in enumerate((-.088,0,.088)):
    y=on_y(x,za+.07,.052);r=-x*3.1;kutu((x,y+.012,za+.075),(.078,.034,.150),'yelek','gogus',r,0,.008);kutu((x,y+.0155,za+.128),(.084,.042,.058),'yelek','gogus',r,0,.008);kutu((x,y+.037,za+.108),(.022,.004,.030),'kaucuk','gogus',r,0,.0015)
    for s in(-1,1):kutu((x+s*.024,y+.0305,za+.05),(.006,.004,.085),'kaucuk','gogus',r,0,.001)
for zz in(zo+.052,zo+.086,zo+.12):
    for x in np.linspace(-.095,.095,6):kutu((x,on_y(x,zz,.046)+.0005,zz),(.034,.004,.021),'yelek','gogus',-x*2.6,-.10,.0012)
kutu((.07,on_y(.07,zo+.10,.050)+.012,zo+.098),(.085,.026,.062),'yelek','gogus',-.2,-.12,.007)
# telsiz, ilk yardım, arka çanta
xs=lambda z,uz:next(x for x in np.linspace(.23,.05,260) if d(np.array([[x,-.01,z]]))[0]<uz)
x=xs(za+.08,.034);kutu((-x-.018,-.01,za+.085),(.040,.068,.150),'yelek','gogus',.05,0,.008);kutu((-x-.018,-.01,za+.170),(.032,.056,.030),'polimer','gogus',.05,0,.005);cubuk((-x-.020,-.028,za+.18),(-x-.030,-.045,za+.40),.0042,'kaucuk','gogus');cubuk((-x-.012,.012,za+.18),(-x-.012,.012,za+.20),.008,'polimer','gogus')
kutu((x+.024,-.01,za+.070),(.052,.105,.115),'yelek','gogus',-.05,0,.012)
yc=on_y(0,zo,.044,-1);kutu((0,yc-.058,zo+.0),(.285,.125,.36),'canta','gogus',0,.03,.035,n='canta',seg=5);kutu((0,yc-.135,zo-.055),(.225,.055,.20),'canta','gogus',0,.03,.022,seg=4);kutu((0,yc-.128,zo+.105),(.20,.034,.075),'canta','gogus',0,.03,.014)
for s in(-1,1):kutu((s*.085,yc-.166,zo-.05),(.020,.004,.215),'kaucuk','gogus',0,.03,.0015);kutu((s*.085,yc-.169,zo+.0),(.028,.008,.022),'polimer','gogus',0,.03,.003)
kutu((0,yc-.168,zo-.055),(.215,.004,.018),'kaucuk','gogus',0,.03,.0015);cubuk((-.09,yc-.10,zo+.205),(.09,yc-.10,zo+.205),.026,'kumas','gogus',16)
# --- kemer, bacak kılıfı
yuzey(lambda P:np.maximum(np.maximum(np.abs(d(P)-.0175)-.0085,np.abs(P[:,2]-zb)-.024),np.abs(P[:,0])-.26),(-.28,-.24,zb-.03),(.28,.24,zb+.03),'kemer','kaucuk','kalca',.004,.05);kutu((0,on_y(0,zb,.028)+.002,zb),(.056,.010,.044),'polimer','kalca',0,0,.004)
for x in(-.10,.02,.12):kutu((x,on_y(x,zb-.01,.034,-1)-.014,zb-.012),(.075,.040,.085),'yelek','kalca',x*2.6,0,.01)
def bant(m,k,zc,w,ic,dis,n,r=.14):
    c=m;yuzey(lambda P:np.maximum(np.maximum(np.maximum(np.abs(d(P)-(ic+dis)/2)-(dis-ic)/2,np.abs((P-c)@w[0])-w[1]),np.linalg.norm(P-c,axis=1)-r),-(P[:,0]*np.sign(c[0])-.012)),c-r,c+r,n[0],n[1],k,.0036,n[2] if len(n)>2 else .09)
u=j('altR')-j('ustR');u/=np.linalg.norm(u);c=j('ustR')+u*.20;xt=c[0]+.088;kutu((xt,c[1]+.005,c[2]-.01),(.030,.092,.205),'polimer','ustR',0,0,.010,.04);kutu((xt+.004,c[1]+.012,c[2]+.055),(.034,.058,.10),'polimer','ustR',0,.25,.010,.04);cubuk((xt+.004,c[1]-.012,c[2]+.10),(xt+.004,c[1]-.036,c[2]+.175),.0165,'bakalit','ustR',12)
for t in(.13,.255):bant(j('ustR')+u*t,'ustR',0,(u,.013),.0070,.0165,('kayis','kaucuk',.06))
# --- dizlikler, kol bantları
for s,x in(('L',-1),('R',1)):
    a,k_,f_=j('ust'+s),j('alt'+s),j('ayak'+s);v=(f_-k_)/np.linalg.norm(f_-k_);c=k_+np.array([0,.045,-.005])
    def diz(P,c=c,v=v):
        q=P-c;t=q@v;D=d(P);a=yk(q[:,0],t,.062,.088,.035);k=np.maximum(np.abs(D-.033)-.010-.006*np.clip(1-a/-.03,0,1)*(a<0),a);return np.maximum(k,-(P[:,1]-k_[1]-.008))
    yuzey(diz,c-.13,c+.13,'dizlik'+s,'polimer','alt'+s,.0036,.05)
    for t in(.030,.085):bant(k_+v*t,'alt'+s,'alt'+s,(v,.010),.0070,.0165,('dizkayis','kaucuk',.06),.12)
    e,g=j('kol'+s),j('onkol'+s);w=(g-e)/np.linalg.norm(g-e);bant(e+w*.112,'kol'+s,'kol'+s,(w,.024),.0060,.0140,('kolbandi','takim',.06),.11)
# --- botlar
for s in'LR':
    c=j('ayak'+s);ft=(A[:,ad['ayak'+s]]>.5)&(V[:,2]<.09);T2=cKDTree(V[ft][:,:2]);yz=V[ft][:,1]
    ay=j('ayak'+s);bu=V[ft];bu=bu[bu[:,1]>yz.max()-.075];tc=bu.mean(0);tc[2]=.052;tr=np.array([(np.ptp(bu[:,0]))/2+.013,.070,.036])
    def burun(P):
        q=(P-tc)/tr;r=np.linalg.norm(q,axis=1)+1e-9;return r*(r-1)/(np.linalg.norm(q/tr,axis=1)+1e-9)
    def bot(P):
        D=d(P,8);z=P[:,2];ic=T2.query(P[:,:2],k=5)[0].mean(1)-.012;D=yb(np.maximum(D-.0125,.62*(P[:,1]-tc[1]+.02))+.0125,burun(P)+.0125,.022);g=np.maximum(D-.0125-.004*np.exp(-((z-.228)/.012)**2),z-.243);ta=np.maximum(np.maximum(ic,-(z-.001)),z-(.027+.010*(P[:,1]<ay[1]+.005)));ol=np.where((np.sin(P[:,1]*330)>.45)&(z<.008),.004,-.02);ta=np.maximum(ta,ol);return np.minimum(yb(np.maximum(g,.022-z),np.maximum(ta,-9),.004),ta)
    lo=np.array([c[0]-.10,yz.min()-.035,-.006]);hi=np.array([c[0]+.10,yz.max()+.035,.275]);yuzey(bot,lo,hi,'bot'+s,'bot',None,.0034,.028)
    for i in range(8):
        z=.085+i*.021;yy=max(ty for ty in np.linspace(c[1]-.05,c[1]+.2,250) if d(np.array([[c[0],ty,z]]))[0]<.0135);kutu((c[0],yy+.001,z),(.044-.001*i,.0055,.0065),'kaucuk','ayak'+s if z<.13 else 'alt'+s,0,-.5 if z<.13 else 0,.002,.22*(-1)**i)
# --- kask
hk=(kafa>.6)&(V[:,2]>GZ[2]-.02);h0,h1=V[hk].min(0),V[hk].max(0);kc=np.array([0,(h0[1]+h1[1])/2-.004,GZ[2]+.028]);ky=np.array([(h1[0]-h0[0])/2+.019,(h1[1]-h0[1])/2+.016,h1[2]-kc[2]+.026]);print('kask',kc,ky)
AC=np.radians([0,35,62,92,125,150,180]);YC=np.array([.032,.030,.016,.012,-.028,-.048,-.052])
def elip(P,e=0):
    q=(P-kc)/(ky+e);r=np.linalg.norm(q,axis=1)+1e-9;g=np.linalg.norm(q/(ky+e),axis=1);return r*(r-1)/g
def kes(P):return np.interp(np.arctan2(np.abs(P[:,0]),P[:,1]-kc[1]),AC,YC)+GZ[2]-.004
def kask(P):
    k=kes(P);e=elip(P);kn=.0035*np.exp(-((P[:,2]-k-.006)/.007)**2);return np.maximum(np.maximum(np.abs(e)-.0065-kn,0*e-.02),k-P[:,2])
lo=kc-ky-.02;hi=kc+ky+.03;yuzey(kask,lo-[0,0,.04],hi,'kask','kaskkumas','kafa',.0032,.045)
def kband(P):k=kes(P);return np.maximum(np.maximum(np.abs(elip(P)-.0075)-.0028,np.abs(P[:,2]-k-.040)-.010),0*k-.02)
yuzey(kband,lo-[.01,.01,.04],hi+.01,'kaskband','takim','kafa',.003,.05)
kutu((0,kc[1]+ky[1]*.93+.004,kc[2]+ky[2]*.42),(.046,.016,.050),'polimer','kafa',0,.45,.004)
for s in(-1,1):
    kutu((s*(ky[0]+.008),kc[1]-.012,GZ[2]+.052),(.010,.105,.020),'polimer','kafa',0,-.12,.003,s*.18);cubuk((s*(ky[0]-.006),kc[1]+.03,GZ[2]+.012),(s*.045,kc[1]+.062,GZ[2]-.098),.0055,'kaucuk','kafa',8);cubuk((s*(ky[0]-.006),kc[1]-.05,GZ[2]-.01),(s*.050,kc[1]+.055,GZ[2]-.095),.0055,'kaucuk','kafa',8)
    # kulaklık
    q=cubuk((s*(ky[0]-.022),kc[1]-.014,GZ[2]-.022),(s*(ky[0]+.010),kc[1]-.014,GZ[2]-.022),.034,'polimer','kafa',24);w=q.modifiers.new('b','BEVEL');w.width=.009;w.segments=3;w.limit_method='ANGLE'
# --- gözlük
gc=GZ+np.array([0,0,.001])
Y0=max(on_y(0,gc[2]+t,.009) for t in(-.025,-.012,0,.012,.025));KY=max(0,(Y0-on_y(.068,gc[2],.013))/.068**2);print('gozluk',Y0-GZ[1],KY)
def cer(P):
    ys=Y0-KY*P[:,0]**2;t=yk(P[:,0],P[:,2]-gc[2],.079,.037,.024);g=np.maximum(np.maximum(P[:,1]-ys-.006,t),-(P[:,1]-GZ[1]+.050));return np.maximum(g,-np.maximum(yk(P[:,0],P[:,2]-gc[2],.069,.027,.020),ys-.002-P[:,1]))
def cam(P):ys=Y0-KY*P[:,0]**2;return np.maximum(np.abs(P[:,1]-ys+.001)-.0042,yk(P[:,0],P[:,2]-gc[2],.0705,.0285,.021))
lo,hi=gc-[.10,.08,.05],gc+[.10,.09,.05];yuzey(cer,lo,hi,'cerceve','kaucuk','kafa',.0026,.06);yuzey(cam,lo,hi,'cam','camg','kafa',.0026,.05,3)
