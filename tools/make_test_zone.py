"""ENGINE test data: the whole map as crude boxes in the exact file format of docs/CONTRACT.md.
usage: python3 tools/make_test_zone.py OUTDIR      then open  index.html?assets=OUTDIR
Never writes into assets/. Not shipped content, only something to run the engine on."""
import sys, os, json, base64, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import world_data as W
from holelib import *
from holelib.mesh import split_normals
OUT = sys.argv[1]; os.makedirs(OUT + '/zones', exist_ok=True)
rng = np.random.default_rng(5); C = .25
wx = lambda p: (p - W.CX) * W.S
wz = lambda p: (p - W.CY) * W.S
P2 = lambda poly: [[round(wx(a), 4), round(wz(b), 4)] for a, b in poly]
enc = lambda l: np.clip(np.sqrt(np.clip(l, 0, 4) / 4) * 255 + .5, 0, 255).astype(np.uint8)

class Bin:
    def __init__(s): s.b = bytearray()
    def put(s, a):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); s.b += np.ascontiguousarray(a).tobytes(); return o
def rec(B, V, N, U, F, mat, kind=None, area=None, uv2=None, A=None, Fl=None):
    lo = V.min(0); hi = np.maximum(V.max(0), lo + 1e-4); n = len(V)
    p = np.zeros((n, 4), np.uint16); p[:, :3] = np.round((V - lo) / (hi - lo) * 65535)
    q = np.zeros((n, 4), np.int8); q[:, :3] = np.round(N * 127)
    ulo, uhi = U.min(0), U.max(0); o = (ulo + uhi) / 2; s = np.maximum((uhi - ulo) / 2, 1e-6)
    r = dict(mat=mat, bmin=lo.tolist(), bmax=hi.tolist(), uvs=[*s.tolist(), *o.tolist()], nv=n, ni=int(F.size), idx32=n > 65535,
             pos=B.put(p), nrm=B.put(q), uv=B.put(np.round((U - o) / s * 32767).astype(np.int16)), uv2=None, colA=None, colF=None)
    if uv2 is not None: r['uv2'] = B.put(np.round(np.clip(uv2, 0, 1) * 65535).astype(np.uint16))
    if A is not None:
        for k, c in (('colA', A), ('colF', Fl)):
            e = np.zeros((n, 4), np.uint8); e[:, :3] = enc(c); r[k] = B.put(e)
    r['idx'] = B.put(F.astype(np.uint32 if n > 65535 else np.uint16).ravel())
    if kind: r['kind'] = kind
    if area: r['area'] = area
    return r
def save(name, js, B):
    json.dump(js, open(name + '.json', 'w')); json.dump(dict(b64=base64.b64encode(bytes(B.b)).decode()), open(name + '.mesh.json', 'w'))

# ---------------------------------------------------------------- rasterise
x0, z0, x1, z1 = -48, -36, 42, 36; nx = int((x1 - x0) / C); nz = int((z1 - z0) / C)
gx = x0 + (np.arange(nx) + .5) * C; gz = z0 + (np.arange(nz) + .5) * C; X, Z = np.meshgrid(gx, gz)
def inside(poly):
    P = np.array(poly); r = np.zeros(X.shape, bool); j = len(P) - 1
    for i in range(len(P)):
        a, b = P[i], P[j]
        with np.errstate(divide='ignore', invalid='ignore'):
            c = ((a[1] > Z) != (b[1] > Z)) & (X < (b[0] - a[0]) * (Z - a[1]) / (b[1] - a[1]) + a[0])
        r ^= c; j = i
    return r
own = np.full(X.shape, -1); fl = np.zeros(X.shape); ce = np.zeros(X.shape); surf = 6.1
for i, a in enumerate(W.A):
    m = inside(P2(a['poly']))
    for h in a['holes']: m &= ~inside(P2(h))
    m &= own < 0; own[m] = i; fl[m] = a['y']; ce[m] = a['y'] + a['h']
    if a.get('ramp'):
        r = a['ramp']; t = np.clip((Z - wz(r['from_px'])) / (wz(r['to_px']) - wz(r['from_px'])), 0, 1); fl[m] = (r['y0'] + np.round(t * r['steps']) / r['steps'] * (r['y1'] - r['y0']))[m]; ce[m] = a['h']
    if a.get('pits'):
        for p in a['pits']:
            q = p['rect']; k = m & (X > wx(q[0])) & (X < wx(q[2])) & (Z > wz(q[1])) & (Z < wz(q[3])); fl[k] = -p['depth']
