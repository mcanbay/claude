'use strict';
{
const $ = id => document.getElementById(id), cv = $('sahne'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mixn = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
const V = { add: (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: a => Math.hypot(...a), norm: a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] };

/* ---------- WebGL ---------- */
const gl = cv.getContext('webgl2', { antialias: false, alpha: false, depth: false, powerPreference: 'high-performance' });
const fail = t => { $('acilis').classList.add('hata'); $('durum').textContent = t; };
if (!gl) { fail('Bu tarayıcı WebGL2 desteklemiyor. Sayfayı güncel bir Chrome, Safari, Edge ya da Firefox ile aç.'); return0(); }
function return0() { throw new Error('WebGL2 yok'); }
const hf = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'), par = gl.getExtension('KHR_parallel_shader_compile');
gl.getExtension('OES_texture_float_linear');
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); setTimeout(() => location.reload(), 800); });
function program(fs) {
  const p = gl.createProgram(), sh = [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, fs]].map(([t, s]) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); gl.attachShader(p, x); return x; });
  gl.linkProgram(p); return { p, sh, u: {} };
}
function finish(P) {
  if (!gl.getProgramParameter(P.p, gl.LINK_STATUS)) throw new Error(P.sh.map(s => gl.getShaderInfoLog(s)).join('\n') + gl.getProgramInfoLog(P.p));
  const n = gl.getProgramParameter(P.p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(P.p, i), k = a.name.replace('[0]', ''); P.u[k] = gl.getUniformLocation(P.p, a.name); }
}
const prog = { scene: program(FRAG_SCENE), taa: program(FRAG_TAA), down: program(FRAG_DOWN), up: program(FRAG_UP), fin: program(FRAG_FINAL) };
gl.bindVertexArray(gl.createVertexArray());
function target(w, h) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  hf ? gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null) : gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR);
  for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
  const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  return { t, f, w, h };
}
const drop = r => { if (r) { gl.deleteTexture(r.t); gl.deleteFramebuffer(r.f); } };
const tab = gl.createTexture(), tabBuf = new Float32Array(FIELDS * 4 * MAXN * MAXSITE);
gl.bindTexture(gl.TEXTURE_2D, tab); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, FIELDS, MAXN * MAXSITE, 0, gl.RGBA, gl.FLOAT, tabBuf);
for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST);
const noise = gl.createTexture();
{ /* 32³ gürültü */
  const r = rng(4242), d = new Uint8Array(32768); for (let i = 0; i < d.length; i++) d[i] = r() * 256;
  gl.bindTexture(gl.TEXTURE_3D, noise); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, 32, 32, 32, 0, gl.RED, gl.UNSIGNED_BYTE, d); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
  for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_3D, k, gl.LINEAR);
  for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R]) gl.texParameteri(gl.TEXTURE_3D, k, gl.REPEAT);
}

const phone = matchMedia('(pointer: coarse)').matches;
const Q = { s: phone ? .5 : .6, tier: phone ? 1 : 0, lock: false, W: 0, H: 0, lw: 0, lh: 0 };
const TIER = [[130, 14], [100, 9], [72, 0]];
let low, hist = [], bloom = [], reset = 1, frame = 0;
function layout() {
  const dpr = Math.min(devicePixelRatio || 1, 1.5), cw = cv.clientWidth, ch = cv.clientHeight, k = Math.min(1, Math.sqrt(2.6e6 / (cw * ch * dpr * dpr)));
  const W = Math.max(2, Math.round(cw * dpr * k)), H = Math.max(2, Math.round(ch * dpr * k));
  if (W !== Q.W || H !== Q.H) {
    Q.W = cv.width = W; Q.H = cv.height = H; hist.forEach(drop); bloom.forEach(drop); hist = [target(W, H), target(W, H)]; bloom = [];
    for (let i = 1; i < 7; i++) { const w = W >> i, h = H >> i; if (w < 4 || h < 4) break; bloom.push(target(w, h)); } reset = 1; Q.lw = 0;
  }
  const lw = Math.round(W * Q.s), lh = Math.round(H * Q.s); if (lw !== Q.lw || lh !== Q.lh) { drop(low); low = target(Q.lw = lw, Q.lh = lh); }
}
function pass(P, dst, set, ...tex) {
  gl.useProgram(P.p); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); const w = dst ? dst.w : Q.W, h = dst ? dst.h : Q.H; gl.viewport(0, 0, w, h);
  tex.forEach(([n, t, three], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(three ? gl.TEXTURE_3D : gl.TEXTURE_2D, t); gl.uniform1i(P.u[n], i); });
  if (P.u.uRes) gl.uniform2f(P.u.uRes, w, h); set && set(P.u); gl.drawArrays(gl.TRIANGLES, 0, 3);
}
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };

