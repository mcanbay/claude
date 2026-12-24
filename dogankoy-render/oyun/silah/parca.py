# Silah modelleme yardımcıları. Ölçü mm; x namlu yönü, y sol, z yukarı, z=0 namlu ekseni. Kaydederken metreye çevrilir.
import bpy, bmesh, math
from mathutils import Vector, Matrix
OBJ=[]
def ekle(bm,ad,mal,parca='govde',yuv=0,seg=2,puruz=35):
    me=bpy.data.meshes.new(ad);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o['mal']=mal;o['parca']=parca
    if yuv:
        m=o.modifiers.new('b','BEVEL');m.width=yuv;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(28);m.harden_normals=False;m.use_clamp_overlap=True
    o['puruz']=puruz;OBJ.append(o);return o
def profil(P,g,mal,yuv=1,y=0,parca='govde',seg=2,ad='profil'):
    """xz düzleminde kapalı çokgen, y yönünde g kalınlık."""
    bm=bmesh.new();a=[bm.verts.new((x,y-g/2,z)) for x,z in P];b=[bm.verts.new((x,y+g/2,z)) for x,z in P];n=len(P)
    bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    return ekle(bm,ad,mal,parca,yuv,seg)
def kutu(x0,x1,y0,y1,z0,z1,mal,yuv=.8,parca='govde',seg=2):
    return profil([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y1-y0,mal,yuv,(y0+y1)/2,parca,seg,'kutu')
def boru(p0,p1,r,mal,r1=None,yuv=.6,n=32,parca='govde',ic=0):
    """p0'dan p1'e silindir; ic>0 ise p1 ucu oyuk."""
    p0,p1=Vector(p0),Vector(p1);d=(p1-p0);l=d.length;q=d.to_track_quat('Z','Y').to_matrix().to_4x4();bm=bmesh.new();r1=r if r1 is None else r1
    hal=lambda rr,z:[bm.verts.new(Matrix.Translation(p0)@q@Vector((rr*math.cos(2*math.pi*i/n),rr*math.sin(2*math.pi*i/n),z))) for i in range(n)]
    L=[hal(r,0),hal(r1,l)]
    if ic:L+=[hal(ic,l),hal(ic,l-min(40,l*.8))]
    bm.faces.new(L[0][::-1]);bm.faces.new(L[-1])
    for a,b in zip(L,L[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    return ekle(bm,'boru',mal,parca,yuv)
def torna(E,z,mal,y=0,n=40,yuv=0,parca='govde'):
    """x ekseni boyunca (x,r) profili döndürür; r=0 uçları kapatır."""
    bm=bmesh.new();L=[]
    for x,r in E:L.append([bm.verts.new((x,y+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n))) for i in range(n)])
    bm.faces.new(L[0]);bm.faces.new(L[-1][::-1])
    for a,b in zip(L,L[1:]):
        for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    return ekle(bm,'torna',mal,parca,yuv)
def kesit(K,mal,yuv=0,n=40,ara=5,parca='govde',y=0,bicim=None):
    """K: (cx,cz,aci,h,w,us) kesitleri. aci: kesitin 'yukarı' ekseninin xz açısı (derece); h,w yarı ölçü; us süper elips üssü."""
    def cr(a,b,c,d,t):return tuple(.5*((2*q)+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,d))
    S=[]
    for i in range(len(K)-1):
        a,b,c,d=K[max(0,i-1)],K[i],K[i+1],K[min(len(K)-1,i+2)]
        S+=[cr(a,b,c,d,j/ara) for j in range(ara)]
    S.append(K[-1]);bm=bmesh.new();L=[]
    for si,(cx,cz,ac,h,w,us) in enumerate(S):
        u=Vector((math.cos(math.radians(ac)),0,math.sin(math.radians(ac))));R=[]
        for i in range(n):
            t=2*math.pi*(i+.5)/n;c,s=math.cos(t),math.sin(t);k=lambda v:math.copysign(abs(v)**(2/us),v);f=bicim(si/(len(S)-1),t) if bicim else 1
            R.append(bm.verts.new(Vector((cx,y,cz))+u*(h*k(s)*f)+Vector((0,w*k(c)*f,0))))
        L.append(R)
    bm.faces.new(L[0]);bm.faces.new(L[-1][::-1])
    for a,b in zip(L,L[1:]):
        for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    return ekle(bm,'kesit',mal,parca,yuv)
def serit(P,g,k,mal,parca='govde',yuv=.4,y=0):
    """xz yolunu izleyen k kalınlığında, y yönünde g genişlikte şerit."""
    P=[Vector((x,z)) for x,z in P];A=[];B=[]
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();nr=Vector((-t.y,t.x));A.append(p+nr*k/2);B.append(p-nr*k/2)
    return profil([tuple(v) for v in A+B[::-1]],g,mal,yuv,y,parca)
def oy(o,kesen):
    """kesen nesneyi o'dan çıkarır."""
    bpy.context.view_layer.update();m=o.modifiers.new('k','BOOLEAN');m.object=kesen;m.operation='DIFFERENCE';m.solver='EXACT'
    if o.modifiers[0].type=='BEVEL':o.modifiers.move(len(o.modifiers)-1,0)
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]):bpy.ops.object.modifier_apply(modifier='k')
    OBJ.remove(kesen);bpy.data.objects.remove(kesen);return o
