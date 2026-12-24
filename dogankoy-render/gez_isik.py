"""Örnek daireyi döşer, ışığını Cycles ile pişirir.  python gez_isik.py sahne.blend gez.npz VARLIK CIKTI C|B [boyut] [ornek]"""
import bpy,bmesh,numpy as np,sys,math,os,random,json
from mathutils import Matrix,Vector
B,G,VK,OUT,K=sys.argv[1:6];N_=int(sys.argv[6]) if len(sys.argv)>6 else 2048;SPP=int(sys.argv[7]) if len(sys.argv)>7 else 64
ARG=sys.argv[:];sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from gez_geo import D
V=D[K];F=V['F'];VK=os.path.abspath(VK);os.makedirs(OUT,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=os.path.abspath(B));sc=bpy.context.scene;random.seed(3)
lin=lambda c:tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c)
g=np.load(G);T=g['T'].astype(float);m=g['m']
# bina: kapı boşluklu dış geometriyle değiştir
BM={o.name:o.data.materials[0] for o in bpy.data.collections['BINA'].objects}
for o in list(bpy.data.collections['BINA'].objects)+list(bpy.data.collections['IC'].objects):bpy.data.objects.remove(o)
for o in list(bpy.data.objects):
    if o.name.startswith(('perde','orman_uzak','cali','ot_','cim_','cicek')):bpy.data.objects.remove(o)
def ag(ad,t,mt,uvf=None,c=None):
    n=len(t);me=bpy.data.meshes.new(ad);me.from_pydata(t.reshape(-1,3).tolist(),[],np.arange(n*3).reshape(-1,3).tolist());me.materials.append(mt)
    nr=np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])).argmax(1);p=t;uv=np.where((nr==0)[:,None,None],p[...,[1,2]],np.where((nr==1)[:,None,None],p[...,[0,2]],p[...,[0,1]]));me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f4').ravel())
    o=bpy.data.objects.new(ad,me);(c or sc.collection).objects.link(o);return o
for k in np.unique(m):
    if k in BM:ag('b_'+k,T[m==k],BM[k])
def mat(ad,c,r=.6,me=0,em=0):
    x=bpy.data.materials.new(ad);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(c),1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me
    if em:b.inputs['Emission Color'].default_value=(*lin(c),1);b.inputs['Emission Strength'].default_value=em
    return x
# kabuk: albedo web tarafında döşenir; burada yalnız ışık pişer, zıplama rengi için ortalama renk
KR=dict(zemin=(.66,.56,.45),duvar=(.93,.92,.90),tavan=(.96,.96,.955),banyo=(.84,.83,.81));KM={k:mat('kb_'+k,c,.7) for k,c in KR.items()}
t,s=g['t'+K].astype(float),g['s'+K];kab=[ag('k_'+k,t[s==k],KM[k]) for k in KR if (s==k).any()]
ESY=[]
def kutu(p,b,mt,bev=.012,rz=0,rx=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=b,verts=bm.verts)
    bev=min(bev,min(b)*.45)
    if bev>.002:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2 if bev<.03 else 3,profile=.6,affect='EDGES')
    me=bpy.data.meshes.new('e');bm.to_mesh(me);bm.free();[setattr(f,'use_smooth',bev>.02) for f in me.polygons];me.materials.append(mt);o=bpy.data.objects.new('e',me);o.location=(p[0],p[1],F+p[2]);o.rotation_euler=(rx,0,rz);sc.collection.objects.link(o);ESY.append(o);return o
def sil_(p,r,h,mt,seg=20,rot=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=h);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();[setattr(f,'use_smooth',len(f.vertices)==4) for f in me.polygons];me.materials.append(mt)
    o=bpy.data.objects.new('s',me);o.location=(p[0],p[1],F+p[2]);o.rotation_euler=rot or (0,0,0);sc.collection.objects.link(o);ESY.append(o);return o
def ph(ad,L,x,y,z=0,rz=0,s=1):
    with bpy.data.libraries.load(f'{VK}/mod/{ad}/{ad}.blend') as (a,b):b.objects=[q for q in L if q in a.objects]
    for o in b.objects:
        for q in o.modifiers[:]:o.modifiers.remove(q)
        o.location=(x,y,F+z);o.rotation_euler=(0,0,rz);o.scale=(s,)*3;sc.collection.objects.link(o);ESY.append(o)
