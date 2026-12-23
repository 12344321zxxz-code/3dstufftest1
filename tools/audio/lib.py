"""Sound synthesis kit. Mono float arrays at 32 kHz.
Loops are built on CIRCULAR buffers (events wrap, noise is FFT-shaped, filters and reverb are circular), so they are seamless by construction."""
import os, subprocess, zlib, functools
import numpy as np
from scipy import signal as sg
from scipy.fft import rfft, irfft, next_fast_len
SR = 32000
SRC = os.environ.get('AUDIO_SRC', '/home/claude/scratch/audio/src')
db = lambda d: 10 ** (d / 20)

def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))

# ---------- sources ----------
@functools.lru_cache(None)
def _dec(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(np.float64); return x - x.mean()
def rec(name, speed=1.0, trim=True):
    """recorded CC0 source, peak 1, optional varispeed (speed<1 = lower and longer)"""
    x = _dec(f'{SRC}/{name}.ogg'); x = x / np.abs(x).max()
    if trim and len(x) < SR * 9:
        i = np.argmax(np.abs(x) > .02); x = x[max(0, i - 40):]; j = len(x) - np.argmax(np.abs(x[::-1]) > .003); x = x[:j].copy(); f = min(200, len(x)); x[-f:] *= np.linspace(1, 0, f)
    return vari(x, speed) if speed != 1 else x.copy()
def vari(x, speed):
    n = int(len(x) / speed); 
    if speed > 1.02: x = lp(x, SR / 2 / speed * .95, 6)
    u = sg.resample_poly(x, 4, 1); return np.interp(np.arange(n) * speed * 4, np.arange(len(u)), u)

# ---------- basics ----------
def T(d): return np.arange(int(round(d * SR))) / SR
def buf(d): return np.zeros(int(round(d * SR)))
def period(d): return int(round(d * SR / 1152)) * 1152          # whole mp3 frames: the codec then treats both sides of the seam alike
def add(b, x, t=0., g=1.):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(b) - i)
    if n > 0: b[i:i + n] += g * x[:n]
    return b
def cadd(b, x, t=0., g=1.):
    """add with wrap-around"""
    N = len(b); i = int(t * SR) % N; k = 0
    while k < len(x):
        n = min(len(x) - k, N - i); b[i:i + n] += g * x[k:k + n]; k += n; i = 0
    return b
def norm(x, peak=1.): return x * (peak / (np.abs(x).max() + 1e-12))
def nrms(x, r=.1): return x * (r / (np.sqrt((x ** 2).mean()) + 1e-12))
def fade(x, a=.002, b=.01):
    x = x.copy(); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); na = min(na, len(x)); nb = min(nb, len(x))
    x[:na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2; x[-nb:] *= np.cos(np.linspace(0, np.pi / 2, nb)) ** 2; return x
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, min(f, SR * .49), 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sg.sosfilt(sg.butter(o, [a, min(b, SR * .49)], 'band', fs=SR, output='sos'), x)
def eq(x, f, g, q=1.):
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / q; c = np.cos(w)
    b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A]); return sg.lfilter(b / a[0], a / a[0], x)
def sat(x, d=1.5): return np.tanh(x * d) / np.tanh(d)
def white(r, n): return r.standard_normal(int(n))
def env_exp(d, t60, a=.0005):
    t = T(d); return np.minimum(1, t / a) * np.exp(-6.9 * t / t60)

def plus(a, b, g=1.):
    """sum of two sounds of different length"""
    o = np.zeros(max(len(a), len(b))); o[:len(a)] += a; o[:len(b)] += g * b; return o

# ---------- modal ----------
def modes(r, f, t60, a, dur=None):
    f, t60, a = map(np.asarray, (f, t60, a)); k = (f < SR * .47) & (f > 25); f, t60, a = f[k], t60[k], a[k]
    dur = dur or min(4., t60.max() * 1.15); t = T(dur); out = np.zeros(len(t))
    for fi, ti, ai in zip(f, t60, a):
        n = min(len(t), int(ti * 1.3 * SR)); out[:n] += ai * np.exp(-6.9 * t[:n] / ti) * np.sin(2 * np.pi * fi * t[:n] + r.uniform(-.4, .4))
    return out
