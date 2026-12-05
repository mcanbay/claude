// index.html'deki 3B sahneden kutle_modeli.obj (Y yukarı) ve modeller/kutle.dae (Z yukarı, Google Earth) üretir.
// Kullanım: node disa_aktar.js <three r128 klasörü>   (three.min.js, OrbitControls.js, OBJExporter.js, ColladaExporter.js)
// Gerekenler: npm'den playwright ve kurulu Chromium.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const L=path.resolve(process.argv[2]||'three');const here=__dirname;
  const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await b.newPage({viewport:{width:800,height:600}});
  await p.route(/^https?:/,r=>{const u=r.request().url();
    for(const f of ['three.min.js','OrbitControls.js'])if(u.endsWith('/'+f))return r.fulfill({path:path.join(L,f),contentType:'application/javascript'});
    return r.abort()});
  p.on('pageerror',e=>console.log('HATA',e.message));
  await p.goto('file://'+path.join(here,'index.html'));
  await p.waitForFunction(()=>window.__model&&window.__model.tower.children.length>0);
  await p.addScriptTag({path:path.join(L,'OBJExporter.js')});
  await p.addScriptTag({path:path.join(L,'ColladaExporter.js')});
  const out=await p.evaluate(()=>{
    const m=window.__model,T=m.THREE;let k=0;
    const bake=(zUp)=>{
      const g=new T.Group(),R=new T.Matrix4().makeRotationX(Math.PI/2),cache=new Map();
      const lam=mt=>{if(Array.isArray(mt))return mt.map(lam);if(!cache.has(mt))cache.set(mt,new T.MeshLambertMaterial({color:mt.color.clone()}));return cache.get(mt)};
      const add=(o,prefix)=>{o.updateWorldMatrix(true,false);const geo=o.geometry.clone().applyMatrix4(o.matrixWorld);if(zUp)geo.applyMatrix4(R);
        const c=new T.Mesh(geo,zUp?lam(o.material):o.material);c.name=o.name||(prefix+'_'+(k++));g.add(c)};
      [m.podium,m.tower].forEach(s=>s.traverse(o=>{if(o.isMesh)add(o,'detay')}));
      m.site.traverse(o=>{if(o.isMesh&&o.geometry.type!=='PlaneGeometry'&&o.geometry.type!=='ShapeGeometry')add(o,'peyzaj')});
      return g;
    };
    k=0;const obj='# Odunluk 4632 ada 9 parsel - kutle modeli\n# birim: metre, Y yukari, X dogu, -Z kuzey\n'+new T.OBJExporter().parse(bake(false));
    k=0;let dae=new T.ColladaExporter().parse(bake(true),null,{author:'kutle-modeli'}).data;
    dae=dae.replace('<up_axis>Y_UP</up_axis>','<unit name="meter" meter="1"/><up_axis>Z_UP</up_axis>');
    return {obj,dae};
  });
  fs.writeFileSync(path.join(here,'kutle_modeli.obj'),out.obj);
  fs.mkdirSync(path.join(here,'modeller'),{recursive:true});
  fs.writeFileSync(path.join(here,'modeller','kutle.dae'),out.dae);
  console.log('OBJ',out.obj.length,'bayt, DAE',out.dae.length,'bayt');
  await b.close();
})();
