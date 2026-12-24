# Eldivenli eller: işaretli uzaklık alanı -> yüzey. Silahın kabzasına ve el kundağına göre biçimlenir (mm).
import numpy as np,bpy,bmesh,math
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,float)
def kap(P,a,b,ra,rb):
    ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
def yb(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def yuzey(f,lo,hi,ad,parca,mal,adim=2.2,dec=.35):
    n=np.ceil((hi-lo)/adim).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*adim for i in range(3)],indexing='ij'),-1)
    v,fc,_,_=marching_cubes(f(g.reshape(-1,3)).reshape(n),0,spacing=(adim,)*3);v=v+lo;me=bpy.data.meshes.new(ad);me.from_pydata(v.tolist(),[],fc[:,::-1].tolist());me.update()
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o['mal']=mal;o['parca']=parca;o['puruz']=180
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    m=o.modifiers.new('s','SMOOTH');m.iterations=2;m.factor=.4;m=o.modifiers.new('d','DECIMATE');m.ratio=dec;return o
def el(par,parmak,metak,bas,bilek,dirsek,avuc,parca):
    """parmak: her biri [(nokta,yarıçap)...]; metak: bilekten boğumlara; bas: başparmak; avuc: dolgu kapsülleri"""
    W,E=V(*bilek),V(*dirsek);u=(E-W)/np.linalg.norm(E-W)
    def govde(P):
        d=kap(P,W,W+u*42,25,28)
        for m in metak:d=yb(d,kap(P,W-u*2,m,17,11.2),12)
        for a,b,ra,rb in avuc:d=yb(d,kap(P,a,b,ra,rb),10)
        for F in [*parmak,bas]:
            q=None
            for (a,ra),(b,rb) in zip(F,F[1:]):
                s=kap(P,a,b,ra,rb);q=s if q is None else yb(q,s,3.5)
            for (a,ra) in F[1:-1]:q=np.maximum(q,-(np.linalg.norm(P-a,axis=-1)-0)*0-99) # eklem boşluğu yok
            d=yb(d,q,4.5)
        return d
    hep=np.array([W,W+u*60,*metak,*[p for F in [*parmak,bas] for p,_ in F]]);L=[yuzey(govde,hep.min(0)-34,hep.max(0)+34,par+'_eldiven',parca,'eldiven',1.9,.10)]
    # boğum korumaları
    def pad(P):
        d=None;c=np.mean([p for F in parmak for p,_ in F],0)
        for F in parmak[-4:]:
            a=F[0][0];b=F[1][0];y=(a+b)/2-c;y/=np.linalg.norm(y);s=kap(P,a+(b-a)*.02+y*4.2,a+(b-a)*.30+y*3.6,9.6,8.4);d=s if d is None else yb(d,s,2)
        return np.maximum(d,-(govde(P)+1.5)+0) if d is not None else P[:,0]
    L.append(yuzey(pad,hep.min(0)-34,hep.max(0)+34,par+'_pad',parca,'kaucuk',2.0,.2))
    # bilek bandı ve kol
    e1=np.cross(u,V(0,0,1));e1/=np.linalg.norm(e1);e2=np.cross(u,e1)
    def bant(P):
        t=(P-W)@u;r=np.linalg.norm(P-W-t[:,None]*u,axis=-1);return np.maximum(np.maximum(r-31.5,-(r-24)),np.abs(t-30)-11)
    L.append(yuzey(bant,W-60,W+u*30+60,par+'_bant',parca,'kaucuk',2.0,.2));uz=np.linalg.norm(E-W)
    def kol(P):
        q=P-W;t=q@u;x,y=q@e1,q@e2;r=np.hypot(x,y);a=np.arctan2(y,x);s=np.clip((t-38)/(uz-38),0,1)
        R=33+19*s**.8+1.9*np.sin(t*.105+1.9*np.sin(a+.6)+.9*np.sin(2*a))*(1-.3*s)+.9*np.sin(t*.19+2.2*np.sin(a*2+1))+1.2*np.sin(3*a+t*.03)
        return np.maximum(r-R,np.maximum(38-t,t-uz))
    L.append(yuzey(kol,np.minimum(W,E)-62,np.maximum(W,E)+62,par+'_kol',parca,'kumas',3.2,.16));return L
