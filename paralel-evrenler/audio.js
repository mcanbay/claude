'use strict';
/* Ses: Shepard tonu. Her iç içe geçiş tam bir oktavdır; yakınlaştıkça ses sürekli iner ama hiç dibe varmaz. */
const Sound = (() => {
  let ac, out, wet, voices = [], wind, windG, on = false, last = 0, scale = [0, 3, 7, 10, 14], root = 55, det = 0;
  const SC = [[0, 3, 7, 10, 14, 15, 19], [0, 2, 7, 9, 14, 16, 21], [0, 5, 7, 12, 14, 17, 19], [0, 1, 7, 8, 12, 13, 19], [0, 4, 7, 11, 14, 18, 19], [0, 2, 6, 7, 11, 14, 18]];
  function start() {
    ac = new (window.AudioContext || window.webkitAudioContext)();
    out = ac.createGain(); out.gain.value = 0; const cmp = ac.createDynamicsCompressor(); out.connect(cmp); cmp.connect(ac.destination);
    const len = ac.sampleRate * 5, ir = ac.createBuffer(2, len, ac.sampleRate);
    for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let lp = 0; for (let i = 0; i < len; i++) { const e = Math.pow(1 - i / len, 3.2); lp += ((Math.random() * 2 - 1) - lp) * (.15 + .5 * e); d[i] = lp * e; } }
    const cv = ac.createConvolver(); cv.buffer = ir; wet = ac.createGain(); wet.gain.value = .9; wet.connect(cv); cv.connect(out);
    for (let v = 0; v < 3; v++) for (let i = 0; i < 7; i++) {
      const o = ac.createOscillator(), g = ac.createGain(), p = ac.createStereoPanner(); o.type = v === 1 ? 'triangle' : 'sine'; g.gain.value = 0;
      p.pan.value = (v - 1) * .6; o.connect(g); g.connect(p); p.connect(out); p.connect(wet); o.start(); voices.push({ o, g, v, i });
    }
    const nb = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
    const n = ac.createBufferSource(); n.buffer = nb; n.loop = true; wind = ac.createBiquadFilter(); wind.type = 'bandpass'; wind.Q.value = 1.4; wind.frequency.value = 300;
    windG = ac.createGain(); windG.gain.value = 0; n.connect(wind); wind.connect(windG); windG.connect(out); windG.connect(wet); n.start();
  }
  function bell(semi, vol, t = ac.currentTime, dur = 3) {
    const f = root * 4 * 2 ** (semi / 12), g = ac.createGain(), p = ac.createStereoPanner(); p.pan.value = Math.random() * 1.4 - .7; g.connect(p); p.connect(wet);
    [[1, 1], [2.756, .35], [5.4, .12]].forEach(([m, a]) => { const o = ac.createOscillator(), h = ac.createGain(); o.frequency.value = f * m; h.gain.setValueAtTime(0, t); h.gain.linearRampToValueAtTime(vol * a, t + .008);
      h.gain.exponentialRampToValueAtTime(1e-4, t + dur / m ** .6); o.connect(h); h.connect(g); o.start(t); o.stop(t + dur + .1); });
  }
  return {
    get on() { return on; },
    async toggle() { if (!ac) start(); await ac.resume(); on = !on; out.gain.cancelScheduledValues(0); out.gain.setTargetAtTime(on ? .5 : 0, ac.currentTime, .5); return on; },
    law(u) { scale = SC[(u.type * 5 + u.pal) % SC.length]; root = 48 + (u.seed % 12) * 1.6; },
    /* z: kesintisiz derinlik, hiz: 0..1, yarik: 0..1 */
    frame(z, hiz, yarik) {
      if (!on || !ac) return; const t = ac.currentTime; det += (yarik - det) * .1;
      for (const { o, g, v, i } of voices) {
        const ph = (((i - z) % 7) + 7) % 7, semi = scale[[0, 2, 3][v]], x = (ph - 3) / 1.5;
        o.frequency.setTargetAtTime(27.5 * root / 55 * 2 ** (ph + semi / 12) * (1 + det * .018 * (v - 1)), t, ph < .12 || ph > 6.88 ? .001 : .06);
        g.gain.setTargetAtTime(.075 * Math.exp(-x * x) * Math.min(1, ph * 3, (7 - ph) * 3), t, .08);
      }
      wind.frequency.setTargetAtTime(180 + 1500 * hiz, t, .2); windG.gain.setTargetAtTime(.012 + .16 * hiz * hiz, t, .2);
      if (t - last > .9 && Math.random() < .012) { last = t; bell(scale[Math.floor(Math.random() * scale.length)] + (Math.random() < .3 ? 12 : 0), .05); }
    },
    cross(up) { if (on) [0, 1, 2, 3].forEach(i => bell(scale[up ? i : 3 - i] + (up ? 0 : 12), .09, ac.currentTime + i * .09, 4)); },
    split() { if (on) for (let i = 0; i < 7; i++) bell(scale[i % scale.length] + 12, .045, ac.currentTime + i * .05, 2.5); }
  };
})();
