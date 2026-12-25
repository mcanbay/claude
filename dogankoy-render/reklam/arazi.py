"""Açılış sahnesi: Bursa ovası ve Uludağ (gerçek yükseklik verisi, Sentinel-2 görüntüsü, açık harita binaları/yolları).
python arazi.py VERI CIKTI GENISLIK ORNEK kareler(0,24,..|a-b|yol)
VERI: yuk.npy (30 m ızgara), tci.npy (10 m renk), sehir.npy, yollar.pkl   Merkez: Doğanköy Mahallesi"""
import bpy,sys,os,math,time,json,numpy as np
from mathutils import Vector,Matrix
from scipy.ndimage import gaussian_filter
V,OUT,W,SPP,KR=sys.argv[1:6];W=int(W);E0,N1=648000,4470000;ex,ny=662746,4458350;K=.001;DZ=1.7;N=168  # 1 birim=1 km, düşey abartı
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
H=np.load(V+'/yuk.npy');tci=np.load(V+'/tci.npy')
# --- kamera yolu: önce ufka bakar, sonra ovaya iner ve mahallenin tepesinde biter
P=[(-6.4,5.2,1.75),(-6.2,5.0,1.75),(-4.4,3.6,1.9),(-1.9,1.3,2.35),(-.35,-.35,2.55),(0,-.05,2.2)]
T=[(6,-5.2,1.35),(6,-5.2,1.35),(4.5,-4.0,.9),(1.1,-1.3,.25),(.12,-.05,.14),(0,0,.14)]
def cr(P,t):
    n=len(P)-1;x=min(max(t,0)*n,n-1e-6);i=int(x);u=x-i;g=lambda j:P[max(0,min(n,j))];a,b,c,d=map(Vector,(g(i-1),g(i),g(i+1),g(i+2)))
    return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
sm=lambda t:t*t*(3-2*t)
# --- parsel: uçuş, maketin ilk karesiyle birebir aynı bakışta biter (resmi sınıra oturan konum ve dönüş)
PJ=json.load(open(V+'/parsel.json'));r_=math.radians(PJ['p'][2]);ZP=float(gaussian_filter(H,1.0)[int((N1-ny-PJ['p'][1])/30),int((PJ['p'][0]+ex-E0)/30)])
md=lambda x,y:((PJ['p'][0]+(x-78)*math.cos(r_)-(y-180)*math.sin(r_))*K,(PJ['p'][1]+(x-78)*math.sin(r_)+(y-180)*math.cos(r_))*K)
CP=Vector((*md(76,179.5),ZP*K*DZ));QS=Matrix(((math.cos(r_),-math.sin(r_),0),(math.sin(r_),math.cos(r_),0),(0,0,1))).to_quaternion()
c=bpy.data.cameras.new('k');k=bpy.data.objects.new('k',c);sc.collection.objects.link(k);sc.camera=k;c.clip_start=.005;c.clip_end=200;c.lens=30
def kam(f):
    t=sm(min(1,f/(N-1)));p,h=cr(P,t),cr(T,t);d=(h-p).normalized();k.location=p
    a=math.radians(130*(1-sm(min(1,max(0,(t-.45)/.55)))));y=Vector((math.sin(a),math.cos(a),0))+Vector((0,0,1));y=(y-d*y.dot(d)).normalized();x=d.cross(y)   # dalarken kuzey yukarı gelecek şekilde döner
    k.rotation_mode='QUATERNION';k.rotation_quaternion=Matrix((x,y,-d)).transposed().to_quaternion()
    b=sm(min(1,max(0,(f-86)/66)))
    if b>0:
        v=k.location-CP;hs=(126-.25*(f-154))*30/32*K;z_=math.exp((1-b)*math.log(v.z)+b*math.log(hs));q=z_/v.z;k.location=CP+Vector((v.x*q*(1-b),v.y*q*(1-b),z_));k.rotation_quaternion=k.rotation_quaternion.slerp(QS,b)
    return t
if KR=='yol':print('ZP',ZP);json.dump(ZP,open(V+'/parsel_z.json','w'))
if KR=='yol':   # 2B çizim için kamera matrisleri
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;L=[]
    for f in range(N):
        kam(f);bpy.context.view_layer.update();M=k.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080)@k.matrix_world.inverted();L.append([list(r) for r in M])
    json.dump(L,open(OUT,'w'));sys.exit()