def yuvarla(P,r,n=5):
    """çokgenin köşelerini r yarıçapla yumuşatır."""
    Q=[];L=[Vector(p) for p in P]
    for i,p in enumerate(L):
        a,b=L[i-1],L[(i+1)%len(L)];da,db=(a-p),(b-p);k=min(r,da.length*.45,db.length*.45);s,e=p+da.normalized()*k,p+db.normalized()*k
        Q+=[tuple(s*(1-t)**2+p*2*t*(1-t)+e*t*t) for t in [j/n for j in range(n+1)]]
    return Q
def percin(x,z,g,mal='celik',r=3.2):
    for s in(1,-1):boru((x,s*(g-1),z),(x,s*(g+1.1),z),r,mal,r*.75,.5,14)
def vida(x,z,y,mal='celik',r=4,s=1):
    o=boru((x,y-s*2,z),(x,y+s*1,z),r,mal,None,.4,20);oy(o,kutu(x-r-1,x+r+1,y+s*.2-(.9 if s<0 else 0),y+s*.2+(.9 if s>0 else 0)+.6,z-.6,z+.6,mal,0));return o
def sarjor(xb,zb,R,boy,der,gen,mal,kaburga,aci0=0,parca='sarjor',taban=5):
    """öne kıvrılan şarjör: merkez çizgisi R yarıçaplı yay."""
    bm=bmesh.new();N=34;S=[];
    nk=len(kaburga);pr=[]
    for u,d in kaburga:pr.append((u,d))
    for i in range(N+1):
        t=i/N*boy/R+math.radians(aci0);c=Vector((xb+R*(math.cos(math.radians(aci0))-math.cos(t)),0,zb-R*(math.sin(t)-math.sin(math.radians(aci0)))));u=Vector((math.cos(t),0,math.sin(t)))
        hal=[bm.verts.new(c+u*(a*der/2)+Vector((0,gen/2*b,0))) for a,b in pr]+[bm.verts.new(c+u*(a*der/2)-Vector((0,gen/2*b,0))) for a,b in pr[::-1]];S.append(hal)
    n=len(S[0]);bm.faces.new(S[0]);bm.faces.new(S[-1][::-1])
    for a,b in zip(S,S[1:]):
        for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    ekle(bm,'sarjor',mal,parca,.5)
    t=boy/R+math.radians(aci0);c=Vector((xb+R*(math.cos(math.radians(aci0))-math.cos(t)),zb-R*(math.sin(t)-math.sin(math.radians(aci0)))));u=Vector((math.cos(t),math.sin(t)));v=Vector((math.sin(t),-math.cos(t)))
    d=der/2+2.5;P=[c+u*d-v*1,c+u*d+v*taban,c-u*d+v*taban,c-u*d-v*1];return profil([tuple(p) for p in P],gen+3,mal,1.2,0,parca)
