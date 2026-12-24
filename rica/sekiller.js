// Filmdeki her şey aynı nokta bulutundan yapılır. Her şekil: N x (x, y, z, tür + ton)
// tür, noktanın nasıl kıpırdayacağını ve ışığa nasıl tepki vereceğini söyler (bkz. motor.js, gölgelendirici).
const TUR = {CIZGI:0, YUZ:1, GOZ:2, KURE:3, DALGA:4, AKIS:5, FENER:6, UCUS:7, KALABALIK:8, YILDIZ:9, ZIHIN:10, KAYA:11, PENCERE:12, YUZEY:13, KOY:14, TOZ:15};

let tohum = 71;
const rnd = () => { tohum = (tohum * 1664525 + 1013904223) >>> 0; return tohum / 4294967296; };
const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2832 * rnd());
const kis = (x, a = 0, b = .98) => Math.min(b, Math.max(a, x));
const karma = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const gurultu = (x, y) => {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  return (karma(i, j) * (1 - a) + karma(i + 1, j) * a) * (1 - b) + (karma(i, j + 1) * (1 - a) + karma(i + 1, j + 1) * a) * b;
};
const fbm = (x, y, o = 4) => { let s = 0, g = .5; for (let k = 0; k < o; k++) { s += g * gurultu(x, y); x = x * 2.03 + 17; y = y * 2.03 + 5; g *= .5; } return s; };

// ağırlıklı örnekleyici: [[ağırlık, () => [x,y,z,tür,ton]], ...]
function doldur(N, parcalar) {
  const d = new Float32Array(N * 4), top = parcalar.reduce((s, p) => s + p[0], 0), kum = [];
  let k = 0; for (const p of parcalar) kum.push(k += p[0] / top);
  for (let i = 0; i < N; i++) {
    const r = rnd(); let lo = 0, hi = kum.length - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (kum[m] < r) lo = m + 1; else hi = m; }
    const p = parcalar[lo][1]();
    d[i * 4] = p[0]; d[i * 4 + 1] = p[1]; d[i * 4 + 2] = p[2]; d[i * 4 + 3] = p[3] + kis(p[4]);
  }
  return d;
}
const kenar = (a, b, ton = .9, tit = .006, tur = 0) => () => {
  const t = rnd(); return [a[0] + (b[0] - a[0]) * t + gauss() * tit, a[1] + (b[1] - a[1]) * t + gauss() * tit, a[2] + (b[2] - a[2]) * t + gauss() * tit, tur, ton];
};
function kutu(P, cx, y0, cz, w, h, d, ton = .85, yog = 1, kat = 0) {
  const x = [cx - w / 2, cx + w / 2], z = [cz - d / 2, cz + d / 2], y1 = y0 + h;
  for (const a of x) for (const c of z) P.push([h * yog * (c === z[1] ? 1 : .35), kenar([a, y0, c], [a, y1, c], ton)]);
  for (const c of z) P.push([w * yog, kenar([x[0], y1, c], [x[1], y1, c], ton)]);
  for (const a of x) P.push([d * yog * .6, kenar([a, y1, z[0]], [a, y1, z[1]], ton)]);
  if (kat) P.push([w * h * yog * kat, () => { const s = Math.floor(rnd() * h / .16) * .16; return [x[0] + w * rnd(), y0 + s, z[1], 0, .28 + .3 * rnd()]; }]);
  else P.push([w * h * yog * .8, () => { const u = rnd(), v = rnd(); return rnd() < .35 + u * .6 ? [x[0] + w * u, y0 + h * v, z[1], 0, .22 + .3 * u] : [x[1], y0 + h * v, z[0] + d * u, 0, .5]; }]);
}
const kubbe = (cx, cy, cz, r, k = 1) => () => {
  let a = rnd() * Math.PI, e = Math.asin(rnd()), x = Math.cos(a) * Math.cos(e), z = Math.sin(a) * Math.cos(e), y = Math.sin(e);
  if (rnd() < .4) { a = Math.floor(rnd() * 11) / 10 * Math.PI; x = Math.cos(a) * Math.cos(e); z = Math.sin(a) * Math.cos(e); }
  if (rnd() < .22) { e = rnd() * Math.PI; x = Math.cos(e); y = Math.sin(e); z = 0; }
  return [cx + x * r, cy + y * r * k, cz + z * r, 0, .35 + .5 * kis(x * .8 + .3)];
};
function minare(P, x, y0, z, h, r = .05) {
  P.push([h * 1.7, () => { const s = rnd() < .5 ? -1 : 1, t = rnd(); return [x + s * r * (t > .72 ? .7 : 1), y0 + t * h * .84, z, 0, .92]; }]);
  P.push([h * .7, () => { const t = rnd(); return [x + (rnd() - .5) * 2 * r * .7 * (1 - t), y0 + h * (.84 + .16 * t), z, 0, .9]; }]);
  for (const s of [.42, .72]) P.push([.35, () => [x + (rnd() - .5) * 3.4 * r, y0 + h * s + (rnd() - .5) * .025, z, 0, .95]]);
}
function cami(P, x, y, z, s) {
  P.push([5 * s, kubbe(x, y + 1.02 * s, z, .56 * s, .92)]);
  for (const k of [-1, 1]) P.push([2 * s, kubbe(x + k * .58 * s, y + .72 * s, z + .1, .34 * s)], [1 * s, kubbe(x + k * .95 * s, y + .48 * s, z + .15, .2 * s)]);
  P.push([1.6 * s, kubbe(x, y + .68 * s, z + .4 * s, .42 * s)]);
  kutu(P, x, y, z, 2.1 * s, .5 * s, .9 * s, .85, 1.3); kutu(P, x, y + .5 * s, z, 1.3 * s, .28 * s, .7 * s, .85, 1.2);
  P.push([1.6 * s, () => { const i = Math.floor(rnd() * 9), a = rnd() * Math.PI, r = .085 * s; return [x + (i - 4) * .22 * s + Math.cos(a) * r, y + .2 * s + Math.sin(a) * r, z + .46 * s, 0, .8]; }]);
  for (const k of [-1.18, 1.18]) minare(P, x + k * s, y, z + .3, 2.35 * s, .045 * s);
  for (const k of [-.86, .86]) minare(P, x + k * s, y, z - .5, 2.05 * s, .04 * s);
}

