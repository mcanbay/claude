"""Modelden yatay kesit alıp kat planı (SVG yolları) ve döşeme alanlarını üretir. python plan.py mc.npz CIKTI.json"""
import numpy as np,sys,json
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
d=np.load(sys.argv[1]);T=d['T'].astype(float);mat=d['mat'];R={}
def kes(z,bb,m):
    o=[];s=(mat==m)&(T[...,2].min(1)<z)&(T[...,2].max(1)>z)&(T[...,0].min(1)>bb[0])&(T[...,0].max(1)<bb[2])&(T[...,1].min(1)>bb[1])&(T[...,1].max(1)<bb[3])
    for t in T[s]:
        p=[tuple((a+(b-a)*(z-a[2])/(b[2]-a[2]))[:2]) for a,b in((t[i],t[(i+1)%3]) for i in range(3)) if (a[2]-z)*(b[2]-z)<0]
        if len(p)==2 and p[0]!=p[1]:o.append(LineString(p))
    return o
kapa=lambda L,r=.115,k=.004:unary_union([l.buffer(r,cap_style=3,join_style=2) for l in L]).buffer(k-r,join_style=2)
for ad,z,bb in(('A',4.6,(18.9,175,36.3,193)),('B',4.6,(43,175,61.6,193)),('C',12.4,(76.6,175,97.8,192.2))):
    duv=kapa(kes(z,bb,'material_4'));kol=kapa(kes(z,bb,'material_22'),.21);cam=unary_union([l.buffer(.035) for l in kes(z,bb,'material_17')]);cek=unary_union([l.buffer(.03) for m in('material','material_35','material_3','material_2') for l in kes(z,bb,m)])
    s=(mat=='Field_Square_Tile')&(np.abs(T[...,2].mean(1)-(z-1.3))<.02)&(T[...,0].min(1)>bb[0])&(T[...,0].max(1)<bb[2])
    P=[Polygon(t[:,:2]) for t in T[s]];g=unary_union([p.buffer(.004) for p in P if p.area>1e-5]).buffer(-.004);g=[q.buffer(-.03).buffer(.03) for q in g.difference(unary_union([duv,cam.buffer(.02),*[l.buffer(.06) for l in kes(z,bb,'material_16')]])).buffer(-.03).buffer(.03).geoms if q.area>.4]
    al=min(duv.bounds[1],99999)
    x0,y0,x1,y1=unary_union([duv,kol,*g]).bounds;x0-=.3;x1+=.3;y0-=.3;y1+=.3
    yol=lambda q:''.join('M'+'L'.join(f'{x-x0:.2f} {y1-y:.2f}' for x,y in r.coords)+'Z' for h in getattr(q,'geoms',[q]) if h.geom_type=='Polygon' for r in[h.exterior,*h.interiors])
    od=[];mx=(x0+x1)/2
    for q in g:
        b=q.bounds
        if q.area<.5:continue
        tip='balkon' if (b[3]<180.2 and q.area<14) or q.area<2 else 'salon' if q.area>30 else 'oda'
        c=q.buffer(-min(1.1,.35*min(b[2]-b[0],b[3]-b[1])));c=(c if not c.is_empty else q).representative_point();od.append(dict(t=tip,m=round(q.area,1),yan='sol' if c.x<mx else 'sag',x=round(c.x-x0,2),y=round(y1-c.y,2),d=yol(q)))
    so=[o for o in od if o['yan']=='sol'];R[ad]=dict(w=round(x1-x0,2),h=round(y1-y0,2),oda=od,duvar=yol(duv),kolon=yol(kol),cam=yol(cam),cek=yol(cek),ic=round(sum(o['m'] for o in so if o['t']!='balkon'),1),balkon=round(sum(o['m'] for o in so if o['t']=='balkon'),1))
    print(ad,'daire ic',R[ad]['ic'],'balkon',R[ad]['balkon'],[(o['t'],o['m'],o['yan']) for o in od])
json.dump(R,open(sys.argv[2],'w'))
