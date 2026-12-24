# python onizle.py ak cikti.png [sol|sag|ust]
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
import importlib,parca,mal
from mathutils import Vector
b=importlib.import_module(sys.argv[1]).kur();print(b,sum(1 for _ in parca.OBJ))
MA={}
for o in parca.OBJ:
    o.data.transform(__import__('mathutils').Matrix.Scale(.001,4));o.data.materials.clear()
    for m in o.modifiers:
        if m.type=='BEVEL':m.width*=.001
    for p in o.data.polygons:p.use_smooth=True;p.material_index=0
    if o['mal'] not in MA:MA[o['mal']]=mal.yap(o['mal'])
    o.data.materials.append(MA[o['mal']]);bpy.context.view_layer.objects.active=o;o.select_set(True)
    m=o.modifiers.new('wn','WEIGHTED_NORMAL');m.keep_sharp=True;o.data.set_sharp_from_angle(angle=math.radians(35))
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=3
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];e=nt.nodes.new('ShaderNodeTexEnvironment');bg.inputs[0].default_value=(.75,.82,.95,1);bg.inputs[1].default_value=.9
for (x,y,z),s,en in(((.6,1.6,1.4),1.0,42),((.6,-1.6,1.4),1.0,42),((-1.2,.2,1.2),.5,18)):
    l=bpy.data.lights.new('a','AREA');l.size=s;l.energy=en;lo=bpy.data.objects.new('l',l);S.collection.objects.link(lo);lo.location=(x,y,z);lo.rotation_euler=(Vector((.2,0,0))-lo.location).to_track_quat('-Z','Y').to_euler()
G=sys.argv[3] if len(sys.argv)>3 else 'sol'
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
hedef=Vector((.21,0,-.05));yer={'sol':(.1,1.7,.25),'sag':(.3,-1.7,.25),'fps':(-.34,.16,.17),'ust':(-.5,.7,.6)}[G];co.location=yer;c.lens=62 if G!='fps' else 26;c.clip_start=.01;co.rotation_euler=((hedef if G!='fps' else Vector((.6,.0,.0)))-Vector(yer)).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x=1300;S.render.resolution_y=560;S.view_settings.view_transform='AgX';S.render.filepath=sys.argv[2];bpy.ops.render.render(write_still=True)
