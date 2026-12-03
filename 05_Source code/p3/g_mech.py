"""Mechanism generators: gear and belt trains, lever balance, pulley tackle."""
from g_common import *
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch, Arc
from shapely.geometry import Polygon as SPoly, Point

def gear_poly(n, m=0.25, phase=0.0, c=(0, 0)):
    r = m * n / 2; ra = r + m; rd = r - 1.25 * m; pts = []
    for i in range(n):
        a0 = 2 * np.pi * i / n + phase; w = 2 * np.pi / n
        for (f, rr) in [(0.0, rd), (0.12, rd), (0.22, ra), (0.40, ra), (0.50, rd), (1.0, rd)]:
            pts.append((c[0] + rr * np.cos(a0 + f * w), c[1] + rr * np.sin(a0 + f * w)))
    return pts

def rot_arrow(ax, c, r, cw=True, color=RED):
    th1, th2 = (120, 30) if cw else (30, 120)
    a = np.radians(th1); b = np.radians(th2)
    p1 = (c[0] + r * np.cos(a), c[1] + r * np.sin(a)); p2 = (c[0] + r * np.cos(b), c[1] + r * np.sin(b))
    ax.add_patch(FancyArrowPatch(p1, p2, connectionstyle=f'arc3,rad={-0.45 if cw else 0.45}', arrowstyle='-|>', mutation_scale=26, lw=3.0, color=color, zorder=8))

def tangents(c1, r1, c2, r2, crossed):
    c1 = np.array(c1, float); c2 = np.array(c2, float); d = c2 - c1; L = np.linalg.norm(d); u = d / L; v = np.array([-u[1], u[0]])
    res = []
    for s in (1, -1):
        rr2 = -r2 if crossed else r2
        cosb = (r1 - rr2) / L; sinb = np.sqrt(max(0, 1 - cosb ** 2))
        nvec = u * cosb + s * v * sinb
        res.append((c1 + r1 * nvec, c2 + rr2 * nvec))
    return res