P=dict(beyaz=mat('m1',(.93,.925,.91),.5),mese=mat('m2',(.67,.53,.39),.5),ceviz=mat('m3',(.40,.29,.21),.45),kum=mat('m4',(.76,.73,.68),.95),yesil=mat('m5',(.37,.43,.38),.95),siyah=mat('m6',(.09,.09,.095),.35),metal=mat('m7',(.70,.70,.69),.3,.6),
 mermer=mat('m8',(.86,.85,.83),.2),hali=mat('m9',(.84,.80,.73),1),yorgan=mat('m10',(.90,.88,.85),.95),mavi=mat('m11',(.36,.44,.52),.95),seramik=mat('m12',(.95,.95,.945),.15),perde=mat('m13',(.93,.915,.885),.95),ekran=mat('m14',(.03,.03,.035),.1),lamba=mat('m15',(1,.90,.76),.5,0,4),tugla=mat('m16',(.66,.45,.36),.95),yaprak=mat('m17',(.28,.40,.21),.7),ayna=mat('m18',(.72,.77,.79),.1,.2))
kb=P
def koltuk(cx,cy,rz,w=2.4,yk='yesil'):
    q=[];R=Matrix.Rotation(rz,2)
    def k(p,b,m_,bv):
        a=R@Vector(p[:2]);return kutu((cx+a.x,cy+a.y,p[2]),b,m_,bv,rz)
    k((0,0,.23),(w,.92,.26),kb['kum'],.05);k((0,.38,.52),(w,.2,.56),kb['kum'],.07);n=3 if w>2 else 2
    for i in range(n):k((-w/2+.2+(w-.4)*(i+.5)/n,-.06,.43),((w-.4)/n-.02,.76,.17),kb['kum'],.055)
    for x in(-1,1):k((x*(w/2-.1),0,.34),(.2,.92,.48),kb['kum'],.06)
    for x,c in((-w/2+.45,yk),(w/2-.45,'yorgan')):
        a=R@Vector((x,.2));kutu((cx+a.x,cy+a.y,.66),(.44,.14,.42),kb[c],.055,rz,-.25)
def sandalye(x,y,rz):
    R=Matrix.Rotation(rz,2);f=lambda a,b:(x+(R@Vector((a,b))).x,y+(R@Vector((a,b))).y)
    kutu((*f(0,0),.45),(.44,.44,.05),kb['kum'],.02,rz);kutu((*f(0,.2),.70),(.42,.04,.30),kb['mese'],.015,rz)
    for a in(-.18,.18):
        for b in(-.18,.18):kutu((*f(a,b),.22 if b<0 else .42),(.035,.035,.43 if b<0 else .84),kb['mese'],.006,rz)
def masa(x,y,w,d):
    kutu((x,y,.74),(w,d,.04),kb['mese'],.012)
    for a in(-1,1):
        for b in(-1,1):kutu((x+a*(w/2-.08),y+b*(d/2-.08),.36),(.05,.05,.72),kb['mese'],.008)
def yatak(cx,cy,rz,w,L=2.05,c='mavi'):
    R=Matrix.Rotation(rz,2);f=lambda a,b:(cx+(R@Vector((a,b))).x,cy+(R@Vector((a,b))).y)
    kutu((*f(0,0),.16),(w,L,.24),kb['mese'],.02,rz);kutu((*f(0,-.02),.38),(w-.04,L-.08,.22),kb['yorgan'],.07,rz);kutu((*f(0,L/2+.02),.55),(w+.06,.07,1.0),kb['kum'],.03,rz)
    kutu((*f(0,-.32),.455),(w+.03,L*.62,.12),kb[c],.05,rz);n=2 if w>1.2 else 1
    for i in range(n):kutu((*f((i-(n-1)/2)*w*.47,L/2-.32),.55),(w/n*.82,.42,.14),kb['yorgan'],.06,rz,.12)
