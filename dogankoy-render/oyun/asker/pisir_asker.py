# asker.py içinden çalışır: düşük çokgenli model, UV, doku pişirme (iki takım rengi), kemik ağırlıkları, dışa aktarım
HED=dict(uniforma=4700,yelek=850,maske=520,eldivenL=520,eldivenR=520,cerceve=170,cam=90,kemer=170,kayis=80,dizkayis=64,dizlikL=140,dizlikR=140,kolbandi=170,botL=540,botR=540,kask=560,kaskband=150)
GR=lambda n,o:0 if n=='uniforma' else 3 if n=='cam' else 2 if o['dus']==0 or n in('cerceve','kayis','dizkayis','kolbandi','kaskband') else 1
YU=[[],[],[],[]];AL=[]
for o in YUK:
    n=o.name.split('.')[0];g=GR(n,o);YU[g].append(uygula(o));o['_g']=g
    for m in list(o.modifiers):
        if m.type=='BEVEL':
            if max(o.dimensions)<.05 or min(o.dimensions)<.008:o.modifiers.remove(m)
            else:m.segments=1 if n!='canta' else 2
        elif m.type=='SUBSURF' and n!='uniforma':m.levels=m.render_levels=0
    q=uygula(o);T_=sum(len(p.vertices)-2 for p in q.data.polygons)
    if n in HED and T_>HED[n]:m=q.modifiers.new('d','DECIMATE');m.ratio=HED[n]/T_;e=uygula(q);bpy.data.objects.remove(q);q=e
    k=len(q.data.vertices);co=np.zeros(k*3);q.data.vertices.foreach_get('co',co);co=co.reshape(-1,3);w=np.zeros((k,len(govde.KEM)))
    if o['kemik']:w[:,ad[o['kemik']]]=1
    elif n=='uniforma':
        kz=np.load(CK+'/kumas.npz');r_,i_=cKDTree(kz['X']).query(co,k=4);w=1/(r_+.002)**2;w/=w.sum(1,keepdims=True);w=(kz['W'][i_]*w[...,None]).sum(1)
    else:w=ag_(co)
    ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww/=ww.sum(1,keepdims=True)
    for c in range(4):
        q.data.attributes.new(f'i{c}','INT','POINT').data.foreach_set('value',ix[:,c].astype(np.int32));q.data.attributes.new(f'w{c}','FLOAT','POINT').data.foreach_set('value',ww[:,c].astype(np.float32))
    q.data.attributes.new('gr','INT','FACE').data.foreach_set('value',[g]*len(q.data.polygons));q.data.materials.clear();AL.append(q)
for o in YUK:bpy.data.objects.remove(o)
def birles(L,n):
    bpy.ops.object.select_all(action='DESELECT')
    for q in L:q.select_set(True)
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=n;return o
YU=[birles(L,f'yuksek{i}') for i,L in enumerate(YU)];al=birles(AL,'alcak');al.data.polygons.foreach_set('use_smooth',[True]*len(al.data.polygons));m=al.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
al.data.uv_layers.new(name='UV');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0022,area_weight=.2);bpy.ops.object.mode_set(mode='OBJECT');print('ucgen',len(al.data.polygons),flush=True)
def cikar(o):
    me=o.data;n=len(me.polygons)*3;li=np.zeros(n,int);me.loops.foreach_get('vertex_index',li);g=lambda c,k,t=np.float32:(lambda a:(c.foreach_get(k,a),a)[1])
    co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[li];no=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3);uv=np.zeros(n*2,np.float32);me.uv_layers[0].uv.foreach_get('vector',uv);uv=uv.reshape(-1,2);I=[];W=[]
    for c in range(4):
        a=np.zeros(len(me.vertices),np.int32);me.attributes[f'i{c}'].data.foreach_get('value',a);I.append(a[li]);a=np.zeros(len(me.vertices),np.float32);me.attributes[f'w{c}'].data.foreach_get('value',a);W.append(a[li])
    I=np.stack(I,1);W=np.stack(W,1);W=np.round(W/W.sum(1,keepdims=True)*255);W[:,0]+=255-W.sum(1);q=np.concatenate([np.round(co*10000),np.round(no*127),np.round(np.clip(uv,0,1)*65535),I,W],1).astype(np.int32);u,ix=np.unique(q,axis=0,return_inverse=True);b_=lambda a:base64.b64encode(a.tobytes()).decode()
    return dict(p=b_(u[:,:3].astype('<i2')),n=b_(u[:,3:6].astype('i1')),u=b_(u[:,6:8].astype('<u2')),si=b_(u[:,8:12].astype('u1')),sw=b_(u[:,12:16].astype('u1')),i=b_(ix.reshape(-1).astype('<u4')))
