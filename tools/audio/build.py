"""python3 build.py [names...]   renders, encodes to assets/audio/*.mp3, writes assets/audio.json
Loops: the mp3 holds PAD s of the loop's end, the loop, then PAD s of its start. Any window of (loopEnd - loopStart) seconds is one exact period,
so playback is seamless whatever encoder delay a browser does or doesn't trim."""
import sys, os, json, subprocess, time, glob
from lib import *
import oneshots, loops, beds
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); OUT = ROOT + '/assets/audio'; CACHE = os.environ.get('AUDIO_CACHE', '/home/claude/scratch/audio/cache'); PAD = .396          # 11 mp3 frames
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
# mix: loudness each sound should have at its ref distance (LUFS); vol follows from the measured file. (target, ref metres)
MIX = {'step_': (-25, 2), 'step_metal': (-23, 2), 'step_glass': (-24, 2), 'step_cloth': (-28, 2), 'land_soft': (-23, 2), 'land_hard': (-19, 3), 'jump_effort': (-29, 2), 'crouch_rustle': (-31, 2),
 'impact_': (-22, 2), 'impact_cloth': (-26, 2), 'impact_paper': (-25, 2), 'break_': (-19, 3), 'scrape_wood': (-25, 2), 'scrape_stone': (-23, 2.5), 'pickup': (-28, 2), 'throw_whoosh': (-27, 2), 'kick_whoosh': (-25, 2),
 'kick_thud': (-17, 4), 'door_burst_wood': (-10, 6), 'door_burst_metal': (-10, 6), 'door_secret_fall': (-14, 6), 'door_open_creak': (-24, 2.5), 'door_close': (-20, 3), 'latch': (-26, 2), 'lantern_': (-26, 2),
 'splash_big': (-17, 4), 'splash_small': (-22, 3), 'swim_stroke': (-24, 2), 'lever_pull': (-20, 3), 'floor_tilt_rumble': (-14, 6), 'boulder_hit': (-10, 8), 'gold_shimmer': (-22, 3), 'blade_swing': (-18, 3), 'teleport': (-17, 4), 'chain_rattle': (-23, 2.5),
 'bell_ding': (-21, 3), 'book_flutter': (-25, 2), 'jar_clink': (-24, 2), 'coins_spill': (-22, 2.5), 'cloth_flap': (-28, 2), 'bone_rattle': (-23, 2.5),
 'fire_crackle': (-25, 2.5), 'candle_flutter': (-38, .8), 'kettle_simmer': (-29, 1.5), 'stove_hum': (-29, 2), 'river_rush': (-21, 5), 'river_rush_far': (-27, 8), 'waterfall_roar': (-17, 6), 'drip_cave': (-31, 4), 'wind_tunnel_far': (-28, 6), 'wind_forest': (-26, 10),
 'forest_night_birds': (-29, 10), 'jungle_chirp': (-29, 6), 'root_creak': (-30, 4), 'stump_laugh_far': (-34, 6), 'bats_rustle_far': (-31, 6), 'moss_hum': (-32, 2.5), 'jars_ring': (-33, 2), 'battle_far': (-31, 6), 'stone_murmur': (-28, 5), 'rat_scratch_far': (-33, 4), 'underwater_loop': (-20, 4), 'boulder_roll_loop': (-16, 6), 'amb_': (-27, 10), 'amb_gnome': (-30, 10)}
KBPS = {'amb_': 48, 'amb_forest': 56, 'amb_wizard': 56, 'amb_jungle': 56, 'amb_lizard': 56, 'loop': 56, 'shot': 64, 'river_rush': 64, 'waterfall_roar': 64, 'fire_crackle': 64, 'stove_hum': 56, 'moss_hum': 48, 'river_rush_far': 48, 'root_creak': 48, 'stump_laugh_far': 48, 'stone_murmur': 48, 'wind_tunnel_far': 48, 'battle_far': 56, 'underwater_loop': 48, 'candle_flutter': 56, 'rat_scratch_far': 56, 'drip_cave': 56, 'bats_rustle_far': 56}
KBPS.update(json.loads(os.environ.get('KBPS', '{}')))
def lookup(d, n, default=None):
    if n in d: return d[n]
    k = [p for p in d if p.endswith('_') and n.startswith(p)]; return d[max(k, key=len)] if k else default
def enc(x, path, k):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{k}k', '-compression_level', '0', '-map_metadata', '-1', '-id3v2_version', '0', '-fflags', '+bitexact', path], input=x.astype(np.float32).tobytes(), check=True)
def best_seam(path, n):
    """the period n is exact anywhere, so start the loop where the coded signal matches itself best (value and slope)"""
    d = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); s = np.arange(3200, int(2 * PAD * SR) - 3200, 2); e = lambda k: d[s + n + k] - d[s + k]
    return s[np.argmin(np.abs(e(0)) + np.abs(e(-1)) + np.abs(e(1)) + 2 * np.abs(e(1) - e(0)) + 2 * np.abs(e(0) - e(-1)))] / SR
def main(names):
    jp = ROOT + '/assets/audio.json'; J = json.load(open(jp)) if os.path.exists(jp) and names else {}
    for mod, kind in ((oneshots, 'shot'), (loops, 'loop'), (beds, 'loop')):
        for n in (mod.S if kind == 'shot' else mod.L):
            if names and n not in names: continue
            c = f'{CACHE}/{n}.npz'; t = time.time()
            if os.environ.get('REUSE') and os.path.exists(c): z = np.load(c); xs = [z[k] for k in z.files]
            else: xs = mod.render(n) if kind == 'shot' else [mod.render(n)]; np.savez(c, *[x.astype(np.float32) for x in xs])
            tgt, ref = lookup(MIX, n); lu = float(np.mean([lufs(x) for x in xs])); vol = round(min(1., db(tgt - lu)), 3); e = {'files': [], 'loop': kind == 'loop', 'vol': vol, 'ref': ref}
            for i, x in enumerate(xs):
                f = n + (f'_{i + 1}' if len(xs) > 1 else '') + '.mp3'; e['files'].append(f); k = 80 if kind == 'shot' and len(x) < SR * .8 else KBPS.get(n) or lookup(KBPS, n) or KBPS[kind]
                if kind == 'loop': p = int(PAD * SR); n0 = len(x); x = np.concatenate([x[-p:], x, x[:p]])
                enc(x, f'{OUT}/{f}', k)
                if kind == 'loop': a = best_seam(f'{OUT}/{f}', n0); e['loopStart'], e['loopEnd'] = round(a, 6), round(a + n0 / SR, 6)
            J[n] = e; print(f'{n:20s} {len(xs)}x lufs {lu:.1f} vol {vol} {time.time() - t:.1f}s', flush=True)
    order = list(oneshots.S) + list(loops.L) + list(beds.L); J = {k: J[k] for k in order if k in J}
    open(jp, 'w').write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in J.items()) + '\n}\n'); keep = {f for v in J.values() for f in v['files']}
    for f in glob.glob(OUT + '/*.mp3'):
        if os.path.basename(f) not in keep: os.remove(f)
    print(len(J), 'names', len(keep), 'files', sum(os.path.getsize(f'{OUT}/{f}') for f in keep) / 1e6, 'MB')
if __name__ == '__main__': main(sys.argv[1:])
