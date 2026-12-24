// Botların yürüyüş ağı: harita dışında bir kez hesaplanır (tarayıcıda OYUN.ag() -> ag.json)
window.AG_HESAP=(G,h=.4)=>{
  const {zemin,carp,tavan}=G,V=THREE.Vector3,Y=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]],K=new Map(),D=[],L=[-50,54,-26,14.3],HV=[2.1,8.6,-3.6,8.9],p=new V();
  const adim=(x,y,z)=>{if(x<L[0]||x>L[1]||y<L[2]||y>L[3]||(x>HV[0]&&x<HV[1]&&y>HV[2]&&y<HV[3]&&z<1))return null;const g=zemin(x,y,z);if(g<z-.42||g>z+.37||g<-.3)return null;if(tavan(x,y,g)<1.2)return null;p.set(x,y,g);carp(p);return Math.hypot(p.x-x,p.y-y)<.045?g:null};
  const bul=(i,j,z)=>{const c=K.get(i*1000+j);if(c)for(const n of c)if(Math.abs(D[n].z-z)<.26)return n;return -1};
  const ekle=(i,j,z)=>{let n=bul(i,j,z);if(n<0){n=D.length;D.push({i,j,z,m:0});const k=i*1000+j;(K.get(k)||K.set(k,[]).get(k)).push(n)}return n};
  for(const [x,y,z] of [[62.6,162.6,0],[62.6,170,0]]){const i=Math.round((x-62)/h),j=Math.round((y-180)/h),g=adim(i*h,j*h,z);if(g!==null)ekle(i,j,g)}
  for(let n=0;n<D.length&&n<90000;n++){const a=D[n];Y.forEach(([dx,dy],d)=>{const x=a.i*h,y=a.j*h,m=adim(x+dx*h/2,y+dy*h/2,a.z);if(m===null)return;const g=adim(x+dx*h,y+dy*h,m);if(g===null)return;ekle(a.i+dx,a.j+dy,g);a.m|=1<<d})}
  return JSON.stringify({h,i:D.map(d=>d.i),j:D.map(d=>d.j),z:D.map(d=>Math.round(d.z*100)),m:D.map(d=>d.m)})};