def MECH_gears(rng, out, mode='dir'):
    m = 0.25
    for attempt in range(400):
        items = []  # dict(c, r, n, kind, phase)
        n0 = int(rng.choice([16, 20, 24, 28])); items.append(dict(c=np.zeros(2), r=m * n0 / 2, n=n0, kind='gear', ph=float(rng.uniform(0, 1))))
        edges = []
        k = int(rng.integers(5, 8)); fails = 0
        while len(items) < k and fails < 200:
            p = int(rng.integers(len(items))); P = items[p]
            nbelts = sum(1 for e in edges if e[2] != 'mesh')
            belt = (P['kind'] == 'pulley' or (rng.random() < 0.3 and 'sp' not in P)) and nbelts < 2
            if P['kind'] == 'pulley' and not belt: fails += 1; continue
            if belt:
                r = float(rng.choice([0.8, 1.0, 1.2])); r0 = P['r'] if P['kind'] == 'pulley' else 0.55 * P['r']
                dist = P['r'] + r + float(rng.uniform(1.4, 2.4)); kind = 'pulley'; n = 0
            else:
                n = int(rng.choice([12, 16, 20, 24, 30])); r = m * n / 2; dist = P['r'] + r; kind = 'gear'
            th = float(rng.uniform(0, 2 * np.pi)); c = P['c'] + dist * np.array([np.cos(th), np.sin(th)])
            if any(np.linalg.norm(c - it['c']) < it['r'] + r + (0.6 if belt else 0.35) for j, it in enumerate(items) if j != p): fails += 1; continue
            if kind == 'gear':
                u = ((th - P['ph']) * P['n'] / (2 * np.pi)) % 1
                v = (1.12 - u) % 1; ph = (th + np.pi) - 2 * np.pi * v / n
                items.append(dict(c=c, r=r, n=n, kind=kind, ph=ph)); edges.append((p, len(items) - 1, 'mesh'))
            else:
                if P['kind'] == 'gear': P['sp'] = r0
                crossed = bool(rng.random() < 0.5)
                items.append(dict(c=c, r=r, n=0, kind=kind, ph=0, r0=r0, par=p)); edges.append((p, len(items) - 1, 'crossed' if crossed else 'open'))
        if len(items) < 5: continue
        # direction propagation
        dirn = {0: 1}  # 1 = clockwise
        st = [0]
        while st:
            a = st.pop()
            for (x, y, t) in edges:
                for (p_, q_) in [(x, y), (y, x)]:
                    if p_ == a and q_ not in dirn:
                        dirn[q_] = dirn[a] * (-1 if t in ('mesh', 'crossed') else 1); st.append(q_)
        labels = 'ABCDEFGHIJ'
        visible = list(range(len(items)))
        lab = {i: labels[j] for j, i in enumerate(visible)}
        cand = [i for i in visible if i != 0]
        if len(cand) < 4: continue
        pick = sorted(rng.choice(cand, 4, replace=False), key=lambda i: lab[i])
        ask_cw = bool(rng.random() < 0.5)
        truth = [(dirn[i] == 1) == ask_cw for i in pick]
        if mode == 'speed':
            w = {0: 1.0}; st = [0]
            while st:
                a = st.pop()
                for (x, y, t) in edges:
                    if x == a and y not in w:
                        w[y] = w[a] * (items[x]['n'] / items[y]['n'] if t == 'mesh' else items[y]['r0'] / items[y]['r']); st.append(y)
            sp = sorted(((w[i], i) for i in visible), reverse=True)
            if len(sp) >= 4 and sp[0][0] > 1.12 * sp[1][0]:
                fast = sp[0][1]; others = [i for _, i in sp[1:]]; pick = sorted([fast] + list(rng.choice(others, 3, replace=False)), key=lambda i: lab[i]); break
            continue
        if 1 <= sum(truth) <= 3: break
    # draw
    allc = np.array([it['c'] for it in items]); R = max(it['r'] for it in items) + 0.6
    fig, ax = fig_ax(7, 7, (allc[:, 0].min() - R, allc[:, 0].max() + R, allc[:, 1].min() - R, allc[:, 1].max() + R))
    for (x, y, t) in edges:
        if t in ('open', 'crossed'):
            for a, b in tangents(items[x]['c'], items[y]['r0'] + 0.04, items[y]['c'], items[y]['r'] + 0.04, t == 'crossed'):
                ax.plot([a[0], b[0]], [a[1], b[1]], color='#5a5a5a', lw=3.2, solid_capstyle='round', zorder=1)
    for i, it in enumerate(items):
        if it['kind'] == 'gear':
            ax.add_patch(MPoly(gear_poly(it['n'], m, it['ph'], it['c']), closed=True, fc='#e6e9f0', ec=INK, lw=1.6, zorder=2))
            if 'sp' in it: ax.add_patch(Circle(it['c'], it['sp'], fill=False, ec=INK, lw=1.6, ls=(0, (4, 3)), zorder=3))
        else:
            ax.add_patch(Circle(it['c'], it['r'], fc='#f3f3f3', ec=INK, lw=2, zorder=2))
            ax.add_patch(Circle(it['c'], it['r'] * 0.82, fill=False, ec=INK, lw=0.8, zorder=2))
        ax.add_patch(Circle(it['c'], 0.09, fc=INK, zorder=4))
    for i in visible:
        it = items[i]
        ax.text(it['c'][0], it['c'][1], lab[i], ha='center', va='center', fontsize=19, weight='bold', color=BLUE, zorder=7,
                bbox=dict(boxstyle='circle,pad=0.18', fc='white', ec=BLUE, lw=1.2))
    rot_arrow(ax, items[0]['c'], items[0]['r'] * 0.7, cw=True)
    f1 = save(fig, f'{out}/q.png')
    if mode == 'speed':
        opts = [f'{lab[i]}' for i in pick]; ans = pick.index(fast)
        q = ('Wheel A turns at a steady speed. ' + ('A dashed circle is a pulley fixed on the same shaft as the gear drawn over it; belts run over the pulleys. ' if any(t != 'mesh' for _, _, t in edges) else '') +
             'Gears with more teeth are drawn larger (all teeth are the same size). Which of these wheels turns the <b>fastest</b>?')
        exp = ('When two gears mesh, speed × number of teeth is the same for both, so the smaller gear turns faster. For a belt, speed × pulley radius is the same on both pulleys. '
               'Multiply the ratios along the chain from A: ' + ', '.join(f"{lab[i]} ≈ {w[i]:.2g}× A's speed" for i in visible if i != 0) + '.')
        return Q('MCQ', 'M7', 'MECH', q, ans, exp, figs=[f1], opts_txt=opts, t=75)
    word = 'clockwise' if ask_cw else 'anticlockwise'
    opts = [f'{lab[i]} turns {word}.' for i in pick]
    has_belt = any(t != 'mesh' for _, _, t in edges)
    exp = ('Meshing gears turn opposite ways, so the direction flips at every mesh. ' +
           ('A pulley on a gear\'s shaft turns with that gear; an open belt keeps the direction and a crossed belt reverses it. ' if has_belt else '') +
           'Trace outward from A (clockwise) and mark each wheel: ' + ', '.join(f"{lab[i]} {'clockwise' if dirn[i] == 1 else 'anticlockwise'}" for i in visible) + '.')
    q = ('Wheel A turns clockwise (red arrow). ' + ('A dashed circle is a pulley fixed on the same shaft as the gear drawn over it; belts run over the pulleys. ' if has_belt else '') +
         'Which statements are true?')
    return Q('MSQ', 'M7', 'MECH', q, [j for j, t in enumerate(truth) if t], exp, figs=[f1], opts_txt=opts, t=80)