def ellik(s):
    k=b['el'][s];w=j('el'+s.upper());f=k.mean(0)-w;f/=np.linalg.norm(f);ac=k[0]-k[3];n=np.cross(f,ac)*(1 if s=='l' else -1);n-=f*(n@f);n/=np.linalg.norm(n);return dict(f=f.round(4).tolist(),n=n.round(4).tolist(),boy=round(float(np.linalg.norm(k.mean(0)-w)),4))
D=dict(kemik=[[k,p] for k,p,_ in govde.KEM],J=J.round(5).tolist(),el=dict(L=ellik('l'),R=ellik('r')),m=cikar(al))
az=al.copy();az.data=al.data.copy();S.collection.objects.link(az);bpy.ops.object.select_all(action='DESELECT');az.select_set(True);bpy.context.view_layer.objects.active=az;m=az.modifiers.new('d','DECIMATE');m.ratio=5200/len(az.data.polygons);bpy.ops.object.modifier_apply(modifier='d');m=az.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
nv=len(az.data.vertices);co=np.zeros(nv*3);az.data.vertices.foreach_get('co',co);co=co.reshape(-1,3);nl=len(al.data.vertices);ca=np.zeros(nl*3);al.data.vertices.foreach_get('co',ca);_,yk_=cKDTree(ca.reshape(-1,3)).query(co)
for c in range(4):
    for a_,t in((f'i{c}',np.int32),(f'w{c}',np.float32)):v=np.zeros(nl,t);al.data.attributes[a_].data.foreach_get('value',v);az.data.attributes[a_].data.foreach_set('value',v[yk_])
D['az']=cikar(az);bpy.data.objects.remove(az);json.dump(D,open(CK+'/asker.json','w'));print('JSON',flush=True)
W=int(os.environ.get('W','2048'));S.render.engine='CYCLES';S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('IP','3'));S.cycles.use_denoising=False;S.cycles.samples=int(os.environ.get('ES','5'));P_=[]
for g in range(4):
    q=al.copy();q.data=al.data.copy();S.collection.objects.link(q);q.name=f'p{g}';bm=bmesh.new();bm.from_mesh(q.data);la=bm.faces.layers.int['gr'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[la]!=g],context='FACES');bm.to_mesh(q.data);bm.free();mt=bpy.data.materials.new(f'h{g}');mt.use_nodes=True;q.data.materials.append(mt);P_.append(q)
al.hide_render=True
for tur in('renk0','renk1','orm','nor'):
    im=bpy.data.images.new(tur,W,W,alpha=False);im.colorspace_settings.name='sRGB' if 'renk' in tur else 'Non-Color'
    if 'renk' in tur:renkle(int(tur[-1]))
    for h in YU:
        for m in h.data.materials:mal.sec(m,'bsdf' if tur=='nor' else tur[:4] if 'renk' in tur else 'orm')
    for g in range(4):
        for i,q in enumerate(P_):q.hide_render=i!=g
        t=P_[g].data.materials[0].node_tree;n=t.nodes.get('H') or t.nodes.new('ShaderNodeTexImage');n.name='H';n.image=im;t.nodes.active=n;bpy.ops.object.select_all(action='DESELECT');YU[g].select_set(True);P_[g].select_set(True);bpy.context.view_layer.objects.active=P_[g]
        S.render.bake.use_selected_to_active=True;bpy.ops.object.bake(type='NORMAL' if tur=='nor' else 'EMIT',use_clear=g==0,margin=0,normal_space='TANGENT',use_selected_to_active=True,cage_extrusion=(.014,.008,.005,.004)[g],max_ray_distance=(.04,.024,.014,.012)[g])
    im.filepath_raw=f'{CK}/asker_{tur}.png';im.file_format='PNG';im.save();print('PISTI',tur,flush=True)
