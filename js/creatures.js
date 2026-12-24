// Creatures: loads assets/creatures/<id>.json, plays clips, dangles spring bones, takes wounds, loses limbs. Used by the gallery now and by the fights later.
import * as THREE from 'three';

export const GORE = ['flesh', 'ghoul', 'bone', 'root', 'stuffing', 'ichor', 'ecto', 'shadow', 'slime', 'stone'];
// wet colour of each kind, whether it sprays, whether it glows
export const BLOOD = { flesh: [.20, .004, .003], ghoul: [.075, .018, .02], bone: null, root: [.33, .13, .015], stuffing: null, ichor: [.26, .30, .03], ecto: [.25, .75, 1.], shadow: [.03, .015, .06], slime: [.17, .012, .006], stone: null };
export const CHIPS = { bone: [.72, .66, .5], stuffing: [.62, .52, .32], stone: [.5, .5, .48] };   // dry kinds throw chips instead
export const NW = 10;

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), q4 = () => new THREE.Quaternion();
async function inflate(b64) { const s = atob(b64), n = s.length, a = new Uint8Array(n); for (let i = 0; i < n; i++) a[i] = s.charCodeAt(i); return new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); }
async function picture(b64, max, srgb) {
  const s = atob(b64), a = new Uint8Array(s.length); for (let i = 0; i < a.length; i++) a[i] = s.charCodeAt(i);
  const blob = new Blob([a], { type: 'image/webp' }), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let im;
  try { im = await createImageBitmap(blob, o); if (max && im.width > max) im = await createImageBitmap(blob, { ...o, resizeWidth: max, resizeHeight: max, resizeQuality: 'medium' }); }
  catch { im = new Image(); im.src = URL.createObjectURL(blob); await im.decode(); }
  const t = new THREE.Texture(im); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t;
}
let goreP; export const goreTexture = (base = 'assets/creatures/') => goreP ??= new Promise((ok, bad) => new THREE.TextureLoader().load(base + 'gore.webp', t => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; ok(t); }, undefined, bad));

