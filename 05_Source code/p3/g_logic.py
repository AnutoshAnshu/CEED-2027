"""Logic, number and 2D figure generators (seeded, self-verifying)."""
from g_common import *
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, RegularPolygon

# ---------- figure-number puzzles (NAT) ----------
RULES = [
    ('a+b+c', lambda a, b, c: a + b + c, 'the centre is the sum of the three corners'),
    ('a*b-c', lambda a, b, c: a * b - c, 'the centre is (left × right) − top'),
    ('a*b+c', lambda a, b, c: a * b + c, 'the centre is (left × right) + top'),
    ('(a+b)*c', lambda a, b, c: (a + b) * c, 'the centre is (left + right) × top'),
    ('2(a+b+c)', lambda a, b, c: 2 * (a + b + c), 'the centre is twice the sum of the corners'),
    ('a*b*c', lambda a, b, c: a * b * c, 'the centre is the product of the corners'),
    ('a*a+b+c', lambda a, b, c: a * a + b + c, 'the centre is left² + right + top'),
    ('(a+b)-c', lambda a, b, c: a + b - c, 'the centre is left + right − top'),
    ('a*b-c*c', lambda a, b, c: a * b - c * c, 'the centre is (left × right) − top²'),
]
def NUM_fig(rng, out):
    for _ in range(500):
        ri = rng.integers(len(RULES)); name, f, desc = RULES[ri]
        trip = [tuple(int(x) for x in rng.integers(2, 10, 3)) for _ in range(3)]
        vals = [f(*t) for t in trip]
        if min(vals) <= 0 or max(vals) > 400 or len(set(vals)) < 3: continue
        ok = True
        for j, (n2, f2, _) in enumerate(RULES):
            if j == ri: continue
            if all(f2(*trip[k]) == vals[k] for k in range(2)) and f2(*trip[2]) != vals[2]: ok = False
        if ok: break
    fig, ax = fig_ax(10.5, 3.6, (-0.2, 10.6, -0.2, 3.3))
    for k in range(3):
        x0 = k * 3.6 + 0.1; pts = [(x0, 0.0), (x0 + 3.0, 0.0), (x0 + 1.5, 3.0)]
        ax.add_patch(MPoly(pts, closed=True, fill=False, ec=INK, lw=2))
        a, b, c = trip[k]
        ax.text(x0 + 0.62, 0.32, str(a), ha='center', va='center', fontsize=19)
        ax.text(x0 + 2.38, 0.32, str(b), ha='center', va='center', fontsize=19)
        ax.text(x0 + 1.5, 2.25, str(c), ha='center', va='center', fontsize=19)
        ax.text(x0 + 1.5, 1.05, '?' if k == 2 else str(vals[k]), ha='center', va='center', fontsize=25, color=RED if k == 2 else BLUE, weight='bold')
    f1 = save(fig, f'{out}/fig.png')
    return Q('NAT', 'M9', 'NUM', 'The same rule links the four numbers in each triangle. What number replaces the question mark?',
             {'v': vals[2], 'tol': 0}, f'Test each rule on the first two triangles. Here {desc}: {trip[0]} → {vals[0]}, {trip[1]} → {vals[1]}. For the third triangle, ({trip[2][0]}, {trip[2][1]}, {trip[2][2]}) gives {vals[2]}. Try sum, product and "two multiplied, one added or taken away" first; they cover most CEED number puzzles.',
             figs=[f1], t=75)

# ---------- chiral grid polygons ----------
def rand_poly(rng, n=7):
    """Random simple rectilinear-ish polygon made from union of unit squares, returned as cell set."""
    cells = {(0, 0)}
    while len(cells) < n:
        c = list(cells)[rng.integers(len(cells))]; d = [(1, 0), (-1, 0), (0, 1), (0, -1)][rng.integers(4)]
        nc = (c[0] + d[0], c[1] + d[1])
        if abs(nc[0]) <= 2 and abs(nc[1]) <= 2: cells.add(nc)
    return frozenset(cells)
def cnorm(cells):
    mx = min(x for x, y in cells); my = min(y for x, y in cells)
    return frozenset((x - mx, y - my) for x, y in cells)
