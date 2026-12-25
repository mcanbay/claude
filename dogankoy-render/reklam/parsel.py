"""Projeyi resmi parsel sınırına oturtur: konum + kuzeye göre dönüş. python parsel.py TKGM.kml mc.npz CIKTI.json (merkez: arazi sahnesinin merkezi)"""
import sys;KML,MC,OUT=sys.argv[1:4]
import re,numpy as np,pickle,json
from rasterio.warp import transform as tr;from shapely.geometry import Polygon,LineString;from shapely.ops import unary_union;from shapely import affinity
from scipy.optimize import minimize
s=open(KML).read()
c=np.array([[float(v) for v in l.split(',')] for l in re.search(r'<coordinates>(.*?)</coordinates>',s,re.S)[1].split()]);x,y=tr('EPSG:4326','EPSG:32635',c[:,0],c[:,1]);P=np.c_[x,y]-(662746,4458350);A=Polygon(P)
d=np.load(MC);T=d['T'].astype(float);m=d['mat'];q=T[np.isin(m,['Grass_Light_Green','material_18','material_28','material_30','material_31','Water_Pool_Light','material_29'])]
q=[Polygon(t[:,:2]).buffer(.03) for t in q if t[:,0].min()>12 and t[:,0].max()<146 and Polygon(t[:,:2]).area>1e-4];M=unary_union(q)
bl=[Polygon(t[:,:2]).buffer(.03) for t in T[(m=='material_22')|(m=='material_4')|(m=='material_40')] if Polygon(t[:,:2]).area>1e-4];M=unary_union([M,*bl]).buffer(.5).buffer(-.5);M=max(getattr(M,'geoms',[M]),key=lambda g:g.area);M=Polygon(M.exterior)
print('TKGM alani',round(A.area,1),'(kayit 3630.87) model alani',round(M.area,1),'model sinir',[round(v,1) for v in M.bounds])
def don(p,g=M):return affinity.translate(affinity.rotate(g,p[2],origin=(78,180)),p[0]-78,p[1]-180)
f=lambda p:don(p).symmetric_difference(A).area
best=min((minimize(f,[A.centroid.x,A.centroid.y,a],method='Nelder-Mead',options=dict(xatol=.01,fatol=.05,maxiter=600)) for a in(-40,-27,-10,153)),key=lambda r:r.fun);p=best.x
B=don(p);print('donus',p,'fark alani',round(best.fun,1),'m2, IoU',round(B.intersection(A).area/B.union(A).area,4),'sinirlar arasi en buyuk sapma',round(B.hausdorff_distance(A),2),'m')
r=np.radians(p[2]);R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);inv=(P-p[:2])@R+(78,180);json.dump(dict(p=list(p),parsel=P.tolist(),parsel_model=inv.tolist()),open(OUT,'w'));print('parsel model koordinatinda',inv.round(1).tolist())