def MECH_lever(rng, out, mode='nat'):
    for _ in range(500):
        L = 6; f = 0
        known = []
        for side in (-1, 1):
            for _ in range(int(rng.integers(1, 3))):
                d = int(rng.integers(1, L + 1)) * side
                if d not in [k[0] for k in known]: known.append((d, int(rng.choice([2, 3, 4, 5, 6, 8, 10]))))
        dq = int(rng.integers(1, L + 1)) * int(rng.choice([-1, 1]))
        if dq in [k[0] for k in known]: continue
        if mode == 'tip':
            wq = int(rng.choice([2, 3, 4, 5, 6, 8])); tot = sum(d * w for d, w in known) + dq * wq
            if rng.random() < 0.3 and tot != 0: continue
            break
        tq = sum(d * w for d, w in known)
        if tq == 0 or tq % dq: continue
        wq = -tq // dq
        if wq <= 0 or wq > 30: continue
        break
    fig, ax = fig_ax(9, 4.6, (-L - 1, L + 1, -4.2, 1.3))
    ax.add_patch(Rectangle((-L - 0.3, -0.12), 2 * L + 0.6, 0.24, fc='#d8c7a6', ec=INK, lw=1.8))
    ax.add_patch(MPoly([(0, -0.12), (-0.45, -0.95), (0.45, -0.95)], closed=True, fc='#b0b4bc', ec=INK, lw=1.6))
    for x in range(-L, L + 1):
        ax.plot([x, x], [0.12, 0.3], color=INK, lw=1.4)
    ax.annotate('', xy=(1, 0.75), xytext=(0, 0.75), arrowprops=dict(arrowstyle='<->', lw=1.4, color=GREY))
    ax.text(0.5, 0.95, '1 m', ha='center', fontsize=12, color='#555')
    if mode == 'tip': known = known + [(dq, wq)]
    for d, w in (known if mode == 'tip' else known + [(dq, None)]):
        top = -0.12; h = 1.0 + 0.6 * (abs(d) % 2)
        ax.plot([d, d], [top, top - h], color=INK, lw=1.2)
        bw = 0.8
        ax.add_patch(Rectangle((d - bw / 2, top - h - 0.9), bw, 0.9, fc='#eef0f5' if w else '#ffe9e6', ec=INK, lw=1.8))
        ax.text(d, top - h - 0.45, f'{w}' if w else '?', ha='center', va='center', fontsize=17 if w else 20, color=INK if w else RED, weight='bold' if not w else 'normal')
    f1 = save(fig, f'{out}/q.png')
    if mode == 'tip':
        tot = sum(d * w for d, w in known); opts = ['The right end goes down.', 'The left end goes down.', 'It stays level.', 'It swings and settles at an angle.']
        ans = 0 if tot > 0 else (1 if tot < 0 else 2)
        return Q('MCQ', 'M7', 'MECH', 'The beam is light and pivoted at its centre; the marks are 1 m apart and each box shows its mass in kg. The beam is held level and then released. What happens?', ans,
                 f'Compare turning effects (mass × distance) on each side. Left: {sum(-d * w for d, w in known if d < 0)}; right: {sum(d * w for d, w in known if d > 0)}. ' +
                 ('The right side is larger, so the right end goes down.' if tot > 0 else 'The left side is larger, so the left end goes down.' if tot < 0 else 'They are equal, so the beam stays level.'), figs=[f1], opts_txt=opts, t=60)
    terms = ' + '.join(f'{w}×{d}' for d, w in known)
    return Q('NAT', 'M7', 'MECH', 'The beam is light and is pivoted at its centre. The marks are 1 m apart, and each mass hangs from a mark. Each box is labelled with its mass in kg. What mass, in kg, must the box marked "?" have for the beam to stay level?',
             {'v': wq, 'tol': 0}, f'For balance, mass × distance must be the same on both sides of the pivot. Take distances as positive on the right and negative on the left: {terms} = {tq}. The "?" box sits at {dq} m, so ? × {dq} = {-tq}, giving ? = {wq} kg.',
             figs=[f1], t=80)

