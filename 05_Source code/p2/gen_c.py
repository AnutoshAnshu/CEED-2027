"""Batch C: mechanisms, shadows, perspective, revolution, products, observation — keys computed."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
from common import *
from rlib import _LDIR
import trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, FancyArrowPatch, Rectangle, Arc
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity

IMG = (CEED_ROOT + '/p2/img')
INK = '#26262b'; ACC = '#c62828'

def gear_outline(n, m=0.25, phase=0.0):
    r = m * n / 2; ra = r + m; rd = r - 1.25 * m
    pts = []
    for i in range(n):
        a0 = 2 * np.pi * i / n + phase; w = 2 * np.pi / n
        for (f, rr) in [(0.0, rd), (0.12, rd), (0.22, ra), (0.40, ra), (0.50, rd), (1.0, rd)]:
            pts.append((rr * np.cos(a0 + f * w), rr * np.sin(a0 + f * w)))
    return Polygon(pts).buffer(0)

def gear_mesh(n, m=0.25, thick=0.35, hole=0.18, phase=0.0):
    p = gear_outline(n, m, phase)
    if hole: p = p.difference(Point(0, 0).buffer(hole, 32))
    return trimesh.creation.extrude_polygon(p, thick)

# ---------------- C1: compound gear train, 3D (NAT) ----------------
def C1():
    m = 0.22
    _r = np.random.default_rng(5)
    while True:
        nA, nB, nC, nD = int(_r.choice([36, 40, 48, 60])), int(_r.choice([12, 16, 20])), int(_r.choice([30, 36, 40, 48])), int(_r.choice([12, 15, 18, 20, 24]))
        turns = int(_r.choice([2, 3, 4, 5, 6]))
        if (turns * nA * nC) % (nB * nD) == 0 and turns * nA * nC // (nB * nD) <= 120: break
    rA, rB, rC, rD = m * nA / 2, m * nB / 2, m * nC / 2, m * nD / 2
    # layout in x-y plane (gears lie flat, axes vertical z)
    cA = np.array([0.0, 0.0]); cB = cA + np.array([rA + rB, 0.0]); cC = cB.copy()
    ang = np.radians(-50); cD = cC + np.array([np.cos(ang), np.sin(ang)]) * (rC + rD)
    zT, zL = 1.0, 0.0
    reset_tech((900, 760))
    objs = []
    def place(n, c, z, phase, base=(0.97, 0.97, 1.0), name='g'):
        g = gear_mesh(n, m, 0.3, 0.16, phase); g.apply_translation((c[0], c[1], z))
        ob = tech_mesh(g, name, base=base); objs.append(ob); return ob
    place(nA, cA, zT, 0.0, name='A'); place(nB, cB, zT, np.pi / nB + 0.05, base=(0.9, 0.93, 1.0), name='B')
    place(nC, cC, zL, 0.0, base=(0.95, 0.95, 0.97), name='C'); place(nD, cD, zL, np.pi / nD, name='D')
    for c, z0, z1, r in [(cA, -0.3, 1.6, 0.15), (cB, -0.3, 1.6, 0.15), (cD, -0.3, 0.7, 0.15)]:
        sh = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=40); sh.apply_translation((c[0], c[1], (z0 + z1) / 2))
        objs.append(tech_mesh(sh, 'shaft', base=(0.78, 0.8, 0.86)))
    cam = camera(target=(cB[0], cB[1] - 1.0, 0.5), direction=iso_dir(15, 48)); fit_ortho(cam, objs, 1.08)
    freestyle(thickness=1.5, crease=150)
    p = render('x', f'{IMG}/C1.png')
    labs = []
    for nm, c, z, rr, dirv in [('A', cA, zT + 0.3, rA, (-0.5, -0.6)), ('B', cB, zT + 0.3, rB, (0.25, -1.0)), ('C', cC, zL + 0.3, rC, (0.9, 0.15)), ('D', cD, zL + 0.3, rD, (0.6, -0.8))]:
        d = np.array(dirv) / np.linalg.norm(dirv)
        x, y = project(cam, (c[0] + d[0] * rr * 0.62, c[1] + d[1] * rr * 0.62, z))
        labs.append((x, y, nm, (200, 30, 30)))
    annotate(p, labels=labs, size=32)
    ans = turns * nA / nB * nC / nD
    save_q('C1', sec='NAT', mod='M7',
           q=f'In the gear train, gear A ({nA} teeth) meshes with gear B ({nB} teeth). Gear C ({nC} teeth) is fixed on B\'s shaft, so B and C turn together. C meshes with gear D ({nD} teeth). Gear A makes {turns} complete turns. How many complete turns does gear D make?',
           figs=['C1.png'], ans={'v': ans, 'tol': 0},
           exp=f'Turns × teeth is the same on both sides of every mesh. A to B: {turns} × {nA} / {nB} = {turns * nA / nB:g} turns. C shares B\'s shaft, so it also makes {turns * nA / nB:g}. C to D: {turns * nA / nB:g} × {nC} / {nD} = {ans:g} turns.')

# ---------------- C2: directions in a gear-and-belt train (MSQ) ----------------
def C2():
    fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_aspect('equal'); ax.axis('off')
    m = 0.25
    G = {}  # name -> (centre, teeth or None for pulley, radius)
    def gear(name, n, c, phase=0):
        p = gear_outline(n, m, phase); p = affinity.translate(p, *c)
        x, y = p.exterior.xy; ax.add_patch(MPoly(np.c_[x, y], closed=True, fc='#eceef4', ec=INK, lw=1.4))
        ax.add_patch(Circle(c, 0.12, fc=INK)); G[name] = (np.array(c), n, m * n / 2)
        ax.text(c[0], c[1] - m * n / 2 * 0.45, name, ha='center', va='center', fontsize=15, weight='bold', color=ACC)
    def pulley(name, c, r):
        ax.add_patch(Circle(c, r, fc='#f4f4f7', ec=INK, lw=1.6)); ax.add_patch(Circle(c, r * 0.82, fc='none', ec='#9a9aa3', lw=1))
        ax.add_patch(Circle(c, 0.12, fc=INK)); G[name] = (np.array(c), None, r)
        ax.text(c[0], c[1] - r * 0.45, name, ha='center', va='center', fontsize=15, weight='bold', color=ACC)
    rA = m * 24 / 2; rB = m * 12 / 2; rC = m * 18 / 2
    cA = (0, 0); cB = (rA + rB, 0); cC = (cB[0] + (rB + rC) * np.cos(np.radians(35)), (rB + rC) * np.sin(np.radians(35)))
    gear('A', 24, cA); gear('B', 12, cB, np.pi / 12 + 0.06); gear('C', 18, cC, 0.11)
    rD, rE = 0.9, 1.1
    cE = (cC[0] + 7.0, cC[1] + 0.4)
    ax.add_patch(Circle(cC, rD, fc='none', ec='#555', lw=1.4, ls='--', zorder=6))
    def tangent_pts(c1, r1, c2, r2, crossed):
        c1, c2 = np.array(c1), np.array(c2); d = np.linalg.norm(c2 - c1); u = (c2 - c1) / d; n = np.array([-u[1], u[0]])
        out = []
        for s_ in (1, -1):
            if not crossed:
                cosb = (r1 - r2) / d; sinb = np.sqrt(1 - cosb ** 2); v = u * cosb + s_ * n * sinb
                out.append((c1 + r1 * v, c2 + r2 * v))
            else:
                cosb = (r1 + r2) / d; sinb = np.sqrt(1 - cosb ** 2); v = u * cosb + s_ * n * sinb
                out.append((c1 + r1 * v, c2 - r2 * v))
        return out
    rF = m * 14 / 2; cF = cE
    pF = affinity.translate(gear_outline(14, m, 0.05), *cF); x, y = pF.exterior.xy
    ax.add_patch(MPoly(np.c_[x, y], closed=True, fc='#eceef4', ec=INK, lw=1.4, zorder=3)); ax.add_patch(Circle(cF, 0.12, fc=INK, zorder=7))
    ax.add_patch(Circle(cE, rE, fc='none', ec='#555', lw=1.4, ls='--', zorder=6))
    for a_, b_ in tangent_pts(cC, rD, cE, rE, True): ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color='#3b3f55', lw=2.4, zorder=5)
    ax.text(cE[0], cE[1] + 0.5, 'E', ha='center', va='center', fontsize=12, weight='bold', color=ACC, zorder=8)
    ax.text(cF[0] + rF + 0.55, cF[1] + rF * 0.6, 'F', ha='center', va='center', fontsize=15, weight='bold', color=ACC)
    rH = m * 20 / 2; angH = np.radians(-60); cH = (cF[0] + (rF + rH) * np.cos(angH), cF[1] + (rF + rH) * np.sin(angH))
    gear('H', 20, cH, 0.07)
    cJ = (cH[0] - 6.4, cH[1] - 0.2); rJ = 0.9
    ax.add_patch(Circle(cH, 0.9, fc='none', ec='#555', lw=1.4, ls='--', zorder=6))
    ax.add_patch(Circle(cJ, rJ, fc='#f4f4f7', ec=INK, lw=1.6)); ax.add_patch(Circle(cJ, 0.12, fc=INK))
    ax.text(cJ[0], cJ[1] - rJ - 0.4, 'J', ha='center', va='center', fontsize=15, weight='bold', color=ACC)
    for a_, b_ in tangent_pts(cH, 0.9, cJ, rJ, False): ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color='#3b3f55', lw=2.4, zorder=4)
    ax.add_patch(Arc(cA, 2 * rA + 0.9, 2 * rA + 0.9, theta1=40, theta2=140, color=INK, lw=2))
    ax.annotate('', xy=(cA[0] + (rA + 0.45) * np.cos(np.radians(40)), cA[1] + (rA + 0.45) * np.sin(np.radians(40))),
                xytext=(cA[0] + (rA + 0.45) * np.cos(np.radians(52)), cA[1] + (rA + 0.45) * np.sin(np.radians(52))),
                arrowprops=dict(arrowstyle='-|>', color=INK, lw=2))
    ax.text(cA[0], cA[1] + rA + 0.75, 'clockwise', ha='center', fontsize=10, color=INK)
    ax.set_xlim(-rA - 0.8, max(cE[0] + rF, cH[0] + rH) + 1.4); ax.set_ylim(cH[1] - rH - 0.9, max(cC[1] + rC, cF[1] + rF) + 1.0)
    fig.savefig(f'{IMG}/C2.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    # compute directions: +1 clockwise
    d = {'A': 1}; d['B'] = -d['A']; d['C'] = -d['B']; d['D'] = d['C']        # D = pulley on C's shaft
    d['E'] = -d['D']                     # crossed belt reverses
    d['F'] = d['E']                      # F on E's shaft
    d['H'] = -d['F']; d['J'] = d['H']    # open belt keeps direction
    opts = ['B', 'C', 'E', 'H', 'J']
    opts = ['B', 'E', 'H', 'J']
    ans = [i for i, k in enumerate(opts) if d[k] == -1]
    save_q('C2', sec='MSQ', mod='M7', q='Gear A turns clockwise. Dashed circles are pulleys fixed on the same shaft as the gear drawn over them. A <b>crossed</b> belt links the pulley on C\'s shaft to pulley E, which shares its shaft with gear F. F meshes with gear H. An <b>open</b> belt links the pulley on H\'s shaft to pulley J. Which of these turn <b>anticlockwise</b>?',
           figs=['C2.png'], opts_txt=[f'{k}' for k in opts], ans=ans,
           exp='Track the direction link by link. Meshing gears reverse it. Parts on the same shaft share it. A crossed belt reverses it; an open belt keeps it. A clockwise → B anticlockwise → C clockwise → its pulley clockwise → E anticlockwise (crossed) → F anticlockwise (same shaft) → H clockwise → J clockwise (open belt). So only B and E turn anticlockwise.')

# ---------------- C3: shadow under 45° sun (MCQ) ----------------
def C3():
    import math
    parts = []
    w1 = trimesh.creation.box(extents=(3.0, 0.4, 1.6)); w1.apply_translation((0.0, 1.3, 0.8)); parts.append(w1)
    w2 = trimesh.creation.box(extents=(0.4, 2.2, 1.6)); w2.apply_translation((-1.3, 0.0, 0.8)); parts.append(w2)
    pole = trimesh.creation.cylinder(radius=0.18, height=2.6, sections=48); pole.apply_translation((1.1, -0.9, 1.3)); parts.append(pole)
    cube = trimesh.creation.box(extents=(0.8, 0.8, 0.8)); cube.apply_translation((0.4, 0.2, 0.4)); parts.append(cube)
    obj = trimesh.util.concatenate(parts)
    def shadow_render(path, sun_az, sun_el, res=440, show_arrow=False):
        reset(res=(res, res), samples=12)
        sc = bpy.context.scene; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        g = trimesh.creation.box(extents=(14, 14, 0.02)); g.apply_translation((0, 0, -0.01))
        add_mesh(g, 'ground', mat('g', (1, 1, 1), rough=1.0))
        add_mesh(obj, 'obj', mat('o', (0.62, 0.64, 0.7), rough=0.7))
        s = bpy.data.lights.new('S', 'SUN'); s.energy = 3.2; s.angle = math.radians(1.0)
        so = bpy.data.objects.new('S', s); bpy.context.collection.objects.link(so)
        a, e = math.radians(sun_az), math.radians(sun_el)
        to_sun = Vector((math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)))
        so.rotation_euler = to_sun.to_track_quat('Z', 'Y').to_euler()
        cam = camera(target=(0, 0, 0), direction=(0.0001, -0.0001, 1)); cam.data.ortho_scale = 9.5
        render('x', path)
        im = Image.open(path).convert('RGB').rotate(180); im.save(path)
    # sun comes FROM the south-west (az measured from +y (north) clockwise): from az 225 at 45° elevation
    true = (225, 45)
    cands = [('true', true), ('opp', (45, 45)), ('rot', (315, 45)), ('low', (225, 27))]
    files = []
    rng = np.random.default_rng(7); perm = rng.permutation(4); cands = [cands[i] for i in perm]
    for i, (k, (az, el)) in enumerate(cands):
        f = f'C3_o{i}.png'; shadow_render(f'{IMG}/{f}', az, el); files.append(f)
    # question figure: tech render on a ground plate, with sunlight and north arrows
    reset_tech((900, 720))
    plate = trimesh.creation.box(extents=(7.2, 7.2, 0.06)); plate.apply_translation((0, 0, -0.03))
    pob = tech_mesh(plate, 'plate', base=(0.95, 0.95, 0.96))
    ob = tech_mesh(obj, 'obj', buckets=24)
    cam = camera(target=(0, 0, 0.6), direction=iso_dir(25, 34)); fit_ortho(cam, [pob, ob], 1.22)
    freestyle(thickness=1.6, crease=150)
    render('x', f'{IMG}/C3_q.png')
    p0 = project(cam, (-3.3, -3.3, 0.05)); p1 = project(cam, (-2.2, -2.2, 0.05))
    n0 = project(cam, (3.0, 2.0, 0.05)); n1 = project(cam, (3.0, 3.2, 0.05))
    annotate(f'{IMG}/C3_q.png', arrows=[(*p0, *p1, (230, 140, 0)), (*n0, *n1, (60, 60, 60))],
             labels=[(p0[0] + 10, p0[1] + 30, 'SUNLIGHT', (200, 110, 0)), (n1[0] + 26, n1[1] + 4, 'N', (60, 60, 60))], size=24)
    save_q('C3', sec='MCQ', mod='M5',
           q='Two walls, a cube and a tall pole stand on flat ground. Sunlight arrives from the <b>south-west</b> (along the orange arrow), at <b>45°</b> above the horizon. Which option shows the shadows, seen from directly above with north at the top?',
           figs=['C3_q.png'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='At 45° a shadow is exactly as long as the object is tall, and it points directly away from the sun: towards the north-east. The pole is the tallest object, so it casts the longest shadow. The walls throw bands of shadow as wide as their height. Wrong options light the scene from the north-east (shadows pointing the wrong way), from the north-west, or from a lower sun (shadows too long).')

# ---------------- C4: perspective — which view from Q (MCQ) ----------------
def C4():
    import math
    objs = [('cone', (-1.6, 1.2)), ('box', (1.4, 1.5)), ('cyl', (1.6, -1.3)), ('sphere', (-1.2, -1.4)), ('prism', (0.1, 0.0))]
    def build():
        meshes = []
        for k, (x, y) in objs:
            if k == 'cone': m = trimesh.creation.cone(radius=0.6, height=1.6, sections=64)
            elif k == 'box': m = trimesh.creation.box(extents=(0.9, 0.9, 0.9)); m.apply_translation((0, 0, 0.45))
            elif k == 'cyl': m = trimesh.creation.cylinder(radius=0.45, height=1.2, sections=64); m.apply_translation((0, 0, 0.6))
            elif k == 'sphere': m = trimesh.creation.icosphere(subdivisions=4, radius=0.55); m.apply_translation((0, 0, 0.55))
            elif k == 'prism':
                p = Polygon([(-0.6, -0.35), (0.6, -0.35), (0, 0.55)]); m = trimesh.creation.extrude_polygon(p, 1.0)
            m.apply_translation((x, y, 0)); meshes.append((k, m))
        return meshes
    cams = {'P': (0.3, -4.6), 'Q': (4.6, 0.5), 'R': (-0.6, 4.6), 'S': (-4.6, -0.4)}
    def view(cpos, path):
        reset_tech((520, 400))
        for k, m in build(): tech_mesh(m, k, buckets=24)
        g = trimesh.creation.box(extents=(200, 200, 0.02)); g.apply_translation((0, 0, -0.011)); add_mesh(g, 'g', flat_mat('gm', (0.93, 0.93, 0.95)))
        cam = bpy.data.cameras.new('C'); cam.lens = 22
        co = bpy.data.objects.new('C', cam); bpy.context.collection.objects.link(co)
        co.location = (cpos[0], cpos[1], 1.7)
        look = Vector((0, 0, 0.45)) - co.location; co.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.camera = co
        freestyle(thickness=1.6, crease=150)
        render('x', path)
    # plan drawing
    fig, ax = plt.subplots(figsize=(5.2, 5.2)); ax.set_aspect('equal'); ax.axis('off')
    for k, m in build():
        sec = m.section(plane_origin=(0, 0, 0.05), plane_normal=(0, 0, 1))
        if k == 'sphere':
            c = m.bounds.mean(axis=0); ax.add_patch(Circle(c[:2], 0.55, fc='#e3e5ee', ec=INK, lw=1.6)); continue
        p2, T = sec.to_planar();
        for poly in p2.polygons_full:
            pts = np.c_[poly.exterior.xy]; pts3 = trimesh.transform_points(np.c_[pts, np.zeros(len(pts))], T)
            ax.add_patch(MPoly(pts3[:, :2], closed=True, fc='#e3e5ee', ec=INK, lw=1.6))
    LBL = {'cone': 'cone', 'box': 'cube', 'cyl': 'cylinder', 'sphere': 'sphere', 'prism': 'prism'}
    for k, (x, y) in objs:
        ax.text(x, y - 0.95 if k != 'prism' else y - 0.75, LBL[k], ha='center', va='center', fontsize=9, color='#444')
    for name, (x, y) in cams.items():
        d = -np.array([x, y]) / np.hypot(x, y)
        ax.add_patch(FancyArrowPatch((x, y), (x + d[0] * 1.1, y + d[1] * 1.1), arrowstyle='-|>', mutation_scale=18, lw=2, color=ACC))
        ax.plot(x, y, 'o', color=ACC, ms=9); ax.text(x - d[0] * 0.5, y - d[1] * 0.5, name, ha='center', va='center', fontsize=15, weight='bold', color=ACC)
    ax.set_xlim(-5.6, 5.6); ax.set_ylim(-5.6, 5.6)
    fig.savefig(f'{IMG}/C4_plan.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    rng = np.random.default_rng(12)
    names = ['P', 'Q', 'R', 'S']; perm = rng.permutation(4); names = [names[i] for i in perm]
    files = []
    for i, nme in enumerate(names):
        f = f'C4_o{i}.png'; view(cams[nme], f'{IMG}/{f}'); files.append(f)
    # also a reference perspective from above
    reset_tech((700, 520))
    for k, m in build(): tech_mesh(m, k, buckets=24)
    g = trimesh.creation.box(extents=(30, 30, 0.02)); g.apply_translation((0, 0, -0.011)); add_mesh(g, 'g', flat_mat('gm', (0.93, 0.93, 0.95)))
    save_q('C4', sec='MCQ', mod='M5', q='Five objects stand on a floor, shown from above. Four cameras P, Q, R and S, all at the same height, point at the centre of the group. Which option is the picture taken by camera <b>Q</b>?',
           figs=['C4_plan.png'], opts_img=files, ans=names.index('Q'),
           exp='Stand at Q and look towards the centre. The nearest objects look biggest and lowest in the frame. Objects on your left in the plan, relative to your direction of view, appear on the left of the picture. From Q (on the right of the plan, looking left/west), the box is on your right and the cylinder on your left, with the triangular prism in the middle and the cone and sphere farther away. Only one picture matches; the others are taken from P, R and S.')

# ---------------- C5: solid of revolution (MCQ) ----------------
def C5():
    prof = [(0.0, 0.0), (1.6, 0.0), (1.6, 0.4), (0.7, 0.9), (0.7, 1.8), (1.2, 2.3), (0.0, 2.3)]
    # axis is the left edge x=0 (vertical); figure shows profile with dashed axis
    fig, ax = plt.subplots(figsize=(3.6, 4.0)); ax.set_aspect('equal'); ax.axis('off')
    P = np.array(prof); ax.add_patch(MPoly(P, closed=True, fc='#dfe2ec', ec=INK, lw=2))
    ax.plot([0, 0], [-0.5, 2.8], ls=(0, (6, 4)), color=ACC, lw=1.6); ax.text(-0.15, 2.85, 'axis', color=ACC, ha='right', fontsize=10)
    ax.set_xlim(-0.8, 2.0); ax.set_ylim(-0.6, 3.0)
    fig.savefig(f'{IMG}/C5_q.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    def revolve_about_y(profile, offset=0.0, angle=2 * np.pi):
        pts = np.array([[x + offset, y] for x, y in profile])
        ls = pts[1:-1] if offset == 0 else pts
        if offset == 0:
            lin = np.vstack([[0, 0], pts[1:-1], [0, 2.3]])
            m = trimesh.creation.revolve(lin, angle=angle, sections=96)
        else:
            poly = Polygon(pts)
            m = trimesh.creation.revolve(np.vstack([np.array(poly.exterior.coords)]), angle=angle, sections=96)
        return m
    sols = {}
    sols['true'] = revolve_about_y(prof)
    # distractor: revolve about the bottom edge (horizontal axis): swap coordinates
    sw = [(y, x) for x, y in prof]
    poly = Polygon(sw)
    m2 = trimesh.creation.revolve(np.array(poly.exterior.coords), sections=96)
    m2.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    sols['horiz'] = m2
    sols['offset'] = revolve_about_y(prof, offset=0.6)
    sols['half'] = trimesh.creation.revolve(np.vstack([[0, 0], np.array(prof)[1:-1], [0, 2.3]]), angle=np.pi * 1.5, sections=72)
    rng = np.random.default_rng(15); keys = list(sols); perm = rng.permutation(4); keys = [keys[i] for i in perm]
    files = []
    for i, k in enumerate(keys):
        m = sols[k]
        reset_tech((480, 480))
        # revolve() makes the axis z; tech mesh with smooth-ish banding
        ob = tech_mesh(m, 'r', buckets=28)
        cam = camera(target=tuple(m.bounds.mean(axis=0)), direction=iso_dir(30, 24)); fit_ortho(cam, [ob], 1.15)
        freestyle(thickness=1.8, crease=120)
        f = f'C5_o{i}.png'; render('x', f'{IMG}/{f}'); finish(f'{IMG}/{f}'); files.append(f)
    save_q('C5', sec='MCQ', mod='M5', q='The shaded outline is turned one full circle about the dashed axis. Which option shows the solid it sweeps out?',
           figs=['C5_q.png'], opts_img=files, ans=keys.index('true'),
           exp='Each point of the outline traces a circle about the axis. The edge lying on the axis vanishes, so the solid has no hole. The wide flat base becomes a disc, the slope a cone-shaped shoulder, the narrow part a neck, and the top flare a dish. Wrong options turn it about a horizontal axis, about an axis set away from the outline (which leaves a hole), or only three-quarters of the way round.')

# ---------------- C6: locus of a rolling square's corner (MCQ) ----------------
def C6():
    def roll_square(n_steps=4, s=1.0):
        corners = np.array([[0, 0], [s, 0], [s, s], [0, s]], float)
        P = corners[3].copy()   # marked corner: top-left
        pts = [P.copy()]; cur = corners.copy()
        for k in range(n_steps):
            pivot = cur[np.argmax(cur[:, 0] * 10 - cur[:, 1])]  # bottom-right corner on the ground
            pivot = cur[(np.abs(cur[:, 1]) < 1e-9)][np.argmax(cur[np.abs(cur[:, 1]) < 1e-9][:, 0])]
            for t in np.linspace(0, -np.pi / 2, 60)[1:]:
                R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
                pts.append(pivot + (P - pivot) @ R.T)
            R = np.array([[0, 1], [-1, 0]])
            cur = pivot + (cur - pivot) @ R.T; P = pivot + (P - pivot) @ R.T
        return np.array(pts)
    true = roll_square()
    th = np.linspace(0, 8 * np.pi / 2 * 0.636, 300)
    cyc = np.c_[0.64 * (th - np.sin(th)) + 0, 0.64 * (1 - np.cos(th)) + 0]   # cycloid-like
    # equal semicircles
    semi = []
    for k in range(4):
        a = np.linspace(np.pi, 0, 60); semi.append(np.c_[k * 1.0 + 0.5 + 0.5 * np.cos(a), 0.71 * np.sin(a) + 0.3])
    semi = np.vstack(semi)
    # arcs all of radius s (wrong: ignores the diagonal arc)
    wrong = []
    for k in range(4):
        a = np.linspace(np.pi / 2, 0, 60); wrong.append(np.c_[k * 1.0 + np.cos(a), np.sin(a)])
    wrong = np.vstack(wrong)
    cands = [('true', true), ('cyc', cyc), ('semi', semi), ('equal', wrong)]
    rng = np.random.default_rng(21); perm = rng.permutation(4); cands = [cands[i] for i in perm]
    # question figure
    fig, ax = plt.subplots(figsize=(6.5, 2.2)); ax.set_aspect('equal'); ax.axis('off')
    ax.plot([-0.5, 5.0], [0, 0], color=INK, lw=2)
    for x in np.arange(-0.4, 5.0, 0.25): ax.plot([x, x - 0.15], [0, -0.15], color='#888', lw=1)
    ax.add_patch(Rectangle((0, 0), 1, 1, fc='#dfe2ec', ec=INK, lw=2)); ax.plot(0, 1, 'o', color=ACC, ms=9); ax.text(-0.12, 1.12, 'P', color=ACC, fontsize=14, weight='bold')
    ax.add_patch(FancyArrowPatch((1.3, 0.5), (2.4, 0.5), arrowstyle='-|>', mutation_scale=18, lw=2, color=INK)); ax.text(1.45, 0.62, 'rolls without slipping', fontsize=9)
    ax.set_xlim(-0.6, 5.0); ax.set_ylim(-0.3, 1.5)
    fig.savefig(f'{IMG}/C6_q.png', dpi=130, bbox_inches='tight', facecolor='white'); plt.close(fig)
    files = []
    for i, (k, pts) in enumerate(cands):
        fig, ax = plt.subplots(figsize=(4.8, 1.9)); ax.set_aspect('equal'); ax.axis('off')
        ax.plot([-0.2, 4.6], [0, 0], color='#777', lw=1.2)
        ax.plot(pts[:, 0], pts[:, 1], color=ACC, lw=2.2)
        ax.set_xlim(-0.3, 4.6); ax.set_ylim(-0.2, 1.6)
        f = f'C6_o{i}.png'; fig.savefig(f'{IMG}/{f}', dpi=110, bbox_inches='tight', facecolor='white'); plt.close(fig); files.append(f)
    save_q('C6', sec='MCQ', mod='M7', q='A square rolls to the right along the ground without slipping, tipping over one corner at a time, for one full revolution. Which option shows the path traced by its corner P?',
           figs=['C6_q.png'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='The square turns about one ground corner at a time, so P moves along circular arcs centred on that corner. Starting from the top-left, P first swings on an arc of radius s√2 (the diagonal, so this is the highest arc), then on one of radius s, then stays still for a quarter-turn while it is the pivot itself, then rises on another arc of radius s. So the true path has arcs of two different sizes and touches the ground once. A cycloid belongs to a rolling circle; equal arcs ignore the diagonal step.')

# ---------------- C7: coin rolling round a row of coins (NAT) ----------------
def C7():
    r = 1.0; centres = [(2 * r * i, 0) for i in range(4)]
    U = unary_union([Point(c).buffer(2 * r, 2048) for c in centres])
    turns = U.exterior.length / (2 * np.pi * r)
    fig, ax = plt.subplots(figsize=(7, 3.2)); ax.set_aspect('equal'); ax.axis('off')
    for c in centres: ax.add_patch(Circle(c, r, fc='#d9dbe4', ec=INK, lw=1.8))
    mc = (-2 * r, 0); ax.add_patch(Circle(mc, r, fc='#f5e2b8', ec=INK, lw=1.8)); ax.text(mc[0], mc[1], 'M', ha='center', va='center', fontsize=16, weight='bold')
    xs, ys = U.exterior.xy; ax.plot(xs, ys, ls=(0, (3, 3)), color='#999', lw=1)
    ax.add_patch(FancyArrowPatch((-2.0, 1.25), (-1.0, 2.0), connectionstyle='arc3,rad=-0.3', arrowstyle='-|>', mutation_scale=18, lw=2, color=ACC))
    ax.set_xlim(-3.6, 9.6); ax.set_ylim(-3.4, 3.4)
    fig.savefig(f'{IMG}/C7.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    ans = int(round(turns)); assert abs(turns - ans) < 0.01, turns
    save_q('C7', sec='NAT', mod='M7', q='Four identical coins lie touching in a straight row and are held fixed. A fifth identical coin M rolls without slipping all the way round the outside of the row, always touching it, until it returns to its starting position. How many complete turns does coin M make about its own centre?',
           figs=['C7.png'], ans={'v': ans, 'tol': 0},
           exp=f'For a coin rolling round fixed coins, turns = (distance travelled by its centre) ÷ (its circumference). Its centre runs along arcs of radius 2r (dotted). It sweeps 240° round each end coin and 60° above plus 60° below each middle coin: 2 × 240° + 2 × 120° = 720°, two full circles of radius 2r. That path is 8πr long; dividing by 2πr gives {ans} turns.')

if __name__ == '__main__':
    import sys
    for name in sys.argv[1:]:
        globals()[name]()
