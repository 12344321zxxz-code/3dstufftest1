// Scene at a fixed internal height -> wide bloom -> filmic grade + 15-bit-ish dither -> soft upscale. This is where the "PS2" lives.
import * as THREE from 'three';
import { warn } from './util.js';

const VS = `varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
const pass = (fs, uniforms, defines) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + fs, uniforms, defines: defines || {}, depthTest: false, depthWrite: false });
const T = () => ({ value: null }), V2 = () => ({ value: new THREE.Vector2() });

const DOWN = `uniform sampler2D t; uniform vec2 px; 
void main(){ vec3 c=texture2D(t,vUv+px*vec2(-1.,-1.)).rgb+texture2D(t,vUv+px*vec2(1.,-1.)).rgb+texture2D(t,vUv+px*vec2(-1.,1.)).rgb+texture2D(t,vUv+px*vec2(1.,1.)).rgb; c*=.25;
#ifdef BRIGHT
  c=min(c,vec3(14.)); float l=max(c.r,max(c.g,c.b)), k=clamp(l-.45,0.,.9); k=k*k/1.8; c*=max(k,l-1.1)/max(l,1e-4)+.045;
#endif
  gl_FragColor=vec4(c,1.); }`;
const UP = `uniform sampler2D t, big; uniform vec2 px; uniform float mixK;
void main(){ vec2 a=px; vec3 c=texture2D(t,vUv).rgb*4.; c+=(texture2D(t,vUv+vec2(a.x,0.)).rgb+texture2D(t,vUv-vec2(a.x,0.)).rgb+texture2D(t,vUv+vec2(0.,a.y)).rgb+texture2D(t,vUv-vec2(0.,a.y)).rgb)*2.;
  c+=texture2D(t,vUv+a).rgb+texture2D(t,vUv-a).rgb+texture2D(t,vUv+vec2(a.x,-a.y)).rgb+texture2D(t,vUv+vec2(-a.x,a.y)).rgb; gl_FragColor=vec4(texture2D(big,vUv).rgb+c/16.*mixK,1.); }`;
const GRADE = `uniform sampler2D t, bloom; uniform vec2 res; uniform float uBloom,uExp,uBright,uSat,uCon,uVig,uDither,uGrain,uTime,uWarp,uFlash,uFade; uniform vec3 uShadow,uHigh,uFlashC;
vec3 film(vec3 x){ x*=.82; return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
float bayer(vec2 p){ ivec2 i=ivec2(p)&3; int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i.x+i.y*4])+.5)/16.-.5; }
void main(){
  vec2 uv=vUv, q=uv-.5; 
  if(uWarp>.001){ uv+=uWarp*.012*vec2(sin(uv.y*9.+uTime*2.1),cos(uv.x*7.+uTime*1.7)); }
  vec3 c=texture2D(t,uv).rgb; vec3 b=texture2D(bloom,uv).rgb;
  c=c*(1.-.06*uBloom)+b*uBloom*.62;
  c*=uExp; c=film(c);
  float l=dot(c,vec3(.299,.587,.114));
  c=mix(vec3(l),c,uSat);
  c+=uShadow*(1.-smoothstep(0.,.34,l)); c*=mix(vec3(1.),uHigh,smoothstep(.12,.75,l));
  c=pow(max(c,0.),vec3(1./2.2)); 
  c=mix(c,c*c*(3.-2.*c),uCon); c=pow(c,vec3(1./uBright));
  float v=dot(q*vec2(1.05,1.2),q*vec2(1.05,1.2)); c*=1.-uVig*smoothstep(.10,.62,v);
  if(uWarp>.001){ vec3 n=1.-c.gbr; float s=.5+.5*sin(uTime*.9+uv.x*3.); c=mix(c,mix(n,c.brg*1.25,s),uWarp); }
  c=mix(c,uFlashC,uFlash); c*=1.-uFade;
  if(uDither>0.){ float d=bayer(gl_FragCoord.xy); vec3 k=floor(c*31.+.5+d*.9)/31.; c=mix(c,k,uDither); }
  if(uGrain>0.){ float g=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453)-.5; c+=g*uGrain*(1.-l*.6); }
  gl_FragColor=vec4(c,1.); }`;
const OUT = `uniform sampler2D t; uniform vec2 res, outRes; uniform float soft, lace;
vec3 cr(vec2 uv){ vec2 p=uv*res-.5, f=fract(p); p=floor(p)+.5; vec2 f2=f*f, w0=f*(-.5+f*(1.-.5*f)), w1=1.+f2*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f2*(-.5+.5*f), w12=w1+w2, o=w2/w12;
  vec2 a=(p-1.)/res, b=(p+o)/res, d=(p+2.)/res; vec3 c=texture2D(t,vec2(b.x,a.y)).rgb*w12.x*w0.y+texture2D(t,vec2(a.x,b.y)).rgb*w0.x*w12.y+texture2D(t,b).rgb*w12.x*w12.y+texture2D(t,vec2(d.x,b.y)).rgb*w3.x*w12.y+texture2D(t,vec2(b.x,d.y)).rgb*w12.x*w3.y;
  return c/(w12.x*w0.y+w0.x*w12.y+w12.x*w12.y+w3.x*w12.y+w12.x*w3.y); }