/* ---------- Yolcu ---------- */
const S = { path: null, dal: 0, pos: [0, 0, 8], vel: [0, 0, 0], yaw: 0, pitch: 0, ty: 0, tp: 0, roll: 0, auto: !still, task: null, time: 20, zoom: 0, pulse: 0, kick: 0, exp: 1, fade: 0, seen: 0, dives: 0, prev: null, idle: 0 };
let sites = [], fx = null, dirty = true;
const boot = { path: new Path([{ seed: ORIGIN, slot: -1 }], 0), dal: 0 };
const cur = () => defOf(S.path.cur.seed, S.dal), kids = () => S.path.kids;
function basis() {
  const cy = Math.cos(S.yaw), sy = Math.sin(S.yaw), cp = Math.cos(S.pitch), sp = Math.sin(S.pitch), f = [sy * cp, sp, cy * cp];
  let r = [cy, 0, -sy], u = V.cross(f, r); const c = Math.cos(S.roll), s = Math.sin(S.roll); return [V.add(V.mul(r, c), u, s), V.add(V.mul(u, c), r, -s), f];
}
const aim = d => { d = V.norm(d); S.ty = Math.atan2(d[0], d[2]); S.tp = Math.asin(clamp(d[1], -.98, .98)); };
const snap = () => { S.yaw = S.ty; S.pitch = S.tp; };
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const single = () => { sites = [{ path: S.path, dal: S.dal, x: 0, y: 0, w: 0 }]; fx = null; dirty = true; };

function land(path, dal, pos, look) {
  S.path = path; S.dal = dal; S.pos = pos || [0, .4, 8.4]; S.vel = [0, 0, 0]; S.prev = null; S.task = null; aim(look || V.sub(kids()[0].c, S.pos)); snap(); single(); arrive(); reset = 1;
}
function near() { let d = 1e9, i = -1; kids().forEach((k, j) => { const e = V.len(V.sub(S.pos, k.c)) - k.r; if (e < d) { d = e; i = j; } }); return { d, i }; }

function rebase(f, k) { S.pos = f(S.pos); if (S.prev) S.prev.pos = f(S.prev.pos); S.vel = V.mul(S.vel, k); dirty = true; S.hit = 1; S.seen++; }
const shared = fn => { const done = new Set([S.path]); fn(S.path); sites.forEach(s => { if (!done.has(s.path)) { done.add(s.path); fn(s.path); } }); };
function enter(j) {
  const k = kids()[j], m = BR / k.r; shared(p => p.enter(j)); S.zoom += Math.log10(m); rebase(p => V.mul(V.sub(p, k.c), m), m); S.dives++; Sound.cross(false); arrive();
  if (S.task && S.task.k === 'dive') S.task = S.auto ? null : { k: 'settle', t: 3 };
}
function leave() {
  const k = S.path.seat, m = k.r / BR; shared(p => p.exit()); S.zoom += Math.log10(m); rebase(p => V.add(k.c, p, m), m); Sound.cross(true); arrive();
  if (S.task && S.task.k === 'out') S.task = { k: 'back', c: k.c, r: k.r, t: 6 };
}

/* ---------- Paralel dallar ---------- */
const asp = () => cv.clientWidth / Math.max(1, cv.clientHeight), span = () => asp() * 1.2 + .7;
function rift(dir, hold) { if (fx) return; sites = [{ path: S.path, dal: S.dal, x: -dir * span(), y: 0, w: 0 }, { path: S.path, dal: S.dal + dir, x: dir * span(), y: 0, w: 0 }];
  fx = { k: 'rift', dir, t: 0, b: dir * asp() * 1.15, hold, to: null }; dirty = true; Sound.split(); names(); }
function jump(path, dal) { if (fx) { single(); } S.auto = false; S.task = null; ui(); sites = [{ path: S.path, dal: S.dal, x: -span(), y: 0, w: 0 }, { path, dal, x: span(), y: 0, w: 0 }];
  fx = { k: 'rift', dir: 1, t: 0, b: asp() * 1.15, warp: 1 }; S.vel = [0, 0, 0]; dirty = true; Sound.split(); }
