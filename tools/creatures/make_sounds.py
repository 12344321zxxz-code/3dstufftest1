"""python3 tools/creatures/make_sounds.py [filter...]   creature voices + gore -> assets/creatures/snd/*.mp3, assets/creatures/sounds.json
Speech: piper-tts with the LibriTTS voice (904 speakers), then pitch / formant / character processing. All lines are ours.
Everything else: synthesis kit of tools/audio (lib.py), CC0 transients in AUDIO_SRC. TTS takes are cached in VOICE_DIR/cache (the net is not deterministic: the cache is the master take).
`filter` = prefixes of file names; without it everything missing is rendered (FORCE=1 renders all again). `check` prints the measurements."""
import sys, os, json, hashlib, subprocess, warnings
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(k, '1')
warnings.filterwarnings('ignore')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); sys.path.insert(0, ROOT + '/tools/audio')
from lib import *
from lib import _dec
OUT = ROOT + '/assets/creatures/snd'; VD = os.environ.get('VOICE_DIR', '/home/claude/scratch/voice')
K = lambda n, s=1.: rec('kenney/' + n, s)
V = lambda n, s=1.: rec('vl/' + n, s)
FILES, CRE, GORE = {}, {}, {}                 # file -> (fn(r), lufs), creature -> clips, gore set -> files
L_SAY, L_IDLE, L_HIT = -18.5, -22., -17.5

# ================= small parts =================
def thud(r, f=70, t60=.18, drop=.35, d=None):
    t = T(d or t60 * 1.2); return np.sin(2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t / .025))) / SR) * np.exp(-6.9 * t / t60) * np.minimum(1, t / .003)
def puff(r, dur, lo, hi, a=.01, dec=.08):
    t = T(dur); return norm(bp(white(r, len(t)), lo, hi, 1) * np.minimum(1, t / a) * np.exp(-t / dec))
def crv(n, *p):
    """curve through the points p, n samples"""
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(p)), p)
def wob(r, n, per, lo=0., hi=1.):
    """smooth random signal, new value every per seconds"""
    m = int(n / SR / per) + 3; return np.interp(np.arange(n) / SR / per, np.arange(m), r.uniform(lo, hi, m))
def cat(*xs, gap=.03):
    o = []; 
    for x in xs: o += [fade(x, .003, .012), np.zeros(int(gap * SR))]
    return np.concatenate(o)
def mix(d, *ev):
    b = buf(d)
    for t, x, g in ev: add(b, x, t, g)
    return b
def snaps(r, dur, r0, r1, f0, f1, d=.004, amp=(1, 1)):
    """fibres giving way: noise ticks, rate r0->r1 per second, colour f0->f1"""
    b = buf(dur); t = 0.
    while t < dur - .02:
        u = t / dur; fc = f0 * (f1 / f0) ** u * r.uniform(.6, 1.6); n = int(d * SR * r.uniform(1.5, 6)); z = bp(white(r, n + 32), fc * .6, min(fc * 1.7, 14000), 1)[32:] * np.exp(-np.arange(n) / (n / 4)); add(b, z, t, r.pareto(2.5) ** .5 * (amp[0] + (amp[1] - amp[0]) * u)); t += r.exponential(1 / (r0 + (r1 - r0) * u))
    return norm(b)
def squelch(r, dur, lo=350, hi=3200, rate=26, seed=.5):
    """wet flesh moving: band of noise opening and closing like lips + bubbles"""
    n = int(dur * SR); a = wob(r, n, 1 / rate) ** 2.5; t = np.arange(n) / SR; z = white(r, n); x = bp(z, lo, lo * 2.2, 1) * a + .6 * bp(z, lo * 2.2, hi, 1) * np.roll(a, int(.006 * SR)) ** 1.5
    x *= np.minimum(1, t / .008) * crv(n, 1, .8, .4, 0); return plus(norm(x), norm(bubbles(r, dur, int(160 * dur) + 8, (.0007, .0045), False, None, .9, .25, .6)), seed)
def tear(r, dur, f0=2600, f1=900):
    x = snaps(r, dur, 90, 420, f0, f1, .003, (.5, 1.)); n = len(x); z = bp(white(r, n), 500, 4200, 1) * wob(r, n, .009) ** 2; return norm(plus(x, norm(z) * crv(n, .15, .5, 1, .1), .55)) * crv(n, .7, 1, 1, 0)
def crack(r, f=650, n=3, spread=.02, body_='bone'):
    b = buf(.3); t = 0.
    for i in range(n): add(b, strike(r, body(r, body_, f * r.uniform(.75, 1.35), .035, .3), .0003, 1.1, .002), t, r.uniform(.5, 1)); t += r.exponential(spread)
    return norm(plus(b, puff(r, .05, 1500, 9000, .0004, .006), .5))
def shk(r, d=.09, lo=2500, hi=11000): return puff(r, d, lo, hi, .002, d / 4)
def ring(r, f, t60, kind='bar', tilt=.45): return strike(r, body(r, kind, f, t60, tilt, .45, .015, rnd=.8), .0003, .3)
def swish(r, d, f0, f1, f2, q=.8, p=2.):
    """moving air: resonance sweeps f0->f1->f2, loud in the middle"""
    n = int(d * SR); f = crv(n, f0, f1, f2); z = white(r, n); o = np.zeros(n); H = 256; w = np.hanning(2 * H + 1)[:-1]
    for i in range(0, n - 2 * H, H): fc = f[i + H]; o[i:i + 2 * H] += w * bp(z[max(0, i - 400):i + 2 * H], fc / 2 ** (q / 2), min(fc * 2 ** (q / 2), 15000), 1)[-2 * H:]
    return norm(o * np.sin(np.linspace(0, np.pi, n)) ** p)
