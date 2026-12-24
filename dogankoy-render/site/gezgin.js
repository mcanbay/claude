// Doğanköy 3D görüntüleyici: model.json içindeki b64 = uint32 başlık uzunluğu + JSON başlık + int16 konumlar + uint32 indeksler
{
const $=i=>document.getElementById(i),kap=$('sahne');
const RENK={siva:'#9f9187',beyaz:'#e9e6e2',ahsap:'#6d5a4d',tavan:'#a57a55',koyu:'#37373a',sove:'#9a8d86',yol:'#6d6e6d',meydan:'#a5a3a0',asfalt:'#5b5c5e',kaldirim:'#92807c',bordur:'#b1aea7',cim:'#6f8a45',arazi:'#8c9a5f',cakil:'#b7b4b0',seramik:'#cbc3b7',havuz:'#8fd0dc',deck:'#a58c71',pirinc:'#b88f4a',led:'#efe3bb',cam:'#8fb0b8',vitrin:'#a9c0c4',su:'#2f9fbd'};
const GOR={'Genel':[[-62,70,78],[6,4,2]],'Cadde':[[-50,5,34],[4,8,0]],'Havuz':[[12,9,19],[1,4,-6]],'Ticari köşe':[[86,9,30],[36,5,0]],'Kuzey':[[52,24,-62],[0,7,0]],'Üstten':[[16,150,.1],[16,0,0]]};
const hata=t=>{$('dur').hidden=false;$('dur').style.display='';$('durt').textContent=t;$('pr').hidden=true};
const yukle=async()=>{
  const r=await fetch('model.json');if(!r.ok)throw Error(r.status);const o=r.body.getReader(),p=[];let n=0;
  for(;;){const{done,value}=await o.read();if(done)break;p.push(value);n+=value.length;$('pr').value=n}
  const t=new TextDecoder();let s='';for(const x of p)s+=t.decode(x,{stream:true});return Uint8Array.from(atob(JSON.parse(s).b64),c=>c.charCodeAt(0)).buffer};
const kur=buf=>{
  const hl=new DataView(buf).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl)));
  const nv=H.p.reduce((a,p)=>a+p.v[1],0),v0=4+hl,i0=v0+Math.ceil(nv*6/4)*4,V=new Int16Array(buf,v0,nv*3);
  const R=new THREE.WebGLRenderer({antialias:true});R.setPixelRatio(Math.min(devicePixelRatio,2));R.outputEncoding=THREE.sRGBEncoding;R.toneMapping=THREE.ACESFilmicToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;kap.append(R.domElement);
  const S=new THREE.Scene(),C=new THREE.PerspectiveCamera(38,1,.5,900),O=new THREE.OrbitControls(C,R.domElement);O.enableDamping=true;O.maxPolarAngle=1.54;O.minDistance=8;O.maxDistance=260;O.enableZoom=false;
  R.domElement.style.touchAction='pan-y';R.domElement.addEventListener('wheel',e=>{O.enableZoom=e.ctrlKey||e.metaKey},{capture:true,passive:true});R.domElement.addEventListener('touchstart',e=>{O.enableZoom=e.touches.length>1},{capture:true,passive:true});
  const D=new THREE.Plane(new THREE.Vector3(0,-1,0),21),M={},kok=new THREE.Group();kok.rotation.x=-Math.PI/2;S.add(kok);R.localClippingEnabled=true;
  for(const p of H.p){
    const g=new THREE.BufferGeometry(),f=new Float32Array(p.v[1]*3);for(let i=0;i<f.length;i++)f[i]=V[p.v[0]*3+i]*H.s;
    g.setAttribute('position',new THREE.BufferAttribute(f,3));g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf,i0+p.i[0]*4,p.i[1]),1));g.computeVertexNormals(); // gölge kaydırması normal ister
    const c=p.k=='cam'||p.k=='vitrin',m=M[p.k]=new THREE.MeshStandardMaterial({color:new THREE.Color(RENK[p.k]).convertSRGBToLinear(),flatShading:true,side:THREE.DoubleSide,roughness:c?.08:p.k=='su'?.05:.85,metalness:p.k=='pirinc'?.5:0,transparent:c||p.k=='su',opacity:c?.42:p.k=='su'?.75:1,clippingPlanes:[D],clipShadows:true});
    const zemin=['asfalt','kaldirim','bordur','arazi','cim','yol','meydan'].includes(p.k);if(zemin){m.polygonOffset=true;m.polygonOffsetFactor=p.k=='arazi'?3:1;m.polygonOffsetUnits=1}
    const q=new THREE.Mesh(g,m);q.castShadow=!c&&!zemin&&p.k!='su';q.receiveShadow=!c;kok.add(q)}
  // temsili ağaçlar
  const tg=new THREE.IcosahedronGeometry(1,1),gm=new THREE.CylinderGeometry(.09,.13,2,6),ym=new THREE.MeshStandardMaterial({color:new THREE.Color('#64803f').convertSRGBToLinear(),flatShading:true,roughness:1}),km=new THREE.MeshStandardMaterial({color:new THREE.Color('#6b5443').convertSRGBToLinear(),roughness:1});
  const A=[[-39.5,9],[-31.5,9.4],[-23.5,8.7],[-16,9.6],[-8.5,8.8],[-2.8,8.6],[12.6,9.8],[-21.8,-1],[-20.8,-6.5]];for(let x=-118;x<48;x+=13)if(x<-46||x>-26)A.push([x,33,1.5]);for(let z=-120;z<-22;z+=15)A.push([118,z,1.5]);
  const yi=new THREE.InstancedMesh(tg,ym,A.length*3),gi=new THREE.InstancedMesh(gm,km,A.length),mt=new THREE.Matrix4();yi.castShadow=gi.castShadow=true;
  A.forEach(([x,z,s=1],i)=>{gi.setMatrixAt(i,mt.makeScale(s,s,s).setPosition(x,s,z));[[0,2.9,0,1.25],[.8,2.4,.4,.85],[-.7,2.5,-.5,.9]].forEach((b,j)=>yi.setMatrixAt(i*3+j,mt.makeScale(b[3]*s,b[3]*s*.9,b[3]*s).setPosition(x+b[0]*s,b[1]*s,z+b[2]*s)))});S.add(yi,gi);
  const yer=new THREE.Mesh(new THREE.RingGeometry(125,900,48),new THREE.MeshStandardMaterial({color:M.arazi.color,roughness:1}));yer.rotation.x=-Math.PI/2;yer.position.y=-.35;S.add(yer);
  const hem=new THREE.HemisphereLight(0xdfeaf5,0x9a917f,.6),gun=new THREE.DirectionalLight(0xfff0dc,2.1);gun.position.set(-70,95,85);gun.target.position.set(10,0,0);gun.castShadow=true;gun.shadow.mapSize.set(innerWidth<700?2048:4096,innerWidth<700?2048:4096);Object.assign(gun.shadow.camera,{left:-95,right:95,top:75,bottom:-75,near:10,far:300});gun.shadow.camera.updateProjectionMatrix();gun.shadow.bias=-.0006;gun.shadow.normalBias=.06;S.add(hem,gun,gun.target);
  let kirli=true;const isi=()=>{kirli=true};
  const gece=g=>{const f=new THREE.Color(g?'#59485a':'#cfdbe2');S.background=f;S.fog=new THREE.Fog(f,170,520);R.toneMappingExposure=g?1.0:.72;hem.intensity=g?.42:.6;hem.color.set(g?0xb9a3c4:0xdfeaf5);gun.intensity=g?.18:2.1;gun.color.set(g?0xa9b4ff:0xfff0dc);
    const e=(k,c,s,o)=>{const m=M[k];m.emissive.set(g?c:0);m.emissiveIntensity=s;if(o)m.opacity=g?o:.42};e('cam','#ffb765',.75,.8);e('vitrin','#ffd9a0',.9,.85);e('led','#ffc777',2.2);e('su','#1fa3c4',.7);e('havuz','#3cc0dd',.5);isi()};
  const kesit=h=>{D.constant=h;$('ko').textContent=h>=21?'Tüm yapı':`${h.toFixed(1).replace('.',',')} m üstü kapalı`;isi()};
  let u=null;const dar=()=>kap.clientWidth/kap.clientHeight;
  const git=(k,hemen)=>{const[p,t]=GOR[k].map(a=>new THREE.Vector3(...a));p.sub(t).multiplyScalar(Math.max(1,1.35/dar())).add(t);if(hemen||matchMedia('(prefers-reduced-motion:reduce)').matches){C.position.copy(p);O.target.copy(t);O.update();isi()}else u={p,t,p0:C.position.clone(),t0:O.target.clone(),z:performance.now()}};
  $('gor').innerHTML=Object.keys(GOR).map(k=>`<button>${k}</button>`).join('');$('gor').onclick=e=>{if(e.target.tagName=='BUTTON')git(e.target.textContent)};
  $('gece').onclick=e=>{const g=e.currentTarget.getAttribute('aria-pressed')!='true';e.currentTarget.setAttribute('aria-pressed',g);gece(g)};$('kesit').oninput=e=>kesit(+e.target.value);
  const boy=()=>{const w=kap.clientWidth,h=kap.clientHeight;R.setSize(w,h);C.aspect=w/h;C.updateProjectionMatrix();isi()};const ro=new ResizeObserver(boy);ro.observe(kap);boy();O.addEventListener('change',isi);O.addEventListener('start',()=>{u=null});
  gece(false);kesit(+$('kesit').value);git('Genel',true);$('dur').style.display='none';
  R.setAnimationLoop(t=>{if(u){let a=Math.min(1,Math.max(0,(t-u.z)/1100));a=a*a*(3-2*a);C.position.lerpVectors(u.p0,u.p,a);O.target.lerpVectors(u.t0,u.t,a);if(a>=1)u=null;isi()}O.update();if(kirli){kirli=false;R.render(S,C)}});
};
if(!window.THREE||!THREE.OrbitControls)hata('3D kitaplığı yüklenemedi. Sayfayı yenileyin.');
else yukle().then(kur).catch(e=>{console.error(e);hata('3D model bu tarayıcıda açılamadı.')});
}
