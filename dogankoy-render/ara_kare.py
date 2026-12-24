"""python ara_kare.py sahne.blend VARLIK EXR_KLASORU cekim CIKTI W [liste]  -> derinlik tabanlı ara kareler + AgX ton eşleme"""
import sys,os,glob,numpy as np
A=sys.argv[:];sys.argv=A[:4]+['x',A[6],'1'];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import video as V,bpy,OpenEXR
rr=V.rr;sc=rr.sc;W=int(A[6]);H=W*9//16;ad=A[4];s,isik,Y=V.C[ad];rr.dunya(isik);n=s*V.FPS
def oku(f):
    ch=OpenEXR.File(f).parts[0].channels
    if len(OpenEXR.File(f).parts)>1:
        ch={}
        for p in OpenEXR.File(f).parts:ch.update({f"{p.name() or ''}|{k}":v for k,v in p.channels.items()})
    rgb=z=None
    for k,v in ch.items():
        a=v.pixels
        if 'Combined' in k: rgb=a[...,:3] if a.ndim==3 else rgb
        if 'Depth' in k and 'Denois' not in k: z=a if a.ndim==2 else a[...,0]
    if rgb is None: rgb=np.stack([next(v.pixels for k,v in ch.items() if k.endswith('Combined.'+c)) for c in'RGB'],-1)
    return rgb.astype('f4'),np.minimum(z,3000).astype('f4')
def kam(f):
    p,h,l=V.poz(ad,f);p=np.array(p);d=np.array(h)-p;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);return p,np.stack([r,np.cross(d,r),d]),l/36*W   # sağ, aşağı, ileri
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def kaydir(rgb,z,a,b):
    p,Ra,f=a;q,Rb,_=b;c=np.stack([(xx-W/2+.5)/f,(yy-H/2+.5)/f,np.ones_like(xx)],-1)*z[...,None]   # z: kamera düzlemi derinliği
    from scipy import ndimage as nd
    e=(nd.maximum_filter(z,3)/np.maximum(nd.minimum_filter(z,3),.01)>1.12).ravel();gv=np.where(e,.04,1).astype('f4')   # derinlik kenarı: düşük güven
    w=(c.reshape(-1,3)@Ra+p-q)@Rb.T;Z=w[:,2];k=Z>.05;u=w[:,0]/np.maximum(Z,.05)*f+W/2-.5;v=w[:,1]/np.maximum(Z,.05)*f+H/2-.5
    x0,y0=np.floor(u).astype(int),np.floor(v).astype(int);fx,fy=u-x0,v-y0;col=rgb.reshape(-1,3);zb=np.full(H*W,1e9,'f4');L=[]
    for dx,dy,ww in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        X,Y_=x0+dx,y0+dy;m=k&(X>=0)&(X<W)&(Y_>=0)&(Y_<H)&(ww>.03);i=(Y_*W+X)[m];L.append((i,ww[m],Z[m],m));np.minimum.at(zb,i,Z[m].astype('f4'))
    O=np.zeros((H*W,3),'f4');S=np.zeros(H*W,'f4');S1=np.zeros(H*W,'f4')
    for i,ww,Zm,m in L:
        g=Zm<zb[i]*1.01+.04;i=i[g];ww=ww[g].astype('f4');S1+=np.bincount(i,ww,H*W).astype('f4');ww=ww*gv[m][g];S+=np.bincount(i,ww,H*W).astype('f4');cc=col[m][g]
        for j in range(3):O[:,j]+=np.bincount(i,ww*cc[:,j],H*W).astype('f4')
    return (O/np.maximum(S,1e-6)[:,None]).reshape(H,W,3),(np.clip(S1*1.6-.15,0,1)*(.03+.97*S/np.maximum(S1,1e-6))).reshape(H,W),zb.reshape(H,W)
def yaz(rgb,fn):
    im=bpy.data.images.new('x',W,H,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([rgb[::-1],np.ones((H,W,1),'f4')],-1).ravel().astype('f4'))
    r=sc.render.image_settings;r.media_type='IMAGE';r.file_format='JPEG';r.quality=96;im.save_render(os.path.abspath(fn),scene=sc);bpy.data.images.remove(im)
def ara(f,f0,f1,K0,K1):
    t=(f-f0)/(f1-f0);b=kam(f);a0,m0,z0=kaydir(*K0,kam(f0),b);a1,m1,z1=kaydir(*K1,kam(f1),b)
    m0=m0*np.where(z0>z1*1.03+.1,.02,1);m1=m1*np.where(z1>z0*1.03+.1,.02,1);w0=(1-t)*m0+1e-5;w1=t*m1+1e-5   # öndeki yüzey kazanır
    g=lambda x:x/(1+x);h=lambda x:x/np.maximum(1-x,1e-4)
    o=h((g(a0)*w0[...,None]+g(a1)*w1[...,None])/(w0+w1)[...,None]);bos=(m0+m1)<.002
    if bos.any():
        from scipy import ndimage as nd
        i=nd.distance_transform_edt(bos,return_distances=False,return_indices=True);o=o[i[0],i[1]]
    return o
if __name__=='__main__':
    K=sorted(int(os.path.basename(x)[:4]) for x in glob.glob(f'{A[3]}/{ad}/*.exr'));os.makedirs(f'{A[5]}/{ad}',exist_ok=True)
    if len(A)>7:
        atla=[int(x) for x in A[7].split(',')];K=[k for k in K if k not in atla]
    son={}
    for a,b in zip(K,K[1:]):
        for k in(a,b):
            if k not in son:son[k]=oku(f'{A[3]}/{ad}/{k:04d}.exr')
        for f in range(a,b+(b==K[-1])):
            if len(A)>7 and f not in atla:continue
            yaz(son[f][0] if f in son and f in K else ara(f,a,b,son[a],son[b]),f'{A[5]}/{ad}/{f:04d}.jpg')
        son={b:son[b]}