# --- arazi
def izgara(x0,x1,y0,y1,s):   # km; s: örnek adımı (30 m katı)
    i0,i1=int((N1-ny-y1*1000)/30),int((N1-ny-y0*1000)/30);j0,j1=int((x0*1000+ex-E0)/30),int((x1*1000+ex-E0)/30);I,J=np.arange(max(0,i0),min(H.shape[0],i1+s),s),np.arange(max(0,j0),min(H.shape[1],j1+s),s);I=I[I<H.shape[0]];J=J[J<H.shape[1]]
    return I,J
J_,I_=np.meshgrid(np.arange(0,H.shape[1],2),np.arange(0,H.shape[0],2));h=gaussian_filter(H,1.0)[::2,::2]
xy=np.stack([(E0-ex+J_*30.)*K,(N1-ny-I_*30.)*K,h*K*DZ],-1).reshape(-1,3).astype('f4');n,m=I_.shape
q=np.arange(n*m).reshape(n,m);F=np.stack([q[1:,:-1],q[1:,1:],q[:-1,1:],q[:-1,:-1]],-1).reshape(-1,4)
def agi(ad,v,f,mt):
    me=bpy.data.meshes.new(ad);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i4'));me.update(calc_edges=True);me.materials.append(mt);o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);return o
im=bpy.data.images.new('s2',tci.shape[2],tci.shape[1],float_buffer=False);a=np.ones((tci.shape[1],tci.shape[2],4),'f4');r_=tci.transpose(1,2,0)[::-1]/255.;r_=r_*np.array([.90,1.0,.98]);r_=np.where(r_>.55,.55+.33*(1-np.exp(-(r_-.55)/.33)),r_);a[...,:3]=r_;im.pixels.foreach_set(a.ravel());im.pack()
KG=(.905,.865,.79);
def mal(ad,arazi):
    mt=bpy.data.materials.new(ad);mt.use_nodes=True;nt=mt.node_tree;Nn,L=nt.nodes,nt.links;Nn.clear();o=Nn.new('ShaderNodeOutputMaterial');b=Nn.new('ShaderNodeBsdfDiffuse');L.new(b.outputs[0],o.inputs[0]);g=Nn.new('ShaderNodeNewGeometry')
    if not arazi:b.inputs[0].default_value=(.93,.905,.86,1);return mt
    def m(op,*x):
        z=Nn.new('ShaderNodeMath');z.operation=op
        for i,v in enumerate(x):
            if isinstance(v,(int,float)):z.inputs[i].default_value=v
            else:L.new(v,z.inputs[i])
        return z.outputs[0]
    s=Nn.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);x,y,zz=s.outputs
    uv=Nn.new('ShaderNodeCombineXYZ');L.new(m('DIVIDE',m('ADD',x,(ex-E0)*K),tci.shape[2]*.01),uv.inputs[0]);L.new(m('SUBTRACT',1.,m('DIVIDE',m('SUBTRACT',(N1-ny)*K,y),tci.shape[1]*.01)),uv.inputs[1])
    t=Nn.new('ShaderNodeTexImage');t.image=im;t.extension='EXTEND';L.new(uv.outputs[0],t.inputs[0])
    hs=Nn.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.82;hs.inputs['Value'].default_value=1.2;L.new(t.outputs[0],hs.inputs['Color'])
    # renk yayılımı: mahalleden dışa doğru sulu boya gibi
    no=Nn.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.55;no.inputs['Detail'].default_value=9;L.new(g.outputs['Position'],no.inputs[0])
    r=m('SQRT',m('ADD',m('MULTIPLY',m('SUBTRACT',x,DAG[0]),m('SUBTRACT',x,DAG[0])),m('MULTIPLY',m('SUBTRACT',y,DAG[1]),m('SUBTRACT',y,DAG[1]))))
    vr=Nn.new('ShaderNodeValue');vr.name='yay';vs=Nn.new('ShaderNodeValue');vs.name='sil'
    msk=m('MINIMUM',1.,m('MAXIMUM',0.,m('DIVIDE',m('SUBTRACT',m('ADD',vr.outputs[0],m('MULTIPLY',m('SUBTRACT',no.outputs[0],.5),9.)),r),1.6)))
    r2=m('SQRT',m('ADD',m('MULTIPLY',x,x),m('MULTIPLY',y,y)))
    ms2=m('MINIMUM',1.,m('MAXIMUM',0.,m('DIVIDE',m('SUBTRACT',m('ADD',r2,m('MULTIPLY',m('SUBTRACT',no.outputs[0],.5),1.6)),vs.outputs[0]),.5)))
    msk=m('MULTIPLY',msk,ms2)
    # eş yükselti çizgileri (100 m)
    fr=m('ABSOLUTE',m('SUBTRACT',m('FRACT',m('DIVIDE',zz,.1*DZ)),.5));nz=Nn.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],nz.inputs[0]);eg=m('SQRT',m('SUBTRACT',1.0001,m('MULTIPLY',nz.outputs[2],nz.outputs[2])))
    cd=Nn.new('ShaderNodeCameraData');ka=m('MULTIPLY',m('DIVIDE',m('MULTIPLY',eg,cd.outputs['View Distance']),.1*DZ),.0011)
    ciz=m('MULTIPLY',m('MINIMUM',1.,m('MAXIMUM',0.,m('DIVIDE',m('SUBTRACT',fr,m('SUBTRACT',.5,ka)),m('MAXIMUM',m('MULTIPLY',ka,.5),.0001)))),m('MULTIPLY',.55,m('MINIMUM',1.,m('MAXIMUM',0.,m('DIVIDE',m('SUBTRACT',eg,.03),.06)))))
    def mix(f,A,B):
        z=Nn.new('ShaderNodeMix');z.data_type='RGBA'
        if isinstance(f,(int,float)):z.inputs[0].default_value=f
        else:L.new(f,z.inputs[0])
        for i,v in((6,A),(7,B)):
            if isinstance(v,tuple):z.inputs[i].default_value=(*v,1)
            else:L.new(v,z.inputs[i])
        return z.outputs[2]
    kg=mix(ciz,KG,(.16,.2,.3));L.new(mix(msk,kg,hs.outputs[0]),b.inputs[0]);return mt
