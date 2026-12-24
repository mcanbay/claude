"""Blender sahnesini kurar.  python sahne.py mc.npz VARLIK_KLASORU cikti.blend"""
import bpy,bmesh,numpy as np,sys,math,random,os,json
from mathutils import Vector,Matrix
NPZ,VK,OUT=sys.argv[1:4]; VK=os.path.abspath(VK)
random.seed(7); R=np.random.default_rng(7)
d=np.load(NPZ);T=d['T'].astype(float);mat=d['mat'];part=d['part'];yol=d['yol']
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def kol(ad,ust=None):
    c=bpy.data.collections.new(ad);(ust or sc.collection).children.link(c);return c
BINA=kol('BINA');CEVRE=kol('CEVRE');BITKI=kol('BITKI');ESYA=kol('ESYA');OT=kol('OT');GECE=kol('GECE');PROTO=kol('PROTO')
lin=lambda c:tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)
# ---------------------------------------------------------------- malzemeler
def yeni(ad):
    m=bpy.data.materials.new(ad);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def duz(ad,srgb,rough=.5,metal=0,spec=.5,bump=0,emis=None,guc=0,var=0):
    m,N,L,b=yeni(ad);b.inputs['Base Color'].default_value=(*lin(srgb),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec
    if emis: b.inputs['Emission Color'].default_value=(*lin(emis),1);b.inputs['Emission Strength'].default_value=guc
    if bump or var:
        g=N.new('ShaderNodeNewGeometry')
        if var:
            n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.35;n.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],n.inputs['Vector'])
            r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=1-var;r.inputs[4].default_value=1+var*.4
            L.new(n.outputs[0],r.inputs[0]);x=N.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=lin(srgb);L.new(r.outputs[0],x.inputs['Scale']);L.new(x.outputs[0],b.inputs['Base Color'])
        if bump:
            n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=90;L.new(g.outputs['Position'],n.inputs['Vector'])
            u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.004;L.new(n.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    return m
def doku(ad,tex,hedef,olc,rough=1.,nor=.6,rot=0,var=.0,karisim=1.,spec=.4):
    """tex dokusunu, ortalaması 'hedef' sRGB rengine eşit olacak şekilde ölçekler (orijinal SketchUp tonu korunur)."""
    m,N,L,b=yeni(ad)
    im=lambda s:bpy.data.images.load(f'{VK}/tex/{tex}_{s}.jpg',check_existing=True)
    i=im('diff');px=np.empty(len(i.pixels),'f4');i.pixels.foreach_get(px);px=px.reshape(-1,4)[::97,:3]
    av=np.where(px>.04045,((px+.055)/1.055)**2.4,px/12.92).mean(0)
    uv=N.new('ShaderNodeUVMap');uv.uv_map='UVMap';mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/olc,)*3;mp.inputs['Rotation'].default_value=(0,0,rot);L.new(uv.outputs[0],mp.inputs[0])
    def t(im_,renk):
        n=N.new('ShaderNodeTexImage');n.image=im_;L.new(mp.outputs[0],n.inputs[0])
        if not renk: im_.colorspace_settings.name='Non-Color'
        return n
    c=t(i,1);k=N.new('ShaderNodeVectorMath');k.operation='MULTIPLY';k.inputs[1].default_value=tuple(np.array(lin(hedef))/av);L.new(c.outputs[0],k.inputs[0]);son=k.outputs[0]
    if karisim<1:
        q=N.new('ShaderNodeMix');q.data_type='VECTOR';q.inputs[0].default_value=karisim;q.inputs[4].default_value=lin(hedef);L.new(son,q.inputs[5]);son=q.outputs[1]
    if var:
        g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.06;n.inputs['Detail'].default_value=8;L.new(g.outputs['Position'],n.inputs['Vector'])
        r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=1-var;r.inputs[4].default_value=1+var
        L.new(n.outputs[0],r.inputs[0]);x=N.new('ShaderNodeVectorMath');x.operation='SCALE';L.new(son,x.inputs[0]);L.new(r.outputs[0],x.inputs['Scale']);son=x.outputs[0]
    L.new(son,b.inputs['Base Color'])
    ro=t(im('rough'),0);z=N.new('ShaderNodeMath');z.operation='MULTIPLY';z.inputs[1].default_value=rough;z.use_clamp=True;L.new(ro.outputs[0],z.inputs[0]);L.new(z.outputs[0],b.inputs['Roughness'])
    no=N.new('ShaderNodeNormalMap');no.inputs[0].default_value=nor;L.new(t(im('nor'),0).outputs[0],no.inputs[1]);L.new(no.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=spec
    return m
def cam_(ad,ton,yans=.08):
    m=bpy.data.materials.new(ad);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;N.clear()
    o=N.new('ShaderNodeOutputMaterial');t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*ton,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.0
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;p=N.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=4;L.new(lw.outputs['Facing'],p.inputs[0])
    r=N.new('ShaderNodeMapRange');r.inputs[3].default_value=yans;r.inputs[4].default_value=1;L.new(p.outputs[0],r.inputs[0])
    x=N.new('ShaderNodeMixShader');L.new(r.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);L.new(x.outputs[0],o.inputs[0]);return m
def su():
    m=cam_('su',(.62,.90,.95),.03);N,L=m.node_tree.nodes,m.node_tree.links
    g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=3;n.inputs['Distortion'].default_value=.6;L.new(g.outputs['Position'],n.inputs['Vector'])
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.35;u.inputs['Distance'].default_value=.05;L.new(n.outputs[0],u.inputs['Height'])
    for k in N:
        if k.type in('BSDF_GLOSSY','LAYER_WEIGHT'): L.new(u.outputs[0],k.inputs['Normal'])
    return m
def fayans(ad,renk,derz,boy,rough=.25):
    m,N,L,b=yeni(ad);uv=N.new('ShaderNodeUVMap');uv.uv_map='UVMap';t=N.new('ShaderNodeTexBrick');t.offset=0;t.squash=1
    t.inputs['Scale'].default_value=1;t.inputs['Brick Width'].default_value=boy;t.inputs['Row Height'].default_value=boy;t.inputs['Mortar Size'].default_value=boy*.012 if boy>.2 else boy*.05;t.inputs['Mortar Smooth'].default_value=.1
    t.inputs['Color1'].default_value=(*[x*.94 for x in lin(renk)],1);t.inputs['Color2'].default_value=(*[min(1,x*1.06) for x in lin(renk)],1);t.inputs['Mortar'].default_value=(*lin(derz),1)
    L.new(uv.outputs[0],t.inputs[0]);L.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;return m
M={
 'material_15':doku('ahsap_koyu','japanese_cedar_planks',(.40,.325,.275),1.5,.9,.8),
 'material_15_0':doku('ahsap_tavan','japanese_cedar_planks',(.60,.44,.31),1.5,.8,.5),
 'material_4':duz('siva_boz',(.60,.545,.505),.85,bump=.25,var=.05),'material_22':duz('siva_beyaz',(.875,.865,.855),.7,bump=.15,var=.04),
 'material_16':duz('dograma',(.20,.20,.205),.4,.3),'material_17':cam_('cam',(.80,.86,.86),.10),'material_2':cam_('cam2',(.85,.9,.9),.08),'material_42':cam_('cam_vitrin',(.90,.94,.93),.07),
 'material_18':doku('yol_koyu','brick_pavement_02',(.40,.405,.40),1.6,1,.8),'material_31':doku('meydan','rectangular_paving',(.60,.595,.585),2.4,1,.6,var=.08),
 'Polished_Concrete_New':doku('asfalt','asphalt_04',(.33,.33,.335),3,1.1,.6,var=.14),'material_37':doku('kaldirim','red_brick_pavers',(.545,.475,.46),1.6,1,.8,var=.08),
 'material_38':duz('bordur',(.68,.67,.64),.85,bump=.3,var=.1),'material_39':duz('oluk',(.55,.55,.53),.85,bump=.3,var=.1),
 'Grass_Light_Green':doku('cim','leafy_grass',(.36,.45,.22),1.8,1,1,var=.12,karisim=.6),'material_36':doku('arazi','leafy_grass',(.385,.43,.235),3.2,1,1,var=.30,karisim=.8),
 'Groundcover_Rock_Crushed_2_inch':doku('cakil','gravel_floor_02',(.70,.69,.675),1.2,1,1),'Field_Square_Tile':fayans('seramik',(.70,.675,.63),(.5,.48,.45),.61),
 'Water_Pool_Light':su(),'material_29':fayans('havuz_ici',(.45,.74,.80),(.8,.88,.9),.12),'material_30':duz('havuz_kenar',(.72,.70,.67),.6,bump=.2),
 'material_28':doku('deck','oak_wood_planks',(.60,.50,.405),1.8,1,.6,rot=math.pi/2),'material_25':duz('sove',(.52,.47,.44),.8,bump=.2,var=.06),
 'material_46':duz('bahce_duvar',(.80,.79,.77),.85,bump=.3,var=.08),'material_26':duz('beton',(.55,.55,.55),.85,bump=.3,var=.1),
 'material_40':duz('dukkan_duvar',(.74,.72,.70),.8,bump=.2,var=.03),'material_43':duz('membran',(.80,.80,.795),.75,bump=.2,var=.08),'material_45':fayans('dukkan_zemin',(.70,.70,.69),(.5,.5,.5),.9,.18),
 'material_41':duz('dograma2',(.17,.17,.175),.4,.3),'material_13':duz('kapi_c',(.17,.17,.175),.4,.3),'material_32':duz('kolon',(.62,.575,.56),.7,bump=.2),
 'material_24':duz('led',(.90,.85,.66),.5),'__':duz('mermer1',(.72,.69,.66),.3),'material_1':duz('mermer2',(.78,.77,.75),.3),'material_33':duz('cekirdek',(.36,.355,.35),.5,bump=.1),
 'material_3':duz('asansor',(.7,.7,.7),.3,.9),'material_35':duz('alu',(.42,.42,.42),.4,.6),'material':duz('beyaz',(.90,.90,.89),.7),'material_47':duz('tabela',(.80,.66,.44),.3,.9),'material_44':duz('kapi',(.2,.2,.2),.45,.4),'material_23':duz('fuga',(.6,.58,.53),.6)}
def tarla(m):
    N,L=m.node_tree.nodes,m.node_tree.links;b=N['Principled BSDF'];l=b.inputs['Base Color'].links[0];src=l.from_socket
    g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.35);mp.inputs['Scale'].default_value=(.0055,.011,0);v=N.new('ShaderNodeTexVoronoi');v.distance='CHEBYCHEV';v.inputs['Scale'].default_value=1;v.inputs['Randomness'].default_value=.75
    L.new(g.outputs['Position'],mp.inputs[0]);L.new(mp.outputs[0],v.inputs['Vector']);r=N.new('ShaderNodeValToRGB');sp=N.new('ShaderNodeSeparateColor');L.new(v.outputs['Color'],sp.inputs[0]);L.new(sp.outputs[0],r.inputs[0])
    e=r.color_ramp.elements;e[0].color=(.78,.92,.70,1);e[1].color=(1.25,1.08,.85,1);e.new(.35).color=(1,1,1,1);e.new(.7).color=(.88,1.05,.72,1);r.color_ramp.interpolation='CONSTANT'
    k=N.new('ShaderNodeVectorMath');k.operation='MULTIPLY';L.new(src,k.inputs[0]);L.new(r.outputs[0],k.inputs[1]);L.new(k.outputs[0],b.inputs['Base Color'])
