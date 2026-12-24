# İnsan gövdesi (MakeHuman/MPFB verisi, CC0) + iskelet. Metre; x sağ, y ön, z yukarı.
import numpy as np,json,gzip,os
MH=os.environ.get('MH','/tmp/claude-0/s/622240492027/scratchpad/ask/anny_x/anny/data/mpfb2/')
# oyundaki kemikler: ad -> (üst kemik, MPFB kemiği)
KEM=[('kalca',-1,'pelvis'),('bel',0,'spine_01'),('gogus',1,'spine_03'),('boyun',2,'neck_01'),('kafa',3,'head'),('omuzL',2,'clavicle_l'),('kolL',5,'upperarm_l'),('onkolL',6,'lowerarm_l'),('elL',7,'hand_l'),('omuzR',2,'clavicle_r'),('kolR',9,'upperarm_r'),('onkolR',10,'lowerarm_r'),('elR',11,'hand_r'),('ustL',0,'thigh_l'),('altL',13,'calf_l'),('ayakL',14,'foot_l'),('ustR',0,'thigh_r'),('altR',16,'calf_r'),('ayakR',17,'foot_r')]
def don(a,t,c,P):
    a=a/np.linalg.norm(a);q=P-c;return c+q*np.cos(t)+np.cross(a,q)*np.sin(t)+a*(q@a)[...,None]*(1-np.cos(t))
def yukle():
    V=[];F=[];G={};g=None
    for l in open(MH+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='g':g=p[1];G.setdefault(g,[])
        elif p[0]=='f':
            f=[int(x.split('/')[0])-1 for x in p[1:]];G[g].append(f)
    V=np.array(V)
    def hed(n,k):
        for l in gzip.open(MH+'targets/macrodetails/'+n+'.target.gz','rt'):
            if l.strip() and l[0]!='#':i,x,y,z=l.split()[:4];V[int(i)]+=k*np.array([float(x),float(y),float(z)])
    for r in('caucasian','asian','african'):hed(r+'-male-young',1/3)
    hed('universal-male-young-averagemuscle-averageweight',.45);hed('universal-male-young-maxmuscle-averageweight',.55)
    V=np.stack([-V[:,0],V[:,2],V[:,1]],1)*.1
    kup=lambda n:V[np.unique([i for f in G[n] for i in f])].mean(0)
    R=json.load(open(MH+'rigs/standard/rig.game_engine.json'));R=R.get('bones',R);W=json.load(open(MH+'rigs/standard/weights.game_engine.json'))['weights']
    def uc(b,u='head'):
        d=R[b][u];return kup(d['cube_name']) if d['strategy']=='CUBE' else V[d['vertex_indices']].mean(0) if 'vertex_indices' in d else V[d['vertex_index']]
    # parmakları kavrama biçimine kıvır
    ağ={k:(np.array([i for i,_ in w],int),np.array([x for _,x in w])) for k,w in W.items() if w}
    for s,ac in(('r',{'index':(18,38,22),'middle':(58,72,38),'ring':(62,74,40),'pinky':(64,74,40)}),('l',{'index':(44,52,30),'middle':(50,54,32),'ring':(54,56,34),'pinky':(56,58,34)})):
        E=[]
        for p in ac:
            a,b,c=[uc(f'{p}_0{i}_{s}') for i in(1,2,3)];t=uc(f'{p}_03_{s}','tail');E.append(np.cross((b-a)/np.linalg.norm(b-a),(t-c)/np.linalg.norm(t-c)))
        ek=np.sum(E[1:],0);ek/=np.linalg.norm(ek)
        for p in ac:
            for i in(3,2,1):
                w=np.zeros(len(V))
                for j in range(i,4):
                    ix,x=ağ[f'{p}_0{j}_{s}'];w[ix]+=x
                c=uc(f'{p}_0{i}_{s}');w=np.clip(w,0,1)[:,None];V[:]=V*(1-w)+don(ek,np.radians(ac[p][i-1]),c,V)*w
                # eklem küpleri de parmakla döner
                for j in range(i,4):
                    kb=[R[f'{p}_0{j}_{s}']['head']['cube_name']] if j>i else []
                    if j==3:kb.append(R[f'{p}_03_{s}']['tail'].get('cube_name'))
                    for n in kb:
                        if n:
                            ix=np.unique([q for f in G[n] for q in f]);V[ix]=don(ek,np.radians(ac[p][i-1]),c,V[ix])
    J=np.array([uc(m) for _,_,m in KEM]);goz=(kup('joint-l-eye')+kup('joint-r-eye'))/2
    bf=G['body'];kul=np.unique([i for f in bf for i in f]);yer=V[kul,2].min();o=(1.625-.030)/(goz[2]-yer);D=lambda P:(P-np.array([0,J[0][1],yer]))*o+np.array([0,0,.030])
    el={s:np.array([D(uc(f'{p}_01_{s}')) for p in('index','middle','ring','pinky')]) for s in'lr'}
    V=D(V);J=D(J);goz=D(goz);A=np.zeros((len(V),len(KEM)));ad={m:i for i,(_,_,m) in enumerate(KEM)}
    for k,(ix,x) in ağ.items():
        t=k
        while t not in ad:
            t={'spine_02':'spine_01'}.get(t) or R[t]['parent']
            if t in('','Root'):t='pelvis'
        A[ix,ad[t]]+=x
    yn=-np.ones(len(V),int);yn[kul]=np.arange(len(kul));A=A[kul];A/=A.sum(1,keepdims=True)
    return dict(V=V[kul],F=[[yn[i] for i in f] for f in bf],J=J,A=A,goz=goz,el=el)
if __name__=='__main__':
    b=yukle();print(b['V'].min(0),b['V'].max(0),b['goz']);[print(k[0],b['J'][i].round(3)) for i,k in enumerate(KEM)]