def drops(r, dur, n, m=.12, rad=(.0008, .003)): return norm(plus(bubbles(r, dur, n, rad, False, lambda r_, k: r_.exponential(m, k).clip(0, dur - .1), .8, .25, .6), grains(r, dur, n // 2, (1200, 6000), (.001, .004), .3, lambda r_, k: r_.exponential(m, k).clip(0, dur - .05)), .5))
def metal_hit(r, f, t60, g=.5): return norm(plus(plus(ring(r, f, t60), ring(r, f * 1.71, t60 * .7, 'plate'), .6), K('impactMetal_medium_00%d' % r.integers(5), 1.2), g))

# ================= gore and combat =================
def gore(name, n, lu=L_HIT):
    def d(f):
        fs = [f'{name}_{i + 1}' if n > 1 else name for i in range(n)]; GORE[name] = fs
        for i, k in enumerate(fs): FILES[k] = (lambda r, i=i: f(r, i), lu)
        return f
    return d
@gore('blade_flesh', 4)
def _(r, i): return mix(.62, (0, shk(r, .08), .35), (0, K('chop', r.uniform(.8, 1.1)), .55), (.006, K('knifeSlice2' if i % 2 else 'knifeSlice', r.uniform(1.1, 1.4)), .3), (0, thud(r, r.uniform(85, 115), .12), .6), (.018, squelch(r, r.uniform(.28, .42)), .55), (.03, tear(r, .14, 3200, 1500), .22), (.05, drops(r, .5, 26), .2))
@gore('blade_bone', 3)
def _(r, i): return mix(.6, (0, shk(r, .06), .3), (0, crack(r, r.uniform(520, 800), 3, .012), .75), (0, K('chop', .85), .6), (0, K('impactWood_medium_00%d' % i, 1.25), .35), (.004, ring(r, r.uniform(2100, 2900), .16), .10), (.02, squelch(r, .22), .28), (.03, grains(r, .3, 40, (1500, 7000), (.001, .004), .3, lambda r, n: r.exponential(.04, n)), .3))
@gore('blade_wood', 2)
def _(r, i): return mix(.6, (0, K('chop', .72), .8), (0, strike(r, body(r, 'wood', r.uniform(170, 230), .13, .7), .0015, .3), .6), (0, K('impactPlank_medium_00%d' % i, .95), .4), (.008, snaps(r, .18, 140, 40, 2600, 1400, .003, (1, .2)), .3), (.05, creak(r, .14, [220, 90], .2, [0, 1, 0], f0=420), .05))
@gore('blade_chitin', 2)
def _(r, i): return mix(.6, (0, crack(r, r.uniform(1500, 1900), 4, .008, 'ceramic'), .7), (0, K('chop', 1.3), .5), (.0, thud(r, 130, .07), .4), (.012, snaps(r, .16, 260, 60, 5200, 2600, .002, (1, .3)), .45), (.03, squelch(r, .3, 500, 4200, 34), .4))
@gore('blunt_flesh', 3)
def _(r, i): return mix(.55, (0, K('impactPunch_heavy_00%d' % i, r.uniform(.8, .95)), .8), (0, thud(r, r.uniform(58, 74), .2, .6), .8), (.004, lp(K('impactSoft_heavy_00%d' % i, .9), 1200), .5), (.012, squelch(r, .2, 260, 1800, 22), .28), (.0, puff(r, .05, 500, 3000, .001, .012), .25))
@gore('stab', 2)
def _(r, i): return mix(.65, (0, shk(r, .11, 1800, 8000), .5), (.012, thud(r, 105, .09), .55), (.01, K('knifeSlice', .85), .35), (.02, squelch(r, .16, 420, 2600, 30), .7), (.24 + .05 * i, norm(squelch(r, .24, 600, 3800, 24)[::-1]), .4), (.46, drops(r, .18, 10), .15))
@gore('sever', 3, -16.5)
def _(r, i): return mix(1.15, (0, shk(r, .09), .45), (0, K('chop', .75), .8), (0, thud(r, 72, .2, .6), .7), (.016, crack(r, r.uniform(430, 560), 4, .014), .8), (.03, K('mobs_mc_skeleton_hurt', 1) if 0 else crack(r, 900, 2, .02), .3), (.05, tear(r, r.uniform(.26, .4)), .6), (.09, squelch(r, .5), .6), (.16, K('dropLeather', .8), .18), (.25, swish(r, .3, 700, 1800, 900), .10), (.2, drops(r, .85, 60, .25), .28))
@gore('limb_thud', 3, -18.5)
def _(r, i):
    h = lambda g: mix(.35, (0, thud(r, r.uniform(70, 95), .14), .9), (0, lp(K('impactSoft_medium_00%d' % i, .85), 1500), .6), (.004, squelch(r, .13, 400, 2400), .35 * g))
    return mix(1., (0, h(1), 1), (r.uniform(.17, .24), h(.7), .4), (r.uniform(.33, .40), h(.6), .16), (.42, squelch(r, .3, 350, 1800, 14), .10), (.05, crack(r, 700, 1), .12))
@gore('gib_splat', 4)
def _(r, i): return mix(.95, (0, V('mobs_mc_squid_flop.%d' % (i + 1), r.uniform(.6, .8)), .5), (0, V('mobs_mc_snowman_hurt.1', r.uniform(.7, .95)), .45), (0, thud(r, 80, .12), .5), (0, puff(r, .3, 500, 6000, .002, .04), .4), (.02, squelch(r, .4, 380, 3400, 30), .5), (.03, drops(r, .9, 70, .16), .45))
@gore('blood_spray', 2, -20)
def _(r, i):
    n = int(.9 * SR); p = .5 + .5 * np.sin(2 * np.pi * (2.6 + .6 * i) * np.arange(n) / SR + 1.2); z = bp(white(r, n), 1500, 9000, 1) * wob(r, n, .006, .3, 1) * p * crv(n, 0, 1, .8, .5, .2, 0); return mix(1.2, (0, norm(z), .55), (.08, drops(r, 1.05, 170, .3, (.0006, .002)), .5), (.05, grains(r, 1., 150, (2500, 9000), (.0008, .003), .3), .3))
@gore('blood_drip', 3, -25)
def _(r, i): return room(r, mix(.35, (0, bubble(r, r.uniform(.0016, .003), .3), .6), (0, puff(r, .03, 1200, 6000, .0005, .004), .3), (r.uniform(.05, .09), bubble(r, .0013, .2), .25)), .1, .3)
@gore('guts_slide', 1, -19)
def _(r, i): return mix(1.7, (0, squelch(r, 1.1, 260, 2200, 13), .7), (.1, squelch(r, .9, 500, 3000, 19), .4), (.0, tear(r, .3, 1800, 800), .25), (.75, V('mobs_mc_squid_flop.2', .55), .5), (.78, thud(r, 75, .15), .5), (1.0, V('mobs_mc_squid_flop.4', .65), .3), (.8, drops(r, .9, 60, .2), .3))
@gore('bone_snap', 3)
def _(r, i): return mix(.4, (0, crack(r, r.uniform(500, 900), 2 + i, .01), .9), (0, K('impactWood_light_00%d' % i, 1.5), .4), (0, thud(r, 120, .06), .4), (.02, snaps(r, .1, 200, 60, 4000, 2000, .002, (1, .2)), .25), (.03, squelch(r, .12), .15))
@gore('neck_snap', 1)
def _(r, i): return mix(.75, (0, K('cloth3', 1.2), .15), (.10, crack(r, 900, 3, .02), .45), (.17, crack(r, 480, 5, .009), 1.), (.17, thud(r, 95, .1), .6), (.19, squelch(r, .2, 300, 1800), .3), (.3, crack(r, 700, 2, .04), .18))
@gore('sword_swing', 3, -20)
def _(r, i): d = r.uniform(.30, .38); return mix(.5, (0, swish(r, d, 700, r.uniform(2300, 3000), 1100, .9, 2.5), .8), (.02, swish(r, d * .9, 2500, 6000, 3000, .5, 4), .22), (.06, ring(r, r.uniform(2600, 3300), .25) * .6, .035))
@gore('heavy_swing', 2, -19)
def _(r, i): return mix(.75, (0, swish(r, .6, 180, r.uniform(520, 680), 240, 1.2, 2.2), .9), (.1, swish(r, .42, 500, 1300, 600, .9, 3), .35), (.05, K('cloth2', .8), .12))
@gore('sword_clash', 3)
def _(r, i): f = [1250, 1480, 1720][i]; return room(r, mix(1.1, (0, metal_hit(r, f, .75), .7), (.003, ring(r, f * 1.32, .6), .35), (0, K('impactMetal_heavy_00%d' % i, 1.25), .35), (.05, snaps(r, .14, 300, 80, 7000, 4500, .002, (1, .2)), .10)), .1, .45, bright=5500)
@gore('block_shield', 2)
def _(r, i): return room(r, mix(.7, (0, thud(r, 82, .17, .5), .8), (0, K('impactPlank_medium_00%d' % (i + 1), .8), .6), (0, strike(r, body(r, 'wood', 160, .14, .8), .002, .2), .5), (0, ring(r, 720 + 160 * i, .22, 'plate'), .22), (.02, K('beltHandle1', .9), .1)), .1, .35)
@gore('parry_ring', 1)
def _(r, i): return room(r, mix(1.7, (0, ring(r, 2350, 1.5), .5), (0, ring(r, 3130, 1.2), .3), (0, metal_hit(r, 1700, .5), .35), (.004, swish(r, .3, 3000, 7000, 5000, .6, 1.5), .12)), .14, .7, bright=6500)
@gore('bow_draw', 1, -23)
def _(r, i): return mix(1.1, (0, creak(r, .95, [38, 60, 75, 110, 90], .2, [.2, .7, .9, 1, .3], f0=520, t60=.03), .5), (.05, K('handleSmallLeather', .8), .35), (.0, K('creak2', 1.3), .10), (.3, snaps(r, .6, 25, 50, 2500, 3500, .002), .12))
@gore('bow_shot', 1)
def _(r, i): return mix(.7, (0, V('mcl_bows_bow_shoot', .95), .5), (0, strike(r, modes(r, [148, 297, 447, 890, 1340], [.25, .2, .12, .06, .04], [1, .6, .35, .2, .12]), .001, .3), .6), (0, crack(r, 1100, 1, .01, 'wood'), .3), (.01, swish(r, .26, 1200, 4200, 2200, .7, 1.2), .3))
@gore('arrow_hit', 2)
def _(r, i): return mix(.7, (0, K('chop', 1.35), .7), (0, thud(r, 125, .08), .5), (.004, squelch(r, .16, 500, 3000), .45) if i == 0 else (.004, crack(r, 850, 2, .006), .5), (.008, V('mcl_bows_hit_other', 1.), .3), (.01, creak(r, .3, [64, 55, 45], .03, [1, .3, 0], f0=460, t60=.03), .10))
@gore('impale', 1, -16.5)
def _(r, i): return mix(1.4, (0, shk(r, .1), .4), (0, thud(r, 78, .18, .5), .8), (.008, crack(r, 560, 3, .012), .6), (.02, squelch(r, .4, 320, 2600, 24), .8), (.05, tear(r, .22), .35), (.45, creak(r, .4, [30, 55, 24], .3, [0, 1, 0], f0=300), .08), (.5, squelch(r, .45, 280, 1800, 12), .4), (.6, drops(r, .75, 60, .25), .3))
@gore('fire_catch', 1, -19)
def _(r, i): n = int(1.6 * SR); z = lp(white(r, n), 600, 1) * crv(n, 0, .5, 1, .8, .6, .5, .3, 0) * wob(r, n, .05, .4, 1); return mix(1.7, (0, swish(r, .75, 160, 900, 420, 1.6, 1.4), .7), (.05, norm(z), .55), (.15, snaps(r, 1.4, 20, 34, 3500, 2500, .002), .4), (0, puff(r, .1, 1500, 8000, .004, .02), .2))
@gore('body_fall', 3, -18.5)
def _(r, i): return mix(1.1, (0, thud(r, 60, .22, .6), .8), (0, K('impactSoft_heavy_00%d' % i, .8), .6), (r.uniform(.09, .15), thud(r, 78, .16), .5), (.12, K('impactPunch_heavy_00%d' % (i + 1), .7), .3), (.02, K('cloth%d' % (i + 1), .9), .4), (r.uniform(.25, .32), lp(K('impactSoft_medium_00%d' % i, .9), 1600), .35), (.1, K('mobs' if 0 else 'beltHandle1', .9), .08))
@gore('chain_whip', 1)
def _(r, i):
    b = mix(1.0, (0, swish(r, .3, 400, 1900, 900, 1., 2), .4), (.25, thud(r, 90, .1), .4), (.25, crack(r, 1500, 2, .01, 'ceramic'), .3))
    for k in range(26): add(b, ring(r, r.uniform(1900, 5200), r.uniform(.05, .18)), .27 + abs(r.normal(0, .16)) if k > 8 else .02 + k * .028, .16 * r.uniform(.3, 1))
    return b
@gore('heartbeat_loop', 1, -22)
def _(r, i):
    b = np.zeros(period(1.728))
    for k in (0, .864):
        for t, f, g in ((.02, 52, 1.), (.27, 66, .7)): x = plus(thud(r, f, .2, .5), lp(thud(r, f * 2.1, .1, .3), 260), .4); cadd(b, x, k + t, g); cadd(b, lp(puff(r, .08, 60, 420, .006, .018), 420), k + t, .35 * g)
    return sat(norm(b), 1.8)
@gore('adrenaline', 1, -18)
def _(r, i):
    n = int(1.9 * SR); t = np.arange(n) / SR; rise = np.exp(np.linspace(np.log(60), np.log(210), n)); s = np.sin(2 * np.pi * np.cumsum(rise) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(rise * 1.503) / SR); 
    return mix(2.2, (0, norm(swish(r, 1.2, 250, 900, 5200, 1.1, 1.)) * 1., .5), (0, norm(sat(norm(s * crv(n, 0, .3, .7, 1, .15, 0)), 2.5)), .5), (1.12, thud(r, 48, .7, .9), 1.), (.62, thud(r, 52, .2, .5), .5), (.8, thud(r, 60, .2, .5), .35), (1.12, puff(r, .9, 300, 4500, .004, .22), .35), (1.12, ring(r, 1180, .9), .05))

# ================= speech =================
_v = None
def tts(text, spk, length=1., nw=.7, ns=.6, take=0):
    """raw 22.05 kHz neural speech -> 32 kHz, trimmed; cached"""
    global _v; spk = SPK.get(spk, spk)
    key = hashlib.md5(f'{text}|{spk}|{length:.3f}|{nw}|{ns}|{take}'.encode()).hexdigest()[:16]; p = f'{VD}/cache/{key}.npy'
    if not os.path.exists(p):
        from piper import PiperVoice, SynthesisConfig
        import onnxruntime as ort
        if _v is None:
            m = VD + '/en-us-libritts-high.onnx'; o = ort.SessionOptions(); o.intra_op_num_threads = o.inter_op_num_threads = 1; _v = PiperVoice.load(m); _v.session = ort.InferenceSession(m, o, providers=['CPUExecutionProvider'])
        x = np.concatenate([c.audio_float_array for c in _v.synthesize(text, SynthesisConfig(speaker_id=spk, length_scale=length, noise_w_scale=nw, noise_scale=ns))]); os.makedirs(VD + '/cache', exist_ok=True); np.save(p, x.astype(np.float32))
    x = np.load(p).astype(float); x = sg.resample_poly(x, 640, 441); x = norm(hp(x, 60)); e = np.convolve(np.abs(x), np.ones(320) / 320, 'same'); k = np.flatnonzero(e > .012); return fade(x[max(0, k[0] - 500):k[-1] + 1200], .004, .02)
def warp_t(x, speed):
    """varispeed, speed = number or curve over the OUTPUT-ish time"""
    if np.ndim(speed) == 0: speed = np.full(8, float(speed))
    m = float(np.mean(speed)); n = int(len(x) / m); s = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(speed)), speed); pos = np.cumsum(s); u = sg.resample_poly(lp(x, SR / 2 / max(1., max(speed)) * .95, 6), 4, 1); return np.interp(pos * 4, np.arange(len(u)), u, right=0)
W, H = 1024, 256
def stft(x): return sg.stft(np.pad(x, (0, W)), SR, 'hann', W, W - H, boundary='zeros')[2]
def istft(S, n): y = sg.istft(S, SR, 'hann', W, W - H, boundary=True)[1]; return np.pad(y, (0, max(0, n - len(y))))[:n]
def envl(S, q=42):
    """smooth spectral envelope (cepstral) per frame"""
    L = np.log(np.abs(S) + 1e-5); c = np.fft.irfft(L, axis=0); c[q:-q] = 0; return np.exp(np.fft.rfft(c, axis=0).real)
def formant(x, k):
    """move the formants by k, leave the pitch"""
    if abs(k - 1) < .01: return x
    S = stft(x); E = envl(S); f = np.arange(E.shape[0]); G = np.stack([np.interp(f / k, f, E[:, j]) for j in range(E.shape[1])], 1) / E; return istft(S * np.clip(G, .03, 16), len(x))
def vocode(x, car, floor=0.):
    """the words of x spoken by another sound (noise = whisper, creak = wood)"""
    n = len(x); car = np.resize(car, n) if len(car) < n else car[:n]; S, C = stft(x), stft(car); j = min(S.shape[1], C.shape[1]); e = np.sqrt((np.abs(S[:, :j]) ** 2).sum(0)); y = istft(C[:, :j] / envl(C[:, :j], 20) * envl(S[:, :j], 60) * (e > .02 * e.max()), n); return norm(y)
def voiced(x):
    """0..1 loudness of the vowels"""
    e = np.sqrt(np.maximum(lp(bp(x, 120, 1200, 1) ** 2, 25), 0)); return np.clip(e / (np.percentile(e, 92) + 1e-9), 0, 1)
def follow(x, f=30): e = np.sqrt(np.maximum(lp(x ** 2, f), 0)); return e / (e.max() + 1e-9)
def rough(r, x, depth, rate=28): n = len(x); return x * (1 - depth * wob(r, n, 1 / rate) ** 1.3)
def ringm(x, f, m): t = np.arange(len(x)) / SR; return x * (1 - m) + m * x * np.sin(2 * np.pi * f * t) * 1.3
def sub(x, m):
    """octave below: every second period flipped"""
    l = lp(x, 260, 2); z = np.cumsum(np.diff(np.signbit(l).astype(int), prepend=0) > 0) % 2 * 2 - 1; return x + m * lp(x * sg.sosfiltfilt(sg.butter(1, 900, fs=SR, output='sos'), z.astype(float)), 700)
def comp(x, d=1.6): return sat(norm(x), d)

FX = {}
def fx(f): FX[f.__name__[2:]] = f; return f
@fx
def x_plain(r, x, d): return comp(x)
@fx
def x_gnome(r, x, d): return comp(eq(eq(eq(hp(x, 190), 1500, 6, .9), 500, -3, 1.), 3200, 3, 1.2), 1.5 + d)                # nasal, small chest
@fx
def x_faun(r, x, d):
    n = len(x); v = voiced(x); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(9.5 + wob(r, n, .2, -1, 1)) / SR; y = np.interp(np.arange(n) + v * 16 * (.6 + d) * np.sin(ph), np.arange(n), x); return comp(eq(eq(y * (1 - (.42 + .25 * d) * v * (.5 - .5 * np.cos(ph))), 1150, 5, 1.), 300, -3), 1.5)
@fx
def x_trog(r, x, d):
    y = ringm(rough(r, x, .35 + .3 * d, 26), 43, .16 + .12 * d); f = follow(x); b = norm(bubbles(r, len(x) / SR, int(150 * len(x) / SR), (.0015, .006), False, None, .8, .3, .7))[:len(x)]; b = np.pad(b, (0, len(x) - len(b))); return comp(plus(eq(lp(norm(y), 5200), 420, 4), b * f, .16 + .2 * d), 1.6)
@fx
def x_ogre(r, x, d): return comp(eq(sub(rough(r, x, .3 + .2 * d, 22), .8), 180, 5, .8), 2.2)
@fx
def x_mutant(r, x, d): return comp(eq(sub(rough(r, x, .3 + .3 * d, 33), .4), 700, 4), 1.8)
def far(r, x, wet, t60, bright=3000): return room(r, x, wet, t60, tail=t60 * .55, bright=bright)
@fx
def x_ghost(r, x, d):
    n = len(x); w = vocode(x, white(r, n)); y = norm(x) * .8 + .22 * w + .3 * np.interp(np.arange(n) - 420 - 160 * np.sin(np.arange(n) / SR * 5), np.arange(n), norm(x)); b = np.pad(y, (int(.25 * SR), 0)); pre = room(r, y[::-1], 1., .5, tail=0)[:n][::-1] - y; z = np.zeros(n + int(.25 * SR)); z[-n:] += y; p = lp(pre, 2200); z[:n] += .18 * p / (np.abs(p).max() + 1e-9) * np.abs(y).max(); return far(r, hp(comp(z, 1.4), 120), .16 + .2 * d, 1.1)
@fx
def x_wight(r, x, d):
    n = len(x); y = norm(x) + .25 * vocode(x, white(r, n)); h = np.zeros(1400); h[0] = 1; h[[371, 613, 1187]] = [.5, -.42, .3]; y = sg.fftconvolve(y, h)[:n]; return far(r, comp(eq(y, 160, 4), 1.5), .2, 1.)          # an empty skull rings
@fx
def x_whisper(r, x, d): w = vocode(x, white(r, len(x))); return far(r, comp(hp(w, 150) + d * lp(warp_t(norm(x), 1.), 2500) * .6, 1.4), .14, .9, 5000)
@fx
def x_root(r, x, d):
    n = len(x); c = creak(r, n / SR + .1, [115, 150, 105, 140], .10, f0=420, t60=.02); w = vocode(x, c); g = norm(creak(r, n / SR, [22, 40, 26], .4, [.4, 1, .5], f0=260))[:n]; return comp(eq(plus(norm(x) * .75 + (.35 + .3 * d) * w, g * (.3 + .7 * follow(x, 6)[:len(g)]), .09), 480, 3), 1.6)
@fx
def x_stump(r, x, d):
    n = len(x); c = creak(r, n / SR + .1, [230, 300, 210, 260], .07, f0=520, t60=.02); w = vocode(x, c); y = norm(x) * .8 + (.25 + .25 * d) * w; lo = norm(warp_t(x, 1.))  # the child
    deep = norm(creak(r, n / SR + .3, [16, 26, 12, 20], .4, [.5, 1, .6, .3], f0=95, t60=.22, tilt=.9)); s = sub(lo, 1.2) - lo; return far(r, comp(plus(plus(y, norm(s), .3), deep, .17), 1.4), .07, .7)
@fx
def x_spider(r, x, d):
    n = len(x); y = ringm(rough(r, x, .35, 60), 95, .3 + .15 * d); c = vocode(x, snaps(r, n / SR + .1, 180, 220, 4000, 4000, .002)); return comp(hp(y + .3 * c[:n], 320), 2.4)
@fx
def x_lizard(r, x, d): n = len(x); w = vocode(x, white(r, n)); return comp(plus(rough(r, norm(x), .4, 30) * .6, hp(w, 900), .4 + .3 * d), 1.5)
@fx
def x_burp(r, x, d):
    n = len(x); c = white(r, n) * 0; ph = np.cumsum(crv(n, 95, 120, 100, 62) * wob(r, n, .012, .75, 1.25)) / SR; c[np.flatnonzero(np.diff(np.floor(ph)) > 0)] = 1; return comp(eq(vocode(x, lp(c, 6000)) + .2 * norm(x), 420, 5), 1.6)

DEF = {'death': (1.08, 1.0, .92, .74), 'hurt': (1.14, 1.06, 1.), 'alert': (1., 1.03, 1.05), 'attack': (1.05, 1.08, 1.04)}; TEMPO = {'attack': .9, 'hurt': .9, 'death': 1.12}
def speech(r, text, spk, P, F, kind, d=.5, tempo=1., curve=(1.,), take=0, dry=False):
    c = np.array(curve, float); m = P * float(c.mean()); L = round(tempo * m, 3); x = tts(text, spk, L, take=take); cps = sum(q.isalpha() for q in text) * m / (len(x) / SR)
    if cps > 18: x = tts(text, spk, round(L * cps / 16.5, 3), take=take)          # never gabble
    x = formant(warp_t(x, c * P), F / P); return (norm(x), FX[kind](r, norm(x), d)) if dry else FX[kind](r, norm(x), d)
SPEECH = {}           # file -> args (for the checks)

# ================= throats without words =================
def res(x, f, bw): R = np.exp(-np.pi * bw / SR); return sg.lfilter([(1 - R) * 2], [1, -2 * R * np.cos(2 * np.pi * f / SR), R * R], x)
VOW = dict(a=(760, 1250, 2650), e=(500, 1850, 2600), i=(310, 2250, 3000), o=(470, 850, 2500), u=(330, 720, 2300), ae=(680, 1720, 2500), uh=(600, 1100, 2400), er=(480, 1300, 1700))
def throat(r, d, f0, vow=('a',), amp=(0, 1, .8, 0), size=1., rgh=.3, breath=.2, jit=.03, trem=None, noise=(500, 6000), bright=1500, nasal=0.):
    """glottal pulses + breath through a mouth that moves from vowel to vowel. size>1 = bigger animal"""
    n = int(d * SR); f = crv(n, *f0) * (1 + jit * (wob(r, n, .025, -1, 1) + .6 * wob(r, n, .006, -1, 1))); a = crv(n, *amp); t = np.arange(n) / SR
    if trem: hz, da, df = trem; ph = 2 * np.pi * np.cumsum(hz * wob(r, n, .15, .88, 1.12)) / SR; a = a * (1 - da * (.5 + .5 * np.cos(ph))); f = f * (1 + df * np.sin(ph))
    p = np.cumsum(f) / SR; k = np.flatnonzero(np.diff(np.floor(p)) > 0); e = np.zeros(n); e[k] = 1 - rgh * r.random(len(k)) * 1.2; e[k[1::2]] *= 1 - .55 * rgh; s = lp(e, bright, 1); s = s / (s.std() + 1e-9); gate = lp(e, 90, 1); gate = gate / (gate.max() + 1e-9)
    z = bp(white(r, n), *noise, 1); z /= z.std(); s = s * (1 - breath) + breath * z * (.45 + .55 * gate if f0[0] > 90 else .6 + .4 * wob(r, n, .03)); o = np.zeros(n); m = len(vow)
    for i, v in enumerate(vow):
        w = np.clip(1 - np.abs(np.linspace(0, m - 1, n) - i), 0, 1) if m > 1 else 1.; F = VOW[v] if isinstance(v, str) else v; y = res(s, F[0] / size, 90 / size ** .5) + .7 * res(s, F[1] / size, 130) + .45 * res(s, F[2] / size, 200) + .05 * s; o += w * y
    if nasal: o = eq(o, 1100 / size, 8 * nasal, 1.2)
    return norm(o * a)
def hiss(r, d, amp=(0, 1, .7, 0), f=(2200, 5200), f2=None, w=1.):
    n = int(d * SR); z = white(r, n); a = bp(z, f[0], f[1], 1); 
    if f2: u = crv(n, 0, 1); a = a * (1 - u) + bp(z, *f2, 1) * u
    return norm(a * crv(n, *amp) * (1 - .4 * w * wob(r, n, .02)))
def bub(r, d, n, big=.006): return norm(bubbles(r, d, n, (.0012, big), False, None, .8, .35, .7))
def clack(r, f, kind='bone', t60=.03): return strike(r, body(r, kind, f * r.uniform(.85, 1.2), t60, .35), .0003, .9, .002)
def clatter(r, d, n, f, kind='bone', shape=None, amp=(1, 1)):
    b = buf(d); ts = np.sort(shape(r, n) if shape else r.random(n) * (d - .06)); 
    for t in ts: u = min(1, t / d); add(b, clack(r, f * r.uniform(.6, 1.7), kind), max(0, t), r.uniform(.25, 1) * (amp[0] + (amp[1] - amp[0]) * u))
    return norm(b)
def chatter(r, d, hz, f=1500, kind='bone'):
    """teeth"""
    b = buf(d); t = .0; 
    while t < d - .04: add(b, clack(r, f, kind, .02), t, r.uniform(.6, 1)); t += r.normal(1, .12) / np.interp(t / d, np.linspace(0, 1, len(hz)), hz)
    return norm(b)
def mastered(r, x, lu, loop=False):
    if loop: x = norm(hp(x, 28), db(-3))
    else: x = finish(r, x, -3)
    g = min(lu - lufs(x), 7.); y = x * db(g); c = db(-2.2); y = np.where(np.abs(y) > .55 * c, np.sign(y) * c * (.55 + .45 * np.tanh((np.abs(y) / c - .55) / .45)), y); return y if loop else np.pad(fade(y, .001, .012), (160, 96))          # 5 ms of air: no codec smear on the first sample

# recipe name -> fn(r, variation) ; a pool = files several creatures use, each at its own playback rate
def pool(name, lu, *fns):
    ks = []
    for i, f in enumerate(fns): k = name + (f'_{i + 1}' if len(fns) > 1 else ''); FILES[k] = (f, lu); ks.append(k)
    return ks
def cre(id, rate=1., **clips): c = CRE.setdefault(id, {}); c.update({k: v for k, v in clips.items() if v}); c['rate'] = rate
M = mix
# ---- ghouls: three throats (dry, fat, drowned), played at different rates
def ghoul(nm, z, wet, dry):
    v = lambda r, d, f0, a, **k: throat(r, d, [q * z for q in f0], ('uh', 'er', 'a') if not k.pop('bite', 0) else ('ae', 'a'), a, 1 / z ** .5, .8, k.pop('br', .55), .10, noise=(700, 7000), **k); g = lambda r, x, m=1.: plus(x, bub(r, len(x) / SR, int(90 * wet * len(x) / SR) + 2) * follow(x), .5 * wet * m) if wet else x
    return dict(idle=pool(nm + '_idle', L_IDLE, lambda r: M(2.1, (0, g(r, v(r, 1.5, (26, 34, 22), (0, .8, 1, 0))), .8), (.1, hiss(r, 1.7, (0, .7, .2, .8, 0), (900, 3800)), .25 + dry)), lambda r: M(1.7, (0, hiss(r, .7, (0, 1, 0), (1800, 6500)), .3 + dry), (.6, g(r, v(r, .9, (44, 30, 19), (0, 1, .7, 0))), .8), (.9, chatter(r, .5, (9, 16, 7), 1700), .16))),
        alert=pool(nm + '_alert', L_HIT, lambda r: M(1.5, (0, hiss(r, .45, (0, .3, 1), (900, 3000), (1800, 6500)), .4), (.42, g(r, v(r, .95, (90, 210, 260, 150), (.2, 1, .9, 0), br=.45)), 1))), attack=pool(nm + '_attack', L_HIT, lambda r: g(r, v(r, .7, (130, 330, 290, 170), (.1, 1, .8, 0), bite=1)), lambda r: M(.7, (0, g(r, v(r, .5, (240, 190, 120), (.4, 1, 0), bite=1)), 1), (.42, clack(r, 1500), .5), (.44, clack(r, 1300), .4))),
        hurt=pool(nm + '_hurt', L_HIT, lambda r: g(r, v(r, .42, (290, 210, 120), (.7, 1, 0), bite=1)), lambda r: g(r, v(r, .5, (150, 230, 90), (.5, 1, 0)))), death=pool(nm + '_death', L_HIT, lambda r: g(r, M(2.3, (0, v(r, .8, (300, 260, 140), (.6, 1, .5), bite=1), 1), (.7, v(r, 1.55, (70, 40, 24, 12), (.8, 1, .5, 0)), .8), (.8, hiss(r, 1.4, (.4, .5, 0), (600, 2800)), .22)), 1.2)))
GH = {'d': ghoul('ghoul_dry', 1.12, 0, .18), 'f': ghoul('ghoul_fat', .78, .5, 0), 'w': ghoul('ghoul_wet', .95, 1., .05)}
RISE = pool('ghoul_rise', L_HIT, lambda r: M(2., (0, clatter(r, .9, 9, 520), .3), (.1, K('cloth1', .7), .2), (.3, throat(r, 1.5, (18, 30, 110, 180), ('u', 'uh', 'a'), (0, .5, 1, 0), 1.1, .9, .5, .1), .9)))
def G_(id, k, rate, *sig, **own): cre(id, rate, **GH[k], sig_rise=RISE, **{q: pool(f'{id}_{q}', lu, f) for q, lu, f in sig}, **own)
G_('ghoul_bride', 'd', 1.18, ('sig_sob', L_IDLE, lambda r: throat(r, 1.9, (330, 300, 360, 280, 300, 220), ('u', 'uh', 'u'), (0, 1, .1, .9, .1, .8, 0), .9, .6, .5, .05)))
G_('ghoul_ferryman', 'w', .95, ('sig_oar', L_IDLE, lambda r: M(2., (0, squelch(r, .9, 250, 1500, 7), .6), (.3, creak(r, .8, [20, 34, 18], .2, [0, 1, 0], f0=210), .2), (1.1, bub(r, .8, 60, .01), .4))))
G_('ghoul_twins_a', 'd', 1.0); G_('ghoul_twins_b', 'd', .89)
G_('ghoul_butcher', 'f', .92, ('sig_sniff', L_IDLE, lambda r: cat(*[hiss(r, .16, (0, 1, 0), (700, 2600)) for _ in range(3)], throat(r, .8, (38, 46, 26), ('u', 'uh'), (0, 1, 0), 1.4, .8, .4), gap=.07)))
G_('ghoul_monk', 'f', 1.05, ('sig_pray', L_IDLE, lambda r: throat(r, 2.4, (62, 60, 63, 58, 60, 46), ('u', 'o', 'u', 'i', 'u'), (0, 1, .5, 1, .6, 1, 0), 1.1, .7, .45, .04)))
G_('ghoul_drowned_knight', 'w', .8, ('sig_mail', L_IDLE, lambda r: M(1.4, (0, V('mcl_armor_equip_chainmail', .8), .5), (.3, V('mcl_armor_unequip_iron', .7), .4), (.2, bub(r, 1.1, 90, .009), .35))))
G_('demi_ghoul', 'w', 1.22, ('sig_crawl', L_IDLE, lambda r: M(1.5, (0, K('impactMetal_light_001', .7), .2), (0, squelch(r, 1.2, 280, 1800, 9), .5), (.6, grains(r, .8, 120, (900, 4500), (.002, .008), .4), .25), (.2, throat(r, .9, (150, 210, 120), ('uh', 'a'), (0, 1, 0), .9, .6, .5), .5))))
G_('ghoul_earth', 'f', .84, ('sig_unearth', L_HIT, lambda r: M(2.1, (0, grains(r, 1.6, 500, (400, 4200), (.002, .014), .4), .5), (0, thud(r, 55, .4), .5), (.3, snaps(r, 1., 14, 30, 1400, 900, .006), .4), (.7, throat(r, 1.3, (24, 60, 90, 40), ('u', 'uh'), (0, 1, 1, 0), 1.5, .9, .5), .8))))
# ---- skeletons: glassy black bone; light and heavy set
def skel(nm, f, sz):
    hollow = lambda r, d, f0, a: throat(r, d, f0, ('u', 'o', 'u'), a, sz, .3, .9, noise=(200, 2500)); X = lambda r, i: crack(r, f * .8, 3 + i, .012, 'bone')
    return dict(idle=pool(nm + '_idle', L_IDLE - 1, lambda r: M(1.4, (0, clatter(r, .5, 5, f), .5), (.8, clack(r, f * .7), .4), (.1, hollow(r, 1.2, (90, 80), (0, 1, 0)), .12)), lambda r: M(1.3, (0, chatter(r, .55, (7, 13, 5), f * 1.5), .5), (.8, clatter(r, .4, 3, f), .4))),
        alert=pool(nm + '_alert', L_HIT - 1, lambda r: M(1.3, (0, clatter(r, 1.05, 34, f, amp=(.3, 1)), .8), (.95, X(r, 1), .7), (.1, hollow(r, 1.1, (80, 140), (0, 1, 0)), .3))), attack=pool(nm + '_attack', L_HIT - 1.5, *[lambda r, i=i: M(.75, (0, swish(r, .45, 300, 1100, 500, 1, 2), .35), (.05, clatter(r, .5, 9 + 3 * i, f, amp=(.4, 1)), .7), (.36, clack(r, f * .6), .7)) for i in (0, 1)]),
        hurt=pool(nm + '_hurt', L_HIT, *[lambda r, i=i: M(.7, (0, X(r, i), .9), (.03, clatter(r, .5, 12, f * 1.2, amp=(1, .1)), .55)) for i in (0, 1)]), death=pool(nm + '_death', L_HIT, lambda r: room(r, M(2., (0, X(r, 2), .8), (.1, clatter(r, 1.7, 46, f, shape=lambda r, n: .1 + r.gamma(2., .2, n).clip(0, 1.4), amp=(1, .3)), .9), (.35, thud(r, 100, .12), .3), (.5, V('mobs_mc_skeleton_death', .8), .25)), .1, .5)))
SK = {'l': skel('skel_light', 1050, 1.), 'h': skel('skel_heavy', 720, 1.5)}
SAND = pool('skel_sandrun', L_IDLE - 1, lambda r: (lambda n: norm(hp(white(r, n), 2500, 1) * crv(n, 0, .7, 1, .6, .15, 0) * wob(r, n, .02, .5, 1)))(int(1.9 * SR)))
def S_(id, k, rate, **own): cre(id, rate, **{**SK[k], **own})
S_('skel_pillar', 'l', 1.12, sig_wake=pool('skel_pillar_sig_wake', L_HIT, lambda r: M(1.7, (0, squelch(r, .8, 300, 2200, 10), .4), (.2, clatter(r, 1., 16, 1100, amp=(.2, 1)), .6), (1., ring(r, 2100, .8), .18)))); S_('skel_sand_a', 'l', .95, sig_sand=SAND); S_('skel_sand_b', 'h', 1.0, sig_sand=SAND)
S_('skel_dust_a', 'l', 1.03, sig_crown=pool('skel_dust_a_sig_crown', L_IDLE, lambda r: M(1.2, (0, chatter(r, .5, (6, 9), 1300), .5), (.5, ring(r, 1650, .7, 'plate'), .3)))); S_('skel_dust_b', 'h', 1.14, sig_arms=pool('skel_dust_b_sig_arms', L_HIT - 1, lambda r: M(1.2, *[(.13 * i, swish(r, .3, 400, 1500, 700), .3) for i in range(4)], *[(.12 + .13 * i, clack(r, 700), .8) for i in range(4)])))
S_('skel_shrine_a', 'l', .87, sig_hiss=pool('skel_shrine_a_sig_hiss', L_IDLE, lambda r: M(1.6, (0, hiss(r, 1.4, (0, 1, .6, 0), (1500, 5000)), .5), (.1, chatter(r, 1.2, (18, 26, 10), 1900), .5)))); S_('skel_shrine_b', 'h', .86, sig_sickles=pool('skel_shrine_b_sig_sickles', L_HIT - 1, lambda r: M(1.3, (0, swish(r, .3, 2500, 5000, 3500, .5), .15), *[(.15 + .33 * i, ring(r, 1500 + 300 * i, .5), .5) for i in range(3)])))
# ---- the shadow: breath of somebody standing too close
_br = lambda r, d, a, f, f2=None: hiss(r, d, a, f, f2, .3)
cre('shadow_gardener', 1., idle=pool('shadow_gardener_idle', L_IDLE - 1, *[lambda r, i=i: far(r, M(3., (0, _br(r, 1.2, (0, .4, 1, 0), (300, 900), (700, 2200)), .8), (1.35, _br(r, 1.5, (0, 1, .5, .2, 0), (800, 2400), (250, 800)), 1), (0, throat(r, 2.8, (48 - 5 * i, 44), ('u',), (0, 1, 0), 1.8, .5, .3), .25)), .25, 1.4) for i in (0, 1)]),
    alert=pool('shadow_gardener_alert', L_HIT - 1, lambda r: far(r, M(1.6, (0, _br(r, 1.1, (0, .1, .4, 1), (250, 800), (1500, 5000)), 1), (1.08, thud(r, 45, .5), .7)), .2, 1.2)), attack=pool('shadow_gardener_attack', L_HIT, *[lambda r, i=i: far(r, M(1., (0, _br(r, .7, (.1, 1, 0), (500, 1500), (1800, 6000)), .8), (.3 + .05 * i, ring(r, 1900, .3), .12), (.33 + .05 * i, shk(r, .12), .4), (0, throat(r, .8, (55, 80, 40), ('u', 'a'), (0, 1, 0), 1.7, .7, .5), .5)), .2, .9) for i in (0, 1)]),
    hurt=pool('shadow_gardener_hurt', L_HIT, lambda r: far(r, throat(r, .8, (210, 330, 90), ('a', 'u'), (.3, 1, 0), 1.2, .5, .8), .3, 1.)), death=pool('shadow_gardener_death', L_HIT, lambda r: far(r, M(2.6, (0, throat(r, 2.2, (300, 220, 120, 45), ('a', 'o', 'u'), (.4, 1, .6, 0), 1.3, .5, .75), 1), (.6, _br(r, 1.9, (0, 1, 0), (2500, 6000), (200, 600)), .6)), .3, 1.6)),
    sig_water=pool('shadow_gardener_sig_water', L_IDLE, lambda r: far(r, M(2., (0, V('mcl_potions_bottle_pour', .55), .5), (.2, _br(r, 1.6, (0, 1, 0), (600, 1800)), .4)), .25, 1.)))
# ---- tuataras
_bell = lambda r, d, f0, a, br=.45, s=2.1, v=('u', 'uh', 'a'): throat(r, d, f0, v, a, s, .85, br, .08, noise=(300, 3500), bright=900)
TU = dict(idle=pool('tuatara_idle', L_IDLE, lambda r: M(2.2, (0, _bell(r, 1.9, (34, 42, 28), (0, .8, 1, 0)), .9), (.4, hiss(r, 1.5, (0, .6, .2, 0), (900, 3600)), .2)), lambda r: M(1.6, (0, hiss(r, 1.3, (0, 1, .5, 0), (1100, 4200)), .7), (1.2, clack(r, 480, 'wood'), .5))),
    alert=pool('tuatara_alert', L_HIT, lambda r: M(2., (0, hiss(r, .7, (0, 1, .5), (1200, 5000)), .4), (.4, _bell(r, 1.5, (40, 72, 88, 50), (0, 1, 1, 0)), 1))), attack=pool('tuatara_attack', L_HIT, *[lambda r, i=i: M(1., (0, _bell(r, .75, (62 + 14 * i, 105, 70), (.3, 1, 0), .4), .9), (.42, clack(r, 380, 'wood', .05), .8), (.42, thud(r, 90, .1), .6), (.44, squelch(r, .2), .2)) for i in (0, 1)]),
    hurt=pool('tuatara_hurt', L_HIT, *[lambda r, i=i: M(.7, (0, _bell(r, .6, (120 - 20 * i, 95, 50), (.8, 1, 0), .4), 1), (0, hiss(r, .5, (1, .5, 0), (1500, 5500)), .3)) for i in (0, 1)]), death=pool('tuatara_death', L_HIT, lambda r: M(2.9, (0, _bell(r, 1.1, (110, 88, 60), (.6, 1, .5)), 1), (1., _bell(r, 1.6, (52, 36, 18), (.7, .8, 0), .6), .8), (2.2, thud(r, 50, .4), .9), (2.25, K('impactSoft_heavy_002', .6), .5))),
    sig_gaze=pool('tuatara_sig_gaze', L_IDLE, lambda r: (lambda n, t: far(r, norm(sum(np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * .7 * t + p))) / SR) * (.6 + .4 * np.sin(2 * np.pi * h * t + p)) for f, h, p in ((110, 1.1, 0), (111.4, .9, 1), (165.5, 1.7, 2), (221, 2.3, 3), (331, 1.3, 4))) * crv(n, 0, .7, 1, 1, .6, 0)), .3, 1.5))(int(3 * SR), T(3.))))