def strike(r, body, contact=.0008, noise=.25, nd=.004):
    """excite a modal body with a contact pulse + a little noise"""
    n = max(3, int(contact * SR)); p = np.sin(np.pi * (np.arange(n) + .5) / n) ** 1.5; p /= p.sum()
    y = sg.fftconvolve(body, p)
    if noise: m = int(nd * SR * 5); z = white(r, m) * np.exp(-np.arange(m) / (nd * SR)); y = add(y, hp(z, 400), 0, noise * np.abs(y).max() / 3)
    return y
RAT = dict(glass=[1, 1.007, 2.32, 2.34, 4.25, 4.29, 6.63, 9.38], ceramic=[1, 1.47, 2.09, 2.56, 3.3, 4.1, 5.2, 6.4, 7.7],
  wood=[1, 1.62, 2.57, 3.4, 4.9, 6.3, 8.1], bone=[1, 2.2, 2.9, 4.3, 5.9, 7.7], stone=[1, 1.31, 1.83, 2.47, 3.2, 4.4, 5.6],
  bar=[1, 2.756, 5.404, 8.933, 13.34], plate=[1, 1.49, 2.08, 2.44, 2.91, 3.54, 4.02, 4.61, 5.33, 6.05, 6.9, 7.8, 8.9, 10.1], bell=[.5, 1, 1.183, 1.506, 2., 2.514, 2.662, 3.011, 4.166, 5.433, 6.8])
def body(r, kind, f0, t60, tilt=.8, damp=.7, spread=.03, dur=None, rnd=.7):
    q = np.array(RAT[kind]); f = f0 * q * (1 + r.normal(0, spread, len(q))); a = q ** -tilt * (1 - rnd + rnd * r.random(len(q)) * 1.6)
    if kind == 'glass': a[[1, 3, 5]] *= .3          # split pair of a not quite round glass: slight beating only
    return modes(r, f, t60 * q ** -damp, a, dur)

# ---------- noise / grains ----------
def shaped(r, n, fn, circ=True):
    """noise with magnitude response fn(f); periodic in n"""
    n = int(n); f = np.fft.rfftfreq(n, 1 / SR); m = fn(np.maximum(f, 1)); z = m * np.exp(2j * np.pi * r.random(len(f))) * np.sqrt(-np.log(r.random(len(f)) + 1e-12)); z[0] = 0
    x = irfft(z, n); return x / (x.std() + 1e-12)
