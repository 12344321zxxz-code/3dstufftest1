// The lantern's cube shadow: six small depth pictures, only of what is near.
import * as THREE from 'three';
import { U } from './materials.js';
const DIR = [[1, 0, 0, 0, -1, 0], [-1, 0, 0, 0, -1, 0], [0, 1, 0, 0, 0, 1], [0, -1, 0, 0, 0, -1], [0, 0, 1, 0, -1, 0], [0, 0, -1, 0, -1, 0]];
export class LanternShadow {
  constructor(game, size = 512) {
    this.g = game; this.rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, depthBuffer: true }); U.uLanSh.value = this.rt.texture;
    this.cams = DIR.map(d => { const c = new THREE.PerspectiveCamera(90, 1, .03, 9); c.userData.d = d; return c; }); this.last = new THREE.Vector3(1e9, 0, 0); this.fr = new THREE.Frustum(); this.m = new THREE.Matrix4(); this.sph = new THREE.Sphere(new THREE.Vector3(), 7.5); this.old = new THREE.Color();
  }
  /** list = [{sh: shadow mesh, box, vis}] of the zones */
  render(list, pos, moving) {
    if (!moving && this.last.distanceToSquared(pos) < 9e-6) return; this.last.copy(pos); const r = this.g.renderer, sc = this.g.shadowScene; this.sph.center.copy(pos); this.sph.radius = U.uLanR.value; const near = []; for (const z of list) if (z.sh) { z.sh.visible = false; if (z.vis && z.box.intersectsSphere(this.sph)) near.push(z); }
    r.getClearColor(this.old); const oa = r.getClearAlpha(); r.setClearColor(0xffffff, 1);
    this.cams.forEach((c, i) => { const d = c.userData.d; c.position.copy(pos); c.up.set(d[3], d[4], d[5]); c.lookAt(pos.x + d[0], pos.y + d[1], pos.z + d[2]); c.updateMatrixWorld(); this.fr.setFromProjectionMatrix(this.m.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); for (const z of near) z.sh.visible = this.fr.intersectsBox(z.box); r.setRenderTarget(this.rt, i); r.clear(); r.render(sc, c); });
    r.setClearColor(this.old, oa); r.setRenderTarget(null);
  }
}
