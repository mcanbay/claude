"""İki vaziyetin DXF çıktısı: ITRF96 / TM30 koordinatlı, metre, katmanlı."""
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from pafta import *
def yazdir(z,ad):
    d=ezdxf.new('R2010',setup=True); d.units=ezdxf.units.M; m=d.modelspace()
    KT={'PARSEL':1,'CEKME_3_5_10':5,'CEKME_9KAT_5.50':140,'YOL_SEMATIK':8,'ZEMIN_KUTLE':7,'ZEMIN_DUKKAN':30,'ZEMIN_YAZI':30,'ZEMIN_GECIT':9,'ZEMIN_ORTAK':9,'AVLU':40,'ACIK_OTOPARK':92,'KONUT_BLOK':4,'KAT_DAIRE':4,'KAT_ODA':3,'KAT_CEKIRDEK':6,'KAT_BALKON':150,'KAT_YAZI':4,'BODRUM_SINIR':2,'BODRUM_YOL':8,'BODRUM_PARK':92,'BODRUM_ODA':32,'BODRUM_CEKIRDEK':6,'BODRUM_YAZI':32,'RAMPA':252,'AGAC':94}
    for k,c in KT.items(): d.layers.add(k,color=c)
    d.styles.add('TR',font='arial.ttf')
    o=lambda p:(p[0]+OFS[0],p[1]+OFS[1])
    def C_(g,k):
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon' or q.area<.01: continue
            for r in [q.exterior]+list(q.interiors): m.add_lwpolyline([o(p) for p in list(r.coords)[:-1]],close=True,dxfattribs={'layer':k})
    def Y(x,y,t,k,h=.5,a=0): 
        for i,s in enumerate(t.split('\n')): m.add_text(s,height=h,rotation=a,dxfattribs={'layer':k,'style':'TR'}).set_placement(o((x,y-i*h*1.5)),align=TA.MIDDLE_CENTER)
    C_(PARSEL,'PARSEL'); C_(Y3,'CEKME_3_5_10'); C_(Y55,'CEKME_9KAT_5.50')
    for g in (YC,YS,YN): C_(g.difference(PARSEL),'YOL_SEMATIK')
    Z,ar=zemin(z); C_(Z,'ZEMIN_KUTLE'); C_(ar,'ZEMIN_ORTAK'); C_(z['gecit'],'ZEMIN_GECIT')
    for a,g in z['dk']: C_(g,'ZEMIN_DUKKAN'); Y(g.centroid.x,g.centroid.y,f'{a}\n{tr(g.area,1)} m2','ZEMIN_YAZI')
    if z['avlu'] is not None: C_(z['avlu'],'AVLU')
    for g in z['yer']: C_(g,'ACIK_OTOPARK')
    X,v0=z['X'],z['v0']; C_(z['T'],'KONUT_BLOK')
    for a,b in MERD+[ASNS]: C_(kutu(X-DER,v0+a,X-DD-KOR,v0+b),'KAT_CEKIRDEK')
    for e in daireler(z['mod']):
        t,a0,a1,yn=e; w=a1-a0; ay=aynali(e,z)
        C_(kutu(X-DD,v0+a0,X,v0+a1) if yn=='D' else kutu(X-DER,v0+a0,X-DER+DB,v0+a1),'KAT_DAIRE')
        for ad_,p,q,r,s in ODA[t]['o']:
            if ay: p,r=w-r,w-p
            g=kutu(X-s,v0+a0+p,X-q,v0+a0+r) if yn=='D' else kutu(X-DER+q,v0+a0+p,X-DER+s,v0+a0+r); C_(g.intersection(z['T'].buffer(-.25,join_style=2)),'KAT_ODA')
        cx=X-DD/2 if yn=='D' else X-DER+DB/2; Y(*uv(cx,v0+(a0+a1)/2),f'{TIP[t][0]}\n{tr(alan(e),1)} m2','KAT_YAZI',.35)
    for g,_,_ in balkonlar(z): C_(g,'KAT_BALKON')
    b=z['bd']; C_(b['B'],'BODRUM_SINIR'); C_(b['yol'],'BODRUM_YOL')
    for i,g in enumerate(b['park'],1): C_(g,'BODRUM_PARK'); Y(g.centroid.x,g.centroid.y,str(i),'BODRUM_YAZI',.4)
    for g in b['cek']: C_(g,'BODRUM_CEKIRDEK')
    for a,g in b['oda']: C_(g,'BODRUM_ODA'); c=g.representative_point(); Y(c.x,c.y,a,'BODRUM_YAZI')
    C_(RS,'RAMPA'); C_(RE,'RAMPA')
    for x,y in z['agac']: m.add_circle(o((x,y)),1.7,dxfattribs={'layer':'AGAC'})
    au=d.audit(); assert not au.errors,au.errors
    d.saveas(ad); print(ad,len(m))
for z in (V1,V2):
    z['bd']=bodrum_tam(z); f,a=plt.subplots(); a.olc=300; bahce(z,a); plt.close(f)
yazdir(V1,'4632-9-vaziyet-1.dxf'); yazdir(V2,'4632-9-vaziyet-2.dxf')
