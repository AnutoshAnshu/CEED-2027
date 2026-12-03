import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os as _os
_TMP = _os.environ.get('POOL_TMP', __import__('tempfile').gettempdir()); _os.makedirs(_TMP, exist_ok=True)
"""Batch A: voxel spatial questions with computed keys."""
from common import *
from rlib import _LDIR
import random

IMG = (CEED_ROOT + '/p2/img')
DIR = iso_dir(35, 30)

def vox_fig(cells, path, direction=DIR, mode='cubes', res=700, margin=1.2, hidden=False, thick=2.2, target=None, base=(0.97, 0.97, 1.0)):
    reset_tech((res, res))
    ob = blender_voxels(cells, 'v', mode=mode, base=base)
    tgt = target if target is not None else tuple(np.mean(np.array(list(cells)), axis=0) + 0.5)
    cam = camera(target=tgt, direction=direction); fit_ortho(cam, [ob], margin)
    freestyle(thickness=thick, crease=140, hidden=hidden)
    if mode == 'cubes': enable_edge_marks()
    render('x', path)
    return cam

def front_marker(cam, path, cx, ymin, z=0.0, dist=1.6, label='FRONT'):
    a = project(cam, (cx, ymin - dist - 1.0, z)); b = project(cam, (cx, ymin - 0.25, z))
    annotate(path, arrows=[(*a, *b, (60, 60, 60))], labels=[(a[0], a[1] + 26 if a[1] > b[1] else a[1] - 26, label, (60, 60, 60))], size=24, crop=False)

def plan_fix(path, label='FRONT'):
    """Rotate a straight-down render 180° so the front is at the bottom; add a FRONT arrow below."""
    im = Image.open(path).convert('RGB').rotate(180)
    im = autocrop(im, margin=10)
    W, H = im.size
    out = Image.new('RGB', (W, H + 90), 'white'); out.paste(im, (0, 0))
    out.save(path)
    cx = W / 2
    annotate(path, arrows=[(cx, H + 70, cx, H + 12, (60, 60, 60))], labels=[(cx + 70, H + 52, label, (60, 60, 60))], size=22, crop=False)
    finish(path)

def per_cube_groups(cells):
    return [[(c, d) for d in DIRS] for c in cells]

def all_cubes_visible(cells, direction, minpix=250):
    cnt = id_render(cells, per_cube_groups(cells), direction)
    return min(cnt) >= minpix

def random_polycube(n, rng):
    cells = {(0, 0, 0)}
    while len(cells) < n:
        c = rng.choice(sorted(cells)); d = DIRS[rng.integers(6)]
        cells.add((c[0] + d[0], c[1] + d[1], c[2] + d[2]))
    return norm(cells)

# ---------------- A1: cube stack count (NAT) ----------------
def A1():
    rng = np.random.default_rng(11)
    for attempt in range(400):
        H = np.zeros((4, 4), int)
        for (x, y) in [(x, y) for x in range(4) for y in range(4)]:
            if rng.random() < 0.72: H[x, y] = rng.integers(1, 5)
        if (H > 0).sum() < 10 or H.sum() < 18 or H.sum() > 26: continue
        # every column's top face must be clearly visible from the view
        tops = []
        for x in range(4):
            for y in range(4):
                if H[x, y] > 0: tops.append([((x, y, H[x, y] - 1), (0, 0, 1))])
        cells_raw = frozenset((x, y, z) for x in range(4) for y in range(4) for z in range(H[x, y]))
        cnt = id_render(cells_raw, tops, DIR, target=(2, 2, 1.5), margin=1.4)
        if min(cnt) < 600: continue
        break
    cells = cells_raw
    cam = vox_fig(cells, f'{IMG}/A1_iso.png', target=(2, 2, 1.5), margin=1.45); front_marker(cam, f'{IMG}/A1_iso.png', 2, 0); finish(f'{IMG}/A1_iso.png')
    vox_fig(cells, f'{IMG}/A1_top.png', direction=(0.0001, -0.0001, 1), target=(2, 2, 1.5), res=500, margin=1.3); plan_fix(f'{IMG}/A1_top.png')
    ans = int(H.sum())
    save_q('A1', sec='NAT', mod='M2',
           q='A stack is built from identical cubes. Every cube rests either on the table or on another cube, and there are no gaps inside a column. Figure 1 shows the stack; Figure 2 shows it from directly above. How many cubes are in the stack?',
           figs=['A1_iso.png', 'A1_top.png'], figcaps=['Figure 1', 'Figure 2 (top view)'],
           ans={'v': ans, 'tol': 0},
           exp=f'The top view shows which squares hold a column, and Figure 1 shows each column\'s height. Column heights, row by row from the back: {H.T[::-1].tolist()}. Adding them gives {ans} cubes. Count column by column, never cube by cube, so nothing is counted twice.')

