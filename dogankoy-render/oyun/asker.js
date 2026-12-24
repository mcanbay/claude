// Askerler: a/ klasöründeki kemikli model. Yürüyüş, nişan alma, eğilme, silahı iki elle tutma ve düşme burada hesaplanır. Eksen: x sağ, y ön, z yukarı, metre.
OYUN.asker=async({R,S,DK,SI})=>{
const V3=THREE.Vector3,Q4=THREE.Quaternion,kis=(v,a,b)=>Math.min(b,Math.max(a,v)),yum=x=>{x=kis(x,0,1);return x*x*(3-2*x)},coz=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer,L=new THREE.ImageLoader();
const doku=(u,renk)=>new Promise((c,h)=>L.load('a/'+u,im=>{let k=im;if(DK&&im.width>1024){k=document.createElement('canvas');k.width=k.height=1024;k.getContext('2d').drawImage(im,0,0,1024,1024)}const t=new THREE.Texture(k);t.anisotropy=DK?2:4;if(renk)t.encoding=THREE.sRGBEncoding;t.needsUpdate=true;c(t)},undefined,()=>h(Error(u))));
const [D,r0,r1,o,n]=await Promise.all([fetch('a/asker.json').then(r=>{if(!r.ok)throw Error('asker');return r.json()}),doku('r0.webp',1),doku('r1.webp',1),doku('o.webp'),doku('n.webp')]);
const m=DK?D.az:D.m,q=new Int16Array(coz(m.p)),p=new Float32Array(q.length);for(let i=0;i<q.length;i++)p[i]=q[i]/1e4;const g=new THREE.BufferGeometry(),A=(k,a,b,c)=>g.setAttribute(k,new THREE.BufferAttribute(a,b,c));A('position',p,3);A('normal',new Int8Array(coz(m.n)),3,true);A('uv',new Uint16Array(coz(m.u)),2,true);A('skinIndex',new Uint8Array(coz(m.si)),4);A('skinWeight',new Uint8Array(coz(m.sw)),4,true);g.setIndex(new THREE.BufferAttribute(new Uint32Array(coz(m.i)),1));g.boundingSphere=new THREE.Sphere(new V3(0,0,.9),1.6);
const env=SI.env,mat=[r0,r1].map(r=>new THREE.MeshStandardMaterial({map:r,normalMap:n,roughnessMap:o,metalnessMap:o,roughness:1,metalness:1,envMap:env,envMapIntensity:.75,skinning:true}));for(const t of [r0,r1,o,n])R.initTexture(t);
const J=D.J.map(v=>new V3(...v)),UST=D.kemik.map(k=>k[1]),AD={};D.kemik.forEach((k,i)=>AD[k[0]]=i);const LJ=J.map((v,i)=>UST[i]<0?v.clone():v.clone().sub(J[UST[i]]));
const EL={};for(const s of ['L','R'])EL[s]={f:new V3(...D.el[s].f),n:new V3(...D.el[s].n),boy:D.el[s].boy};
const glG=new THREE.CircleGeometry(.42,18),glM=new THREE.MeshBasicMaterial({color:0,transparent:true,opacity:.34,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-8,map:(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),y=x.createRadialGradient(32,32,4,32,32,32);y.addColorStop(0,'#fff');y.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=y;x.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})()});
const yap=t=>{const K=J.map((_,i)=>{const b=new THREE.Bone();b.position.copy(LJ[i]);return b});K.forEach((b,i)=>UST[i]>=0&&K[UST[i]].add(b));const me=new THREE.SkinnedMesh(g,mat[t]),G=new THREE.Group();me.add(K[0]);me.updateMatrixWorld(true);me.bind(new THREE.Skeleton(K));me.receiveShadow=true;me.frustumCulled=true;G.add(me);const gl=new THREE.Mesh(glG,glM);gl.position.z=.03;G.add(gl);const el=new THREE.Group();G.add(el);
  return{g:G,me,K,el,gl,t,al:null,W:K.map(()=>({p:new V3(),q:new Q4()})),faz:Math.random()*6.28,hz:0,yx:0,yy:1,nis:0,cok:0,eg:0,gt:0}};
