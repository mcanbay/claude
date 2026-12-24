"""python render.py sahne.blend VARLIK CIKTI_KLASORU kare1,kare2 GENISLIK ORNEK"""
import bpy,sys,os,math,numpy as np,time
from mathutils import Vector
B,VK,OUT,KL,W,SPP=sys.argv[1:7];W=int(W);SPP=int(SPP)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B));sc=bpy.context.scene;k=sc.camera;c=k.data;Mt=bpy.data.materials
# ışık kurguları: hdri, güneş azimutu (derece, x=doğu y=kuzey), dünya gücü, pozlama, gece ışığı çarpanı
IS={'gunduz':('kloofendal_48d_partly_cloudy_puresky',-118,1.0,.35,0),'ogle':('kloofendal_48d_partly_cloudy_puresky',-62,1.0,.2,0),
 'kuzey':('kloofendal_48d_partly_cloudy_puresky',-165,1.0,.5,0),'ic':('kloofendal_48d_partly_cloudy_puresky',-135,1.0,1.9,0),
 'ikindi':('qwantani_late_afternoon_puresky',-142,1.0,.35,0),'aksam':('evening_road_01_puresky',148,.32,1.0,.9),'gece':('qwantani_dusk_2_puresky',165,.13,1.0,.8)}
# kare: konum, hedef, lens, ışık, (dikey kaydırma: None=normal, sayı=iki noktalı mimari perspektif)
KR={'01_kus_bakisi':((-8,118,52),(66,181,4),34,'gunduz',None),'02_cadde':((14,151.6,1.9),(50,181,1.9),24,'ikindi',.17),'03_havuz':((73.3,172.3,2.1),(61.5,184.5,2.1),19,'gunduz',.15),
 '04_ticari_kose':((139.5,165.5,1.9),(103,182,1.9),24,'ikindi',.13),'05_giris':((60.8,157.0,1.7),(63.8,175,1.7),24,'gunduz',.14),'06_aksam_genel':((141,134,19),(74,181,8.5),30,'aksam',None),
 '07_gece_havuz':((72.6,174.0,2.0),(60.5,184,2.0),18,'gece',.16),'08_gece_cadde':((123,156.8,1.8),(88,180,1.8),25,'gece',.15),'09_ust':((78.4,177.05,165),(78.4,177.1,0),38,'ogle',None),
 '10_kuzey':((112,226,17),(58,182,7),30,'kuzey',None),'11_bahce':((23.5,168.0,1.7),(52,180,1.7),22,'ikindi',.16),'12_kus_dogu':((172,146,46),(74,181,3),36,'ikindi',None),
 '13_salon':((83.0,183.2,15.35),(78.6,180.1,15.35),17,'ic',-.03)}
_a={}
def dunya(ad):
    h,az,g,poz,ge=IS[ad];w=sc.world;N,L=w.node_tree.nodes,w.node_tree.links;N.clear()
    im=bpy.data.images.load(f'{os.path.abspath(VK)}/hdri/{h}.hdr',check_existing=True)
    if h not in _a:
        p=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(p);p=p.reshape(im.size[1],im.size[0],4)[...,:3].sum(2)[:, :];i=np.unravel_index(p.argmax(),p.shape);u=(i[1]+.5)/im.size[0];t=2*math.pi*(u-.5);_a[h]=-t;print(h,'gunes yuksekligi',round((i[0]/im.size[1]-.5)*180,1),'tepe',p.max())
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,_a[h]-math.radians(az));e=N.new('ShaderNodeTexEnvironment');e.image=im;b=N.new('ShaderNodeBackground');b.inputs[1].default_value=g;o=N.new('ShaderNodeOutputWorld')
    L.new(tc.outputs['Generated'],mp.inputs[0]);L.new(mp.outputs[0],e.inputs[0]);L.new(e.outputs[0],b.inputs[0]);L.new(b.outputs[0],o.inputs[0]);sc.view_settings.exposure=poz
    bpy.data.collections['GECE'].hide_render=ge==0
    for x in bpy.data.collections['GECE'].objects:
        if 'e0' not in x:x['e0']=x.data.energy
        x.data.energy=x['e0']*ge
    for m,s in(('led',5),('bollard',14)):
        q=Mt[m].node_tree.nodes['Principled BSDF'];q.inputs['Emission Color'].default_value=(1,.68,.36,1);q.inputs['Emission Strength'].default_value=s*ge
    for m,s in(('boya_beyaz',0),('far',0),('stop',0)):pass
def kamera(p,t,f,ky=None):
    k.location=p;d=Vector(t)-Vector(p)
    k.rotation_euler=d.to_track_quat('-Z','Y').to_euler();c.lens=f;c.shift_y=ky or 0;bpy.data.collections['OT'].hide_render=p[2]>12
if __name__=='__main__':
    sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.cycles.samples=SPP;sc.render.use_persistent_data=True;os.makedirs(OUT,exist_ok=True)
    for ad in(KR if KL=='hepsi' else [x for x in KR if any(x.startswith(q) for q in KL.split(','))]):
        p,t,f,i,ky=KR[ad];dunya(i);kamera(p,t,f,ky);z=time.time();sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.abspath(f'{OUT}/{ad}.png');bpy.ops.render.render(write_still=True);print('SURE',ad,round(time.time()-z,1),flush=True)
