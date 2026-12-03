import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import sys, os, json, time, traceback, importlib, numpy as np
sys.path.insert(0, (CEED_ROOT + '/p3'))
MODS = ['g_logic', 'g_mech', 'g_vis', 'g_data', 'g_ceed']
REG = {}
for m in MODS:
    try:
        mod = importlib.import_module(m); REG.update(mod.ALL)
    except ModuleNotFoundError as e:
        if e.name != m: raise
def run(tid, seed, root):
    out = f'{root}/{tid}/{seed:03d}'; os.makedirs(out, exist_ok=True)
    if os.path.exists(f'{out}/{tid}.json'): return 'skip'
    rng = np.random.default_rng([seed, abs(hash(tid)) % 100000])
    t = time.time(); d = REG[tid](rng, out); d['id'] = tid
    json.dump(d, open(f'{out}/{tid}.json', 'w'), indent=1)
    return f'{time.time() - t:.1f}s'
if __name__ == '__main__':
    root = sys.argv[1]
    for j in sys.argv[2:]:
        tid, s = j.split(':')
        for seed in ([int(s)] if '-' not in s else range(int(s.split('-')[0]), int(s.split('-')[1]) + 1)):
            try: print('OK', tid, seed, run(tid, seed, root), flush=True)
            except Exception as e:
                print('FAIL', tid, seed, type(e).__name__, str(e)[:150], flush=True)
                os.makedirs(f'{root}/{tid}/{seed:03d}', exist_ok=True); open(f'{root}/{tid}/{seed:03d}/FAIL', 'w').write(traceback.format_exc())