names = [a['id'] for a in W.A]
def near_area(d):   # floor of what a door leads to
    x, z = (wx(d['rect'][0]) + wx(d['rect'][2])) / 2, (wz(d['rect'][1]) + wz(d['rect'][3])) / 2
    return 1.2 if d['id'] in ('d28_30', 's31_32') and False else 0.0
# make every door hole at least two cells wide and reach both sides
for d in W.D:
    a, b, c, e = d['rect']; a, b, c, e = wx(a), wz(b), wx(c), wz(e)
    if d['axis'] == 'x': a -= .3; c += .3
    else: b -= .3; e += .3
    k = (X > a) & (X < c) & (Z > b) & (Z < e) & (own < 0)
    zone_i = 0
    own[k] = 1000 + W.D.index(d); fl[k] = 0; ce[k] = d['h']
sx, sz = wx(W.SHAFT['px'][0]), wz(W.SHAFT['px'][1]); sh = (X - sx) ** 2 + (Z - sz) ** 2 < W.SHAFT['r'] ** 2; ce[sh & (own == 0)] = surf

lights = []; al = {}
for i, a in enumerate(W.A):
    m = np.argwhere(own == i)
    if len(m) == 0: continue
    n = 1 + len(m) // 700
    for k in m[rng.choice(len(m), n)]:
        c = [1, .5, .16] if rng.random() < .7 else ([.25, .9, .3] if rng.random() < .5 else [.35, .5, 1.]); g = 'F' if c[0] == 1 else 'A'
        l = dict(p=[float(gx[k[1]]), float(fl[k[0], k[1]] + min(1.5, a['h'] * .7)), float(gz[k[0]])], c=c, i=1.6, r=6.0, g=g, halo=.7, name='candle'); lights.append((i, l)); al.setdefault(i, []).append(l)
def light(V, N, i):
    n = len(V); amb = np.array([.05, .075, .1]) if a_zone(i) != 'forest' else np.array([.16, .26, .3]); A = np.tile(amb, (n, 1)) * (.6 + .4 * N[:, 1:2]); Fm = np.zeros((n, 3))
    for l in al.get(i, []):
        d = np.array(l['p']) - V; r = np.linalg.norm(d, axis=1); w = np.clip(np.einsum('ij,ij->i', N, d) / (r + 1e-6) * .8 + .2, 0, 1) / (r * r + .35) * l['i'] * np.clip(1 - (r / l['r']) ** 4, 0, 1) ** 2
        (Fm if l['g'] == 'F' else A)[:] += w[:, None] * np.array(l['c'])
    return A, Fm
def a_zone(i): return 'forest' if i == -9 else W.A[i]['zone']

class Geo:
    def __init__(s): s.q = {}
    def quad(s, area, mat, p, n): s.q.setdefault((area, mat), []).append((p, n))
def build(zone):
    G = Geo()
    if zone == 'forest':
        for j in range(nz):
            for i in range(nx):
                d = math.hypot(gx[i] - sx, gz[j] - sz)
                if d < 13 and not sh[j, i]:
                    f = lambda x, z: surf + .35 * max(0, math.hypot(x - sx, z - sz) - 3) * .3 + .1 * math.sin(x * 1.3) * math.cos(z * 1.1) * min(1, max(0, math.hypot(x - sx, z - sz) - 1.5))
                    a, b, c, e = x0 + i * C, z0 + j * C, x0 + (i + 1) * C, z0 + (j + 1) * C
                    G.quad(-9, 'leaf_litter', [(a, f(a, e), e), (c, f(c, e), e), (c, f(c, b), b), (a, f(a, b), b)], (0, 1, 0))
                    for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                        X2, Z2 = gx[i] + di * C, gz[j] + dj * C
                        if math.hypot(X2 - sx, Z2 - sz) >= 13:
                            u = np.array([di, 0, dj]); w = np.array([dj, 0, -di]) * C / 2; q = np.array([gx[i], surf, gz[j]]) + u * C / 2
                            G.quad(-9, 'bark_moss', [q + w, q - w, q - w + [0, 6, 0], q + w + [0, 6, 0]], -u)
        return G
    for j in range(1, nz - 1):
        for i in range(1, nx - 1):
            o = own[j, i]
            if o < 0: continue
            if o >= 1000:
                nb = [own[j + dj, i + di] for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (0, 3), (3, 0))]
                nb = [k for k in nb if 0 <= k < 1000]; ar = nb[0] if nb else 0
            else: ar = o
            if W.A[ar]['zone'] != zone: continue
            a = W.A[ar]; f, c = fl[j, i], ce[j, i]; xa, za, xb, zb = x0 + i * C, z0 + j * C, x0 + (i + 1) * C, z0 + (j + 1) * C
            G.quad(ar, a['floor'], [(xa, f, zb), (xb, f, zb), (xb, f, za), (xa, f, za)], (0, 1, 0))
            if not (sh[j, i] and o == 0): G.quad(ar, a['ceil'], [(xa, c, za), (xb, c, za), (xb, c, zb), (xa, c, zb)], (0, -1, 0))
            for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                u = np.array([di, 0, dj], float); w = np.array([dj, 0, -di]) * C / 2; q = np.array([gx[i], 0, gz[j]]) + u * C / 2; k = own[j + dj, i + di]
                seg = [(f, c)] if k < 0 else [(f, min(c, fl[j + dj, i + di])), (max(f, ce[j + dj, i + di]), c)]
                for lo, hi in seg:
                    while hi - lo > .02:
                        t = min(hi, lo + 1.0); G.quad(ar, a['walls'], [q + w + [0, lo, 0], q - w + [0, lo, 0], q - w + [0, t, 0], q + w + [0, t, 0]], -u); lo = t
    return G

