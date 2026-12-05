"""PDF zemin kat planından ve TKGM KML'inden geometri.json üretir.

Bu betik 4632 ada 9 parsel çizimine özeldir: PDF'teki çizgilerin sırası (parsel 0,
yapı yaklaşma sınırı 10-148, zemin kat kütlesi 149, dükkân ayrımları 150-160/180/3878,
avlu 170/200) bu dosyaya göre seçilmiştir. Gereken: poppler-utils (pdftocairo).

Kullanım:  python plandan_geometri.py plan.pdf parsel.kml
"""
import json, math, re, subprocess, sys, tempfile, os
PDF_FILE, KML_FILE = sys.argv[1], sys.argv[2]
OUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geometri.json")
SVG_FILE = os.path.join(tempfile.mkdtemp(), "plan.svg")
subprocess.run(["pdftocairo", "-svg", PDF_FILE, SVG_FILE], check=True)

def svg_paths(svg_file):
  src=open(svg_file).read()
  body=src.split('</defs>')[1]
  paths=[]
  for m in re.finditer(r'<path ([^>]*?)/>', body):
      a=m.group(1)
      d=re.search(r' d="([^"]*)"',a).group(1)
      t=re.search(r'transform="matrix\(([^)]*)\)"',a)
      sw=re.search(r'stroke-width="([^"]*)"',a)
      da=re.search(r'stroke-dasharray="([^"]*)"',a)
      M=[float(x) for x in t.group(1).split(',')] if t else [1,0,0,1,0,0]
      toks=re.findall(r'[MLCZ]|-?[\d.]+(?:e-?\d+)?',d)
      subs=[];cur=None;i=0;cmd=None
      while i<len(toks):
          tk=toks[i]
          if tk in 'MLCZ':
              cmd=tk;i+=1
              if cmd=='Z':
                  if cur: cur.append(cur[0])
                  continue
              continue
          if cmd=='M':
              cur=[];subs.append(cur);cur.append((float(toks[i]),float(toks[i+1])));i+=2;cmd='L'
          elif cmd=='L':
              cur.append((float(toks[i]),float(toks[i+1])));i+=2
          elif cmd=='C':
              p0=cur[-1];p1=(float(toks[i]),float(toks[i+1]));p2=(float(toks[i+2]),float(toks[i+3]));p3=(float(toks[i+4]),float(toks[i+5]));i+=6
              for k in range(1,7):
                  s=k/6;u=1-s
                  cur.append((u**3*p0[0]+3*u*u*s*p1[0]+3*u*s*s*p2[0]+s**3*p3[0],u**3*p0[1]+3*u*u*s*p1[1]+3*u*s*s*p2[1]+s**3*p3[1]))
      a_,b,c,dd,e,f=M
      for s in subs:
          pts=[(a_*x+c*y+e,b*x+dd*y+f) for x,y in s]
          if len(pts)>=2: paths.append({'sw':sw.group(1) if sw else None,'dash':da.group(1) if da else None,'pts':pts})
  return paths



kml_txt=open(KML_FILE,encoding='utf-8').read()
kml=re.search(r'<coordinates>(.*?)</coordinates>',kml_txt,re.S).group(1)
ll=[tuple(map(float,l.split(',')[:2])) for l in kml.split()]
if ll[0]==ll[-1]:ll=ll[:-1]
lat0=sum(p[1] for p in ll)/len(ll);lon0=sum(p[0] for p in ll)/len(ll)
# WGS84 meters per degree
phi=math.radians(lat0)
mlat=111132.92-559.82*math.cos(2*phi)+1.175*math.cos(4*phi)
mlon=111412.84*math.cos(phi)-93.5*math.cos(3*phi)
K=[((lo-lon0)*mlon,(la-lat0)*mlat) for lo,la in ll]
def area(p):return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
print('kml area',area(K))
for i,p in enumerate(K):print(i,round(p[0],2),round(p[1],2), round(math.dist(p,K[(i+1)%len(K)]),2))
pdf=[(258.27,78.03),(266.06,165.05),(566.31,206.52),(513.57,319.2),(439.62,440.02),(217.87,440.02),(197.14,101.4)]
Pm=[(x,-y) for x,y in pdf]
print('pdf area pt2',area(Pm))
for i,p in enumerate(Pm):print(i,round(math.dist(p,Pm[(i+1)%len(Pm)])/6.12,2))
P=svg_paths(SVG_FILE)
par=[(x/6.12,-y/6.12) for x,y in P[0]['pts'][:-1]]
def cen(p):
    A=0;cx=0;cy=0
    for i in range(len(p)):
        x0,y0=p[i];x1,y1=p[(i+1)%len(p)];c=x0*y1-x1*y0;A+=c;cx+=(x0+x1)*c;cy+=(y0+y1)*c
    return cx/(3*A),cy/(3*A)
