"""Web gezintisi paketi: dis.bin (dış geometri + köşe gölgesi), daire_X.bin/.webp.  python gez_paket.py sahne.blend gez.npz GZ CIKTI [dis|daire]"""
import numpy as np,sys,json,struct,os,ctypes
B,G,GZ,O,NE=sys.argv[1:6];os.makedirs(O,exist_ok=True)
def yaz(ad,H,*D):
    h=json.dumps(H).encode();h+=b' '*((4-len(h)%4)%4);b=b''
    for a in D:q=a.tobytes();b+=q+b'\0'*((4-len(q)%4)%4)
    open(f'{O}/{ad}','wb').write(struct.pack('<I',len(h))+h+b);print(ad,round((len(b)+len(h))/1e6,2),'MB')
if NE=='daire':
    from PIL import Image
    from scipy import ndimage as nd
    import importlib.util
    p=os.path.dirname(importlib.util.find_spec('oidn').origin)+'/lib.linux.x64/';ctypes.CDLL(p+'libtbb.so.12.5',ctypes.RTLD_GLOBAL);L=ctypes.CDLL(p+'libOpenImageDenoise.so.1.4.3');v=ctypes.c_void_p;z=ctypes.c_size_t
    for f,r,a in(('NewDevice',v,[ctypes.c_int]),('CommitDevice',None,[v]),('NewFilter',v,[v,ctypes.c_char_p]),('SetSharedFilterImage',None,[v,ctypes.c_char_p,v,ctypes.c_int,z,z,z,z,z]),('SetFilter1b',None,[v,ctypes.c_char_p,ctypes.c_bool]),('CommitFilter',None,[v]),('ExecuteFilter',None,[v]),('GetDeviceError',ctypes.c_int,[v,v])):
        q=getattr(L,'oidn'+f);q.restype=r;q.argtypes=a
    d=L.oidnNewDevice(0);L.oidnCommitDevice(d)
    def temiz(a,m):
        ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);a=np.ascontiguousarray(a[ix[0],ix[1]].astype('f4'));o=np.empty_like(a);h,w=a.shape[:2];f=L.oidnNewFilter(d,b'RT')
        L.oidnSetSharedFilterImage(f,b'color',a.ctypes.data,3,w,h,0,0,0);L.oidnSetSharedFilterImage(f,b'output',o.ctypes.data,3,w,h,0,0,0);L.oidnSetFilter1b(f,b'hdr',True);L.oidnCommitFilter(f);L.oidnExecuteFilter(f);assert L.oidnGetDeviceError(d,None)==0;return o
    R=4.
    def adalar(U):   # UV köşe paylaşan üçgenler = ada
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components as cc
        n=len(U);_,i=np.unique(np.round(U.reshape(-1,2)*200000).astype(int),axis=0,return_inverse=True);i=i.reshape(-1,3);v=i.max()+1;g=coo_matrix((np.ones(n*2),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),(v,v));return cc(g,False)[1][i[:,0]]
    def mobilya(q):
        from PIL import ImageDraw
        U,E,aE=q['eU'],q['E'].astype('f4'),q['aE'];W=E.shape[0];ad=adalar(U);im=Image.new('I',(W,W),0);D=ImageDraw.Draw(im);it=Image.new('I',(W,W),0);Dt=ImageDraw.Draw(it);p=U*W
        for j in range(len(U)):f=[tuple(x) for x in p[j]];D.polygon(f,fill=int(ad[j])+1);Dt.polygon(f,fill=j+1)
        I=np.asarray(im).copy();t=np.asarray(it).copy();I[~aE]=0;L=E.sum(2);mx=nd.maximum(np.where(I>0,L,0),t,np.arange(1,len(U)+1));gom=(mx<.004)&(np.bincount(np.where(I>0,t,0).ravel(),minlength=len(U)+1)[1:]>=6)   # yeterli noktası olup hiç ışık almayan = gömülü yüz
        n=ad.max()+2;y,x=np.nonzero(I);k=I[y,x];lo=np.full((n,2),W);hi=np.zeros((n,2),int)
        for c,a in((0,y),(1,x)):np.minimum.at(lo[:,c],k,a);np.maximum.at(hi[:,c],k,a)
        alan=np.bincount(k,minlength=n);uz=np.maximum((hi-lo+1).max(1),1);ince=(alan/uz<26)|((hi-lo+1).min(1)<26);S=np.zeros_like(E);G=np.zeros((W,W),'f4');r=5;pad=lambda a:np.pad(a,((r,r),(r,r))+((0,0),)*(a.ndim-2));Ip,Ep=pad(I),pad(np.minimum(E,6))
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                if dx*dx+dy*dy>r*r+1:continue
                w=np.exp(-(dx*dx+dy*dy)/18);a=slice(r+dy,r+dy+W),slice(r+dx,r+dx+W);h=((Ip[a]==I)&(I>0))*np.float32(w);G+=h;S+=Ep[a]*h[...,None]
        Y=S/np.maximum(G,1e-6)[...,None];o=temiz(E,aE);m=ince[I]&(I>0);o[m]=Y[m];d=nd.distance_transform_edt(I==0,return_distances=False,return_indices=True);o=np.where((I==0)[...,None],o[d[0],d[1]],o);print('ada',n,'ince',int(ince.sum()),'gomulu',int(gom.sum()));return o,~gom
    for k in 'CB':
        if not os.path.exists(f'{GZ}/daire_{k}.npz'):continue
        q=np.load(f'{GZ}/daire_{k}.npz');T,U,M=q['kT'],q['kU'],q['kM'];s=np.argsort(M,kind='stable');T,U,M=T[s],U[s],M[s];K=np.array([62,180,0.])
        for ad,x in(('k','A'),('e','E')):
            if ad=='e':a,kal=mobilya(q)
            else:a=temiz(q[x],q['a'+x])
            a=np.clip(a/R,0,1);a=np.where(a>.0031308,1.055*np.maximum(a,1e-9)**(1/2.4)-.055,12.92*a);Image.fromarray((a[::-1]*255+.5).astype('u1')).save(f'{O}/d{k}_{ad}.webp',quality=88)
        g=[[str(n)[3:],int((M==n).sum())] for n in np.unique(M)];e=q['eT'][kal];yaz(f'd{k}.bin',dict(g=g,n=[len(T),len(e)]),(T-K).astype('<f4'),U.astype('<f4'),(e-K).astype('<f4'),q['eU'][kal].astype('<f4'),(lambda c:(np.where(c>.0031308,1.055*np.maximum(c,1e-9)**(1/2.4)-.055,12.92*c)*255+.5).clip(0,255).astype('u1'))(q['eC'][kal]))
    sys.exit()
