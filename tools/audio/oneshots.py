"""One-shots: recorded CC0 transients layered with physical-model bodies, grit and debris."""
from lib import *
K = lambda n, s=1.: rec('kenney/' + n, s)
V = lambda n, s=1.: rec('vl/' + n, s)
S = {}      # name -> (variants, fn(r,i))
def snd(name, n=1, **out):
    def d(f): S[name] = (n, f, out); return f
    return d
pick = lambda r, a: a[r.integers(len(a))]
def thud(r, f=70, t60=.18, drop=.35, d=None):
    """soft body blow: a low sine whose pitch sags"""
    t = T(d or t60 * 1.2); return np.sin(2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t / .025))) / SR) * np.exp(-6.9 * t / t60) * np.minimum(1, t / .003)
def puff(r, dur, lo, hi, a=.01, dec=.08):
    t = T(dur); return norm(bp(white(r, len(t)), lo, hi, 1) * np.minimum(1, t / a) * np.exp(-t / dec))
def expd(m): return lambda r, n: r.exponential(m, n)
def heeltoe(r, gap, h=.012, t=.03, w=.55):
    """grit timing: under the heel, during the roll, under the toe"""
    def f(r_, n):
        k = r_.random(n); return np.where(k < .35, r_.exponential(h, n), np.where(k < w, r_.uniform(.01, gap, n), gap + r_.normal(0, t * .5, n).clip(-.03) + r_.exponential(t, n)))
    return f

# ---------------- footsteps ----------------
def boots(r, i): return K('footstep0%d' % [0, 1, 2, 3, 4, 5, 6, 7, 8, 9][(i * 2 + r.integers(2)) % 10], r.uniform(.88, 1.02))
@snd('step_stone', 5)
def _(r, i):
    b = buf(.62); gap = r.uniform(.085, .13); add(b, boots(r, i), 0, .8); add(b, lp(K('footstep_concrete_00%d' % i, r.uniform(.85, 1)), 900), 0, .5)
    add(b, strike(r, body(r, 'stone', r.uniform(420, 620), .035), .0006, .5), .002, .35)
    add(b, strike(r, body(r, 'stone', r.uniform(700, 950), .028), .0005, .6), gap, .16)
    add(b, grains(r, .4, 60, (1800, 8000), (.001, .005), .13, heeltoe(r, gap)))
    add(b, puff(r, .16, 900, 6500, .03, .035), gap - .04, .07); b = eq(eq(hp(b, 70), 2300, 6, .7), 230, -3); return room(r, b, .10, .28, size=.8)
@snd('step_dirt', 5)
def _(r, i):
    b = buf(.6); gap = r.uniform(.09, .14); add(b, lp(boots(r, i), 700), 0, .55); add(b, lp(K('footstep_snow_00%d' % i, r.uniform(.85, 1.05)), 2600), .0, .55); add(b, thud(r, 78, .13), 0, .5)
    add(b, grains(r, .45, 170, (500, 3800), (.002, .010), .16, heeltoe(r, gap, .02, .04))); add(b, thud(r, 95, .08), gap, .22); return lp(b, 5200)
@snd('step_sand', 5)
def _(r, i):
    b = buf(.6); gap = r.uniform(.1, .15); add(b, hp(V('default_sand_footstep.%d' % (i % 3 + 1), r.uniform(.85, 1.12)), 180), 0, .75); add(b, thud(r, 72, .12), .005, .4)
    add(b, grains(r, .5, 700, (1500, 9000), (.0006, .003), .07, heeltoe(r, gap, .035, .05))); add(b, puff(r, .3, 1200, 7500, .05, .07), gap - .06, .13); return b
@snd('step_wood', 5)
def _(r, i):
    b = buf(.7); gap = r.uniform(.09, .13); f = r.uniform(105, 150); add(b, K('footstep_wood_00%d' % i, r.uniform(.95, 1.15)), 0, .6); add(b, boots(r, i + 1), 0, .6)
    add(b, strike(r, plus(body(r, 'wood', f, .16, .9), body(r, 'wood', f * 2.3, .09), .4), .002, .15), 0, .5); add(b, strike(r, body(r, 'wood', f * 1.12, .11, .9), .0025, .1), gap, .22)
    if i in (1, 3): add(b, creak(r, .28, [r.uniform(70, 110), r.uniform(120, 170), 90], .1, [0, .8, 1, .2, 0], f0=r.uniform(380, 600), t60=.03), gap * .6, .018)
    b = eq(b, 1300, 5, .7); return room(r, b, .12, .22, size=.6, bright=2200)
@snd('step_metal', 5)
def _(r, i):
    b = buf(.95); gap = r.uniform(.085, .125); f = r.uniform(150, 215); add(b, V('default_metal_footstep.%d' % (i % 3 + 1), r.uniform(.8, 1.)), 0, .7); add(b, lp(boots(r, i), 2500), 0, .5)
    m = lambda f, t: body(r, 'plate', f, t, .75, .75, .05); add(b, strike(r, m(f, .55), .0011, .15), .001, .30); add(b, strike(r, m(f * 1.03, .4), .0015, .1), gap, .13); add(b, grains(r, .3, 20, (2500, 8000), (.001, .003), .08, heeltoe(r, gap))); return room(r, b, .14, .5, bright=4500)
@snd('step_wet', 5)
def _(r, i):
    b = buf(.75); gap = r.uniform(.09, .14); add(b, lp(boots(r, i), 1200), 0, .5); add(b, V('mobs_mc_squid_flop.%d' % (i % 4 + 1), r.uniform(.8, 1.)), .0, .33)
    t = T(.35); w = bp(white(r, len(t)), 700, 7000, 1); add(b, norm(w * np.minimum(1, t / .004) * np.exp(-t / .03)), 0, .4); add(b, norm(bp(white(r, len(t)), 1200, 8500, 1) * np.minimum(1, t / .03) * np.exp(-t / .05)), gap - .02, .22)
    add(b, bubbles(r, .4, 90, (.0005, .0021), False, lambda r_, n: heeltoe(r, gap, .02, .04)(r_, n).clip(0, .26), .7, .2, .6), .012, .20); add(b, thud(r, 85, .1), 0, .35); return b
