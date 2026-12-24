"""Poly Haven (CC0) doku / HDRI / model indirir. python varlik_indir.py HEDEF"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
H=sys.argv[1]
TEX='japanese_cedar_planks synthetic_wood oak_wood_planks brick_pavement_02 red_brick_pavers rectangular_paving asphalt_04 leafy_grass gravel_floor_02 white_plaster_02 laminate_floor_02 concrete_pavers_02 fine_grained_wood'.split()
MOD='jacaranda_tree tree_small_02 island_tree_02 searsia_lucida shrub_04 didelta_spinosa periwinkle_plant grass_medium_01 grass_bermuda_01 outdoor_table_chair_set_01 modern_arm_chair_01 modern_coffee_table_01 potted_plant_01 modern_ceiling_lamp_01 modular_street_seating mid_century_lounge_chair'.split()
HDR='kloofendal_48d_partly_cloudy_puresky qwantani_late_afternoon_puresky kloppenheim_06_puresky evening_road_01_puresky qwantani_dusk_2_puresky belfast_sunset_puresky'.split()
def J(k): return json.loads(subprocess.run(['curl','-sf','--retry','3',f'https://api.polyhaven.com/files/{k}'],capture_output=True).stdout)
def al(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    r=subprocess.run(['curl','-sf','--retry','3','-o',p+'.part',u]); 
    if r.returncode: print('HATA',u); return
    os.rename(p+'.part',p)
def isler(a):
    t,k=a;j=J(k)
    if t=='t':
        o=[]
        for ad,s in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
            if ad in j: o.append((j[ad]['2k']['jpg']['url'],f'{H}/tex/{k}_{s}.jpg'))
        return o
    if t=='h': return [(j['hdri']['4k']['hdr']['url'],f'{H}/hdri/{k}.hdr')]
    b=j['blend']; r='1k' if '1k' in b else min(b); f=b[r]['blend']
    return [(f['url'],f'{H}/mod/{k}/{k}.blend')]+[(v['url'],f'{H}/mod/{k}/{p}') for p,v in f.get('include',{}).items()]
with ThreadPoolExecutor(12) as p:
    L=[x for l in p.map(isler,[('t',k) for k in TEX]+[('m',k) for k in MOD]+[('h',k) for k in HDR]) for x in l]
    print(len(L),'dosya'); list(p.map(lambda x:al(*x),L))
