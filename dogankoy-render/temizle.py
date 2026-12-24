"""Üst üste binen (ön/arka) çift yüzleri ve sıfır alanlı üçgenleri atar. python temizle.py m.npz mc.npz"""
import numpy as np,json,sys
d=np.load(sys.argv[1]);T=d['V'].reshape(-1,3,3).astype(float);UV=d['UV'].reshape(-1,3,2);say=d['say']//3
M=json.loads(str(d['mats']));tm=np.repeat(d['mat'],say);part=np.repeat(np.arange(len(say)),say)
q=np.round(T*1000).astype(np.int64);h=q[...,0]*73856093^q[...,1]*19349663^q[...,2]*83492791
_,inv=np.unique(np.sort(h,1),axis=0,return_inverse=True);inv=inv.ravel()
zayif={'material_4','material_22','material_26','material_40'}   # eşleşmede dokulu/özel malzeme kazansın
onc=np.array([M[m]['ad'] in zayif for m in tm]);o=np.lexsort((np.arange(len(T)),onc,inv))
keep=o[np.r_[True,np.diff(inv[o])>0]];A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2
keep=np.sort(keep[A[keep]>1e-8]);print(len(T),'->',len(keep))
np.savez(sys.argv[2],T=T[keep].astype('f4'),UV=UV[keep],mat=np.array([M[m]['ad'] for m in tm])[keep],part=part[keep],yol=d['yol'],mats=json.dumps({v['ad']:v for v in M.values()}))
