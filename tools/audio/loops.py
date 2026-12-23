"""Seamless environmental loops (circular buffers, see lib.py)."""
from lib import *
from oneshots import K, V, link, shards
L = {}      # name -> (seconds, fn(r, N), LUFS target)
def loop(name, d, tgt=-20.):
    def dec(f): L[name] = (d, f, tgt); return f
    return dec
B = lambda n: rec('blanket/' + n)
def ev(b, x, t, g=1.): return cadd(b, fade(x, .001, .01), t, g)
def crackle(r, D, n, loud=1.):
    """burning wood: tiny steam explosions, power-law loudness, in bursts"""
    b = buf(D); c = r.random(max(3, n // 14)) * D
    for k in range(n):
        t = (r.choice(c) + r.exponential(.09)) if r.random() < .6 else r.random() * D; a = min(1, .06 * (1 + r.pareto(1.3))); f = np.exp(r.uniform(np.log(1100), np.log(7000))) * (1 - .55 * a); d = r.uniform(.0008, .003) * (1 + 3 * a); x = bp(white(r, d * 7 * SR + 80), f * .6, min(f * 1.9, 15000), 1); x *= np.exp(-np.arange(len(x)) / (d * SR)); cadd(b, norm(x), t, a * loud)
        if a > .35: cadd(b, strike(r, body(r, 'wood', r.uniform(260, 700), .05), .0006, .3), t, a * .3 * loud)
    return b
@loop('fire_crackle', 16, -23)
def _(r, N):
    D = N / SR; f = chp(cloop(B('fireplace'), D, 4., 2.), 90); z = shaped(r, N, lambda f: bell_(f, 95, 1.1) + .16 * bell_(f, 420, 1.3)); fl = slow(r, N, .11, .35, 1., 1.3) * slow(r, N, .9, .6, 1.); return nrms(clp(f, 9000, 1), .035) + .026 * z * fl + .55 * crackle(r, D, 230) + .005 * shaped(r, N, lambda f: bell_(f, 3500, 1.2)) * slow(r, N, .4, .5, 1)
@loop('candle_flutter', 8, -26)
def _(r, N): z = shaped(r, N, lambda f: bell_(f, 180, 1.1) + .10 * bell_(f, 1500, 1.2)); return .1 * z * slow(r, N, .07, .05, 1., 2.4) * slow(r, N, .7, .4, 1.) + .13 * crackle(r, N / SR, 14)
@loop('kettle_simmer', 12, -21)
def _(r, N):
    D = N / SR; b = bubbles(r, D, 2600, (.0012, .0065), True, None, 1.1, .12, .5, 1.6) * slow(r, N, .25, .45, 1.); pot = body(r, 'plate', 640, .12, .4, .5); b = nrms(b, .1) + .55 * nrms(cconv(b, pot), .1); b = nrms(b, .09); b += .016 * shaped(r, N, lambda f: bell_(f, 5200, .8)) * slow(r, N, .5, .5, 1.); b += .03 * shaped(r, N, lambda f: bell_(f, 120, .7)); lid = body(r, 'plate', 1450, .16, .45)
    for t in np.concatenate([c + np.cumsum(r.uniform(.05, .12, r.integers(3, 8))) for c in r.random(5) * D]): cadd(b, strike(r, lid, .0005, .3), t, .05 * r.random())
    return clp(b, 9000)
@loop('stove_hum', 12, -22)
def _(r, N):
    D = N / SR; z = shaped(r, N, lambda f: bell_(f, 62, .45) + .5 * bell_(f, 118, .3) + .16 * bell_(f, 236, .25) + .05 * bell_(f, 700, 1.)) * slow(r, N, .35, .6, 1.); f = clp(cloop(vari(B('fireplace'), .7), D, 6., 2.), 900, 2); b = .08 * z + nrms(f, .02); b += .10 * clp(crackle(r, D, 60), 1500)
    for t in (2.3, 6.9, 7.25, 10.4): cadd(b, strike(r, body(r, 'bar', r.uniform(1500, 2300), .25, .5), .0003, .2), t, .045)       # iron ticking as it warms
    return croom(r, b, .2, .5)
def river(r, N, sp, st):
    D = N / SR; s = cloop(vari(B('stream'), sp), D, st, 2.5); return nrms(s, .1)
@loop('river_rush', 18, -18)
def _(r, N):
    D = N / SR; b = .5 * river(r, N, .72, 30) + .8 * river(r, N, 1., 62.) * slow(r, N, 1., .7, 1.); w = rec('vl/env_sounds_water.2'); w = np.concatenate([w[:int(5.8 * SR)]]); 
    for i in range(1, 5): 
        x = rec(f'vl/env_sounds_water.{i}'); x = fade(x[:int(5.9 * SR)], 1.4, 1.4); cadd(b, x, (i - 1) * 4.5, .28)
    z = shaped(r, N, lambda f: bell_(f, 210, 1.) + .5 * bell_(f, 900, 1.2) + .12 * bell_(f, 3800, 1.)); b += .055 * z * slow(r, N, .3, .55, 1.); b += nrms(bubbles(r, D, 2600, (.0012, .012), True, None, 1.2, .1, .3, 1.7), .035); return b
@loop('river_rush_far', 14, -22)
def _(r, N): D = N / SR; b = river(r, N, .62, 20) + .7 * shaped(r, N, lambda f: bell_(f, 170, 1.1) + .2 * bell_(f, 700, .9)) * .1 * slow(r, N, .8, .5, 1.); return clp(croom(r, b, .8, 2.8, .25, bright=1500), 1700, 2)
@loop('waterfall_roar', 14, -16)
def _(r, N):
    D = N / SR; b = np.zeros(N)
    for fc, g, p in ((55, .8, .5), (130, 1., .22), (320, .85, .12), (800, .7, .07), (1900, .5, .05), (4300, .3, .04), (8500, .13, .035)): b += g * shaped(r, N, lambda f: bell_(f, fc, .75)) * slow(r, N, p, .5, 1.) * slow(r, N, 1.7, .75, 1.)
    b = nrms(b, .1) + .35 * river(r, N, .5, 10) + nrms(bubbles(r, D, 5200, (.0015, .016), True, None, 1.2, .08, .2, 1.6), .03); return b
@loop('drip_cave', 20, -30)
def _(r, N):
    D = N / SR; dry = np.zeros(N)
    for per, rad, g, ph in ((4.0, .0031, .8, .6), (6.667, .0021, .55, 2.9), (10., .0043, .9, 5.1), (2.857, .0016, .22, 1.7)):
        for k in range(int(round(D / per))):
            t = ph + k * per + r.normal(0, .12); R = rad * r.uniform(.95, 1.06); x = bubble(r, R, .16) ; x = np.concatenate([np.zeros(int(.012 * SR)), x]); x = add(x, puff_(r), 0, .22); cadd(dry, x, t, g * r.uniform(.6, 1))
            if r.random() < .5: cadd(dry, bubble(r, R * .72, .25), t + r.uniform(.03, .07), g * .3)
            if r.random() < .4: cadd(dry, K_drip(r), t, .12)
    h = ir(r, 2.7, .02, 3200, 1., 1.6, 2.2); return dry * .8 + .34 * cconv(dry, h) + .0016 * shaped(r, N, lambda f: bell_(f, 140, 1.2))
def puff_(r): z = bp(white(r, 700), 2500, 9000, 1) * np.exp(-np.arange(700) / 90); return norm(z)
def K_drip(r): return V('drippingwater_drip.%d' % r.integers(1, 4), r.uniform(.7, 1.1))
def howl(r, N, f0s, w=.05, per=2.5, p=2.):
    """wind singing through gaps: narrow bands whose strength and pitch wander"""
    out = np.zeros(N); t = np.arange(N) / SR
    for f in f0s:
        z = shaped(r, N, lambda q: bell_(q, f, w)); z = cwarp(z, slow(r, N, per, 0, .02 * 300 / f)); out += z * slow(r, N, per, 0, 1., p) * (200 / f) ** .35
    return out
@loop('wind_tunnel_far', 18, -22)
def _(r, N): b = .05 * howl(r, N, [118, 176, 240, 322, 415, 540, 690], .07, 2.2) + .03 * shaped(r, N, lambda f: bell_(f, 90, .9)) * slow(r, N, 1.5, .4, 1.) + .012 * shaped(r, N, lambda f: bell_(f, 1300, 1.)) * slow(r, N, 1.2, .1, 1., 2); return croom(r, b, .5, 2.6, .6, bright=1800)
@loop('wind_forest', 20, -21)
def _(r, N):
    D = N / SR; g = slow(r, N, 2.2, .18, 1., 1.6); lv = shaped(r, N, lambda f: bell_(f, 2600, .9) + .4 * bell_(f, 6000, .6)) * slow(r, N, .16, .5, 1.) * g ** 1.4; b = .045 * lv + .06 * shaped(r, N, lambda f: bell_(f, 260, .9)) * g + .025 * howl(r, N, [300, 460], .12, 3.); w = rec('blanket/wind'); w = np.tile(w, 2); b += nrms(cloop(vari(w, .8), D, 1., 3.), .05); gr = grains(r, D, 1100, (2200, 8000), (.002, .010), .10, circ=True) * g; b += gr * .35
    for t in (6.2, 15.5): ev(b, creak(r, 1.6, [9, 16, 12, 22, 10], .2, [0, .7, .4, 1, 0], .5, f0=240, t60=.09), t, .02)
    return b
@loop('forest_night_birds', 28, -24)
def _(r, N):
    D = N / SR; x = hp(B('birds'), 900); a = cloop(vari(x, .60), D, 60, 4.); c = cloop(vari(x, .84), D, 20, 4.); m = nrms(a, .05) * slow(r, N, 5, .35, 1.) + .4 * nrms(c, .05) * slow(r, N, 4, .1, 1.); b = croom(r, m, 1.2, 4.2, .28, bright=3800, size=2.); cr = cloop(vari(B('summer-night'), .5), D, 2., 3.); b += .10 * nrms(chp(cr, 1200), .05) * slow(r, N, 4, .3, 1.); b += .010 * shaped(r, N, lambda f: bell_(f, 420, 1.2)) * slow(r, N, 3, .4, 1)
    for t, f in ((5.5, 392), (6.6, 330), (19., 370), (20.2, 330)):                                    # an owl that is a little too musical
        q = T(.75); e = np.sin(np.pi * np.minimum(1, q / .75)) ** 1.5; y = np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(np.pi * q / .75)) + 3 * np.sin(2 * np.pi * 5 * q)) / SR); y = (y + .12 * np.sin(2 * np.arcsin(y))) * e; w = np.zeros(N); cadd(w, y, t); b += .035 * croom(r, w, 1.6, 4., .15, bright=2000)
    return clp(b, 7000)
