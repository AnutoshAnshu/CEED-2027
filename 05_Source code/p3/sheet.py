import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import sys, json, glob, os, textwrap
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype((CEED_ROOT + '/p2/fonts/Inter.ttf'), 15)
def card(d, W=520):
    q = json.load(open(glob.glob(d + '/*.json')[0]))
    ims = [Image.open(f'{d}/{f}').convert('RGB') for f in q.get('figs', [])]
    opts = [Image.open(f'{d}/{f}').convert('RGB') for f in q.get('opts_img', [])]
    txt = textwrap.fill(f"{q['id']} {q['sec']} ans={q['ans']} t={q.get('t')} | " + q['q'].replace('<b>', '').replace('</b>', ''), 70)
    if q.get('opts_txt'): txt += '\n' + '\n'.join(textwrap.fill(f'{"ABCD"[i]}) {o}', 70) for i, o in enumerate(q['opts_txt']))
    th = 18 * (txt.count('\n') + 1) + 8
    rows = []
    for im in ims: im.thumbnail((W, 300)); rows.append(im)
    if opts:
        w = W // len(opts); strip = Image.new('RGB', (W, 140), 'white')
        for i, o in enumerate(opts):
            o.thumbnail((w - 8, 125)); strip.paste(o, (i * w + 4, 12)); ImageDraw.Draw(strip).text((i * w + 4, 0), 'ABCD'[i], fill=(200, 0, 0), font=F)
        rows.append(strip)
    H = th + sum(r.height + 6 for r in rows)
    c = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(c); dr.multiline_text((4, 4), txt, fill=(0, 0, 0), font=F)
    y = th
    for r in rows: c.paste(r, (0, y)); y += r.height + 6
    return c
dirs = sys.argv[2:]; cards = [card(d) for d in dirs]
cols = 2; W = 520 * cols + 10
rowsH = []
for i in range(0, len(cards), cols): rowsH.append(max(c.height for c in cards[i:i + cols]))
S = Image.new('RGB', (W, sum(rowsH) + 10 * len(rowsH)), (200, 200, 200)); y = 0
for r, i in enumerate(range(0, len(cards), cols)):
    for k, c in enumerate(cards[i:i + cols]): S.paste(c, (k * 525, y))
    y += rowsH[r] + 10
S.save(sys.argv[1]); print(S.size)