/** file -> shared definition (geometry, textures, clips). Make as many Actors from it as you like */
export async function loadCreature(id, { base = 'assets/creatures/', maxTex = 0 } = {}) {
  const r = await fetch(`${base}${id}.json`); if (!r.ok) throw new Error(`${id}: ${r.status}`); const j = await r.json(), raw = await inflate(j.data); j.data = null;
  const geo = (m, body) => {
    const n = m.nv, g = new THREE.BufferGeometry(), P = new Uint16Array(raw, m.pos, n * 4), p = new Float32Array(n * 3), N = new Int8Array(raw, m.nrm, n * 4), nn = new Float32Array(n * 3), U = new Uint16Array(raw, m.uv, n * 2), u = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { p[i * 3 + k] = j.lo[k] + P[i * 4 + k] / 65535 * (j.hi[k] - j.lo[k]); nn[i * 3 + k] = N[i * 4 + k] / 127; }
    for (let i = 0; i < n * 2; i++) u[i] = U[i] / 65535;
    const ix = new Uint8Array(n * 4), w = new Uint8Array(n * 4); if (body) { ix.set(new Uint8Array(raw, m.ix, n * 4)); w.set(new Uint8Array(raw, m.w, n * 4)); } else { const b = new Uint8Array(raw, m.ix, n); for (let i = 0; i < n; i++) { ix[i * 4] = b[i]; w[i * 4] = 255; } }
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setAttribute('skinIndex', new THREE.BufferAttribute(ix, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(w, 4, true));
    g.setIndex(new THREE.BufferAttribute((n < 65536 ? new Uint16Array(raw, m.idx, m.ni) : new Uint32Array(raw, m.idx, m.ni)).slice(), 1)); return g;
  };
  const def = { ...j, geo: geo(j.body, true), capGeo: j.caps ? geo(j.caps, false) : null, clips: [], events: {} };
  [def.map, def.mrMap, def.eMap, def.goreMap] = await Promise.all([picture(j.tex.c, maxTex, true), picture(j.tex.m, maxTex, false), j.tex.e ? picture(j.tex.e, maxTex, false) : null, goreTexture(base)]); def.tex = null;
  for (const c of j.clips) {
    const T = k => { const a = new Float32Array(k); for (let i = 0; i < k; i++) a[i] = k > 1 ? c.dur * i / (k - 1) : 0; return a; }, tr = [];
    for (const [b, kind, off, k] of c.tr) {
      const B = j.bones[b]; if (kind === 'q') { const s = new Int16Array(raw, off, k * 4), a = new Float32Array(k * 4); for (let i = 0; i < k; i++) { let l = 0; for (let z = 0; z < 4; z++) l += s[i * 4 + z] ** 2; l = 1 / Math.sqrt(l || 1); for (let z = 0; z < 4; z++) a[i * 4 + z] = s[i * 4 + z] * l; } tr.push(new THREE.QuaternionKeyframeTrack(B.n + '.quaternion', T(k), a)); }
      else { const s = new Float32Array(raw, off, k * 3), a = new Float32Array(k * 3), h = B.p < 0 ? [0, 0, 0] : j.bones[B.p].h; for (let i = 0; i < k; i++) for (let z = 0; z < 3; z++) a[i * 3 + z] = s[i * 3 + z] + B.h[z] - h[z]; tr.push(new THREE.VectorKeyframeTrack(B.n + '.position', T(k), a)); }
    }
    const k = new THREE.AnimationClip(c.name, c.dur, tr); k.userData = { loop: c.loop, speed: c.speed, ev: c.ev }; def.clips.push(k);
  }
  def.clip = Object.fromEntries(def.clips.map(k => [k.name, k])); return def;
}

const NOISE = /* glsl */`
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
// light for creatures: matte like the rest of the dungeon. The form is painted into the colour map; relief only helps, and only wet things shine
const LAMBERT = THREE.ShaderChunk.lights_lambert_pars_fragment.replace('saturate( dot( geometryNormal, directLight.direction ) )', 'saturate( dot( geometryNormal, directLight.direction )*.80+.20 )').replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor ); reflectedLight.directSpecular += irradiance*gSpec*pow(saturate(dot(geometryNormal,normalize(directLight.direction+geometryViewDir))),34.);');
/** skin material: painted colour + relief + gloss + glow, and up to NW wounds given in rest-pose metres (xyz, radius) */
export function creatureMaterial(def, U, { baked = false } = {}) {
  const fx = def.fx?.kind, m = new THREE.MeshLambertMaterial({ map: def.map, normalMap: def.mrMap }), row = GORE.indexOf(def.gore), wet = BLOOD[def.gore];
  if (baked) m.defines = { ...m.defines, BAKED: '' };
  if (fx) { m.transparent = true; m.depthFunc = THREE.LessEqualDepth; }
  m.customProgramCacheKey = () => `crt2|${fx || ''}|${!!def.eMap}|${baked}|${!!wet}`;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, { tGore: { value: def.goreMap }, uRow: { value: row }, uWet: { value: new THREE.Vector3(...(wet || CHIPS[def.gore] || [.3, .3, .3]).map(x => x * (wet ? 1 : .45))) }, uGhost: { value: new THREE.Vector3(...(def.fx?.color || [.5, .8, 1])) }, uA: { value: def.fx?.a ?? .75 }, tEmit: { value: def.eMap } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vRest;\n#ifdef BAKED\nattribute vec3 rest;\n#endif`).replace('#include <begin_vertex>', `#include <begin_vertex>\n#ifdef BAKED\nvRest=rest;\n#else\nvRest=position;\n#endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vRest;uniform vec4 uW[${NW}];uniform float uBlood,uT,uRow,uA,uFlash;uniform sampler2D tGore,tEmit;uniform vec3 uWet,uGhost;float gWet=0.,gSpec=0.;${NOISE}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      { float n1=vn(vRest*62.)*.65+vn(vRest*150.)*.35,n2=vn(vRest*vec3(80.,5.,80.)),blood=0.,raw=0.;
        for(int i=0;i<${NW};i++){ vec4 w=uW[i]; if(w.w<=0.) continue; vec3 d=vRest-w.xyz; float r=w.w,l=length(d)/r; blood=max(blood,smoothstep(1.25,.55,l+.55*(n1-.5))); raw=max(raw,smoothstep(.62,.42,l+.45*(n1-.5)));
          float run=smoothstep(.55,.1,length(d.xz)/r+.9*(n2-.35))*smoothstep(0.,-r*.3,d.y)*smoothstep(-r*5.5*(.4+n2),-r*2.,d.y); blood=max(blood,run); }
        blood=max(blood,uBlood*smoothstep(.62-.5*uBlood,.72-.4*uBlood,vn(vRest*17.)*.7+n2*.3));
        vec2 g=fract(abs(vRest.x)>abs(vRest.z)?vRest.yz*7.:vRest.xy*7.)*.92+.04; vec3 meat=texture2D(tGore,vec2((3.+g.x)/4.,(uRow+g.y)/${GORE.length}.)).rgb;
        diffuseColor.rgb=mix(diffuseColor.rgb,uWet*(.55+.6*n1),blood*${wet ? '.93' : '.55'}); diffuseColor.rgb=mix(diffuseColor.rgb,meat*.9,raw); gWet=max(blood*${wet ? '1.' : '0.'},raw*.8); }`)
      .replace('#include <lights_lambert_pars_fragment>', LAMBERT).replace('reflectedLight.indirectDiffuse + totalEmissiveRadiance;', 'reflectedLight.indirectDiffuse + reflectedLight.directSpecular + totalEmissiveRadiance;')
      .replace('#include <normal_fragment_maps>', `vec3 mapN=vec3(texture2D(normalMap,vNormalMapUv).xy*2.-1.,0.); { float g=texture2D(normalMap,vNormalMapUv).b; gSpec=max(g*g*.24,gWet*.5); } mapN.xy*=.62*(1.-.4*gWet); mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy))); normal=normalize(tbn*mapN);`)
      .replace('#include <emissivemap_fragment>', `${def.eMap ? 'totalEmissiveRadiance+=texture2D(tEmit,vMapUv).r*texture2D(map,vMapUv).rgb*3.2;' : ''} totalEmissiveRadiance+=vec3(.55,.1,.05)*uFlash*.35;`)
      .replace('#include <opaque_fragment>', fx === 'ghost' ? `{ float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.),l=dot(diffuseColor.rgb,vec3(.4)),sm=vn(vRest*vec3(5.,3.,5.)+vec3(0.,-uT*.5,uT*.2)); outgoingLight=outgoingLight*.30+uGhost*(l*1.1+fr*1.5)*(.55+.7*sm)+totalEmissiveRadiance; diffuseColor.a=clamp((.30+l*.75+fr*.8)*(.55+.7*sm),0.,1.)*uA; }\n#include <opaque_fragment>`
        : fx === 'shadow' ? `{ float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),1.5),sm=vn(vRest*vec3(9.,5.,9.)+vec3(0.,uT*.8,uT*.3)); outgoingLight=outgoingLight*.22+vec3(.10,.05,.20)*fr*sm*1.5+totalEmissiveRadiance; diffuseColor.a=clamp(1.15-fr*(.55+.9*sm),.05,.97); }\n#include <opaque_fragment>` : '#include <opaque_fragment>');
  };
  return m;
}
const goreMats = new Map();
export function goreMaterial(def) { let m = goreMats.get(def.goreMap); if (!m) { m = new THREE.MeshPhongMaterial({ map: def.goreMap, color: 0x9c8680, shininess: 46, specular: 0x2e2422, side: THREE.DoubleSide }); goreMats.set(def.goreMap, m); } return m; }