def dolap(x0,x1,y0,y1,h,yon,n,c='beyaz'):
    """yon: kapakların baktığı yön (x+,x-,y+,y-)"""
    kutu(((x0+x1)/2,(y0+y1)/2,h/2+.03),(x1-x0,y1-y0,h-.06),kb[c],.004);u=(y0,y1) if yon[0]=='x' else (x0,x1);w=(u[1]-u[0])/n
    for i in range(n):
        q=u[0]+w*(i+.5);d=.012
        if yon[0]=='x':X=x1+d if yon=='x+' else x0-d;kutu((X,q,h/2+.03),(.02,w-.008,h-.1),kb[c],.003);kutu((X+(.02 if yon=='x+' else -.02),q+w*.36,h*.5),(.014,.014,min(.3,h*.3)),kb['siyah'],.003)
        else:Y=y1+d if yon=='y+' else y0-d;kutu((q,Y,h/2+.03),(w-.008,.02,h-.1),kb[c],.003);kutu((q+w*.36,Y+(.02 if yon=='y+' else -.02),h*.5),(.014,.014,min(.3,h*.3)),kb['siyah'],.003)
def sarkit(x,y,h=1.75):sil_((x,y,(2.7+h)/2+.1),.006,2.7-h-.2,kb['siyah'],6);sil_((x,y,h+.12),.16,.2,kb['siyah'],24);sil_((x,y,h+.015),.145,.015,kb['lamba'],24)
def tavanl(x,y,r=.17):sil_((x,y,2.665),r,.07,kb['lamba'],28);l=bpy.data.lights.new('t','POINT');l.energy=26;l.color=(1,.87,.72);l.shadow_soft_size=r;o=bpy.data.objects.new('t',l);o.location=(x,y,F+2.5);sc.collection.objects.link(o)
def tablo(x,y,z,w,h,ax,c):kutu((x,y,z),(.03,w,h) if ax=='x' else (w,.03,h),kb['siyah'],.004);d=.008;[kutu((x+q*d if ax=='x' else x,y if ax=='x' else y+q*d,z),(.022,w-.05,h-.05) if ax=='x' else (w-.05,.022,h-.05),kb['yorgan'],.002) for q in(-1,1)];[kutu((x+q*d*1.6 if ax=='x' else x,y if ax=='x' else y+q*d*1.6,z-h*.08),(.022,w*.5,h*.45) if ax=='x' else (w*.5,.022,h*.45),kb[c],.002) for q in(-1,1)]
def bitki(x,y,s=1):
    sil_((x,y,.2*s),.17*s,.4*s,kb['beyaz'],24);random.seed(int(x*7+y))
    for i in range(16):
        a=i*2.4;e=random.uniform(.25,.95);L=random.uniform(.5,.95)*s;kutu((x+math.cos(a)*L*.36*math.cos(e),y+math.sin(a)*L*.36*math.cos(e),.4*s+L*.5*math.sin(e)+.1),(L*.8,.11*s,.008),kb['yaprak'],.001,a).rotation_euler=(0,-e,a)
def perde(ax,k,u0,u1,z0=.03,z1=2.66):
    n=max(6,int((u1-u0)/.02));u=np.linspace(u0,u1,n);d=.03*np.sin(np.arange(n)*.02*52);v=[];f=[]
    for i in range(n):
        for z in(z0,z1):v.append((k+d[i],u[i],F+z) if ax=='x' else (u[i],k+d[i],F+z))
        if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
    me=bpy.data.meshes.new('p');me.from_pydata(v,[],f);me.materials.append(kb['perde']);[setattr(q,'use_smooth',True) for q in me.polygons];o=bpy.data.objects.new('p',me);sc.collection.objects.link(o);ESY.append(o)