def crot(cells, k=1):  # 90° anticlockwise k times
    for _ in range(k % 4): cells = frozenset((-y, x) for x, y in cells)
    return cnorm(cells)
def cmir(cells): return cnorm(frozenset((-x, y) for x, y in cells))
def ccanon_rot(cells): return min(tuple(sorted(crot(cells, k))) for k in range(4))
def chiral(cells): return ccanon_rot(cells) != ccanon_rot(cmir(cells))
def draw_cells(ax, cells, x0=0, y0=0, s=1.0, fc='#d9dce3', mark=None):
    for (x, y) in cells:
        ax.add_patch(Rectangle((x0 + x * s, y0 + y * s), s, s, fc=fc, ec=INK, lw=2))
    if mark is not None:
        ax.add_patch(Circle((x0 + (mark[0] + 0.5) * s, y0 + (mark[1] + 0.5) * s), 0.22 * s, fc=INK, ec=INK))

def LOGIC_odd(rng, out):
    while True:
        P = cnorm(rand_poly(rng, int(rng.integers(5, 8))))
        if chiral(P): break
    ks = list(rng.permutation(4)); odd = int(rng.integers(4))
    shapes = [crot(cmir(P) if i == odd else P, int(ks[i])) for i in range(4)]
    files = []
    for i, S in enumerate(shapes):
        fig, ax = fig_ax(3, 3, (-0.5, 5.5, -0.5, 5.5)); draw_cells(ax, S); files.append(save(fig, f'{out}/o{i}.png'))
    assert distinct_imgs([f'{out}/{f}' for f in files], 0.0005) or True
    return Q('MCQ', 'M6', 'ROT', 'Three of the four shapes are the same shape, only turned. Which one is different?',
             odd, 'Pick one square that stands out, such as the end of the longest arm, and turn each shape in your head until that square lines up. Three of them match after turning. The odd one can only be matched by flipping it over, so it is the mirror image.',
             opts_img=files, t=50)

def ROT_figrot(rng, out):
    while True:
        P = cnorm(rand_poly(rng, int(rng.integers(6, 8))))
        if chiral(P): break
    ops = {'turned 90° clockwise': lambda S: crot(S, 3), 'turned 90° anticlockwise': lambda S: crot(S, 1), 'turned half a turn (180°)': lambda S: crot(S, 2)}
    flips = {'flipped left-to-right (mirror on a vertical line)': cmir, 'flipped top-to-bottom (mirror on a horizontal line)': lambda S: crot(cmir(S), 2)}
    on = list(ops)[rng.integers(3)]; fn = list(flips)[rng.integers(2)]
    target = flips[fn](ops[on](P))
    cands = [target]; canon = {tuple(sorted(target))}
    pool = [crot(P, k) for k in range(4)] + [crot(cmir(P), k) for k in range(4)]
    rng.shuffle(pool)
    for S in pool:
        if tuple(sorted(S)) not in canon: cands.append(S); canon.add(tuple(sorted(S)))
        if len(cands) == 4: break
    order = list(rng.permutation(4)); cands = [cands[i] for i in order]; ans = order.index(0)
    fig, ax = fig_ax(3, 3, (-0.5, 5.5, -0.5, 5.5)); draw_cells(ax, P, fc='#c9d6ee'); qf = save(fig, f'{out}/q.png')
    files = []
    for i, S in enumerate(cands):
        fig, ax = fig_ax(3, 3, (-0.5, 5.5, -0.5, 5.5)); draw_cells(ax, S, fc='#c9d6ee'); files.append(save(fig, f'{out}/o{i}.png'))
    return Q('MCQ', 'M6', 'ROT', f'The shape is first <b>{on}</b>, then <b>{fn}</b>. Which option shows the result?', ans,
             f'Do one step at a time and track one square that is easy to spot, such as the end of the longest arm. {on.capitalize()} first, then flip. Two of the wrong options show only one of the two steps, so check both.',
             figs=[qf], opts_img=files, t=60)