for i, q in (('king', .84), ('scar', .96), ('gravid', .9), ('blind', 1.08)): cre('tuatara_' + i, q, **TU)
# ---- hounds
def hounds(nm, s, thin):
    bark = lambda r, f: throat(r, .24, (f * .6, f * 1.25, f * .7), ('uh', 'a', 'o'), (.1, 1, .5, 0), s, .75, .4, .05); g = lambda r, d, f, a: throat(r, d, f, ('er', 'uh'), a, s * 1.1, .85, .35, .06); F = lambda r, x: far(r, x, .28, 1.2)
    return dict(idle=pool(nm + '_idle', L_IDLE, lambda r: F(r, g(r, 1.8, (52, 60, 46), (0, 1, .7, 0))), lambda r: F(r, cat(*[hiss(r, .15, (0, 1, 0), (600, 2600)) for _ in range(5)], gap=.09))), attack=pool(nm + '_attack', L_HIT, *[lambda r, i=i: F(r, M(.8, (0, g(r, .4, (80, 150), (.3, 1, .6)), .7), (.33, bark(r, 230 + 40 * i), .9), (.5, clack(r, 1100), .5))) for i in (0, 1)]),
        hurt=pool(nm + '_hurt', L_HIT, *[lambda r, i=i: F(r, throat(r, .38, (620, 900 - 90 * i, 430), ('e', 'i'), (.6, 1, 0), s * .8, .3, .25)) for i in (0, 1)]), alert=pool(nm + '_alert', L_HIT, lambda r: F(r, cat(bark(r, 240), bark(r, 270), bark(r, 250), gap=.12)))), bark, g, F