# ---------------------------------------------------------------- props
def simple(m, col, mass, sound, **k): return m, dict(col=col, mass=mass, sound=sound, **k)
def door(mat, w=.87, h=1.95, t=.07):
    m = box(mat, w, h, t, .01)
    for y in (.3, 1.6): m += box('iron_rust', w, .09, t + .03, .01).move(0, y, 0)
    return m + sphere('iron_cast', .05, 8, 6).move(w / 2 - .12, .95, t / 2 + .02) + sphere('iron_cast', .05, 8, 6).move(w / 2 - .12, .95, -t / 2 - .1)
B0 = lambda m: dict(t='box', h=((m.bounds()[1] - m.bounds()[0]) / 2).tolist(), c=((m.bounds()[1] + m.bounds()[0]) / 2).tolist())
def cy(r, h): return dict(t='cyl', r=r, hh=h / 2, c=[0, h / 2, 0])
mug = lathe('clay_pot', [(0, 0), (.035, 0), (.042, .09), (.036, .09), (.03, .01), (0, .01)], 10) + tube('clay_pot', spline([(.04, .07, 0), (.075, .06, 0), (.04, .02, 0)], 6), .006, 5)
bottle = lathe('glass_green', [(0, 0), (.04, 0), (.042, .14), (.014, .19), (.014, .25), (0, .25)], 10)
barrel = lathe('wood_rough', [(0, 0), (.22, 0), (.27, .35), (.22, .7), (0, .7)], 14) + lathe('iron_rust', [(.255, .15), (.262, .2)], 14) + lathe('iron_rust', [(.262, .5), (.255, .55)], 14)
crate = box('wood_plank', .4, .36, .4, .015); stool = cyl('wood_dark', .17, .04, 12, bevel=.01).move(0, .4, 0) + join([tube('wood_dark', [(.12 * math.cos(a), .4, .12 * math.sin(a)), (.17 * math.cos(a), 0, .17 * math.sin(a))], .018, 6) for a in (0, 2.1, 4.2)])
skull = sculpt('bone', lambda p: smin(sd_ellipsoid(p, (0, .1, 0), (.07, .075, .09)), sd_box(p, (0, .04, .05), (.035, .03, .03), .01), .03), (-.1, 0, -.1), (.1, .2, .1), .012, 300)
lant = lathe('iron_cast', [(0, 0), (.09, 0), (.1, .03), (0, .03)], 8) + cyl('glass_amber', .06, .14, 8, caps=False).move(0, .03, 0) + cyl('iron_cast', .09, .05, 8, r2=.02).move(0, .17, 0) + tube('iron_chain', [(0, .22, 0), (0, .75, 0)], .008, 5)
PR = dict(mug=simple(mug, cy(.045, .09), .3, 'ceramic', **{'break': True}, shards='clay_pot'), bottle=simple(bottle, cy(.042, .25), .4, 'glass', **{'break': True}, shards='glass_green'), barrel=simple(barrel, cy(.26, .7), 22, 'wood'), crate=simple(crate, B0(crate), 7, 'wood'),
          stool=simple(stool, B0(stool), 3, 'wood'), skull=simple(skull, dict(t='ball', r=.08, c=[0, .08, 0]), .8, 'bone', **{'break': True}, shards='bone'), lantern_hang=simple(lant, dict(t='cyl', r=.09, hh=.12, c=[0, .12, 0]), 1.5, 'metal'),
          door_wood=simple(door('wood_door'), None, 16, 'wood'), door_stone_secret=simple(door('stone_wall', t=.16), None, 200, 'stone'), door_metal_slide=simple(door('steel', t=.06), None, 40, 'metal'), lever=simple(box('iron_cast', .12, .2, .06, .01) + tube('iron_rust', [(0, .1, 0), (0, .45, .1)], .02, 6), None, 5, 'metal'))
