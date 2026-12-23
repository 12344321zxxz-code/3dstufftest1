// What you see of yourself: a gloved hand with an iron lantern, and the boot when you kick.
import * as THREE from 'three';
import { newCube, U } from './materials.js';
import { clamp, damp, smooth, flicker, lerp } from './util.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
/** tube along a smooth curve with a radius per point and optional flattening. Returns geometry with uv in metres*rep */
function limb(pts, radii, seg = 10, n = 14, flat = 1, rep = 3, cap = true) {
  const c = new THREE.CatmullRomCurve3(pts), P = [], N = [], T = [], I = [], fr = c.computeFrenetFrames(n, false); let len = 0, prev = c.getPoint(0);
  for (let i = 0; i <= n; i++) { const t = i / n, p = c.getPoint(t), k = t * (radii.length - 1), a = Math.min(radii.length - 2, k | 0), f = k - a, s = f * f * (3 - 2 * f), r = radii[a] + (radii[a + 1] - radii[a]) * s; len += p.distanceTo(prev); prev = p; for (let j = 0; j <= seg; j++) { const w = j / seg * Math.PI * 2, d = fr.normals[i].clone().multiplyScalar(Math.cos(w)).addScaledVector(fr.binormals[i], Math.sin(w) * flat); P.push(p.x + d.x * r, p.y + d.y * r, p.z + d.z * r); d.normalize(); N.push(d.x, d.y, d.z); T.push(j / seg * rep * r * 6.28, len * rep); } }
  for (let i = 0; i < n; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; I.push(a, a + 1, b + 1, a, b + 1, b); }
  if (cap) for (const e of [0, n]) { const p = c.getPoint(e / n), o = P.length / 3, d = fr.tangents[e].clone().multiplyScalar(e ? 1 : -1); P.push(p.x, p.y, p.z); N.push(d.x, d.y, d.z); T.push(0, 0); for (let j = 0; j < seg; j++) { const a = e * (seg + 1) + j; e ? I.push(o, a, a + 1) : I.push(o, a + 1, a); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); fixWinding(g); return g;
}
function fixWinding(g) { const P = g.attributes.position, N = g.attributes.normal, I = g.index.array, a = V(), b = V(), c = V(), n = V(); let s = 0; for (let i = 0; i < I.length; i += 3) { a.fromBufferAttribute(P, I[i]); b.fromBufferAttribute(P, I[i + 1]).sub(a); c.fromBufferAttribute(P, I[i + 2]).sub(a); n.fromBufferAttribute(N, I[i]); if (b.cross(c).dot(n) < 0) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; } } }
function turned(profile, seg = 12, rep = 3) { const g = new THREE.LatheGeometry(profile.map(p => new THREE.Vector2(p[0], p[1])), seg); const u = g.attributes.uv; let l = 0; for (let i = 0; i < u.count; i++) { const q = i % profile.length, r = Math.max(...profile.map(p => p[0])); if (q) l = 0; u.setXY(i, u.getX(i) * r * 6.28 * rep, profile[q][1] * rep); } return g; }
function hex(profile, seg) { const g = turned(profile, seg).toNonIndexed(); g.computeVertexNormals(); return g; }
const move = (g, x, y, z) => { g.translate(x, y, z); return g; }, turn = (g, x, y, z) => { g.rotateX(x); g.rotateY(y); g.rotateZ(z); return g; };