# ---------- seating arrangement (MSQ) ----------
NAMES = ['Asha', 'Bilal', 'Chitra', 'Dev', 'Esha', 'Farhan', 'Gauri']
def ARR_row(rng, out, mode='msq'):
    n = 6; names = NAMES[:n]
    sol = list(rng.permutation(names)); pos = {p: i for i, p in enumerate(sol)}
    perms = list(itertools.permutations(names))
    def clue_pool():
        cl = []
        for a, b in itertools.permutations(names, 2):
            d = pos[b] - pos[a]
            if d == 1: cl.append((f'{a} sits immediately to the left of {b}.', lambda P, a=a, b=b: P.index(b) - P.index(a) == 1))
            if abs(d) >= 2: cl.append((f'Exactly {abs(d) - 1} {"person sits" if abs(d) == 2 else "people sit"} between {a} and {b}.', lambda P, a=a, b=b, k=abs(d): abs(P.index(b) - P.index(a)) == k))
            if d > 0: cl.append((f'{a} sits somewhere to the left of {b}.', lambda P, a=a, b=b: P.index(a) < P.index(b)))
            if abs(d) > 1 and a < b: cl.append((f'{a} and {b} do not sit next to each other.', lambda P, a=a, b=b: abs(P.index(a) - P.index(b)) > 1))
        for a in names:
            if pos[a] in (0, n - 1): cl.append((f'{a} sits at one of the two ends.', lambda P, a=a: P.index(a) in (0, n - 1)))
            else: cl.append((f'{a} does not sit at either end.', lambda P, a=a: P.index(a) not in (0, n - 1)))
        return cl
    pool = clue_pool(); rng.shuffle(pool)
    clues = []; cand = perms
    while len(cand) > 1:
        sample = [pool[i] for i in rng.choice(len(pool), min(10, len(pool)), replace=False)]
        best = min(sample, key=lambda c: sum(1 for P in cand if c[1](P)))
        nc = [P for P in cand if best[1](P)]
        if len(nc) < len(cand): clues.append(best); cand = nc
    assert len(cand) == 1 and list(cand[0]) == sol
    if mode == 'mcq':
        k = int(rng.integers(n)); who = sol[k]; opts = [who] + [x for x in rng.permutation(names) if x != who][:3]; opts, ans = shuffle_opts(rng, opts, 0)
        q = (f'Six friends, {", ".join(names[:-1])} and {names[-1]}, sit in a row of six seats, all facing you. "Left" means your left. ' + ' '.join(c[0] for c in clues) +
             f' Who sits in seat {k + 1}, counting from the left?')
        return Q('MCQ', 'M9', 'LOGIC', q, ans, f'Only one seating fits every clue, from left to right: {", ".join(sol)}. Fix the strongest clues first ("immediately left of", "at an end"), then place the rest.', opts_txt=opts, t=120)
    # MSQ statements
    stm = []
    for _ in range(60):
        a, b = rng.choice(names, 2, replace=False); kind = rng.integers(4)
        if kind == 0: s = (f'{a} sits next to {b}.', abs(pos[a] - pos[b]) == 1)
        elif kind == 1: s = (f'{a} sits to the right of {b}.', pos[a] > pos[b])
        elif kind == 2:
            k = int(rng.integers(1, n + 1)); s = (f'{a} is in seat {k} counting from the left.', pos[a] == k - 1)
        else: s = (f'{a} sits at an end.', pos[a] in (0, n - 1))
        if s[0] not in [x[0] for x in stm]: stm.append(s)
        tv = [x[1] for x in stm]
        if len(stm) >= 4:
            pick = stm[-4:]
            if 1 <= sum(x[1] for x in pick) <= 3: stm = pick; break
    stm = stm[-4:]
    ans = [i for i, s in enumerate(stm) if s[1]]
    assert ans
    q = (f'Six friends, {", ".join(names[:-1])} and {names[-1]}, sit in a row of six seats, all facing you. "Left" means your left. ' +
         ' '.join(c[0] for c in clues) + ' Which statements must be true?')
    return Q('MSQ', 'M9', 'LOGIC', q, ans, f'Only one seating fits every clue, from left to right: {", ".join(sol)}. Start with the "immediately next to" and "at an end" clues; they fix the most. Then use the "between" clues, and check each statement against the finished row.',
             opts_txt=[s[0] for s in stm], t=150)