void main(){ vec3 c; 
  if(res.y>=outRes.y-.5) c=texture2D(t,vUv).rgb; else c=max(cr(vUv),0.);
  if(soft>0.){ vec2 h=vec2(.75/res.x,0.); c=mix(c,(texture2D(t,vUv-h).rgb+texture2D(t,vUv+h).rgb)*.5,soft); }
  if(lace>0.){ float y=floor(gl_FragCoord.y*res.y/outRes.y*2.); c*=1.-lace*mod(y,2.); }
  gl_FragColor=vec4(c,1.); }`;

export class Post {
  constructor(renderer) {
    this.r = renderer; this.quality = '480'; this.exposure = 1; this.bloom = 1; this.bright = 1; this.grain = .018; this.fade = 0; this.flash = 0; this.warp = 0;
    this.shadow = new THREE.Vector3(); this.high = new THREE.Vector3(1, 1, 1); this.sat = 1.06; this.con = .22; this.vig = .55; this.flashC = new THREE.Vector3(.6, .4, 1);
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene = new THREE.Scene();
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.quad = new THREE.Mesh(g); this.quad.frustumCulled = false; this.scene.add(this.quad);
    this.mBright = pass(DOWN, { t: T(), px: V2() }, { BRIGHT: 1 }); this.mDown = pass(DOWN, { t: T(), px: V2() }); this.mUp = pass(UP, { t: T(), big: T(), px: V2(), mixK: { value: 1 } });
    this.mGrade = pass(GRADE, { t: T(), bloom: T(), res: V2(), uBloom: { value: 1 }, uExp: { value: 1 }, uBright: { value: 1 }, uSat: { value: 1 }, uCon: { value: .2 }, uVig: { value: .5 }, uDither: { value: .4 }, uGrain: { value: 0 }, uTime: { value: 0 }, uWarp: { value: 0 }, uFlash: { value: 0 }, uFade: { value: 0 }, uShadow: { value: this.shadow }, uHigh: { value: this.high }, uFlashC: { value: this.flashC } });
    this.mOut = pass(OUT, { t: T(), res: V2(), outRes: V2(), soft: { value: 0 }, lace: { value: 0 } });
    this.levels = []; const gl = renderer.getContext(); this.samples = Math.min(4, gl.getParameter(gl.MAX_SAMPLES) || 0);
    if (!renderer.extensions.has('EXT_color_buffer_float') && !renderer.extensions.has('EXT_color_buffer_half_float')) warn('no half-float render targets');
  }
  size(w, h) {
    this.outW = w; this.outH = h; const H = this.quality === 'native' ? h : Math.min(h, +this.quality), W = Math.max(2, Math.round(H * w / h)); if (this.W === W && this.H === H) return; this.W = W; this.H = H;
    for (const t of [this.rt, this.ldr, ...this.levels.flat()]) t?.dispose();
    const mk = (a, b, o = {}) => new THREE.WebGLRenderTarget(Math.max(2, Math.round(a)), Math.max(2, Math.round(b)), { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false, ...o });
    this.rt = mk(W, H, { depthBuffer: true, samples: this.samples }); this.ldr = mk(W, H, { type: THREE.UnsignedByteType });
    const n = Math.max(3, Math.min(7, Math.round(Math.log2(H / 15)))); this.levels = []; for (let i = 1; i <= n; i++) this.levels.push([mk(W / 2 ** i, H / 2 ** i), mk(W / 2 ** i, H / 2 ** i)]);
  }
  run(m, target) { this.quad.material = m; this.r.setRenderTarget(target); this.r.render(this.scene, this.cam); }
  finish(time) {
    const L = this.levels; let src = this.rt;
    L.forEach(([d], i) => { const m = i ? this.mDown : this.mBright; m.uniforms.t.value = src.texture; m.uniforms.px.value.set(.5 / d.width, .5 / d.height); this.run(m, d); src = d; });
    let up = L[L.length - 1][0];
    for (let i = L.length - 2; i >= 0; i--) { const m = this.mUp.uniforms; m.t.value = up.texture; m.big.value = L[i][0].texture; m.px.value.set(1 / up.width, 1 / up.height); m.mixK.value = 1.0; this.run(this.mUp, L[i][1]); up = L[i][1]; }
    const g = this.mGrade.uniforms, ps2 = this.quality === '480'; g.t.value = this.rt.texture; g.bloom.value = up.texture; g.res.value.set(this.W, this.H); g.uBloom.value = this.bloom * 1.7 / L.length * 2; g.uExp.value = this.exposure; g.uBright.value = this.bright;
    g.uSat.value = this.sat; g.uCon.value = this.con; g.uVig.value = this.vig; g.uDither.value = this.dither ?? (ps2 ? .45 : 0); g.uGrain.value = this.grain; g.uTime.value = time % 100; g.uWarp.value = this.warp; g.uFlash.value = this.flash; g.uFade.value = this.fade;
    this.run(this.mGrade, this.ldr);
    const o = this.mOut.uniforms; o.t.value = this.ldr.texture; o.res.value.set(this.W, this.H); o.outRes.value.set(this.outW, this.outH); o.soft.value = this.soft ?? (ps2 ? .3 : 0); o.lace.value = ps2 && this.outH >= this.H * 1.6 ? .025 : 0; this.run(this.mOut, null);
  }
}