def kasa(ax,x0,x1,y0,y1,ana=False,kanat=None):
    """kapı kasası + açık kanat; kanat=(yön ±1, menteşe 0/1)"""
    c=kb['ceviz'] if ana else kb['beyaz'];h=2.1;t=.035;e=.018
    if ax=='x':
        X,W=(x0+x1)/2,x1-x0+2*e
        for y in(y0+t/2,y1-t/2):kutu((X,y,h/2),(W,t,h),c,.004)
        kutu((X,(y0+y1)/2,h-t/2),(W,y1-y0,t),c,.004);kutu((X,(y0+y1)/2,.004),(x1-x0+.01,y1-y0,.008),kb['mese'],0)
        for q in(x0-e/2-.002,x1+e/2+.002):
            for y in(y0-.03,y1+.03):kutu((q,y,(h+.06)/2),(e,.07,h+.06),c,.004)
            kutu((q,(y0+y1)/2,h+.03),(e,y1-y0+.13,.07),c,.004)
    else:
        Y,W=(y0+y1)/2,y1-y0+2*e
        for x in(x0+t/2,x1-t/2):kutu((x,Y,h/2),(t,W,h),c,.004)
        kutu(((x0+x1)/2,Y,h-t/2),(x1-x0,W,t),c,.004);kutu(((x0+x1)/2,Y,.004),(x1-x0,y1-y0+.01,.008),kb['mese'],0)
        for q in(y0-e/2-.002,y1+e/2+.002):
            for x in(x0-.03,x1+.03):kutu((x,q,(h+.06)/2),(.07,e,h+.06),c,.004)
            kutu(((x0+x1)/2,q,h+.03),(x1-x0+.13,e,.07),c,.004)
    if kanat:
        s,mn=kanat;w=(y1-y0 if ax=='x' else x1-x0)-.08;kol=[]
        if ax=='x':x=(x1 if s>0 else x0)+s*(w/2+.02);y=(y1-.055 if mn else y0+.055);kutu((x,y,h/2-.01),(w,.04,h-.06),c,.004);[kutu((x+s*(w/2-.07),y+q*.045,1.02),(.12,.02,.02),kb['metal'],.004) for q in(-1,1)]
        else:y=(y1 if s>0 else y0)+s*(w/2+.02);x=(x1-.055 if mn else x0+.055);kutu((x,y,h/2-.01),(.04,w,h-.06),c,.004);[kutu((x+q*.045,y+s*(w/2-.07),1.02),(.02,.12,.02),kb['metal'],.004) for q in(-1,1)]
def tezgah(x0,x1,y0,y1,yon,n,ust=True,fir=1,evy=3):
    dolap(x0,x1,y0,y1,.86,yon,n);kutu(((x0+x1)/2,(y0+y1)/2,.885),(x1-x0+.03,y1-y0,.035),kb['mermer'],.004);w=(y1-y0)/n;fx=x1 if yon=='x+' else x0;ar=x0 if yon=='x+' else x1;sg=1 if yon=='x+' else -1
    y=y0+w*(fir+.5);kutu((fx+sg*.026,y,.45),(.012,w*.92,.56),kb['siyah'],.004);kutu(((x0+x1)/2,y,.906),(.48,.54,.008),kb['ekran'],.002)
    y=y0+w*(evy+.5);kutu(((x0+x1)/2,y,.905),(.40,.52,.007),kb['metal'],.002);kutu(((x0+x1)/2,y,.909),(.34,.46,.004),kb['siyah'],.001);sil_((ar+sg*.09,y,1.03),.012,.26,kb['metal'],10);kutu((ar+sg*.16,y,1.155),(.16,.02,.02),kb['metal'],.006)
    kutu((ar+sg*.008,(y0+y1)/2,1.17),(.012,y1-y0,.54),kb['mermer'],0)
    if ust:
        a=(ar,ar+.34) if sg>0 else (ar-.34,ar)
        for i in range(n):yy=y0+w*(i+.5);kutu(((a[0]+a[1])/2,yy,1.82),(.34,w-.006,.72),kb['mese'],.004)
