// Sicim Teorisi – deterministik film: draw(t) her kareyi yalnızca t'den üretir.
const W=1920,H=1080,CX=960,CY=470,TAU=Math.PI*2;
const cv=document.getElementById('c');let g=cv.getContext('2d');
const BONE='#efe7d8',BRASS='#f3b45c',CYAN='#7fc4d4',CORAL='#ea7a5e',DIM='#8b98a0';
const {sin,cos,sqrt,exp,abs,min,max,floor,PI,hypot}=Math;
const clamp=(x,a=0,b=1)=>min(b,max(a,x)),lerp=(a,b,t)=>a+(b-a)*t;
const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)};
const win=(t,a,b,f=.5)=>ss(a,a+f,t)*(1-ss(b-f,b,t));
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};

// ---------- zaman çizelgesi ----------
const LEAD=.7,TAIL=.8;const SC=[];{let t0=0;for(let i=1;i<=10;i++){const k=KEL[i],lead=i==1?1.3:i==7?2.2:LEAD,tail=i==10?4.2:i==7?2.6:TAIL;
  SC[i]={i,t0,lead,dur:lead+k.dur+tail,words:k.words};t0+=SC[i].dur}window.TOTAL=t0;}
window.TIMELINE=SC.slice(1).map(s=>({i:s.i,ses:s.t0+s.lead,t0:s.t0,dur:s.dur}));
// q(sahne,'kelime',n) -> sahne içi an
const q=(i,w,n=1)=>{for(const [x,a] of SC[i].words)if(x.startsWith(w)&&--n==0)return a+SC[i].lead;throw Error('kelime yok '+i+' '+w)};

// ---------- çizim yardımcıları ----------
function text(s,x,y,o={}){const{size=40,color=BONE,a=1,al='center',f='Int',it=false,ls=0}=o;if(a<=.004)return;
  g.save();g.globalAlpha*=a;g.font=`${it?'italic ':''}${size}px ${f}`;g.letterSpacing=ls+'px';g.textAlign=al;g.textBaseline='middle';g.fillStyle=color;g.fillText(s,x,y);g.restore()}
const title=(s,x,y,o)=>text(s,x,y,{f:'News',size:72,...o});
function path(p,close){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));if(close)g.closePath()}
function glow(p,{c=BRASS,w=5,a=1,close=false}={}){if(a<=.004)return;close=close||p.closed;g.save();g.lineCap=g.lineJoin='round';g.globalCompositeOperation='lighter';g.strokeStyle=c;path(p,close);
  const A=g.globalAlpha*a;for(const[m,k]of[[7,.05],[4,.09],[2.2,.18]]){g.lineWidth=w*m;g.globalAlpha=A*k;g.stroke()}
  g.globalCompositeOperation='source-over';g.globalAlpha=A;g.lineWidth=w;g.stroke();g.lineWidth=w*.35;g.strokeStyle='#fff3da';g.globalAlpha=A*.75;g.stroke();g.restore()}