def bell_(f, c, w): return np.exp(-.5 * (np.log2(f / c) / w) ** 2)     # log-gaussian band, w octaves
def grains(r, dur, n, f=(1500, 7000), d=(.002, .012), amp=1., tdist=None, circ=False, q=1.2, tilt=0.):
    """n noisy band-limited particles (grit, crunch, rustle)"""
    b = buf(dur); N = len(b); bank = []
    for i in range(24):
        fc = np.exp(r.uniform(np.log(f[0]), np.log(f[1]))); L = int(np.exp(r.uniform(np.log(d[0]), np.log(d[1]))) * SR * 3); L = max(L, 24)
        z = white(r, L + 64); z = bp(z, fc / 2 ** (.5 / q), min(fc * 2 ** (.5 / q), 15000), 1)[64 // 2:64 // 2 + L]; e = np.exp(-np.arange(L) / (L / 5)); e[:6] *= np.linspace(0, 1, 6); bank.append(norm(z * e) * (fc / f[0]) ** tilt)
    ts = (tdist(r, n) if tdist else r.random(n) * dur); am = amp * r.pareto(2.2, n).clip(0, 6) / 2
    for t, a in zip(ts, am): (cadd if circ else add)(b, bank[r.integers(24)], max(t, 0), a * r.choice((-1, 1)))
    return b
def bubble(r, rad, rise=.1, g=1.):
    """van den Doel bubble: radius in m"""
    f0 = 3. / rad; d = .13 / rad + .0072 * rad ** -1.5; L = min(.25, 5.5 / d); t = T(L); s = rise * d; f = f0 * (1 + s * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-d * t) * g; k = min(20, len(x)); x[:k] *= np.linspace(0, 1, k); return x
def bubbles(r, dur, n, rad=(.0008, .008), circ=True, tdist=None, alpha=1.3, rise=.1, prise=.35, pw=1.8):
    """river/splash field; power-law radii"""
    b = buf(dur); lo, hi = rad; u = r.random(n); k = 1 - pw; rs = (lo ** k + u * (hi ** k - lo ** k)) ** (1 / k); ts = tdist(r, n) if tdist else r.random(n) * dur
    for R, t in zip(rs, ts):
        if 3 / R > 14000: continue
        x = bubble(r, R, rise * r.exponential(1) if r.random() < prise else 0, (R / hi) ** alpha * r.random() ** 2); (cadd if circ else add)(b, x, t)
    return b

# ---------- circular tools for loops ----------
def cfilt(x, fn):
    f = np.fft.rfftfreq(len(x), 1 / SR); return irfft(rfft(x) * fn(np.maximum(f, 1)), len(x))
def clp(x, fc, o=2): return cfilt(x, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * o)))
def chp(x, fc, o=2): return cfilt(x, lambda f: 1 / np.sqrt(1 + (fc / f) ** (2 * o)))
def cconv(x, h):
    N = len(x); b = np.zeros(N); 
    for i in range(0, len(h), N): s = h[i:i + N]; b[:len(s)] += s
    return irfft(rfft(x) * rfft(b), N)
def slow(r, n, per, lo=0., hi=1., p=1.):
    """periodic random control signal, 'per' = seconds of the shortest wiggle"""
    n = int(n); D = n / SR; K = max(1, int(D / per)); t = np.linspace(0, 2 * np.pi, 4096, endpoint=False); y = np.zeros(4096)
    for k in range(1, K + 1): y += r.normal() / np.sqrt(k ** .6) * np.cos(k * t + r.uniform(0, 7))
    y = (y - y.min()) / (y.max() - y.min()); y = lo + (hi - lo) * y ** p
    return np.interp(np.arange(n) / n * 4096, np.arange(4097), np.append(y, y[0]))
def cloop(x, dur, start=0., xf=1.5):
    """cut a periodic loop of dur seconds out of a recording by an equal-power crossfade"""
    n, m, s = int(round(dur * SR)), int(xf * SR), int(start * SR); assert s + n + m <= len(x), (len(x) / SR, start, dur, xf)
    y = x[s:s + n].copy(); w = np.linspace(0, np.pi / 2, m); y[:m] = y[:m] * np.sin(w) + x[s + n:s + n + m] * np.cos(w); return y
def cstretch(r, x, dur, win=.35, a=0., b=1., pitch=1.):
    """PaulStretch into a circular buffer of dur seconds: slow smear of a recording's spectrum, seamless"""
    if pitch != 1: x = vari(x, pitch)
    N = int(round(dur * SR)); W = int(win * SR) // 2 * 2; hop = W // 4; G = int(round(N / hop)); w = np.hanning(W + 1)[:W]; out = np.zeros(N); lo, hi = a * len(x), b * len(x); 
    x = np.pad(x, (W, W))
    for g in range(G):
        u = g / G; u = 1 - abs(2 * u - 1)          # travel there and back so the ends meet
        p = int(lo + u * (hi - lo) + W / 2); s = x[p:p + W] * w; S = np.abs(rfft(s)); y = irfft(S * np.exp(2j * np.pi * r.random(len(S))), W) * w
        cadd(out, y, g * N / G / SR)
    return out / (out.std() + 1e-12)
def cwarp(x, depth):
    """periodic vibrato/wow: depth = periodic offset in seconds"""
    N = len(x); p = np.arange(N) + depth * SR; return np.interp(p % N, np.arange(N + 1), np.append(x, x[0]))