const Sekil = {
  yuz(N, V) {
    const { v, f } = V.yuz, K = .13, n = new Float32Array(v.length), A = [], g = i => [v[i * 3], v[i * 3 + 1], v[i * 3 + 2]];
    let top = 0;
    for (let i = 0; i < f.length; i += 3) {
      const [a, b, c] = [g(f[i]), g(f[i + 1]), g(f[i + 2])], u = b.map((q, k) => q - a[k]), w = c.map((q, k) => q - a[k]);
      const x = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
      for (const j of [0, 1, 2]) for (const k of [0, 1, 2]) n[f[i + j] * 3 + k] += x[k];
      A.push(top += Math.hypot(...x));
    }
    const gozde = (x, y) => { const X = (Math.abs(x) - 3.15) / 1.32, Y = (y - 2.62 - .02 * X) / (.40 * (1 - .35 * X * X)); return X * X + Y * Y < 1 && Math.abs(X) < 1; };
    const ag = (x, y) => ((x / 2.35) ** 2 + ((y + 4.27) / .2) ** 2) < 1;
    const d = new Float32Array(N * 4); let i = 0;
    const yaz = (x, y, z, t, ton) => { d[i * 4] = x * K; d[i * 4 + 1] = (y + .6) * K; d[i * 4 + 2] = (z - 2) * K; d[i * 4 + 3] = t + kis(ton); i++; };
    const L = [-.42, .55, .72];
    while (i < N * .86) {
      const r = rnd() * top; let lo = 0, hi = A.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (A[m] < r) lo = m + 1; else hi = m; }
      let a = rnd(), b = rnd(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const c = 1 - a - b, q = [f[lo * 3], f[lo * 3 + 1], f[lo * 3 + 2]];
      const h = k => v[q[0] * 3 + k] * c + v[q[1] * 3 + k] * a + v[q[2] * 3 + k] * b, m = k => n[q[0] * 3 + k] * c + n[q[1] * 3 + k] * a + n[q[2] * 3 + k] * b;
      let x = h(0), y = h(1), z = h(2), nx = m(0), ny = m(1), nz = m(2), l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
      if (gozde(x, y) || ag(x, y)) continue;
      let s = Math.max(0, nx * L[0] + ny * L[1] + nz * L[2]); s = .12 + .82 * s;
      const X = (Math.abs(x) - 3.15) / 1.32, cukur = Math.exp(-(X * X * .9 + ((y - 2.75) / 1.15) ** 2)); s -= .30 * cukur * (y > 2.6 ? 1.15 : .55);
      const kas = Math.exp(-(((y - 4.35 + .35 * ((Math.abs(x) - 3) / 2) ** 2) / .28) ** 2)) * (Math.abs(x) > 1.2 && Math.abs(x) < 5.4 ? 1 : 0); s -= .42 * kas;
      const dud = Math.exp(-((x / 2.5) ** 2 * 1.4 + ((y + 4.35) / .75) ** 2)); s -= .22 * dud;
      s -= .35 * Math.exp(-(((Math.abs(x) - .75) / .4) ** 2 + ((y + 2.35) / .22) ** 2));                                    // burun delikleri
      s += .18 * Math.exp(-((x / .45) ** 2 + ((y + 1.0) / .7) ** 2)) + .06 * Math.exp(-((x / .4) ** 2)) * (y > -1 && y < 3 ? 1 : 0);
      // kenarda çözülme: yüz bir maske gibi değil, toplanmış bir sürü gibi dursun
      const ke = kis((.42 - nz) / .42, 0, 1); if (rnd() < ke * .55) { const p = ke * rnd() * rnd() * 3.2; x += nx * p; y += ny * p + rnd() * p * .3; z += nz * p - p * .5; s = s * .8 + .1; }
      yaz(x, y, z, 1, s);
    }
    while (i < N * .93) {   // gözler
      const yan = rnd() < .5 ? -1 : 1, a = rnd() * 6.283, r = Math.sqrt(rnd()) * 1.3, x = Math.cos(a) * r, y = Math.sin(a) * r; if (Math.abs(y) > .46) continue;
      let ton = .93 - .25 * Math.max(0, y) ; if (r < .52) ton = r < .22 ? .02 : .16 + .3 * rnd() * (y < 0 ? 1.4 : .6); if (Math.hypot(x + .13, y - .15) < .08) ton = .97;
      yaz(yan * 3.15 + x, 2.62 + y, 3.55 + Math.sqrt(Math.max(0, 1.8 - r * r)) * .55 - .45, 2, ton);
    }
    while (i < N) {         // kirpik çizgisi, dudak aralığı
      if (rnd() < .6) { const yan = rnd() < .5 ? -1 : 1, t = rnd() * 2 - 1, ust = rnd() < .75 ? 1 : -1; yaz(yan * (3.15 + t * 1.34), 2.62 + ust * .42 * (1 - .92 * t * t) + gauss() * .03, 3.72 - .5 * t * t + (t * yan < 0 ? .1 : -.1), 1, .04); }
      else { const t = rnd() * 2 - 1; yaz(t * 2.4, -4.27 + .10 * Math.cos(t * 3) - .06 + gauss() * .035, 5.2 - 1.2 * t * t, 1, .03); }
    }
    for (let a = N - 1; a > 0; a--) { const b = Math.floor(rnd() * (a + 1)); for (let k = 0; k < 4; k++) { const q = d[a * 4 + k]; d[a * 4 + k] = d[b * 4 + k]; d[b * 4 + k] = q; } }   // seyreltince her yer eşit seyrelsin
    return d;
  },
  tohum(N) { return doldur(N, [[1, () => [gauss() * .012, gauss() * .012, gauss() * .012, 0, .8]]]); },
  kure(N) {
    return doldur(N, [[.72, () => { const z = 1 - 2 * rnd(), a = rnd() * 6.283, r = Math.sqrt(1 - z * z); return [r * Math.cos(a), z, r * Math.sin(a), 3, .25 + .5 * rnd()]; }],
      [.28, () => { const e = Math.floor(rnd() * 26) / 26 * Math.PI, a = rnd() * 6.283; return [Math.sin(e) * Math.cos(a), Math.cos(e), Math.sin(e) * Math.sin(a), 3, .85]; }]]);
  },
  zihin(N) {
    const D = []; for (let i = 0; i < 620; i++) { const a = rnd() * 6.283, u = Math.pow(rnd(), .6), k = Math.floor(rnd() * 3) * 2.094; const r = .15 + 2.5 * u; D.push([Math.cos(a * .35 + k + r * 1.5) * r + gauss() * .22, gauss() * .42 * (1.25 - u), Math.sin(a * .35 + k + r * 1.5) * r + gauss() * .22]); }
    const E = []; D.forEach((p, i) => { D.map((q, j) => [Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]), j]).sort((a, b) => a[0] - b[0]).slice(1, 5).forEach(([l, j]) => { if (j > i || rnd() < .3) E.push([l + .1, p, D[j], rnd()]); }); });
    for (let i = 0; i < 90; i++) { const a = D[Math.floor(rnd() * 620)], b = D[Math.floor(rnd() * 620)]; E.push([1.1, a, b, rnd(), 1]); }
    const P = E.map(([l, a, b, f, uz]) => [l, () => { const t = rnd(), h = Math.sin(t * Math.PI) * l * (uz ? .35 : .12); return [a[0] + (b[0] - a[0]) * t + gauss() * .006, a[1] + (b[1] - a[1]) * t + h * (f - .5) * 2 + gauss() * .006, a[2] + (b[2] - a[2]) * t + gauss() * .006, 10, (f + t * .5) % 1 * .95]; }]);
    const tl = E.reduce((s, e) => s + e[0], 0); P.push([tl * .3, () => { const p = D[Math.floor(rnd() * 620)]; return [p[0] + gauss() * .022, p[1] + gauss() * .022, p[2] + gauss() * .022, 10, rnd() * .95]; }]);
    return doldur(N, P);
  },
  dunya(N, V) {
    const { W, H, b64 } = V.kara, s = atob(b64), B = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) B[i] = s.charCodeAt(i);
    const kara = (x, y) => { x = (x + W) % W; if (y < 0 || y >= H) return 0; const k = y * W + x; return B[k >> 3] >> (k & 7) & 1; };
    const nok = (lat, lon, r = 1) => { const a = lat * Math.PI / 180, b = lon * Math.PI / 180; return [Math.cos(a) * Math.sin(b) * r, Math.sin(a) * r, Math.cos(a) * Math.cos(b) * r]; };
    const O = nok(41.2, 31), uzak = p => Math.acos(kis(p[0] * O[0] + p[1] * O[1] + p[2] * O[2], -1, 1)) / Math.PI;
    const kiyi = [], ic = []; for (let y = 8; y < H - 42; y++) for (let x = 0; x < W; x++) if (kara(x, y)) { const k = Math.cos((90 - (y + .5) / 2) * Math.PI / 180); (kara(x - 1, y) && kara(x + 1, y) && kara(x, y - 1) && kara(x, y + 1) ? ic : kiyi).push([x, y, k]); }
    const sec = L => { for (;;) { const q = L[Math.floor(rnd() * L.length)]; if (rnd() < q[2]) return nok(90 - (q[1] + rnd()) / 2, (q[0] + rnd()) / 2 - 180); } };
    const feneler = []; for (let i = 0; i < 1500; i++) feneler.push(sec(i < 1000 ? kiyi : ic));
    const uc = []; const sehir = [[41, 29], [55.7, 37.6], [39.9, 116.4], [38.9, -77], [51.5, -.1], [48.8, 2.3], [28.6, 77.2], [33.7, 73], [35.7, 51.4], [32, 34.8], [50.4, 30.5], [37.5, 127], [39, 125.7], [35.7, 139.7], [30, 31.2], [15.5, 32.5], [-1.3, 36.8], [-23.5, -46.6], [19.4, -99], [47.6, -122]];
    for (let i = 0; i < 64; i++) { const a = sehir[Math.floor(rnd() * 20)], b = sehir[Math.floor(rnd() * 20)]; if (a === b) continue; const p = nok(...a), q = nok(...b), w = Math.acos(kis(p[0] * q[0] + p[1] * q[1] + p[2] * q[2], -1, 1)); if (w < .12) continue; uc.push([p, q, w, rnd() * .35]); }
    return doldur(N, [
      [34, () => [...sec(ic), 13, .45 + .3 * rnd()]], [17, () => { const p = sec(kiyi); return [...p, 16, uzak(p) * .97]; }],
      [8, () => { const la = Math.floor(rnd() * 11) * 15 - 75, lo = rnd() * 360; return rnd() < .5 ? [...nok(la, lo, .997), 17, .35] : [...nok(rnd() * 160 - 80, Math.floor(lo / 15) * 15, .997), 17, .35]; }],
      [17, () => { const p = feneler[Math.floor(rnd() * 1500)], g = 1 + Math.abs(gauss()) * .004; return [p[0] * g + gauss() * .0045, p[1] * g + gauss() * .0045, p[2] * g + gauss() * .0045, 6, uzak(p) * .97]; }],
      [16, () => { const [p, q, w, f] = uc[Math.floor(rnd() * uc.length)], t = rnd(), a = Math.sin((1 - t) * w) / Math.sin(w), b = Math.sin(t * w) / Math.sin(w), h = 1 + Math.sin(t * Math.PI) * (.06 + w * .13); return [(p[0] * a + q[0] * b) * h, (p[1] * a + q[1] * b) * h, (p[2] * a + q[2] * b) * h, 7, f + t * .6]; }],
      [8, () => { const z = 1 - 2 * rnd(), a = rnd() * 6.283, r = Math.sqrt(1 - z * z), R = 14 + rnd() * 10; return [r * Math.cos(a) * R, z * R, r * Math.sin(a) * R, 9, rnd() * .9]; }]]);
  },
  sehir(N) {
    const P = [], tepe = x => .12 + .5 * Math.exp(-(((x + 2.6) / 3.2) ** 2)) + .55 * Math.exp(-(((x - 5.6) / 2.4) ** 2)) + .12 * Math.sin(x * 1.3);
    // tarihî yarımada
    cami(P, -3.3, tepe(-3.3) + .02, -4, .95); cami(P, -.2, tepe(-.2), -3.6, .55); cami(P, -6.7, tepe(-6.7), -4.2, .6);
    for (let i = 0; i < 95; i++) { const x = -10.5 + i * .215 + rnd() * .1, y = tepe(x), h = .12 + rnd() * .3; if (Math.abs(x + 3.3) < 1.2 || Math.abs(x + .2) < .7 || Math.abs(x + 6.7) < .75) { kutu(P, x, y * .35, -3.0, .2, .14 + rnd() * .12, .2, .7, .9); continue; } kutu(P, x, y * (.4 + .6 * rnd()), -3.4, .16 + rnd() * .14, h, .2, .72, 1); }
    // kule
    { const x = 5.6, y = tepe(5.6), z = -3.2; P.push([3.4, () => { const s = rnd() < .5 ? -1 : 1, t = rnd(); return [x + (rnd() < .6 ? s : rnd() * 2 - 1) * .26, y + t * 1.35, z, 0, .85]; }], [1.3, () => { const t = rnd(); return [x + (rnd() * 2 - 1) * .3 * (1 - t), y + 1.45 + t * .62, z, 0, .85]; }], [.8, () => [x + (rnd() * 2 - 1) * .33, y + 1.36 + (rnd() < .5 ? 0 : .09), z, 0, .95]]); for (let i = 0; i < 9; i++) P.push([.12, () => [x - .2 + (i % 5) * .1 + gauss() * .008, y + .95 + Math.floor(i / 5) * .22 + rnd() * .1, z + .02, 0, .9]]); }
    // yeni şehir: hepsi aynı aralıkta, hepsi aynı dizide
    for (let r = 0; r < 2; r++) for (let i = 0; i < 27; i++) { const x = -13 + i + r * .5, h = 1.5 + 2.1 * Math.exp(-(((x - 1.5) / 5) ** 2)) + r * .7 + (i % 3) * .12; kutu(P, x, 0, -9 - r * 3, .46, h, .46, .5 - r * .12, .62, 1.0); }
    // köprü
    const kab = x => 1.05 + 1.62 * ((Math.abs(x) - 0) / 5.2) ** 2 * 1.0, Z = 1.6, D = .88;
    for (const s of [-1, 1]) for (const dz of [-.13, .13]) { P.push([5.6, kenar([s * 5.2 - .07, 0, Z + dz], [s * 5.2 - .05, 2.75, Z + dz], 1)], [5.6, kenar([s * 5.2 + .07, 0, Z + dz], [s * 5.2 + .05, 2.75, Z + dz], 1)]); for (const h of [.55, 1.3, 1.9, 2.7]) P.push([.4, kenar([s * 5.2, h, Z - .13], [s * 5.2, h, Z + .13], 1)], [.4, kenar([s * 5.2 - .06, h, Z + dz], [s * 5.2 + .06, h, Z + dz], 1)]); }
    for (const dz of [-.13, .13]) { P.push([9, () => { const x = (rnd() * 2 - 1) * 5.2; return [x, kab(x) + gauss() * .006, Z + dz, 0, 1]; }]); for (const s of [-1, 1]) P.push([6, () => { const t = rnd(); return [s * (5.2 + t * 6), 2.7 - 1.82 * t + gauss() * .005, Z + dz, 0, .95]; }]); for (let i = -25; i <= 25; i++) { const x = i * .2; P.push([Math.max(.05, (kab(x) - D) * .7), kenar([x, D, Z + dz], [x, kab(x), Z + dz], .55, .003)]); } P.push([16, () => [(rnd() * 2 - 1) * 14, D - rnd() * .05, Z + dz, 0, .95]]); }
    P.push([9, () => { const i = Math.floor(rnd() * 56), ser = rnd() < .5 ? 1 : -1; return [-14 + i * .5 + gauss() * .03, D + .035 + rnd() * .04, Z + ser * .07, 5, ser > 0 ? .75 : .25]; }]);
    // kıyı ve su
    P.push([9, () => [(rnd() * 2 - 1) * 14, .02 + rnd() * .05, -2.9 + rnd() * .1, 0, .8]]);
    const say = P.reduce((s, p) => s + p[0], 0);
    const ust = P.slice(); P.push([say * .17, () => { let r = rnd() * say, k = 0; while (k < ust.length - 1 && (r -= ust[k][0]) > 0) k++; const p = ust[k][1](); return [p[0] + gauss() * .03, -p[1] * .55 - .02, p[2] + .02, 18, p[4] * .5]; }]);
    P.push([say * .16, () => { const z = -2.8 + 11 * rnd() ** 1.5; return [(rnd() * 2 - 1) * (13 - z * .4), 0, z, 18, .15 + .3 * rnd()]; }]);
    return doldur(N, P);
  },
  kalabalik(N) {
    const goz = [0, 1.75, 5];
    const ortulu = (px, py, pz, r) => { for (let q = 0; q < r; q++) { const zq = -q * 1.5 + .05, t = (goz[2] - zq) / (goz[2] - pz), x = goz[0] + (px - goz[0]) * t, y = goz[1] + (py - goz[1]) * t + 1.35, c = Math.round(x / 1.15), dx = Math.abs(x - c * 1.15); if (q === 2 && c === 1) continue; if (dx * dx / .0137 + (y - 1.62) ** 2 / .0225 < 1 || (y < 1.42 && y > .84 && dx < .27) || (y <= .9 && dx < .16)) return true; } return false; };
    const F = [];   // tek bir yer boş: orada durması gereken kişi, bir fenerde
    for (let r = 0; r < 10; r++) for (let c = -14; c <= 14; c++) { if (r === 2 && c === 1) continue; const x = c * 1.15, z = -r * 1.5, d = 6.4 - z; if (Math.abs(x) > d * .95 + .8) continue; const cek = (dn = 0) => {
      const q = rnd(), a = rnd() * Math.PI; let X, Y, Zz, b; const cev = () => .03 + .8 * Math.sin(a) ** 2 + .12 * rnd();   // kenar koyu, orta açık: kalem çizgisi gibi
      if (q < .30) { const e = Math.asin(rnd() * 2 - 1), c = Math.cos(e); X = Math.cos(a) * c * .108; Y = 1.63 + Math.sin(e) * .145; Zz = Math.sin(a) * c * .11; if (Y < 1.55) X *= 1 - (1.55 - Y) * 2.2; b = Math.sin(a) * c; b = .05 + .85 * b * b; const sac = Y > 1.675 - .35 * Math.abs(X) - .02 * Math.sin(X * 60) || Math.abs(X) > .094 && Y > 1.58; if (sac) b = .04 + .2 * rnd(); }
      else if (q < .34) { X = Math.cos(a) * .045; Y = 1.42 + rnd() * .09; Zz = Math.sin(a) * .045; b = .1 + .4 * rnd(); }
      else if (q < .64) { const t = rnd(), w = t < .13 ? .06 + .145 * Math.sqrt(t / .13) : .205 - .055 * Math.sin((t - .13) * 2.6); X = Math.cos(a) * w; Y = 1.44 - t * .6; Zz = Math.sin(a) * .1; b = t < .15 ? .05 + .3 * rnd() : cev(); }
      else if (q < .79) { const s = rnd() < .5 ? -1 : 1, t = rnd(); X = s * (.222 + .03 * Math.sin(t * 2.6)) + Math.cos(a) * .036; Y = 1.35 - t * .6; Zz = Math.sin(a) * .04; b = cev(); }
      else { const s = rnd() < .5 ? -1 : 1, t = rnd(); X = s * .078 + Math.cos(a) * (.078 - .028 * t); Y = .86 - t * .84; Zz = Math.sin(a) * .06; b = cev(); }
      if (ortulu(x + X, Y - 1.35, z + Zz, r)) return dn > 25 ? [x, -9, z, 8, .98] : cek(dn + 1); return [x + X, Y - 1.35, z + Zz, 8, b];
    }; F.push([1 / Math.pow(d, 1.2), () => cek()]); }
    return doldur(N, F);
  },
  // Haritanın sınır noktaları: izleyici bunları birleştirir
  SINIR: [[-1.75, .55], [-1.28, 1.12], [-.42, 1.30], [.48, 1.16], [1.22, .72], [1.52, -.05], [1.08, -.72], [.2, -1.0]],
  KOYLER: [[-2.35, 1.25], [-1.3, 1.78], [.2, 1.85], [1.35, 1.62], [2.15, .95], [2.5, .05], [2.1, -.85], [1.2, -1.45], [2.95, 1.55]],
  harita(N) {
    const yuk = (x, y) => fbm(x * .75 + 3.1, y * .75 + 8.2, 5) * 1.15 + .13 * y + .10 * x - .32, P = [];
    P.push([46, () => { for (;;) { const x = (rnd() * 2 - 1) * 4.4, y = (rnd() * 2 - 1) * 3.7, h = yuk(x, y); if (h < .02) continue; const k = h * 20, u = Math.abs(k - Math.round(k)), kalin = Math.round(k) % 4 === 0; if (u < (kalin ? .10 : .055)) return [x, y, h * .7, 0, kalin ? .75 : .42]; } }]);
    P.push([15, () => { for (;;) { const x = (rnd() * 2 - 1) * 4.4, y = (rnd() * 2 - 1) * 3.7, h = yuk(x, y); if (Math.abs(h) < .007) return [x, y, 0, 0, 1]; } }]);
    P.push([8, () => { for (;;) { const x = (rnd() * 2 - 1) * 4.4, y = (rnd() * 2 - 1) * 3.7, h = yuk(x, y); if (h < -.02) { const u = Math.abs(h) * 26; if (Math.abs(u - Math.round(u)) < .06) return [x, y, 0, 0, .22]; } } }]);
    P.push([13, () => { for (;;) { const a = rnd() * 6.283, r = Math.abs(gauss()) * .42, x = Math.cos(a) * r * 1.25 - .1, y = Math.sin(a) * r + .12; const gx = Math.abs(x * 11 - Math.round(x * 11)), gy = Math.abs(y * 11 - Math.round(y * 11)); if (Math.max(gx, gy) < .34 && yuk(x, y) > 0) return [x, y, Math.max(0, yuk(x, y)) * .7 + .01, 0, .85]; } }]);
    for (const [x, y] of this.KOYLER) P.push([.75, () => { const i = Math.floor(rnd() * 11), a = i * 2.4, r = .028 * Math.sqrt(i + .4); return [x + Math.cos(a) * r + (rnd() - .5) * .03, y + Math.sin(a) * r + (rnd() - .5) * .03, .12, 14, .9]; }], [.5, () => { const a = rnd() * 6.283; return [x + Math.cos(a) * .15, y + Math.sin(a) * .15, .12, 14, .7]; }]);
    return doldur(N, P);
  },
  LAMBA: [0, 4.86, 0],
  fener(N) {
    const zem = (x, z) => { const a = Math.atan2(z, x), r = Math.hypot(x * .8, z) * (1 + .95 * (fbm(Math.cos(a) * 1.9 + 4, Math.sin(a) * 1.9 + 9, 4) - .45)); const t = kis((3.3 - r) / 1.6, 0, 1); if (t <= 0) return -1; const q = 1 - t, y = 1.55 * Math.pow(t, .5) + (Math.abs(fbm(x * 1.5 + 7, z * 1.5 + 3, 5) - .5) * 2.4 - .28) * Math.min(1, q * 2.2); return Math.max(.01, y); };
    const gov = (r0, r1, y0, y1, ton) => () => { const a = rnd() * 6.283, t = rnd(), r = r0 + (r1 - r0) * t, s = Math.cos(a) * -.7 + Math.sin(a) * .35; return [Math.cos(a) * r, y0 + (y1 - y0) * t, Math.sin(a) * r, 11, ton ?? kis(.32 + .42 * s, .1)]; };
    const cem = (r, y, k = .012) => () => { const a = rnd() * 6.283; return [Math.cos(a) * r, y + gauss() * k, Math.sin(a) * r, 11, .85]; };
    const P = [
      [30, () => { const t = rnd(), d = 1 + 46 * t * t * t + 6 * t, a = (rnd() - .5) * 2.3; return [Math.sin(a) * d * 1.15, 0, 13 - Math.cos(a) * d * 1.05, 4, rnd()]; }],
      [16, () => { const a = rnd() * 6.283, r = 78 * Math.sqrt(rnd()) + 2; return [Math.cos(a) * r, 0, Math.sin(a) * r * .8 - 14, 4, rnd()]; }],
      [19, () => { for (;;) { const x = (rnd() * 2 - 1) * 5, z = (rnd() * 2 - 1) * 4, y = zem(x, z); if (y < 0) continue; const e = .05, nx = zem(x - e, z) - zem(x + e, z), nz = zem(x, z - e) - zem(x, z + e), l = Math.hypot(nx, 2 * e, nz); if (rnd() > .25 + Math.hypot(nx, nz) * 3) continue; return [x, y, z, 11, kis(.16 + .3 * (nx * -.6 + 2 * e * .5 + nz * .2) / l + .12 * rnd())]; } }],
      [11, gov(.46, .30, 1.5, 4.35)], [2.2, cem(.46, 1.56)], [1.4, cem(.385, 2.9)], [2.4, cem(.45, 4.38, .018)], [1.4, cem(.45, 4.62, .006)], [1, () => { const a = Math.floor(rnd() * 18) / 18 * 6.283; return [Math.cos(a) * .45, 4.38 + rnd() * .24, Math.sin(a) * .45, 11, .8]; }],
      [1.5, () => { const a = Math.floor(rnd() * 10) / 10 * 6.283; return [Math.cos(a) * .25, 4.42 + rnd() * .75, Math.sin(a) * .25, 11, .75]; }], [1, cem(.27, 5.18)], [1.6, () => { const a = rnd() * 6.283, e = Math.asin(rnd()); return [Math.cos(a) * Math.cos(e) * .28, 5.18 + Math.sin(e) * .24, Math.sin(a) * Math.cos(e) * .28, 11, .5]; }], [.4, () => [gauss() * .006, 5.42 + rnd() * .3, gauss() * .006, 11, .9]],
      [1.4, () => { const s = 1.65 + Math.floor(rnd() * 3) * .85, a = 1.2; return [Math.cos(a) * .44 + gauss() * .03, s + .3 + rnd() * .16, Math.sin(a) * .44, 11, .9]; }],
      [9, () => { const z = Math.pow(rnd(), .7), a = rnd() * 6.283, r = 90; return [Math.cos(a) * Math.cos(z * 1.45) * r, Math.sin(z * 1.45) * r * .8 + 3, Math.sin(a) * Math.cos(z * 1.45) * r, 9, rnd() * .95]; }],
      [4, () => { const x = -70 + 140 * rnd(), h = Math.max(0, fbm(x * .08 + 4, 2) * 9 - 2.4) * kis((Math.abs(x + 4) - 14) / 26, 0, 1); return [x, h * Math.sqrt(rnd()), -58, 11, .12 + .1 * rnd()]; }]];
    // bekçinin evi
    const E = [-1.25, 1.42, .55], w = .95, h = .42, d = .6, ev = (a, b, t = .8) => P.push([Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) * 1.3, kenar(a.map((q, i) => q + E[i]), b.map((q, i) => q + E[i]), t * .62, .004, 11)]);
    for (const x of [-w / 2, w / 2]) { for (const z of [-d / 2, d / 2]) { ev([x, 0, z], [x, h, z]); ev([x, h, z], [x, h + .28, 0]); } ev([x, h, -d / 2], [x, h, d / 2]); }
    ev([-w / 2, h + .28, 0], [w / 2, h + .28, 0]); for (const z of [-d / 2, d / 2]) ev([-w / 2, h, z], [w / 2, h, z]);
    P.push([1.6, () => { const t = rnd(); return [E[0] + (rnd() - .5) * w, E[1] + h + .28 * t, E[2] + d / 2 * (1 - t), 11, .22]; }], [.9, () => [E[0] + .16 + rnd() * .17, E[1] + .14 + rnd() * .16, E[2] + d / 2 + .01, 12, .95]], [1.6, () => [E[0] + (rnd() - .5) * w, E[1] + rnd() * h, E[2] + d / 2, 11, .3]]);
    return doldur(N, P);
  },
  bosluk(N) {
    return doldur(N, [[1, () => { const a = rnd() * 6.283, b = Math.floor(rnd() * 7), r = .5 + b * .42; return [Math.cos(a) * r * 1.5, Math.sin(a) * r, gauss() * .03 - b * .2, 15, .5 + b * .06]; }]]);
  },
  yazi(N, metin, font, gen) {
    const c = document.createElement('canvas'), W = c.width = 1400, H = c.height = 420, x = c.getContext('2d', { willReadFrequently: true });
    x.font = font; x.textAlign = 'center'; x.textBaseline = 'middle'; const o = x.measureText(metin).width; x.save(); x.translate(W / 2, H / 2 + 18); const k = Math.min(1, 1340 / o); x.scale(k, k); x.fillText(metin, 0, 0); x.restore();
    const p = x.getImageData(0, 0, W, H).data, L = []; let x0 = W, x1 = 0; for (let i = 0; i < H; i++) for (let j = 0; j < W; j++) if (p[(i * W + j) * 4 + 3] > 120) { L.push(j, i); if (j < x0) x0 = j; if (j > x1) x1 = j; }
    const s = gen / (x1 - x0), m = (x0 + x1) / 2;
    return doldur(N, [[.93, () => { const q = Math.floor(rnd() * L.length / 2) * 2; return [(L[q] + rnd() - m) * s, (H / 2 + 8 - L[q + 1] - rnd()) * s, gauss() * .02, 0, .55 + .4 * rnd()]; }], [.07, () => { const q = Math.floor(rnd() * L.length / 2) * 2, r = Math.abs(gauss()) * .22; return [(L[q] - m) * s + gauss() * r, (H / 2 - L[q + 1]) * s + gauss() * r, gauss() * .5, 0, .3]; }]]);
  }
};
