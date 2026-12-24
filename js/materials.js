// One shader for the whole world: albedo * (A + F*flicker + moving lights) + emissive, then fog.
// Kinds: shell (lightmaps), static (vertex light), prop (instanced, light cube per instance in a data texture),
//        dyn (single moving thing, light cube in uniforms: doors, boat, viewmodel, shards).
import * as THREE from 'three';
import { ASSETS, image, tick, plan } from './loader.js';
import { warn, hash, rng } from './util.js';

export const NDL = 3;                 // extra moving lights without shadow
export const PROBE_W = 12;            // texels per instance: 6 faces A, 6 faces F
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/** uniforms shared by reference between all materials */
export const U = {
  uTime: { value: 0 }, uFogCol: { value: v3(.02, .03, .03) }, uFog: { value: new THREE.Vector4(3, 28, 1, 0) },
  uLan: { value: v3() }, uLanCol: { value: v3() }, uLanR: { value: 7.5 }, uLanSh: { value: null }, uLanOn: { value: 0 },
  uDLp: { value: Array.from({ length: NDL }, () => new THREE.Vector4(0, -99, 0, 1)) }, uDLc: { value: Array.from({ length: NDL }, () => v3()) },
  uPlayer: { value: v3(0, -99, 0) }, uEnv: { value: null }, uRefl: { value: null }, uProbe: { value: null }, uProbeH: { value: 1 }, uAmbMin: { value: 0.004 },
};