function many() {
  if (fx) { if (fx.k === 'many' && fx.st === 'open') pick(0); return; }
  const a = asp(), wide = a > 1, ds = [0, 1, -1, 2, -2, 3, -3];
  sites = ds.map((d, i) => { const an = i * 1.0472 + (wide ? .25 : .6); return { path: S.path, dal: S.dal + d, x: i ? Math.cos(an) * Math.max(a * .72, .42) : 0, y: i ? Math.sin(an) * (wide ? .72 : .66) : 0, w: i ? 0 : 5 }; });
  fx = { k: 'many', st: 'in', t: 0, pick: 0 }; dirty = true; Sound.split(); names();
}
function pick(i) { if (fx?.k === 'many' && fx.st !== 'out') { fx.st = 'out'; fx.t = 0; fx.pick = i; names(); } }
function commit(i) { const s = sites[i], ch = s.path !== S.path || s.dal !== S.dal; S.dal = s.dal; if (s.path !== S.path) { S.path = s.path; S.zoom = S.path.depth * .9; } single(); if (ch) arrive(); names(); }
function stepFx(dt) {
  if (!fx) return 0; fx.t += dt;
  if (fx.k === 'rift') {
    const A = asp() * 1.15 * fx.dir;
    if (fx.hold) { fx.b += (fx.hold.x - fx.b) * (1 - Math.exp(-dt * 14)); }
    else if (fx.to !== null && fx.to !== undefined) { fx.b += (fx.to * A * 1.05 - fx.b) * (1 - Math.exp(-dt * 4.5)); if (Math.abs(fx.b) > Math.abs(A)) { commit(fx.to < 0 ? 1 : 0); return 0; } }
    else { const t = fx.t / 2.6; fx.b = A * (1 - 2 * ease(clamp(t, 0, 1))); if (t >= 1) { commit(1); return 0; } }
    sites[1].w = -2 * fx.b * fx.dir; return 1 - Math.abs(fx.b / A);
  }
  const big = 2 * Math.hypot(asp(), 1) + .8, H = sites[0];
  if (fx.st === 'in') { const t = clamp(fx.t / 1.7, 0, 1); H.w = big * .55 * (1 - ease(t)) ** 2; if (t >= 1) { fx.st = 'open'; fx.t = 0; } }
  else if (fx.st === 'open') { if (S.auto && fx.t > 7) pick(1 + Math.floor(Math.random() * 6)); }
  else { const t = clamp(fx.t / 1.5, 0, 1); sites[fx.pick].w = big * t * t; if (t >= 1) { commit(fx.pick); return 0; } }
  sites.forEach((s, i) => { s.ox = Math.sin(S.time * .3 + i * 2.1) * .05; s.oy = Math.cos(S.time * .26 + i * 1.3) * .05; }); return .8;
}

/* ---------- Uçuş ---------- */
const keys = new Set(); let thrust = 0;
function avoid(dir, skip) { kids().forEach((k, j) => { if (j === skip) return; const v = V.sub(S.pos, k.c), d = V.len(v) - k.r; if (d < 1.7) dir = V.add(dir, V.norm(v), (1.7 - d) * 1.3); }); return V.norm(dir); }
function plan() { /* otopilot: gez, bak, seç, dal */
  const K = kids(), n = S.seen, back = V.norm(S.pos); let tgt = 0, best = -9;
  K.forEach((k, j) => { const sc = Math.random() + .8 * V.dot(V.norm(V.sub(k.c, S.pos)), V.mul(back, -1)) + k.r * .4; if (sc > best) { best = sc; tgt = j; } });
  if (n === 0) tgt = 0; const a = Math.atan2(S.pos[2], S.pos[0]) + (Math.random() < .5 ? 1 : -1) * (.5 + Math.random() * .7), d = 3.4 + Math.random() * 1.8;
  return { k: 'roam', t: n === 0 ? 9 : 9 + Math.random() * 5, tgt, way: [Math.cos(a) * d, .3 + Math.random() * 1.4, Math.sin(a) * d], ev: n % 5 === 2 ? 'many' : n % 2 === 0 ? 'rift' : '', at: n === 0 ? 4.6 : 6.5, did: false };
}
function fly(dt) {
  const T = S.task, u = cur(); let want = null, spd = 0, turn = 1.3;
  if (S.auto && !T) S.task = plan();
  if (T?.k === 'roam') {
    T.t -= dt * (fx ? .35 : 1); const k = kids()[T.tgt]; let w = V.sub(T.way, S.pos); const l = V.len(w); want = avoid(l > .2 ? w : [0, .2, 0], -1); spd = 1.15 * clamp(l / 1.6, .08, 1);
    aim(V.add(V.norm(V.sub(k.c, S.pos)), V.norm(S.vel), .22)); turn = .85;
    if (T.ev && !T.did && T.t < (S.seen ? 13 : 9) - T.at) { T.did = true; T.ev === 'many' ? many() : rift(Math.random() < .5 ? 1 : -1); }
    if (T.t <= 0 && !fx) S.task = S.seen > 3 && S.seen % 6 === 5 ? { k: 'out' } : { k: 'dive', slot: T.tgt };
  } else if (T?.k === 'dive') {
    const k = kids()[T.slot], v = V.sub(k.c, S.pos), d = V.len(v) - k.r; want = d > 1 ? avoid(v, T.slot) : V.norm(v); spd = .46 * d + .36 * k.r; aim(v); turn = 2.1;
  } else if (T?.k === 'out') {
    const l = V.len(S.pos); let o = l > .6 ? V.norm(S.pos) : V.mul(basis()[2], -1); o = V.norm([o[0], o[1] * .5 + .06, o[2]]); want = l < 7 ? avoid(o, -1) : o; spd = .5 * Math.max(0, 10 - l) + 2.6; aim(V.mul(S.pos, -1)); turn = 2.4;
  } else if (T?.k === 'back') {
    const v = V.sub(S.pos, T.c), l = V.len(v); T.t -= dt; let o = V.norm(v); if (V.len(S.pos) > 7) o = V.add(o, V.norm(S.pos), -1.2); want = avoid(o, S.path.items.at(-1) && kids().findIndex(k => k.c === T.c)); spd = .5 * (l - T.r) + .36 * T.r; spd = Math.min(spd, 1.7) * clamp(T.t, 0, 1);
    aim(V.mul(v, -1)); turn = 2.4; if (T.t <= 0) S.task = null;
  } else if (T?.k === 'settle') { T.t -= dt; want = V.norm(S.vel); spd = 1.1 * T.t; if (T.t <= 0) S.task = null; }
  const [r, up, f] = basis(), has = (...k) => k.some(x => keys.has(x)) ? 1 : 0;
  const fw = has('KeyW', 'ArrowUp') - has('KeyS', 'ArrowDown') + thrust, sd = has('KeyD', 'ArrowRight') - has('KeyA', 'ArrowLeft'), ud = has('KeyR') - has('KeyF');
  if (fw || sd || ud) { manual(); want = V.norm(V.add(V.add(V.mul(f, fw), r, sd), up, ud)); const n = Math.min(near().d, 10.5 - V.len(S.pos)); spd = (.5 + .5 * Math.max(0, n)) * (has('ShiftLeft', 'ShiftRight') ? 2.6 : 1.1); }
  const g = want ? 1 - Math.exp(-dt * (S.task?.k === 'dive' || S.task?.k === 'out' || S.task?.k === 'back' ? 2.6 : 1.5)) : 1 - Math.exp(-dt * 1.6), tv = want ? V.mul(want, spd) : [0, 0, 0];
  S.vel = V.add(S.vel, V.sub(tv, S.vel), g); if (fx?.warp) S.vel = [0, 0, 0]; S.pos = V.add(S.pos, S.vel, dt);
  if (S.pos[1] < -1.35 && V.len(S.pos) < 9.4) S.pos[1] += (-1.35 - S.pos[1]) * (1 - Math.exp(-dt * 2.5));
  const q = 1 - Math.exp(-dt * (S.task && S.task.k !== 'settle' ? turn : 12)), dy = wrap(S.ty - S.yaw); S.yaw += dy * q; S.pitch += (S.tp - S.pitch) * q;
  S.roll += (clamp(-dy * .22, -.22, .22) * (S.task ? 1 : .3) - S.roll) * (1 - Math.exp(-dt * 1.4));
  if (!fx?.warp) { const n = near(); if (n.d < 0) enter(n.i); else if (V.len(S.pos) > BR) leave(); }
  S.hit = (S.hit || 0) * Math.exp(-dt * 2.6); S.pulse += (S.hit - S.pulse) * (1 - Math.exp(-dt * 7)); S.exp += (u.col.exp - S.exp) * (1 - Math.exp(-dt * 1.5)); S.kick += ((S.task?.k === 'dive' && near().d < 2.5 ? .16 : 0) - S.kick) * (1 - Math.exp(-dt * 2));
}
function manual() { S.idle = 0; hint(); if (S.auto || S.task) { S.auto = false; S.task = null; ui(); } }
function dive(j) { if (fx?.k === 'many') return; S.auto = S.auto && !!S.task; S.task = { k: 'dive', slot: j }; S.idle = 0; hint(); ui(); }