def insect(r, N, fc, prate, crate, duty, depth=1., am=None):
    """species with carrier fc, pulse rate and phrase rate; all rates snapped to whole cycles so it loops"""
    D = N / SR; t = np.arange(N) / SR; q = lambda f: round(f * D) / D; c = np.sin(2 * np.pi * q(fc) * t + .8 * np.sin(2 * np.pi * q(prate) * t)); p = np.clip(np.sin(2 * np.pi * q(prate) * t), 0, 1) ** 2; ph = (q(crate) * t + r.random()) % 1; e = np.clip(np.minimum(ph / .08, (duty - ph) / .12), 0, 1); return c * p * e * slow(r, N, 3, 1 - depth, 1.)
@loop('jungle_chirp', 20, -24)
def _(r, N):
    D = N / SR; b = np.zeros(N)
    for fc, pr, cr, du, g in ((3150, 31, .9, .5, .5), (4270, 44, .35, .75, .28), (2180, 17, .55, .4, .34), (5400, 63, 1.3, .3, .16), (2840, 23, .25, .3, .4)): b += g * insect(r, N, fc, pr, cr, du, .8)
    b = .05 * b + .03 * nrms(chp(cloop(vari(B('summer-night'), .72), D, 3., 3.), 900), .1) * 1.2
    for k in range(13):                                                                                # wooden, hollow "plonk" callers in answering pairs
        t = r.random() * D; f = r.choice([410, 520, 655]); 
        for j in range(r.integers(2, 5)): q = T(.16); x = np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-q / .012))) / SR) * np.exp(-q / .035); cadd(b, fade(x, .001, .02), t + j * .19, .018 * (.8 ** j))
    return croom(r, clp(b, 6500), .7, 1.8, .5, bright=3500)