export const LIGHT_GLSL = /* glsl */`
uniform float uTime; uniform vec3 uFogCol; uniform vec4 uFog; uniform vec3 uLan, uLanCol; uniform float uLanR, uLanOn; uniform samplerCube uLanSh;
uniform vec4 uDLp[${NDL}]; uniform vec3 uDLc[${NDL}];
vec3 dec(vec3 c){ return 4.0*c*c; }
float flicker(vec3 p){ float t=uTime; return .90+.06*sin(t*6.3+p.x*.8+p.z*.6+sin(t*2.1+p.z*.5)*1.7)+.05*sin(t*13.7+p.x*1.7-p.z*1.1+p.y)+.05*sin(t*1.9+p.x*.3-p.z*.4); }
vec3 flameHue(float f){ return f*mix(vec3(1.04,.94,.82),vec3(.98,1.03,1.10),clamp((f-.72)*2.6,0.,1.)); }
float lanShadow(vec3 w, vec3 n){
  vec3 d=w+n*.035-uLan; float r=length(d); vec3 k=d/r; float ref=(r-.045-.012*r)/uLanR;
  vec3 a=normalize(abs(k.y)<.9?cross(k,vec3(0.,1.,0.)):cross(k,vec3(1.,0.,0.))), b=cross(k,a); float s=0.;
  float e=.0065; 
  s+=step(ref,textureCube(uLanSh,k).r)*2.;
  s+=step(ref,textureCube(uLanSh,k+a*e+b*e*.4).r)+step(ref,textureCube(uLanSh,k-a*e-b*e*.4).r);
  s+=step(ref,textureCube(uLanSh,k+b*e-a*e*.4).r)+step(ref,textureCube(uLanSh,k-b*e+a*e*.4).r);
  e*=2.1;
  s+=step(ref,textureCube(uLanSh,k+(a+b)*e*.75).r)+step(ref,textureCube(uLanSh,k-(a+b)*e*.75).r)+step(ref,textureCube(uLanSh,k+(a-b)*e*.75).r)+step(ref,textureCube(uLanSh,k-(a-b)*e*.75).r);
  return s*.1;
}
float lanAtt(float r){ float q=r/uLanR; q=clamp(1.-q*q*q*q,0.,1.); return q*q/(r*r*.62+.75); }
`;
const VERT = /* glsl */`
varying vec2 vUv; varying vec3 vW, vN; 
#ifdef SHELL
attribute vec2 uv1; varying vec2 vUv2;
#else
varying vec3 vA, vF;
#endif
#ifdef STATIC
attribute vec3 colA, colF;
#endif
#ifdef PROP
attribute float aRow; uniform sampler2D uProbe;
#endif
#ifdef AO
attribute float aAo; varying float vAo;
#endif
#ifdef DYN
uniform vec3 uCubeA[6], uCubeF[6];
#endif
uniform float uTime; uniform vec3 uPlayer;
#ifdef SWAY
uniform vec2 uSway;
#endif
vec3 dec(vec3 c){ return 4.0*c*c; }
void main(){
  mat4 M=modelMatrix;
  #ifdef PROP
  M=M*instanceMatrix;
  #endif
  vec4 w=M*vec4(position,1.);
  #if defined(PROP)||defined(DYN)
  vec3 n=normalize(mat3(M)*normal);
  #else
  vec3 n=normalize(normal);
  #endif
  vUv=uv;
  #ifdef SWAY
  { float h=uSway.y>.5?clamp(uv.y,0.,1.):uSway.y<-.5?clamp(1.-uv.y,0.,1.):.6; h*=h;
    float p=w.x*.9+w.z*1.3; 
    vec3 o=vec3(sin(uTime*1.1+p)+.5*sin(uTime*2.7+p*2.3+w.y), .25*sin(uTime*1.7+p*1.7), cos(uTime*.9+p*1.2)+.5*sin(uTime*2.2+p*1.9))*.035;
    vec3 d=w.xyz-uPlayer; float r=length(d.xz)+.001; float push=smoothstep(.75,.15,r)*smoothstep(1.4,.6,abs(d.y))*.22;
    w.xyz+=(o*uSway.x+vec3(d.x/r,-.25,d.z/r)*push*min(1.,uSway.x*2.))*h; }
  #endif
  vW=w.xyz; vN=n;
  #ifdef AO
  vAo=aAo;
  #endif
  #ifdef SHELL
  vUv2=uv1;
  #endif
  #ifdef STATIC
  vA=dec(colA); vF=dec(colF);
  #endif
  #ifdef PROP
  { int y=int(aRow+.5); vec3 q=n*n; int ix=n.x>0.?0:1, iy=n.y>0.?2:3, iz=n.z>0.?4:5;
    vA=q.x*dec(texelFetch(uProbe,ivec2(ix,y),0).rgb)+q.y*dec(texelFetch(uProbe,ivec2(iy,y),0).rgb)+q.z*dec(texelFetch(uProbe,ivec2(iz,y),0).rgb);
    vF=q.x*dec(texelFetch(uProbe,ivec2(ix+6,y),0).rgb)+q.y*dec(texelFetch(uProbe,ivec2(iy+6,y),0).rgb)+q.z*dec(texelFetch(uProbe,ivec2(iz+6,y),0).rgb); }
  #endif
  #ifdef DYN
  { vec3 q=n*n; vA=q.x*(n.x>0.?uCubeA[0]:uCubeA[1])+q.y*(n.y>0.?uCubeA[2]:uCubeA[3])+q.z*(n.z>0.?uCubeA[4]:uCubeA[5]);
    vF=q.x*(n.x>0.?uCubeF[0]:uCubeF[1])+q.y*(n.y>0.?uCubeF[2]:uCubeF[3])+q.z*(n.z>0.?uCubeF[4]:uCubeF[5]); }
  #endif
  gl_Position=projectionMatrix*viewMatrix*w;
}`;
const FRAG = LIGHT_GLSL + /* glsl */`
varying vec2 vUv; varying vec3 vW, vN;
#ifdef SHELL
varying vec2 vUv2; uniform sampler2D uLmA, uLmF;
#else
varying vec3 vA, vF;
#endif
#ifdef AO
varying float vAo;
#endif
uniform sampler2D map; uniform vec3 uTint; uniform vec2 uScroll; uniform float uEmis, uEnvK, uAmbMin; uniform vec2 uGain;
#ifdef EMTEX
uniform sampler2D uEmTex;
#endif
#ifdef ENV
uniform sampler2D uEnv;
#endif
#ifdef GOLD
uniform float uGold;
#endif
void main(){
  vec2 uv=vUv+uScroll*uTime;
  vec4 tx=texture2D(map,uv); float al=tx.a;
  #ifdef CUTOUT
  { vec2 ts=vec2(textureSize(map,0)); vec2 dx=dFdx(uv)*ts, dy=dFdy(uv)*ts; float lod=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))+1e-6));
    al*=1.+lod*.22;
    #ifdef A2C
    al=clamp((al-.5)/max(fwidth(al),.02)+.5,0.,1.); if(al<.02) discard;
    #else
    if(al<.5) discard;
    #endif
  }
  #endif
  vec3 alb=tx.rgb*uTint; float lum=dot(alb,vec3(.3,.59,.11));
  float envK=uEnvK;
  #ifdef GOLD
  { vec3 g=mix(vec3(.10,.035,.006),vec3(1.15,.66,.16),smoothstep(0.,.75,sqrt(lum)*1.15)); g+=vec3(1.,.8,.4)*pow(max(0.,sin(vW.y*5.+vW.x*2.-uTime*2.4)),40.)*.8; alb=mix(alb,g,uGold); envK=mix(envK,1.,uGold); }
  #endif
  #ifdef ADD
  vec3 c=alb*(1.+uEmis)*al;
  #else
  vec3 N=normalize(vN);
  #ifdef TWOSIDE
  if(!gl_FrontFacing) N=-N;
  #endif
  #ifdef SHELL
  vec3 A=dec(texture2D(uLmA,vUv2).rgb), F=dec(texture2D(uLmF,vUv2).rgb);
  #else
  vec3 A=vA, F=vF;
  #endif
  float fk=flicker(vW);
  vec3 L=A*uGain.x+F*uGain.y*flameHue(fk)+uAmbMin;
  vec3 V=normalize(cameraPosition-vW); vec3 spec=vec3(0.);
  if(uLanOn>.001){
    vec3 d=uLan-vW; float r=length(d);
    if(r<uLanR){
      d/=r; float nl=dot(N,d); 
      #ifdef FOLI
      nl=abs(nl)*.6+.35;
      #else
      nl=clamp(nl*.88+.12,0.,1.);
      #endif
      float s=1.;
      #ifndef NOSHADOW
      if(nl>0.) s=lanShadow(vW,N);
      #endif
      #ifdef RELIEF
      { // PS2-era emboss: compare the texture with itself a little towards the light
        vec3 px=dFdx(vW), py=dFdy(vW); vec2 ux=dFdx(uv), uy=dFdy(uv); vec3 e1=cross(py,N), e2=cross(N,px); float dt=dot(px,e1);
        vec3 T=(e1*ux.x+e2*uy.x)/(abs(dt)+1e-9)*sign(dt), B=(e1*ux.y+e2*uy.y)/(abs(dt)+1e-9)*sign(dt);
        vec2 l=vec2(dot(T,d),dot(B,d)); l=l/(length(l)+1e-6)*RELIEF*length(d-N*dot(N,d));
        float h=dot(texture2D(map,uv+l).rgb*uTint,vec3(.3,.59,.11)); nl*=clamp(1.+(sqrt(lum)-sqrt(h))*1.8,.5,1.55); }
      #endif
      vec3 k=uLanCol*uLanOn*lanAtt(r)*s; L+=k*nl;
      #ifdef ENV
      spec+=k*pow(max(0.,dot(N,normalize(d+V))),28.)*envK*1.6;
      #endif
    }
  }
  for(int i=0;i<${NDL};i++){ vec3 d=uDLp[i].xyz-vW; float r=length(d), q=clamp(1.-r/uDLp[i].w,0.,1.); if(q>0.) L+=uDLc[i]*q*q/(r*r+.6)*clamp(dot(N,d/r)*.7+.3,0.,1.); }
  #ifdef AO
  L*=vAo; spec*=vAo*vAo;
  #endif
  vec3 c=alb*L;
  #ifdef ENV
  { vec3 R=mat3(viewMatrix)*reflect(-V,N); float m=2.*sqrt(R.x*R.x+R.y*R.y+(R.z+1.)*(R.z+1.)); vec3 e=texture2D(uEnv,R.xy/m+.5).rgb;
    float fr=.32+.68*pow(1.-clamp(dot(N,V),0.,1.),3.); vec3 q=e*(L*.9+.006)*mix(vec3(1.),alb*1.8,.55)*(.35+1.5*sqrt(lum))*fr*envK*2.2+spec*(.3+lum);
    c+=q; 
    #ifdef BLEND
    al=clamp(al+dot(q,vec3(.6)),0.,1.);
    #endif
  }
  #endif
  #ifdef EMTEX
  c+=texture2D(uEmTex,uv).rgb*max(uEmis,1.)*(.86+.14*sin(uTime*1.3+vW.x*2.+vW.z));
  #else
  c+=alb*uEmis;
  #endif
  #endif
  float fd=length(vW-cameraPosition), f=clamp((fd-uFog.x)/(uFog.y-uFog.x),0.,1.); f=1.-pow(1.-f,1.6); f*=uFog.z;
  #ifdef NOFOG
  f*=NOFOG;
  #endif
  #ifdef ADD
  c*=1.-f;
  #else
  c=mix(c,uFogCol,f);
  #endif
  gl_FragColor=vec4(c,al);
}`;

