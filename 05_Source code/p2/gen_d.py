import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os as _os
_TMP = _os.environ.get('POOL_TMP', __import__('tempfile').gettempdir()); _os.makedirs(_TMP, exist_ok=True)
"""Batch D: type, charts, matrix, gestalt, colour, UI, timing, ergonomics, mobile, GK, machined part."""
from common import *
from rlib import _LDIR
import trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, FancyArrowPatch, RegularPolygon
from PIL import ImageDraw, ImageFont

IMG = (CEED_ROOT + '/p2/img'); FD = (CEED_ROOT + '/p2/fonts')
INK = '#26262b'; ACC = '#c62828'

def load_font(font, size):
    f = ImageFont.truetype(f'{FD}/{font}.ttf', size)
    try: f.set_variation_by_name('Regular')
    except Exception:
        try: f.set_variation_by_axes([400])
        except Exception: pass
    return f

def word_img(text, font, path, size=96, pad=30):
    f = load_font(font, size)
    d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    bb = d0.textbbox((0, 0), text, font=f)
    im = Image.new('RGB', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), 'white')
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=f, fill=(30, 30, 34))
    im.save(path); return path

# ---------------- D1: same typeface (MSQ) ----------------
def D1():
    word_img('Typography', 'Jost', f'{IMG}/D1_q.png', size=110)
    opts = [('Vintage', 'Jost', True), ('Tangent', 'Poppins', False), ('Gadget', 'Jost', True), ('Agate', 'Montserrat', False)]
    rng = np.random.default_rng(3); perm = rng.permutation(4); opts = [opts[i] for i in perm]; files = []
    for i, (w, f, _) in enumerate(opts):
        fn = f'D1_o{i}.png'; word_img(w, f, f'{IMG}/{fn}', size=84); files.append(fn)
    ans = [i for i, (_, _, ok) in enumerate(opts) if ok]
    save_q('D1', sec='MSQ', mod='M10', q='The word in the figure is set in one particular typeface. Which options are set in the <b>same</b> typeface?',
           figs=['D1_q.png'], opts_img=files, ans=ans,
           exp='All four options are geometric sans-serifs, so look at the telltale letters. The sample\'s typeface (Jost, a Futura-style design) has a single-storey "a" (a circle with a stem), a "t" with a short cross-stroke, and a sharply pointed "y" and "v". Poppins and Montserrat both use a double-storey "a", and their letters are wider and rounder. That rules out the two words that contain those letterforms.')

# ---------------- D2: odd typeface out (MCQ) ----------------
def D2():
    def xratio(font):
        f = load_font(font, 400); d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
        bx = d.textbbox((0, 0), 'x', font=f); bH = d.textbbox((0, 0), 'H', font=f)
        return (bx[3] - bx[1]) / (bH[3] - bH[1])
    rg, rl = xratio('EBGaramond'), xratio('Lora')
    words = [('Heritage', 'EBGaramond'), ('Journal', 'Lora'), ('Quarter', 'EBGaramond'), ('Gallery', 'EBGaramond')]
    rng = np.random.default_rng(5); perm = rng.permutation(4); words = [words[i] for i in perm]; files = []
    for i, (w, f) in enumerate(words):
        fn = f'D2_o{i}.png'; word_img(w, f, f'{IMG}/{fn}', size=96); files.append(fn)
    ans = [f for _, f in words].index('Lora')
    save_q('D2', sec='MCQ', mod='M10', q='Three of these words are set in the same typeface. Which one is set in a different typeface?',
           figs=[], opts_img=files, ans=ans,
           exp=f'Compare the height of the small letters with the capitals (the x-height). In three words the lowercase letters are short, about {rg:.2f} of the capital height, with a gently slanted, low-contrast old-style feel (EB Garamond). The odd one out has a much taller x-height, about {rl:.2f} of the capitals, with firmer, more upright curves (Lora). Measuring x-height against the capitals is the quickest way to separate similar serif typefaces.')

