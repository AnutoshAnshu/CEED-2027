"""CEED-style generators (Dec 2026 quality pass).

Each generator copies a question type that appeared in a real 2021-2026 CEED paper and computes its key:
  FONT_same / FONT_sameM  same-typeface matching (2020 Q36, 2025 Q19, 2026 Q22)
  FONT_count              characters set in a different typeface (2021 Q6, 2025 Q1)
  MONO_len                line length in a monospaced font (2025 Q8)
  PAIRS_count             complete left/right pairs among rotated soles (2025 Q4, 2024 Q5)
  GRID_warp               pattern on a uniformly distorted grid (2026 Q27, 2022 Q37)
  OVERLAY_flip            transparent sheets turned over and overlaid (2026 Q21, 2020 Q9/Q17)
  GESTALT_order           sequence of gestalt principles (2026 Q44)
  LADDER_min              fewest throws of a special die (2026 Q8)
  CUBE_cut                volume of a piece cut from a cube by a plane (2026 Q7)
  SERIES_fig              figure series with three rules at once (PAT, every year)
  ORDER_* / MATCH_*       ordering and matching items from checked fact tables (ENV, every year)
"""
import os, math, itertools, numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
from shapely import affinity
from g_common import *

WF = 'C:/Windows/Fonts/'
def _f(name):
    return name if name.startswith('/') or ':' in name else (WF + name if os.path.exists(WF + name) else os.path.join(FD, name))

# ---------------------------------------------------------------- typefaces
# Clusters of look-alike typefaces. Pairs that are near-clones (Palatino/Book Antiqua) are never put together.
CLUSTERS = {
    'grotesque sans': ['arial.ttf', 'Inter.ttf', 'WorkSans.ttf', 'SpaceGrotesk.ttf', 'bahnschrift.ttf'],
    'humanist sans': ['segoeui.ttf', 'calibri.ttf', 'Candara.ttf', 'corbel.ttf', 'trebuc.ttf', 'LSANS.TTF', 'verdana.ttf', 'tahoma.ttf'],
    'geometric sans': ['Poppins.ttf', 'Montserrat.ttf', 'Jost.ttf', 'JosefinSans.ttf', 'GOTHIC.TTF'],
    'serif': ['georgia.ttf', 'times.ttf', 'constan.ttf', 'pala.ttf', 'BOOKOS.TTF', 'CENTURY.TTF', 'Lora.ttf', 'EBGaramond.ttf', 'BELL.TTF'],
}
NAMES = {'arial.ttf': 'Arial', 'Inter.ttf': 'Inter', 'WorkSans.ttf': 'Work Sans', 'SpaceGrotesk.ttf': 'Space Grotesk', 'bahnschrift.ttf': 'Bahnschrift',
         'segoeui.ttf': 'Segoe UI', 'calibri.ttf': 'Calibri', 'Candara.ttf': 'Candara', 'corbel.ttf': 'Corbel', 'trebuc.ttf': 'Trebuchet MS', 'LSANS.TTF': 'Lucida Sans',
         'verdana.ttf': 'Verdana', 'tahoma.ttf': 'Tahoma', 'Poppins.ttf': 'Poppins', 'Montserrat.ttf': 'Montserrat', 'Jost.ttf': 'Jost', 'JosefinSans.ttf': 'Josefin Sans',
         'GOTHIC.TTF': 'Century Gothic', 'georgia.ttf': 'Georgia', 'times.ttf': 'Times New Roman', 'constan.ttf': 'Constantia', 'pala.ttf': 'Palatino Linotype',
         'BOOKOS.TTF': 'Bookman Old Style', 'CENTURY.TTF': 'Century', 'Lora.ttf': 'Lora', 'LibreBaskerville.ttf': 'Libre Baskerville', 'EBGaramond.ttf': 'EB Garamond', 'BELL.TTF': 'Bell MT'}
WORDS = ['Gateway', 'Rangoli', 'Quality', 'Typography', 'Gujarat', 'Kathak', 'Mystery', 'Gauge', 'Jewellery', 'Agrarian', 'Quartz', 'Geometry',
         'Raga', 'Yatra', 'Origami', 'Tangram', 'Sketchbook', 'Bengaluru', 'Kolam', 'Figurative', 'Rhythm', 'Jigsaw', 'Kaleidoscope', 'Algorithm', 'Gravity']

def font(name, size):
    f = ImageFont.truetype(_f(name), size)
    try: f.set_variation_by_name('Regular')
    except Exception: pass
    return f

def text_img(path, txt, fname, size=78, pad=24, w=None, h=None):
    f = font(fname, size)
    x0, y0, x1, y1 = f.getbbox(txt)
    W = w or (x1 - x0 + 2 * pad); H = h or (y1 - y0 + 2 * pad)
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    d.text(((W - (x1 - x0)) / 2 - x0, (H - (y1 - y0)) / 2 - y0), txt, font=f, fill=INK)
    im.save(path); return os.path.basename(path)

def _glyph_arr(fname, ch, capH=120):
    """Glyph normalised to a common cap height, as a binary array (to check two fonts really differ)."""
    s = 160; f = font(fname, s); hb = f.getbbox('H'); scale = capH / (hb[3] - hb[1]); f = font(fname, max(8, round(s * scale)))
    im = Image.new('L', (260, 260), 0); d = ImageDraw.Draw(im); bb = f.getbbox(ch)
    d.text((130 - (bb[0] + bb[2]) / 2, 130 - (bb[1] + bb[3]) / 2), ch, font=f, fill=255)
    return np.asarray(im) > 128

def _differs(fa, fb, ch, thr=0.14):
    a, b = _glyph_arr(fa, ch), _glyph_arr(fb, ch)
    return np.logical_xor(a, b).sum() / max(1, np.logical_or(a, b).sum()) > thr

