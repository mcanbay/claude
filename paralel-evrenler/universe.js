'use strict';
/* Evrenlerin üretimi. Bir evren iki sayıyla belirlenir:
   seed  -> iskelet (içindeki kürelerin yeri, boyu, tohumları)
   dal   -> paralel dal (aynı iskelet, başka yasa, başka malzeme, başka renk)
   Her evren, yerel ölçüde yarıçapı BR olan bir küredir. */
const BR = 10, MAXKID = 5, FIELDS = 11, MAXN = 200, MAXSITE = 7;

function hash32(a, b = 0) {
  let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul((b + 0x7f4a7c15) | 0, 0xc2b2ae35);
  h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15;
  return h >>> 0;
}
function rng(s) {
  return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const lin = h => [1, 3, 5].map(i => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; });

/* gök tepe, gök ufuk, malzeme A, malzeme B, vurgu, güneş, pozlama */
const PALETTES = [
  ['#04101f', '#1d5468', '#0c2532', '#e8d9bd', '#ffab5e', '#ffd3a1', 1.25],
  ['#2f7480', '#f6d6ae', '#b3401f', '#f3e2c8', '#ffd9a0', '#fff0d2', .92],
  ['#b9cfd2', '#f5efe2', '#f7f5ef', '#2346a3', '#f0402c', '#fff6e6', .8],
  ['#13030a', '#9c1f20', '#2b0c10', '#eab59b', '#ff4a26', '#ffb08a', 1.2],
  ['#6d2408', '#f7b02c', '#4c180b', '#ffe2a0', '#fff0b0', '#ffe9b8', .9],
  ['#0b3a3b', '#9ddfc3', '#f2eee0', '#16594f', '#ff7350', '#fff3dc', .95],
  ['#060608', '#3b2b12', '#101014', '#c8923a', '#ffc95c', '#ffe0a6', 1.35],
  ['#7fb9e6', '#ffcdd8', '#fff1ea', '#ee7f9b', '#ffe052', '#fff4e0', .82],
  ['#010f0e', '#04504a', '#0a2b2b', '#28d8ae', '#d6ff63', '#c9ffe9', 1.3],
  ['#26282b', '#bdb8ad', '#4f4d4a', '#ece7db', '#ff3a1a', '#fff5e6', .95],
  ['#aebfcf', '#f2ecdf', '#1732b4', '#f6f2e8', '#ffcf00', '#fffaf0', .82],
  ['#0a1734', '#dc6b45', '#38222e', '#f2b18a', '#76ddff', '#ffc39a', 1.1],
  ['#451d2c', '#e8a898', '#f7e4d8', '#8b3547', '#2ccfbd', '#ffe6d6', .95],
  ['#02182a', '#2cb48c', '#dff0f6', '#124059', '#a4ffd6', '#dcfff4', 1.15],
  ['#1b2a10', '#c9d86a', '#2d3b1a', '#f4f0c8', '#ff8fb0', '#fdffd8', 1.0],
  ['#0a0a0c', '#5d6470', '#e9e9ea', '#17181b', '#ff2f55', '#ffffff', 1.1],
].map(p => ({ skyA: lin(p[0]), skyB: lin(p[1]), ma: lin(p[2]), mb: lin(p[3]), ac: lin(p[4]), sun: lin(p[5]), exp: p[6], css: [p[0], p[1], p[4]] }));
const DARK = [0, 3, 6, 8, 11, 13, 15];