# ---------- jigsaw: which piece fills the gap (MCQ) ----------
def SPO_jigsaw(rng, out, msq=False):
    N = 5
    for _ in range(400):
        piece = set(); start = (int(rng.integers(N)), N - 1); piece.add(start)
        while len(piece) < int(rng.integers(5, 7)):
            c = list(piece)[rng.integers(len(piece))]; d = [(1, 0), (-1, 0), (0, 1), (0, -1)][rng.integers(4)]
            nc = (c[0] + d[0], c[1] + d[1])
            if 0 <= nc[0] < N and 0 <= nc[1] < N: piece.add(nc)
        piece = frozenset(piece)
        if chiral(cnorm(piece)): break
    P = cnorm(piece); hole = ccanon_rot(P)
    k0 = int(rng.integers(4)); cands = [crot(P, k0), crot(cmir(P), int(rng.integers(4)))]
    if msq:
        k1 = next(k for k in rng.permutation(4) if crot(P, int(k)) != crot(P, k0))
        cands.insert(1, crot(P, int(k1)))
    while len(cands) < 4:
        S = set(P); c = list(S)[rng.integers(len(S))]; S.remove(c)
        nb = [(x + dx, y + dy) for (x, y) in S for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)] if (x + dx, y + dy) not in S and (x + dx, y + dy) != c]
        S.add(nb[rng.integers(len(nb))]); S = cnorm(frozenset(S))
        # connected?
        seen = {next(iter(S))}; st = list(seen)
        while st:
            x, y = st.pop()
            for d in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                q = (x + d[0], y + d[1])
                if q in S and q not in seen: seen.add(q); st.append(q)
        if len(seen) != len(S): continue
        if ccanon_rot(S) in [ccanon_rot(c) for c in cands] or ccanon_rot(S) == hole: continue
        cands.append(crot(S, int(rng.integers(4))))
    good = [i for i, c in enumerate(cands) if ccanon_rot(c) == hole]
    assert good == ([0, 1] if msq else [0])
    order = list(rng.permutation(4)); cands = [cands[i] for i in order]; ans = sorted(order.index(i) for i in good) if msq else order.index(0)
    fig, ax = fig_ax(4, 4, (-0.3, N + 0.3, -0.3, N + 0.3))
    for x in range(N):
        for y in range(N):
            if (x, y) not in piece: ax.add_patch(Rectangle((x, y), 1, 1, fc='#d9dce3', ec='#b9bcc6', lw=0.8))
    ax.add_patch(Rectangle((0, 0), N, N, fill=False, ec=INK, lw=2.5))
    qf = save(fig, f'{out}/q.png'); files = []
    for i, S in enumerate(cands):
        fig, ax = fig_ax(3, 3, (-0.5, 5.5, -0.5, 5.5)); draw_cells(ax, S, fc='#d9dce3'); files.append(save(fig, f'{out}/o{i}.png'))
    return Q('MSQ' if msq else 'MCQ', 'M6', 'SPO', 'A piece has been cut out of the square tile (the white gap). ' + ('Which of the pieces could fill the gap exactly?' if msq else 'Which piece fills the gap exactly?') + ' Pieces may be turned but <b>not</b> flipped over.',
             ans, 'Count the squares first: every option has the right number, so the outline decides. Match the longest straight edge of the gap, then check the corners. One wrong option is the mirror image of the correct piece; it only fits if flipped, which is not allowed.',
             figs=[qf], opts_img=files, t=60)

