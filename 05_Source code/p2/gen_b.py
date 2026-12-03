import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os as _os
_TMP = _os.environ.get('POOL_TMP', __import__('tempfile').gettempdir()); _os.makedirs(_TMP, exist_ok=True)
"""Batch B: nets, dice, folding, cutting, triangles, sections, tiles — keys computed by simulation."""
from common import *
from rlib import _LDIR
from netsim import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, FancyArrowPatch
from shapely.geometry import Polygon, Point, LineString
from shapely.affinity import affine_transform
from shapely.ops import unary_union
from PIL import ImageDraw

IMG = (CEED_ROOT + '/p2/img')
INK = '#26262b'; PAPER = '#eeedf2'; ACC = '#c62828'

# ---------------- symbol textures ----------------
def draw_symbol(sid, rot=0, size=512, kind='sym'):
    im = Image.new('RGB', (size, size), (246, 246, 249)); d = ImageDraw.Draw(im)
    s = size; k = (38, 38, 43)
    if kind == 'die':
        n = sid
        pos = {1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.25, .25), (.5, .5), (.75, .75)], 4: [(.27, .27), (.73, .27), (.27, .73), (.73, .73)],
               5: [(.25, .25), (.75, .25), (.5, .5), (.25, .75), (.75, .75)], 6: [(.28, .22), (.28, .5), (.28, .78), (.72, .22), (.72, .5), (.72, .78)]}[n]
        r = s * 0.085
        for (x, y) in pos: d.ellipse((x * s - r, y * s - r, x * s + r, y * s + r), fill=(200, 30, 30) if n == 1 else k)
    elif sid == 0:   # arrow up
        d.polygon([(s * .5, s * .14), (s * .78, s * .46), (s * .6, s * .46), (s * .6, s * .84), (s * .4, s * .84), (s * .4, s * .46), (s * .22, s * .46)], fill=k)
    elif sid == 1:   # L
        d.polygon([(s * .25, s * .15), (s * .43, s * .15), (s * .43, s * .67), (s * .78, s * .67), (s * .78, s * .85), (s * .25, s * .85)], fill=k)
    elif sid == 2:   # half square (top-left triangle)
        d.polygon([(s * .12, s * .12), (s * .88, s * .12), (s * .12, s * .88)], fill=k)
    elif sid == 3:   # T
        d.polygon([(s * .18, s * .16), (s * .82, s * .16), (s * .82, s * .33), (s * .59, s * .33), (s * .59, s * .86), (s * .41, s * .86), (s * .41, s * .33), (s * .18, s * .33)], fill=k)
    elif sid == 4:   # dot in top-left corner + bar on bottom edge
        d.ellipse((s * .14, s * .14, s * .36, s * .36), fill=k); d.rectangle((s * .14, s * .78, s * .86, s * .88), fill=k)
    elif sid == 5:   # ring (rotation symmetric)
        d.ellipse((s * .22, s * .22, s * .78, s * .78), outline=k, width=int(s * .09))
    d.rectangle((0, 0, s - 1, s - 1), outline=(40, 40, 46), width=6)
    return im.rotate(90 * rot)   # PIL rotates CCW

SYM_FULL = {5}    # fully rotation-symmetric

