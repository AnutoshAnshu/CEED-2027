"""Shared helpers for assemble2.py: embed images as WebP data URIs and convert generator output to app format."""
import io, os, glob, json, base64
from PIL import Image

def uri(path, maxw, q=80):
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); im = bg
    else: im = im.convert('RGB')
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=5)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def conv_new(tid, d, rng):
    src = json.load(open(glob.glob(f'{d}/*.json')[0], encoding='utf-8')); seed = os.path.basename(d)
    q = dict(id=f'{tid}-{seed}', sec=src['sec'], cat=src['cat'], q=src['q'], exp=src['exp'], t=int(src['t']))
    caps = src.get('figcaps') or []
    q['figs'] = [dict(src=uri(f'{d}/{f}', 1000), cap=caps[i] if i < len(caps) else '') for i, f in enumerate(src.get('figs', []))]
    if q['sec'] == 'NAT':
        q['ans'] = dict(v=float(src['ans']['v']), tol=float(src['ans'].get('tol', 0)))
    elif 'opts_img' in src:
        q['opts'] = [dict(img=uri(f'{d}/{f}', 560)) for f in src['opts_img']]
        ar = [Image.open(f'{d}/{f}').size for f in src['opts_img']]
        if max(w / h for w, h in ar) > 2.3: q['wide'] = True
        q['ans'] = src['ans']
    else:
        opts = list(src['opts_txt']); ans = src['ans']
        perm = list(rng.permutation(len(opts))); opts = [opts[i] for i in perm]
        ans = sorted(perm.index(a) for a in ans) if isinstance(ans, list) else perm.index(ans)
        q['opts'] = opts; q['ans'] = ans
    return q
