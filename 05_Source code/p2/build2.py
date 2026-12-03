import json, glob, base64, io, os, numpy as np
from PIL import Image
IMG = 'img'
ORDER = {'NAT': ['A1', 'A9', 'B4', 'C1', 'A2', 'A8', 'C7', 'D4'],
         'MSQ': ['A3', 'B2', 'C13', 'B8', 'C2', 'B9', 'C12', 'D1', 'D3', 'D10'],
         'MCQ': ['A4', 'A5', 'A6', 'C4', 'C5', 'C3', 'B1', 'B3', 'B5', 'B6', 'B7', 'D5', 'C6', 'C8', 'D13', 'C9', 'C10', 'D14', 'D2', 'D6', 'D7', 'D8', 'D9', 'D11', 'D12', 'D15']}
NOSHUF = {'D8'}
MODULES = {'M1': 'M1 Surface and edge counting', 'M2': 'M2 Cube stacks and shape counting', 'M3': 'M3 Fold, cut and unfold',
  'M4': 'M4 Nets and dice', 'M5': 'M5 Views, shadows and sections', 'M6': 'M6 Rotation, mirror and tiling',
  'M7': 'M7 Mechanisms and physics', 'M8': 'M8 Materials and manufacturing', 'M9': 'M9 Reasoning and NAT arithmetic',
  'M10': 'M10 Fonts, colour, gestalt and observation', 'M11': 'M11 Ergonomics, UX and media', 'M12': 'M12 Culture GK'}
cache = {}; total = 0
def uri(fn, maxw):
    global total
    key = (fn, maxw)
    if key in cache: return cache[key]
    p = os.path.join(IMG, fn)
    if fn.endswith('.webp'):
        b = open(p, 'rb').read()
    else:
        im = Image.open(p).convert('RGB')
        if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, 'WEBP', quality=84, method=6); b = buf.getvalue()
    total += len(b)
    cache[key] = 'data:image/webp;base64,' + base64.b64encode(b).decode()
    return cache[key]
bank = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob('bank/*.json')}
out = []; rng = np.random.default_rng(2027)
targets = list(np.random.default_rng(7).permutation([0, 1, 2, 3] * 7)[:25]); mcq_k = 0
for sec in ('NAT', 'MSQ', 'MCQ'):
    for qid in ORDER[sec]:
        q = bank[qid]; assert q['sec'] == sec, qid
        o = {'id': qid, 'sec': sec, 'mod': q['mod'], 'q': q['q'], 'exp': q['exp']}
        o['figs'] = [uri(f, 1000) for f in q.get('figs', [])]
        if q.get('figcaps'): o['figcaps'] = q['figcaps']
        if q.get('exp_img'): o['exp_img'] = uri(q['exp_img'], 700)
        ans = q['ans']
        if sec != 'NAT':
            if 'opts_img' in q:
                o['opts'] = [f'<img src="{uri(f, 560)}" alt="Option">' for f in q['opts_img']]; o['visual'] = True
            else:
                opts = list(q['opts_txt'])
                if qid not in NOSHUF:
                    perm = list(rng.permutation(len(opts)))
                    opts = [opts[i] for i in perm]
                    ans = sorted(perm.index(a) for a in ans) if isinstance(ans, list) else perm.index(ans)
                o['opts'] = opts
        else:
            ans = {'v': float(ans['v']), 'tol': float(ans['tol'])}
        if sec == 'MCQ' and qid not in NOSHUF:
            t = int(targets[mcq_k]); mcq_k += 1
            opts = o['opts']; order = list(range(len(opts)))
            order.remove(ans); order.insert(t, ans)
            o['opts'] = [opts[i] for i in order]; ans = t
        o['ans'] = ans
        out.append(o)
assert len(out) == 44
d = [0, 0, 0, 0]
for o in out:
    if o['sec'] == 'MCQ': d[o['ans']] += 1
print('MCQ key distribution A-D', d, 'image bytes', total)
js = 'const MODULES = ' + json.dumps(MODULES) + ';\nconst QUESTIONS = ' + json.dumps(out, ensure_ascii=False) + ';\n'
open('questions2.js', 'w').write(js)
html = open('app2.html').read().replace('<script src="questions.js"></script>', '<script>\n' + js + '\n</script>')
os.makedirs('dist', exist_ok=True); open('dist/index.html', 'w').write(html)
print('html bytes', len(html))