export class ViewModel {
  constructor(game) {
    this.g = game; this.cube = newCube(); this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(52, 1, .02, 6); this.root = new THREE.Group(); this.scene.add(this.root); this.lan = new THREE.Group(); this.arm = new THREE.Group(); this.leg = new THREE.Group(); this.root.add(this.arm, this.leg);
    const M = n => game.mats.get(n, 'dyn', { own: true, cube: this.cube, noShadow: true, twoSide: /glass/.test(n) }), add = (p, g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; p.add(o); return o; };
    const iron = M('iron_cast'), rust = M('iron_rust'), glove = M('leather_old'), cuff = M('leather'), sleeve = M('cloth_green'), cloth = M('cloth_tweed'), glass = M('glass_amber'), wax = M('wax_white'); this.mats = [iron, rust, glove, cuff, sleeve, cloth, glass, wax]; for (const m of this.mats) m.uniforms.uAmbMin = { value: .02 };
    // ---- lantern: hangs below its ring. Origin = ring top, height about 0.27
    const L = this.lan, bodyY = -.245; add(L, turn(new THREE.TorusGeometry(.03, .0042, 6, 18), 0, 0, 0).translate(0, -.03, 0), iron);
    add(L, hex([[0, 0], [.058, 0], [.064, .008], [.06, .022], [.05, .028], [0, .028]].map(p => [p[0], p[1] + bodyY]), 8), iron); add(L, hex([[.052, .128], [.066, .13], [.06, .146], [.036, .166], [.024, .176], [.026, .186], [.012, .194], [.006, .206], [0, .206]].map(p => [p[0], p[1] + bodyY]), 8), iron);
    for (let i = 0; i < 8; i++) { const a = (i + .5) / 8 * 6.283, x = Math.sin(a) * .053, z = Math.cos(a) * .053; if (i % 2 === 0) add(L, limb([V(x, bodyY + .02, z), V(x * 1.05, bodyY + .075, z * 1.05), V(x, bodyY + .135, z)], [.0034, .0028, .0034], 5, 4), rust); }
    for (const y of [.052, .1]) { const t = new THREE.TorusGeometry(.0545, .0018, 4, 16); t.rotateX(Math.PI / 2); t.translate(0, bodyY + y, 0); add(L, t, rust); }
    this.glass = add(L, turned([[.047, .028], [.05, .06], [.05, .1], [.046, .13]].map(p => [p[0], p[1] + bodyY]), 12), glass); add(L, turned([[0, .026], [.019, .026], [.018, .066], [.012, .07], [0, .067]].map(p => [p[0], p[1] + bodyY]), 10), wax); this.flamePos = V(0, bodyY + .094, 0);
    // chain links from the ring down to the cap
    for (let i = 0; i < 1; i++) { const t = new THREE.TorusGeometry(.011, .0026, 5, 10); t.rotateY(Math.PI / 2 * (i % 2)); t.translate(0, -.055 - i * .017, 0); add(L, t, iron); }
    // flame: two crossed soft sprites
    const fl = game.mats.mapOf('flame_1'); this.flames = [1, 2, 3, 4].map(i => game.mats.mapOf('flame_' + i)); this.flameMat = new THREE.MeshBasicMaterial({ map: fl, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, color: new THREE.Color(5, 3.2, 1.7) }); const fg = new THREE.PlaneGeometry(.036, .062); this.flame = new THREE.Mesh(fg, this.flameMat); this.flame.position.copy(this.flamePos); L.add(this.flame);
    this.glowMat = new THREE.MeshBasicMaterial({ map: game.mats.mapOf('glow_soft'), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, toneMapped: false, color: new THREE.Color(.8, .38, .12) }); this.glow = new THREE.Mesh(new THREE.PlaneGeometry(.42, .42), this.glowMat); this.glow.position.copy(this.flamePos); L.add(this.glow);
    // ---- arm: reaches in from the lower left, fist round the ring
    const A = this.arm; const f = V(0, 0, 0);                    // the fist sits on the origin, thumb towards +x
    add(A, limb([V(-.17, -.30, .34), V(-.12, -.2, .25), V(-.07, -.1, .145), V(-.045, -.055, .09)], [.075, .068, .058, .05], 14, 12, .92, 5, false), cloth); add(A, limb([V(-.062, -.086, .124), V(-.046, -.056, .09), V(-.034, -.034, .064)], [.056, .057, .05], 14, 6, .92, 5), sleeve); add(A, limb([V(-.044, -.054, .088), V(-.03, -.03, .058), V(-.016, -.014, .034)], [.047, .044, .036], 12, 6, .85, 6), cuff);
    add(A, limb([V(-.022, -.022, .044), V(-.006, -.002, .018), V(.004, .006, -.006), V(.006, .002, -.026)], [.034, .038, .037, .026], 12, 10, .8, 7), glove);                                     // palm and back of the hand
    for (let i = 0; i < 4; i++) { const z = -.03 + i * .0205, s = [.92, 1.02, 1, .86][i], y = [.0, .006, .006, 0][i]; add(A, limb([V(.012, .026 + y, z), V(.036, .024 + y, z - .001), V(.047, .002, z - .001), V(.036, -.021, z), V(.014, -.024, z + .001), V(.002, -.012, z + .001)].map(p => p.multiplyScalar(s)), [.0125, .0135, .0128, .0122, .0112, .0085], 8, 14, 1, 7), glove); }
    add(A, limb([V(.0, .004, .04), V(.022, .022, .05), V(.044, .018, .036), V(.053, .004, .012)], [.0165, .0155, .0135, .0095], 8, 10, 1, 7), glove);                                              // thumb over the fingers
    for (let i = 0; i < 4; i++) add(A, new THREE.SphereGeometry(.0115, 8, 6).scale(1, .55, 1).translate(.018, .037, -.03 + i * .0205), cuff);                                                         // knuckle pads
    L.position.set(.02, -.004, .002); A.add(L);
    // ---- leg for the kick
    const G = this.leg, boot = cuff; add(G, limb([V(.05, -.46, .60), V(.03, -.25, .36), V(.01, -.09, .16), V(0, -.045, .08)], [.098, .094, .084, .072], 14, 12, 1, 4, false), cloth); add(G, limb([V(.012, -.10, .17), V(.004, -.055, .07), V(0, -.05, -.02)], [.09, .08, .066], 14, 8, .95, 4), glove); for (const [z, y, w] of [[.135, -.085, .091], [.075, -.055, .083]]) { const q = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * 6.283; q.push(V(Math.sin(a) * w, y + Math.cos(a) * w * .86, z - Math.cos(a) * w * .5)); } add(G, limb(q, [.0105, .0105], 6, 26, .55, 6, false), boot); add(G, new THREE.BoxGeometry(.034, .03, .012).rotateX(-.6).translate(.02, y + w * .9, z - w * .42), rust); }
    add(G, limb([V(0, -.06, .02), V(0, -.02, -.045), V(0, .07, -.075), V(0, .165, -.07), V(0, .2, -.058)], [.066, .064, .056, .05, .026], 12, 12, .82, 5), glove); add(G, limb([V(0, -.115, -.03), V(0, -.05, -.095), V(0, .06, -.118), V(0, .17, -.112), V(0, .222, -.075)], [.042, .05, .046, .05, .03], 10, 12, .5, 5), boot);
    this.sw = V(0, 0, 0); this.sv = V(0, 0, 0); this.kickT = 9; this.lower = 0; this.prevYaw = 0; this.prevPitch = 0; this.lagX = 0; this.lagY = 0; this.world = V();
  }
  kick() { this.kickT = 0; }
  frame(dt, cam, pl, time, on, aspect) {
    const d = Math.min(dt, .05), c = this.cam; c.aspect = aspect; c.updateProjectionMatrix(); c.position.copy(cam.position); c.quaternion.copy(cam.quaternion); c.updateMatrixWorld(); this.root.position.copy(cam.position); this.root.quaternion.copy(cam.quaternion);
    let dy = pl.yaw - this.prevYaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); const dp = pl.pitch - this.prevPitch; this.prevYaw = pl.yaw; this.prevPitch = pl.pitch; if (Math.abs(dy) > 1) dy = 0; this.lagX += (clamp(dy * 1.6, -.12, .12) - this.lagX) * damp(9, d); this.lagY += (clamp(-dp * 1.2, -.08, .08) - this.lagY) * damp(9, d);
    this.lower += (((on ? 0 : 1) + (pl.mode === 'climb' || pl.mantle ? .8 : 0) + (this.g.props?.held ? .55 : 0)) - this.lower) * damp(7, d); const b = pl.bob, k = pl.bobA, run = clamp(k - 1, 0, 1), sc = Math.min(1, aspect / 1.5);
    this.arm.position.set(-.30 * sc - .02 + Math.sin(b) * .014 * k + this.lagX * .45, -.035 - Math.abs(Math.cos(b)) * .017 * k + .008 * Math.sin(time * 1.3) - this.lower * .5 + pl.dip * .1 + this.lagY * .4 - run * .03, -.62 + run * .03); this.arm.rotation.set(-.06 + this.lagY * .6 + .015 * Math.sin(time * 1.1), .12 + this.lagX * .8, .04 + Math.sin(b) * .02 * k); this.arm.visible = this.lower < .98;
    // the lantern is a damped pendulum driven by walking and turning
    const ax = Math.sin(b * 1) * k * 3.2 - this.lagX * 60, az = Math.cos(b * 2) * k * 1.8 + this.lagY * 40 + (pl.mode === 'swim' ? Math.sin(time * 2) : 0); this.sv.x += (ax - this.sw.x * 46 - this.sv.x * 2.4) * d; this.sv.z += (az - this.sw.z * 46 - this.sv.z * 2.4) * d; this.sw.x = clamp(this.sw.x + this.sv.x * d, -.5, .5); this.sw.z = clamp(this.sw.z + this.sv.z * d, -.4, .4); this.lan.rotation.set(-pl.pitch * .92 + this.sw.z - this.arm.rotation.x, .5 + this.sw.x * .5, this.sw.x - this.arm.rotation.z, 'XYZ');
    const f = flicker(time, 0, 0, 0); this.flameMat.map = this.flames[(time * 11 | 0) & 3]; this.flame.scale.set(1, .9 + (f - .9) * 2.2, 1); this.flame.visible = this.glow.visible = on; this.root.updateMatrixWorld(true); for (const o of [this.flame, this.glow]) { o.quaternion.copy(o.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(cam.quaternion)); o.updateMatrixWorld(true); } this.glow.scale.setScalar(.85 + (f - .9) * 1.4);
    this.lan.localToWorld(this.world.copy(this.flamePos));
    // boot: wind up, stamp, back
    this.kickT += d; const t = this.kickT / .52, G = this.leg; G.visible = t < 1; if (G.visible) { const q = t < .3 ? smooth(0, .3, t) : t < .42 ? 1 : 1 - smooth(.42, 1, t), th = t < .16 ? 0 : t < .3 ? smooth(.16, .3, t) : t < .45 ? 1 : 1 - smooth(.45, .9, t); G.position.set(.11, -.66 + q * .5 + th * .03, -.42 - th * .52); G.rotation.set(-.55 + q * .5 - pl.pitch * .3, .08, -.05); }
    const p = pl.pos; this.g.probes.cube(p.x, p.y + 1.2, p.z, this.g.area?.id, this.cube, damp(5, d));
  }
  render(r, rt) { if (!this.arm.visible && !this.leg.visible) return; const lp = U.uLan.value.clone(), lr = U.uLanR.value, lc = U.uLanCol.value.clone(); U.uLan.value.copy(this.world).lerp(this.cam.position, .42); U.uLan.value.y += .05; U.uLanCol.value.multiplyScalar(.34); r.setRenderTarget(rt); r.clearDepth(); r.render(this.scene, this.cam); U.uLan.value.copy(lp); U.uLanCol.value.copy(lc); U.uLanR.value = lr; }
}