import bpy
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B));sc=bpy.context.scene;d=np.load(G);T=d['T'].astype(float);m=d['m'].astype('U40')
GR={'cam':['material_17','material_2'],'vitrin':['material_42'],'led':['material_24'],'koyu':['material_16','material_41','material_13','material_44','material_33','material_35'],'siva':['material_4'],'beyaz':['material_22','material_43','material_46','material','material_3'],'ahsap':['material_15'],'tavan':['material_15_0'],'sove':['material_25','material_32','material_40','material_26'],'yol':['material_18'],'meydan':['material_31'],'asfalt':['Polished_Concrete_New'],'kaldirim':['material_37'],'bordur':['material_38','material_39'],'cim':['Grass_Light_Green'],'arazi':['material_36'],'cakil':['Groundcover_Rock_Crushed_2_inch'],'seramik':['Field_Square_Tile','material_45','__','material_1','material_23'],'su':['Water_Pool_Light'],'havuz':['material_29','material_30'],'deck':['material_28'],'pirinc':['material_47']}
print('eslesmeyen',set(np.unique(m))-{x for v in GR.values() for x in v})
P={k:T[np.isin(m,v)] for k,v in GR.items()}
def dort(a,b,c,e):return np.array([[a,b,c],[a,c,e]],float)
# C blok zemin holü: modelde döşeme yok, tamamlandı; asansör kapısı
P['beyaz']=np.concatenate([P['beyaz'],dort((85.9,180.1,.3),(88.41,180.1,.3),(88.41,187.25,.3),(85.9,187.25,.3))]);P['koyu']=np.concatenate([P['koyu'],dort((86.56,180.19,.3),(87.76,180.19,.3),(87.76,180.19,2.4),(86.56,180.19,2.4))])
# bahçe eşyaları ve araçlar
SN=[('deck','deck'),('minder','minder'),('semsiye','beyaz'),('metal','koyu'),('boya_beyaz','a_beyaz'),('boya_gri','a_gri'),('boya_lacivert','a_lacivert'),('boya_bordo','a_bordo'),('arac_cam','a_cam'),('lastik','koyu'),('perde','perde'),('outdoor','hasir'),('bollard','led')]
E={};dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.collections['ESYA'].objects:
    if o.type!='MESH' or o.name.startswith('direk') and abs(o.location.x-62)>125 or abs(o.location.x-62)>125:continue
    me=o.data
    if o.name.startswith('masa'):
        q=o.modifiers.new('d','DECIMATE');q.ratio=.3;bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    me.calc_loop_triangles();n=len(me.loop_triangles);v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);i=np.empty(n*3,'i4');me.loop_triangles.foreach_get('vertices',i);mi=np.empty(n,'i4');me.loop_triangles.foreach_get('material_index',mi);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3];t=v[i].reshape(-1,3,3)
    for j,x in enumerate(o.data.materials):
        if not (mi==j).any():continue
        k=next((b for a,b in SN if x and x.name.startswith(a)),'koyu')
        if k=='koyu' and x and not x.name.startswith(('metal','lastik')):print('?',x.name)
        E.setdefault(k,[]).append(t[mi==j])
