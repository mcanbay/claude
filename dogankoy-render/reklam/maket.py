"""Kâğıt maket: SketchUp modelindeki 6400 parça tek tek yerine oturur.
python maket.py mc.npz agac.npy CIKTI GENISLIK ORNEK kareler | CIKTI=x.json kareler=yol
Kamera: önce plana tepeden bakar, sonra video.py'deki 'a_drone' yoluna aynı noktadan bağlanır (gerçek görüntüye geçiş için)."""
import bpy,sys,os,math,time,json,numpy as np
from mathutils import Vector,Matrix
MC,AG,OUT,W,SPP,KR=sys.argv[1:7];W=int(W);BAG=228;N=BAG+110   # BAG: a_drone'un 0. karesine denk gelen kare
sm=lambda t:t*t*(3-2*t);clamp=lambda t:min(1,max(0,t))
def cr(P,t):
    n=len(P)-1;x=min(max(t,0)*n,n-1e-6);i=int(x);u=x-i;g=lambda j:P[max(0,min(n,j))];a,b,c,d=map(Vector,(g(i-1),g(i),g(i+1),g(i+2)))
    return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
AD=[((-40,92,62),(60,181,2)),((8,100,48),(66,181,4)),((62,106,38),(70,181,5)),((112,118,31),(76,181,5))]
def drone(f):t=f/191;t=t*.8+.2*sm(t);return cr([y[0] for y in AD],t),cr([y[1] for y in AD],t)
def yol(f):
    if f>=BAG:return (*drone(f-BAG),0.)
    a,ha=drone(0);v=(drone(1)[0]-a);hv=drone(1)[1]-ha
    # tepeden bakıştan (kuzey yukarı) drone yoluna: küresel konum ara değerlemesi, sonda aynı hızla bağlanır
    t=clamp((f-34)/(BAG-34));s=sm(t)*.92+.08*t*t;h0=Vector((76,179.5,0));h=h0.lerp(ha,s);d=a-ha;R1,az1,el1=d.length,math.atan2(d.y,d.x),math.asin(d.z/d.length)
    R=126+(R1-126)*s-10*math.sin(math.pi*s)+min(f,34)*-.25*(1-s);az=math.radians(-90)+(az1+math.radians(90)-0)*s-math.radians(-46)*math.sin(math.pi*s)**2;el=math.radians(89.9)+(el1-math.radians(89.9))*sm(s)**.9
    p=h+R*Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));return p,h,0.
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;c=bpy.data.cameras.new('k');k=bpy.data.objects.new('k',c);sc.collection.objects.link(k);sc.camera=k;c.clip_start=1;c.clip_end=6000;c.lens=32;c.sensor_width=36
def kam(f):
    p,h,_=yol(f);d=(h-p).normalized();y=Vector((0,0,1)) if abs(d.z)<.999 else Vector((0,1,0));y=(y-d*y.dot(d)).normalized();x=d.cross(y);k.location=p;k.rotation_mode='QUATERNION';k.rotation_quaternion=Matrix((x,y,-d)).transposed().to_quaternion()
if KR=='yol':
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;L=[]
    for f in range(N):
        kam(f);bpy.context.view_layer.update();L.append([list(r) for r in k.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080)@k.matrix_world.inverted()])
    json.dump(L,open(OUT,'w'));sys.exit()
D=np.load(MC);T=D['T'].astype('f8');mat=D['mat'];part=D['part']
ZEM={'material_36','material_37','material_38','material_39','Polished_Concrete_New','material_18','Grass_Light_Green'}
sec=(T[...,0].min(1)>12)&(T[...,0].max(1)<146)&(T[...,1].min(1)>160)&(T[...,1].max(1)<200)&~np.isin(mat,list(ZEM))
RN={'ahsap':(.70,.50,.33),'cam':(.62,.72,.80),'su':(.50,.72,.82),'koyu':(.40,.42,.47),'cim':(.70,.76,.60),'kagit':(.90,.885,.85)}
def renk(m):
    m=str(m)
    if m in('material_15','material_15_0','material_28'):return 'ahsap'
    if m in('material_17','material_2'):return 'cam'
    if m in('material_16','material_41','material_44'):return 'koyu'
    if m in('material_46',):return 'kagit'
    return 'kagit'
MT={}
for a,r in RN.items():
    m=bpy.data.materials.new(a);m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');b=n.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(*r,1);n.links.new(b.outputs[0],o.inputs[0]);MT[a]=m