@snd('step_foliage', 5)
def _(r, i):
    b = buf(.75); gap = r.uniform(.1, .15); add(b, lp(boots(r, i), 600), 0, .35); add(b, thud(r, 80, .1), 0, .3); add(b, V('default_dig_snappy', r.uniform(.75, 1.15)), .0, .28); add(b, V('default_gravel_dug.%d' % (i % 3 + 1), r.uniform(.6, .8)), gap * .5, .2)
    add(b, grains(r, .6, 260, (1300, 7500), (.0015, .008), .17, heeltoe(r, gap, .035, .07))); add(b, grains(r, .5, 9, (900, 2600), (.003, .008), .5, heeltoe(r, gap, .03, .05), q=3.)); return b
@snd('step_cloth', 5)
def _(r, i):
    b = buf(.5); gap = r.uniform(.09, .13); add(b, lp(K('footstep_carpet_00%d' % i, r.uniform(.75, .95)), 1500), 0, .8); add(b, thud(r, 70, .12), 0, .4); add(b, lp(K('footstep_carpet_00%d' % ((i + 2) % 5), 1.1), 1100), gap, .28); add(b, puff(r, .25, 500, 3500, .04, .05), gap - .05, .07); return lp(b, 3800)
@snd('step_glass', 5)
def _(r, i):
    b = buf(.8); gap = r.uniform(.09, .14); add(b, lp(boots(r, i), 3000), 0, .4); ht = heeltoe(r, gap, .025, .06)
    for t in ht(r, 34): add(b, strike(r, body(r, 'glass', r.uniform(2400, 7000), r.uniform(.025, .10), .5, .5, .03, rnd=.9), .0002, .7, .001), max(0, t), .30 * r.random() ** 2.2)
    add(b, grains(r, .45, 200, (3500, 12000), (.0006, .003), .10, ht)); add(b, V('mobs_mc_skeleton_hurt', 1.6), .02, .06); return b
@snd('land_soft')
def _(r, i):
    b = buf(.7); add(b, thud(r, 62, .22, .5), 0, .8); add(b, lp(K('impactSoft_medium_001', .9), 900), 0, .6); add(b, boots(r, 0), .004, .35); add(b, boots(r, 3), .035, .28); add(b, K('cloth3', 1.1), .02, .22); add(b, grains(r, .35, 60, (1200, 5000), (.001, .006), .09, expd(.05))); return b
@snd('land_hard')
def _(r, i):
    b = buf(1.0); add(b, thud(r, 48, .32, .7), 0, 1.); add(b, K('impactPunch_heavy_002', .8), 0, .6); add(b, boots(r, 4), 0, .5); add(b, boots(r, 1), .028, .45); add(b, K('cloth1', .9), .03, .3); add(b, K('beltHandle1', .8), .06, .07); add(b, grains(r, .6, 130, (900, 6000), (.001, .008), .14, expd(.09))); return room(r, b, .16, .5)
@snd('jump_effort')
def _(r, i): b = buf(.6); add(b, K('cloth2', 1.25), 0, .7); add(b, K('clothBelt2', 1.3), .03, .22); add(b, boots(r, 2), .02, .25); add(b, puff(r, .3, 400, 2600, .08, .06), 0, .12); return b
@snd('crouch_rustle')
def _(r, i): b = buf(.8); add(b, K('cloth3', .9), 0, .7); add(b, K('cloth4', .85), .16, .8); add(b, K('handleSmallLeather', .9), .1, .25); add(b, grains(r, .55, 90, (900, 4000), (.004, .015), .06, lambda r, n: r.normal(.25, .1, n))); return b

# ---------------- impacts ----------------
def bounce(b, fn, t0, dt, g, n, dec=.45, sh=.62):
    """object settling: hits that come faster and quieter"""
    t = t0
    for k in range(n): add(b, fn(), t, g); t += dt; dt *= sh; g *= dec
    return b
@snd('impact_stone', 4)
def _(r, i):
    b = buf(1.); f = r.uniform(380, 560); h = lambda: strike(r, body(r, 'stone', f * r.uniform(.94, 1.08), .05, .6), .0007, .6)
    add(b, lp(K('impactMining_00%d' % i, r.uniform(1., 1.25)), 1500), 0, .4); add(b, h(), 0, .55); add(b, thud(r, 90, .1), 0, .35); add(b, K('impactGeneric_light_00%d' % i, .8), 0, .35); bounce(b, h, r.uniform(.1, .15), .09, .2, 3); add(b, grains(r, .5, 50, (1500, 7000), (.001, .005), .14, expd(.06))); return room(r, b, .1, .35)
@snd('impact_wood', 4)
def _(r, i):
    b = buf(.9); f = r.uniform(230, 340); h = lambda: strike(r, body(r, 'wood', f * r.uniform(.95, 1.1), .10, .7), .0012, .3); add(b, K('impactWood_medium_00%d' % i, r.uniform(.85, 1.02)), 0, .6); add(b, h(), 0, .5); add(b, K('diceThrow%d' % (i + 1), .8), .1, .12); bounce(b, h, r.uniform(.12, .16), .08, .2, 3); return room(r, b, .1, .3, bright=2600)
@snd('impact_metal', 4)
def _(r, i):
    b = buf(1.5); f = r.uniform(330, 620); m = body(r, 'plate', f, r.uniform(.6, .95), .55, .6, .06); h = lambda: strike(r, m, .0005, .3); add(b, K('impactMetal_medium_00%d' % i, r.uniform(.8, .95)), 0, .5); add(b, h(), 0, .5); add(b, strike(r, body(r, 'bar', f * 2.3, .5, .4), .0004, .1), .0, .14); add(b, V('mcl_armor_unequip_iron', .9), .05, .10); bounce(b, h, r.uniform(.12, .17), .1, .16, 3); return room(r, b, .12, .5, bright=5000)
