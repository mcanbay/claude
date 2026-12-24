"""Web gezintisi için doku, gökyüzü ve ağaç görselleri.  python gez_varlik.py sahne.blend VARLIK CIKTI"""
import bpy,sys,os,math,numpy as np
from PIL import Image
B,VK,O=sys.argv[1:4];O=os.path.abspath(O);os.makedirs(O,exist_ok=True)
L=lambda x:np.where(x>.04045,((x+.055)/1.055)**2.4,x/12.92);S=lambda x:np.where(x>.0031308,1.055*np.maximum(x,1e-9)**(1/2.4)-.055,12.92*x)
for ad,tex,hd,ka in(('ahsap','japanese_cedar_planks',(.43,.35,.30),.6),('tavan','japanese_cedar_planks',(.62,.455,.32),.55),('yol','brick_pavement_02',(.46,.465,.46),1),('meydan','rectangular_paving',(.64,.635,.625),1),('asfalt','asphalt_04',(.38,.38,.385),1),('kaldirim','red_brick_pavers',(.58,.51,.495),1),('cim','leafy_grass',(.38,.48,.23),.7),('deck','oak_wood_planks',(.62,.52,.42),1),('parke','laminate_floor_02',(.66,.56,.45),1)):
    a=np.asarray(Image.open(f'{VK}/tex/{tex}_diff.jpg').convert('RGB').resize((1024 if ad=='parke' else 768,)*2,Image.LANCZOS)).astype('f4')/255
    a=L(a);h=L(np.array(hd))
    if ad in('ahsap','tavan'):a=a.min(2,keepdims=True)*np.ones(3)   # mavimsi parlama atılır
    a=a*(h/a.reshape(-1,3).mean(0));a=a*ka+h*(1-ka);Image.fromarray((S(np.clip(a,0,1))*255).astype('u1')).save(f'{O}/{ad}.jpg',quality=82)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B));sc=bpy.context.scene
im=bpy.data.images.load(os.path.abspath(f'{VK}/hdri/kloofendal_48d_partly_cloudy_puresky.hdr'));w,h=im.size;p=np.empty(w*h*4,'f4');im.pixels.foreach_get(p);p=p.reshape(h,w,4)[::-1,:,:3]
k=w//2048;q=p[:h//k*k].reshape(h//k,k,2048,k,3).mean((1,3))*.75;q=q/(1+q*.55)*1.12;Image.fromarray((S(np.clip(q,0,1))*255).astype('u1')).save(f'{O}/gok.jpg',quality=88);i=np.unravel_index(p.sum(2).argmax(),(h,w));print('gunes uv',i[1]/w,1-i[0]/h)
# ağaç sprite'ları
for o in list(bpy.data.objects):
    if o.name not in('kam','tree_small_02_LOD1','island_tree_02_LOD1','jacaranda_tree_LOD1','searsia_lucida_a_LOD1'):bpy.data.objects.remove(o)
sc.world.use_nodes=True;N=sc.world.node_tree.nodes;N.clear();o_=N.new('ShaderNodeOutputWorld');b=N.new('ShaderNodeBackground');b.inputs[0].default_value=(.75,.85,1,1);b.inputs[1].default_value=.9;sc.world.node_tree.links.new(b.outputs[0],o_.inputs[0])
s=bpy.data.lights.new('s','SUN');s.energy=3.2;s.angle=.05;so=bpy.data.objects.new('s',s);so.rotation_euler=(math.radians(38),0,math.radians(-25));sc.collection.objects.link(so)
sc.render.film_transparent=True;sc.cycles.samples=24;c=sc.camera;c.data.type='ORTHO';sc.view_settings.look='None';sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
for ad,x in(('kucuk','tree_small_02_LOD1'),('zeytin','island_tree_02_LOD1'),('buyuk','jacaranda_tree_LOD1'),('cali','searsia_lucida_a_LOD1')):
    o=bpy.data.objects[x]
    if o.name not in sc.collection.objects:sc.collection.objects.link(o)
    v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);bo=max(hi[2],hi[0]-lo[0]);o.location=(-(lo[0]+hi[0])/2,0,0);c.location=(0,-60,bo/2);c.rotation_euler=(math.pi/2,0,0);c.data.ortho_scale=bo;c.data.clip_end=200
    sc.render.resolution_x=sc.render.resolution_y=1280 if ad in('kucuk','zeytin') else 768;sc.render.filepath=f'{O}/a_{ad}.png';bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o);print('AGAC',ad,round(float(bo),2))
    a=Image.open(f'{O}/a_{ad}.png');r=np.asarray(a).copy();al=r[...,3]>20
    from scipy import ndimage as nd
    ix=nd.distance_transform_edt(~al,return_distances=False,return_indices=True);r[...,:3]=r[...,:3][ix[0],ix[1]];Image.fromarray(r).resize((1024,)*2 if ad in('kucuk','zeytin') else (512,)*2,Image.LANCZOS).save(f'{O}/a_{ad}.webp',quality=82,exact=True);os.remove(f'{O}/a_{ad}.png')
