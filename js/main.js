// The Hole in the Oak – wiring. Read docs/ENGINE.md for the parameters and the data schemas.
import * as THREE from 'three';
import { params, warn, clamp, lerp, damp, RAD, inPoly, polyDist, yawToRot } from './util.js';
import { loadWorld, loadZone, geometry, progress, plan } from './loader.js';
import { Materials, U, NDL } from './materials.js';
import { Post } from './post.js';
import { Physics, Q_ALL, Q_WORLD, Q_SOLID } from './physics.js';
import { Player } from './player.js';
import { Probes } from './probes.js';
import { Props } from './props.js';
import { Doors } from './doors.js';
import { Triggers } from './triggers.js';
import { Water } from './water.js';
import { FX } from './fx.js';
import { Audio } from './audio.js';
import { ViewModel } from './viewmodel.js';
import { LanternShadow } from './lantern.js';
import { MapView } from './map.js';
import { UI } from './ui.js';

const TEST = params.get('test') === '1', V = () => new THREE.Vector3(), STEP = 1 / 60, FOG0 = { fog: [.02, .028, .03], near: 2, far: 20 };

class Game {
  constructor() {
    this.test = TEST; this.noui = params.get('noui') === '1'; this.time = 0; this.acc = 0; this.alpha = 1; this.input = {}; this.queue = []; this.zones = []; this.meshes = []; this.areaById = new Map(); this.area = null; this.vis = null; this.loaded = false; this.playing = false; this.paused = false; this.fading = false; this.fade = 0; this.fadeTo = 0; this.fov = 64; this.minY = -14; this.lanternOn = false; this.lanternK = 0; this.auto = true; this.boatSeat = null; this.fpsT = 0; this.fpsN = 0; this.fps = 0; this.dragLook = false; this.grade = { fog: new THREE.Vector3(.02, .03, .03), near: 3, far: 24 };
    this.ready = new Promise((r, j) => { this._ok = r; this._no = j; }); this.ready.catch(() => { });
  }
  async boot() {
    this.ui = new UI(this); progress.onchange = p => this.ui.progress(p); const cv = this.canvas = document.getElementById('view');
    const r = this.renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: false, alpha: false, stencil: false, depth: true, powerPreference: 'high-performance', preserveDrawingBuffer: TEST }); r.autoClear = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false; r.debug.checkShaderErrors = TEST || params.has('debug');
    this.scene = new THREE.Scene(); this.shadowScene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(64, 1, .04, 220); this.frustum = new THREE.Frustum(); this.post = new Post(r); if (params.has('q')) this.settings.q = params.get('q'); this._m = new THREE.Matrix4(); addEventListener('resize', () => this.resize());
    const [data, phys] = await Promise.all([loadWorld(), Physics.create()]); this.world = data.world; this.phys = phys; this.mats = new Materials(data.mats, r); this.mats.a2c = this.post.samples >= 2; this.mats.special = new Set(['a29']);
    for (const a of this.world.areas) { a.bb = a.poly?.length ? a.poly.reduce((m, p) => [Math.min(m[0], p[0]), Math.min(m[1], p[1]), Math.max(m[2], p[0]), Math.max(m[3], p[1])], [1e9, 1e9, -1e9, -1e9]) : null; this.areaById.set(a.id, a); }
    this.minY = Math.min(-8, ...this.world.areas.map(a => (a.y || 0) - 9)); this.probes = new Probes(data.probes, data.probesBin, (x, y, z) => this.areaAt(x, y, z)); this.props = new Props(this, data.props, data.propsBin); this.audio = new Audio(this, data.audio); this.fx = new FX(this); this.triggers = new Triggers(this); this.water = new Water(this, this.world.water); this.phys.onImpact = (a, b, f) => this.props.impact(a, b, f);
    const names = this.world.zones || [...new Set(this.world.areas.map(a => a.zone).filter(Boolean))]; plan(names.length * 8); progress.done = 1;
    this.lan = new LanternShadow(this); let next = 0; const worker = async () => { while (next < names.length) { const z = await loadZone(names[next++]); if (z) { this.addZone(z); await new Promise(q => setTimeout(q)); } } }; await Promise.all([worker(), worker(), worker()]);
    if (!this.zones.length) { warn('no zone files: standing on an empty floor'); this.phys.box([0, -.1, 0], [40, .1, 40], null, { kind: 'static', surface: 'stone' }); }
    this.doors = new Doors(this, this.world.doors); this.player = new Player(this); this.props.build(); this.vm = new ViewModel(this); this.map = new MapView(this); await this.mats.ready(); this.fx.atlas(); this.phys.step();
    const sp = this.world.spawn || { p: [0, 0, 0], yaw: 0 }, go = params.get('go'); this.teleport(sp.p, sp.yaw, 0); this.set(Object.fromEntries(params)); this.applySettings(); this.resize(); this.ui.bind(); this.bindInput(); this.fixed(); this.draw(STEP);
    if (!TEST) try { for (const t of this.mats.tex.values()) r.initTexture(t); await r.compileAsync(this.scene, this.camera); } catch (e) { warn('warm-up: ' + e.message); }
    progress.done = progress.total; this.ui.progress(progress); this.loaded = true; this.ui.loaded(); if (TEST || this.noui || go) { this.ui.hideTitle(); this.playing = true; } if (!TEST) { this.lastT = performance.now(); r.setAnimationLoop(t => this.loop(t)); } this._ok(window.GAME);
  }
  /** the debug parameters at runtime: GAME.set({go:'a8', yaw:90, noui:1, lantern:0, fly:1, q:'720'}) */
  set(o) {
    if (o.go) this.teleport(String(o.go).includes(',') ? String(o.go).split(',').map(Number) : o.go, o.yaw, +o.pitch || 0); else if (o.yaw != null || o.pitch != null) { if (o.yaw != null) this.player.yaw = yawToRot(+o.yaw); if (o.pitch != null) this.player.pitch = +o.pitch * RAD; }
    if (o.noui != null) { this.noui = +o.noui === 1; if (this.loaded) { this.playing = true; this.ui.hideTitle(); } } if (o.lantern != null) { this.auto = false; this.setLantern(+o.lantern === 1, true); } if (o.fly != null) this.player.fly = +o.fly === 1; if (o.q && ['480', '720', 'native'].includes(String(o.q))) { this.settings.q = String(o.q); this.applySettings(); }
  }
  /** zone file -> meshes, collision, props, fx, triggers */
  addZone(z) {
    const { j, b, name } = z; this.zones.push(name); for (const rec of j.meshes || []) try {
      const g = geometry(rec, b), mat = this.mats.get(rec.mat, rec.kind === 'shell' && rec.uv2 != null ? 'shell' : 'static', { lmA: z.lmA, lmF: z.lmF, lmKey: rec.kind === 'shell' ? name : '', area: rec.area }), m = new THREE.Mesh(g, mat); if (rec.kind !== 'shell' && rec.colA == null) { g.setAttribute('colA', new THREE.BufferAttribute(new Uint8Array(rec.nv * 4).fill(60), 4, true)); g.setAttribute('colF', new THREE.BufferAttribute(new Uint8Array(rec.nv * 4), 4, true)); }
      m.matrixAutoUpdate = false; m.matrix.copy(g.userData.matrix); m.matrixWorld.copy(m.matrix); m.matrixWorldAutoUpdate = false; m.frustumCulled = false; if (mat.transparent) m.renderOrder = mat.polygonOffset ? 0 : 5; this.scene.add(m); const box = g.userData.aabb.clone(); if (mat.defines.SWAY) box.expandByScalar(.2); const e = { m, box, area: rec.area || null, mat: rec.mat, rec, vis: true, sh: null };
      this.meshes.push(e); if (mat.userData.shadow) this.lan.add(e, mat.userData.mode);
    } catch (e) { warn(`${name} mesh ${rec.mat}: ${e.message}`); }
    this.lan.build(); this.phys.addZone(j, b); for (const p of j.props || []) this.props.add(p); this.fx.addZone(j); this.triggers.addZone(j); this.audio.addZone(j);
  }
  // ---------------------------------------------------------------- where am I
  areaAt(x, y, z) {
    let best = null, bs = 1e9; for (const a of this.world.areas) { if (!a.bb || x < a.bb[0] || x > a.bb[2] || z < a.bb[1] || z > a.bb[3]) continue; const y0 = a.y || 0, dy = y < y0 - .6 ? (y0 - .6 - y) * (a.river ? 1 : .6) : y > y0 + a.h + .4 ? (y - y0 - a.h - .4) * 3 : 0; if (dy > 6 || !inPoly(a.poly, x, z)) continue; const s = dy * 1000 + (a.bb[2] - a.bb[0]) * (a.bb[3] - a.bb[1]); if (s < bs) { bs = s; best = a; } }
    if (!best || bs > 900) { const f = this.forest ??= this.world.areas.find(a => a.zone === 'forest') || null; if (f && y > (f.y ?? 6) - 1) return f; } return best;
  }
  isVisible(id) { return !id || !this.vis || this.vis.has(id); }
  setArea(a) {
    if (a === this.area) return; const old = this.area; this.area = a; const p = a && this.world.pvs?.[a.id]; this.vis = p ? new Set([...p, a.id]) : null; const f = id => this.isVisible(id); this.props.setVisible(f); this.doors.setVisible(f); this.fx.setVisible(f); this.triggers.setVisible(f); this.water.setVisible(f); for (const e of this.meshes) e.pv = f(e.area); this.lan.last.x = 1e9;
    if (this.playing && old && a) this.ui.place(a); if (this.auto && a && a.zone !== 'forest') this.setLantern(true, !this.playing);
  }
  /** material family under the feet, for the footsteps */
  surfaceAt(x, y, z) {
    const h = this.phys.ground(x, y + .3, z, 1.2, Q_ALL), o = h?.owner; if (o?.surface) return o.surface; if (o?.ref?.def) return o.ref.def.sound; const key = `${x * 3 | 0},${z * 3 | 0},${y * 2 | 0}`; this.sc ??= new Map(); if (this.sc.has(key)) return this.sc.get(key); let by = -1e9, bm = null;
    for (const e of this.meshes) { const b = e.box; if (e.pv === false || x < b.min.x || x > b.max.x || z < b.min.z || z > b.max.z || b.min.y > y + .35 || b.max.y < y - .5) continue; const P = e.m.geometry.attributes.position.array, I = e.m.geometry.index.array, g = e.rec, lx = (x - g.bmin[0]) / (g.bmax[0] - g.bmin[0]) * 65535, lz = (z - g.bmin[2]) / (g.bmax[2] - g.bmin[2]) * 65535, ys = (g.bmax[1] - g.bmin[1]) / 65535;
      for (let i = 0; i < I.length; i += 3) { const a = I[i] * 4, c = I[i + 1] * 4, d = I[i + 2] * 4, x0 = P[a] - lx, x1 = P[c] - lx, x2 = P[d] - lx; if (x0 > 0 && x1 > 0 && x2 > 0 || x0 < 0 && x1 < 0 && x2 < 0) continue; const z0 = P[a + 2] - lz, z1 = P[c + 2] - lz, z2 = P[d + 2] - lz, w0 = x1 * z2 - x2 * z1, w1 = x2 * z0 - x0 * z2, w2 = x0 * z1 - x1 * z0, s = w0 + w1 + w2; if (s === 0 || w0 * s < 0 || w1 * s < 0 || w2 * s < 0) continue; const Y = g.bmin[1] + (P[a + 1] * w0 + P[c + 1] * w1 + P[d + 1] * w2) / s * ys; if (Y < y + .35 && Y > by) { by = Y; bm = e.mat; } } }
    const f = bm ? this.mats.surface(bm) : 'stone'; if (this.sc.size > 4000) this.sc.clear(); this.sc.set(key, f); return f;
  }
  /** a good place to stand in an area: roomy, on the ground, near the middle */
  spot(a) {
    if (a.spot) return a.spot; if (!a.poly?.length) return this.world.spawn?.p || [0, (a.y || 0) + .1, 0]; const [x0, z0, x1, z1] = a.bb, st = Math.max(.22, Math.min(x1 - x0, z1 - z0) / 14, Math.max(x1 - x0, z1 - z0) / 60), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; let best = null, bs = -1e9;
    for (let x = x0 + st / 2; x < x1; x += st) for (let z = z0 + st / 2; z < z1; z += st) { if (!inPoly(a.poly, x, z)) continue; const d = polyDist(a.poly, x, z); if (d < .27) continue; if (a.holes?.some(h => inPoly(h, x, z))) continue; let s = Math.min(d, 1.3) * 3 - Math.hypot(x - cx, z - cz) * .22; if (s <= bs) continue; const top = (a.y || 0) + Math.min(a.h - .1, a.river ? 2.6 : 2.2), h = this.phys.ground(x, top, z, 7), w = this.water?.at(x, z, (a.y || 0) + .2); let y; if (h && h.n.y > .6 && (!w || h.p.y > w.y - .8)) y = h.p.y + .03; else if (w) y = w.y - 1.3; else continue; const room = a.h < 1.1 ? .78 : a.h < 1.9 ? 1.02 : 1.7; if (!this.phys.free(x, y + .02, z, room, .3)) continue; if (Math.abs(y - (a.y || 0)) > .7 && !a.river && !a.ramp) s -= 4; if (s <= bs) continue; bs = s; best = [x, y, z]; }
    return best || [cx, (a.y || 0) + .1, cz];
  }
  teleport(to, yaw, pitch, keep) {
    let p = to, a = null; if (typeof to === 'string') { a = this.areaById.get(to) || (/^(forest|a0)$/.test(to) ? this.world.areas.find(q => q.zone === 'forest') : null); if (!a) { warn(`no area "${to}"`); return false; } p = this.spot(a); if (!a.poly?.length && yaw == null) yaw = this.world.spawn?.yaw; } else if (to?.isVector3) p = to.toArray(); if (!Array.isArray(p) || p.length < 3) return false;
    if (this.boatSeat) { this.boatSeat = null; this.player.col.setEnabled(true); } const pl = this.player, h = this.phys.ground(p[0], p[1] + .6, p[2], 1.2); pl.place(p[0], h && Math.abs(h.p.y - p[1]) < .6 ? h.p.y + .02 : p[1], p[2]);
    if (yaw == null) { if (a) { let b = 0, bd = -1; for (let i = 0; i < 24; i++) { const w = i / 24 * 6.283, d = this.phys.ray({ x: p[0], y: p[1] + 1.2, z: p[2] }, { x: -Math.sin(w), y: 0, z: -Math.cos(w) }, 30, Q_WORLD)?.t ?? 12; if (d > bd) { bd = d; b = w; } } pl.yaw = b; } } else pl.yaw = yawToRot(+yaw); pl.pitch = pitch != null ? clamp(+pitch * RAD, -1.5, 1.5) : keep ? pl.pitch : 0;
    this.setArea(this.areaAt(pl.pos.x, pl.pos.y + .5, pl.pos.z)); if (!keep) this.mood(1); return true;
  }
  /** fade out, wake up somewhere else */
  respawn(where, why) { if (this.fading) return; this.fading = true; this.fadeTo = 1; if (why === 'fall') this.audio.play('splash_big', null, .9, .8); this.later(.75, () => { const p = this.player, y = p.yaw; if (typeof where === 'string') this.teleport(where, undefined, 0); else { this.teleport(where.clone(), undefined, 0); p.yaw = y; } p.shake = .3; p.dipV = -1.5; this.fadeTo = 0; this.fading = false; if (why) { this.audio.play('splash_small', null, .6); this.ui.hint(why === 'fall' ? 'The river spits you out again.' : 'You drag yourself ashore.', 3.5); } }); }
  later(t, f) { this.queue.push({ t, f }); }
  shake(k) { this.player.shake = Math.min(1.4, Math.max(this.player.shake, k)); }
  dlight(i, p, dy, c, r, k) { U.uDLp.value[i].set(p.x, p.y + dy, p.z, r); U.uDLc.value[i].set(c[0] * k, c[1] * k, c[2] * k); }
  setLantern(on, quiet) { if (on !== this.lanternOn) { this.lanternOn = on; if (!quiet) this.audio.play(on ? 'lantern_on' : 'lantern_off', null, .7); } if (quiet) this.lanternK = on ? 1 : 0; }
  // ---------------------------------------------------------------- hands and feet
  aim() {
    const pl = this.player, e = pl.eyePos(), d = pl.look(); let t = null, bd = 2.5; if (this.boatSeat) { this.target = { kind: 'boat', ref: this.boatSeat, label: 'boat', acts: [] }; return; }
    const h = this.phys.ray(e, d, 2.4, Q_ALL), wall = h?.owner?.kind === 'static' || h?.owner?.kind === 'door' ? h.t : 9; if (h?.owner?.kind === 'door') { const D = h.owner.ref; if (!/gone|fall/.test(D.state)) { bd = h.t; t = { kind: 'door', ref: D, label: 'door' + D.state + D.locked, acts: [['E', D.state === 'open' ? 'close' : 'open'], ['F', 'kick']] }; } }
    const p = this.props.pickAt(e, d, 2.3); if (p && p.t < bd && p.t < wall + .05) { bd = p.t; const heavy = p.prop.mass > 45 || p.prop.hang; t = { kind: 'prop', ref: p.prop, label: 'prop' + heavy, acts: heavy ? [] : [['Left mouse', 'take']] }; } if (h?.owner?.kind === 'boat' && h.t < bd) { bd = h.t; t = { kind: 'boat', ref: h.owner.ref, label: 'boat', acts: [['E', 'get in']] }; }
    for (const q of this.triggers.targets()) { const v = q.p.clone().sub(e), l = v.dot(d); if (l < .1 || l > 2.6 || l > wall + q.r + .1) continue; const off = Math.sqrt(Math.max(0, v.lengthSq() - l * l)); if (off < q.r && l - q.r < bd) { bd = l - q.r; const txt = { lever: 'pull', bell: 'ring', sign: this.triggers.zoom ? 'step back' : 'read' }[q.kind]; t = { ...q, label: q.kind + txt, acts: [['E', txt]] }; } } this.target = t;
  }
  use() { if (this.boatSeat) return this.boatSeat.leave(); if (this.props.held) return this.props.release(); const t = this.target; if (!t) { this.doors.near(this.player.pos, this.player.forward(), 1.5)?.use(); return; } if (t.kind === 'door') t.ref.use(); else if (t.kind === 'prop') this.props.grab(t.ref); else this.triggers.use(t); }
  hand() { if (this.props.held) return this.props.release(); if (this.target?.kind === 'prop') this.props.grab(this.target.ref); else if (this.target) this.use(); }
  kick() {
    if (this.kickCool > 0 || this.boatSeat) return; this.kickCool = .5; const pl = this.player; this.vm.kick(); this.audio.play('kick_whoosh', null, .55); if (this.props.held) this.props.release(); this.later(.15, () => {
      const e = pl.eyePos(), d = pl.look(), f = pl.forward(); pl.punchV += 5; const low = { x: pl.pos.x, y: pl.pos.y + Math.min(.9, pl.height * .6), z: pl.pos.z }; let D = [this.phys.ray(e, d, 2.2, Q_SOLID), this.phys.ray(low, f, 1.95, Q_SOLID)].find(h => h?.owner?.kind === 'door')?.owner.ref || this.doors.near(pl.pos, f, 1.8); const wall = this.phys.ray(low, f, 1.35, Q_WORLD);
      let hit = D ? D.kick(f) : false; hit = this.props.kick(e, d) > 0 || hit; this.triggers.kick(e, d); if (!hit && wall && wall.t < 1.2) { this.audio.play('kick_thud', wall.p, .6); this.fx.puff(wall.p, 4, .3); pl.shake = Math.max(pl.shake, .25); } });
  }
  // ---------------------------------------------------------------- loop
  fixed() {
    const dt = STEP; this.time += dt; this.kickCool = Math.max(0, (this.kickCool || 0) - dt); for (const q of [...this.queue]) { q.t -= dt; if (q.t <= 0) { q.done = 1; q.f(); } } if (this.queue.some(q => q.done)) this.queue = this.queue.filter(q => !q.done);
    this.player.step(dt); this.doors.step(dt); this.triggers.step(dt); this.phys.step(); this.props.step(dt); this.props.flush(); this.water.step(dt); const p = this.player.pos, a = this.areaAt(p.x, p.y + .5, p.z); if (a) this.setArea(a); this.fade += clamp(this.fadeTo - this.fade, -dt * 1.8, dt * 2.2); this.lanternK += clamp((this.lanternOn ? 1 : 0) - this.lanternK, -dt * 5, dt * 3);
  }
  loop(t) { const dt = Math.min(.1, Math.max(0, (t - this.lastT) / 1000)); this.lastT = t; this.fpsT += dt; this.fpsN++; if (this.fpsT > .5) { this.fps = this.fpsN / this.fpsT; this.fpsT = this.fpsN = 0; this.adapt(); } if (!this.playing) this.idle(dt); this.draw(dt, true); }
  /** slow look around behind the title */
  idle(dt) { this.it = (this.it || 0) + dt; this.y0 ??= this.player.yaw; this.player.yaw = this.y0 + Math.sin(this.it * .09) * .22; this.player.pitch = .06 + Math.sin(this.it * .13) * .05; }
  mood(t) {
    const m = this.area?.mood || FOG0, g = this.grade, f = m.fog || FOG0.fog, P = this.post, G = m.grade || {}, out = this.area?.zone === 'forest', v = this._f ??= V(), l = Math.max(.004, (f[0] + f[1] + f[2]) / 3); g.fog.lerp(v.set(...f), t); g.near = lerp(g.near, m.near ?? 2, t); g.far = lerp(g.far, m.far ?? 20, t); U.uFogCol.value.copy(g.fog); U.uFog.value.set(g.near, g.far, m.density ?? 1, 0);
    v.set(f[0] / l, f[1] / l, f[2] / l).multiplyScalar(out ? .0035 : .0022); if (G.shadow) v.set(...G.shadow); P.shadow.lerp(v, t); P.high.lerp(v.set(...(G.high || (out ? [1.02, 1.02, .97] : [1.05, 1.0, .94]))), t); P.sat = lerp(P.sat, G.sat ?? 1.1, t); P.con = lerp(P.con, G.con ?? .2, t); P.exposure = lerp(P.exposure, G.exp ?? 1, t); P.bloom = lerp(P.bloom, G.bloom ?? 1, t); P.vig = lerp(P.vig, G.vig ?? .55, t);
  }
  /** slow machine: refresh the lantern's shadows less often (4 steps), go back up when there is room */
  adapt() {
    if (!this.playing || this.paused || document.hidden) { this.slow = this.fine = 0; return; } this.playFps = this.fps;
    if (this.fps < 46) { this.slow = (this.slow || 0) + 1; this.fine = 0; } else { this.slow = 0; this.fine = this.fps > 57 ? (this.fine || 0) + 1 : 0; }
    if (this.slow > 5 && (this.lod || 0) < 3) { this.lod = (this.lod || 0) + 1; this.slow = 0; } if (this.fine > 50 && this.lod > 0) { this.lod--; this.fine = 0; }
  }
  draw(dt, live) {
    if (live && !this.paused) { this.acc += dt; let n = 0; while (this.acc >= STEP && n++ < 6) { this.acc -= STEP; this.fixed(); } if (n > 5) this.acc = 0; this.alpha = clamp(this.acc / STEP); } else if (!live) this.alpha = 1;
    const r = this.renderer, cam = this.camera, pl = this.player, t = this.time + (live ? this.acc : 0); r.info.reset(); U.uTime.value = t; let fov = this.settings.fov * (this.post.warp ? 1 + .06 * Math.sin(t * 1.1) * this.post.warp : 1); const z = this.triggers.zoom;
    if (z) { const v = z.p.clone().sub(pl.eyePos()), yw = Math.atan2(-v.x, -v.z), pt = Math.atan2(v.y, Math.hypot(v.x, v.z)), k = live ? damp(5, dt) : 1, dy = Math.atan2(Math.sin(yw - pl.yaw), Math.cos(yw - pl.yaw)); pl.yaw += dy * k; pl.pitch += (pt - pl.pitch) * k; fov = 27; } this.fov += (fov - this.fov) * (live ? damp(7, dt) : 1); if (cam.fov !== this.fov) { cam.fov = this.fov; cam.updateProjectionMatrix(); } pl.applyCamera(cam, this.alpha, t); cam.updateMatrixWorld();
    this.mood(live ? damp(1.6, dt) : 1); U.uPlayer.value.set(pl.pos.x, pl.pos.y + .5, pl.pos.z); this.vm.frame(dt, cam, pl, t, this.lanternOn, cam.aspect);
    const lk = this.lanternK, f = .93 + .07 * Math.sin(t * 9.1) * Math.sin(t * 5.3) + .03 * Math.sin(t * 23); U.uLanOn.value = lk; U.uLanCol.value.set(1.0, .56, .235).multiplyScalar(1.45 * f * (this.lanternPower ?? 1)); U.uLan.value.copy(this.vm.world); { const e = cam.position, v = this._l ??= V(); v.copy(U.uLan.value).sub(e); const d = v.length(), h = d > .01 && this.phys.ray(e, v.multiplyScalar(1 / d), d + .12, Q_SOLID); if (h) U.uLan.value.copy(e).addScaledVector(v, Math.max(0, h.t - .12)); }
    this.props.frame(dt, this.alpha, cam.position); this.triggers.frame(dt); this.fx.frame(dt, cam.position, t);
    this.frustum.setFromProjectionMatrix(this._m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const e of this.meshes) { e.vis = e.pv !== false; e.m.visible = e.vis && this.frustum.intersectsBox(e.box); }
    this.frameN = (this.frameN || 0) + 1; if (lk > .01 && (!live || this.frameN % [1, 2, 3, 6][this.lod || 0] === 0)) this.lan.render(U.uLan.value, this.props.active.size > 0 || this.props.debris.length > 0 || !live || this.doors.list.some(d => /ing$/.test(d.state)));
    const c0 = r.info.render.calls, t0 = r.info.render.triangles; r.setRenderTarget(this.post.rt); r.setClearColor((this._c ??= new THREE.Color()).setRGB(...this.grade.fog.toArray()), 1); r.clear(); r.render(this.scene, cam); this.perf = { shadowCalls: c0, shadowTris: t0, sceneCalls: r.info.render.calls - c0, sceneTris: r.info.render.triangles - t0 }; if (!pl.fly) this.vm.render(r, this.post.rt); this.post.fade = this.fade; this.post.bright = this.settings.bright; this.post.finish(t); r.setRenderTarget(null);
    this.audio.frame(dt, cam, this.area); if (this.playing && !this.noui && !this.paused) { this.aim(); this.ui.aim(this.target, this.props.held); } if (this.map.open) this.map.draw();
  }
  resize() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2); this.renderer.setPixelRatio(1); this.renderer.setSize(Math.round(w * d), Math.round(h * d), false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); this.post.size(Math.round(w * d), Math.round(h * d)); }
  applySettings() { const s = this.settings; this.audio.setVolume(s.vol); if (this.post.quality !== s.q) { this.post.quality = s.q; this.resize(); } }
  // ---------------------------------------------------------------- page
  enter() { this.audio.start(); this.ui.hideTitle(); this.playing = true; if (this.y0 !== undefined) this.player.pitch = 0; this.lock(); if (this.area) this.ui.place(this.area); }
  /** mouse capture; where a frame forbids it, looking works by dragging */
  lock() { if (this.test || this.dragLook) return; const c = this.canvas; c.focus({ preventScroll: true }); this.lockAt = performance.now(); const no = () => { if (document.pointerLockElement === c || this.dragLook) return; if (this.wasLocked) { if (this.playing) this.pause(); } else { this.dragLook = true; this.ui.hint('Hold the mouse button and drag to look around', 5); } }; if (!c.requestPointerLock) return no(); try { const p = c.requestPointerLock(); p?.catch?.(no); } catch { no(); } }
  pause() { if (!this.playing || this.paused || this.noui) return; this.paused = true; this.input = {}; this.map.toggle(false); this.ui.menu(true); this.audio.setMuted(true); }
  resume() { this.paused = false; this.ui.menu(false); this.audio.start(); this.audio.setMuted(false); this.lastT = performance.now(); this.lock(); }
  bindInput() {
    const K = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r', ShiftLeft: 'run', ShiftRight: 'run', Space: 'jump', KeyC: 'crouch', ControlLeft: 'crouch', ControlRight: 'crouch' }, on = () => this.playing && !this.paused, cv = this.canvas, locked = () => document.pointerLockElement === cv; let down = null;
    addEventListener('keydown', e => { if (!this.playing || e.metaKey) return; if (e.code === 'Escape' && !locked()) { if (this.map.open) this.map.toggle(false); else if (this.paused) this.resume(); else this.pause(); return; } if (!on()) return; const k = K[e.code]; if (k) { this.input[k] = 1; e.preventDefault(); return; } if (e.repeat) return; if (e.code === 'KeyF') this.kick(); else if (e.code === 'KeyE') this.use(); else if (e.code === 'KeyL') { this.auto = false; this.setLantern(!this.lanternOn); } else if (e.code === 'KeyM' || e.code === 'Tab') this.map.toggle(); else return; e.preventDefault(); });
    addEventListener('keyup', e => { const k = K[e.code]; if (k) this.input[k] = 0; }); addEventListener('blur', () => { this.input = {}; });
    const turn = (mx, my) => { mx = clamp(mx, -250, 250); my = clamp(my, -250, 250); const k = .0021 * this.settings.sens; if (this.triggers.zoom) { if (Math.abs(mx) + Math.abs(my) > 40) this.triggers.zoom = null; return; } this.player.yaw -= mx * k; this.player.pitch = clamp(this.player.pitch - my * k, -1.5, 1.5); };
    cv.addEventListener('mousedown', e => { if (!on()) return; if (!this.test && !this.dragLook && !locked()) return this.lock(); if (this.dragLook) { if (e.button === 0) { down = { x: e.clientX, y: e.clientY, far: 0 }; return; } } if (e.button === 0) this.hand(); else if (e.button === 2) this.props.held ? this.props.toss() : this.kick(); });
    addEventListener('mouseup', e => { if (down && e.button === 0) { if (down.far < 6 && on()) this.hand(); down = null; } }); addEventListener('contextmenu', e => { if (e.target.tagName !== 'INPUT') e.preventDefault(); }); cv.addEventListener('wheel', e => { e.preventDefault(); this.props.scroll(-Math.sign(e.deltaY) * .12); }, { passive: false });
    addEventListener('mousemove', e => { if (!on()) return; if (locked()) turn(e.movementX, e.movementY); else if (down) { const dx = e.clientX - down.x, dy = e.clientY - down.y; down.x = e.clientX; down.y = e.clientY; down.far += Math.abs(dx) + Math.abs(dy); turn(dx * 1.6, dy * 1.6); } });
    document.addEventListener('pointerlockchange', () => { if (locked()) { this.wasLocked = true; this.dragLook = false; } else if (on() && !this.test && !this.dragLook) this.pause(); }); document.addEventListener('visibilitychange', () => { if (document.hidden && !this.test) this.pause(); }); addEventListener('beforeunload', e => { if (on() && this.input.crouch) e.preventDefault(); });
  }
  // ---------------------------------------------------------------- for the lead and the critics
  texMB() { let b = 0; const s = new Set(); for (const t of this.mats.tex.values()) s.add(t); for (const m of this.mats.cache.values()) for (const k of ['uLmA', 'uLmF']) if (m.uniforms[k]?.value?.image) s.add(m.uniforms[k].value); for (const t of s) b += (t.image?.width || 0) * (t.image?.height || 0) * 4 * (t.generateMipmaps ? 1.333 : 1); return Math.round(b / 1048576); }
  stats() { const i = this.renderer.info, w = this.phys.world, p = this.player; let act = 0; w.forEachActiveRigidBody(() => act++); return { fps: +this.fps.toFixed(1), calls: i.render.calls, tris: i.render.triangles, ...this.perf, texMB: this.texMB(), textures: i.memory.textures, geometries: i.memory.geometries, programs: i.programs?.length, bodies: w.bodies.len(), active: act, props: this.props.list.length, zones: this.zones.length, sprites: this.fx.n, area: this.area?.id, pos: p.pos.toArray().map(v => +v.toFixed(2)), yaw: +((-p.yaw / RAD % 360 + 360) % 360).toFixed(1), pitch: +(p.pitch / RAD).toFixed(1), stance: ['stand', 'crouch', 'crawl'][p.stance], mode: p.mode, res: [this.post.W, this.post.H] }; }
  simulate(keys = {}, sec = 0) { const I = this.input, one = new Set(['kick', 'use', 'grab', 'throw', 'lantern', 'yaw', 'pitch']); this.input = {}; if (keys.yaw != null) this.player.yaw = yawToRot(keys.yaw); if (keys.pitch != null) this.player.pitch = keys.pitch * RAD; for (const k in keys) if (!one.has(k)) this.input[k] = keys[k]; if (keys.kick) this.kick(); if (keys.use) { this.aim(); this.use(); } if (keys.grab) { this.aim(); this.hand(); } if (keys.throw) this.props.toss(); if (keys.lantern) this.setLantern(!this.lanternOn); for (let i = 0; i < Math.round(sec * 60); i++) this.fixed(); this.input = I; return this.stats(); }
  walkTo(path, opt = {}) {
    const p = this.player, old = this.input; let i = 0, ok = true, kicks = 0; for (; i < path.length && ok; i++) { const [x, z] = path[i], max = (Math.hypot(x - p.pos.x, z - p.pos.z) / 1.2 + 9) * 60; let still = 0, n = 0; while (true) { const dx = x - p.pos.x, dz = z - p.pos.z; if (Math.hypot(dx, dz) < (opt.r || .35)) break; if (++n > max) { ok = false; break; } p.yaw = Math.atan2(-dx, -dz); if (p.mode !== 'climb') p.pitch = 0; this.input = { f: 1, run: opt.run ? 1 : 0 }; if (p.blockT > .2) { still++; if ((still === 6 || still % 90 === 60) && !(this.kickCool > 0)) { this.kick(); kicks++; } if (still % 90 > 75) this.input.jump = 1; if (still > 200 && still % 60 < 25) { this.input.l = still % 120 < 60 ? 1 : 0; this.input.r = 1 - this.input.l; } } else if (still) still--; this.fixed(); } }
    this.input = old; this.lastWalk = { ok, reached: ok ? path.length : i - 1, of: path.length, at: p.pos.toArray().map(v => +v.toFixed(2)), area: this.area?.id, stance: p.stance, kicks }; return ok;
  }
}