@loop('root_creak', 22, -27)
def _(r, N):
    D = N / SR; b = np.zeros(N)
    for t, d, f, g, f0 in ((.8, 2.6, [7, 13, 9, 18, 11, 6], 1., 170), (5.4, 1.4, [14, 26, 19, 9], .6, 260), (8.6, 3.2, [5, 9, 15, 24, 34, 20, 8], 1., 135), (14.1, 1.1, [28, 44, 30], .45, 330), (16.9, 2.9, [8, 6, 14, 10, 20, 12], .85, 190)):
        x = creak(r, d, f, .25, np.r_[0, r.uniform(.4, 1, len(f)), 0], .8, f0=f0, t60=.13, contact=.0012, tilt=.8); x2 = creak(r, d, f, .25, np.r_[0, r.uniform(.3, 1, len(f)), 0], .8, f0=f0 * 2.4, t60=.05, tilt=.4); ev(b, norm(x), t, g); ev(b, norm(x2), t, g * .28)
        ev(b, clp(np.pad(nrms(vari(K('creak%d' % r.integers(1, 3)), .30), .2), 2000), 1400), t + d * .4, g * .18)
    b = croom(r, b * .3, .6, 1.5, .8, bright=1300); return clp(b, 3200) + .003 * shaped(r, N, lambda f: bell_(f, 80, 1.))
