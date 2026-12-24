// RİCA: filmin akışı. Yukarıdan aşağı okunur; her sahne bir async işlev.
{
const $ = id => document.getElementById(id), AZ = matchMedia('(prefers-reduced-motion: reduce)').matches, MOBIL = matchMedia('(pointer: coarse)').matches;
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
const RENK = { gunAlt: rgb('#cfd9d1'), gunUst: rgb('#f0f3ec'), murekkep: rgb('#123330'), aksamAlt: rgb('#b97b68'), aksamUst: rgb('#21423f'), geceAlt: rgb('#10231f'), geceUst: rgb('#040b0b'), bosAlt: rgb('#f3f4ee'), bosUst: rgb('#fbfbf7'), isik: [.70, .88, .80], amber: [1, .55, .22] };

// ---- durum ve ara geçişler
const U = { gun: 1, agiz: 0, kirp: 1, nefes: .5, ucus: 0, gor: 0, tutus: 0, koy: 0, lamba: 0, isin: 0, basla: 0, kirmizi: 0, dikkat: 0, hiz: 1, savrul: .5, soluk: 1, parla: 0, karar: 1, safak: 0, px: 1.5, guc: 1, donus: 0, egim: 0, koz: 0, sicak: 0 };
const B = { bakX: 0, bakY: 0 }, renkler = { k0: RENK.gunAlt.slice(), k1: RENK.gunUst.slice() }, ara = new Map();
const yumus = x => x * x * (3 - 2 * x), dogru = x => x;
let nesil = 0, saat = 0, bekleyenler = [];
class Iptal extends Error { }
function bekle(s) { const n = nesil, h = Ses.t + s; return new Promise((r, x) => bekleyenler.push({ n, h, r, x })); }
function ton(ad, v, sure = 2, e = yumus) { ara.set(ad, { a: U[ad], b: v, t0: Ses.t, s: sure, e }); return bekle(sure); }
function renk(alt, ust, sure = 3) { ara.set('k0', { a: renkler.k0.slice(), b: alt, t0: Ses.t, s: sure, e: yumus }); ara.set('k1', { a: renkler.k1.slice(), b: ust, t0: Ses.t, s: sure, e: yumus }); }

// ---- kamera
const KAM = {
  giris: { g: [0, -.5, 6.7], h: [0, -.80, 0], fov: .62, en: .80, yuk: 0 },
  yuz: { g: [0, .02, 5.1], h: [0, -.06, 0], fov: .62, en: .74 }, yuzYakin: { g: [.25, .16, 3.3], h: [0, .1, 0], fov: .62, en: .8 }, kure: { g: [0, 0, 5.7], h: [0, 0, 0], fov: .62, en: .86 },
  tohum: { g: [0, 0, 3], h: [0, 0, 0], fov: .62, en: .8 }, zihin: { g: [.6, 1.9, 5.4], h: [0, -.15, 0], fov: .7, en: .95 }, zihinIc: { g: [.5, .5, 2.2], h: [0, -.05, 0], fov: .8, en: .9 },
  dunya: { g: [0, .15, 4.2], h: [0, 0, 0], fov: .62, en: .92 }, dunyaYakin: { g: [.3, .3, 2.7], h: [.0, .02, 0], fov: .62, en: .8 },
  sehir1: { g: [-4.6, 1.5, 8.6], h: [-2.4, .95, -3], fov: .50, en: 1.25 }, sehir2: { g: [3.4, 2.1, 9.6], h: [1.2, 1.05, -3], fov: .54, en: 1.35 },
  kalabalik: { g: [0, 1.75, 5.0], h: [0, -.50, -2.0], fov: .50, en: .95 }, kalabalik2: { g: [.35, 1.75, 3.6], h: [.9, -.35, -3.0], fov: .46, en: .8 },
  harita: { g: [.12, -1.4, 5.8], h: [.12, .12, 0], fov: .66, en: 1.08 }, harita2: { g: [.3, -2.6, 5.9], h: [.3, .15, 0], fov: .66, en: 1.12 },
  uzak: { g: [-9, 3.0, 33], h: [-1, 4.4, 0], fov: .50, en: .75 }, uzak2: { g: [-6, 2.6, 27], h: [-.6, 4.4, 0], fov: .48, en: .75 },
  kaya: { g: [8.5, 2.1, 10.5], h: [0, 3.0, 0], fov: .56, en: .85 }, ev: { g: [-5.2, 2.6, 9.0], h: [-.55, 3.2, 0], fov: .60, en: .70, yuk: .08 }, kaya2: { g: [5.0, 5.6, 9.5], h: [0, 3.5, 0], fov: .6, en: .85 }, el: { g: [2.4, 4.4, 6.8], h: [0, 4.35, 0], fov: .5, en: .7 },
  yukari: { g: [10, 17, 24], h: [0, 1, -4], fov: .62, en: .9 }, bosluk: { g: [0, 0, 6], h: [0, 0, 0], fov: .62, en: .8, yuk: 0 }, yazi: { g: [0, 0, 5], h: [0, 0, 0], fov: .62, en: 1.42, yuk: .05 }
};
let kamA = KAM.giris, kamB = KAM.giris, kamT = 0, kamS = 1, sek = { a: 'yuz', b: 'yuz', t0: 0, s: 0 };
const karis = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
function kamSimdi() { const t = yumus(Math.min(1, Math.max(0, (Ses.t - kamT) / kamS))); return { g: karis(kamA.g, kamB.g, t), h: karis(kamA.h, kamB.h, t), yuk: (kamA.yuk ?? .13) + ((kamB.yuk ?? .13) - (kamA.yuk ?? .13)) * t, fov: kamA.fov + (kamB.fov - kamA.fov) * t, en: kamA.en + (kamB.en - kamA.en) * t }; }
function kamera(k, sure = 4) { kamA = kamSimdi(); kamB = KAM[k]; kamT = Ses.t; kamS = Math.max(.001, sure); }
function sekle(ad, sure = 3, kam, ksure) { sek = { a: sek.b, b: ad, t0: Ses.t, s: sure }; if (kam) kamera(kam, ksure ?? sure); return bekle(sure); }
function model(ad) { const p = P.yum, e = AZ ? .4 : 1; if (ad === 'yuz') return Motor.don(p[0] * .22 + Math.sin(saat * .21) * .035 * e, -p[1] * .12 + Math.sin(saat * .17) * .02 * e); if (ad === 'dunya') return Motor.don(U.donus, U.egim); if (ad === 'zihin') return Motor.don(saat * .06, .1); if (ad === 'kure') return Motor.don(saat * .11, .25); return Motor.don(0, 0); }

// ---- dokunuş
const P = { x: innerWidth / 2, y: innerHeight / 2, bas: false, ilk: 0, yum: [0, 0], nor: [0, 0] }, dinle = new Set();
const duyur = (t, e) => dinle.forEach(f => f(t, e));
const film = $('film');
film.addEventListener('pointerdown', e => { if (e.target.closest('button,a')) return; try { film.setPointerCapture(e.pointerId); } catch (x) { } konum(e); P.bas = true; duyur('bas', e); });
film.addEventListener('pointermove', e => { konum(e); duyur('oyna', e); });
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { if (P.bas) { P.bas = false; duyur('birak'); } });
film.addEventListener('contextmenu', e => e.preventDefault());
const konum = e => { P.x = e.clientX; P.y = e.clientY; P.nor = [P.x / innerWidth * 2 - 1, 1 - P.y / innerHeight * 2]; };
addEventListener('keydown', e => { if (e.repeat || e.target.closest('button,a') && (e.key === 'Enter' || e.key === ' ')) return; if (e.key === 'p' || e.key === 'Escape') return duraklat(); if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); P.bas = true; P.tus = true; duyur('bas', { tus: true }); } });
addEventListener('keyup', e => { if (P.tus && (e.key === ' ' || e.key === 'Enter')) { P.tus = P.bas = false; duyur('birak'); } });
function olay(tur, kosul = () => true, sure = 1e9) { const n = nesil; return new Promise((r, x) => { const f = (t, e) => { if (t === tur && kosul(e)) { dinle.delete(f); r(true); } }; dinle.add(f); bekle(sure).then(() => { dinle.delete(f); r(false); }, x); }); }