for i,k in enumerate(V['kapi']):kasa(*k,ana=i==0,kanat={'C':[(-1,1),(-1,0),(1,0),(1,0),(-1,1)],'B':[(1,1),(1,1),(1,0)]}[K][i])
hal=lambda x,y,w,d,c='hali':kutu((x,y,.018),(w,d,.018),kb[c],.006)
if K=='C':
    koltuk(77.95,181.35,math.pi/2,2.3);hal(79.55,181.1,2.0,2.7);ph('modern_coffee_table_01',['modern_coffee_table_01'],79.55,181.2,.025,math.pi/2);ph('modern_arm_chair_01',['modern_arm_chair_01'],78.6,179.75,0,math.radians(150))
    dolap(82.45,82.83,179.6,181.5,.45,'x-',3,'mese');kutu((82.8,180.55,1.15),(.05,1.45,.82),kb['ekran'],.008);masa(80.35,182.85,1.5,.85)
    for x in(79.98,80.72):sandalye(x,183.32,0);sandalye(x,182.36,math.pi)
    sarkit(80.35,182.85);tavanl(79.6,180.6);tablo(78.6,183.53,1.55,.9,.6,'y','tugla');bitki(77.7,179.4,1.15);bitki(82.5,182.95,.9)
    perde('y',179.17,77.45,78.2);perde('y',179.17,82.0,82.7);perde('x',77.42,179.6,180.2);perde('x',77.42,182.45,183.0)
    tezgah(85.13,85.74,178.0,181.05,'x-',5);kutu((85.42,181.42,.95),(.62,.66,1.9),kb['metal'],.012);masa(83.45,179.75,.75,.75);sandalye(83.45,180.35,0);tavanl(84.2,180.2)
    kutu((85.6,185.1,.42),(.28,1.1,.84),kb['mese'],.01);kutu((85.735,185.1,1.5),(.02,.8,1.0),kb['ayna'],.006);tavanl(84.85,183.2,.14);tavanl(82.4,186.15,.14);tavanl(84.9,185.7,.12);tablo(82.2,185.57,1.55,.7,.5,'y','mavi')
    yatak(78.45,188.45,math.pi/2,1.6);hal(78.7,188.4,2.3,2.4)
    for y in(187.35,189.55):kutu((77.52,y,.24),(.4,.42,.46),kb['mese'],.01);sil_((77.52,y,.58),.09,.22,kb['lamba'])
    dolap(79.93,80.28,187.7,189.2,.8,'x-',3,'mese');tablo(80.28,188.45,1.5,.9,.6,'x','yesil');perde('y',189.83,77.55,78.05);perde('y',189.83,79.5,80.0);perde('x',77.42,186.75,187.0);tavanl(78.8,187.8)
    yatak(80.9,189.45,0,.95,2.0,'yesil');dolap(82.52,83.08,187.05,188.4,2.2,'x-',2);kutu((82.78,189.5,.73),(.58,1.25,.04),kb['mese'],.008);kutu((82.78,188.92,.36),(.56,.04,.7),kb['mese'],.006);kutu((82.78,190.08,.36),(.56,.04,.7),kb['mese'],.006);sandalye(82.25,189.5,math.pi/2);hal(81.7,188.6,.9,1.5,'mavi');tavanl(81.75,188.6);perde('y',190.43,82.4,82.6)
    yatak(83.7,189.45,0,.95,2.0,'tugla');dolap(85.17,85.73,187.5,189.3,2.2,'x-',3);hal(84.6,188.8,.7,1.5);tavanl(84.45,188.6);perde('y',190.43,85.2,85.5)
    kutu((82.35,185.2,.42),(1.1,.46,.5),kb['mese'],.01);kutu((82.35,185.19,.69),(1.12,.48,.05),kb['seramik'],.01);sil_((82.35,185.17,.76),.19,.11,kb['seramik'],28);sil_((82.35,185.38,.85),.014,.26,kb['metal'],10);kutu((82.35,185.43,1.55),(1.0,.02,.8),kb['ayna'],.004)
    kutu((81.1,185.05,.22),(.36,.5,.42),kb['seramik'],.09);kutu((81.1,185.34,.62),(.38,.18,.42),kb['seramik'],.03);kutu((80.0,185.13,.43),(.6,.6,.85),kb['seramik'],.02);sil_((80.0,184.82,.45),.17,.02,kb['siyah'],28,(math.pi/2,0,0))
    kutu((77.85,184.55,.04),(1.05,1.76,.07),kb['seramik'],.01);sil_((77.42,184.55,1.2),.012,1.9,kb['metal'],10);kutu((77.56,184.55,2.12),(.26,.26,.02),kb['metal'],.004);tavanl(82.2,184.5);tavanl(79.2,184.5)
