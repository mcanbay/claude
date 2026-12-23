"""A3 pafta altyapısı: ölçekli çizim alanı, antet, ölçü çizgisi, aksonometri, gölge."""
import math, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle, Arc, PathPatch
from matplotlib.path import Path
from tasarim import *
from tasarim import _a
plt.rcParams.update({'font.family':['Inter','DejaVu Sans'],'font.size':7,'pdf.fonttype':3,'axes.unicode_minus':False})
MM=1/25.4
INK='#22282e'; GRI='#7a828a'; ACIK='#c9ced3'
C=dict(dk='#e3a17c',dk2='#c9774a',kon='#8fa9c4',kon2='#4f6f92',ort='#d9d4c7',yesil='#dde8d0',agac='#a9c492',agac2='#6f9358',yol='#e6e7e8',kal='#f3f1ec',avlu='#f1e3cd',par='#c8372d',cek='#2f6db3',su='#c5dbe6',ram='#b9bec3')
def tr(x,n=2):
    s=f'{x:,.{n}f}'; return s.replace(',','_').replace('.',',').replace('_','.')
class Pafta:
    def __init__(s,no,bas,alt,olcek=None):
        s.f=plt.figure(figsize=(420*MM,297*MM)); s.no=no
        a=s.f.add_axes([0,0,1,1]); a.set_xlim(0,420); a.set_ylim(0,297); a.axis('off'); s.a=a
        a.plot([8,412,412,8,8],[8,8,289,289,8],c=INK,lw=.9); a.plot([322,322],[8,289],c=INK,lw=.5)
        a.text(328,280,bas,fontsize=15,weight='bold',va='top',color=INK)
        a.text(328,270.5,alt,fontsize=8.5,va='top',color=GRI,linespacing=1.4)
        a.plot([322,412],[30,30],c=INK,lw=.5)
        a.text(328,26,'Bursa · Nilüfer · Odunluk Mah.\n4632 ada 9 parsel · 3.372,09 m²',fontsize=7,va='top',linespacing=1.45)
        a.text(328,15.5,'Ön etüt. Ruhsat eki değildir.',fontsize=6.3,va='top',color=GRI)
        a.text(408,26,f'{no:02d}',fontsize=20,weight='bold',ha='right',va='top')
        if olcek: a.text(408,15.5,f'Ölçek 1/{olcek} (A3)',fontsize=7,ha='right',va='top',weight='bold')
        s.y=250
    def eks(s,x,y,w,h,olc,cx,cy):
        """mm cinsinden pencere, olc: 1/olc, merkez (cx,cy) metre"""
        ax=s.f.add_axes([x/420,y/297,w/420,h/297]); k=olc/1000
        ax.set_xlim(cx-w*k/2,cx+w*k/2); ax.set_ylim(cy-h*k/2,cy+h*k/2); ax.axis('off'); ax.olc=olc; return ax
    def baslik(s,t): s.a.text(328,s.y,t,fontsize=8.5,weight='bold',va='top'); s.y-=6
    def satir(s,a,b='',renk=None,kalin=False,cizgi=True):
        x=328
        if renk: s.a.add_patch(MP([(328,s.y-3.1),(331.5,s.y-3.1),(331.5,s.y),(328,s.y)],fc=renk,ec=INK,lw=.3)); x=334
        w='bold' if kalin else 'normal'
        s.a.text(x,s.y,a,fontsize=7.2,va='top',weight=w); s.a.text(407,s.y,b,fontsize=7.2,va='top',ha='right',weight='bold' if kalin else 'medium')
        n=max(a.count('\n'),b.count('\n')); s.y-=4.9+3.2*n
        if cizgi: s.a.plot([328,407],[s.y+.9]*2,c=ACIK,lw=.3)
    def notlar(s,t,gen=56):
        import textwrap
        for p in t:
            L_=textwrap.wrap(p,gen); s.a.text(328,s.y,'\n'.join(L_),fontsize=6.9,va='top',linespacing=1.38,color='#3b4249'); s.y-=3.42*len(L_)+2.2
    def bosluk(s,k=3): s.y-=k
    def kuzey(s,x,y,aci=0):
        r=math.radians(aci); d=(math.sin(r),math.cos(r)); n=(d[1],-d[0]); q=7
        T=lambda a,b:(x+d[0]*a+n[0]*b,y+d[1]*a+n[1]*b)
        s.a.add_patch(MP([T(q,0),T(-q*.7,q*.45),T(-q*.35,0)],fc=INK,ec=INK,lw=.5)); s.a.add_patch(MP([T(q,0),T(-q*.7,-q*.45),T(-q*.35,0)],fc='w',ec=INK,lw=.5))
        s.a.text(*T(q+3,0),'K',ha='center',va='center',weight='bold',fontsize=9)
    def olcekcubuk(s,x,y,olc,m=20):
        k=1000/olc
        for i in range(4): s.a.add_patch(MP([(x+i*m/4*k,y),(x+(i+1)*m/4*k,y),(x+(i+1)*m/4*k,y+1.6),(x+i*m/4*k,y+1.6)],fc=INK if i%2==0 else 'w',ec=INK,lw=.4))
        for i in (0,2,4): s.a.text(x+i*m/4*k,y+2.4,f'{i*m//4}'+(' m' if i==4 else ''),fontsize=6,ha='center')
def cokgen(ax,g,z=1,**k):
    if g is None or g.is_empty: return
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type!='Polygon': continue
        V=[];K=[]
        for r in [q.exterior]+list(q.interiors):
            c=list(r.coords); V+=c; K+=[Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(V,K),zorder=z,**k))
def yaz(ax,x,y,t,b=7,z=20,**k):
    k.setdefault('ha','center'); k.setdefault('va','center'); k.setdefault('color',INK); return ax.text(x,y,t,fontsize=b,zorder=z,**k)
def olcu(ax,p,q,of=0,t=None,b=6.3,renk=INK,z=18):
    """p-q arası ölçü çizgisi, of: sola kaydırma (m)"""
    l=math.dist(p,q); d=((q[0]-p[0])/l,(q[1]-p[1])/l); n=(-d[1],d[0])
    P=(p[0]+n[0]*of,p[1]+n[1]*of);R=(q[0]+n[0]*of,q[1]+n[1]*of); k=ax.olc/1000
    ax.plot([P[0],R[0]],[P[1],R[1]],c=renk,lw=.45,zorder=z)
    for a,o in ((P,p),(R,q)):
        ax.plot([a[0]-(d[0]+n[0])*.9*k,a[0]+(d[0]+n[0])*.9*k],[a[1]-(d[1]+n[1])*.9*k,a[1]+(d[1]+n[1])*.9*k],c=renk,lw=.8,zorder=z)
        if abs(of)>0: ax.plot([o[0],a[0]],[o[1],a[1]],c=renk,lw=.2,zorder=z)
    an=math.degrees(math.atan2(d[1],d[0]))
    if an>90.5: an-=180
    if an<=-89.5: an+=180
    ar=math.radians(an); m=((P[0]+R[0])/2-math.sin(ar)*1.9*k,(P[1]+R[1])/2+math.cos(ar)*1.9*k)
    ax.text(*m,t or tr(l),fontsize=b,rotation=an,ha='center',va='center',color=renk,zorder=z+1,rotation_mode='anchor')
def agac(ax,x,y,r=1.9,z=6):
    ax.add_patch(Circle((x,y),r,fc=C['agac'],ec=C['agac2'],lw=.4,alpha=.85,zorder=z)); ax.add_patch(Circle((x,y),r*.12,fc=C['agac2'],ec='none',zorder=z))
