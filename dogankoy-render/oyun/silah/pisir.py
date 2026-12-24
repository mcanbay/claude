# python pisir.py <tufek|pompa|hafif|tabanca|keskin|bicak> CIKTI [--on fps.png] : model + eller + pişmiş dokular
import sys,os,math,json,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np;bpy.ops.wm.read_factory_settings(use_empty=True)
import parca,mal,eller
from mathutils import Vector,Matrix
AD,CK=sys.argv[1],sys.argv[2];os.makedirs(CK,exist_ok=True);PH=mal.PH;S=bpy.context.scene
S.render.engine='CYCLES';S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('IP','2'));PM={}
def phm(k,m):
    """Poly Haven malzemesi -> pişirme düğümleri"""
    if m.name in PM:return PM[m.name]
    n=bpy.data.materials.new('ph_'+m.name);n.use_nodes=True;t=n.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;im=lambda e,c:(lambda i:(setattr(i.colorspace_settings,'name',c),i)[1])(bpy.data.images.load(f'{PH}{k}/textures/{m.name}_{e}_2k.jpg',check_existing=True))
    o=N('ShaderNodeOutputMaterial');o.name='CIKIS';p=N('ShaderNodeBsdfPrincipled');p.name='BSDF';er=N('ShaderNodeEmission');er.name='E_renk';eo=N('ShaderNodeEmission');eo.name='E_orm'
    if 'glass' in m.name:er.inputs[0].default_value=(.01,.016,.03,1);eo.inputs[0].default_value=(1,.06,.9,1)
    else:
        uv=N('ShaderNodeUVMap');uv.uv_map='UVMap';X=[N('ShaderNodeTexImage') for _ in range(3)]
        for x,(e,c) in zip(X,(('diff','sRGB'),('arm','Non-Color'),('nor_gl','Non-Color'))):x.image=im(e,c);L(uv.outputs[0],x.inputs[0])
        L(X[0].outputs[0],er.inputs[0]);L(X[1].outputs[0],eo.inputs[0]);nm=N('ShaderNodeNormalMap');nm.uv_map='UVMap';L(X[2].outputs[0],nm.inputs[1]);L(nm.outputs[0],p.inputs['Normal'])
    PM[m.name]=n;return n
def ph(k,sec):
    o0=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}{k}/{k}.gltf');bpy.context.view_layer.update();R=[]
    for o in [o for o in bpy.data.objects if o not in o0]:
        if o.type!='MESH':continue
        for son,(pr,M) in sec.items():
            if o.name.split('.')[0]==k+son:
                mw=M@o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix();o.data=o.data.copy();o.data.transform(mw);o.data.uv_layers[0].name='UVMap'
                for i,m in enumerate(o.data.materials):o.data.materials[i]=phm(k,m)
                o['parca']=pr;R.append(o)
    for o in [o for o in bpy.data.objects if o not in o0 and o not in R]:bpy.data.objects.remove(o)
    return R
Tz=Matrix.Translation
if AD in('tufek','pompa','hafif'):
    B=__import__({'tufek':'ak','pompa':'pompa','hafif':'smg'}[AD]).kur();G=parca.OBJ
elif AD=='tabanca':
    M=Tz((.048,0,-.0648));q=lambda *a:M@Tz(a);G=ph('service_pistol',{'_pistol_a':('govde',M),'_slide_a':('surgu',M),'_hammer_a':('govde',M),'_trigger_a':('govde',M),'_magazine_loaded':('sarjor',q(.0905,0,.002))});B=dict(gorus=0,agiz=(222,0),gez=20)
elif AD=='keskin':
    M=Tz((.33,0,-.041));G=ph('bolt_action_rifle_7_62',{'':('govde',M),'_bolt_a':('surgu',M),'_bolt_b':('surgu',M),'_scope':('govde',M),'_trigger':('govde',M),'_wrap':('govde',M)});B=dict(gorus=45,agiz=(926,0),gez=80)
else:
    M=Matrix.Rotation(math.radians(90),4,'Y');G=ph('ornate_medieval_dagger',{'':('govde',M)});B=dict(gorus=0,agiz=(267,0),gez=0)