def inside(pt,poly):
    x,y=pt;c=False
    for i in range(len(poly)):
        x0,y0=poly[i];x1,y1=poly[i-1]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:c=not c
    return c
cp=cen(par);ck=cen(K)
pc=[(x-cp[0],y-cp[1]) for x,y in par]
kc=[(x-ck[0],y-ck[1]) for x,y in K]
grid=[(x,y) for x in range(-50,51) for y in range(-50,51)]
inP=[inside(g,pc) for g in grid]
best=None
for mir in (1,-1):
  for d in range(0,360,2):
    t=math.radians(d)
    kr=[(mir*x*math.cos(t)-y*math.sin(t),mir*x*math.sin(t)+y*math.cos(t)) for x,y in kc]
    inK=[inside(g,kr) for g in grid]
    iou=sum(a and b for a,b in zip(inP,inK))/sum(a or b for a,b in zip(inP,inK))
    if not best or iou>best[0]:best=(iou,mir,d)
print(best)
def segd(p,a,b):
    ax,ay=a;bx,by=b;px,py=p;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L)) if L else 0
    return math.hypot(px-ax-t*dx,py-ay-t*dy)
def bd(p,poly):return min(segd(p,poly[i],poly[i-1]) for i in range(len(poly)))
raw=P[0]['pts'][:-1]
def tf(prm,x,y):
    th,s,tx,ty=prm
    u=x/s;v=-y/s
    c,sn=math.cos(th),math.sin(th)
    return (c*u-sn*v+tx, sn*u+c*v+ty)
def cost(prm):
    pts=[tf(prm,x,y) for x,y in raw]
    a=sum(bd(p,K)**2 for p in pts)
    b=sum(bd(k,pts)**2 for k in K)
    return a+b
# initial
th=math.radians(34)
s=6.12
u0,v0=cp[0],cp[1]
c,sn=math.cos(th),math.sin(th)
tx=ck[0]-(c*u0-sn*v0);ty=ck[1]-(sn*u0+c*v0)
prm=[th,s,tx,ty];step=[math.radians(1),0.05,1,1]
best=cost(prm)
for it in range(400):
    improved=False
    for k in range(4):
        for sg in (1,-1):
            q=prm[:];q[k]+=sg*step[k];cq=cost(q)
            if cq<best:best=cq;prm=q;improved=True
    if not improved:
        step=[x/2 for x in step]
        if step[1]<1e-6:break
print('fit',math.degrees(prm[0]),prm[1],prm[2],prm[3],'rms',math.sqrt(best/(len(raw)+len(K))))
F={'prm':prm,'lat0':lat0,'lon0':lon0,'mlat':mlat,'mlon':mlon,'K':K}


th,s,tx,ty=F['prm'];c,sn=math.cos(th),math.sin(th)
def W(p):
    u=p[0]/s;v=-p[1]/s
    return [round(c*u-sn*v+tx,3),round(sn*u+c*v+ty,3)]