@snd('impact_glass', 4)
def _(r, i):
    b = buf(1.); f = r.uniform(1250, 2100); m = body(r, 'glass', f, r.uniform(.3, .5), .55, .55, .008); h = lambda: strike(r, m, .0004, .35); add(b, K('impactGlass_light_00%d' % i, r.uniform(.9, 1.05)), 0, .3); add(b, h(), 0, .6); add(b, thud(r, 150, .05), 0, .16); bounce(b, h, r.uniform(.09, .13), .07, .2, 3); return room(r, b, .08, .35, bright=5500)
@snd('impact_ceramic', 4)
def _(r, i):
    b = buf(.9); f = r.uniform(780, 1250); m = body(r, 'ceramic', f, r.uniform(.11, .19), .45, .5, .03); h = lambda: strike(r, m, .0004, .4); add(b, K('impactPlate_light_00%d' % i, r.uniform(.95, 1.1)), 0, .45); add(b, h(), 0, .6); add(b, thud(r, 170, .05), 0, .25); bounce(b, h, r.uniform(.08, .12), .075, .24, 4); return room(r, b, .09, .3)
@snd('impact_cloth', 4)
def _(r, i): b = buf(.7); add(b, lp(K('impactSoft_medium_00%d' % i, r.uniform(1., 1.2)), 1400), 0, .6); add(b, K('cloth%d' % (i % 4 + 1), r.uniform(1., 1.3)), .0, .4); add(b, puff(r, .3, 300, 3000, .006, .05), 0, .18); return lp(b, 5000)
@snd('impact_dirt', 4)
def _(r, i): b = buf(.8); add(b, thud(r, 72, .14), 0, .6); add(b, lp(K('impactSoft_heavy_00%d' % i, 1.1), 700), 0, .4); add(b, lp(K('footstep_snow_00%d' % i, .8), 2400), 0, .35); add(b, grains(r, .6, 220, (450, 4500), (.002, .012), .2, expd(.075))); return lp(b, 6500)
@snd('impact_wet', 4)
def _(r, i):
    b = buf(.9); add(b, V('mobs_mc_snowman_hurt.1', r.uniform(.8, 1.05)), 0, .5); add(b, thud(r, 85, .13), 0, .5); add(b, V('mobs_mc_squid_flop.%d' % (i + 1), r.uniform(.6, .75)), .01, .3); add(b, puff(r, .3, 500, 6000, .003, .035), 0, .35); add(b, bubbles(r, .5, 130, (.0006, .003), False, lambda r, n: r.exponential(.07, n).clip(0, .3), .8, .2, .5), .01, .22); return b
@snd('impact_bone', 4)
def _(r, i):
    b = buf(.9); f = r.uniform(720, 1050); h = lambda: strike(r, body(r, 'bone', f * r.uniform(.8, 1.35), .032, .35), .0004, .8); add(b, h(), 0, .6); add(b, K('impactWood_light_00%d' % i, r.uniform(1.15, 1.4)), 0, .35); add(b, h(), r.uniform(.012, .03), .3); bounce(b, h, r.uniform(.09, .14), .085, .3, 5, .62, .72); return room(r, b, .08, .25)
@snd('impact_paper', 4)
def _(r, i): b = buf(.7); add(b, K('bookPlace%d' % (i % 3 + 1), r.uniform(1., 1.2)), 0, .55); add(b, K('cardPlace%d' % (i + 1), r.uniform(.8, 1.)), .0, .2); add(b, K('bookFlip3', r.uniform(.9, 1.2)), .05, .2); add(b, grains(r, .4, 60, (1800, 7000), (.002, .009), .08, expd(.08))); return b

# ---------------- breaking ----------------
def shards(r, kind, dur, n, f, t60, spread=.16, first=.45, g=.5):
    b = buf(dur)
    for k in range(n):
        early = r.random() < first; t = r.exponential(.018) if early else .08 + r.gamma(1.6, spread); fk = np.exp(r.uniform(np.log(f[0]), np.log(f[1]))); x = strike(r, body(r, kind, fk, r.uniform(*t60) * (f[0] / fk) ** .3, .45, .4, .05, rnd=.95), .00025, .6, .0008); a = g * r.random() ** 1.6 * (1 if early else np.exp(-max(0, t - .1) * 1.9)); add(b, x, t, a)
        if not early and r.random() < .5:                                                 # shard skitters
            tt, d = t, r.uniform(.03, .07)
            for m in range(3): tt += d; d *= .7; a *= .55; add(b, x, tt, a)
    return b
@snd('break_glass', 3, high=15000)
def _(r, i):
    b = buf(2.); add(b, V('mcl_potions_breaking_glass', [1., .84, 1.13][i]), 0, .55); add(b, puff(r, .1, 1500, 14000, .0005, .010), 0, .8); add(b, strike(r, body(r, 'glass', r.uniform(1100, 1600), .16, .4), .0003, .4), 0, .45); add(b, thud(r, 170, .05), 0, .3)
    add(b, shards(r, 'glass', 1.9, 46, (2100, 8500), (.05, .24), .17)); add(b, grains(r, 1.2, 260, (4000, 13000), (.0005, .003), .12, lambda r, n: r.exponential(.13, n))); return room(r, b, .1, .5, bright=6500)
@snd('break_ceramic', 3)
def _(r, i):
    b = buf(1.8); add(b, K('impactPlate_heavy_00%d' % i, 1.1), 0, .5); add(b, K('impactPlate_medium_00%d' % i, 1.05), .012, .4); add(b, puff(r, .1, 900, 9000, .0005, .012), 0, .6); add(b, thud(r, 130, .07), 0, .4); add(b, shards(r, 'ceramic', 1.7, 34, (850, 4200), (.04, .12), .15, g=.6)); add(b, grains(r, 1., 170, (1800, 8000), (.0008, .004), .12, expd(.12))); return room(r, b, .1, .4)