# ---------------- A2: tunnelled block, unpainted cubes (NAT) ----------------
def A2():
    n = 5
    full = {(x, y, z) for x in range(n) for y in range(n) for z in range(n)}
    t1 = {(1, y, 3) for y in range(n)}        # front-to-back tunnel (along y), at x=1, z=3
    t2 = {(x, 2, 1) for x in range(n)}        # left-to-right tunnel (along x), at y=2, z=1
    t3 = {(3, 1, z) for z in range(n)}        # vertical tunnel at x=3, y=1
    cells = frozenset(full - t1 - t2 - t3)
    S = set(cells)
    unpainted = sum(1 for c in S if all((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in S for d in DIRS))
    tun = t1 | t2 | t3
    reset_tech((760, 760))
    fc = {}
    for (c, d) in exposed_faces(cells):
        nb = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        t = 0.42 + 0.58 * (np.dot(np.array(d, float), _LDIR) + 1) / 2
        k = 0.55 if nb in tun else 1.0
        fc[(c, d)] = tuple(min(1, b * t * k) for b in (0.97, 0.97, 1.0))
    ob = blender_voxels(cells, 'v', mode='cubes', face_colors=fc)
    cam = camera(target=(2.5, 2.5, 2.5), direction=DIR); fit_ortho(cam, [ob], 1.15)
    freestyle(thickness=2.0, crease=140); enable_edge_marks(); render('x', f'{IMG}/A2.png'); finish(f'{IMG}/A2.png')
    removed = len(full) - len(cells)
    save_q('A2', sec='NAT', mod='M2',
           q='A 5 × 5 × 5 block is made of 125 identical unit cubes. Three straight square tunnels, each one cube wide, are cut right through the block, from the openings you can see to the opposite faces. The entire surface of what remains, including the inside walls of the tunnels, is then painted. How many unit cubes have <b>no paint at all</b>?',
           figs=['A2.png'], ans={'v': unpainted, 'tol': 0},
           exp=f'The tunnels remove {removed} cubes, leaving {len(cells)}. A cube stays unpainted only if all six of its neighbours are still there. Before the tunnels, the hidden 3 × 3 × 3 core had 27 such cubes. Every core cube that touches a tunnel (or was removed) loses that status. Checking each core cube leaves {unpainted}.')

# ---------------- A3: rotations vs mirror images (MSQ) ----------------
def A3():
    rng = np.random.default_rng(5)
    while True:
        cells = random_polycube(6, rng)
        if not is_chiral(cells): continue
        orients = {tuple(sorted(apply(M, cells))) for M in ROTS}
        if len(orients) == 24 and max(max(c) for c in cells) <= 3: break
    mir = mirror(cells)
    good = []
    order = rng.permutation(24)
    def pick(src, k, avoid):
        out = []
        for i in rng.permutation(24):
            o = apply(ROTS[i], src)
            if o in avoid or o == src: continue
            if all_cubes_visible(o, DIR, 300): out.append(o); avoid.add(o)
            if len(out) == k: return out
    avoid = {cells}
    rots = pick(cells, 2, avoid); mirs = pick(mir, 2, avoid)
    vox_fig(cells, f'{IMG}/A3_q.png', mode='cubes'); finish(f'{IMG}/A3_q.png')
    opts = [(r, True) for r in rots] + [(m, False) for m in mirs]
    perm = rng.permutation(4); opts = [opts[i] for i in perm]
    files = []
    for i, (o, _) in enumerate(opts):
        f = f'A3_o{i}.png'; vox_fig(o, f'{IMG}/{f}', res=520); finish(f'{IMG}/{f}'); files.append(f)
    ans = [i for i, (_, r) in enumerate(opts) if r]
    save_q('A3', sec='MSQ', mod='M6', q='Which of the options show the object in Figure 1 simply turned to a new position (no mirroring)?',
           figs=['A3_q.png'], opts_img=files, ans=ans,
           exp='Find the end cubes and trace the path through the object: which way does the third arm turn, relative to the first two? The two rotated copies keep that turn. The other two turn the opposite way, so they are mirror images. No rotation can turn a mirror image back into the original.')

# ---------------- A4: mirror image in a vertical mirror to the right (MCQ) ----------------
def A4():
    rng = np.random.default_rng(21)
    while True:
        cells = random_polycube(7, rng)
        if is_chiral(cells) and all_cubes_visible(cells, DIR, 300) and len({tuple(sorted(apply(M, cells))) for M in ROTS}) == 24: break
    mx = mirror(cells, 0); my = mirror(cells, 1); mz = mirror(cells, 2)
    rot180 = apply(np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]]), cells)
    # option shapes, all seen from the same camera
    cand = [('mx', mx), ('my', my), ('mz', mz), ('r', rot180)]
    # render the question with a mirror plane drawn
    vox_fig(cells, f'{IMG}/A4_q.png');
    files = []; perm = rng.permutation(4); cand = [cand[i] for i in perm]
    for i, (k, o) in enumerate(cand):
        f = f'A4_o{i}.png'; vox_fig(o, f'{IMG}/{f}', res=520); finish(f'{IMG}/{f}'); files.append(f)
    for i in range(4):
        for j in range(i + 1, 4):
            assert not same_img(f'{IMG}/{files[i]}', f'{IMG}/{files[j]}'), 'duplicate options'
    finish(f'{IMG}/A4_q.png')
    ans = [k for k, _ in cand].index('mx')
    save_q('A4', sec='MCQ', mod='M6', q='A large vertical mirror stands to the <b>right</b> of the object, facing it (the mirror is parallel to the object\'s right-hand side faces). Which option shows the reflection, as seen from the same viewpoint as the figure?',
           figs=['A4_q.png'], opts_img=files, ans=int(ans),
           exp='A mirror on the right reverses only the left–right direction: everything keeps its height and its depth, but the left end becomes the right end. One distractor is reflected front-to-back (a mirror behind the object), one is upside down (a water image), and one is the object turned 180°, which is not a reflection at all.')

