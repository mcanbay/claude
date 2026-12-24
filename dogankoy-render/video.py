"""python video.py sahne.blend VARLIK CIKTI sahneler GENISLIK ORNEK [adim]
Her 'adim' karede bir gerçek render (renk+derinlik EXR). Aradaki kareleri ara_kare.py derinlikten üretir. Var olan kareyi atlar."""
import sys,os,math,time;import bpy
A=sys.argv[:];sys.argv=A[:1]+A[1:4]+['x',A[5],A[6]]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import render as rr
from mathutils import Vector
FPS=24
# ad: (süre sn, ışık, [(konum,hedef,lens)...])  Catmull-Rom ile yumuşak yol
C={'a_drone':(8,'gunduz',[((-40,92,62),(60,181,2),32),((8,100,48),(66,181,4),32),((62,106,38),(70,181,5),32),((112,118,31),(76,181,5),32)]),
 'b_cadde':(6,'ikindi',[((10,152.5,3),(40,176,8),26),((26,154,3.4),(56,178,8),26),((44,155.5,4),(72,180,8),26)]),
 'c_havuz':(6,'gunduz',[((72.9,168.8,7.5),(64,184,3.5),22),((71.6,172.6,3.6),(63,186,4),22),((67.6,174.0,2.2),(60.5,190,5.5),22)]),
 'd_ticari':(5,'ikindi',[((150,162,4),(104,180,4),26),((141,160,3.4),(98,180,5),26),((128,158,3),(90,180,6.5),26)]),
 'e_gece':(8,'gece',[((134,150,3),(92,180,7),27),((120,143,9),(80,180,7),27),((98,132,18),(70,181,6),27),((70,122,27),(64,181,5),28)])}
def cr(P,t):
    n=len(P)-1;x=min(t*n,n-1e-6);i=int(x);u=x-i;g=lambda j:P[max(0,min(n,j))];a,b,c,d=map(Vector,(g(i-1),g(i),g(i+1),g(i+2)))
    return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
sc=rr.sc;W=int(A[5]);sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.cycles.samples=int(A[6]);sc.render.use_persistent_data=True;sc.cycles.use_animated_seed=True
im=sc.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='32';im.exr_codec='ZIP';sc.view_layers[0].use_pass_z=True;sc.view_layers[0].pass_alpha_threshold=0;ad_=int(A[7]) if len(A)>7 else 1
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.adaptive_threshold=.05
def poz(ad,f):
    s,i,Y=C[ad];n=s*FPS;t=f/(n-1);t=t*.8+.2*(t*t*(3-2*t));return cr([y[0] for y in Y],t),cr([y[1] for y in Y],t),Y[0][2]
if __name__=='__main__':
  for ad in A[4].split(','):
      s,i,Y=C[ad];rr.dunya(i);bpy.data.collections['OT'].hide_render=ad in('a_drone','e_gece');os.makedirs(f'{A[3]}/{ad}',exist_ok=True);n=s*FPS
      for f in sorted({*range(0,n,ad_),n-1}):
          fn=os.path.abspath(f'{A[3]}/{ad}/{f:04d}.exr')
          if os.path.exists(fn):continue
          p,h,_=poz(ad,f);oh=bpy.data.collections['OT'].hide_render;rr.kamera(p,h,Y[0][2]);bpy.data.collections['OT'].hide_render=oh
          sc.frame_set(f);z=time.time();sc.render.filepath=fn;bpy.ops.render.render(write_still=True);print('KARE',ad,f,round(time.time()-z,1),flush=True)