MT['kagit2']=m=MT['kagit'].copy();m.node_tree.nodes['Diffuse BSDF'].inputs[0].default_value=(.905,.865,.79,1)
def ag(ad,v,f,mt):
    me=bpy.data.meshes.new(ad);me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f4').ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype('i4'));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i4'));me.update(calc_edges=True);me.materials.append(mt);o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);return o
ag('kagit',np.array([(-3000,-3000,-.03),(3000,-3000,-.03),(3000,3000,-.03),(-3000,3000,-.03)]),np.array([[0,1,2,3]]),MT['kagit2'])
ZR=[]
for ad,kum,r in(('cim',['Grass_Light_Green'],(.74,.79,.62)),('yol',['Polished_Concrete_New','material_18'],(.80,.79,.77)),('dkal',['material_37'],(.95,.93,.89)),('su',['Water_Pool_Light'],(.45,.72,.86))):
    q=T[np.isin(mat,kum)].copy();q[...,2]={'cim':.004,'yol':.002,'dkal':.006,'su':.005}[ad];m=MT['kagit2'].copy();ag('z_'+ad,q.reshape(-1,3),np.arange(len(q)*3).reshape(-1,3),m);ZR.append((m,np.array(r),(30,18,24,60)[len(ZR)]))
def zemin(f):
    for m,r,g in ZR:
        x=sm(clamp((f-g)/40));m.node_tree.nodes['Diffuse BSDF'].inputs[0].default_value=(*(np.array((.905,.865,.79))*(1-x)+r*x),1)
# --- parçaların zamanlaması
T,mat,part=T[sec],mat[sec],part[sec];pu,pi=np.unique(part,return_inverse=True);mn=np.full((len(pu),3),1e9);mx=-mn;np.minimum.at(mn,pi,T.min(1));np.maximum.at(mx,pi,T.max(1));ce,bo=(mn+mx)/2,mx-mn
rg=np.random.default_rng(5);blk=np.select([(ce[:,1]>176)&(ce[:,0]<37),(ce[:,1]>176)&(ce[:,0]<62),(ce[:,1]>173)&(ce[:,0]>74)],[0,1,2],3);uzun=bo[:,2]>5
kat=np.clip(mn[:,2],0,20)/3.;BAS=np.array([44,58,72,30])[blk]
bas=BAS+kat*15.5+rg.uniform(0,9,len(pu));ANM=np.char.startswith(mat.astype(str),'material_4 ')
ilkm=np.empty(len(pu),object);ilkm[pi]=mat   # parçanın malzemesi
im_=ilkm.astype(str);kab=np.isin(im_,['material_4','material_33']);bas=np.where(kab,BAS+kat*15.5,bas+7);cam=np.isin(im_,['material_17','material_16','material_2','perde']);bas=np.where(cam,bas+5,bas);ah=np.isin(im_,['material_15_0','cubuk','led']);bas=np.where(ah,bas+8,bas)
cit=(blk==3);bas=np.where(cit,28+(ce[:,0]-13)/130*70+rg.uniform(0,6,len(pu)),bas)
sur=np.where(uzun,96,np.where(kab,17,14)).astype(float);bas=np.where(uzun,BAS-4,bas)
# geliş yönü: döşeme/duvar yukarıdan iner, cephe elemanları dışarıdan kayar
mrk=np.array([27.6,52.3,87.2,0])[blk];yon=np.zeros((len(pu),3));yon[:,2]=np.where(kab,9.,1.2);cp=~kab&~cit&~uzun;yon[cp,0]=np.sign(ce[cp,0]-mrk[cp])*np.where(np.abs(ce[cp,0]-mrk[cp])>6,7,0);yon[cp,1]=np.where(ce[cp,1]<181,-8.,np.where(ce[cp,1]>188,8,0));yon[cit]=(0,0,0)
np.save(os.path.join(os.path.dirname(os.path.abspath(MC)),'oturma.npy'),(bas+sur*.7)[~uzun])
print('parca',len(pu),'son oturma karesi',(bas+sur).max())
O=[];rk=np.array([renk(m) for m in mat]);
for a in np.unique(rk):
    s=rk==a;v=T[s].reshape(-1,3);O.append((ag('p_'+a,v,np.arange(len(v)).reshape(-1,3),MT[a]),v,np.repeat(pi[s],3)))