# namlu ekseni ölçümü (hazır modeller)
if AD in('tabanca','keskin'):
    P=np.array([v.co for o in G for v in o.data.vertices if o['parca']=='govde']);x=P[:,0].max();u=P[(P[:,0]>x-.004)];z=(u[:,2].min()+u[:,2].max())/2;print('namlu z',z,'x',x,'uc z',u[:,2].min(),u[:,2].max(),'ust',P[:,2].max(),'alt',P[:,2].min())
    for o in G:o.data.transform(Tz((0,0,-z)))
    ku=P[(P[:,0]>x-.05)];B['gorus']=round(float(ku[:,2].max()-z)*1000,1) if AD=='tabanca' else B['gorus'];B['agiz']=(round(float(x)*1000),0)
E_=dict(tufek=lambda:eller.sag((71,-48),(-.31,-.95),23,15,(127,-50))+eller.sol((345,-9),24,22),
 hafif=lambda:eller.sag((57,-57),(-.36,-.93),22.5,15.5,(117,-56))+eller.sol((352,-7),25,26),
 pompa=lambda:eller.sag((-26,-32),(-.80,-.60),22,17,(97,-53),ilk=22,yan=True,kol=(-205,-70,-95))+eller.sol((415,-25),24,23),
 keskin=lambda:eller.sag((18,-28),(-.86,-.51),19,17,(42,-46),ilk=22,yan=True,kol=(-205,-70,-95))+eller.sol((330,-14),20,22),
 tabanca=lambda:eller.sag((22,-26),(-.24,-.97),21,14,(62,-28),ilk=14.5,ara=19.5,kol=(-215,-45,-60)),
 bicak=lambda:eller.sag((4,0),(-1,-.02),11.5,11.5,None,sar=True,yan=True,ilk=29,ara=18.5,kol=(-200,-75,-95)))[AD]()
def topla(L,ad,mm):
    """değiştiricileri uygula, birleştir, UV aç"""
    MA={};PR=[];dg=bpy.context.evaluated_depsgraph_get();Y=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        if mm:
            me.transform(Matrix.Scale(.001,4));me.materials.clear();k=o['mal'];MA[k]=MA.get(k) or bpy.data.materials.get(k) or mal.yap(k);me.materials.append(MA[k]);me.polygons.foreach_set('material_index',[0]*len(me.polygons))
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
            if o['puruz']<180:me.set_sharp_from_angle(angle=math.radians(o['puruz']))
        if o['parca'] not in PR:PR.append(o['parca'])
        a=me.attributes.new('pr','INT','FACE');a.data.foreach_set('value',[PR.index(o['parca'])]*len(me.polygons));q=bpy.data.objects.new(ad,me);S.collection.objects.link(q);Y.append(q)
    for o in L:bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for q in Y:q.select_set(True)
    bpy.context.view_layer.objects.active=Y[0]
    if len(Y)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=ad
    if mm:
        m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;bpy.ops.object.modifier_apply(modifier='w')
    m=o.modifiers.new('t','TRIANGULATE');m.keep_custom_normals=True;bpy.ops.object.modifier_apply(modifier='t')
    u=o.data.uv_layers.new(name='YENI');o.data.uv_layers.active=u;u.active_render=False
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0025,area_weight=.2);bpy.ops.object.mode_set(mode='OBJECT');print(ad,'ucgen',len(o.data.polygons),PR);return o,PR
def pisir(o,ad,W,es):
    for q in bpy.data.objects:q.hide_render=q!=o
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    for tur,ne in(('renk','EMIT'),('orm','EMIT'),('nor','NORMAL')):
        im=bpy.data.images.new(ad+tur,W,W,alpha=False,float_buffer=False);im.colorspace_settings.name='sRGB' if tur=='renk' else 'Non-Color'
        for m in o.data.materials:
            mal.sec(m,'bsdf' if tur=='nor' else tur);t=m.node_tree;n=t.nodes.get('HEDEF') or t.nodes.new('ShaderNodeTexImage');n.name='HEDEF';n.image=im;t.nodes.active=n
        S.cycles.samples=es;S.cycles.use_denoising=False;S.render.bake.margin=6;bpy.ops.object.bake(type=ne,use_clear=True,margin=6,normal_space='TANGENT',uv_layer='YENI');im.filepath_raw=f'{CK}/{AD}_{ad}_{tur}.png';im.file_format='PNG';im.save();print('PISTI',AD,ad,tur,flush=True)
