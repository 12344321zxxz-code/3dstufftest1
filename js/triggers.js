// Everything that reacts: teleport rug, levers, blade, bells, signs, climbing, root curtains, boulder. All of it data-driven.
import * as THREE from 'three';
import { RAPIER, G_PROP, groups, STATIC, PROP, LIGHT, DOOR } from './physics.js';
import { newCube } from './materials.js';
import { clamp, damp, rand, smooth, RAD, yawToRot, rng, warn } from './util.js';
import { Boat } from './boat.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), arr = a => V(...a);
export class Triggers {
  constructor(game) { this.g = game; this.tele = []; this.levers = []; this.blades = []; this.bells = []; this.signs = []; this.climbs = []; this.roots = []; this.boats = []; this.boulders = []; this.chalice = 1; this.chaliceOn = 1; this.goldT = 0; this.warpT = 0; this.tiltT = 9; this.zoom = null; this.kicks = []; }
  addZone(j) {
    for (const t of j.triggers || []) try {
      const p = t.p ? arr(t.p) : V(), g = this.g;
      switch (t.t) {
        case 'teleport': this.tele.push({ ...t, p, r: t.r || .75, cool: 0, hold: 0 }); break;
        case 'lever': this.levers.push(this.lever(t, p)); break;
        case 'blade': case 'pendulum': this.blades.push(this.blade(t, p)); break;
        case 'bell': case 'chime': this.bells.push({ ...t, p, r: t.r || .3, sw: 0, snd: t.sound || 'bell_ding' }); break;
        case 'sign': this.signs.push({ ...t, p, r: t.r || .45 }); break;
        case 'climb': this.climbs.push({ p, h: t.h || [.5, 2, .5], top: t.top ?? p.y + (t.h?.[1] ?? 2) }); break;
        case 'roots': this.roots.push(this.curtain(t, p)); break;
        case 'boat': this.boats.push(new Boat(g, t, p)); break;
        case 'boulder': this.boulderDef = { ...t, p }; break;
        case 'pushable': break;                       // plain heavy props do this by themselves
        default: warn(`trigger type "${t.t}" is not known`);
      }
    } catch (e) { warn(`trigger ${t.t}: ${e.message}`); }
  }
  areaOf(p) { return this.g.areaAt(p.x, p.y, p.z)?.id; }
  mesh(geo, mat, cube, parent) { const m = new THREE.Mesh(geo, this.g.mats.get(mat, 'dyn', { own: true, cube })); m.frustumCulled = false; parent.add(m); return m; }
  propGroup(names, cube) { for (const n of names) { const d = this.g.props.defs.get(n); if (!d) continue; const g = new THREE.Group(); for (const m of d.meshes) this.mesh(m.geo, m.mat, cube, g); g.userData.def = d; return g; } return null; }
  // ---------------------------------------------------------------- lever
  lever(t, p) {
    const g = this.g, cube = g.probes.cube(p.x, p.y, p.z, null), o = new THREE.Group(); o.position.copy(p); o.rotation.y = (t.yaw || 0) * RAD; let h = this.propGroup(['lever_handle'], cube);
    if (!h) { h = new THREE.Group(); const c = new THREE.CylinderGeometry(.014, .019, .42, 8); c.translate(0, .21, 0); this.mesh(c, 'iron_rust', cube, h); const k = new THREE.SphereGeometry(.036, 12, 8); k.translate(0, .43, 0); this.mesh(k, 'brass', cube, h); const b = new THREE.CylinderGeometry(.034, .034, .09, 12); b.rotateZ(Math.PI / 2); this.mesh(b, 'iron_cast', cube, h); }
    o.add(h); g.scene.add(o); const area = this.areaOf(V(p.x + Math.sin(o.rotation.y) * .4, p.y, p.z + Math.cos(o.rotation.y) * .4)); const l = { ...t, p, o, h, area, a: -.6, to: -.6, on: false, n: t.n || 1 }; h.rotation.x = l.a * -1; return l;
  }
  pull(l) { if (Math.abs(l.a - l.to) > .1) return; l.on = !l.on; l.to = l.on ? .75 : -.6; this.g.audio?.play('lever_pull', l.p, 1); this.g.shake(.1); this.kicks.push({ t: .55, f: () => this.effect(l.n, l.on) }); }
  effect(n, on) {
    const g = this.g, a = g.audio; if (n === 1) this.tilt(); else if (n === 2) { for (let i = 0; i < 7; i++) { const w = rand(6.28), r = 4 + i * 1.6; a?.play(['bone_rattle', 'impact_bone'], { x: g.player.pos.x + Math.cos(w) * r, y: g.player.pos.y + 1, z: g.player.pos.z + Math.sin(w) * r }, 1, rand(.7, 1.1), i * .32); } g.shake(.2); for (const p of g.props.list) if (p.vis && !p.gone && !p.hang && p.def.sound === 'bone') { p.body.wakeUp(); p.body.applyImpulse({ x: rand(-.4, .4) * p.mass, y: 1.7 * p.mass, z: rand(-.4, .4) * p.mass }, true); } }
    else if (n === 3) { this.goldT = 60; a?.play('gold_shimmer', null, .9); } else if (n === 4) { this.chaliceOn = this.chaliceOn ? 0 : 1; a?.play(['gold_shimmer', 'whoosh'], null, .5, this.chaliceOn ? 1.2 : .6); } else if (n === 5) { this.warpT = 10; a?.play(['teleport'], null, .5, .6); }
    else if (n === 6) { const d = g.doors.byId.get('s34'); a?.play(['scrape_stone'], null, .6, .8); d?.auto(); }
  }
  /** lever 1: the floor seems to tip, everything loose slides and a boulder comes through */
  tilt() {
    const g = this.g, d = this.boulderDef, lv = this.levers.find(l => l.n === 1), A = g.areaById.get(d?.area || lv?.area || g.area?.id); this.tiltT = 0; g.audio?.play('floor_tilt_rumble', null, 1); let from, to; if (d) { from = d.p.clone(); to = arr(d.to); } else { const c = V(), b = new THREE.Box2(); for (const q of A?.poly || [[0, 0]]) b.expandByPoint({ x: q[0], y: q[1] }); const m = b.getCenter(new THREE.Vector2()), s = b.getSize(new THREE.Vector2()); from = V(b.min.x + 1.6, (A?.y || 0) + 1.6, m.y); to = V(b.max.x - 1.6, (A?.y || 0) + 1.6, m.y); }
    this.tdir = to.clone().sub(from).setY(0).normalize(); for (const p of g.props.list) if (p.vis && !p.gone && p.area === A?.id) p.body.wakeUp();
    const own = d?.prop && g.props.list.find(p => p.n === d.prop && !p.gone);      // the room already has its boulder: roll that one, back and forth
    if (own) { const at = own.body.translation(), back = Math.hypot(at.x - to.x, at.z - to.z) < Math.hypot(at.x - from.x, at.z - from.z); if (back) this.tdir.negate(); const k = own.def.col?.r || 1.38; own.body.wakeUp(); own.body.setLinvel({ x: this.tdir.x * 1.6, y: 0, z: this.tdir.z * 1.6 }, true); own.body.setAngvel({ x: this.tdir.z * 1.6 / k, y: 0, z: -this.tdir.x * 1.6 / k }, true); g.audio?.play('scrape_stone', at, 1, .6); return; }
    const r = d?.r || 1.35; if (this.ball) this.dropBall(); const cube = newCube(), geo = new THREE.IcosahedronGeometry(r, 5), P = geo.attributes.position, q = V(); for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i); const n = q.clone().normalize(), k = 1 + .05 * Math.sin(n.x * 5 + n.y * 3) + .04 * Math.sin(n.z * 7 - n.x * 4) + .025 * Math.sin(n.y * 13 + n.z * 9); P.setXYZ(i, q.x * k, q.y * k, q.z * k); } geo.computeVertexNormals(); const u = geo.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 3, u.getY(i) * 1.5);
    const o = new THREE.Group(); this.mesh(geo, 'cave_wall', cube, o); g.scene.add(o); const b = g.phys.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(from.x, from.y + .2, from.z).setLinvel(this.tdir.x * 1.5, 0, this.tdir.z * 1.5).setCcdEnabled(true)); g.phys.own(g.phys.world.createCollider(RAPIER.ColliderDesc.ball(r).setMass(900).setFriction(.9).setRestitution(.12).setCollisionGroups(groups(PROP, STATIC | PROP | LIGHT | DOOR)), b), { kind: 'boulder' }); const cast = new THREE.Mesh(geo, g.mats.depth('cave_wall')); cast.matrixAutoUpdate = false; g.shadowScene.add(cast); this.ball = { b, o, cast, r, cube, t: 0, v: 0, pos: from.clone() };
  }
  dropBall() { const B = this.ball; if (!B) return; this.g.scene.remove(B.o); this.g.shadowScene.remove(B.cast); this.g.phys.removeBody(B.b); this.ball = null; }
  // ---------------------------------------------------------------- pendulum blade
  blade(t, p) {
    const g = this.g, cube = g.probes.cube(p.x, p.y - 1.2, p.z, null), len = t.len || 2, o = new THREE.Group(); o.position.copy(p); o.rotation.y = (t.axis === 'x' ? 0 : 90) * RAD; let m = this.propGroup(['pendulum_blade', 'blade_pendulum', 'blade_trap', 'blade'], cube); const hang = new THREE.Group(); o.add(hang);
    if (m) { m.position.y = -(m.userData.def.bb.max.y); hang.add(m); } else {
      const s = new THREE.Shape(), R = .52; s.moveTo(-R, .02); s.quadraticCurveTo(0, -.66, R, .02); s.quadraticCurveTo(0, -.2, -R, .02); const e = new THREE.ExtrudeGeometry(s, { depth: .012, bevelEnabled: true, bevelThickness: .012, bevelSize: .02, bevelSegments: 1, curveSegments: 14 }); e.translate(0, -len + .5, -.006); this.mesh(e, 'steel', cube, hang); const r = new THREE.CylinderGeometry(.022, .03, len - .35, 8); r.translate(0, -(len - .35) / 2, 0); this.mesh(r, 'iron_rust', cube, hang); const k = new THREE.CylinderGeometry(.07, .07, .16, 10); k.rotateX(Math.PI / 2); this.mesh(k, 'iron_cast', cube, hang); const w = new THREE.CylinderGeometry(.06, .06, .12, 8); w.rotateX(Math.PI / 2); w.translate(0, -len + .42, 0); this.mesh(w, 'brass', cube, hang); }
    g.scene.add(o); return { ...t, p, o, hang, len, area: this.areaOf(V(p.x, p.y - 1.5, p.z)), ph: t.phase || 0, per: t.period || 2.4, amp: (t.amp || 58) * RAD, hit: 0, last: 0 };
  }
  // ---------------------------------------------------------------- hanging roots that part
  curtain(t, p) {
    const g = this.g, cube = g.probes.cube(p.x, p.y + 1, p.z, null), o = new THREE.Group(), w = t.w || 1.4, h = t.h || 1.95, n = t.n || Math.round(w * 9), r = rng((p.x * 91 + p.z * 37) * 10 | 0), S = []; o.position.set(p.x, p.y + h, p.z); o.rotation.y = (t.yaw || 0) * RAD; const mats = ['root_bark', 'root_bark', 'bark_moss'].map(m => g.mats.get(m, 'dyn', { own: true, cube }));
    for (let i = 0; i < n; i++) { const l = h * (.55 + .42 * r()), pts = []; for (let k = 0; k <= 5; k++) pts.push(V((r() - .5) * .09 * k * .5, -l * k / 5, (r() - .5) * .09 * k * .5)); const R = .012 + r() * .022, c = new THREE.CatmullRomCurve3(pts), geo = new THREE.TubeGeometry(c, 14, R, 6, false), P = geo.attributes.position, uv = geo.attributes.uv; for (let a = 0; a <= 14; a++) { const ctr = c.getPoint(a / 14), k = 1.25 - a / 14 * .95; for (let b = 0; b <= 6; b++) { const q = a * 7 + b; P.setXYZ(q, ctr.x + (P.getX(q) - ctr.x) * k, ctr.y + (P.getY(q) - ctr.y) * k, ctr.z + (P.getZ(q) - ctr.z) * k); uv.setXY(q, uv.getY(q) * .15, uv.getX(q) * l); } } const m = new THREE.Mesh(geo, mats[i % 3]); m.frustumCulled = false; m.position.set((i + .5) / n * w - w / 2 + (r() - .5) * .08, 0, (r() - .5) * .3); o.add(m); S.push({ m, l, ax: 0, az: 0, vx: 0, vz: 0, k: 14 + r() * 14 }); }
    g.scene.add(o); return { p, o, w, h, S, area: this.areaOf(V(p.x, p.y + .5, p.z)), rot: o.rotation.y, snd: 0 };
  }
  // ---------------------------------------------------------------- queries
  climbAt(pl) {
    const s = this.g.world.shaft, p = pl.pos; if (s?.p) { const sy = s.p.length > 2 ? s.p[1] : s.y0 ?? 0, sz = s.p.length > 2 ? s.p[2] : s.p[1], d = Math.hypot(p.x - s.p[0], p.z - sz); if (d < (s.r || .62) + .12 && p.y > sy - .3 && p.y < s.top + .05) return { x: s.p[0], z: sz, top: s.top, shaft: true }; }
    for (const c of this.climbs) if (Math.abs(p.x - c.p.x) < c.h[0] && Math.abs(p.z - c.p.z) < c.h[2] && p.y > c.p.y - c.h[1] - .3 && p.y < c.top + .1) return { x: p.x, z: p.z, top: c.top, wall: true };
    const a = this.g.area; if (a && !a.river && !a.cliff && a.zone !== 'forest' && p.y < (a.y || 0) - 1.1 && pl.depth < 1.1) return { x: p.x, z: p.z, top: a.y || 0, wall: true }; return null;
  }
  /** what a look ray meets among things without colliders */
  targets() { const o = []; for (const l of this.levers) o.push({ kind: 'lever', ref: l, p: V(0, .3, .08).applyAxisAngle(V(0, 1, 0), l.o.rotation.y).add(l.p), r: .3 }); for (const b of this.bells) o.push({ kind: 'bell', ref: b, p: b.p, r: b.r }); for (const s of this.signs) o.push({ kind: 'sign', ref: s, p: s.p, r: s.r }); return o; }
  use(t) { if (t.kind === 'lever') this.pull(t.ref); else if (t.kind === 'bell') this.ring(t.ref); else if (t.kind === 'sign') this.zoom = this.zoom ? null : { p: t.ref.p, at: this.g.player.pos.clone() }; else if (t.kind === 'boat') t.ref.board(); }
  ring(b) { this.g.audio?.play([b.snd, 'bell_ding'], b.p, 1); b.sw = 1; for (const p of this.g.props.list) if (p.hang && p.vis && p.pos.distanceTo(b.p) < 1) { p.body.wakeUp(); p.body.applyImpulse({ x: rand(-1, 1) * p.mass, y: 0, z: rand(-1, 1) * p.mass }, true); } }
  kick(eye, dir) { const p = this.g.player.pos; for (const b of this.bells) if (b.p.distanceTo(eye) < 1.9) this.ring(b); for (const l of this.levers) { const d = l.p.clone().sub(eye); if (d.length() < 1.7 && d.normalize().dot(dir) > .75) { this.pull(l); break; } } for (const c of this.roots) if (Math.hypot(c.p.x - p.x, c.p.z - p.z) < 1.8 + c.w / 2) { this.g.audio?.play(['chain_rattle', 'step_foliage'], c.p, .5, .7); this.g.audio?.play('step_foliage', c.p, 1, .8); this.g.fx?.chips(V(c.p.x, c.p.y + 1, c.p.z), 14, 'bark', dir.clone().multiplyScalar(2)); this.g.fx?.puff(V(c.p.x, c.p.y + 1.3, c.p.z), 5, .4, [.4, .32, .24]); for (const s of c.S) { const l = V(dir.x, 0, dir.z).applyAxisAngle(V(0, 1, 0), -c.rot); s.vx += l.z * -9 + rand(-2, 2); s.vz += l.x * 9 + rand(-2, 2); } } for (const b of this.boats) b.kick(eye, dir); }
  setVisible(isVis) { for (const l of this.levers) l.o.visible = !l.area || isVis(l.area); for (const b of this.blades) b.o.visible = !b.area || isVis(b.area); for (const c of this.roots) c.o.visible = !c.area || isVis(c.area); for (const b of this.boats) b.setVisible(isVis); }
  // ---------------------------------------------------------------- physics rate
  step(dt) {
    const g = this.g, pl = g.player, p = pl.pos; for (const k of this.kicks) { k.t -= dt; if (k.t <= 0) k.f(); } this.kicks = this.kicks.filter(k => k.t > 0);
    for (const t of this.tele) { t.cool -= dt; const d = Math.hypot(p.x - t.p.x, p.z - t.p.z); if (d < t.r && Math.abs(p.y - t.p.y) < .7 && t.cool <= 0 && !g.fading) { t.hold += dt; if (t.hold > (t.delay ?? .25)) { t.hold = 0; t.cool = 3; this.jump(t); } } else t.hold = 0; }
    for (const l of this.levers) if (Math.abs(l.to - l.a) > .002) { l.v = (l.v || 0) + ((l.to - l.a) * 90 - (l.v || 0) * 13) * dt; l.a += l.v * dt; l.h.rotation.x = -l.a; }
    for (const b of this.blades) { const w = g.time / b.per * Math.PI * 2 + b.ph, a = Math.sin(w) * b.amp; b.hang.rotation.z = a; const s = Math.sign(Math.cos(w)); if (s !== b.last) { b.last = s; if (b.o.visible) g.audio?.play('blade_swing', b.p, .7, rand(.93, 1.05), b.per * .12); } if (b.hit > 0) { b.hit -= dt; continue; }
      const c = Math.cos(b.o.rotation.y), sn = Math.sin(b.o.rotation.y), lx = Math.sin(a) * b.len * .93, y = b.p.y - Math.cos(a) * b.len * .93, x = b.p.x + lx * c, z = b.p.z - lx * sn, nx = sn, nz = c, dx = p.x - x, dz = p.z - z, al = dx * nx + dz * nz, ac = dx * c - dz * sn; if (Math.abs(al) < .36 && Math.abs(ac) < .5 && y < p.y + pl.height && y > p.y - .3) { const q = al >= 0 ? 1 : -1, v = Math.cos(w); b.hit = .9; pl.vel.set(nx * q * 5.5 + c * v * 2.5, 2.4, nz * q * 5.5 - sn * v * 2.5); pl.grounded = false; pl.air = 1; g.shake(1); pl.punchV += 9; g.audio?.play(['impact_metal'], { x, y, z }, .9, .8); g.audio?.play(['impact_cloth', 'kick_thud'], null, .9); } }
    for (const c of this.roots) { if (!c.o.visible) continue; const near = Math.hypot(c.p.x - p.x, c.p.z - p.z) < c.w / 2 + 1.2, L = V(p.x - c.p.x, 0, p.z - c.p.z).applyAxisAngle(V(0, 1, 0), -c.rot), sp = Math.hypot(pl.vel.x, pl.vel.z); for (const s of c.S) { let tx = 0, tz = 0; if (near) { const dx = s.m.position.x - L.x, dz = s.m.position.z - L.z, r = Math.hypot(dx, dz) + .001, k = smooth(.62, .1, r) * .75; tx = -dz / r * k; tz = dx / r * k; if (k > .1 && sp > .5 && g.time - c.snd > .5) { c.snd = g.time; g.audio?.play(['step_foliage'], c.p, .45, .8); } } s.vx += ((tx - s.ax) * s.k * 3 - s.vx * 3.2) * dt; s.vz += ((tz - s.az) * s.k * 3 - s.vz * 3.2) * dt; s.ax = clamp(s.ax + s.vx * dt, -1.25, 1.25); s.az = clamp(s.az + s.vz * dt, -1.25, 1.25); s.m.rotation.set(s.ax + .015 * Math.sin(g.time * .9 + s.k), 0, s.az + .015 * Math.cos(g.time * .7 + s.k)); } if (near && Math.abs(L.z) < .3 && Math.abs(L.x) < c.w / 2) { pl.vel.x *= .93; pl.vel.z *= .93; } }
    if (this.tiltT < 7) { this.tiltT += dt; const a = smooth(0, .8, this.tiltT) * smooth(7, 5.2, this.tiltT) * .17; g.phys.world.gravity = { x: this.tdir.x * 9.81 * Math.sin(a), y: -9.81 * Math.cos(a), z: this.tdir.z * 9.81 * Math.sin(a) }; const f = pl.forward(), side = f.z * this.tdir.x - f.x * this.tdir.z; pl.roll = -side * a * .7; if (this.tiltT < 5) pl.shake = Math.max(pl.shake, .12); if (this.tiltT >= 7) { g.phys.world.gravity = { x: 0, y: -9.81, z: 0 }; pl.roll = 0; } }
    const B = this.ball; if (B) { B.t += dt; const v = B.b.linvel(), s = Math.hypot(v.x, v.z); B.b.translation(B.pos); if (B.v - s > 1.2) { g.audio?.play('boulder_hit', B.pos, 1); g.shake(.9); g.fx?.puff(V(B.pos.x, B.pos.y - B.r * .6, B.pos.z), 14, 1.1, [.5, .47, .42]); } B.v = s; const dx = p.x - B.pos.x, dz = p.z - B.pos.z, d = Math.hypot(dx, dz); if (d < B.r + .3 && Math.abs(p.y + .9 - B.pos.y) < B.r + .6) { const k = 3 + s; pl.vel.x = dx / d * k; pl.vel.z = dz / d * k; if (s > 1 && pl.grounded) { pl.vel.y = 2; pl.grounded = false; g.shake(.6); } } if (B.t > 40 && d > 6) this.dropBall(); }
    for (const b of this.boats) b.step(dt); if (this.zoom && this.zoom.at.distanceTo(p) > .5) this.zoom = null;
  }
  jump(t) { const g = this.g; g.audio?.play('teleport', null, 1); g.fading = true; this.flash = 1; g.post.flashC.set(.62, .3, 1); g.fx?.shimmer(g.player.pos, .7, 30, [1.4, .5, 3]); this.kicks.push({ t: .22, f: () => { g.teleport(t.to_p || t.to || t.toArea, t.yaw, undefined, true); for (const q of this.tele) q.cool = 3; g.fading = false; this.flash = 1.4; g.fx?.shimmer(g.player.pos, .9, 40, [1.4, .5, 3]); } }); }
  // ---------------------------------------------------------------- frame rate
  frame(dt) {
    const g = this.g; if (this.flash > 0) this.flash = Math.max(0, this.flash - dt * 2.2); g.post.flash = clamp(this.flash || 0); g.dlight(0, g.player.pos, 1.2, [3, 1.2, 6], 6, this.flash || 0);
    if (Math.abs(this.chaliceOn - this.chalice) > .001) { this.chalice += clamp(this.chaliceOn - this.chalice, -dt * 1.6, dt * 1.6); } const c = this.chalice; g.mats.gain('a29').value.set(.25 + .75 * c, .4 + .6 * c);
    this.goldT = Math.max(0, this.goldT - dt); const G = g.mats.gold; G.value += ((this.goldT > 0 ? 1 : 0) - G.value) * damp(1.4, dt); if (G.value > .3 && g.isVisible?.('a22') && Math.random() < dt * 14) g.fx?.shimmer(V(g.player.pos.x + rand(-5, 5), g.player.pos.y, g.player.pos.z + rand(-5, 5)), .6, 1);
    this.warpT = Math.max(0, this.warpT - dt); g.post.warp = smooth(0, 1.2, this.warpT) * smooth(10, 9.2, this.warpT);
    if (this.ball) { const B = this.ball; B.o.position.copy(B.pos); const q = B.b.rotation(); B.o.quaternion.set(q.x, q.y, q.z, q.w); B.o.updateMatrixWorld(true); B.cast.matrixWorld.copy(B.o.matrixWorld); g.probes.cube(B.pos.x, B.pos.y, B.pos.z, null, B.cube, .1); } for (const b of this.boats) b.frame(dt);
  }
}
