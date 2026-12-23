"""Ambient beds, 64 s each, seamless. Pads use the PADsynth idea: harmonics smeared in the spectrum with random phase, so the period is exactly the loop."""
from lib import *
from oneshots import K, V, thud, puff
from loops import howl, voice, ev, B, bubble, insect, crackle
L = {}
def bed(name, tgt=-17., d=64):
    def dec(f): L[name] = (d, f, tgt); return f
    return dec
VOW = dict(oo=[(300, 90, 1.), (800, 130, .25), (2300, 250, .05)], oh=[(450, 100, 1.), (880, 130, .45), (2400, 250, .06)], ah=[(680, 130, 1.), (1100, 150, .6), (2600, 300, .16)], mm=[(240, 80, 1.), (1000, 200, .06), (2200, 300, .02)])
def pad(r, N, notes, slope=1.4, bw=28, nh=24, odd=1., vow=None, fmax=6000, gains=None):
    """notes in Hz; bw = smear of the fundamental in cents (grows with harmonic number)"""
    F = SR / N; S = np.zeros(N // 2 + 1, complex)
    for j, f0 in enumerate(notes):
        g0 = gains[j] if gains else 1 / (j + 2) ** .25
        for h in range(1, nh + 1):
            f = f0 * h * (1 + .0004 * h); 
            if f > fmax: break
            g = g0 * h ** -slope * (odd if h % 2 == 0 else 1.)
            if vow: g *= .03 + sum(a / (1 + ((f - c) / w) ** 2) for c, w, a in VOW[vow])
            s = max(1.2, f0 * (2 ** (bw / 1200) - 1) * h ** .9 / F); c = f / F; a, b = max(1, int(c - 4 * s)), min(N // 2, int(c + 4 * s) + 1); k = np.arange(a, b); S[a:b] += g / np.sqrt(s) * np.exp(-.5 * ((k - c) / s) ** 2) * np.exp(2j * np.pi * r.random(b - a))
    x = irfft(S, N); return x / x.std()
def win(N, t0, d, a=6., b=6.):
    """periodic swell: rises for a s, lasts d s in all, falls for b s"""
    t = (np.arange(N) / SR - t0) % (N / SR); return (np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) * np.cos(np.pi / 2 * np.clip((t - (d - b)) / b, 0, 1))) ** 2 * (t < d)
def chords(r, N, seq, ov=7., **k):
    """slow crossfaded harmony; seq = [(start, notes), ...] round the loop"""
    D = N / SR; o = np.zeros(N)
    for i, (t, ns) in enumerate(seq): e = seq[(i + 1) % len(seq)][0] + (D if i == len(seq) - 1 else 0); o += pad(r, N, ns, **k) * win(N, t, e - t + ov, ov, ov)
    return o
def air(r, N, f, w, per=3., lo=.3, p=1.): return shaped(r, N, lambda q: bell_(q, f, w)) * slow(r, N, per, lo, 1., p)
def swell(x, a, b): n = len(x); return x * np.minimum(1, np.arange(n) / (a * SR)) ** 1.5 * np.minimum(1, np.arange(n)[::-1] / (b * SR)) ** 1.5
def bowed(r, f, d, kind='glass', a=1.2): q = np.array(RAT[kind]); t = T(d); x = sum(1 / (1 + i) ** 1.3 * np.sin(2 * np.pi * f * m * t + .6 * np.sin(2 * np.pi * r.uniform(3, 5) * t) + r.uniform(0, 6)) * np.exp(-t * i * .15) for i, m in enumerate(q) if f * m < 9000); return norm(swell(x, a, d - a))
def tine(r, f, det=0.): f *= 2 ** (det / 1200); k = np.array([1, 1.001, 6.27, 17.5]); return strike(r, modes(r, f * k, np.array([3., 2.4, .5, .12]), np.array([1, .35, .20, .10]), 3.), .0009, .12)
def mallet(r, f, t60=.7, kind='bar', tilt=1.5): return strike(r, body(r, kind, f, t60, tilt, .9, .002, rnd=.2), .0022, .05)
def play(b, notes, fn, g=1.):
    for t, f, v in notes: cadd(b, fn(f), t, g * v)
    return b
Hz = lambda m: 440 * 2 ** ((m - 69) / 12)
@bed('amb_forest', -17.5)
def _(r, N):
    D = N / SR; h = [(0, [50, 57, 60, 64, 69]), (21, [46, 53, 57, 64, 69]), (42, [43, 55, 58, 62, 69, 76])]; b = chords(r, N, [(t, [Hz(n) for n in c]) for t, c in h], vow='ah', bw=34, slope=1.1); b = .075 * b + .03 * chords(r, N, [(t, [Hz(n + 12) for n in c[2:]]) for t, c in h], vow='oh', bw=55, slope=1.3) * slow(r, N, 5, .1, 1.)
    b += .018 * cstretch(r, hp(rec('blanket/birds')[int(50 * SR):int(80 * SR)], 1200), D, .5, pitch=.5) * slow(r, N, 6, .2, 1.); b += .035 * air(r, N, 420, 1., 4, .3) + .012 * air(r, N, 3200, .9, 2.5, .1, 2.); w = np.zeros(N)
    for t, m, g in ((3, 81, .7), (7.5, 76, .5), (14, 84, .5), (24, 81, .7), (29.5, 77, .5), (31, 76, .35), (44, 86, .5), (47.5, 81, .5), (55, 82, .6), (57, 81, .35)): x = tine(r, Hz(m)); cadd(w, x[::-1] * .5, t - 3, g * .10); cadd(w, x, t, g * .16)      # each note breathes in before it sounds
    w = croom(r, clp(w, 3500), 1.2, 4.5, .35, bright=3000, size=2.); return croom(r, b, .5, 4., .7, bright=2600) + w * .7
@bed('amb_roots', -17)
def _(r, N):
    D = N / SR; b = .09 * pad(r, N, [Hz(28), Hz(35), Hz(40)], 1.1, 22, vow='mm') + .035 * pad(r, N, [Hz(52), Hz(53)], 1.6, 18, vow='oo') * win(N, 26, 26, 11, 11) + .028 * pad(r, N, [Hz(47), Hz(54), Hz(59)], 1.4, 30, vow='oo') * win(N, 58, 24, 10, 10)
    cs = np.concatenate([K('creak1', .35), K('creak2', .3), K('doorOpen_2', .35)]); b += .05 * clp(cstretch(r, cs, D, .22, pitch=.6), 1500) * slow(r, N, 4, .15, 1., 1.6); b += .05 * air(r, N, 75, .7, 2., .4) + .022 * air(r, N, 330, .8, 3., .1, 2.); w = np.zeros(N)
    for t in (4.5, 13.2, 25.8, 38.1, 39.0, 52.7): cadd(w, thud(r, r.uniform(44, 58), .7, .4), t, .30); cadd(w, clp(np.pad(K('impactWood_heavy_00%d' % r.integers(5), .5), 500), 600), t, .25)
    for t in (9., 21., 33., 47., 58.): cadd(w, grains(r, 2.4, 60, (500, 3200), (.002, .010), .35, lambda r, n: r.gamma(1.6, .4, n)), t, .22)            # soil trickling
    for t, d, f0 in ((16.5, 3.5, 150), (43., 4., 125), (61., 3., 180)): cadd(w, norm(creak(r, d, [5, 9, 7, 14, 10, 6], .25, [0, .6, 1, .5, .9, .3, 0], .8, f0=f0, t60=.16, contact=.0014, tilt=.9)), t, .10)
    return b + croom(r, w, .8, 2.4, .6, bright=900)
@bed('amb_burrow', -18)
def _(r, N):
    D = N / SR; c = [(0, [41, 48, 57, 60, 64]), (20, [46, 53, 57, 62]), (36, [41, 49, 56, 60]), (48, [48, 52, 58, 62])]; b = .07 * chords(r, N, [(t, [Hz(n) for n in x]) for t, x in c], ov=6, slope=1.7, bw=16, odd=.5, fmax=2500)      # warm reed organ; the third chord is the wrong one
    b = cwarp(b, .0011 * np.sin(2 * np.pi * np.arange(N) / N * 37)); w = np.zeros(N); beat = .62; ph1 = [(0, 77), (1, 81), (2, 84), (3, 82), (5, 79), (6, 76), (7, 79), (9, 77)]; ph2 = [(0, 84), (1, 82), (2, 81), (3, 79), (5, 77), (6.2, 76), (7.6, 73)]; ph3 = [(0, 77), (1.1, 81), (2.4, 84), (4.1, 88), (6.6, 85)]
    for t0, ph, slowd, g in ((5., ph1, .008, 1.), (27., ph2, .03, .8), (49., ph3, .06, .65)):
        for k, m in ph: t = t0 + beat * k * (1 + slowd * k); det = r.normal(-6, 5) + (-46 if m in (76, 73) else 0) + (-22 if m == 88 else 0); cadd(w, tine(r, Hz(m), det), t, g * r.uniform(.8, 1.05)); cadd(w, puff(r, .03, 2500, 8000, .0005, .003), t, .05)
    w = cwarp(w, .0016 * np.sin(2 * np.pi * np.arange(N) / N * 29) + .0005 * np.sin(2 * np.pi * np.arange(N) / N * 211)); w = croom(r, clp(w, 4200), .8, 1.8, .6, bright=2500); b += .10 * w; tk = [strike(r, body(r, 'wood', f, .035, .5), .0004, .5) for f in (1350, 1120)]
    for k in range(64): cadd(b, tk[k % 2], k + .1, .028 * r.uniform(.8, 1.1))                             # clock behind a wall
    b += .020 * air(r, N, 120, .8, .5, .4) + .06 * clp(crackle(r, D, 150), 3500); return croom(r, b, .2, .8, bright=2200)
@bed('amb_wizard', -17.5)
def _(r, N):
    D = N / SR; b = .055 * chords(r, N, [(0, [Hz(m) for m in (37, 49, 56, 63, 67)]), (22, [Hz(m) for m in (37, 49, 55, 61, 65, 71)]), (43, [Hz(m) for m in (35, 47, 54, 61, 65)])], vow='oh', bw=24, slope=1.); b += .03 * pad(r, N, [Hz(75), Hz(79), Hz(85)], 2.2, 9, 6) * slow(r, N, 4, 0, 1., 1.8); w = np.zeros(N)
    for t, m, d in ((1, 73, 8), (7, 79, 7), (13, 75, 8), (20, 83, 6), (27, 77, 9), (34, 71, 8), (41, 85, 6), (46, 78, 8), (54, 73, 9), (58, 79, 7)): cadd(w, bowed(r, Hz(m), d, a=2.6), t, .10); cadd(w, bowed(r, Hz(m) * 1.004, d, a=3.2), t + .2, .06)
    for t in (10.5, 31.2, 50.4):                                                                       # a chime whose pitch droops
        q = T(3.4); f = 1244.5 * r.choice([1, .794, 1.122]); x = sum(a * np.sin(2 * np.pi * np.cumsum(f * m * (1 - .02 * (q / 3.4) ** 2)) / SR) * np.exp(-q * z) for m, a, z in ((1, 1, 1.6), (2.76, .4, 2.6), (5.4, .15, 5))); cadd(w, fade(x, .002, .2), t, .06)
    for k in range(70): cadd(w, fade(np.sin(2 * np.pi * r.choice([2217, 2489, 2794, 3136, 3520]) * T(.09)) * np.hanning(int(.09 * SR)), .001, .001), (r.normal(r.choice([16, 37, 60]), 2.4)) % D, .012 * r.random())
    b += .03 * pad(r, N, [69.3, 103.9], 1., 8, 8) * (1 + .4 * np.sin(2 * np.pi * np.arange(N) / N * 32)) + .008 * air(r, N, 1500, .8, 3, .1, 2.); return croom(r, b, .5, 3.5, .7, bright=3500) + croom(r, w, 1., 5., .4, bright=4200, size=2.)
@bed('amb_river', -17.5)
def _(r, N):
    D = N / SR; b = .07 * chords(r, N, [(0, [55, 82.4, 164.8, 220, 246.9]), (24, [49, 98, 146.8, 220, 293.7]), (44, [58.3, 87.3, 174.6, 220, 261.6])], ov=9, bw=30, slope=1.35, vow='oo'); st = rec('blanket/stream')[int(40 * SR):int(70 * SR)]; b += .035 * clp(cstretch(r, st, D, .12, pitch=.35), 900) * slow(r, N, 2.5, .3, 1.); b += .02 * howl(r, N, [220, 329.6, 440, 659], .012, 4., 2.5); w = np.zeros(N)
    for t, f, d in ((9, 110, 7), (17, 82.4, 8), (34, 98, 7), (53, 116.5, 8)): x = voice(r, d, [f * .985, f, f, f * .97], [(260, 600, 1500), (400, 760, 1700), (300, 620, 1500)], .25, .006, 0, 1500); cadd(w, swell(x, 2.6, 3.4), t, .10)         # fog-horn calls from downstream
    bt = rec('blanket/boat'); b += .025 * clp(cstretch(r, bt[:int(30 * SR)], D, .3, pitch=.45), 1200) * slow(r, N, 5, .1, 1.)
    for t, a in ((5, 4.6), (29, 12.), (48, 22.)): cadd(w, fade(clp(vari(bt[int(a * SR):int((a + 3.) * SR)], .6), 1500), .3, .6), t, .10)
    return b + croom(r, w, 1., 5.5, .3, bright=1300, size=2.5)
@bed('amb_halls', -17)
def _(r, N):
    D = N / SR; b = .045 * howl(r, N, [98, 147, 233, 311, 466, 622], .03, 4., 2.2) + .04 * pad(r, N, [49, 49.6, 98.3], .9, 6, 14) * (1 + .25 * np.sin(2 * np.pi * np.arange(N) / N * 56)); b += .03 * pad(r, N, [Hz(55), Hz(56), Hz(62)], 1.5, 22, vow='oo') * win(N, 14, 30, 12, 12) + .024 * pad(r, N, [Hz(53), Hz(59), Hz(66)], 1.5, 26, vow='oh') * win(N, 48, 26, 11, 11)
    m = np.concatenate([K('drawKnife%d' % i, .4) for i in (1, 2, 3)] + [K('impactMetal_heavy_001', .5)]); b += .03 * chp(cstretch(r, m, D, .4, pitch=.45), 150) * slow(r, N, 5, .1, 1., 2.); w = np.zeros(N)
    for t, g, s in ((6.3, 1., .45), (19.8, .6, .6), (20.45, .35, .62), (33.7, .9, .4), (46.2, .5, .7), (55.9, .8, .5)): cadd(w, np.pad(K('impactMetal_heavy_00%d' % r.integers(5), s), 200), t, .28 * g); cadd(w, strike(r, body(r, 'plate', 150 * s * 2, 1.6, .7), .002, .2), t, .16 * g)
    cadd(w, norm(creak(r, 3.6, [30, 44, 60, 52, 38], .05, [0, .5, 1, .6, .8, 0], .3, f0=430, t60=.35, kind='plate')), 26., .05); b += .02 * air(r, N, 700, 1.1, 2.5, .2, 1.6); return croom(r, b, .4, 3., .8, bright=1800) + clp(croom(r, w, 1.4, 5.5, .15, bright=1500, size=3.), 2200)
@bed('amb_ogre', -16.5)
def _(r, N):
    D = N / SR; t = np.arange(N) / SR; br = .5 + .5 * np.sin(2 * np.pi * t * 9 / D - .7); b = .085 * pad(r, N, [49, 50.1, 73.4], .75, 20, 30, vow='ah', fmax=1800) * (.45 + .55 * br ** 1.5) + .05 * pad(r, N, [46.2, 69.3, 98], .9, 20, 26, vow='oh', fmax=1600) * win(N, 28, 28, 10, 10) + .02 * pad(r, N, [Hz(55), Hz(61)], 1.2, 40, vow='ah') * win(N, 8, 24, 11, 11); b += .05 * air(r, N, 58, .4, 1.5, .4); b += .022 * air(r, N, 480, .7, 1., .2) * br ** 2; w = np.zeros(N)
    for tt in (3.5, 4.6, 24., 25.1, 45.5, 46.6, 47.7): cadd(w, thud(r, 52, .55, .5), tt, .34); cadd(w, clp(np.pad(K('impactPunch_heavy_00%d' % r.integers(5), .6), 400), 500), tt, .3)
    for tt in (12.2, 36.4, 58.): cadd(w, np.pad(K('metalPot%d' % r.integers(1, 4), .5), 200), tt, .13); cadd(w, strike(r, body(r, 'plate', 210, 1.4, .7), .0015, .2), tt, .16)
    for tt in (17.5, 40.2, 52.9): cadd(w, np.pad(V('mcl_armor_equip_chainmail', .6), 200), tt, .10)
    return sat(b * 1.4, 1.3) / 1.4 * 1.1 + croom(r, w, 1., 2.8, .4, bright=1000, size=2.)
@bed('amb_jungle', -18)
def _(r, N):
    D = N / SR; s5 = lambda k: 146.8 * 2 ** (k / 5 + .012 * np.sin(k * 2.1)); b = .06 * chords(r, N, [(0, [73.4, s5(0), s5(2), s5(4)]), (18, [73.4, s5(-1), s5(1), s5(3), s5(6)]), (38, [65.4, s5(-2), s5(1), s5(4), s5(7)])], ov=8, vow='oo', bw=48, slope=1.2); w = np.zeros(N); pat = [0, 2, 5, 3, 7, 5, 8, 4]
    for t0 in (2, 15.5, 30, 41, 55):
        for k in range(r.integers(4, 9)): cadd(w, mallet(r, s5(pat[(k * 3 + int(t0)) % 8] + 3), .6), t0 + k * .74 + r.normal(0, .02), .13 * r.uniform(.4, 1))         # soft gamelan-like log drum
    for k in range(9): d = r.uniform(.5, 1.3); q = np.linspace(0, 1, int(d * SR)); f = r.uniform(500, 900) * (1 + r.choice([-.35, .5]) * np.sin(np.pi * q * r.uniform(.5, 1.)) ** 2); cadd(w, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 2, r.random() * D, .045)
    ins = insect(r, N, 2650, 21, .4, .6, .9) * .5 + insect(r, N, 3800, 37, .22, .5, .9) * .35; b += .012 * ins; b += .03 * air(r, N, 900, 1., 1.6, .3) * .5 + .010 * air(r, N, 4200, .7, 2., .1, 2.); b += .02 * cstretch(r, B('birds')[int(20 * SR):int(45 * SR)], D, .3, pitch=.33) * slow(r, N, 4, .1, 1.); return croom(r, b, .4, 2.5, .8, bright=2800) + croom(r, w, 1., 3.2, .5, bright=2600, size=1.8)
@bed('amb_crypt', -17.5)
def _(r, N):
    D = N / SR; b = .07 * chords(r, N, [(0, [Hz(m) for m in (38, 50, 51, 57, 62)]), (23, [Hz(m) for m in (37, 49, 50, 56, 61, 68)]), (44, [Hz(m) for m in (34, 46, 53, 57, 58, 65)])], ov=9, vow='oo', bw=26, slope=.95) + .02 * pad(r, N, [Hz(74), Hz(75), Hz(81)], 1.4, 60, 6, vow='ah') * slow(r, N, 6, 0, 1., 2.2); st = rec('vl/mcl_bells_bell_stroke'); b += .03 * cstretch(r, st, D, .6, .05, .8, pitch=.42) * slow(r, N, 6, .2, 1.); w = np.zeros(N)
    for t, g in ((9., 1.), (41.5, .7)): cadd(w, clp(np.pad(vari(st, .55), 400), 1600), t, .14 * g)
    b += .03 * howl(r, N, [294, 440, 587, 880], .02, 4., 2.6) + .014 * air(r, N, 2600, .9, 2.2, .05, 2.4); return croom(r, b, .6, 5., .6, bright=2200) + croom(r, w, 1.2, 6., .2, bright=1500, size=2.5)
@bed('amb_cavern', -17)
def _(r, N):
    D = N / SR; t = np.arange(N) / SR; b = .06 * chords(r, N, [(0, [43.7, 65.4, 98, 196, 277.2]), (30, [41.2, 61.7, 92.5, 185, 246.9, 370])], ov=12, bw=34, slope=1.2, vow='oo'); sh = np.zeros(N)
    for k in range(7): x = ((t / D + k) % 7) / 7; f = 1300 * 2 ** (-7 * x * .8); g = np.sin(np.pi * x) ** 2; ph = 2 * np.pi * np.cumsum(f) / SR; ph += (np.round(ph[-1] / 2 / np.pi) * 2 * np.pi - ph[-1]) * t / D; sh += g * np.sin(ph + 1.2 * np.sin(2 * np.pi * t * 5 / D + k))        # endlessly sinking tone
    b += .022 * sh / sh.std() * slow(r, N, 6, .3, 1.); gg = rec('vl/cave4'); b += .045 * cstretch(r, gg, D, .7, 0, .7, pitch=.6) * slow(r, N, 6, .2, 1.); b += .045 * air(r, N, 62, .5, 2., .4) + .024 * air(r, N, 520, 1.3, 3.5, .1, 2.); w = np.zeros(N)
    for k in range(11): x = bubble(r, r.uniform(.0018, .004), .16); cadd(w, x, r.random() * D, .12 * r.uniform(.3, 1))
    for tt in (11., 37.5, 51.): cadd(w, thud(r, 40, 1., .3), tt, .3); cadd(w, clp(np.pad(K('impactMining_00%d' % r.integers(5), .45), 500), 400), tt, .25)
    return croom(r, b, .5, 5., .7, bright=1800, size=2.) + croom(r, w, 1.6, 7., .15, bright=2200, size=4.)
@bed('amb_lizard', -17)
def _(r, N):
    D = N / SR; t = np.arange(N) / SR; b = np.zeros(N)
    for f0, g in ((82.4, 1.), (123.5, .55), (164.8, .4)):                                                # buzzing drone; a moving resonance picks out one overtone after another
        for h in range(1, 26):
            f = round(f0 * h * D) / D; c = 6 + 4.5 * np.sin(2 * np.pi * t * 3 / D + f0) + 2 * np.sin(2 * np.pi * t * 7 / D); a = h ** -1.0 * (.16 + np.exp(-.5 * ((h - c) / 1.3) ** 2) * 1.5); b += g * a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (1 + .3 * np.sin(2 * np.pi * round(f0 * .01 * D) / D * t * h + h))
    b = .05 * b / b.std() + .035 * pad(r, N, [Hz(52), Hz(53), Hz(59)], 1.3, 26, vow='oh') * win(N, 20, 26, 10, 10) + .02 * pad(r, N, [Hz(56), Hz(59), Hz(65)], 1.3, 26, vow='oo') * win(N, 48, 24, 9, 9); w = np.zeros(N); 
    for tt, ms, d in ((6, (64, 65, 64), 5.), (13.5, (68, 65, 64, 62.7), 6.), (32, (71, 69, 68), 5.), (39.5, (65, 64, 59), 6.), (54, (64, 65, 68, 65, 64), 7.)): c = np.repeat([Hz(m) for m in ms], 6); c = np.convolve(np.pad(c, 2, 'edge'), np.ones(5) / 5, 'valid'); x = voice(r, d, c, [(500, 1000, 2300), (650, 1200, 2500), (420, 900, 2200)], .55, .008, .8, 2600); cadd(w, swell(x, .7, 1.6), tt, .065)      # breathy reed pipe
    for tt in (2.5, 10.8, 18.6, 27., 35.2, 45., 50.5, 61.): 
        for k in range(r.integers(1, 4)): cadd(w, grains(r, .5, 46, (3500, 9000), (.001, .005), .5, lambda r, n: r.gamma(2., .05, n)), tt + k * .42, .13 * .8 ** k)          # sistrum
        cadd(w, thud(r, 76, .45, .35), tt, .22); cadd(w, strike(r, body(r, 'wood', 160, .12, .8), .002, .2), tt, .10)
    b += .012 * air(r, N, 3600, 1., 1.6, .05, 2.2) + .03 * air(r, N, 110, .7, 2.5, .3); return croom(r, b, .3, 2.5, .8, bright=2200) + croom(r, w, 1.1, 3.8, .35, bright=2300, size=2.)
@bed('amb_gnome', -18)
def _(r, N):
    D = N / SR; b = .05 * chords(r, N, [(0, [Hz(m) for m in (43, 50, 59, 62)]), (16, [Hz(m) for m in (40, 47, 55, 62)]), (32, [Hz(m) for m in (36, 48, 55, 64)]), (48, [Hz(m) for m in (38, 50, 57, 62)])], ov=5, slope=1.9, bw=12, odd=.45, fmax=2200); w = np.zeros(N); u = .8
    for t0, ms in ((2.4, (67, None, 71, 74, None, 71, 69, None, None, 67)), (18.4, (64, None, 67, 71, 69, None, 67)), (34.4, (72, 71, None, 67, 64, None, 67, None, 69)), (50.4, (69, None, 66, 62, None, 64, 67))):
        for k, m in enumerate(ms):
            if m: cadd(w, mallet(r, Hz(m), .9), t0 + k * u + r.normal(0, .012), .16 * r.uniform(.6, 1)); 
            if m and k % 3 == 0: cadd(w, mallet(r, Hz(m - 12), 1.1), t0 + k * u, .09)
    b += croom(r, w, .5, 1.4, .8, bright=2200); tk = [strike(r, body(r, 'wood', f, .04, .5), .0005, .4) for f in (980, 820)]
    for k in range(80): cadd(b, tk[k % 2], k * .8 + .05, .022)
    for tt, d in ((12.6, .8), (30.2, 1.1), (46.8, .7), (62.3, .9)): cadd(b, norm(creak(r, d, [26, 40, 33, 50], .12, [0, .7, 1, .4, 0], .5, f0=330, t60=.07)), tt, .02)
    b += .045 * clp(crackle(r, D, 210), 4000) + .02 * air(r, N, 130, .8, .5, .4) + .006 * air(r, N, 600, 1., 3, .3); return croom(r, b, .22, .7, bright=2500)
def render(name):
    from loops import finish_loop
    d, f, tgt = L[name]; r = rng(name); return finish_loop(r, f(r, int(d * SR)), tgt, low=32, high=11000)
