// Dünya haritası (Natural Earth, kamu malı) ve genel yüz ağı (MediaPipe, Apache 2.0) -> veri.json
// node veri_hazirla.cjs <npm_klasoru> <cikti.json>
const fs=require('fs'),path=require('path');const [,,D,OUT]=process.argv;
const topo=require(path.resolve(D,'topojson-client-3.1.0/package/dist/topojson-client.js'));
const w=JSON.parse(fs.readFileSync(path.join(D,'world-atlas-2.0.2/package/land-50m.json')));
const g=topo.feature(w,w.objects.land);const W=720,H=360,bits=new Uint8Array(W*H/8);let c=0;
const polys=[];(g.features||[g]).forEach(f=>{const G=f.geometry;(G.type=='Polygon'?[G.coordinates]:G.coordinates).forEach(p=>polys.push(p))});
for(let y=0;y<H;y++){const lat=90-(y+.5)*180/H,xs=[];for(const p of polys)for(const r of p)for(let i=0;i<r.length-1;i++){const[a,b]=r[i],[c,d]=r[i+1];if((b>lat)!=(d>lat))xs.push(a+(lat-b)/(d-b)*(c-a))}
 xs.sort((a,b)=>a-b);for(let i=0;i+1<xs.length;i+=2)for(let x=Math.max(0,Math.ceil((xs[i]+180)*W/360-.5));x<=Math.min(W-1,(xs[i+1]+180)*W/360-.5);x++){const k=y*W+x;bits[k>>3]|=1<<(k&7);c++}}
const v=[],f=[];for(const l of fs.readFileSync(path.join(D,'face.obj'),'utf8').split('\n')){const s=l.trim().split(/\s+/);if(s[0]=='v')v.push(...s.slice(1,4).map(x=>+(+x).toFixed(3)));if(s[0]=='f')f.push(...s.slice(1,4).map(x=>parseInt(x)-1))}
const P=i=>v.slice(i*3,i*3+3);console.log('kara %',c/W/H,'v',v.length/3,'f',f.length/3);
for(const[n,i]of Object.entries({ustdudak:13,altdudak:14,agizL:78,agizR:308,dis1:61,dis2:291,gozR_dis:33,gozR_ic:133,gozR_ust:159,gozR_alt:145,gozL_dis:263,gozL_ic:362,cene:152,alin:10,burun:1,yanL:234,yanR:454}))console.log(n,P(i).join(' '));
const E={};for(let i=0;i<f.length;i+=3)for(const[a,b]of[[0,1],[1,2],[2,0]]){const k=[f[i+a],f[i+b]].sort((x,y)=>x-y).join();E[k]=(E[k]||0)+1}
console.log('sınır kenar',Object.values(E).filter(x=>x==1).length);
fs.writeFileSync(OUT,JSON.stringify({kara:{W,H,b64:Buffer.from(bits).toString('base64')},yuz:{v,f}}));
