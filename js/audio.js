// WebAudio: positional loops, per-area beds, one-shots with a stone echo. Missing files get a small synthesised stand-in or silence.
import { ASSETS } from './loader.js';
import { clamp, rand, damp, smooth } from './util.js';

const STEP = { stone: 'step_stone', dirt: 'step_dirt', sand: 'step_sand', wood: 'step_wood', metal: 'step_metal', wet: 'step_wet', foliage: 'step_foliage', cloth: 'step_cloth', glass: 'step_glass', ceramic: 'step_glass', bone: 'step_wood' };
const BED = { forest: 'amb_forest', roots: 'amb_roots', burrow: 'amb_burrow', wizard: 'amb_wizard', trogs: 'amb_river', halls: 'amb_halls', ogre: 'amb_ogre', jungle: 'amb_jungle', cavern: 'amb_cavern', lizards: 'amb_lizard', gnomes: 'amb_gnome' };
const ALIAS = { land: 'land_soft', cloth_move: 'crouch_rustle', grab: 'pickup', throw: 'throw_whoosh', whoosh: 'kick_whoosh', swim: 'swim_stroke', climb: 'step_foliage', roots_rustle: 'step_foliage', thud: 'impact_dirt', water_exit: 'splash_small', break_wood: 'break_wood' };
// stand-ins: [kind, seconds, low Hz, high Hz, gain]
const SYNTH = { step: [.12, 90, 1400, .5], impact: [.16, 120, 2400, .7], break: [.4, 700, 6000, .7], kick_whoosh: [.28, 200, 1300, .5], kick_thud: [.3, 45, 500, 1], door: [.5, 60, 1500, 1], splash: [.7, 300, 3000, .7], land: [.2, 50, 700, .8] };

