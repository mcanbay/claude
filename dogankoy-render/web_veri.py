"""3D görüntüleyici için küçük ikili model. python web_veri.py mc.npz CIKTI.bin  (biçim: uint32 başlık uzunluğu, JSON, int16 konum, uint32 indeks)"""
import numpy as np,sys,json,struct
d=np.load(sys.argv[1]);T=d['T'].astype(float);m=d['mat'];K=np.array([62,180,0.]);S=130/32767
g={'cam':['material_17','material_2'],'vitrin':['material_42'],'led':['material_24'],'koyu':['material_16','material_41','material_13','material_44','material_33','material_35'],'siva':['material_4'],'beyaz':['material_22','material_43','material_46','material','material_3'],'ahsap':['material_15'],'tavan':['material_15_0'],'sove':['material_25','material_32','material_40','material_26'],'yol':['material_18'],'meydan':['material_31'],'asfalt':['Polished_Concrete_New'],'kaldirim':['material_37'],'bordur':['material_38','material_39'],'cim':['Grass_Light_Green'],'arazi':['material_36'],'cakil':['Groundcover_Rock_Crushed_2_inch'],'seramik':['Field_Square_Tile','material_45','__','material_1','material_23'],'su':['Water_Pool_Light'],'havuz':['material_29','material_30'],'deck':['material_28'],'pirinc':['material_47']}
hv=[];hi=[];H=[];vo=io=0
for k,L in g.items():
    t=T[np.isin(m,L)]
    if k in('arazi','asfalt','kaldirim','bordur'):
        c=t.reshape(-1,3);c[:,0]=np.clip(c[:,0],62-129,62+129);c[:,1]=np.clip(c[:,1],180-129,180+129)
    q=np.round((t.reshape(-1,3)-K)/S).astype(int);u,i=np.unique(q,axis=0,return_inverse=True);i=i.reshape(-1,3);i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
    H.append(dict(k=k,v=[vo,len(u)],i=[io,i.size]));vo+=len(u);io+=i.size;hv.append(u.astype('<i2'));hi.append(i.astype('<u4').ravel())
h=json.dumps(dict(s=S,p=H)).encode();h+=b' '*((4-len(h)%4)%4);v=np.concatenate(hv).tobytes();v+=b'\0'*((4-len(v)%4)%4)
open(sys.argv[2],'wb').write(struct.pack('<I',len(h))+h+v+np.concatenate(hi).tobytes());print('nokta',vo,'ucgen',io//3)