for x0,x1,y0,y1,z in((53.7,61,178.9,191.3,6.3),(77.2,85.9,177.7,190.7,14.1)):
    E['perde']=[t[~((t.mean(1)>[x0,y0,z]).all(1)&(t.mean(1)<[x1,y1,z+2.8]).all(1))] for t in E['perde']]
for k,L in E.items():P[k]=np.concatenate(([P[k]] if k in P else [])+L)
def bol(t,H):   # en uzun kenardan ikiye
    son=[];
    while len(t):
        e=np.linalg.norm(t-np.roll(t,-1,1),axis=2);i=e.argmax(1);c=t.mean(1);b=(e.max(1)>H)&(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2>.3)&(np.abs(c[:,0]-60)<60)&(np.abs(c[:,1]-181)<30);son.append(t[~b]);t=t[b];i=i[b]
        if not len(t):break
        r=np.arange(len(t));a,s,u=t[r,i],t[r,(i+1)%3],t[r,(i+2)%3];o=(a+s)/2;t=np.concatenate([np.stack([a,o,u],1),np.stack([o,s,u],1)])
    return np.concatenate(son)
for k in('arazi','asfalt','kaldirim','bordur'):
    c=P[k].reshape(-1,3);c[:,0]=np.clip(c[:,0],-67,191);c[:,1]=np.clip(c[:,1],51,309)
AY={'cam','vitrin','su','arazi','asfalt','led','perde','minder','hasir','a_beyaz','a_gri','a_lacivert','a_bordo','a_cam'}
for k in P:
    t=P[k];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);P[k]=t[a>1e-6]
    if k not in AY:P[k]=bol(P[k],1.3 if k in('siva','beyaz','cim','yol','meydan','seramik','tavan','ahsap') else 1.8)