a, bark, g, F = hounds('hound_gnash', .95, 1); cre('hound_gnash', 1.05, **a, death=pool('hound_gnash_death', L_HIT, lambda r: F(r, M(1.7, (0, throat(r, .5, (700, 820, 380), ('e', 'i'), (.6, 1, 0), .8, .4, .3), 1), (.5, g(r, 1.1, (70, 44, 20), (.7, .6, 0)), .7)))), sig_teeth=pool('hound_gnash_sig_teeth', L_IDLE, lambda r: F(r, M(1.4, (0, g(r, 1.3, (62, 84, 60), (0, 1, 0)), .6), (.1, chatter(r, 1.1, (12, 20, 9), 1300), .6)))))
a, bark, g, F2 = hounds('hound_howl', 1.35, 0); _howl = lambda r, d, p: throat(r, d, p, ('u', 'o', 'u'), (0, .9, 1, .8, 0), 1.2, .15, .22, .015, trem=(5.2, .12, .012))
cre('hound_howl', .93, **a, sig_howl=pool('hound_howl_sig_howl', L_HIT, lambda r: far(r, _howl(r, 3.1, (210, 390, 470, 465, 440, 300)), .4, 2.)), death=pool('hound_howl_death', L_HIT, lambda r: far(r, _howl(r, 2., (420, 380, 260, 140)), .4, 1.8)))
# ---- bats
_ch = lambda r, d, f0, f1: (lambda n: norm(np.sin(2 * np.pi * np.cumsum(crv(n, f0, f1) * (1 + .03 * wob(r, n, .004, -1, 1))) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(crv(n, f0, f1)) / SR)) * np.sin(np.linspace(0, np.pi, n)) ** .7 * wob(r, n, .003, .4, 1))(int(d * SR))
def chirps(r, n, lo, hi, d=.05, gap=.05): b = buf(n * (d + gap) * 1.5 + .2); t = 0.; 
def chirps(r, n, lo, hi, d=.05, gap=.05): return cat(*[x for _ in range(n) for x in (_ch(r, d * r.uniform(.6, 1.5), r.uniform(lo, hi) * 1.25, r.uniform(lo, hi) * .8) * r.uniform(.5, 1), np.zeros(int(gap * r.exponential(1) * SR)))], gap=.004)
def flaps(r, d, hz): b = buf(d); [add(b, puff(r, .09, 180, 1600, .018, .02), t, r.uniform(.6, 1)) for t in np.arange(.01, d - .1, 1 / hz)]; return norm(b)
BAT = dict(idle=pool('bat_idle', L_IDLE - 2, lambda r: M(1., (0, chirps(r, 6, 4200, 6800), .4), (0, flaps(r, .9, 11), .5)), lambda r: M(.9, (.1, chirps(r, 3, 5000, 7500), .4), (0, flaps(r, .8, 13), .5))), alert=pool('bat_alert', L_HIT - 3, lambda r: chirps(r, 9, 3800, 6200, .06, .02)), attack=pool('bat_attack', L_HIT - 2, lambda r: M(.5, (0, _ch(r, .3, 3400, 6400), .6), (0, flaps(r, .45, 16), .5))), hurt=pool('bat_hurt', L_HIT - 2, lambda r: M(.4, (0, _ch(r, .16, 6600, 3000), .7), (0, V('mobs_mc_bat_hurt.1', .95), .4))), death=pool('bat_death', L_HIT - 2, lambda r: M(.9, (0, _ch(r, .5, 6500, 1800), .7), (.05, flaps(r, .5, 19), .4), (.62, thud(r, 170, .06), .4))))
for i, q in (('a', 1.), ('b', 1.1), ('c', .9)): cre('bat_' + i, q, **BAT)
cre('bat_ornery', .97, **{k: pool('bat_ornery_' + k, L_HIT - (3 if k == 'idle' else 1), *f) for k, f in dict(idle=[lambda r: M(1.3, (0, throat(r, 1.1, (105, 130, 90, 120, 80), ('er', 'e'), (0, 1, .5, 1, 0), .55, .8, .3), .7), (0, flaps(r, 1.2, 8), .5))], alert=[lambda r: M(1., (0, throat(r, .8, (420, 780, 700, 520), ('ae', 'e'), (.2, 1, .9, 0), .5, .8, .3), 1), (0, flaps(r, .9, 12), .4))], attack=[lambda r: throat(r, .42, (600, 1050, 800), ('ae', 'i'), (.3, 1, 0), .5, .8, .3), lambda r: M(.5, (0, throat(r, .35, (900, 620), ('e', 'ae'), (.6, 1, 0), .5, .9, .35), 1), (.3, clack(r, 2400), .5))], hurt=[lambda r: throat(r, .3, (1150, 700), ('i', 'ae'), (1, .8, 0), .5, .7, .3)], death=[lambda r: M(1.3, (0, throat(r, .95, (1100, 900, 420, 160), ('i', 'ae', 'uh'), (.8, 1, .6, 0), .55, .8, .35), 1), (.95, thud(r, 110, .12), .7), (.97, puff(r, .2, 200, 1800), .3))]).items()})
# ---- beetles
_st = lambda r, d, hz, f, a=(0, 1, .7, 0): (lambda x: norm(x[:int(d * SR)] * crv(int(d * SR), *a)))(creak(r, d, hz, .05, None, .4, f0=f, t60=.012, kind='ceramic'))
_feet = lambda r, d, n: norm(grains(r, d, n, (2200, 7000), (.001, .003), 1.))
BE = dict(idle=pool('beetle_idle', L_IDLE - 1, lambda r: M(1.4, (0, cat(_st(r, .3, [60, 95], 1500), _st(r, .3, [60, 100], 1500), gap=.12), .5), (.1, _feet(r, 1.2, 26), .35)), lambda r: M(1.2, *[(t, clack(r, 2300, 'ceramic', .015), .6) for t in (0, .07, .14, .5, .57)], (.6, _st(r, .5, [48, 70], 1200), .35))), alert=pool('beetle_alert', L_HIT - 2, lambda r: M(1., (0, _st(r, .85, [70, 150, 190], 1700, (0, .7, 1, 0)), .8), (0, chatter(r, .8, (18, 30), 2300, 'ceramic'), .5))),
    attack=pool('beetle_attack', L_HIT - 1, *[lambda r, i=i: M(.6, (0, _st(r, .3, [110, 220], 1500 + 200 * i, (.2, 1, .5)), .6), (.27, crack(r, 1500, 2, .01, 'ceramic'), .8), (.28, clack(r, 900, 'wood'), .5), (.29, squelch(r, .18, 600, 4000), .3)) for i in (0, 1)]), hurt=pool('beetle_hurt', L_HIT - 1, *[lambda r, i=i: M(.5, (0, _st(r, .4, [260 - 40 * i, 130], 1900, (1, .8, 0)), .8), (0, crack(r, 1800, 2, .01, 'ceramic'), .5)) for i in (0, 1)]), death=pool('beetle_death', L_HIT - 1, lambda r: M(1.7, (0, crack(r, 1500, 5, .02, 'ceramic'), .8), (.05, _st(r, .9, [240, 160, 50, 20], 1600, (1, .8, .5, 0)), .7), (.15, squelch(r, .5, 500, 3500), .35), (.7, _feet(r, .9, 22) * crv(int(.9 * SR), 1, 0), .4))),
    sig_dance=pool('beetle_sig_dance', L_IDLE + 1, lambda r: M(2.5, *[(k * .3, _st(r, .16 if k % 4 != 3 else .28, [90, 130] if k % 4 != 3 else [120, 200], 1500), .7) for k in range(8)], *[(k * .15, clack(r, 2600, 'ceramic', .012), .35 if k % 2 else .6) for k in range(16)])))
