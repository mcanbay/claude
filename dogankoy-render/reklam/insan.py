"""Pencere sahnesi için sade figürler (MakeHuman verisi, CC0): elbiseli yetişkin + çocuk. python insan.py CIKTI.npz"""
import numpy as np,json,gzip,sys,os
MH=os.environ.get('MH','/tmp/claude-0/s/622240492027/scratchpad/ask/anny_x/anny/data/mpfb2/')
V0=[];G={};g=None
for l in open(MH+'3dobjs/base.obj'):
    p=l.split()
    if not p:continue
    if p[0]=='v':V0.append([float(x) for x in p[1:4]])
    elif p[0]=='g':g=p[1];G.setdefault(g,[])
    elif p[0]=='f':G[g].append([int(x.split('/')[0])-1 for x in p[1:]])
V0=np.array(V0);R=json.load(open(MH+'rigs/standard/rig.game_engine.json'));R=R.get('bones',R);AG=json.load(open(MH+'rigs/standard/weights.game_engine.json'))['weights']
def hed(V,n,k):
    for l in gzip.open(MH+'targets/macrodetails/'+n+'.target.gz','rt'):
        if l.strip() and l[0]!='#':i,x,y,z=l.split()[:4];V[int(i)]+=k*np.array([float(x),float(y),float(z)])
def rot(P,c,a,t,w):a=np.array(a,float);a/=np.linalg.norm(a);q=P-c;r=c+q*np.cos(t)+np.cross(a,q)*np.sin(t)+np.outer(q@a,a)*(1-np.cos(t));return P+(r-P)*w[:,None]
def figur(cins,yas,boy,poz,etek=None,sac='topuz'):
    V=V0.copy()
    for r in('caucasian','asian','african'):hed(V,f'{r}-{cins}-{yas}',1/3)
    hed(V,f'universal-{cins}-{yas}-averagemuscle-averageweight',1.);V=np.stack([-V[:,0],V[:,2],V[:,1]],1)*.1   # yüz -y? -> aşağıda düzeltilir
    kup=lambda n:V[np.unique([i for f in G[n] for i in f])].mean(0)
    uc=lambda b,u='head':(lambda d:kup(d['cube_name']) if d['strategy']=='CUBE' else V[d['vertex_indices']].mean(0))(R[b][u])
    alt=lambda b:[b]+[y for x in R if R[x]['parent']==b for y in alt(x)]
    def ag(b):
        w=np.zeros(len(V))
        for k in alt(b):
            for i,x in AG.get(k,[]):w[i]+=x
        return np.clip(w,0,1)
    for b,a,t in poz:V=rot(V,uc(b),a,np.radians(t),ag(b))
    bf=[f for f in G['body']];k=np.unique([i for f in bf for i in f]);yn=-np.ones(len(V),int);yn[k]=np.arange(len(k));P=V[k];F=[[yn[i] for i in f] for f in bf]
    o=boy/(P[:,2].max()-P[:,2].min());z0=P[:,2].min();c=uc('pelvis');D=lambda q:(q-np.array([c[0],c[1],z0]))*o;J={b:D(uc(b)) for b in('pelvis','head','neck_01','thigh_l','calf_l','spine_03','upperarm_l','upperarm_r')};P=D(P)
    parca=[('govde',P,F)]
    # giysi: uzun kollu üst + tayt; gövdeden yumuşatılıp dışa alınır
    ac_=np.maximum.reduce([ag('head')[k],ag('hand_l')[k],ag('hand_r')[k],ag('foot_l')[k],ag('foot_r')[k],ag('neck_01')[k]*.9]);Fg=[f for f in F if max(ac_[i] for i in f)<.5]
    kn=np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]);kn=np.r_[kn,kn[:,::-1]];say=np.bincount(kn[:,0],minlength=len(P));Q=P.copy()
    for _ in range(14):
        t=np.stack([np.bincount(kn[:,0],Q[kn[:,1],i],len(P)) for i in range(3)],1)/say[:,None];Q=t
    nr=np.zeros_like(P)
    for f in F:
        q=np.cross(Q[f[1]]-Q[f[0]],Q[f[2]]-Q[f[0]])
        for i in f:nr[i]+=q
    nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9;yn2=((Q-Q.mean(0))*nr).sum(1).mean();Q=Q+nr*np.sign(yn2)*.021*boy/1.6;parca.append(('elbise',Q,Fg));P=np.where(ac_[:,None]<.4,P*.0+Q-nr*np.sign(yn2)*.012,P);parca[0]=('govde',P,F)
    if etek:   # elbise: gövde çevresinden kesit -> etek
        zb,ze,ac=etek;N=48;Z=np.linspace(zb,ze,16)*boy;ang=np.linspace(0,2*np.pi,N,endpoint=False);X=[]
        kol=np.maximum(ag('upperarm_l'),ag('upperarm_r'))[k]>.3
        for i,z in enumerate(Z):
            s=P[(abs(P[:,2]-z)<.03*boy)&~kol][:,:2];m=s.mean(0);u=np.c_[np.cos(ang),np.sin(ang)];r=np.array([((s-m)@q).max() for q in u]);t=i/15;X.append((m,r,t))
        kal=X[6][1];ring=[]
        for i,(m,r,t) in enumerate(X):
            rr=r+.012
            if t>.35:rr=np.maximum(kal*(1+ac*(t-.35)),r+.012)*(1+.035*np.sin(ang*9+t*2)*(t-.35)/.65)
            ring.append(np.c_[X[min(i,6)][0]+np.c_[np.cos(ang),np.sin(ang)]*rr[:,None],np.full(N,Z[i])])
        E=np.concatenate(ring);Fq=[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(15) for j in range(N)];parca.append(('elbise',E,Fq))
    # saç: kafanın üst-arka kısmı şişirilir
    h=P[ag('head')[k]>.6];m=(h.max(0)+h.min(0))/2;e=(h.max(0)-h.min(0))/2;u,v=np.meshgrid(np.linspace(0,np.pi,18),np.linspace(0,2*np.pi,28,endpoint=False),indexing='ij');S=np.stack([np.sin(u)*np.cos(v),np.sin(u)*np.sin(v),np.cos(u)],-1).reshape(-1,3);Fs=[[i*28+j,(i+1)*28+j,(i+1)*28+(j+1)%28,i*28+(j+1)%28] for i in range(17) for j in range(28)]
    on=np.sign(D(kup('joint-l-eye'))[1]-m[1]);parca.append(('sac',S*e*np.array([1.02,.86,.80])+m+np.array([0,-on*.022,.03]),Fs))
    if sac=='topuz':parca.append(('sac',S*.052*np.array([1,1,.9])+m+np.array([0,-on*(e[1]+.02),e[2]*.55]),Fs))
    print(cins,yas,'boy',P[:,2].max(),'yuz yonu y',on);return parca
kol=lambda t:[('upperarm_l',(0,1,0),-t),('upperarm_r',(0,1,0),t)]
if __name__=='__main__':
    O={}
    A=figur('female','young',1.68,kol(38)+[('lowerarm_l',(1,0,0),12),('lowerarm_r',(1,0,0),14),('head',(1,0,0),8)],(.74,.26,.75))
    C=figur('female','child',1.16,kol(34),(.72,.38,1.0),'topuz')
    for n,Q in(('anne',A),('cocuk',C)):
        for i,(a,P,F) in enumerate(Q):O[f'{n}|{a}|{i}|v']=P.astype('f4');O[f'{n}|{a}|{i}|f']=np.array([f if len(f)==4 else f+[-1] for f in F],'i4')
    np.savez(sys.argv[1],**O)