# ---------------- A5: rotation about axes (MCQ) ----------------
def Rz(): return np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])   # +90 about z (anticlockwise seen from +z)
def Rx(): return np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
def Ry(): return np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
def A5():
    rng = np.random.default_rng(8)
    seqs = {'correct': Rx() @ Rz(), 'zx_rev': Rz() @ Rx(), 'z_only_neg': Rx() @ Rz().T, 'x_neg': Rx().T @ Rz()}
    while True:
        cells = random_polycube(6, rng)
        if not (is_chiral(cells) and len({tuple(sorted(apply(M, cells))) for M in ROTS}) == 24): continue
        if not all_cubes_visible(cells, DIR, 250): continue
        shapes = {k: apply(M, cells) for k, M in seqs.items()}
        if len(set(shapes.values())) < 4: continue
        if all(all_cubes_visible(o, DIR, 250) for o in shapes.values()): break
    cam = vox_fig(cells, f'{IMG}/A5_q.png', margin=1.3)
    o = np.array(project(cam, (0, 0, 0)))
    dirs = {k: np.array(project(cam, v)) - o for k, v in (('x', (1, 0, 0)), ('y', (0, 1, 0)), ('z', (0, 0, 1)))}
    im = autocrop(Image.open(f'{IMG}/A5_q.png').convert('RGB'))
    W, H = im.size; pad = 200
    canvas = Image.new('RGB', (W + pad, H + 40), 'white'); canvas.paste(im, (pad, 20)); canvas.save(f'{IMG}/A5_q.png')
    O = (110, H - 40); arrows = []; labels = []
    for k, v in dirs.items():
        u = v / np.linalg.norm(v) * 85; tip = (O[0] + u[0], O[1] + u[1])
        arrows.append((*O, *tip, (40, 40, 40))); labels.append((tip[0] + u[0] * 0.28, tip[1] + u[1] * 0.28, k))
    annotate(f'{IMG}/A5_q.png', arrows=arrows, labels=labels, size=26)
    keys = list(shapes); perm = rng.permutation(4); keys = [keys[i] for i in perm]
    files = []
    for i, k in enumerate(keys):
        f = f'A5_o{i}.png'; vox_fig(shapes[k], f'{IMG}/{f}', res=520); finish(f'{IMG}/{f}'); files.append(f)
    save_q('A5', sec='MCQ', mod='M6',
           q='The object is first turned 90° about the <b>z</b>-axis, then 90° about the <b>x</b>-axis. Both turns are anticlockwise when you look from the arrow tip of that axis back towards the origin, and the axes stay fixed in space. Which option shows the result (seen from the same viewpoint)?',
           figs=['A5_q.png'], opts_img=files, ans=keys.index('correct'),
           exp='Do the turns one at a time, in order. The z-turn swings the object flat on the table: +x goes to +y. The x-turn then tips it: +y goes to +z, so whatever pointed along y after the first turn now points up. Reversing the order, or turning the other way about either axis, gives the three distractors. Practise this with a labelled eraser.')

