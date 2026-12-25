"""Çizim verileri: yola oturan rota çizgisi, plan çizgileri, kuzey-güney siluet. python cizgi.py VERI mc.npz CIKTI.pkl"""
import numpy as np,pickle,sys,heapq,json
from collections import defaultdict
from shapely.geometry import LineString,Polygon,MultiLineString;from shapely.ops import unary_union,linemerge
V,MC,OUT=sys.argv[1:4];R={}
# --- rota: şehirden Doğanköy'e gerçek yollar üzerinden
YL=pickle.load(open(V+'/yollar.pkl','rb'));g=defaultdict(list);ko={}
AG={'motorway':.75,'trunk':.75,'primary':.8,'secondary':.85,'tertiary':1.,'residential':1.35}
for s,c in YL:
    k=[tuple(np.round(p[:2]/2).astype(int)) for p in c]
    for a,b,p,q in zip(k,k[1:],c,c[1:]):
        if a!=b:d=np.hypot(*(p[:2]-q[:2]))*AG.get(s,1.6);g[a].append((b,d));g[b].append((a,d));ko[a]=p;ko[b]=q
K=np.array(list(ko));P=K*2.;yak=lambda x,y:tuple(K[np.hypot(P[:,0]-x,P[:,1]-y).argmin()])
PJ=json.load(open(V+'/parsel.json'));PS=np.array(PJ['parsel']);PM=np.array(PJ['parsel_model']);md=lambda x,y:PS[0]+np.linalg.lstsq(PM[:-1]-PM[0],PS[:-1]-PS[0],rcond=None)[0].T@(np.array([x,y])-PM[0])
b=yak(*md(62,155));D={b:0};on={};h=[(0,b)]
while h:
    d,u=heapq.heappop(h)
    if d>D[u]:continue
    for v,w in g[u]:
        if d+w<D.get(v,1e18):D[v]=d+w;on[v]=u;heapq.heappush(h,(d+w,v))
a=min((k for k in D),key=lambda k:np.hypot(k[0]*2-7800,k[1]*2+7300));Y=[a]
while Y[-1]!=b:Y.append(on[Y[-1]])
R['rota']=np.array([ko[k] for k in Y])[:, :3];print('rota',len(Y),R['rota'][-1],'nokta',R['rota'][0],round(D[a]))
zp=json.load(open(V+'/parsel_z.json'));g0=md(62,164.6);R['rota']=np.r_[R['rota'],[[*g0,zp]]]   # çizgi parsel sınırına değer, oradan sınırı dolaşır
ps=Polygon(PS);k=ps.exterior;u0=k.project(__import__('shapely').geometry.Point(*g0));R['parsel']=np.array([[*k.interpolate((u0+t)%k.length).coords[0],zp] for t in np.linspace(0,k.length,500)]);R['parsel_model']=np.array([PM[0]+np.linalg.lstsq(PS[:-1]-PS[0],PM[:-1]-PM[0],rcond=None)[0].T@(q[:2]-PS[0]) for q in R['parsel']])
R['yollar']=[(s,c) for s,c in YL if np.abs(c[:,:2]).max(1).min()<3500 and not LineString(c[:,:2]).intersects(ps.buffer(-2))]
# --- plan çizgileri
d=np.load(MC);T=d['T'].astype(float);mat=d['mat'];L=[]
def sinir(kum):   # düz yüzeylerin dış sınırı
    s=np.isin(mat,kum);p=unary_union([Polygon(t[:,:2]).buffer(.004) for t in T[s] if abs(np.cross(t[1]-t[0],t[2]-t[0])[2])>1e-4])
    return [np.array(r.simplify(.02).coords) for q in getattr(p,'geoms',[p]) for r in[q.exterior,*q.interiors] if r.length>3]
for k,kum in(('yol',['Polished_Concrete_New']),('parsel',['Grass_Light_Green','material_18','material_28','material_31']),('havuz',['Water_Pool_Light'])):L+=[(k,c) for c in sinir(kum)]
def kes(z,bb,m):
    o=[];s=(mat==m)&(T[...,2].min(1)<z)&(T[...,2].max(1)>z)&(T[...,0].min(1)>bb[0])&(T[...,0].max(1)<bb[2])&(T[...,1].min(1)>bb[1])&(T[...,1].max(1)<bb[3])
    for t in T[s]:
        p=[tuple(np.round((a+(b-a)*(z-a[2])/(b[2]-a[2]))[:2],3)) for a,b in((t[i],t[(i+1)%3]) for i in range(3)) if (a[2]-z)*(b[2]-z)<0]
        if len(p)==2 and p[0]!=p[1]:o.append(LineString(p))
    return o
for ad,z,bb in(('A',4.6,(18.9,175,36.3,193)),('B',4.6,(43,175,61.6,193)),('C',12.4,(76.6,175,97.8,192.2))):
    for m in('material_4','material_22','material_17'):
        q=linemerge(unary_union(kes(z,bb,m)));L+=[('duvar' if m!='material_17' else 'cam',np.array(c.coords)) for c in getattr(q,'geoms',[q]) if c.length>.15]
R['plan']=L;print('plan',len(L),{k:sum(a==k for a,_ in L) for k in('yol','parsel','havuz','duvar','cam')})
# --- güney görünüşü silueti (bitiş çizimi): x -> tepe yüksekliği
s=(T[...,0].min(1)>12)&(T[...,0].max(1)<146)&(T[...,1].min(1)>175)&(T[...,1].max(1)<193.2)&~np.isin(mat,['material_25','material_46','material_28','material_30','Grass_Light_Green'])&np.array(['cubuk' not in str(m) for m in mat]);X=np.arange(13,144,.1);Z=np.zeros(len(X))
for t in T[s]:
    i0,i1=np.searchsorted(X,[t[:,0].min(),t[:,0].max()])
    if i1>i0:Z[i0:i1]=np.maximum(Z[i0:i1],t[:,2].max())
Z[(X<18.9)|((X>36.5)&(X<43.2))|((X>61.8)&(X<76.1))|(X>129.7)]=0;R['siluet']=np.c_[X,Z];R['ufuk']=np.load(V+'/ufuk.npy');pickle.dump(R,open(OUT,'wb'))