def cracks(r, dur, n, f=(180, 900), dist=None, t60=.045, g=.6, sharp=.0003):
    """wood fibres tearing: clustered fracture bursts through short wood modes"""
    b = buf(dur); ts = dist(r, n) if dist else r.random(n) * dur
    for t in ts:
        a = g * min(1, .15 + r.pareto(2.5)); x = strike(r, body(r, 'wood', np.exp(r.uniform(np.log(f[0]), np.log(f[1]))), t60 * r.uniform(.5, 1.6), .35, .4, .08, rnd=.95), sharp, 1.2, .0025); m = r.integers(1, 5); u = t
        for q in range(m): add(b, x, u, a * r.uniform(.4, 1)); u += r.exponential(.006)
    return b
@snd('break_wood', 3)
def _(r, i):
    b = buf(1.5); add(b, K('impactPlank_medium_00%d' % i, 1.), 0, .5); add(b, K('chop', .8), 0, .45); add(b, K('impactWood_heavy_00%d' % i, .9), 0, .4); add(b, cracks(r, 1., 26, (220, 1100), expd(.05)), .0, .8); add(b, puff(r, .16, 700, 7000, .001, .03), 0, .35)
    for k in range(6): add(b, strike(r, body(r, 'wood', r.uniform(350, 900), .08), .0009, .3), .16 + r.gamma(1.5, .16), .22 * r.random())
    add(b, grains(r, 1., 160, (900, 6000), (.001, .006), .13, expd(.13))); return room(r, b, .12, .4, bright=3000)
@snd('break_bone', 3)
def _(r, i):
    b = buf(1.3); add(b, V('mobs_mc_skeleton_death', [1., .88, 1.15][i]), .02, .5); add(b, K('impactWood_light_00%d' % i, 1.2), 0, .4); add(b, puff(r, .05, 900, 8000, .0004, .008), 0, .6); add(b, cracks(r, .5, 9, (600, 1700), expd(.02), .03), 0, .6)
    for k in range(12): add(b, strike(r, body(r, 'bone', r.uniform(800, 2000), .055, .5), .0004, .4), .07 + r.gamma(1.5, .13), .35 * r.random()); 
    return room(r, b, .1, .3)

# ---------------- dragging, throwing, kicking ----------------
@snd('scrape_wood')
def _(r, i):
    d = 1.5; n = int(d * SR); e = np.interp(np.linspace(0, 1, n), [0, .08, .35, .5, .75, .92, 1], [0, 1, .7, .95, .6, .5, 0]); c = creak(r, d, [55, 80, 70, 95, 62, 50], .3, [0, 1, .6, 1, .7, .4, 0], .7, f0=260, t60=.05); m = norm(np.abs(bp(white(r, n), 9, 30, 1))) ** 1.3 + .35 * norm(np.abs(lp(white(r, n), 4, 1))); z = bp(white(r, n), 250, 2600, 1) * e * (.12 + m)
    b = buf(d + .3); add(b, c / np.abs(c).max(), 0, .55); add(b, norm(z), 0, .6); add(b, norm(bp(white(r, n), 70, 260, 1) * e * (.1 + m)), 0, .3); add(b, grains(r, d, 160, (700, 4000), (.001, .006), .12)); return fade(b, .04, .15)
@snd('scrape_stone')
def _(r, i):
    d = 1.8; n = int(d * SR); e = np.interp(np.linspace(0, 1, n), [0, .06, .3, .45, .7, .9, 1], [0, 1, .75, 1, .7, .55, 0]); am = .1 + norm(np.abs(bp(white(r, n), 12, 45, 1))) ** 1.4 + .6 * norm(np.abs(lp(white(r, n), 5, 1))) ** 1.5; z = bp(white(r, n), 350, 4200, 1) * e * am; lo = bp(white(r, n), 45, 190, 2) * e * am
    b = buf(d + .4); add(b, norm(z), 0, .7); add(b, norm(lo), 0, .42); c = creak(r, d, [38, 52, 44, 60, 40], .4, [0, 1, .7, 1, .6, 0], .9, f0=520, t60=.03, kind='stone'); add(b, norm(c), 0, .3); add(b, grains(r, d, 320, (1500, 7000), (.0008, .005), .16)); return room(r, fade(b, .03, .2), .14, .6)
@snd('pickup')
def _(r, i): b = buf(.5); add(b, K('cloth4', 1.3), 0, .5); add(b, K('handleSmallLeather2', 1.1), .02, .4); add(b, lp(K('cardSlide2', 1.4), 3000), .0, .12); add(b, strike(r, body(r, 'wood', 420, .05), .001, .2), .05, .14); return b
def whoosh(r, d, pk, f0, f1, q=.9, layers=5):
    """airflow noise around a moving thing: several bands that sweep with speed (Aeolian tones)"""
    n = int(d * SR); t = np.linspace(0, 1, n); v = np.exp(-.5 * ((t - pk) / np.where(t < pk, pk * .42, (1 - pk) * .34)) ** 2); o = np.zeros(n)
    for k in range(layers):
        z = white(r, n); z = sg.sosfilt(sg.butter(1, 60 + 45 * k, fs=SR, output='sos'), z); f = (f0 + (f1 - f0) * v) * (1 + .55 * k); o += z * np.cos(2 * np.pi * np.cumsum(f) / SR) / (1 + .6 * k)
    return norm(o * v ** 1.6)
