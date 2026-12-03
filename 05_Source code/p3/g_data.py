"""Data interpretation, quantitative and figure-matrix generators."""
from g_common import *
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, RegularPolygon

THEMES = [('Handloom saris sold by a co-operative', 'units', ['Ikat', 'Kanjeevaram', 'Chanderi']),
          ('Visitors to three design exhibitions', 'visitors (hundreds)', ['Craft', 'Furniture', 'Posters']),
          ('Bamboo products made by a studio', 'pieces', ['Lamps', 'Stools', 'Baskets']),
          ('App downloads for three design tools', 'downloads (thousands)', ['Sketch+', 'Plano', 'Fontly']),
          ('Bicycles assembled at a workshop', 'bicycles', ['City', 'Kids', 'Cargo'])]
YEARS = ['2021', '2022', '2023', '2024', '2025']

def _chart(rng, data, cats, title, unit, path, kind):
    fig = plt.figure(figsize=(7.2, 4.2), dpi=110); ax = fig.add_axes([0.11, 0.13, 0.86, 0.75])
    cols = ['#2f5d9e', '#e08a2c', '#5aa469']; x = np.arange(len(YEARS))
    if kind == 'bar':
        w = 0.26
        for i, c in enumerate(cats):
            b = ax.bar(x + (i - 1) * w, data[i], w, color=cols[i], label=c)
            for xx, v in zip(x + (i - 1) * w, data[i]): ax.text(xx, v + max(map(max, data)) * 0.01, str(v), ha='center', va='bottom', fontsize=8)
    else:
        for i, c in enumerate(cats):
            ax.plot(x, data[i], marker='o', color=cols[i], lw=2, label=c)
            for xx, v in zip(x, data[i]): ax.text(xx, v + max(map(max, data)) * 0.02, str(v), ha='center', va='bottom', fontsize=8, color=cols[i])
    ax.set_xticks(x); ax.set_xticklabels(YEARS); ax.set_ylabel(unit); ax.set_title(title, fontsize=12)
    ax.spines[['top', 'right']].set_visible(False); ax.legend(frameon=False, ncol=3, loc='upper left', fontsize=9)
    ax.set_ylim(0, max(map(max, data)) * 1.22); ax.grid(axis='y', color='#eee')
    fig.savefig(path, facecolor='white'); plt.close(fig); return os.path.basename(path)

def _data(rng):
    title, unit, cats = THEMES[rng.integers(len(THEMES))]
    data = [[int(v) for v in rng.integers(4, 21, 5) * 5] for _ in cats]
    return title, unit, cats, data

def DATA_nat(rng, out):
    for _ in range(500):
        title, unit, cats, data = _data(rng)
        kind = rng.integers(3)
        if kind == 0:  # percent change of a category between two years
            i = int(rng.integers(3)); a, b = sorted(rng.choice(5, 2, replace=False)); va, vb = data[i][a], data[i][b]
            pc = (vb - va) / va * 100
            if abs(pc * 2 - round(pc * 2)) > 1e-9 or pc == 0: continue
            q = f'By what percentage did {cats[i]} change from {YEARS[a]} to {YEARS[b]}? (Enter a negative number for a fall.)'
            ans = round(pc, 1); exp = f'({vb} − {va}) ÷ {va} × 100 = {ans:g}%. Always divide by the <b>starting</b> value.'
        elif kind == 1:  # average of totals
            tot = [sum(d[y] for d in data) for y in range(5)]
            if sum(tot) % 5: continue
            q = 'What was the average yearly total of all three categories over the five years?'
            ans = sum(tot) // 5; exp = f'Yearly totals: {", ".join(map(str, tot))}. Their sum is {sum(tot)}; ÷ 5 = {ans}.'
        else:  # share in a year
            y = int(rng.integers(5)); i = int(rng.integers(3)); tot = sum(d[y] for d in data); sh = data[i][y] / tot * 100
            if abs(sh * 2 - round(sh * 2)) > 1e-9: continue
            q = f'In {YEARS[y]}, what percentage of the total did {cats[i]} make up?'
            ans = round(sh, 1); exp = f'{data[i][y]} ÷ ({" + ".join(str(d[y]) for d in data)} = {tot}) × 100 = {ans:g}%.'
        break
    f1 = _chart(rng, data, cats, title, unit, f'{out}/q.png', 'bar' if rng.random() < 0.6 else 'line')
    return Q('NAT', 'M9', 'DATA', 'The chart shows yearly figures for three categories. ' + q, {'v': ans, 'tol': 0}, exp, figs=[f1], t=75)