# ---------------- D3: chart statements (MSQ) + D4: chart number (NAT) ----------------
def D3():
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    X = np.array([42, 48, 55, 51, 63, 70]); Y = np.array([30, 41, 58, 66, 60, 64])   # thousands of visitors
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.plot(months, X, '-o', color='#1f5fbf', lw=2.2, label='Exhibition X'); ax.plot(months, Y, '-s', color=ACC, lw=2.2, label='Exhibition Y')
    for i, (a, b) in enumerate(zip(X, Y)):
        ax.text(i, a + (2.2 if a >= b else -4.2), str(a), color='#1f5fbf', ha='center', fontsize=9)
        ax.text(i, b + (2.2 if b > a else -4.2), str(b), color=ACC, ha='center', fontsize=9)
    ax.set_ylabel('Visitors (thousands)'); ax.set_ylim(20, 80); ax.legend(frameon=False, loc='upper left')
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    fig.savefig(f'{IMG}/D3.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    rises_Y = np.diff(Y); rises_X = np.diff(X)
    s = []
    s.append(('Y had more visitors than X in exactly three of the six months.', int((Y > X).sum()) == 3))
    big = max(rises_X.max(), rises_Y.max()); which = 'Y' if rises_Y.max() >= rises_X.max() else 'X'
    s.append(('The biggest rise from one month to the next for either exhibition happened between February and March.', (which == 'Y' and int(np.argmax(rises_Y)) == 1) or (which == 'X' and int(np.argmax(rises_X)) == 1)))
    s.append(('Over the six months, X had more visitors in total than Y.', int(X.sum()) > int(Y.sum())))
    s.append(('Y\'s June figure is more than double its January figure.', Y[5] > 2 * Y[0]))
    ans = [i for i, (_, t) in enumerate(s) if t]
    save_q('D3', sec='MSQ', mod='M9', q='The chart shows monthly visitors to two exhibitions at a design museum. Which statements are true?',
           figs=['D3.png'], opts_txt=[t for t, _ in s], ans=ans,
           exp=f'Check each statement against the labels. Y beat X in only {int((Y > X).sum())} months ({", ".join(m for m, a, b in zip(months, X, Y) if b > a)}). The biggest single rise is Y from Feb to Mar (+{rises_Y[1]}k), larger than any rise for X (largest +{rises_X.max()}k). Totals: X = {X.sum()}k, Y = {Y.sum()}k. Y in June is {Y[5]}k against {Y[0]}k in January; double would be {2 * Y[0]}k.')

def D4():
    cats = ['Lighting', 'Furniture', 'Textiles', 'Ceramics']
    y24 = np.array([18, 34, 22, 16]); y25 = np.array([24, 31, 29, 21])     # ₹ lakh
    fig, ax = plt.subplots(figsize=(6.2, 3.4)); w = 0.36; xs = np.arange(4)
    b1 = ax.bar(xs - w / 2, y24, w, color='#b9bfd3', label='2024'); b2 = ax.bar(xs + w / 2, y25, w, color='#1f5fbf', label='2025')
    for b, v in list(zip(b1, y24)) + list(zip(b2, y25)): ax.text(b.get_x() + b.get_width() / 2, v + 0.6, str(v), ha='center', fontsize=9)
    ax.set_xticks(xs); ax.set_xticklabels(cats); ax.set_ylabel('Sales (₹ lakh)'); ax.legend(frameon=False)
    for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    fig.savefig(f'{IMG}/D4.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    pct = (y25.sum() - y24.sum()) / y24.sum() * 100
    save_q('D4', sec='NAT', mod='M9', q='The chart shows a craft brand\'s sales by category. By what percentage did its <b>total</b> sales rise from 2024 to 2025? Give your answer to one decimal place.',
           figs=['D4.png'], ans={'v': round(pct, 1), 'tol': 0.15},
           exp=f'Total 2024 = {" + ".join(map(str, y24))} = {y24.sum()}. Total 2025 = {" + ".join(map(str, y25))} = {y25.sum()}. Rise = {y25.sum() - y24.sum()}; {y25.sum() - y24.sum()} ÷ {y24.sum()} × 100 = {pct:.2f}%, which is {pct:.1f}%. Add up the totals first: averaging the four category percentages gives the wrong answer.')

# ---------------- D5: 3x3 figure matrix (MCQ) ----------------
def D5():
    shapes = [['circle', 'square', 'tri'], ['square', 'tri', 'circle'], ['tri', 'circle', 'square']]
    fills = [['k', 'w', 'g'], ['w', 'g', 'k'], ['g', 'k', 'w']]
    dots = [[1, 2, 3], [2, 3, 1], [3, 1, 2]]
    FC = {'k': '#2a2a30', 'w': '#ffffff', 'g': '#a9adbd'}
    def cell(ax, x, y, shp, fill, nd, show=True):
        ax.add_patch(Rectangle((x, y), 1, 1, fc='white', ec='#999', lw=1.2))
        if not show:
            ax.text(x + .5, y + .5, '?', ha='center', va='center', fontsize=34, color='#999'); return
        cx, cy = x + .5, y + .55
        if shp == 'circle': p = Circle((cx, cy), 0.27, fc=FC[fill], ec=INK, lw=1.8)
        elif shp == 'square': p = Rectangle((cx - .25, cy - .25), .5, .5, fc=FC[fill], ec=INK, lw=1.8)
        else: p = RegularPolygon((cx, cy - 0.03), 3, radius=0.32, fc=FC[fill], ec=INK, lw=1.8)
        ax.add_patch(p)
        for k in range(nd):
            ax.add_patch(Circle((x + .5 + (k - (nd - 1) / 2) * 0.14, y + 0.12), 0.045, color=ACC))
    fig, ax = plt.subplots(figsize=(4.2, 4.2)); ax.set_aspect('equal'); ax.axis('off')
    for r in range(3):
        for c in range(3):
            cell(ax, c, 2 - r, shapes[r][c], fills[r][c], dots[r][c], show=not (r == 2 and c == 2))
    ax.set_xlim(-0.05, 3.05); ax.set_ylim(-0.05, 3.05)
    fig.savefig(f'{IMG}/D5_q.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    true = ('square', 'w', 2)
    cands = [('true', true), ('d1', ('square', 'k', 2)), ('d2', ('tri', 'w', 2)), ('d3', ('square', 'w', 3))]
    rng = np.random.default_rng(14); perm = rng.permutation(4); cands = [cands[i] for i in perm]; files = []
    for i, (k, (s_, f_, d_)) in enumerate(cands):
        fig, ax = plt.subplots(figsize=(1.6, 1.6)); ax.set_aspect('equal'); ax.axis('off'); cell(ax, 0, 0, s_, f_, d_)
        ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05)
        fn = f'D5_o{i}.png'; fig.savefig(f'{IMG}/{fn}', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig); files.append(fn)
    save_q('D5', sec='MCQ', mod='M9', q='Which option completes the grid?', figs=['D5_q.png'], opts_img=files, ans=[k for k, _ in cands].index('true'),
           exp='Three separate rules run through the grid, and each row and each column contains every value exactly once. Shapes: circle, square, triangle. Fills: black, white, grey. Red dots: 1, 2, 3. The bottom row already has a triangle and a circle, a grey and a black fill, and 3 and 1 dots. So the missing cell is a white square with 2 dots. Each wrong option breaks just one of the three rules.')

# ---------------- D6: gestalt (MCQ) ----------------
def D6():
    fig, ax = plt.subplots(figsize=(5, 3.2)); ax.set_aspect('equal'); ax.axis('off')
    for g in range(4):
        for r in range(5):
            for c in range(2):
                ax.add_patch(Circle((g * 1.5 + c * 0.42, r * 0.42), 0.12, color=INK))
    ax.set_xlim(-0.4, 5.4); ax.set_ylim(-0.4, 2.1)
    fig.savefig(f'{IMG}/D6.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    opts = ['Similarity', 'Proximity', 'Closure', 'Continuity']
    save_q('D6', sec='MCQ', mod='M10', q='All the dots are identical, yet most people see four vertical bands rather than rows. Which Gestalt principle explains this?',
           figs=['D6.png'], opts_txt=opts, ans=1,
           exp='Proximity: elements that sit close together are seen as a group. The gaps between pairs of columns are wider than the gaps inside each pair, so the eye groups the dots into four bands. Similarity would need differences in colour or shape, but every dot is the same.')

# ---------------- D7: subtractive colour (MCQ) ----------------
def D7():
    H, W = 420, 460; img = np.ones((H, W, 3))
    yy, xx = np.mgrid[0:H, 0:W]
    circles = {'C': ((170, 160), (0, 1, 1)), 'M': ((290, 160), (1, 0, 1)), 'Y': ((230, 265), (1, 1, 0))}
    for k, ((cx, cy), col) in circles.items():
        m = (xx - cx) ** 2 + (yy - cy) ** 2 < 115 ** 2
        for ch in range(3): img[..., ch] = np.where(m, img[..., ch] * (0.08 + 0.92 * col[ch]), img[..., ch])
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for t, (x, y) in {'P': (172, 245), 'Q': (230, 190), 'R': (318, 245)}.items():
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill='white', outline=(30, 30, 30), width=2); d.text((x - 9, y - 16), t, font=f, fill=(30, 30, 30))
    for t, (x, y) in {'Cyan': (95, 70), 'Magenta': (300, 50), 'Yellow': (195, 380)}.items():
        d.text((x, y), t, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18), fill=(60, 60, 60))
    im.save(f'{IMG}/D7.png')
    opts = ['Green', 'Blue', 'Red', 'Black']
    save_q('D7', sec='MCQ', mod='M10', q='Three transparent printing inks, cyan, magenta and yellow, are printed in overlapping circles on white paper. What colour is the region marked <b>P</b>, where only cyan and yellow overlap?',
           figs=['D7.png'], opts_txt=opts, ans=0,
           exp='Inks subtract light. Cyan absorbs red and yellow absorbs blue, so where both overlap only green is reflected. Magenta over yellow gives red (R), cyan over magenta gives blue, and all three together give near-black (Q).')

# ---------------- D8: UI controls (MCQ) ----------------
def D8():
    W, H = 520, 760; im = Image.new('RGB', (W, H), (246, 246, 249)); d = ImageDraw.Draw(im)
    F = lambda s, b=False: load_font('Inter', s)
    d.rounded_rectangle((10, 10, W - 10, H - 10), 36, outline=(40, 40, 46), width=4, fill=(255, 255, 255))
    d.text((40, 40), 'Checkout', font=F(30), fill=(20, 20, 24))
    y = 110
    def label(t, yy, tag):
        d.text((40, yy), t, font=F(19), fill=(60, 60, 66)); d.text((W - 60, yy - 4), tag, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26), fill=(200, 30, 30))
    label('Delivery slot (choose one)', y, 'A'); y += 38
    for i, t in enumerate(['Morning 9–12', 'Afternoon 12–4', 'Evening 4–8']):
        d.rounded_rectangle((44, y, 68, y + 24), 5, outline=(60, 60, 66), width=2, fill=(31, 95, 191) if i in (0, 2) else (255, 255, 255))
        if i in (0, 2): d.line((49, y + 12, 55, y + 18, 63, y + 6), fill='white', width=3)
        d.text((82, y), t, font=F(19), fill=(30, 30, 34)); y += 36
    y += 18; label('Gift wrap', y, 'B'); y += 40
    d.rounded_rectangle((44, y, 104, y + 32), 16, fill=(31, 95, 191)); d.ellipse((74, y + 3, 100, y + 29), fill='white'); d.text((118, y + 4), 'On', font=F(19), fill=(30, 30, 34)); y += 66
    label('Payment method (choose one)', y, 'C'); y += 38
    for i, t in enumerate(['UPI', 'Card', 'Cash on delivery']):
        d.ellipse((44, y, 68, y + 24), outline=(60, 60, 66), width=2)
        if i == 0: d.ellipse((50, y + 6, 62, y + 18), fill=(31, 95, 191))
        d.text((82, y), t, font=F(19), fill=(30, 30, 34)); y += 36
    y += 18; label('Tip for the rider', y, 'D'); y += 44
    d.line((50, y + 10, W - 70, y + 10), fill=(200, 200, 208), width=6); d.line((50, y + 10, 230, y + 10), fill=(31, 95, 191), width=6)
    d.ellipse((218, y - 4, 246, y + 24), fill='white', outline=(31, 95, 191), width=3); d.text((W - 150, y + 22), '₹ 30', font=F(18), fill=(60, 60, 66))
    d.rounded_rectangle((40, H - 110, W - 40, H - 50), 14, fill=(20, 20, 24)); d.text((W / 2 - 52, H - 96), 'Pay now', font=F(22), fill='white')
    im.save(f'{IMG}/D8.png')
    save_q('D8', sec='MCQ', mod='M11', q='On this checkout screen, which control (A–D) is the wrong kind of control for its job?',
           figs=['D8.png'], opts_txt=['A', 'B', 'C', 'D'], ans=0,
           exp='A delivery slot is a single choice, but A uses checkboxes, which let the user tick several slots (two are ticked here). It should use radio buttons, like C. A toggle (B) suits an on/off setting that takes effect at once, and a slider (D) suits choosing an amount from a range.')

