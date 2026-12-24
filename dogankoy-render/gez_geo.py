"""Gezinti için geometri hazırlığı: örnek daireleri ayırır, kapı boşluklarını açar.  python gez_geo.py mc.npz gez.npz"""
import numpy as np,sys
D={ # örnek daireler: F=döşeme kotu, kutu=iç hacim (x0,x1,y0,y1), oda=boş hacimler, kapi=(eksen, x0,x1,y0,y1), ana kapı ilk sırada
 'C':dict(F=14.1,kutu=[(77.28,80.36,179.03,189.97),(80.36,85.77,179.03,190.57),(82.94,85.77,177.83,179.03)],
  oda=dict(salon=(77.3,82.85,179.05,183.55),mutfak=(82.95,85.75,177.85,182.05),hol=(82.85,85.75,182.15,183.55),hol2=(83.95,85.75,183.55,186.75),hol3=(80.4,85.75,185.55,186.75),yatak=(77.3,80.3,185.55,189.95),oda2=(80.4,83.1,186.85,190.55),oda3=(83.2,85.75,186.85,190.55),banyo=(77.3,83.85,183.65,185.45),g=(84.15,84.95,182.0,182.2)),
  kapi=[('x',85.75,85.9,182.5,183.4),('x',80.3,80.4,185.68,186.53),('y',81.6,82.45,186.75,186.85),('y',84.2,85.05,186.75,186.85),('x',83.85,83.95,184.15,185.0)],cam=(80.16,82.02,178.8,179.08)),
 'B':dict(F=6.3,kutu=[(53.76,56.84,180.03,191.23),(56.84,60.9,180.03,190.33),(53.76,56.70,179.03,180.03)],
  oda=dict(salon=(56.68,60.88,180.05,182.95),salon2=(56.88,60.88,183.05,185.82),gec=(56.7,60.88,183.05,184.25),uc=(57.085,60.88,182.9,183.1),hol=(53.78,56.78,183.05,187.8),mutfak=(53.78,56.58,179.05,182.95),oda2=(53.78,56.78,187.9,191.2),yatak=(56.88,60.88,185.92,190.3),g=(54.93,55.83,182.9,183.1)),
  kapi=[('x',53.62,53.78,183.3,184.2),('y',55.6,56.45,187.8,187.9),('x',56.78,56.88,186.3,187.15)],cam=(58.86,60.3,179.85,180.1))}
KH=2.1
def bol(P,b):
    """dışbükey çokgenleri kutuya göre (iç, dış) böler; b=((x0,x1),(y0,y1),(z0,z1))"""
    dis=[]
    for ax in range(3):
        for s,k in((1,b[ax][0]),(-1,b[ax][1])):
            ic=[]
            for p in P:
                d=s*(p[:,ax]-k)
                if (d>=-1e-6).all():ic.append(p);continue
                if (d<=1e-6).all():dis.append(p);continue
                a,c=[],[]
                for i in range(len(p)):
                    j=(i+1)%len(p)
                    (a if d[i]>=0 else c).append(p[i])
                    if d[i]*d[j]<0:
                        q=p[i]+(p[j]-p[i])*d[i]/(d[i]-d[j]);a.append(q);c.append(q)
                if len(a)>2:ic.append(np.array(a))
                if len(c)>2:dis.append(np.array(c))
            P=ic
    return P,dis
yelp=lambda P:[np.array([p[0],p[i],p[i+1]]) for p in P for i in range(1,len(p)-1)]
def ayir(T,mat,b,izin=None):
    """T,mat -> (içteki T,mat), (dıştaki T,mat)"""
    lo,hi=T.min(1),T.max(1);B=np.array(b);s=((lo<B[:,1]-1e-6)&(hi>B[:,0]+1e-6)).all(1)|((lo<=B[:,1])&(hi>=B[:,0])).all(1)
    if izin is not None:s&=izin
    I,Im,O,Om=[],[],[T[~s]],[mat[~s]]
    for t,m in zip(T[s],mat[s]):
        a,c=bol([t],b);a,c=yelp(a),yelp(c);I+=a;Im+=[m]*len(a)
        if c:O.append(np.array(c));Om.append(np.array([m]*len(c)))
    I=np.array(I).reshape(-1,3,3);Im=np.array(Im,dtype=mat.dtype);O=np.concatenate(O);Om=np.concatenate(Om).astype(mat.dtype)
    A=lambda t:np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>2e-6
    return (I[A(I)],Im[A(I)]) if len(I) else (I,Im),(O[A(O)],Om[A(O)])