for i, q in (('ember', 1.), ('split', 1.12), ('moss', .88), ('bride', 1.2), ('bully', .76), ('runt', 1.38), ('old', .82)): cre('beetle_' + i, q, **BE)
# ---- frogs, rat, worms, silver gnome, pixie
_cr = lambda r, d, f0, s, n=1, v=('o', 'a'): cat(*[throat(r, d, f0, v, (.2, 1, .8, 0), s, .5, .1, .03, bright=2500) for _ in range(n)], gap=.09)
FR = dict(hurt=pool('frog_hurt', L_HIT - 2, lambda r: _cr(r, .22, (210, 330, 160), .7, 1, ('e', 'a'))), death=pool('frog_death', L_HIT - 2, lambda r: M(1.1, (0, _cr(r, .75, (120, 80, 40), .9), 1), (.75, squelch(r, .25), .4))), sig_hop=pool('frog_sig_hop', L_IDLE - 1, lambda r: M(.5, (0, V('mobs_mc_squid_flop.3', 1.3), .3), (.24, V('mobs_mc_squid_flop.1', 1.15), .5), (.24, thud(r, 130, .06), .4))))
cre('frog_pilgrim', 1.08, idle=pool('frog_pilgrim_idle', L_IDLE, lambda r: _cr(r, .3, (75, 82), .8, 2), lambda r: _cr(r, .45, (68, 80, 72), .8)), alert=pool('frog_pilgrim_alert', L_IDLE + 2, lambda r: _cr(r, .14, (130, 180), .7, 3)), **FR)
cre('frog_bishop', .8, idle=pool('frog_bishop_idle', L_IDLE, lambda r: far(r, _cr(r, .9, (44, 50, 40), 1.25, 1, ('o', 'a', 'o')), .25, 1.2), lambda r: far(r, _cr(r, .5, (42, 46), 1.25, 3, ('u', 'o')), .25, 1.2)), alert=pool('frog_bishop_alert', L_IDLE + 2, lambda r: _cr(r, .5, (60, 90, 50), 1.2)), **FR)
cre('frog_fool', 1.25, idle=pool('frog_fool_idle', L_IDLE, lambda r: cat(_cr(r, .12, (120, 210), .6), _cr(r, .12, (150, 260), .6), _cr(r, .35, (300, 90), .6, 1, ('i', 'o')), gap=.05), lambda r: _cr(r, .09, (180, 260), .55, 5, ('e', 'i'))), alert=pool('frog_fool_alert', L_IDLE + 2, lambda r: _cr(r, .3, (220, 420, 200), .55, 2)), **FR)
_sq = lambda r, d, *f: throat(r, d, f, ('i', 'e'), (.2, 1, .7, 0), .42, .25, .2, .02, bright=5000)
cre('rat_duchess', 1., idle=pool('rat_duchess_idle', L_IDLE - 1, lambda r: cat(_sq(r, .09, 1500, 1900), _sq(r, .12, 1700, 1400), _sq(r, .07, 1600, 2000), gap=.08), lambda r: cat(*[hiss(r, .06, (0, 1, 0), (1500, 5000)) for _ in range(7)], gap=.045)), alert=pool('rat_duchess_alert', L_IDLE + 2, lambda r: cat(_sq(r, .2, 1500, 2600, 2100), _sq(r, .15, 1900, 2700), gap=.06)), hurt=pool('rat_duchess_hurt', L_HIT - 1, lambda r: _sq(r, .32, 2100, 3000, 1500)), death=pool('rat_duchess_death', L_HIT - 1, lambda r: _sq(r, .8, 2500, 2100, 900, 500)), attack=pool('rat_duchess_attack', L_HIT - 2, lambda r: M(.4, (0, _sq(r, .25, 1300, 2300), .7), (.24, clack(r, 2600), .7))), sig_purr=pool('rat_duchess_sig_purr', L_IDLE, lambda r: M(1.6, (0, chatter(r, 1.4, (17, 19, 17), 2500), .5), (.1, throat(r, 1.3, (34, 36), ('u',), (0, 1, 1, 0), .8, .3, .3), .6), (.9, K('chipLay1', 1.5), .15))))
_scr = lambda r, d: norm(sum(np.roll(norm(bp(white(r, int(d * SR)), 1800, 7500, 1)) * (wob(r, int(d * SR), .07) ** 3), 0) for _ in range(1)))
cre('worm_scribe', 1., idle=pool('worm_scribe_idle', L_IDLE - 2, lambda r: M(1.9, (0, squelch(r, 1.8, 600, 3600, 11, .8), .6), (.2, _scr(r, 1.5), .3)), lambda r: squelch(r, 1.4, 500, 3000, 16, 1.)), alert=pool('worm_scribe_alert', L_IDLE, lambda r: squelch(r, .8, 700, 5000, 34)), hurt=pool('worm_scribe_hurt', L_HIT - 1, lambda r: M(.6, (0, squelch(r, .5, 400, 3500, 36), .8), (0, V('mobs_mc_squid_flop.2', 1.2), .4))), death=pool('worm_scribe_death', L_HIT - 1, lambda r: M(1.4, (0, squelch(r, 1.2, 300, 2600, 12), .8), (.2, drops(r, 1., 60, .3), .4))), sig_write=pool('worm_scribe_sig_write', L_IDLE, lambda r: M(2.2, (0, _scr(r, 1.8), .7), (1.85, K('chipLay1', 1.8), .3), (0, squelch(r, 1.9, 600, 2500, 7), .25))))
_bl = lambda r, f, t=.9: norm(plus(ring(r, f, t), ring(r, f * 2.01, t * .5, 'glass'), .4))
cre('silver_gnome', 1., idle=pool('silver_gnome_idle', L_IDLE, lambda r: M(1.3, (0, _bl(r, 2100), .4), (.13, _bl(r, 2650), .3), (.1, throat(r, .45, (900, 1150, 950, 1200), ('i', 'e'), (0, 1, .2, 1, 0), .5, .1, .3), .22)), lambda r: M(1., *[(.09 * k, _bl(r, 2400 + 260 * k, .5), .3) for k in range(3)])), alert=pool('silver_gnome_alert', L_IDLE + 1, lambda r: M(.9, (0, throat(r, .3, (800, 1500), ('i',), (0, 1, 0), .5, .1, .3), .35), (.05, _bl(r, 3100), .4))), hurt=pool('silver_gnome_hurt', L_HIT - 2, lambda r: _bl(r, 1700, 1.)), death=pool('silver_gnome_death', L_HIT - 2, lambda r: far(r, M(1.7, *[(.12 * k ** .9, _bl(r, 3000 / 1.17 ** k, .9), .5) for k in range(7)]), .2, 1.2)), sig_wave=pool('silver_gnome_sig_wave', L_IDLE, lambda r: M(1.3, *[(.16 * k, _bl(r, (2350, 2960)[k % 2], .4), .35) for k in range(5)])))
_px = lambda r, d, f, a=(.2, 1, .8, 0): plus(throat(r, d, f, ('i', 'ae', 'e'), a, .38, .7, .3, .05, trem=(19, .7, .02), bright=4000), clatter(r, d, int(26 * d) + 2, 2600, 'stone'), .45)
cre('rock_pixie', 1., idle=pool('rock_pixie_idle', L_IDLE, lambda r: _px(r, .9, (900, 1200, 800, 1300, 900)), lambda r: _px(r, .6, (1300, 900, 1150))), alert=pool('rock_pixie_alert', L_HIT - 2, lambda r: _px(r, .6, (800, 1700, 1500))), attack=pool('rock_pixie_attack', L_HIT - 1, lambda r: _px(r, .35, (1100, 1900, 1300)), lambda r: _px(r, .3, (1700, 1200))), hurt=pool('rock_pixie_hurt', L_HIT - 1, lambda r: M(.45, (0, _px(r, .3, (2100, 1300), (1, .8, 0)), .8), (0, clack(r, 1500, 'stone'), .7))), death=pool('rock_pixie_death', L_HIT - 1, lambda r: M(1.2, (0, _px(r, .6, (1900, 1200, 500), (1, .8, 0)), .8), (.4, clatter(r, .7, 24, 1900, 'stone', amp=(1, .2)), .7))))
# ---- enchanted sheep skulls: teeth, a bleat from no lungs, a rune that hums
_hum = lambda r, d, f: norm(sum(np.sin(2 * np.pi * f * k * T(d) + r.uniform(0, 6)) / k * (.7 + .3 * np.sin(2 * np.pi * (2 + k) * T(d))) for k in (1, 2.01, 3.02, 5)) * crv(int(d * SR), 0, 1, 1, 0)); _bz = lambda r, d, f, a=(0, 1, .8, 0), s=1.: throat(r, d, f, ('ae', 'e'), a, s, .4, .5, .02, trem=(9, .7, .04), noise=(900, 6000), nasal=1)
SU = dict(idle=pool('skull_idle', L_IDLE, lambda r: M(1.7, (0, _hum(r, 1.6, 146), .25), (.2, chatter(r, .8, (8, 15, 6), 1250), .7)), lambda r: M(1.5, (0, _hum(r, 1.4, 131), .25), (.1, _bz(r, 1., (300, 280), s=1.2), .4))), alert=pool('skull_alert', L_HIT - 1, lambda r: far(r, M(1.3, (0, chatter(r, 1., (10, 30), 1250), .7), (.2, _bz(r, .9, (330, 420, 380)), .6)), .15, .7)), attack=pool('skull_attack', L_HIT - 1, *[lambda r, i=i: M(.75, (0, swish(r, .45, 300, 1200, 500), .4), (0, _bz(r, .5, (430 + 60 * i, 520, 380), (.2, 1, 0)), .6), (.42, crack(r, 650, 2, .01), .9)) for i in (0, 1)]), hurt=pool('skull_hurt', L_HIT - 1, lambda r: M(.6, (0, crack(r, 850, 3), .9), (.02, _bz(r, .35, (560, 380), (1, 1, 0)), .5))), death=pool('skull_death', L_HIT - 1, lambda r: far(r, M(1.7, (0, _bz(r, .9, (480, 330, 160), (.7, 1, 0)), .6), (.45, crack(r, 560, 5, .03), 1), (.55, clatter(r, .8, 16, 900, amp=(1, .2)), .6), (.4, _hum(r, .9, 98), .3)), .15, .8)))
for i, q in (('barb', 1.08), ('twist', .93), ('rune', .82), ('lamb', 1.36)): cre('skull_' + i, q, **SU)
# ---- armchairs
_sp = lambda r, f, d=.7: (lambda t: norm(sum(np.sin(2 * np.pi * np.cumsum(f * k * (1 + .22 * np.exp(-t / .1) * np.sin(2 * np.pi * 17 * t))) / SR) * np.exp(-t * (4 + 2 * k)) / k ** .7 for k in (1, 2.76, 5.4, 8.1)) * np.minimum(1, t / .002)))(T(d)); _gr = lambda r, d, f, a=(0, 1, .6, 0), b=150: norm(creak(r, d, f, .22, a, .5, f0=b, t60=.09, tilt=.7))
def chair(nm, z, sig):
    return {**{k: pool(f'{nm}_{k}', lu, *f) for k, lu, f in (('idle', L_IDLE - 2, [lambda r: M(1.5, (0, _gr(r, 1.1, [18 * z, 30 * z, 14 * z]), .6), (.9, _sp(r, 210 * z), .2)), lambda r: M(1.1, (0, K('handleSmallLeather2' if z < 1 else 'cloth3', .8), .4), (.3, _sp(r, 260 * z), .35))]), ('alert', L_HIT - 2, [lambda r: M(1.5, (0, _gr(r, .8, [20 * z, 70 * z], (.3, 1, 0)), .7), (.55, K('cloth1', .7), .3), (.6, _sp(r, 180 * z), .5), (.72, _sp(r, 240 * z), .5), (.85, tear(r, .3, 2000, 1000), .25), (.8, _bell(r, .6, (55 * z, 80 * z, 45 * z), (0, 1, 0)), .5))]),
        ('attack', L_HIT - 1, [lambda r, i=i: M(1., (0, _bell(r, .6, (60 * z, 110 * z, 70 * z), (.2, 1, 0)), 1.), (.1, _gr(r, .3, [60 * z, 110 * z]), .5), (.4, clack(r, 300 * z, 'wood', .07), .6), (.4, thud(r, 80, .12), .5), (.42, _sp(r, (230 + 50 * i) * z), .5)) for i in (0, 1)]), ('hurt', L_HIT - 1, [lambda r: M(.8, (0, K('impactPlank_medium_002', .9 * z), .6), (0, _sp(r, 330 * z), .5), (.03, _gr(r, .4, [120 * z, 40 * z], (1, .5, 0)), .5)), lambda r: M(.7, (0, tear(r, .25, 2600, 1300), .6), (.05, _sp(r, 280 * z), .5), (0, K('cloth2', .9), .4))]),
        ('death', L_HIT, [lambda r: M(2.3, (0, _bell(r, 1., (90 * z, 60 * z, 25 * z), (.6, 1, 0)), .6), (.1, _gr(r, 1.2, [90 * z, 50 * z, 15 * z], (1, .8, .4, 0)), .6), (1., K('impactPlank_medium_004', .7), .7), (1.02, thud(r, 62, .25), .8), *[(1.05 + .16 * k, _sp(r, (190 + 55 * k) * z), .4 / (k + 1) ** .5) for k in range(4)], (1.1, K('cloth4', .7), .3))]))}, 'sig_chew' if z > 1 else 'sig_snore': pool(f'{nm}_sig', L_IDLE, sig)}
cre('chair_wing', 1., **chair('chair_wing', .85, lambda r: M(3., (0, _bell(r, 1.2, (28, 40, 34), (0, 1, 0), .4), .8), (1.4, hiss(r, 1.1, (0, 1, 0), (400, 1800)), .35), (1.5, _gr(r, 1., [12, 22, 12]), .3), (2.5, _sp(r, 200), .15))))
cre('chair_club', 1., **chair('chair_club', 1.25, lambda r: M(1.6, *[(t, _sp(r, 260 + 40 * i, .35), .4) for i, t in enumerate((0, .4, .8))], *[(t + .1, K('handleSmallLeather', .9), .4) for t in (0, .4, .8)], (1.2, _bell(r, .35, (70, 110, 50), (0, 1, 0), .1), .6))))
# ---- tree babies: a door hinge that learned to giggle
def wood_voice(r, d, f0, vow, amp, z=1., leaf=.12):
    n = int(d * SR); f = crv(n, *f0); p = np.cumsum(f * (1 + .05 * wob(r, n, .02, -1, 1))) / SR; k = np.flatnonzero(np.diff(np.floor(p)) > 0); e = np.zeros(n); e[k] = r.uniform(.45, 1, len(k)); x = sg.fftconvolve(e, strike(r, body(r, 'wood', 640 * z, .022, .2) , .0004, 0))[:n]; o = np.zeros(n); m = len(vow)
    for i, v in enumerate(vow): w = np.clip(1 - np.abs(np.linspace(0, m - 1, n) - i), 0, 1) if m > 1 else 1.; o += w * (res(x, VOW[v][0] * 1.5, 160) + .8 * res(x, VOW[v][1] * 1.35, 220) + .15 * x)
    return norm(plus(norm(o * crv(n, *amp)), grains(r, d, int(40 * d) + 2, (1800, 7000), (.002, .008), 1.), leaf))