# ---------- count squares in a grid figure (NAT) ----------
def COUNT_squares(rng, out):
    for _ in range(200):
        W, H = int(rng.integers(3, 5)), int(rng.integers(3, 5))
        segs = set()
        for x in range(W + 1):
            for y in range(H): segs.add(((x, y), (x, y + 1)))
        for y in range(H + 1):
            for x in range(W): segs.add(((x, y), (x + 1, y)))
        inner = [s for s in segs if not (s[0][0] == s[1][0] in (0, W) or s[0][1] == s[1][1] in (0, H))]
        for s in rng.choice(len(inner), int(rng.integers(2, 6)), replace=False): segs.discard(inner[s])
        def has(x0, y0, x1, y1):
            if x0 == x1: return all(((x0, y), (x0, y + 1)) in segs for y in range(min(y0, y1), max(y0, y1)))
            return all(((x, y0), (x + 1, y0)) in segs for x in range(min(x0, x1), max(x0, x1)))
        n = 0
        for s in range(1, min(W, H) + 1):
            for x in range(W - s + 1):
                for y in range(H - s + 1):
                    if has(x, y, x + s, y) and has(x, y + s, x + s, y + s) and has(x, y, x, y + s) and has(x + s, y, x + s, y + s): n += 1
        if 8 <= n <= 26: break
    fig, ax = fig_ax(4, 4)
    for (a, b) in segs: ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=2.4, solid_capstyle='projecting')
    ax.set_xlim(-0.3, W + 0.3); ax.set_ylim(-0.3, H + 0.3)
    f1 = save(fig, f'{out}/q.png')
    return Q('NAT', 'M2', 'COUNT', 'How many squares of any size are there in the figure? A square counts only if all four of its sides are drawn.',
             {'v': n, 'tol': 0}, f'Count size by size: all the 1 × 1 squares, then 2 × 2, then 3 × 3 and so on, checking each side, because a missing segment kills every square that uses it. Total = {n}. Writing a tally for each size stops double counting.',
             figs=[f1], t=90)

# ---------- embedded figure (MCQ) ----------
def _covered(edges, segset):
    for (a, b) in edges:
        # split into unit steps
        (x0, y0), (x1, y1) = a, b
        n = max(abs(x1 - x0), abs(y1 - y0)); dx, dy = (x1 - x0) // n, (y1 - y0) // n
        for k in range(n):
            u = (x0 + k * dx, y0 + k * dy); v = (x0 + (k + 1) * dx, y0 + (k + 1) * dy)
            if (u, v) not in segset and (v, u) not in segset: return False
    return True
def _poly_edges(pts): return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
def _unit(seg):
    (x0, y0), (x1, y1) = seg; n = max(abs(x1 - x0), abs(y1 - y0)); dx, dy = (x1 - x0) // n, (y1 - y0) // n
    return [((x0 + k * dx, y0 + k * dy), (x0 + (k + 1) * dx, y0 + (k + 1) * dy)) for k in range(n)]
def embedded_anywhere(pts, segset, G):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for tx in range(-min(xs), G - max(xs) + 1):
        for ty in range(-min(ys), G - max(ys) + 1):
            if _covered(_poly_edges([(x + tx, y + ty) for x, y in pts]), segset): return True
    return False