def voice(r, d, f0, forms, breath=.1, rough=.02, hollow=0., fmax=2600):
    """additive source-filter 'voice'. f0: curve, forms: list of (F1,F2,F3) targets spread over d"""
    n = int(d * SR); m = n // 64; u = np.linspace(0, 1, m); f = np.interp(u, np.linspace(0, 1, len(f0)), f0) * (1 + rough * np.convolve(r.normal(0, 1, m + 30), np.ones(31) / 5.6, 'valid')[:m]); F = np.array(forms, float); k = np.linspace(0, 1, len(F)); w = np.convolve
    F = np.stack([np.interp(u, k, F[:, j]) for j in range(F.shape[1])]); ph = 2 * np.pi * np.cumsum(np.interp(np.arange(n), np.arange(m) * 64, f)) / SR; out = np.zeros(n); mm = lambda y: np.interp(np.arange(n), np.arange(m) * 64, y)
    for h in range(1, int(fmax / min(f0)) + 1):
        a = h ** -1.1 * (1 if h % 2 else 1 - hollow); q = h * f; e = sum(g / (1 + ((q - Fi) / bw) ** 2) for Fi, bw, g in zip(F, (90, 120, 180), (1., .55, .2))); out += mm(a * e) * np.sin(h * ph + r.uniform(0, 6))
    z = white(r, n); zz = sum(mm(np.ones(m)) * bp(z, np.mean(Fi) * .8, np.mean(Fi) * 1.25, 1) * g for Fi, g in zip(F, (1, .8, .4))); return norm(out) + breath * norm(zz)
