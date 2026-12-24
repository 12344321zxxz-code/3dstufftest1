// Reads every file of the contract. Anything missing is a warning and an empty value, never an exception.
import * as THREE from 'three';
import { warn, params } from './util.js';

export const ASSETS = 'assets/';
/** where zones, props, probes and world.json come from (tests use ?assets=...) */
export const DATA = (params.get('assets') || 'assets').replace(/\/?$/, '/');

export const progress = { total: 1, done: 0, label: '', onchange: null };
function tick(w, label) { progress.done += w; if (label) progress.label = label; progress.onchange?.(progress); }
export function plan(w) { progress.total += w; }

const V = params.has('v') ? '?v=' + params.get('v') : '';
export async function json(url, quiet) {
  try { const r = await fetch(url + V); if (!r.ok) throw r.status; return await r.json(); }
  catch (e) { if (!quiet) warn(`${url} not available (${e})`); return null; }
}
/** raw little-endian buffer kept as {"b64": "..."} because the host serves no binary files */
export async function bin(url) {
  const j = await json(url); if (!j?.b64) return null; const raw = await b64(j.b64); if (!j.enc) return raw;
  const src = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), out = src.slice();
  let t0 = performance.now();                       // undo byte planes + row differences
  for (const [off, n, c, w] of j.blocks) {
    const v = new (w === 1 ? Uint8Array : w === 2 ? Uint16Array : Uint32Array)(out.buffer, off, n * c);
    for (let k = 0; k < c; k++) { let p = off + k * n * w, a = 0;
      for (let i = 0; i < n; i++) { let d = src[p + i]; if (w > 1) d |= src[p + n + i] << 8; if (w > 2) d |= src[p + 2 * n + i] << 16 | src[p + 3 * n + i] << 24; a = (a + d) | 0; v[i * c + k] = a; } }
    if (performance.now() - t0 > 12) { await new Promise(r => setTimeout(r)); t0 = performance.now(); }
  }
  return out.buffer;
}
async function b64(t) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(t).buffer;
  const n = t.length / 4 * 3 - (t.endsWith('==') ? 2 : t.endsWith('=') ? 1 : 0), out = new Uint8Array(n), C = 1 << 20; let o = 0;
  for (let i = 0; i < t.length; i += C) { const s = atob(t.slice(i, i + C)); for (let k = 0; k < s.length; k++) out[o++] = s.charCodeAt(k); await new Promise(r => setTimeout(r)); }
  return out.buffer;
}

// Optional bundles (made by tools/make_site.sh): assets/pack.json = {"packs":["pack/0.json",..],"files":{"tex/x.webp":[pack,offset,length]}}
let packP = null; const packs = [];
export async function fileBlob(path) {
  packP ??= fetch(ASSETS + 'pack.json' + V).then(r => r.ok ? r.json() : null).catch(() => null);
  const idx = params.has('nopack') ? null : await packP, e = idx?.files[path], mime = /webp$/.test(path) ? 'image/webp' : /png$/.test(path) ? 'image/png' : 'audio/mpeg';
  if (e) { const buf = await (packs[e[0]] ??= bin(ASSETS + idx.packs[e[0]])); if (buf) return new Blob([new Uint8Array(buf, e[1], e[2])], { type: mime }); }
  const r = await fetch(ASSETS + path + V); if (!r.ok) throw new Error(path + ' ' + r.status); return r.blob();
}

let bitmapOpts = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
/** picture -> texture, top row = v 0 (flipY off everywhere; uv decoding flips v instead) */
export async function image(url) {
  let blob; if (url.startsWith(ASSETS + 'tex/')) blob = await fileBlob(url.slice(ASSETS.length));
  else { const r = await fetch(url + V); if (!r.ok) throw new Error(url + ' ' + r.status); blob = await r.blob(); }
  if (bitmapOpts && self.createImageBitmap) { try { return await createImageBitmap(blob, bitmapOpts); } catch (e) { bitmapOpts = null; } }
  const im = new Image(); im.src = URL.createObjectURL(blob); await im.decode(); URL.revokeObjectURL(im.src); return im;
}

/** contract mesh record -> BufferGeometry. Positions stay quantised (0..1 inside bmin..bmax). */
export function geometry(rec, buf, opt = {}) {
  const g = new THREE.BufferGeometry(), n = rec.nv;
  g.setAttribute('position', new THREE.BufferAttribute(new Uint16Array(buf, rec.pos, n * 4), 4, true));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, rec.nrm, n * 4), 4, true));
  const raw = new Int16Array(buf, rec.uv, n * 2), uv = new Float32Array(n * 2), [su, sv, ou, ov] = rec.uvs;
  for (let i = 0; i < n; i++) { uv[i * 2] = raw[i * 2] / 32767 * su + ou; uv[i * 2 + 1] = 1 - (raw[i * 2 + 1] / 32767 * sv + ov); }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  if (rec.uv2 != null) g.setAttribute('uv1', new THREE.BufferAttribute(new Uint16Array(buf, rec.uv2, n * 2), 2, true));
  if (rec.colA != null) g.setAttribute('colA', new THREE.BufferAttribute(new Uint8Array(buf, rec.colA, n * 4), 4, true));
  if (rec.colF != null) g.setAttribute('colF', new THREE.BufferAttribute(new Uint8Array(buf, rec.colF, n * 4), 4, true));
  const I = rec.idx32 ? Uint32Array : Uint16Array;
  g.setIndex(new THREE.BufferAttribute(new I(buf, rec.idx, rec.ni), 1));
  const lo = rec.bmin, hi = rec.bmax;
  if (opt.bake) {      // props: plain float metres, they get instance matrices
    const q = g.attributes.position.array, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) p[i * 3 + k] = lo[k] + q[i * 4 + k] / 65535 * (hi[k] - lo[k]);
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.computeBoundingSphere(); g.computeBoundingBox();
  } else {
    g.boundingBox = new THREE.Box3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(1, 1, 1));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(.5, .5, .5), Math.sqrt(.75));
    g.userData.matrix = new THREE.Matrix4().makeScale(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]).setPosition(lo[0], lo[1], lo[2]);
    g.userData.aabb = new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi));
  }
  return g;
}

const EMPTY_WORLD = { areas: [], doors: [], pvs: {}, spawn: { p: [0, 0, 0], yaw: 0 }, water: [] };
export async function loadWorld() {
  plan(6);
  const [world, mats, props, propsBin, probes, probesBin, audio] = await Promise.all([
    json(DATA + 'world.json'), json(ASSETS + 'materials.json'), json(DATA + 'props.json'), bin(DATA + 'props.mesh.json'),
    json(DATA + 'probes.json'), bin(DATA + 'probes.mesh.json'), json(ASSETS + 'audio.json')]);
  tick(6, 'world');
  return { world: { ...EMPTY_WORLD, ...world }, mats: mats || {}, props: props || {}, propsBin, probes, probesBin, audio: audio || {} };
}
export async function loadZone(name) {
  const [j, b] = await Promise.all([json(DATA + `zones/${name}.json`), bin(DATA + `zones/${name}.mesh.json`)]);
  const z = { name, j, b, lmA: null, lmF: null };
  if (j?.lightmap) [z.lmA, z.lmF] = await Promise.all(['A', 'F'].map(k => image(DATA + 'zones/' + j.lightmap[k]).then(im => {
    const t = new THREE.Texture(im); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
  }).catch(e => { warn(`lightmap ${name} ${k}: ${e.message}`); return null; })));
  tick(8, name);
  return j && b ? z : null;
}
export { tick };
