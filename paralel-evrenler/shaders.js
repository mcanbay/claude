'use strict';
const VERT = `#version 300 es
void main(){ vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2); gl_Position=vec4(p*2.-1.,0.,1.); }`;

/* Sahne: tek ışın, evrenlerin içinden evrenlere geçerek ilerler. */
const FRAG_SCENE = `#version 300 es
precision highp float; precision highp int; precision highp sampler3D;
out vec4 O;
uniform sampler2D uTab; uniform sampler3D uNoise;
uniform vec2 uRes, uJit; uniform float uTime, uFov, uMaxN, uWarp, uFade;
uniform vec3 uCam, uEcho; uniform mat3 uBasis; uniform int uFrame, uSites, uHome, uSteps, uShadow;
uniform vec4 uSite[7];   /* xy, ağırlık, kapanış */
uniform float uSiteCam[7];
#define ZERO min(uFrame,0)

int gRow; bool gCam;
vec4 F(int n,int f){ return texelFetch(uTab, ivec2(f, gRow+n), 0); }
mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float h21(vec2 p){ vec3 q=fract(p.xyx*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float smax(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25; }
float n3(vec3 p){ return textureLod(uNoise,p*.03125,0.).x; }
float fbm(vec3 p){ return n3(p)*.5+n3(p*2.03+7.)*.27+n3(p*4.1+3.)*.15+n3(p*8.3)*.08; }

/* şu an içinde bulunulan evren */
int gType,gN,gFirst,gPar; vec4 gP,gC[5]; vec3 gK[5];
float gT,gSig,gDome,gStar,gNeb; vec3 gSA,gSB,gMa,gMb,gAc,gSun,gSc; vec4 gPos;
vec4 gM;               /* renk karışımı, ışıma, yansıtma, renk kayması */
float gHd; int gHi;    /* en yakın küreye uzaklık */

void load(int n){
  vec4 a=F(n,0),r=F(n,9),q;
  gType=int(a.x+.5); gSig=a.y; gDome=a.w; gP=F(n,1);
  q=F(n,2); gSA=q.xyz; gStar=q.w; q=F(n,3); gSB=q.xyz; gNeb=q.w;
  gMa=F(n,4).xyz; gMb=F(n,5).xyz; gAc=F(n,6).xyz; gSun=F(n,7).xyz; gPos=F(n,8); gSc=F(n,10).xyz;
  gPar=int(r.x+(r.x<0.?-.5:.5)); gFirst=int(r.y+.5); gN=int(r.z+.5); gT=uTime*a.z+r.w;
  for(int i=0;i<5;i++) if(i<gN){ gC[i]=F(gFirst+i,8); gK[i]=mix(F(gFirst+i,6).xyz,F(gFirst+i,3).xyz,.45); }
}

float content(vec3 p){
  float d=20.; gM=vec4(0.);
  switch(gType){
  case 0:{ /* deniz */
    vec2 q=p.xz; float w=0.,a=.026,f=1.2;
    if(p.y<-1.2){ for(int i=0;i<5;i++){ q=mat2(.8,.6,-.6,.8)*q; w+=a*sin(q.x*f+gT*(.6+.25*float(i))+1.7*sin(q.y*f*.6+float(i))); f*=1.83; a*=.52; } }
    d=(p.y+2.2-w)*.85; gM=vec4(.05,0.,1.,0.);
    float R=3.4+gP.y*1.5; vec3 r=p-vec3(-1.2,-1.5,-3.); r.xz=rot(gP.x*3.+.35)*r.xz; r.xy=rot(.16)*r.xy;
    float e; if(gP.x<.6){ vec2 t=vec2(length(r.xy)-R,r.z); e=length(max(abs(t)-vec2(.11,.2),0.))-.03; }
    else { vec2 c=floor(p.xz/1.7),g=(fract(p.xz/1.7)-.5)*1.7; float h=h21(c+7.);
      float H=h>.62?(h-.62)*9.-2.2:-9.; e=max(max(abs(g.x),abs(g.y))-.17,p.y-H); e=min(e,.85-max(abs(g.x),abs(g.y))+.35); }
    if(e<d){ d=e; gM=vec4(1.,0.,.12,0.); }
  }break;
  case 1:{ /* katedral */
    vec3 q=p*.2+vec3(0.,.1,0.); float s=1.; d=-9.; float tr=0.;
    for(int i=0;i<4;i++){ vec3 a=mod(q*s,2.)-1.; s*=3.; vec3 r=abs(1.-3.*abs(a));
      float c=(min(max(r.x,r.y),min(max(r.y,r.z),max(r.z,r.x)))-1.)/s; if(c>d+.0006){ d=c; tr=float(i); } else d=max(d,c);
      q.xz=rot(gP.x>.5?.35*gP.y:0.)*q.xz; }
    d*=5.; gM=vec4(tr/3.,tr>2.5?.05:0.,.1,0.);
    vec3 z=abs(mod(p*.2+vec3(0.,.1,0.),2.)-1.); gM.y+=.9*smoothstep(.035,.0,abs(max(z.x,max(z.y,z.z))-.62))*step(1.5,tr);
  }break;
  case 2:{ /* zar */
    float f=.85+.4*gP.x; vec3 q=p*f+vec3(0.,gT*.08,0.);
    float g=dot(sin(q),cos(q.yzx)), g2=dot(sin(q*4.3+gT*.2),cos(q.zxy*4.3));
    d=(abs(g)-.16-.06*g2*gP.y)/f*.5; float v=abs(g2);
    gM=vec4(g>0.?.1+.2*v:.95,.8*smoothstep(.12,0.,v)*step(gP.z,.6),.25,0.);
  }break;
  case 3:{ /* aynalı şehir */
    float y=3.7-abs(p.y); vec2 c=floor(p.xz),f=fract(p.xz)-.5; float h=h21(c+(p.y>0.?31.:0.)); h=.25+2.7*h*h;
    float m=max(abs(f.x),abs(f.y)),b=max(m-.36,y-h); d=min(y,b); d=min(d,max(.62-m,y-2.95));
    vec3 w=fract(vec3(f,y)*vec3(9.,9.,7.)); float lit=h31(floor(vec3(p.xz*9.,y*7.))+c.xyx);
    float win=step(.2,w.z)*step(w.z,.75)*step(y,h-.08)*step(m,.40);
    gM=vec4(y<.03?0.:.35+.5*h21(c+3.),win*step(.8,lit)*1.4,y<.03?.3:.1+.3*win,0.);
  }break;
  case 4:{ /* kristaller */
    float s=2.5; vec3 q=p+vec3(0.,gT*.12,0.),c=floor(q/s); q=(fract(q/s)-.5)*s; vec3 h=h33(c+3.);
    float m=max(abs(q.x),max(abs(q.y),abs(q.z))); d=1.5-m;
    if(h.x>.3){ q.xy=rot(h.y*6.+gT*.15*(h.z-.5))*q.xy; q.yz=rot(h.z*6.+gT*.1)*q.yz; float r=.16+.16*h.y;
      vec3 a=abs(q); float e=max(max(a.x*.866+a.z*.5,a.z)-r,(a.x+a.z*.6+a.y*.42)-r*1.9)*.85; if(e<d)d=e; }
    gM=vec4(h.z,.16+.5*step(.82,h.y),.55,h.x);
  }break;
  case 5:{ /* köpük taş */
    vec3 q=p*.24+vec3(.0,.5,.0)+gP.xyz*.3; float s=1.,t1=9.,t2=9.;
    for(int i=0;i<6;i++){ q=-1.+2.*fract(.5*q+.5); float r2=dot(q,q); t1=min(t1,r2); t2=min(t2,abs(q.x)); float k=(1.08+.22*gP.w)/r2; q*=k; s*=k; }
    d=.25*abs(q.y)/s/.24*1.4; gM=vec4(clamp(t1*1.6,0.,1.),.9*smoothstep(.03,.0,t2),.15,0.);
  }break;
  case 6:{ /* halkalar */
    d=length(p)-.85; gM=vec4(0.,2.2,0.,0.); vec3 q=p;
    for(int i=0;i<6;i++){ float k=float(i); q.xy=rot(.35+gP.x+gT*(.05+.012*k))*q.xy; q.yz=rot(.5+gP.y+gT*.04)*q.yz;
      float r=length(q.xz),R=1.7+k*1.15; vec2 t=abs(vec2(r-R,q.y))-vec2(.2,.035); float e=length(max(t,0.))+min(max(t.x,t.y),0.)-.015;
      if(e<d){ d=e; float a=atan(q.z,q.x)*(12.+6.*k)/3.14159; float tick=smoothstep(.12,.06,abs(fract(a)-.5))*step(R,r);
        gM=vec4(mod(k,2.),tick*.9,.35,0.); } }
  }break;
  case 9:{ /* mercan */
    vec3 q=p*.42+vec3(0.,.95,0.); float s=.42; d=20.; float tr=0.; q.xz=rot(gT*.02)*q.xz;
    for(int i=0;i<9;i++){ vec3 a=q; a.y-=clamp(a.y,0.,.62); float e=(length(a)-.055*(1.-.2*step(1.,float(i))))/s; if(e<d){ d=e; tr=float(i); }
      q.y-=.6; q.xz=abs(q.xz); if(q.z>q.x)q.xz=q.zx; q.xy=rot(-.62-.3*gP.x-.03*sin(gT*.5+p.y))*q.xy; q.xz=rot(.35+.5*gP.y)*q.xz; q*=1.34; s*=1.34; }
    d*=.8; gM=vec4(tr/8.,tr>7.5?.9:0.,.08,0.);
  }break;
  case 10:{ /* katmanlı vadi */
    vec2 q=p.xz*.55+gP.xy*9.; float h=0.,a=1.;
    if(p.y<2.2){ for(int i=0;i<5;i++){ h+=a*sin(q.x+1.3*sin(q.y*.8+float(i))); q=mat2(1.28,1.18,-1.18,1.28)*q; a*=.47; } }
    h=.95*h+.25*dot(p.xz,p.xz)*.055; float n=3.4,hh=h*n,k=floor(hh),fr=hh-k; h=(k+smoothstep(.55,1.,fr))/n;
    d=(p.y+2.3-h)*.42; float y=p.y*n; gM=vec4(.5+.5*sin(k*2.1+gP.z*6.),.0,.04,0.);
    gM.y=.7*smoothstep(.1,.02,abs(fract(y+.1)-.12))*step(.55,fract(k*.37));
  }break;
  case 11:{ /* cıva köpüğü */
    float s=2.1; vec3 c=floor(p/s),q=(fract(p/s)-.5)*s,h=h33(c); q+=.22*sin(gT*.5+h*6.28);
    float r=h.y<.38?-1.:.2+.5*h.x*(.85+.15*sin(gT*.9+h.y*6.28)); float m=max(abs(q.x),max(abs(q.y),abs(q.z)));
    d=min(length(q)-r,1.32-m); if(d>1.32-m-1e-4)d=max(d,.05); gM=vec4(h.z,.55*step(.93,h.z),h.z>.93?.1:.95,0.);
  }break;
  case 12:{ /* dört boyutlu Julia */
    float S=3.; vec4 z=vec4(p.x,p.y-.4,p.z,0.)/S; z.xw=rot(gT*.07)*z.xw; z.yw=rot(gT*.05+gP.w)*z.yw;
    vec4 c=gP.x<.25?vec4(-.2,.6,.2,.2):gP.x<.5?vec4(-.291,-.399,.339,.437):gP.x<.75?vec4(-.213,-.041,-.563,-.56):vec4(-.45,-.447,.181,.306); c+=.03*vec4(sin(gT*.13+gP.y*6.),cos(gT*.11),sin(gT*.09),0.); float dz=1.,r2=dot(z,z),tr=r2; 
    if(r2>2.6){ d=(sqrt(r2)-1.5)*S; } else {
    for(int i=0;i<9;i++){ dz*=4.*r2; z=vec4(z.x*z.x-dot(z.yzw,z.yzw),2.*z.x*z.yzw)+c; r2=dot(z,z); tr=min(tr,r2); if(r2>8.)break; }
    d=.25*sqrt(r2/dz)*log(r2)*S; }
    gM=vec4(clamp(sqrt(tr)*1.5,0.,1.),.25*smoothstep(.12,0.,tr),.4,0.);
    float e=abs(length(p.xz)-7.2); e=max(e,abs(p.y+1.9))-.05; if(e<d){ d=e; gM=vec4(1.,.6,.2,0.); }
  }break;
  case 13:{ /* sicim */
    float s=1.5; vec2 c=floor(p.xz/s),q=(fract(p.xz/s)-.5)*s; float h=h21(c+1.),h2=h21(c+9.);
    q+=(.05+.2*h)*vec2(sin(p.y*(1.+2.*h)+gT*(1.+2.*h2)),cos(p.y*(1.3+h2)-gT*1.4)); float m=max(abs(q.x),abs(q.y));
    d=min(length(q)-.02-.02*h2,1.15-m); d*=.8; gM=vec4(h,.35+1.6*pow(.5+.5*sin(p.y*2.-gT*3.+h*40.),10.),0.,h2);
  }break;
  case 14:{ /* kitaplık */
    float s=4.6; vec3 q=(fract(p/s+.5)-.5)*s,a=abs(q),c=floor(p/s+.5); float m=max(a.x,max(a.y,a.z)); float w=s*.5-m-.34;
    float door=min(length(q.xy),min(length(q.yz),length(q.xz)))-1.2; float di=0.; gM=vec4(0.,0.,.05,0.);
    if(m>a.y+1e-4){ bool X=a.x>a.z; float u=X?q.z:q.x; vec2 g=vec2(u*11.,(q.y+2.3)*2.2),id=floor(g),f=fract(g); float side=sign(X?q.x:q.z)*(X?1.:2.);
      float h=h31(vec3(id,side*7.)+c*13.),top=.62+.28*h; bool plank=f.y>.93||f.y<.05;
      if(!plank){ di=f.y>top?.16:.02+.03*h+.035*smoothstep(.3,.5,abs(f.x-.5)); gM=vec4(.25+.75*fract(h*7.),0.,.08,h);
        if(f.y<top&&h>.93)gM.y=1.1; } }
    d=max((w+di)*.75,-door); if(-door>w-.02)gM=vec4(.1,0.,.1,0.);
  }break;
  case 15:{ /* saatler */
    float s=2.3; vec3 c=floor(p/s),q=(fract(p/s)-.5)*s,h=h33(c+5.); float m=max(abs(q.x),max(abs(q.y),abs(q.z))); d=1.4-m;
    q=h.x<.34?q.yxz:h.x<.67?q.xzy:q; float N=8.+floor(h.y*8.),R=.55+.3*h.z,r=length(q.xz);
    q.xz=rot(gT*(h.y-.5)*1.6)*q.xz; float an=atan(q.z,q.x);
    float e=r-R-.055*clamp(sin(an*N)*2.5,-1.,1.); e=max(e,R*.62-r); float A=(fract(an/6.28318*5.)-.5)*6.28318/5.;
    e=min(e,max(abs(sin(A)*r)-.045,r-R*.7)); e=min(e,r-.13); e=max(e,abs(q.y)-.08-.05*step(r,.2)); 
    d=min(d,e*.8); gM=vec4(step(.5,h.y),r<.12?1.4:0.,.5,0.);
  }break;
  }
  return d;
}

float map(vec3 p){
  float d=content(p); d=smax(d,length(p)-9.3,.5); gHd=50.; gHi=0;
  for(int i=0;i<5;i++) if(i<gN){ float e=length(p-gC[i].xyz)-gC[i].w; if(e<gHd){gHd=e;gHi=i;} }
  d=smax(d,.32-gHd,.3);
  if(gCam) d=smax(d,.5-length(p-uCam),.25);
  return d;
}

/* gök kubbesi: her evrenin iç çeperine boyalı */
vec3 dome(vec3 n){
  vec3 c=mix(gSB,gSA,smoothstep(-.05,.75,n.y)); c=mix(c,gSB*.55,smoothstep(.0,-.6,n.y));
  float s=gP.w*20.; vec3 w=n*5.+s; float f=fbm(w+2.*n3(w*.7)), g=fbm(w*1.7+11.);
  c+=gNeb*(mix(gSB,gAc,smoothstep(.45,.65,g))*pow(smoothstep(.42,.78,f),2.)*.9);
  float m=max(dot(n,gSun),0.); c+=gSc*(pow(m,18.)*.25+smoothstep(.9965,.9975,m)*2.2);
  if(gStar>0.){ for(int k=0;k<2;k++){ vec3 q=n*(k==0?34.:78.)+s,id=floor(q); vec3 h=h33(id); float r=length(fract(q)-.25-.5*h);
      c+=gStar*(k==0?1.:.55)*exp(-r*r*(k==0?500.:130.))*step(.72,h.x)*mix(vec3(1.),gAc,h.y)*(1.+4.*pow(h.z,8.))*2.2; } }
  return c;
}
/* kara delik diski ve sarmal gökada */
vec4 gas(vec3 p){
  float r=length(p.xz); 
  if(gType==7){
    float a=smoothstep(1.7,2.4,r)*smoothstep(6.4,3.,r); if(a<=0.)return vec4(0.);
    float hh=.05+.035*r; float v=exp(-p.y*p.y/(hh*hh)); if(v<.01)return vec4(0.);
    float den=0.; for(int k=0;k<2;k++){ float ph=fract(gT*.05+.5*float(k)); vec2 q=rot((ph-.5)*26.*pow(r,-1.5)+float(k)*2.)*p.xz;
      den+=(1.-abs(2.*ph-1.))*fbm(vec3(q.x*2.2,r*5.,q.y*2.2)); }
    den=pow(smoothstep(.3,.75,den),1.6)*a*v; float hot=smoothstep(4.6,1.8,r);
    float dop=1.+.65*dot(normalize(vec3(-p.z,0.,p.x)),normalize(p-uCam));
    return vec4(mix(gAc,vec3(1.,.93,.82),hot*.7)*(1.+5.*hot)*dop*dop,2.6)*den*vec4(vec3(2.4),1.);
  }
  float hh=.16+.5*exp(-r*r*.7), v=exp(-abs(p.y)/hh); if(v<.01||r>9.)return vec4(0.);
  float a=atan(p.z,p.x)+(2.4+gP.x)*log(r+.25)-gT*.06, arm=pow(.5+.5*cos(a*2.),2.4);
  vec2 q=rot(-gT*.03)*p.xz; float n=fbm(vec3(q.x,p.y*2.,q.y)*2.4+gP.y*9.), n2=n3(vec3(q.x,p.y,q.y)*9.);
  float core=exp(-(r*r+p.y*p.y*3.)*1.3), disk=exp(-r*.33)*v*(.1+arm*1.5)*smoothstep(.28,.7,n);
  vec3 c=gSc*core*5.+mix(mix(gSB,vec3(.75,.85,1.),.5),gAc,smoothstep(.55,.7,n2)*arm)*disk*3.2;
  c+=gAc*pow(n2,9.)*disk*60.; return vec4(c,.5*disk);
}

float gE; int gNext;
void seg(vec3 o,vec3 d){
  float b=dot(o,d),c=dot(o,o)-100.; gE=-b+sqrt(max(b*b-c,0.)); gNext=-1;
  for(int i=0;i<5;i++) if(i<gN){ vec3 v=o-gC[i].xyz; float bb=dot(v,d); if(bb<0.){ float h=bb*bb-dot(v,v)+gC[i].w*gC[i].w;
      if(h>0.){ float t=max(-bb-sqrt(h),0.); if(t<gE){ gE=t; gNext=i; } } } }
}

vec3 shade(vec3 p,vec3 d,float ep,out vec3 N,out float R){
  vec4 m=gM; N=vec3(0.); float ao=0.,sh=1.,ts=.06; vec3 q=p;
  int cnt=8+uShadow;
  for(int i=ZERO;i<cnt;i++){
    vec3 e=vec3(0.);
    if(i<4){ e=.5773*(2.*vec3((((i+3)>>1)&1),((i>>1)&1),(i&1))-1.); q=p+e*ep; }
    else if(i<8){ if(i==4)N=normalize(N+1e-9); q=p+N*(.04+.13*float(i-4)*float(i-3)*.5); }
    else q=p+N*ep*2.+gSun*ts;
    float h=map(q);
    if(i<4)N+=e*h; else if(i<8){ float w=.04+.13*float(i-4)*float(i-3)*.5; ao+=max(w-h,0.)/w*.33; }
    else { sh=min(sh,9.*h/ts); ts+=clamp(h,.05,.6); if(sh<.02||ts>7.)break; }
  }
  gM=m; ao=clamp(1.-ao,0.,1.); sh=clamp(sh,0.,1.); sh=sh*sh*(3.-2.*sh);
  vec3 alb=mix(gMa,gMb,m.x); alb=mix(alb,mix(gMb,gAc,.4),m.w*.35);
  float nl=max(dot(N,gSun),0.);
  vec3 amb=mix(gSB,gSA,N.y*.5+.5); amb=mix(amb,vec3(dot(amb,vec3(.33))),.25);
  vec3 c=alb*(gSc*nl*sh*2.1+amb*ao*1.15);
  c+=alb*gSc*pow(clamp(1.+dot(N,d),0.,1.),3.)*.25*ao;
  for(int i=0;i<5;i++) if(i<gN){ vec3 v=gC[i].xyz-p; float r2=dot(v,v),w=gC[i].w; v/=sqrt(r2);
    c+=alb*gK[i]*max(dot(N,v)*.7+.3,0.)*w*w*2.6/(r2+.4)*ao; }
  c+=pow(max(dot(reflect(d,N),gSun),0.),40.)*gSc*sh*(.3+m.z)*1.6;
  c+=gAc*m.y*2.;
  float fr=pow(clamp(1.+dot(N,d),0.,1.),5.); R=m.z*mix(gType==0&&m.z>.9?.06:.35,1.,fr); if(gType==11)R=m.z*(.7+.3*fr);
  return c;
}

vec3 trace(vec3 ro,vec3 rd,float dith,out float depth){
  vec3 L=vec3(0.),thr=vec3(1.),o=ro,d=rd; float sc=1.,tg=0.,t=0.,pix=1.3*uFov/uRes.y; depth=-1.;
  vec3 fog=vec3(0.); bool hit=false; float ep=.001;
  float iv=0.; vec3 ip=vec3(0.);
  for(int b=0;b<2;b++){
    hit=false; t=0.; seg(o,d); vec3 fa=mix(gSB,gSA,smoothstep(-.1,.8,d.y)); fog=fa*.68+gSc*pow(max(dot(d,gSun),0.),14.)*.16;
    int N=b==0?uSteps:uSteps/2;
    for(int i=ZERO;i<N;i++){
      if(t>=gE-1e-4){
        vec3 p=o+d*gE; float near=smoothstep(.0,.9,tg);
        if(gNext>=0){ /* bir alt evrene gir */
          vec4 cc=gC[gNext]; vec3 n=normalize(p-cc.xyz); float f=1.+dot(n,d),fr=pow(clamp(f,0.,1.),3.5)*near;
          L+=thr*(gK[gNext]*fr*1.5+gSc*pow(max(dot(reflect(d,n),gSun),0.),90.)*1.2*near); thr*=1.-fr*.75;
          o=n*10.; d=normalize(mix(d,refract(d,n,.87),near*.8)); sc*=cc.w*.1; gCam=false; load(gFirst+gNext);
        } else {      /* üst evrene çık */
          vec3 n=normalize(p); float far=smoothstep(.0,7.,tg/sc), a=mix(gDome*far,gDome,b==0?0.:1.);
          L+=thr*dome(n)*a; thr*=1.-a; if(gPar<0||dot(thr,vec3(1.))<.03){ thr*=0.; break; }
          vec4 pp=gPos; o=pp.xyz+n*pp.w*1.0002; sc*=10./pp.w; gCam=false; load(gPar);
        }
        if(depth<0.&&dot(thr,vec3(1.))<1.5)depth=tg;
        t=0.; seg(o,d); fa=mix(gSB,gSA,smoothstep(-.1,.8,d.y)); fog=fa*.68+gSc*pow(max(dot(d,gSun),0.),14.)*.16; continue;
      }
      vec3 p=o+d*t; float h=map(p); ep=max(pix*tg/sc,.0012);
      if(h<ep){ hit=true; break; }
      bool vol=gType==7||gType==8; float dl=h;
      if(vol){ dl=min(dl,max(.1,abs(p.y)*.55)*(.7+.6*dith)); if(gType==7)dl=min(dl,.12+.22*length(p)); dl=max(dl,ep*2.); }
      dl=min(dl,gE-t);
      if(vol){ vec4 g=gas(p); if(g.w>0.){ float a=exp(-g.w*dl); L+=thr*g.xyz*dl; thr*=a; } }
      float a=1.-exp(-gSig*dl); L+=thr*fog*a; thr*=1.-a;
      L+=thr*gK[gHi]*exp(-max(gHd,0.)*3.2)*dl*.32;
      if(gType==13)L+=thr*mix(gAc,gMb,gM.w)*gM.y*dl*.011/(.012+h*h*4.);
      if(gType==6)L+=thr*gSc*dl*.12/(.35+dot(p,p));
      t+=dl; tg+=dl*sc;
      if(gType==7){ p=o+d*t; float r2=dot(p,p),r=sqrt(r2); if(r<1.02){ thr*=0.; break; }
        vec3 cr=cross(p,d); d=normalize(d-1.5*1.05*dot(cr,cr)*p/(r2*r2*r)*dl); if(gE-t>1e-3){ o=p; t=0.; seg(o,d); } }
      if(dot(thr,vec3(1.))<.05)break;
    }
    if(depth<0.)depth=tg;
    if(!hit)break;
    vec3 N3; float R; vec3 p=o+d*t; vec3 c=shade(p,d,max(ep,.002),N3,R);
    if(b==1){ L+=thr*c; break; }
    L+=thr*c*(1.-R); thr*=R*mix(vec3(1.),mix(gMa,gMb,gM.x),gType==0?0.:gType==11?.22:.5); if(dot(thr,vec3(1.))<.06){ thr*=0.; break; }
    o=p+N3*max(ep,.002)*2.5; d=normalize(reflect(d,N3)); hit=false;
  }
  return L+(hit?vec3(0.):thr*fog*.6);
}

void main(){
  vec2 px=gl_FragCoord.xy+uJit, uv=(2.*px-uRes)/uRes.y; int s=0; float ed=9.; vec2 en=vec2(0.);
  if(uSites>1){ /* dalların sınırı: ağırlıklı Voronoi */
    vec2 w=uv+uWarp*(vec2(n3(vec3(uv*3.,uTime*.9)),n3(vec3(uv.yx*3.+9.,uTime*.9+4.)))-.5)+uWarp*.35*(vec2(n3(vec3(uv*13.,uTime)),n3(vec3(uv.yx*13.,uTime+5.)))-.5);
    float a=1e3,b=1e3; vec2 na=vec2(0.),nb=vec2(0.);
    for(int i=0;i<7;i++) if(i<uSites){ vec2 v=w-uSite[i].xy; float l=length(v),e=l-uSite[i].z; if(e<a){ b=a; nb=na; a=e; na=v/l; s=i; } else if(e<b){ b=e; nb=v/l; } }
    ed=b-a; en=na-nb;
  }
  gRow=s*int(uMaxN+.5); gCam=true; load(int(uSiteCam[s]+.5));
  vec2 k=uv+en*.07*exp(-ed*9.);
  vec3 rd=normalize(uBasis*vec3(k*uFov,1.)); float dep;
  float dith=fract(52.9829189*fract(dot(gl_FragCoord.xy+5.588*float(uFrame%32),vec2(.06711056,.00583715))));
  vec3 fa=gAc; vec3 c=trace(uCam,rd,dith,dep);
  if(s!=uHome){ /* öteki sen */
    vec3 v=uEcho-uCam; float l=length(v),b=max(dot(v,rd),0.),e=length(v-rd*b)/l; if(l<dep+.4)c+=mix(fa,vec3(1.),.5)*(exp(-e*e*9000.)*5.+.0009/(e*e+.0012)); }
  if(uSites>1){ c*=mix(1.,.6+.4*smoothstep(0.,.12,ed),1.); c+=mix(fa,vec3(1.,.97,.92),.6)*(exp(-ed*70.)*2.6+exp(-ed*11.)*.16); }
  if(any(isnan(c))||any(isinf(c)))c=vec3(0.);
  O=vec4(min(c*uFade,vec3(60.)),clamp(dep,0.,6e4));
}`;

