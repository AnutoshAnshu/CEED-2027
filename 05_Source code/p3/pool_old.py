"""Run the Paper-2 generators with varied seeds. Each instance writes into its own folder."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import sys, os, json, time, random, traceback, numpy as np
sys.path.insert(0, (CEED_ROOT + '/p2'))
_orig = np.random.default_rng
SEED = [0]
def patched(s=None):
    try: s = int(s)
    except Exception: s = 0
    return _orig([SEED[0], s])
np.random.default_rng = patched
import common, rlib, gen_a, gen_b, gen_c, gen_c2, gen_d, gen_e
MODS = [common, rlib, gen_a, gen_b, gen_c, gen_c2, gen_d, gen_e]
WHERE = {}
for m in [gen_a, gen_b, gen_c, gen_c2, gen_d, gen_e]:
    for k in dir(m):
        if len(k) <= 3 and k[0] in 'ABCDE' and k[1:].isdigit() and callable(getattr(m, k)): WHERE[k] = m
def run(tid, seed, out):
    os.makedirs(out, exist_ok=True)
    SEED[0] = seed; random.seed(seed)
    rlib.SKETCH = bool(int(os.environ.get('SKETCH', '0')))
    from shapely.geometry import Polygon as _P; gen_d.Polygon = _P
    for m in MODS:
        for g in ('IMG', 'BANK', 'OUT'):
            if hasattr(m, g): setattr(m, g, out)
    t = time.time()
    getattr(WHERE[tid], tid)()
    return time.time() - t
if __name__ == '__main__':
    root = sys.argv[1]; jobs = sys.argv[2:]
    for j in jobs:
        tid, seed = j.split(':'); seed = int(seed)
        out = f'{root}/{tid}/{seed:03d}'
        if os.path.exists(f'{out}/{tid}.json'): continue
        try:
            dt = run(tid, seed, out); print(f'OK {tid} {seed} {dt:.1f}s', flush=True)
        except Exception as e:
            print(f'FAIL {tid} {seed} {type(e).__name__}: {str(e)[:120]}', flush=True)
            open(f'{out}/FAIL', 'w').write(traceback.format_exc())