def FONT_same(rng, out, msq=False):
    cl = list(CLUSTERS)[rng.integers(len(CLUSTERS))]; fonts = list(CLUSTERS[cl])
    rng.shuffle(fonts); T = fonts[0]; others = fonts[1:4]
    words = list(rng.choice(WORDS, 5, replace=False))
    fig = text_img(f'{out}/fig.png', words[0], T, 96)
    if msq:
        k = int(rng.integers(1, 3)) + (1 if rng.random() < 0.25 else 0)   # 1-3 correct
        fs = [T] * k + others[:4 - k]
    else: fs = [T] + others
    order = list(rng.permutation(4)); fs = [fs[i] for i in order]
    opts = [text_img(f'{out}/o{i}.png', words[i + 1], fs[i], 78, w=640, h=150) for i in range(4)]
    ans = [i for i in range(4) if fs[i] == T]
    who = '; '.join(f'{LETTERS[i]} {NAMES[fs[i]]}' for i in range(4))
    exp = (f'The figure is set in {NAMES[T]}. Option typefaces: {who}. All four are {cl} faces, so compare letter by letter, not the overall feel: '
           'the tail of g and y, the leg of R and K, the bowl of a, the terminals of t and r, and whether the round letters are true circles. '
           'Pick the letters the words share first.')
    if msq:
        return Q('MSQ', 'typo', 'TYPO', 'Which options are set in the <b>same typeface</b> as the word in the figure? (Size does not matter.)', ans, exp, [fig], opts_img=opts, t=75)
    return Q('MCQ', 'typo', 'TYPO', 'Which option is set in the <b>same typeface</b> as the word in the figure? (Size does not matter.)', ans[0], exp, [fig], opts_img=opts, t=55)
def FONT_sameM(rng, out): return FONT_same(rng, out, msq=True)

def FONT_count(rng, out):
    for _ in range(60):
        cl = list(CLUSTERS)[rng.integers(len(CLUSTERS))]; fonts = list(CLUSTERS[cl]); rng.shuffle(fonts); T, D = fonts[0], fonts[1]
        pool = list('0123456789') if rng.random() < 0.5 else list('abdefghkmnrtyGJQRS')
        chars = pool if len(pool) == 10 else list(rng.choice(pool, 12, replace=False))
        diff = [c for c in chars if _differs(T, D, c)]
        if len(diff) < 5: continue
        k = int(rng.integers(2, 6)); odd = set(rng.choice(diff, k, replace=False).tolist()); break
    else: raise RuntimeError('no font pair')
    capH = 92; tiles = []
    for c in chars:
        fn = D if c in odd else T; s = 140; f = font(fn, s); hb = f.getbbox('H'); f = font(fn, max(8, round(s * capH / (hb[3] - hb[1]))))
        im = Image.new('RGB', (120, 170), 'white'); d = ImageDraw.Draw(im); bb = f.getbbox(c); base = 128
        d.text((60 - (bb[0] + bb[2]) / 2, base - f.getbbox('H')[3]), c, font=f, fill=INK); tiles.append(im)
    W = 120 * len(chars); sheet = Image.new('RGB', (W + 40, 210), 'white')
    for i, im in enumerate(tiles): sheet.paste(im, (20 + 120 * i, 20))
    sheet.save(f'{out}/fig.png')
    kind = 'digits' if chars[0] == '0' else 'characters'
    return Q('NAT', 'typo', 'TYPO', f'All but a few of the {len(chars)} {kind} in the figure are set in one typeface. The rest are set in a different but similar typeface, scaled to the same height. How many {kind} are in the different typeface?',
             dict(v=k, tol=0), f'Most {kind} are in {NAMES[T]}; the odd ones out ({", ".join(sorted(odd))}) are in {NAMES[D]}, so the answer is {k}. '
             'Do not judge by size or blackness alone: compare stroke endings (flat or angled cuts), the shape of curves where they meet straight stems, apertures (how open c, e, 2, 3, 5 are) and the angle of diagonals.',
             ['fig.png'], t=90)

MONO_LINES = ['Form follows function.', 'Less is more; more is a bore.', 'Good design is honest.', 'Weniger, aber besser!', 'Design is how it works.',
              'Make it simple, but significant.', 'God is in the details.', 'Have nothing you do not know to be useful.', 'Ornament is crime?', 'Small is beautiful.',
              'Think with your hands.', 'Every line has a purpose.', 'Space is a material too.', 'Measure twice, cut once.']
def MONO_len(rng, out):
    a, b = rng.choice(len(MONO_LINES), 2, replace=False); l1, l2 = MONO_LINES[a], MONO_LINES[b]
    w = float(rng.choice([1.5, 2.0, 2.4, 2.5, 3.0])); L1 = w * len(l1)
    scale = float(rng.choice([1, 1, 1.5, 2, 0.5]))
    fam = 'consola.ttf' if rng.random() < 0.6 else 'cour.ttf'; f = font(fam, 44)
    im = Image.new('RGB', (1500, 190), 'white'); d = ImageDraw.Draw(im)
    d.text((30, 20), 'Line 1:', font=font('Inter.ttf', 26), fill=GREY); d.text((140, 14), l1, font=f, fill=INK)
    d.text((30, 110), 'Line 2:', font=font('Inter.ttf', 26), fill=GREY); d.text((140, 104), l2, font=f, fill=INK)
    im.save(f'{out}/fig.png'); autocrop(f'{out}/fig.png')
    ans = round(w * len(l2) * scale, 2)
    sz = '' if scale == 1 else (f' Line 2 is then printed at {scale:g} times the font size of line 1.' if scale > 1 else ' Line 2 is then printed at half the font size of line 1.')
    return Q('NAT', 'typo', 'TYPO', f'Both lines are set in the same <b>monospaced</b> typeface, in which every character, including each space and punctuation mark, takes the same width. '
             f'Line 1, as printed, measures {L1:g} mm from the left edge of its first character to the right edge of its last.{sz} How long, in mm, is line 2?',
             dict(v=ans, tol=0.5), f'Line 1 has {len(l1)} characters (spaces and punctuation included), so each is {L1:g} ÷ {len(l1)} = {w:g} mm wide. Line 2 has {len(l2)} characters'
             + (f', so it measures {len(l2)} × {w:g} = {ans:g} mm.' if scale == 1 else f': {len(l2)} × {w:g} × {scale:g} = {ans:g} mm, because width scales with font size.')
             + ' The usual slip is forgetting the spaces or the final full stop.', ['fig.png'], t=80)

# ---------------------------------------------------------------- pairs of soles
def _sole(style):
    """Left-foot sole outline (toe at +y, big toe on the +x side, arch cut in on the +x side)."""
    from scipy.interpolate import splprep, splev
    P = [(0.0, -1.0), (-0.26, -0.9), (-0.31, -0.55), (-0.33, -0.1), (-0.38, 0.35), (-0.39, 0.62), (-0.31, 0.85), (-0.12, 0.98),
         (0.12, 1.06), (0.3, 1.0), (0.4, 0.72), (0.34, 0.38), (0.16, 0.05), (0.15, -0.35), (0.25, -0.7), (0.2, -0.92)]
    if style == 'pointed': P[8] = (0.1, 1.2); P[7] = (-0.1, 1.05)
    P = np.array(P + [P[0]]); tck, _ = splprep([P[:, 0], P[:, 1]], s=0, per=True)
    x, y = splev(np.linspace(0, 1, 140), tck)
    return Polygon(np.c_[x, y]).buffer(0)