# ---------------- A6: top view (MCQ) ----------------
def A6():
    rng = np.random.default_rng(31)
    H = np.array([[3, 2, 2, 1], [3, 1, 0, 1], [2, 2, 1, 0]])
    cells = frozenset((x, y, z) for x in range(3) for y in range(4) for z in range(H[x, y]))
    top = (0.0001, -0.0001, 1)
    vox_fig(cells, f'{IMG}/A6_q.png', mode='solid'); finish(f'{IMG}/A6_q.png')
    vox_fig(cells, f'{_TMP}/A6_true.png', direction=top, mode='solid', res=420, target=(1.5, 2, 1.5))
    variants = [('true', cells, f'{_TMP}/A6_true.png')]
    n = 0
    while len(variants) < 4 and n < 300:
        n += 1
        H2 = H.copy(); x, y = rng.integers(3), rng.integers(4)
        H2[x, y] = max(0, H2[x, y] + rng.choice([-1, 1, 2]))
        if H2[x, y] == 0 and H[x, y] == 0: continue
        c2 = frozenset((a, b, z) for a in range(3) for b in range(4) for z in range(H2[a, b]))
        f = f'{_TMP}/A6_c{n}.png'
        vox_fig(c2, f, direction=top, mode='solid', res=420, target=(1.5, 2, 1.5))
        if any(same_img(f, v[2]) for v in variants): continue
        variants.append(('d', c2, f))
    perm = rng.permutation(4); variants = [variants[i] for i in perm]
    files = []
    for i, (k, c, _) in enumerate(variants):
        f = f'A6_o{i}.png'; vox_fig(c, f'{IMG}/{f}', direction=top, mode='solid', res=420, target=(1.5, 2, 1.5)); finish(f'{IMG}/{f}'); files.append(f)
    for i in range(4):
        for j in range(i + 1, 4): assert not same_img(f'{IMG}/{files[i]}', f'{IMG}/{files[j]}')
    save_q('A6', sec='MCQ', mod='M5', q='Which option is the top view (plan) of the object? Lines in a top view show every edge where the height changes.',
           figs=['A6_q.png'], opts_img=files, ans=[v[0] for v in variants].index('true'),
           exp='In a plan, every step in height draws a line, and areas at the same height merge into one region without internal lines. Trace each step you see in the figure onto the grid: only one option has exactly those boundary lines. The others each change one column, which adds or removes a line.')

