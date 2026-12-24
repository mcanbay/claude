# python asker.py CIKTI [--on] : askeri kurar; --on önizleme, yoksa düşük çokgenli model + pişmiş dokular
import sys,os,math,json,base64;B_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[B_,B_+'/../silah']
import bpy,bmesh,numpy as np;bpy.ops.wm.read_factory_settings(use_empty=True)
import govde,mal
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from mathutils import Vector,Matrix
CK=sys.argv[1];os.makedirs(CK,exist_ok=True);S=bpy.context.scene;b=govde.yukle();V,F,J,A,GZ=b['V'],b['F'],b['J'],b['A'],b['goz'];ad={k[0]:i for i,k in enumerate(govde.KEM)};j=lambda n:J[ad[n]]
YUK=[]
def nesne(v,f,n,m,kemik=None,dus=1.,yum=True):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);o['mal']=m;o['kemik']=kemik or '';o['dus']=dus
    me.polygons.foreach_set('use_smooth',[yum]*len(me.polygons));YUK.append(o);return o
# --- gövde yüzeyine yaklaşık işaretli uzaklık
me=bpy.data.meshes.new('b');me.from_pydata(V.tolist(),[],F);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True,smooth=.6);bm.normal_update()
BV=np.array([v.co for v in bm.verts]);BN=np.array([v.normal for v in bm.verts]);bm.free();KT=cKDTree(BV);KV=cKDTree(V)
def d(P,k=6):
    r,i=KT.query(P,k=k,workers=2);w=1/(r+.004)**2;w/=w.sum(1,keepdims=True);s=((P[:,None]-BV[i])*BN[i]).sum(-1);n=(s*w).sum(1);u=r[:,0];return np.where(np.abs(n)<u*.55,np.sign(n)*u,n)
def ag_(P,k=6):
    r,i=KV.query(P,k=k);w=1/(r+.003)**2;w/=w.sum(1,keepdims=True);return (A[i]*w[...,None]).sum(1)
def yuzey(f,lo,hi,ad_,m,kemik=None,h=.004,dus=.1,yum=3):
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/h).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3);v,fc,_,_=marching_cubes(f(g).reshape(n),0,spacing=(h,)*3);o=nesne(v+lo,fc[:,::-1],ad_,m,kemik,dus)
    bm=bmesh.new();bm.from_mesh(o.data);gr=[];kl=set(bm.verts)
    while kl:   # kopuk küçük adacıkları at
        y=[kl.pop()];g_=y[:]
        while y:
            for e in y.pop().link_edges:
                for q in e.verts:
                    if q in kl:kl.remove(q);y.append(q);g_.append(q)
        gr.append(g_)
    mx=max(map(len,gr));bmesh.ops.delete(bm,geom=[q for g_ in gr if len(g_)<mx*.12 for q in g_],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    if yum:q=o.modifiers.new('s','SMOOTH');q.factor=.5;q.iterations=yum
    return o
def yk(u,v,bu,bv,r):
    a,c=np.abs(u)-bu+r,np.abs(v)-bv+r;return np.hypot(np.maximum(a,0),np.maximum(c,0))+np.minimum(np.maximum(a,c),0)-r
def yb(a,c,k):h=np.clip(.5+.5*(c-a)/k,0,1);return c*(1-h)+a*h-k*h*(1-h)
def kutu(c,s,m,kemik,rz=0,rx=0,yuv=.006,ry=0,n='kutu',seg=3):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);bm.transform(Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y'));me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);o['mal']=m;o['kemik']=kemik;o['dus']=0
    q=o.modifiers.new('b','BEVEL');q.width=yuv;q.segments=seg;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));YUK.append(o);return o
def cubuk(a,c,r,m,kemik,n=10):
    a,c=Vector(a),Vector(c);l=(c-a);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=l.length);bm.transform(Matrix.Translation((a+c)/2)@l.to_track_quat('Z','Y').to_matrix().to_4x4());me=bpy.data.meshes.new('cubuk');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('cubuk',me);S.collection.objects.link(o);o['mal']=m;o['kemik']=kemik;o['dus']=0;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));YUK.append(o);return o
