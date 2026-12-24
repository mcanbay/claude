# python paket.py PISMIS CIKTI : pişmiş askeri oyunun a/ klasörüne koyar (json + webp); ada kenarlarını doldurur ki uzaktan dikiş görünmesin
import sys,os,json,base64,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
G,C=sys.argv[1:3];os.makedirs(C,exist_ok=True);ac=lambda n:np.asarray(Image.open(f'{G}/asker_{n}.png').convert('RGB'));D=json.load(open(f'{G}/asker.json'));K=[k[0] for k in D['kemik']];J=np.array(D['J']);W=ac('orm').shape[0];b_=lambda a,t:base64.b64encode(a.astype(t).tobytes()).decode()
KOL=[(K.index('kol'+y),J[K.index('kol'+y)],J[K.index('onkol'+y)]) for y in'LR']
def oku(q):c=lambda k,t,n:np.frombuffer(base64.b64decode(q[k]),t).reshape(-1,n);return c('p','<i2',3)/1e4,c('si','u1',4),c('sw','u1',4)/255,c('u','<u2',2),c('i','<u4',3)
# ayrı parça olan kol bantlarını çıkar: bant aşağıda doğrudan kumaşın rengine işlenir
for q in(D['m'],D['az']):
    p,si,sw,u,I=oku(q);_,kn=np.unique(np.round(p*1e4).astype(int),axis=0,return_inverse=True);kn=kn.ravel();n=kn.max()+1;E=np.concatenate([I[:,:2],I[:,1:]]);_,L=connected_components(coo_matrix((np.ones(len(E)),(kn[E[:,0]],kn[E[:,1]])),(n,n)));L=L[kn];saf=np.isin(si[:,0],[k[0] for k in KOL])&(sw[:,0]>.999);bn=np.zeros(L.max()+1,bool)
    for c in range(L.max()+1):bn[c]=saf[L==c].all()
    I=I[~bn[L[I[:,0]]]];q['i']=b_(I,'<u4');
    # bot konçlarının üst ucu paçanın içinde kalsın
    p=p.copy()
    for c in np.unique(L):
        v=L==c
        if p[v,2].min()<.02 and p[v,2].max()<.30:
            y='R' if p[v,0].mean()>0 else 'L';A,Bt=J[K.index('alt'+y)],J[K.index('ayak'+y)];h=v&(p[:,2]>.205);t=((p[h,2]-A[2])/(Bt[2]-A[2]))[:,None];o_=A+(Bt-A)*t;p[h,:2]=(o_+(p[h]-o_)*.70)[:,:2]
    q['p']=b_(np.round(p*1e4),'<i2')
    print('ucgen',len(I),'cikan parca',bn.sum())
p,si,sw,u,I=oku(D['m']);uv=u/65535*[W,-W]+[0,W]-.5;M=np.zeros((W,W),bool);B=np.zeros((W,W),np.float32)
w=np.zeros((len(p),len(K)));np.add.at(w,(np.arange(len(p))[:,None],si),sw);yumu=w.max(1)<.999
bt=np.full((2,len(p)),9.)
for y,(k,A,Bt) in enumerate(KOL):l=(Bt-A)/np.linalg.norm(Bt-A);t=(p-A)@l;r=np.linalg.norm(p-A-t[:,None]*l,axis=1);bt[y]=np.where((w[:,k]>.25)&(r<.115),t-.118,9)
for t in I:
    q=uv[t];x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+1,W);X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1));a,b,c=q;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9 or not X.size:continue
    v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;z=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;ic=(v>=-.02)&(z>=-.02)&(v+z<=1.02);M[y0:y1,x0:x1]|=ic
    for y in(0,1):
        h=bt[y][t]
        if yumu[t].any() and (h<8).all():e=np.abs(h[0]*(1-v-z)+h[1]*v+h[2]*z);k=np.clip((.026-e)/.0012,0,1)*(1-.55*(np.abs(e-.0215)<.0011));B[y0:y1,x0:x1]=np.where(ic,k,B[y0:y1,x0:x1])
orm=ac('orm');bos=orm.max(2)<6;print('iska',round((bos&M).sum()/M.sum(),4));ix=edt(~(M&~bos),return_distances=False,return_indices=True);dol=lambda a:a[ix[0],ix[1]];o=dol(orm).copy();ao=o[...,:1]/255.;B=B[...,None];o[...,1]=np.where(B[...,0]>.3,190,o[...,1])
rg=np.random.default_rng(1);nz=np.asarray(Image.fromarray((rg.random((W//2,W//2))*255).astype('uint8')).resize((W,W)),float)[...,None]/255
for t,r in enumerate(((48,132,232),(246,124,26))):Image.fromarray(((dol(ac(f'renk{t}'))*(1-B)+np.array(r)*(.86+.14*nz)*B)*(.55+.45*ao)).clip(0,255).astype('uint8')).save(f'{C}/r{t}.webp',quality=84,method=6)
# kat aralarında ters dönen normaller parlak leke yapmasın: eğim sınırlanır
n=dol(ac('nor')).astype(np.float32)/127.5-1;zz=n[...,2:];xy=n[...,:2]*np.clip((zz-.05)/.4,0,1);l=np.linalg.norm(xy,axis=2,keepdims=True);xy*=np.minimum(1,.80/np.maximum(l,1e-6));nr=((np.concatenate([xy,np.sqrt(1-(xy**2).sum(2,keepdims=True))],2)+1)*127.5+.5).clip(0,255).astype('uint8')
Image.fromarray(o).resize((1024,1024),Image.LANCZOS).save(f'{C}/o.webp',quality=84,method=6);Image.fromarray(nr).resize((1536,1536),Image.LANCZOS).save(f'{C}/n.webp',quality=88,method=6)
# kumaş, kemer hizasında yalnız kalçaya bağlı olsun ki arası açılmasın
zb=J[0][2]+.085
for q in(D['m'],D['az']):
    p,si,sw,_,_=oku(q);w=np.zeros((len(p),len(K)));np.add.at(w,(np.arange(len(p))[:,None],si),sw);kol=w[:,[i for i,k in enumerate(K) if 'ol' in k or 'el' in k and k!='bel']].sum(1)
    f=np.clip(1.6-np.where(p[:,2]>zb,np.abs(p[:,2]-zb)/.075,np.abs(p[:,2]-zb)/.035),0,1)*(w.max(1)<.999)*(kol<.05);w*=(1-f)[:,None];w[:,0]+=f;ix_=np.argsort(-w,1)[:,:4];x=np.take_along_axis(w,ix_,1);x=np.round(x/x.sum(1,keepdims=True)*255);x[:,0]+=255-x.sum(1);q['si'],q['sw']=b_(ix_,'u1'),b_(x,'u1')
json.dump(D,open(f'{C}/asker.json','w'),separators=(',',':'))
print({f:round(os.path.getsize(f'{C}/{f}')/1e6,2) for f in sorted(os.listdir(C))})
