import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os as _os
_TMP = _os.environ.get('POOL_TMP', __import__('tempfile').gettempdir()); _os.makedirs(_TMP, exist_ok=True)
import json, os, sys, numpy as np
sys.path.insert(0, (CEED_ROOT + '/p2'))
from rlib import *
from vox import *
from PIL import Image
BANK = (CEED_ROOT + '/p2/bank')
def save_q(qid, **kw):
    kw['id'] = qid
    json.dump(kw, open(os.path.join(BANK, qid + '.json'), 'w'), indent=1)
    print('saved', qid, kw.get('ans'))

def id_colors(n, seed=1):
    rng = np.random.default_rng(seed); cols = set()
    while len(cols) < n:
        c = tuple(int(x) for x in rng.integers(20, 236, 3))
        if all(sum(abs(a - b) for a, b in zip(c, o)) > 60 for o in cols): cols.add(c)
    return list(cols)

def srgb2lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def id_render(cells, groups, direction, res=500, name='id', margin=1.3, target=None):
    """Render exposed faces of voxel cells with a unique flat colour per group, looking along -direction.
    Returns pixel count per group (same order)."""
    reset_tech((res, res))
    sc = bpy.context.scene; sc.render.filter_size = 0.01
    cols = id_colors(len(groups))
    fc = {}
    allf = set(exposed_faces(cells))
    for f in allf: fc[f] = (1, 1, 1)
    for g, col in zip(groups, cols):
        for f in g:
            if f in allf: fc[f] = tuple(srgb2lin(c) for c in col)
    ob = blender_voxels(cells, name, mode='solid', face_colors=fc)
    tgt = target if target is not None else tuple(np.mean(np.array(list(cells)), axis=0) + 0.5)
    cam = camera(target=tgt, direction=direction); fit_ortho(cam, [ob], margin)
    p = render(name, f'{_TMP}/{name}.png')
    a = np.asarray(Image.open(p).convert('RGB')).astype(int)
    out = []
    for col in cols:
        m = np.all(np.abs(a - np.array(col)) <= 3, axis=2)
        out.append(int(m.sum()))
    return out

def same_img(p1, p2, tol=0.002):
    a = np.asarray(Image.open(p1).convert('L').resize((256, 256))).astype(float)
    b = np.asarray(Image.open(p2).convert('L').resize((256, 256))).astype(float)
    return np.mean(np.abs(a - b) > 40) < tol