def simp(pts,tol):
    out=[pts[0]]
    for k in range(1,len(pts)-1):
        a,b,cc=out[-1],pts[k],pts[k+1];L=math.dist(a,cc)
        d=abs((cc[0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(cc[1]-a[1]))/L if L else 0
        if d>tol:out.append(b)
    out.append(pts[-1]);return out
def dedup(p):
    o=[]
    for q in p:
        if not o or math.dist(o[-1],q)>0.02:o.append(q)
    if math.dist(o[0],o[-1])<0.05:o=o[:-1]
    return o
def area(p):return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
D={}
D['parcel']=[[round(x,3),round(y,3)] for x,y in F['K']]
dash=[]
for i in range(10,149):
    for q in P[i]['pts']:dash.append(q)
D['setback']=dedup([W(q) for q in simp(dash,0.6)])
pod=dedup([W(q) for q in simp(P[149]['pts'],0.05)])
if area(pod)<0:pod=pod[::-1]
D['podium']=pod
D['dividers']=[[W(P[i]['pts'][0]),W(P[i]['pts'][-1])] for i in [150,151,152,153,154,155,156,157,158,159,160,180,3878]]
D['ring']=dedup([W(q) for q in P[170]['pts']])
pl=dedup([W(q) for q in P[200]['pts']])
D['planter']=pl
D['trees']=[W(q)+[2.3] for q in [(341.8,302.4),(355.2,314.4),(410.4,307.2),(430.6,316.8)]]
# roads (pdf coords)
r=[(-15.4,466.5),(26.1,467.0),(189.1,470.6)]
r+=P[0]['pts'][4:12][::-1]  # bottom-right fillet etc reversed? check order
r+=[(-15.4,466.5)][:0]
road=[(-15.4,466.5),(26.1,467.0),(189.1,470.6)]+[tuple(q) for q in P[0]['pts'][4:11][::-1]][::-1]
road=[(-15.4,466.5),(26.1,467.0),(189.1,470.6)]+[tuple(q) for q in P[0]['pts'][10:2:-1]]
road+=[tuple(q) for q in P[0]['pts'][2:3]]
road+=[tuple(q) for q in P[6]['pts'][::-1]]
road+=[(769.8,-9.8)]
road+=[tuple(q) for q in P[7]['pts'][:15][::-1]]
road+=[tuple(q) for q in P[4]['pts'][::-1]]
D['road']=dedup([W(q) for q in road])
D['neighbors']=[dedup([W(q) for q in P[i]['pts']]) for i in (1,2,3)]
D['labels']=[{'t':'Yol','p':W((300,494)),'a':W((189,470.6)),'b':W((448,470.6))},{'t':'Yol (Dere Sk.)','p':W((592,372)),'a':W((540.5,333.7)),'b':W((611.5,182))}]
# frame for ground
D['frame']=[W(q) for q in [(-15.4,-9.8),(769.8,-9.8),(769.8,539.0),(-15.4,539.0)]]
# tower
A=W((202.5,184.3));B=W((217.2,425.5))
ax=[B[0]-A[0],B[1]-A[1]];L=math.hypot(*ax);ax=[ax[0]/L,ax[1]/L]
# inward normal: toward podium centroid
cx=sum(p[0] for p in pod)/len(pod);cy=sum(p[1] for p in pod)/len(pod)
n=[-ax[1],ax[0]]
if (cx-A[0])*n[0]+(cy-A[1])*n[1]<0:n=[ax[1],-ax[0]]
def inside(pt,poly):
    x,y=pt;cc=False
    for i in range(len(poly)):
        x0,y0=poly[i];x1,y1=poly[i-1]
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:cc=not cc
    return cc
def P2(u,v):return [A[0]+ax[0]*u+n[0]*v,A[1]+ax[1]*u+n[1]*v]
DEP=12.0;R=2.5
# extent along u where rect with depth DEP (corner rounding R on outer side) fits
def fits(u,end):
    # test points on the rounded rectangle edge near the end
    pts=[]
    for v in [R+0.05,DEP*0.5,DEP-0.05]:
        pts.append(P2(u,v))
    sgn=1 if end=='top' else -1
    for k in range(0,10):
        a=math.radians(90*k/9)
        pts.append(P2(u+sgn*(R-R*math.sin(a)),R-R*math.cos(a)+0.05))
    return all(inside(p,pod) for p in pts)
u0=-10
while not fits(u0,'top'):u0+=0.05
u1=L+10
while not fits(u1,'bot'):u1-=0.05
print('A',A,'axis',ax,'n',n,'L',L,'u0',u0,'u1',u1,'len',u1-u0)
D['tower']={'origin':A,'axis':ax,'normal':n,'u0':round(u0,2),'u1':round(u1,2),'depth':DEP,'r':R}
D['geo']={'lat0':F['lat0'],'lon0':F['lon0'],'mlat':F['mlat'],'mlon':F['mlon']}
print('podium area',area(pod),'parcel',abs(area(D['parcel'])),'setback',abs(area(D['setback'])))
json.dump(D,open(OUT_FILE,'w'),separators=(',',':'))