/* ---------- Çizim ---------- */
const fov = () => (asp() > 1 ? .66 : .66 + (1 - asp()) * .5) * (1 + S.kick);
const siteBuf = new Float32Array(28), camBuf = new Float32Array(7);
function draw(yarik) {
  layout();
  if (dirty) { sites.forEach((s, i) => { camBuf[i] = writeTree(tabBuf, i, s.path, s.dal); }); gl.bindTexture(gl.TEXTURE_2D, tab); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, FIELDS, MAXN * sites.length, gl.RGBA, gl.FLOAT, tabBuf, 0); dirty = false; }
  const B = basis(), m = new Float32Array(B.flat()), f = fov(), P = S.prev || { pos: S.pos, m, f }, j = [halton(frame % 16 + 1, 2) - .5, halton(frame % 16 + 1, 3) - .5];
  sites.forEach((s, i) => siteBuf.set([s.x + (s.ox || 0), s.y + (s.oy || 0), s.w, 0], i * 4));
  const t = S.time, ec = V.add(V.add(V.add(S.pos, B[2], 2.1), B[0], Math.sin(t * .6) * .7), B[1], -.25 + Math.sin(t * .9) * .25);
  pass(prog.scene, low, u => {
    gl.uniform2f(u.uJit, ...j); gl.uniform1f(u.uTime, t); gl.uniform1f(u.uFov, f); gl.uniform1f(u.uMaxN, MAXN); gl.uniform1f(u.uWarp, fx?.k === 'many' ? .16 : .3); gl.uniform1f(u.uFade, 1);
    gl.uniform3f(u.uCam, ...S.pos); gl.uniform3f(u.uEcho, ...ec); gl.uniformMatrix3fv(u.uBasis, false, m); gl.uniform1i(u.uFrame, frame); gl.uniform1i(u.uSites, sites.length); gl.uniform1i(u.uHome, 0);
    gl.uniform1i(u.uSteps, TIER[Q.tier][0]); gl.uniform1i(u.uShadow, TIER[Q.tier][1]); gl.uniform4fv(u.uSite, siteBuf); gl.uniform1fv(u.uSiteCam, camBuf);
  }, ['uTab', tab], ['uNoise', noise, true]);
  const [a, b] = [hist[frame & 1], hist[frame + 1 & 1]];
  pass(prog.taa, b, u => { gl.uniform2f(u.uLow, low.w, low.h); gl.uniform2f(u.uJit, ...j); gl.uniform3f(u.uCam, ...S.pos); gl.uniform3f(u.uPrev, ...P.pos); gl.uniformMatrix3fv(u.uB, false, m); gl.uniformMatrix3fv(u.uPB, false, P.m); gl.uniform1f(u.uFov, f); gl.uniform1f(u.uPFov, P.f); gl.uniform1f(u.uReset, reset); }, ['uCur', low.t], ['uHist', a.t]);
  bloom.forEach((d, i) => pass(prog.down, d, u => gl.uniform1f(u.uFirst, i ? 0 : 1), ['uTex', i ? bloom[i - 1].t : b.t]));
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  for (let i = bloom.length - 1; i > 0; i--) pass(prog.up, bloom[i - 1], null, ['uTex', bloom[i].t], ['uAdd', black]);
  gl.disable(gl.BLEND);
  pass(prog.fin, null, u => { gl.uniform1f(u.uExp, S.exp * S.fade); gl.uniform1f(u.uTime, performance.now() / 1000 % 100); gl.uniform1f(u.uPulse, still ? 0 : S.pulse); }, ['uTex', b.t], ['uBloom', bloom[0] ? bloom[0].t : black]);
  S.prev = { pos: S.pos.slice(), m, f }; reset = 0; frame++;
}
const black = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, black); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));