def giggle(r, n, f, up=1.03, d=.075, gap=.045, v=('e', 'uh')): return cat(*[wood_voice(r, d * r.uniform(.85, 1.2), (f * up ** k * 1.12, f * up ** k * .9), v, (.3, 1, .6, 0)) * r.uniform(.7, 1) for k in range(n)], gap=gap)
BG = [pool('baby_giggle_%d' % (i + 1), L_IDLE + 1, f) for i, f in enumerate([lambda r: giggle(r, 6, 420), lambda r: cat(giggle(r, 3, 520), giggle(r, 5, 380, .95), gap=.12), lambda r: giggle(r, 9, 470, 1.04, .05, .03, ('i', 'e')), lambda r: giggle(r, 4, 330, .93, .12, .07, ('o', 'uh')), lambda r: cat(wood_voice(r, .35, (300, 620), ('u', 'i'), (0, 1, .5)), giggle(r, 5, 560, .97), gap=.05), lambda r: cat(giggle(r, 2, 460), giggle(r, 2, 560), giggle(r, 3, 660), gap=.15)])]
BI = pool('baby_coo', L_IDLE, lambda r: wood_voice(r, .8, (300, 420, 360), ('u', 'o', 'u'), (0, 1, .7, 0)), lambda r: M(1.2, (0, wood_voice(r, .5, (380, 520, 330), ('i', 'a'), (0, 1, 0)), .8), (.6, creak(r, .5, [35, 60, 30], .2, [0, 1, 0], f0=480), .12)), lambda r: cat(wood_voice(r, .18, (420, 380), ('a',), (0, 1, 0)), wood_voice(r, .18, (520, 460), ('a',), (0, 1, 0)), wood_voice(r, .3, (380, 300), ('a', 'u'), (0, 1, 0)), gap=.07))
BA = pool('baby_alert', L_HIT - 2, lambda r: M(.9, (0, wood_voice(r, .7, (380, 900, 820, 1000), ('u', 'i', 'i'), (.1, 1, .8, 0)), .9), (.05, grains(r, .7, 90, (1500, 7000), (.002, .008), 1.), .25)), lambda r: giggle(r, 7, 500, 1.09, .06, .02, ('i', 'ae')))
BT = pool('baby_attack', L_HIT - 1, lambda r: M(.6, (0, wood_voice(r, .35, (600, 1050), ('a', 'i'), (.3, 1, .6)), .8), (.3, clack(r, 1500, 'wood', .03), .9), (.31, clack(r, 2300), .5)), lambda r: M(.7, (0, puff(r, .3, 900, 5000, .06, .06), .4), (.02, wood_voice(r, .4, (900, 620), ('ae', 'e'), (.5, 1, 0)), .8), (.4, clack(r, 2000), .7)))
BB = pool('baby_bite', L_HIT - 2, lambda r: M(1.2, *[(.21 * k, crack(r, 1300, 2, .012, 'wood'), .6) for k in range(5)], *[(.21 * k + .03, squelch(r, .14, 500, 3600), .5) for k in range(5)], (0, wood_voice(r, 1.1, (190, 230, 180, 240, 190), ('er', 'uh', 'er'), (.3, 1, .4, 1, 0)), .4)), lambda r: M(.6, (0, clack(r, 1700), .8), (.02, squelch(r, .3), .6), (.05, tear(r, .3, 2800, 1500), .4)))
BH = pool('baby_hurt', L_HIT - 1, lambda r: M(.5, (0, wood_voice(r, .32, (1000, 620), ('ae', 'uh'), (1, .8, 0)), .8), (0, crack(r, 900, 2, .01, 'wood'), .7)), lambda r: M(.5, (0, wood_voice(r, .38, (700, 1100, 500), ('e', 'a'), (.7, 1, 0)), .8), (0, K('default' if 0 else 'impactWood_light_001', 1.4), .5)), lambda r: M(.45, (0, snaps(r, .25, 160, 40, 3000, 1500, .003, (1, .2)), .7), (0, wood_voice(r, .25, (860, 700), ('i',), (1, .6, 0)), .6)))
BD = pool('baby_death', L_HIT - 1, *[lambda r, i=i: M(1.7, (0, wood_voice(r, 1., (900 - 90 * i, 700, 380, 120), ('i', 'e', 'uh', 'u'), (.8, 1, .7, 0)), .8), (.1, creak(r, 1., [180, 90, 25], .2, [.5, 1, 0], f0=380), .14), (.75, crack(r, 600, 4, .03, 'wood'), .8), (.85, grains(r, .7, 200, (1200, 6500), (.003, .012), 1., lambda r, n: r.exponential(.18, n)), .3), (.8, squelch(r, .4, 300, 1800), .2)) for i in (0, 1)])
for i in range(24): cre('baby_%02d' % (i + 1), round(.82 + .5 * ((i * 7) % 24) / 23, 2), idle=[BI[i % 3], BG[i % 6][0]], alert=[BA[i // 2 % 2]], attack=BT, hurt=[BH[i % 3], BH[(i + 1) % 3]], death=[BD[i % 2]], sig_giggle=[BG[i % 6][0], BG[(i * 5 + 1 + i // 6) % 6][0]], sig_bite=BB)
# ---- plants
_whip = lambda r, a=1.: M(.8, (0, swish(r, .3, 400, 2200, 1200, 1., 2.2), .5), (.24, crack(r, 1600, 2, .006, 'wood'), .9 * a), (.24, puff(r, .05, 1500, 9000, .0005, .006), .8 * a), (.26, grains(r, .5, 110, (1500, 7500), (.002, .008), 1., lambda r, n: r.exponential(.09, n)), .35)); _lf = lambda r, d, n: norm(grains(r, d, n, (1300, 7500), (.002, .01), 1.))
cre('black_ivy', 1., idle=pool('black_ivy_idle', L_IDLE - 2, lambda r: M(1.9, (0, _lf(r, 1.8, 130), .4), (.2, creak(r, 1.4, [18, 40, 22], .3, [0, 1, 0], f0=430), .25)), lambda r: M(1.6, (0, _lf(r, 1.5, 200) * crv(int(1.5 * SR), 0, 1, 0), .5), (.3, hiss(r, 1., (0, 1, 0), (1500, 5000)), .12))), alert=pool('black_ivy_alert', L_HIT - 2, lambda r: M(1.2, (0, _lf(r, 1.1, 420) * crv(int(1.1 * SR), .1, 1, .2), .7), (.1, creak(r, .9, [40, 130, 200], .2, [0, 1, .3], f0=430), .3))), attack=pool('black_ivy_attack', L_HIT, *[lambda r, i=i: _whip(r) for i in (0, 1, 2)]), hurt=pool('black_ivy_hurt', L_HIT - 1, lambda r: M(.7, (0, snaps(r, .3, 200, 50, 3000, 1500, .004, (1, .2)), .8), (.03, creak(r, .4, [260, 90], .2, [1, 0], f0=520), .3), (0, _lf(r, .5, 80), .3))), death=pool('black_ivy_death', L_HIT - 1, lambda r: M(2.4, (0, creak(r, 1.6, [210, 120, 50, 16], .2, [.7, 1, .5, 0], f0=360), .4), (.1, snaps(r, 1.5, 60, 14, 2600, 1100, .005, (1, .4)), .6), (.8, _lf(r, 1.4, 380) * crv(int(1.4 * SR), .3, 1, 0), .6))))
cre('grab_root', 1., idle=pool('grab_root_idle', L_IDLE - 1, lambda r: M(1.5, (0, _gr(r, 1.3, [14, 26, 10], (0, 1, 0), 190), .6), (.4, clatter(r, .8, 6, 800, 'wood'), .4))), alert=pool('grab_root_alert', L_IDLE + 1, lambda r: M(.8, *[(.09 * k, clack(r, 700 + 90 * k, 'wood'), .7) for k in range(5)])), attack=pool('grab_root_attack', L_HIT - 1, lambda r: M(.8, (0, swish(r, .3, 250, 900, 500, 1.), .5), (.05, _gr(r, .35, [60, 160], (.3, 1, 0), 210), .5), (.3, clatter(r, .15, 7, 900, 'wood'), .8), (.31, thud(r, 95, .1), .5))), hurt=pool('grab_root_hurt', L_HIT - 1, lambda r: M(.7, (0, crack(r, 420, 3, .012, 'wood'), .8), (.02, _gr(r, .5, [170, 60], (1, .5, 0), 260), .5))), death=pool('grab_root_death', L_HIT - 1, lambda r: M(1.7, (0, _gr(r, 1.1, [140, 70, 15], (1, .7, 0), 200), .7), (.05, snaps(r, .8, 70, 15, 2000, 900, .006, (1, .3)), .6), (1., K('impactWood_medium_002', .8), .5), (1.05, grains(r, .5, 90, (700, 4500), (.002, .01), 1., lambda r, n: r.exponential(.12, n)), .3))), sig_burst=pool('grab_root_sig_burst', L_HIT, lambda r: M(1.3, (0, K('impactMining_002', .7), .7), (0, thud(r, 62, .25), .7), (0, crack(r, 380, 5, .02, 'wood'), .6), (.05, grains(r, 1.1, 320, (600, 5500), (.002, .012), 1., lambda r, n: r.exponential(.22, n)), .5), (.1, _gr(r, .5, [50, 150, 60], (0, 1, 0), 210), .4))), sig_retract=pool('grab_root_sig_retract', L_IDLE, lambda r: M(1.1, (0, _gr(r, .8, [120, 40], (.4, 1, 0), 230), .6), (.1, grains(r, .9, 170, (600, 4500), (.002, .01), 1.), .35))))
# ---- the blue lizard men and the figment share one throat
_lz = lambda r, d, f0, a, br=.55, v=('er', 'a', 'uh'), s=1.25: throat(r, d, f0, v, a, s, .75, br, .07, noise=(900, 6500))
def laugh(r, n, f, size=1., rgh=.4, d=.13, gap=.06, down=.95, vow=('uh', 'a'), **k): return cat(*[throat(r, d * r.uniform(.8, 1.2), (f * down ** i * 1.12, f * down ** i * .86), vow, (.2, 1, .5, 0), size, rgh, .35, **k) * r.uniform(.7, 1) for i in range(n)], gap=gap)
def bleat(r, f, d=.6, size=1.): return throat(r, d, (f * .9, f * 1.08, f, f * .88), ('ae', 'a', 'e'), (0, 1, .85, 0), size, .3, .22, .015, trem=(9.5, .72, .045), nasal=1)
def horn(r, d, notes, glide=.06):
    n = int(d * SR); g = int(glide * SR); f = np.repeat(notes, n // len(notes) + 1)[:n].astype(float); f = np.convolve(np.pad(f, g, 'edge'), np.ones(2 * g + 1) / (2 * g + 1), 'valid')[:n]; a = crv(n, 0, .8, 1, 1, .95, .7, 0) * wob(r, n, .08, .85, 1); p = 2 * np.pi * np.cumsum(f * (1 + .004 * wob(r, n, .05, -1, 1))) / SR
    return norm(sum(np.sin(k * p) * a ** (1 + .38 * k) / k ** .55 * np.exp(-((k * f - 520) / 1500) ** 2) for k in range(1, 18)) + .05 * bp(white(r, n), 300, 3000, 1) * a)
def sung(r, text, spk, notes, F, size=1., tempo=1.35, vib=.02, take=0, br=.12):
    """the words on a tune: speech envelope on a pitched pulse train"""
    x = formant(warp_t(tts(text, spk, tempo * F, take=take), F), 1.); n = len(x); st = np.linspace(0, n, len(notes) + 1).astype(int); f = np.concatenate([np.full(st[i + 1] - st[i], float(q)) for i, q in enumerate(notes)]); g = int(.035 * SR); f = np.convolve(np.pad(f, g, 'edge'), np.ones(2 * g + 1) / (2 * g + 1), 'valid')[:n] * (1 + vib * np.sin(2 * np.pi * 5.3 * np.arange(n) / SR))
    e = np.zeros(n); e[np.flatnonzero(np.diff(np.floor(np.cumsum(f * (1 + .01 * wob(r, n, .02, -1, 1))) / SR)) > 0)] = 1; return norm(vocode(x, e + br * .06 * white(r, n)) + .12 * x)
# tags: what is glued before / after a spoken line
TAG = dict(b0=lambda r, x: cat(bleat(r, 210, .45, 1.15) * .8, x, gap=.05), b1=lambda r, x: cat(x, bleat(r, 230, .7, 1.1) * .85, gap=.05), e0=lambda r, x: cat(bleat(r, 330, .4, .95) * .7, x, gap=.05), e1=lambda r, x: cat(x, bleat(r, 350, .65, .95) * .8, gap=.05),
    gig=lambda r, x: cat(x, plus(laugh(r, 7, 330, .95, .5, .07, .045, 1.02, ('i', 'e')), bub(r, .9, 60) * .3), gap=.02), sniv=lambda r, x: cat(hiss(r, .22, (0, 1, .2), (900, 4200)) * .35, bub(r, .12, 12) * .3, x, gap=.04), gurg=lambda r, x: cat(x, bub(r, .8, 90, .008) * crv(int(.8 * SR), .6, .5, .1), gap=0.), croak=lambda r, x: cat(throat(r, .45, (46, 60, 40), ('o', 'a'), (0, 1, .7, 0), 1.3, .7, .3) * .7, x, gap=.06),
    burp=lambda r, x: cat(throat(r, .7, (88, 120, 96, 60), ('o', 'a', 'er'), (.3, 1, .9, 0), .9, .8, .15, .12), x, gap=.12), jar=lambda r, x: mix(len(x) / SR + .5, (0, x, 1), (.1, strike(r, body(r, 'glass', 1900, .2), .0004, .3), .16), (.23, strike(r, body(r, 'glass', 2350, .2), .0004, .3), .13)), hat=lambda r, x: cat(K('cloth1', 1.3) * .3, x, gap=.02), cack=lambda r, x: cat(x, laugh(r, 6, 420, .75, .5, .08, .04, 1.03, ('ae', 'i')) * .8, gap=.03),
    clnk=lambda r, x: mix(len(x) / SR + .3, (0, x, 1), (.02, V('mcl_armor_equip_chainmail', 1.), .22)), fall=lambda r, x: mix(len(x) / SR + .7, (0, x, 1), (len(x) / SR - .05, thud(r, 70, .16), .7), (len(x) / SR - .04, K('cloth2', .9), .35)), rust=lambda r, x: mix(len(x) / SR + .2, (0, x, 1), (0, _lf(r, len(x) / SR + .15, 90), .14)), low=lambda r, x: plus(x, throat(r, len(x) / SR, (52, 60, 40), ('uh', 'o'), (.5, 1, 0), 1.9, .8, .3), .35))
CAST = '''
@old_gregg 800 .84 .80 trog .5 1
idle|You're in my river. That's rent. Pay it in toes.
idle|I got one good eye, and it don't like you.
alert|Oi! Meat! Dry, loud meat!|croak
attack|Hook you!
attack|Get in the water!
hurt|Ow! My good side!
hurt|You bit my belly!
death|Tell them... it was a bigger boat...|gurg
sig_land|Landed one! Look at it flap!|low
@nancy_fingers 80 .92 .96 trog .35 .95
idle|Pretty face. I'd like to pick at it.
idle|Eight, nine, ten. And yours makes twenty.
alert|Ooh. New hands. Let me hold them.
attack|Give me that nose!
attack|Pick, pick, pick!
hurt|My nails! My lovely nails!
death|Don't... don't take my rings...|gurg
@tomfool 272 1.10 1.0 trog .35 .95
idle|Why did the trog eat the bishop?|gig
idle|Smell this fish. Go on. Smell it.|gig
alert|Ooh, an audience!|gig
attack|Catch!|gig
attack|Fish in your face!
hurt|Hee! Do it again!|gig
death|That's... not... funny...|gurg
sig_throw|Heads up, stupid!|gig
@pink_snivel 304 1.18 1.10 trog .3 1
idle|He was a lovely boss. He only hit us on Tuesdays.|sniv
alert|Are you Gregg? You look like a Gregg!|sniv
attack|This is for the boss!
hurt|Oh, that's just typical!|sniv
death|Boss? Is that you?|gurg
@pink_dribble 472 1.12 1.02 trog .45 1.05
idle|I'm carrying his blood. It's gone a bit thick.|sniv
alert|Don't look at me, I'm grieving!|sniv
attack|Have some sorrow!
hurt|You made me spill him!
death|Pour me... in the bag...|gurg
@pink_mope 132 1.0 .95 trog .4 1.15
idle|This was his thigh. We were very close.|sniv
alert|Oh good. Someone to blame.
attack|Meet the boss!
hurt|Fine. I deserved that.|sniv
death|Finally.|gurg
@ogre 380 .66 .72 ogre .4 1.05
idle|I carved this bird. Say it's pretty.
idle|Gnomes go in the pot. Boots go on the club.
alert|Who's been touching my door?|low
alert|Something small is breathing in here.
attack|Flat!
attack|Come here, crumb!|low
hurt|Agh! That one was full!
hurt|My face! My other face!
death|Look after... my bird...|low
@mutant_boil 792 1.05 1.0 mutant .4 1
idle|Mmm, hot. It's all hot. Don't poke it.
alert|No stick! No stick today!
attack|Pop! Pop! Pop!
hurt|Aah! It's leaking!
death|Oh. That's better.
sig_free|Off! The collar's off!
@mutant_paw 400 .85 .86 mutant .5 1
idle|Big hand hungry. Little hand sad.
alert|Not back in the cage! Not back!
attack|Big hand says no!
hurt|Ow! Bad! Bad!
death|Hold... my hand...
sig_free|Open! Open! Now I hit everybody!
@mutant_eyes 152 .95 .95 mutant .4 1
idle|I can't see you with any of these.
alert|Who's there? Who's there? Who's there?
attack|I hear your heart!
hurt|Not the eyes! Not any of the eyes!
death|It's dark. It was always dark.
sig_free|Is that the door? I smell the door!
@mutant_snout 760 .92 .84 mutant .45 1.05
idle|You smell like outside. Say something about outside.
alert|Sniff, sniff! Boots! Boots!
attack|I'll wear your ears!
hurt|My nose! It's my best nose!
death|Smells like... rain...
sig_free|Loose! We're loose! Where's the big one sleep?
@jorg 436 .82 .84 wight .3 1.15
idle|I had a mind once. Someone left the lid open.
idle|Stand up straight. You are about to die.
alert|Another thief of quiet rooms.
alert|Kneel, or be made shorter.
attack|Yield!
attack|To the hilt!
hurt|A fair touch.
hurt|That was my king's mail!
death|At last... the White Stag... opens the gate...
@ogbold 804 1.34 1.22 gnome .3 1
idle|You smell that? That's me. That's breakfast.
idle|I washed once. Didn't care for it.
alert|Oi! Something clean's in here!
attack|Breathe this!
hurt|Right in the ripe bit!
death|Bury me upwind.
sig_hat|There's cheese under here. Look.|hat
@grimm 232 1.18 1.10 gnome .5 1
idle|My shield has eaten forty rats. It wants a tall one.
idle|Night is a colour. I wear it.
alert|To me, you rabble! Hammers up!
attack|Kneecaps!
attack|Down with the tall!
hurt|A scratch! Write it down!
death|Tell the stump... I didn't cry...
sig_order|Get round behind it, you turnips!
@loki 332 1.24 1.16 gnome .3 1.12
idle|In my day we were murdered properly.
alert|What? Who? Speak up, I'll kill you.
attack|Mind my back!
hurt|Oh, me hip!
death|About time. I was tired.
@dreblem 136 1.30 1.26 gnome .2 1.12
idle|I'll clean it tomorrow. I'll clean you tomorrow.
alert|Oh no. Do I have to get up?
attack|There. Happy now?
hurt|That was my only shirt!
death|Leave me here. It's comfy.
@dorobold 876 1.38 1.30 gnome .4 .95
idle|I buried a man here. He wasn't finished.|cack
alert|Oh, look at its little face!|cack
attack|Whoopsie!|cack
hurt|Tickles!|cack
death|Best one... yet...|cack
@migmir 788 1.32 1.14 gnome .3 1.1
idle|This batch has a toe in it. For body.
alert|Closed! We're closed! Unless you're an ingredient.
attack|Last orders!
hurt|Not the barrel arm!
death|Somebody... turn the tap off...
sig_drink|Ahh. Tastes like Thursday.|burp
@fimir 500 1.28 1.24 gnome .5 .98
idle|There's a good chop on you. Two, if you'd sit down.
alert|Fresh delivery!
attack|Rump!
attack|Rib!
hurt|That's my cutting hand!
death|Waste... not...
@batabsh 428 1.26 1.18 gnome .35 1.05
idle|Every fish I ever ate is still with me. Here. Hold one.
alert|It's got legs! Spear it before it swims!
attack|Gut it!
hurt|There's a bone in my bone!
death|Throw me... back...
@beb 668 1.16 1.20 gnome .3 1.0
idle|You didn't see me. Good. Keep not seeing me.
alert|Behind you. Made you look.
attack|Boo!
hurt|How did you see me?
death|Nobody... saw that... right?
@moblim 540 1.20 1.08 gnome .4 1.05
idle|I'm not fat, I'm three meals ahead of you.
alert|Ooh! Did somebody order lunch?
attack|Sit on it! Sit on it!
hurt|You've dented the pudding!
death|Is there... any more... cake?
@gribbl 0 1.12 1.18 gnome .45 1.08
idle|The stump weeps, and I lick the bark. That's religion.
idle|Shush. It's dreaming about your hair.
alert|An offering! And it walked here by itself!
attack|For the weeping one!
attack|Root and rot!
hurt|My blood is only sap!
death|Water it... with me...
sig_bless|Bless this knife, and all who sail on it.
@heribotte 240 1.30 1.26 gnome .3 1.12
idle|I've got two teeth left. They're both for you.
alert|Hello, dearie. Mind the hole.
attack|Come to granny!
hurt|Cheeky!
death|Well. That was... a long one.
@lob 112 1.10 1.14 gnome .5 .92
idle|This one's Nib. This one's Stabby. This one's for company.
alert|Pick a knife! Any knife!
attack|That's Nib!
attack|And that's Stabby!
hurt|You bent one!
death|Put the sharp ones... in with me...
@sob 224 1.14 1.24 gnome .5 1.0
idle|My sister says I'm not here. So who's this?|cack
alert|Mine! Mine! I found it in my head!
attack|Stop having a face!
hurt|I felt that yesterday!
death|Oh. There I am.
@meribolle 260 1.26 1.16 gnome .2 1.15
idle|We had such lovely plagues when I was a girl.
alert|Oh! You look like somebody we ate.
attack|Just like old times!
hurt|They don't stab like they used to.
death|I remember this bit.
@jandly 756 1.06 1.10 gnome .3 1.02
idle|The sack's packed. I'm only saying. It's packed.
alert|Not me! They went that way! They're all in hats!
attack|Nothing personal!
hurt|I was on your side! Since just now!
death|I should've left... Tuesday...
sig_betray|The door's open and Grimm's asleep. You didn't hear it from me.
@krob 744 1.52 1.42 gnome .2 .95
idle|I can do the whole alphabet. In burps.|burp
alert|You're really tall and really ugly!
hurt|Ow! I'm telling!
sig_flee|Run away! Run away! Ha ha!
sig_throw|Eat mud!
sig_burp|Better out than in.|burp
@grobe 872 1.45 1.40 gnome .1 1.08
idle|I dropped my beetle down the hole.|sniv
alert|I want to go home. This is home. I want a different one.|sniv
hurt|That's not fair!
sig_flee|Mum! Mum! Muuum!
sig_throw|Leave us alone!
@horiddle 532 1.34 1.32 gnome .4 1.1
idle|I hold the candle. I choose who gets the dark.
alert|I told the stump your name.
hurt|You'll dream about me for that.
sig_flee|It will find you. It finds everybody.
sig_candle|Shall I blow it out?
@sagglow 832 1.30 1.36 gnome 0 1.05
idle|Are you lost? I've got half a biscuit.
alert|Shh. They're all asleep. Go round the left.
hurt|Please don't!
sig_flee|I won't tell! I promise!
sig_gift|Here. It's a good hat. You need it more.
@ramius 636 .98 .90 faun .4 1.06
idle|Do mind the rug. He was a guest.|b0
idle|You've lovely calves. I notice calves.|b1
alert|Ah! Visitors. And no one has buttered them.|b0
attack|Hold still, dear boy!
attack|Mutton dressed as man!
hurt|My good tweed!|b1
hurt|Baa! Barbarian!|b0
death|The kettle... somebody... see to the kettle...|b1
sig_carve|Breast, or leg?|b1
@ewely 292 1.0 1.0 faun .35 1.08
idle|There's pie. Don't ask who.|e1
alert|Oh! You're early. We hadn't lit the oven.|e0
attack|Out of my kitchen!
hurt|Ramius! It hit me!|e1
death|Oh dear. I've gone all over the floor.|e1
@shorny 328 .96 .94 faun .35 1.02
idle|I buried three husbands. One of them complained.|e1
alert|Liar! You've got liar's knees!
attack|Needle!
attack|I knew it!|e0
hurt|Stitch that? I'll stitch you!|e1
death|I told him... never let them... sit down.|e1
@huugal 288 .86 .88 whisper .5 1.2
idle|I have counted every grain of dust. Twice.
idle|Come closer. I have no hands to hurt you.
alert|You are warm. I had forgotten warm.
attack|Forget your name.
attack|Burn cold.
hurt|Careful. There are things in here with me.
death|Silence. At last. No... it is worse.
sig_know|I know what you will die of. It is funny.
@hazrad 388 1.02 .98 plain .2 .9
idle|Late, late, late. The moon won't wait, the newts won't wait.|jar
idle|Was it two drops of bat, or two bats?|jar
alert|Not now! I'm extremely unholy and extremely busy!|jar
attack|Shoo! Shoo!
attack|Have a jar!|jar
hurt|My notes! You're bleeding on my notes!
death|Of all the days... I had an appointment...|fall
sig_jar|Catch, you oaf! Don't breathe it!|jar
@bozurah 736 .94 .90 ghost .2 1.12
idle|Naturally I was taller in life.
alert|Behold! No, not there. Here. Behold me.
hurt|You cannot stab a reputation!
death|I am not fading. You are.
sig_welcome|Welcome, small guest, to the house of Bozurah the Magnificent.
sig_forbid|I forbid it! Whatever it was. Forbidden!
@crab_spider 692 1.42 1.05 spider .4 .92
idle|Good evening. Good evening. Good meat. Evening.
idle|Is it Tuesday? Tuesday. Tuesday. Tuesday.
alert|Mother! Hat! Mother! Hat!
alert|Don't be silly, Margaret!
attack|Butter!
attack|Happy birthday!
hurt|Thank you! Thank you!
death|Is somebody... at the... door?
sig_drop|Mind your head!
@kezek 752 1.7 1.6 burp .5 1.0
idle|Kezek.
idle|Kezek! Kezek.
alert|Kezek?
hurt|Kez!
death|Kezeeek.
sig_burp|Keee zek!
@stump 148 1.18 1.22 stump .5 1.12
idle|Don't go. Everybody goes into the ground, and then they go.
idle|I'm not crying. It's only what's left of them.
alert|You came! I knew your bones by the sound.
attack|Mine!
attack|Hold me!
attack|Stay in the dirt!
hurt|Stop it! That one was my favourite!
hurt|I'll tell! I'll tell the dark!
death|It's cold. Put them back in. Put them back.
@face_codger 248 .92 .88 root .4 1.12
idle|I was a big oak's knee, once. Long story. Sit.
idle|Got a coin? Gold rots so nicely.
hurt|Leave my nose! It took a century!
sig_laugh|Ha ha! Oh, my sap.|rust
sig_take|Mmm. That's a proper old penny.|rust
sig_fade|Off you go. I'm growing.|rust
@face_pipsqueak 208 1.35 1.30 root .3 .95
idle|Ask me something! Ask me! I don't know anything!
idle|They put me lowest because I bite worms.
hurt|Ouch! Bully!
sig_laugh|Hee hee! He fell for it!|rust
sig_take|Shiny! Shiny in my tummy!|rust
sig_fade|Bye! Bye! Come back! Bye!|rust
@face_dandy 360 1.0 .98 root .3 1.05
idle|Moss is very in, this century.
idle|Admire the left side. The right has beetles.
hurt|Not the profile!
sig_laugh|Ha! Exquisite. Do fall over again.|rust
sig_take|For me? You have almost got taste.|rust
sig_fade|I shall withdraw. Try to cope.|rust
@warrior_figment 216 .98 .98 ghost .15 1.0
idle|Hold the stairs. Just hold the stairs.
alert|White League! Shields up!
attack|For the stag!
attack|Back, lizard!
hurt|I'm still standing!
hurt|It's only blood!
death|Did we win? Somebody... tell me we won.|clnk
@hunter 592 .90 .92 ghost .4 .98
idle|The deer had my wife's voice. I shot it twice.
idle|Run. It's no good if you don't run.
alert|There! There! Two legs! It counts!
attack|Bleed for the dogs!
attack|Antlers! Show me your antlers!
hurt|Ha! It kicks!
hurt|I've been killed better!
death|Call off the dogs. I'm... I'm the deer.
sig_loose|Take it, Gnash! Take it, Howl!
@lizardman_blue_a 740 .80 .80 lizard .4 1.15
idle|Ossa teth. Ossa teth. Oolu.
alert|Kasht! Kasht ur tah!
attack|Hesh ka!
hurt|Assk! Rraah!
death|Oolu... oolu... teth.|gurg
@lizardman_blue_b 700 .88 .86 lizard .4 1.2
idle|Sess oolu, sess oolu, mah.
alert|Irrak? Irrak tah!
attack|Tah! Tah!
hurt|Keth! Asha!
death|Mah... sess...|gurg
sig_drum|Oo! Lah! Oo! Lah!
@lizardman_blue_c 520 .76 .74 lizard .5 1.2
idle|Blue is the door. Blue. Is. Door.
alert|Dry one! Dry one walks!
attack|Skin you!
hurt|Good. More red.
death|Oh. The door.|gurg
sig_incense|Breathe the grandfather. Breathe him in.
@lizardman_blue_d 808 .84 .90 lizard .5 1.35
idle|I was egg. I was king. Now I sway.
alert|The young ones see a man. I see soup.
attack|Too slow... still sharp.
hurt|Take care. I am old as stairs.
death|Back... in the egg...|gurg
'''
# extra signatures and wordless clips for those who also speak
def ex(id, **c): cre(id, CRE.get(id, {}).get('rate', 1.), **{k: pool(f'{id}_{k}', lu, *f) for k, (lu, *f) in c.items()})
ex('old_gregg', sig_bellow=(L_HIT, lambda r: M(2., (0, throat(r, 1.7, (60, 105, 118, 70), ('o', 'a', 'uh'), (.1, 1, .9, 0), 1.5, .8, .25), .9), (0, bub(r, 1.8, 170, .008), .35))))
ex('nancy_fingers', sig_pick=(L_IDLE, lambda r: M(1.3, *[(.11 * i, clack(r, 2600, t60=.012), .5) for i in range(5)], (.6, squelch(r, .5, 700, 4500, 18), .5))))
ex('tomfool', sig_giggle=(L_IDLE + 2, *[lambda r, i=i: (lambda x: plus(x, bub(r, len(x) / SR, 120, .007) * .8, .4))(cat(laugh(r, 6 + 2 * i, 330 + 40 * i, .95, .5, .07, .045, 1.02, ('i', 'e')), hiss(r, .25, (0, 1, 0), (700, 3500)) * .3, laugh(r, 8, 300, .95, .6, .075, .04, 1.03, ('e', 'uh')), gap=.05)) for i in (0, 1)]))
ex('ogre', sig_breath=(L_HIT, lambda r: M(4., (0, hiss(r, 1.7, (0, .4, 1, .9), (180, 700), (500, 2200)), .6), (.2, bub(r, 1.5, 120, .012), .35), (1.75, throat(r, 2.1, (58, 74, 66, 40), ('a', 'uh', 'o'), (.6, 1, .9, 0), 2.3, .9, .6, noise=(200, 5000)), 1.), (1.8, bub(r, 1.7, 260, .012), .35))), sig_sleep=(L_IDLE + 2, lambda r: M(4.4, (0, throat(r, 1.7, (26, 34, 40), ('u', 'uh', 'o'), (0, .7, 1, .1), 2.4, .8, .55, .12, noise=(150, 2500)), .9), (1.8, chatter(r, .2, (14, 20), 260, 'wood'), .15), (2.2, hiss(r, 1.6, (0, 1, .5, 0), (250, 1100)), .4), (2.4, throat(r, 1.2, (54, 40), ('u',), (0, 1, 0), 2.4, .4, .4), .3))), sig_song=(L_SAY, lambda r: comp(sub(sung(r, 'Little gnome, little gnome, where are your feet? Gone in the gravy, and good with the meat.', 'ogre', [82, 82, 98, 82, 73, 98, 110, 98, 82, 73, 82, 65], .72, tempo=1.45), .5), 1.8)))
_kt = lambda r, d: M(d, (0, V('mcl_potions_bottle_pour', .9), .6), (.7, V('mcl_potions_bottle_pour', 1.05), .5), (.0, bub(r, d - .1, int(70 * d), .005), .25), (.02, strike(r, body(r, 'ceramic', 1500, .15), .0004, .3), .2))
ex('ramius', sig_tea=(L_SAY - 1, lambda r: M(4.6, (0, _kt(r, 1.7), .55), (1.6, FX['faun'](r, formant(warp_t(tts('One lump of sugar, or two of you?', 'ramius', 1.05), .98), .92), .4), .8), (4.0, strike(r, body(r, 'ceramic', 1750, .2), .0004, .3), .25), (4.12, strike(r, body(r, 'ceramic', 2100, .15), .0004, .3), .15))), sig_bleat=(L_HIT - 1, lambda r: bleat(r, 205, 1.1, 1.2)))
ex('ewely', sig_bleat=(L_IDLE + 1, lambda r: bleat(r, 340, .9, .95))); ex('shorny', sig_bleat=(L_IDLE + 1, lambda r: cat(bleat(r, 290, .5, 1.), bleat(r, 270, .8, 1.), gap=.12)))
ex('grimm', sig_shield=(L_HIT, lambda r: M(1.2, *[(.33 * i, K('impactPlank_medium_00%d' % i, 1.05), .7) for i in range(3)], *[(.33 * i, clatter(r, .15, 5, 1500), .4) for i in range(3)])))
ex('dorobold', sig_laugh=(L_SAY, lambda r: comp(laugh(r, 11, 400, .72, .45, .085, .04, 1.03, ('ae', 'i')))))
ex('hazrad', sig_mutter=(L_IDLE, lambda r: M(1.4, *[(.18 * i + .1, strike(r, body(r, 'glass', r.uniform(1500, 2600), .22), .0004, .3), r.uniform(.2, .5)) for i in range(6)], (0, K('handleSmallLeather', .9), .3))))
ex('huugal', sig_flame=(L_IDLE, lambda r: far(r, M(2.4, (0, _hum(r, 2.2, 110), .35), (0, hiss(r, 2.3, (0, 1, .5, 1, 0), (300, 1500)), .45), (.4, chatter(r, .5, (5, 9), 1300), .3)), .2, 1.)))
ex('hunter', sig_horn=(L_HIT, lambda r: far(r, horn(r, 3.4, [147, 147, 220, 218, 220, 294, 285, 290]), .4, 2.4)), sig_bow=(L_HIT - 3, lambda r: far(r, mix(1.4, (0, FILES['bow_draw'][0](r), .5), (1.0, FILES['bow_shot'][0](r), .9)), .3, 1.3)))
ex('warrior_figment', sig_shield=(L_HIT - 1, lambda r: far(r, FILES['block_shield_1'][0](r), .3, 1.2)))
ex('crab_spider', sig_click=(L_IDLE, lambda r: M(1.1, (0, chatter(r, .5, (24, 34, 14), 2100, 'ceramic'), .7), (.55, _st(r, .5, [120, 200], 2000), .4))), sig_skitter=(L_IDLE, lambda r: clatter(r, 1.1, 34, 2400, 'ceramic')), sig_hiss=(L_HIT - 1, lambda r: M(1., (0, hiss(r, .9, (.1, 1, .8, 0), (2000, 7000)), .6), (0, throat(r, .85, (500, 780, 640), ('i', 'ae'), (.2, 1, 0), .5, .8, .5), .6))))
ex('stump', sig_laugh=(L_HIT, lambda r: far(r, M(3.2, (0, cat(laugh(r, 5, 380, .8, .3, .12, .07, .96, ('e', 'i')), laugh(r, 7, 330, .85, .6, .11, .05, .88, ('a', 'uh'))), .7), (.15, giggle(r, 9, 290, .95, .12, .06), .5), (1.2, _gr(r, 1.7, [30, 60, 14], (0, 1, .8, 0), 95), .5), (1.3, throat(r, 1.6, (70, 58, 32), ('a', 'o'), (0, 1, 0), 2.3, .8, .4), .45)), .2, 1.2)),
    sig_charm=(L_SAY, lambda r: far(r, FX['stump'](r, sung(r, 'Lie down, lie down, the moss is deep. I will hold you while you sleep.', 'stump', [330, 392, 370, 330, 294, 330, 277, 294, 330, 247, 262, 220], 1.12, tempo=1.6, vib=.03), .25), .15, 1.4)),
    sig_rage=(L_HIT, lambda r: far(r, M(2.9, (0, throat(r, 2.3, (420, 760, 820, 600, 340), ('e', 'a', 'ae'), (.1, 1, 1, .8, 0), .8, .7, .3), .7), (.1, _gr(r, 2.5, [30, 130, 170, 60], (0, 1, 1, 0), 110), .8), (.2, throat(r, 2.3, (52, 84, 92, 50), ('o', 'a', 'uh'), (0, 1, 1, 0), 2.6, .9, .45), .7), (.3, snaps(r, 2., 30, 70, 1500, 900, .007), .3)), .15, 1.)), sig_weep=(L_IDLE + 1, lambda r: far(r, M(2.8, (0, wood_voice(r, 2.4, (420, 330, 390, 300, 360, 250), ('u', 'uh', 'i', 'uh', 'u'), (0, 1, .1, .9, .15, .7, 0)), .8), (0, _gr(r, 2.6, [12, 20, 9], (0, .6, 1, 0), 85), .5)), .15, 1.)))
for i, q in (('a', 1.), ('b', 1.12), ('c', .88), ('d', .8)): ex('lizardman_blue_' + i, sig_croak=(L_IDLE, lambda r, q=q: _lz(r, 1.1, (48 * q, 70 * q, 40 * q), (0, 1, .6, 0), s=1.3 / q ** .5)))
for i in 'abcd': CRE['lizardman_blue_' + i].setdefault('attack', []).append('lizardman_blue_growl'); 
pool('lizardman_blue_growl', L_HIT, lambda r: _lz(r, .6, (90, 160, 100), (.3, 1, 0)))
_dr = lambda r, f: norm(plus(thud(r, f, .35, .3), puff(r, .06, 300, 2500, .001, .01), .3)); ex('lizardman_blue_b', sig_drumbeat=(L_IDLE + 2, lambda r: M(2.4, *[(t, _dr(r, f), g) for t, f, g in ((0, 88, 1), (.3, 118, .5), (.45, 118, .6), (.6, 88, .9), (1.2, 88, 1), (1.5, 118, .5), (1.65, 118, .6), (1.8, 80, 1))])))
FO = lambda r, x: far(r, plus(x, bub(r, len(x) / SR, int(100 * len(x) / SR) + 3, .007), .35), .22, 1.1)
cre('lizard_figment', 1., **{k: pool('lizard_figment_' + k, lu, *f) for k, lu, f in (('idle', L_IDLE, [lambda r: FO(r, _lz(r, 1.8, (40, 55, 34), (0, 1, .5, 0), s=1.7)), lambda r: FO(r, cat(*[_lz(r, .35, (60, 90, 50), (0, 1, 0), .7, s=1.7) for _ in range(3)], gap=.12))]), ('alert', L_HIT, [lambda r: FO(r, _lz(r, 1.7, (70, 150, 165, 80), (.1, 1, 1, 0), .4, ('uh', 'a', 'ae'), 1.6))]), ('attack', L_HIT, [lambda r: FO(r, _lz(r, .8, (90, 190, 120), (.3, 1, 0), .4, ('a', 'ae'), 1.6)), lambda r: FO(r, M(.8, (0, _lz(r, .6, (130, 170, 90), (.4, 1, 0), .4, s=1.6), .9), (.5, clack(r, 500, 'wood'), .8)))]), ('hurt', L_HIT, [lambda r: FO(r, _lz(r, .5, (220, 170, 90), (1, .9, 0), .4, ('ae', 'a'), 1.5)), lambda r: FO(r, _lz(r, .6, (170, 240, 110), (.6, 1, 0), .5, s=1.5))]), ('death', L_HIT, [lambda r: FO(r, _lz(r, 2.5, (190, 150, 80, 40, 20), (.6, 1, .8, .5, 0), .55, ('ae', 'a', 'uh', 'u'), 1.7))]), ('sig_rabid', L_HIT - 1, [lambda r: FO(r, cat(*[_lz(r, .16, (120, 230, 140), (.2, 1, 0), .4, ('ae', 'e'), 1.5) for _ in range(5)], gap=.05))]))})

def cast():
    cur = None
    for ln in CAST.strip().splitlines():
        if ln[0] == '@': w = ln[1:].split(); cur = w[0]; spk, P, F, fxn, d, tm = w[1], *map(float, w[2:4]), w[4], *map(float, w[5:7]); SPK[cur] = int(spk); continue
        clip, text, *tag = ln.split('|'); c = CRE.setdefault(cur, {}); l = c.setdefault(clip, []); k = f'{cur}_{clip}_{sum(1 for q in l if q in SPEECH) + 1}' if not clip.startswith('sig_') else f'{cur}_{clip}'
        SPEECH[k] = dict(text=text, spk=int(spk), P=P, F=F, kind=fxn, d=d, tempo=tm * TEMPO.get(clip, 1.), curve=DEF.get(clip, (1.,)), take=TAKE.get(k, 0)); l.insert(sum(1 for q in l if q in SPEECH) - 1 if 0 else len([q for q in l if q in SPEECH]), k); c.setdefault('rate', 1.); c.setdefault('lines', {})[k] = text
        def f(r, k=k, tag=tag): y = speech(r, **SPEECH[k]); return TAG[tag[0]](r, y) if tag else y
        FILES[k] = (f, L_SAY + (1 if clip in ('attack', 'hurt') else 0) - (1.5 if clip == 'idle' else 0))
SPK, TAKE = {}, {}
cast()
LOOPS = {'heartbeat_loop'}

# ================= build =================
def encode(x, p): k = 80 if len(x) < SR * .8 else 64; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{k}k', '-compression_level', '0', '-map_metadata', '-1', '-id3v2_version', '0', '-fflags', '+bitexact', p], input=x.astype(np.float32).tobytes(), check=True)
def render(k): f, lu = FILES[k]; r = rng('creature/' + k); return mastered(r, f(r), lu, k in LOOPS)
def write_json():
    C = {}
    for id, c in CRE.items(): C[id] = {**{k: v for k, v in c.items() if k not in ('rate', 'lines')}, 'rate': c['rate'], 'lines': c.get('lines', {})}
    json.dump(dict(creatures=C, gore=GORE), open(ROOT + '/assets/creatures/sounds.json', 'w'), indent=0, ensure_ascii=False); return C
def main(a):
    import time; os.makedirs(OUT, exist_ok=True); C = write_json(); t0 = time.time(); bad = []
    for k in FILES:
        p = f'{OUT}/{k}.mp3'
        if a and not any(k.startswith(q) for q in a): continue
        if not a and os.path.exists(p) and not os.environ.get('FORCE'): continue
        try: encode(render(k), p)
        except Exception as e: import traceback; tb = traceback.extract_tb(e.__traceback__)[-1]; bad.append((k, repr(e)[:90], tb.name, tb.lineno))
    used = {f for c in C.values() for q, v in c.items() if isinstance(v, list) for f in v} | {f for v in GORE.values() for f in v}
    print(len(C), 'creatures', len(FILES), 'files; unused', sorted(set(FILES) - used), 'missing', [f for f in used if not os.path.exists(f'{OUT}/{f}.mp3')][:20], '%.2f MB' % (sum(e.stat().st_size for e in os.scandir(OUT)) / 1e6), '%.0fs' % (time.time() - t0)); print('ERR', bad[:12], len(bad))
if __name__ == '__main__': main(sys.argv[1:])