def cikar(o,PR):
    me=o.data;n=len(me.polygons)*3;li=np.zeros(n,int);me.loops.foreach_get('vertex_index',li);co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[li];no=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3);uv=np.zeros(n*2,np.float32);me.uv_layers['YENI'].uv.foreach_get('vector',uv);uv=uv.reshape(-1,2);pr=np.zeros(n//3,int);me.attributes['pr'].data.foreach_get('value',pr)
    q=np.concatenate([np.round(co*20000),np.round(no*127),np.round(np.clip(uv,0,1)*65535)],1).astype(np.int32);u,ix=np.unique(q,axis=0,return_inverse=True);ix=ix.reshape(-1,3);sr=np.argsort(pr,kind='stable');ix=ix[sr];pr=pr[sr];b=lambda a:base64.b64encode(a.tobytes()).decode()
    return dict(p=b(u[:,:3].astype('<i2')),n=b(u[:,3:6].astype('i1')),u=b(u[:,6:].astype('<u2')),i=b(ix.astype('<u4')),parca=[[PR[k],int((pr<k).sum()*3),int((pr==k).sum()*3)] for k in range(len(PR))],v=len(u))
g,P1=topla(G,'g',AD in('tufek','pompa','hafif'));e,P2=topla(E_,'e',True);D=dict(bilgi=B,g=cikar(g,P1),e=cikar(e,P2))
l=g.copy();l.data=g.data.copy();S.collection.objects.link(l);bpy.ops.object.select_all(action='DESELECT');l.select_set(True);bpy.context.view_layer.objects.active=l;m=l.modifiers.new('d','DECIMATE');m.ratio=min(1,2600/len(l.data.polygons));bpy.ops.object.modifier_apply(modifier='d');m=l.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');D['l']=cikar(l,P1);bpy.data.objects.remove(l);json.dump(D,open(f'{CK}/{AD}.json','w'))
if '--on' in sys.argv:
    for o in(g,e):
        for m in o.data.materials:mal.sec(m,'bsdf')
        for m in o.data.materials:
            if m.name.startswith('ph_') and 'diff' in str([n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE']):
                t=m.node_tree;X=[n for n in t.nodes if n.type=='TEX_IMAGE'];p=t.nodes['BSDF'];t.links.new(X[0].outputs[0],p.inputs['Base Color']);s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(X[1].outputs[0],s.inputs[0]);t.links.new(s.outputs[1],p.inputs['Roughness']);t.links.new(s.outputs[2],p.inputs['Metallic'])
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1)
    lg=bpy.data.lights.new('s','SUN');lg.energy=3.5;lo=bpy.data.objects.new('s',lg);S.collection.objects.link(lo);lo.rotation_euler=(-.7,-.5,.2);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;S.cycles.samples=9;S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.render.resolution_x=900;S.render.resolution_y=620;c.clip_start=.01
    for ad,yer,bak,ls in(('fps',(-.30,.115,.135),(.9,.075,.02),26),('yan',(.0,1.25,.25),(.12,0,-.06),45),('alt',(.75,-.8,.1),(.15,0,-.06),45)):
        co.location=yer;co.rotation_euler=(Vector(bak)-Vector(yer)).to_track_quat('-Z','Y').to_euler();c.lens=ls;S.render.filepath=f'{CK}/on_{AD}_{ad}.png';bpy.ops.render.render(write_still=True)
else:
    W=int(os.environ.get('W','2048'));pisir(g,'g',W,int(os.environ.get('ES','6')));pisir(e,'e',1024,6)
