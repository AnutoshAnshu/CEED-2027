"""Visual-sensitivity, colour, typography, animation, locus and fold generators."""
from g_common import *
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch
from shapely.geometry import Polygon as SPoly, Point, LineString
from shapely import affinity

# ---------- colour ----------
def _lin(c):
    c = np.array(c) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lum(c): r, g, b = _lin(c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)]); return (lb + 0.05) / (la + 0.05)
def Lstar(c):
    Y = lum(c); return 116 * (Y ** (1 / 3) if Y > 0.008856 else 7.787 * Y + 16 / 116) - 16
def hsl(h, s, l):
    import colorsys; r, g, b = colorsys.hls_to_rgb(h, l, s); return (int(r * 255), int(g * 255), int(b * 255))

def COL_contrast(rng, out):
    for _ in range(500):
        pairs = []
        for _ in range(4):
            fg = hsl(rng.random(), rng.uniform(0.3, 1), rng.uniform(0.1, 0.9)); bg = hsl(rng.random(), rng.uniform(0.3, 1), rng.uniform(0.1, 0.9))
            pairs.append((fg, bg))
        cs = [contrast(*p) for p in pairs]; o = np.argsort(cs)[::-1]
        if cs[o[0]] - cs[o[1]] > 1.6 and cs[o[0]] < 9 and min(cs) > 1.15 and all(abs(Lstar(p[0]) - Lstar(p[1])) > 3 for p in pairs): break
    files = []
    for i, (fg, bg) in enumerate(pairs):
        im = Image.new('RGB', (300, 170), bg); d = ImageDraw.Draw(im)
        d.text((150, 85), 'Exit 4', fill=fg, font=pil_font(64, 'Inter', 'Medium'), anchor='mm'); im.save(f'{out}/o{i}.png'); files.append(f'o{i}.png')
    best = int(o[0])
    return Q('MCQ', 'M10', 'COL', 'A sign must be readable from far away by people with weak eyesight. Which text and background pair gives the strongest contrast?', best,
             'Readability depends mainly on the difference in <b>lightness</b> (luminance) between text and background, not on the hue. Squint or imagine the pair in greyscale: the best pair stays clearly two different greys. Pairs of bright but similar-lightness colours (red on green, blue on purple) vibrate and fail.',
             opts_img=files, t=40)

def COL_value(rng, out):
    for _ in range(800):
        cols = [hsl(rng.random(), rng.uniform(0.55, 1), rng.uniform(0.25, 0.75)) for _ in range(4)]
        L = [Lstar(c) for c in cols]; s = sorted(L)
        if min(np.diff(s)) > 11: break
    names = 'PQRS'
    fig, ax = fig_ax(8, 2.4, (0, 8, 0, 2.4))
    for i, c in enumerate(cols):
        ax.add_patch(Rectangle((i * 2 + 0.15, 0.55), 1.7, 1.7, fc=np.array(c) / 255, ec='none'))
        ax.text(i * 2 + 1.0, 0.25, names[i], ha='center', va='center', fontsize=18, weight='bold')
    f1 = save(fig, f'{out}/q.png')
    order = ''.join(names[i] for i in np.argsort(L))
    cands = {order}
    while len(cands) < 4:
        p = ''.join(rng.permutation(list(names)))
        if p != order[::-1]: cands.add(p)
    cands = list(cands); rng.shuffle(cands); ans = cands.index(order)
    return Q('MCQ', 'M10', 'COL', 'Arrange the four colours from <b>darkest to lightest</b> (by value, the way they would look in a black-and-white photo).', ans,
             f'Value is lightness, independent of hue and saturation. Saturated yellows and cyans are naturally light; saturated blues, purples and reds are naturally dark. Darkest to lightest here: {" → ".join(order)}. Tip: half-close your eyes so hue fades and only light and dark remain.',
             figs=[f1], opts_txt=[' → '.join(c) for c in cands], t=45)

MIX = [('light', ('red', 'green'), 'yellow'), ('light', ('red', 'blue'), 'magenta'), ('light', ('green', 'blue'), 'cyan'), ('light', ('red', 'green', 'blue'), 'white'),
       ('ink', ('cyan', 'magenta'), 'blue'), ('ink', ('magenta', 'yellow'), 'red'), ('ink', ('cyan', 'yellow'), 'green'), ('ink', ('cyan', 'magenta', 'yellow'), 'black (a very dark brown-black)')]
