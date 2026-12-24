# Malzemeler: aşınmış kenar, çizik, kir. Hepsi dokuya pişirilir (bkz. pisir.py).
import bpy
PH='/tmp/claude-0/s/622240492027/scratchpad/slh/ph/'
# renk, kenar rengi, metal, pürüz, kenar pürüzü, aşınma, kabartma ölçeği, kabartma gücü
M={'celik':((.030,.031,.034),(.30,.29,.28),1,.40,.30,.95,900,.10),'fosfat':((.035,.036,.036),(.26,.25,.24),1,.52,.34,.7,1500,.14),'parlak':((.36,.35,.34),(.55,.54,.52),1,.30,.22,.5,1200,.06),
 'koyu':((.004,.004,.004),(.01,.01,.01),0,.9,.9,0,900,0),'polimer':((.014,.014,.015),(.05,.05,.05),0,.56,.42,.5,2600,.30),'kaucuk':((.012,.012,.012),(.03,.03,.03),0,.85,.8,.3,1800,.35),
 'bakalit':((.052,.013,.007),(.17,.06,.03),0,.34,.45,.6,700,.05),'pirinc':((.62,.40,.14),(.80,.60,.28),1,.28,.2,.5,900,.05),'kirmizi':((.42,.018,.012),(.55,.06,.04),0,.42,.5,.4,1200,.08),'beyaz':((.8,.8,.8),(.8,.8,.8),0,.5,.5,0,900,0),
 'ahsap':(None,(.36,.17,.075),0,.38,.62,.55,500,.10),
 'eldiven':((.022,.022,.021),(.06,.058,.052),0,.86,.8,.5,2400,.55),'deri':((.034,.029,.024),(.10,.08,.06),0,.62,.5,.6,1100,.35),'kumas':((.030,.050,.082),(.09,.13,.19),0,.95,.95,.35,1900,.6)}
