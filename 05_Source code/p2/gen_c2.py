import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os as _os
_TMP = _os.environ.get('POOL_TMP', __import__('tempfile').gettempdir()); _os.makedirs(_TMP, exist_ok=True)
"""Batch C2: animation, product renders, observation, front-view matching."""
from common import *
from rlib import _LDIR
import trimesh, math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from gen_a import vox_fig

IMG = (CEED_ROOT + '/p2/img')
INK = '#26262b'; ACC = '#c62828'

# ---------------- C8: crank-slider animation (MCQ) ----------------
def C8():
    r, L = 1.0, 2.6
    def xs(th): return r * np.cos(th) + np.sqrt(L ** 2 - (r * np.sin(th)) ** 2)
    frames = []
    for k in range(36):
        th = 2 * np.pi * k / 36
        fig, ax = plt.subplots(figsize=(6.4, 2.6), dpi=100); ax.set_aspect('equal'); ax.axis('off')
        ax.add_patch(Circle((0, 0), 1.25, fc='#e6e8ef', ec=INK, lw=2))
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
            ax.plot([0, 1.1 * np.cos(a + th)], [0, 1.1 * np.sin(a + th)], color='#9a9fb0', lw=1.5)
        pin = np.array([r * np.cos(th), r * np.sin(th)]); sx = xs(th)
        ax.add_patch(Rectangle((1.4, -0.42), 3.9, 0.06, color='#888')); ax.add_patch(Rectangle((1.4, 0.36), 3.9, 0.06, color='#888'))
        ax.add_patch(Rectangle((sx - 0.35, -0.34), 0.7, 0.68, fc='#c9cde0', ec=INK, lw=2))
        ax.plot([pin[0], sx], [pin[1], 0], color=INK, lw=4, solid_capstyle='round')
        ax.add_patch(Circle(pin, 0.09, color=ACC)); ax.add_patch(Circle((sx, 0), 0.07, color=INK)); ax.add_patch(Circle((0, 0), 0.1, color=INK))
        ax.set_xlim(-1.5, 5.4); ax.set_ylim(-1.4, 1.4)
        fig.canvas.draw(); im = Image.frombuffer('RGBA', fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert('RGB'); plt.close(fig)
        frames.append(im)
    frames[0].save(f'{IMG}/C8_anim.webp', save_all=True, append_images=frames[1:], duration=70, loop=0, quality=80)
    frames[9].save(f'{IMG}/C8_still.png')
    t = np.linspace(0, 2, 400); th = 2 * np.pi * t
    true = xs(th)
    lo, hi = true.min(), true.max(); mid = (lo + hi) / 2; amp = (hi - lo) / 2
    tri = mid + amp * (2 * np.abs(2 * ((t + 0.0) % 1) - 1) - 1)
    saw = mid + amp * (2 * ((t + 0.5) % 1) - 1)
    sq = mid + amp * np.clip(1.6 * np.cos(th), -1, 1)
    cands = [('true', true), ('tri', tri), ('saw', saw), ('sq', sq)]
    rng = np.random.default_rng(8); perm = rng.permutation(4); cands = [cands[i] for i in perm]; files = []
    for i, (k, y) in enumerate(cands):
        fig, ax = plt.subplots(figsize=(4.2, 2.0))
        ax.plot(t, y, color=ACC, lw=2.2); ax.set_xticks([0, 1, 2]); ax.set_xticklabels(['0', '1 turn', '2 turns'])
        ax.set_yticks([]); ax.set_ylabel('distance'); ax.set_xlabel('time'); ax.set_ylim(lo - 0.4, hi + 0.4)
        for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
        f = f'C8_o{i}.png'; fig.savefig(f'{IMG}/{f}', dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig); files.append(f)
    save_q('C8', sec='MCQ', mod='M7', q='The wheel turns at a steady speed and the rod pushes and pulls the block along its guide (watch the animation). Which graph shows how the block\'s distance from the wheel centre changes over time?',
           figs=['C8_anim.webp'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='The block never moves at a constant speed. It slows to a stop at each end of its travel, as the pin passes the far-left and far-right of the wheel, and moves fastest in between. That makes a smooth, rounded wave. Straight-line graphs (triangle or sawtooth) would need constant speed and sudden reversals. A flat-topped graph would mean the block waits at the ends, which a crank can\'t do.')

# ---------------- product renders (Cycles) ----------------
def product_scene(res=(760, 620), samples=28):
    sc = reset(res=res, samples=samples)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.42
    g = trimesh.creation.box(extents=(40, 40, 0.02)); g.apply_translation((0, 0, -0.01))
    gob = add_mesh(g, 'ground', mat('g', (1, 1, 1), rough=1.0)); gob.is_shadow_catcher = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    return sc

def finish_on_white(path):
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    out = Image.alpha_composite(bg, im).convert('RGB'); out.save(path); finish(path)

def C9():
    prof = [(0, 0), (0.12, 0), (0.18, 0.08), (0.55, 0.35), (0.78, 0.62), (0.8, 0.78), (0.62, 0.95), (0.3, 1.05), (0.26, 1.12), (0.3, 1.2), (0.3, 1.28), (0.12, 1.32), (0.12, 1.75), (0.16, 1.8), (0.0, 1.82)]
    m = trimesh.creation.revolve(np.array(prof), sections=128)
    zc = m.triangles_center[:, 2]
    bands = [(0.0, 0.34, 0), (0.34, 0.6, 1), (0.6, 0.66, 2), (0.66, 0.9, 1), (0.9, 1.04, 3), (1.04, 1.3, 0), (1.3, 2.0, 3)]
    fm = np.zeros(len(zc), int)
    for a, b, k in bands: fm[(zc >= a) & (zc < b)] = k
    product_scene()
    mats = [mat('red', (0.55, 0.03, 0.03), rough=0.14), mat('yel', (0.8, 0.5, 0.02), rough=0.16), mat('grn', (0.03, 0.25, 0.09), rough=0.16), mat('wood', (0.62, 0.42, 0.22), rough=0.5)]
    ob = add_mesh(m, 'top', mats=mats, face_mats=fm, smooth=True)
    for p in ob.data.polygons: p.use_smooth = True
    lights(sun_dir=(-0.6, -0.8, 1.2), sun_strength=1.7, soft=6)
    cam = camera(target=(0, 0, 0.85), direction=iso_dir(20, 18), ortho=False, dist=8, lens=105)
    render('x', f'{IMG}/C9.png'); finish_on_white(f'{IMG}/C9.png')
    opts = ['Turned on a lathe, then coloured with lac while still spinning', 'Injection moulded in coloured plastic', 'Sand cast in metal and painted', 'Laser-cut flat pieces glued together']
    save_q('C9', sec='MCQ', mod='M8', q='This spinning top is a traditional wooden toy. Which way of making it fits what you see?',
           figs=['C9.png'], opts_txt=opts, ans=0,
           exp='Everything about it is round about one axis: the curved profile, the crisp grooves and the coloured bands that run exactly round the body. That is the signature of wood turning on a lathe. In crafts like Channapatna (Karnataka), the colour is applied by pressing a stick of lac against the spinning wood, so the bands come out perfectly circular. Moulding or casting would leave a parting line, and flat laser-cut parts could not make this smooth profile.')

def C10():
    outer = sbox(0, 0, 2.4, 1.2)
    cut1 = sbox(0.15, 0.15, 1.05, 1.05); cut2 = sbox(1.35, 0.15, 2.25, 0.7)
    slot = sbox(1.35, 0.85, 2.25, 1.05)
    lip = sbox(0.5, 1.05, 0.7, 1.2); lip2 = sbox(1.7, 1.05, 1.9, 1.2)
    p = outer.difference(cut1).difference(cut2).difference(slot).difference(lip).difference(lip2)
    p = p.union(sbox(0.15, 0.55, 1.05, 0.65)).union(sbox(1.55, 0.15, 1.65, 0.7))
    p = p.buffer(0.02).buffer(-0.02)
    m = trimesh.creation.extrude_polygon(p, 4.5)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    product_scene(res=(820, 600))
    alu = bpy.data.materials.new('alu'); alu.use_nodes = True
    b = alu.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.78, 0.8, 0.83, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.32
    try: b.inputs['Anisotropic'].default_value = 0.6
    except Exception: pass
    ob = add_mesh(m, 'profile', alu)
    lights(sun_dir=(-0.4, -1.0, 1.3), sun_strength=1.6, soft=8)
    a2 = bpy.data.lights.new('A', 'AREA'); a2.energy = 260; a2.size = 6
    ao = bpy.data.objects.new('A', a2); bpy.context.collection.objects.link(ao); ao.location = (4, -6, 6)
    ao.rotation_euler = (Vector((1.2, -2.25, 0)) - ao.location).to_track_quat('-Z', 'Y').to_euler()
    cam = camera(target=(1.2, -2.25, 0.6), direction=iso_dir(-28, 28), ortho=False, dist=12, lens=62)
    render('x', f'{IMG}/C10.png'); finish_on_white(f'{IMG}/C10.png')
    opts = ['Extrusion: hot metal pushed through a shaped die', 'Die casting: molten metal injected into a mould', 'Deep drawing: sheet pressed into a cup shape', 'Forging: metal hammered between dies']
    save_q('C10', sec='MCQ', mod='M8', q='This aluminium section for a window frame has exactly the same cross-section along its whole length, and is supplied in long bars that are cut to size. Which process makes it?',
           figs=['C10.png'], opts_txt=opts, ans=0,
           exp='A constant cross-section with thin walls, internal chambers and lips, produced in long lengths, is the signature of extrusion. Aluminium is squeezed through a die cut to the profile, like toothpaste from a tube. Casting and forging make individual, shaped parts, and deep drawing makes cups and cans from sheet.')

# ---------------- C12: which pieces are NOT in the sculpture (MSQ) ----------------
def C12():
    from shapely.geometry import Polygon as SP
    def prism(n, r, h):
        pts = [(r * np.cos(2 * np.pi * k / n + np.pi / 2), r * np.sin(2 * np.pi * k / n + np.pi / 2)) for k in range(n)]
        return trimesh.creation.extrude_polygon(SP(pts), h)
    def tube(ro, ri, h):
        return trimesh.creation.extrude_polygon(Point(0, 0).buffer(ro, 48).difference(Point(0, 0).buffer(ri, 48)), h)
    def wedge():
        return trimesh.creation.extrude_polygon(SP([(0, 0), (1.4, 0), (0, 0.8)]), 0.7)
    def slotted():
        return trimesh.creation.extrude_polygon(sbox(0, 0, 1.2, 0.8).difference(sbox(0.45, 0.35, 0.75, 0.81)), 0.5)
    def cone(): return trimesh.creation.cone(radius=0.45, height=1.0, sections=64)
    def sphere(): return trimesh.creation.icosphere(subdivisions=4, radius=0.35)
    T = trimesh.transformations
    parts = []
    base = trimesh.creation.box(extents=(3.0, 2.0, 0.25)); base.apply_translation((0, 0, 0.125)); parts.append(('base', base))
    h6 = prism(6, 0.5, 0.9); h6.apply_translation((-0.9, 0.3, 0.25)); parts.append(('hex', h6))
    tb = tube(0.42, 0.22, 0.8); tb.apply_transform(T.rotation_matrix(np.pi / 2, [0, 1, 0])); tb.apply_translation((0.35, -0.45, 0.67)); parts.append(('tube', tb))
    wd = wedge(); wd.apply_translation((0.3, 0.2, 0.25)); parts.append(('wedge', wd))
    sl = slotted(); sl.apply_translation((-1.5, -0.95, 0.25)); parts.append(('slot', sl))
    cn = cone(); cn.apply_translation((-0.9, 0.3, 1.15)); parts.append(('cone', cn))
    sp = sphere(); sp.apply_translation((-0.05, 0.62, 0.6)); parts.append(('sphere', sp))
    reset_tech((820, 640)); obs = []
    for k, m in parts: obs.append(tech_mesh(m, k, buckets=24))
    cam = camera(target=(0, 0, 0.6), direction=iso_dir(30, 30)); fit_ortho(cam, obs, 1.12)
    freestyle(thickness=1.6, crease=150); render('x', f'{IMG}/C12_q.png'); finish(f'{IMG}/C12_q.png')
    # option pieces, each shown from a different angle than in the sculpture
    pieces = [('wedge', wedge(), True), ('penta', prism(5, 0.5, 0.9), False), ('slot', slotted(), True), ('cyl', trimesh.creation.cylinder(radius=0.42, height=0.8, sections=64), False)]
    rng = np.random.default_rng(10); perm = rng.permutation(4); pieces = [pieces[i] for i in perm]; files = []
    for i, (k, m, present) in enumerate(pieces):
        m = m.copy(); m.apply_transform(T.rotation_matrix(rng.uniform(0.6, 2.4), [0, 0, 1]))
        if k in ('wedge', 'slot'): m.apply_transform(T.rotation_matrix(np.pi / 2, [1, 0, 0]))
        reset_tech((440, 440)); ob = tech_mesh(m, k, buckets=24)
        cam = camera(target=tuple(m.bounds.mean(axis=0)), direction=iso_dir(30, 30)); fit_ortho(cam, [ob], 1.25)
        freestyle(thickness=1.8, crease=150); f = f'C12_o{i}.png'; render('x', f'{IMG}/{f}'); finish(f'{IMG}/{f}'); files.append(f)
    ans = [i for i, (_, _, pr) in enumerate(pieces) if not pr]
    save_q('C12', sec='MSQ', mod='M10', q='The sculpture is built from separate pieces on a base. Each option shows a single piece, possibly turned to a different position. Which of these pieces are <b>NOT</b> used in the sculpture?',
           figs=['C12_q.png'], opts_img=files, ans=ans,
           exp='Match pieces by features that do not change when a piece is turned: number of sides, holes, slots and proportions. The sculpture\'s prism under the cone has six sides, so a five-sided prism is not in it. The horizontal cylinder is hollow (you can see the hole), so a solid cylinder is not in it. The triangular wedge and the slotted block are both there, just turned.')

# ---------------- C13: which objects have this front view (MSQ) ----------------
def C13():
    rng = np.random.default_rng(23)
    nx, ny = 4, 3
    H = np.array([[2, 1, 3], [1, 2, 1], [3, 1, 0], [1, 1, 2]])   # H[x, y], y=0 is the front row
    def cells_of(Hm): return frozenset((x, y, z) for x in range(nx) for y in range(ny) for z in range(Hm[x, y]))
    FRONT = (0.0001, -1, 0.0001)
    def front_png(Hm, path):
        vox_fig(cells_of(Hm), path, direction=FRONT, mode='solid', res=420, target=(2, 1.5, 1.5), margin=1.25)
    front_png(H, f'{_TMP}/C13_target.png')
    match, nomatch = [], []
    for _ in range(400):
        H2 = H.copy()
        for _k in range(int(rng.integers(1, 3))):
            x, y = rng.integers(nx), rng.integers(ny); H2[x, y] = int(np.clip(H2[x, y] + rng.choice([-1, 1, 2]), 0, 3))
        if (H2 == H).all() or any((H2 == m).all() for m in match + nomatch): continue
        if (H2.sum(axis=1) == 0).any(): continue
        front_png(H2, f'{_TMP}/C13_c.png')
        if same_img(f'{_TMP}/C13_c.png', f'{_TMP}/C13_target.png', tol=0.0005):
            if len(match) < 2: match.append(H2)
        else:
            if len(nomatch) < 2 and abs(int(H2.sum()) - int(H.sum())) <= 2: nomatch.append(H2)
        if len(match) == 2 and len(nomatch) == 2: break
    assert len(match) == 2 and len(nomatch) == 2, (len(match), len(nomatch))
    front_png(H, f'{IMG}/C13_front.png'); finish(f'{IMG}/C13_front.png')
    opts = [(m, True) for m in match] + [(m, False) for m in nomatch]
    perm = rng.permutation(4); opts = [opts[i] for i in perm]; files = []
    for i, (Hm, ok) in enumerate(opts):
        f = f'C13_o{i}.png'; vox_fig(cells_of(Hm), f'{IMG}/{f}', mode='solid', res=480, target=(2, 1.5, 1.5)); finish(f'{IMG}/{f}'); files.append(f)
    ans = [i for i, (_, ok) in enumerate(opts) if ok]
    save_q('C13', sec='MSQ', mod='M5', q='The figure is the front view of a solid made of cubes (visible edges only). Which of the solids shown in the options have exactly this front view? Each option is seen from the front-right, so its front is the face on the lower left.',
           figs=['C13_front.png'], opts_img=files, ans=ans,
           exp='A front view shows the tallest column in each left-to-right position, plus a line wherever two visible faces at different depths meet. Cubes hidden behind taller ones in front make no difference. Check each option column by column: the matching solids differ only in parts the front view cannot see. The others change a visible height or a visible step.')

if __name__ == '__main__':
    import sys
    for name in sys.argv[1:]:
        globals()[name]()