RGBC = dict(red=(230, 40, 40), green=(40, 200, 60), blue=(40, 70, 230), cyan=(0, 174, 239), magenta=(236, 0, 140), yellow=(255, 230, 0))
def COL_mix(rng, out):
    kind, parts, res = MIX[rng.integers(len(MIX))]
    pool = ['yellow', 'magenta', 'cyan', 'white', 'blue', 'red', 'green', 'brown', 'purple', 'orange', 'grey', 'black (a very dark brown-black)']
    opts = [res] + [p for p in rng.permutation(pool) if p != res and p not in parts][:3]
    opts, ans = shuffle_opts(rng, opts, 0)
    fig, ax = fig_ax(5, 4.2, (-2.4, 2.4, -2.0, 2.2))
    ax.add_patch(Rectangle((-2.4, -2.0), 4.8, 4.2, fc='#111' if kind == 'light' else 'white', ec=INK))
    pos = [(-0.55, 0.35), (0.55, 0.35), (0, -0.55)] if len(parts) == 3 else [(-0.6, 0), (0.6, 0)]
    discs = [Point(p).buffer(1.0, 64) for p in pos]
    from shapely.ops import unary_union
    common = discs[0]
    for dd in discs[1:]: common = common.intersection(dd)
    for i, (dd, c) in enumerate(zip(discs, parts)):
        others = unary_union([o for j, o in enumerate(discs) if j != i])
        only = dd.difference(others)
        for g in getattr(only, 'geoms', [only]):
            x, y = g.exterior.xy; ax.fill(x, y, fc=np.array(RGBC[c]) / 255, ec='none')
    pair = unary_union([discs[i].intersection(discs[j]) for i in range(len(discs)) for j in range(i + 1, len(discs))])
    for g in getattr(pair, 'geoms', [pair]):
        x, y = g.exterior.xy; ax.fill(x, y, fc='#8a8a8a' if kind == 'light' else '#e6e6e6', ec='none', hatch='//' if kind == 'ink' else None)
    for dd in discs:
        x, y = dd.exterior.xy; ax.plot(x, y, color='white' if kind == 'light' else INK, lw=1)
    cx = np.mean([p[0] for p in pos]); cy = np.mean([p[1] for p in pos])
    ax.text(cx, cy, '?', ha='center', va='center', fontsize=26, weight='bold', color='white' if kind == 'light' else INK)
    f1 = save(fig, f'{out}/q.png')
    what = (f'Spotlights of pure {", ".join(parts[:-1])} and {parts[-1]} light shine on a white wall in a dark room and overlap.' if kind == 'light'
            else f'Transparent printing inks of {", ".join(parts[:-1])} and {parts[-1]} are printed one over another on white paper.')
    return Q('MCQ', 'M10', 'COL', what + ' What colour is seen where they overlap (marked ?)?', ans,
             ('Light mixing is <b>additive</b> (RGB): red + green = yellow, red + blue = magenta, green + blue = cyan, all three = white. ' if kind == 'light'
              else 'Ink mixing is <b>subtractive</b> (CMY): each ink absorbs part of the light. Cyan + magenta = blue, magenta + yellow = red, cyan + yellow = green, and all three ≈ black. ') + f'So the answer is {res}.',
             figs=[f1], opts_txt=opts, t=35)