def yap(ad,olc=1.0,cikis='renk'):
    renk,kr,met,pz,kpz,as_,ks,kg=M[ad];m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    tc=N('ShaderNodeTexCoord').outputs['Object']
    def gur(s,d=6,r=.6,v=None):
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;L(v or tc,n.inputs['Vector']);return n.outputs[0]
    def mat(op,a,b=None,c=None):
        n=N('ShaderNodeMath');n.operation=op
        for i,x in enumerate((a,b,c)):
            if x is None:continue
            if isinstance(x,(int,float)):n.inputs[i].default_value=x
            else:L(x,n.inputs[i])
        return n.outputs[0]
    def ara(x,a,b,c=0.,d=1.):
        n=N('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L(x,n.inputs[0])
        for i,q in enumerate((a,b,c,d)):n.inputs[i+1].default_value=q
        return n.outputs[0]
    def kar(f,a,b,tip='MIX'):
        n=N('ShaderNodeMix');n.data_type='RGBA';n.blend_type=tip
        for i,x in((0,f),(6,a),(7,b)):
            if hasattr(x,'is_output'):L(x,n.inputs[i])
            elif i:n.inputs[i].default_value=(*x,1)
            else:n.inputs[0].default_value=x
        return n.outputs[2]
    bv=N('ShaderNodeBevel');bv.samples=8;bv.inputs['Radius'].default_value=.0011
    ge=N('ShaderNodeNewGeometry');dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(bv.outputs[0],dt.inputs[0]);L(ge.outputs['Normal'],dt.inputs[1])
    kenar=ara(mat('SUBTRACT',1,dt.outputs['Value']),.004,.075)
    lek=gur(38,8,.68);ince=gur(420,5,.7)
    # uzunlamasına çizikler
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,240,240);mp.inputs['Rotation'].default_value=(0,.5,.35);L(tc,mp.inputs[0]);ciz=ara(gur(7,3,.5,mp.outputs[0]),.685,.73)
    asn=mat('MULTIPLY',mat('MINIMUM',mat('ADD',mat('MULTIPLY',kenar,ara(lek,.40,.60)),mat('MULTIPLY',ciz,ara(lek,.52,.66,0,.55))),1),as_)
    ao=N('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=.012;kir=ara(ao.outputs['AO'],.25,.95)
    if ad=='ahsap':
        im=N('ShaderNodeTexImage');im.image=bpy.data.images.load(PH+'rosewood_veneer1.jpg',check_existing=True);im.projection='BOX';im.projection_blend=.25
        ma=N('ShaderNodeMapping');ma.inputs['Scale'].default_value=(3.2,3.2,3.2);ma.inputs['Rotation'].default_value=(1.5708,0,1.5708);L(tc,ma.inputs[0]);L(ma.outputs[0],im.inputs[0])
        bw=N('ShaderNodeRGBToBW');L(im.outputs[0],bw.inputs[0])
        mw=N('ShaderNodeMapping');mw.inputs['Scale'].default_value=(3.5,46,46);L(tc,mw.inputs[0]);dm=N('ShaderNodeTexNoise');dm.inputs['Scale'].default_value=1;dm.inputs['Detail'].default_value=7;dm.inputs['Roughness'].default_value=.62;dm.inputs['Distortion'].default_value=1.4;L(mw.outputs[0],dm.inputs['Vector'])
        mk=mat('ADD',mat('MULTIPLY',ara(dm.outputs[0],.3,.72),.72),mat('MULTIPLY',ara(bw.outputs[0],.02,.4),.28))
        cr=N('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.08;e[0].color=(.040,.009,.004,1);e[1].position=.9;e[1].color=(.46,.17,.052,1);x=e.new(.42);x.color=(.17,.043,.013,1);x=e.new(.66);x.color=(.31,.090,.025,1);L(mk,cr.inputs[0])
        # katmanlı kontrplak çizgileri
        w=N('ShaderNodeTexWave');w.bands_direction='Y';w.inputs['Scale'].default_value=95;w.inputs['Distortion'].default_value=.8;L(tc,w.inputs['Vector']);taban=kar(ara(w.outputs[1],.3,.9,0,.30),cr.outputs[0],(.11,.028,.010));taban=kar(ara(lek,.35,.7,0,.35),taban,(.12,.035,.012));kab=bw.outputs[0]
    elif ad in('kumas','kaskkumas'):
        taban=kar(ara(gur(26,2,.5),.47,.52),renk,tuple(v*.45 for v in renk));taban=kar(ara(gur(31,2,.5,None),.58,.62,0,.8),taban,(.075,.095,.12));kab=None
    else:taban=kar(ara(lek,.3,.75,0,.55),renk,tuple(v*1.7 for v in renk));kab=None
    c=kar(asn,taban,kr);c=kar(mat('SUBTRACT',1,mat('ADD',mat('MULTIPLY',kir,.6),.4)),c,(.004,.0035,.003))
    ruz=mat('ADD',mat('ADD',mat('MULTIPLY',asn,kpz-pz),pz),mat('MULTIPLY',mat('SUBTRACT',lek,.5),.34));ruz=mat('ADD',ruz,mat('MULTIPLY',mat('SUBTRACT',1,kir),.25))
    b=N('ShaderNodeBump');b.inputs['Strength'].default_value=kg;b.inputs['Distance'].default_value=.0006
    if ad in('kumas','kaskkumas','eldiven','maske','yelek','canta'):
        v1=N('ShaderNodeTexWave');v1.inputs['Scale'].default_value=190;v1.bands_direction='X';v2=N('ShaderNodeTexWave');v2.inputs['Scale'].default_value=190;v2.bands_direction='Z';L(tc,v1.inputs['Vector']);L(tc,v2.inputs['Vector']);yk=mat('ADD',mat('MULTIPLY',v1.outputs[1],v2.outputs[1]),mat('MULTIPLY',ince,.5))
    else:yk=mat('ADD',mat('MULTIPLY',gur(ks,4,.6),1),mat('MULTIPLY',ciz,-1.2*as_))
    if kab:yk=mat('ADD',yk,mat('MULTIPLY',kab,2.5))
    L(yk,b.inputs['Height']);L(bv.outputs[0],b.inputs['Normal'])
    o=N('ShaderNodeOutputMaterial');p=N('ShaderNodeBsdfPrincipled');L(c,p.inputs['Base Color']);L(ruz,p.inputs['Roughness']);p.inputs['Metallic'].default_value=met;L(b.outputs[0],p.inputs['Normal'])
    cb=N('ShaderNodeCombineColor');L(ao.outputs['AO'],cb.inputs[0]);L(ruz,cb.inputs[1]);cb.inputs[2].default_value=met
    er=N('ShaderNodeEmission');L(c,er.inputs[0]);er.name='E_renk';eo=N('ShaderNodeEmission');L(cb.outputs[0],eo.inputs[0]);eo.name='E_orm';p.name='BSDF';o.name='CIKIS';L(p.outputs[0],o.inputs[0]);return m
def sec(m,ne):
    t=m.node_tree;t.links.new(t.nodes[{'renk':'E_renk','orm':'E_orm','bsdf':'BSDF'}[ne]].outputs[0],t.nodes['CIKIS'].inputs[0])
