"""Akşam: her ışık grubu ayrı render edilir, kurguda tek tek yakılır.
python gece.py sahne.blend VARLIK insan.npz CIKTI pencere|cadde GENISLIK ORNEK [gruplar|liste]"""
import sys,os,time,math,numpy as np
A=sys.argv[:];sys.argv=A[:1]+A[1:3]+[A[4],'x',A[6],A[7]];sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import render as rr,bpy
sc=rr.sc;W=int(A[6]);SPP=int(A[7]);S=A[5];Z=14.1;sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.use_persistent_data=True
KAM={'pencere':((71.5,150.5,11.5),(80.9,179.5,15.3),100,None),'cadde':((123,156.8,1.8),(88,180,1.8),25,.15)}
# --- figürler (salonda, balkon kapısının önünde)
d=np.load(A[3])
def mal(a,c,r=.8):m=bpy.data.materials.new(a);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
M={'govde':mal('ten',(.55,.36,.27),.55),'sac':mal('sac',(.035,.022,.015),.5),'anne':mal('g1',(.62,.20,.12)),'cocuk':mal('g2',(.80,.62,.25))}
FG=[]
for k in d:
    if not k.endswith('v'):continue
    n,a,i,_=k.split('|');me=bpy.data.meshes.new(k);me.from_pydata(d[k].tolist(),[],[[j for j in f if j>=0] for f in d[k[:-1]+'f'].tolist()]);me.materials.append(M[a] if a in M else M[n]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(k,me);x,y,r={'anne':(82.1,179.95,166),'cocuk':(81.42,179.72,186)}[n];o.location=(x,y,Z+.012);o.rotation_euler=(0,0,math.radians(r));sc.collection.objects.link(o);FG.append(o)
for o in bpy.data.collections['IC'].objects:   # tv ünitesi bu açıda figürleri örtüyor
    if o.type=='MESH' and 81.5<o.location.x<82.5 and 179.3<o.location.y<179.9:o.hide_render=True;print('gizlendi',o.name)
def lamba(p,w,renk,boy):
    l=bpy.data.lights.new('salon','POINT');l.energy=w;l.color=renk;l.shadow_soft_size=boy;o=bpy.data.objects.new('salon',l);o.location=p;o.visible_camera=False;bpy.data.collections['IC'].objects.link(o);return o
lamba((79.8,181.4,Z+1.62),130,(1,.70,.40),.16);lamba((84.2,181.6,Z+2.1),60,(1,.74,.46),.12)
rr.dunya('gece');p,h,f,ky=KAM[S];rr.kamera(p,h,f,ky);k=sc.camera;k.data.clip_end=6000
# --- gruplama
ge=[o for o in bpy.data.objects if o.type=='LIGHT' and o.users_collection and o.users_collection[0].name in('GECE','IC')];G={}
def grup(o):
    n=o.name.split('.')[0];x,y,z=o.location
    if n in('salon','ic_dolgu'):return 'salon'
    if n in('oda','kova','kova2'):
        if n=='oda' and 77<x<86.3 and 178.8<y<184 and 14<z<17.2:return 'salon'
        b='A' if x<40 else 'B' if x<64 else 'C'
        if n!='oda':return 'kova'+b
        return f'{b}{int(z//3)}{"b" if x<{"A":27.6,"B":52.3,"C":87.2}[b] else "d"}'
    return {'dukkan':'dukkan','havuz':'havuz','bol':'bahce','agac':'bahce','sokak':'sokak','tabela':'bahce'}.get(n,'diger')
for o in ge:G.setdefault(grup(o),[]).append(o)
EM={'led':'led','bollard':'bahce'};G.setdefault('led',[]);ad=['gok']+sorted(G)
if len(A)>8 and A[8]=='liste':print('GRUP',{a:len(G.get(a,[])) for a in ad});sys.exit()
wb=[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0];wg=wb.inputs[1].default_value;es={m:bpy.data.materials[m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for m in EM}
os.makedirs(f'{A[4]}/{S}',exist_ok=True);im=sc.render.image_settings;im.file_format='OPEN_EXR';im.color_depth='16';im.exr_codec='DWAA';sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=4
for a in(A[8].split(',') if len(A)>8 else ad):
    fn=os.path.abspath(f'{A[4]}/{S}/{a}.exr')
    if os.path.exists(fn):continue
    gr=ad if a=='hepsi' else [a];wb.inputs[1].default_value=wg if 'gok' in gr else 0
    for q,L in G.items():
        for o in L:o.hide_render=q not in gr
    for m,q in EM.items():bpy.data.materials[m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=es[m] if q in gr else 0
    sc.cycles.samples=SPP*2 if a in('gok','salon') else SPP;sc.render.filepath=fn;z=time.time();bpy.ops.render.render(write_still=True);print('GRUP',a,len(G.get(a,[])),round(time.time()-z,1),flush=True)