// ---------- kemik çözümü: her karede dünya (asker) uzayında dönüşler, sonra yerele
const X=new V3(1,0,0),Yy=new V3(0,1,0),Z=new V3(0,0,1),a_=new V3(),b_=new V3(),c_=new V3(),d_=new V3(),e_=new V3(),h_=new V3(),q1=new Q4(),q2=new Q4(),q3=new Q4(),m4=new THREE.Matrix4();
const yer=(a,i)=>{const w=a.W,u=UST[i];w[i].p.copy(LJ[i]).applyQuaternion(w[u].q).add(w[u].p);return w[i].p};
const taban=(f,u,out)=>{const x=a_.crossVectors(f,u).normalize(),z=b_.crossVectors(x,f);m4.makeBasis(x,f,z);return out.setFromRotationMatrix(m4)}; // y=f, z≈u
const RB={};// kemiğin dinlenme yönü + kutup yönü tabanı (ters)
const rb=(ad,f,u)=>{const q=new Q4();taban(f.clone().normalize(),u,q);RB[ad]=q.invert()};
for(const s of ['L','R']){const k=(a,b)=>J[AD[b+s]].clone().sub(J[AD[a+s]]);rb('ust'+s,k('ust','alt'),Yy);rb('alt'+s,k('alt','ayak'),Yy);rb('el'+s,EL[s].f,EL[s].n)}
// iki kemikli uzanma: kök i, orta j, uç hedefi H, dirsek/diz kutbu P
const uzan=(a,s,i,j,k,H,P)=>{const w=a.W,l1=LJ[AD[j+s]].length(),l2=LJ[AD[k+s]].length(),A0=w[AD[i+s]].p;c_.subVectors(H,A0);let l=c_.length();const mx=(l1+l2)*.998;if(l>mx)l=mx;c_.normalize();const ca=kis((l1*l1+l*l-l2*l2)/(2*l1*l),-1,1),sa=Math.sqrt(1-ca*ca);d_.copy(P).addScaledVector(c_,-P.dot(c_)).normalize();const O=w[AD[j+s]].p;O.copy(A0).addScaledVector(c_,l1*ca).addScaledVector(d_,l1*sa);e_.copy(A0).addScaledVector(c_,l);
  if(i=='kol'){// kol en az dönüşle savrulur ki kumaş omuzda burulmasın
    let u=w[AD['omuz'+s]].q;for(const [n,v,h,y] of [[i,A0,O,j],[j,O,e_,k]]){a_.copy(LJ[AD[y+s]]).normalize().applyQuaternion(u);h_.subVectors(h,v).normalize();const q=w[AD[n+s]].q;q1.setFromUnitVectors(a_,h_);q.copy(q1).multiply(u);u=q}w[AD[k+s]].p.copy(e_);return}
  for(const [n,u,v] of [[i,A0,O],[j,O,e_]]){h_.subVectors(v,u).normalize();const f=h_.clone(),pu=d_.clone().addScaledVector(f,-d_.dot(f));taban(f,pu.lengthSq()<1e-6?Yy:pu.normalize(),q1);w[AD[n+s]].q.copy(q1).multiply(RB[n+s])}w[AD[k+s]].p.copy(e_)};