# ---------- typography anatomy ----------
TYPO_FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', f'{FD}/Lora.ttf', '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf']
TYPO_WORDS = ['Hyped', 'Bodhi', 'Phlox', 'Tiger', 'Jumpy', 'Kaleb', 'Dhaba', 'Ghazal', 'Bhopal', 'Typo']
def TYPO_anatomy(rng, out):
    fs = [f for f in TYPO_FONTS if os.path.exists(f)]; fp = fs[rng.integers(len(fs))]
    word = str(rng.choice([w for w in TYPO_WORDS if any(c in w for c in 'gjpqy') and any(c in w for c in 'bdhklt')]))
    F = ImageFont.truetype(fp, 150)
    try: F.set_variation_by_name('Regular')
    except Exception: pass
    W, H = 900, 470; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    tw = d.textlength(word, font=F); x0 = (W - tw) / 2 + 40; base = 300
    d.text((x0, base), word, fill=(20, 20, 20), font=F, anchor='ls')
    xh = base - (F.getbbox('x', anchor='ls')[3] - F.getbbox('x', anchor='ls')[1]); cap = base - (F.getbbox('H', anchor='ls')[3] - F.getbbox('H', anchor='ls')[1])
    asc = base + F.getbbox('d', anchor='ls')[1]; desc = base + F.getbbox('p', anchor='ls')[3]
    feats = {'x-height': (base, xh), 'cap height': (base, cap), 'descender': (base, desc), 'ascender': (xh, asc)}
    feat = list(feats)[rng.integers(len(feats))]
    if feat == 'cap height' and not word[0].isupper(): feat = 'x-height'
    y1, y2 = feats[feat]; X = x0 - 45
    red = (200, 30, 30)
    for yy in (y1, y2): d.line([(X - 18, yy), (x0 + tw + 10, yy)], fill=(200, 30, 30), width=2)
    d.line([(X, y1), (X, y2)], fill=red, width=4)
    for yy, s in ((y1, 1 if y2 < y1 else -1), (y2, -1 if y2 < y1 else 1)):
        d.polygon([(X, yy), (X - 9, yy - 16 * s), (X + 9, yy - 16 * s)], fill=red)
    d.text((X - 22, (y1 + y2) / 2), 'X', fill=red, font=pil_font(40, 'Inter', 'Bold'), anchor='rm')
    im.save(f'{out}/q.png'); autocrop(f'{out}/q.png', 20)
    terms = ['x-height', 'cap height', 'ascender', 'descender', 'leading', 'kerning', 'tracking', 'baseline', 'counter', 'bowl', 'serif', 'em width']
    opts = [feat] + [t for t in rng.permutation(terms) if t != feat][:3]; opts, ans = shuffle_opts(rng, opts, 0)
    expl = {'x-height': 'the height of lowercase letters without ascenders, measured from the baseline (the height of an "x")',
            'cap height': 'the height of a capital letter from the baseline',
            'descender': 'the part of letters such as p, g, y that drops below the baseline',
            'ascender': 'the part of letters such as d, h, k that rises above the x-height'}[feat]
    return Q('MCQ', 'M10', 'TYPO', 'In the figure, what does the measurement marked <b>X</b> show?', ans,
             f'X is the <b>{feat}</b>: {expl}. Leading is the vertical space between lines, kerning is the space between one particular pair of letters, and tracking is the even spacing across a whole word.',
             figs=['q.png'], opts_txt=opts, t=30)

# ---------- mirror / water image of text (MCQ) ----------
def ROT_mirror_text(rng, out):
    pool = 'BCDEFGJKLNPQRSZ234579bdfghjkpqry'
    s = ''.join(rng.choice(list(pool), int(rng.integers(5, 7))))
    F = pil_font(110, 'Inter', 'SemiBold')
    def render(txt, tf=None, path=None):
        im = Image.new('RGB', (760, 200), 'white'); d = ImageDraw.Draw(im); d.text((380, 100), txt, fill=(20, 20, 20), font=F, anchor='mm')
        if tf: im = tf(im)
        im.save(path); autocrop(path, 14); return os.path.basename(path)
    kind = rng.choice(['mirror', 'water'])
    flipH = lambda im: ImageOps.mirror(im); flipV = lambda im: ImageOps.flip(im); rot = lambda im: im.rotate(180)
    right = flipH if kind == 'mirror' else flipV
    cands = [(right, None), (flipV if kind == 'mirror' else flipH, None), (rot, None), (None, s[::-1])]
    files = []
    for i, (tf, txt) in enumerate(cands): files.append(render(txt or s, tf, f'{out}/o{i}.png'))
    assert distinct_imgs([f'{out}/{f}' for f in files])
    render(s, None, f'{out}/q.png')
    order = list(rng.permutation(4)); files = [files[i] for i in order]; ans = order.index(0)
    q = ('A card with the text shown stands upright. A plane mirror is placed to its <b>right</b>, facing it. Which option is the image seen in the mirror?' if kind == 'mirror'
         else 'The text is painted on a board standing at the edge of a still pond. Which option is its reflection in the water below it?')
    return Q('MCQ', 'M6', 'ROT', q, ans,
             ('A vertical mirror at the side swaps left and right only: the letter order reverses and every letter is flipped sideways, while top stays top. ' if kind == 'mirror'
              else 'Water below acts as a horizontal mirror: top and bottom swap, while left and right stay as they are, so the letter order is unchanged. ') +
             'Of the wrong options, one is the other kind of flip, one is turned 180° (both flips at once), and one only reverses the letter order without flipping the letters.',
             figs=['q.png'], opts_img=files, t=40)

