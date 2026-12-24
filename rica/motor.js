// WebGL2 nokta bulutu motoru. Bir A şeklinden bir B şekline akar; gündüz mürekkep, gece ışık olur.
const Motor = (() => {
  let gl, cv, W = 0, H = 0, dpr = 1, N = 110000, cizilen = N, P = {}, T = {}, vaoBos;
  const vbo = {}, D = {};
  // ---- küçük matematik
  const cik = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], nor = a => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };
  const car = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], ic = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  function bakis(g, h, yuv = 0) { const z = nor(cik(g, h)), x = nor(car(Math.abs(z[1]) > .999 ? [0, 0, -1] : [Math.sin(yuv), Math.cos(yuv), 0], z)), y = car(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -ic(x, g), -ic(y, g), -ic(z, g), 1]; }
  function carp(a, b) { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; }
  const pers = (f, a, n, u) => { const t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (u + n) / (n - u), -1, 0, 0, 2 * u * n / (n - u), 0]; };
  const don = (y, x = 0, s = 1) => { const a = Math.cos(y), b = Math.sin(y), c = Math.cos(x), d = Math.sin(x); return [a * s, d * b * s, -c * b * s, 0, 0, c * s, d * s, 0, b * s, -d * a * s, c * a * s, 0, 0, 0, 0, 1]; };

  const NOKTA_V = `#version 300 es
precision highp float;
layout(location=0) in vec4 a; layout(location=1) in vec4 b; layout(location=2) in vec4 r;
uniform mat4 vp, ma, mb; uniform vec3 goz; uniform float t, gec, savrul, gun, px, agiz, kirp, nefes, ucus, gor, tutus, koy, lamba, isin, basla, kirmizi, dikkat, hiz, olcek, soluk, sicak;
uniform vec2 bak; uniform vec3 isikR, amber;
out vec3 renk; out float mur,vur;
vec3 savur(vec3 p){return vec3(sin(p.y*2.1+t*.31+r.x*6.)+cos(p.z*1.7-t*.23),sin(p.z*1.9+t*.27+r.y*6.)+cos(p.x*2.3+t*.19),sin(p.x*1.8-t*.29+r.z*6.)+cos(p.y*2.2+t*.21));}
void canli(in vec4 s,in mat4 m,out vec3 p,out vec3 col,out float ink,out float boy){
  float k=floor(s.w+.0001),n=fract(s.w+.0001); p=s.xyz; boy=1.; float L=n; ink=n; col=mix(isikR,vec3(1.,.66,.36),sicak);
  if(k<.5){}
  else if(k<1.5){ // yüz derisi: çene ve göz kapağı
    ink=pow(1.-n,1.45)*1.05; L=n*n*1.15;
    float y=p.y/.13-.6,x=abs(p.x/.13);
    float alt=smoothstep(-4.22,-4.5,y)*smoothstep(7.2,2.,x+max(0.,y+4.)*2.); p.y-=alt*agiz*.105*(1.-.5*x/6.); p.z-=alt*agiz*.02;
    float ust=smoothstep(-4.32,-4.1,y)*smoothstep(-2.6,-3.9,y)*smoothstep(3.,1.,x); p.y+=ust*agiz*.016;
    float g=exp(-pow((x-3.15)/1.5,2.)*1.2-pow((y-2.9)/.55,2.)); float kapak=step(2.7,y)*g; p.y-=kapak*kirp*.085;
    p*=1.+.004*sin(t*1.1);
  } else if(k<2.5){ // göz: bakış ve kırpma
    float y=(p.y/.13-.6-2.62)/.46; float yan=sign(p.x); vec2 q=vec2(p.x-yan*.4095,p.y-.4186); float rr=length(q);
    float iris=1.-smoothstep(.066,.071,rr); p.xy+=bak*vec2(.052,.022)*iris; 
    ink=pow(1.-n,1.3); L=n*.62; float X=(p.x-yan*.4095)/.170; if(y>1.-2.*kirp||abs(p.y-.4186)>.053*(1.-.95*X*X)){ink=0.;L=0.;}
    if(rr<.034){col=mix(col,vec3(1.,.05,.02),kirmizi); L=mix(L,3.2,kirmizi); }
    boy=1.+kirmizi*.8*iris;
  } else if(k<3.5){ p*=mix(.72,1.28,nefes)*(1.+.035*sin(p.y*5.+t*1.3)*sin(p.x*4.-t)); ink=n*.8; L=n;
  } else if(k<4.5){ // deniz
    float w=sin(p.x*.55+t*.9)*.09+sin(p.x*.23-p.z*.61+t*.7)*.12+sin(p.z*1.3+p.x*.4+t*1.4)*.04+sin(p.x*2.1-p.z*1.7+t*2.)*.018; p.y+=w-.02;
    float te=smoothstep(.02,.22,w); L=.10+.62*te*te+.10*n; ink=.25+.5*te;
    vec2 d=p.xz; float an=atan(d.y,d.x),u=length(d); float dd=abs(mod(an-isin+1.5708,3.14159)-1.5708); float hz=exp(-dd*dd*120.)*lamba/(1.+u*.05);
    col=mix(col,amber,clamp(hz*2.2,0.,1.)); L+=hz*(.6+2.4*te); L+=lamba*.8*te*exp(-u*.16); col=mix(col,amber,lamba*.8*exp(-u*.16));
  } else if(k<5.5){ // kusursuz trafik: hepsi aynı hızda
    float yon=n>.5?1.:-1.; p.x=mod(p.x+14.+yon*t*1.1*hiz,28.)-14.; ink=1.; L=1.4; boy=1.35;
  } else if(k<6.5){ // fenerler: tutuşma dalgası
    float ac=smoothstep(n,n+.05,tutus*1.08); float pu=.62+.38*sin(t*(1.2+r.x*2.2)+r.y*40.); L=ac*pu*1.25; col=mix(amber,vec3(1.,.86,.66),r.z*.55); ink=0.; boy=1.+ac*1.0+smoothstep(.06,.0,abs(tutus*1.08-n-.03))*2.6;
  } else if(k<7.5){ float g=1.-smoothstep(.0,.09,abs(n-ucus)); float iz=smoothstep(.34,0.,ucus-n)*step(n,ucus); ink=(g*1.+iz*.55)*gor; L=ink*1.5; boy=1.+g*1.3;
  } else if(k<8.5){ // kalabalık: tek bir baş gibi sallanır
    float sa=floor(-p.z/1.5+.5); float lz=p.z+sa*1.5; float ey=dikkat*.42; float bas=smoothstep(.08,.16,p.y+.0); vec2 q=vec2(p.y-.1,lz); float c=cos(ey),e=sin(ey); vec2 q2=vec2(c*q.x-e*q.y,e*q.x+c*q.y); p.y=mix(p.y,q2.x+.1,bas); p.z=mix(p.z,q2.y-sa*1.5,bas);
    p.y+=.012*sin(t*1.2); ink=1.55*pow(1.-n,1.3)*(1.-smoothstep(4.,20.,-s.z)*.72); L=n*.7;
  } else if(k<9.5){ L=n*n*(.55+.45*sin(t*(.6+2.*r.x)+r.y*50.))*.9; ink=0.; boy=.9+.7*n;
  } else if(k<10.5){ float f=fract(n-t*.22*hiz); float d=pow(1.-abs(f-.5)*2.,10.); ink=.34+1.1*d; L=.2+1.8*d; boy=1.+d*1.2; p+=.012*savur(p*1.3);
  } else if(k<11.5){ float u=length(p.xz); L=n*(.34+.12*gun); L+=n*lamba*.55*exp(-u*.35)*smoothstep(-1.,4.,p.y); col=mix(col,amber,lamba*.65*exp(-u*.3)); ink=1.-n*.6;
  } else if(k<12.5){ col=amber; L=lamba*1.7*(.92+.08*sin(t*7.)); ink=.7;
  } else if(k<13.5){ ink=(1.-n)*.62; L=n*.36*(1.-.45*tutus);
  } else if(k<14.5){ float s1=1.-smoothstep(0.,1.,koy*1.6-r.x*.6); ink=n*s1; L=ink; p+=vec3(0.,0.,1.)*(1.-s1)*.25+savur(p)*.12*(1.-s1);
  } else if(k<15.5){ p*=1.+.03*sin(t*.35+n*9.); p.xy=mat2(cos(t*.03),sin(t*.03),-sin(t*.03),cos(t*.03))*p.xy; ink=n*.34; L=n*.3;
  } else if(k<16.5){ ink=.62; L=.42*(1.-.3*tutus); 
  } else if(k<17.5){ ink=n*.55; L=n*.35*(1.-tutus);
  } else { p.x+=sin(p.y*9.+p.z*3.+t*1.7)*.045; p.y+=sin(p.x*3.+t*1.2)*.012*step(-.01,p.y); ink=n*.8; L=n*.6; }
  p=(m*vec4(p,1.)).xyz; if(k>12.5&&k<17.5&&k!=14.&&k!=15.||k==6.){ float on=smoothstep(-.02,.10,dot(normalize(p),normalize(goz-p))); ink*=on; L*=on; } col*=L;
}
void main(){
  vec3 pa,pb,ca,cb; float ia,ib,ba,bb; 
  float g=smoothstep(r.w*.45,r.w*.45+.55,gec); 
  if(gec<=0.){canli(a,ma,pa,ca,ia,ba);pb=pa;cb=ca;ib=ia;bb=ba;} else if(gec>=1.){canli(b,mb,pb,cb,ib,bb);pa=pb;ca=cb;ia=ib;ba=bb;} else {canli(a,ma,pa,ca,ia,ba);canli(b,mb,pb,cb,ib,bb);}
  vec3 p=mix(pa,pb,g); float s=sin(g*3.14159); if(s>.001) p+=savur(p*.8+r.xyz*.7)*s*savrul*(.35+r.y);
  gl_Position=vp*vec4(p,1.); float w=max(.05,gl_Position.w);
  float kay=mix(1.,.62,s); mur=mix(ia,ib,g)*kay*soluk; 
  float dogus=smoothstep(r.x*.7,r.x*.7+.3,basla); mur*=dogus;
  renk=mix(ca,cb,g); vur=kirmizi*step(1.6,a.w)*step(a.w,2.99)*step(length(vec2(abs(a.x)-.4095,a.y-.4186)),.034);
  float bo=mix(ba,bb,g); float bz=px*bo*clamp(olcek/w,.55,2.6)*(.75+.5*r.z); gl_PointSize=max(1.,bz); float al=min(1.,bz*bz); mur*=al;
  renk*=al*dogus*kay*soluk;
}`;
  const NOKTA_F = `#version 300 es
precision highp float; in vec3 renk; in float mur,vur; uniform float gun,guc; out vec4 o;
void main(){ vec2 q=gl_PointCoord*2.-1.; float d=dot(q,q); if(d>1.)discard; float a=(1.-d*d*.55); o=vec4(renk*a*guc*max(1.-gun,vur*.8),mur*a*guc*gun); }`;
  const TAM_V = `#version 300 es
out vec2 u; void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0.,1.);}`;
  const BULANIK_F = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D s; uniform vec2 d; out vec4 o;