const bur_=(a,s)=>{const o=a.W[AD['onkol'+s]].q,e=a.W[AD['el'+s]].q;a_.copy(LJ[AD['el'+s]]).normalize();q1.copy(o).invert().multiply(e);let t=2*Math.atan2(a_.x*q1.x+a_.y*q1.y+a_.z*q1.z,q1.w);if(t>Math.PI)t-=6.28319;if(t<-Math.PI)t+=6.28319;q2.setFromAxisAngle(a_,kis(t,-2.2,2.2)*.5);o.multiply(q2)};
const HS={R:new V3(),L:new V3()},GQ=new Q4(),GP=new V3(),kp=new V3(),FR=new V3(),NR=new V3();
// silah tutuşu: silah uzayında (x namlu, y sol, z yukarı) kabza ve el kundağı noktaları, el yönleri
const TUT={tufek:[[.062,-.085],[.335,-.028]],hafif:[[.05,-.095],[.34,-.034]],pompa:[[-.035,-.045],[.41,-.05]],keskin:[[.005,-.045],[.32,-.035]],tabanca:[[.012,-.065],null],bicak:[[-.03,0],null]};
// d: {dt,hiz,vx,vy (yerel hız: sağ, ön),eg,nis (0/1),boy (göz yüksekliği),dol (0-1/-1),el}
const poz=(a,d)=>{const w=a.W,dt=d.dt,k=(v,h,s)=>v+(h-v)*(1-Math.exp(-dt*s));a.hz=k(a.hz,d.hiz,9);const v=a.hz;if(d.hiz>.2){a.yx=k(a.yx,d.vx/d.hiz,10);a.yy=k(a.yy,d.vy/d.hiz,10)}a.nis=k(a.nis,d.nis,8);a.cok=k(a.cok,kis(1.62-d.boy,0,.62),10);a.eg=k(a.eg,d.eg,16);
  const gu=yum(v/1.2),ko=yum((v-3)/1.6),adim=1.45+.95*ko,f=.60-.24*ko;a.faz+=v*dt/adim*6.2832;const F=a.faz,uz=adim*f*.5*gu,cok=a.cok,nef=Math.sin(performance.now()/760+a.gt)*.004;
  const zip=Math.cos(2*F)*(.012+.022*ko)*gu,sal=Math.sin(F)*.018*gu,arka=a.yy<-.2?-1:1;
  // kalça ve gövde
  const K0=w[0];K0.p.set(sal+a.yx*.03*ko,J[0].y-.02+a.yy*.03*ko-cok*.12,J[0].z-.025-.035*ko*gu+zip-cok*.88);
  const don=Math.sin(F)*.11*gu*arka+a.yx*-.38*gu*(1-Math.abs(a.yy)*.6)*arka;K0.q.setFromAxisAngle(Z,don);q1.setFromAxisAngle(X,-(.05+.13*ko*Math.max(0,a.yy)+cok*.55));K0.q.multiply(q1);q1.setFromAxisAngle(Yy,Math.cos(F)*.035*gu);K0.q.multiply(q1);
  const eg=kis(a.eg,-1.1,1.1),one=-(.07+.10*ko+cok*.30);yer(a,1);w[1].q.setFromAxisAngle(Z,don*.4+(-.10*a.nis));q1.setFromAxisAngle(X,one+eg*.25);w[1].q.multiply(q1);yer(a,2);
  const uzn=!!TUT[d.el][1];w[2].q.setFromAxisAngle(Z,-(uzn?.30:.12)-.06*Math.sin(F)*gu);q1.setFromAxisAngle(X,one*.7+eg*.55-nef*2);w[2].q.multiply(q1);yer(a,3);w[3].q.setFromAxisAngle(X,eg*.75-.05-(uzn?.30:.12)*a.nis);yer(a,4);q1.setFromAxisAngle(Yy,uzn?.17*a.nis:0);w[4].q.setFromAxisAngle(X,eg-.03-.07*a.nis).multiply(q1);
  for(const s of ['L','R']){const i=AD['omuz'+s];yer(a,i);q1.setFromAxisAngle(Z,s=='L'?-.16:.10);w[i].q.copy(w[2].q).multiply(q1);yer(a,AD['kol'+s]);yer(a,AD['ust'+s])}
  // bacaklar: ayak yere basarken geriye kayar, havada öne savrulur
  for(const s of ['L','R']){const sg=s=='L'?-1:1,ph=((F/6.2832+(s=='L'?0:.5))%1+1)%1;let u,h=0,bur=0;if(ph<f)u=1-2*ph/f;else{const t=(ph-f)/(1-f);u=-1+2*yum(t);h=Math.sin(Math.PI*Math.min(1,t*1.12))*(.075+.20*ko)*gu;bur=(-.75*(1-t)+.32*t)*gu*(.6+.5*ko)}
    const ax=sg*(.125+.04*(1-gu)+cok*.09)+a.yx*u*uz,ay=J[AD['ayakL']].y+(1-gu)*sg*-.10+a.yy*u*uz+cok*(s=='L'?.16:-.14)*(1-gu*.6);kp.set(ax,ay,J[AD['ayakL']].z+h+(cok>.25&&s=='R'&&gu<.4?.05:0));if(a.yy<0)bur*=-.35;
    c_.set(sg*.12+a.yx*.2,1,.15);uzan(a,s,'ust','alt','ayak',kp,c_.clone());const i=AD['ayak'+s];w[i].q.setFromAxisAngle(Z,-sg*.14+don*.35);q1.setFromAxisAngle(X,bur-(cok>.25&&s=='R'&&gu<.4?.5:0));w[i].q.multiply(q1)}
  // silah: omuza dayalı; nişan yokken namlu aşıda
  const T=TUT[d.el],om=w[AD.kolR].p,ni=a.nis,dl=d.dol>=0?Math.sin(Math.PI*d.dol):0,eA=eg*(.25+.75*ni)-(1-ni)*(uzn?.42:.55)-dl*.25+nef;let sy=(1-ni)*(uzn?.42:.12)+dl*.2;
  if(d.el=='bicak'){GP.set(om.x+.02,om.y+.30+.16*d.sal_,om.z-.20+.06*d.sal_);sy=.35;GQ.setFromAxisAngle(Z,sy);q1.setFromAxisAngle(X,.35+eg*.6);GQ.multiply(q1)}
  else{GQ.setFromAxisAngle(Z,sy);q1.setFromAxisAngle(X,eA);GQ.multiply(q1);const g0=T[0];if(uzn){b_.set(om.x-.065,om.y+.075,om.z+.075-(1-ni)*.13);const dip={tufek:.245,hafif:.25,pompa:.335,keskin:.305}[d.el];a_.set(0,dip,.035).applyQuaternion(GQ);GP.copy(b_).add(a_)}else{b_.set(om.x-.13,om.y+.50-.16*(1-ni),om.z+.06-(1-ni)*.20+eg*.12);GP.copy(b_)}}
  a.el.position.copy(GP);a.el.quaternion.copy(GQ);const tk=Math.min(1,(d.at??9)/.09),te=tk<1?Math.sin(Math.PI*tk)*.018:0;a_.set(0,-te,0).applyQuaternion(GQ);a.el.position.add(a_);GP.add(a_);
  // eller: silah uzayı -> asker uzayı. x (namlu) = +y, y (sol) = -x
  const yon=(v,x,y,z)=>v.set(-y,x,z).normalize().applyQuaternion(GQ),nok=(v,x,y,z)=>v.set(-y,x,z).applyQuaternion(GQ).add(GP);
  const el=(s,x,y,z,F_,N_,P)=>{nok(HS[s],x,y,z).addScaledVector(F_,-EL[s].boy*.92).addScaledVector(N_,-.032);uzan(a,s,'kol','onkol','el',HS[s],P);const i=AD['el'+s];taban(F_,N_,q1);w[i].q.copy(q1).multiply(RB['el'+s]);bur_(a,s)};
  
  yon(FR,.80,.22,-.34);yon(NR,-.12,1,.12);if(d.el=='bicak'){yon(FR,.55,.55,-.15);yon(NR,-.3,.4,-1)}el('R',T[0][0],0,T[0][1],FR.clone(),NR.clone(),c_.set(.55,-.45,-1).clone());
  if(uzn){const m0=T[1],g1=dl;yon(FR,.62,-.66,.28);yon(NR,.1,-.25,1);el('L',m0[0]-g1*.13,.012,m0[1]-g1*.12,FR.clone(),NR.clone(),c_.set(-.45,.1,-1).clone())}
  else if(d.el=='tabanca'){yon(FR,.72,-.52,-.2);yon(NR,.12,-1,.25);el('L',T[0][0]+.012,.018,T[0][1]-.012-dl*.12,FR.clone(),NR.clone(),c_.set(-.5,-.3,-1).clone())}
  else{const sw=Math.sin(F)*.24*gu;HS.L.set(w[AD.kolL].p.x-.10,w[AD.kolL].p.y+.20-sw,w[AD.kolL].p.z-.34+Math.abs(sw)*.2);uzan(a,'L','kol','onkol','el',HS.L,c_.set(-.5,-1,-.4).clone());a_.set(.25,.9,.1).normalize();taban(a_.clone(),b_.set(1,-.2,-.1).normalize().clone(),q1);w[AD.elL].q.copy(q1).multiply(RB.elL);bur_(a,'L')}
  uygula(a)};