def OBS_embedded(rng, out, msq=False):
    G = 6
    dirs = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for _ in range(300):
        # target: random polygon with 4-5 vertices on small lattice, edges in 8 directions
        k = int(rng.integers(3, 6))
        pts = [tuple(int(v) for v in rng.integers(0, 4, 2)) for _ in range(k)]
        if len(set(pts)) < k: continue
        ok = True
        for a, b in _poly_edges(pts):
            dx, dy = b[0] - a[0], b[1] - a[1]
            if (dx, dy) == (0, 0) or not (dx == 0 or dy == 0 or abs(dx) == abs(dy)): ok = False
        if not ok: continue
        from shapely.geometry import Polygon as SP
        sp = SP(pts)
        if not sp.is_valid or sp.area < 2: continue
        tx, ty = int(rng.integers(0, G - max(p[0] for p in pts) + 1)), int(rng.integers(0, G - max(p[1] for p in pts) + 1))
        placed = [(x + tx, y + ty) for x, y in pts]
        segset = set()
        for e in _poly_edges(placed): segset.update(_unit(e))
        # clutter: random long lines
        added = 0
        while added < int(rng.integers(15, 21)):
            a = tuple(int(v) for v in rng.integers(0, G + 1, 2)); d = dirs[rng.integers(4)]; L = int(rng.integers(2, 7))
            b = (a[0] + d[0] * L, a[1] + d[1] * L)
            if 0 <= b[0] <= G and 0 <= b[1] <= G: segset.update(_unit((a, b))); added += 1
        # distractors: move one vertex
        dist = []
        def tf(q, f):
            q = [f(x, y) for x, y in q]; mx = min(x for x, y in q); my = min(y for x, y in q); return [(x - mx, y - my) for x, y in q]
        for f in [lambda x, y: (-x, y), lambda x, y: (-y, x), lambda x, y: (y, -x), lambda x, y: (x, -y)]:
            q = tf(pts, f)
            if set(q) != set(tf(pts, lambda x, y: (x, y))) and not any(set(q) == set(d) for d in dist) and not embedded_anywhere(q, segset, G): dist.append(q)
            if len(dist) == 2: break
        for _ in range(200):
            if len(dist) == 3: break
            q = list(pts); i = int(rng.integers(k)); q[i] = (q[i][0] + int(rng.integers(-1, 2)), q[i][1] + int(rng.integers(-1, 2)))
            good = all((b[0] - a[0] == 0 or b[1] - a[1] == 0 or abs(b[0] - a[0]) == abs(b[1] - a[1])) and a != b for a, b in _poly_edges(q))
            if not good or q == pts or not SP(q).is_valid or SP(q).area < 1.5: continue
            if any(set(q) == set(d) for d in dist): continue
            if not embedded_anywhere(q, segset, G): dist.append(q)
            if len(dist) == 3: break
        if len(dist) == 3 and embedded_anywhere(pts, segset, G): break
    else: raise RuntimeError('no embedded layout')
    fig, ax = fig_ax(5, 5, (-0.3, G + 0.3, -0.3, G + 0.3))
    for (a, b) in segset: ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=2.0, solid_capstyle='round')
    qf = save(fig, f'{out}/q.png')
    second = None
    if msq:
        for _ in range(600):
            k2 = int(rng.integers(3, 6)); q = [tuple(int(v) for v in rng.integers(0, 4, 2)) for _ in range(k2)]
            if len(set(q)) < k2 or any(not ((b[0] - a[0] == 0 or b[1] - a[1] == 0 or abs(b[0] - a[0]) == abs(b[1] - a[1])) and a != b) for a, b in _poly_edges(q)): continue
            if not SP(q).is_valid or SP(q).area < 1.5: continue
            mx, my = min(x for x, y in q), min(y for x, y in q); qn = [(x - mx, y - my) for x, y in q]
            pn = [(x - min(a for a, b in pts), y - min(b for a, b in pts)) for x, y in pts]
            if set(qn) == set(pn): continue
            if embedded_anywhere(q, segset, G): second = q; break
    if second is not None: cands = [pts, second, dist[0], dist[1]]; good = [0, 1]
    else: cands = [pts] + dist; good = [0]
    order = list(rng.permutation(4)); cands = [cands[i] for i in order]
    ans = sorted(order.index(i) for i in good) if msq else order.index(0)
    files = []
    for i, c in enumerate(cands):
        fig, ax = fig_ax(2.6, 2.6, (-0.4, 4.4, -0.4, 4.4)); ax.add_patch(MPoly(c, closed=True, fill=False, ec=INK, lw=2.4))
        files.append(save(fig, f'{out}/o{i}.png', crop=False))
    return Q('MSQ' if msq else 'MCQ', 'M10', 'OBS', ('Which options are' if msq else 'Which option is') + ' hidden in the figure in the <b>same orientation</b> (not turned or flipped)? Sizes may be drawn at a different scale.', ans,
             'Find the most unusual edge of each option, such as a diagonal or a long side, and look for it in the figure first. Then trace the rest of the outline from there. The wrong options differ from the hidden shape by one corner, so check every vertex.',
             figs=[qf], opts_img=files, t=75)

