// Title, pause page, crosshair, area names. Settings stay in localStorage when the browser lets us.
import { rng, clamp } from './util.js';
const $ = id => document.getElementById(id);
// ---------------------------------------------------------------- the lettering: own strokes, drawn with a slanted nib
const GL = {
  T: [5.4, [[0, 7.2], [1.1, 8.1], [3.6, 7.6], [6, 8.3]], [[3, 7.8], [2.6, 4.4], [2.8, 1.2], [4, .1], [5.1, .7]]], h: [4.8, [[.3, 8.5], [.95, 7.7], [.9, 3.5], [.9, 0]], [[.9, 3.9], [2.3, 5.2], [3.5, 4.3], [3.4, 1.6], [3.9, .1], [4.8, .6]]], e: [4.2, [[.7, 2.8], [3.5, 3.3], [3.1, 4.8], [1.8, 5.1], [.5, 3.6], [.6, 1.4], [1.8, .1], [3.2, .4], [4, 1.3]]],
  H: [6.2, [[.1, 8.6], [1, 7.8], [.8, 4], [.9, 0], [.1, -.9]], [[4.8, 8.4], [4.6, 4.4], [4.8, 1.2], [6, 0]], [[.8, 3.9], [2.6, 4.7], [4.7, 4]]], o: [4.4, [[2.1, 5.2], [.6, 4], [.4, 1.7], [1.9, 0], [3.6, 1], [3.8, 3.4], [2.1, 5.2]]], l: [2.4, [[.3, 8.5], [1, 7.6], [.85, 3], [1, .7], [1.7, .1], [2.5, .7]]], i: [2.3, [[.2, 4.9], [.95, 4.7], [.9, 1.4], [1.5, .1], [2.4, .7]], [[.8, 6.7], [1.3, 7.1]]], n: [4.8, [[.1, 4.9], [.95, 4.5], [.9, 0]], [[.9, 3.7], [2.3, 5.2], [3.5, 4.3], [3.4, 1.5], [3.9, .1], [4.8, .6]]],
  t: [3, [[1.2, 7], [1.05, 3], [1.1, 1], [1.9, .1], [2.9, .8]], [[0, 4.8], [1.2, 5.1], [2.7, 4.9]]], O: [7, [[3.5, 8.2], [1.1, 6.6], [.5, 3.4], [2.3, .3], [5, .6], [6.4, 3.6], [5.6, 6.9], [3.5, 8.2]]], a: [4.7, [[.7, 4.4], [2.1, 5.2], [3.4, 4.2], [3.3, 1.4], [3.9, .1], [4.7, .6]], [[3.3, 2.9], [1.6, 3], [.5, 1.7], [1.1, .2], [2.4, .3], [3.3, 1.5]]], k: [5, [[.3, 8.5], [1, 7.7], [.85, 3], [.9, 0]], [[3.8, 5.2], [2.5, 3.8], [1, 2.8]], [[1.8, 3.3], [2.9, 1.5], [4.2, .1], [5.2, .8]]], ' ': [2.4],
};
function curve(p, n = 60) { const P = [p[0], ...p, p[p.length - 1]], o = [], k = P.length - 3; for (let i = 0; i <= n; i++) { const t = i / n * (k - 1e-6), j = t | 0, f = t - j, [a, b, c, d] = P.slice(j, j + 4); o.push([0, 1].map(q => .5 * (2 * b[q] + (c[q] - a[q]) * f + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * f * f + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * f * f * f))); } return o; }
export function lettering(cv) {
  const W = 1640, H = 1000; cv.width = W; cv.height = H; const x = cv.getContext('2d'), r = rng(20); const ink = document.createElement('canvas'); ink.width = W; ink.height = H; const g = ink.getContext('2d'); g.fillStyle = '#fff';
  const nib = (X, Y, s) => { g.save(); g.translate(X, Y); g.rotate(-.62); g.beginPath(); g.ellipse(0, 0, s * .60, s * .155, 0, 0, 7); g.fill(); g.restore(); };
  const root = (X, Y, a, len, w, d = 0) => { let px = X, py = Y, n = Math.round(len / 5); for (let i = 0; i < n; i++) { const t = i / n; a += (r() - .5) * .34 + (1.57 - a) * .035; px += Math.cos(a) * 5; py += Math.sin(a) * 5; g.beginPath(); g.arc(px, py, Math.max(.7, w * Math.pow(1 - t, .8)), 0, 7); g.fill(); if (d < 2 && r() < .05 && i > 4) root(px, py, a + (r() < .5 ? -1 : 1) * (.5 + r() * .6), len * (1 - t) * .6, w * (1 - t) * .7, d + 1); } };
  const word = (t, X, Y, s, roots) => { for (const ch of t) { const [adv, ...st] = GL[ch]; for (const p of st) { const c = curve(p, 170); for (const q of c) nib(X + q[0] * s, Y - q[1] * s, s); } if (roots.includes(ch)) for (const p of st.slice(0, 2)) { const e = p.reduce((m, q) => q[1] < m[1] ? q : m); for (let i = 0; i < 3; i++) root(X + (e[0] + (r() - .5) * .5) * s, Y - e[1] * s, 1.2 + r() * .9, s * (1.6 + r() * 3.2), s * .10); } X += adv * s * 1.03; } return X; };
  word('The', 40, 262, 27, ''); let q = word('Hole', 250, 392, 46, 'Hl'); word('in the', 118, 566, 27, ''); word('Oak', 520, 760, 58, 'Ok');
  // a hollow with rings inside the big O
  const cx = 520 + 3.45 * 58, cy = 760 - 4.2 * 58; for (let i = 0; i < 3; i++) { g.lineWidth = 2.4 - i * .5; g.strokeStyle = 'rgba(255,255,255,.55)'; g.beginPath(); for (let a = 0; a <= 6.4; a += .1) { const R = (1.72 - i * .36) * 58 * (1 + .05 * Math.sin(a * 3 + i) + .03 * Math.sin(a * 7)); a ? g.lineTo(cx + Math.cos(a) * R * .82, cy + Math.sin(a) * R * 1.18) : g.moveTo(cx + R * .82, cy); } g.stroke(); }
  g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 5200; i++) { g.globalAlpha = .1 + r() * .5; g.beginPath(); g.ellipse(r() * W, r() * H, .6 + r() * 3.2, .5 + r() * 1.1, -.6 + r() * .5, 0, 7); g.fill(); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-in'; const f = g.createLinearGradient(0, 80, 0, H); f.addColorStop(0, '#f6e7c4'); f.addColorStop(.45, '#e2b878'); f.addColorStop(.72, '#b06c31'); f.addColorStop(1, '#4a2a13'); g.fillStyle = f; g.fillRect(0, 0, W, H);
  x.clearRect(0, 0, W, H); x.shadowColor = 'rgba(0,0,0,.85)'; x.shadowBlur = 26; x.shadowOffsetY = 6; x.drawImage(ink, 0, 0); x.shadowColor = 'transparent'; x.drawImage(ink, 0, 0);
}
export const DEFAULTS = { q: '480', bright: 1, sens: 1, fov: 64, vol: .8, bob: 1 };
export class UI {
  constructor(game) { this.g = game; this.s = { ...DEFAULTS }; try { Object.assign(this.s, JSON.parse(localStorage.getItem('hole-in-the-oak') || '{}')); } catch { } game.settings = this.s; try { lettering($('logo')); } catch { } $('title').classList.add('solid'); }
  progress(p) { $('bar').firstElementChild.style.width = clamp(p.done / p.total) * 100 + '%'; $('what').textContent = p.label ? `Loading ${p.label}` : ''; }
  loaded() { $('load').hidden = true; $('enter').hidden = false; $('keys').hidden = false; $('title').classList.remove('solid'); }
  bind() {
    const g = this.g, s = this.s, save = () => { try { localStorage.setItem('hole-in-the-oak', JSON.stringify(s)); } catch { } }; $('title').onclick = () => { if (g.loaded) g.enter(); }; $('resume').onclick = () => g.resume(); $('full').onclick = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.().catch(() => { });
    for (const k of ['q', 'bright', 'sens', 'fov', 'vol', 'bob']) { const e = $('s_' + k); e.value = s[k]; e.oninput = () => { s[k] = k === 'q' ? e.value : +e.value; g.applySettings(); save(); }; }
    const box = $('areas'); for (const a of [...g.world.areas].filter(a => a.num != null || a.zone === 'forest').sort((a, b) => (a.num || 0) - (b.num || 0))) { const b = document.createElement('button'), i = document.createElement('i'); i.textContent = a.num || ''; b.append(i, a.name || a.id); b.onclick = () => { g.teleport(a.id); g.resume(); }; box.append(b); }
  }
  hideTitle() { $('title').classList.add('off'); setTimeout(() => $('title').hidden = true, 900); $('hud').hidden = !!this.g.noui; }
  menu(on) { $('menu').hidden = !on; }
  hint(t, sec = 2.4) { const h = $('hint'); h.textContent = t; h.classList.add('on'); clearTimeout(this.ht); this.ht = setTimeout(() => h.classList.remove('on'), sec * 1000); }
  place(a) { if (!a?.name || a.num == null && a.zone !== 'forest') return; const p = $('place'); p.classList.remove('on'); clearTimeout(this.pt); clearTimeout(this.pu); this.pu = setTimeout(() => { p.firstElementChild.textContent = a.num || ''; p.lastElementChild.textContent = a.name; p.classList.add('on'); this.pt = setTimeout(() => p.classList.remove('on'), 4200); }, 350); }
  aim(t, held) { const k = held ? 'hold' : t ? t.label : ''; if (k === this.ak) return; this.ak = k; $('dot').className = held ? 'hold' : t ? 'on' : ''; const a = $('act'); a.textContent = ''; const add = (key, txt) => { const b = document.createElement('kbd'); b.textContent = key; a.append(b, txt); }; if (held) add('Right mouse', 'throw'); else if (t) for (const [key, txt] of t.acts || []) add(key, txt); }
  oops(t) { const o = $('oops'); o.hidden = false; o.textContent = t; }
}