export class Audio {
  constructor(game, defs) { this.g = game; this.defs = defs || {}; this.buf = new Map(); this.loops = []; this.beds = new Map(); this.on = false; this.vol = .8; this.last = new Map(); this.voices = 0; }
  start() {
    if (this.on) { this.ctx.resume?.(); return; } const C = self.AudioContext || self.webkitAudioContext; if (!C) return;
    try { this.ctx = new C(); } catch { return; } const x = this.ctx; this.on = true; this.master = x.createGain(); this.master.gain.value = this.vol; const lim = x.createDynamicsCompressor(); lim.threshold.value = -10; lim.ratio.value = 6; this.master.connect(lim).connect(x.destination);
    this.dry = x.createGain(); this.dry.connect(this.master); this.wet = x.createGain(); this.wet.gain.value = .3; this.rev = x.createConvolver(); this.rev.buffer = this.impulse(2.6); this.wet.connect(this.rev).connect(this.master); this.dry.connect(this.wet); this.bed = x.createGain(); this.bed.connect(this.master);
    // short sounds first, long loops when they are needed
    const names = Object.entries(this.defs).filter(([, d]) => !d.loop); (async () => { for (const [n] of names) await this.load(n); })();
  }
  impulse(sec) { const x = this.ctx, n = x.sampleRate * sec | 0, b = x.createBuffer(2, n, x.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const t = i / n, k = .5 * Math.exp(-3.2 * t) + .02; lp += ((Math.random() * 2 - 1) - lp) * k; d[i] = lp * Math.exp(-5.2 * t) * (i < 300 ? i / 300 : 1); } for (const [ms, a] of [[17, .5], [29, .36], [43, .3], [71, .2]]) d[(ms + c * 3) * x.sampleRate / 1000 | 0] += a; } return b; }
  async load(name) {
    if (this.buf.has(name)) return this.buf.get(name); const d = this.defs[name]; if (!d || !this.ctx) return null; const p = Promise.all((d.files || []).map(async f => { try { const r = await fetch(ASSETS + (f.includes('/') ? f : 'audio/' + f)); if (!r.ok) throw r.status; return await this.ctx.decodeAudioData(await r.arrayBuffer()); } catch { return null; } })).then(a => { a = a.filter(Boolean); this.buf.set(name, a); return a; }); this.buf.set(name, p); return p;
  }
  setVolume(v) { this.vol = v; if (this.master) this.master.gain.value = v; }
  setMuted(m) { if (this.master) this.master.gain.setTargetAtTime(m ? this.vol * .15 : this.vol, this.ctx.currentTime, .15); }
  find(names) { for (const n of Array.isArray(names) ? names : [names]) { if (this.defs[n]) return n; if (this.defs[ALIAS[n]]) return ALIAS[n]; } return null; }
  panner(p, ref) { const n = this.ctx.createPanner(); n.panningModel = 'equalpower'; n.distanceModel = 'inverse'; n.refDistance = ref; n.rolloffFactor = 1.25; n.maxDistance = 60; this.at(n, p); return n; }
  at(n, p) { if (n.positionX) { n.positionX.value = p.x; n.positionY.value = p.y; n.positionZ.value = p.z; } else n.setPosition(p.x, p.y, p.z); }
  /** one-shot. names = one name or a list of wishes, first one that exists wins */
  play(names, pos, vol = 1, rate = 1, delay = 0) {
    this.count = (this.count || 0) + 1; if (!this.on || this.ctx.state !== 'running' || this.voices > 40) return; const n = this.find(names), x = this.ctx; if (pos && this.g.player && Math.hypot(pos.x - this.g.player.pos.x, pos.z - this.g.player.pos.z) > 34) return;
    const g = x.createGain(); let src, d = n ? this.defs[n] : null, out = g; const list = n ? this.buf.get(n) : null; if (n && !Array.isArray(list)) { this.load(n); return; }
    if (list?.length) { let i = Math.random() * list.length | 0; if (list.length > 1 && i === this.last.get(n)) i = (i + 1) % list.length; this.last.set(n, i); src = x.createBufferSource(); src.buffer = list[i]; src.playbackRate.value = rate * rand(.97, 1.03); g.gain.value = vol * (d.vol ?? .8); }
    else { const first = Array.isArray(names) ? names[0] : names, k = Object.keys(SYNTH).find(q => first.startsWith(q)); if (!k || n) return; const [len, lo, hi, a] = SYNTH[k], m = x.sampleRate * len | 0, b = x.createBuffer(1, m, x.sampleRate), q = b.getChannelData(0); let s = 0, l = 0; const f1 = hi / x.sampleRate * 3, f2 = lo / x.sampleRate * 3; for (let i = 0; i < m; i++) { s += ((Math.random() * 2 - 1) - s) * Math.min(1, f1); l += (s - l) * f2; q[i] = (s - l) * Math.exp(-6 * i / m) * 2; } src = x.createBufferSource(); src.buffer = b; src.playbackRate.value = rate; g.gain.value = vol * a * .6; }
    src.connect(g); if (pos) { const p = this.panner(pos, d?.ref || 2); g.connect(p); out = p; } out.connect(this.dry); this.voices++; src.onended = () => { this.voices--; out.disconnect(); }; src.start(x.currentTime + delay); return src;
  }
  step(pl, k) { const f = pl.depth > .04 && pl.mode === 'walk' ? 'wet' : this.g.surfaceAt(pl.pos.x, pl.pos.y, pl.pos.z); this.surface = f; this.play([STEP[f] || 'step_stone', 'step_stone'], null, .55 * k, rand(.94, 1.06)); }
  addZone(j) { for (const s of j.sounds || []) this.loops.push({ ...s, ref: s.ref || this.defs[s.n]?.ref || 2, vol: s.vol ?? 1 }); }
  /** loops near the player, bed of the area, echo */
  frame(dt, cam, area) {
    if (!this.on || this.ctx.state !== 'running') return; const x = this.ctx, L = x.listener, p = cam.position, f = { x: -cam.matrixWorld.elements[8], y: -cam.matrixWorld.elements[9], z: -cam.matrixWorld.elements[10] };
    if (L.positionX) { L.positionX.value = p.x; L.positionY.value = p.y; L.positionZ.value = p.z; L.forwardX.value = f.x; L.forwardY.value = f.y; L.forwardZ.value = f.z; L.upX.value = 0; L.upY.value = 1; L.upZ.value = 0; } else { L.setPosition(p.x, p.y, p.z); L.setOrientation(f.x, f.y, f.z, 0, 1, 0); }
    const mood = area?.mood || {}; this.wetT = (this.wetT ?? .3) + ((mood.reverb ?? .3) - (this.wetT ?? .3)) * damp(1.5, dt); this.wet.gain.value = this.wetT * .9;
    for (const s of this.loops) {
      const d = Math.hypot(s.p[0] - p.x, s.p[1] - p.y, s.p[2] - p.z), reach = Math.min(26, 6 + s.ref * 5), want = d < reach && !s.off; if (want && !s.src) { const b = this.buf.get(s.n); if (!Array.isArray(b)) { if (this.defs[s.n]) this.load(s.n); continue; } if (!b.length) continue; const pos = { x: s.p[0], y: s.p[1], z: s.p[2] }; s.src = x.createBufferSource(); s.src.buffer = b[Math.random() * b.length | 0]; s.src.loop = true; s.gn = x.createGain(); s.gn.gain.value = 0; s.pan = this.panner(pos, s.ref); s.lp = x.createBiquadFilter(); s.lp.type = 'lowpass'; s.lp.frequency.value = 9000; s.src.connect(s.lp).connect(s.gn).connect(s.pan).connect(this.dry); s.src.start(0, Math.random() * s.src.buffer.duration); s.cur = 0; s.k = 0; }
      if (s.src) { if (--s.k < 0) { s.k = 12; s.muf = this.g.phys.blocked(p, { x: s.p[0], y: s.p[1] + .1, z: s.p[2] }, .4) ? .45 : 1; } s.cur += ((want ? s.vol * (this.defs[s.n].vol ?? .8) * s.muf : 0) - s.cur) * damp(2.5, dt); s.gn.gain.value = s.cur; s.lp.frequency.value = s.muf < 1 ? 1500 : 9000; if (!want && s.cur < .004) { s.src.stop(); s.pan.disconnect(); s.src = null; } }
    }
    const amb = mood.amb || (/^river/.test(area?.id || '') ? 'amb_river' : /^(a31|a32|c32)$/.test(area?.id || '') ? 'amb_crypt' : BED[area?.zone]); if (this.defs[amb] && !this.beds.has(amb)) { this.beds.set(amb, null); this.load(amb).then(b => { if (!b?.length) return; const s = x.createBufferSource(); s.buffer = b[0]; s.loop = true; const g = x.createGain(); g.gain.value = 0; s.connect(g).connect(this.bed); s.start(0, Math.random() * b[0].duration); this.beds.set(amb, { g, v: this.defs[amb].vol ?? .6 }); }); }
    for (const [n, b] of this.beds) if (b) b.g.gain.value += ((n === amb ? b.v : 0) - b.g.gain.value) * damp(.9, dt);
  }
}