/* Dünya türleri. sis: ışık sönümü aralığı. kub: gök kubbesinin örtücülüğü */
const TYPES = [
  { ad: 'Sonsuz deniz', not: 'Ufku olmayan bir su. Gökteki evrenler suda ikinci kez var oluyor.', sis: [.018, .04] },
  { ad: 'Katedral', not: 'Her sütun, kendisinin küçük kopyalarından örülmüş.', sis: [.05, .09] },
  { ad: 'Zar', not: 'Tek bir yüzey bütün uzayı ikiye bölüyor. İki taraf hiç buluşmuyor.', sis: [.06, .11] },
  { ad: 'Aynalı şehir', not: 'Yukarısı da aşağısı da zemin. Düşecek bir yön yok.', sis: [.06, .1] },
  { ad: 'Kristal yağmuru', not: 'Kristaller düşmüyor, yalnızca dönüyor.', sis: [.04, .08] },
  { ad: 'Köpük taş', not: 'Kürelerin arasını küreler dolduruyor, onların arasını yine küreler.', sis: [.06, .1] },
  { ad: 'Halkalar', not: 'Merkezdeki yıldızı saran halkalar birbirine hiç değmeden dönüyor.', sis: [.02, .05] },
  { ad: 'Kara delik', not: 'Işık burada düz gitmiyor. Gördüğün yer, baktığın yer değil.', sis: [.004, .012], koyu: 1 },
  { ad: 'Galaksi', not: 'Tek bir sarmal gökada, bütün evren bundan ibaret.', sis: [.004, .012], koyu: 1 },
  { ad: 'Mercan', not: 'Dallar her çatallanmada aynı kararı veriyor.', sis: [.045, .08] },
  { ad: 'Katmanlı vadi', not: 'Zaman tabaka tabaka çökelmiş. Her basamak bir çağ.', sis: [.04, .075] },
  { ad: 'Cıva köpüğü', not: 'Damlalar nefes alıyor ve her biri bütün evreni yansıtıyor.', sis: [.035, .07] },
  { ad: 'Dördüncü boyut', not: 'Dört boyutlu bir cismin, üç boyuta düşen kesiti.', sis: [.02, .045] },
  { ad: 'Sicim', not: 'Madde yok, yalnızca titreşim var.', sis: [.05, .085], koyu: 1 },
  { ad: 'Kitaplık', not: 'Yazılabilecek bütün kitaplar burada. Senin hayatın da bir rafta.', sis: [.05, .09] },
  { ad: 'Saatler', not: 'Çarklar aynı anı ölçmüyor.', sis: [.045, .08] },
];
const RATES = [1, 1, 1, .3, 2.2, -1, -1];

/* Türkçe ünlü uyumuyla özel ad */
function nameOf(seed, dal) {
  const r = rng(hash32(seed, 77 + dal * 13)), back = r() < .5;
  const V = back ? 'aaıou' : 'eeiöü', C = 'bdghklmnrstvyzçş', E = 'nrlşzmky';
  const pick = s => s[Math.floor(r() * s.length)];
  let s = r() < .4 ? pick(V) + pick('lnrvyzhs') : pick(C) + pick(V) + (r() < .35 ? pick('lnr') : '');
  const n = r() < .35 ? 2 : 1;
  for (let i = 0; i < n; i++) s += pick('dghklmnrsvyz') + pick(V);
  if (r() < .75) s += pick(E);
  return s[0].toLocaleUpperCase('tr') + s.slice(1);
}

const ORIGIN = 0x1e7a11;
/* Yukarı ve aşağı birbirinin tam tersi: up(down(s)) === s. Böylece her evrenin tek ve değişmez bir üst evreni vardır,
   dışarı çıkıp geri dönen yolcu aynı evreni bulur. */
const MUL = 0x2c9277b5, INV = (() => { let x = MUL; for (let i = 0; i < 5; i++) x = Math.imul(x, 2 - Math.imul(MUL, x)); return x; })();
const up = s => { s = Math.imul(s ^ 0x5bd1e995, MUL); return (s ^ (s >>> 16)) >>> 0; };
const down = s => { s = s ^ (s >>> 16); return (Math.imul(s, INV) ^ 0x5bd1e995) >>> 0; };
const mainSlot = (s, n) => hash32(s, 0x51) % n;
const skelCache = new Map(), defCache = new Map();
function trim(m, n) { if (m.size > n) for (const k of m.keys()) { m.delete(k); if (m.size <= n / 2) break; } }