def MECH_pulley(rng, out):
    n = int(rng.integers(2, 6)); W = n * int(rng.choice([30, 40, 50, 60, 75, 100]))
    ask = rng.choice(['force', 'pull'])
    s = 0.9; xs = [i * s for i in range(n + 1)]; ytop, ybot = 7.0, 3.0
    fig, ax = fig_ax(5, 6.5, (-1.2, n * s + 1.4, -0.6, 8.2))
    ax.add_patch(Rectangle((-1.0, 7.6), n * s + 2.2, 0.25, fc='#888', ec=INK, lw=1.2))
    for i in range(12): ax.plot([-1.0 + i * (n * s + 2.2) / 12, -0.8 + i * (n * s + 2.2) / 12], [7.85, 8.05], color=INK, lw=1)
    start_bottom = (n % 2 == 1)
    up = start_bottom  # direction of segment 0 (True = goes up)
    tops, bots = [], []
    for i in range(n):
        ax.plot([xs[i], xs[i]], [ybot, ytop], color='#7a4b1e', lw=2.4, zorder=2)
    for j in range(n - 1):
        cx = (xs[j] + xs[j + 1]) / 2
        seg_up = (up if j % 2 == 0 else not up)
        (tops if seg_up else bots).append(cx)
    tops.append((xs[n - 1] + xs[n]) / 2)
    for cx in tops:
        ax.add_patch(Arc((cx, ytop), s, s, theta1=0, theta2=180, color='#7a4b1e', lw=2.4, zorder=2))
        ax.add_patch(Circle((cx, ytop), s / 2 - 0.05, fc='#e6e9f0', ec=INK, lw=1.6, zorder=3)); ax.add_patch(Circle((cx, ytop), 0.06, fc=INK, zorder=4))
        ax.plot([cx, cx], [ytop, 7.6], color=INK, lw=2, zorder=1)
    for cx in bots:
        ax.add_patch(Arc((cx, ybot), s, s, theta1=180, theta2=360, color='#7a4b1e', lw=2.4, zorder=2))
        ax.add_patch(Circle((cx, ybot), s / 2 - 0.05, fc='#e6e9f0', ec=INK, lw=1.6, zorder=3)); ax.add_patch(Circle((cx, ybot), 0.06, fc=INK, zorder=4))
    # anchors
    if start_bottom: ax.plot([xs[0], xs[0]], [ybot, ybot - 0.55], color=INK, lw=2)
    else: ax.plot([xs[0], xs[0]], [ytop, 7.6], color=INK, lw=2)
    # movable bar and load
    lo, hi = -0.2, (xs[n - 1] if n > 1 else 0) + 0.2
    ax.add_patch(Rectangle((lo, ybot - 0.75), hi - lo, 0.2, fc='#888', ec=INK, lw=1.2))
    for cx in bots: ax.plot([cx, cx], [ybot, ybot - 0.55], color=INK, lw=2)
    mid = (lo + hi) / 2; ax.plot([mid, mid], [ybot - 0.75, ybot - 1.3], color=INK, lw=2)
    ax.add_patch(Rectangle((mid - 0.9, ybot - 2.9), 1.8, 1.6, fc='#eef0f5', ec=INK, lw=2))
    ax.text(mid, ybot - 2.1, f'{W} N', ha='center', va='center', fontsize=20, weight='bold')
    # free end
    ax.plot([xs[n], xs[n]], [ytop, 1.1], color='#7a4b1e', lw=2.4)
    ax.annotate('', xy=(xs[n], 0.2), xytext=(xs[n], 1.1), arrowprops=dict(arrowstyle='-|>', lw=2.2, color=RED, mutation_scale=20))
    ax.text(xs[n] + 0.25, 0.4, 'F', fontsize=18, color=RED, weight='bold')
    f1 = save(fig, f'{out}/q.png')
    if ask == 'force':
        return Q('NAT', 'M7', 'MECH', f'The pulleys and rope are light and turn without friction. What steady pull F, in newtons, holds the {W} N load still?',
                 {'v': W // n, 'tol': 0}, f'Count the rope segments that hold up the moving block, which is the lower pulleys plus the bar. There are {n}. Each carries the same tension F, so {n}F = {W} N and F = {W // n} N. The free end only changes the direction of the pull.',
                 figs=[f1], t=70)
    h = int(rng.choice([1, 2, 3]))
    return Q('NAT', 'M7', 'MECH', f'The pulleys are light and turn without friction. To raise the {W} N load by {h} m, how many metres of rope must be pulled out at F?',
             {'v': n * h, 'tol': 0}, f'{n} rope segments hold up the moving block, and each must shorten by {h} m, so {n} × {h} = {n * h} m of rope comes out at F. You pull with 1/{n} of the force over {n} times the distance; the work is the same.',
             figs=[f1], t=70)

ALL = dict(MECH_gears=MECH_gears, MECH_lever=MECH_lever, MECH_pulley=MECH_pulley, MECH_speed=lambda r, o: MECH_gears(r, o, 'speed'), MECH_tip=lambda r, o: MECH_lever(r, o, 'tip'))
