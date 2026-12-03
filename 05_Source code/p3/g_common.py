"""Shared helpers for the new 2D question generators."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os, json, math, itertools, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageOps, ImageDraw, ImageFont

FD = (CEED_ROOT + '/p2/fonts')
for f in os.listdir(FD):
    try: font_manager.fontManager.addfont(os.path.join(FD, f))
    except Exception: pass
plt.rcParams['font.family'] = 'Inter'
plt.rcParams['font.weight'] = 'regular'
INK = '#1d1d1f'; RED = '#c62828'; BLUE = '#1f5fbf'; GREY = '#9a9a9a'; PAPER = '#f4f4f6'
LETTERS = 'ABCD'

def fig_ax(w=6, h=6, lim=None):
    fig = plt.figure(figsize=(w, h), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_aspect('equal'); ax.axis('off')
    if lim: ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3])
    return fig, ax

def autocrop(path, margin=16):
    im = Image.open(path).convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    diff = ImageOps.invert(ImageOps.grayscale(Image.composite(im, bg, Image.new('L', im.size, 255))))
    box = diff.point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        box = (max(0, box[0] - margin), max(0, box[1] - margin), min(im.width, box[2] + margin), min(im.height, box[3] + margin))
        im = im.crop(box)
    im.save(path)

def save(fig, path, crop=True, margin=16):
    fig.savefig(path, dpi=fig.dpi, facecolor='white')
    plt.close(fig)
    if crop: autocrop(path, margin)
    return os.path.basename(path)

def pil_font(size, family='Inter', variation=None):
    p = os.path.join(FD, family + '.ttf') if not family.startswith('/') else family
    f = ImageFont.truetype(p, size)
    try: f.set_variation_by_name(variation or 'Regular')
    except Exception:
        try: f.set_variation_by_axes([400])
        except Exception: pass
    return f

def shuffle_opts(rng, opts, ans):
    """opts: list; ans: index or list of indices. Returns permuted opts, new ans."""
    perm = list(rng.permutation(len(opts)))
    new = [opts[i] for i in perm]
    if isinstance(ans, list): return new, sorted(perm.index(a) for a in ans)
    return new, perm.index(ans)

def Q(sec, mod, cat, q, ans, exp, figs=(), figcaps=None, opts_txt=None, opts_img=None, t=60, **kw):
    d = dict(sec=sec, mod=mod, cat=cat, q=q, figs=list(figs), ans=ans, exp=exp, t=int(t))
    if figcaps: d['figcaps'] = figcaps
    if opts_txt is not None: d['opts_txt'] = list(opts_txt)
    if opts_img is not None: d['opts_img'] = list(opts_img)
    d.update(kw)
    if sec == 'MCQ':
        n = len(d.get('opts_txt') or d.get('opts_img'))
        assert isinstance(ans, (int, np.integer)) and 0 <= ans < n
        d['ans'] = int(ans)
    elif sec == 'MSQ':
        assert isinstance(ans, list) and 1 <= len(ans) <= 4
        d['ans'] = sorted(int(a) for a in ans)
    else:
        assert 'v' in ans
    return d

def distinct_imgs(paths, tol=0.004):
    arrs = []
    for p in paths:
        im = np.asarray(Image.open(p).convert('L').resize((160, 160)), dtype=float) / 255
        arrs.append(im)
    for i in range(len(arrs)):
        for j in range(i + 1, len(arrs)):
            if np.mean(np.abs(arrs[i] - arrs[j])) < tol: return False
    return True
