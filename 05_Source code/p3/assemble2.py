"""Quality pass (Dec 2026): rebuild the 48 daily Part A papers.

- Keeps the Blender-rendered spatial items (views, rotation, nets, folding, counting, mechanisms) from the current papers in
  `SRC` (the app's data/days), so no 3D re-render is needed.
- Drops question types that are not in the CEED style: seating puzzles, clock angles, lever balancing, contrast pick,
  type-anatomy recall, Latin-square matrices, trivial data averages, and the weak recall bank.
- Adds the CEED-style generators in g_ceed.py (pool in p3/pnew2) and the new bank in bank_ceed.py.
- Part B and the past-paper setup are kept as they are.
Run: python assemble2.py  (reads SRC, writes OUT; SRC and OUT may be the same folder.)
"""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')
import json, glob, os, sys, re, datetime as dt, numpy as np
sys.path.insert(0, CEED_ROOT + '/p3')
from assemble_util import uri, conv_new
import bank_ceed

R = CEED_ROOT + '/p3'
SRC = os.environ.get('CEED_SRC', CEED_ROOT + '/../01_App site (deploy this folder)/data')
OUT = os.environ.get('CEED_OUT', SRC)
NEW = R + '/pnew2'

# ---------------- reused items from the current papers
OLD = {}
for f in sorted(glob.glob(f'{SRC}/days/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for q in d['partA']:
        if q['id'].startswith('bank'): continue
        OLD.setdefault(q['id'].rsplit('-', 1)[0], []).append(q)
PARTB = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8'))['partB'] for f in glob.glob(f'{SRC}/days/*.json')}

# ---------------- new generated items
NEWQ = {}
def new_pool(tid):
    if tid not in NEWQ:
        NEWQ[tid] = [d for d in sorted(glob.glob(f'{NEW}/{tid}/*')) if glob.glob(f'{d}/*.json') and not os.path.exists(f'{d}/FAIL')]
    return NEWQ[tid]

def take(tid, rng, fallback=()):
    for t in (tid,) + tuple(fallback):
        if t.startswith('bank:'): return bank(t[5:], rng, None)
        if OLD.get(t): return dict(OLD[t].pop(0))
        p = new_pool(t)
        if p: return conv_new(t, p.pop(0), rng)
    raise RuntimeError('pool exhausted: ' + tid)

# ---------------- bank: new CEED-style items first, then the better items of the old JSON bank
KINDS = {'DT': ['MAT', 'DES'], 'MECHSCI': ['MECH', 'SCI'], 'ERGO': ['ERGO'], 'OBS': ['OBS', 'ANIM'], 'GK': ['ART', 'CRAFT', 'ENV', 'DES'], 'NAT': ['NAT']}
NEWB, OLDB = {}, {}
for it in bank_ceed.CEED_BANK:
    cat, sec = it[0], it[1]
    NEWB.setdefault('NAT' if sec == 'NAT' else cat, []).append(it)
# Trivia (founders, prize winners, recent news) and items that duplicate the new bank are dropped by index.
DROP = {'gk': {3, 12, 15, 17, 18, 19, 20, 22, 23, 24, 25, 26, 29, 40, 44, 45, 46, 52, 111}, 'tech': {181, 210, 211, 217, 234}}
for fn in ('gk', 'tech'):                       # the language bank (analogies, vocabulary) is no longer used: CEED has 0-1 such items a year
    for k, o in enumerate(json.load(open(f'{R}/banks/{fn}.json', encoding='utf-8'))):
        if o['cat'] == 'GEN' or len(o['opts']) != 4 or k in DROP[fn]: continue   # GEN = current-affairs trivia
        ans = o['ans'] if o['sec'] == 'MCQ' else sorted(o['ans'])
        OLDB.setdefault(o['cat'], []).append((o['cat'], o['sec'], o['q'], o['opts'], ans, o['exp'], int(o.get('t', 40))))
BQ, BUSE = {}, {}
def _refill(kind, rng):
    cats = KINDS[kind]
    a = [it for c in cats for it in NEWB.get(c, [])]; b = [it for c in cats for it in OLDB.get(c, [])] if kind != 'NAT' else []
    a = [a[i] for i in rng.permutation(len(a))]; b = [b[i] for i in rng.permutation(len(b))]
    out = []
    while a or b:                                # two new items for every old one while both last
        for _ in range(2):
            if a: out.append(a.pop())
        if b: out.append(b.pop())
    BQ.setdefault(kind, []).extend(out)

def bank(kind, rng, sec):
    if kind not in BQ or not BQ[kind]: _refill(kind, rng)
    want = 'NAT' if kind == 'NAT' else sec
    def find(pool):
        i = next((i for i, it in enumerate(pool) if it[1] == want), None)
        if i is None and want == 'MSQ': i = next((i for i, it in enumerate(pool) if it[1] == 'MCQ'), None)
        return i
    idx = find(BQ[kind])
    if idx is None: _refill(kind, rng); idx = find(BQ[kind])
    it = BQ[kind].pop(idx); BUSE[it[2]] = BUSE.get(it[2], 0) + 1
    cat, s, qt, opts, ans, exp, t = it
    bid = f'bank-{abs(hash(qt)) % 10**8}-{BUSE[it[2]]}'
    if s == 'NAT':
        return dict(id=bid, sec='NAT', cat=cat, q=qt, ans=dict(v=float(ans['v']), tol=float(ans.get('tol', 0))), exp=exp, t=t)
    perm = list(rng.permutation(4)); o2 = [opts[i] for i in perm]
    a2 = sorted(perm.index(a) for a in ans) if s == 'MSQ' else perm.index(ans)
    if sec == 'MSQ' and s == 'MCQ': a2 = [a2]; qt = qt + ' <span class="mut">(one or more options may be correct)</span>'
    return dict(id=bid, sec=sec or s, cat=cat, q=qt, opts=o2, ans=a2, exp=exp, t=t)

# ---------------- predicted 2027 blueprint
def build_partA(i, rng):
    a, b3 = i % 2, i % 3
    NAT = [['A1', 'A8'][a],
           ['CUBE_cut', 'FONT_count', 'MONO_len'][b3],
           'FOLD_punch',
           ['PAIRS_count', 'LADDER_min'][a],
           ['COUNT_triangles', 'COUNT_squares'][a],
           'bank:NAT' if a == 0 else 'A8',
           ['MONO_len', 'CUBE_cut', 'FONT_count'][b3],
           ('C1' if b3 == 0 and OLD.get('C1') else ['LADDER_min', 'PAIRS_count'][a])]
    MSQ = ['A3', 'B2', 'C13', 'B9', 'MECH_gears', ['FONT_sameM', 'OBS_embeddedM'][a], 'DATA_msq',
           'bank:DT', ['bank:MECHSCI', 'bank:ERGO'][a], ['SPO_jigsawM', 'bank:OBS'][a]]
    MCQ = ['A6', 'E1', ['A4', 'A5'][a], ['ROT_figrot', 'ROT_mirror_text'][a], 'B6', 'B1', ['FOLD_unfold', 'OVERLAY_flip'][a], 'GRID_warp',
           'SPO_locus', ['OBS_embedded', 'SPO_jigsaw'][a], 'SERIES_fig', 'LOGIC_odd', 'FONT_same', ['GESTALT_order', 'COL_value'][a],
           ['ANIM_spacing', 'COL_mix'][a], 'MECH_speed', ['ORDER_monuments', 'ORDER_movements', 'ORDER_icons'][b3], ['MATCH_craft', 'MATCH_dance'][a],
           ['MAT_photo', 'bank:DT'][a], 'bank:DT', 'bank:ERGO', 'bank:ERGO', 'bank:MECHSCI', 'bank:OBS', 'bank:OBS', 'bank:GK']
    FALL = {'C1': ('LADDER_min',), 'A1': ('A8',), 'DATA_msq': ('bank:ERGO',), 'FOLD_unfold': ('OVERLAY_flip',), 'MAT_photo': ('bank:DT',),
            'OBS_embeddedM': ('FONT_sameM',), 'SPO_jigsawM': ('FONT_sameM',), 'COL_value': ('GESTALT_order',), 'COL_mix': ('ANIM_spacing',)}
    qs = []
    for sec, slots in (('NAT', NAT), ('MSQ', MSQ), ('MCQ', MCQ)):
        for s in slots:
            q = bank(s[5:], rng, sec) if s.startswith('bank:') else take(s, rng, FALL.get(s, ()))
            if q['sec'] != sec: raise RuntimeError(f'{s} gave {q["sec"]} for {sec}')
            qs.append(q)
    mcq = [q for q in qs if q['sec'] == 'MCQ']; targets = list(rng.permutation([0, 1, 2, 3] * 7)[:len(mcq)])
    for q, tg in zip(mcq, targets):
        order = list(range(4)); order.remove(q['ans']); order.insert(int(tg), q['ans'])
        q['opts'] = [q['opts'][k] for k in order]; q['ans'] = int(tg)
    assert len(qs) == 44 and [q['sec'] for q in qs] == ['NAT'] * 8 + ['MSQ'] * 10 + ['MCQ'] * 26
    return qs

def main():
    rng = np.random.default_rng(20271)
    man = json.load(open(f'{SRC}/manifest.json', encoding='utf-8'))
    os.makedirs(f'{OUT}/days', exist_ok=True)
    for i, day in enumerate(man['days']):
        qa = build_partA(i, rng)
        json.dump(dict(date=day['date'], partA=qa, partB=PARTB[day['date']]), open(f'{OUT}/days/{day["date"]}.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
        print(day['date'], os.path.getsize(f'{OUT}/days/{day["date"]}.json') // 1024, 'KB', flush=True)
    man['pacing'] = [['Recall and applied knowledge: materials, crafts, art, UI', 'MCQ', 40], ['Typeface matching, colour, gestalt', 'MCQ/MSQ', 55],
                     ['Rotation, mirror, odd one out (2D)', 'MCQ', 50], ['Locus, jigsaw, hidden figure, distorted grid', 'MCQ', 70],
                     ['Overlays and transparent folds', 'MCQ', 75], ['Views and projections (3D)', 'MCQ/MSQ', 85], ['Cube nets and folding', 'MCQ/MSQ', 80],
                     ['Mechanisms and working principles', 'all', 60], ['Counting: cubes, surfaces, triangles, pairs, characters', 'NAT', 100],
                     ['Fold and punch holes', 'NAT', 80], ['Calculation NATs: volume, density, scale, monospace length', 'NAT', 90],
                     ['Board and path puzzles (fewest moves)', 'NAT', 120], ['Figure series with several rules', 'MCQ', 70], ['Data interpretation', 'MSQ', 90]]
    man['limits'] = [l for l in man['limits'] if 'hand-checked bank' not in l] + [
        'The knowledge questions come from a bank rewritten in December 2026 to match the 2024-2026 papers: applied product, process, mechanism, ergonomics and media questions, and calculation NATs. Ordering and matching items (monuments, movements, crafts, dances) are generated from checked fact tables. Some bank items repeat over 48 days.']
    man['built'] = dt.datetime.now().isoformat(timespec='minutes')
    json.dump(man, open(f'{OUT}/manifest.json', 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    print('bank items used', len(BUSE), 'max reuse', max(BUSE.values()), 'reused >2:', sum(v > 2 for v in BUSE.values()))
    print('old pools left', {k: len(v) for k, v in OLD.items() if v})

if __name__ == '__main__':
    main()