@snd('throw_whoosh')
def _(r, i): b = buf(.6); add(b, whoosh(r, .42, .4, 260, 1150), 0, .8); add(b, K('cloth2', 1.5), 0, .25); return b
@snd('kick_whoosh')
def _(r, i): b = buf(.6); add(b, whoosh(r, .36, .5, 170, 720), 0, .8); add(b, K('cloth1', 1.35), .02, .45); return b
@snd('kick_thud', 3)
def _(r, i):
    b = buf(1.1); add(b, thud(r, 58, .28, .6), 0, .8); add(b, K('impactPunch_heavy_00%d' % i, .85), 0, .6); add(b, K('impactPlank_medium_00%d' % (i + 1), .8), 0, .7); add(b, strike(r, plus(body(r, 'wood', r.uniform(88, 110), .3, 1.), body(r, 'wood', 240, .12), .5), .003, .1), .0, .7)
    for k in range(5): add(b, strike(r, body(r, 'plate', r.uniform(900, 1500), .09, .4), .0004, .4), .03 + k * r.uniform(.03, .045), .15 * .7 ** k)          # latch and hinges rattle
    add(b, cracks(r, .3, 4, (250, 700), expd(.03)), 0, .3); add(b, puff(r, .12, 500, 5000, .0008, .018), 0, .45); add(b, grains(r, .8, 60, (900, 5000), (.001, .006), .1, expd(.18))); return room(r, eq(eq(b, 1500, 6, .6), 65, -3), .3, .8, bright=2200)
@snd('door_burst_wood', 3)
def _(r, i):
    b = buf(3.); add(b, thud(r, 44, .55, .9), 0, 1.); add(b, K('impactPunch_heavy_00%d' % i, .6), 0, .8); add(b, K('impactPlank_medium_00%d' % i, .62), .0, .8); add(b, K('impactWood_heavy_00%d' % i, .7), .008, .7); add(b, K('doorClose_%d' % (i + 1), .72), .0, .6)
    add(b, puff(r, .25, 500, 9000, .0008, .035), 0, .6); add(b, cracks(r, 1., 60, (140, 900), expd(.075), .07, .75), .004, .9); add(b, cracks(r, 1.6, 22, (260, 1500), lambda r, n: .1 + r.gamma(1.4, .2, n), .04, .5), 0, .5)
    add(b, strike(r, body(r, 'plate', r.uniform(520, 700), .7, .5), .0006, .4), .03, .25); add(b, K('impactMetal_heavy_00%d' % i, .8), .03, .35)                 # lock tears out
    td = r.uniform(.52, .66); add(b, thud(r, 52, .35, .6), td, .7); add(b, K('impactPlank_medium_00%d' % (i + 2), .55), td, .75); add(b, strike(r, plus(body(r, 'wood', 78, .35, 1.), body(r, 'wood', 190, .16), .6), .003, .2), td, .5)          # panel slaps the floor
    for k in range(11): add(b, vari(K('impactWood_light_00%d' % r.integers(5)), r.uniform(.7, 1.5)), td * .5 + r.gamma(2., .22), .3 * r.random())
    add(b, strike(r, body(r, 'plate', 1250, .3, .4), .0004, .3), td + .3, .13); add(b, strike(r, body(r, 'plate', 1210, .25, .4), .0004, .3), td + .42, .07); add(b, grains(r, 2.4, 420, (700, 6500), (.001, .008), .17, lambda r, n: r.gamma(1.3, .28, n))); add(b, puff(r, 1.6, 300, 2500, .12, .4), .05, .07)
    return sat(norm(room(r, b, .34, 1.2, bright=2600, size=1.4)), 1.7)
@snd('door_burst_metal', 2)
def _(r, i):
    b = buf(3.6); add(b, thud(r, 46, .5, .8), 0, .9); add(b, K('impactPunch_heavy_001', .65), 0, .6); m = plus(body(r, 'plate', r.uniform(92, 118), 1.9, .55, .45, .05), body(r, 'plate', r.uniform(210, 260), 1.3, .3, .35, .05), .9); m = plus(m, body(r, 'plate', r.uniform(530, 640), .9, .3, .3, .05), .7); add(b, strike(r, m, .0006, .5), 0, .75); add(b, K('impactMetal_heavy_00%d' % i, .55), 0, .7); add(b, K('impactBell_heavy_00%d' % (i + 2), .5), .0, .3); add(b, puff(r, .2, 900, 9000, .0006, .02), 0, .4)
    td = r.uniform(.45, .55); add(b, strike(r, m, .0018, .4), td, .45); add(b, thud(r, 60, .3), td, .5); w = .13; tt = td + .2; g = .3
    for k in range(9): add(b, strike(r, m, .001, .3), tt, g); tt += w; w *= .84; g *= .78                                        # sheet settles faster and faster
    add(b, creak(r, .5, [160, 260, 210], .08, [0, 1, .7, 0], .4, f0=900, t60=.16, kind='plate'), .06, .03); add(b, grains(r, 2., 90, (2500, 9000), (.001, .004), .1, lambda r, n: r.gamma(1.3, .3, n))); return sat(norm(room(r, b, .3, 1.5, bright=4500, size=1.4)), 1.5)
@snd('door_secret_fall')
def _(r, i):
    b = buf(5.4); d = 1.9; n = int(d * SR); e = np.interp(np.linspace(0, 1, n), [0, .05, .3, .5, .62, .85, 1], [0, .5, .6, .35, .8, 1., .8]); am = .2 + norm(np.abs(lp(white(r, n), 55, 2))) + .6 * norm(np.abs(lp(white(r, n), 9, 2)))
    add(b, norm(bp(white(r, n), 40, 170, 2) * e * am), 0, .5); add(b, norm(bp(white(r, n), 300, 3600, 1) * e * am), 0, .26); c = creak(r, d, [16, 24, 20, 34, 48], .45, [0, .8, .5, 1, 1], 1., f0=330, t60=.05, kind='stone'); add(b, norm(c), 0, .30); add(b, grains(r, d, 380, (1200, 6500), (.001, .006), .12))
    t0 = 2.08; add(b, whoosh(r, .5, .85, 90, 260), t0 - .42, .16)                                                             # air pushed out as the slab tips
    add(b, thud(r, 34, .9, .8), t0, 1.); add(b, K('impactMining_002', .55), t0, .8); add(b, K('impactMining_004', .5), t0 + .03, .7); add(b, K('impactPlate_heavy_001', .5), t0, .5); add(b, strike(r, body(r, 'stone', 170, .22, .5), .0015, .8), t0, .6); add(b, puff(r, .3, 300, 7000, .001, .05), t0, .5); add(b, strike(r, body(r, 'stone', 260, .16, .5), .001, .8), t0 + .19, .3); add(b, thud(r, 47, .4), t0 + .19, .4)
    for k in range(34): add(b, strike(r, body(r, 'stone', r.uniform(320, 1500), .06, .5), .0006, .7), t0 + .1 + r.gamma(1.5, .38), .25 * r.random() ** 1.5)
    add(b, grains(r, 2.8, 900, (700, 7500), (.001, .008), .16, lambda r, n: r.gamma(1.4, .42, n)), t0); add(b, puff(r, 2.8, 500, 5000, .25, .7), t0 + .05, .10); return sat(norm(room(r, b, .4, 2.2, bright=2000, size=2.)), 1.5)