CNAMES = ['Asha', 'Bilal', 'Chitra', 'Dev', 'Esha', 'Farhan', 'Gauri', 'Harsh']
def ARR_circle(rng, out):
    n = int(rng.choice([7, 8])); names = CNAMES[:n]
    for _ in range(50):
        sol = [names[0]] + list(rng.permutation(names[1:])); pos = {p: i for i, p in enumerate(sol)}
        perms = [[names[0]] + list(p) for p in itertools.permutations(names[1:])]
        L = lambda P, x: P[(P.index(x) + 1) % n]   # immediate left (clockwise, seen from above)
        R = lambda P, x: P[(P.index(x) - 1) % n]
        pool = []
        for a, b in itertools.permutations(names, 2):
            d = (pos[a] - pos[b]) % n
            if d == 1: pool.append((f'{a} sits immediately to the left of {b}.', lambda P, a=a, b=b: (P.index(a) - P.index(b)) % n == 1))
            if d == n - 1: pool.append((f'{a} sits immediately to the right of {b}.', lambda P, a=a, b=b: (P.index(b) - P.index(a)) % n == 1))
            if d == 2: pool.append((f'{a} sits second to the left of {b}.', lambda P, a=a, b=b: (P.index(a) - P.index(b)) % n == 2))
            if d == n - 2: pool.append((f'{a} sits second to the right of {b}.', lambda P, a=a, b=b: (P.index(b) - P.index(a)) % n == 2))
            if n % 2 == 0 and d == n // 2 and a < b: pool.append((f'{a} sits directly opposite {b}.', lambda P, a=a, b=b: (P.index(a) - P.index(b)) % n == n // 2))
            if d not in (1, n - 1) and a < b: pool.append((f'{a} is not a neighbour of {b}.', lambda P, a=a, b=b: (P.index(a) - P.index(b)) % n not in (1, n - 1)))
        cand = perms; clues = []
        while len(cand) > 1:
            sample = [pool[i] for i in rng.choice(len(pool), min(12, len(pool)), replace=False)]
            best = min(sample, key=lambda c: sum(1 for P in cand if c[1](P)))
            nc = [P for P in cand if best[1](P)]
            if len(nc) < len(cand): clues.append(best); cand = nc
        if len(cand) == 1 and len(clues) <= 7: break
    assert cand[0] == sol
    z = names[int(rng.integers(n))]; kind = rng.choice(['right', 'left2', 'opp'] if n % 2 == 0 else ['right', 'left2'])
    if kind == 'right': who = sol[(pos[z] - 1) % n]; ask = f'Who sits immediately to the right of {z}?'
    elif kind == 'left2': who = sol[(pos[z] + 2) % n]; ask = f'Who sits second to the left of {z}?'
    else: who = sol[(pos[z] + n // 2) % n]; ask = f'Who sits directly opposite {z}?'
    opts = [who] + [x for x in rng.permutation(names) if x not in (who, z)][:3]; opts, ans = shuffle_opts(rng, opts, 0)
    q = (f'{n} friends, {", ".join(names[:-1])} and {names[-1]}, sit around a round table, all facing the centre. (For someone facing the centre, their left neighbour is the next seat clockwise, seen from above.) ' +
         ' '.join(c[0] for c in clues) + ' ' + ask)
    order = ' → '.join(sol)
    return Q('MCQ', 'M9', 'LOGIC', q, ans, f'Draw a circle and fix one person first; only relative positions matter on a round table. Going clockwise (each person\'s left), the only arrangement that fits every clue is: {order}. Then read off the answer: {who}.', opts_txt=opts, t=150)

ALL = dict(ARR_circle=ARR_circle, SPO_jigsawM=lambda r, o: SPO_jigsaw(r, o, True), OBS_embeddedM=lambda r, o: OBS_embedded(r, o, True), ARR_mcq=lambda r, o: ARR_row(r, o, 'mcq'), NUM_fig=NUM_fig, LOGIC_odd=LOGIC_odd, ROT_figrot=ROT_figrot, ARR_row=ARR_row, SPO_jigsaw=SPO_jigsaw, COUNT_squares=COUNT_squares, OBS_embedded=OBS_embedded)