# ---------- animation: spacing, timing ----------
def ANIM_spacing(rng, out):
    n = 9
    pats = {'eases out (starts fast and slows to a stop)': np.sin(np.linspace(0, np.pi / 2, n)),
            'eases in (starts slowly and speeds up)': 1 - np.cos(np.linspace(0, np.pi / 2, n)),
            'moves at a steady speed': np.linspace(0, 1, n),
            'eases in and out (slow start, fast middle, slow stop)': (1 - np.cos(np.linspace(0, np.pi, n))) / 2}
    keys = list(pats); ask = keys[rng.integers(4)]
    order = list(rng.permutation(4)); files = []
    for i, k in enumerate([keys[j] for j in order]):
        fig, ax = fig_ax(6, 1.3, (-0.4, 10.4, -0.75, 0.6)); ax.plot([0, 10], [0, 0], color='#bbb', lw=1)
        for j, x in enumerate(pats[k] * 10):
            ax.add_patch(Circle((x, 0), 0.3, fc=BLUE if j in (0, n - 1) else '#9fb6e0', ec=INK, lw=1.2))
        ax.annotate('', xy=(10.3, -0.62), xytext=(8.6, -0.62), arrowprops=dict(arrowstyle='-|>', color=GREY, lw=1.5))
        files.append(save(fig, f'{out}/o{i}.png'))
    ans = [keys[j] for j in order].index(ask)
    return Q('MCQ', 'M11', 'ANIM', f'Each strip shows the positions of a ball in successive frames of an animation (equal time between frames, moving left to right). In which strip does the ball <b>{ask}</b>?',
             ans, 'In animation the <b>spacing</b> between drawings shows speed: wide gaps mean fast, close gaps mean slow. Drawings bunched at the end give ease-out (slow-out to a stop); bunched at the start give ease-in; bunched at both ends give ease-in-and-out; even gaps give constant speed.',
             opts_img=files, t=40)

