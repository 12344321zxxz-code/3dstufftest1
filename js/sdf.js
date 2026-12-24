// Tiny sculpting kit for the viewmodel: distance fields -> smooth mesh (surface nets) with box UVs and ambient occlusion per vertex.
import * as THREE from 'three';
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
export const smax = (a, b, k) => -smin(-a, -b, k);
/** round cone between two points */
export function cone(p, a, b, r1, r2) { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = p[0] - a[0], py = p[1] - a[1], pz = p[2] - a[2], t = Math.min(1, Math.max(0, (px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz))); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (r1 + (r2 - r1) * t); }
export const ball = (p, c, r) => Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]) - r;
export function egg(p, c, r) { const x = p[0] - c[0], y = p[1] - c[1], z = p[2] - c[2], a = Math.hypot(x / r[0], y / r[1], z / r[2]), b = Math.hypot(x / r[0] / r[0], y / r[1] / r[1], z / r[2] / r[2]) + 1e-9; return a * (a - 1) / b; }
export function rbox(p, c, h, r) { const x = Math.abs(p[0] - c[0]) - h[0] + r, y = Math.abs(p[1] - c[1]) - h[1] + r, z = Math.abs(p[2] - c[2]) - h[2] + r; return Math.hypot(Math.max(x, 0), Math.max(y, 0), Math.max(z, 0)) + Math.min(Math.max(x, y, z), 0) - r; }
/** f(p)->distance. ao = field of everything around, for the occlusion. tile = metres per texture repeat */
export function mesh(f, lo, hi, res, tile, ao = f, aoR = .02) {
  const n = lo.map((l, i) => Math.ceil((hi[i] - l) / res) + 2), [nx, ny, nz] = n, D = new Float32Array(nx * ny * nz), p = [0, 0, 0]; let q = 0;
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { p[0] = lo[0] + i * res; p[1] = lo[1] + j * res; p[2] = lo[2] + k * res; D[q++] = f(p); }
  const id = new Int32Array(nx * ny * nz).fill(-1), P = [], N = [], T = [], at = (i, j, k) => i + nx * (j + ny * k), E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const v = []; let m = 0; for (let c = 0; c < 8; c++) { const d = D[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))]; v.push(d); if (d < 0) m |= 1 << c; } if (m === 0 || m === 255) continue; let x = 0, y = 0, z = 0, s = 0;
    for (const [a, b] of E) if ((v[a] < 0) !== (v[b] < 0)) { const t = v[a] / (v[a] - v[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; s++; }
    id[at(i, j, k)] = P.length; P.push([lo[0] + (i + x / s) * res, lo[1] + (j + y / s) * res, lo[2] + (k + z / s) * res]);
  }
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; flip ? T.push(a, c, b, a, d, c) : T.push(a, b, c, a, c, d); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const a = D[at(i, j, k)] < 0; if (a !== D[at(i + 1, j, k)] < 0) quad(id[at(i, j - 1, k - 1)], id[at(i, j, k - 1)], id[at(i, j, k)], id[at(i, j - 1, k)], !a); if (a !== D[at(i, j + 1, k)] < 0) quad(id[at(i - 1, j, k - 1)], id[at(i - 1, j, k)], id[at(i, j, k)], id[at(i, j, k - 1)], !a); if (a !== D[at(i, j, k + 1)] < 0) quad(id[at(i - 1, j - 1, k)], id[at(i, j - 1, k)], id[at(i, j, k)], id[at(i - 1, j, k)], !a); }
  const e = res * .8, A = P.map(v => { const g = [0, 1, 2].map(i => { const a = [...v], b = [...v]; a[i] += e; b[i] -= e; return f(a) - f(b); }), l = Math.hypot(...g) || 1, m = g.map(x => x / l); N.push(m); let o = 0; for (const [h, w] of [[.25, .3], [.5, .35], [1, .35]]) { const d = ao([v[0] + m[0] * h * aoR, v[1] + m[1] * h * aoR, v[2] + m[2] * h * aoR]); o += w * Math.max(0, 1 - d / (h * aoR)); } return Math.max(.12, 1 - o * .95); });
  // corners are split so that every triangle is projected along its main axis
  const pos = [], nrm = [], uv = [], oc = []; for (let i = 0; i < T.length; i += 3) { const m = [0, 1, 2].map(a => Math.abs(N[T[i]][a] + N[T[i + 1]][a] + N[T[i + 2]][a])), ax = m[0] > m[1] && m[0] > m[2] ? 0 : m[1] > m[2] ? 1 : 2; for (let c = 0; c < 3; c++) { const v = P[T[i + c]]; pos.push(...v); nrm.push(...N[T[i + c]]); uv.push((ax === 0 ? v[2] : v[0]) / tile, (ax === 1 ? v[2] : v[1]) / tile); oc.push(A[T[i + c]]); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aAo', new THREE.Float32BufferAttribute(oc, 1)); return g;
}
/** first point of a field met on a ray */
export function hit(f, o, d, max = .4) { let t = 0; for (let i = 0; i < 80 && t < max; i++) { const h = f([o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t]); if (h < .0004) break; t += h * .8; } return [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t]; }