# ---------- rooms ----------
def ir(r, t60=1.2, pre=.008, bright=3500, low=1.15, dens=1., size=1.):
    """synthetic room: sparse early reflections, then noise with frequency dependent decay"""
    n = int(t60 * 1.1 * SR); t = np.arange(n) / SR; out = np.zeros(n); edges = [40, 160, 400, 900, 2000, 4200, 8000]; z = white(r, n)
    for i in range(6):
        fc = np.sqrt(edges[i] * edges[i + 1]); tt = t60 * (low if fc < 400 else 1) / (1 + (fc / bright) ** 1.4); out += bp(z, edges[i], edges[i + 1], 1) * np.exp(-6.9 * t / tt) * (1 / (1 + (fc / bright) ** 1.2))
    out *= np.minimum(1, t / (.012 * size + .001)); e = np.zeros(n)
    for k in range(int(9 * dens)):
        d = size * r.uniform(.004, .05); i = int(d * SR); 
        if i < n: e[i] += r.choice((-1, 1)) * .8 / (1 + d * 40)
    out = out / np.sqrt((out ** 2).sum()) + lp(e, bright, 1) * .35; return np.concatenate([np.zeros(int(pre * SR)), out])
def room(r, x, wet=.15, t60=.5, tail=None, **k):
    h = ir(r, t60, **k); y = sg.fftconvolve(x, h); n = int(len(x) + (tail if tail is not None else t60 * .8) * SR); y = y[:n]; o = np.zeros(max(n, len(x))); o[:len(x)] += x; o[:len(y)] += wet * y; return o
def croom(r, x, wet=.3, t60=2., dry=1., **k): return dry * x + wet * cconv(x, ir(r, t60, **k))

# ---------- stick-slip (creaks, grinding) ----------
def creak(r, dur, f, jitter=.12, amp=None, rough=.4, f0=310, t60=.05, kind='wood', contact=.0004, tilt=.3):
    """relaxation oscillator through a resonating body; f = slip rate curve (array or const)"""
    n = int(dur * SR); f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f) if np.ndim(f) else np.full(n, float(f)); j = np.interp(np.arange(n), np.arange(0, n + 400, 400), 1 + jitter * r.normal(0, 1, len(np.arange(0, n + 400, 400)))).clip(.3, 3)
    ph = np.cumsum(f * j / SR); k = np.flatnonzero(np.diff(np.floor(ph)) > 0); e = np.zeros(n); e[k] = 1 + rough * r.normal(0, 1, len(k))
    if amp is not None: e *= np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(amp)), amp)
    h = strike(r, body(r, kind, f0, t60, tilt, .5, .06) + .6 * body(r, kind, f0 * 2.7, t60 * .6, tilt, .5, .06, dur=min(4., t60 * 1.15)) , contact, 0); return sg.fftconvolve(e, h)[:n + int(.1 * SR)]

# ---------- output ----------
def lufs(x):
    """K-weighted, ungated-ish loudness"""
    y = hp(x, 38, 2); y = y + .585 * hp(y, 1500, 1) ; b = int(.4 * SR); 
    if len(y) <= b: return -.691 + 10 * np.log10((y ** 2).sum() / b + 1e-12)
    p = np.convolve(y ** 2, np.ones(b) / b, 'valid')[::b // 4]; p = p[p > 1e-7]; 
    if len(p) == 0: return -70.
    m = p[p > p.mean() * .1].mean(); return -.691 + 10 * np.log10(m)
def lofi(r, x, bits=14): q = 2. ** -(bits - 1); return np.round(x / q + r.random(len(x)) - r.random(len(x))) * q
def finish(r, x, peak=-3., drive=1.0, low=28, high=13500, tail=.02, head=.0008):
    """one-shot: DC out, gentle tape saturation, lofi, trim, peak"""
    x = hp(x, low, 2); x = lp(x, high, 2); x = norm(x); 
    if drive > 1: x = sat(x, drive)
    k = np.flatnonzero(np.abs(x) > .0025); x = x[max(0, k[0] - 16):min(len(x), k[-1] + int(.02 * SR))]; x = fade(x, head, max(tail, min(.08, len(x) / SR * .12))); x = norm(x, db(peak)); return lofi(r, x)