def cube_render(cube, path, kind='sym', res=520, direction=None):
    """cube: {normal: (sid, up)} -> textured cube render from the standard front-right-above view."""
    reset_tech((res, res))
    L = _LDIR
    objs = []
    for n, (sid, up) in cube.items():
        n_ = np.array(n, float); u = np.array(up, float); r = np.cross(u, n_)
        c = np.array([0.5, 0.5, 0.5]) + n_ * 0.5
        vs = [c - r * .5 - u * .5, c + r * .5 - u * .5, c + r * .5 + u * .5, c - r * .5 + u * .5]
        me = bpy.data.meshes.new('f'); me.from_pydata([tuple(v) for v in vs], [], [[0, 1, 2, 3]]); me.update()
        uv = me.uv_layers.new(name='UV')
        for li, (a, b) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = (a, b)
        texp = f'{_TMP}/tex_{kind}_{sid}.png'; draw_symbol(sid, 0, kind=kind).save(texp)
        m = bpy.data.materials.new('t'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(texp)
        em = nt.nodes.new('ShaderNodeEmission'); shade = 0.55 + 0.45 * (np.dot(n_, L) + 1) / 2
        em.inputs[1].default_value = float(shade)
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
        me.materials.append(m)
        ob = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(ob); objs.append(ob)
    cam = camera(target=(0.5, 0.5, 0.5), direction=direction or iso_dir(35, 30)); fit_ortho(cam, objs, 1.2)
    freestyle(thickness=2.4, crease=140)
    render('c', path); finish(path)

def draw_net(cells, syms, path, kind='sym', cs=150):
    xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
    W = (max(xs) - min(xs) + 1) * cs; H = (max(ys) - min(ys) + 1) * cs
    im = Image.new('RGB', (W + 20, H + 20), 'white')
    for c in cells:
        sid, r = syms[c]
        t = draw_symbol(sid, r, size=cs, kind=kind)
        x = (c[0] - min(xs)) * cs + 10; y = (max(ys) - c[1]) * cs + 10
        im.paste(t, (x, y))
    im.save(path)

# ---------------- B1: net -> which cube (MCQ) ----------------
def B1():
    rng = np.random.default_rng(3)
    net = NETS11[7]
    sids = [0, 1, 2, 3, 4, 5]; rng.shuffle(sids)
    syms = {c: (int(s), int(rng.integers(4))) for c, s in zip(net, sids)}
    cube = cube_from_net(net, syms)
    for attempt in range(200):
        M = ROTS[rng.integers(24)]; cr = rotate_cube(cube, M)
        tv = view(cr)
        if sum(1 for s, _ in tv if s not in SYM_FULL) == 3: break
    opts = [('true', cr)]
    # distractors: rotate one visible symbol; swap two visible faces; put the opposite face in view
    def variant(kind):
        c2 = dict(cr)
        if kind == 'rot':
            n = VIS[rng.integers(3)]; s, u = c2[n]; nn = np.array(n)
            k = int(rng.choice([1, 2, 3])); uu = np.array(u)
            for _ in range(k): uu = np.cross(nn, uu)
            c2[n] = (s, tuple(int(x) for x in uu))
        elif kind == 'swap':
            a, b = rng.choice(3, 2, replace=False); na, nb = VIS[a], VIS[b]
            (sa, ua), (sb, ub) = c2[na], c2[nb]
            # keep each symbol's orientation relative to the cube edge they share
            c2[na] = (sb, ua); c2[nb] = (sa, ub)
        elif kind == 'opp':
            n = VIS[rng.integers(3)]; opp = tuple(-x for x in n)
            c2[n], c2[opp] = (c2[opp][0], c2[n][1]), (c2[n][0], c2[opp][1])
        return c2
    kinds = ['rot', 'swap', 'opp', 'rot']
    tries = 0
    while len(opts) < 4 and tries < 400:
        tries += 1
        c2 = variant(kinds[len(opts) - 1])
        if consistent(cube, view(c2), SYM_FULL): continue
        if any(view(c2) == view(o) for _, o in opts): continue
        opts.append(('d', c2))
    assert len(opts) == 4
    perm = rng.permutation(4); opts = [opts[i] for i in perm]
    draw_net(net, syms, f'{IMG}/B1_net.png')
    files = []
    for i, (k, c) in enumerate(opts):
        f = f'B1_o{i}.png'; cube_render(c, f'{IMG}/{f}'); files.append(f)
    save_q('B1', sec='MCQ', mod='M4', q='The net is folded into a cube with the drawings on the outside. Which option shows a view of that cube?',
           figs=['B1_net.png'], opts_img=files, ans=[k for k, _ in opts].index('true'),
           exp='Check three things for every option. (1) Opposite faces: in any straight run of three squares, the end squares never meet, so they can never be seen together. (2) Neighbours: faces that meet in the net share that same edge on the cube. (3) Orientation: follow where each drawing points relative to the shared edge. Each wrong option breaks one rule: a drawing turned on its face, two faces swapped, or opposite faces shown side by side.')

# ---------------- B2: cube -> which nets (MSQ) ----------------
def B2():
    rng = np.random.default_rng(17)
    base_net = NETS11[0]
    sids = [0, 1, 2, 3, 4, 5]; rng.shuffle(sids)
    base = cube_from_net(base_net, {c: (int(s), int(rng.integers(4))) for c, s in zip(base_net, sids)})
    for _ in range(100):
        shown = rotate_cube(base, ROTS[rng.integers(24)])
        if sum(1 for s, _ in view(shown) if s not in SYM_FULL) == 3: break
    tv = view(shown)
    layouts = [NETS11[i] for i in rng.choice(np.arange(1, 11), 4, replace=False)]
    opts = []
    for li, net in enumerate(layouts):
        F = fold(net)
        Mr = ROTS[rng.integers(24)]; cb = rotate_cube(base, Mr)
        syms = {}
        for c, (n, up3, rt3) in F.items():
            sid, u = cb[n]
            r = None
            uu, vv = np.array(up3), np.array(rt3)
            for k in range(4):
                if tuple(uu) == tuple(u): r = k; break
                uu, vv = -vv, uu
            syms[c] = (sid, r)
        assert consistent(cube_from_net(net, syms), tv, SYM_FULL)
        opts.append([net, syms])
    # make two of the four inconsistent by a single change
    bad = rng.choice(4, 2, replace=False)
    for b in bad:
        net, syms = opts[b]
        for attempt in range(100):
            s2 = dict(syms)
            if rng.random() < 0.5:
                c = net[rng.integers(6)]; sid, r = s2[c]
                if sid in SYM_FULL: continue
                s2[c] = (sid, (r + int(rng.choice([1, 2, 3]))) % 4)
            else:
                a, c = rng.choice(6, 2, replace=False); ca, cc = net[a], net[c]
                s2[ca], s2[cc] = (s2[cc][0], s2[ca][1]), (s2[ca][0], s2[cc][1])
            if not consistent(cube_from_net(net, s2), tv, SYM_FULL): opts[b][1] = s2; break
    cube_render(shown, f'{IMG}/B2_cube.png', res=560)
    files = []; ans = []
    for i, (net, syms) in enumerate(opts):
        f = f'B2_o{i}.png'; draw_net(net, syms, f'{IMG}/{f}', cs=110); files.append(f)
        if consistent(cube_from_net(net, syms), tv, SYM_FULL): ans.append(i)
    save_q('B2', sec='MSQ', mod='M4', q='Which of the nets can be folded (drawings outside) into a cube that can look exactly like the one shown?',
           figs=['B2_cube.png'], opts_img=files, ans=ans,
           exp='Fix one visible face in the net, then fold its neighbours up in your head. The two other visible faces must both touch it, along the right edges, and every drawing must point the same way relative to those shared edges as in the picture. A net fails if one drawing is turned, or if two drawings sit in each other\'s places.')

# ---------------- B3: dice rolling (MCQ) ----------------
def B3():
    def R_roll(e):
        return np.rint(rot_axis(np.cross([0, 0, 1], e), np.pi / 2)).astype(int)
    die = {(0, 0, 1): (1, (0, 1, 0)), (0, 0, -1): (6, (0, 1, 0)), (0, -1, 0): (2, (0, 0, 1)), (0, 1, 0): (5, (0, 0, 1)),
           (1, 0, 0): (3, (0, 0, 1)), (-1, 0, 0): (4, (0, 0, 1))}
    path = [(1, 0, 0), (1, 0, 0), (0, 1, 0), (0, 1, 0), (-1, 0, 0), (0, 1, 0), (1, 0, 0)]
    cur = dict(die); tops = [1]
    for e in path:
        cur = rotate_cube(cur, R_roll(np.array(e))); tops.append(cur[(0, 0, 1)][0])
    ans_top = tops[-1]
    cube_render(die, f'{IMG}/B3_die.png', kind='die', res=480)
    # path diagram
    fig, ax = plt.subplots(figsize=(5, 5)); ax.set_aspect('equal'); ax.axis('off')
    for i in range(5):
        for j in range(5):
            ax.add_patch(plt.Rectangle((i, j), 1, 1, fill=False, ec='#9a9aa3', lw=1))
    pos = np.array([0, 0]); pts = [pos.copy()]
    for e in path: pos = pos + np.array(e[:2]); pts.append(pos.copy())
    ax.add_patch(plt.Rectangle(tuple(pts[0]), 1, 1, color='#d9dbe6'))
    ax.text(pts[0][0] + .5, pts[0][1] + .18, 'START', ha='center', va='center', fontsize=9, weight='bold', color=INK)
    ax.add_patch(plt.Rectangle(tuple(pts[-1]), 1, 1, color='#f3d6d6'))
    ax.text(pts[-1][0] + .5, pts[-1][1] + .82, 'END', ha='center', va='center', fontsize=9, weight='bold', color=ACC)
    P = np.array(pts) + 0.5
    ax.plot(P[:, 0], P[:, 1], color=INK, lw=2.6, solid_joinstyle='round', zorder=3)
    for a_, b_ in zip(P[:-1], P[1:]):
        m = (a_ + b_) / 2; d = (b_ - a_) * 0.18
        ax.add_patch(FancyArrowPatch(tuple(m - d), tuple(m + d), arrowstyle='-|>', mutation_scale=22, lw=0, color=INK, zorder=4))
    ax.plot(*P[0], 'o', color=INK, ms=7, zorder=5)
    ax.annotate('', xy=(2.5, -0.35), xytext=(2.5, -0.95), arrowprops=dict(arrowstyle='-|>', color='#555', lw=1.5))
    ax.text(3.0, -0.75, 'FRONT (you)', fontsize=10, color='#555', va='center')
    ax.set_xlim(-0.2, 5.2); ax.set_ylim(-1.1, 5.2)
    fig.savefig(f'{IMG}/B3_path.png', dpi=140, bbox_inches='tight', facecolor='white'); plt.close(fig)
    cands = [ans_top, 7 - ans_top, tops[-2], tops[-3]]
    seen = []; opts = []
    for c in cands + [1, 2, 3, 4, 5, 6]:
        if c not in seen: seen.append(c); opts.append(str(c))
        if len(opts) == 4: break
    rng = np.random.default_rng(4); perm = rng.permutation(4); opts = [opts[i] for i in perm]
    save_q('B3', sec='MCQ', mod='M4', q='The die (opposite faces add up to 7) stands on the START square exactly as shown: 1 on top, 2 facing you, 3 on the right. It is tipped over an edge, one square at a time, along the arrows (seen from above) until it reaches END. Which number is on top at the end?',
           figs=['B3_die.png', 'B3_path.png'], figcaps=['The die at START', 'The path, seen from above'], opts_txt=opts, ans=opts.index(str(ans_top)),
           exp=f'Track only the top, front and right faces. Rolling right: the left face comes up. Rolling away from you: the front face comes up. Rolling left: the right face comes up. The top faces in order are {" → ".join(str(t) for t in tops)}, so it ends with {ans_top} on top.')

# ---------------- folding geometry ----------------
def reflect_geom(g, p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy
    a = (dx * dx - dy * dy) / L; b = 2 * dx * dy / L
    # reflection across line through origin with direction (dx,dy): [[a,b],[b,-a]], shift to p0
    xo = x0 - (a * x0 + b * y0); yo = y0 - (b * x0 - a * y0)
    return affine_transform(g, [a, b, b, -a, xo, yo])

def unfold(geoms, folds):
    out = list(geoms)
    for (p0, p1) in reversed(folds):
        out = out + [reflect_geom(g, p0, p1) for g in out]
    return unary_union(out)

def ncomp(g):
    return 1 if g.geom_type == 'Polygon' else len(g.geoms)

def paper_axes(ax, poly, holes=None, lw=1.8, fc=PAPER):
    xs, ys = poly.exterior.xy
    ax.add_patch(MPoly(np.c_[xs, ys], closed=True, fc=fc, ec=INK, lw=lw))
    if holes is not None and not holes.is_empty:
        gs = [holes] if holes.geom_type == 'Polygon' else list(holes.geoms)
        for h in gs:
            hx, hy = h.exterior.xy; ax.add_patch(MPoly(np.c_[hx, hy], closed=True, fc='white', ec=INK, lw=1.2))

def dotted(ax, p0, p1):
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], ls=(0, (2, 3)), color=ACC, lw=1.8)