@snd('door_open_creak', 3)
def _(r, i):
    d = [1.7, 2.1, 1.4][i]; b = buf(d + .6); add(b, K('metalLatch', .8), 0, .25); add(b, lp(K('doorOpen_%d' % (i % 2 + 1), .8), 2500), .02, .18); f = [[34, 60, 95, 70, 130, 88, 40], [60, 42, 85, 120, 74, 100, 55, 30], [90, 150, 118, 180, 120, 60]][i]; a = [[0, .7, 1, .35, .9, .5, .1, 0], [0, .5, .9, .4, 1, .3, .6, 0], [0, .9, .5, 1, .5, 0]][i]
    c = creak(r, d, f, .035, a, .18, f0=[640, 480, 800][i], t60=.05, contact=.00025, tilt=.1); c2 = creak(r, d, np.array(f) * .5, .08, a, .4, f0=190, t60=.07); add(b, norm(eq(c, 1700, 6)), .12, .5); add(b, norm(c2), .12, .25); add(b, K('creak%d' % (i + 1), .7), .12 + d * .35, .10); return room(r, b, .22, .9, bright=3000)
@snd('door_close', 2)
def _(r, i): b = buf(1.2); add(b, K('doorClose_%d' % (4 if i else 2), .85), 0, .8); add(b, thud(r, 62, .25, .5), .05, .6); add(b, K('impactWood_heavy_00%d' % i, .8), .06, .45); add(b, K('metalLatch', 1.), .12, .22); return room(r, b, .25, .8, bright=2200)
@snd('latch')
def _(r, i): b = buf(.7); add(b, K('metalLatch', .95), 0, .7); add(b, K('metalClick', .85), .16, .5); add(b, strike(r, body(r, 'bar', 1500, .12, .5), .0004, .4), .165, .3); add(b, thud(r, 140, .05), .165, .2); return room(r, b, .1, .3)

# ---------------- lantern, water, machinery ----------------
@snd('lantern_on')
def _(r, i):
    b = buf(1.1); add(b, K('metalClick', 1.1), 0, .35)
    for t in (.10, .125): add(b, grains(r, .12, 26, (3500, 12000), (.0005, .003), .7, expd(.012)), t, .8)            # flint
    t = T(.7); z = white(r, len(t)); f = norm(lp(z, 420, 1) * np.minimum(1, t / .05) * np.exp(-t / .13)); g = norm(bp(z, 700, 3000, 1) * np.minimum(1, t / .03) * np.exp(-t / .07)); add(b, f, .17, .7); add(b, g, .17, .22); add(b, strike(r, body(r, 'glass', 1850, .14), .0006, .1), .42, .15); add(b, K('metalClick', .8), .42, .2); return room(r, b, .06, .3)
@snd('lantern_off')
def _(r, i): b = buf(.7); add(b, K('metalClick', .9), 0, .6); t = T(.4); add(b, norm(bp(white(r, len(t)), 500, 3200, 1) * np.minimum(1, t / .02) * np.exp(-t / .045)), .05, .3); add(b, strike(r, body(r, 'glass', 1700, .1), .0006, .1), .02, .18); return room(r, b, .06, .3)
def splash(r, size, dur):
    b = buf(dur); s = size; add(b, thud(r, 105 - 45 * s, .10 + .2 * s, .8), 0, .35 + .45 * s); t = T(dur); z = white(r, len(t))
    add(b, norm(bp(z, 350, 5200, 1) * np.minimum(1, t / .004) * np.exp(-t / (.045 + .10 * s))), 0, .55); add(b, norm(bp(white(r, len(t)), 1300, 9500, 1) * np.minimum(1, t / (.05 + .1 * s)) ** 2 * np.exp(-t / (.09 + .20 * s))), .02, .26)
    # cavity closes: big gulping bubbles
    for k in range(int(2 + 5 * s)): add(b, bubble(r, r.uniform(.008, .012 + .014 * s), .25), .05 + r.gamma(2, .035 + .05 * s), .5 * r.random() + .1)
    add(b, bubbles(r, dur, int(150 + 650 * s), (.0007, .004 + .005 * s), False, lambda r, n: (.02 + r.gamma(1.5, .06 + .13 * s, n)).clip(0, .35 + .9 * s), 1.0, .12, .5) * np.exp(-t / (.25 + .35 * s)), 0, .9); return b
@snd('splash_big')
def _(r, i): b = splash(r, 1., 2.4); add(b, rec('vl/env_sounds_water.2')[int(3.3 * SR):int(5. * SR)] * np.exp(-T(1.7) / .5), .05, .25); return room(r, fade(b, .0005, .4), .25, 1.1)
@snd('splash_small')
def _(r, i): return room(r, fade(splash(r, .25, 1.1), .0005, .2), .15, .7)
@snd('swim_stroke')
def _(r, i):
    d = 1.3; b = buf(d); t = np.linspace(0, 1, len(b)); e = np.exp(-.5 * ((t - .33) / .14) ** 2) + .4 * np.exp(-.5 * ((t - .68) / .12) ** 2); add(b, norm(bp(white(r, len(b)), 180, 2300, 1) * e), 0, .4); add(b, bubbles(r, d, 420, (.0009, .0055), False, lambda r, n: np.where(r.random(n) < .65, r.normal(.42, .15, n), r.normal(.88, .14, n)).clip(0), 1.1, .12, .5), 0, .9); s = rec('blanket/stream'); s = s[int(66 * SR):][:len(b)]; add(b, norm(s) * e, 0, .25); return fade(b, .05, .25)
