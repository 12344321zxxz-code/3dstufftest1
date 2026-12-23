// Thin layer over Rapier: collision groups, static world, queries, impact events.
import * as THREE from 'three';
import RAPIER_ from 'rapier';
import { warn } from './util.js';
export const RAPIER = RAPIER_;
export const STATIC = 1, PROP = 2, PLAYER = 4, DOOR = 8, DEBRIS = 16, HANG = 32, LIGHT = 64, FALLEN = 128;
export const groups = (member, filter) => (member << 16) | filter;
export const G_STATIC = groups(STATIC, 0xffff), G_PROP = groups(PROP, STATIC | PROP | PLAYER | DOOR | HANG | LIGHT | FALLEN), G_LIGHT = groups(LIGHT, STATIC | PROP | LIGHT | DOOR | HANG | FALLEN),
  G_PLAYER = groups(PLAYER, STATIC | PROP | DOOR | HANG | FALLEN), G_DOOR = groups(DOOR, PROP | PLAYER | LIGHT | DEBRIS), G_DEBRIS = groups(DEBRIS, STATIC | DOOR), G_HANG = groups(HANG, PROP | LIGHT), G_FALLEN = groups(FALLEN, PROP | LIGHT | PLAYER | STATIC),
  Q_SOLID = groups(PLAYER, STATIC | DOOR | FALLEN), Q_WORLD = groups(PLAYER, STATIC), Q_ALL = groups(0xffff, STATIC | PROP | DOOR | HANG | LIGHT | FALLEN);
const ID = { x: 0, y: 0, z: 0, w: 1 }, DOWN = { x: 0, y: -1, z: 0 };

export class Physics {
  static async create() { await RAPIER.init(); return new Physics(); }
  constructor() {
    this.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 }); this.world.timestep = 1 / 60; this.events = new RAPIER.EventQueue(true); this.owner = new Map(); this.fixed = this.world.createRigidBody(RAPIER.RigidBodyDesc.fixed()); this.onImpact = null; this.caps = new Map();
  }
  own(col, o) { this.owner.set(col.handle, o); return col; }
  ownerOf(col) { return col && this.owner.get(col.handle); }
  addZone(j, buf) {
    const c = j.col, S = { kind: 'static', surface: null };
    if (c && c.ni) try {
      const d = RAPIER.ColliderDesc.trimesh(new Float32Array(buf, c.v, c.nv * 3), new Uint32Array(buf, c.i, c.ni), RAPIER.TriMeshFlags.FIX_INTERNAL_EDGES).setCollisionGroups(G_STATIC).setFriction(.8);
      this.own(this.world.createCollider(d, this.fixed), S);
    } catch (e) { warn(`collision of ${j.zone}: ${e.message || e}`); }
    for (const b of j.boxes || []) this.box(b.c, b.h, b.q, { kind: 'static', surface: b.surface || 'stone' });
    for (const b of j.cyls || []) this.own(this.world.createCollider(RAPIER.ColliderDesc.cylinder(b.hh, b.r).setTranslation(...b.c).setRotation(quat(b.q)).setCollisionGroups(G_STATIC).setFriction(.8), this.fixed), { kind: 'static', surface: b.surface || 'wood' });
  }
  box(c, h, q, owner, g = G_STATIC) { return this.own(this.world.createCollider(RAPIER.ColliderDesc.cuboid(...h.map(x => Math.max(x, .004))).setTranslation(...c).setRotation(quat(q)).setCollisionGroups(g).setFriction(.8), this.fixed), owner); }
  /** contract collider record -> ColliderDesc */
  shape(col, s = 1, bb) {
    let d = null; const o = col?.c || [0, 0, 0], C = RAPIER.ColliderDesc, m = x => Math.max(.006, x * s);
    try {
      if (!col) { const c = bb.getCenter(new THREE.Vector3()), h = bb.getSize(new THREE.Vector3()).multiplyScalar(.5); return C.cuboid(m(h.x), m(h.y), m(h.z)).setTranslation(c.x * s, c.y * s, c.z * s); }
      const t = col.t;
      if (t === 'box') d = C.cuboid(m(col.h[0]), m(col.h[1]), m(col.h[2]));
      else if (t === 'cyl') { const hh = m(col.hh ?? col.h?.[1] ?? col.h ?? .1), r = m(col.r ?? .1), b = Math.min(hh, r) * .12; d = C.roundCylinder(hh - b, r - b, b); }
      else if (t === 'sphere' || t === 'ball') d = C.ball(m(col.r));
      else if (t === 'hull' && col.pts) d = C.convexHull(new Float32Array(col.pts.flat().map(x => x * s)));
    } catch (e) { warn('collider: ' + e); }
    return (d || C.cuboid(m(.1), m(.1), m(.1))).setTranslation(o[0] * s, o[1] * s, o[2] * s);
  }
  capsule(h, r) { const k = h + '|' + r; let c = this.caps.get(k); if (!c) this.caps.set(k, c = new RAPIER.Capsule(Math.max(.01, h / 2 - r), r)); return c; }
  /** would a capsule of this height fit with its feet here? */
  free(x, y, z, h, r = .24, q = Q_SOLID, skip = null) { return !this.world.intersectionWithShape({ x, y: y + h / 2 + .02, z }, ID, this.capsule(h, r), 0, q, skip || undefined); }
  ray(o, d, max, q = Q_WORLD, skipBody) {
    const h = this.world.castRayAndGetNormal(new RAPIER.Ray(o, d), max, true, 0, q, undefined, skipBody || undefined); if (!h) return null;
    const t = h.timeOfImpact; return { t, p: new THREE.Vector3(o.x + d.x * t, o.y + d.y * t, o.z + d.z * t), n: h.normal, collider: h.collider, owner: this.ownerOf(h.collider) };
  }
  ground(x, y, z, max = 6, q = Q_WORLD) { return this.ray({ x, y, z }, DOWN, max, q); }
  /** quick yes/no line of sight against the static world */
  blocked(a, b, slack = .12) { const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l = Math.hypot(dx, dy, dz); if (l < slack * 2) return false; return !!this.world.castRay(new RAPIER.Ray(a, { x: dx / l, y: dy / l, z: dz / l }), l - slack, true, 0, Q_SOLID); }
  step() {
    this.world.step(this.events);
    this.events.drainContactForceEvents(e => { const a = this.owner.get(e.collider1()), b = this.owner.get(e.collider2()), f = e.maxForceMagnitude(); if (this.onImpact) { if (a?.kind === 'prop' || a?.kind === 'debris') this.onImpact(a, b, f); if (b?.kind === 'prop' || b?.kind === 'debris') this.onImpact(b, a, f); } });
  }
  removeBody(b) { if (!b) return; for (let i = 0; i < b.numColliders(); i++) this.owner.delete(b.collider(i).handle); this.world.removeRigidBody(b); }
}
export const quat = q => q ? (Array.isArray(q) ? { x: q[0], y: q[1], z: q[2], w: q[3] } : q) : ID;