tarla(M['material_36'])
def nesne(ad,tri,m,c,yumusat=30,kaynak=True):
    bm=bmesh.new();uvl=bm.loops.layers.uv.new('UVMap')
    v=np.round(tri.reshape(-1,3),4);u,inv=np.unique(v,axis=0,return_inverse=True);inv=inv.reshape(-1,3);vs=[bm.verts.new(p) for p in u]
    for f in inv:
        if len(set(f.tolist()))<3:continue
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
    bm.normal_update()
    for f in bm.faces:
        n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            p=l.vert.co;l[uvl].uv=(p.y,p.z) if a==0 else (p.x,p.z) if a==1 else (p.x,p.y)
        f.smooth=True
    for e in bm.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(4)<math.radians(yumusat)
    me=bpy.data.meshes.new(ad);bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new(ad,me);c.objects.link(o);return o
for k in np.unique(part[mat=='material_15']):   # çit çubukları: ince parçalarda doku gürültü yapar, düz renk
    q=(part==k)&(mat=='material_15');v=T[q].reshape(-1,3);e=v.max(0)-v.min(0)
    if e[0]<.09 and e[1]<.09: mat[q]='cubuk_________'[:mat.dtype.itemsize//4]
CB='cubuk_________'[:mat.dtype.itemsize//4];M[CB]=duz('cubuk',(.36,.285,.235),.6)
OB={}
for k in np.unique(mat):
    s=mat==k; OB[k]=nesne(k,T[s],M[k],CEVRE if k in('material_36','material_37','material_38','material_39','Polished_Concrete_New') else BINA)
# ---------------------------------------------------------------- uzak arazi + yolların devamı
def yuk(x,y):
    r=np.hypot(x-62,y-185);k=np.clip((r-330)/1300,0,1)**1.4
    h=(np.sin(x*.0031+1)*np.cos(y*.0027-.5)+.6*np.sin(x*.0071+y*.0053)+.3*np.sin(x*.017-y*.013+2))*.5+.85
    return k*h*85
def serit(ad,X,Y,m,z=0,delik=None):
    X,Y=np.array(X,float),np.array(Y,float);tr=[]
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            if delik and X[i]>=delik[0]-.1 and X[i+1]<=delik[1]+.1 and Y[j]>=delik[2]-.1 and Y[j+1]<=delik[3]+.1:continue
            p=[(x,y,float(yuk(x,y))+z) for x,y in((X[i],Y[j]),(X[i+1],Y[j]),(X[i+1],Y[j+1]),(X[i],Y[j+1]))];tr+=[p[0],p[1],p[2],p[0],p[2],p[3]]
    return nesne(ad,np.array(tr).reshape(-1,3,3),m,CEVRE,80)
b0,b1=T[mat=='material_36'].reshape(-1,3).min(0),T[mat=='material_36'].reshape(-1,3).max(0)
eks=lambda a,b:np.r_[np.linspace(-2400,a,46)[:-1],np.linspace(a,b,6),np.linspace(b,2500,46)[1:]]
serit('uzak',eks(b0[0],b1[0]),eks(b0[1],b1[1]),M['material_36'],0,(b0[0],b1[0],b0[1],b1[1]))
D=np.linspace
serit('y_bati',D(-1200,-120,40),[152.2,163],M['Polished_Concrete_New'],.03);[serit('k_bati',D(-1200,-120,40),y,M['material_37'],.04) for y in([150.1,152.1],[163.1,166.2])]
for a,b,y in((20.6,29.7,D(-900,30,40)),(148.7,160.4,D(-900,30,40)),(163.4,175.1,D(-900,30,40)),(148.7,160.4,D(342,1300,40)),(163.4,175.1,D(342,1300,40))): serit('y',[a,b],y,M['Polished_Concrete_New'],.03)
for a,b,y in((18.5,20.5,D(-900,30,40)),(29.8,31.8,D(-900,30,40)),(146.6,148.7,D(-900,30,40)),(175.1,177.2,D(-900,30,40)),(146.6,148.7,D(342,1300,40)),(175.1,177.2,D(342,1300,40))): serit('k',[a,b],y,M['material_37'],.04)
bz=duz('yol_cizgi',(.86,.86,.84),.6,var=.15);q=[]
def dik(x0,y0,x1,y1,z=.012): q.extend([[(x0,y0,z),(x1,y0,z),(x1,y1,z)],[(x0,y0,z),(x1,y1,z),(x0,y1,z)]])
for x in np.arange(-118,108,9): dik(x,157.5,x+4,157.65)
for y in np.r_[np.arange(35,125,9),np.arange(195,338,9)]: dik(154.45,y,154.6,y+4);dik(169.2,y,169.35,y+4)
for y in np.arange(35,140,9): dik(25.05,y,25.2,y+4)
nesne('cizgi',np.array(q),bz,CEVRE)
# ---------------------------------------------------------------- bitkiler
def getir(ad,adlar):
    with bpy.data.libraries.load(f'{VK}/mod/{ad}/{ad}.blend',link=False) as (a,b): b.objects=[n for n in adlar if n in a.objects]
    o=[x for x in b.objects if x]
    for x in o:
        PROTO.objects.link(x)
        for m in x.modifiers[:]:
            if m.type in('SUBSURF','WEIGHTED_NORMAL','DATA_TRANSFER'): x.modifiers.remove(m)
        x.location=(0,0,0)
    return o
def dagit(ad,proto,P,S,RZ,c=BITKI,egik=0):
    """noktalara örnekleme (geometry nodes)"""
    if len(P)==0:return
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(p) for p in P],[],[])
    a=me.attributes.new('sc','FLOAT','POINT');a.data.foreach_set('value',np.asarray(S,'f4'))
    e=np.c_[R.uniform(-egik,egik,len(P)),R.uniform(-egik,egik,len(P)),RZ].astype('f4');a=me.attributes.new('ro','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',e.ravel())
    o=bpy.data.objects.new(ad,me);c.objects.link(o);g=bpy.data.node_groups.new(ad,'GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N,L=g.nodes,g.links;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');p=N.new('GeometryNodeInstanceOnPoints');ob=N.new('GeometryNodeObjectInfo');ob.inputs[0].default_value=proto;ob.inputs['As Instance'].default_value=True
    s=N.new('GeometryNodeInputNamedAttribute');s.data_type='FLOAT';s.inputs[0].default_value='sc';r=N.new('GeometryNodeInputNamedAttribute');r.data_type='FLOAT_VECTOR';r.inputs[0].default_value='ro'
    L.new(i.outputs[0],p.inputs['Points']);L.new(ob.outputs['Geometry'],p.inputs['Instance']);L.new(r.outputs[0],p.inputs['Rotation']);L.new(s.outputs[0],p.inputs['Scale']);L.new(p.outputs[0],u.inputs[0])
    o.modifiers.new('gn','NODES').node_group=g;return o