def on_y(x,z,uz,yon=1):
    """gövdenin önünde (yon=1) ya da arkasında, yüzeyden uz kadar açıkta y"""
    ys=np.linspace(.32*yon,0,161);q=d(np.stack([np.full(161,x),ys,np.full(161,z)],1));i=np.argmax(q<uz);return ys[i]
HZ=CK+'/asker.blend'
if '--hazir' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=HZ);S=bpy.context.scene;YUK=[o for o in bpy.data.objects if 'mal' in o]
else:
    exec(compile(open(B_+'/parcalar.py').read(),'parcalar.py','exec'));bpy.ops.wm.save_as_mainfile(filepath=HZ)
print('parca',len(YUK),flush=True)
# ---------- malzemeler
TAK=[dict(kumas=((.040,.072,.125),(.010,.020,.040),(.115,.155,.205)),kaskkumas=((.040,.072,.125),(.010,.020,.040),(.115,.155,.205)),yelek=(.030,.036,.046),canta=(.036,.044,.058),takim=(.02,.23,.80)),
     dict(kumas=((.235,.105,.040),(.075,.030,.013),(.40,.235,.115)),kaskkumas=((.235,.105,.040),(.075,.030,.013),(.40,.235,.115)),yelek=(.070,.050,.032),canta=(.085,.058,.036),takim=(.92,.20,.012))]
Y={'yelek':((.03,.036,.046),(.12,.12,.12),0,.88,.86,.5,1900,.6),'canta':((.036,.044,.058),(.12,.12,.12),0,.90,.86,.45,1900,.7),'takim':((.02,.23,.8),(.5,.5,.5),0,.72,.7,.15,1900,.4),'maske':((.013,.013,.014),(.03,.03,.03),0,.96,.95,.1,2600,.9),'bot':((.032,.023,.016),(.11,.075,.045),0,.62,.5,.7,1100,.4),'camg':((.012,.013,.015),(.02,.02,.02),0,.10,.12,0,900,0),'kaskkumas':mal.M['kumas']}
mal.M.update(Y)
def renkle(t):
    for a,c in TAK[t].items():
        m=bpy.data.materials.get(a)
        if m:
            for n,r in zip(m['tn'],c if isinstance(c[0],tuple) else (c,tuple(v*1.7 for v in c))):
                w,i=n.split('|');m.node_tree.nodes[w].inputs[int(i)].default_value=(*r,1)
def malz(a):
    m=bpy.data.materials.get(a)
    if m:return m
    m=mal.yap(a);T=m.node_tree;tn=[]
    # takım rengine bağlı girişleri bul
    for n in T.nodes:
        if n.type=='MIX' and n.data_type=='RGBA':
            for i in(6,7):
                v=tuple(round(x,4) for x in n.inputs[i].default_value[:3])
                if not n.inputs[i].is_linked:n.name=n.name;tn.append((v,f'{n.name}|{i}'))
    K=mal.M[a][0]
    if a in('kumas','kaskkumas'):h=[K,tuple(v*.45 for v in K),(.075,.095,.12)]
    else:h=[K,tuple(v*1.7 for v in K)]
    m['tn']=[next(x for v,x in tn if all(abs(p-q)<2e-4 for p,q in zip(v,r))) for r in h];return m
def uygula(o,dus=None):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));q=bpy.data.objects.new(o.name+'_',me);S.collection.objects.link(q);return q
for o in YUK:o.data.materials.clear();o.data.materials.append(malz(o['mal']))
if '--on' in sys.argv:
    S.render.engine='CYCLES';S.render.threads_mode='FIXED';S.render.threads=3;w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    lg=bpy.data.lights.new('s','SUN');lg.energy=3.5;lo=bpy.data.objects.new('s',lg);S.collection.objects.link(lo);lo.rotation_euler=(-.8,.5,.2);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.cycles.samples=12;S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.render.resolution_x=640;S.render.resolution_y=1000
    for n,t,yer,h,l in(('on',0,(.9,3.2,1.25),.92,58),('arka',1,(-1.9,2.6,1.4),.92,58)):
        renkle(t);co.location=yer;co.rotation_euler=(Vector((0,0,h))-Vector(yer)).to_track_quat('-Z','Y').to_euler();c.lens=l;S.render.filepath=f'{CK}/on_{n}.png';bpy.ops.render.render(write_still=True)
    sys.exit()
exec(open(B_+'/pisir_asker.py').read())