const game = new Game();
window.GAME = { get nav() { return game.nav; },
  ready: game.ready, teleport: (a, yaw, pitch) => game.teleport(a, yaw, pitch), renderOnce: (dt = STEP) => { game.draw(dt, false); return game.stats(); }, setPaused: b => { game.paused = !!b; }, stats: () => game.stats(), set: o => game.set(o), walkTo: (p, o) => game.walkTo(p, o), get lastWalk() { return game.lastWalk; },
  /** walk to an area (or [x,z]) along a route found on the collision. -> {ok, ...}; reach() -> areas that a walker can reach from the shaft, and the ones that not */
  async routeTo(to, opt) { const { Nav } = await import('./nav.js'); game.nav ??= new Nav(game); const t = typeof to === 'string' ? game.spot(game.areaById.get(to)) : [to[0], 0, to[1]], p = game.player.pos, r = game.nav.route(p.x, p.z, t[0], t[2]); if (!r) return { ok: false, why: 'no route', from: game.area?.id, to }; const ok = game.walkTo(r, opt); return { ...game.lastWalk, ok, to, len: r.length, at_wp: ok ? undefined : r[game.lastWalk.reached] }; },
  async reach() { const { Nav, reach } = await import('./nav.js'); game.nav = new Nav(game); const s = game.world.shaft?.p || [0, 0], got = reach(game, game.nav, [s[0], 0, s[s.length - 1]]), all = game.world.areas.map(a => a.id); return { reached: got.filter(a => all.includes(a)).length, missing: all.filter(a => !got.includes(a)) }; }, input: (k, s) => game.simulate(k, s),
  get state() { const p = game.player; return { area: game.area?.id, pos: p?.pos.toArray(), yaw: -(p?.yaw || 0) / RAD, pitch: (p?.pitch || 0) / RAD, loaded: game.loaded, paused: game.paused, lantern: game.lanternOn, mode: p?.mode, stance: p?.stance, held: game.props?.held?.def.name || null, fading: game.fading, doors: Object.fromEntries((game.doors?.list || []).map(d => [d.id, d.state])), chalice: game.triggers?.chalice }; }, game, THREE, U,
};
game.boot().catch(e => { console.error(e); game._no(e); game.ui?.oops(/webgl/i.test(e.message) ? 'This browser could not start WebGL 2. Try Chrome, Firefox or Safari with graphics acceleration switched on.' : 'The game could not start: ' + e.message); });