# ---------------- D9: animation timing (MCQ) ----------------
def D9():
    g = 9.8; v0 = 7.0; dt = 0.13
    t = np.arange(0, 2 * v0 / g + 1e-9, dt)[:11]
    x = 0.9 * t * 5; y = v0 * t - 0.5 * g * t * t
    bad = 6; y2 = y.copy(); y2[bad] = (y[bad - 1] + y[bad + 1]) / 2 + 0.55
    fig, ax = plt.subplots(figsize=(7.2, 3.2)); ax.set_aspect('equal'); ax.axis('off')
    ax.plot([-0.4, x[-1] + 0.6], [-0.18, -0.18], color=INK, lw=2)
    for i, (a, b) in enumerate(zip(x, y2)):
        ax.add_patch(Circle((a, b + 0.0), 0.16, fc='#f5e2b8' if i else '#e8b44c', ec=INK, lw=1.4, alpha=0.95))
        ax.text(a, b + 0.32, str(i + 1), ha='center', fontsize=10, color=ACC, weight='bold')
    ax.set_xlim(-0.5, x[-1] + 0.7); ax.set_ylim(-0.4, y.max() + 0.7)
    fig.savefig(f'{IMG}/D9.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    nums = [bad + 1, 3, 9, 1]
    opts = [f'Position {n}' for n in nums]; rng = np.random.default_rng(2); perm = rng.permutation(4); opts = [opts[i] for i in perm]
    save_q('D9', sec='MCQ', mod='M11', q='An animator draws a thrown ball at equal time intervals (numbered). Which position breaks the natural timing of the throw?',
           figs=['D9.png'], opts_txt=opts, ans=opts.index(f'Position {bad + 1}'),
           exp=f'In a real throw, the vertical gaps between frames shrink steadily on the way up, reach a minimum at the top (the ball slows down there: "slow in, slow out"), and grow on the way down. Position {bad + 1} sits too high: the ball rises again after already starting to fall, so the spacing breaks the smooth arc.')

# ---------------- D10: ergonomics (MSQ) ----------------
def D10():
    opts = ['Knee clearance under the desk from the 95th percentile seated knee height', 'Height of the shelf above the desk from the 95th percentile seated reach',
            'Seat width from the 95th percentile hip breadth', 'Lamp switch placed within the 5th percentile forward reach']
    save_q('D10', sec='MSQ', mod='M11', q='A designer is setting the sizes of a study carrel (desk with a shelf) for a public library used by adults of all sizes. Which choices are correct?',
           figs=[], opts_txt=opts, ans=[0, 2, 3],
           exp='Clearance dimensions (knee room, seat width) come from the 95th percentile, so large users fit. Reach dimensions (the shelf, the switch) come from the 5th percentile, so small users can still reach them. Basing the shelf height on the 95th percentile reach would put it out of reach for most people.')

# ---------------- D11, D12, D15: culture GK (MCQ) ----------------
def D11():
    opts = ['Arts and Crafts → Art Nouveau → De Stijl → Memphis', 'Art Nouveau → Arts and Crafts → De Stijl → Memphis', 'Arts and Crafts → De Stijl → Art Nouveau → Memphis', 'De Stijl → Arts and Crafts → Memphis → Art Nouveau']
    save_q('D11', sec='MCQ', mod='M12', q='Which option lists these design movements from earliest to latest: De Stijl, Memphis, Arts and Crafts, Art Nouveau?', figs=[], opts_txt=opts, ans=0,
           exp='Arts and Crafts (1860s, William Morris) → Art Nouveau (about 1890–1910) → De Stijl (1917, Rietveld and Mondrian) → Memphis (1981, Ettore Sottsass).')

def D12():
    opts = ['Lost-wax casting', 'Repoussé (hammering from behind)', 'Forging', 'Enamelling on copper']
    save_q('D12', sec='MCQ', mod='M12', q='Dhokra metal figures, from tribal craftspeople in Chhattisgarh, West Bengal and Odisha, are made by:', figs=[], opts_txt=opts, ans=0,
           exp='Dhokra is one of the oldest lost-wax (cire perdue) casting traditions. A wax model is wrapped in clay; the wax is melted out and replaced with molten brass. That is why each piece is unique and has fine thread-like surface detail.')

def D15():
    opts = ['Tying and dyeing the threads in a pattern before they are woven', 'Printing the finished cloth with carved wooden blocks', 'Embroidering the pattern onto plain woven cloth', 'Painting the pattern onto the cloth with a pen (kalam)']
    save_q('D15', sec='MCQ', mod='M12', q='The blurred-edge patterns of Pochampally ikat (Telangana) come from:', figs=[], opts_txt=opts, ans=0,
           exp='In ikat, bundles of thread are tied and dyed (resist-dyed) before weaving. When the threads are set up on the loom, the pattern appears, and its edges are soft because the threads never line up perfectly. Block printing is Bagru or Sanganer; painting with a kalam is Kalamkari.')

# ---------------- D13: mobile balance (MCQ) ----------------
def D13():
    fig, ax = plt.subplots(figsize=(6.4, 4.6)); ax.set_aspect('equal'); ax.axis('off')
    s = 0.1
    ax.plot([0, 0], [5.2, 4.4], color=INK, lw=1.5)
    ax.plot([-25 * s, 30 * s], [4.4, 4.4], color=INK, lw=4)
    ax.plot([-25 * s, -25 * s], [4.4, 3.3], color=INK, lw=1.2); ax.add_patch(Rectangle((-25 * s - 0.35, 2.75), 0.7, 0.55, fc='#e8b44c', ec=INK, lw=1.4)); ax.text(-25 * s, 3.02, 'P', ha='center', va='center', fontsize=14, weight='bold')
    ax.plot([30 * s, 30 * s], [4.4, 3.3], color=INK, lw=1.2)
    ax.plot([30 * s - 10 * s, 30 * s + 15 * s], [3.3, 3.3], color=INK, lw=4)
    ax.plot([20 * s, 20 * s], [3.3, 2.4], color=INK, lw=1.2); ax.add_patch(Rectangle((20 * s - 0.3, 1.9), 0.6, 0.5, fc='#c9cde0', ec=INK, lw=1.4)); ax.text(20 * s, 2.15, '6 g', ha='center', va='center', fontsize=11)
    ax.plot([45 * s, 45 * s], [3.3, 2.4], color=INK, lw=1.2); ax.add_patch(Rectangle((45 * s - 0.3, 1.9), 0.6, 0.5, fc='#c9cde0', ec=INK, lw=1.4)); ax.text(45 * s, 2.15, 'X', ha='center', va='center', fontsize=12, weight='bold')
    def dim(x0, x1, y, t):
        ax.annotate('', xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<->', color='#666', lw=1)); ax.text((x0 + x1) / 2, y + 0.12, t, ha='center', fontsize=10, color='#444')
    dim(-25 * s, 0, 4.75, '25 cm'); dim(0, 30 * s, 4.75, '30 cm'); dim(20 * s, 30 * s, 3.6, '10 cm'); dim(30 * s, 45 * s, 3.6, '15 cm')
    ax.set_xlim(-3.4, 5.2); ax.set_ylim(1.6, 5.4)
    fig.savefig(f'{IMG}/D13.png', dpi=120, bbox_inches='tight', facecolor='white'); plt.close(fig)
    X = 6 * 10 / 15; P = (6 + X) * 30 / 25
    opts = [P, 6 + X, 6 * 30 / 25, 15.0]
    opts = [f'{o:g} g' for o in opts]; rng = np.random.default_rng(4); perm = rng.permutation(4); opts = [opts[i] for i in perm]
    save_q('D13', sec='MCQ', mod='M7', q='The mobile hangs perfectly level at both levels. The rods and strings weigh nothing. What is the mass of P?',
           figs=['D13.png'], opts_txt=opts, ans=opts.index(f'{P:g} g'),
           exp=f'Balance the lower rod first: 6 g × 10 cm = X × 15 cm, so X = {X:g} g. The lower rod then hangs a total of 6 + {X:g} = {6 + X:g} g at 30 cm from the top pivot. Top rod: P × 25 = {6 + X:g} × 30, so P = {P:g} g.')

# ---------------- D14: typography anatomy (MCQ) ----------------
def D14():
    f = load_font('Lora', 190); text = 'Hxdgy'
    d0 = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    W = d0.textbbox((0, 0), text, font=f)[2] + 260; H = 380
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    x0, base = 150, 270
    asc, desc = f.getmetrics()
    d.text((x0, base - asc), text, font=f, fill=(30, 30, 34))
    bx = d.textbbox((x0, base - asc), 'x', font=f); xh_top = bx[1]
    bH = d.textbbox((x0, base - asc), 'H', font=f); cap_top = bH[1]
    for yy, col in ((base, (31, 95, 191)), (xh_top, (31, 95, 191)), (cap_top, (180, 180, 190))):
        for xx in range(20, W - 20, 14): d.line((xx, yy, xx + 7, yy), fill=col, width=2)
    d.line((90, xh_top, 90, base), fill=(200, 30, 30), width=4)
    for yy, s_ in ((xh_top, 1), (base, -1)): d.polygon([(90, yy), (80, yy + 16 * s_), (100, yy + 16 * s_)], fill=(200, 30, 30))
    d.text((45, (xh_top + base) / 2 - 18), 'X', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30), fill=(200, 30, 30))
    im.save(f'{IMG}/D14.png'); finish(f'{IMG}/D14.png')
    opts = ['Cap height', 'x-height', 'Ascender height', 'Leading']
    save_q('D14', sec='MCQ', mod='M10', q='In the figure, what does the distance marked <b>X</b> measure?', figs=['D14.png'], opts_txt=opts, ans=1,
           exp='X runs from the baseline (where the letters sit) up to the top of lowercase letters without ascenders, such as x. That is the x-height. Cap height reaches the top of the capital H (the grey line), and ascenders (such as the d) rise above it. Leading is the space between lines of text.')

# ---------------- A9: machined part surface count (NAT) ----------------
def A9():
    b = trimesh.creation.box(extents=(4, 3, 2)); b.apply_translation((2, 1.5, 1))
    step = trimesh.creation.box(extents=(1.6, 3.2, 1.0)); step.apply_translation((3.2, 1.5, 1.5 + 0.01))
    vg = trimesh.creation.extrude_polygon(Polygon([(0.9, 2.01), (1.5, 1.2), (2.1, 2.01)]), 3.4)
    vg.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); vg.apply_translation((0, 3.2, 0))
    vg.apply_transform(trimesh.transformations.rotation_matrix(0, [0, 0, 1]))
    slot = trimesh.creation.box(extents=(0.8, 1.0, 1.2)); slot.apply_translation((3.2, 0.5 - 0.01, 0.5 - 0.0))
    ch = trimesh.creation.extrude_polygon(Polygon([(-0.01, 1.4), (0.6, 2.01), (-0.01, 2.01)]), 3.4)
    ch.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); ch.apply_translation((0, 3.2, 0))
    part = b.difference(step).difference(vg).difference(slot)
    part2 = part.difference(ch)
    assert part2.is_watertight
    part = part2
    part.merge_vertices()
    n = planar_surface_count(part)
    # visibility check: every facet group visible in one of the two views (except the bottom)
    facets = [list(f) for f in part.facets]; inf = set(i for f in facets for i in f)
    groups = facets + [[i] for i in range(len(part.faces)) if i not in inf]
    bottom = [gi for gi, g in enumerate(groups) if np.allclose(part.face_normals[g[0]], [0, 0, -1])]
    cols = id_colors(len(groups))
    def idview(direction):
        reset_tech((600, 600)); bpy.context.scene.render.filter_size = 0.01
        fm = np.zeros(len(part.faces), int)
        for gi, g in enumerate(groups): fm[g] = gi
        mats = [flat_mat(f'id{gi}', tuple(srgb2lin(c) for c in col)) for gi, col in enumerate(cols)]
        ob = add_mesh(part, 'p', mats=mats, face_mats=fm)
        cam = camera(target=(2, 1.5, 1), direction=direction); fit_ortho(cam, [ob], 1.2)
        render('x', f'{_TMP}/a9id.png'); a = np.asarray(Image.open(f'{_TMP}/a9id.png').convert('RGB')).astype(int)
        return [int((np.abs(a - np.array(c)).max(axis=2) <= 3).sum()) for c in cols]
    v1 = idview(iso_dir(35, 30)); v2 = idview(iso_dir(215, 30))
    unseen = [gi for gi in range(len(groups)) if v1[gi] < 150 and v2[gi] < 150]
    assert set(unseen) <= set(bottom), (unseen, bottom)
    for i, dr in enumerate((iso_dir(35, 30), iso_dir(215, 30))):
        reset_tech((700, 640)); ob = tech_mesh(part, 'p', buckets=20)
        cam = camera(target=(2, 1.5, 1), direction=dr); fit_ortho(cam, [ob], 1.15)
        freestyle(thickness=2.0, crease=150); f = f'A9_v{i+1}.png'; render('x', f'{IMG}/{f}'); finish(f'{IMG}/{f}')
    save_q('A9', sec='NAT', mod='M1', q='A machined block is shown from the front-right (Figure 1) and from the back-left (Figure 2). Its bottom is one flat face. Counting the bottom, how many flat surfaces does it have in total?',
           figs=['A9_v1.png', 'A9_v2.png'], figcaps=['Figure 1', 'Figure 2'], ans={'v': n, 'tol': 0},
           exp=f'Count by direction so nothing is counted twice: top-facing faces, the four side directions, the sloping faces of the V-groove and the chamfer, and the faces inside the step and the slot. Remember that one long face interrupted by a cut becomes two faces, and that the V-groove adds two sloping faces. The total, including the bottom, is {n}.')

if __name__ == '__main__':
    import sys
    from shapely.geometry import Polygon
    for name in sys.argv[1:]:
        globals()[name]()
