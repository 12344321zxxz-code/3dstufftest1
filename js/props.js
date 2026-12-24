// Dynamic clutter: instanced drawing, light cube per piece, push / kick / grab / throw / smash.
import * as THREE from 'three';
import { RAPIER, G_PROP, G_LIGHT, G_HANG, G_DEBRIS, STATIC, PROP, DOOR, HANG, LIGHT, FALLEN, PLAYER, groups } from './physics.js';
import { geometry } from './loader.js';
import { U, PROBE_W, newCube } from './materials.js';
import { clamp, damp, rand, warn } from './util.js';

const G_HELD = groups(PROP, STATIC | PROP | DOOR | HANG | LIGHT | FALLEN), G_HIT = groups(0xffff, PROP | LIGHT | HANG);
const V = () => new THREE.Vector3(), M4 = new THREE.Matrix4(), S3 = V(), P3 = V(), Q4 = new THREE.Quaternion(), T3 = V();
const BREAK_AT = { glass: 3.2, ceramic: 3.6, bone: 5.5, wood: 8 };
const FAMILY = { stone: 'stone', wood: 'wood', metal: 'metal', ceramic: 'ceramic', glass: 'glass', bone: 'bone', cloth: 'cloth', wet: 'wet', foliage: 'foliage', paper: 'paper', sand: 'dirt', dirt: 'dirt' };

function mergePos(list) { let n = 0, m = 0; for (const g of list) { n += g.attributes.position.count; m += g.index.count; } const P = new Float32Array(n * 3), I = n > 65535 ? new Uint32Array(m) : new Uint16Array(m); let a = 0, b = 0; for (const g of list) { P.set(g.attributes.position.array, a * 3); const q = g.index.array; for (let i = 0; i < q.length; i++) I[b++] = q[i] + a; a += g.attributes.position.count; } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); o.setIndex(new THREE.BufferAttribute(I, 1)); return o; }