function line(p,c,w,a,close,dash){if(a<=.004)return;g.save();g.globalAlpha*=a;g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';if(dash)g.setLineDash(dash);path(p,close);g.stroke();g.restore()}
const DOTS={};function dotSprite(c){if(DOTS[c])return DOTS[c];const s=mk(128,128),k=s.getContext('2d'),r=k.createRadialGradient(64,64,0,64,64,64);
  r.addColorStop(0,'#fff');r.addColorStop(.12,c);r.addColorStop(.3,c+'55');r.addColorStop(1,c+'00');k.fillStyle=r;k.fillRect(0,0,128,128);return DOTS[c]=s}
function dot(x,y,r,c=BRASS,a=1){if(a<=.004)return;g.save();g.globalAlpha*=a;g.globalCompositeOperation='lighter';g.drawImage(dotSprite(c),x-r,y-r,2*r,2*r);g.restore()}
function ball(x,y,r,c,a=1){if(a<=.004||r<.5)return;g.save();g.globalAlpha*=a;const k=g.createRadialGradient(x-r*.35,y-r*.4,r*.05,x,y,r);k.addColorStop(0,'#fff6e8');k.addColorStop(.25,c);k.addColorStop(1,'#141c22');g.fillStyle=k;g.beginPath();g.arc(x,y,r,0,TAU);g.fill();g.restore()}

// açık sicim: modlar [n, genlik, hız]
function openStr(x0,y0,x1,y1,modes,t,N=160){const dx=x1-x0,dy=y1-y0,L=hypot(dx,dy)||1,nx=-dy/L,ny=dx/L,p=[];
  for(let i=0;i<=N;i++){const s=i/N;let d=0;for(const[n,A,w]of modes)d+=A*sin(n*PI*s)*cos(w*t);p.push([x0+dx*s+nx*d,y0+dy*s+ny*d])}return p}
// kapalı sicim: halka üstünde duran dalgalar, hafif 3B eğim
function loop(cx,cy,R,modes,t,{tilt=.0,spin=0,N=220}={}){const p=[];for(let i=0;i<N;i++){const th=i/N*TAU;let r=1,z=0;
  for(const[n,A,w]of modes){r+=A*cos(n*th)*cos(w*t);z+=A*.9*sin(n*th)*sin(w*t*.8)}
  const x=R*r*cos(th+spin),y=R*r*sin(th+spin);p.push([cx+x,cy+y*cos(tilt)+R*z*sin(tilt)])}p.closed=true;return p}
const mixP=(a,b,k)=>a.map((p,i)=>[lerp(p[0],b[i][0],k),lerp(p[1],b[i][1],k)]);
function proj(x,y,z,yaw,pitch,cx,cy,s,k=.12){const X=x*cos(yaw)-z*sin(yaw),Z=x*sin(yaw)+z*cos(yaw);const Y=y*cos(pitch)-Z*sin(pitch),D=y*sin(pitch)+Z*cos(pitch);const f=1/(1+k*D);return[cx+X*s*f,cy-Y*s*f,D]}

// sonsuzluk işareti: kendisi de titreşen bir ip
function inft(x,y,R,w,a,t){const p=[];for(let i=0;i<200;i++){const f=i/200*TAU,d=1+sin(f)**2,j=1+.025*sin(f*9+t*6);p.push([x+R*j*cos(f)/d,y+R*j*1.25*sin(f)*cos(f)/d])}glow(p,{c:CORAL,w,a,close:true})}
// ---------- arka plan ----------
const BG=mk(W,H);{const k=BG.getContext('2d'),r=k.createRadialGradient(CX,430,60,CX,500,1150);r.addColorStop(0,'#16242b');r.addColorStop(.55,'#0c151a');r.addColorStop(1,'#060a0d');k.fillStyle=r;k.fillRect(0,0,W,H);
  const R=rng(5);for(let i=0;i<360;i++){k.globalAlpha=.08+R()*.28;k.fillStyle=R()<.2?BRASS:BONE;const s=.6+R()*1.3;k.beginPath();k.arc(R()*W,R()*H,s,0,TAU);k.fill()}
  // ince gren: gradyan bantlaşmasını önler
  k.globalAlpha=1;const im=k.getImageData(0,0,W,H),d=im.data;for(let i=0;i<d.length;i+=4){const n=(R()-.5)*5;d[i]+=n;d[i+1]+=n;d[i+2]+=n}k.putImageData(im,0,0)}

// ---------- parçacık şekilleri ----------
const NP=2600;
function sample(fn,seed){const c=mk(600,600),k=c.getContext('2d');k.translate(300,300);k.fillStyle=k.strokeStyle='#fff';k.lineCap=k.lineJoin='round';fn(k);const d=k.getImageData(0,0,600,600).data,pts=[];
  for(let y=0;y<600;y+=2)for(let x=0;x<600;x+=2)if(d[(y*600+x)*4+3]>100)pts.push([x-300,y-300]);const R=rng(seed),o=[];for(let i=0;i<NP;i++){const p=pts[floor(R()*pts.length)];o.push([p[0]+R()*2,p[1]+R()*2])}return o}
const PHONE=sample(k=>{k.lineWidth=14;k.beginPath();k.roundRect(-125,-250,250,500,36);k.stroke();k.lineWidth=9;k.beginPath();k.moveTo(-28,-222);k.lineTo(28,-222);k.stroke();
  for(let r=0;r<4;r++)for(let c=0;c<3;c++){k.beginPath();k.roundRect(-88+c*64,-160+r*74,46,46,12);k.fill()}k.beginPath();k.roundRect(-88,170,174,34,14);k.fill()},11);
const HUMAN=sample(k=>{k.beginPath();k.arc(0,-215,46,0,TAU);k.fill();k.beginPath();k.roundRect(-62,-155,124,190,42);k.fill();k.lineWidth=34;
  k.beginPath();k.moveTo(-58,-128);k.lineTo(-98,-20);k.lineTo(-92,60);k.moveTo(58,-128);k.lineTo(98,-20);k.lineTo(92,60);k.stroke();k.lineWidth=46;k.beginPath();k.moveTo(-32,10);k.lineTo(-38,245);k.moveTo(32,10);k.lineTo(38,245);k.stroke()},13);
const STAR=(()=>{const R=rng(17),o=[];for(let i=0;i<NP;i++){const a=R()*TAU;let r;if(R()<.62)r=120*sqrt(R());else{const s=floor(R()*12)/12*TAU+.13;const l=135+R()*R()*(150);o.push([l*cos(s)+(R()-.5)*7,l*sin(s)+(R()-.5)*7]);continue}o.push([r*cos(a),r*sin(a)])}return o})();
const PR=(()=>{const R=rng(23),o=[];for(let i=0;i<NP;i++){const a=R()*TAU,b=sqrt(R());o.push({a,b,d:R(),s:1.2+R()*2,ph:R()*TAU,v:.4+R()})}return o})();
function parts(fn,a=1){if(a<=.004)return;g.save();g.globalCompositeOperation='lighter';const A=g.globalAlpha*a;for(let i=0;i<NP;i++){const[x,y,al,c,s]=fn(i,PR[i]);if(al<=.01||x<-9||x>W+9||y<-9||y>H+9)continue;g.globalAlpha=A*al;g.fillStyle=c;const r=(s||PR[i].s)*1.5;g.fillRect(x-r/2,y-r/2,r,r)}g.restore()}

// ---------- 1: kanca ----------
const S={};
S[1]=t=>{const a=q(1,'telefonu')-.9,b=q(1,'yıldızı')-.25,c=q(1,'kendinizi')-.3,d=q(1,'Parçalara'),e=q(1,'bulurdunuz')-.2,f=q(1,'Titreşen')-.15;
  const zoom=exp(ss(d,e+.8,t)*4.2)-1;
  parts((i,p)=>{const j=(k,l=.9)=>ss(k+p.d*.35,k+p.d*.35+l,t);const far=[p.b*1200*cos(p.a),p.b*700*sin(p.a)];
    let k=j(a),x=lerp(far[0],PHONE[i][0]*1.15,k),y=lerp(far[1],PHONE[i][1]*1.15,k);k=j(b);x=lerp(x,STAR[i][0]*1.25,k);y=lerp(y,STAR[i][1]*1.25,k);k=j(c);x=lerp(x,HUMAN[i][0]*1.2,k);y=lerp(y,HUMAN[i][1]*1.2,k);
    const w=2+5*ss(d,d+1,t);x+=w*sin(t*p.v*1.3+p.ph);y+=w*cos(t*p.v+p.ph);
    const ex=1+zoom*(.25+p.v*.6);x*=ex;y*=ex;const al=(.35+.5*p.d)*ss(0,.8,t)*(1-ss(e,e+1,t));
    const warm=j(b)*(1-j(c));return[CX+x,CY+y,al,warm>.5?BRASS:(p.d<.25?CYAN:BONE),p.s*(1+min(3.5,zoom*.06*p.v))]});
  const o=ss(f,f+1.1,t),on=ss(e-.2,e+.7,t);dot(CX,CY,60+8*sin(t*3),BRASS,on*(1-ss(f,f+.4,t)));
  if(o>0){const L=720*o;glow(openStr(CX-L,CY,CX+L,CY,[[1,46*o,3.4],[2,40*o,5.1],[3,26*o,7.3],[5,9*o,9.7]],t),{w:6,a:ss(f,f+.3,t)});}
  title('Sicim Teorisi',CX,CY+235,{size:128,a:ss(f+.5,f+1.4,t)})};

// ---------- 2: iki teori ----------
const ORB=(()=>{const R=rng(31),o=[];while(o.length<1900){const x=(R()-.5)*8,y=(R()-.5)*8,z=(R()-.5)*8,r=hypot(x,y,z);if(R()<y*y*exp(-r*1.15)*1.1)o.push([x,y,z,R()*TAU,R()])}return o})();
function well(cx,cy,s,M,a,yaw,t,ext=4,soft=.55){const N=16,h=(x,z)=>-M/sqrt(x*x+z*z+soft*soft);
  for(let i=0;i<=N;i++){const u=-ext+2*ext*i/N;for(const sw of[0,1]){const p=[];for(let j=0;j<=64;j++){const v=-ext+2*ext*j/64,x=sw?v:u,z=sw?u:v;p.push(proj(x,h(x,z),z,yaw,.62,cx,cy,s,.07))}line(p,CYAN,1.6,a*(.62-.38*abs(u)/ext))}}return h}
S[2]=t=>{const a=q(2,'Genel')-.3,b=q(2,'Kuantum')-.3,m=q(2,'Ama')-.1,n=q(2,'ikisini')-.2,inf=q(2,'sonsuzluk')-.25;
  title('Fiziğin iki büyük teorisi',CX,CY,{size:92,a:win(t,q(2,'Fiziğin')-.4,a+.3,.5)});
  const k=ss(m,m+1.6,t),lx=lerp(500,CX,k),rx=lerp(1420,CX,k),yw=.5+t*.05,QS=66;const M=lerp(1.0,3.6,ss(m+.4,n+1.2,t));
  const ga=ss(a,a+.9,t);const h=well(lx,lerp(430,300,k),lerp(92,150,k),M*ga,ga,yw,t,4,lerp(.75,.3,k));
  if(ga>0&&k<1){const s=lerp(92,150,k),cy=lerp(430,300,k);const c=proj(0,h(0,0)*1+.5,0,yw,.62,lx,cy,s,.07);ball(c[0],c[1],46,BRASS,ga*(1-k));
    for(const[r,w,sz,c2]of[[1.75,1.2,13,CORAL],[2.9,.7,17,BONE]]){const x=r*cos(w*t),z=r*sin(w*t),p=proj(x,h(x,z)+.13,z,yw,.62,lx,cy,s,.07);const tr=[];for(let i=0;i<=30;i++){const T=w*t-i*.04,X=r*cos(T),Z=r*sin(T);tr.push(proj(X,h(X,Z)+.13,Z,yw,.62,lx,cy,s,.07))}line(tr,c2,2.5,.45*ga*(1-k));ball(p[0],p[1],sz,c2,ga*(1-k))}}
  if(k>0){const p=proj(0,h(0,0)*.55,0,yw,.62,CX,300,150,.07);g.save();g.globalAlpha=k*.9;g.fillStyle='#020405';g.beginPath();g.ellipse(CX,p[1]+30,lerp(10,120,k),lerp(6,74,k),0,0,TAU);g.fill();g.restore();line(Array.from({length:90},(_,i)=>[CX+(128)*cos(i/90*TAU),p[1]+30+80*sin(i/90*TAU)]),BRASS,3,k*.8,true)}
  const qa=ss(b,b+.9,t),fall=ss(n-.4,inf+.2,t);if(qa>0){g.save();g.globalCompositeOperation='lighter';const base=g.globalAlpha;for(const[x,y,z,ph,d]of ORB){const p=proj(x,y,z,t*.35+fall*3*d,.25,0,0,lerp(QS,92,k),.05);const f=1-fall*(.35+.65*d);g.globalAlpha=base*qa*(.2+.5*(.5+.5*sin(t*(1.5+d*2)+ph)));g.fillStyle=d<.75?BRASS:CORAL;g.fillRect(rx+p[0]*f*lerp(1,1.35,k)-1.6,lerp(410,430,k)+p[1]*f-1.8,3.6,3.6)}g.restore()}
  const la=1-ss(m,m+.6,t);title('Genel görelilik',500,740,{size:62,a:ga*la});text('çok büyük: gezegenler, galaksiler',500,800,{size:30,color:DIM,a:ga*la});
  title('Kuantum mekaniği',1420,740,{size:62,a:qa*la});text('çok küçük: atomlar, parçacıklar',1420,800,{size:30,color:DIM,a:qa*la});
  const ia=ss(inf,inf+.5,t);g.save();g.globalAlpha*=ia*.55;g.fillStyle='#060a0d';g.fillRect(0,0,W,H);g.restore();inft(CX,CY-20,lerp(230,300,ss(inf,inf+1.6,t)),8,ia,t)};

// ---------- 3: maddenin içine ----------
const LR=Math.log(12);const EC=(()=>{const R=rng(41),o=[];for(let i=0;i<1500;i++){const a=R()*TAU,u=R()*2-1,r=(.25+.75*R())*(R()<.6?1:.72),s=sqrt(1-u*u);o.push([r*s*cos(a),r*u,r*s*sin(a),R()])}return o})();
const NUC=(()=>{const R=rng(47),o=[{x:.0,y:0,z:1,p:1}];for(let i=0;i<27;i++){const u=1-2*(i+.5)/27,a=i*2.39996,s=sqrt(1-u*u);o.push({x:s*cos(a)*.78+(R()-.5)*.1,y:u*.78,z:s*sin(a)*.78,p:i%2})}return o.filter((n,i)=>i==0||hypot(n.x,n.y)>.3||n.z<0).sort((a,b)=>a.z-b.z)})();
const EX=['⁰','¹','²','³','⁴','⁵','⁶','⁷','⁸','⁹'],sup=n=>(n<0?'⁻':'')+String(abs(n)).split('').map(d=>EX[d]).join('');
S[3]=t=>{const c=[q(3,'çekirdek')-.5,q(3,'proton')-.4,q(3,'burada')-.2,q(3,'noktaya')-.1];
  const z=ss(c[0]-.5,c[0]+.9,t)+ss(c[1]-.5,c[1]+.9,t)+ss(c[2]-.6,c[2]+1.2,t)+ss(c[3],c[3]+2.1,t);
  const X=CX-60;const fo=[[0,0],[0,0],[-.36,.24],[0,0]];const w=k=>ss(0,.55,z-k),sc=k=>exp((z-k)*LR);
  const org=k=>k?[X+fo[k-1][0]*(1-w(k-1))*sc(k-1)*380,CY+fo[k-1][1]*(1-w(k-1))*sc(k-1)*380]:[X,CY];
  const al=k=>ss(-1.15,-.45,z-k)*(1-ss(.3,.8,z-k));const O=k=>{const o=org(k),s=sc(k),f=fo[k]||[0,0];return[o[0]-f[0]*w(k)*s*380,o[1]-f[1]*w(k)*s*380,s*380]};
  let A=al(0)*ss(.1,1,t);if(z<1&&A>0){const[x,y,s]=O(0);g.save();g.globalCompositeOperation='lighter';const b=g.globalAlpha;for(const[a,e,d,r]of EC){const p=proj(a,e,d,t*.4*(.6+r*.6),.3,x,y,s,.1);g.globalAlpha=b*A*(.18+.5*r);g.fillStyle=CYAN;g.fillRect(p[0]-1.6,p[1]-1.6,3.2,3.2)}g.restore();dot(x,y,46,BRASS,A)}
  A=al(1);if(A>0){const[x,y,s]=O(1);for(const n of NUC){const j=.012;ball(x+(n.x+j*sin(t*5+n.y*9))*s*.9,y+(n.y+j*cos(t*6+n.x*9))*s*.9,s*.3,n.p?CORAL:'#7f929c',A)}}
  A=al(2);if(A>0){const[x,y,s]=O(2);g.save();g.globalAlpha*=A;const r=g.createRadialGradient(x,y,s*.2,x,y,s);r.addColorStop(0,'#ea7a5e10');r.addColorStop(.85,'#ea7a5e38');r.addColorStop(1,'#ea7a5e00');g.fillStyle=r;g.beginPath();g.arc(x,y,s,0,TAU);g.fill();g.restore();
    const Q=[[-.36,.24],[.38,.2],[.0,-.4]].map((p,i)=>i?[p[0]+.03*sin(t*2+i),p[1]+.03*cos(t*2.3+i)]:p);for(let i=0;i<3;i++){const a=Q[i],b=Q[(i+1)%3];const p=[];for(let j=0;j<=70;j++){const u=j/70,e=sin(PI*u),d=.028*sin(u*TAU*8+t*5)*min(1,e*3),dx=b[0]-a[0],dy=b[1]-a[1],L=hypot(dx,dy);p.push([x+s*(a[0]+dx*u-dy/L*d),y+s*(a[1]+dy*u+dx/L*d)])}line(p,BONE,2.4,.55*A)}
    const hi=ss(q(3,'kuarklar')-.3,q(3,'kuarklar')+.3,t);Q.forEach((p,i)=>dot(x+s*p[0],y+s*p[1],min(130,s*(.13+.06*hi)),[BRASS,CYAN,BRASS][i],A))}
  A=ss(2.35,2.9,z)*(1-ss(3.35,3.8,z));if(A>0){const[x,y]=org(3);dot(X,CY,62,BRASS,A);for(let i=0;i<4;i++){const f=((t*.45+i/4)%1);line(Array.from({length:80},(_,j)=>[X+f*270*cos(j/80*TAU),CY+f*270*sin(j/80*TAU)]),BONE,1.4,A*.28*(1-f),true)}}
  A=ss(3.2,3.75,z);if(A>0){const s=sc(4)*300;glow(loop(X,CY,min(s,300),[[2,.13,3.1],[3,.1,4.7],[5,.05,7.1]],t,{tilt:.35,spin:t*.15}),{w:7,a:A})}
  // etiket + ölçek cetveli
  const nm=[['Atom','≈ 10⁻¹⁰ m',.6,c[0]-.3],['Çekirdek','≈ 10⁻¹⁴ m',c[0]+.35,c[1]-.3],['Proton','≈ 10⁻¹⁵ m',c[1]+.35,q(3,'kuarklar')-.25],['Kuarklar','protonun içinde üç tane',q(3,'kuarklar')-.2,c[2]-.2],['Kuark','ölçülebilen bir boyutu yok',c[2]+.7,c[3]+.4],['Sicim','≈ 10⁻³⁵ m (tahmini)',c[3]+1.5,99]];
  for(const[a,b,u,v]of nm){const o=win(t,u,v,.45);title(a,130,CY-20,{size:84,al:'left',a:o});text(b,132,CY+52,{size:32,color:DIM,al:'left',a:o})}
  const ra=ss(.6,1.6,t),rx=1690,ry=190,rh=600,ey=e=>ry+rh*(-10-e)/25;line([[rx,ry],[rx,ry+rh]],BONE,2,.4*ra);for(let e=-10;e>=-35;e-=5){line([[rx-9,ey(e)],[rx+9,ey(e)]],BONE,2,.6*ra);text('10'+sup(e)+' m',rx+30,ey(e),{size:26,color:DIM,al:'left',a:ra})}
  const E=[-10,-14,-15,-19,-35],zi=min(3,floor(z)),e=lerp(E[zi],E[zi+1],z-zi);dot(rx,ey(e),40,BRASS,ra)};

// ---------- 4: ne kadar küçük ----------
const COS=(()=>{const R=rng(53),C=[],o=[];for(let i=0;i<95;i++){const a=R()*TAU,r=sqrt(R())*.95;C.push([r*cos(a),r*sin(a)])}for(let i=0;i<C.length;i++){const near=C.map((c,j)=>[hypot(c[0]-C[i][0],c[1]-C[i][1]),j]).sort((a,b)=>a[0]-b[0]).slice(1,4);for(const[,j]of near)for(let k=0;k<26;k++){const u=R();o.push([lerp(C[i][0],C[j][0],u)+(R()-.5)*.05,lerp(C[i][1],C[j][1],u)+(R()-.5)*.05,R()])}for(let k=0;k<16;k++)o.push([C[i][0]+(R()-.5)*.09,C[i][1]+(R()-.5)*.09,.9])}return o.filter(p=>hypot(p[0],p[1])<1)})();
S[4]=t=>{const a=q(4,'atomu')-.4,b=q(4,'gözlemlenebilir')-.1,c=q(4,'sicim')-.4,d=q(4,'gökdelen')-.3,e=q(4,'İşte')-.1;
  {const o=win(t,.1,a+.2,.4),n='0,'+'0'.repeat(34)+'1',k=floor(ss(.2,1.7,t)*n.length);g.save();g.globalAlpha*=o;g.font='58px Int';const wd=g.measureText(n).width;g.textAlign='left';g.textBaseline='middle';g.fillStyle=BONE;g.fillText(n.slice(0,k),CX-wd/2,CY);if(k==n.length){const p=g.measureText(n.slice(0,-1)).width;g.fillStyle=BRASS;g.fillText('1',CX-wd/2+p,CY)}g.restore();text('metre',CX,CY+80,{size:34,color:DIM,a:o*ss(1.2,1.8,t)})}
  const out=1-ss(e,e+.6,t),lx=570,rx=1330,cy=430;const u=ss(b,b+2,t),aa=ss(a,a+.5,t)*out;
  if(aa>0){const R=lerp(60,300,u);g.save();g.globalCompositeOperation='lighter';const B=g.globalAlpha;for(const[x,y,z,r]of EC){if(u>=1)break;const p=proj(x,y,z,t*.5,.3,lx,cy,R,.1);g.globalAlpha=B*aa*(1-u)*(.2+.5*r);g.fillStyle=CYAN;g.fillRect(p[0]-1.3,p[1]-1.3,2.6,2.6)}
    for(const[x,y,r]of COS){g.globalAlpha=B*aa*u*(.12+.45*r);g.fillStyle=r>.85?'#fff':(r>.5?BRASS:CYAN);g.fillRect(lx+x*R-1.3,cy+y*R-1.3,2.6,2.6)}g.restore();line(Array.from({length:120},(_,i)=>[lx+R*cos(i/120*TAU),cy+R*sin(i/120*TAU)]),BONE,2,.5*aa,true);
    text('atom',lx,cy+360,{size:36,a:aa*(1-ss(b,b+.8,t))});text('atom → gözlemlenebilir evren',lx,cy+360,{size:36,a:aa*ss(b+.7,b+1.4,t)})}
  const sa=ss(c,c+.5,t)*out;if(sa>0){const top=cy-250,bt=cy+270;glow(openStr(rx-90,top,rx-90,bt,[[1,16,3],[2,18,5],[3,10,7.7]],t),{w:5,a:sa});
    const k=ss(d,d+1,t);if(k>0){g.save();g.globalAlpha*=sa;g.beginPath();g.rect(rx-20,bt-(bt-top+70)*k,260,(bt-top+70)*k+4);g.clip();g.strokeStyle=BONE;g.lineWidth=3;g.strokeRect(rx+30,top+60,120,bt-top-60);g.strokeRect(rx+52,top+22,76,38);g.beginPath();g.moveTo(rx+90,top+22);g.lineTo(rx+90,top-28);g.stroke();g.fillStyle=BONE;for(let r=0;r<17;r++)for(let q2=0;q2<4;q2++){g.globalAlpha=sa*((r*7+q2*5)%4?.55:.16);g.fillRect(rx+45+q2*25,top+78+r*25.5,14,13)}g.restore();line([[rx-190,bt+2],[rx+240,bt+2]],BONE,2,.5*sa*k)}
    text('sicim',rx,cy+360,{size:36,a:sa*(1-ss(d,d+.5,t))});text('sicim → gökdelen',rx,cy+360,{size:36,a:sa*ss(d+.4,d+1,t)});text('aynı büyütme: yaklaşık 10³⁷ kat',CX,cy-385,{size:30,color:DIM,a:sa*ss(d+.4,d+1.1,t)})}
  const x0=250,x1=1670,xe=v=>lerp(x0,x1,-v/35),ax=ss(e+.3,e+1,t);if(ax>0){const y=CY+20;const r=ss(e+.5,e+1.7,t);line([[x0,y],[x1,y]],DIM,3,.55*ax,false,[4,14]);line([[x0,y],[lerp(x0,xe(-19),r),y]],CYAN,8,ax);
    for(const[v,s]of[[0,'1 m'],[-10,'atom'],[-15,'proton'],[-35,'sicim']]){line([[xe(v),y-14],[xe(v),y+14]],v==-35?BRASS:BONE,3,ax);text(s,xe(v),y+52,{size:32,a:ax,color:v==-35?BRASS:BONE});if(v)text('10'+sup(v)+' m',xe(v),y+92,{size:24,color:DIM,a:ax})}
    text('deneylerin inebildiği derinlik',(x0+xe(-19))/2,y-62,{size:32,color:CYAN,a:ss(e+1,e+1.8,t)});text('kimsenin göremediği aralık',(xe(-19)+x1)/2,y-62,{size:32,color:DIM,a:ss(e+1.8,e+2.6,t)});
    glow(loop(x1,y-150,44,[[2,.16,3.3],[3,.12,5]],t),{w:4,a:ax})}};

// ---------- 5: notalar ----------
const MODE={e:[[2,.2,3.2]],k:[[3,.2,4.2]],f:[[5,.13,5.6]]};
S[5]=t=>{const a=q(5,'gitar')-.6,n1=q(5,'Aynı')-.2,n2=q(5,'farklı')-.1,n3=q(5,'farklı',2)-.1,m=q(5,'Sicimler')-.2,E=q(5,'elektron')-.6,K=q(5,'kuark')-.5,F=q(5,'foton')-.9,Y=q(5,'Yani')-.1;
  title('Titreşim = parçacık',CX,CY,{size:96,a:win(t,.2,a+.35,.45)});
  const x0=300,x1=1620,y=CY,ga=ss(a,a+.6,t),k=ss(m,m+1.2,t);
  if(t<E+.6&&ga>0){const w1=ss(a+.3,a+.7,t)*(1-ss(n2-.2,n2+.2,t)),w2=ss(n2-.1,n2+.35,t)*(1-ss(n3-.2,n3+.2,t)),w3=ss(n3-.1,n3+.35,t);const am=1-k;
    for(let i=0;i<9;i++){const ph=i/8*PI;line(openStr(x0,y,x1,y,[[1,120*w1*cos(ph),0],[2,105*w2*cos(ph),0],[3,90*w3*cos(ph),0]],0),BRASS,1.5,.16*ga*(1-ss(m,m+.4,t)))}
    const st=openStr(x0,y,x1,y,[[1,120*w1*am,7],[2,105*w2*am,9],[3,90*w3*am,11]],t,219);const lp=loop(CX,CY,190,[[2,.1*k,3.2]],t).map((p,i,A)=>A[(i+165)%220]);
    glow(mixP(st,lp,k),{w:6,a:ga*(1-ss(E-.1,E+.4,t)),close:k>.98});
    for(const x of[x0,x1]){g.save();g.globalAlpha*=ga*(1-ss(m,m+.4,t));g.fillStyle=BONE;g.beginPath();g.roundRect(x-7,y-70,14,140,7);g.fill();g.restore()}
    const la=1-ss(m-.1,m+.3,t);for(const[s,o]of[['1. nota',w1*ss(n1,n1+.4,t)],['2. nota',w2],['3. nota',w3]])title(s,CX,y+235,{size:58,a:clamp(o*2-1)*la*ga})}
  const mg=ss(Y,Y+1.5,t);const L=[[480,'Elektron',MODE.e,E],[960,'Kuark',MODE.k,K],[1440,'Foton',MODE.f,F]];
  for(const[x,s,md,c]of L){const o=ss(c,c+.6,t);const X=lerp(x,CX,mg),r=lerp(150,220,mg)*lerp(.4,1,o);glow(loop(X,CY-30,r,md,t),{w:6,a:o*(1-ss(Y+.9,Y+1.6,t))});title(s,x,CY+220,{size:62,a:o*(1-ss(Y,Y+.5,t))})}
  if(mg>.4){const T=(t-Y)*1.1;const w=i=>.5+.5*cos(TAU*(T/3-i/3));const c=[w(0)**2,w(1)**2,w(2)**2];glow(loop(CX,CY-30,240,[[2,.2*c[0],3.2],[3,.2*c[1],4.2],[5,.14*c[2],5.6]],t,{spin:t*.12}),{w:7,a:ss(Y+.7,Y+1.5,t)});title('Tek sicim, farklı notalar',CX,CY+330,{size:62,a:ss(q(5,'aynı')-.3,q(5,'aynı')+.5,t)})}
  text('temsili gösterim',1790,60,{size:24,color:DIM,al:'right',a:ss(E,E+.6,t)*.9})};

// ---------- 6: graviton ----------
S[6]=t=>{const a=q(6,'açık')-.5,b=q(6,'kapalı')-.3,c=q(6,'Fizikçiler')-.1,d=q(6,'Titreşimlerden')-.1,G=q(6,'gravitonun')-.3,n=q(6,'Kütle')-.2,z=q(6,'Kendiliğinden')-.2;
  const k=ss(c,c+1.2,t),oa=ss(a-.8,a-.1,t)*(1-ss(c,c+.6,t));glow(openStr(330,CY+30,790,CY-70,[[1,40,3],[2,36,4.6],[3,18,6.3]],t),{w:6,a:oa});for(const i of[0,1]){dot(i?790:330,i?CY-70:CY+30,26,BRASS,oa)}title('Açık sicim',560,CY+260,{size:62,a:oa});
  const W2=ss(G,G+1.2,t),big=ss(z,z+.8,t);
  if(W2>0){g.save();const B=g.globalAlpha;g.fillStyle=CYAN;const st=54;for(let i=-20;i<=20;i++)for(let j=-12;j<=12;j++){const x=i*st,y=j*st,r=hypot(x,y);const front=ss(0,260,(t-G)*560-r);const h=(.10+.05*big)*front*exp(-r/900)*cos(t*3.2-r*.011);const px=CX+x*(1+h),py=CY-10+y*(1-h);if(r<215||py>915||(abs(px-CX)<370&&py>CY+225&&py<CY+405))continue;g.globalAlpha=B*W2*min(1,.45+5*abs(h))*exp(-r/1800);const s=4+34*abs(h);g.beginPath();g.arc(px,py,s/2+.6,0,TAU);g.fill()}g.restore()}
  const la=ss(b,b+.6,t),cyc=ss(c+.6,c+1.2,t)*(1-ss(d+.2,d+1.4,t));const T=t-c,w=i=>max(0,cos(TAU*(T/4.2-i/3)))**1.5;
  const md=[[2,.1*(1-cyc)*(1-ss(d,d+1,t))+.16*cyc*w(0)+.24*ss(d+.3,d+1.5,t),3.2],[3,.18*cyc*w(1),4.4],[5,.13*cyc*w(2),6],[4,.1*cyc*w(2),5]];
  glow(loop(lerp(1360,CX,k),lerp(CY-20,CY-10,k),lerp(150,170,k)*lerp(.5,1,la),md,t),{w:7,a:la});title('Kapalı sicim',1360,CY+260,{size:62,a:la*(1-ss(c,c+.6,t))});
  const ga=ss(G+.2,G+.9,t);if(ga>0){title('Graviton',CX,CY+300,{size:92,color:BRASS,a:ga});text('kütle çekimini ilettiği düşünülen parçacık',CX,CY+368,{size:32,a:ga})}};

// ---------- 7: sonsuzluklar ----------
function ringPts(v,ph0=0){const c2=1.15*(1-ss(-1,.75,v)),a2=.42,o=[[],[]];for(let i=0;i<=48;i++){const f=-PI+i/48*TAU,re=c2+a2*cos(f),im=a2*sin(f),m=sqrt(hypot(re,im)),h=Math.atan2(im,re)/2;o[0].push([m*cos(h),m*sin(h)]);o[1].push([-m*cos(h),-m*sin(h)])}return{o,two:c2>a2}}
S[7]=t=>{const a=q(7,'Nokta')-.2,x=q(7,'çarpışır')-.3,s=q(7,'orada')-.3,b=q(7,'Sicimler')-.2,j=q(7,'birleşir')-.6,f=q(7,'sonlu')-.4;
  title('Sonsuzluklara ne oldu?',CX,CY,{size:92,a:win(t,.2,a+.3,.45)});
  const la=ss(a,a+.7,t)*(1-.65*ss(b,b+.8,t)),lx=530,vy=CY-10,k=ss(a+.2,x+.3,t),up=ss(x+.2,x+1.2,t);const L=[lx-210,vy+300],R=[lx+210,vy+300],T=[lx,vy-310];
  if(la>0){for(const P of[L,R])line([P,[lerp(P[0],lx,k),lerp(P[1],vy,k)]],BONE,5,la);if(up>0)line([[lx,vy],[lx,lerp(vy,T[1],up)]],BONE,5,la);const cyc=((t-a)*.5)%1;
    if(k<1)for(const P of[L,R])dot(lerp(P[0],lx,k),lerp(P[1],vy,k),42,CYAN,la);const fl=ss(x,x+.3,t);dot(lx,vy,120+22*sin(t*4),CORAL,la*fl);inft(lx+185,vy,78,4,la*ss(s,s+.5,t),t);title('Nokta parçacıklar',lx,vy+385,{size:58,a:la})}
  const ra=ss(b,b+.7,t),rx=1370;if(ra>0){const yaw=.45+.35*sin(t*.35),P=(p,v)=>proj(p[0],v*1.75,p[1],yaw,.32,rx,vy,176,.06);const grow=lerp(-1,1.0,ss(b+.1,j+1.5,t));
    const V=[];for(let v=-1;v<=1.0001;v+=.0625)V.push(v);for(const v of V){if(v>grow)break;const r=ringPts(v);if(r.two)for(const o of r.o)line(o.map(p=>P(p,v)),BRASS,1.7,.34*ra,true);else line([...r.o[0],...r.o[1]].map(p=>P(p,v)),BRASS,1.7,.34*ra,true)}
    for(let i=0;i<48;i+=4)for(const s2 of[0,1]){const p=[];for(let v=-1;v<=min(1,grow)+.001;v+=.03)p.push(P(ringPts(v).o[s2][i],v));if(p.length>1)line(p,BRASS,1.2,.2*ra)}
    const v=grow<.999?grow:-1+2*(((t-j-1.5)*.32)%1),r=ringPts(v),ea=grow<.999?1:win((v+1)/2,0,1,.12);if(r.two)for(const o of r.o)glow(o.map(p=>P(p,v)),{w:5,a:ra*ea,close:true});else glow([...r.o[0],...r.o[1]].map(p=>P(p,v)),{w:5,a:ra*ea,close:true});
    title('Sicimler',rx,vy+385,{size:58,a:ra})}
  const ta=ss(a+.4,a+1.2,t);line([[CX-10,vy+250],[CX-10,vy-250]],DIM,2,.7*ta);line([[CX-20,vy-234],[CX-10,vy-252],[CX,vy-234]],DIM,2,.7*ta);text('zaman',CX-10,vy-285,{size:28,color:DIM,a:ta});
  title('sonuç sonlu',rx+300,vy-150,{size:54,it:true,color:CYAN,a:ss(f,f+.6,t)})};

// ---------- 8: fazladan boyutlar ----------
function cyMesh(n){const F=[],M=9;for(let k1=0;k1<n;k1++)for(let k2=0;k2<n;k2++){const gr=[];for(let i=0;i<=M;i++){gr.push([]);for(let j=0;j<=M;j++){const x=-1+2*i/M,y=PI/2*j/M;
  const pw=(re,im,ph)=>{const r=hypot(re,im)**(2/n),a=Math.atan2(im,re)*2/n+ph;return[r*cos(a),r*sin(a)]};const ch=[Math.cosh(x)*cos(y),Math.sinh(x)*sin(y)],sh=[Math.sinh(x)*cos(y),Math.cosh(x)*sin(y)];
  const z1=pw(ch[0],ch[1],TAU*k1/n),z2=pw(sh[1],-sh[0],TAU*k2/n);gr[i].push([z1[0],z2[0],z1[1],z2[1]])}}
  for(let i=0;i<M;i++)for(let j=0;j<M;j++)F.push({v:[gr[i][j],gr[i+1][j],gr[i+1][j+1],gr[i][j+1]],c:(k1+k2)%n/n})}return F}
const CYM={};const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const PAL=[BRASS,CORAL,CYAN,BONE].map(rgb);
function drawCY(k,n,al,yaw,pitch,cx,cy,s,a=1){const M=CYM[n]||(CYM[n]=cyMesh(n)),ca=cos(al),sa=sin(al),q2=[];for(const f of M){const p=f.v.map(v=>proj(v[0],v[1],ca*v[2]+sa*v[3],yaw,pitch,cx,cy,s,.08));const u=[p[1][0]-p[0][0],p[1][1]-p[0][1],(p[1][2]-p[0][2])*s],w=[p[3][0]-p[0][0],p[3][1]-p[0][1],(p[3][2]-p[0][2])*s];const nx=u[1]*w[2]-u[2]*w[1],ny=u[2]*w[0]-u[0]*w[2],nz=u[0]*w[1]-u[1]*w[0],L=hypot(nx,ny,nz)||1;q2.push([(p[0][2]+p[2][2])/2,p,abs(nx*.35+ny*.45-nz*.82)/L,f.c])}
  q2.sort((x,y)=>y[0]-x[0]);k.save();k.globalAlpha*=a;k.lineJoin='round';for(const[d,p,l,c]of q2){const f=c*PAL.length,i=floor(f)%4,A=PAL[i],B=PAL[(i+1)%4],m=f%1,b=(.16+.84*l)*clamp(1.05-d*.17,.5,1.06);const col=A.map((v,j)=>min(255,lerp(v,B[j],m)*b)|0);k.fillStyle=k.strokeStyle=`rgb(${col})`;k.lineWidth=max(.4,s*.004);k.beginPath();p.forEach((v,j)=>j?k.lineTo(v[0],v[1]):k.moveTo(v[0],v[1]));k.closePath();k.fill();k.stroke()}k.restore()}
function ant(x,y,s,rot,a,t,col='#17110c'){g.save();g.globalAlpha*=a;g.translate(x,y);g.rotate(rot);g.scale(s,s);g.fillStyle=g.strokeStyle=col;g.lineWidth=2.6;g.lineCap='round';for(let i=-1;i<=1;i++)for(const d of[-1,1]){const w=4*sin(t*11+i*2+d);g.beginPath();g.moveTo(i*5,0);g.lineTo(i*9+w*.5,d*12);g.lineTo(i*14+w,d*20);g.stroke()}for(const d of[-1,1]){g.beginPath();g.moveTo(20,0);g.lineTo(30,d*8);g.stroke()}for(const[u,r,q3]of[[-17,12,8],[0,7,5],[15,8,7]]){g.beginPath();g.ellipse(u,0,r,q3,0,0,TAU);g.fill()}g.restore()}
const CYB=mk(420,420);
S[8]=t=>{const three=q(8,'üç')-.2,nine=q(8,'dokuz')-.2,tm=q(8,'zaman')-.4,ten=q(8,'on')-.1,wh=q(8,'altısı')-.4,far=q(8,'Uzaktan')-.2,am=q(8,'Ama',2)-.1,kr=q(8,'karınca')-.3,fz=q(8,'Fazladan')-.2,mn=q(8,'minicik')-.4,kv=q(8,'Kıvrımın')-.1;
  const A=1-ss(far-.1,far+.4,t);if(A>0){const nm=['en','boy','yükseklik'],sp=130,x0=CX-4.5*sp;for(let i=0;i<10;i++){const x=x0+i*sp;const on=i<3?ss(three+i*.15,three+.5+i*.15,t):i<9?ss(nine+(i-3)*.09,nine+.4+(i-3)*.09,t):ss(tm,tm+.5,t);if(on<=0)continue;const c=i<3?BONE:i<9?BRASS:CYAN,h=190*on,qd=ss(wh,wh+.5,t);const p=openStr(x,CY-60-h,x,CY-60+h,[[1,9,2.6+i*.2],[2,8,4+i*.31]],t+i);if(i<3||i==9)glow(p,{w:4,c,a:on*A*(1-.6*qd)});else{line(p,c,4,on*A*(.35+.5*qd),false,[10,12])}
      text(i<3?nm[i]:i<9?'?':'zaman',x,CY+190,{size:i>=3&&i<9?46:32,color:c,a:A*on*(i>=3&&i<9?1:1-.6*qd)})}
    title('9 uzay + 1 zaman = 10 boyut',CX,CY+310,{size:68,a:A*ss(ten-.1,ten+.5,t)})}
  const B=ss(far,far+.6,t)*(1-ss(fz-.1,fz+.5,t));if(B>0){const z=ss(am,kr+.6,t),r=lerp(3,165,z**1.6),y=CY-20;g.save();g.globalAlpha*=B;const gr=g.createLinearGradient(0,y-r,0,y+r);gr.addColorStop(0,'#5c4120');gr.addColorStop(.32,'#f0bd70');gr.addColorStop(.6,'#b27a35');gr.addColorStop(1,'#2d1e0e');g.fillStyle=gr;g.fillRect(0,y-r,W,2*r);
      if(z>.05){g.strokeStyle='#fff3da';g.lineWidth=2;for(let x=-200;x<W+200;x+=lerp(40,190,z)){g.globalAlpha=B*.22*z;g.beginPath();g.ellipse(x,y,r*.28,r,0,-PI/2,PI/2);g.stroke()}}g.restore();
      const th=(t-kr-.5)*1.7,wk=ss(kr+.3,kr+1,t);const xx=lerp(CX-330+(t-far)*75,CX-330+(kr+.6-far)*75,ss(kr,kr+.6,t)),yy=y-sin(th*wk)*r*.96*wk,vis=cos(th*wk);const s=lerp(.8,1.9,z);
      ant(xx+(r*.28*max(0,vis)*wk),z<.3?y-lerp(20,0,z/.3):yy,s*lerp(1,.45+.55*abs(vis),wk),-PI/2*ss(kr+.2,kr+.8,t),B*(wk<.1?1:lerp(.22,1,ss(-.15,.1,vis))),t,z<.12?BONE:'#17110c');
      title('uzaktan: tek boyut',CX,CY+280,{size:58,a:win(t,far+.2,am+.3,.5)});title('yakından: çevresi de var',CX,CY+280,{size:58,a:ss(kr+.2,kr+.8,t)*(1-ss(fz-.2,fz+.2,t))});
      if(wk>0)line(Array.from({length:60},(_,i)=>[xx+r*.28*cos(-PI/2+i/59*PI),y+r*sin(-PI/2+i/59*PI)]),BONE,3,.6*B*wk,false,[8,10])}
  const C=ss(fz,fz+.7,t);if(C>0){const z=exp(ss(mn,mn+2.2,t)*Math.log(8.6)),yaw=t*.45,al=.785+.6*sin((t-fz)*.5)*ss(kv-.5,kv+1,t),sh=ss(kv,kv+1.2,t),cx=CX,cy=CY-10,sp=150*z,sz=21*z;
    const k=CYB.getContext('2d');k.clearRect(0,0,420,420);const near=z>4;if(!near)drawCY(k,5,al,yaw,.45,210,210,130);
    g.save();g.globalAlpha*=C;for(let i=-7;i<=7;i++){const x=cx+i*sp;if(x>-50&&x<W+50)line([[x,0],[x,900]],CYAN,1.2,.28*(1-ss(4,8,z)));}for(let j=-4;j<=4;j++){const y=cy+j*sp;if(y>-50&&y<930)line([[0,y],[W,y]],CYAN,1.2,.28*(1-ss(4,8,z)))}
    if(!near)for(let i=-7;i<=7;i++)for(let j=-3;j<=3;j++){const x=cx+i*sp,y=cy+j*sp;if(x<-300||x>W+300||y<-300||y>880+sz)continue;const R=sz*1.62*1.28;g.drawImage(CYB,x-R,y-R,2*R,2*R)}
    else drawCY(g,5,al,yaw,.45,cx,cy,sz*1.28);
    g.restore();if(sh>0)glow(loop(cx,cy,330,[[3,.07+.05*sin(t*.5),3.1],[4,.06,4.3],[7,.03,6.1]],t,{tilt:1.05,spin:t*.2}),{w:5,a:sh});
    title('Calabi–Yau uzayı',1790,CY-60,{size:54,al:'right',a:ss(mn+1.7,mn+2.4,t)});text('kıvrılmış altı boyutun bir kesiti',1790,CY-5,{size:28,color:DIM,al:'right',a:ss(mn+1.7,mn+2.4,t)})}};

// ---------- 9: doğru mu? ----------
const LAND=(()=>{const R=rng(71),o=[];for(let i=0;i<24;i++){const c=mk(220,220);drawCY(c.getContext('2d'),[3,4,5,6][i%4],R()*3,R()*6,R()*2-1,110,110,56);o.push(c)}const l=[];for(let j=0;j<6;j++)for(let i=0;i<14;i++)l.push({i,j,s:floor(R()*24),d:R(),p:R()*TAU});return{o,l}})();
S[9]=t=>{const bl=q(9,'Bilmiyoruz')-.1,m=q(9,'matematikte')-.4,dn=q(9,'deneyle')-.3,u=q(9,'Üstelik')-.1,ak=q(9,'akıl')-.2,h=q(9,'hangisinin')-.2,bz=q(9,'Bazı')-.2,b2=q(9,'Bazıları')-.1;
  title('Peki, doğru mu?',CX,CY-70,{size:92,a:ss(.3,.8,t)*(1-ss(m-.4,m,t))});title('Bilmiyoruz.',CX,CY+70,{size:140,color:BRASS,a:ss(bl,bl+.35,t)*(1-ss(m-.4,m,t))});
  const o=1-ss(u-.1,u+.4,t);const a1=ss(m,m+.6,t)*o,a2=ss(dn,dn+.6,t)*o;title('Matematik',300,CY-150,{size:72,al:'left',a:a1});text('güçlü ve tutarlı',302,CY-85,{size:32,color:DIM,al:'left',a:a1});glow(openStr(780,CY-130,1620,CY-130,[[1,26,3],[2,30,4.4],[3,22,6],[5,12,8.5]],t),{w:6,a:a1});
  title('Deney',300,CY+130,{size:72,al:'left',a:a2});text('henüz doğrulama yok',302,CY+195,{size:32,color:DIM,al:'left',a:a2});line([[780,CY+150],[1620,CY+150]],DIM,4,a2*.8,false,[10,16]);
  const la=ss(u,u+.4,t)*(1-ss(bz-.1,bz+.5,t));if(la>0){const hi=ss(h,h+.6,t);for(const p of LAND.l){const k=ss(u+p.d*1.3,u+p.d*1.3+.6,t);if(k<=0)continue;const x=70+p.i*137,y=70+p.j*150+6*sin(t+p.p),s=130*k;g.save();g.globalAlpha*=la*k*(.62-.3*hi);g.drawImage(LAND.o[p.s],x-s/2,y-s/2,s,s);g.restore()}
    const na=ss(ak,ak+.6,t)*la;g.save();g.globalAlpha*=na;const r=g.createRadialGradient(CX,CY-20,60,CX,CY-20,560);r.addColorStop(0,'#080e12f5');r.addColorStop(.5,'#080e12d8');r.addColorStop(1,'#080e1200');g.fillStyle=r;g.fillRect(CX-600,CY-500,1200,960);g.restore();
    text('10',CX+10,CY-40,{size:230,al:'right',a:na*(1-hi)});text('500',CX+22,CY-112,{size:110,al:'left',a:na*(1-hi)});text('sık anılan kaba tahmin: olası kıvrılma sayısı',CX,CY+90,{size:34,color:DIM,a:na*(1-hi)});title('Hangisi bizim evrenimiz?',CX,CY-20,{size:92,color:BRASS,a:hi*la})}
  const za=ss(bz,bz+.6,t);if(za>0){const pull=-130*ss(bz+.4,bz+1.4,t)+260*ss(b2+.3,b2+1.6,t)-130*ss(b2+2.2,b2+3.6,t),y=CY-90;glow(openStr(230,y,1690,y,[[1,26,3.1],[2,24,4.7],[4,10,7]],t),{w:6,a:za});for(const x of[230,1690])dot(x,y,34,BRASS,za);dot(CX+pull,y+[[1,26,3.1],[2,24,4.7],[4,10,7]].reduce((s,[n,A,w])=>s+A*sin(n*PI*(CX+pull-230)/1460)*cos(w*t),0),70,CORAL,za);
    title('En umut verici yol',230,y+190,{size:58,al:'left',a:ss(bz+.6,bz+1.3,t)});title('Sınanması neredeyse imkânsız',1690,y+190,{size:58,al:'right',a:ss(b2+.4,b2+1.1,t)})}};

// ---------- 10: kapanış ----------
S[10]=t=>{const a=q(10,'Siz')-.5,b=q(10,'ekran')-.5,c=q(10,'uzak')-.5,d=q(10,'aynı')-.2,e=q(10,'notalarsınız')+.6;const y0=CY-10,T=t;const sm=[[1,34,2.7],[2,34,4.1],[3,22,5.9],[5,8,8.3]];const off=s=>sm.reduce((k,[n,A,w])=>k+A*sin(n*PI*s)*cos(w*T),0);
  const st=ss(d,d+1.6,t);const shp=[[HUMAN,480,a,BONE],[PHONE,960,b,CYAN],[STAR,1440,c,BRASS]];
  parts((i,p)=>{const[sh,x,cu,col]=shp[i%3],k=ss(cu+p.d*.3,cu+p.d*.3+.8,t);let px=x+sh[i][0]*.8,py=y0+sh[i][1]*.8;px=lerp(CX+p.b*1100*cos(p.a),px,k);py=lerp(CY+p.b*600*sin(p.a),py,k);px+=2*sin(t*p.v+p.ph);py+=2*cos(t*p.v*1.2+p.ph);const s=(i+.5)/NP,m=ss(d+p.d*.7,d+p.d*.7+1.3,t);px=lerp(px,240+1440*s,m);py=lerp(py,y0-off(s)*0+off(s)+(p.b-.5)*lerp(60,8,st),m);return[px,py,k*(.5+.5*p.d)*(1-.75*ss(e,e+1,t)),m>.6?BRASS:col,p.s*1.25]});
  glow(openStr(240,y0,1680,y0,sm,T),{w:6,a:ss(d+1,d+2.2,t)});
  title('Sicim Teorisi',CX,CY+235,{size:128,a:ss(e,e+.9,t)})};

// ---------- altyazı ----------
const split=w=>{const L=w.map(x=>x[0]).join(' ').length;if(L<=54)return[w];let best=1e9,at=1,n=0;for(let i=1;i<w.length;i++){n+=w[i-1][0].length+1;const c=abs(n-L/2)-(/[,:;]$/.test(w[i-1][0])?14:0);if(c<best){best=c;at=i}}return[...split(w.slice(0,at)),...split(w.slice(at))]};
for(const s of SC.slice(1)){const sen=[[]];for(const x of s.words){sen.at(-1).push(x);if(/[.?!]$/.test(x[0]))sen.push([])}
  s.cap=sen.filter(x=>x.length).flatMap(split).map(w=>({t:w.map(x=>x[0]).join(' '),a:w[0][1]+s.lead,b:w.at(-1)[2]+s.lead}));s.cap.forEach((c,i)=>{const n=s.cap[i+1];c.b=n?min(n.a-.05,c.b+.7):c.b+.5})}
// altyazı bandı: alttaki çizimleri zemine doğru eritir
const FOOT=mk(W,200);{const k=FOOT.getContext('2d');k.drawImage(BG,0,-880);k.globalCompositeOperation='destination-in';const r=k.createLinearGradient(0,0,0,200);r.addColorStop(0,'#0000');r.addColorStop(.38,'#000d');r.addColorStop(1,'#000d');k.fillStyle=r;k.fillRect(0,0,W,200)}
window.CAPS=()=>SC.slice(1).flatMap(s=>s.cap.map(c=>[s.t0+c.a-.05,s.t0+c.b,c.t]));
window.draw=T=>{const s=SC.slice(1).find(s=>T<s.t0+s.dur)||SC[10],t=T-s.t0;g.globalAlpha=1;g.globalCompositeOperation='source-over';g.drawImage(BG,0,0);S[s.i](t);
  g.globalAlpha=1;g.drawImage(FOOT,0,880);const env=min(s.i==1?1:ss(0,.45,t),1-ss(s.dur-(s.i==10?1.6:.45),s.dur-.03,t));if(env<1){g.globalAlpha=1-env;g.drawImage(BG,0,0);g.globalAlpha=1}
  const c=s.cap.find(c=>t>=c.a-.05&&t<c.b);if(c)text(c.t,CX,995,{size:38,a:min(ss(c.a-.05,c.a+.1,t),1-ss(c.b-.1,c.b,t))});
  const f=max(1-ss(0,.7,T),ss(TOTAL-1,TOTAL-.05,T));if(f>0){g.globalAlpha=f;g.fillStyle='#000';g.fillRect(0,0,W,H);g.globalAlpha=1}};
window.ready=Promise.all(['72px News','italic 72px News','38px Int'].map(f=>document.fonts.load(f,'aışğİ∞⁻¹⁰'))).then(()=>{draw(0);return TOTAL});