/* Kare hızına göre çözünürlük */
const perf = { acc: 0, n: 0, bad: 9, badAt: 0 };
function tune(dt, now) {
  if (Q.lock || document.hidden) return; perf.acc += dt; if (++perf.n < 24 && perf.acc < 1.2) return; const ms = perf.acc / perf.n * 1000; perf.acc = perf.n = 0;
  if (now - perf.badAt > 30) perf.bad = 9;
  if (ms > 24) { perf.bad = Q.s; perf.badAt = now; if (Q.s > .3) Q.s = Math.max(.28, Q.s * clamp(Math.sqrt(18 / ms), .6, .93)); else if (Q.tier < 2) Q.tier++; }
  else if (ms < 18.5 && Q.s < .95 && Q.s * 1.07 < perf.bad) Q.s = Math.min(.95, Q.s * 1.06);
}

/* ---------- Arayüz ---------- */
const tr = (n, d = 1) => n.toLocaleString('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d });
const orbs = [...Array(5)].map((_, i) => { const b = document.createElement('button'); b.className = 'kure'; b.type = 'button'; b.onclick = () => dive(i); $('kureler').append(b); return b; });
const shards = [...Array(7)].map((_, i) => { const b = document.createElement('button'); b.className = 'dal'; b.type = 'button'; b.onclick = () => pick(i); $('kureler').append(b); return b; });
let log = []; try { log = JSON.parse(localStorage.getItem('evren-defter') || '[]').filter(x => Path.parse(x.k)).slice(0, 60); } catch { log = []; }
function sup(n) { return String(n).replace('-', '⁻').replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]); }
function olcek() { const z = S.zoom; if (Math.abs(z) < .02) return 'Başlangıçla aynı boyda'; const a = Math.abs(z), n = 10 ** a, t = a < 6 ? Math.round(n).toLocaleString('tr-TR') : `10${sup(Math.round(a))}`; return `Başlangıçtan ${t} kat ${z > 0 ? 'küçük' : 'büyük'}`; }
function names() {
  const K = kids(), w = S.dal; orbs.forEach((b, i) => { b.hidden = !K[i]; if (K[i]) { const d = defOf(K[i].seed, w); b.textContent = K[i].seed === ORIGIN ? 'Başladığın evren' : d.ad; const s = document.createElement('small'); s.textContent = d.tur; b.append(s); } });
  const many = fx?.k === 'many' && fx.st !== 'out'; shards.forEach((b, i) => { b.hidden = !many; if (many) { const d = defOf(S.path.cur.seed, sites[i].dal); b.textContent = i ? d.ad : 'Buradasın'; const s = document.createElement('small'); s.textContent = d.tur; b.append(s); } });
  $('kureler').classList.toggle('bolundu', !!fx); document.body.classList.toggle('cok', many); $('sec').hidden = !many;
}
function arrive() {
  const u = cur(), h = $('ad'); h.textContent = u.ad; h.classList.remove('gel'); void h.offsetWidth; h.classList.add('gel'); Sound.law(u);
  $('tur').textContent = u.tur; $('not').textContent = S.path.cur.seed === ORIGIN && S.seen > 0 && S.dal === 0 ? 'Burası başladığın evren. Onu bu sefer kendi içinde buldun.' : u.not;
  const dd = S.path.depth, D = S.dal;
  $('derin').textContent = dd === 0 ? 'Başlangıç katı' : `${Math.abs(dd)} kat ${dd > 0 ? 'içeride' : 'dışarıda'}`;
  $('daln').textContent = D === 0 ? 'Asıl dal' : `${Math.abs(D)}. ${D > 0 ? 'sağ' : 'sol'} dal`;
  $('zaman').textContent = u.rate < 0 ? 'Zaman geriye akıyor' : u.rate < .9 ? `Zaman ${tr(1 / u.rate)} kat yavaş` : u.rate > 1.1 ? `Zaman ${tr(u.rate)} kat hızlı` : 'Zaman olağan akışta';
  $('olcek').textContent = olcek(); document.documentElement.style.setProperty('--ac', u.col.css[2]);
  const k = S.path.code(S.dal); if (log[0]?.k !== k) { log = [{ k, ad: u.ad, tur: u.tur, c: u.col.css }, ...log.filter(x => x.k !== k)].slice(0, 60); try { localStorage.setItem('evren-defter', JSON.stringify(log)); } catch {} }
  $('kod').value = k; try { location.replace('#' + k); } catch {} if ($('defter').open) book(); names();
}
function book() { $('liste').replaceChildren(...log.map(x => { const b = document.createElement('button'), i = document.createElement('i'), s = document.createElement('small'), t = document.createElement('span'); b.type = 'button'; i.style.background = `linear-gradient(${x.c[0]},${x.c[1]})`; i.style.borderColor = x.c[2]; t.textContent = x.ad; s.textContent = x.tur; b.append(i, t, s); b.onclick = () => go(x.k); return b; })); }
function go(k) { const p = Path.parse(k); $('kodhata').textContent = p ? '' : 'Bu kod bir evreni göstermiyor. Kod e- ile başlar.'; if (!p) return; $('defter').close(); jump(p.path, p.dal); }
function ui() { $('oto').setAttribute('aria-pressed', S.auto); }
let hinted = false; function hint() { if (!hinted) { hinted = true; $('ipucu').classList.add('git'); } }
function project(p, B) { const v = V.sub(p, S.pos), z = V.dot(v, B[2]); if (z < .05) return null; const f = fov(), x = V.dot(v, B[0]) / (z * f), y = V.dot(v, B[1]) / (z * f); return [(x / asp() * .5 + .5) * cv.clientWidth, (.5 - y * .5) * cv.clientHeight, cv.clientHeight * .5 / (z * f)]; }
function hud(now) {
  const B = basis(), quiet = S.idle > 8 && S.auto && !$('defter').open; document.body.classList.toggle('sakin', quiet);
  const W = cv.clientWidth, H = cv.clientHeight, hr = $('ad').parentElement.getBoundingClientRect(), ar = mp.clientWidth + 20; if (S.life > 11) hint();
  kids().forEach((k, i) => { const p = project(k.c, B), b = orbs[i]; const d = V.len(V.sub(k.c, S.pos)) - k.r; const y = p ? p[1] - k.r * p[2] - 12 : 0;
    const ok = p && d > .8 && p[0] > 60 && p[0] < W - 60 && y > 40 && y < H - 130 && !(p[0] < hr.right + 50 && y < hr.bottom + 46) && !(p[0] > W - ar - 50 && y < ar + 150); b.classList.toggle('gor', !!ok); b.tabIndex = ok ? 0 : -1; if (ok) b.style.transform = `translate(${p[0].toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`; });
  if (fx?.k === 'many') sites.forEach((s, i) => { { const hw = shards[i].offsetWidth / 2 + 8; shards[i].style.transform = `translate(${clamp((s.x / asp() * .5 + .5) * W, hw, W - hw).toFixed(1)}px,${clamp((.5 - s.y * .5) * H, 40, H - 205).toFixed(1)}px) translate(-50%,-50%)`; } shards[i].classList.toggle('gor', fx.st === 'open' || fx.st === 'in' && fx.t > 1); });
  if (frame % 5 === 0) chart(B);
}
/* İç içe harita: üstten görünüş, kendi içinde yinelenir */
const mp = $('harita'), mx = mp.getContext('2d'); let mhit = [];
function chart(B) {
  const n = mp.clientWidth; if (!n) return; const k = Math.min(devicePixelRatio || 1, 2); if (mp.width !== Math.round(n * k)) mp.width = mp.height = Math.round(n * k);
  mx.setTransform(k, 0, 0, k, 0, 0); mx.clearRect(0, 0, n, n); mhit = []; const c = n / 2;
  const ball = (seed, x, y, r, lv, ks) => { const u = defOf(seed, S.dal), g = mx.createLinearGradient(0, y - r, 0, y + r); g.addColorStop(0, u.col.css[0]); g.addColorStop(1, u.col.css[1]);
    mx.beginPath(); mx.arc(x, y, r, 0, 6.2832); mx.fillStyle = g; mx.fill(); mx.lineWidth = lv === 0 ? 1.5 : 1; mx.strokeStyle = u.col.css[2]; mx.globalAlpha = lv ? .8 : 1; mx.stroke(); mx.globalAlpha = 1;
    if (lv < 3 && r > 3) (ks || skeleton(seed).kids).slice().sort((a, b) => a.c[1] - b.c[1]).forEach(q => ball(q.seed, x + q.c[0] / BR * r, y - q.c[2] / BR * r, Math.max(q.r / BR * r, .8), lv + 1)); };
  ball(S.path.items.at(-2).seed, c, c, c - 1, 3); const R = c * .8; ball(S.path.cur.seed, c, c, R, 0, kids()); kids().forEach((q, i) => mhit.push([c + q.c[0] / BR * R, c - q.c[2] / BR * R, q.r / BR * R, i]));
  const x = c + S.pos[0] / BR * R, y = c - S.pos[2] / BR * R, a = Math.atan2(-B[2][2], B[2][0]); mx.save(); mx.translate(x, y); mx.rotate(a); mx.beginPath(); mx.moveTo(8, 0); mx.lineTo(-5, 5); mx.lineTo(-2.5, 0); mx.lineTo(-5, -5); mx.closePath(); mx.fillStyle = '#fff'; mx.strokeStyle = '#000'; mx.lineWidth = 2; mx.stroke(); mx.fill(); mx.restore();
}
mp.onclick = e => { const r = mp.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; const h = mhit.map(m => [Math.hypot(m[0] - x, m[1] - y) - m[2], m[3]]).sort((a, b) => a[0] - b[0])[0]; if (h && h[0] < 12) dive(h[1]); };