const uygula=a=>{const w=a.W,K=a.K;K[0].position.copy(w[0].p);K[0].quaternion.copy(w[0].q);for(let i=1;i<K.length;i++)K[i].quaternion.copy(q2.copy(w[UST[i]].q).invert()).multiply(w[i].q)};
// ---------- düşme: son duruştan başlar, vuruş yönünde yere serilir
const YERE=[],HED=[];const dus=(k,yon)=>{const e=k.a;let c=YERE.length>=(DK?4:8)?YERE.shift():null;if(c&&c.t!==e.t){S.remove(c.g);c=null}if(!c){c=yap(e.t);S.add(c.g)}c.K.forEach((b,i)=>{b.position.copy(e.K[i].position);b.quaternion.copy(e.K[i].quaternion)});c.q0=c.K.map(b=>b.quaternion.clone());c.p0=c.K[0].position.clone();c.g.position.copy(k.p);c.g.rotation.z=k.yaw;c.g.scale.set(1,1,1);c.g.visible=true;c.gl.visible=true;c.s=0;c.ark=yon;const r=(a,b)=>a+Math.random()*(b-a),E=(x,y,z)=>new Q4().setFromEuler(new THREE.Euler(x,y,z));
  const duz=(q,t)=>{const k=AD['onkol'+q],z=LJ[k].clone().normalize(),f=LJ[AD['el'+q]].clone().normalize();return new Q4().slerp(new Q4().setFromUnitVectors(f,z),t)};c.h=c.K.map(()=>new Q4());const H=(n,q)=>c.h[AD[n]].copy(q),y=yon>0?1:-1;H('kalca',E(y>0?1.36:-1.5,0,r(-.35,.35)).multiply(E(0,r(-.25,.25),0)));H('bel',E(y>0?-.12:r(-.1,.12),0,r(-.12,.12)));H('gogus',E(r(-.08,.1),0,r(-.15,.15)));H('kafa',E(r(-.1,.1),0,r(-.6,.6)));
  // sırtüstünde ayak zemine değsin: diz, kalçanın kaldırdığı kadar bükülür
  const uL=y>0?r(.15,.6):r(-.05,.05),uR=y>0?r(.02,.25):r(-.05,.05);H('ustL',E(uL,r(-.1,.15),r(-.1,.2)));H('ustR',E(uR,r(-.2,.1),r(-.2,.1)));H('altL',E(-(y>0?uL*r(1.1,1.6):r(.1,.7)),0,0));H('altR',E(-(y>0?uR*r(1,1.5):r(.02,.3)),0,0));H('ayakL',E(-.45,0,0));H('ayakR',E(-.4,0,0));H('kolL',E(y*r(-.25,-.05),r(.1,.9),0));H('kolR',E(y*r(-.25,-.05),-r(.1,1),0));H('onkolL',duz('L',r(.65,1)));H('onkolR',duz('R',r(.6,1)));YERE.push(c)};
const yere=dt=>{for(let i=YERE.length-1;i>=0;i--){const c=YERE[i];c.s+=dt;const t=kis(c.s/.62,0,1),d=t*t*(1.35-.35*t),u=yum(c.s/.38);c.K.forEach((b,j)=>b.quaternion.copy(c.q0[j]).slerp(c.h[j],j?u:d));const z=(c.ark>0?.19:.135)+Math.max(0,Math.sin(kis((c.s-.62)/.2,0,1)*Math.PI))*.03;c.K[0].position.set(c.p0.x,c.p0.y+(c.ark>0?-.55:.55)*d*.55,c.p0.z+(z-c.p0.z)*d);c.gl.visible=c.s<.3;if(c.s>4.2)c.g.position.z-=dt*.35;if(c.s>5.2){S.remove(c.g);c.me.skeleton.dispose();YERE.splice(i,1)}}},temiz=()=>{for(const c of YERE){S.remove(c.g);c.me.skeleton.dispose()}YERE.length=0};
return{yap,poz,dus,yere,temiz,YERE,TUT,ucgen:g.index.count/3}};