/* Zamansal birikim: düşük çözünürlüklü kareleri tam çözünürlükte toplar */
const FRAG_TAA = `#version 300 es
precision highp float; out vec4 O;
uniform sampler2D uCur,uHist; uniform vec2 uRes,uLow,uJit; uniform vec3 uCam,uPrev; uniform mat3 uB,uPB; uniform float uFov,uPFov,uReset;
vec3 enc(vec3 c){ c=c/(1.+max(c.r,max(c.g,c.b))); return vec3(dot(c,vec3(.25,.5,.25)),.5*(c.r-c.b),dot(c,vec3(-.25,.5,-.25))); }
vec3 dec(vec3 c){ float t=c.x-c.z; vec3 r=vec3(t+c.y,c.x+c.z,t-c.y); return max(r,0.)/max(1.-max(r.r,max(r.g,r.b)),.004); }
vec3 hist(vec2 uv){ vec2 s=uv*uRes,c=floor(s-.5)+.5,f=s-c; vec2 w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f);
  vec2 w=w1+w2,m=(c+w2/w)/uRes,a=(c-1.)/uRes,b=(c+2.)/uRes; vec4 r=vec4(0.);
  r+=vec4(texture(uHist,vec2(m.x,a.y)).rgb,1.)*w.x*w0.y; r+=vec4(texture(uHist,vec2(a.x,m.y)).rgb,1.)*w0.x*w.y; r+=vec4(texture(uHist,m).rgb,1.)*w.x*w.y;
  r+=vec4(texture(uHist,vec2(b.x,m.y)).rgb,1.)*w3.x*w.y; r+=vec4(texture(uHist,vec2(m.x,b.y)).rgb,1.)*w.x*w3.y; return max(r.rgb/r.a,0.); }
void main(){
  vec2 uv=gl_FragCoord.xy/uRes; vec2 lp=uv*uLow-uJit; ivec2 ip=ivec2(clamp(floor(lp),vec2(0.),uLow-1.)), mx=ivec2(uLow)-1;
  vec3 m1=vec3(0.),m2=vec3(0.),cur=vec3(0.); float ws=0.,dep=1e9,wb=0.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ ivec2 q=clamp(ip+ivec2(x,y),ivec2(0),mx); vec4 s=texelFetch(uCur,q,0); vec3 c=enc(s.rgb); m1+=c; m2+=c*c;
    vec2 d=vec2(q)+.5-lp; float w=exp(-dot(d,d)*2.2); cur+=c*w; ws+=w; wb=max(wb,w); dep=min(dep,s.a); }
  cur/=ws; m1/=9.; vec3 sd=sqrt(max(m2/9.-m1*m1,0.));
  vec2 p=(2.*gl_FragCoord.xy-uRes)/uRes.y; vec3 rd=normalize(uB*vec3(p*uFov,1.)), v=(uCam+rd*dep-uPrev)*uPB;
  vec2 pu=v.xy/(max(v.z,1e-5)*uPFov); pu=(pu*uRes.y+uRes)/(2.*uRes);
  bool ok=v.z>0.&&all(greaterThan(pu,vec2(0.)))&&all(lessThan(pu,vec2(1.)))&&uReset<.5;
  vec3 c=cur; if(ok){ vec3 h=enc(hist(pu)); vec3 e=sd*1.35+.002; vec3 k=abs(h-m1)/e; float mm=max(k.x,max(k.y,k.z)); if(mm>1.)h=m1+(h-m1)/mm;
    c=mix(h,cur,mix(.05,.16,wb)); }
  O=vec4(dec(c),1.);
}`;
const FRAG_DOWN = `#version 300 es
precision highp float; out vec4 O; uniform sampler2D uTex; uniform vec2 uRes; uniform float uFirst;
void main(){ vec2 uv=gl_FragCoord.xy/uRes,e=.5/uRes; vec3 c=vec3(0.);
  for(int i=0;i<4;i++){ vec3 s=textureLod(uTex,uv+e*vec2(float(i&1)*2.-1.,float(i>>1)*2.-1.),0.).rgb; if(uFirst>.5){ float l=max(s.r,max(s.g,s.b)); s*=smoothstep(.55,1.9,l)/(1.+l*.12); } c+=s; }
  O=vec4(c*.25,1.); }`;