B = Bin(); PJ = {}
for n, (m, k) in PR.items():
    ms = []
    for mat, (V, F, U) in m.parts.items():
        v, nn, u, f = split_normals(V, F, U); ms.append(rec(B, v, nn, u, f, mat))
    k = {a: b for a, b in k.items() if b is not None}; k.setdefault('col', B0(m)); PJ[n] = dict(k, meshes=ms, float=n in ('barrel', 'crate', 'bottle'))
save(OUT + '/props', PJ, B)

# ---------------------------------------------------------------- zones
probes = []
from PIL import Image
for zone in ['forest'] + list(dict.fromkeys(a['zone'] for a in W.A)):
    G = build(zone); B = Bin(); meshes = []; cv = []; ci = []; cn = 0
    allp = np.array([p for q in G.q.values() for p, _ in q]).reshape(-1, 3); lo = allp.min(0); hi = allp.max(0); R = 512
    lmA = np.zeros((R, R, 3)); lmF = np.zeros((R, R, 3)); props = []; fx = []; trig = []; snd = []
    U, V_ = np.meshgrid((np.arange(R) + .5) / R, (np.arange(R) + .5) / R); PX = lo[0] + U * (hi[0] - lo[0]); PZ = lo[2] + V_ * (hi[2] - lo[2])
    ii = np.clip(((PX - x0) / C).astype(int), 0, nx - 1); jj = np.clip(((PZ - z0) / C).astype(int), 0, nz - 1); o = own[jj, ii]
    ids = {k[0] for k in G.q}
    for i in ids:
        m = np.ones_like(o, bool) if i == -9 else (o == i); y = surf if i == -9 else W.A[i]['y']
        p = np.stack([PX[m], np.full(m.sum(), y + .9), PZ[m]], 1); a, f = light(p, np.tile([0, .5, 0], (len(p), 1)), i); nz_ = (.8 + .35 * fbm(p * 1.3, 3))[:, None]; lmA[m] = a * nz_; lmF[m] = f * nz_
    for s in range(6):    # bleed into the walls
        for L in (lmA, lmF):
            e = L.sum(2) == 0; b = np.maximum.reduce([np.roll(L, 1, 0), np.roll(L, -1, 0), np.roll(L, 1, 1), np.roll(L, -1, 1)]); L[e] = b[e]
    for L, k in ((lmA, 'a'), (lmF, 'f')): Image.fromarray(enc(L)).save(f'{OUT}/zones/{zone}_{k}.webp', quality=92)
    for (ar, mat), q in G.q.items():
        V = np.array([p for p, _ in q], float).reshape(-1, 3); N = np.repeat(np.array([n for _, n in q], float), 4, 0); F = (np.arange(len(q))[:, None] * 4 + np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3)
        t = tile(mat) or 2.; ax = np.abs(N).argmax(1); UU = np.stack([np.where(ax == 0, V[:, 2], V[:, 0]), np.where(ax == 1, -V[:, 2], V[:, 1])], 1) / (t if t > 1 else 2.)
        uv2 = (V[:, [0, 2]] + N[:, [0, 2]] * .12 - lo[[0, 2]]) / (hi - lo)[[0, 2]]
        meshes.append(rec(B, V, N, UU, F, mat, 'shell', 'a0' if ar == -9 else names[ar], uv2)); cv.append(V); ci.append(F + cn); cn += len(V)
    boxes = []; cyls = []
    st = {}
    def static(i, m, x, y, z, yaw=0, col=None):
        m = m.rot(y=yaw).move(x, y, z); st.setdefault(i, Mesh()).__iadd__(m)
        if col is not None:
            q = [0, math.sin(math.radians(yaw) / 2), 0, math.cos(math.radians(yaw) / 2)]; boxes.append(dict(c=[x, y + col[1], z], h=col, q=q, surface='wood'))
    table = box('wood_dark', 1.2, .05, .7, .012).move(0, .7, 0) + join([box('wood_dark', .07, .7, .07, .01).move(sx_ * .52, 0, sz_ * .28) for sx_ in (-1, 1) for sz_ in (-1, 1)]) + cyl('wax_white', .02, .1, 8).move(0, .75, 0)
    for i in ids:
        cells = np.argwhere(own == i) if i != -9 else np.array([[int((sz + 6 * math.sin(a) - z0) / C), int((sx + 6 * math.cos(a) - x0) / C)] for a in np.linspace(0, 6.2, 40)])
        if len(cells) < 60 and i != -9: continue
        good = [c for c in cells if i == -9 or (own[c[0] - 4:c[0] + 5, c[1] - 4:c[1] + 5] == i).all()]
        if i != -9 and W.A[i].get('river'): continue
        for k in range(min(4, len(good) // 40)):
            c = good[rng.integers(len(good))]; x, z = float(gx[c[1]]), float(gz[c[0]]); y = surf + .3 if i == -9 else float(fl[c[0], c[1]])
            if i != -9 and W.A[i]['h'] < 1.9: continue
            if k == 0 and i != -9:
                static(i, table, x, y, z, rng.uniform(0, 360), [.6, .375, .35])
                fx.append(dict(t='flame', p=[x, y + .87, z], s=[.05, .1, .05], c=[1, .7, .35], rate=1)); 
                for a in range(3): props.append(dict(n=['mug', 'bottle', 'skull'][a], p=[x + rng.uniform(-.2, .2), y + .752, z + rng.uniform(-.2, .2)], q=[0, 0, 0, 1], s=1, area=names[i]))
            else:
                for a in range(2): props.append(dict(n=['barrel', 'crate', 'stool', 'mug'][rng.integers(4)], p=[x + a * .6, y + .002, z], q=[0, 0, 0, 1], s=1, area='a0' if i == -9 else names[i]))
        for k in range(min(6, len(good) // 25)):
            c = good[rng.integers(len(good))]; x, z = float(gx[c[1]]), float(gz[c[0]]); y = surf + .2 if i == -9 else float(fl[c[0], c[1]])
            m = card('fern_black' if i != -9 else 'fern', .6, .5); static(i, m + m.rot(y=90), x, y, z, rng.uniform(0, 360))
        if good:
            c = good[rng.integers(len(good))]; x, z = float(gx[c[1]]), float(gz[c[0]]); y = surf if i == -9 else W.A[i]['y']; h = 5 if i == -9 else W.A[i]['h']
            if h > 1.9: props.append(dict(n='lantern_hang', p=[x, y + min(h, 2.6) - .75, z], q=[0, 0, 0, 1], s=1, area='a0' if i == -9 else names[i], hang=True))
            fx.append(dict(t=str(rng.choice(['drip', 'smoke', 'mist', 'embers', 'dust', 'motes', 'shaft'])), p=[x, y + 1, z], s=[1, 1.2, 1], c=[.8, .9, 1], rate=1))
        ys = [.35, 1.1, 1.8]
        for c in cells[::max(1, len(cells) // 12)]:
            for yy in ys: probes.append((i, [float(gx[c[1]]), (surf if i == -9 else float(fl[c[0], c[1]])) + yy, float(gz[c[0]])]))
    for i, m in st.items():
        for mat, (V, F, UU) in m.parts.items():
            v, n, u, f = split_normals(V, F, UU); a, fm = light(v, n, i); meshes.append(rec(B, v, n, u, f, mat, 'static', 'a0' if i == -9 else names[i], A=a, Fl=fm))
    if zone == 'wizard': c = P2([(247, 762)])[0]; trig.append(dict(t='teleport', p=[c[0], 0, c[1]], r=.7, to=[wx(200), surf + 1, wz(1230)], yaw=140))
    if zone == 'halls':
        for n in range(6): trig.append(dict(t='lever', n=n + 1, p=[wx(800 + n * 14), 1.1, wz(1070)], yaw=180))
        trig.append(dict(t='blade', p=[wx(700), 3.0, wz(1100)], len=2.1, axis='x', period=2.6))
    if zone == 'trogs': trig.append(dict(t='boat', p=[wx(560), -1.55, wz(300)], yaw=0))
    if zone == 'jungle': trig.append(dict(t='boat', p=[wx(1230), -1.55, wz(455)], yaw=90))
    V = np.vstack(cv).astype(np.float32); I = np.vstack(ci).astype(np.uint32); col = dict(nv=len(V), ni=int(I.size), v=B.put(V), i=B.put(I))
    save(f'{OUT}/zones/{zone}', dict(zone=zone, lightmap=dict(A=f'{zone}_a.webp', F=f'{zone}_f.webp', range=4.0), meshes=meshes, col=col, boxes=boxes, cyls=cyls, props=props, lights=[l for i, l in lights if i in ids], fx=fx, sounds=snd, triggers=trig), B)
    print(zone, len(meshes), 'meshes', len(V), 'verts', len(props), 'props', flush=True)

# ---------------------------------------------------------------- probes + world
pos = np.array([p for _, p in probes], np.float32); dirs = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); cA = np.zeros((len(pos), 6, 4), np.uint8); cF = cA.copy()
for d in range(6):
    for i in {i for i, _ in probes}:
        m = np.array([k == i for k, _ in probes]); a, f = light(pos[m].astype(float), np.tile(dirs[d], (m.sum(), 1)), i); cA[m, d, :3] = enc(a); cF[m, d, :3] = enc(f)
B = Bin(); B.put(pos); B.put(cA); B.put(cF); save(OUT + '/probes', dict(n=len(pos)), B)
adj = {}
ow2 = own.copy()
for dj, di in ((0, 1), (1, 0), (0, 2), (2, 0)):
    a = own[:nz - dj, :nx - di].ravel(); b = own[dj:, di:].ravel(); k = (a >= 0) & (b >= 0) & (a != b)
    for p, q in set(zip(a[k].tolist(), b[k].tolist())): adj.setdefault(p, set()).add(q); adj.setdefault(q, set()).add(p)
pvs = {}
for i in range(len(W.A)):
    seen = {i}; fr = {i}
    for _ in range(5): fr = {q for p in fr for q in adj.get(p, ())} - seen; seen |= fr
    pvs[names[i]] = [names[k] for k in seen if k < 1000]
pvs['a0'] = ['a0', 'a1']; pvs['a1'].append('a0')
mood = dict(roots=[.06, .05, .03], burrow=[.05, .07, .03], wizard=[.05, .04, .09], trogs=[.03, .06, .09], halls=[.05, .05, .07], ogre=[.05, .07, .04], jungle=[.05, .1, .05], cavern=[.04, .05, .08], lizards=[.02, .09, .07], gnomes=[.08, .05, .03])
areas = [dict(id='a0', num=0, name='The Forest', zone='forest', poly=[[sx + 13 * math.cos(t), sz + 13 * math.sin(t)] for t in np.linspace(0, 6.28, 24)], y=surf, h=12, mood=dict(fog=[.10, .2, .2], near=4, far=26, amb='amb_forest', reverb=.05))]
for a in W.A: areas.append(dict(id=a['id'], num=a['num'], name=a['name'], zone=a['zone'], poly=P2(a['poly']), y=a['y'], h=a['h'], mood=dict(fog=mood[a['zone']], near=3, far=28, amb='amb_dungeon', reverb=.5)))
doors = [dict(id=d['id'], kind=d['kind'], rect=[wx(d['rect'][0]), wz(d['rect'][1]), wx(d['rect'][2]), wz(d['rect'][3])], axis=d['axis'], y=0, h=d['h'], locked=d['locked']) for d in W.D]
flow = lambda pts: [dict(p=[wx(a), wz(b)], d=[c, d]) for a, b, c, d in pts]
water = [dict(id='riverW', y=-1.55, poly=P2(next(a for a in W.A if a['id'] == 'riverW')['poly']), flow=flow([(140, 150, .9, .3), (400, 230, .9, .3), (600, 300, .9, .3), (900, 380, 1, 0)])),
         dict(id='riverE', y=-1.55, poly=P2(next(a for a in W.A if a['id'] == 'riverE')['poly']), flow=flow([(1200, 450, 1, 0), (1450, 460, 1, -.1), (1600, 340, .4, -.9), (1700, 200, .9, -.4), (1900, 150, .9, -.4)]), fall=dict(x=wx(1868), top=-1.55, bottom=-14))]
br = dict(p=[[wx(a), wz(b)] for a, b in W.BRIDGE['px']], w=1.5, rise=.9)
json.dump(dict(areas=areas, doors=doors, pvs=pvs, spawn=dict(p=[sx + 4, surf + .8, sz + 3], yaw=300), shaft=dict(p=[sx, sz], r=.62, y0=0, top=surf), water=water, bridge=br), open(OUT + '/world.json', 'w'))
print('probes', len(pos))