# ---------------- A8: visible surfaces along an arrow (NAT) ----------------
def A8():
    cells = frozenset([(x, y, 0) for x in range(4) for y in range(3)] + [(0, 0, 1), (1, 0, 1), (0, 1, 1), (0, 2, 1), (0, 2, 2), (3, 2, 1), (3, 1, 1), (2, 2, 1), (0, 0, 2)])
    groups = planar_surfaces(cells)
    view = iso_dir(215, 25)   # looking from back-left, above
    cnt = id_render(cells, groups, view, res=700)
    tot = sum(cnt)
    vis = [c for c in cnt if c > 0]
    assert all(c == 0 or c > 0.006 * tot for c in cnt), cnt
    cam = vox_fig(cells, f'{IMG}/A8_q.png', mode='solid', margin=1.5)
    ctr = np.array([2, 1.5, 1.0])
    d = np.array(view); start = ctr + d * 4.6; end = ctr + d * 2.6
    a = project(cam, tuple(start)); b = project(cam, tuple(end))
    annotate(f'{IMG}/A8_q.png', arrows=[(*a, *b)], labels=[(a[0] - 8, a[1] - 26, 'Eye', (200, 30, 30))])
    save_q('A8', sec='NAT', mod='M1', q=f'The solid shown has {len(groups)} flat surfaces in all, including the ones hidden from this view; its bottom is one flat face. A person looks at it from far away in the direction of the arrow (from behind, on the left and above). How many of its surfaces can that person see, fully or partly?',
           figs=['A8_q.png'], ans={'v': len(vis), 'tol': 0},
           exp=f'From that direction you see every surface that faces up, back or left, unless something blocks it. Faces pointing front, right or down are turned away. Count the up-, back- and left-facing surfaces and check each one isn\'t completely hidden behind a taller part. That gives {len(vis)}. (Of the {len(groups)} surfaces, {len(groups) - len(vis)} cannot be seen.)')


def A6():
    rng = np.random.default_rng(31)
    nx, ny = 3, 4
    V1, V2 = DIR, iso_dir(215, 32)
    base = frozenset((x, y, -1) for x in range(nx) for y in range(ny))
    for attempt in range(300):
        H = rng.integers(0, 4, size=(nx, ny))
        if (H == 0).sum() not in (1, 2) or H.sum() < 16 or (H == 3).sum() < 2: continue
        cells = frozenset((x, y, z) for x in range(nx) for y in range(ny) for z in range(H[x, y]))
        groups = []
        for x in range(nx):
            for y in range(ny):
                groups.append([((x, y, H[x, y] - 1), (0, 0, 1))] if H[x, y] > 0 else [((x, y, -1), (0, 0, 1))])
        c1 = id_render(cells | base, groups, V1, target=(1.5, 2, 1))
        c2 = id_render(cells | base, groups, V2, target=(1.5, 2, 1))
        if all(max(a, b) >= 500 for a, b in zip(c1, c2)): break
    print('A6 heights', H.tolist())
    for i, V in enumerate((V1, V2)):
        f = f'{IMG}/A6_q{i+1}.png'
        cam = vox_fig(cells, f, direction=V, mode='solid', target=(1.5, 2, 1.5), margin=1.5)
        front_marker(cam, f, 1.5, 0); finish(f)
    top = (0.0001, -0.0001, 1)
    vox_fig(cells, f'{_TMP}/A6_true.png', direction=top, mode='solid', res=420, target=(1.5, 2, 1.5))
    variants = [('true', cells, f'{_TMP}/A6_true.png')]
    n = 0
    while len(variants) < 4 and n < 300:
        n += 1
        H2 = H.copy(); x, y = rng.integers(nx), rng.integers(ny)
        H2[x, y] = max(0, H2[x, y] + rng.choice([-1, 1]))
        if (H2 == H).all(): continue
        c2s = frozenset((a, b, z) for a in range(nx) for b in range(ny) for z in range(H2[a, b]))
        f = f'{_TMP}/A6_c{n}.png'
        vox_fig(c2s, f, direction=top, mode='solid', res=420, target=(1.5, 2, 1.5))
        if any(same_img(f, v[2]) for v in variants): continue
        variants.append(('d', c2s, f))
    perm = rng.permutation(4); variants = [variants[i] for i in perm]
    files = []
    for i, (k, c, _) in enumerate(variants):
        f = f'A6_o{i}.png'
        vox_fig(c, f'{IMG}/{f}', direction=top, mode='solid', res=420, target=(1.5, 2, 1.5), margin=1.3)
        plan_fix(f'{IMG}/{f}'); files.append(f)
    save_q('A6', sec='MCQ', mod='M5', q='Figures 1 and 2 show the same solid from the front-right and from the back-left. Which option is its top view (plan)? In a plan, a line marks every edge where the height changes; empty squares are holes right through to the table.',
           figs=['A6_q1.png', 'A6_q2.png'], figcaps=['Figure 1', 'Figure 2'], opts_img=files, ans=[v[0] for v in variants].index('true'),
           exp='Read the height of every square from the two views. Steps in height draw lines in the plan, and squares at the same height that touch merge into one region with no line between them. Only one option has exactly those boundaries. Each distractor changes one column by one cube, which adds or removes a line or a hole.')