else:
    koltuk(60.35,182.1,-math.pi/2,2.2,'mavi');hal(58.75,182.0,2.0,2.6);ph('modern_coffee_table_01',['modern_coffee_table_01'],58.75,182.1,.025,math.pi/2);ph('mid_century_lounge_chair',['mid_century_lounge_chair'],57.75,180.8,0,math.radians(-140+180))
    dolap(56.7,57.08,181.0,182.8,.45,'x+',3,'ceviz');kutu((56.73,181.9,1.15),(.05,1.4,.8),kb['ekran'],.008);masa(59.55,184.85,1.4,.85)
    for x in(59.2,59.9):sandalye(x,185.38,0);sandalye(x,184.32,math.pi)
    sarkit(59.55,184.85);tavanl(58.7,182.2);tablo(59.4,185.8,1.6,1.0,.65,'y','mavi');bitki(60.5,180.45,1.1);bitki(57.25,185.45,1.0)
    perde('y',180.17,57.0,57.45);perde('y',180.17,60.25,60.7);perde('x',60.76,183.55,184.0);perde('x',60.76,185.35,185.75)
    tezgah(53.79,54.4,179.2,182.3,'x+',5);kutu((56.25,181.9,.95),(.62,.66,1.9),kb['metal'],.012);masa(56.0,180.1,.75,.8);sandalye(55.4,180.1,math.pi/2);tavanl(55.2,181)
    dolap(53.79,54.36,185.1,187.3,2.3,'x+',4);kutu((56.6,185.4,.42),(.28,1.0,.84),kb['ceviz'],.01);kutu((56.765,185.4,1.5),(.02,.7,1.0),kb['ayna'],.006);tavanl(55.3,184.3,.14);tavanl(55.5,186.7,.14)
    yatak(54.3,190.1,0,.95,2.0,'yesil');kutu((56.48,189.9,.73),(.56,1.25,.04),kb['mese'],.008);[kutu((56.48,y,.36),(.54,.04,.7),kb['mese'],.006) for y in(189.32,190.48)];sandalye(55.95,189.9,math.pi/2);hal(55.3,189.4,.8,1.5,'tugla');tavanl(55.3,189.4);perde('y',191.07,54.0,54.4);perde('y',191.07,55.85,56.2)
    yatak(59.75,188.35,-math.pi/2,1.6,2.05,'tugla');hal(59.4,188.3,2.4,2.5)
    for y in(187.25,189.45):kutu((60.66,y,.24),(.4,.42,.46),kb['ceviz'],.01);sil_((60.66,y,.58),.09,.22,kb['lamba'])
    dolap(58.3,60.5,185.93,186.48,2.3,'y+',4);tablo(56.9,188.6,1.5,.9,.6,'x','yesil');tavanl(58.6,188);perde('y',190.17,57.6,58.15);perde('y',190.17,59.65,60.2)
# ışık
import importlib;sys.argv=['x',B,VK,OUT,'x','64','1']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'render.py')).read().split("bpy.ops.wm.open_mainfile",1);ns={};exec(src[0]+"sc=bpy.context.scene;k=sc.camera;c=k.data;Mt=bpy.data.materials\n"+src[1].split('\n',1)[1].split("if __name__")[0],ns)
if K:ns['VK']=VK;ns['dunya']('gunduz')
sc.view_settings.exposure=0
def birles(L,ad):
    bpy.ops.object.select_all(action='DESELECT');dg=bpy.context.evaluated_depsgraph_get()
    for o in L:o.data=o.data.copy() if o.data.users>1 else o.data;o.select_set(True)
    for o in L:
        while len(o.data.uv_layers)>1:o.data.uv_layers.remove(o.data.uv_layers[-1])
        if not o.data.uv_layers:o.data.uv_layers.new(name='UVMap')
        o.data.uv_layers[0].name='UVMap'
    bpy.context.view_layer.objects.active=L[0];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=ad;return o
def acil(o,mar):
    me=o.data;me.uv_layers.new(name='LM');me.uv_layers['LM'].active=True;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0004);bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=mar,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