def ornekle(tri,n):
    A=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);i=R.choice(len(tri),n,p=A/A.sum());a,b=R.random((2,n));k=a+b>1;a[k],b[k]=1-a[k],1-b[k]
    t=tri[i];return t[:,0]+a[:,None]*(t[:,1]-t[:,0])+b[:,None]*(t[:,2]-t[:,0])
def icinde(P,tri):
    P=np.atleast_2d(P)[:,:2];r=np.zeros(len(P),bool)
    for t in tri[:,:,:2]:
        s=[(t[(k+1)%3][0]-t[k][0])*(P[:,1]-t[k][1])-(t[(k+1)%3][1]-t[k][1])*(P[:,0]-t[k][0]) for k in range(3)];r|=(np.min(s,0)>=-1e-6)|(np.max(s,0)<=1e-6)
    return r
CIM=T[mat=='Grass_Light_Green'];ARZ=T[mat=='material_36']
def guvenli(p,pay,tri=CIM): return icinde(np.array([[p[0]+dx,p[1]+dy] for dx in(-pay,0,pay) for dy in(-pay,0,pay)]),tri).all()
gr=getir('grass_medium_01',['grass_medium_01_small_a_LOD1','grass_medium_01_small_b_LOD1','grass_medium_01_mid_c_LOD2','grass_medium_01_mid_b_LOD2','grass_medium_01_tall_b_LOD2'])
gB=[o for o in gr if 'tall' not in o.name];gT=[o for o in gr if 'tall' in o.name or 'mid' in o.name]
for o in gB: P=ornekle(CIM,9000);dagit('cim_'+o.name[-12:],o,P,R.uniform(.45,.7,len(P)),R.uniform(0,6.3,len(P)),egik=.1)
P=ornekle(ARZ,900000);r=np.hypot((P[:,0]-65)/1.3,P[:,1]-172);P=P[r<60+R.exponential(22,len(P))];P=np.array_split(P[R.permutation(len(P))][:60000],len(gT))
for o,p in zip(gT,P): dagit('ot_'+o.name[-12:],o,p,R.uniform(.8,1.9,len(p)),R.uniform(0,6.3,len(p)),OT,egik=.2)
jac,=getir('jacaranda_tree',['jacaranda_tree_LOD1']);kuc,=getir('tree_small_02',['tree_small_02_LOD1']);zey,=getir('island_tree_02',['island_tree_02_LOD1'])
sea=getir('searsia_lucida',['searsia_lucida_a_LOD1','searsia_lucida_b_LOD1','searsia_lucida_c_LOD1']);did=getir('didelta_spinosa',['didelta_spinosa_medium_LOD1','didelta_spinosa_small_LOD1']);per=getir('periwinkle_plant',[f'periwinkle_plant_0{i}_LOD1' for i in(1,2,3,4)])
def renklendir(objs,car,sart=lambda n:True):
    """kütüphane bitkilerinin rengini çarpanla kaydırır"""
    for m in {m for o in objs for m in o.data.materials if m and sart(m.name.lower())}:
        N,L=m.node_tree.nodes,m.node_tree.links
        for l in [l for l in L if (l.to_socket.name=='Base Color') or (l.to_node.type=='GROUP' and l.to_socket.name in('Diffuse','Diffuse Dead','Translucency'))]:
            k=N.new('ShaderNodeVectorMath');k.operation='MULTIPLY';k.inputs[1].default_value=car;a,b=l.from_socket,l.to_socket;L.new(a,k.inputs[0]);L.new(k.outputs[0],b)