/* İskelet: içerideki evrenler. Her dalda aynıdır. */
function skeleton(seed) {
  let s = skelCache.get(seed); if (s) return s;
  const r = rng(hash32(seed, 1)), kids = [];
  if (seed === ORIGIN) {
    [[-.9, 1.15, 1.6, 1.75], [3.5, .55, .2, 1.3], [-4.6, 1.5, -1.6, 1.45], [1.7, 3.5, -3.6, 1.6], [6.0, 2.3, -3.6, 1.15]]
      .forEach((c, i) => kids.push({ c: c.slice(0, 3), r: c[3], seed: hash32(seed, 100 + i) }));
  } else {
    const want = 3 + Math.floor(r() * 3);
    for (let t = 0; t < 300 && kids.length < want; t++) {
      const a = r() * 6.2832, d = 2.8 + r() * 4.2, y = -.5 + r() * 4.6, q = .95 + r() * .8;
      const c = [Math.cos(a) * d, y, Math.sin(a) * d];
      if (Math.hypot(...c) + q > 8.5) continue;
      if (kids.every(k => Math.hypot(k.c[0] - c[0], k.c[1] - c[1], k.c[2] - c[2]) > k.r + q + .9))
        kids.push({ c, r: q, seed: hash32(seed, 100 + kids.length) });
    }
    /* Bazı evrenlerin içinde, yolculuğun başladığı evren durur. */
    if (hash32(seed, 5) % 6 === 0) kids[(mainSlot(seed, kids.length) + 1) % kids.length].seed = ORIGIN;
  }
  kids[mainSlot(seed, kids.length)].seed = down(seed);
  s = { kids }; skelCache.set(seed, s); trim(skelCache, 4000); return s;
}

/* Yasa: tür, renk, zaman. Dal değişince bu değişir. */
function defOf(seed, dal) {
  const key = seed + ':' + dal; let u = defCache.get(key); if (u) return u;
  const r = rng(hash32(seed, 1000 + dal * 7919));
  let type = Math.floor(r() * TYPES.length), pal = Math.floor(r() * PALETTES.length);
  if (TYPES[type].koyu) pal = DARK[Math.floor(r() * DARK.length)];
  let rate = RATES[Math.floor(r() * RATES.length)];
  const P = [r(), r(), r(), r()];
  let open = .1 + .5 * r() * r();
  if (seed === ORIGIN && dal === 0) { type = 0; pal = 0; rate = 1; open = .07; P[0] = .2; P[1] = .3; }
  const T = TYPES[type], p = PALETTES[pal];
  const a = r() * 6.2832, e = .35 + r() * .5, sun = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)];
  if (seed === ORIGIN && dal === 0) { sun[0] = -.55; sun[1] = .3; sun[2] = -.78; }
  const org = seed === ORIGIN && dal === 0;
  u = { seed, dal, type, pal, rate, P, open, sun, sig: (T.sis[0] + (T.sis[1] - T.sis[0]) * r()) * .72, col: p, ad: nameOf(seed, dal), tur: T.ad, not: T.not,
    stars: DARK.includes(pal) ? .6 + r() * .4 : 0, neb: org ? .4 : DARK.includes(pal) ? .3 + r() * .7 : .15 * r(), phase: r() * 50 };
  defCache.set(key, u); trim(defCache, 6000); return u;
}

/* Yukarı doğru da sonsuz: bir evrenin içinde durduğu üst evren. */
function parentOf(seed) { const s = up(seed); return { seed: s, slot: mainSlot(s, skeleton(s).kids.length) }; }