void main(){ vec4 c=texture(s,u)*.227; c+=(texture(s,u+d*1.385)+texture(s,u-d*1.385))*.316; c+=(texture(s,u+d*3.231)+texture(s,u-d*3.231))*.0703; o=c; }`;
  const SON_F = `#version 300 es
precision highp float; in vec2 u; uniform sampler2D s,b1,b2; uniform float gun,t,parla,karar,safak; uniform vec2 olc; uniform vec3 k0,k1,mur; out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){ vec4 a=texture(s,u); vec3 isi=a.rgb+texture(b1,u).rgb*.55+texture(b2,u).rgb*.75; 
 float v=smoothstep(1.25,.25,length((u-.5)*vec2(min(1.25,olc.x/olc.y),1.05)));
 vec3 zem=mix(k0,k1,smoothstep(0.,1.,u.y)); zem*=mix(mix(.62,1.,v),mix(.93,1.02,v),gun);
 zem+=safak*(vec3(1.,.42,.24)*exp(-pow((u.y-.02)*2.6,2.))*.75+vec3(.55,.28,.42)*exp(-pow((u.y-.35)*2.4,2.))*.28);
 float d=1.-exp(-a.a*1.25); vec3 c=mix(zem,mur,d*gun); c=c+isi-c*isi*.35; c=mix(c,vec3(1.,.93,.82),parla);
 c=c/(1.+max(vec3(0.),c-.85)*.8); c+=(h(u*olc+fract(t)*61.)-.5)*mix(.030,.022,gun); o=vec4(c*karar,1.); }`;
  const HALE_V = `#version 300 es