def ANIM_frames(rng, out):
    fps = int(rng.choice([12, 24, 25, 30])); sec = float(rng.choice([2, 2.5, 3, 4, 5, 6])); on = int(rng.choice([1, 2, 3]))
    frames = fps * sec
    if frames % on or frames != int(frames): fps, sec, on = 24, 4.0, 2; frames = 96
    ans = int(frames // on); words = {1: 'ones', 2: 'twos', 3: 'threes'}[on]
    hold = int(rng.integers(0, 2))
    if hold:
        hs = float(rng.choice([0.5, 1])); hf = int(fps * hs)
        if (frames - hf) % on == 0:
            ans = int((frames - hf) // on) + 1
            return Q('NAT', 'M11', 'ANIM', f'A {sec:g}-second shot runs at {fps} frames per second. For the first {sec - hs:g} s it is animated "on {words}" (each drawing is shown for {on} frame{"s" if on > 1 else ""}); for the last {hs:g} s one single drawing is held still. How many different drawings are needed?',
                     {'v': ans, 'tol': 0}, f'Moving part: {sec - hs:g} s × {fps} = {int(frames - hf)} frames, ÷ {on} = {int((frames - hf) // on)} drawings. The held part needs just 1 drawing. Total = {ans}.', t=60)
    return Q('NAT', 'M11', 'ANIM', f'A {sec:g}-second shot runs at {fps} frames per second and is animated "on {words}" (each drawing is shown for {on} frame{"s" if on > 1 else ""}). How many different drawings are needed?',
             {'v': ans, 'tol': 0}, f'{sec:g} s × {fps} fps = {int(frames)} frames. On {words}, each drawing fills {on} frame{"s" if on > 1 else ""}, so {int(frames)} ÷ {on} = {ans} drawings.', t=45)

# ---------- locus ----------
def SPO_locus(rng, out):
    kind = rng.choice(['ladder', 'wheel'])
    files = []
    if kind == 'ladder':
        f = float(rng.choice([0.5, 0.25, 0.75, 1 / 3, 2 / 3])); L = 4.0
        fig, ax = fig_ax(4, 4, (-0.6, 4.4, -0.6, 4.4))
        ax.plot([0, 0], [0, 4.2], color=INK, lw=3); ax.plot([0, 4.2], [0, 0], color=INK, lw=3)
        for i in range(10): ax.plot([-0.25, 0], [i * 0.45, i * 0.45 + 0.25], color=INK, lw=1); ax.plot([i * 0.45, i * 0.45 + 0.25], [-0.25, 0], color=INK, lw=1)
        th = np.radians(55); A = (0, L * np.sin(th)); B = (L * np.cos(th), 0)
        ax.plot([A[0], B[0]], [A[1], B[1]], color='#8a5a2b', lw=6, solid_capstyle='round')
        P = ((1 - f) * B[0] + f * A[0], (1 - f) * B[1] + f * A[1]); ax.add_patch(Circle(P, 0.13, fc=RED, zorder=5)); ax.text(P[0] + 0.2, P[1] + 0.15, 'P', color=RED, fontsize=18, weight='bold')
        ax.annotate('', xy=(B[0] + 0.9, 0.25), xytext=(B[0] + 0.1, 0.25), arrowprops=dict(arrowstyle='-|>', lw=2, color=INK))
        f1 = save(fig, f'{out}/q.png')
        def path(fr, line=False):
            t = np.linspace(np.radians(89.5), np.radians(0.5), 80)
            if line: return np.c_[np.linspace(0, L * (1 - fr), 80), np.linspace(L * fr, 0, 80)]
            return np.c_[(1 - fr) * L * np.cos(t), fr * L * np.sin(t)]
        if abs(f - 0.5) < 1e-6: cands = [path(0.5), path(0.25), path(0.75), path(0.5, True)]
        else: cands = [path(f), path(1 - f), path(0.5), path(f, True)]
        frac = {0.5: 'the midpoint', 0.25: 'one quarter of the way up from the bottom end', 0.75: 'three quarters of the way up from the bottom end', 1 / 3: 'one third of the way up from the bottom end', 2 / 3: 'two thirds of the way up from the bottom end'}
        key = min(frac, key=lambda k: abs(k - f))
        q = f'A ladder leans against a wall. Its foot slides away along the floor until the ladder lies flat, while its top stays in contact with the wall. P is {frac[key]} of the ladder. Which option shows the path traced by P?'
        exp = ('If P is on the ladder at fraction f from the bottom, its position is ((1−f)·L·cosθ, f·L·sinθ): an arc of an ellipse whose half-axes are (1−f)L along the floor and fL up the wall. '
               + ('At the midpoint both are L/2, so the path is a quarter circle centred at the corner.' if key == 0.5 else 'Here the two half-axes differ, so the path is a flattened quarter-ellipse, not a circle and not a straight line.'))
    else:
        r = 1.0; kfrac = rng.choice([1.0, 0.5, 1.5]); label = {1.0: 'a point on the rim', 0.5: 'a point halfway between the centre and the rim', 1.5: 'a point on a flange that sticks out beyond the rim (like a train wheel\'s flange)'}[kfrac]
        fig, ax = fig_ax(5, 3, (-1.8, 3.2, -0.3, 2.8))
        ax.plot([-1.8, 3.2], [0, 0], color=INK, lw=2.5)
        ax.add_patch(Circle((0, 1), 1, fill=False, ec=INK, lw=2.2))
        if kfrac > 1: ax.add_patch(Circle((0, 1), 1.5, fill=False, ec=INK, lw=1.2, ls='--'))
        ax.add_patch(Circle((0, 1 - kfrac), 0.1, fc=RED, zorder=5)); ax.text(0.18, 1 - kfrac + 0.12, 'P', color=RED, fontsize=16, weight='bold')
        ax.annotate('', xy=(2.6, 1), xytext=(1.4, 1), arrowprops=dict(arrowstyle='-|>', lw=2, color=INK))
        ax.set_ylim(-0.8, 2.8); f1 = save(fig, f'{out}/q.png')
        def troch(k):
            t = np.linspace(0, 4 * np.pi, 400); return np.c_[t - k * np.sin(t), 1 - k * np.cos(t)]
        cands = [troch(kfrac)] + [troch(k) for k in [1.0, 0.5, 1.5, 0.0] if k != kfrac][:3]
        q = f'A wheel rolls along flat ground to the right without slipping. P is {label}, starting at its lowest position. Which option shows the path of P over two turns?'
        exp = 'A point on the rim touches the ground once per turn and stops there for an instant, so its path has sharp cusps (a cycloid). A point inside the rim never stops, so it traces smooth waves. A point outside the rim moves backwards near the bottom, so it traces loops. The centre moves in a straight line.'
    order = list(rng.permutation(4)); cands = [cands[i] for i in order]; ans = order.index(0)
    for i, c in enumerate(cands):
        fig, ax = fig_ax(3.2, 2.2 if kind == 'wheel' else 3.0)
        if kind == 'ladder':
            ax.plot([0, 0], [0, 4.2], color=GREY, lw=1.5); ax.plot([0, 4.2], [0, 0], color=GREY, lw=1.5); ax.set_xlim(-0.3, 4.4); ax.set_ylim(-0.3, 4.4)
        else:
            ax.plot([-1, 13.5], [-0.6, -0.6], color=GREY, lw=1.2); ax.set_xlim(-1.2, 13.6); ax.set_ylim(-0.8, 2.7)
        ax.plot(c[:, 0], c[:, 1], color=RED, lw=2.4); files.append(save(fig, f'{out}/o{i}.png'))
    return Q('MCQ', 'M7', 'SPO', q, ans, exp, figs=[f1], opts_img=files, t=60)

# ---------- count triangles (NAT) ----------
def _inter(s1, s2):
    (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9: return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den; u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9: return (round(x1 + t * (x2 - x1), 6), round(y1 + t * (y2 - y1), 6))
    return None
def count_tri(segs):
    n = 0
    for a, b, c in itertools.combinations(range(len(segs)), 3):
        p, q, r = _inter(segs[a], segs[b]), _inter(segs[b], segs[c]), _inter(segs[a], segs[c])
        if p and q and r and len({p, q, r}) == 3:
            area = abs((q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1]))
            if area > 1e-6: n += 1
    return n
def COUNT_triangles(rng, out):
    for _ in range(300):
        A, B, C = np.array([0, 0.]), np.array([6, 0.]), np.array([float(rng.uniform(2, 4)), 5.0])
        segs = [(tuple(A), tuple(B)), (tuple(B), tuple(C)), (tuple(C), tuple(A))]
        for _ in range(int(rng.integers(2, 4))):
            V = [A, B, C][rng.integers(3)]; others = [P for P in (A, B, C) if P is not V]
            t = float(rng.choice([0.25, 1 / 3, 0.5, 2 / 3, 0.75])); P = others[0] + t * (others[1] - others[0])
            segs.append((tuple(V), tuple(np.round(P, 6))))
        if rng.random() < 0.6:
            t = float(rng.choice([0.4, 0.5, 0.6])); segs.append((tuple(A + t * (C - A)), tuple(B + t * (C - B))))
        segs = list(dict.fromkeys(segs))
        n = count_tri(segs)
        if 8 <= n <= 30: break
    fig, ax = fig_ax(5, 4.4)
    for (p, q) in segs: ax.plot([p[0], q[0]], [p[1], q[1]], color=INK, lw=2.2, solid_capstyle='round')
    f1 = save(fig, f'{out}/q.png')
    return Q('NAT', 'M2', 'COUNT', 'How many triangles of any size are there in the figure?', {'v': n, 'tol': 0},
             f'Any three drawn lines that cross each other in three different points make exactly one triangle, unless all three pass through one point. Work systematically: count the triangles that use the bottom side, then those that don\'t, so nothing is counted twice. Total = {n}.',
             figs=[f1], t=100)

# ---------- fold and punch (NAT or MCQ) ----------
def reflect_pt(p, a, b):
    a = np.array(a, float); b = np.array(b, float); d = (b - a) / np.linalg.norm(b - a); v = np.array(p, float) - a
    return tuple(a + 2 * np.dot(v, d) * d - v)
def side(p, a, b): return np.sign((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
FOLDS = {'V': ((2, 0), (2, 4), 'right half folded onto the left'), 'H': ((0, 2), (4, 2), 'top half folded down onto the bottom'),
         'D': ((0, 0), (4, 4), 'folded along the diagonal, top-left corner onto bottom-right'), 'A': ((0, 4), (4, 0), 'folded along the diagonal, top-right corner onto bottom-left')}
def FOLD_punch(rng, out, mode='nat'):
    for _ in range(300):
        seq = []
        f1 = rng.choice(['V', 'H', 'D', 'A', 'S', 'S']); seq.append(f1)
        if f1 == 'S': seq.append(rng.choice(['H', 'Hq2']))
        elif f1 in 'VH':
            seq.append({'V': rng.choice(['H', 'Vq']), 'H': rng.choice(['V', 'Hq'])}[f1])
        else:
            seq.append({'D': 'Dq', 'A': 'Aq'}[f1])
        if rng.random() < 0.55 and seq == ['V', 'H']: seq.append('Q')
        break
    # explicit fold lines on current packet: (a,b, moving side sign)
    lines = {'V': ((2, -1), (2, 5)), 'H': ((-1, 2), (5, 2)), 'D': ((0, 0), (4, 4)), 'A': ((0, 4), (4, 0)),
             'Vq': ((1, -1), (1, 5)), 'Hq': ((-1, 1), (5, 1)), 'Dq': ((0, 4), (4, 0)), 'Aq': ((0, 0), (4, 4)), 'Q': ((0, 0), (2, 2)), 'S': ((1.5, -1), (1.5, 5)), 'Hq2': ((-1, 1.3), (5, 1.3))}
    # simulate with pieces: (polygon in current coords, list of reflections applied)
    pieces = [(SPoly([(0, 0), (4, 0), (4, 4), (0, 4)]), [])]
    states = [unary(pieces)]
    keep = {'V': (0, 2), 'H': (2, 0), 'D': (3, 1), 'A': (1, 1), 'Vq': (0.3, 1), 'Hq': (1, 0.3), 'Dq': (2.5, 0.5), 'Aq': (2.5, 0.5), 'Q': (1.5, 0.3), 'S': (3, 2), 'Hq2': (2, 3)}
    for f in seq:
        a, b = lines[f]; kp = keep[f]; ks = side(kp, a, b); new = []
        for poly, refl in pieces:
            big = 50; da = np.array(b, float) - np.array(a, float); da /= np.linalg.norm(da); nrm = np.array([-da[1], da[0]])
            P0 = np.array(a, float) - da * big; P1 = np.array(a, float) + da * big
            half_keep = SPoly([tuple(P0), tuple(P1), tuple(P1 + nrm * big * ks), tuple(P0 + nrm * big * ks)])
            kpart = poly.intersection(half_keep); mpart = poly.difference(half_keep)
            if not kpart.is_empty and kpart.area > 1e-6: new.append((kpart, refl))
            if not mpart.is_empty and mpart.area > 1e-6:
                rp = affinity.affine_transform(mpart, _refl_matrix(a, b)); new.append((rp, refl + [(a, b)]))
        pieces = new; states.append(unary(pieces))
    packet = states[-1]
    # punch holes inside packet, away from piece boundaries
    holes = []; nh = int(rng.integers(1, 3))
    for _ in range(400):
        p = (float(rng.uniform(0.2, 3.8)), float(rng.uniform(0.2, 3.8))); pt = Point(p)
        if not packet.contains(pt) or packet.exterior.distance(pt) < 0.32: continue
        if any(poly.exterior.distance(pt) < 0.3 for poly, _ in pieces): continue
        if any(Point(h).distance(pt) < 0.7 for h in holes): continue
        holes.append(p)
        if len(holes) == nh: break
    assert holes
    # unfold: preimages
    pre = []
    for h in holes:
        for poly, refl in pieces:
            if poly.contains(Point(h)):
                q = h
                for (a, b) in reversed(refl): q = reflect_pt(q, a, b)
                pre.append(q)
    total = len(pre)
    # draw steps
    figs = []
    for k, f in enumerate(seq):
        fig, ax = fig_ax(3, 3, (-0.4, 4.4, -0.4, 4.4))
        _draw_poly(ax, states[k]); a, b = lines[f]
        da = np.array(b, float) - np.array(a, float); da /= np.linalg.norm(da)
        g = states[k].intersection(LineString([tuple(np.array(a) - da * 20), tuple(np.array(a) + da * 20)]))
        if not g.is_empty:
            (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]
            ax.plot([x0 - da[0] * 0.25, x1 + da[0] * 0.25], [y0 - da[1] * 0.25, y1 + da[1] * 0.25], color=RED, lw=2.2, ls=(0, (4, 3)))
        if not g.is_empty:
            c = np.array(g.centroid.coords[0]); kp = np.array(keep[f]); mv = reflect_pt(kp, a, b)
            st = c + (np.array(mv) - c) * 0.55; en = c + (kp - c) * 0.55
            ax.add_patch(FancyArrowPatch(tuple(st), tuple(en), connectionstyle='arc3,rad=0.4', arrowstyle='-|>', mutation_scale=16, lw=1.6, color=BLUE))
        figs.append(save(fig, f'{out}/s{k}.png', crop=False))
    fig, ax = fig_ax(3, 3, (-0.4, 4.4, -0.4, 4.4)); _draw_poly(ax, packet)
    for h in holes: ax.add_patch(Circle(h, 0.16, fc='white', ec=INK, lw=1.8))
    figs.append(save(fig, f'{out}/s{len(seq)}.png', crop=False))
    caps = [f'Step {i + 1}' for i in range(len(seq))] + ['Holes punched']
    if mode == 'mcq':
        key = lambda S: tuple(sorted((round(x, 2), round(y, 2)) for x, y in S))
        cands = [pre]
        alts = [[(4 - x, y) for x, y in pre], [(x, 4 - y) for x, y in pre], [(y, x) for x, y in pre], [(4 - y, 4 - x) for x, y in pre], pre[:-1] if len(pre) > 1 else pre + [(4 - pre[0][0], pre[0][1])],
                [p for p in pre if p[0] < 2] + [(4 - p[0], p[1]) for p in pre if p[0] < 2] if any(p[0] >= 2 for p in pre) else pre + [(pre[0][0], 4 - pre[0][1])]]
        for a in [alts[i] for i in rng.permutation(len(alts))]:
            if key(a) not in [key(c) for c in cands]: cands.append(a)
            if len(cands) == 4: break
        assert len(cands) == 4
        order = list(rng.permutation(4)); cands = [cands[i] for i in order]; files = []
        for i, c in enumerate(cands):
            fig, ax = fig_ax(2.6, 2.6, (-0.3, 4.3, -0.3, 4.3)); ax.add_patch(Rectangle((0, 0), 4, 4, fc=PAPER, ec=INK, lw=2))
            for (x, y) in c: ax.add_patch(Circle((x, y), 0.16, fc='white', ec=INK, lw=1.6))
            files.append(save(fig, f'{out}/o{i}.png', crop=False))
        return Q('MCQ', 'M3', 'FOLD', 'A square sheet is folded as shown (red dotted line = fold, blue arrow = direction) and holes are punched through all layers. Which option shows the sheet when fully unfolded?',
                 order.index(0), 'Unfold one step at a time in reverse: mirror the holes across each fold line, but only where the folded flap covered them. The wrong options are mirror images of the right pattern or have a hole missing or extra.',
                 figs=figs, figcaps=caps, opts_img=files, t=85)
    return Q('NAT', 'M3', 'FOLD', 'A square sheet of paper is folded as shown in the steps (red dotted line = fold line, blue arrow = direction of folding). Holes are then punched through all the layers. When the sheet is fully unfolded, how many holes will it have?',
             {'v': total, 'tol': 0}, f'Unfold one step at a time, in reverse. Each fold mirrors the holes across that fold line, but only where the folded flap actually covers the hole; a hole on a single layer stays single. Counting layer by layer gives {total} holes.',
             figs=figs, figcaps=caps, t=80)
def _refl_matrix(a, b):
    a = np.array(a, float); b = np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
    M = np.array([[2 * d[0] ** 2 - 1, 2 * d[0] * d[1]], [2 * d[0] * d[1], 2 * d[1] ** 2 - 1]]); t = a - M @ a
    return [M[0, 0], M[0, 1], M[1, 0], M[1, 1], t[0], t[1]]
def unary(pieces):
    from shapely.ops import unary_union
    return unary_union([p for p, _ in pieces]).buffer(0)
def _draw_poly(ax, g):
    geoms = getattr(g, 'geoms', [g])
    for gg in geoms:
        x, y = gg.exterior.xy; ax.fill(x, y, fc=PAPER, ec=INK, lw=2)

ALL = dict(FOLD_unfold=lambda r, o: FOLD_punch(r, o, 'mcq'), COL_contrast=COL_contrast, COL_value=COL_value, COL_mix=COL_mix, TYPO_anatomy=TYPO_anatomy, ROT_mirror_text=ROT_mirror_text,
           ANIM_spacing=ANIM_spacing, ANIM_frames=ANIM_frames, SPO_locus=SPO_locus, COUNT_triangles=COUNT_triangles, FOLD_punch=FOLD_punch)