/* Yol: [{seed, slot}] en dıştan şimdiki evrene. slot, bir üsttekinin içindeki sıra. */
class Path {
  constructor(items, depth) { this.items = items; this.depth = depth; this.grow(); }
  grow() { while (this.items.length < 3) { const p = parentOf(this.items[0].seed); this.items[0].slot = p.slot; this.items.unshift({ seed: p.seed, slot: -1 }); } }
  get cur() { return this.items[this.items.length - 1]; }
  kidsAt(i) { return skeleton(this.items[i].seed).kids; }
  get kids() { return this.kidsAt(this.items.length - 1); }
  get seat() { return this.kidsAt(this.items.length - 2)[this.cur.slot]; }
  enter(j) { this.items.push({ seed: this.kids[j].seed, slot: j }); this.depth++; }
  exit() { const o = this.items.pop(); this.depth--; this.grow(); return o; }
  clone() { return new Path(this.items.map(x => ({ ...x })), this.depth); }
  code(dal) {
    const n = Math.min(6, this.items.length - 1), i = this.items.length - 1 - n, it = this.items, sl = it.slice(i + 1).map(x => x.slot).join('');
    const zig = v => ((v << 1) ^ (v >> 31)).toString(36);
    return `e-${zig(dal)}-${zig(this.depth)}-${it[i].seed.toString(36)}-${sl || 'x'}`;
  }
  static parse(str) {
    const m = /^#?e-([0-9a-z]{1,6})-([0-9a-z]{1,6})-([0-9a-z]{1,7})-([0-4]{1,6}|x)$/.exec(String(str).trim()); if (!m) return null;
    const un = s => { const z = parseInt(s, 36); return z >>> 1 ^ -(z & 1); };
    const items = [{ seed: parseInt(m[3], 36) >>> 0, slot: -1 }];
    for (const c of m[4].replace('x', '')) { const k = skeleton(items[items.length - 1].seed).kids[+c]; if (!k) return null; items.push({ seed: k.seed, slot: +c }); }
    return { path: new Path(items, un(m[2])), dal: un(m[1]) };
  }
}

/* Gölgelendiricinin okuduğu tablo: iki üst evren, kardeşler ve üç kat aşağısı. */
function writeTree(buf, site, path, dal) {
  const nodes = [], top = path.items.length - 3; let cam = 0;
  const add = (seed, parent, c, r) => { nodes.push({ seed, parent, c, r, first: -1, n: 0 }); return nodes.length - 1; };
  const expand = (i, kids, lv) => {
    const N = nodes[i]; N.first = nodes.length; N.n = kids.length;
    for (const k of kids) add(k.seed, i, k.c, k.r);
    if (lv > 1) for (let j = 0; j < kids.length; j++) expand(N.first + j, skeleton(kids[j].seed).kids, lv - 1);
  };
  add(path.items[top].seed, -1, [0, 0, 0], 1);
  expand(0, path.kidsAt(top), 1);
  const a1 = nodes[0].first + path.items[top + 1].slot;
  expand(a1, path.kidsAt(top + 1), 1);
  cam = nodes[a1].first + path.cur.slot;
  expand(cam, path.kids, 3);
  for (let j = 0; j < nodes[a1].n; j++) { const k = nodes[a1].first + j; if (k !== cam && nodes.length + 5 <= MAXN) expand(k, skeleton(nodes[k].seed).kids, 1); }
  nodes.forEach((N, i) => {
    const u = defOf(N.seed, dal), c = u.col; let o = (site * MAXN + i) * FIELDS * 4;
    const put = (...v) => { for (const x of v) buf[o++] = x; };
    put(u.type, u.sig, u.rate, 1 - u.open); put(...u.P);
    put(...c.skyA, u.stars); put(...c.skyB, u.neb); put(...c.ma, 0); put(...c.mb, 0); put(...c.ac, 1);
    put(...u.sun, 1); put(...N.c, N.r); put(N.parent, N.first, N.n, u.phase); put(...c.sun, 0);
  });
  return cam;
}