const FRAG_UP = `#version 300 es
precision highp float; out vec4 O; uniform sampler2D uTex,uAdd; uniform vec2 uRes;
void main(){ vec2 uv=gl_FragCoord.xy/uRes,e=1./uRes; vec3 c=vec3(0.);
  for(int i=0;i<8;i++){ float a=float(i)*.7854; c+=textureLod(uTex,uv+e*2.*vec2(cos(a),sin(a)),0.).rgb; }
  O=vec4(textureLod(uAdd,uv,0.).rgb+c*.125*.9,1.); }`;
const FRAG_FINAL = `#version 300 es
precision highp float; out vec4 O; uniform sampler2D uTex,uBloom; uniform vec2 uRes; uniform float uExp,uTime,uPulse;
vec3 aces(vec3 v){ v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v; vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.4329510)+.238081;
  return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.); }
void main(){ vec2 uv=gl_FragCoord.xy/uRes,c=uv-.5; float r2=dot(c,c); 
  float rp=length(c*vec2(uRes.x/uRes.y,1.)); vec2 w=c*uPulse*.05*sin(rp*22.-uPulse*9.)*exp(-rp*1.5); uv+=w;
  float ca=.0016*r2*4.+.006*uPulse; vec3 h; h.r=texture(uTex,uv+c*ca).r; h.g=texture(uTex,uv).g; h.b=texture(uTex,uv-c*ca).b;
  vec2 e=.75/uRes; vec3 bl=(texture(uTex,uv+vec2(e.x,0.)).rgb+texture(uTex,uv-vec2(e.x,0.)).rgb+texture(uTex,uv+vec2(0.,e.y)).rgb+texture(uTex,uv-vec2(0.,e.y)).rgb)*.25;
  h+=clamp(h-bl,-.12,.12)*.45; h+=texture(uBloom,uv).rgb*(.085+.12*uPulse); h=max(h,0.)*uExp*(1.-r2*.75);
  h=aces(h*1.25); h=mix(h*12.92,1.055*pow(h,vec3(1./2.4))-.055,step(.0031308,h));
  float g=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453); O=vec4(h+(g-.5)*.018,1.); }`;