yap=lambda n:not any(q in n for q in('trunk','bark','branch','wood'))
renklendir(gr,(2.0,2.3,1.5));renklendir([jac],(.95,1.35,.8),yap);renklendir([kuc],(1.1,1.35,1.0),yap);renklendir([zey],(1.05,1.25,1.1),yap)
print('agac malz',[m.name for o in(jac,kuc,zey) for m in o.data.materials])
def ek(ad,o,L): 
    L=[l for l in L];dagit(ad,o,[(x,y,z) for x,y,z,s in L],[l[3] for l in L],R.uniform(0,6.3,len(L)))
# parsel içi: ön bahçe ağaçları (cepheyi kapatmayacak yerlerde)
on=[p for p in((22.5,171),(30.5,170.6),(38.5,171.3),(46,170.4),(53.5,171.2),(59.2,171.4),(74.6,170.2),(40.2,181),(41.2,186.5),(39.6,176.5),(74.6,186),(74.4,178.5),(15.6,189),(16,182)) if guvenli(p,.35)]
ek('ag_kucuk',kuc,[(x,y,0,random.uniform(1.0,1.35)) for x,y in on[::2]]);ek('ag_zeytin',zey,[(x,y,0,random.uniform(.95,1.2)) for x,y in on[1::2]])
# çit bitkisi: kuzey duvarı ve ön çit boyunca
ku=[(x+random.uniform(-.2,.2),194.55,0,random.uniform(.75,1.15)) for x in np.arange(15,142,1.25)];ku=[k for k in ku if guvenli(k,.12)]
for i,o in enumerate(sea): ek(f'cit{i}',o,ku[i::3])
of=[(x,y0,0,random.uniform(.55,.85)) for y0 in(166.1,) for x in np.arange(19.5,75.5,.95)];of=[k for k in of if guvenli(k,.15)]
for i,o in enumerate(did): ek(f'onc{i}',o,of[i::2])
ci=[]
for x in np.arange(20,75,.42):
    for y in(167.1,167.45): ci.append((x+random.uniform(-.12,.12),y+random.uniform(-.1,.1),0,random.uniform(.9,1.5)))