DAG=(16.,-13.)
AR=mal('arazi',True);BN=mal('bina',False);agi('arazi',xy,F,AR).data.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
S=np.load(V+'/sehir.npy')
import shapely
_m=S.mean(1);S=S[~shapely.contains_xy(shapely.Polygon(PJ['parsel']),_m[:,0],_m[:,1])]   # parselin üstü boş: proje buraya oturacak
S=S*np.array([K,K,K*DZ],'f4');agi('sehir',S.reshape(-1,3),np.arange(len(S)*3).reshape(-1,3),BN)
# --- ışık + pus
s=bpy.data.lights.new('g','SUN');s.energy=2.7;s.color=(1,.93,.82);s.angle=.02;so=bpy.data.objects.new('g',s);so.rotation_euler=(math.radians(58),0,math.radians(-58));sc.collection.objects.link(so)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.9,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.40
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=int(SPP);cy.use_denoising=True;cy.max_bounces=2;cy.diffuse_bounces=1;cy.use_adaptive_sampling=False
sc.render.film_transparent=True;sc.render.use_persistent_data=True;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;v=sc.view_layers[0];v.use_pass_z=True;i=sc.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec='DWAA'
os.makedirs(OUT,exist_ok=True);L=[]
for q in KR.split(','):
    if '-' in q:a,b=map(int,q.split('-'));L+=range(a,b+1)
    else:L.append(int(q))
for f in L:
    fn=os.path.abspath(f'{OUT}/{f:04d}.exr')
    if os.path.exists(fn):continue
    z=time.time();t=kam(f);AR.node_tree.nodes['yay'].outputs[0].default_value=-6+44*min(1,f/62)**1.3;AR.node_tree.nodes['sil'].outputs[0].default_value=-1.5+4.4*sm(min(1,max(0,(f-84)/46)))
    sc.frame_set(f);sc.render.filepath=fn;bpy.ops.render.render(write_still=True);print('KARE',f,round(time.time()-z,1),flush=True)