@loop('stump_laugh_far', 26, -31)
def _(r, N):
    b = np.zeros(N)
    for t0, base, n, dt in ((2.5, 215, 6, .23), (4.6, 180, 3, .30), (15.8, 235, 8, .19)):
        t = t0
        for k in range(n):
            f = base * (1.16 - .045 * k) * r.uniform(.98, 1.02); d = r.uniform(.15, .19); x = voice(r, d, [f * 1.06, f, f * .86], [(480, 860, 2300), (560, 950, 2300), (430, 760, 2200)], .35, .012, .75, 1900); x *= np.sin(np.pi * np.linspace(0, 1, len(x)) ** .6) ** 1.4; cadd(b, x, t, .5 * (.93 ** k)); t += dt * (1 + .035 * k)
    b = b + .8 * cconv(b, body(r, 'wood', 210, .12, .7) * .05); b = croom(r, b, 1.8, 3.6, .10, bright=1500, size=2.); return .4 * clp(b, 1500, 2) + .0016 * shaped(r, N, lambda f: bell_(f, 260, 1.))
@loop('bats_rustle_far', 20, -29)
def _(r, N):
    D = N / SR; b = np.zeros(N)
    for k in range(24):
        t = r.choice([1.5, 6., 11.2, 16.4]) + r.gamma(2, .7); 
        if r.random() < .45: x = V('mobs_mc_bat_hurt.%d' % r.integers(1, 4), r.uniform(.9, 1.3))
        else:
            d = r.uniform(.025, .07); q = np.linspace(0, 1, int(d * SR)); f = r.uniform(7200, 9500) * (1 - .4 * q) + 500 * np.sin(2 * np.pi * r.uniform(1, 3) * q); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
        for j in range(r.integers(1, 5)): ev(b, x, t + j * r.uniform(.07, .11), .22 * r.random() ** 1.5 + .02)
    for k in range(16):                                                                                # leather wings
        t = r.random() * D; d = r.uniform(.4, 1.3); q = T(d); w = r.uniform(11, 16); e = np.clip(np.sin(2 * np.pi * w * q), 0, 1) ** 3 * np.sin(np.pi * q / d); cadd(b, norm(bp(white(r, len(q)), 180, 1700, 1) * e), t, .22 * r.uniform(.3, 1))
    for k in range(9): ev(b, K('handleSmallLeather%s' % r.choice(['', '2']), r.uniform(.7, 1.1)), r.random() * D, .16)
    return clp(croom(r, b, .9, 2.4, .35, bright=4200, size=1.8), 7500) * .5 + .0012 * shaped(r, N, lambda f: bell_(f, 200, 1.))
def tone(N, f, r, per=4., lo=.2, det=.0): D = N / SR; f = round(f * (1 + det) * D) / D; return np.sin(2 * np.pi * f * np.arange(N) / SR + r.uniform(0, 6)) * slow(r, N, per, lo, 1.)
@loop('moss_hum', 16, -25)
def _(r, N):
    b = np.zeros(N)
    for f, g in ((110, .7), (165, 1.), (220, .8), (277.2, .5), (330, .55), (415.3, .22), (554.4, .16), (831, .05)):
        for d in (-.0022, .0, .0027): b += g * tone(N, f, r, 3., .25, d)
    return croom(r, nrms(b, .1) + .006 * shaped(r, N, lambda f: bell_(f, 1100, .7)) * slow(r, N, 2, .2, 1.), .6, 2., .8, bright=2000)
