// Debug only: finds a walking route on the real collision and lets the body walk it. Loaded on demand by GAME.routeTo / GAME.reach.
import { Q_WORLD } from './physics.js';
import { inPoly } from './util.js';
const S = .25;
export class Nav {
  constructor(g) {
    this.g = g; const A = g.world.areas.filter(a => a.bb && !/^river/.test(a.id)), D = g.world.doors || []; this.x0 = Math.min(...A.map(a => a.bb[0])) - 1; this.z0 = Math.min(...A.map(a => a.bb[1])) - 1; this.nx = Math.ceil((Math.max(...A.map(a => a.bb[2])) + 1 - this.x0) / S); this.nz = Math.ceil((Math.max(...A.map(a => a.bb[3])) + 1 - this.z0) / S); const n = this.nx * this.nz; this.y = new Float32Array(n).fill(NaN); this.cost = new Float32Array(n); this.area = new Array(n);
    const put = (x, z, y0, h, id) => { const i = this.id(x, z); if (i < 0 || !Number.isNaN(this.y[i])) return; const X = this.x0 + (i % this.nx + .5) * S, Z = this.z0 + ((i / this.nx | 0) + .5) * S, tops = [.95, 1.9, 1.4, .5]; let y = 0, k = -1; for (const o of tops) { if (o > h - .06) continue; const r = g.phys.ground(X, y0 + o, Z, o + 2.2); if (!r || r.n.y < .5) continue; y = r.p.y; for (const q of [1.7, 1.03, .78]) if (g.phys.free(X, y + .06, Z, q, .24, Q_WORLD)) { k = q; break; } if (k > 0) break; } if (k < 0) return; this.y[i] = y; this.area[i] = id; this.cost[i] = 1 + (k < 1.7 ? .5 : 0) + (g.phys.free(X, y + .1, Z, k, .42, Q_WORLD) ? 0 : 1.2); };
    for (const a of A) for (let x = a.bb[0]; x <= a.bb[2] + S; x += S) for (let z = a.bb[1]; z <= a.bb[3] + S; z += S) if (inPoly(a.poly, x, z) && !(a.holes || []).some(h => inPoly(h, x, z))) put(x, z, a.y || 0, a.h, a.id);
    for (const d of D) { const [x0, z0, x1, z1] = d.rect, m = .15; for (let x = x0 - (d.axis === 'x' ? m : 0); x <= x1 + m; x += S / 2) for (let z = z0 - (d.axis === 'z' ? m : 0); z <= z1 + m; z += S / 2) put(x, z, d.y || 0, d.h || 1.95, d.id); }
  }
  id(x, z) { const i = Math.floor((x - this.x0) / S), j = Math.floor((z - this.z0) / S); return i < 0 || j < 0 || i >= this.nx || j >= this.nz ? -1 : j * this.nx + i; }
  near(x, z) { let b = -1, bd = 1e9; for (let i = -6; i <= 6; i++) for (let j = -6; j <= 6; j++) { const k = this.id(x + i * S, z + j * S); if (k >= 0 && !Number.isNaN(this.y[k]) && i * i + j * j < bd) { bd = i * i + j * j; b = k; } } return b; }
  route(x, z, X, Z, step = .36) {
    const s = this.near(x, z), t = this.near(X, Z); if (s < 0 || t < 0) return null; const n = this.nx, N = n * this.nz, G = new Float32Array(N).fill(1e9), P = new Int32Array(N).fill(-1), Q = [[0, s]]; G[s] = 0;
    const push = e => { let i = Q.push(e) - 1; while (i) { const p = (i - 1) >> 1; if (Q[p][0] <= Q[i][0]) break; [Q[p], Q[i]] = [Q[i], Q[p]]; i = p; } }, pop = () => { const r = Q[0], l = Q.pop(); if (Q.length) { Q[0] = l; let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= Q.length) break; if (c + 1 < Q.length && Q[c + 1][0] < Q[c][0]) c++; if (Q[i][0] <= Q[c][0]) break; [Q[c], Q[i]] = [Q[i], Q[c]]; i = c; } } return r; };
    while (Q.length) { const [f, i] = pop(); if (i === t) break; if (f > G[i] + 1e-3) continue; for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) { if (!dx && !dz) continue; const k = i + dx + dz * n; if (k < 0 || k >= N || Number.isNaN(this.y[k]) || Math.abs(this.y[k] - this.y[i]) > step) continue; if (dx && dz && (Number.isNaN(this.y[i + dx]) || Number.isNaN(this.y[i + dz * n]))) continue; const c = G[i] + Math.hypot(dx, dz) * this.cost[k]; if (c < G[k] - 1e-4) { G[k] = c; P[k] = i; push([c, k]); } } }
    if (G[t] > 1e8) return null; const o = []; for (let i = t; i >= 0; i = P[i]) o.push([this.x0 + (i % n + .5) * S, this.z0 + ((i / n | 0) + .5) * S]); o.reverse(); return o.filter((p, i) => i % 2 === 0 || i === o.length - 1);
  }
}
/** flood from the bottom of the shaft: which areas can be reached on foot at all */
export function reach(g, nav, from) { const seen = new Uint8Array(nav.nx * nav.nz), q = [nav.near(from[0], from[2])], got = new Set(); if (q[0] < 0) return []; seen[q[0]] = 1; while (q.length) { const i = q.pop(); got.add(nav.area[i]); for (const d of [1, -1, nav.nx, -nav.nx]) { const k = i + d; if (k < 0 || k >= seen.length || seen[k] || Number.isNaN(nav.y[k]) || Math.abs(nav.y[k] - nav.y[i]) > .4) continue; seen[k] = 1; q.push(k); } } return [...got]; }