let blobG, blobM; const blob = () => { if (!blobM) { const n = 64, d = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) { const r = Math.hypot((i % n + .5) / n * 2 - 1, ((i / n | 0) + .5) / n * 2 - 1); d[i * 4 + 3] = 255 * Math.max(0, 1 - r) ** 1.1; } const t = new THREE.DataTexture(d, n, n); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; blobG = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); blobM = new THREE.MeshBasicMaterial({ map: t, color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); } return blobM; };   // soft dark spots under feet and body: they glue a figure to the floor
const _m = new THREE.Matrix4(), _a = v3(), _b = v3(), _c = v3(), _d = v3(), _q = q4(), _r = q4(), _w = q4(), _p = q4();
export class Actor {
  constructor(def) {
    this.def = def; this.root = new THREE.Group(); this.root.name = def.id; this.U = { uW: { value: Array.from({ length: NW }, () => new THREE.Vector4(0, 0, 0, 0)) }, uBlood: { value: 0 }, uT: { value: 0 }, uFlash: { value: 0 } }; this.nw = 0;
    this.bones = def.bones.map(b => { const o = new THREE.Bone(); o.name = b.n; return o; }); def.bones.forEach((b, i) => { const p = b.p < 0 ? null : def.bones[b.p].h; this.bones[i].position.set(b.h[0] - (p ? p[0] : 0), b.h[1] - (p ? p[1] : 0), b.h[2] - (p ? p[2] : 0)); (b.p < 0 ? this.root : this.bones[b.p]).add(this.bones[i]); });
    this.restPos = this.bones.map(b => b.position.clone()); const sk = new THREE.Skeleton(this.bones, def.bones.map(b => new THREE.Matrix4().makeTranslation(-b.h[0], -b.h[1], -b.h[2]))); this.skeleton = sk;
    const share = g => { const o = new THREE.BufferGeometry(); for (const k in g.attributes) o.setAttribute(k, g.attributes[k]); o.setIndex(g.index); o.boundingSphere = new THREE.Sphere(v3(0, def.H / 2, 0), def.H * 2.5); return o; };
    this.mat = creatureMaterial(def, this.U); this.mesh = new THREE.SkinnedMesh(share(def.geo), [this.mat]); this.mesh.castShadow = def.fx?.kind !== 'ghost'; this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.root.add(this.mesh); this.mesh.bind(sk, new THREE.Matrix4());
    if (def.fx) { const pm = new THREE.MeshBasicMaterial({ colorWrite: false }); this.pre = new THREE.SkinnedMesh(this.mesh.geometry, [pm]); this.pre.frustumCulled = false; this.pre.renderOrder = -1; this.mesh.renderOrder = 2; this.root.add(this.pre); this.pre.bind(sk, new THREE.Matrix4()); }
    if (def.capGeo) { this.caps = new THREE.SkinnedMesh(share(def.capGeo), [goreMaterial(def)]); this.caps.frustumCulled = false; this.caps.castShadow = true; this.root.add(this.caps); this.caps.bind(sk, new THREE.Matrix4()); }
    this.spots = def.fx?.kind === 'ghost' ? [] : def.bones.map((b, i) => i && /^(foot|paw|hoof|toe|claw)/.test(b.n) ? [i, .15 * Math.max(.35, def.H / 1.75), .85] : i ? null : [0, Math.min(.9, Math.max(def.hi[0] - def.lo[0], def.hi[2] - def.lo[2]) * .42), .72]).filter(Boolean).map(([i, r, a]) => { const m = new THREE.Mesh(blobG ?? (blob(), blobG), blob().clone()); m.renderOrder = -2; m.frustumCulled = false; this.root.add(m); return { i, r, a, m }; });
    this.gone = new Set(); this.groups(); this.rig = new THREE.Group(); this.prox = def.bones.map((b, i) => { const o = new THREE.Object3D(); o.name = b.n; o.position.copy(this.restPos[i]); this.rig.add(o); return o; }); this.mixer = new THREE.AnimationMixer(this.rig); this.act = null; this.kick = this.bones.map(() => null); this.spr = [];
    def.bones.forEach((b, i) => { if (b.sp) this.spr.push({ i, k: b.sp[0], d: b.sp[1], g: b.sp[2], L: Math.hypot(b.t[0] - b.h[0], b.t[1] - b.h[1], b.t[2] - b.h[2]), dir: v3(b.t[0] - b.h[0], b.t[1] - b.h[1], b.t[2] - b.h[2]).normalize(), tip: null, v: v3() }); });
    this.bi = Object.fromEntries(def.bones.map((b, i) => [b.n, i])); this.look = null; this.lookK = 0; this.hy = 0; this.hp_ = 0; this.t = 0; this.onEvent = null;
  }
  groups() {
    const g = this.mesh.geometry, c = this.caps?.geometry, add = (G, a, n) => { const l = G.groups[G.groups.length - 1]; if (!n) return; if (l && l.start + l.count === a) l.count += n; else G.addGroup(a, n, 0); };
    g.clearGroups(); this.def.segs.forEach(([, a, n], i) => { if (!this.gone.has(i)) add(g, a, n); }); if (c) { c.clearGroups(); for (const q of this.def.cuts) if (this.gone.has(q.seg) && !this.gone.has(q.parent)) add(c, ...q.stump); this.caps.visible = c.groups.length > 0; }
  }
  play(name, { fade = .18, rate = 1, once = false } = {}) {
    const k = this.def.clip[name]; if (!k) return null; const a = this.mixer.clipAction(k); a.reset(); a.timeScale = rate; a.enabled = true; a.setEffectiveWeight(1); const loop = k.userData.loop && !once; a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1); a.clampWhenFinished = true; if (this.act && this.act !== a) { a.crossFadeFrom(this.act, fade, false); } a.play(); this.act = a; this.name = name; this.lastT = 0; return k;
  }
  /** world point + rest point of a hit; r metres */
  wound(rest, r = .07) { const w = this.U.uW.value[this.nw++ % NW]; w.set(rest.x, rest.y, rest.z, r); this.U.uFlash.value = 1; }
  /** knocks a bone (index) about: dir = world direction of the blow */
  jolt(i, dir, s = 1) { let f = 1; for (let b = i, n = 0; b >= 0 && n < 4; b = this.def.bones[b].p, n++) { const k = this.kick[b] ??= { r: v3(), v: v3() }; this.root.getWorldQuaternion(_q).invert(); _a.copy(dir).applyQuaternion(_q); k.v.x += _a.z * 14 * s * f; k.v.z -= _a.x * 14 * s * f; k.v.y += _a.x * 6 * s * f; f *= .55; } }
  update(dt) {
    this.t += dt; this.U.uT.value = this.t; this.U.uFlash.value = Math.max(0, this.U.uFlash.value - dt * 7); this.mixer.update(dt); this.bones.forEach((b, i) => { b.position.copy(this.prox[i].position); b.quaternion.copy(this.prox[i].quaternion); });
    if (this.act && this.onEvent) { const T = this.act.time, ev = this.act.getClip().userData.ev; for (const e in ev) if ((this.lastT <= ev[e] && T > ev[e]) || (T < this.lastT && (ev[e] > this.lastT || ev[e] < T))) this.onEvent(e); this.lastT = T; }
    this.kick.forEach((k, i) => { if (!k) return; k.v.addScaledVector(k.r, -190 * dt).multiplyScalar(Math.exp(-11 * dt)); k.r.addScaledVector(k.v, dt); const l = k.r.length(); if (l > .9) k.r.multiplyScalar(.9 / l); if (l > 1e-4) this.bones[i].quaternion.multiply(_q.setFromAxisAngle(_a.copy(k.r).normalize(), Math.min(l, .9))); });
    this.root.updateMatrixWorld(true); this.gaze(dt); this.dangle(Math.min(dt, .033));
    for (const s of this.spots) { const b = this.def.bones[s.i]; _a.set((b.t[0] - b.h[0]) * .5, 0, (b.t[2] - b.h[2]) * .5); this.bones[s.i].localToWorld(_a); this.root.worldToLocal(_a); const h = Math.max(0, _a.y - (s.i ? b.h[1] : b.h[1] * .9)) / (s.r * (s.i ? 1.6 : 3)); s.m.position.set(_a.x, .004, _a.z); s.m.scale.setScalar(s.r * (1 + h * .5) * (s.i ? 1.5 : 1.6)); s.m.material.opacity = s.a / (1 + h * h * 2); s.m.visible = !this.gone.has(this.segOf(b.n)); }
  }
  gaze(dt) {
    const want = this.look && this.bi.head != null && !this.gone.has(this.segOf('head')) ? 1 : 0; this.lookK += (want * (this.lookW ?? 1) - this.lookK) * Math.min(1, dt * 4); if (this.lookK < .01 || !this.look) return;
    const head = this.bones[this.bi.head], par = head.parent; par.getWorldQuaternion(_q); head.getWorldPosition(_a); _b.copy(this.look).sub(_a); head.getWorldQuaternion(_r).invert(); _b.applyQuaternion(_r); const y = THREE.MathUtils.clamp(Math.atan2(_b.x, _b.z), -.95, .95), p = THREE.MathUtils.clamp(-Math.atan2(_b.y, Math.hypot(_b.x, _b.z)), -.5, .5), front = _b.z > -.3 * _b.length(), e = Math.min(1, dt * 5); this.hy += ((front ? y : 0) - this.hy) * e; this.hp_ += ((front ? p : 0) - this.hp_) * e;
    head.quaternion.multiply(_q.setFromEuler(new THREE.Euler(this.hp_ * .7 * this.lookK, this.hy * .7 * this.lookK, 0, 'YXZ'))); head.updateMatrixWorld(true); for (const s of ['eye_l', 'eye_r']) { const i = this.bi[s]; if (i != null) { this.bones[i].quaternion.multiply(_q.setFromEuler(new THREE.Euler((p - this.hp_ * .7) * this.lookK * .8, THREE.MathUtils.clamp(y - this.hy * .7, -.4, .4) * this.lookK, 0, 'YXZ'))); this.bones[i].updateMatrixWorld(true); } }
  }
  dangle(dt) {
    for (const s of this.spr) {
      const b = this.bones[s.i]; b.getWorldPosition(_a); b.getWorldQuaternion(_q); const sc = this.root.scale.x; _b.copy(s.dir).applyQuaternion(_q).multiplyScalar(s.L * sc).add(_a); if (!s.tip || s.tip.distanceTo(_b) > 1.2) { s.tip = _b.clone(); s.v.set(0, 0, 0); continue; }
      const k = 40 + 900 * s.k * s.k, n = 2; for (let i = 0; i < n; i++) { const h = dt / n; _c.copy(_b).sub(s.tip).multiplyScalar(k * h); s.v.add(_c); s.v.y -= 9.8 * s.g * h * (1.2 - s.k); s.v.multiplyScalar(Math.exp(-(1.5 + 14 * s.d) * h)); s.tip.addScaledVector(s.v, h); _d.copy(s.tip).sub(_a).normalize(); s.tip.copy(_a).addScaledVector(_d, s.L * sc); }
      _c.copy(s.dir).applyQuaternion(_q); _r.setFromUnitVectors(_c, _d); b.parent.getWorldQuaternion(_p); _w.copy(_r).multiply(_q); b.quaternion.copy(_p.invert().multiply(_w)); b.updateMatrixWorld(true);
    }
  }
  segOf(boneName) { const c = this.def.cuts.find(q => q.name === boneName); return c ? c.seg : 0; }
  /** ray hit -> {point, rest, seg, cut, bone, normal} */
  hit(ray) {
    this.mesh.boundingSphere = null; this.mesh.boundingBox = null; const h = ray.intersectObject(this.mesh, false)[0]; if (!h) return null; const P = this.def.geo.attributes.position, f = h.face, tri = h.faceIndex * 3, seg = this.def.segs.findIndex(([, a, n]) => tri >= a && tri < a + n);
    const A = this.mesh.getVertexPosition(f.a, v3()), B = this.mesh.getVertexPosition(f.b, v3()), C = this.mesh.getVertexPosition(f.c, v3()), L = this.mesh.worldToLocal(h.point.clone()), w = THREE.Triangle.getBarycoord(L, A, B, C, v3()) || v3(.33, .33, .34); const rest = v3(); [f.a, f.b, f.c].forEach((i, k) => rest.addScaledVector(_a.fromBufferAttribute(P, i), w.getComponent(k)));
    const n = B.clone().sub(A).cross(C.clone().sub(A)).normalize().transformDirection(this.mesh.matrixWorld), bone = this.def.geo.attributes.skinIndex.getX(f.a); return { point: h.point, rest, seg, cut: this.def.cuts.find(c => c.seg === seg) || null, bone, normal: n };
  }
  /** takes a limb off. returns {mesh (its centre is the origin), cut, centre, axis, from: world point, r} or null */
  sever(name) {
    const cut = this.def.cuts.find(c => c.name === name); if (!cut || this.gone.has(cut.seg)) return null; const D = this.def, under = s => { for (let q = D.cuts.find(c => c.seg === s); q; q = D.cuts.find(c => c.seg === q.parent)) if (q.seg === cut.seg) return true; return false; };
    const segs = D.segs.map((_, i) => i).filter(i => i && !this.gone.has(i) && under(i)); this.root.updateMatrixWorld(true); const mats = [], g = this.bake(this.mesh, segs.map(i => D.segs[i].slice(1))); const capR = [cut.limb, ...D.cuts.filter(q => this.gone.has(q.seg) && segs.includes(q.parent)).map(q => q.stump)], cg = this.caps && this.bake(this.caps, capR);
    if (!g) return null; g.computeBoundingBox(); const c = g.boundingBox.getCenter(v3()); g.translate(-c.x, -c.y, -c.z); const m = new THREE.Mesh(g, creatureMaterial(D, this.U2 ??= { ...this.U, uFlash: { value: 0 } }, { baked: true })); m.castShadow = m.receiveShadow = true; const o = new THREE.Group(); o.add(m); if (cg) { cg.translate(-c.x, -c.y, -c.z); const k = new THREE.Mesh(cg, goreMaterial(D)); k.castShadow = true; o.add(k); } o.position.copy(c);
    const B = this.bones[cut.bone], bh = D.bones[cut.bone].h, from = B.localToWorld(v3(cut.p[0] - bh[0], cut.p[1] - bh[1], cut.p[2] - bh[2])), axis = v3(...cut.n).transformDirection(B.matrixWorld); segs.forEach(i => this.gone.add(i)); this.groups(); return { mesh: o, cut, centre: c, axis, from, r: cut.r, bone: B, local: v3(cut.p[0] - bh[0], cut.p[1] - bh[1], cut.p[2] - bh[2]), segs };
  }
  bake(sm, ranges) {
    const I = sm.geometry.index.array, G = sm.geometry.attributes, map = new Map(), id = [], out = []; for (const [a, n] of ranges) for (let i = a; i < a + n; i++) { let k = map.get(I[i]); if (k == null) { k = id.length; map.set(I[i], k); id.push(I[i]); } out.push(k); } if (!out.length) return null;
    const p = new Float32Array(id.length * 3), n = new Float32Array(id.length * 3), r = new Float32Array(id.length * 3), u = new Float32Array(id.length * 2), S = this.skeleton, M = S.bones.map((b, i) => new THREE.Matrix4().multiplyMatrices(b.matrixWorld, S.boneInverses[i]));
    id.forEach((v, k) => { _a.fromBufferAttribute(G.position, v); _b.fromBufferAttribute(G.normal, v); r.set([_a.x, _a.y, _a.z], k * 3); u.set([G.uv.getX(v), G.uv.getY(v)], k * 2); const P = v3(), N = v3(); for (let j = 0; j < 4; j++) { const w = G.skinWeight.getComponent(v, j); if (!w) continue; const m = M[G.skinIndex.getComponent(v, j)]; P.addScaledVector(_c.copy(_a).applyMatrix4(m), w); N.addScaledVector(_c.copy(_b).transformDirection(m), w); } p.set([P.x, P.y, P.z], k * 3); N.normalize(); n.set([N.x, N.y, N.z], k * 3); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setAttribute('rest', new THREE.BufferAttribute(r, 3)); g.setIndex(out); return g;
  }
  dispose() { this.root.removeFromParent(); this.mesh.geometry.dispose(); this.mat.dispose(); this.caps?.geometry.dispose(); }
}