const DEPTH_VERT = /* glsl */`
varying vec2 vUv; varying vec3 vW;
void main(){ vUv=uv;
  #ifdef USE_INSTANCING
  vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);
  #else
  vec4 w=modelMatrix*vec4(position,1.);
  #endif
  vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const DEPTH_FRAG = /* glsl */`
varying vec2 vUv; varying vec3 vW; uniform vec3 uLan; uniform float uLanR; uniform sampler2D map;
void main(){
  #ifdef CUTOUT
  if(texture2D(map,vUv).a<.5) discard;
  #endif
  gl_FragColor=vec4(length(vW-uLan)/uLanR,0.,0.,1.); }`;

// ---------------------------------------------------------------- stand-in textures when a picture is missing
const GUESS = [[/moss_glow|algae|slime/, [70, 110, 40]], [/moss|ivy|fern|grass|leaf|palm|frond|vine|bush/, [44, 62, 30]], [/water|river/, [30, 60, 66]], [/brick_black|obsidian|coal|soil_black|iron|leaf_black|fruit/, [34, 32, 36]],
  [/brick|clay/, [110, 58, 40]], [/wood|bark|end_grain|crate|wicker|rope|straw/, [96, 66, 40]], [/sand|paper|parchment|bread|cloth_linen|wax_white/, [170, 146, 106]], [/root|mud|earth|dirt/, [78, 58, 40]], [/bone|horn|skull|statue|egg/, [180, 168, 140]],
  [/gold|brass|bronze|amber/, [170, 120, 44]], [/steel|silver|tin|platinum|mirror/, [140, 146, 152]], [/red|flesh|blood|velvet/, [120, 26, 22]], [/purple|rune/, [84, 48, 120]], [/blue|crystal/, [50, 80, 140]], [/tile_green/, [50, 86, 66]], [/flame|fire|ember|glow|spark/, [255, 170, 70]], [/./, [104, 100, 94]]];
function standIn(name, mode) {
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), r = rng(hash(name)), [R, G, B] = GUESS.find(g => g[0].test(name))[1];
  if (mode === 'opaque') {
    x.fillStyle = `rgb(${R},${G},${B})`; x.fillRect(0, 0, S, S);
    for (let i = 0; i < 260; i++) { const k = .5 + r() * .9, s = 3 + r() * 22; x.fillStyle = `rgba(${R * k | 0},${G * k | 0},${B * k | 0},.22)`; for (const [dx, dy] of [[0, 0], [S, 0], [0, S], [-S, 0], [0, -S]]) { x.beginPath(); x.ellipse(i * 37 % S + dx, i * 71 % S + dy, s, s * .6, i, 0, 7); x.fill(); } }
  } else {
    const g = x.createRadialGradient(S / 2, S / 2, 2, S / 2, S / 2, S / 2); g.addColorStop(0, `rgba(${R},${G},${B},1)`); g.addColorStop(mode === 'cutout' ? .75 : .3, `rgba(${R},${G},${B},${mode === 'cutout' ? .9 : .35})`); g.addColorStop(1, `rgba(${R},${G},${B},0)`); x.fillStyle = g; x.fillRect(0, 0, S, S);
  }
  return c;
}
function guessMode(n) {
  if (/^(flame_|fire_|glow_soft|ember_spark|firefly|godray|stars|moon|ripple)/.test(n)) return 'add';
  if (/^(decal_|smoke|steam|mist|dust|water_|waterfall|foam|glass|cobweb_sheet|leaf_fall|splash)/.test(n)) return 'blend';
  if (/^(ivy|fern|leaf_black_big|palm|grass_black|frond|vine|roots_|moss_hang|cobweb|algae_hang|riverweed|grass_tuft|leaf_branch|wildflowers|mushrooms_card|bush|tree_far|net_|chain_strip|lace|feathers|fishbones)/.test(n)) return 'cutout';
  return 'opaque';
}
const HANG = /hang|^ivy|vine|net_fishing|chain|lace|cobweb|cloth/;

/** painted sphere-map reflections: 0 = cellar with warm and cold patches */
function envTexture() {
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
  const g = x.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#8b97a4'); g.addColorStop(.32, '#3c4450'); g.addColorStop(.5, '#1b1c20'); g.addColorStop(.62, '#0e0c0b'); g.addColorStop(1, '#2a1c10'); x.fillStyle = g; x.fillRect(0, 0, S, S);
  const blob = (X, Y, r, col, a) => { const q = x.createRadialGradient(X, Y, 0, X, Y, r); q.addColorStop(0, `rgba(${col},${a})`); q.addColorStop(.45, `rgba(${col},${a * .45})`); q.addColorStop(1, `rgba(${col},0)`); x.fillStyle = q; x.fillRect(0, 0, S, S); };
  blob(40, 34, 26, '255,214,150', 1); blob(38, 32, 9, '255,255,240', 1); blob(92, 44, 22, '150,190,255', .8); blob(66, 16, 30, '220,235,255', .5); blob(24, 74, 18, '255,150,70', .55); blob(104, 82, 20, '90,150,110', .4);
  x.globalAlpha = .5; for (let i = 0; i < 5; i++) { x.strokeStyle = i % 2 ? '#000' : '#ccd'; x.lineWidth = 1 + i % 3; x.beginPath(); x.ellipse(64, 64, 20 + i * 9, 14 + i * 9, 0, 3.4, 5.9); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
}

export class Materials {
  constructor(defs, renderer) {
    this.defs = defs; this.r = renderer; this.tex = new Map(); this.cache = new Map(); this.jobs = []; this.a2c = true;
    this.aniso = Math.min(4, renderer.capabilities.getMaxAnisotropy()); U.uEnv.value = envTexture(); this.gold = { value: 0 }; this.gains = new Map();
    this.white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); this.white.needsUpdate = true;
    this.half = new THREE.DataTexture(new Uint8Array([60, 66, 74, 255]), 1, 1); this.half.needsUpdate = true; this.black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true;
  }
  def(name) {
    let d = this.defs[name];
    if (!d) { warn(`material "${name}" is not in materials.json, using a stand-in`); d = this.defs[name] = { mode: guessMode(name), tile: 1, double: guessMode(name) === 'cutout' }; }
    return d;
  }
  surface(name) { return this.defs[name]?.surface || (/wood|bark/.test(name) ? 'wood' : /sand/.test(name) ? 'sand' : /mud|soil|earth|root|leaf|grass/.test(name) ? 'dirt' : /metal|steel|iron|brass/.test(name) ? 'metal' : /cloth|rug|velvet/.test(name) ? 'cloth' : 'stone'); }
  /** one texture per file, wrapped and mip-mapped */
  texture(file, name, mode, clampIt) {
    const key = file || '?' + name; let t = this.tex.get(key); if (t) return t;
    t = new THREE.Texture(standIn(name, mode)); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = clampIt ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.anisotropy = this.aniso; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true;
    this.tex.set(key, t);
    if (file) { plan(1); this.jobs.push(image(ASSETS + 'tex/' + file).then(im => { t.dispose(); t.image = im; t.needsUpdate = true; }).catch(e => warn(`texture ${file}: ${e.message}`)).finally(() => tick(1, 'textures'))); }
    return t;
  }
  mapOf(name) { const d = this.def(name), m = d.mode || 'opaque'; return this.texture(d.tex, name, m, d.tile === 1 && (m === 'add' || m === 'cutout') && !(d.scroll?.[0] || d.scroll?.[1])); }
  gain(area) { if (!this.gains.has(area)) this.gains.set(area, { value: new THREE.Vector2(1, 1) }); return this.gains.get(area); }
  /** @param kind shell|static|prop|dyn  opt: {lmA,lmF,lmKey,area,cube,noShadow,twoSide,own} */
  get(name, kind, opt = {}) {
    const area = opt.area, gold = name === 'statue_stone' && area === 'a22', gain = area && this.special?.has(area) ? area : '';
    const key = [name, kind, opt.lmKey || '', gold ? 'gold' : '', gain, opt.noShadow ? 'ns' : '', opt.ao ? 'ao' : '', opt.twoSide ? '2' : ''].join('|');
    if (!opt.own && this.cache.has(key)) return this.cache.get(key);
    const d = this.def(name), mode = d.mode || 'opaque', D = {}, env = d.env || 0, two = d.double || opt.twoSide, sway = d.sway || 0;
    D[kind.toUpperCase()] = 1; if (mode === 'cutout') { D.CUTOUT = 1; if (this.a2c) D.A2C = 1; } if (mode === 'blend') D.BLEND = 1; if (mode === 'add') D.ADD = 1;
    if (env > 0 || gold) D.ENV = 1; if (two) D.TWOSIDE = 1; if (sway && kind !== 'prop') D.SWAY = 1; if (gold) D.GOLD = 1; if (d.emissiveTex) D.EMTEX = 1; if (opt.noShadow) D.NOSHADOW = 1; if (opt.ao) D.AO = 1; if (d.fog != null ? d.fog < 1 : /^(sky_dome|stars|moon)$/.test(name)) D.NOFOG = (d.fog ?? 0).toFixed(2);
    if (mode === 'cutout' && (d.surface === 'foliage' || sway)) D.FOLI = 1; else if (mode === 'opaque' && (d.tile || 1) > 0) D.RELIEF = d.relief != null ? d.relief.toFixed(4) : '.0045';
    const u = { ...U, map: { value: this.mapOf(name) }, uTint: { value: v3(...(d.tint || [1, 1, 1])) }, uScroll: { value: new THREE.Vector2(d.scroll?.[0] || 0, -(d.scroll?.[1] || 0)) }, uEmis: { value: d.emissive || 0 }, uEnvK: { value: env }, uGain: gain ? this.gain(area) : { value: new THREE.Vector2(1, 1) } };
    if (kind === 'shell') { u.uLmA = { value: opt.lmA || this.half }; u.uLmF = { value: opt.lmF || this.black }; }
    if (d.emissiveTex) u.uEmTex = { value: this.texture(d.emissiveTex, name, 'opaque') };
    if (gold) u.uGold = this.gold;
    if (sway) { const an = d.anchor || (HANG.test(name) ? 'top' : 'bottom'); u.uSway = { value: new THREE.Vector2(sway, an === 'top' ? 1 : an === 'bottom' ? -1 : 0) }; }
    if (kind === 'dyn') { const c = opt.cube || newCube(); u.uCubeA = { value: c.A }; u.uCubeF = { value: c.F }; }
    const m = new THREE.ShaderMaterial({ name: key, vertexShader: VERT, fragmentShader: FRAG, uniforms: u, defines: D, side: two ? THREE.DoubleSide : THREE.FrontSide });
    if (mode === 'cutout') m.alphaToCoverage = this.a2c;
    if (mode === 'blend' || mode === 'add') { m.transparent = true; m.depthWrite = false; if (mode === 'add') m.blending = THREE.AdditiveBlending; if (/^decal|^rug|puddle/.test(name) || d.decal) { m.polygonOffset = true; m.polygonOffsetFactor = -1.5; m.polygonOffsetUnits = -3; } }
    m.userData = { mode, name, shadow: mode === 'opaque' || mode === 'cutout' };
    if (!opt.own) this.cache.set(key, m); return m;
  }
  /** distance-to-lantern material for the shadow cube */
  depth(name) {
    const cut = (this.def(name).mode || 'opaque') === 'cutout', key = '#depth' + (cut ? name : ''); if (this.cache.has(key)) return this.cache.get(key);
    const m = new THREE.ShaderMaterial({ vertexShader: DEPTH_VERT, fragmentShader: DEPTH_FRAG, defines: cut ? { CUTOUT: 1 } : {}, uniforms: { uLan: U.uLan, uLanR: U.uLanR, map: { value: cut ? this.mapOf(name) : null } }, side: THREE.DoubleSide });
    this.cache.set(key, m); return m;
  }
  ready() { return Promise.all(this.jobs); }
}
export const newCube = () => ({ A: Array.from({ length: 6 }, () => v3(.03, .035, .04)), F: Array.from({ length: 6 }, () => v3()) });
