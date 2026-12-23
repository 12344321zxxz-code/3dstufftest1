// Underground rivers: flow-mapped surface, current, floating, foam, and the big fall.
import * as THREE from 'three';
import { U, LIGHT_GLSL } from './materials.js';
import { inPoly, polyDist, clamp, smooth, rand, flicker } from './util.js';

const VS = `attribute vec2 aFlow; attribute vec3 aA, aF; attribute float aEdge; varying vec3 vW, vA, vF; varying vec2 vFl; varying float vE; uniform float uTime;
void main(){ vec3 p=position; float e=smoothstep(0.,1.6,aEdge), s=length(aFlow); p.y+=e*(.028*sin(p.x*1.7+uTime*1.9)+.022*sin(p.z*2.3-uTime*2.3+p.x)+.03*s*sin(dot(p.xz,normalize(aFlow+1e-4))*3.1-uTime*4.)); vW=p; vA=aA; vF=aF; vFl=aFlow; vE=aEdge; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
const FS = LIGHT_GLSL + `varying vec3 vW, vA, vF; varying vec2 vFl; varying float vE; uniform sampler2D map, foam, uEnv; uniform vec3 uDeep;
void main(){
  vec2 p=vW.xz; float t=uTime*.42, a=fract(t), b=fract(t+.5), k=abs(a*2.-1.); vec2 f=vFl*1.15;
  vec4 c1=texture2D(map,p*.27-f*(a-.5)*.62), c2=texture2D(map,p*.27+.37-f*(b-.5)*.62); vec4 d1=texture2D(map,p*.71+.2-f*(a-.5)*1.6), d2=texture2D(map,p*.71+.63-f*(b-.5)*1.6);
  vec3 c=mix(c1,c2,k).rgb, d=mix(d1,d2,k).rgb; float h=dot(c*.6+d*.6,vec3(.33)); 
  vec2 w0=p*.71+.2-f*(a-.5)*1.6; float n0=dot(texture2D(map,w0).rgb,vec3(.33)), nx=dot(texture2D(map,w0+vec2(.012,0.)).rgb,vec3(.33)), nz=dot(texture2D(map,w0+vec2(0.,.012)).rgb,vec3(.33));
  vec3 N=normalize(vec3((n0-nx)*3.2,1.,(n0-nz)*3.2));
  vec3 V=normalize(cameraPosition-vW); float fr=.04+.96*pow(1.-clamp(dot(N,V),0.,1.),4.); vec3 L=vA+vF*flameHue(flicker(vW)); vec3 alb=mix(uDeep,c*1.1,.55)+d*d*.35;
  vec3 R=mat3(viewMatrix)*reflect(-V,N); float m=2.*sqrt(R.x*R.x+R.y*R.y+(R.z+1.)*(R.z+1.)); vec3 e=texture2D(uEnv,R.xy/m+.5).rgb;
  vec3 lk=vec3(0.); { vec3 q=uLan-vW; float r=length(q); if(r<uLanR&&uLanOn>.01){ q/=r; lk=uLanCol*uLanOn*lanAtt(r)*lanShadow(vW,vec3(0.,1.,0.)); L+=lk*max(0.,dot(N,q)); lk*=pow(max(0.,dot(N,normalize(q+V))),60.)*3.; } }
  for(int i=0;i<3;i++){ vec3 q=uDLp[i].xyz-vW; float r=length(q), w=clamp(1.-r/uDLp[i].w,0.,1.); L+=uDLc[i]*w*w/(r*r+.6); }
  vec3 col=alb*L+e*fr*(L*1.5+.01)+lk; 
  float ft=mix(texture2D(foam,p*.55-f*(a-.5)*1.2).a*texture2D(foam,p*.55-f*(a-.5)*1.2).r,texture2D(foam,p*.55+.4-f*(b-.5)*1.2).a*texture2D(foam,p*.55+.4-f*(b-.5)*1.2).r,k);
  float fm=clamp(ft*(smoothstep(.9,.0,vE)*1.3+smoothstep(2.4,4.5,length(vFl))*1.4+smoothstep(.42,.62,h)*.4*length(vFl)*.4),0.,1.); col=mix(col,vec3(.85,.95,.95)*L*1.2,fm*.8);
  float al=clamp(mix(.62,.93,smoothstep(0.,2.2,vE))+fr*.3+fm*.3,0.,1.); float fd=length(vW-cameraPosition), g=clamp((fd-uFog.x)/(uFog.y-uFog.x),0.,1.); g=(1.-pow(1.-g,1.6))*uFog.z; gl_FragColor=vec4(mix(col,uFogCol,g),al); }`;
const FALL_VS = `varying vec2 vUv; varying vec3 vW; void main(){ vUv=uv; vW=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`;
const FALL_FS = LIGHT_GLSL + `varying vec2 vUv; varying vec3 vW; uniform sampler2D map, foam; uniform vec3 uL; uniform float uSpd, uA;
void main(){ vec4 a=texture2D(map,vec2(vUv.x*.45,-vUv.y*.16+uTime*uSpd)), b=texture2D(foam,vec2(vUv.x*.8+.3,-vUv.y*.22+uTime*uSpd*1.4)); vec3 L=uL; { vec3 q=uLan-vW; float r=length(q); if(r<uLanR) L+=uLanCol*uLanOn*lanAtt(r)*.6; }
  float w=dot(a.rgb,vec3(.33)); vec3 c=(mix(a.rgb,vec3(1.),.35)*(.5+w)+b.rgb*b.a*.7)*L; float al=clamp((w*1.5+b.a*b.r*.6)*uA,0.,1.)*smoothstep(0.,.06,vUv.y*.1+.02); float fd=length(vW-cameraPosition), g=clamp((fd-uFog.x)/(uFog.y-uFog.x),0.,1.); g=(1.-pow(1.-g,1.6))*uFog.z; gl_FragColor=vec4(mix(c,uFogCol,g),al); }`;

export class Water {
  constructor(game, list) {
    this.g = game; this.bodies = []; this.ripples = [];
    for (const w of list || []) { if (!w.poly?.length) continue; const xs = w.poly.map(p => p[0]), zs = w.poly.map(p => p[1]), fall = w.fall || (w.fall_x != null ? { x: w.fall_x, drop: w.fall_drop || 9 } : null); this.bodies.push({ ...w, fall, speed: w.speed ?? 2.2, bb: [Math.min(...xs) - 1.3, Math.min(...zs) - 1.3, Math.max(...xs) + 1.3, Math.max(...zs) + 1.3], depth: w.depth || 4, flow: w.flow || [] }); }
    for (const b of this.bodies) { this.surface(b); if (b.fall) this.waterfall(b); }
  }
  inside(b, x, z, m = 1.2) { if (x < b.bb[0] || x > b.bb[2] || z < b.bb[1] || z > b.bb[3]) return false; return inPoly(b.poly, x, z) || polyDist(b.poly, x, z) < m; }
  /** the body of water at a place, if the feet could be in it */
  at(x, z, y) { for (const b of this.bodies) if (y < b.y + .3 && y > b.y - b.depth - (b.fall ? b.fall.drop || 9 : 0) && !(b.fall && x > b.fall.x + .3) && this.inside(b, x, z)) return b; return null; }
  flow(x, z, b, o = { x: 0, z: 0 }) {
    o.x = o.z = 0; if (!b?.flow.length) return o; let W = 0; for (const f of b.flow) { const d = (f.p[0] - x) ** 2 + (f.p[1] - z) ** 2 + .3, w = 1 / (d * d); o.x += f.d[0] * w; o.z += f.d[1] * w; W += w; } const e = inPoly(b.poly, x, z) ? polyDist(b.poly, x, z) : 0; let k = b.speed / W * (.12 + .88 * smooth(.1, 2.4, e)); if (b.fall) k *= 1 + 1.6 * smooth(b.fall.x - 7, b.fall.x, x); o.x *= k; o.z *= k; return o;
  }
  surface(b) {
    const S = .5, nx = Math.ceil((b.bb[2] - b.bb[0]) / S), nz = Math.ceil((b.bb[3] - b.bb[1]) / S), id = new Int32Array((nx + 1) * (nz + 1)).fill(-1), P = [], E = [], Fl = [], A = [], F = [], I = [], pr = this.g.probes;
    const vert = (i, j) => { const k = j * (nx + 1) + i; if (id[k] >= 0) return id[k]; let x = b.bb[0] + i * S; const z = b.bb[1] + j * S; if (b.fall) x = Math.min(x, b.fall.x + .25); id[k] = P.length / 3; P.push(x, b.y, z); const e = inPoly(b.poly, x, z) ? polyDist(b.poly, x, z) : 0; E.push(e); const f = this.flow(x, z, b); Fl.push(f.x, f.z); const c = pr.cube(x, b.y + .5, z, null); A.push(c.A[2].x, c.A[2].y, c.A[2].z); F.push(c.F[2].x, c.F[2].y, c.F[2].z); return id[k]; };
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = b.bb[0] + (i + .5) * S, z = b.bb[1] + (j + .5) * S; if (b.fall && x > b.fall.x + .3) continue; if (!this.inside(b, x, z, 1.1)) continue; const a = vert(i, j), c = vert(i + 1, j), d = vert(i + 1, j + 1), e = vert(i, j + 1); I.push(a, e, d, a, d, c); }
    if (!I.length) return; const g = new THREE.BufferGeometry(), at = (n, a, s) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, s)); at('position', P, 3); at('aEdge', E, 1); at('aFlow', Fl, 2); at('aA', A, 3); at('aF', F, 3); g.setIndex(I); const M = this.g.mats;
    b.mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { ...U, map: { value: M.mapOf('water_river') }, foam: { value: M.mapOf('foam') }, uDeep: { value: new THREE.Vector3(.012, .035, .036) } }, transparent: true, depthWrite: false }); b.mesh = new THREE.Mesh(g, b.mat); b.mesh.frustumCulled = false; b.mesh.renderOrder = 1; b.mesh.matrixAutoUpdate = false; this.g.scene.add(b.mesh); b.area = b.id;
  }
  waterfall(b) {
    const x = b.fall.x, zs = []; for (let z = b.bb[1]; z < b.bb[3]; z += .2) if (inPoly(b.poly, x - .2, z)) zs.push(z); if (!zs.length) return; const z0 = Math.min(...zs) - .3, z1 = Math.max(...zs) + .3, drop = b.fall.drop || (b.fall.top !== undefined ? b.fall.top - b.fall.bottom : 9), M = this.g.mats; b.fall.z0 = z0; b.fall.z1 = z1; b.fall.drop = drop;
    const c = this.g.probes.cube(x - 1, b.y + 1, (z0 + z1) / 2, null), L = c.A[2].clone().add(c.F[2]).add(c.A[1]).multiplyScalar(.7).addScalar(.05); b.fallMesh = [];
    for (let k = 0; k < 3; k++) { const P = [], T = [], I = [], n = 14, m = Math.max(4, Math.round((z1 - z0) / .5)); for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const t = i / n, s = t * t * drop, z = z0 + (z1 - z0) * j / m, lip = .12 * Math.sin(j * 1.7 + k) + .06 * Math.sin(j * 4.1); P.push(x - .25 + k * .16 + Math.sqrt(s) * .62 + lip * (1 - t) + (t > 0 ? .05 * Math.sin(j * 2.3 + i) : 0), b.y + .03 - k * .02 - s, z); T.push(z * .7 + k * .33, s + Math.sqrt(s) * .6); } for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j; I.push(a, a + m + 1, a + m + 2, a, a + m + 2, a + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: FALL_VS, fragmentShader: FALL_FS, uniforms: { ...U, map: { value: M.mapOf('waterfall') }, foam: { value: M.mapOf('foam') }, uL: { value: L }, uSpd: { value: 1.0 + k * .45 }, uA: { value: [1, .7, .5][k] } }, transparent: true, depthWrite: false, side: THREE.DoubleSide })); mesh.frustumCulled = false; mesh.renderOrder = 2 + k; this.g.scene.add(mesh); b.fallMesh.push(mesh); }
  }
  setVisible(isVis) { for (const b of this.bodies) { const v = isVis(b.id) || !this.g.areaById.has(b.id); if (b.mesh) b.mesh.visible = v; for (const m of b.fallMesh || []) m.visible = v; b.vis = v; } }
  splash(p, vy) { const b = this.at(p.x, p.z, p.y - .5); if (!b) return; const s = clamp(-vy / 6, .15, 1.2); this.g.audio?.play(s > .5 ? 'splash_big' : 'splash_small', p, clamp(.3 + s * .7)); this.g.fx?.splash(p.x, b.y, p.z, s); this.ripple(p.x, b.y, p.z, 1 + s); }
  ripple(x, y, z, s = 1) { this.g.fx?.ripple(x, y + .03, z, s); }
  step(dt) {
    const g = this.g, p = g.player.pos; for (const b of this.bodies) if (b.fall && p.x > b.fall.x - .5 && p.y < b.y + .6 && this.inside(b, p.x, p.z) && !g.fading) { g.audio?.play('splash_big', null, 1); g.respawn(b.fall.to || 'a47', 'fall'); }
    for (const b of this.bodies) if (b.fall?.z0 !== undefined && b.vis) { this.mt = (this.mt || 0) + dt; while (this.mt > .05) { this.mt -= .05; const z = rand(b.fall.z0, b.fall.z1), low = Math.random() < .5; g.fx?.spray(b.fall.x + rand(.2, low ? 4 : 1.2), b.y - (low ? b.fall.drop * .9 : rand(0, 2)), z, low ? 1.6 : .8); } }
  }
}