@snd('lever_pull')
def _(r, i):
    b = buf(1.7); add(b, K('metalClick', .7), 0, .4); add(b, norm(creak(r, .42, [70, 130, 180, 120], .08, [0, 1, .8, .2], .35, f0=560, t60=.09, kind='plate')), .05, .28)
    for k in range(4): add(b, strike(r, body(r, 'plate', 780 + 40 * k, .1, .5), .0005, .5), .12 + k * .085, .3)      # ratchet teeth
    add(b, strike(r, body(r, 'plate', 185, .7, .8), .0012, .4), .5, .5); add(b, K('impactMetal_heavy_002', .7), .5, .7); add(b, thud(r, 66, .25), .5, .6); add(b, K('impactWood_heavy_001', .7), .52, .3); return room(r, b, .3, 1.1, bright=3200)
@snd('floor_tilt_rumble')
def _(r, i):
    d = 3.6; n = int(d * SR); b = buf(d + 1.); e = np.interp(np.linspace(0, 1, n), [0, .06, .2, .6, .85, 1], [0, .7, 1, .8, .55, 0]); am = .15 + norm(np.abs(bp(white(r, n), 7, 24, 1))) + .4 * norm(np.abs(lp(white(r, n), 3, 1))); add(b, norm(bp(white(r, n), 28, 120, 2) * e * am), 0, .9); add(b, norm(bp(white(r, n), 200, 2200, 1) * e * am), 0, .2); add(b, norm(creak(r, d, [18, 26, 40, 30, 22], .3, [0, 1, .7, 1, .4, 0], .8, f0=150, t60=.18)), 0, .4); add(b, norm(creak(r, d, [45, 60, 38, 70, 50], .15, [0, .2, 1, .3, .8, 0], .5, f0=420, t60=.3, kind='plate')), 0, .09)
    add(b, thud(r, 40, .6, .5), .02, .8); add(b, K('impactMining_001', .6), .02, .5); add(b, thud(r, 45, .5), d - .5, .6); add(b, K('impactMining_003', .6), d - .5, .45); add(b, grains(r, d, 420, (900, 6000), (.001, .008), .1)); return room(r, b, .3, 1.6, bright=1800)
@snd('boulder_hit')
def _(r, i):
    b = buf(2.8); add(b, thud(r, 36, .8, .9), 0, 1.); add(b, K('impactMining_000', .5), 0, .9); add(b, K('impactMining_003', .6), .02, .6); add(b, strike(r, body(r, 'stone', 190, .16, .5), .0012, .8), 0, .6); add(b, puff(r, .3, 250, 7000, .0008, .04), 0, .6)
    for k in range(26): add(b, strike(r, body(r, 'stone', r.uniform(350, 1700), .055, .5), .0006, .7), .06 + r.gamma(1.4, .26), .28 * r.random() ** 1.4)
    add(b, grains(r, 2., 520, (700, 7500), (.001, .008), .15, lambda r, n: r.gamma(1.3, .26, n))); return sat(norm(room(r, b, .35, 1.8, bright=2000, size=1.8)), 1.6)
@snd('gold_shimmer')
def _(r, i):
    b = buf(2.8); sc = np.array([1, 1.125, 1.25, 1.5, 1.6667, 2, 2.25, 2.5, 3, 3.3333, 4])
    for k in range(42): t = r.beta(1.4, 2.6) * 1.9; f = 1046.5 * sc[min(10, int(t / 1.9 * 7 + r.integers(0, 4)))] * (1 + r.normal(0, .002)); add(b, strike(r, modes(r, [f, f * 2.756, f * 5.4], [1.1, .45, .2], [1, .22, .1]), .0009, .05), t, .11 * r.random() * np.sin(np.pi * min(1, (t + .15) / 2)))
    add(b, fade(norm(modes(r, 523.25 * np.array([1, 1.5, 2, 2.004, 3]), np.full(5, 2.6), [1, .6, .5, .5, .2])), .5, .05), 0, .13); add(b, hp(V('mcl_armor_equip_diamond', .8), 3000), .1, .03); return room(r, b, .5, 1.9, bright=6000)
@snd('blade_swing', 2, high=15000)
def _(r, i): b = buf(1.2); add(b, whoosh(r, [.44, .56][i], .45, 380, [2300, 1800][i], layers=6), 0, .75); add(b, K('drawKnife%d' % (i + 2), .9), .1, .12); m = strike(r, body(r, 'bar', [1450, 1220][i], .8, .2, .4), .003, 0); add(b, fade(m, .08, .1), .14, .07); return room(r, b, .1, .5, bright=5000)
@snd('teleport')
def _(r, i):
    d = 2.1; n = int(d * SR); t = np.linspace(0, 1, n); b = buf(d + 1.6); st = rec('vl/mcl_bells_bell_stroke'); rv = norm(vari(st[:int(3. * SR)], 1.5)[::-1])[-n:]; e = t[-len(rv):] ** 2.2; add(b, hp(rv, 150) * e, d - len(rv) / SR, .6); o = np.zeros(n)
    for k, q in enumerate([1, 1.498, 2.01, 2.99, 4.03]): f = 110 * q * (1 + 1.1 * t ** 3); o += np.sin(2 * np.pi * np.cumsum(f) / SR + k) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(5 + 22 * t ** 2) / SR + k)) / (1 + k * .6)
    add(b, norm(o * t ** 2.), 0, .4); add(b, whoosh(r, d * 1.05, .93, 300, 3200, layers=6), 0, .3); add(b, thud(r, 40, .9, 1.4), d - .02, 1.); lo = lp(vari(st, .5), 700); add(b, lo * np.exp(-np.arange(len(lo)) / SR / .7), d - .15, .45)
    for k in range(18): add(b, strike(r, body(r, 'glass', r.uniform(1500, 5200), .5, .5), .0005, 0), d - .5 + r.exponential(.4), .06 * r.random())
    return sat(norm(room(r, b, .45, 2.4, bright=4500, size=1.6)), 1.3)