@loop('jars_ring', 18, -26)
def _(r, N):
    b = np.zeros(N)
    for f0 in (932, 1108.7, 1396.9, 1661, 1975.5):
        for q, g in ((1, 1.), (1.0035, .7), (2.32, .28), (4.25, .07)): b += g * tone(N, f0 * q, r, 1.8, 0., 0) * slow(r, N, 4., 0, 1., 2.) * (900 / f0) ** .8
    b = nrms(b, .08)
    for k in range(7): cadd(b, strike(r, body(r, 'glass', r.choice([1396.9, 1864.6, 2217, 2793]), 1., .5, .5, .004), .0006, .05), r.random() * N / SR, .05 * r.uniform(.4, 1))
    return croom(r, b, .9, 2.6, .5, bright=5500)
@loop('battle_far', 30, -27)
def _(r, N):
    D = N / SR; b = np.zeros(N); cl = [3., 4.2, 7.9, 12.5, 13.4, 14.1, 19.6, 24.2, 25.4]
    for c in cl:
        for k in range(r.integers(2, 5)):
            t = c + r.exponential(.35); s = r.uniform(.75, 1.15); x = strike(r, body(r, 'bar', r.uniform(900, 1700) * s, r.uniform(.5, 1.1), .3, .4) , .0004, .5); ev(b, x, t, .5 * r.uniform(.3, 1)); ev(b, K('impactMetal_medium_00%d' % r.integers(5), s), t, .4); 
            if r.random() < .5: ev(b, K('drawKnife%d' % r.integers(1, 4), .8), t - .15, .3)
    for k in range(9): ev(b, K('impactPunch_heavy_00%d' % r.integers(5), .7), r.random() * D, .35)
    for t in (1., 10.2, 17.5, 22.8):                                                                   # wooden shields and a horn that may be the wind
        ev(b, K('impactPlank_medium_00%d' % r.integers(5), .8), t, .5)
    h = np.zeros(N)
    for t, f in ((8.6, 146.8), (21., 130.8)): q = T(3.4); x = sum(np.sin(2 * np.pi * f * k * q + .5 * np.sin(2 * np.pi * 4.5 * q)) / k ** 1.5 for k in range(1, 7)) * np.sin(np.pi * q / 3.4) ** 2; cadd(h, x, t, .10)
    b = croom(r, b + h, 1.5, 4.5, .06, bright=2100, size=2.5); return clp(b * .4, 2600, 1) + .016 * howl(r, N, [140, 210, 320, 470, 620], .08, 3.) + .010 * shaped(r, N, lambda f: bell_(f, 100, 1.)) * slow(r, N, 3, .4, 1.)
@loop('stone_murmur', 24, -25)
def _(r, N):
    b = np.zeros(N); vow = [(420, 780, 1900), (520, 1000, 2200), (320, 1100, 2100), (600, 900, 2000), (380, 640, 1800), (300, 1500, 2200)]
    for v in range(4):
        t = r.uniform(0, 4); base = [47, 58, 71, 40][v]
        while t < 24 + 0:
            n = r.integers(3, 8); d = n * r.uniform(.24, .36); f = base * r.uniform(.94, 1.08); x = voice(r, d, f * np.array([1.04, 1.1, 1., .97, .88]), [vow[r.integers(6)] for _ in range(n + 1)], .5, .05, 0, 1700); q = np.linspace(0, n, len(x)); e = .35 + .65 * np.abs(np.sin(np.pi * q)) ** .7; e *= np.minimum(1, np.minimum(q / .5, (n - q) / .8)).clip(0); cadd(b, x * e, t, .4 * r.uniform(.4, 1)); t += d + r.uniform(.4, 3.2)
    b = croom(r, b, 1., 3.2, .4, bright=1100, size=1.8); b = nrms(clp(b, 850, 2), .08); return b + .035 * shaped(r, N, lambda f: bell_(f, 46, .5)) * slow(r, N, 1.5, .4, 1.) + .012 * clp(crackle_stone(r, N), 2500)