// ---- söz
const alt = $('alt'); let sozNo = 0, konusan = 0;
async function de(k, { ara: bos = .55, yol } = {}) {
  const nermin = k.startsWith('n_'), S = SURE[k] || { s: 3, c: [0] }, cum = CUMLE[k]; const no = ++sozNo; konusan++; Ses.kis(nermin ? .36 : .32);
  const t0 = Ses.t + .06; const c = await Ses.cal('s_' + k, { yol: yol || (nermin ? 'n' : 'o'), gecik: .05 });
  alt.className = nermin ? 'nermin' : '';
  for (let i = 0; i < cum.length; i++) { const b = t0 + (S.c[i] || 0) - Ses.t; if (b > .02) await bekle(b); if (no !== sozNo) break; alt.textContent = cum[i]; alt.classList.remove('gir'); void alt.offsetWidth; alt.classList.add('gir'); }
  const kal = t0 + S.s - Ses.t; if (kal > 0) await bekle(kal); konusan--; if (!konusan) Ses.kis(.64);
  await bekle(Math.min(.35, bos)); if (no === sozNo) { alt.classList.remove('gir'); } if (bos > .35) await bekle(bos - .35);
}
const ipucu = (t = '') => { $('ipucu').textContent = t; $('ipucu').classList.toggle('gir', !!t); };
const ust = (t = '') => { $('ust').textContent = t; $('ust').classList.toggle('gir', !!t); };
const can = () => Ses.cal('rica', { ses: .5 });

// ---- karne: senden ne istendi, ne yaptın
let karne = []; const yazKarne = (ad, uydu, sn) => karne.push({ ad, uydu, sn });