print({k:len(v) for k,v in P.items()})
UZ={}
for o in bpy.data.collections['CEVRE'].objects:
    if o.type!='MESH' or not o.name.startswith(('uzak','y','k_','k.','k')) :continue
    me=o.data;k={'arazi':'u_arazi','asfalt':'u_yol','kaldirim':'u_kaldirim'}.get(me.materials[0].name)
    if not k:continue
    me.calc_loop_triangles();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);i=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',i);W=np.array(o.matrix_world);v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3];UZ.setdefault(k,[]).append(v[i].reshape(-1,3,3))
for k,L in UZ.items():P[k]=np.concatenate(L);AY.add(k);print(k,len(P[k]))
for c in bpy.data.collections:
    for o in list(c.objects):
        if o.name not in('kam',) and c.name not in('BITKI',):bpy.data.objects.remove(o)
BI={}
for o in bpy.data.collections['BITKI'].objects:
    n=len(o.data.vertices)
    if o.name.startswith('cim_') or not n:continue
    v=np.empty(n*3);o.data.vertices.foreach_get('co',v);s=np.empty(n);o.data.attributes['sc'].data.foreach_get('value',s);BI[o.name]=np.c_[v.reshape(-1,3)-[62,180,0],s].round(2).tolist()
for o in list(bpy.data.collections['BITKI'].objects):bpy.data.objects.remove(o)
def kopru(ad,t):
    n=len(t);me=bpy.data.meshes.new(ad);me.vertices.add(n*3);me.vertices.foreach_set('co',t.astype('f4').ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',np.arange(n*3,dtype='i4'));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype='i4')*3);me.update();return me
AK=[k for k in P if k not in AY];A=np.concatenate([P[k] for k in AK]);x=bpy.data.materials.new('x');x.use_nodes=True
sc.cycles.samples=24;sc.cycles.use_adaptive_sampling=False
w=sc.world;w.light_settings.distance=5
R=[]
for y in range(2):
    # örnek noktaları üçgen içine çekilir ki komşu yüzeyin içinde kalmasın
    t=A if y==0 else A[:,::-1];me=kopru('ao',t);me.materials.append(x);q=me.color_attributes.new('c','FLOAT_COLOR','CORNER');me.color_attributes.active_color=q;o=bpy.data.objects.new('ao',me);sc.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS');c=np.empty(len(t)*12,'f4');me.color_attributes['c'].data.foreach_get('color',c);c=c.reshape(-1,3,4)[...,0];R.append(c if y==0 else c[:,::-1]);bpy.data.objects.remove(o);print('ao',y,c.mean(),flush=True)
Q=np.maximum(R[0],R[1]);Q=np.maximum(Q,.5*Q.max(1,keepdims=True));AO={};i=0
for k in AK:AO[k]=Q[i:i+len(P[k])];i+=len(P[k])
K=np.array([62,180,0.]);H=[];V=[];C=[];I=[];vo=io=0
for k,t in P.items():
    S=(2600 if k.startswith('u_') else 130)/32767;q=np.round((t.reshape(-1,3)-K)/S).astype(np.int64);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];n=n*np.sign(n[np.arange(len(n)),np.abs(n).argmax(1)])[:,None];nk=np.repeat(np.round(n*4).astype(np.int64),3,0)
    a=(AO[k].ravel()*255).astype(int) if k in AO else np.full(len(q),255)
    u,ix,iv=np.unique(np.c_[q,nk],axis=0,return_index=True,return_inverse=True);iv=iv.ravel();s=np.bincount(iv,a)/np.bincount(iv);j=iv.reshape(-1,3);j=j[(j[:,0]!=j[:,1])&(j[:,1]!=j[:,2])&(j[:,0]!=j[:,2])]
    H.append(dict(k=k,s=S,v=[vo,len(u)],i=[io,j.size]));vo+=len(u);io+=j.size;V.append(u[:,:3].astype('<i2'));C.append(s.astype('u1'));I.append(j.astype('<u4').ravel())
print('nokta',vo,'ucgen',io//3);yaz('dis.bin',dict(n=vo,p=H,b=BI),np.concatenate(V),np.concatenate(C),np.concatenate(I))