def kur(f):
    t=np.clip((f-bas)/sur,0,1);e=1-(1-t)**3;yay=e+np.sin(np.clip(t,0,1)*np.pi)*.0
    ol=np.where(uzun,1,np.clip(t*2.2,0,1));ol=ol*ol*(3-2*ol)
    for o,v,p in O:
        q=v.copy();cc=ce[p];sc_=ol[p][:,None];u=uzun[p];q=cc+(v-cc)*np.maximum(sc_,1e-4)+yon[p]*(1-e[p][:,None])
        hz=np.clip((f-bas[p])/sur[p],0,1)*21;q[u]=v[u];q[u,2]=np.minimum(v[u,2],hz[u])
        ct=cit[p];q[ct]=v[ct];q[ct,2]=np.where(v[ct,2]>0,v[ct,2]*e[p][ct],v[ct,2])
        # henüz doğmamış üçgenler tek noktaya toplanır (üst üste binen siyah yüzey olmasın)
        z3=v[:,2].reshape(-1,3);gz=(u.reshape(-1,3)[:,0]&(z3.min(1)>=hz.reshape(-1,3)[:,0]-1e-3))|(ct.reshape(-1,3)[:,0]&(e[p].reshape(-1,3)[:,0]<.01))|(~u.reshape(-1,3)[:,0]&~ct.reshape(-1,3)[:,0]&(ol[p].reshape(-1,3)[:,0]<.01));q.reshape(-1,3,3)[gz]=(0,0,-5)
        o.data.vertices.foreach_set('co',q.astype('f4').ravel());o.data.update()
    for o,g,z in AO:
        x=clamp((f-g)/16);x=1-(1-x)**3;x*=1+.12*math.sin(math.pi*min(1,x));o.scale=(z*max(x,1e-4),)*3
# --- maket ağaçları: üst üste iki kâğıt disk + çubuk yerine küre
AO=[]
def tupla(ad,L,m):
    me=bpy.data.meshes.new(ad);import bmesh;bm=bmesh.new()
    for kind,a in L:
        if kind=='k':
            g=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=a[3]);bmesh.ops.translate(bm,vec=a[:3],verts=g['verts'])
        else:
            g=bmesh.ops.create_cone(bm,segments=10,radius1=a[3],radius2=a[3],depth=a[2],cap_ends=True);bmesh.ops.translate(bm,vec=(a[0],a[1],a[2]/2),verts=g['verts'])
    bm.to_mesh(me);bm.free();me.materials.append(m)
    for q in me.polygons:q.use_smooth=True
    return me
if os.path.exists(AG):
    A=np.load(AG);kt,gv=tupla('ta',[('k',(0,0,.68,.32))],MT['cim']),tupla('gv',[('s',(0,0,.45,.018))],MT['ahsap']);ca=tupla('ca',[('k',(0,0,.45,.5))],MT['cim'])
    for x,y,h,tip in A:
        g=26+((x-13)/132)*80+rg.uniform(0,14)
        for me in((kt,gv) if tip==0 else (ca,)):
            o=bpy.data.objects.new('ag',me);o.location=(x,y,0);sc.collection.objects.link(o);AO.append((o,g,h))
s=bpy.data.lights.new('g','SUN');s.energy=2.7;s.color=(1,.93,.82);s.angle=.03;so=bpy.data.objects.new('g',s);so.rotation_euler=(math.radians(50),0,math.radians(-62));sc.collection.objects.link(so)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.9,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.40
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=int(SPP);cy.use_denoising=True;cy.max_bounces=4;cy.diffuse_bounces=3;cy.use_adaptive_sampling=False;sc.view_settings.view_transform='Standard'
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;v=sc.view_layers[0];v.use_pass_z=True;v.use_pass_normal=True;v.use_pass_material_index=True;i=sc.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec='DWAA'
for j,m in enumerate(MT.values()):m.pass_index=j+1
os.makedirs(OUT,exist_ok=True);L=[]
for q in KR.split(','):
    if '-' in q:a,b=map(int,q.split('-'));L+=range(a,b+1)
    else:L.append(int(q))
for f in L:
    fn=os.path.abspath(f'{OUT}/{f:04d}.exr')
    if os.path.exists(fn):continue
    z=time.time();kam(f);zemin(f);kur(f);sc.frame_set(f);sc.render.filepath=fn;bpy.ops.render.render(write_still=True);print('KARE',f,round(time.time()-z,1),flush=True)