# ---------------- B4: fold three times and punch (NAT) ----------------
def B4():
    sq = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)])
    folds = [((2, -1), (2, 5)), ((-1, 2), (5, 2)), ((2, 0), (4, 2))]
    regions = [sq, Polygon([(2, 0), (4, 0), (4, 4), (2, 4)]), Polygon([(2, 0), (4, 0), (4, 2), (2, 2)]), Polygon([(2, 0), (4, 0), (4, 2)])]
    holes = [Point(3.45, 0.5).buffer(0.17, 64), Point(3.05, 0.92).buffer(0.17, 64), Point(3.75, 1.2).buffer(0.13, 64)]
    for h in holes: assert regions[3].contains(h.centroid)
    res = unfold(holes, folds)
    n = ncomp(res)
    fig, axs = plt.subplots(1, 5, figsize=(15, 3.4))
    titles = ['1. Fold left half over the right', '2. Fold top half down', '3. Fold along the diagonal', '4. Punch three holes', 'Unfolded: how many holes?']
    for k, ax in enumerate(axs):
        ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.3, 4.3); ax.set_ylim(-0.3, 4.3)
        ax.set_title(titles[k], fontsize=10, color=INK)
        if k < 3:
            paper_axes(ax, regions[k]); p0, p1 = folds[k]
            ln = LineString([p0, p1]).intersection(regions[k]); (a, b) = list(ln.coords)[:2]; dotted(ax, a, b)
        elif k == 3:
            paper_axes(ax, regions[3], unary_union(holes))
        else:
            paper_axes(ax, sq); ax.text(2, 2, '?', ha='center', va='center', fontsize=40, color='#9a9aa3')
    fig.savefig(f'{IMG}/B4.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    fig, ax = plt.subplots(figsize=(4, 4)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.2, 4.2); ax.set_ylim(-0.2, 4.2)
    paper_axes(ax, sq, res); fig.savefig(f'{IMG}/B4_sol.png', dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig)
    save_q('B4', sec='NAT', mod='M3', q='A square sheet is folded three times as shown (the red dotted line marks each fold). Three holes are then punched through all the layers. How many separate holes are there when the sheet is opened out flat?',
           figs=['B4.png'], ans={'v': n, 'tol': 0}, exp_img='B4_sol.png',
           exp=f'Three folds make 8 layers, so a hole clear of every fold line becomes 8 holes. The hole that touches the diagonal fold overlaps its own mirror copy across that fold, so each pair merges into one hole, giving 4 merged holes instead of 8. Working through all three holes gives {n}. The unfolded sheet is shown.')

# ---------------- B5: fold twice, cut, unfold (MCQ) ----------------
def B5():
    rng = np.random.default_rng(9)
    sq = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)])
    folds = [((2, -1), (2, 5)), ((-1, 2), (5, 2))]
    quad = Polygon([(2, 0), (4, 0), (4, 2), (2, 2)])
    cuts = [Polygon([(2, 0.55), (2.75, 0.95), (2, 1.35)]),                     # triangle on fold 1
            Point(3.35, 2).buffer(0.3, 64).intersection(quad),                  # semicircle on fold 2
            Polygon([(3.35, 0.35), (3.7, 0.35), (3.7, 0.7), (3.35, 0.7)])]     # square in the field
    true = unfold(cuts, folds)
    def translated():
        out = []
        for c in cuts:
            for dx, dy in [(0, 0), (-2, 0), (0, 2), (-2, 2)]:
                out.append(affine_transform(c, [1, 0, 0, 1, dx, dy]))
        return unary_union(out)
    def one_fold_only():
        return unfold(cuts, folds[:1])
    def diag_reflect():
        return unfold(cuts, [((0, 0), (4, 4)), ((0, 4), (4, 0))])
    cands = [('true', true), ('trans', translated()), ('one', one_fold_only()), ('diag', diag_reflect())]
    for i in range(4):
        for j in range(i + 1, 4): assert not cands[i][1].equals(cands[j][1])
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.4))
    titles = ['1. Fold left half over the right', '2. Fold top half down', '3. Cut out the shaded shapes']
    regions = [sq, Polygon([(2, 0), (4, 0), (4, 4), (2, 4)]), quad]
    for k, ax in enumerate(axs):
        ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.3, 4.3); ax.set_ylim(-0.3, 4.3); ax.set_title(titles[k], fontsize=10, color=INK)
        paper_axes(ax, regions[k])
        if k < 2:
            ln = LineString(folds[k]).intersection(regions[k]); a, b = list(ln.coords)[:2]; dotted(ax, a, b)
        else:
            for c in cuts:
                cx, cy = c.exterior.xy; ax.add_patch(MPoly(np.c_[cx, cy], closed=True, fc='#9fa3b5', ec=INK, lw=1.2))
            ax.text(1.9, 1.0, 'fold\nedge', ha='right', va='center', fontsize=8, color=ACC)
            ax.text(3.0, 2.15, 'fold edge', ha='center', va='bottom', fontsize=8, color=ACC)
    fig.savefig(f'{IMG}/B5_q.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    perm = rng.permutation(4); cands = [cands[i] for i in perm]; files = []
    for i, (k, g) in enumerate(cands):
        fig, ax = plt.subplots(figsize=(3, 3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.1, 4.1); ax.set_ylim(-0.1, 4.1)
        paper_axes(ax, sq, g); f = f'B5_o{i}.png'; fig.savefig(f'{IMG}/{f}', dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig); files.append(f)
    save_q('B5', sec='MCQ', mod='M3', q='A square sheet is folded twice and the shaded shapes are cut out through all the layers. Which option shows the sheet when it is opened out?',
           figs=['B5_q.png'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='Unfold in reverse order, mirroring the cuts across each fold line. The semicircle on the second fold opens into full circles. The triangle on the first fold opens into diamonds. The square, which touches no fold, appears four times, as mirror images. Options that slide the shapes instead of mirroring them, or mirror them across the diagonals, put the shapes in the wrong places.')

# ---------------- B6: transparent sheet fold (MCQ) ----------------
def B6():
    rng = np.random.default_rng(13)
    sq = Polygon([(0, 0), (4, 0), (4, 4), (0, 4)])
    shapes = [(Polygon([(0.4, 2.6), (1.8, 2.6), (1.8, 3.0), (0.4, 3.0)]), '#1f5fbf'),   # blue bar, top-left
              (Polygon([(0.5, 0.6), (1.3, 0.6), (0.5, 1.8)]), '#c62828'),                # red right triangle, bottom-left
              (Point(3.0, 3.0).buffer(0.45, 64), '#1f5fbf'),                              # blue circle, top-right
              (Polygon([(2.6, 0.5), (3.5, 0.5), (3.5, 0.8), (2.9, 0.8), (2.9, 1.5), (2.6, 1.5)]), '#c62828')]  # red L bottom-right
    # fold along the diagonal from bottom-left to top-right: the upper-left triangle folds onto the lower-right one
    p0, p1 = (0, 0), (4, 4)
    upper = Polygon([(0, 0), (4, 4), (0, 4)]); lower = Polygon([(0, 0), (4, 0), (4, 4)])
    def result(mode):
        out = []
        for g, col in shapes:
            a = g.intersection(lower)
            if not a.is_empty and a.area > 1e-6: out.append((a, col))
            b = g.intersection(upper)
            if b.is_empty or b.area < 1e-6 or mode == 'opaque': continue
            if mode == 'true': out.append((reflect_geom(b, p0, p1), col))
            elif mode == 'rot': out.append((affine_transform(b, [-1, 0, 0, -1, 4, 4]), col))
            elif mode == 'unmirrored':
                c = b.centroid; cr = reflect_geom(c, p0, p1)
                out.append((affine_transform(b, [1, 0, 0, 1, cr.x - c.x, cr.y - c.y]), col))
        return out
    cands = [('true', result('true')), ('rot', result('rot')), ('unmirrored', result('unmirrored')), ('opaque', result('opaque'))]
    def draw(items, path, region, fold=False, size=3.2):
        fig, ax = plt.subplots(figsize=(size, size)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.1, 4.1); ax.set_ylim(-0.1, 4.1)
        rx, ry = region.exterior.xy; ax.add_patch(MPoly(np.c_[rx, ry], closed=True, fc='#f6f7fb', ec=INK, lw=1.6))
        for g, col in items:
            gs = [g] if g.geom_type == 'Polygon' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']
            for h in gs:
                hx, hy = h.exterior.xy; ax.add_patch(MPoly(np.c_[hx, hy], closed=True, fc=col, ec='none', alpha=0.85))
        if fold: dotted(ax, (0, 0), (4, 4))
        fig.savefig(path, dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig)
    draw(shapes, f'{IMG}/B6_q.png', sq, fold=True, size=4)
    perm = rng.permutation(4); cands = [cands[i] for i in perm]; files = []
    for i, (k, items) in enumerate(cands):
        f = f'B6_o{i}.png'; draw(items, f'{IMG}/{f}', lower); files.append(f)
    for i in range(4):
        for j in range(i + 1, 4): assert not same_img(f'{IMG}/{files[i]}', f'{IMG}/{files[j]}')
    save_q('B6', sec='MCQ', mod='M3', q='A square sheet of <b>transparent</b> film carries the printed shapes shown. It is folded along the red dotted diagonal so that the upper-left half lies exactly on the lower-right half. Which option shows what you see from above after folding?',
           figs=['B6_q.png'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='Shapes already in the lower-right half stay put. Shapes in the upper-left half are reflected across the fold line, the diagonal: a point at (x, y) lands on (y, x). Because the film is transparent, the folded shapes stay visible, mirrored. Wrong options rotate the flap instead of folding it, move each shape without mirroring it, or lose the folded shapes as if the film were opaque.')

# ---------------- B7: count triangles (MCQ) ----------------
def count_triangles(segs):
    from itertools import combinations
    lines = [LineString(s) for s in segs]
    pts = []
    def key(p): return (round(p[0], 6), round(p[1], 6))
    on = [set() for _ in lines]
    for i, l in enumerate(lines):
        for p in l.coords: on[i].add(key(p))
    for i, j in combinations(range(len(lines)), 2):
        x = lines[i].intersection(lines[j])
        if x.geom_type == 'Point':
            on[i].add(key((x.x, x.y))); on[j].add(key((x.x, x.y)))
    allp = sorted(set().union(*on))
    conn = lambda a, b: any(a in s and b in s for s in on)
    n = 0
    for a, b, c in combinations(allp, 3):
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9: continue
        if conn(a, b) and conn(b, c) and conn(a, c): n += 1
    return n
def B7():
    segs = [((0, 0), (6, 0)), ((6, 0), (6, 4)), ((6, 4), (0, 4)), ((0, 4), (0, 0)),
            ((0, 0), (6, 4)), ((0, 4), (6, 0)), ((3, 0), (3, 4)), ((0, 0), (3, 4)), ((6, 0), (3, 4)), ((0, 2), (6, 2))]
    n = count_triangles(segs)
    fig, ax = plt.subplots(figsize=(5.4, 3.8)); ax.set_aspect('equal'); ax.axis('off')
    for (a, b) in segs: ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=2, solid_capstyle='round')
    fig.savefig(f'{IMG}/B7.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    opts = [n - 4, n, n + 3, n - 7]
    rng = np.random.default_rng(2); perm = rng.permutation(4); opts = [opts[i] for i in perm]
    save_q('B7', sec='MCQ', mod='M2', q='How many triangles of any size are there in the figure?', figs=['B7.png'], opts_txt=[str(o) for o in opts], ans=opts.index(n),
           exp=f'Label every corner and crossing point, then count systematically, by the line each triangle\'s base sits on, or by size. A triangle needs three points joined pairwise by straight lines of the figure, and the three points must not all lie on one line. The total is {n}. Most mistakes come from missing the large triangles that span the midline.')

# ---------------- B8: sections of a truncated cube (MSQ) ----------------
def B8():
    import trimesh
    t = 0.62
    box = trimesh.creation.box(extents=(1, 1, 1)); box.apply_translation((0.5, 0.5, 0.5))
    # slice off the corner at (1,1,1)
    n = np.array([1, 1, 1]) / np.sqrt(3); d0 = np.dot(n, [1, 1, 1]) - t * np.sqrt(3) / np.sqrt(3) * np.sqrt(3) / np.sqrt(3)
    # plane through points at distance t from the corner along the three edges: x+y+z = 3 - t
    solid = trimesh.intersections.slice_mesh_plane(box, plane_normal=-n, plane_origin=np.array([1, 1, 1 - t]), cap=True)
    assert solid.is_watertight
    rng = np.random.default_rng(1)
    counts = {}; example = {}
    for _ in range(60000):
        nn = rng.normal(size=3); nn /= np.linalg.norm(nn); p = rng.random(3)
        sec = solid.section(plane_origin=p, plane_normal=nn)
        if sec is None: continue
        try:
            pl, _ = sec.to_planar()
        except Exception:
            continue
        polys = pl.polygons_full
        if len(polys) != 1: continue
        poly = polys[0].simplify(1e-7)
        k = len(poly.exterior.coords) - 1
        counts[k] = counts.get(k, 0) + 1
        if k not in example: example[k] = (p.round(3).tolist(), nn.round(3).tolist())
    print('section side counts', sorted(counts.items()))
    # figure: render solid in tech style
    reset_tech((640, 640))
    ob = tech_mesh(solid, 'trunc'); cam = camera(target=(0.5, 0.5, 0.5), direction=iso_dir(35, 30)); fit_ortho(cam, [ob], 1.25)
    freestyle(thickness=2.2, crease=150, hidden=True); render('x', f'{IMG}/B8.png'); finish(f'{IMG}/B8.png')
    names = {3: 'Triangle', 5: 'Pentagon', 7: 'Heptagon (7 sides)', 8: 'Octagon (8 sides)'}
    opts = [names[k] for k in (3, 5, 7, 8)]
    ans = [i for i, k in enumerate((3, 5, 7, 8)) if counts.get(k, 0) > 0]
    save_q('B8', sec='MSQ', mod='M5', q='One corner of a solid cube is sliced off with a single flat cut (hidden edges are dashed). The new solid is then cut <b>once more</b> by a flat plane in any direction. Which shapes can the newly cut face have?',
           figs=['B8.png'], opts_txt=opts, ans=ans,
           exp='A flat cut makes one side of the section for every face it passes through. The sliced cube has 7 faces, so a section can have at most 7 sides: an octagon is impossible. Cutting off any untouched corner gives a triangle. A heptagon is possible: tilt the plane that gives a regular hexagon in a cube so that it also clips the sliced-off corner, and it passes through all 7 faces. Pentagons appear easily too. (Verified by testing tens of thousands of random cutting planes.)')
    return counts

# ---------------- B9: seamless tiles (MSQ) ----------------
def B9():
    # tile edges: colour code per edge, listed clockwise from each edge's left end when looking from the tile centre
    # edge order: top, right, bottom, left. each edge = (colour at first third, colour at second third) going clockwise
    order = ['top', 'right', 'bottom', 'left']
    import itertools
    rs = np.random.default_rng(44)
    tile = None
    def rot_tile(k):   # rotate 90° clockwise k times
        e = [tile[o] for o in order]
        e = e[-k:] + e[:-k] if k else e
        return dict(zip(order, e))
    def match(a, b, side):  # a's side meets b's opposite side; clockwise codes must be reverses
        opp = {'right': 'left', 'left': 'right', 'top': 'bottom', 'bottom': 'top'}[side]
        return a[side] == tuple(reversed(b[opp]))
    def ok(arr):  # arr 2x2 of rotation counts: [[tl, tr],[bl, br]]
        T = [[rot_tile(k) for k in row] for row in arr]
        return match(T[0][0], T[0][1], 'right') and match(T[1][0], T[1][1], 'right') and match(T[0][0], T[1][0], 'bottom') and match(T[0][1], T[1][1], 'bottom')
    allarr = [[[a, b], [c, d]] for a, b, c, d in itertools.product(range(4), repeat=4)]
    for _ in range(5000):
        tile = {o: (str(rs.choice(['R', 'B', 'W'])), str(rs.choice(['R', 'B', 'W']))) for o in order}
        if len({tile[o] for o in order}) < 4: continue
        good = [a for a in allarr if ok(a)]
        if 4 <= len(good) <= 12: break
    bad = [a for a in allarr if not ok(a)]
    print('seamless arrangements', len(good))
    rng = np.random.default_rng(6)
    picks = [good[i] for i in rng.choice(len(good), min(2, len(good)), replace=False)]
    # near-misses: one tile rotated
    bads = []
    for g in picks:
        for _ in range(50):
            b = [r[:] for r in g]; i, j = rng.integers(2), rng.integers(2); b[i][j] = (b[i][j] + int(rng.choice([1, 2, 3]))) % 4
            if not ok(b) and b not in bads: bads.append(b); break
    opts = [(p, True) for p in picks] + [(b, False) for b in bads[:2]]
    perm = rng.permutation(len(opts)); opts = [opts[i] for i in perm]
    COL = {'R': '#c62828', 'B': '#1f5fbf', 'W': '#ffffff'}
    def draw_tile(ax, x0, y0, T):
        ax.add_patch(plt.Rectangle((x0, y0), 1, 1, fc='#f3f3f6', ec=INK, lw=1.6))
        # place half-discs at thirds; clockwise order per edge
        spots = {'top': [(x0 + 1 / 3, y0 + 1), (x0 + 2 / 3, y0 + 1)], 'right': [(x0 + 1, y0 + 2 / 3), (x0 + 1, y0 + 1 / 3)],
                 'bottom': [(x0 + 2 / 3, y0), (x0 + 1 / 3, y0)], 'left': [(x0, y0 + 1 / 3), (x0, y0 + 2 / 3)]}
        ang = {'top': 180, 'right': 90, 'bottom': 0, 'left': 270}
        from matplotlib.patches import Wedge
        for side in order:
            for (px, py), c in zip(spots[side], T[side]):
                if c == 'W': ax.add_patch(Wedge((px, py), 0.13, ang[side], ang[side] + 180, fc='white', ec=INK, lw=1.2))
                else: ax.add_patch(Wedge((px, py), 0.13, ang[side], ang[side] + 180, fc=COL[c], ec=INK, lw=1.0))
    fig, ax = plt.subplots(figsize=(2.6, 2.6)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05)
    draw_tile(ax, 0, 0, tile); fig.savefig(f'{IMG}/B9_tile.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    files = []
    for i, (arr, _) in enumerate(opts):
        fig, ax = plt.subplots(figsize=(3, 3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-0.05, 2.05); ax.set_ylim(-0.05, 2.05)
        for r in range(2):
            for c in range(2): draw_tile(ax, c, 1 - r, rot_tile(arr[r][c]))
        f = f'B9_o{i}.png'; fig.savefig(f'{IMG}/{f}', dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig); files.append(f)
    ans = [i for i, (_, g) in enumerate(opts) if g]
    save_q('B9', sec='MSQ', mod='M6', q='Four copies of the tile are laid in a 2 × 2 square. Each copy may be turned, but not flipped over. In which options does every half-disc on a shared edge meet a half-disc of the <b>same colour</b> on the neighbouring tile (white meets white)?',
           figs=['B9_tile.png'], opts_img=files, ans=ans,
           exp='Check the four inner joins one by one: two across the middle, two down the middle. Along a shared edge, the colours on one tile read in the opposite order on its neighbour, so compare them point by point. One wrongly turned tile breaks at least one join, which is how each wrong option fails.')

if __name__ == '__main__':
    import sys
    for name in sys.argv[1:]:
        globals()[name]()