ci=[k for k in ci if guvenli(k,.05)]
for i,o in enumerate(per): ek(f'cicek{i}',o,ci[i::4])
# sokak ağaçları + arazi + uzak
sok=[(x,147.4+random.uniform(-.4,.4),0,random.uniform(.36,.46)) for x in np.arange(-100,16,14)]+[(x,147.2,0,random.uniform(.36,.46)) for x in np.arange(38,104,13)]+[(x,168.8,0,random.uniform(.34,.42)) for x in np.arange(-105,6,14)]
sok+=[(161.95,y,0,random.uniform(.24,.30)) for y in np.r_[np.arange(45,145,16),np.arange(186,335,16)]]+[(180.5,y,0,random.uniform(.36,.46)) for y in np.arange(40,338,17)]+[(143.6,y,0,random.uniform(.33,.4)) for y in np.arange(212,335,17)]
ek('sokak',jac,sok[::3]);ek('sokak2',kuc,[(x,y,z,q*4.1) for i,(x,y,z,q) in enumerate(sok) if i%3])
def rast(n,rmin,rmax,smin,smax,kume=0):
    L=[]
    while len(L)<n:
        r=math.sqrt(random.uniform(rmin**2,rmax**2));a=random.uniform(0,2*math.pi);x,y=62+r*math.cos(a),185+r*math.sin(a)
        for _ in range(random.randint(1,kume or 1)):
            px,py=x+random.gauss(0,13)*(kume>0),y+random.gauss(0,13)*(kume>0)
            yolda=(148<py<170 and px<150) or 144<px<180 or (15<px<35 and py<155) or (8<px<150 and 118<py<208)
            if yolda or (py<160 and py>60 and 20<px<150 and random.random()<.6):continue
            L.append((px,py,float(yuk(px,py))-.1,random.uniform(smin,smax)))
    return L[:n]
ek('orman_yakin',jac,rast(45,60,330,.36,.55,4));ek('orman_yakin2',kuc,rast(260,60,360,1.2,2.4,9));ek('orman_uzak',jac,rast(1500,330,1500,.5,.85,14));ek('orman_uzak2',kuc,rast(1500,330,1200,1.6,2.8,14))
cal=rast(700,45,260,.8,1.7,6)
for i,o in enumerate(sea): ek(f'cali{i}',o,cal[i::3])
# ---------------------------------------------------------------- eşya
def kutu(o,p,b,m,bev=.02,c=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=b,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,profile=.6,affect='EDGES')
    me=bpy.data.meshes.new(o);bm.to_mesh(me);bm.free();[setattr(f,'use_smooth',True) for f in me.polygons];me.materials.append(m);x=bpy.data.objects.new(o,me);x.location=p;(c or PROTO).objects.link(x);return x
def birles(ad,L,c=PROTO):
    dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new();ms=[]
    for o in L:
        n=len(bm.faces);me=o.data.copy();me.transform(o.matrix_basis);bm.from_mesh(me);bm.faces.ensure_lookup_table()
        if o.data.materials[0] not in ms:ms.append(o.data.materials[0])
        for f in bm.faces[n:]:f.material_index=ms.index(o.data.materials[0])
        bpy.data.objects.remove(o)
    me=bpy.data.meshes.new(ad);bm.to_mesh(me);bm.free();[me.materials.append(m) for m in ms];o=bpy.data.objects.new(ad,me);c.objects.link(o);return o