kb_o=birles(kab,'KABUK');acil(kb_o,.002);es=birles(ESY,'ESYA_');acil(es,.0014);print(K,'esya yuz',len(es.data.polygons),flush=True)
sc.cycles.samples=SPP;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=5;sc.cycles.sample_clamp_indirect=4;sc.cycles.use_denoising=False;sc.render.bake.margin=6
def pisir(o,ad,renk,boy):
    im=bpy.data.images.new(ad,boy,boy,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';eski=[]
    for x in {q for q in o.data.materials if q}:
        N=x.node_tree.nodes;n=N.new('ShaderNodeTexImage');n.image=im;n.select=True;N.active=n
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE' if not renk else 'COMBINED',pass_filter={'DIRECT','INDIRECT'} if not renk else {'DIRECT','INDIRECT','COLOR','DIFFUSE','EMIT'},uv_layer='LM',use_clear=True)
    a=np.empty(boy*boy*4,'f4');im.pixels.foreach_get(a);return a.reshape(boy,boy,4)
def renkler(o):   # her üçgen köşesinin taban rengi (doğrusal), 4. kanal: kendisi ışık veriyor
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);li=np.empty(n*3,'i4');me.loop_triangles.foreach_get('loops',li);mi=np.empty(n,'i4');me.loop_triangles.foreach_get('material_index',mi);uv=np.empty(len(me.loops)*2,'f4');me.uv_layers['UVMap'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[li].reshape(-1,3,2);c=np.zeros((n,3,4),'f4')
    for i,x in enumerate(me.materials):
        q=mi==i
        if x is None or not q.any():continue
        b=next(y for y in x.node_tree.nodes if y.type=='BSDF_PRINCIPLED');k=b.inputs['Base Color'];im=None
        if k.is_linked:
            y=k.links[0].from_node
            while y.type!='TEX_IMAGE':y=next(l.links[0].from_node for l in y.inputs if l.is_linked and l.type=='RGBA')
            im=y.image;w,h=im.size;p=np.empty(w*h*4,'f4');im.pixels.foreach_get(p);p=p.reshape(h,w,4)[...,:3];f=max(1,w//256);p=p[:h//f*f,:w//f*f].reshape(h//f,f,w//f,f,3).mean((1,3));a=uv[q]%1;v=p[(a[...,1]*(h//f)).astype(int)%(h//f),(a[...,0]*(w//f)).astype(int)%(w//f)];c[q,:,:3]=np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92) if im.colorspace_settings.name=='sRGB' and not im.is_float else v
        else:c[q,:,:3]=k.default_value[:3]
        if x.name.startswith('m15'):c[q,:,3]=1
        for t in('Metallic',):
            while b.inputs[t].is_linked:x.node_tree.links.remove(b.inputs[t].links[0])
            b.inputs[t].default_value=0
    return c
import time;z=time.time();eC=renkler(es);ES=f'{OUT}/daire_{K}.npz';ESK=np.load(ES) if '--mobilya' in ARG else None
KAB=np.load(ES) if '--kabuk' in ARG else None;A=pisir(kb_o,'lk',False,N_) if ESK is None else None;print('kabuk',round(time.time()-z),flush=True);z=time.time();E=pisir(es,'le',False,N_) if KAB is None else None;print('esya',round(time.time()-z),flush=True)
def veri(o):
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);li=np.empty(n*3,'i4');me.loop_triangles.foreach_get('loops',li);mi=np.empty(n,'i4');me.loop_triangles.foreach_get('material_index',mi);vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi)
    co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);uv=np.empty(len(me.loops)*2,'f4');me.uv_layers['LM'].data.foreach_get('uv',uv);return co.reshape(-1,3)[vi[li]].reshape(-1,3,3),uv.reshape(-1,2)[li].reshape(-1,3,2),np.array([me.materials[i].name for i in mi])
a,b,c=veri(kb_o);p,q,r=veri(es);k=dict(kT=a,kU=b,kM=c,A=A[...,:3].astype('f2'),aA=A[...,3]>0) if ESK is None else {x:ESK[x] for x in('kT','kU','kM','A','aA')};k.update(dict(eT=p,eU=q,eC=eC,E=E[...,:3].astype('f2'),aE=E[...,3]>0) if KAB is None else {x:KAB[x] for x in('eT','eU','eC','E','aE')});np.savez(ES.replace('.npz','_yeni.npz'),**k);os.replace(ES.replace('.npz','_yeni.npz'),ES);print('TAMAM',len(k['kT']),len(k['eT']))
