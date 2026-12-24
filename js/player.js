// First-person body: walk, run, jump, crouch and crawl by itself under low ceilings, climb, swim, push things.
import * as THREE from 'three';
import { RAPIER, G_PLAYER, Q_SOLID, Q_WORLD, LIGHT, PROP, groups } from './physics.js';
import { clamp, damp, lerp, smooth, RAD } from './util.js';

const R = .26, H = [1.75, 1.05, .8], EYE = [1.62, .9, .62], SPEED = [2.6, 1.5, 1.0], GRAV = 14, ID = { x: 0, y: 0, z: 0, w: 1 };
const Q_LIGHT = groups(4, LIGHT);
export class Player {
  constructor(game) {
    this.g = game; this.phys = game.phys; const w = this.phys.world;
    this.pos = new THREE.Vector3(0, 0, 0); this.prev = this.pos.clone(); this.vel = new THREE.Vector3(); this.yaw = 0; this.pitch = 0;       // yaw/pitch are three.js angles
    this.stance = 0; this.eye = EYE[0]; this.grounded = false; this.air = 0; this.jumpBuf = 0; this.crouchHeld = false; this.fly = false; this.mode = 'walk';
    this.walked = 0; this.bob = 0; this.bobA = 0; this.stepOff = 0; this.dip = 0; this.dipV = 0; this.tilt = 0; this.shake = 0; this.punch = 0; this.punchV = 0; this.safe = this.pos.clone(); this.safeT = 0; this.stuck = 0; this.mantle = null; this.fallV = 0; this.noClimb = 0; this.camOff = new THREE.Vector3(); this.blockT = 0;
    this.body = w.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(0, 1, 0));
    this.col = this.phys.own(w.createCollider(RAPIER.ColliderDesc.capsule(H[0] / 2 - R, R).setCollisionGroups(G_PLAYER).setFriction(0), this.body), { kind: 'player' });
    const c = this.cc = w.createCharacterController(.015); c.setSlideEnabled(true); c.enableAutostep(.36, .12, false); c.enableSnapToGround(.28); c.setMaxSlopeClimbAngle(52 * RAD); c.setMinSlopeSlideAngle(56 * RAD); c.setApplyImpulsesToDynamicBodies(false);
    
  }
  get height() { return H[this.stance]; }
  centre(y = this.pos.y) { return { x: this.pos.x, y: y + this.height / 2, z: this.pos.z }; }
  /** put the feet somewhere at once */
  place(x, y, z) {
    this.pos.set(x, y, z); this.vel.set(0, 0, 0); this.mantle = null; this.mode = 'walk'; this.stepOff = 0; this.fallV = 0; this.grounded = false; this.air = 0; let s = 0; while (s < 2 && !this.phys.free(x, y, z, H[s])) s++; this.setStance(s, true); this.eye = EYE[s];
    this.sync(); this.prev.copy(this.pos); this.safe.copy(this.pos);
  }
  sync() { this.body.setTranslation(this.centre(), true); this.phys.world.propagateModifiedBodyPositionsToColliders(); }
  setStance(s, force) { if (s === this.stance && !force) return; this.stance = s; this.col.setHalfHeight(Math.max(.01, H[s] / 2 - R)); this.body.setTranslation(this.centre(), true); this.phys.world.propagateModifiedBodyPositionsToColliders(); }
  forward(o = new THREE.Vector3()) { return o.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)); }
  look(o = new THREE.Vector3()) { const c = Math.cos(this.pitch); return o.set(-Math.sin(this.yaw) * c, Math.sin(this.pitch), -Math.cos(this.yaw) * c); }
  eyePos(o = new THREE.Vector3()) { return o.set(this.pos.x, this.pos.y + this.eye, this.pos.z); }

  /** lower the body only where it helps: standing blocked, lower free */
  autoStance(dx, dz, moving) {
    const p = this.pos, f = this.phys, fits = (x, z, s) => f.free(x, p.y + .03, z, H[s] - .05, .23), swim = this.mode === 'swim';
    let want = swim ? 0 : this.g.input.crouch ? 1 : 0;
    let here = 0; while (here < 2 && !fits(p.x, p.z, here)) here++;
    let need = Math.max(want, here);
    if (moving && this.grounded) for (const d of [.18, .42]) {
      const x = p.x + dx * d, z = p.z + dz * d;
      if (!fits(x, z, need)) for (let s = need + 1; s < 3; s++) if (fits(x, z, s)) { need = s; break; }
    }
    if (moving && this.blockT > .22 && need === 0) for (const w of [.7, -.7]) { const c = Math.cos(w), s = Math.sin(w), x = p.x + (dx * c - dz * s) * .4, z = p.z + (dx * s + dz * c) * .4; if (!fits(x, z, 0)) { if (fits(x, z, 1)) need = 1; else if (fits(x, z, 2)) need = 2; } }
    if (need > this.stance) { this.setStance(need); this.standT = 0; }
    else if (need < this.stance) { this.standT = (this.standT || 0) + 1 / 60; if (this.standT > .12) { let s = this.stance; while (s > need && f.free(p.x, p.y + .02, p.z, H[s - 1], .25)) s--; this.setStance(s); } }
    else this.standT = 0;
  }
  /** roll the round foot over an edge: the capsule is dropped onto the place where it wants to be */
  stepUp(want, m) {
    let wl = Math.hypot(want.x, want.z); if (wl < 1e-4 || (m.x * want.x + m.z * want.z) / wl > wl * .97) return; const p = this.pos, f = this.phys, UP = .37, h = this.height, dx = want.x / wl, dz = want.z / wl, y0 = p.y + UP; if (wl < .02) { wl = .02; want = { x: dx * wl, z: dz * wl }; }
    const e = f.ground(p.x + dx * .36, y0 + .02, p.z + dz * .36, UP + .1, Q_SOLID); if (!e || e.n.y < .6 || e.p.y - p.y < .02) return; const c = f.capsule(h - .04, R - .012); if (!f.free(p.x, y0, p.z, h - .08, R - .02)) return;
    const hit = f.world.castShape({ x: p.x + want.x, y: y0 + h / 2, z: p.z + want.z }, ID, { x: 0, y: -1, z: 0 }, c, .002, UP + .05, true, 0, Q_SOLID); if (!hit) return; const dy = y0 - hit.time_of_impact + .034 - p.y; if (hit.time_of_impact < .004 || dy > UP || dy < -.03) return; m.x = want.x; m.z = want.z; m.y = dy; this.grounded = true;
  }
  startMantle(to, dur = .5) { this.mantle = { from: this.pos.clone(), to, t: 0, dur }; this.vel.set(0, 0, 0); this.g.audio?.play(['cloth_move', 'grunt', 'climb'], null, .4); }
  tryMantle(dx, dz, maxH) {
    const p = this.pos, f = this.phys;
    for (const d of [.42, .62, .85]) {
      const x = p.x + dx * d, z = p.z + dz * d, h = f.ground(x, p.y + maxH + .25, z, maxH); if (!h || h.n.y < .65) continue; const y = h.p.y, up = y - p.y; if (up < .3 || up > maxH) continue;
      if (f.ray({ x: p.x, y: y + .35, z: p.z }, { x: dx, y: 0, z: dz }, d, Q_SOLID)) continue; if (f.ray({ x: p.x, y: p.y + .5, z: p.z }, { x: 0, y: 1, z: 0 }, up + .3, Q_SOLID)) continue;
      if (!f.free(x, y + .02, z, H[2], .24)) continue; this.startMantle(new THREE.Vector3(x, y + .02, z), .28 + up * .22); return true;
    }
    return false;
  }
  step(dt) {
    const g = this.g, I = g.input, p = this.pos, v = this.vel; this.prev.copy(p); this.prevEye = this.eye;
    if (this.noClimb > 0) this.noClimb -= dt;
    if (g.boatSeat) { this.eye += (.8 - this.eye) * damp(8, dt); this.updateCamera(dt, 0); return; }
    let fx = 0, fz = 0; const f = (I.f ? 1 : 0) - (I.b ? 1 : 0), s = (I.r ? 1 : 0) - (I.l ? 1 : 0), sin = Math.sin(this.yaw), cos = Math.cos(this.yaw); fx = -sin * f + cos * s; fz = -cos * f - sin * s; let l = Math.hypot(fx, fz); const moving = l > .01; if (moving) { fx /= l; fz /= l; }
    if (this.fly) {
      const d = this.look(), k = (I.run ? 9 : 3.4) * dt; p.addScaledVector(d, f * k); p.x += cos * s * k; p.z -= sin * s * k; p.y += ((I.jump ? 1 : 0) - (I.crouch ? 1 : 0)) * k; this.sync(); this.eye = EYE[0]; this.updateCamera(dt, 0); return;
    }
    if (this.mantle) {
      const m = this.mantle; m.t += dt / m.dur; const t = Math.min(1, m.t), a = smooth(0, .7, t), b = smooth(.35, 1, t); p.set(lerp(m.from.x, m.to.x, b), lerp(m.from.y, m.to.y, a), lerp(m.from.z, m.to.z, b)); this.eye += (EYE[1] - this.eye) * damp(6, dt);
      if (t >= 1) { this.mantle = null; this.mode = 'walk'; let q = 0; while (q < 2 && !this.phys.free(p.x, p.y, p.z, H[q])) q++; this.setStance(q, true); this.grounded = true; } this.sync(); this.updateCamera(dt, 0); return;
    }
    const wat = g.water?.at(p.x, p.z, p.y), depth = wat ? wat.y - p.y : 0; this.depth = depth;
    let climb = this.noClimb <= 0 && g.triggers?.climbAt(this);
    // stepping into the hole from the glade means falling in, like Alice. The root ladder only grabs you once you have been at the bottom
    if (this.grounded) { if (p.y > 5.5) this.fromTop = true; else if (p.y < 1) this.fromTop = false; } if (climb?.shaft && this.fromTop && this.mode !== 'climb') climb = null;
    if (I.jump && !this.jumpWas) this.jumpBuf = .14; this.jumpWas = I.jump; this.jumpBuf -= dt;
    // ---------------------------------------------------------------- what are we doing
    if (climb && (this.mode === 'climb' || (!this.grounded && v.y < .5) || (f > 0 && this.pitch > .2) || (f > 0 && climb.wall && this.blockT > .12))) { if (this.mode !== 'climb') { this.mode = 'climb'; if (p.y > climb.top - 1.2) this.climbDown = true; if (climb.shaft) g.ui?.hint(this.climbDown ? 'S climbs down, W climbs up, Space lets go' : 'W climbs up, S climbs down', 4); g.audio?.play(['rope_creak', 'roots_rustle', 'climb'], p, .5); } }
    else if (this.mode === 'climb') this.mode = 'walk';
    if (this.mode !== 'climb') { const was = this.mode; this.mode = depth > (this.mode === 'swim' ? 1.05 : 1.2) ? 'swim' : 'walk'; if (this.mode === 'swim' && was !== 'swim') g.water?.splash(p, v.y); if (was === 'swim' && this.mode === 'walk') g.audio?.play(['water_exit', 'splash_small'], p, .5); }
    this.autoStance(fx, fz, moving);
    const run = I.run && this.stance === 0; let sp = SPEED[this.stance] * (run && f >= 0 ? 4.6 / 2.6 : 1); if (depth > .25 && this.mode === 'walk') sp *= lerp(1, .5, clamp((depth - .25) / .8));
    let snap = true;
    if (this.mode === 'climb') {
      if (f <= 0 || this.pitch > .6) this.climbDown = false; const down = this.pitch < -.45 || this.climbDown, k = f * (down ? -1 : 1); let vy = k > 0 ? 1.7 : k < 0 ? -2.2 : 0; if (this.grounded && vy < 0 && this.phys.ground(p.x, p.y + .2, p.z, .34)) { this.mode = 'walk'; this.noClimb = .5; }
      v.x += ((s * cos) * .9 - v.x) * damp(10, dt); v.z += ((-s * sin) * .9 - v.z) * damp(10, dt); v.x += (climb.x - p.x) * dt * 6; v.z += (climb.z - p.z) * dt * 6; v.y += (vy - v.y) * damp(12, dt); snap = false; this.fallV = 0;
      this.climbD = (this.climbD || 0) + Math.abs(v.y) * dt; if (this.climbD > .55) { this.climbD = 0; g.audio?.play(['climb', 'roots_rustle', 'rope_creak'], p, .35); }
      if (p.y > climb.top - .8) this.fromTop = false; if (vy > 0 && p.y > climb.top - .25) { const d = this.forward(); if (this.tryMantle(d.x, d.z, 1.6) || this.tryMantle(-d.x, -d.z, 1.6) || this.tryMantle(-d.z, d.x, 1.6) || this.tryMantle(d.z, -d.x, 1.6)) { this.noClimb = 1.2; return; } }
      if (this.jumpBuf > 0) { this.jumpBuf = 0; this.mode = 'walk'; this.noClimb = .9; const d = this.forward(); v.set(d.x * 1.8, 1.5, d.z * 1.8); }
    } else if (this.mode === 'swim') {
      const c = g.water.flow(p.x, p.z, wat), k = I.run ? 2.9 : 2.1, tx = fx * k + c.x, tz = fz * k + c.z; v.x += (tx - v.x) * damp(2.6, dt); v.z += (tz - v.z) * damp(2.6, dt); const target = wat.y - 1.36 + Math.sin(g.time * 1.4) * .035; v.y += ((target - p.y) * 3.2 - v.y) * damp(4, dt); snap = false; this.fallV = 0;
      this.strokeT = (this.strokeT || 0) + dt * (moving ? 1 : .35); if (this.strokeT > 1.05) { this.strokeT = 0; g.audio?.play(['swim', 'swim_stroke', 'water_splash_small', 'splash_small'], p, moving ? .4 : .18); g.water.ripple(p.x, wat.y, p.z); }
      if (moving && this.blockT > .1 && this.tryMantle(fx, fz, 3.1)) return;
    } else {
      const acc = this.grounded ? (moving ? 11 : 13) : 2.2, k = damp(acc, dt); if (this.grounded || moving) { v.x += (fx * sp - v.x) * k; v.z += (fz * sp - v.z) * k; }
      if (this.grounded) { this.air = 0; v.y = -1.2; } else { this.air += dt; v.y = Math.max(v.y - GRAV * dt, -22); }
      if (this.jumpBuf > 0) {
        if (moving && this.blockT > .02 && this.tryMantle(fx, fz, 1.4)) { this.jumpBuf = 0; return; }
        if ((this.grounded || this.air < .12) && v.y <= .5) { this.jumpBuf = 0; this.air = 1; this.grounded = false; if (this.phys.free(p.x, p.y + .15, p.z, this.height)) { v.y = this.stance ? 3.4 : 4.5; g.audio?.step(this, 1.1); } }
      }
      if (v.y > 0) snap = false;
    }
    // ---------------------------------------------------------------- move
    if (snap && this.grounded) this.cc.enableSnapToGround(.28); else this.cc.disableSnapToGround();
    const want = { x: v.x * dt, y: v.y * dt, z: v.z * dt }; this.cc.computeColliderMovement(this.col, want, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, G_PLAYER); const m = this.cc.computedMovement(), was = this.grounded; this.grounded = this.cc.computedGrounded() && this.mode !== 'swim' && v.y <= .5;
    this.push(dt, v); if (was && v.y <= 0 && this.mode === 'walk') this.stepUp(want, m); const wl = Math.hypot(want.x, want.z), ml = (m.x * want.x + m.z * want.z) / (wl + 1e-9); this.blockT = moving && wl > .002 && ml < wl * .4 ? this.blockT + dt : 0;
    if (!was && !this.grounded && v.y > 0 && m.y < want.y * .3) v.y = 0;
    if (wl > 1e-5 && this.mode === 'walk') { const k = clamp(ml / wl, .15, 1); if (k < .98) { v.x = lerp(v.x, m.x / dt, .6); v.z = lerp(v.z, m.z / dt, .6); } }
    const dy = m.y; p.x += m.x; p.y += m.y; p.z += m.z;
    if (was && this.grounded && Math.abs(dy) > .035 && Math.abs(dy) > Math.hypot(m.x, m.z) * 1.05) { this.stepOff = clamp(this.stepOff - dy, -.5, .5); }
    if (!was && this.grounded) { const q = -this.fallV; if (q > 2.5) { this.dipV -= clamp(q * .22, 0, 2.2); g.audio?.step(this, clamp(q / 6, .6, 1.6)); if (q > 7) { this.shake = Math.min(1, q * .05); g.fx?.puff(p, 10, .6); g.audio?.play(['land_hard', 'body_fall', 'thud'], p, .7); } } this.fallV = 0; }
    if (!this.grounded) this.fallV = Math.min(this.fallV, v.y);
    this.body.setNextKinematicTranslation(this.centre());
    // ---------------------------------------------------------------- footsteps, safety net
    const hv = Math.hypot(m.x, m.z); if (this.grounded) { this.walked += hv; const st = this.stance === 2 ? .55 : this.stance === 1 ? .62 : run ? 1.12 : .74; if (this.walked > st) { this.walked = 0; g.audio?.step(this, this.stance ? .4 : run ? 1.1 : .75); if (depth > .05) { g.audio?.play(['wade', 'step_wet_1', 'splash_small'], p, .4); g.water.ripple(p.x, wat.y, p.z); } } this.bob += hv / st * Math.PI; }
    this.bobA += ((this.grounded && moving ? clamp(hv / dt / 2.6, .25, 1.35) : 0) - this.bobA) * damp(8, dt);
    this.eye += (EYE[this.stance] - this.eye) * damp(9, dt);
    if (this.grounded && this.mode === 'walk' && depth < .5) { this.safeT += dt; if (this.safeT > .5) { this.safeT = 0; this.safe.copy(p); } }
    if (p.y < (g.minY ?? -40) - 8) g.respawn(this.safe);
    if (this.mode === 'swim') { this.still = Math.hypot(p.x - (this.sx ?? 1e9), p.z - (this.sz ?? 0)) < .7 ? (this.still || 0) + dt : 0; if (!this.still) { this.sx = p.x; this.sz = p.z; } if (this.still > 7) { this.still = 0; g.respawn(this.safe, 'washed'); } } else this.still = 0;
    this.updateCamera(dt, moving ? s : 0);
  }
  /** shove what we touched: light things give way at once, heavy ones slowly */
  push(dt, v) {
    const n = this.cc.numComputedCollisions(), seen = new Set();
    for (let i = 0; i < n; i++) {
      const c = this.cc.computedCollision(i); if (!c?.collider) continue; const o = this.phys.ownerOf(c.collider), b = c.collider.parent(); if (!b || !b.isDynamic() || seen.has(b.handle)) continue; seen.add(b.handle);
      const nx = -c.normal1.x, nz = -c.normal1.z, l = Math.hypot(nx, nz); if (l < .3) continue; const dx = nx / l, dz = nz / l, ms = b.mass(), bv = b.linvel(), rel = (v.x - bv.x) * dx + (v.z - bv.z) * dz; if (rel <= .05) continue;
      const k = Math.min(ms, 9 + ms * .12) * rel * .55 * (ms > 120 ? .1 : 1); b.applyImpulseAtPoint({ x: dx * k, y: 0, z: dz * k }, { x: c.witness1.x, y: lerp(c.witness1.y, b.worldCom().y, .6), z: c.witness1.z }, true); o?.ref?.touched?.();
    }
    const c = this.centre(); this.phys.world.intersectionsWithShape(c, ID, this.phys.capsule(this.height, R + .03), col => {
      const b = col.parent(); if (!b?.isDynamic()) return true; const q = b.translation(); let dx = q.x - c.x, dz = q.z - c.z; const l = Math.hypot(dx, dz) + 1e-4, s = Math.hypot(v.x, v.z); dx /= l; dz /= l; const bv = b.linvel(), t = .5 + s * .8;
      if (bv.x * dx + bv.z * dz < t) b.setLinvel({ x: lerp(bv.x, dx * t + v.x * .5, .5), y: Math.min(bv.y + .15, 1), z: lerp(bv.z, dz * t + v.z * .5, .5) }, true); return true;
    }, 0, Q_LIGHT);
  }
  updateCamera(dt, strafe) {
    this.stepOff *= 1 - damp(11, dt); this.dipV += (-this.dip * 130 - this.dipV * 15) * dt; this.dip += this.dipV * dt; this.punchV += (-this.punch * 180 - this.punchV * 17) * dt; this.punch += this.punchV * dt; this.shake *= 1 - damp(7, dt); this.tilt += (-strafe * .012 - this.tilt) * damp(6, dt);
  }
  /** fill a camera for a moment between two physics steps */
  applyCamera(cam, a, time) {
    const b = this.bob, k = this.bobA * (this.g.settings?.bob ?? 1), sh = this.shake, e = lerp(this.prevEye ?? this.eye, this.eye, a), c = Math.cos(this.yaw), s = Math.sin(this.yaw), side = Math.sin(b) * .022 * k;
    cam.position.set(lerp(this.prev.x, this.pos.x, a) + c * side, lerp(this.prev.y, this.pos.y, a) + e + this.stepOff + this.dip * .14 - Math.abs(Math.cos(b)) * .038 * k + .02 * k, lerp(this.prev.z, this.pos.z, a) - s * side).add(this.camOff);
    const w = this.g.post?.warp || 0;
    cam.rotation.set(this.pitch + this.punch * .06 + sh * .03 * Math.sin(time * 61) + w * .03 * Math.sin(time * 1.3), this.yaw + sh * .025 * Math.sin(time * 53 + 1) + w * .04 * Math.sin(time * .9), this.tilt + (this.roll || 0) + Math.sin(b) * .0035 * k + sh * .02 * Math.sin(time * 47) + w * .07 * Math.sin(time * .7), 'YXZ');
  }
}
