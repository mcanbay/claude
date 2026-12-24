"""SketchUp COLLADA (.dae) -> dünya koordinatlarında (metre) malzeme bazlı üçgenler.
Kullanım: python dae_oku.py model.dae cikti.npz"""
import sys, json, numpy as np
import xml.etree.ElementTree as ET
N='{http://www.collada.org/2005/11/COLLADASchema}'
def oku(yol):
    r=ET.parse(yol).getroot(); olcek=float(r.find(f'{N}asset/{N}unit').get('meter'))
    ids={e.get('id'):e for e in r.iter() if e.get('id')}
    img={i.get('id'):i.findtext(f'{N}init_from') for i in r.iter(N+'image')}
    mats={}
    for m in r.iter(N+'material'):
        ef=ids[m.find(N+'instance_effect').get('url')[1:]]
        d={'ad':m.get('name'),'renk':None,'doku':None,'alfa':1.0}
        df=next(ef.iter(N+'diffuse'),None)
        if df is not None:
            c=df.find(N+'color')
            if c is not None: d['renk']=[float(x) for x in c.text.split()]
            if df.find(N+'texture') is not None:
                for i in ef.iter(N+'init_from'): d['doku']=img.get(i.text,i.text)
        t=next(ef.iter(N+'transparency'),None)
        if t is not None: d['alfa']=float(t.find(N+'float').text)
        mats[m.get('id')]=d
    cache={}
    def geo(gid):
        if gid in cache: return cache[gid]
        out=[]
        for me in ids[gid].iter(N+'mesh'):
            def src(sid):
                e=ids[sid]
                if e.tag==N+'vertices':
                    e=ids[next(i for i in e.findall(N+'input') if i.get('semantic')=='POSITION').get('source')[1:]]
                a=np.array(e.find(N+'float_array').text.split(),float)
                return a.reshape(-1,int(e.find(f'{N}technique_common/{N}accessor').get('stride')))
            for t in me.findall(N+'triangles'):
                p=np.array(t.find(N+'p').text.split(),int); inp=t.findall(N+'input')
                p=p.reshape(-1,max(int(i.get('offset')) for i in inp)+1); V=uv=None
                for i in inp:
                    if i.get('semantic')=='VERTEX': V=src(i.get('source')[1:])[p[:,int(i.get('offset'))]]
                    if i.get('semantic')=='TEXCOORD': uv=src(i.get('source')[1:])[p[:,int(i.get('offset'))]][:,:2]
                    if i.get('semantic')=='NORMAL': pass
                # SketchUp TEXCOORD çoğu zaman <vertices> içinde
                if uv is None:
                    ve=ids[next(i for i in inp if i.get('semantic')=='VERTEX').get('source')[1:]]
                    for i in ve.findall(N+'input'):
                        if i.get('semantic')=='TEXCOORD':
                            uv=src(i.get('source')[1:])[p[:,int(next(j for j in inp if j.get('semantic')=='VERTEX').get('offset'))]][:,:2]
                out.append((t.get('material'),V,uv if uv is not None else np.zeros((len(V),2))))
        cache[gid]=out; return out
    parca=[]; kam=[]
    def gez(n,M,yolu):
        for m in n.findall(N+'matrix'): M=M@np.array(m.text.split(),float).reshape(4,4)
        yolu=yolu+'/'+(n.get('name') or '')
        if n.find(N+'instance_camera') is not None: kam.append(M.copy())
        for g in n.findall(N+'instance_geometry'):
            b={i.get('symbol'):i.get('target')[1:] for i in g.iter(N+'instance_material')}
            for s,V,uv in geo(g.get('url')[1:]):
                W=(V@M[:3,:3].T+M[:3,3])*olcek
                if np.linalg.det(M[:3,:3])<0: W=W.reshape(-1,3,3)[:,::-1].reshape(-1,3); uv=uv.reshape(-1,3,2)[:,::-1].reshape(-1,2)
                parca.append((yolu,b.get(s),W,uv))
        for k in n.findall(N+'instance_node'): gez(ids[k.get('url')[1:]],M,yolu)
        for k in n.findall(N+'node'): gez(k,M,yolu)
    for n in next(r.iter(N+'visual_scene')).findall(N+'node'): gez(n,np.eye(4),'')
    return parca,mats,kam
if __name__=='__main__':
    p,m,k=oku(sys.argv[1]); say=[len(x[2]) for x in p]
    np.savez(sys.argv[2],V=np.concatenate([x[2] for x in p]).astype('f4'),UV=np.concatenate([x[3] for x in p]).astype('f4'),
      say=say,yol=[x[0] for x in p],mat=[x[1] or '' for x in p],mats=json.dumps(m),kam=np.array(k))