def silindir(p,r,h,m,seg=24,r2=None,rot=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=len(f.vertices)==4 or seg>len(f.vertices)
    me.materials.append(m);o=bpy.data.objects.new('s',me);o.location=p
    if rot:o.rotation_euler=rot
    PROTO.objects.link(o);return o
kum=duz('minder',(.90,.88,.84),.9,bump=.3);tik=M['material_28'];met=duz('metal_koyu',(.12,.12,.125),.35,.7);sem=duz('semsiye',(.93,.91,.87),.85,bump=.2)
a=[kutu('a',(0,0,.28),(.68,1.9,.05),tik,.01)]+[kutu('b',(sx*.28,sy*.8,.13),(.05,.05,.26),tik,.005) for sx in(-1,1) for sy in(-1,1)]+[kutu('m',(0,-.32,.355),(.62,1.2,.10),kum,.035)]
sr=kutu('s',(0,.55,.52),(.62,.78,.10),kum,.035);sr.rotation_euler=(.55,0,0);SEZ=birles('sezlong',a+[sr])
SEM=birles('semsiye',[silindir((0,0,1.25),.025,2.5,met),silindir((0,0,.05),.28,.1,met,32),silindir((0,0,2.52),1.45,.5,sem,8,.03)])
def yer(p,ad,x,y,z=0,rz=0,s=1,c=ESYA):
    o=bpy.data.objects.new(ad,p.data);o.location=(x,y,z);o.rotation_euler=(0,0,rz);o.scale=(s,)*3;c.objects.link(o);return o
hav=T[mat=='Water_Pool_Light'].reshape(-1,3);hx0,hy0=hav.min(0)[:2];hx1,hy1=hav.max(0)[:2]
for i,y in enumerate(np.arange(178,188.5,1.55)):
    yer(SEZ,'sez',71.75,y,.05,-math.pi/2+random.uniform(-.05,.05))
    if i%2==0: yer(SEM,'sem',72.45,y+.78,.05,random.uniform(0,1))
tb=getir('outdoor_table_chair_set_01',['outdoor_table_chair_set_01_table','outdoor_table_chair_set_01_chair_01','outdoor_table_chair_set_01_chair_02'])
for x,y,r in((79,173.6,.2),(82.6,173.4,1.4),(86.2,173.7,.7),(89.5,173.4,2.1),(94.3,173.6,.1),(98.6,173.5,.9)):
    for t in tb:yer(t,'masa',x,y,0,r)
    if x in(79,86.2,94.3): yer(SEM,'sem',x+.9,y+.3,0,r)
# prosedürel araç
def arac(ad,renk):
    boya=duz('boya_'+ad,renk,.28,.55);boya.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1;boya.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.03
    cm=duz('arac_cam',(.03,.035,.04),.03,0,.8);las=duz('lastik',(.045,.045,.045),.8);jan=duz('jant',(.62,.62,.63),.3,.9);far=duz('far',(.9,.92,.95),.1,.2);stp=duz('stop',(.45,.02,.02),.2)
    X=np.linspace(-2.15,2.15,87);ip=lambda k:np.interp(X,*zip(*k))
    alt=ip([(-2.15,.42),(-1.9,.27),(1.85,.25),(2.15,.38)]);bel=ip([(-2.15,.78),(-2.05,.93),(-1.2,.97),(.75,.90),(1.7,.76),(2.05,.64),(2.15,.52)])
    cat=ip([(-2.15,.80),(-2.05,.99),(-1.95,1.05),(-1.25,1.36),(-.6,1.455),(.05,1.44),(.45,1.33),(1.05,.985),(1.75,.84),(2.05,.70),(2.15,.54)]);gen=ip([(-2.15,.66),(-2.0,.80),(-1.5,.885),(1.2,.885),(1.8,.83),(2.05,.70),(2.15,.52)])
    k=np.ones(5)/5;f=lambda a:np.convolve(np.pad(a,2,mode='edge'),k,'valid');bel,cat,gen=f(bel),f(cat),f(gen);cat=np.maximum(cat,bel+.02)
    bm=bmesh.new();rows=[];J=16
    for i,x in enumerate(X):
        r=[];h=cat[i]-bel[i];ic=.72 if h>.12 else .93
        prof=[(.86,alt[i]),(.97,alt[i]+.06),(1.0,alt[i]*.55+bel[i]*.45),(.985,alt[i]*.2+bel[i]*.8),(.955,bel[i]),(.945*.5+ic*.5+.03,bel[i]+h*.5),(ic+.02,bel[i]+h*.87),(ic-.10,bel[i]+h*.97),(ic*.45,cat[i]),(0,cat[i]+.005)]
        for s,z in prof:r.append((x,-s*gen[i],z))
        r+= [(x,-y,z) for x,y,z in r[-2::-1]];rows.append([bm.verts.new(p) for p in r])
    for i in range(len(rows)-1):
        for j in range(len(rows[0])-1):
            q=bm.faces.new([rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]]);x=(X[i]+X[i+1])/2;jj=min(j,len(rows[0])-2-j);h=cat[i]-bel[i];q.smooth=True
            yan=jj in(4,5) and h>.17 and not(-.32<x<-.22) and -1.5<x<.62;on_=jj in(5,6,7,8) and (.47<x<1.02 or -1.93<x<-1.28)
            q.material_index=1 if(yan or on_) else 4 if(x>1.93 and jj==3) else 5 if(x<-2.0 and jj==3) else 0
    for r in(rows[0],rows[-1]):bm.faces.new(r)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(ad)
    for tx in(-1.33,1.33):
        for s in(-1,1):
            for rr,hh,mi,yo in((.40,.05,2,.835),(.325,.22,2,.80),(.215,.23,3,.81)):
                g=bmesh.ops.create_cone(bm,cap_ends=True,segments=36,radius1=rr,radius2=rr,depth=hh,matrix=Matrix.Translation((tx,s*yo,.33))@Matrix.Rotation(math.pi/2,4,'X'))
                for q in {f for v in g['verts'] for f in v.link_faces}:q.material_index=mi
    bm.to_mesh(me);bm.free();[me.materials.append(m) for m in(boya,cm,las,jan,far,stp)];o=bpy.data.objects.new(ad,me);PROTO.objects.link(o);return o