def crackle_stone(r, N): return grains(r, N / SR, 50, (500, 2400), (.002, .02), 1., circ=True)
@loop('rat_scratch_far', 18, -31)
def _(r, N):
    D = N / SR; b = np.zeros(N)
    for c in (1.1, 2.3, 6.4, 9.8, 10.7, 14.9):
        rate = r.uniform(8, 13); n = r.integers(4, 11)
        for k in range(n):
            q = T(r.uniform(.035, .06)); x = bp(white(r, len(q)), 1500, 7000, 1) * np.sin(np.pi * q / q[-1]).clip(0) ** .8 * (.4 + .6 * np.abs(np.sin(2 * np.pi * r.uniform(70, 130) * q))); cadd(b, norm(x), c + k / rate * r.uniform(.94, 1.06), .3 * r.uniform(.4, 1)); 
    for t in (4.6, 5., 12.6, 12.8, 13.3): ev(b, K('dieGrab1', r.uniform(.6, .8))[:int(.5 * SR)], t, .12)
    for k in range(12): cadd(b, strike(r, body(r, 'wood', r.uniform(500, 900), .04), .0006, .4), r.random() * D, .12 * r.random())
    return clp(croom(r, b, .6, 1.2, .5, bright=2600), 4800) * .6 + .0012 * shaped(r, N, lambda f: bell_(f, 180, 1.))
@loop('underwater_loop', 16, -20)
def _(r, N):
    D = N / SR; b = .08 * shaped(r, N, lambda f: bell_(f, 85, .8) + .35 * bell_(f, 260, .6)) * slow(r, N, .8, .4, 1.) + .02 * howl(r, N, [190, 300, 455], .1, 2.); bb = np.zeros(N)
    for k in range(9):                                                                                 # breath-like bubble trains
        t = r.random() * D
        for j in range(r.integers(6, 22)): cadd(bb, bubble(r, r.uniform(.003, .010), .15), t, r.random() ** 2); t += r.exponential(.045)
    bb += .35 * bubbles(r, D, 260, (.0018, .007), True); return b + nrms(clp(bb, 1400, 1), .03) + .012 * clp(river(r, N, .4, 5), 500) * 1.
@loop('boulder_roll_loop', 6, -17)
def _(r, N):
    D = N / SR; t = np.arange(N) / SR; am = .35 + .4 * (.5 + .5 * np.sin(2 * np.pi * round(1.5 * D) / D * t)) ** 2 + .5 * slow(r, N, .08, 0, 1., 2.); b = .10 * shaped(r, N, lambda f: bell_(f, 48, .8) + .5 * bell_(f, 130, .7)) * am + .028 * shaped(r, N, lambda f: bell_(f, 700, 1.3)) * am ** 2
    for k in range(64): u = (k + r.uniform(-.3, .3)) / 64 * D; cadd(b, strike(r, body(r, 'stone', r.uniform(150, 420), .07, .6), .0014, .7), u, .22 * r.random() ** 2); 
    for k in range(9): cadd(b, K('impactMining_00%d' % r.integers(5), .7), r.random() * D, .16)
    b += .5 * grains(r, D, 700, (800, 6000), (.001, .008), .16, circ=True) * am; return croom(r, b, .3, .9, bright=1800)
def finish_loop(r, x, target, peak=-3., drive=1.15, low=30, high=13000):
    x = chp(clp(x, high, 3), low, 2); x -= x.mean(); x = x * db(target - lufs(np.concatenate([x, x[:SR]]))); pk = np.abs(x).max(); lim = db(peak)
    if pk > lim * .7: k = lim * .7; a = np.abs(x); o = a > k; x = np.where(o, np.sign(x) * (k + (lim - k) * np.tanh((a - k) / (lim - k))), x)     # soft knee, only peaks
    return lofi(r, x)
def render(name): d, f, tgt = L[name]; r = rng(name); return finish_loop(r, f(r, period(d)), tgt, -4.5 if name == 'fire_crackle' else -3.)