export class Props {
  constructor(game, defs, buf) {
    this.g = game; this.defs = new Map(); this.list = []; this.byBody = new Map(); this.active = new Set(); this.debris = []; this.held = null; this.shadowDefs = []; this.rows = 0; this.lastSort = V().set(1e9, 0, 0);
    if (buf) for (const [n, d] of Object.entries(defs)) try { this.defs.set(n, this.makeDef(n, d, buf)); } catch (e) { warn(`prop ${n}: ${e.message}`); }
  }
  makeDef(name, d, buf) {
    const bb = new THREE.Box3(), meshes = (d.meshes || []).map(r => { const geo = geometry(r, buf, { bake: true }); bb.union(geo.boundingBox); return { geo, mat: r.mat }; });
    return { ...d, name, meshes, bb, radius: bb.getSize(V()).length() / 2, top: V().set((bb.min.x + bb.max.x) / 2, bb.max.y, (bb.min.z + bb.max.z) / 2), mid: bb.getCenter(V()), mass: d.mass || 1, list: [], dirty: true };
  }
  has(n) { return this.defs.has(n); }
  add(r) {
    const d = this.defs.get(r.n); if (!d) { warn(`prop "${r.n}" is not in props.json`); return null; }
    const s = r.s || 1, w = this.g.phys.world, q = r.q || [0, 0, 0, 1], mass = d.mass * s * s * s, light = mass < 2.5 && d.radius * s < .45;
    const p = { def: d, n: r.n, kind: 'prop', s, mass, area: r.area || this.g.areaAt(...r.p)?.id, row: this.rows++, pos: V().set(...r.p), rot: new THREE.Quaternion(...q), pp: V().set(...r.p), pr: new THREE.Quaternion(...q), mat: new THREE.Matrix4(), vis: false, light, speed: 0, snd: 0, hang: !!r.hang, float: d.float, fixed: r.fixed, home: r.p };
    p.mat.compose(p.pos, p.rot, S3.setScalar(s)); const big = Math.max(...d.bb.getSize(T3).toArray()) * s;
    const bd = (r.fixed ? RAPIER.RigidBodyDesc.fixed() : RAPIER.RigidBodyDesc.dynamic()).setTranslation(...r.p).setRotation({ x: q[0], y: q[1], z: q[2], w: q[3] }).setSleeping(true).setLinearDamping(p.hang ? .35 : .12).setAngularDamping(p.hang ? .7 : .5).setCcdEnabled(big < .12);
    p.body = w.createRigidBody(bd); p.col = w.createCollider(this.g.phys.shape(d.col, s, d.bb).setMass(mass).setFriction(.7).setRestitution(d.sound === 'metal' ? .22 : .1).setCollisionGroups(p.group = p.hang ? G_HANG : light ? G_LIGHT : G_PROP).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(mass * 42), p.body);
    this.g.phys.own(p.col, { kind: 'prop', ref: p, surface: d.sound }); this.byBody.set(p.body.handle, p);
    if (p.hang) { const t = d.top.clone().multiplyScalar(s), a = t.clone().applyQuaternion(p.rot).add(p.pos); w.createImpulseJoint(RAPIER.JointData.spherical({ x: a.x, y: a.y, z: a.z }, { x: t.x, y: t.y, z: t.z }), this.g.phys.fixed, p.body, false); }
    d.list.push(p); d.dirty = true; this.list.push(p); return p;
  }
  /** after all zones are in: GPU side */
  build() {
    const n = Math.max(1, this.rows); this.data = new Uint8Array(PROBE_W * n * 4); this.tex = new THREE.DataTexture(this.data, PROBE_W, n); this.tex.colorSpace = THREE.NoColorSpace; this.tex.flipY = false; U.uProbe.value = this.tex;
    for (const p of this.list) { P3.copy(p.def.mid).multiplyScalar(p.s).applyQuaternion(p.rot).add(p.pos); this.g.probes.row(P3.x, P3.y, P3.z, p.area, this.data, p.row * PROBE_W * 4, 1); } this.tex.needsUpdate = true;
    for (const d of this.defs.values()) {
      const c = d.list.length; if (!c) continue; d.inst = new THREE.InstancedBufferAttribute(new Float32Array(c * 16), 16); d.rowA = new THREE.InstancedBufferAttribute(new Float32Array(c), 1); d.inst.setUsage(THREE.DynamicDrawUsage); d.rowA.setUsage(THREE.DynamicDrawUsage); d.draw = []; d.cast = [];
      for (const m of d.meshes) {
        const geo = m.geo.clone(); for (const k in m.geo.attributes) geo.setAttribute(k, m.geo.attributes[k]); geo.setIndex(m.geo.index); geo.setAttribute('aRow', d.rowA); const mat = this.g.mats.get(m.mat, 'prop');
        const im = new THREE.InstancedMesh(geo, mat, c); im.instanceMatrix = d.inst; im.frustumCulled = false; im.matrixAutoUpdate = false; im.count = 0; im.visible = false; this.g.scene.add(im); d.draw.push(im);
      }
      // for the lantern shadow all solid parts of a prop are one mesh
      const solid = d.meshes.filter(m => (this.g.mats.def(m.mat).mode || 'opaque') === 'opaque'), cut = d.meshes.filter(m => this.g.mats.def(m.mat).mode === 'cutout'); d.near = new THREE.Box3();
      for (const [geo, name] of [...(solid.length ? [[mergePos(solid.map(m => m.geo)), solid[0].mat]] : []), ...cut.map(m => [m.geo, m.mat])]) { const sm = new THREE.InstancedMesh(geo, this.g.mats.depth(name), c); sm.instanceMatrix = d.inst; sm.frustumCulled = false; sm.matrixAutoUpdate = false; sm.count = 0; sm.visible = false; this.g.shadowScene.add(sm); d.cast.push(sm); }
    }
  }
  setVisible(isVis) {
    for (const p of this.list) { if (p.gone) continue; const v = isVis(p.area); if (v === p.vis && p.init) continue; p.init = true; p.vis = v; p.def.dirty = true; if (!p.fixed && (v || !this.active.has(p))) { p.body.setEnabled(v); if (v) p.body.sleep(); } }
  }
  step(dt) {
    for (const p of this.active) { p.pp.copy(p.pos); p.pr.copy(p.rot); p.seen = false; }
    this.g.phys.world.forEachActiveRigidBody(b => {
      const p = this.byBody.get(b.handle); if (!p || p.gone) return; if (!this.active.has(p)) { this.active.add(p); p.pp.copy(p.pos); p.pr.copy(p.rot); }
      p.seen = true; b.translation(p.pos); b.rotation(p.rot); const v = b.linvel(); p.speed = Math.hypot(v.x, v.y, v.z);
      if (p.pos.y < (this.g.minY ?? -40) - 6) { b.setTranslation({ x: p.home[0], y: p.home[1] + .1, z: p.home[2] }, true); b.setLinvel({ x: 0, y: 0, z: 0 }, true); }
      const w = this.g.water?.at(p.pos.x, p.pos.z, p.pos.y); if (w && p.pos.y < w.y + .1) this.buoy(p, b, w, v, dt);
    });
    for (const p of this.active) if (!p.seen) { p.rest = (p.rest || 0) + 1; if (p.rest > 3) { this.active.delete(p); p.pp.copy(p.pos); p.pr.copy(p.rot); this.place(p, 1); this.light(p, 1); p.rest = 0; } } else p.rest = 0;
    for (const d of this.debris) { d.t += dt; d.pp.copy(d.pos); d.pr.copy(d.rot); d.body.translation(d.pos); d.body.rotation(d.rot); if (d.t > d.life) d.dead = true; }
    if (this.debris.some(d => d.dead)) this.debris = this.debris.filter(d => { if (d.dead) this.dropDebris(d); return !d.dead; });
    if (this.held) this.carry(dt);
  }
  buoy(p, b, w, v, dt) {
    const h = clamp((w.y + .06 - p.pos.y) / (p.def.radius * p.s * 1.2 + .05)), m = b.mass(), f = this.g.water.flow(p.pos.x, p.pos.z, w); if (!p.wet) { p.wet = true; if (p.speed > 1) this.g.water.splash(p.pos, -p.speed * clamp(m / 5, .2, 1)); }
    b.applyImpulse({ x: (f.x - v.x) * m * 1.6 * h * dt, y: ((p.float ?? p.def.sound === 'wood') ? 9.81 * m * (h * 1.9) : 4.5 * m * h) * dt - v.y * m * 2.4 * h * dt, z: (f.z - v.z) * m * 1.6 * h * dt }, true);
  }
  place(p, a) { P3.lerpVectors(p.pp, p.pos, a); Q4.slerpQuaternions(p.pr, p.rot, a); p.mat.compose(P3, Q4, S3.setScalar(p.s)); p.def.dirty = true; }
  light(p, t) { P3.copy(p.def.mid).multiplyScalar(p.s).applyQuaternion(p.rot).add(p.pos); this.g.probes.row(P3.x, P3.y, P3.z, null, this.data, p.row * PROBE_W * 4, t); this.tex.needsUpdate = true; }
  frame(dt, alpha, eye) {
    this.fc = (this.fc || 0) + 1; for (const p of this.active) { this.place(p, alpha); if ((this.fc + p.row) % 4 === 0) this.light(p, clamp(dt * 24)); }
    const resort = this.lastSort.distanceToSquared(eye) > .3; if (resort) this.lastSort.copy(eye);
    for (const d of this.defs.values()) { if (!d.draw || !(d.dirty || resort)) continue; d.dirty = false; const near = [], far = [];
      for (const p of d.list) if (p.vis && !p.gone) (p.pos.distanceToSquared(eye) < 42 ? near : far).push(p);
      let i = 0; for (const a of [near, far]) for (const p of a) { p.mat.toArray(d.inst.array, i * 16); d.rowA.array[i++] = p.row; }
      d.inst.needsUpdate = d.rowA.needsUpdate = true; for (const m of d.draw) { m.count = i; m.visible = i > 0; } for (const m of d.cast) m.count = near.length; d.near.makeEmpty(); for (const p of near) { const r = d.radius * p.s * 1.7; d.near.expandByPoint(T3.copy(p.pos).addScalar(r)); d.near.expandByPoint(T3.copy(p.pos).addScalar(-r)); } }
    for (const d of this.debris) { const k = clamp((d.life - d.t) / .8); d.mesh.position.lerpVectors(d.pp, d.pos, alpha); d.mesh.quaternion.slerpQuaternions(d.pr, d.rot, alpha); d.mesh.scale.setScalar(Math.max(.001, k)); d.mesh.updateMatrix(); d.mesh.matrixWorld.copy(d.mesh.matrix); d.cast?.matrixWorld.copy(d.mesh.matrix); }
  }
  wake(p) { p.body.wakeUp(); }
  impact(o, other, f) {
    if (o.kind === 'debris') { if (this.g.time - (o.ref.snd || 0) > .3) { o.ref.snd = this.g.time; this.sound(o.surface, o.ref.pos, .25); } return; }
    const p = o.ref; if (p.gone) return; const dv = Math.min(f / 60 / p.mass, (p.speed + (other?.ref?.speed || 0) + (other?.kind === 'player' ? 1 : 0)) * 1.5); if (dv < .55) return;
    if (p.def.break && dv > (p.def.breakAt || BREAK_AT[p.def.sound] || 5) && !(this.held === p && dv < 7)) { (this.toBreak || (this.toBreak = [])).push(p); return; }
    if (this.g.time - p.snd > .11) { p.snd = this.g.time; this.sound(p.def.sound, p.pos, clamp(dv / 5.5, .08, 1) * clamp(.45 + p.mass / 12, .5, 1), clamp(1.15 - p.mass * .012, .75, 1.15) * rand(.92, 1.08)); }
    if (dv > 5 && p.mass > 4) this.g.fx?.puff(p.pos, 4, .35);
  }
  sound(fam, pos, vol, rate = 1) { fam = FAMILY[fam] || 'stone'; this.g.audio?.play([`impact_${fam}`, 'impact_stone'], pos, vol, rate); }
  /** physics callbacks may not change the world, so breaking waits until the step is over */
  flush() { if (this.toBreak) { const l = this.toBreak; this.toBreak = null; for (const p of l) this.smash(p); } }
  smash(p, push) {
    if (p.gone) return; if (this.held === p) this.held = null; p.gone = true; p.def.dirty = true; this.active.delete(p); const v = p.body.linvel(), w = p.body.angvel(); const vel = V().set(v.x, v.y, v.z); if (push) vel.add(push);
    this.byBody.delete(p.body.handle); this.g.phys.removeBody(p.body); this.shatter(p.def.meshes, p.mat, vel, { family: p.def.sound, n: clamp(Math.round(5 + p.def.radius * p.s * 22), 6, 14), mass: p.mass, spin: w });
    const c = P3.copy(p.def.mid).multiplyScalar(p.s).applyQuaternion(p.rot).add(p.pos).clone(); this.g.audio?.play([`break_${FAMILY[p.def.sound] || 'ceramic'}`, `shatter_${p.def.sound}`, 'break_glass', 'break_ceramic'], c, .9, rand(.92, 1.1)); this.g.fx?.puff(c, 5, .3); this.g.fx?.chips(c, 10, p.def.shards || p.def.meshes[0]?.mat, vel); this.g.triggers?.onBreak?.(p);
  }
  /** split real meshes into pieces that keep their texture */
  shatter(meshes, mat, vel, o = {}) {
    const box = new THREE.Box3(); for (const m of meshes) box.union(m.geo.boundingBox); const size = box.getSize(V()), seeds = Array.from({ length: o.n || 8 }, () => V().set(rand(box.min.x, box.max.x), rand(box.min.y, box.max.y), rand(box.min.z, box.max.z)));
    const pos = V(), rot = new THREE.Quaternion(), sc = V(); mat.decompose(pos, rot, sc); const c = box.getCenter(V()).multiply(sc).applyQuaternion(rot).add(pos), cube = this.g.probes.cube(c.x, c.y + .1, c.z, null), parts = seeds.map(() => []);
    for (const m of meshes) {
      const P = m.geo.attributes.position.array, I = m.geo.index.array, by = seeds.map(() => []);
      for (let i = 0; i < I.length; i += 3) { T3.set(0, 0, 0); for (let k = 0; k < 3; k++) { const a = I[i + k] * 3; T3.x += P[a] / 3; T3.y += P[a + 1] / 3; T3.z += P[a + 2] / 3; } let b = 0, bd = 1e9; seeds.forEach((s, j) => { const d = s.distanceToSquared(T3); if (d < bd) { bd = d; b = j; } }); by[b].push(I[i], I[i + 1], I[i + 2]); }
      const mt = this.g.mats.get(m.mat, 'dyn', { own: true, twoSide: true, cube }); by.forEach((ix, j) => ix.length && parts[j].push([m.geo, ix, mt]));
    }
    for (const part of parts) {
      if (!part.length) continue; const b = new THREE.Box3(); for (const [g, ix] of part) { const P = g.attributes.position.array; for (const i of ix) b.expandByPoint(T3.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])); } const mid = b.getCenter(V()), grp = new THREE.Group();
      for (const [g, ix, mt] of part) { const map = new Map(), p = [], n = [], u = [], q = []; const P = g.attributes.position.array, N = g.attributes.normal, UV = g.attributes.uv.array;
        for (const i of ix) { let k = map.get(i); if (k === undefined) { map.set(i, k = map.size); p.push((P[i * 3] - mid.x) * sc.x, (P[i * 3 + 1] - mid.y) * sc.y, (P[i * 3 + 2] - mid.z) * sc.z); n.push(N.getX(i), N.getY(i), N.getZ(i)); u.push(UV[i * 2], UV[i * 2 + 1]); } q.push(k); }
        const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); geo.setIndex(q); grp.add(new THREE.Mesh(geo, mt)); }
      const h = b.getSize(V()).multiply(sc).multiplyScalar(.42), at = mid.clone().multiply(sc).applyQuaternion(rot).add(pos), out = at.clone().sub(c).normalize(); this.addDebris(grp, at, rot, h, { mass: Math.max(.05, (o.mass || 1) / parts.length), vel: vel.clone().multiplyScalar(rand(.35, .8)).addScaledVector(out, rand(.6, 2.2) * (o.burst || 1)).add(T3.set(rand(-.5, .5), rand(.3, 1.6), rand(-.5, .5))), ang: rand(4, 14), family: o.family, life: o.life || rand(16, 26), cube });
    }
  }
  addDebris(obj, at, rot, h, o) {
    const w = this.g.phys.world; if (this.debris.length > 150) this.dropDebris(this.debris.shift()); const m = x => Math.max(.012, x);
    const b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(at.x, at.y, at.z).setRotation(rot).setLinvel(o.vel.x, o.vel.y, o.vel.z).setAngvel({ x: rand(-1, 1) * o.ang, y: rand(-1, 1) * o.ang, z: rand(-1, 1) * o.ang }).setAngularDamping(.8).setLinearDamping(.1).setCcdEnabled(true));
    const c = w.createCollider(RAPIER.ColliderDesc.cuboid(m(h.x), m(h.y), m(h.z)).setMass(o.mass).setFriction(.8).setRestitution(.2).setCollisionGroups(G_DEBRIS).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(o.mass * 160), b);
    const d = { kind: 'debris', body: b, mesh: obj, pos: at.clone(), rot: rot.clone(), pp: at.clone(), pr: rot.clone(), t: 0, life: o.life ?? 30, cube: o.cube }; this.g.phys.own(c, { kind: 'debris', ref: d, surface: o.family }); obj.matrixAutoUpdate = false; this.g.scene.add(obj);
    if (o.cast) { d.cast = o.cast; this.g.shadowScene.add(o.cast); } this.debris.push(d); return d;
  }
  dropDebris(d) { this.g.scene.remove(d.mesh); if (d.cast) this.g.shadowScene.remove(d.cast); d.mesh.traverse(m => { if (m.isMesh && !m.userData.keep) m.geometry.dispose(); }); this.g.phys.removeBody(d.body); d.dead = true; }
  // ---------------------------------------------------------------- hands and feet
  pickAt(eye, dir, max = 2.3) { const h = this.g.phys.ray(eye, dir, max, G_HIT); return h?.owner?.kind === 'prop' ? { ...h, prop: h.owner.ref } : null; }
  grab(p) { if (p.hang || p.fixed || p.mass > 45) { p.body.wakeUp(); p.body.applyImpulse(this.g.player.look(V()).multiplyScalar(-p.mass * 1.2), true); return false; } this.held = p; p.body.wakeUp(); p.col.setCollisionGroups(G_HELD); p.body.setGravityScale(0, true); p.body.setAngularDamping(6); this.dist = clamp(p.def.radius * p.s + .75, .9, 1.7); this.relYaw = this.g.player.yaw; this.relQ = p.rot.clone(); this.g.audio?.play(['grab', 'cloth_move'], p.pos, .4); return true; }
  release(v) { const p = this.held; if (!p) return; this.held = null; if (p.gone) return; p.body.setGravityScale(1, true); p.body.setAngularDamping(.5); p.col.setCollisionGroups(p.group); if (v) p.body.setLinvel(v, true); else { const l = p.body.linvel(); p.body.setLinvel({ x: clamp(l.x, -3, 3), y: clamp(l.y, -3, 3), z: clamp(l.z, -3, 3) }, true); } }
  toss() { const p = this.held; if (!p) return; const k = clamp(12 / (1 + p.mass * .07), 3.5, 11), d = this.g.player.look(V()); this.release({ x: d.x * k + this.g.player.vel.x * .5, y: d.y * k + 1.1, z: d.z * k + this.g.player.vel.z * .5 }); p.body.setAngvel({ x: rand(-5, 5), y: rand(-5, 5), z: rand(-5, 5) }, true); this.g.audio?.play(['whoosh', 'throw'], null, .45); }
  scroll(d) { if (this.held) this.dist = clamp(this.dist + d, .7, 2.4); }
  carry() {
    const p = this.held, pl = this.g.player, e = pl.eyePos(P3), d = pl.look(T3); const q = Q4.setFromAxisAngle({ x: 0, y: 1, z: 0 }, pl.yaw - this.relYaw).multiply(this.relQ), c = p.def.mid.clone().multiplyScalar(p.s).applyQuaternion(p.rot); const tx = e.x + d.x * this.dist - c.x - p.pos.x, ty = e.y + d.y * this.dist - .08 - c.y - p.pos.y, tz = e.z + d.z * this.dist - c.z - p.pos.z, l = Math.hypot(tx, ty, tz); if (l > 1.7) return this.release();
    const k = Math.min(14, 9 / l) / (1 + p.mass * .03); p.body.setLinvel({ x: tx * k + pl.vel.x * .6, y: ty * k, z: tz * k + pl.vel.z * .6 }, true); const dq = q.multiply(p.rot.clone().invert()); if (dq.w < 0) dq.set(-dq.x, -dq.y, -dq.z, -dq.w); p.body.setAngvel({ x: dq.x * 16, y: dq.y * 16, z: dq.z * 16 }, true);
  }
  kick(eye, dir) {
    let n = 0; const f = V().set(dir.x, 0, dir.z).normalize(), pl = this.g.player.pos;
    for (const p of [...this.list]) { if (!p.vis || p.gone || p.fixed) continue; P3.copy(p.def.mid).multiplyScalar(p.s).applyQuaternion(p.rot).add(p.pos); const dx = P3.x - pl.x, dz = P3.z - pl.z, dy = P3.y - pl.y, r = Math.hypot(dx, dz); if (r > 1.55 + p.def.radius * p.s * .5 || dy < -.6 || dy > 1.9) continue; const c = (dx * f.x + dz * f.z) / (r + 1e-4); if (c < .62 && r > .35) continue; if (this.g.phys.blocked(eye, P3, .3)) continue;
      n++; const k = clamp(8.5 / (1 + p.mass * .06), .8, 7.5); if (p.def.kick || (p.def.break && p.mass < 6 && Math.random() < .75)) { this.smash(p, f.clone().multiplyScalar(4)); continue; }
      p.body.wakeUp(); p.body.setLinvel({ x: f.x * k + dx * .5, y: k * .32 + .5, z: f.z * k + dz * .5 }, true); p.body.setAngvel({ x: f.z * k * rand(.6, 1.6), y: rand(-3, 3), z: -f.x * k * rand(.6, 1.6) }, true); this.sound(p.def.sound, P3, .8, rand(.85, 1)); }
    return n;
  }
}
