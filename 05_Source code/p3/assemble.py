"""Build app/data: manifest.json + one JSON per day (Part A 44 Q + Part B 5 Q), images as WebP data URIs."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import json, glob, os, io, base64, sys, shutil, datetime as dt, numpy as np
from PIL import Image
sys.path.insert(0, (CEED_ROOT + '/p3'))
import partb
exec(open((CEED_ROOT + '/p3/bank_gk.py')).read()); exec(open((CEED_ROOT + '/p3/bank_tech.py')).read())
R = (CEED_ROOT + '/p3'); OUT = f'{R}/app/data'; os.makedirs(f'{OUT}/days', exist_ok=True)
START, END = dt.date(2026, 11, 30), dt.date(2027, 1, 16)
PYQ_DAYS = {'2026-12-06': '2022', '2026-12-13': '2023', '2026-12-20': '2024', '2026-12-27': '2025', '2027-01-03': '2026'}
GRAND = '2027-01-10'
CAT_OLD = dict(A1='COUNT', A3='ROT', A4='ROT', A5='ROT', A6='VIEW', A8='COUNT', B1='CUBE', B2='CUBE', B6='FOLD', B9='SPO', C13='VIEW', C1='MECH', E1='VIEW')
T_OLD = dict(A1=90, A3=80, A4=60, A5=75, A6=90, A8=100, B1=75, B2=90, B6=70, B9=80, C13=85, C1=75, E1=75)

def lineonly(path):
    im = Image.open(path).convert('L'); a = np.asarray(im)
    out = Image.fromarray(np.where(a < 110, 25, 255).astype(np.uint8)).convert('RGB')
    p2 = path.replace('.png', '_line.png'); out.save(p2); return p2
def uri(path, maxw, q=80):
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); im = bg
    else: im = im.convert('RGB')
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=5)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def instances(tid):
    root = f'{R}/pool/{tid}' if tid in CAT_OLD else f'{R}/photo' if tid == 'MAT_photo' else f'{R}/pnew/{tid}'
    norm, sk = [], []
    for d in sorted(glob.glob(f'{root}/*')):
        js = glob.glob(f'{d}/*.json')
        if not js or os.path.exists(f'{d}/FAIL'): continue
        (sk if int(os.path.basename(d)) >= 500 else norm).append(d)
    out = []
    while norm or sk:   # every third question in sketch style when available
        for _ in range(2):
            if norm: out.append(norm.pop(0))
        if sk: out.append(sk.pop(0))
    return out
POOL = {}
def take(tid, fallback=()):
    for t in (tid,) + tuple(fallback):
        if t not in POOL: POOL[t] = instances(t)
        if POOL[t]: return t, POOL[t].pop(0)
    raise RuntimeError('pool exhausted: ' + tid)

def conv(tid, d, rng):
    src = json.load(open(glob.glob(f'{d}/*.json')[0])); seed = os.path.basename(d)
    q = dict(id=f'{tid}-{seed}', sec=src['sec'], cat=src.get('cat') or CAT_OLD[tid], q=src['q'], exp=src['exp'], t=int(src.get('t') or T_OLD[tid]))
    caps = src.get('figcaps') or []
    q['figs'] = [dict(src=uri(f'{d}/{f}', 900), cap=caps[i] if i < len(caps) else '') for i, f in enumerate(src.get('figs', []))]
    if src.get('exp_img'): q['exp_img'] = uri(f'{d}/{src["exp_img"]}', 700)
    if q['sec'] == 'NAT':
        a = src['ans']; q['ans'] = dict(v=float(a['v']), tol=float(a.get('tol', 0)))
    else:
        if 'opts_img' in src:
            q['opts'] = [dict(img=uri(lineonly(f'{d}/{f}') if tid == 'E1' else f'{d}/{f}', 560)) for f in src['opts_img']]
            ar = [Image.open(f'{d}/{f}').size for f in src['opts_img']]
            if max(w / h for w, h in ar) > 2.3: q['wide'] = True
            q['ans'] = src['ans']
        else:
            opts = list(src['opts_txt']); ans = src['ans']
            if tid not in ('COL_value',):
                perm = list(rng.permutation(len(opts))); opts = [opts[i] for i in perm]
                ans = sorted(perm.index(a) for a in ans) if isinstance(ans, list) else perm.index(ans)
            q['opts'] = opts; q['ans'] = ans
    return q

BANK = {}
for it in GK + LANG + TECH: BANK.setdefault(it[0], []).append(it)
for fn in ('gk', 'lang', 'tech'):
    p = f'{R}/banks/{fn}.json'
    if os.path.exists(p):
        seen = {it[2].lower() for v in BANK.values() for it in v}
        for o in json.load(open(p)):
            try:
                if o['q'].lower() in seen or len(o['opts']) != 4: continue
                ans = o['ans'] if o['sec'] == 'MCQ' else sorted(o['ans'])
                BANK.setdefault(o['cat'], []).append((o['cat'], o['sec'], o['q'], o['opts'], ans, o['exp'], int(o.get('t', 40)))); seen.add(o['q'].lower())
            except Exception: pass
BKEYS = {'GK': ['ART', 'DES', 'CRAFT', 'ENV', 'GEN'], 'LANG': ['LANG'], 'ERGO': ['ERGO'], 'MAT': ['MAT'], 'ANIM': ['ANIM'], 'SCI': ['SCI']}
BQ = {}; BUSE = {}
def bank(kind, rng, sec='MCQ'):
    if kind == 'SCI' and not BANK.get('SCI'): kind = 'ERGO'
    if kind not in BQ or not BQ[kind]:
        items = [it for c in BKEYS[kind] for it in BANK.get(c, [])]
        order = list(rng.permutation(len(items))); BQ[kind] = [items[i] for i in order]
    def find(pool):
        i = next((i for i, it in enumerate(pool) if it[1] == sec), None)
        if i is None and sec == 'MSQ': i = next((i for i, it in enumerate(pool) if it[1] == 'MCQ'), None)
        return i
    pool = BQ[kind]; idx = find(pool)
    if idx is None:
        items = [it for c in BKEYS[kind] for it in BANK.get(c, [])]; order = list(rng.permutation(len(items)))
        pool.extend(items[i] for i in order); idx = find(pool)
    it = pool.pop(idx); BUSE[it[2]] = BUSE.get(it[2], 0) + 1
    cat, s, qt, opts, ans, exp, t = it
    perm = list(rng.permutation(4)); o2 = [opts[i] for i in perm]
    if s == 'MSQ': a2 = sorted(perm.index(a) for a in ans)
    else: a2 = perm.index(ans)
    if sec == 'MSQ' and s == 'MCQ': a2 = [a2]; qt = qt + ' <span class="mut">(one or more options may be correct)</span>'
    return dict(id=f'bank-{abs(hash(qt)) % 10**8}-{BUSE[it[2]]}', sec=sec, cat=cat, q=qt, opts=o2, ans=a2, exp=exp, t=t)

def build_partA(i, rng):
    a = i % 2; b3 = i % 3
    count_rot = ['A1', 'COUNT_squares', 'COUNT_triangles']
    n6 = ['NUM_fig', 'CLOCK_angle'][a]; n7 = [t for t in ['ANIM_frames', 'NUM_fig', 'CLOCK_angle'] if t != n6][b3 % 2]
    NAT = [(count_rot[b3], ('COUNT_squares', 'COUNT_triangles')), ('A8', ('COUNT_triangles',)), 'FOLD_punch', (['MECH_lever', 'MECH_pulley', 'C1'][b3], ('MECH_lever', 'MECH_pulley')), 'DATA_nat', n6, n7, (count_rot[(b3 + 1) % 3], ('COUNT_triangles', 'COUNT_squares'))]
    MSQ = ['A3', 'B2', 'B9', ('C13', ('B9', 'A3')), 'MECH_gears', ['DATA_msq', 'ARR_row'][a], ['SPO_jigsawM', 'OBS_embeddedM'][a], ['ARR_row', 'DATA_msq'][a], ('bank', 'MAT' if a else 'ERGO'), ('bank', 'GK')]
    cols = ['COL_contrast', 'COL_value', 'COL_mix']
    MCQ = ['A6', ('E1', ('A6',)), ['A4', 'A5'][a], ['ROT_figrot', 'ROT_mirror_text'][a], ['FOLD_unfold', 'ARR_circle'][a], 'B6', 'B1', 'SPO_locus', ['OBS_embedded', 'SPO_jigsaw'][a], ['SPO_jigsaw', 'OBS_embedded'][a],
           'LOGIC_matrix', 'LOGIC_odd', cols[b3], cols[(b3 + 1) % 3], 'TYPO_anatomy', 'ANIM_spacing', 'MECH_speed', 'MECH_tip',
           ('bank', 'ERGO'), ('bank', 'ERGO'), ('bank', 'MAT'), ('MAT_photo', ('bankMAT',)) if a else ('bank', 'MAT'), ('bank', 'GK'), ('bank', 'GK'), ('bank', 'LANG' if a else 'GK'), ('bank', ['ANIM', 'SCI', 'ERGO'][b3])]
    qs = []
    for sec, slots in (('NAT', NAT), ('MSQ', MSQ), ('MCQ', MCQ)):
        for s in slots:
            if isinstance(s, tuple) and s[0] == 'bank': q = bank(s[1], rng, sec)
            else:
                tid, fb = (s if isinstance(s, tuple) else (s, ()))
                try: t, d = take(tid, tuple(f for f in fb if not f.startswith('bank'))); q = conv(t, d, rng)
                except RuntimeError:
                    if fb and fb[0].startswith('bank'): q = bank(fb[0][4:], rng, sec)
                    else: raise
                if q['sec'] != sec: raise RuntimeError(f'{t} gave {q["sec"]} for {sec}')
            qs.append(q)
    # balance MCQ answer positions: 26 answers spread ~6-7 per letter
    mcq = [q for q in qs if q['sec'] == 'MCQ']; targets = list(rng.permutation([0, 1, 2, 3] * 7)[:len(mcq)])
    for q, tg in zip(mcq, targets):
        order = list(range(4)); order.remove(q['ans']); order.insert(int(tg), q['ans'])
        q['opts'] = [q['opts'][k] for k in order]; q['ans'] = int(tg)
    assert len(qs) == 44
    return qs

FORMS = sorted(glob.glob(f'{R}/forms/form_*.png'))
def build_partB(i, rng):
    tmp = f'/tmp/pb/{i}'; os.makedirs(tmp, exist_ok=True)
    shutil.copy(FORMS[i % len(FORMS)], f'{tmp}/form.png')
    qs = partb.make_set(rng, tmp, 'form.png')
    for q in qs:
        q['figs'] = [dict(src=uri(f'{tmp}/{f}', 800), cap=(q.get('figcaps') or [''] * 9)[k]) for k, f in enumerate(q.get('figs', []))]
        q.pop('figcaps', None)
    return qs

TIPS = ['Part B: read all five questions first, then start with the one you are surest of.',
        'Part A: first pass on time targets, second pass for marked questions.',
        'MSQ: tick only what you are sure of. Partial marks are safe; one wrong tick costs −1.',
        'NAT has no negative marks. Never leave one blank.',
        'Sketching: gesture first, then construction, then line weight. Shade last.',
        'Icons: one stroke weight, one corner style, one level of detail across all four.',
        'Form Sensitivity: keep the given form recognisable; add the details that make it work.',
        'Problem Identification: different angles (user, system, environment), each shown in a sketch.',
        'Creativity: give every frame a reason to exist; end with a twist.',
        'After the paper, open Results and redo the two slowest questions without the timer.']

def main():
    rng = np.random.default_rng(2027)
    days = []; d = START; i = 0
    while d <= END:
        ds = d.isoformat(); kind = 'pyq' if ds in PYQ_DAYS else 'grand' if ds == GRAND else 'daily'
        title = (f'Past-paper mock: CEED {PYQ_DAYS[ds]}' if kind == 'pyq' else 'Grand mock: predicted CEED 2027' if kind == 'grand' else f'Predicted full mock · Day {i + 1}')
        blurb = (f'Official CEED {PYQ_DAYS[ds]} paper under exam conditions, scored with its own key. The day\'s predicted paper is optional.' if kind == 'pyq'
                 else 'Treat this one exactly like 17 January: 9:00 start, Part A then Part B, no breaks beyond the real one.' if kind == 'grand' else TIPS[i % len(TIPS)])
        partA = build_partA(i, rng); partB = build_partB(i, rng)
        json.dump(dict(date=ds, partA=partA, partB=partB), open(f'{OUT}/days/{ds}.json', 'w'), separators=(',', ':'))
        days.append(dict(date=ds, n=i + 1, kind=kind, title=title, blurb=blurb, **({'pyq': PYQ_DAYS[ds]} if kind == 'pyq' else {})))
        print(ds, kind, os.path.getsize(f'{OUT}/days/{ds}.json') // 1024, 'KB', flush=True)
        d += dt.timedelta(days=1); i += 1
    # past papers
    pyq = {}
    for y in ['2022', '2023', '2024', '2025', '2026']:
        k = json.load(open(f'{CEED_ROOT}/../03_Research/research_notes/CEED 2027 Part B and prediction/keys_{y}.json'))
        secs = [dict(t=s['type'], **{'from': s['from'], 'to': s['to']}, m=s['marks'], neg=abs(s.get('neg', 0)), partial=bool(s.get('partial'))) for s in k['sections']]
        ans = {}
        for q, a in k['answers'].items():
            e = {}
            if a.get('dropped'): e['drop'] = True; e['award'] = a.get('award_all') or a.get('marks_to_all'); e['text'] = 'dropped, marks to all'
            elif a['type'] == 'NAT':
                if a.get('accepted'): e['acc'] = a['accepted']; e['text'] = ' or '.join(map(str, a['accepted']))
                else: e['min'] = a['min']; e['max'] = a['max']; e['text'] = a.get('key_text') or (str(a['min']) if a['min'] == a['max'] else f"{a['min']} to {a['max']}")
            elif a['type'] == 'MSQ':
                e['v'] = a['value']; e['text'] = ','.join(a['value'])
                if a.get('accepted'): e['accm'] = a['accepted']; e['text'] = ' or '.join(','.join(x) for x in a['accepted'])
            else: e['v'] = a['value']; e['text'] = a['value']
            ans[q] = e
        n = max(int(q) for q in k['answers']); total = sum((s['to'] - s['from'] + 1) * s['marks'] for s in k['sections'])
        note = 'Marking as in the official CEED 2022 brochure: NAT +3, MSQ +3/−0.2, MCQ +2/−0.5.' if y == '2022' else ''
        pyq[y] = dict(paper=k['paper_pdf'], key=k['key_pdf'], n=n, total=total, minutes=60, secs=secs, ans=ans, note=note)
    pacing = [['Recall: GK, crafts, materials, terms', 'MCQ', 35], ['Colour, typography, quick visual checks', 'MCQ', 40], ['Rotation, mirror, odd-one-out (2D)', 'MCQ', 50],
              ['Locus, jigsaw, hidden figure', 'MCQ', 65], ['Views and projections (3D)', 'MCQ/MSQ', 85], ['Cube nets and folding', 'MCQ/MSQ', 80], ['Mechanisms: gears, levers, pulleys', 'all', 75],
              ['Counting cubes, squares, triangles, surfaces', 'NAT', 95], ['Fold and punch holes', 'NAT', 80], ['Data interpretation', 'NAT/MSQ', 90], ['Seating and logic puzzles', 'MCQ/MSQ', 130],
              ['Number and figure patterns, clocks', 'NAT/MCQ', 70], ['Ergonomics and UX scenarios', 'MCQ/MSQ', 40]]
    limits = ['The questions are generated, not copied from real papers. Figures are rendered from 3D models and exact geometry: clean line drawings, shaded renders and pencil-sketch versions. They do not include real product photographs.',
              'The general-awareness, materials, ergonomics and media questions come from a hand-checked bank of about 240 facts. Over 49 days these repeat, roughly every 2–3 weeks for ergonomics and materials. That works as spaced revision, but you will recognise some.',
              'The predicted blueprint is an estimate from 2020–2026 trends. The real 2027 paper can differ in mix, difficulty and new question types.',
              'Part B is marked by you against the criteria printed with each question. The optional AI feedback works only when the app is opened inside Claude, and it cannot reproduce the real double-blind evaluators exactly.',
              'Past papers open as the official PDFs from ceed.iitb.ac.in; the app does not copy them. Answer keys were read from the official key PDFs and cross-checked, but not compared visually. Check the PDF if a mark looks wrong.',
              
              'Target times are calibrated estimates that leave about 8 minutes for review. They are not official.',
              'Progress syncs across devices only inside Claude while signed in. On Netlify it is saved in that browser.']
    man = dict(exam='2027-01-17T09:00:00+05:30', days=days, pyq=pyq, pacing=pacing, limits=limits, built=dt.datetime.now().isoformat(timespec='minutes'))
    json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=0)
    print('bank reuse max', max(BUSE.values()), 'items used', len(BUSE))

if __name__ == '__main__':
    main()
