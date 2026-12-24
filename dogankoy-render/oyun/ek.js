// Oyuna özel harita eki: C blok zemin holünden 1. kata çıkan merdiven (modelde yok)
window.OYUN={ek({S,CT,mal,X0,Y0}){
  const K=[],k=(x0,x1,y0,y1,z0,z1)=>K.push([x0-X0,x1-X0,y0-Y0,y1-Y0,z0,z1]),n=13,r=2.4/n,t=2.35/n;
  for(let i=0;i<n;i++){k(87.2,88.4,183.75+i*t,186.1,.3+i*r,.3+(i+1)*r);k(85.91,87.15,183.75,186.1-i*t,2.7+(i-1)*r,2.7+(i+1)*r)}
  k(85.91,88.4,186.1,187.2,2.5,2.7);
  const f=[];for(const [a,b,c,d,e,g] of K){const P=[[a,c,e],[b,c,e],[b,d,e],[a,d,e],[a,c,g],[b,c,g],[b,d,g],[a,d,g]];for(const q of [[0,3,2,1],[4,5,6,7],[0,1,5,4],[2,3,7,6],[1,2,6,5],[3,0,4,7]])for(const i of [0,1,2,0,2,3])f.push(...P[q[i]])}
  const F=new Float32Array(f),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(F,3));g.setAttribute('ao',new THREE.BufferAttribute(new Uint8Array(F.length/3).fill(120),1,true));g.computeVertexNormals();const m=new THREE.Mesh(g,mal('seramik'));m.castShadow=m.receiveShadow=true;S.add(m);CT.push([F])}};
