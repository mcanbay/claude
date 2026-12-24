# python paket.py PISMIS CIKTI : pişmiş silahları oyunun s/ klasörüne koyar (json + webp)
import sys,os,json,shutil,numpy as np
from PIL import Image
G,C=sys.argv[1:3];os.makedirs(C,exist_ok=True)
def renk(im,o,a):
    # koyu çelik gerçek zamanlı ışıkta kömür gibi kalmasın: metal yüzeyin rengi açılır
    if a not in('tufek','pompa','hafif'):return im
    r=np.asarray(im,float)/255;m=(np.asarray(o,float)[...,2:]/255>.5)*1.;l=r**2.2;l=l*(1-m)+m*np.minimum(l*1.9+np.array([.036,.037,.041]),.62);return Image.fromarray((l**(1/2.2)*255+.5).clip(0,255).astype('uint8'))
def orm(im,a):
    if a not in('tufek','pompa','hafif'):return im
    r=np.asarray(im,float).copy();m=r[...,2]>127;r[...,1]=np.where(m,r[...,1]*.85+38,r[...,1]);return Image.fromarray(r.clip(0,255).astype('uint8'))
for a in('tufek','pompa','hafif','keskin','tabanca','bicak'):
    if not os.path.exists(f'{G}/{a}_e_nor.png'):print('eksik',a);continue
    shutil.copy(f'{G}/{a}.json',f'{C}/{a}.json');ac=lambda n:Image.open(f'{G}/{a}_{n}.png').convert('RGB');b=1024 if a=='bicak' else 2048
    renk(ac('g_renk'),ac('g_orm'),a).resize((b,b),Image.LANCZOS).save(f'{C}/{a}_r.webp',quality=84,method=6);orm(ac('g_orm'),a).resize((1024,1024),Image.LANCZOS).save(f'{C}/{a}_o.webp',quality=84,method=6);n=1024 if a=='bicak' else 1536;ac('g_nor').resize((n,n),Image.LANCZOS).save(f'{C}/{a}_n.webp',quality=90,method=6)
    r=np.asarray(ac('e_renk'),float);ao=np.asarray(ac('e_orm'),float)[...,:1]/255;Image.fromarray((r*.84*(.45+.55*ao)).clip(0,255).astype('uint8')).save(f'{C}/{a}_er.webp',quality=82,method=6);ac('e_nor').save(f'{C}/{a}_en.webp',quality=88,method=6)
print(sum(os.path.getsize(f'{C}/{f}') for f in os.listdir(C))/1e6,'MB')