def A8():
    _r = np.random.default_rng(77)
    extra = set()
    while len(extra) < int(_r.integers(6, 10)):
        x, y = int(_r.integers(4)), int(_r.integers(3)); z = 1
        while (x, y, z) in extra: z += 1
        if z <= 2: extra.add((x, y, z))
    cells = frozenset([(x, y, 0) for x in range(4) for y in range(3)] + sorted(extra))
    groups = planar_surfaces(cells)
    F1, F2 = DIR, iso_dir(215, 30)
    g1 = id_render(cells, groups, F1, res=600); g2 = id_render(cells, groups, F2, res=600)
    hidden_both = [i for i, (p, q) in enumerate(zip(g1, g2)) if p == 0 and q == 0]
    # the only surface never seen should be the bottom
    bottom = [i for i, g in enumerate(groups) if all(d == (0, 0, -1) for _, d in g)]
    assert hidden_both == bottom, (hidden_both, bottom)
    found = None
    for az in range(296, 344, 4):
        for el in (24, 28, 32, 36):
            view = iso_dir(az, el)
            cnt = id_render(cells, groups, view, res=600); tot = sum(cnt)
            if all(c == 0 or c > 0.012 * tot for c in cnt): found = (view, cnt, az, el); break
        if found: break
    assert found
    view, cnt, az, el = found
    vis = sum(1 for c in cnt if c > 0)
    cam = vox_fig(cells, f'{IMG}/A8_q1.png', mode='solid', margin=1.9)
    ctr = np.array([1.5, 1.5, 1.0])
    d = np.array(view); start = ctr + d * 4.0; end = ctr + d * 2.3
    a1 = project(cam, tuple(start)); b1 = project(cam, tuple(end))
    annotate(f'{IMG}/A8_q1.png', arrows=[(*a1, *b1)], labels=[(a1[0] - 36, a1[1] - 8, 'Eye', (200, 30, 30))])
    vox_fig(cells, f'{IMG}/A8_q2.png', direction=F2, mode='solid', margin=1.3); finish(f'{IMG}/A8_q2.png')
    save_q('A8', sec='NAT', mod='M1', q=f'Figures 1 and 2 show the same solid from the front-right and from the back-left. It has {len(groups)} flat surfaces in all; its bottom is one flat face. A person far away looks at it in the direction of the red arrow: from the <b>front-left, and above</b>. How many of its surfaces can that person see, fully or partly?',
           figs=['A8_q1.png', 'A8_q2.png'], figcaps=['Figure 1', 'Figure 2'], ans={'v': vis, 'tol': 0},
           exp=f'From the front-left and above you can only see surfaces that face up, to the front or to the left. Figure 1 shows the upward- and front-facing ones; Figure 2 shows the left-facing ones. Back, right and bottom faces are turned away. Count the up, front and left surfaces, and drop any that a taller part completely hides. That gives {vis}.')

if __name__ == '__main__':
    import sys
    for name in sys.argv[1:]:
        globals()[name]()