def DATA_msq(rng, out):
    for _ in range(300):
        title, unit, cats, data = _data(rng)
        stm = []
        tot = [sum(d[y] for d in data) for y in range(5)]
        i, j = rng.choice(3, 2, replace=False)
        cnt = sum(1 for y in range(5) if data[i][y] > data[j][y]); k = int(rng.integers(1, 5))
        stm.append((f'{cats[i]} was higher than {cats[j]} in exactly {k} of the five years.', cnt == k))
        best = int(np.argmax(tot)); yb = int(rng.integers(5))
        stm.append((f'The combined total was highest in {YEARS[yb]}.', tot[yb] == max(tot) and tot.count(max(tot)) == 1))
        c = int(rng.integers(3)); gr = [data[c][y + 1] - data[c][y] for y in range(4)]; yy = int(rng.integers(4))
        stm.append((f'{cats[c]} had its largest year-on-year rise between {YEARS[yy]} and {YEARS[yy + 1]}.', gr[yy] == max(gr) and gr.count(max(gr)) == 1 and gr[yy] > 0))
        c2 = int(rng.integers(3)); r = data[c2][4] / data[c2][0]
        stm.append((f'{cats[c2]} in {YEARS[4]} was more than 1.5 times its {YEARS[0]} figure.', r > 1.5))
        t = [s[1] for s in stm]
        if 1 <= sum(t) <= 3 and abs(r - 1.5) > 0.08: break
    f1 = _chart(rng, data, cats, title, unit, f'{out}/q.png', 'bar' if rng.random() < 0.5 else 'line')
    return Q('MSQ', 'M9', 'DATA', 'The chart shows yearly figures for three categories. Which statements are true?', [i for i, s in enumerate(stm) if s[1]],
             'Check each statement on its own against the numbers printed on the chart; do not judge by bar heights alone. Yearly totals: ' + ', '.join(f'{YEARS[y]}: {tot[y]}' for y in range(5)) + '.',
             figs=[f1], opts_txt=[s[0] for s in stm], t=110)

def CLOCK_angle(rng, out):
    h = int(rng.integers(1, 13)); m = int(rng.choice(range(0, 60, 5))) if rng.random() < 0.6 else int(rng.integers(1, 60))
    a = abs(30 * h - 5.5 * m) % 360; a = min(a, 360 - a)
    fig, ax = fig_ax(3.2, 3.2, (-1.25, 1.25, -1.25, 1.25)); ax.add_patch(Circle((0, 0), 1.1, fill=False, ec=INK, lw=2.5))
    for k in range(60):
        t = np.radians(90 - 6 * k); r0 = 0.95 if k % 5 else 0.85
        ax.plot([r0 * np.cos(t), 1.05 * np.cos(t)], [r0 * np.sin(t), 1.05 * np.sin(t)], color=INK, lw=2 if k % 5 == 0 else 0.8)
    th_h = np.radians(90 - (30 * (h % 12) + 0.5 * m)); th_m = np.radians(90 - 6 * m)
    ax.plot([0, 0.5 * np.cos(th_h)], [0, 0.5 * np.sin(th_h)], color=INK, lw=5, solid_capstyle='round')
    ax.plot([0, 0.82 * np.cos(th_m)], [0, 0.82 * np.sin(th_m)], color=INK, lw=2.8, solid_capstyle='round'); ax.add_patch(Circle((0, 0), 0.05, fc=INK))
    f1 = save(fig, f'{out}/q.png')
    return Q('NAT', 'M9', 'NUM', 'The clock shows the time (no numbers are printed; 12 is at the top). What is the smaller angle, in degrees, between the hour hand and the minute hand?',
             {'v': round(a, 1), 'tol': 0}, f'The time is {h}:{m:02d}. The minute hand moves 6° per minute, and the hour hand 30° per hour plus 0.5° per minute. Angle = |30 × {h} − 5.5 × {m}| = {abs(30 * h - 5.5 * m):g}°; the smaller angle is {a:g}°.',
             figs=[f1], t=70)