def _deco_geoms(deco):
    """Design marks in the left sole's own frame: list of (kind, coords)."""
    k = 0.85
    if deco == 'stripes': return [('line', [(-0.3 * k, y * k), (0.33 * k, y * k)]) for y in (0.42, 0.56)]
    if deco == 'heel': return [('disc', (-0.04 * k, -0.68 * k, 0.2 * k))]
    if deco == 'dot': return [('ring', (-0.1 * k, 0.5 * k, 0.09 * k)), ('ring', (0.12 * k, 0.55 * k, 0.09 * k))]
    return []

def _tf_pt(p, mirror, ang, cx, cy):
    x, y = p; x = -x if mirror else x; c, s = math.cos(ang), math.sin(ang)
    return (x * c - y * s + cx, x * s + y * c + cy)

def PAIRS_count(rng, out):
    styles = ['plain', 'stripes', 'heel', 'dot']
    chosen = [styles[i] for i in rng.choice(len(styles), 3, replace=False)]
    items = []; total = 0; counts = []
    for deco in chosen:
        L, Rn = int(rng.integers(1, 5)), int(rng.integers(1, 5))
        if L == Rn and rng.random() < 0.6: Rn = max(1, Rn - 1) if Rn > 1 else 2
        total += min(L, Rn); counts.append((deco, L, Rn)); items += [(deco, 'L')] * L + [(deco, 'R')] * Rn
    rng.shuffle(items)
    fig, ax = fig_ax(9, 7, (0, 9, 0, 7)); placed = []
    for deco, side in items:
        base = affinity.scale(_sole('pointed' if deco == 'heel' else 'round'), 0.85, 0.85, origin=(0, 0))
        for _ in range(600):
            ang = float(rng.uniform(0, 2 * math.pi)); cx, cy = float(rng.uniform(0.9, 8.1)), float(rng.uniform(0.9, 6.1))
            g = Polygon([_tf_pt(p, side == 'R', ang, cx, cy) for p in base.exterior.coords])
            if all(g.distance(p) > 0.12 for p in placed) and g.bounds[0] > 0.1 and g.bounds[2] < 8.9 and g.bounds[1] > 0.1 and g.bounds[3] < 6.9: break
        else: raise RuntimeError('no room')
        placed.append(g); xs, ys = g.exterior.xy
        ax.fill(xs, ys, fc='#f3f1ec', ec=INK, lw=1.6)
        for kind, geo in _deco_geoms(deco):
            if kind == 'line':
                P = [_tf_pt(p, side == 'R', ang, cx, cy) for p in geo]; ax.plot(*zip(*P), color=INK, lw=3.2, solid_capstyle='butt')
            else:
                x, y, r = geo; c = _tf_pt((x, y), side == 'R', ang, cx, cy)
                ax.add_patch(plt.Circle(c, r, fc='#5a5a5a' if kind == 'disc' else 'none', ec='none' if kind == 'disc' else INK, lw=2.2))
    save(fig, f'{out}/fig.png')
    names = {'plain': 'plain', 'stripes': 'striped', 'heel': 'pointed toe with heel mark', 'dot': 'ring at the toe'}
    detail = '; '.join(f'{names[d]}: {L} left, {Rn} right, so {min(L, Rn)}' for d, L, Rn in counts)
    return Q('NAT', 'obs', 'OBS', 'The figure shows shoe soles seen from above, scattered and turned at random. There are three designs. '
             'A <b>complete pair</b> is one left and one right sole of the same design. How many complete pairs can be made?',
             dict(v=total, tol=0), 'Work design by design. For each sole, find the toe end and the side the big toe is on (the longer side of the slanted toe line), then turn it upright in your head: '
             f'big toe on the right means a left sole. {detail}. Total = {total}. Turning a sole never changes left into right; only a mirror image would.', ['fig.png'], t=110)

# ---------------------------------------------------------------- distorted grid
def _warp(kind, rng):
    if kind == 'quad':
        P = np.array([[0, 0], [4, 0], [4, 4], [0, 4]], float) + rng.uniform(-0.9, 0.9, (4, 2)); P[1, 0] += 1.2; P[2] += [0.8, 0.6]
        def f(u, v):
            a, b = u / 4, v / 4
            return (1 - a) * (1 - b) * P[0] + a * (1 - b) * P[1] + a * b * P[2] + (1 - a) * b * P[3]
    elif kind == 'fan':
        th0, th1 = math.radians(rng.uniform(20, 40)), math.radians(rng.uniform(140, 160)); r0, r1 = 1.6, 4.6
        def f(u, v):
            th = th1 + (th0 - th1) * u / 4; r = r0 + (r1 - r0) * v / 4
            return np.array([r * math.cos(th), r * math.sin(th)])
    else:
        A = rng.uniform(0.25, 0.4)
        def f(u, v): return np.array([u + A * math.sin(v * 1.3), v + A * math.sin(u * 1.4) + 0.12 * u])
    return f

def _draw_grid(ax, f, cells, diag, n=4, lw=1.1, corners=True):
    for i in range(n + 1):
        s = np.linspace(0, n, 40)
        a = np.array([f(i, t) for t in s]); b = np.array([f(t, i) for t in s])
        ax.plot(a[:, 0], a[:, 1], color=INK, lw=lw * (1.8 if i in (0, n) else 1)); ax.plot(b[:, 0], b[:, 1], color=INK, lw=lw * (1.8 if i in (0, n) else 1))
    for (x, y) in cells:
        s = np.linspace(0, 1, 12)
        edge = [f(x + t, y) for t in s] + [f(x + 1, y + t) for t in s] + [f(x + 1 - t, y + 1) for t in s] + [f(x, y + 1 - t) for t in s]
        e = np.array(edge); ax.fill(e[:, 0], e[:, 1], fc='#2b2b2b', ec='none')
    for (x, y, k) in diag:
        s = np.linspace(0, 1, 20)
        e = np.array([f(x + t, y + t) for t in s]) if k == 0 else np.array([f(x + t, y + 1 - t) for t in s])
        ax.plot(e[:, 0], e[:, 1], color=RED, lw=3)
    pts = np.array([f(u, v) for u in np.linspace(0, n, 9) for v in np.linspace(0, n, 9)])
    ax.set_xlim(pts[:, 0].min() - 0.8, pts[:, 0].max() + 0.8); ax.set_ylim(pts[:, 1].min() - 0.8, pts[:, 1].max() + 0.8)
    if corners:
        for lab, (u, v) in zip('ABCD', [(0, 0), (n, 0), (n, n), (0, n)]):
            p = np.array(f(u, v)); c = np.array(f(n / 2, n / 2)); d = p - c; d = d / (np.linalg.norm(d) + 1e-9)
            ax.text(*(p + d * 0.45), lab, ha='center', va='center', fontsize=17, fontweight='bold', color=BLUE)