AR=[arac('beyaz',(.88,.88,.88)),arac('gri',(.30,.32,.34)),arac('lacivert',(.06,.11,.22)),arac('bordo',(.33,.05,.06))]
for i,x in enumerate((104.5,107.3,112.9,115.7)): yer(AR[(i*3)%4],'arac',x,168.4,0,math.pi/2+random.choice((0,math.pi))+random.uniform(-.03,.03))
for i,(x,y,r) in enumerate(((3,154.9,math.pi),(-46,160.4,0),(52,160.3,0),(97,154.8,math.pi),(171.8,130,math.pi/2),(152,232,-math.pi/2))): yer(AR[(i+1)%4],'arac',x,y,0,r)
cz=[]
q=[]
for x in np.arange(103.1,123.5,2.8): dik(x-.05,166,x+.05,171)
nesne('park_cizgi',np.array(q),bz,CEVRE)
# ---------------------------------------------------------------- perdeler + gece ışıkları
per_m=duz('perde',(.93,.92,.90),.9);b=per_m.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=0
n=per_m.node_tree.nodes;L=per_m.node_tree.links;tl=n.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(.9,.88,.84,1);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.45;L.new(b.outputs[0],mx.inputs[1]);L.new(tl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],n['Material Output'].inputs[0])
pan=[]
s=mat=='material_17'
for k in np.unique(part[s]):
    v=T[s&(part==k)].reshape(-1,3);a,b=v.min(0),v.max(0);e=b-a;ax=int(np.argmin(e[:2]))
    if e[ax]>.05 or e[2]<1 or a[2]<.2 or a[1]<172:continue
    pan.append((ax,a,b))
MERK=[(27.6,184.0),(52.3,184.0),(87.25,184.0)];isik=set();pt=[]
for ax,a,b in pan:
    c=(a+b)/2;m0=min(MERK,key=lambda m:abs(m[0]-c[0]))
    if abs(c[0]-m0[0])<1.35 and ax==1:continue   # merdiven kovası
    ic=np.sign(m0[ax]-c[ax]);bo=b[1-ax]-a[1-ax]
    if random.random()<.72:
        w=bo*random.choice((.22,.3,.45,.6));bas=random.random()<.5;u0=a[1-ax] if bas else b[1-ax]-w;n_=max(8,int(w/.03));u=np.linspace(u0,u0+w,n_);dd=.16+.03*np.sin(u*42+random.random()*6)
        for i in range(n_-1):
            p=[]
            for uu,q_ in((u[i],dd[i]),(u[i+1],dd[i+1])):
                x=[0,0];x[ax]=c[ax]+ic*q_;x[1-ax]=uu;p.append(x)
            z0,z1=a[2]-.05,b[2]+.06;A,B=p;pt+=[[(*A,z0),(*B,z0),(*B,z1)],[(*A,z0),(*B,z1),(*A,z1)]]
    x=[0,0];x[ax]=c[ax]+ic*1.7;x[1-ax]=c[1-ax];isik.add((round(x[0]/1.7),round(x[1]/1.7),round((b[2]+.1)/3,1),x[0],x[1],b[2]+.05))
nesne('perde',np.array(pt),per_m,ESYA,80)
def lamba(ad,tip,p,w,renk=(1,.72,.42),boy=.5,rot=(0,0,0),c=GECE,**kw):
    l=bpy.data.lights.new(ad,tip);l.energy=w;l.color=renk
    if tip=='AREA':l.shape='RECTANGLE';l.size=boy;l.size_y=kw.get('b2',boy)
    if tip=='SPOT':l.spot_size=kw.get('ac',1.4);l.spot_blend=.8
    if tip!='AREA':l.shadow_soft_size=.08
    o=bpy.data.objects.new(ad,l);o.location=p;o.rotation_euler=rot;o.visible_camera=False;c.objects.link(o);return o
gor=set()
for g in sorted(isik):
    if g[:3] in gor:continue
    gor.add(g[:3])
    if random.random()<.66: lamba('oda','AREA',g[3:],random.uniform(45,95),random.choice(((1,.70,.40),(1,.76,.50),(1,.85,.66))),.7)
for (mx_,my),zs in zip(MERK,([.3+3*i for i in range(6)],[.3+3*i for i in range(6)],[5.1+3*i for i in range(5)])):
    for z in zs: lamba('kova','AREA',(mx_,186.9,z+2.45),40,(1,.86,.68),.6);lamba('kova2','AREA',(mx_,181.4,z+2.3),25,(1,.86,.68),.5)
for x in np.arange(79.5,127,3.4):
    for y in(178.5,183,187.5):
        if x<104+0 or (y-175.6)>((x-104)/24.5)**2*15+1: lamba('dukkan','AREA',(x,y,4.35),85,(1,.88,.72),1.0)