$('oto').onclick = () => { S.auto = !S.auto; S.task = null; hint(); ui(); };
$('par').onclick = () => { hint(); rift(1); };
$('hepsi').onclick = () => { hint(); many(); };
$('dis').onclick = () => { if (!fx) { hint(); S.task = { k: 'out' }; } };
$('ses').onclick = async () => { try { $('ses').setAttribute('aria-pressed', await Sound.toggle()); } catch { $('ses').disabled = true; } };
$('ac').onclick = () => { book(); $('defter').showModal(); }; $('kapat').onclick = () => $('defter').close();
$('defter').onclick = e => { if (e.target === $('defter')) $('defter').close(); };
$('kopya').onclick = async () => { const b = $('kopya'); try { await navigator.clipboard.writeText(S.path.code(S.dal)); b.textContent = 'Kopyalandı'; } catch { $('kod').select(); b.textContent = 'Seçildi, elle kopyala'; } setTimeout(() => b.textContent = 'Kopyala', 1800); };
$('git').onsubmit = e => { e.preventDefault(); go($('hedef').value); };

/* fare, dokunma, klavye */
for (const k of ['pointermove', 'pointerdown', 'keydown']) addEventListener(k, () => { S.idle = 0; }, { passive: true, capture: true });
const ptr = new Map(); let moved = 0, pinch = 0;
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); ptr.set(e.pointerId, [e.clientX, e.clientY]); if (ptr.size === 1) moved = 0; pinch = 0; S.idle = 0; });
cv.addEventListener('pointermove', e => {
  S.idle = 0; const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY; moved += Math.abs(dx) + Math.abs(dy);
  if (ptr.size === 2) { const [a, b] = [...ptr.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) push((d - pinch) * .02); pinch = d; moved = 99; return; }
  if (moved > 6 && fx?.k !== 'many') { if (S.task) { manual(); S.ty = S.yaw; S.tp = S.pitch; } const k = 2.1 * fov() / cv.clientHeight; S.ty -= dx * k; S.tp = clamp(S.tp + dy * k, -1.45, 1.45); }
});
const up = e => { if (!ptr.delete(e.pointerId)) return; if (e.type === 'pointerup' && moved < 7) tap(e.clientX, e.clientY); };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
function push(k) { if (fx?.k === 'many') return; const q = S.task; if (q) { manual(); S.ty = S.yaw; S.tp = S.pitch; } const n = Math.max(.25, Math.min(near().d, 10.5 - V.len(S.pos))); S.vel = V.add(S.vel, basis()[2], clamp(k, -1.2, 1.2) * (.4 + n * .5)); }
cv.addEventListener('wheel', e => { e.preventDefault(); S.idle = 0; hint(); push(-e.deltaY * (e.deltaMode ? .1 : .004)); }, { passive: false });
function tap(x, y) {
  const r = cv.getBoundingClientRect(), a = ((x - r.left) / r.width * 2 - 1) * asp(), b = 1 - (y - r.top) / r.height * 2;
  if (fx?.k === 'many') { let m = 1e9, j = 0; sites.forEach((s, i) => { const d = Math.hypot(a - s.x, b - s.y) - s.w; if (d < m) { m = d; j = i; } }); return pick(j); }
  const B = basis(), f = fov(), d = V.norm(V.add(V.add(V.mul(B[0], a * f), B[1], b * f), B[2])); let best = 1e9, j = -1;
  kids().forEach((k, i) => { const v = V.sub(k.c, S.pos), t = V.dot(v, d); if (t < 0) return; const e = Math.sqrt(Math.max(0, V.dot(v, v) - t * t)); if (e < k.r * 1.12 && t < best) { best = t; j = i; } }); if (j >= 0) dive(j);
}
addEventListener('keydown', e => { if (e.target.matches?.('input') || $('defter').open || e.metaKey || e.ctrlKey || e.altKey) return; S.idle = 0;
  const m = { Space: () => $('oto').click(), KeyE: () => rift(1), KeyQ: () => rift(-1), KeyX: () => $('hepsi').click(), KeyC: () => $('dis').click(), KeyM: () => $('ses').click(), KeyH: () => document.body.classList.toggle('gizli'), KeyL: () => $('ac').click() }[e.code];
  if (m) { if (e.code === 'Space' && e.target.matches?.('button')) return; e.preventDefault(); if (!e.repeat) { hint(); m(); } } else if (/^Digit[1-5]$/.test(e.code) && kids()[+e.code[5] - 1]) dive(+e.code[5] - 1); else { if (/^Arrow/.test(e.code)) e.preventDefault(); keys.add(e.code); } });
addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
/* kenardaki tutamak: yarığı elle aç */
const hd = $('yarik'); const hx = e => { const r = cv.getBoundingClientRect(); return ((e.clientX - r.left) / r.width * 2 - 1) * asp(); }; let grab = false;
hd.addEventListener('pointerdown', e => { if (fx) return; hd.setPointerCapture(e.pointerId); grab = true; hint(); S.idle = 0; rift(1, { x: hx(e) }); });
hd.addEventListener('pointermove', e => { if (grab && fx?.hold) { fx.hold.x = hx(e); S.idle = 0; } });
const rel = e => { if (!grab) return; grab = false; if (fx?.hold) { const tapd = fx.t < .3; fx.to = tapd || fx.hold.x < asp() * .1 ? -1 : 1; fx.hold = null; } };
hd.addEventListener('pointerup', rel); hd.addEventListener('pointercancel', rel); hd.onkeydown = e => { if (e.key === 'Enter') rift(1); };
const ile = $('ileri'); ile.onpointerdown = e => { ile.setPointerCapture(e.pointerId); thrust = 1; }; ile.onpointerup = ile.onpointercancel = () => thrust = 0;
addEventListener('hashchange', () => { const p = Path.parse(location.hash); if (p && location.hash.slice(1) !== S.path.code(S.dal)) jump(p.path, p.dal); });

