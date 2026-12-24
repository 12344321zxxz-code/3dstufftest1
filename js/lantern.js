// The lantern's cube shadow: six small depth pictures, only of what is near.
import * as THREE from 'three';
import { U } from './materials.js';
const DIR = [[1, 0, 0, 0, -1, 0], [-1, 0, 0, 0, -1, 0], [0, 1, 0, 0, 0, 1], [0, -1, 0, 0, 0, -1], [0, 0, 1, 0, -1, 0], [0, 0, -1, 0, -1, 0]], CELL = 4;
export class LanternShadow {
  constructor(game, size = 512) {
    this.g = game; this.rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true }); U.uLanSh.value = this.rt.texture; this.list = []; this.todo = []; this.faces = 0;
    this.cams = DIR.map(d => { const c = new THREE.PerspectiveCamera(90, 1, .03, 9); c.userData.d = d; return c; }); this.last = new THREE.Vector3(1e9, 0, 0); this.fr = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.sph = new THREE.Sphere(new THREE.Vector3(), 7.5); this.old = new THREE.Color();
  }
  /** cutouts keep their own mesh, solid things are re-cut into blocks of 4 m per area: few draw calls, good culling */
  add(e, mode) {
    if (mode === 'cutout') { const s = new THREE.Mesh(e.m.geometry, this.g.mats.depth(e.mat)); s.matrixWorld.copy(e.m.matrix); this.put(s, e.box, e.area); } else this.todo.push(e);
  }
  put(s, box, area) { s.matrixAutoUpdate = false; s.matrixWorldAutoUpdate = false; s.matrix.copy(s.matrixWorld); s.frustumCulled = false; s.visible = false; this.g.shadowScene.add(s); this.list.push({ s, box, area }); }
  build() {
    const by = new Map(); for (const e of this.todo) (by.get(e.area) || by.set(e.area, []).get(e.area)).push(e); this.todo = []; const mat = this.g.mats.depth('stone_wall');
    for (const [area, es] of by) {
      const cells = new Map(); for (const { rec, m } of es) { const P = m.geometry.attributes.position.array, I = m.geometry.index.array, lo = rec.bmin, k = [0, 1, 2].map(i => (rec.bmax[i] - lo[i]) / 65535), map = new Map();
        for (let i = 0; i < I.length; i += 3) { const a = I[i] * 4, b = I[i + 1] * 4, c = I[i + 2] * 4, x = lo[0] + (P[a] + P[b] + P[c]) / 3 * k[0], z = lo[2] + (P[a + 2] + P[b + 2] + P[c + 2]) / 3 * k[2], q = Math.floor(x / CELL) * 4096 + Math.floor(z / CELL); let o = cells.get(q); if (!o) cells.set(q, o = { p: [], i: [] }); let mp = map.get(q); if (!mp) map.set(q, mp = new Map());
          for (const v of [a, b, c]) { let n = mp.get(v); if (n === undefined) { n = o.p.length / 3; mp.set(v, n); o.p.push(lo[0] + P[v] * k[0], lo[1] + P[v + 1] * k[1], lo[2] + P[v + 2] * k[2]); } o.i.push(n); } } }
      for (const o of cells.values()) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(o.p), 3)); g.setIndex(o.p.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(o.i), 1) : new THREE.BufferAttribute(new Uint16Array(o.i), 1)); g.computeBoundingBox(); this.put(new THREE.Mesh(g, mat), g.boundingBox, area); }
    }
  }
  render(pos, moving) {
    this.faces = 0; if (!moving && this.last.distanceToSquared(pos) < 9e-6) return; this.last.copy(pos); const G = this.g, r = G.renderer, sc = G.shadowScene; this.sph.center.copy(pos); this.sph.radius = U.uLanR.value; const near = [], defs = []; for (const z of this.list) { z.s.visible = false; if (G.isVisible(z.area) && z.box.intersectsSphere(this.sph)) near.push(z); }
    for (const d of G.props.defs.values()) if (d.cast) { const on = d.cast[0]?.count > 0; if (on) defs.push(d); for (const c of d.cast) c.visible = false; }
    r.getClearColor(this.old); const oa = r.getClearAlpha(); r.setClearColor(0xffffff, 1);
    this.cams.forEach((c, i) => { const d = c.userData.d; c.position.copy(pos); c.up.set(d[3], d[4], d[5]); c.lookAt(pos.x + d[0], pos.y + d[1], pos.z + d[2]); c.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); for (const z of near) z.s.visible = this.fr.intersectsBox(z.box); for (const q of defs) { const v = this.fr.intersectsBox(q.near); for (const m of q.cast) m.visible = v; } r.setRenderTarget(this.rt, i); r.clear(); r.render(sc, c); this.faces++; });
    r.setClearColor(this.old, oa); r.setRenderTarget(null);
  }
}