for x in(65.6,69.2):
    for y in np.arange(178,188.5,2.5): lamba('havuz','POINT',(x,y,-1.2),16,(.45,.85,1))
direk=silindir((0,0,.4),.05,.8,met);lsm=duz('bollard',(1,.9,.75),.4);bas=silindir((0,0,.83),.052,.07,lsm);BOL=birles('bollard',[direk,bas])
bo=[p for p in[(x,y) for x in np.arange(20,76,5.2) for y in(168.4,172.9,175.6)] if guvenli(p,.1)]+[(64.0,y) for y in np.arange(176,191,4)]
for x,y in bo:
    yer(BOL,'bol',x,y);lamba('bol','POINT',(x,y,.98),7)
for x in(31.5,39.5,60.4,66.4): lamba('agac','SPOT',(x,169.6,.15),45,(1,.75,.48),rot=(math.pi-.15,0,0),ac=1.2)
dr=silindir((0,0,3.6),.07,7.2,met,16,.045);kol_=kutu('k',(0,.75,7.15),(.07,1.6,.06),met,.01);kaf=kutu('k2',(0,1.55,7.11),(.24,.62,.07),met,.02);DIR=birles('direk',[dr,kol_,kaf])
for x in np.arange(-95,140,26):
    if 118<x:continue
    yer(DIR,'direk',x,150.9,0,0);lamba('sokak','SPOT',(x,152.45,7.0),700,(1,.80,.56),ac=2.3)
for i in(0,1): lamba('tabela','SPOT',(65.0+i*1.6,164.4,.1),18,(1,.8,.55),rot=(math.radians(150),0,0),ac=1.6)
# ---------------------------------------------------------------- örnek salon (C blok 3+1, kat z=14.1)
IC=kol('IC');Z=14.1;bw=duz('ic_beyaz',(.93,.92,.90),.8);o=OB['material_4'];o.data.materials.append(bw)
for f in o.data.polygons:
    q=f.center
    if 77.24<q.x<86.2 and 178.99<q.y<188.2 and Z-.05<q.z<Z+3: f.material_index=1
lam=doku('laminat','laminate_floor_02',(.66,.56,.45),2.2,.9,.5)
nesne('ic_zemin',np.array([[(77.3,179.05,Z+.006),(85.8,179.05,Z+.006),(85.8,183.6,Z+.006)],[(77.3,179.05,Z+.006),(85.8,183.6,Z+.006),(77.3,183.6,Z+.006)]]),lam,IC)
km=duz('koltuk',(.74,.71,.66),.95,bump=.4);ky=duz('yastik',(.36,.42,.38),.95,bump=.4);hl=duz('hali',(.83,.80,.74),1,bump=.8);cv=doku('ceviz','fine_grained_wood',(.42,.31,.23),1.2,.8,.4)
def ykutu(p,b,m,bev=.02):return kutu('ic',(p[0],p[1],Z+p[2]),b,m,bev,IC)
# L koltuk kuzey duvarına yaslı
ykutu((79.6,183.05,.22),(2.7,.95,.26),km,.05);ykutu((79.6,183.42,.52),(2.7,.24,.62),km,.08)
for x in(78.8,79.65,80.5):ykutu((x,182.98,.42),(.83,.80,.18),km,.06)
for x in(78.32,80.88):ykutu((x,183.05,.36),(.2,.95,.5),km,.06)
for x,m in((78.75,ky),(79.15,sem),(80.45,ky)):
    q=ykutu((x,183.2,.66),(.46,.15,.44),m,.06);q.rotation_euler=(-.3,0,random.uniform(-.15,.15))
ykutu((79.7,181.45,.02),(3.0,2.1,.025),hl,.01)
def modul(ad,L,x,y,rz):
    for t in getir(ad,L):yer(t,'ic',x,y,Z+.03,rz,1,IC)
modul('modern_coffee_table_01',['modern_coffee_table_01'],79.7,181.75,0);modul('modern_arm_chair_01',['modern_arm_chair_01'],78.35,180.35,math.radians(140))
modul('potted_plant_01',['potted_plant_01_leaves','potted_plant_01_pebbles','potted_plant_01_pot','potted_plant_01_stem'],77.75,183.1,0)
ykutu((82.0,179.6,.25),(.0+1.3,.38,.42),cv,.01)
lm,=getir('modern_ceiling_lamp_01',['modern_ceiling_lamp_01']);yer(lm,'ic',79.8,181.4,Z+1.75,0,1,IC)
lamba('ic_dolgu','AREA',(84.3,182.8,Z+2.5),40,(1,.86,.7),1.2,c=IC)
PROTO.hide_render=True;PROTO.hide_viewport=False
for o in PROTO.objects:o.hide_render=False
lc=bpy.context.view_layer.layer_collection.children['PROTO'];lc.exclude=False
# ---------------------------------------------------------------- render ayarları
c=bpy.data.cameras.new('kam');k=bpy.data.objects.new('kam',c);sc.collection.objects.link(k);sc.camera=k;c.clip_end=6000;c.clip_start=.1;c.sensor_width=36
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True
sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.max_bounces=8;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transparent_max_bounces=24;cy.transmission_bounces=4;cy.sample_clamp_indirect=6;cy.caustics_reflective=False;cy.caustics_refractive=False
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.file.pack_all() if 0 else None
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT));print('TAMAM nesne',len(bpy.data.objects),'isik',len(GECE.objects),'perde',len(pt),'pencere',len(pan))
