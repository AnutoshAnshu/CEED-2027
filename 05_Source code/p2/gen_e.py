import os as _os
_TMP = _os.environ.get('POOL_TMP', '/tmp'); _os.makedirs(_TMP, exist_ok=True)
"""Batch E: side-view matching (MCQ) built on the A6 machinery."""
from gen_a import *

def E1():
    rng = np.random.default_rng(41)
    nx, ny = 4, 3
    V1, V2 = DIR, iso_dir(215, 32)
    base = frozenset((x, y, -1) for x in range(nx) for y in range(ny))
    RIGHT, LEFT, FRONT = (1, -0.0001, 0.0001), (-1, 0.0001, 0.0001), (0.0001, -1, 0.0001)
    for attempt in range(300):
        H = rng.integers(0, 4, size=(nx, ny))
        if (H == 0).sum() > 2 or H.sum() < 14 or (H == 3).sum() < 2: continue
        cells = frozenset((x, y, z) for x in range(nx) for y in range(ny) for z in range(H[x, y]))
        groups = [[((x, y, H[x, y] - 1), (0, 0, 1))] if H[x, y] > 0 else [((x, y, -1), (0, 0, 1))] for x in range(nx) for y in range(ny)]
        c1 = id_render(cells | base, groups, V1, target=(2, 1.5, 1)); c2 = id_render(cells | base, groups, V2, target=(2, 1.5, 1))
        if not all(max(a, b) >= 500 for a, b in zip(c1, c2)): continue
        tg = (2, 1.5, 1.5)
        vox_fig(cells, f'{_TMP}/E_r.png', direction=RIGHT, mode='solid', res=420, target=tg)
        vox_fig(cells, f'{_TMP}/E_l.png', direction=LEFT, mode='solid', res=420, target=tg)
        vox_fig(cells, f'{_TMP}/E_f.png', direction=FRONT, mode='solid', res=420, target=tg)
        if same_img(f'{_TMP}/E_r.png', f'{_TMP}/E_l.png') or same_img(f'{_TMP}/E_r.png', f'{_TMP}/E_f.png') or same_img(f'{_TMP}/E_l.png', f'{_TMP}/E_f.png'): continue
        found = False
        for _ in range(60):
            H2 = H.copy(); x, y = rng.integers(nx), rng.integers(ny); H2[x, y] = int(np.clip(H2[x, y] + rng.choice([-1, 1, 2]), 0, 3))
            c2s = frozenset((a, b, z) for a in range(nx) for b in range(ny) for z in range(H2[a, b]))
            vox_fig(c2s, f'{_TMP}/E_d.png', direction=RIGHT, mode='solid', res=420, target=tg)
            if not any(same_img(f'{_TMP}/E_d.png', f'{_TMP}/{k}.png') for k in ('E_r', 'E_l', 'E_f')): found = True; break
        if found: break
    for i, V in enumerate((V1, V2)):
        f = f'{IMG}/E1_q{i+1}.png'; cam = vox_fig(cells, f, direction=V, mode='solid', target=(2, 1.5, 1.5), margin=1.5); front_marker(cam, f, 2, 0); finish(f)
    variants = [('true', cells, RIGHT), ('left', cells, LEFT), ('front', cells, FRONT), ('d', c2s, RIGHT)]
    perm = rng.permutation(4); variants = [variants[i] for i in perm]; files = []
    for i, (k, c, d) in enumerate(variants):
        f = f'E1_o{i}.png'; vox_fig(c, f'{IMG}/{f}', direction=d, mode='solid', res=420, target=tg); finish(f'{IMG}/{f}'); files.append(f)
    for i in range(4):
        for j in range(i + 1, 4): assert not same_img(f'{IMG}/{files[i]}', f'{IMG}/{files[j]}')
    save_q('E1', sec='MCQ', mod='M5', q='Figures 1 and 2 show the same solid from the front-right and from the back-left. Which option is its <b>right side view</b>, as seen by someone standing to the right of the FRONT and looking straight at it? Only visible edges are drawn.',
           figs=['E1_q1.png', 'E1_q2.png'], figcaps=['Figure 1', 'Figure 2'], opts_img=files, ans=[v[0] for v in variants].index('true'),
           exp='Stand on the right: the FRONT arrow now points to your left, so the front of the object is on the left of the view. Read the height of the tallest column in each row going back and draw the steps. One wrong option is the left view (front on the right), one is the front view, and one has a single column changed.')