# ---------- figure matrix (MCQ) ----------
SHAPES = ['circle', 'square', 'triangle', 'hexagon']
FILLS = ['none', 'solid', 'half']
def _glyph(ax, x, y, shape, n, fill, rot, s=0.22):
    offs = {1: [(0, 0)], 2: [(-0.25, 0), (0.25, 0)], 3: [(-0.25, -0.18), (0.25, -0.18), (0, 0.24)], 4: [(-0.22, -0.22), (0.22, -0.22), (-0.22, 0.22), (0.22, 0.22)]}[n]
    for dx, dy in offs:
        cx, cy = x + dx, y + dy
        fc = INK if fill == 'solid' else 'white'
        if shape == 'circle': p = Circle((cx, cy), s * 0.8, fc=fc, ec=INK, lw=1.6)
        elif shape == 'square': p = RegularPolygon((cx, cy), 4, radius=s, orientation=np.pi / 4 + rot, fc=fc, ec=INK, lw=1.6)
        elif shape == 'triangle': p = RegularPolygon((cx, cy), 3, radius=s, orientation=rot, fc=fc, ec=INK, lw=1.6)
        else: p = RegularPolygon((cx, cy), 6, radius=s, orientation=rot, fc=fc, ec=INK, lw=1.6)
        ax.add_patch(p)
        if fill == 'half': ax.add_patch(Rectangle((cx - s, cy - s), s, 2 * s, fc=INK, ec='none', clip_path=p, zorder=p.zorder + 0.1));
def LOGIC_matrix(rng, out):
    sh = list(rng.permutation(SHAPES)[:3]); fi = list(rng.permutation(FILLS)); base = int(rng.integers(1, 3))
    rule = rng.choice(['latin', 'count'])
    def cell(r, c):
        if rule == 'latin': return (sh[(r + c) % 3], base + c, fi[(r + 2 * c) % 3])
        return (sh[r], base + c, fi[(c + r) % 3])
    sol = cell(2, 2)
    fig, ax = fig_ax(5.4, 5.4, (0, 3.3, 0, 3.3))
    for r in range(3):
        for c in range(3):
            x, y = 0.15 + c * 1.05, 3.15 - (r + 1) * 1.05
            ax.add_patch(Rectangle((x, y), 1.0, 1.0, fill=False, ec=INK, lw=1.6))
            if (r, c) != (2, 2):
                s_, n_, f_ = cell(r, c); _glyph(ax, x + 0.5, y + 0.5, s_, n_, f_, 0)
            else: ax.text(x + 0.5, y + 0.5, '?', ha='center', va='center', fontsize=34, color=RED, weight='bold')
    f1 = save(fig, f'{out}/q.png')
    cands = [sol]
    alts = [(sh[(sh.index(sol[0]) + 1) % 3], sol[1], sol[2]), (sol[0], sol[1] - 1 if sol[1] > 1 else sol[1] + 1, sol[2]), (sol[0], sol[1], fi[(fi.index(sol[2]) + 1) % 3]),
            (sh[(sh.index(sol[0]) + 2) % 3], sol[1], fi[(fi.index(sol[2]) + 2) % 3])]
    for a in rng.permutation(len(alts)):
        if alts[a] not in cands: cands.append(alts[a])
        if len(cands) == 4: break
    order = list(rng.permutation(4)); cands = [cands[i] for i in order]; ans = order.index(0); files = []
    for i, (s_, n_, f_) in enumerate(cands):
        fig, ax = fig_ax(1.8, 1.8, (0, 1.1, 0, 1.1)); ax.add_patch(Rectangle((0.05, 0.05), 1.0, 1.0, fill=False, ec=INK, lw=1.4)); _glyph(ax, 0.55, 0.55, s_, n_, f_, 0)
        files.append(save(fig, f'{out}/o{i}.png'))
    exp = ('Look along rows and columns separately. ' + ('Each row and each column contains each shape once and each fill style once (a Latin-square pattern), and the number of shapes grows by one from left to right. ' if rule == 'latin'
           else 'Each row keeps one shape, the number of shapes grows by one from left to right, and the fill style cycles. ') + f'So the missing cell has {sol[1]} {sol[0]}{"s" if sol[1] > 1 else ""} with fill "{sol[2]}".')
    return Q('MCQ', 'M9', 'LOGIC', 'Which option completes the grid?', ans, exp, figs=[f1], opts_img=files, t=70)

ALL = dict(DATA_nat=DATA_nat, DATA_msq=DATA_msq, CLOCK_angle=CLOCK_angle, LOGIC_matrix=LOGIC_matrix)