def GRID_warp(rng, out):
    n = 4
    for _ in range(200):
        cells = {tuple(c) for c in rng.integers(0, n, (int(rng.integers(4, 6)), 2))}
        if len(cells) < 4: continue
        diag = {(int(rng.integers(0, n)), int(rng.integers(0, n)), int(rng.integers(0, 2)))}
        if any((d[0], d[1]) in cells for d in diag): continue
        mir = {(n - 1 - x, y) for x, y in cells}; rot = {(n - 1 - y, x) for x, y in cells}
        shift = set(cells); c0 = sorted(cells)[int(rng.integers(len(cells)))]; shift.discard(c0)
        cand = [(c0[0] + dx, c0[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        cand = [c for c in cand if 0 <= c[0] < n and 0 <= c[1] < n and c not in cells]
        if not cand or mir == cells or rot == cells: continue
        shift.add(cand[int(rng.integers(len(cand)))])
        mdiag = {(n - 1 - x, y, 1 - k) for x, y, k in diag}
        break
    kind = ['quad', 'fan', 'wave'][int(rng.integers(3))]; f = _warp(kind, rng); sq = lambda u, v: np.array([u, v], float)
    fig, ax = fig_ax(5, 5); _draw_grid(ax, sq, cells, diag); save(fig, f'{out}/fig1.png')
    fig, ax = fig_ax(5, 5); _draw_grid(ax, f, set(), set()); save(fig, f'{out}/fig2.png')
    variants = [(cells, diag), (mir, mdiag), (shift, diag), (cells, {(x, y, 1 - k) for x, y, k in diag})]
    ans = 0; order = list(rng.permutation(4)); variants = [variants[i] for i in order]; ans = order.index(0)
    opts = []
    for i, (c, dg) in enumerate(variants):
        fig, ax = fig_ax(5, 5); _draw_grid(ax, f, c, dg); opts.append(save(fig, f'{out}/o{i}.png'))
    return Q('MCQ', 'spatial', 'SPO', 'Figure 1 shows a pattern on a square grid. The grid is then stretched, without tearing or folding, into the shape in Figure 2; '
             'corners A, B, C and D stay matched and every cell becomes the matching cell of the stretched grid. Which option shows the pattern on the stretched grid?',
             ans, 'Label each cell by its column from A towards B and its row from A towards D, then find the same column and row on the stretched grid; ignore the new shape of the cells. '
             'Of the wrong options, one mirrors the pattern left to right, one moves a single filled cell to its neighbour, and one keeps the cells but turns the red diagonal the other way.',
             ['fig1.png', 'fig2.png'], figcaps=['Figure 1', 'Figure 2'], opts_img=opts, t=75)

# ---------------------------------------------------------------- overlay of transparent sheets
def _sheet(ax, cells, strokes, color_cells='#2b2b2b'):
    ax.add_patch(plt.Rectangle((0, 0), 4, 4, fc='none', ec=INK, lw=2))
    for i in range(1, 4):
        ax.plot([i, i], [0, 4], color='#d0d0d0', lw=0.8); ax.plot([0, 4], [i, i], color='#d0d0d0', lw=0.8)
    for x, y in cells: ax.add_patch(plt.Rectangle((x + 0.18, y + 0.18), 0.64, 0.64, fc=color_cells, ec='none'))
    for (x, y, k) in strokes:
        if k == 0: ax.plot([x, x + 1], [y, y + 1], color=RED, lw=3.2)
        elif k == 1: ax.plot([x, x + 1], [y + 1, y], color=RED, lw=3.2)
        else: ax.add_patch(plt.Circle((x + 0.5, y + 0.5), 0.3, fc='none', ec=BLUE, lw=3))
def _tf(mode, x, y, k=None):
    if mode == 'flipLR': return (3 - x, y, {0: 1, 1: 0}.get(k, k))
    if mode == 'flipTB': return (x, 3 - y, {0: 1, 1: 0}.get(k, k))
    if mode == 'rot180': return (3 - x, 3 - y, k)
    if mode == 'rot90': return (3 - y, x, {0: 1, 1: 0}.get(k, k))
    return (x, y, k)

def OVERLAY_flip(rng, out):
    for _ in range(300):
        A = {tuple(c) for c in rng.integers(0, 4, (5, 2))}
        B = {(int(x), int(y), int(k)) for x, y, k in zip(rng.integers(0, 4, 5), rng.integers(0, 4, 5), rng.integers(0, 3, 5))}
        if len(A) < 4 or len(B) < 4 or len({(x, y) for x, y, _ in B}) < len(B): continue
        modes = ['flipLR', 'none', 'flipTB', 'rot180', 'rot90']
        res = {m: frozenset(_tf(m, *b) for b in B) for m in modes}
        if len(set(res.values())) < 5: continue
        break
    true_mode = 'flipLR'
    fig, ax = fig_ax(4, 4); _sheet(ax, A, []); ax.text(2, -0.45, 'Sheet 1', ha='center', fontsize=15); save(fig, f'{out}/fig1.png')
    fig, ax = fig_ax(4, 4); _sheet(ax, [], B); ax.text(2, -0.45, 'Sheet 2', ha='center', fontsize=15); save(fig, f'{out}/fig2.png')
    dmodes = [m for m in ['none', 'flipTB', 'rot180', 'rot90'] if res[m] != res[true_mode]]; dmodes = list(rng.permutation(dmodes))[:3]
    ms = [true_mode] + dmodes; order = list(rng.permutation(4)); ms = [ms[i] for i in order]; ans = order.index(0)
    opts = []
    for i, m in enumerate(ms):
        fig, ax = fig_ax(4, 4); _sheet(ax, A, res[m]); opts.append(save(fig, f'{out}/o{i}.png'))
    names = {'none': 'Sheet 2 laid on without turning it over', 'flipTB': 'Sheet 2 turned over top-to-bottom instead of left-to-right', 'rot180': 'Sheet 2 turned round by 180° (not over)', 'rot90': 'Sheet 2 turned by 90°'}
    return Q('MCQ', 'spatial', 'VIEW', 'Both sheets are transparent and printed on one side. Sheet 2 is <b>turned over like the page of a book</b> (its left edge goes to the right) and then laid exactly on Sheet 1. '
             'Which option shows what you see from above?', ans,
             'Turning a sheet over like a page mirrors it left to right: each mark moves to the mirror column in the same row, and a diagonal changes direction (/ becomes \\). Circles stay circles. '
             'Then lay the result on Sheet 1 without moving Sheet 1. The wrong options show: ' + '; '.join(names[m] for m in dmodes) + '.',
             ['fig1.png', 'fig2.png'], opts_img=opts, t=75)

# ---------------------------------------------------------------- gestalt sequence
def _panel(ax, kind, rng):
    ax.add_patch(plt.Rectangle((0, 0), 6, 6, fc='white', ec=INK, lw=1.5))
    if kind == 'proximity':
        for c in range(6):
            x = 0.9 + c * 0.75 + (c // 2) * 0.55
            for r in range(5): ax.add_patch(plt.Circle((x, 1 + r * 1.0), 0.18, fc=INK))
    elif kind == 'similarity':
        for r in range(5):
            for c in range(5):
                if r % 2: ax.add_patch(plt.Rectangle((0.82 + c * 1.1, 0.82 + r * 1.1), 0.36, 0.36, fc=INK))
                else: ax.add_patch(plt.Circle((1 + c * 1.1, 1 + r * 1.1), 0.2, fc='white', ec=INK, lw=2))
    elif kind == 'closure':
        for a0 in (20, 110, 200, 290):
            th = np.radians(np.linspace(a0, a0 + 55, 30)); ax.plot(3 + 2.1 * np.cos(th), 3 + 2.1 * np.sin(th), color=INK, lw=4)
    elif kind == 'continuity':
        t = np.linspace(0.6, 5.4, 22)
        ax.scatter(t, 3 + 1.8 * np.sin((t - 0.6) / 4.8 * np.pi * 1.0 - 0.0) * 0.9 - 0.4, s=30, c=INK)
        ax.scatter(t, 1.0 + (t - 0.6) / 4.8 * 4.0, s=30, c=INK)
    elif kind == 'common region':
        for g in range(3):
            ax.add_patch(matplotlib.patches.FancyBboxPatch((0.55 + g * 1.75, 2.2), 1.45, 1.6, boxstyle='round,pad=0.05,rounding_size=0.5', fc='#ececec', ec=INK, lw=1.5))
        for c in range(6):
            ax.add_patch(plt.Circle((0.95 + c * 0.88, 3), 0.18, fc=INK))
    ax.set_xlim(-0.1, 6.1); ax.set_ylim(-0.1, 6.1)
GESTALT = ['proximity', 'similarity', 'closure', 'continuity', 'common region']
def GESTALT_order(rng, out):
    ks = list(rng.choice(GESTALT, 4, replace=False))
    fig = plt.figure(figsize=(12, 3.6), dpi=110)
    for i, k in enumerate(ks):
        ax = fig.add_axes([0.01 + i * 0.25, 0.1, 0.23, 0.85]); ax.set_aspect('equal'); ax.axis('off'); _panel(ax, k, rng)
        fig.text(0.125 + i * 0.25, 0.02, 'PQRS'[i], ha='center', fontsize=18, fontweight='bold')
    save(fig, f'{out}/fig.png')
    seqs = [ks]
    while len(seqs) < 4:
        s = list(ks); i, j = rng.choice(4, 2, replace=False); s[i], s[j] = s[j], s[i]
        if rng.random() < 0.4: s[int(rng.integers(4))] = [g for g in GESTALT if g not in s][0] if [g for g in GESTALT if g not in s] else s[0]
        if s not in seqs and len(set(s)) == 4: seqs.append(s)
    order = list(rng.permutation(4)); seqs = [seqs[i] for i in order]; ans = order.index(0)
    return Q('MCQ', 'obs', 'OBS', 'Each panel P, Q, R, S is a demonstration of one Gestalt principle of visual grouping. Which option names them in the order P, Q, R, S?',
             ans, 'Ask what makes you group the marks in each panel. Equal marks grouped only by the gaps between them: proximity. Equal spacing but rows read as rows because the marks look alike: similarity. '
             'Broken arcs read as one circle: closure. Two smooth paths read as lines crossing rather than two bent shapes meeting: continuity. Equally spaced dots grouped by a shared background shape: common region.',
             ['fig.png'], opts_txt=[', '.join(x.capitalize() if j == 0 else x for j, x in enumerate(s)) for s in seqs], t=50)

# ---------------------------------------------------------------- snakes and ladders with a special die
def LADDER_min(rng, out):
    N = 30; cols = 6
    for _ in range(500):
        faces = [[1, 2, 3], [1, 3, 5], [2, 3, 4], [1, 2, 4], [2, 4, 6]][int(rng.integers(5))]
        jumps = {}
        for _ in range(int(rng.integers(2, 4))):
            a = int(rng.integers(3, 18)); b = int(rng.integers(a + 6, min(N, a + 14))); jumps[a] = b
        for _ in range(int(rng.integers(2, 4))):
            a = int(rng.integers(9, N - 1)); b = int(rng.integers(2, a - 5)); jumps[a] = b
        if len(set(jumps) | set(jumps.values())) < 2 * len(jumps) or N in jumps or 1 in jumps: continue
        cen = lambda k: ((((k - 1) % cols) if ((k - 1) // cols) % 2 == 0 else cols - 1 - (k - 1) % cols) + 0.5, (k - 1) // cols + 0.5)
        from shapely.geometry import LineString
        segs = [LineString([cen(x), cen(y)]) for x, y in jumps.items()]
        if any(segs[i].distance(segs[j]) < 0.3 for i in range(len(segs)) for j in range(i + 1, len(segs))): continue
        if any(abs(cen(x)[0] - cen(y)[0]) > 3 for x, y in jumps.items()): continue
        def bfs(J):
            dist = {1: 0}; fr = [1]
            while fr:
                nf = []
                for p in fr:
                    for f_ in faces:
                        q = p + f_
                        if q > N: continue          # must land exactly on 30
                        q = J.get(q, q)
                        if q not in dist: dist[q] = dist[p] + 1; nf.append(q)
                fr = nf
            return dist.get(N)
        best = bfs(jumps); plain = bfs({})
        if best and plain and 3 <= best <= 7 and plain - best >= 2: break
    fig, ax = fig_ax(7, 6, (-0.2, 6.2, -0.2, 5.2))
    pos = {}
    for k in range(1, N + 1):
        r = (k - 1) // cols; c = (k - 1) % cols; c = c if r % 2 == 0 else cols - 1 - c; pos[k] = (c + 0.5, r + 0.5)
        ax.add_patch(plt.Rectangle((c, r), 1, 1, fc='#f6f2e9' if (r + c) % 2 else 'white', ec=INK, lw=1))
        ax.text(c + 0.08, r + 0.92, str(k), fontsize=11, va='top')
    for a, b in jumps.items():
        p, q = np.array(pos[a]), np.array(pos[b])
        if b > a:
            d = q - p; n_ = np.array([-d[1], d[0]]) / np.linalg.norm(d) * 0.12
            for s in (1, -1): ax.plot(*zip(p + s * n_, q + s * n_), color='#8d5a2b', lw=3)
            ax.add_patch(plt.Circle(p, 0.07, fc='#8d5a2b'))
            for t in np.linspace(0.1, 0.9, int(np.linalg.norm(d) * 2.2)):
                m = p + d * t; ax.plot(*zip(m - n_, m + n_), color='#8d5a2b', lw=2)
        else:
            t = np.linspace(0, 1, 60); d = q - p; n_ = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            path = p[None] + t[:, None] * d + np.sin(t * np.pi * 4)[:, None] * n_ * 0.18
            ax.plot(path[:, 0], path[:, 1], color='#2e7d32', lw=4); ax.add_patch(plt.Circle(p, 0.15, fc='#2e7d32'))
    save(fig, f'{out}/fig.png')
    fs = ', '.join(map(str, faces[:-1])) + ' and ' + str(faces[-1])
    return Q('NAT', 'logic', 'AL', f'A token starts on square 1. It is moved with a special die whose faces show only {fs}. A ladder (brown) takes the token up from its foot to its top; '
             'a snake (green, head marked with a dot) takes it down from its head to its tail. The token must land <b>exactly</b> on 30; a throw that would go past 30 is not used. '
             'If every throw comes out as you wish, what is the fewest number of throws needed to reach 30?', dict(v=best, tol=0),
             f'Work backwards and forwards with the ladders: list the squares you can reach after 1 throw, after 2 throws and so on (a breadth-first search), applying every ladder and snake the moment you land. '
             f'The first throw count that can land exactly on 30 is {best}. Without using any ladder it would take {plain}, so the ladders that save throws are the ones worth aiming for, and squares at a snake head are to be avoided.',
             ['fig.png'], t=120)

# ---------------------------------------------------------------- cube cut by a plane
_A, _E = math.radians(32), math.radians(27)
_R = np.array([-math.sin(_A), math.cos(_A), 0.0]); _U = np.array([-math.sin(_E) * math.cos(_A), -math.sin(_E) * math.sin(_A), math.cos(_E)])
def _iso(p):
    p = np.asarray(p, float); return np.array([p @ _R, p @ _U])
def CUBE_cut(rng, out):
    a = int(rng.choice([6, 8, 10, 12])); kind = ['corner', 'slant', 'wedge'][int(rng.integers(3))]
    V = np.array([[0, 0, 0], [a, 0, 0], [a, a, 0], [0, a, 0], [0, 0, a], [a, 0, a], [a, a, a], [0, a, a]], float)
    E = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
    fig, ax = fig_ax(5.5, 5.5)
    hidden = {(0, 1), (3, 0), (0, 4)}  # edges at the back vertex (0,0,0) are hidden in this view
    labels = []
    if kind == 'corner':
        p, q, r = [int(rng.integers(2, a)) for _ in range(3)]
        O = np.array([a, a, a]); P = O + [-p, 0, 0]; Qp = O + [0, -q, 0]; Rp = O + [0, 0, -r]
        faces = [[O, P, Qp], [O, Qp, Rp], [O, Rp, P], [P, Qp, Rp]]; vol = p * q * r / 6
        labels = [((O + P) / 2, f'{p}'), ((O + Qp) / 2, f'{q}'), ((O + Rp) / 2, f'{r}')]
        desc = 'cuts off one corner; the marked lengths are measured from that corner along its three edges'
        how = f'The cut-off corner is a pyramid whose three edges at the corner are at right angles: volume = ½ × {p} × {q} (base triangle) × {r} (height) ÷ 3 = {vol:g}.'
    elif kind == 'slant':
        while True:
            g1, g2, g3 = [int(rng.integers(1, a)) for _ in range(3)]; g0 = g1 + g3 - g2   # opposite edges: g0 + g2 = g1 + g3
            if 1 <= g0 < a and len({g0, g1, g2, g3}) > 2: break
        H = [g0, g1, g2, g3]; base = [V[0], V[1], V[2], V[3]]; top = [b + [0, 0, h] for b, h in zip(base, H)]
        faces = [base, top] + [[base[i], base[(i + 1) % 4], top[(i + 1) % 4], top[i]] for i in range(4)]
        vol = a * a * sum(H) / 4
        labels = [(base[i] + [0, 0, H[i] / 2], f'{H[i]}') for i in (1, 2, 3)]
        desc = 'meets the four vertical edges at the heights marked; the height on the hidden back edge is not marked'
        how = (f'A flat cut meets opposite vertical edges at heights with equal sums, so the hidden height is {g1} + {g3} − {g2} = {g0}. '
               f'The blue piece is a prism with a slanted top; its volume is the base area times the average height: {a}² × ({g0} + {g1} + {g2} + {g3}) ÷ 4 = {vol:g}.')
    else:
        p, q = int(rng.integers(2, a)), int(rng.integers(2, a))
        A1, A2 = np.array([a, 0, a]), np.array([a, a, a]); B1, B2 = A1 - [p, 0, 0], A2 - [p, 0, 0]; C1, C2 = A1 - [0, 0, q], A2 - [0, 0, q]
        faces = [[A1, B1, C1], [A2, B2, C2], [B1, B2, C2, C1], [A1, A2, B2, B1], [A1, A2, C2, C1]]; vol = p * q * a / 2
        labels = [((A1 + B1) / 2, f'{p}'), ((A1 + C1) / 2, f'{q}')]
        desc = 'runs parallel to one edge of the cube, cutting off a strip along that whole edge'
        how = f'The blue piece is a triangular prism: its end is a right triangle with legs {p} and {q}, and it runs the full {a} cm of the edge. Volume = ½ × {p} × {q} × {a} = {vol:g}.'
    for f_ in faces:
        P2 = np.array([_iso(v) for v in f_]); ax.fill(P2[:, 0], P2[:, 1], fc='#5b8fd9', ec='#1f4f99', lw=1.5, alpha=0.55)
    for i, j in E:
        A, B = _iso(V[i]), _iso(V[j]); ax.plot(*zip(A, B), color=INK, lw=1.6, ls='--' if (i, j) in hidden or (j, i) in hidden else '-', dashes=(4, 3) if (i, j) in hidden or (j, i) in hidden else (None, None))
    for p3, t in labels:
        p2 = _iso(p3); c2 = _iso(np.array([a / 2, a / 2, a / 2])); d = p2 - c2; d = d / (np.linalg.norm(d) + 1e-9)
        ax.text(*(p2 + d * 0.9), t, fontsize=16, color=RED, fontweight='bold', ha='center', va='center')
    ax.text(*(_iso(np.array([a, a / 2, 0])) + [0.9, -0.9]), f'{a} cm', fontsize=14, ha='center')
    save(fig, f'{out}/fig.png')
    return Q('NAT', 'spatial', 'VOL', f'A solid cube of side {a} cm is cut by one flat cut. The cut {desc} (lengths in cm). What is the volume, in cm³, of the <b>blue</b> piece?',
             dict(v=round(vol, 2), tol=0.05), how, ['fig.png'], t=110)

# ---------------------------------------------------------------- three-rule figure series
def _cell(ax, arrow_k, dot_k, bars, x0=0):
    ax.add_patch(plt.Rectangle((x0, 0), 2, 2, fc='white', ec=INK, lw=1.6))
    th = math.radians(90 - 45 * arrow_k); c = np.array([x0 + 1, 1]); d = np.array([math.cos(th), math.sin(th)]) * 0.55
    ax.annotate('', xy=c + d, xytext=c - d, arrowprops=dict(arrowstyle='-|>', lw=2.4, color=INK, mutation_scale=18))
    corners = [(0.25, 1.75), (1.75, 1.75), (1.75, 0.25), (0.25, 0.25)]; cx, cy = corners[dot_k % 4]
    ax.add_patch(plt.Circle((x0 + cx, cy), 0.14, fc=RED))
    for i in range(bars): ax.plot([x0 + 0.62 + i * 0.16, x0 + 0.62 + i * 0.16], [0.08, 0.32], color=BLUE, lw=2.4)
def SERIES_fig(rng, out):
    sa = int(rng.choice([1, 3, -1, 2])); sd = int(rng.choice([1, 2, 3])); b0 = int(rng.integers(1, 3)); mode = rng.integers(2)
    seq = []
    for i in range(6):
        bars = (b0 + i) if mode == 0 else [1, 2, 3, 2, 1, 2, 3][i]
        seq.append(((sa * i) % 8, (sd * i) % 4, bars))
    fig, ax = fig_ax(12, 2.2, (-0.1, 12.3, -0.1, 2.1))
    for i in range(5): _cell(ax, *seq[i], x0=i * 2.45)
    ax.add_patch(plt.Rectangle((5 * 2.45, 0), 2, 2, fc='white', ec=INK, lw=1.6)); ax.text(5 * 2.45 + 1, 1, '?', ha='center', va='center', fontsize=28, color=RED)
    save(fig, f'{out}/fig.png')
    tgt = seq[5]; wrong = [((tgt[0] + 1) % 8, tgt[1], tgt[2]), (tgt[0], (tgt[1] + 1) % 4, tgt[2]), (tgt[0], tgt[1], tgt[2] + 1), ((tgt[0] + 4) % 8, tgt[1], tgt[2]), (tgt[0], (tgt[1] + 2) % 4, tgt[2] - 1 if tgt[2] > 1 else 2)]
    ds = [wrong[i] for i in rng.choice(len(wrong), 3, replace=False)]
    allc = [tgt] + ds; order = list(rng.permutation(4)); allc = [allc[i] for i in order]; ans = order.index(0)
    opts = []
    for i, c in enumerate(allc):
        fig, ax = fig_ax(2.2, 2.2, (-0.1, 2.1, -0.1, 2.1)); _cell(ax, *c); opts.append(save(fig, f'{out}/o{i}.png'))
    rot = {1: '45° clockwise', 2: '90° clockwise', 3: '135° clockwise', -1: '45° anticlockwise'}[sa]
    bars_rule = 'one more blue bar each time' if mode == 0 else 'blue bars go 1, 2, 3, 2, 1, … (up and down)'
    return Q('MCQ', 'pattern', 'PAT', 'Which option replaces the question mark?', ans,
             f'Three things change at once, and each has its own rule. The arrow turns {rot} each step; the red dot jumps {sd} corner{"s" if sd > 1 else ""} clockwise each step; '
             f'and {bars_rule}. Track one feature at a time across all five frames, predict it for the sixth, and eliminate options feature by feature.', ['fig.png'], opts_img=opts, t=70)

# ---------------------------------------------------------------- ordering and matching from fact tables
# Latitudes (degrees N, to 0.1) of well-known monuments; checked against standard references.
MONUMENTS = [('Golden Temple, Amritsar', 31.6), ('Qutub Minar, Delhi', 28.5), ('Taj Mahal, Agra', 27.2), ('Hawa Mahal, Jaipur', 26.9), ('Jaisalmer Fort', 26.9),
             ('Kamakhya Temple, Guwahati', 26.2), ('Mahabodhi Temple, Bodh Gaya', 24.7), ('Khajuraho temples', 24.9), ('Rani ki Vav, Patan', 23.9), ('Sanchi Stupa', 23.5),
             ('Victoria Memorial, Kolkata', 22.5), ('Ajanta Caves', 20.6), ('Ellora Caves', 20.0), ('Konark Sun Temple', 19.9), ('Gateway of India, Mumbai', 18.9),
             ('Charminar, Hyderabad', 17.4), ('Gol Gumbaz, Vijayapura', 16.8), ('Basilica of Bom Jesus, Goa', 15.5), ('Hampi', 15.3), ('Mysore Palace', 12.3),
             ('Shore Temple, Mahabalipuram', 12.6), ('Brihadisvara Temple, Thanjavur', 10.8), ('Meenakshi Temple, Madurai', 9.9), ('Hemis Monastery, Ladakh', 33.9)]
# Approximate start dates of art and design movements (widely cited).
MOVEMENTS = [('Renaissance', 1400), ('Baroque', 1600), ('Rococo', 1730), ('Neoclassicism', 1760), ('Romanticism', 1800), ('Realism', 1848), ('Arts and Crafts movement', 1860),
             ('Impressionism', 1872), ('Post-Impressionism', 1886), ('Art Nouveau', 1890), ('Fauvism', 1905), ('Cubism', 1908), ('Futurism', 1909), ('Dada', 1916),
             ('Bauhaus', 1919), ('Surrealism', 1924), ('Art Deco', 1925), ('Abstract Expressionism', 1945), ('Pop Art', 1956), ('Minimalism', 1962), ('Memphis Group', 1981)]
# Design icons and their year of introduction.
ICONS = [('Thonet No. 14 chair', 1859), ('Red and Blue Chair (Rietveld)', 1918), ('Wassily Chair (Breuer)', 1925), ('Barcelona Chair (Mies van der Rohe)', 1929),
         ('Eames Lounge Chair', 1956), ('Braun SK 4 radio-phonograph', 1956), ('Panton Chair', 1967), ('Sony Walkman', 1979), ('Juicy Salif lemon squeezer (Starck)', 1990),
         ('Apple iPod', 2001), ('Apple iPhone', 2007), ('Ambassador car (India)', 1958), ('Bajaj Chetak scooter', 1972), ('Tata Nano', 2008)]
DANCES = [('Kathakali', 'Kerala'), ('Bharatanatyam', 'Tamil Nadu'), ('Kuchipudi', 'Andhra Pradesh'), ('Odissi', 'Odisha'), ('Manipuri', 'Manipur'), ('Sattriya', 'Assam'),
          ('Kathak', 'Uttar Pradesh'), ('Mohiniyattam', 'Kerala'), ('Garba', 'Gujarat'), ('Lavani', 'Maharashtra'), ('Ghoomar', 'Rajasthan'), ('Bhangra', 'Punjab'), ('Yakshagana', 'Karnataka'), ('Bihu', 'Assam')]
CRAFTS = [('Madhubani painting', 'Bihar'), ('Warli painting', 'Maharashtra'), ('Pattachitra', 'Odisha'), ('Kalamkari (Srikalahasti)', 'Andhra Pradesh'), ('Pithora painting', 'Gujarat'),
          ('Gond painting', 'Madhya Pradesh'), ('Phad painting', 'Rajasthan'), ('Kantha embroidery', 'West Bengal'), ('Phulkari', 'Punjab'), ('Chikankari', 'Uttar Pradesh'),
          ('Bidriware', 'Karnataka'), ('Channapatna toys', 'Karnataka'), ('Blue pottery', 'Rajasthan'), ('Pochampally ikat', 'Telangana'), ('Tanjore painting', 'Tamil Nadu'),
          ('Kondapalli toys', 'Andhra Pradesh'), ('Aranmula mirror', 'Kerala'), ('Paithani saree', 'Maharashtra'), ('Chanderi weaving', 'Madhya Pradesh'), ('Muga silk', 'Assam'),
          ('Rogan art', 'Gujarat'), ('Cheriyal scroll painting', 'Telangana'), ('Sujani embroidery', 'Bihar'), ('Toda embroidery', 'Tamil Nadu')]

def _order_q(rng, items, key, gap, ask, why, cat='ENV', reverse=False):
    for _ in range(500):
        pick = [items[i] for i in rng.choice(len(items), 4, replace=False)]
        vals = sorted(p[key] for p in pick)
        if min(b - a for a, b in zip(vals, vals[1:])) >= gap: break
    corr = sorted(pick, key=lambda p: p[key], reverse=reverse); labels = 'PQRS'; lab = {p[0]: labels[i] for i, p in enumerate(pick)}
    seqs = [[lab[p[0]] for p in corr]]
    while len(seqs) < 4:
        s = list(seqs[0]); i = int(rng.integers(3)); j = i + 1 if rng.random() < 0.7 else int(rng.integers(4))
        s[i], s[j] = s[j], s[i]
        if s not in seqs: seqs.append(s)
    order = list(rng.permutation(4)); seqs = [seqs[i] for i in order]
    q = ask + '<br>' + '<br>'.join(f'<b>{labels[i]}</b> {p[0]}' for i, p in enumerate(pick))
    exp = why + ' ' + ', '.join(f'{p[0]} ({p[key]:g})' for p in corr) + '.'
    return Q('MCQ', 'gk', cat, q, order.index(0), exp, opts_txt=[' → '.join(s) for s in seqs], t=45)

def ORDER_monuments(rng, out):
    return _order_q(rng, MONUMENTS, 1, 1.5, 'Arrange these monuments from <b>north to south</b>.', 'By latitude (°N), north to south:', reverse=True)
def ORDER_movements(rng, out):
    return _order_q(rng, MOVEMENTS, 1, 12, 'Arrange these art and design movements in the order in which they <b>began</b>, earliest first.', 'Approximate start dates:', cat='ART')
def ORDER_icons(rng, out):
    return _order_q(rng, ICONS, 1, 5, 'Arrange these products in the order in which they were <b>first introduced</b>, earliest first.', 'Years of introduction:', cat='DES')

def _match_q(rng, table, what, cat, t=50):
    for _ in range(500):
        pick = [table[i] for i in rng.choice(len(table), 4, replace=False)]
        if len({p[1] for p in pick}) == 4: break
    places = [p[1] for p in pick]; perm = list(range(4)); seqs = [perm]
    while len(seqs) < 4:
        s = list(perm); i, j = rng.choice(4, 2, replace=False); s[i], s[j] = s[j], s[i]
        if rng.random() < 0.5:
            k, l = rng.choice(4, 2, replace=False); s[k], s[l] = s[l], s[k]
        if s not in seqs: seqs.append(s)
    order = list(rng.permutation(4)); seqs = [seqs[i] for i in order]
    roman = ['i', 'ii', 'iii', 'iv']; shuf = list(rng.permutation(4)); col2 = [places[i] for i in shuf]
    opts = [', '.join(f'{"PQRS"[k]}–{roman[shuf.index(s[k])]}' for k in range(4)) for s in seqs]
    q = (f'Match each {what} with the state it is most associated with.<br>' + '<br>'.join(f'<b>{"PQRS"[k]}</b> {pick[k][0]}' for k in range(4))
         + '<br>' + '<br>'.join(f'<b>{roman[k]}</b> {col2[k]}' for k in range(4)))
    return Q('MCQ', 'gk', cat, q, order.index(0), '; '.join(f'{p[0]}: {p[1]}' for p in pick) + '. Fix the pairs you are surest of first; that usually leaves only one option.', opts_txt=opts, t=t)
def MATCH_dance(rng, out): return _match_q(rng, DANCES, 'dance form', 'ART')
def MATCH_craft(rng, out): return _match_q(rng, CRAFTS, 'craft', 'CRAFT')

ALL = dict(FONT_same=FONT_same, FONT_sameM=FONT_sameM, FONT_count=FONT_count, MONO_len=MONO_len, PAIRS_count=PAIRS_count, GRID_warp=GRID_warp,
           OVERLAY_flip=OVERLAY_flip, GESTALT_order=GESTALT_order, LADDER_min=LADDER_min, CUBE_cut=CUBE_cut, SERIES_fig=SERIES_fig,
           ORDER_monuments=ORDER_monuments, ORDER_movements=ORDER_movements, ORDER_icons=ORDER_icons, MATCH_dance=MATCH_dance, MATCH_craft=MATCH_craft)
