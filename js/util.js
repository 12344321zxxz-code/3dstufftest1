// small shared helpers
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** frame-rate independent approach factor */
export const damp = (rate, dt) => 1 - Math.exp(-rate * dt);
export const rand = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = a => a[(Math.random() * a.length) | 0];
export const RAD = Math.PI / 180;
/** debug parameters: address bar, or window.GAME_PARAMS = 'go=a8&noui=1' set before the game loads */
export const params = new URLSearchParams(location.search || (typeof self.GAME_PARAMS === 'string' ? self.GAME_PARAMS : location.hash.slice(1)));
export const warned = new Set();
/** one warning per problem, never an exception */
export function warn(msg) { if (!warned.has(msg)) { warned.add(msg); console.warn('[hole] ' + msg); } }
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
/** point in polygon, poly = [[x,z],...] */
export function inPoly(poly, x, z) {
  let r = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) r = !r;
  }
  return r;
}
/** distance from a point to the outline of a polygon */
export function polyDist(poly, x, z) {
  let d = 1e9;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [ax, az] = poly[j], [bx, bz] = poly[i], ux = bx - ax, uz = bz - az;
    const t = clamp(((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz + 1e-9));
    d = Math.min(d, Math.hypot(x - ax - t * ux, z - az - t * uz));
  }
  return d;
}
/** the same flame flicker the shaders use, so that halos and flames pulse with the light on the walls */
export function flicker(t, x, y, z) {
  return .90 + .06 * Math.sin(t * 6.3 + x * .8 + z * .6 + Math.sin(t * 2.1 + z * .5) * 1.7) + .05 * Math.sin(t * 13.7 + x * 1.7 - z * 1.1 + y) + .05 * Math.sin(t * 1.9 + x * .3 - z * .4);
}
/** yaw in degrees is a compass: 0 = north (-z), 90 = east (+x). three.js rotation.y for it: */
export const yawToRot = deg => -deg * RAD;