def link(r, f=None): return strike(r, body(r, 'plate', f or np.exp(r.uniform(np.log(1300), np.log(3400))), r.uniform(.05, .2), .3, .5, .08, rnd=.95), .0003, .5, .001)
@snd('chain_rattle', 3)
def _(r, i):
    d = [1.1, 1.5, .85][i]; b = buf(d + .5); m = [26, 38, 18][i]; ts = np.sort(np.concatenate([r.normal(c, .09, m // 3) for c in np.linspace(.15, d * .85, 3)])).clip(0); bank = [link(r) for _ in range(9)]
    for t in ts: add(b, pick(r, bank), t, .4 * r.random() ** 1.3 + .03)
    add(b, V('mcl_armor_%sequip_chainmail' % ('un' if i == 1 else ''), [.9, .8, 1.][i]), .05, .45); add(b, V('mcl_armor_equip_iron', .8), d * .5, .16); add(b, lp(K('impactMetal_medium_00%d' % i, .7), 1500), .1, .12); return room(r, b, .16, .7, bright=5000)
@snd('bell_ding')
def _(r, i):
    f = 1180.; k = np.array([.5, 1, 1.004, 2.0, 2.76, 2.77, 4.1, 5.4, 7.6]); m = modes(r, f * k, np.array([1.2, 2.6, 2.4, 1.5, 1.1, 1.0, .6, .4, .2]), np.array([.12, 1, .7, .45, .5, .3, .25, .18, .1]), 3.); b = buf(3.2); add(b, strike(r, m, .0003, .15), 0, .8); add(b, K('metalClick', 1.3), 0, .12); return room(r, b, .15, 1.2, bright=6000)
@snd('book_flutter', 2)
def _(r, i):
    b = buf(1.3); add(b, K('bookFlip%d' % (i + 1), .95), 0, .6); add(b, hp(K('cardFan2' if i else 'cardShuffle', 1.3), 220)[:SR], .1, .22); t = .06; dt = .055
    while t < .9: add(b, vari(K('bookFlip3'), r.uniform(1.1, 1.6)), t, .28 * r.uniform(.4, 1)); add(b, puff(r, .06, 900, 6000, .008, .012), t, .16); t += dt * r.uniform(.8, 1.25); dt *= .97
    return fade(b, .001, .12)
@snd('jar_clink', 3)
def _(r, i):
    b = buf(1.1); f = [1580, 1900, 1340][i]; A = body(r, 'glass', f, .55, .6, .6, .006); B = body(r, 'glass', f * r.uniform(1.12, 1.3), .45, .6, .6, .006); t = 0
    for k in range([2, 3, 4][i]): add(b, strike(r, A if k % 2 == 0 else B, .0003, .25, .001), t, .7 * .55 ** k); add(b, strike(r, B, .0004, 0), t, .3 * .55 ** k); t += r.uniform(.05, .1)
    add(b, K('impactGlass_light_00%d' % i, 1.2), 0, .12); return room(r, b, .1, .5, bright=6000)
@snd('coins_spill', 3, high=15000)
def _(r, i):
    d = [1.3, 1.7, 1.][i]; b = buf(d + .6); add(b, K('handleCoins', [1., .9, 1.1][i]), 0, .4); add(b, K('chipsHandle%d' % (i + 1), .9), .1, .08); bank = [strike(r, modes(r, f * np.array([1, 1.02, 2.08, 3.4, 4.9]), np.array([.3, .25, .16, .1, .06]) * r.uniform(.6, 1.5), [1, .6, .6, .4, .3]), .0002, .4, .0008) for f in r.uniform(2600, 5600, 14)]
    for k in range([34, 52, 22][i]):
        t = r.gamma(1.6, d * .17); g = .32 * r.random() ** 1.4; x = pick(r, bank); add(b, x, t, g); dt = r.uniform(.03, .08)
        if r.random() < .35:
            for m in range(6): t += dt; dt *= .75; g *= .7; add(b, x, t, g)
    # one coin spins down on its edge
    x = bank[0]; t = d * .5; dt = .085; g = .06
    while dt > .012: add(b, bank[r.integers(2)] if r.random() < .4 else x, t, g * r.uniform(.6, 1.2)); t += dt; dt *= .9; g *= .93
    return room(r, b, .1, .5, bright=6500)
@snd('cloth_flap')
def _(r, i):
    b = buf(1.1); 
    for t, g, s in ((0, .7, 1.1), (.2, .5, 1.3), (.42, .4, 1.), (.63, .2, 1.2)): add(b, K('cloth%d' % r.integers(1, 4), s), t, g); add(b, puff(r, .2, 200, 1800, .02, .035), t, g * .4)
    return b
@snd('bone_rattle', 2)
def _(r, i):
    b = buf(1.4); bank = [strike(r, body(r, 'bone', f, .06, .5), .0004, .4) for f in r.uniform(750, 1900, 8)]; add(b, V('mobs_mc_skeleton_death', [.9, 1.05][i]), .0, .35)
    for t in np.concatenate([r.normal(c, .06, 9) for c in (.12, .4, .65, .9)][:4 - i]): add(b, pick(r, bank), max(0, t), .45 * r.random() ** 1.3 + .04)
    return room(r, b, .1, .3)
DRIVE = dict(impact=2., step=1.7, break_=1.8, kick_thud=2., land=2., bone=1.6, door_close=1.7, latch=1.5, book=1.7, cloth=1.7, chain=1.6)
def render(name):
    n, f, out = S[name]; res = []
    for i in range(n): r = rng(f'{name}{i}'); res.append(finish(r, f(r, i), **{'drive': next((v for k, v in DRIVE.items() if name.startswith(k)), 1.25), **out}))
    return res
