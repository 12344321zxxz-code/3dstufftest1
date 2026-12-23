// Doors. E opens, F kicks. No keys, ever.
import * as THREE from 'three';
import { RAPIER, G_DOOR, G_FALLEN, DOOR, PROP, LIGHT, DEBRIS, groups } from './physics.js';
import { newCube } from './materials.js';
import { clamp, damp, rand, RAD, smooth, inPoly } from './util.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Y = V(0, 1, 0), X = V(1, 0, 0);
const G_MOVING = groups(DOOR, PROP | LIGHT | DEBRIS), OPEN = 1.6;

function plainDoor(kind) {      // used only when props.json has no such door
  const stone = kind === 'stone_secret', metal = kind === 'metal_slide', g = [], add = (w, h, d, x, y, z, mat) => { const b = new THREE.BoxGeometry(w, h, d); b.translate(x, y, z); b.computeBoundingBox(); g.push({ geo: b, mat }); };
  if (stone) add(.87, 1.95, .18, 0, .975, 0, 'stone_wall'); else if (metal) { add(.87, 1.95, .05, 0, .975, 0, 'steel'); for (const y of [.35, .98, 1.6]) add(.87, .07, .07, 0, y, 0, 'iron_cast'); }
  else { for (let i = 0; i < 5; i++) add(.168, 1.93 - (i % 2) * .012, .05, -.348 + i * .174, .965, 0, 'wood_door'); for (const y of [.32, 1.62]) { add(.8, .1, .075, 0, y, 0, 'wood_dark'); add(.6, .045, .09, -.12, y, 0, 'iron_rust'); } add(.05, .14, .12, .34, .95, 0, 'iron_cast'); }
  return g;
}

