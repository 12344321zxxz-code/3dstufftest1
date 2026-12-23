// Baked light probes -> ambient cubes for everything that moves.
import * as THREE from 'three';
import { newCube } from './materials.js';
const CELL = 2.5, dec = b => { const s = b / 255; return 4 * s * s; };
export class Probes {
  constructor(meta, buf, areaAt) {
    this.n = 0; this.grid = new Map(); if (!meta?.n || !buf || buf.byteLength < meta.n * 60) return;
    const n = this.n = meta.n; this.pos = new Float32Array(buf, 0, n * 3); this.A = new Uint8Array(buf, n * 12, n * 24); this.F = new Uint8Array(buf, n * 36, n * 24); this.area = new Array(n);
    for (let i = 0; i < n; i++) { const x = this.pos[i * 3], y = this.pos[i * 3 + 1], z = this.pos[i * 3 + 2], k = this.key(x, z); (this.grid.get(k) || this.grid.set(k, []).get(k)).push(i); this.area[i] = areaAt(x, y, z)?.id; }
    this.idx = [0, 0, 0, 0]; this.dst = [0, 0, 0, 0];
  }
  key(x, z) { return (Math.floor(x / CELL) + 500) * 1000 + Math.floor(z / CELL) + 500; }
  /** four best probes; the ones of another room only count when nothing else is near */
  find(x, y, z, area) {
    const I = this.idx, D = this.dst; let m = 0; D.fill(1e9); const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
    for (let r = 1; r <= 3 && m < 4; r += 2) { m = 0; D.fill(1e9);
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) { const c = this.grid.get((cx + i + 500) * 1000 + cz + j + 500); if (!c) continue;
        for (const k of c) { const a = this.pos[k * 3] - x, b = this.pos[k * 3 + 1] - y, e = this.pos[k * 3 + 2] - z; let d = a * a + b * b * 1.3 + e * e + .02; if (area && this.area[k] !== area) d = d * 5 + 2; if (d < D[3]) { let s = 3; while (s > 0 && D[s - 1] > d) { D[s] = D[s - 1]; I[s] = I[s - 1]; s--; } D[s] = d; I[s] = k; if (m < 4) m++; } } } }
    return m;
  }
  /** write a row of 12 RGBA8 texels (6 faces A, 6 faces F) into out at o; t = how far to move from the old value */
  row(x, y, z, area, out, o, t = 1) {
    const m = this.n ? this.find(x, y, z, area) : 0; if (!m) { if (t >= 1) for (let k = 0; k < 48; k++) out[o + k] = k < 24 ? 26 : 0; return; }
    let W = 0; const w = this.dst.map((d, i) => { const q = i < m ? 1 / (d * d + .05) : 0; W += q; return q; });
    for (let k = 0; k < 24; k++) { if ((k & 3) === 3) { out[o + k] = out[o + 24 + k] = 255; continue; } let a = 0, f = 0; for (let i = 0; i < m; i++) { const j = this.idx[i] * 24 + k, p = this.A[j], q = this.F[j]; a += p * p * w[i]; f += q * q * w[i]; }
      a = Math.sqrt(a / W); f = Math.sqrt(f / W); out[o + k] = out[o + k] + (a - out[o + k]) * t + .5; out[o + 24 + k] = out[o + 24 + k] + (f - out[o + 24 + k]) * t + .5; }
  }
  cube(x, y, z, area, c = newCube(), t = 1) {
    const b = this._b || (this._b = new Uint8Array(48)); this.row(x, y, z, area, b, 0, 1);
    for (let f = 0; f < 6; f++) { const o = f * 4; c.A[f].lerp(tmp.set(dec(b[o]), dec(b[o + 1]), dec(b[o + 2])), t); c.F[f].lerp(tmp.set(dec(b[o + 24]), dec(b[o + 25]), dec(b[o + 26])), t); } return c;
  }
}
const tmp = new THREE.Vector3();