if __name__=='__main__':
    d=np.load(sys.argv[1]);T=d['T'].astype(float);m=d['mat'];CI={}
    dog=~np.isin(m,['material_17','material_16'])
    for k,v in D.items():
        F=v['F'];pt,pm=[],[]
        for x0,x1,y0,y1 in v['kutu']:
            dog=~np.isin(m,['material_17','material_16']);(i,im),(T,m)=ayir(T,m,((x0,x1),(y0,y1),(F-.01,F+2.72)),dog);pt.append(i);pm.append(im)
        t,tm=np.concatenate(pt),np.concatenate(pm)
        for ax,x0,x1,y0,y1 in v['kapi']:
            e=.03;kb=((x0-e*(ax=='x'),x1+e*(ax=='x')),(y0-e*(ax=='y'),y1+e*(ax=='y')),(F+.004,F+KH));_,(t,tm)=ayir(t,tm,kb);_,(T,m)=ayir(T,m,kb)
        # balkon kapısı: sağ kanat açık
        c=T.mean(1);x0,x1,y0,y1=v['cam'];s=(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1)&(c[:,2]>F+.02)&(c[:,2]<F+2.62)&np.isin(m,['material_17','material_16']);print(k,'balkon kapisi',s.sum(),T[s].reshape(-1,3).min(0).round(2),T[s].reshape(-1,3).max(0).round(2));T,m=T[~s],m[~s]
        # yön: boş hacme bakan yüz; hiçbir yana bakmayan atılır
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];c=t.mean(1);R=[*[(*r,2.699) for r in v['oda'].values()],*[(a,b,g,h,KH) for _,a,b,g,h in v['kapi']]]
        bos=lambda p:np.any([(p[:,0]>r[0])&(p[:,0]<r[1])&(p[:,1]>r[2])&(p[:,1]<r[3])&(p[:,2]<F+r[4]) for r in R],0)&(p[:,2]>F+.001)&(p[:,2]<F+2.699)
        a,b=bos(c+n*.012),bos(c-n*.012);tek=a^b;t=np.where((b&~a)[:,None,None],t[:,::-1],t)[tek];n=np.where((b&~a)[:,None],-n,n)[tek];c=c[tek];tm=tm[tek]
        r=v['oda'].get('banyo');by=(c[:,0]>r[0]-.02)&(c[:,0]<r[1]+.02)&(c[:,1]>r[2]-.02)&(c[:,1]<r[3]+.02) if r else np.zeros(len(c),bool)
        sinif=np.where((n[:,2]>.9)&(c[:,2]<F+.06),'zemin',np.where((n[:,2]<-.9)&(c[:,2]>F+2.5),'tavan','duvar'));sinif=np.where(by&(sinif!='tavan'),'banyo',sinif)
        A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;print(k,'yuz',len(t),{q:round(A[sinif==q].sum(),1) for q in np.unique(sinif)},'atilan',(~tek).sum(),np.unique(tm));CI['t'+k]=t;CI['s'+k]=sinif
    c=T.mean(1)
    def sil(ad,b,mm=None,tas=False):
        global T,m,c
        s=np.all([(c[:,i]>b[i][0])&(c[:,i]<b[i][1]) for i in range(3)],0)
        if mm:s&=np.isin(m,mm)
        print('sil',ad,s.sum(),np.unique(m[s]));T,m,c=T[~s],m[~s],c[~s]
    for ad,x,y in(('A',27.59,190.0),('B',52.35,191.6),('C',87.15,190.9)):   # cam giriş kapıları: orta kısım açık
        q=(np.abs(c[:,0]-x)<1.4)&(np.abs(c[:,1]-y)<1.6)&(m=='material_17')&(c[:,2]<4.4)
        if q.any():
            v=T[q].reshape(-1,3);print(ad,'giris cami',v.min(0).round(2),v.max(0).round(2));kb=((x-.6,x+.6),(v[:,1].max()-.25,v[:,1].max()+.05),(-.5,2.35));_,(T,m)=ayir(T,m,kb,np.isin(m,['material_17','material_16','material_35']));c=T.mean(1)
    # modelde merdiven kolunun başını kapatan cam korkuluklar: üstte kat varsa kaldırılır
    q=(m=='material_2')&(np.ptp(T[...,1],axis=1)<.03)&(np.ptp(T[...,0],axis=1)>1)&(T[...,2].min(1)<np.where(T[...,0].min(1)>80,17,15.2));print('merdiven basi korkuluk',q.sum());T,m=T[~q],m[~q];c=T.mean(1)
    q=np.isin(m,['material_42']);p=c[q];print('vitrin x',np.unique(p[p[:,0]<104][:,0].round(1)))
    _,(T,m)=ayir(T,m,((92.95,94.75),(175.3,175.9),(.31,2.5)),m=='material_42');c=T.mean(1)   # dükkân girişi
    sil('site kapisi',((61.55,63.55),(166.95,167.15),(0,2.4)),['material_44']);print('kapi44',T[m=='material_44'].reshape(-1,3).min(0),T[m=='material_44'].reshape(-1,3).max(0))
    np.savez(sys.argv[2],T=T.astype('f4'),m=m,**CI)