def sag(o,d,A,B,tetik,ara=20.5,ilk=16,sar=False,kol=(-215,-70,-95),parca='sag',yan=False):
    """o: kabza üst ortası (x,z), d: kabza ekseni (x,z) aşağı, A/B yarı derinlik/genişlik, tetik: (x,z)"""
    d=np.array(d,float);d/=np.linalg.norm(d);a=V(d[0],0,d[1]);f=V(-d[1],0,d[0]);s=V(0,1,0);O=V(o[0],0,o[1]);N=lambda F,S,K:O+f*F+s*S+a*K;r=9.4;a_,b_=A+r-1,B+r-1;P=[];M=[]
    for i in range(3):
        k=ilk+ara*i;kis=(1,.99,.9)[i];m=N(2-3*i,-b_-5,k-3);M.append(m);P.append([(m,10.6),(N(a_+3,-b_*.62,k),9.8),(N(a_+1.5,b_*.42,k+1),9.0),(N(a_*(.30-.1*i),b_+.5,k+2),7.8)])
    k=ilk-ara
    if sar:m=N(3,-b_-5,k-2);P.insert(0,[(m,10.6),(N(a_+3,-b_*.62,k),9.8),(N(a_+1.5,b_*.42,k),9),(N(a_*.3,b_+.5,k),7.8)])
    else:T=V(tetik[0],0,tetik[1]);m=N(6,-b_-5,k-1);P.insert(0,[(m,10.6),((m+T)/2+V(4,-9.5,3),9.6),(T+V(13,-11,1),8.8),(T+V(9,3,-1),7.6)])
    M.insert(0,m);b=[(N(-a_-7,-4,k+16),14.5),(N(-a_*.72,b_+2,k+3),11.6),(N(a_*.35,b_+3.5,k+5),10.4),(N(a_+(6 if not sar else -2),b_+2.5,k+(8 if not sar else 16)),8.8)]
    W=N(-a_-46,-16,ilk+34)
    if yan: # el dipçik bileğini ya da sapı yandan kavrar: bilek arkada, avuç sağda
        W=N(-8,-b_-22,ilk+84);b[0]=(N(-a_*.55,-b_*.75,k+27),13.5);b[1]=(N(-a_-2,1,k+9),11.4);b[2]=(N(-a_*.5,b_+1,k+6),10.2);b[3]=(N(a_*.25,b_+3,k+5),8.7)
        return el('sag',P,M,b,W,W+V(*kol),[(N(0,-b_-7,ilk),N(-3,-b_-9,ilk+46),14,17),(N(-10,-b_-3,ilk-6),N(-8,-b_-8,ilk+46),12,16)],parca)
    return el('sag',P,M,b,W,W+V(*kol),[(N(-a_-6,-9,ilk),N(-a_-7,-8,ilk+44),14,15)],parca)
def sol(c,Wg,H,kol=(-205,95,-135),parca='sol',egim=0):
    """c: el kundağı ortası (x,z), Wg/H yarı genişlik/yükseklik"""
    C=V(c[0],0,c[1]);N=lambda x,y,z:C+V(x,y,z);P=[];M=[];r=9.2
    for i,x in enumerate((33,12,-9,-29)):
        k=(1,1.04,1,.9)[i];m=N(x-4,3-i*1.5,-H-12);M.append(m);P.append([(m,10.6),(N(x,-Wg-r+1,-H*.72),9.7),(N(x+1,-Wg-r+.5,H*.30*k),8.9),(N(x+2,-Wg-r+3.5,H*.95*k),7.7)])
    b=[(N(-18,Wg+10,-H-6),14),(N(6,Wg+12,-H*.45),11.6),(N(32,Wg+10,H*.22),10.3),(N(54,Wg+7.5,H*.5),8.7)]
    W=N(-52,48,-H-34);return el('sol',P,M,b,W,W+V(*kol),[(N(14,20,-H-10),N(-24,24,-H-12),13,15)],parca)
