"""Gün akışı: sabit kamera, gerçek güneş dönüşü (hızlandırılmış zaman). python gun.py sahne.blend VARLIK CIKTI sahne GENISLIK ORNEK kareler"""
import sys,os,time
A=sys.argv[:];sys.argv=A[:1]+A[1:4]+['x',A[5],A[6]];sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import render as rr,bpy
sc=rr.sc;W=int(A[5]);sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.cycles.samples=int(A[6]);sc.render.use_persistent_data=True
rr.IS['salon']=('qwantani_late_afternoon_puresky',0,1.0,1.7,0)
# Gerçek yön: modelin +y ekseni kuzeyden 29° doğuya bakıyor (resmi parsel) -> güneşin pusula açısı = 119 - az
# ad: (kare sayısı, ışık, (güneş azimutu baş, son), (konum,hedef,lens,kaydırma), (pozlama baş, son))
AZS=tuple(map(float,os.environ.get('AZS','-22,-66').split(',')))
C={'salon':(84,'salon',AZS,((83.0,183.2,15.35),(78.6,180.1,15.35),17,-.03),(1.5,1.5)),
 'havuz':(66,'gunduz',(-30,-78),((73.3,172.3,2.1),(61.5,184.5,2.1),19,.15),(.35,.35)),
 'bahce':(84,'ikindi',(-108,-150),((23.5,168.0,1.7),(52,180,1.7),22,.16),(.45,.15))}
if __name__=='__main__':
    n,i,az,k,po=C[A[4]];os.makedirs(A[3],exist_ok=True);h,_,g,_,ge=rr.IS[i]
    for q in A[7].split(','):
        a,b,s=(list(map(int,q.replace(':','-').split('-')))+[1])[:3] if '-' in q else (int(q),int(q),1)
        for f in range(a,b+1,s):
            fn=os.path.abspath(f'{A[3]}/{f:04d}.png')
            if os.path.exists(fn):continue
            t=f/(n-1);rr.IS[i]=(h,az[0]+(az[1]-az[0])*t,g,po[0]+(po[1]-po[0])*t,ge);rr.dunya(i);rr.kamera(k[0],k[1],k[2],k[3]);sc.render.image_settings.file_format='PNG';sc.render.filepath=fn;z=time.time();bpy.ops.render.render(write_still=True);print('KARE',A[4],f,round(time.time()-z,1),flush=True)