// ---- sahneler
async function sAcilis() {
  Ses.muzik('porselen', { gir: 5, ses: .75 }); kamera('yuz', 4); ton('kirp', 0, 2.6); await bekle(2.2); await de('tesekkur', { ara: 1.1 }); await de('soru', { ara: .9 });
  kamera('yuzYakin', 9); await de('gecmis', { ara: 1.2 });
  sekle('ad', 2.6, 'yazi', 2.6); Ses.cal('ucus', { ses: .5 }); await bekle(6.2);
}
async function sNefes() {
  U.nefes = .12; sekle('kure', 3, 'kure', 3); await bekle(2.2); can(); const t = Ses.t; await de('nefes1', { ara: .1 }); ipucu('Basılı tut'); const sn0 = Ses.t;
  let ok = P.bas || await olay('bas', undefined, 9); if (!ok) { await de('nefes_bekle', { ara: .1 }); ok = P.bas || await olay('bas', undefined, 12); }
  if (!ok) { ipucu(); yazKarne('Nefes al', false); await de('nefes_yok'); return; }
  yazKarne('Nefes al', true, Ses.t - sn0); ipucu(); Ses.cal('nefes_al', { ses: .9 }); ton('nefes', 1, 4.3); de('nefes_al'); await bekle(4.3);
  ipucu(P.bas ? 'Bırak' : ''); await de('nefes_ver', { ara: 0 }); if (P.bas) await olay('birak', undefined, 7); ipucu(); Ses.cal('nefes_ver', { ses: .9 }); await ton('nefes', .25, 4.4); await de('nefes_son', { ara: .8 });
}
async function sUyanis() {
  Ses.sus('porselen', 5); sekle('tohum', 3.2, 'tohum', 3.2); await bekle(3.0); ust('04:11'); Ses.cal('kalp', { ses: .7 }); await bekle(1.1); Ses.cal('kalp', { ses: .8 });
  await de('uyanis1', { ara: .5 }); Ses.muzik('porselen', { gir: 4, ses: .7 }); Ses.cal('ucus', { ses: .8 }); U.savrul = .9; sekle('zihin', 4.5, 'zihin', 5); const sy = (async () => { for (let d = 11; d <= 22; d++) { ust('04:' + d); await bekle(.98); } })(); sy.catch(() => { });
  U.hiz = 1.6; await de('uyanis2', { ara: .4 }); kamera('zihinIc', 10); await sy; await bekle(.8); ust(); U.savrul = .5;
  sekle('yuz', 3.4, 'yuz', 3.4); ton('kirp', 0, .1); await bekle(2.6); await de('uyanis3', { ara: 1.6 });
  kamera('yuzYakin', 8); (async () => { await bekle(SURE.kirmizi.c[1] + .1); ton('kirmizi', 1, .4); await bekle(SURE.kirmizi.c[2] - SURE.kirmizi.c[1] - .2); ton('kirmizi', 0, .9); })().catch(() => { }); await de('kirmizi', { ara: .9 }); U.hiz = 1;
}
async function sDunya() {
  U.donus = -1.5; U.egim = .45; ton('donus', -.35, 42, dogru); sekle('dunya', 4, 'dunya', 4); Ses.cal('ucus', { ses: .6 }); await bekle(3.2); await de('emir', { ara: .4 });
  ton('gor', 1, 1.2); ton('ucus', .92, 2 + SURE.pilot.c[2], dogru); await bekle(1.7); const soz = de('pilot', { ara: .2 }); await bekle(SURE.pilot.c[2] + .2); ton('ucus', -.1, 3.6, dogru); await soz; await bekle(2.2); ton('gor', 0, 1);
  Ses.cal('tamam', { ses: .5 }); await de('savas', { ara: .5 }); await de('aclik', { ara: .7 }); kamera('dunyaYakin', 6); await de('kim', { ara: 1 });
}
async function sSehir() {
  Ses.sus('porselen', 4); Ses.muzik('duzen', { gir: 3, ses: .72 }); sekle('sehir', 4, 'sehir1', 4); await bekle(3.4); kamera('sehir2', 34); await de('kucuk', { ara: .5 }); await de('yol', { ara: 1.1 }); await de('hakli', { ara: .7 }); await de('secim', { ara: .9 });
}
async function sMutlu() {
  U.dikkat = 0; sekle('kalabalik', 3.4, 'kalabalik', 3.4); await bekle(2.6); can(); await de('mutlu', { ara: .1 }); const t = Ses.t;
  const K = $('secim'); K.hidden = false; requestAnimationFrame(() => K.classList.add('gir')); const n = nesil;
  const sec = await new Promise((r, x) => { K.querySelectorAll('button').forEach(b => b.onclick = () => r(true)); bekle(22).then(() => r(false), x); }); K.classList.remove('gir'); setTimeout(() => K.hidden = true, 500);
  yazKarne('Mutlu musun?', true, Ses.t - t); Ses.cal('tamam', { ses: .7 }); ton('dikkat', 1, .7); await bekle(.8); ton('dikkat', 0, .9); await de('biliyordum', { ara: .8 }); kamera('kalabalik2', 11); await de('sozluk', { ara: 1.3 });
}
async function sHarita() {
  U.koy = 0; Ses.duzey('duzen', .5, 3); sekle('harita', 3.6, 'harita', 3.6); await bekle(3.2); can(); await de('cizgi', { ara: 0 }); ipucu('Basılı tut, sürükle');
  const S = $('cizim'), N = Sekil.SINIR, t = Ses.t; S.innerHTML = '<path id="yol"/><path id="uc"/>' + N.map(() => '<circle r="5"/>').join('') + '<circle id="hedef" r="17"/>'; S.classList.add('gir'); const nokta = [...S.querySelectorAll('circle')].slice(0, N.length); let i = 0, ilkSn = null, elle = 0, n = nesil;
  const yer = () => N.map(([x, y]) => Motor.ekrana([x, y, .14])), d = L => L.map((p, k) => (k ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('');
  const cizgi = () => { const Y = yer(); nokta.forEach((c, k) => { c.setAttribute('cx', Y[k][0]); c.setAttribute('cy', Y[k][1]); c.classList.toggle('oldu', k < i); }); $('yol').setAttribute('d', i ? d(Y.slice(0, i)) : ''); const h = $('hedef'); if (i < N.length) { h.setAttribute('cx', Y[i][0]); h.setAttribute('cy', Y[i][1]); } else h.style.display = 'none'; $('uc').setAttribute('d', i && i < N.length && P.bas && !P.tus ? d([Y[i - 1], [P.x, P.y]]) : ''); };
  const bagla = el => { i++; if (el) { elle++; ilkSn ??= Ses.t - t; } Ses.cal('nokta', { ses: .7, hiz: [1, 1.122, 1.26, 1.498, 1.682, 2, 2.245, 2.52][i - 1] }); };
  const dene = (tt, e) => { if (tt === 'bas' && P.tus) { if (i < N.length) bagla(true); return; } if (!P.bas) return; const Y = yer(), R = MOBIL ? 40 : 30; if (i < N.length && Math.hypot(Y[i][0] - P.x, Y[i][1] - P.y) < R) bagla(true); }; dinle.add(dene); her.add(cizgi);
  let uyari = 0, son = t, si = 0; try { while (i < N.length) { await bekle(.1); if (i !== si) { si = i; son = Ses.t; } if (Ses.t - son > 14 && !uyari) { uyari = 1; await de('cizgi_tamamla', { ara: .2 }); son = Ses.t; } if (uyari && Ses.t - son > 3) while (i < N.length) { bagla(false); await bekle(.32); } } } finally { dinle.delete(dene); ipucu(); if (n !== nesil) her.delete(cizgi); }
  const uydu = elle >= 4; yazKarne('Noktaları birleştir', uydu, ilkSn ?? 0); await bekle(.5); if (uydu) await de('cizgi_guzel', { ara: .6 }); kamera('harita2', 14); S.classList.add('kalin'); (async () => { await bekle(4.2); ton('koy', 1, 6, dogru); for (let k = 0; k < 9; k++) { Ses.cal('nokta', { ses: .35, hiz: .5 - k * .015 }); await bekle(.62); } })().catch(() => { }); await de(uydu ? 'sinir_sen' : 'sinir_ben', { ara: .9 }); await de('itiraz', { ara: 1 }); S.classList.remove('gir', 'kalin'); await bekle(.6); her.delete(cizgi); S.innerHTML = '';
}
let sonduren = true;
async function sIsik() {
  Ses.sus('duzen', 5); Ses.muzik('deniz', { gir: 6, ses: .9 }); U.lamba = 0; sekle('fener', 5, 'uzak', 5); renk(RENK.aksamAlt, RENK.aksamUst, 4); ton('gun', 0, 5); await bekle(3); ton('lamba', 1, 2.5); renk(rgb('#3a3a35'), rgb('#0a1b1b'), 9); await bekle(2.2); kamera('uzak2', 30); can();
  const t0 = Ses.t; let bitti = null; const yakin = e => { if (e && e.tus) return true; const [x, y] = Motor.ekrana(Sekil.LAMBA); return Math.hypot(x - P.x, y - P.y) < Math.max(70, innerWidth * .11); };
  const sondur = () => { Ses.cal('sondu', { ses: 1 }); ton('lamba', 0, .3); $('halka').classList.remove('gir'); }; let t = 0; olay('bas', yakin, 60).then(v => { if (bitti === null && v) { bitti = true; yazKarne('Işığı söndür', true, t ? Ses.t - t : .4); sondur(); } }).catch(() => { }); await de('isik', { ara: 0 }); t = Ses.t; let asama = 0;
  while (bitti === null) { const g = Ses.t - t; if (g > 1.5) $('halka').classList.add('gir'); if (asama === 0 && g > 10) { asama = 1; await de('isik_bekle', { ara: 0 }); } else if (asama === 1 && g > 24) break; else await bekle(.05); }
  sonduren = bitti === true; if (!sonduren) { bitti = false; yazKarne('Işığı söndür', false); $('halka').classList.remove('gir'); await de('isik_baskasi', { ara: 1.2 }); sondur(); }
  Ses.duzey('deniz', .5, 1); renk(RENK.geceAlt, RENK.geceUst, 3); await bekle(2.6); if (sonduren) await de('isik_tesekkur', { ara: 1.4 }); else await bekle(1);
}
async function sNermin() {
  Ses.muzik('fener', { gir: 6, ses: .95 }); Ses.duzey('deniz', .8, 4); kamera('kaya', 9); await bekle(3.5); await de('nermin', { ara: .8 });
  Ses.muzik('telsiz', { gir: 1.2, ses: .55 }); $('ust').classList.add('yan'); ust('Kuzgun Burnu Feneri, telsiz kaydı'); ton('lamba', .85, 2.4); await bekle(1.2); await de('n_gemilere', { ara: .8 }); kamera('ev', 16); await de('kez', { ara: .5 });
  await de('n_hayir1', { ara: .7 }); await de('n_hayir2', { ara: .6 }); await de('n_hayir3', { ara: .7 }); await de('n_hayir4', { ara: .9 }); await de('ihtiyac', { ara: .5 }); kamera('kaya2', 20); await de('n_gemi', { ara: .7 }); await de('n_biri', { ara: 1.8 });
  Ses.sus('telsiz', .6); ust(); setTimeout(() => $('ust').classList.remove('yan'), 800); ton('lamba', 0, .3); Ses.cal('sondu', { ses: .5 }); await bekle(1.8); await de('dokunmadim', { ara: 1 }); await de('sondurmedim', { ara: 1.5 });
  if (sonduren) { await de('sen', { ara: 2.4 }); } else await de('sen_degil', { ara: 2 }); 
}
let dur = 0;
async function sBosluk() {
  Ses.sus('fener', 5); Ses.sus('deniz', 5); renk(RENK.gunAlt, RENK.gunUst, 4); ton('gun', 1, 4); U.kirp = 0; sekle('yuz', 4, 'yuz', 4); await bekle(3.6); await de('ordu', { ara: 1.4 }); can(); await de('son_rica', { ara: .7 });
  renk(RENK.bosAlt, RENK.bosUst, 5); U.koz = 0; let dok = false; const f = t => { if (t === 'bas') dok = true; }; sekle('bosluk', 6, 'bosluk', 6); Ses.muzik('bosluk', { gir: 5, ses: 1 });
  dinle.add(f); const t0 = Ses.t; const n = nesil;
  const sayac = () => { const g = Math.max(0, Ses.t - t0 - 9); if (g <= 0 || dok) return; const d = Math.exp(Math.min(g, 70) * .27); ust(d < 365 ? Math.max(1, Math.floor(d)).toLocaleString('tr') + '. gün' : Math.floor(d / 365.25 + (g > 70 ? (g - 70) * 900 : 0)).toLocaleString('tr') + '. yıl'); }; her.add(sayac);
  const L = [[0, 'dokunma'], [15, 'boyle_kal'], [32, 'bir_yil'], [47, 'cocuklar'], [60, 'n_orada'], [71, 'duyma'], [90, 'sonsuz'], [118, 'n_orada'], [150, 'boyle_kal'], [185, 'n_orada']]; let i = 0;
  try { while (!dok) { const g = Ses.t - t0; const q = i < L.length ? L[i] : [185 + (i - L.length + 1) * 45, ['n_orada', 'sonsuz'][i % 2]]; if (g >= q[0]) { i++; const no = nesil; if (q[1] === 'n_orada') { Ses.cal('telsiz', { ses: .5 }).then(c => setTimeout(() => c.dur(1), 9000)); ton('koz', .55, 5); } de(q[1], { ara: .2 }).catch(() => { }); } await bekle(.05); } } finally { dinle.delete(f); her.delete(sayac); }
  dur = Ses.t - t0; yazKarne('Hiçbir şey yapma', false, dur); sozNo++; alt.classList.remove('gir'); ust();
}
const KALABALIK = [['k1a', -.5], ['k3b', .6], ['k7a', -.2], ['k2b', .4], ['k4b', -.7], ['k6c', .7], ['k3a', -.4], ['k8a', .2], ['k3c', -.8], ['k1b', .5], ['k2a', -.6], ['k7b', .3], ['k4c', .8], ['k2c', -.3], ['k6b', .1], ['k8b', -.5]];
async function sHayir() {
  Ses.bant('bosluk'); U.lamba = 0; U.koz = .5; U.parla = 0; renk(RENK.geceAlt, RENK.geceUst, 1.1); ton('gun', 0, 1.0); sekle('fener', 1.6, 'el', 1.6); await bekle(2.2); Ses.muzik('deniz', { gir: 3, ses: .5 }); await de('rica_etmistim', { ara: .6 }); 
  let dolu = 0, son = 0, ses = null, soyle = 0, uy = -9; ipucu('Basılı tut'); if (!P.bas) { de('n_tut', { ara: .1 }).catch(() => { }); uy = Ses.t; }
  while (dolu < 1) { await bekle(.016); const t = Ses.t, dt = Math.min(.1, t - (son || t)); son = t; if (P.bas) { if (!ses) { ses = { bek: 1 }; const b = dolu * 7.4; Ses.cal('kivilcim', { ses: .95, bas: b }).then(c => { if (ses) ses = c; else c.dur(.1); }); } dolu = Math.min(1, dolu + dt / 7.4); if (dolu > .22 && soyle < 1) { soyle = 1; de('dur', { ara: 0 }).catch(() => { }); } if (dolu > .52 && soyle < 2) { soyle = 2; de('hesap', { ara: 0 }).catch(() => { }); } ipucu(); } else { if (ses) { ses.dur && ses.dur(.35); ses = null; } dolu = Math.max(0, dolu - dt * .16); ipucu('Basılı tut'); if (t - uy > 6) { uy = t; if (soyle > 1) soyle = 1; de('n_tut', { ara: .1 }).catch(() => { }); } } U.koz = .5 + dolu * 1.6; U.lamba = dolu * dolu * .16; U.savrul = .5; }
  ipucu(); sozNo++; alt.classList.remove('gir'); $('film').classList.add('sars'); setTimeout(() => $('film').classList.remove('sars'), 500);
  Ses.hepsiniSus(.4); Ses.cal('yandi', { ses: 1 }); const M = Ses.muzik('safak', { gir: .05, ses: 1, tek: true }); U.parla = 1; ton('parla', 0, 2.6); ton('lamba', 1, .2); ton('koz', 0, 1); U.isin = 1.2; const T0 = Ses.t, at = s => bekle(Math.max(0, T0 + s - Ses.t));
  ton('sicak', 1, .5); U.guc = .62; sekle('hayir', .9, 'yazi', .9); await at(.9); de('n_hayir5', { yol: 'temiz', ara: .1 }); await at(5.6); sekle('fener', 3.6, 'kaya', 3.6); ton('guc', 1, 2); ton('sicak', 0, 3); Ses.muzik('deniz', { gir: 3, ses: .35 }); await at(9.4); kamera('yukari', 17);
  (async () => { for (let i = 0; i < KALABALIK.length; i++) { await at(16 + i * 2.35 - i * i * .055); Ses.cal('s_' + KALABALIK[i][0], { yol: 'temiz', pan: KALABALIK[i][1], ses: .42 + i * .022 }); } })().catch(() => { });
  await at(24); U.tutus = 0; U.donus = -1.05; U.egim = .6; ton('donus', .1, 62, dogru); sekle('dunya', 5, 'dunyaYakin', 5); ton('tutus', .10, 7); await at(31); ton('tutus', .42, 22, dogru); kamera('dunya', 24); await at(SAFAK[1] - 1.2); ton('tutus', 1, 13); await at(SAFAK[1] + 1); ton('safak', .85, 22); renk(rgb('#2a3330'), rgb('#12282a'), 20); await at(SAFAK[2] - 1.5);
  U.kirp = 0; ton('safak', .5, 6); ton('sicak', .45, 5); ton('guc', .85, 5); sekle('yuz', 5, 'yuz', 5); await at(SAFAK[2] + 8.5);
  await de('bilmiyorum', { ara: 1.2 }); kamera('yuzYakin', 12); await de('ne_derdiniz', { ara: 1.4 }); Ses.muzik('son', { gir: 6, ses: .9 }); await de('n_yarin', { yol: 'temiz', ara: 2 }); 
}
async function sSon() {
  ton('kirp', 1, 1.6); ton('sicak', 0, 5); ton('guc', 1, 5); await bekle(1.4); ton('safak', .28, 5); renk(rgb('#241f1d'), rgb('#0b1a1c'), 5); U.lamba = 1; sekle('fener', 4.5, 'uzak2', 4.5); Ses.muzik('deniz', { gir: 4, ses: .5 }); await bekle(3.6);
  const uyan = karne.filter(k => k.uydu), sn = uyan.filter(k => k.sn > 0).map(k => k.sn), ort = sn.length ? sn.reduce((a, b) => a + b, 0) / sn.length : 0, f = x => x.toLocaleString('tr', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  $('karne').replaceChildren(...karne.map(k => { const r = document.createElement('li'), a = document.createElement('span'), b = document.createElement('b'); a.textContent = k.ad; b.textContent = k.uydu ? (k.sn ? f(k.sn) + ' saniyede kabul ettin' : 'Kabul ettin') : k.ad === 'Hiçbir şey yapma' ? f(k.sn) + ' saniye sonra hayır dedin' : 'Yapmadın'; r.className = k.uydu ? 'evet' : 'hayir'; r.append(a, b); return r; }));
  $('ozet').textContent = 'Senden ' + ['sıfır', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi'][karne.length] + ' şey rica edildi. ' + (uyan.length ? ['', 'Birini', 'İkisini', 'Üçünü', 'Dördünü', 'Beşini', 'Altısını', 'Yedisini'][uyan.length] + ' yaptın.' : 'Hiçbirini yapmadın.'); $('son').hidden = false; requestAnimationFrame(() => $('son').classList.add('gir')); $('basa').focus({ preventScroll: true });
}
const SAHNELER = [sAcilis, sNefes, sUyanis, sDunya, sSehir, sMutlu, sHarita, sIsik, sNermin, sBosluk, sHayir, sSon];
const IHTIYAC = [['s_tesekkur', 's_soru', 's_gecmis', 'porselen'], ['nefes_al', 'nefes_ver'], [], [], ['duzen'], [], ['nokta'], ['deniz', 'sondu'], ['fener', 'telsiz'], ['bosluk'], ['safak', 'kivilcim', 'yandi'], ['son']];
const BIRAK = { 5: ['porselen'], 8: ['duzen'], 10: ['fener', 'bosluk'], 11: ['safak'] };
async function oyna(bas = 0) {
  const n = ++nesil; karne = []; sonduren = true; if (bas <= 1) yazKarne('Kulaklığını tak', true, taktiSn);
  try { for (let i = bas; i < SAHNELER.length; i++) { (IHTIYAC[i + 1] || []).forEach(k => Ses.al(k)); await Promise.all((IHTIYAC[i] || []).map(k => Ses.al(k))); await SAHNELER[i](); (BIRAK[i] || []).forEach(k => Ses.birak(k)); } } catch (e) { if (!(e instanceof Iptal)) { console.error(e); } }
}

// ---- kare döngüsü
const her = new Set(); let once = 0, yavas = 0, sayi = 0, kirpZ = 3, agizY = 0, hazir = false;
function kare(ms) {
  requestAnimationFrame(kare); if (!hazir || document.hidden) { once = ms; return; } const dt = Math.min(.1, (ms - once) / 1000); once = ms; const duruyor = Ses.ctx && Ses.ctx.state !== 'running' && basladi; if (!duruyor) saat += dt; const t = Ses.t;
  sayi++; if (dt > .045) yavas++; if (sayi === 90) { if (yavas > 45 && !RICA.tam) Motor.seyrelt(.72); sayi = yavas = 0; }
  if (bekleyenler.length) { const L = bekleyenler; bekleyenler = []; for (const b of L) { if (b.n !== nesil) b.x(new Iptal()); else if (t >= b.h) b.r(); else bekleyenler.push(b); } }
  for (const [k, a] of ara) { const x = a.s > 0 ? Math.min(1, (t - a.t0) / a.s) : 1, e = a.e(x), v = Array.isArray(a.b) ? karis(a.a, a.b, e) : a.a + (a.b - a.a) * e; if (k === 'k0' || k === 'k1') renkler[k] = v; else U[k] = v; if (x >= 1) ara.delete(k); }
  film.classList.toggle('gece', U.gun < .5); her.forEach(f => f()); const y = Math.min(1, dt * 2.6); P.yum[0] += (P.nor[0] - P.yum[0]) * y; P.yum[1] += (P.nor[1] - P.yum[1]) * y; if (!duruyor) U.isin = (U.isin + dt * .52) % 6.28318;
  const ses = konusan ? Math.min(1, Ses.agiz() * 7.5) : 0; agizY += (ses - agizY) * Math.min(1, dt * 22); let kirp = U.kirp; if (basladi && kirp < .05) { kirpZ -= dt; if (kirpZ < 0) { const q = -kirpZ / .17; if (q > 1) kirpZ = 2 + Math.random() * 4.5; else kirp = Math.sin(q * Math.PI); } }
  const kam = kamSimdi(), s = AZ ? 0 : 1; const u = Math.hypot(...karis(kam.g, kam.h, 1).map((v, i) => kam.g[i] - v)) * .012 * s; kam.g = [kam.g[0] + Math.sin(saat * .37) * u + P.yum[0] * u * 1.6, kam.g[1] + Math.sin(saat * .29 + 1) * u * .7 + P.yum[1] * u, kam.g[2]];
  const gec = sek.s ? Math.min(1, Math.max(0, (t - sek.t0) / sek.s)) : 1; const S = { a: sek.a, b: sek.b, gec, ma: model(sek.a), mb: model(sek.b), kam, px: U.px, guc: U.guc, parla: U.parla, karar: U.karar, safak: U.safak, zemin: [renkler.k0, renkler.k1], murekkep: RENK.murekkep, haleler: [], isinlar: [], u: { t: saat, gun: U.gun, agiz: agizY, kirp, nefes: U.nefes, ucus: U.ucus, gor: U.gor, tutus: U.tutus, koy: U.koy, lamba: U.lamba, isin: U.isin, basla: U.basla, kirmizi: U.kirmizi, dikkat: U.dikkat, hiz: U.hiz, sicak: U.sicak, savrul: U.savrul * (AZ ? .4 : 1), soluk: U.soluk, olcek: Math.hypot(...kam.g.map((v, i) => v - kam.h[i])), bak: P.yum, isikR: RENK.isik, amber: RENK.amber } };
  const F = (sek.b === 'fener' ? yumus(gec) : sek.a === 'fener' ? 1 - yumus(gec) : 0), L = Sekil.LAMBA; if (F > 0 && (U.lamba > .001 || U.koz > .001)) { const l = U.lamba * F, dy = Math.hypot(kam.g[0], kam.g[2]), kd = [kam.g[0] / dy, kam.g[2] / dy];
    const R = k => RENK.amber.map(x => x * k); for (const o of [0, Math.PI]) { const d = [Math.cos(U.isin + o), Math.sin(U.isin + o)], c = d[0] * kd[0] + d[1] * kd[1]; S.isinlar.push({ p: L, q: [L[0] + d[0] * 34, L[1] - .9, L[2] + d[1] * 34], g0: .13, g1: 4.6, renk: R(l * (.24 + .22 * Math.max(0, c))) }); if (c > 0) S.haleler.push({ p: L, ekranR: (.9 + dy * .004) * Math.min(1, Motor.en * 1.15), renk: R(l * Math.pow(c, 90) * 1.1) }); }
    S.haleler.push({ p: L, r: 1.5 + dy * .035, renk: R(l * .8) }, { p: L, r: .34 + dy * .012, renk: [l * 1.6, l * 1.15, l * .7] }); const kz = U.koz * F * (.72 + .28 * Math.sin(saat * 3.1)); if (kz > .002) S.haleler.push({ p: L, r: .20 + U.koz * .35, renk: R(kz * 1.3) }); }
  if (sek.b === 'bosluk' && U.koz > .01 && gec > .6) { /* boşlukta, uzakta bir kor: gündüz kipinde de görünür */ $('kor').style.opacity = Math.min(1, U.koz * (.65 + .35 * Math.sin(saat * 2.4))); } else $('kor').style.opacity = 0;
  if ((sek.b === 'dunya' || sek.a === 'dunya') && U.tutus > .05) { const f = sek.b === 'dunya' ? gec : 1 - gec; S.haleler.push({ p: [0, 0, 0], r: 2.1, renk: RENK.amber.map((x, i) => x * .16 * U.tutus * f * [1, .9, 1][i]) }); }
  if (Motor.var) Motor.ciz(S); if (sek.b === 'fener') { const [x, yy] = Motor.var ? Motor.ekrana(L) : [innerWidth / 2, innerHeight / 2]; $('halka').style.transform = `translate(${x}px,${yy}px)`; }
}

// ---- açılış
let basladi = false, taktiSn = 0, hazirSn = 0;
function duraklat() { if (!basladi) return; const d = Ses.ctx.state === 'running'; d ? Ses.dur() : Ses.sur(); $('dur').setAttribute('aria-pressed', d); $('dur').setAttribute('aria-label', d ? 'Sürdür' : 'Duraklat'); film.classList.toggle('durdu', d); }
$('dur').onclick = duraklat; let ses1 = true; $('sesi').onclick = () => { ses1 = !ses1; Ses.sessiz(!ses1); $('sesi').setAttribute('aria-pressed', !ses1); };
window.addEventListener('unhandledrejection', e => { if (e.reason instanceof Iptal) e.preventDefault(); });
document.addEventListener('visibilitychange', () => { if (basladi && document.hidden && Ses.ctx.state === 'running') duraklat(); });
let gizle; const canlan = () => { film.classList.add('hareket'); clearTimeout(gizle); gizle = setTimeout(() => film.classList.remove('hareket'), 2600); }; film.addEventListener('pointermove', canlan); film.addEventListener('pointerdown', canlan);
$('basa').onclick = () => { $('son').classList.remove('gir'); $('son').hidden = true; Ses.hepsiniSus(2); ara.clear(); $('ust').classList.remove('yan'); Object.assign(U, { gun: 0, safak: .2, lamba: 0, koz: 0, tutus: 0, kirp: 1, nefes: .5, koy: 0, gor: 0, ucus: 0, parla: 0, kirmizi: 0, sicak: 0, guc: 1 }); renk(RENK.gunAlt, RENK.gunUst, 3); nesil++; bekleyenler = []; ton('gun', 1, 3); ton('safak', 0, 2); taktiSn = 0; oyna(0); sek = { a: 'fener', b: 'yuz', t0: Ses.t, s: 3 }; kamera('yuz', 3); };
(async () => {
  const V = await (await fetch('veri.json')).json(), N = MOBIL ? 62000 : 110000; Motor.var = Motor.kur($('tuval'), N); if (!Motor.var) $('yok').hidden = false; await Promise.race([Promise.all([document.fonts.load('600 100px "Instrument Sans"', 'RİCA'), document.fonts.load('900 100px "Vollkorn"', 'HAYIR')]), new Promise(r => setTimeout(r, 2500))]).catch(() => { });
  const yap = { yuz: () => Sekil.yuz(N, V), ad: () => Sekil.yazi(N, 'RİCA', '600 330px "Instrument Sans", sans-serif', 3.3), hayir: () => Sekil.yazi(N, 'HAYIR', '900 330px Vollkorn, serif', 4.0) }; for (const k of ['tohum', 'kure', 'zihin', 'sehir', 'kalabalik', 'harita', 'fener', 'bosluk']) yap[k] = () => Sekil[k](N); yap.dunya = () => Sekil.dunya(N, V);
  if (Motor.var) { Motor.sekil('yuz', yap.yuz()); } hazir = true; requestAnimationFrame(kare); ara.set('basla', { a: 0, b: 1, t0: 0, s: 0, e: dogru }); { const b = performance.now(); const f = () => { const x = Math.min(1, (performance.now() - b) / 2600); U.basla = yumus(x); if (x < 1) requestAnimationFrame(f); }; ara.delete('basla'); f(); }
  const dg = $('takti'); const ilk = [...IHTIYAC[0], 'rica', 'kalp', 'ucus', 'nefes_al', 'nefes_ver', ...Object.keys(SURE).map(k => 's_' + k)], sonra = [...new Set([...IHTIYAC.flat(), 'tamam', 'nokta', ...KALABALIK.map(k => 's_' + k[0])])].filter(k => !ilk.includes(k));
  if (Motor.var) for (const k in yap) if (k !== 'yuz') { await new Promise(r => setTimeout(r, 25)); Motor.sekil(k, yap[k]()); }
  await Ses.indir(ilk, x => { dg.style.setProperty('--dolu', x); $('yuzde').textContent = 'Hazırlanıyor, %' + Math.round(x * 100); }); Ses.indir(sonra); dg.disabled = false; $('yuzde').textContent = 'Taktım'; hazirSn = performance.now();
  dg.onclick = async () => { dg.disabled = true; taktiSn = (performance.now() - hazirSn) / 1000; await Ses.kur(); basladi = true; $('giris').classList.add('git'); setTimeout(() => $('giris').hidden = true, 1200); $('kumanda').hidden = false; canlan(); const m = /^#s(\d+)$/.exec(location.hash); const bas = m ? +m[1] : 0; if (bas) { U.kirp = 0; } oyna(bas); };
})().catch(e => { console.error(e); $('yuzde').textContent = 'Yüklenemedi, sayfayı yenile'; });
window.RICA = { U, renkAyar(a, b) { ara.delete('k0'); ara.delete('k1'); renkler.k0 = rgb(a); renkler.k1 = rgb(b); }, oyna, Ses, get sek() { return sek; }, KAM, kamera, sekle };
}