layout(location=0) in vec2 q; uniform vec4 m0,m1; uniform float tip; out vec2 u; void main(){u=q; gl_Position=tip<.5?vec4(m0.xy+q*m1.xy,0.,1.):vec4(mix(m0.xy,m0.zw,q.x*.5+.5)+m1.xy*q.y*mix(m1.z,m1.w,q.x*.5+.5),0.,1.);}`;
  const HALE_F = `#version 300 es
precision highp float; in vec2 u; uniform vec3 renk; uniform float tip; out vec4 o;
void main(){ float a; if(tip<.5){float d=length(u);a=pow(max(0.,1.-d),2.6)+.5*exp(-d*d*40.);} else {float x=u.x*.5+.5;a=pow(max(0.,1.-u.y*u.y),1.8)*pow(1.-x,1.35);} o=vec4(renk*a,0.); }`;

  function prog(v, f) { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const a = gl.getActiveUniform(p, i); u[a.name] = [gl.getUniformLocation(p, a.name), a.type]; } return { p, u }; }
  function ver(P, o) { for (const k in o) { const q = P.u[k]; if (!q) continue; const v = o[k], [l, t] = q; if (t === gl.FLOAT) gl.uniform1f(l, v); else if (t === gl.FLOAT_VEC2) gl.uniform2fv(l, v); else if (t === gl.FLOAT_VEC3) gl.uniform3fv(l, v); else if (t === gl.FLOAT_VEC4) gl.uniform4fv(l, v); else if (t === gl.FLOAT_MAT4) gl.uniformMatrix4fv(l, false, v); else gl.uniform1i(l, v); } }
  function hedef(w, h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; }
  function boyut() {
    const w = cv.clientWidth, h = cv.clientHeight; dpr = Math.min(devicePixelRatio || 1, Math.sqrt(2.6e6 / (w * h)), 2);
    const nw = Math.max(2, Math.round(w * dpr)), nh = Math.max(2, Math.round(h * dpr)); if (nw === W && nh === H) return; W = cv.width = nw; H = cv.height = nh;
    for (const k in T) { gl.deleteTexture(T[k].t); gl.deleteFramebuffer(T[k].f); }
    T = { ana: hedef(W, H), a1: hedef(W >> 2, H >> 2), a2: hedef(W >> 2, H >> 2), b1: hedef(W >> 4, H >> 4), b2: hedef(W >> 4, H >> 4) };
  }
  function kur(tuval, n) {
    cv = tuval; N = cizilen = n; gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!gl) return false;
    if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return false; gl.getExtension('EXT_float_blend');
    P = { n: prog(NOKTA_V, NOKTA_F), b: prog(TAM_V, BULANIK_F), s: prog(TAM_V, SON_F), h: prog(HALE_V, HALE_F) };
    const r = new Float32Array(N * 4); for (let i = 0; i < r.length; i++) r[i] = Math.random(); vbo.r = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo.r); gl.bufferData(gl.ARRAY_BUFFER, r, gl.STATIC_DRAW);
    vbo.q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo.q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); vaoBos = gl.createVertexArray(); return true;
  }
  function sekil(ad, d) { if (!vbo['s_' + ad]) vbo['s_' + ad] = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo['s_' + ad]); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); }
  let VP = null;
  const izdus = p => { const m = VP, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w, (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w, w]; };
  const ekrana = p => { const q = izdus(p); return [(q[0] * .5 + .5) * cv.clientWidth, (.5 - q[1] * .5) * cv.clientHeight, q[2]]; };
  // S: { a, b, gec, ma, mb, kam:{g,h,fov,en}, u:{...}, haleler:[{p,r,renk,ekranR}], isinlar:[{p,q,g0,g1,renk}] }
  function kamera(k) { const as = W / H, f = 2 * Math.atan(Math.tan(k.fov / 2) * Math.max(1, (k.en || 1) / as)); const p = pers(f, as, .02, 200); p[9] = -(k.yuk || 0); VP = carp(p, bakis(k.g, k.h, k.yuv || 0)); return f; }
  function ciz(S) {
    boyut(); const f = kamera(S.kam); gl.bindVertexArray(null); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.ana.f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    if (S.isinlar && S.isinlar.length || S.haleler && S.haleler.length) {
      gl.useProgram(P.h.p); gl.bindBuffer(gl.ARRAY_BUFFER, vbo.q); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); const as = W / H;
      for (const q of S.haleler || []) { const c = izdus(q.p); if (c[2] <= 0) continue; const y = q.ekranR || q.r / (c[2] * Math.tan(f / 2)); ver(P.h, { tip: 0, m0: [c[0], c[1], 0, 0], m1: [y / as, y, 0, 0], renk: q.renk }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
      for (const q of S.isinlar || []) { const a = izdus(q.p); let e = q.q, b = izdus(e), t = 1; while (b[2] < .15 && t > .05) { t *= .75; e = q.p.map((x, i) => x + (q.q[i] - x) * t); b = izdus(e); } const dx = (b[0] - a[0]) * as, dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, s = 1 / Math.tan(f / 2); ver(P.h, { tip: 1, m0: [a[0], a[1], b[0], b[1]], m1: [-dy / l / as, dx / l, q.g0 * s / a[2], Math.min(1.6, q.g1 * t * s / b[2])], renk: q.renk }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    }
    gl.useProgram(P.n.p); [['s_' + S.a, 0], ['s_' + S.b, 1], ['r', 2]].forEach(([k, i]) => { gl.bindBuffer(gl.ARRAY_BUFFER, vbo[k]); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 0, 0); });
    const tel = H / 900; ver(P.n, { ...S.u, vp: VP, ma: S.ma, mb: S.mb, goz: S.kam.g, gec: S.gec, px: (S.px || 1.5) * tel * Math.min(1.35, Math.max(1, .9 / tel)), guc: (S.guc || 1) * N / cizilen * Math.min(1, .55 + .45 * Math.min(1, W / H)) }); gl.drawArrays(gl.POINTS, 0, cizilen);
    // ışıma
    gl.disable(gl.BLEND); gl.bindVertexArray(vaoBos); gl.useProgram(P.b.p); gl.activeTexture(gl.TEXTURE0);
    const gecir = (k, h, d) => { gl.bindFramebuffer(gl.FRAMEBUFFER, h.f); gl.viewport(0, 0, h.w, h.h); gl.bindTexture(gl.TEXTURE_2D, k.t); ver(P.b, { s: 0, d }); gl.drawArrays(gl.TRIANGLES, 0, 3); };
    const x1 = 1 / T.a1.w, y1 = 1 / T.a1.h, x2 = 1 / T.b1.w, y2 = 1 / T.b1.h; gecir(T.ana, T.a2, [1 / W, 1 / H]); gecir(T.a2, T.a1, [x1, 0]); gecir(T.a1, T.a2, [0, y1]); gecir(T.a2, T.a1, [x1 * 2, 0]); gecir(T.a1, T.a2, [0, y1 * 2]); gecir(T.a2, T.b2, [x1, y1]); for (const k of [1, 2]) { gecir(T.b2, T.b1, [x2 * k, 0]); gecir(T.b1, T.b2, [0, y2 * k]); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(P.s.p);[T.ana, T.a2, T.b2].forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x.t); });
    ver(P.s, { s: 0, b1: 1, b2: 2, gun: S.u.gun, t: S.u.t, parla: S.parla || 0, karar: S.karar ?? 1, safak: S.safak || 0, olc: [W, H], k0: S.zemin[0], k1: S.zemin[1], mur: S.murekkep }); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.bindVertexArray(null);
  }
  return { kur, sekil, ciz, don, carp, izdus, ekrana, kamera, seyrelt: k => { cizilen = Math.max(24000, Math.round(cizilen * k)); return cizilen; }, get N() { return N; }, get en() { return W / H; } };
})();