class Door {
  constructor(sys, d) {
    const g = this.g = sys.g; this.sys = sys; this.d = d; this.id = d.id; this.kind = d.kind; this.stone = d.kind === 'stone_secret'; this.metal = d.kind === 'metal_slide'; this.locked = !!d.locked; const [x0, z0, x1, z1] = d.rect, ax = d.axis === 'x';
    this.c = V((x0 + x1) / 2, d.y || 0, (z0 + z1) / 2); this.w = Math.abs(ax ? z1 - z0 : x1 - x0); this.h = d.h || 1.95; this.thick = Math.abs(ax ? x1 - x0 : z1 - z0); this.base = new THREE.Quaternion().setFromAxisAngle(Y, ax ? Math.PI / 2 : 0); this.n = V(0, 0, 1).applyQuaternion(this.base);
    const gn = (d.areas || []).some(a => g.areaById.get(a)?.zone === 'gnomes'), def = (d.model && g.props.defs.get(d.model)) || (d.kind === 'wood' && (g.props.defs.get('door_wood_' + d.carve) || gn && g.props.defs.get('door_wood_gnome'))) || g.props.defs.get('door_' + d.kind) || (/^face_/.test(d.kind) && g.props.defs.get('door_wood')), meshes = def?.meshes?.length ? def.meshes : plainDoor(d.kind), bb = new THREE.Box3(); for (const m of meshes) bb.union(m.geo.boundingBox); const s = bb.getSize(V());
    this.scale = V(clamp((this.w - .012) / s.x, .4, 1.6), clamp((this.h - .012) / s.y, .3, 1.6), 1); this.t = Math.max(.04, Math.min(s.z, .5)); this.meshes = meshes; this.box = bb; this.cube = newCube(); this.obj = new THREE.Group(); this.obj.matrixAutoUpdate = false; this.cast = new THREE.Group(); this.cast.matrixAutoUpdate = false;
    for (const m of meshes) { const a = new THREE.Mesh(m.geo, g.mats.get(m.mat, 'dyn', { own: true, cube: this.cube })); a.userData.keep = true; a.matrixAutoUpdate = false; this.obj.add(a); const b = new THREE.Mesh(m.geo, g.mats.depth(m.mat)); b.matrixAutoUpdate = false; this.cast.add(b); }
    g.scene.add(this.obj); g.shadowScene.add(this.cast); this.areas = d.areas || [-.6, .6].map(k => { const o = (this.thick / 2 + .25) * Math.sign(k); return g.areaAt(this.c.x + this.n.x * o, this.c.y + .5, this.c.z + this.n.z * o)?.id; }).filter(Boolean);
    this.th = 0; this.v = 0; this.target = null; this.slide = 0; this.rattle = 0; this.state = 'closed'; this.pivot = V(-this.w / 2, 0, 0); this.rot = new THREE.Quaternion(); this.pos = V();
    this.body = g.phys.world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased()); this.col = g.phys.own(g.phys.world.createCollider(RAPIER.ColliderDesc.cuboid(this.w / 2, this.h / 2, this.t / 2).setTranslation(0, this.h / 2, 0).setCollisionGroups(G_DOOR).setFriction(.6), this.body), { kind: 'door', ref: this, surface: this.stone ? 'stone' : this.metal ? 'metal' : 'wood' });
    this.apply(true); this.relight(1);
  }
  mid() { return V(0, this.h / 2, 0).applyQuaternion(this.rot).add(this.pos); }
  relight(t) { const p = this.g.probes, c = this.mid(), s = this.t / 2 + .35, a = p.cube(c.x + this.n.x * s, c.y, c.z + this.n.z * s, null), b = p.cube(c.x - this.n.x * s, c.y, c.z - this.n.z * s, null), sg = [this.n.x, -this.n.x, 0, 0, this.n.z, -this.n.z]; for (let f = 0; f < 6; f++) { const k = this.th || this.fall ? .5 : clamp(.5 + sg[f] * .5); for (const q of ['A', 'F']) this.cube[q][f].lerp(a[q][f].lerp(b[q][f], 1 - k), t); } }
  /** pose from the state */
  apply(now) {
    if (this.fall) { const a = this.fall.a * this.fall.s; this.rot.setFromAxisAngle(X, a).premultiply(this.base); this.pos.copy(this.c).addScaledVector(this.n, Math.sign(a) * this.t / 2 * (1 - Math.cos(a)) * 0); this.pos.y += Math.sin(Math.abs(a)) * this.t / 2; }
    else { this.rot.setFromAxisAngle(Y, this.th + this.rattle * .02 * Math.sin(this.g.time * 70)).premultiply(this.base); this.pos.copy(this.pivot).applyQuaternion(this.base).add(this.c).add(V(this.w / 2 + this.slide, 0, 0).applyQuaternion(this.rot)); }
    if (now) { this.body.setTranslation(this.pos, true); this.body.setRotation(this.rot, true); } else { this.body.setNextKinematicTranslation(this.pos); this.body.setNextKinematicRotation(this.rot); }
    this.obj.matrix.compose(this.pos, this.rot, this.scale); this.cast.matrix.copy(this.obj.matrix); this.obj.updateMatrixWorld(true); this.cast.updateMatrixWorld(true);
  }
  side(p) { return (p.x - this.c.x) * this.n.x + (p.z - this.c.z) * this.n.z >= 0 ? 1 : -1; }
  play(n, v = 1, r = 1) { this.g.audio?.play(n, this.c.clone().setY(this.c.y + 1), v, r); }
  use() {
    if (this.state === 'gone' || this.state === 'fallen' || this.state === 'falling') return;
    if (this.state === 'closed' && this.locked) { this.rattle = 1; this.play(['latch', 'chain_rattle'], .9, .8); this.play(['impact_wood'], .35); this.g.ui?.hint('Locked. Kick it (F)'); return; }
    const opening = this.state === 'closed' || this.state === 'closing'; this.state = opening ? 'opening' : 'closing'; this.col.setCollisionGroups(G_MOVING); if (opening) this.dir = this.side(this.g.player.pos);
    this.target = opening ? 1 : 0; this.speed = this.stone ? .42 : this.metal ? 1.9 : 1.15; if (this.stone) { this.play(['scrape_stone', 'door_secret_fall'], .9, .8); this.g.shake(.12); } else if (this.metal) this.play(['door_burst_metal', 'latch'], .5, .9); else if (opening) { this.play('latch', .6); this.play('door_open_creak', .8, rand(.9, 1.08)); } else this.play('door_open_creak', .5, 1.15);
  }
  kick(dir) {
    if (this.state === 'gone' || this.state === 'fallen' || this.state === 'falling') return false; const s = this.side(this.g.player.pos), away = this.n.clone().multiplyScalar(-s), c = this.mid(), g = this.g; this.play(['kick_thud', 'impact_wood'], 1); g.shake(.55);
    if (this.stone) { this.state = 'falling'; this.fall = { a: .02, v: .25, s: -s }; this.col.setCollisionGroups(G_MOVING); this.play(['scrape_stone'], 1, .8); g.fx?.puff(c, 18, .8, [.55, .52, .46]); g.fx?.puff(V(this.c.x, this.c.y + this.h, this.c.z), 10, .5, [.5, .47, .42]); return true; }
    if (this.metal) { this.fly(away, 5.2, true); this.play('door_burst_metal', 1); g.fx?.sparks(c, 14, away); g.fx?.puff(c, 8, .5); return true; }
    if (this.locked || /^face_/.test(this.kind) || this.state === 'open' || this.kicked) { this.fly(away, 4.6, false); this.play('door_burst_wood', 1); g.fx?.chips(c, 26, 'wood_door', away.clone().multiplyScalar(3)); g.fx?.puff(c, 16, .7); this.splinters(c, away); return true; }
    this.kicked = true; this.state = 'swinging'; this.dir = s; this.v = 13 * s; this.target = null; this.col.setCollisionGroups(G_MOVING); this.play('door_burst_wood', .7, 1.05); g.fx?.puff(c, 10, .5); g.fx?.chips(V(this.c.x, this.c.y + 1, this.c.z).addScaledVector(V(1, 0, 0).applyQuaternion(this.base), this.w / 2), 9, 'wood_door', away.clone().multiplyScalar(2)); return true;
  }
  /** torn off: becomes a loose slab that never blocks the player */
  fly(dir, speed, dent) {
    const g = this.g, up = V(0, this.h / 2, 0).applyQuaternion(this.rot), at = this.pos.clone().add(up), grp = new THREE.Group(), cast = new THREE.Group();
    this.obj.children.forEach((m, i) => {
      const geo = m.geometry.clone(), P = geo.attributes.position; if (P.normalized) return; const inv = this.rot.clone().invert(), ld = dir.clone().applyQuaternion(inv);
      for (let k = 0; k < P.count; k++) { let x = P.getX(k) * this.scale.x, y = P.getY(k) * this.scale.y, z = P.getZ(k); if (dent) { const r = Math.hypot(x - .03, y - .95); z += Math.sign(ld.z) * .2 * Math.exp(-r * r / .09) + Math.sin(x * 5 + y * 3) * .018; } P.setXYZ(k, x, y - this.h / 2, z); }
      P.needsUpdate = true; if (dent) geo.computeVertexNormals(); const a = new THREE.Mesh(geo, m.material); grp.add(a); const b = new THREE.Mesh(geo, this.cast.children[i].material); b.matrixAutoUpdate = false; cast.add(b); });
    cast.matrixAutoUpdate = false; const spin = V(0, 1, 0).cross(dir).multiplyScalar(rand(1.6, 3)); const d = g.props.addDebris(grp, at, this.rot, V(this.w / 2, this.h / 2, this.t / 2), { mass: 26, vel: dir.clone().multiplyScalar(speed).add(V(0, .9, 0)), ang: .4, family: dent ? 'metal' : 'wood', life: 1e9, cube: this.cube, cast }); d.body.setAngvel(spin, true); d.slab = this;
    g.scene.remove(this.obj); g.shadowScene.remove(this.cast); g.phys.removeBody(this.body); this.state = 'gone'; this.slab = d;
  }
  splinters(c, dir) {
    const g = this.g, mt = g.mats.get('wood_door', 'dyn', { own: true, twoSide: true, cube: this.cube });
    for (let i = 0; i < 11; i++) { const l = rand(.12, .5), w = rand(.015, .05), geo = new THREE.BufferGeometry(), a = rand(-.03, .03); geo.setAttribute('position', new THREE.Float32BufferAttribute([-w, -l / 2, w * .5, w, -l / 2, w * .4, a, l / 2, 0, 0, -l / 2, -w * .7], 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute([-.5, 0, .8, .5, 0, .8, 0, .3, 1, 0, 0, -1], 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, .06, 0, .03, l, .1, 0], 2)); geo.setIndex([0, 1, 2, 1, 3, 2, 3, 0, 2, 0, 3, 1]);
      const at = c.clone().add(V(rand(-.35, .35), rand(-.8, .8), 0).applyQuaternion(this.base)), grp = new THREE.Group(); grp.add(new THREE.Mesh(geo, mt)); g.props.addDebris(grp, at, new THREE.Quaternion().setFromEuler(new THREE.Euler(rand(6), rand(6), rand(6))), V(w, l / 2, w * .6), { mass: .15, vel: dir.clone().multiplyScalar(rand(1.5, 6)).add(V(rand(-1.5, 1.5), rand(.5, 3), rand(-1.5, 1.5))), ang: 14, family: 'wood', life: rand(25, 45) }); }
  }
  step(dt) {
    if (this.rattle > 0) { this.rattle = Math.max(0, this.rattle - dt * 3); this.apply(); }
    const s = this.state; if (s === 'closed' || s === 'gone' || s === 'fallen') return;
    if (s === 'open') { if (this.needCol && !this.near()) { this.needCol = false; this.col.setCollisionGroups(G_DOOR); } return; }
    if (s === 'falling') { const f = this.fall; f.v += (5.2 * Math.sin(f.a) + .5) * dt; f.a += f.v * dt; if (f.a >= Math.PI / 2) { f.a = Math.PI / 2; if (f.v > .8) { const p = this.c.clone().addScaledVector(this.n, f.s * this.h * .5 * 1); if (!f.hit) { f.hit = true; this.play('door_secret_fall', 1); this.g.shake(1); for (let i = 0; i < 5; i++) this.g.fx?.puff(this.c.clone().addScaledVector(this.n, f.s * this.h * (i + .5) / 5), 9, .8, [.5, .47, .42]); } f.v *= -.13; } else { this.state = 'fallen'; this.col.setCollisionGroups(G_FALLEN); } } this.apply(); this.relight(.1); return; }
    if (s === 'swinging') { this.v *= 1 - damp(1.1, dt); this.th += this.v * dt; const lim = OPEN + .06; if (Math.abs(this.th) > lim) { this.th = lim * Math.sign(this.th); if (Math.abs(this.v) > 1.2) { this.play(['door_close', 'impact_wood'], clamp(Math.abs(this.v) / 9, .25, 1), .85); this.g.shake(Math.abs(this.v) * .03); this.g.fx?.puff(this.mid(), 6, .4); } this.v *= -.32; } if (Math.abs(this.v) < .25) { this.state = 'open'; this.v = 0; this.needCol = true; } this.apply(); this.relight(.15); return; }
    if (this.metal) { const goal = this.target * this.w * .96 * -1; this.slide += clamp(goal - this.slide, -this.speed * dt, this.speed * dt); if (Math.abs(goal - this.slide) < .004) this.done(); }
    else { const goal = this.target * OPEN * .97 * this.dir, d = goal - this.th, ease = clamp(Math.abs(d) * 2.4, .14, 1); this.vv = (this.vv || 0) + (this.speed * ease * 1.6 - (this.vv || 0)) * damp(5, dt); this.th += clamp(d, -this.vv * dt, this.vv * dt); if (Math.abs(d) < .006) this.done(); }
    this.apply(); this.relight(.15);
  }
  near() { const p = this.g.player.pos, m = this.mid(), l = V(p.x - m.x, 0, p.z - m.z).applyQuaternion(this.rot.clone().invert()); return Math.abs(l.x) < this.w / 2 + .34 && Math.abs(l.z) < .4; }
  done() { this.vv = 0; if (this.target) { this.state = 'open'; this.needCol = true; } else if (!this.near()) { this.state = 'closed'; this.col.setCollisionGroups(G_DOOR); this.play(['door_close'], .6); } }
  /** used by lever 6: opens by itself */
  auto() { if (this.state !== 'closed') return; this.locked = false; this.use(); }
}

export class Doors {
  constructor(game, list) { this.g = game; this.list = []; for (const d of list || []) if (d.rect && !/^(none|arch)/.test(d.kind || 'none')) this.list.push(new Door(this, d)); this.byId = new Map(this.list.map(d => [d.id, d])); }
  step(dt) { for (const d of this.list) d.step(dt); }
  setVisible(isVis) { for (const d of this.list) { const v = !d.areas.length || d.areas.some(isVis); d.obj.visible = d.cast.visible = v; } }
  /** nearest door leaf in front of a point (closed ones only when solid) */
  near(p, dir, reach = 1.7) { let b = null, bd = reach; for (const d of this.list) { if (d.state === 'gone' || d.state === 'fallen' || d.state === 'falling') continue; const m = d.mid(), x = m.x - p.x, z = m.z - p.z, r = Math.hypot(x, z); if (Math.abs(m.y - p.y - 1) > 1.6 || r > bd || r > .5 && (x * dir.x + z * dir.z) / r < .5) continue; bd = r; b = d; } return b; }
}