/* ---------- Döngü ---------- */
let lastT = 0;
function tick(now) {
  requestAnimationFrame(tick); now /= 1000; const raw = now - lastT; lastT = now; if (window.__dur) return; step(clamp(raw, 0, .1)); if (raw < 1) tune(raw, now);
}
function step(dt) {
  S.fade = Math.min(1, S.fade + dt * .8); S.idle += dt; S.life = (S.life || 0) + dt; if (!still) S.time += dt; const y = stepFx(dt); fly(dt); draw(y); hud();
  const n = near(), frac = clamp(1 - n.d / 6, 0, 1); S.zs = mixn(S.zs ?? 0, S.path.depth + frac * frac * .9, 1 - Math.exp(-dt * 1.2)); Sound.frame(S.zs, clamp(V.len(S.vel) / 5, 0, 1), y);
}
function begin(st) {
  const h = Path.parse(st?.kod || location.hash) || boot; const first = h.path.cur.seed === ORIGIN && h.dal === 0;
  land(h.path, h.dal, st?.pos || (first ? [1.1, -.55, 8.6] : null), st ? undefined : first ? [-.13, .17, -1] : null); if (st) { S.yaw = S.ty = st.yaw; S.pitch = S.tp = st.pitch; S.auto = st.auto; S.zoom = st.zoom; S.seen = st.seen; arrive(); }
  ui(); $('acilis').classList.add('bitti'); requestAnimationFrame(t => { lastT = t / 1000; requestAnimationFrame(tick); });
}
const hot = window.claude?.hot; hot?.snapshot?.(() => S.path ? { kod: S.path.code(S.dal), pos: S.pos, yaw: S.yaw, pitch: S.pitch, auto: S.auto, zoom: S.zoom, seen: S.seen } : null);
function compile() {
  const P = Object.values(prog); if (par && !P.every(p => gl.getProgramParameter(p.p, par.COMPLETION_STATUS_KHR))) return setTimeout(compile, 60);
  try { P.forEach(finish); } catch (e) { console.error(e); fail('Ekran kartı bu evrenleri kuramadı. Başka bir tarayıcı ya da cihaz dene.'); return; }
  let started = false; const go1 = d => { if (!started) { started = true; begin(d && d.kod ? d : null); } }; hot?.ready ? hot.ready(go1) : go1(hot?.data);
}
setTimeout(compile, 30);
window.evren = { S, Q, step, land, rift, many, pick, dive, Path, get fx() { return fx; } };
}
