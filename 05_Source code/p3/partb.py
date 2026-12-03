"""Part B generator: five compulsory questions in the 2020–2026 format, predicted for 2027."""
import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import os, json, numpy as np, cairosvg, io
from PIL import Image, ImageDraw, ImageFont
ICONS = (CEED_ROOT + '/p3/icons/package/icons')
FD = (CEED_ROOT + '/p2/fonts')
def font(sz, fam='Inter', var='Medium'):
    f = ImageFont.truetype(f'{FD}/{fam}.ttf', sz)
    try: f.set_variation_by_name(var)
    except Exception: pass
    return f

# ---------------- Q1 Sketching ----------------
PLACES = ['a crowded railway platform as a train arrives', 'a roadside tea stall during heavy monsoon rain', 'a school classroom just before the exam bell', 'a home kitchen on the morning of Diwali',
          'a hospital waiting room late at night', 'a weekly vegetable market (haat)', 'a wedding dining hall at peak time', 'a public park on a Sunday morning', 'a barber shop on a busy afternoon',
          'a city bus stop in the rush hour', 'a library reading room during exam season', 'a temple courtyard during a festival', 'a metro coach at 9 am', 'a beach in the evening with vendors and families',
          'a small-town cycle repair shop', 'a children\'s birthday party in a living room', 'an airport security queue', 'a village well or hand-pump in summer', 'a cricket match in a narrow street (gully)',
          'a crowded ATM queue on salary day', 'a design studio the night before a deadline', 'a cinema hall during the interval']
POVS = ['a CCTV camera fixed high in one corner, looking down', 'a cat hiding under a table', 'a pigeon sitting on an overhead wire', 'a toddler sitting on the floor', 'a ceiling fan, looking straight down',
        'a goldfish inside a round bowl', 'a street dog lying at the entrance', 'a ladybird on a leaf at ground level', 'a person lying on a stretcher', 'a drone hovering just above head height',
        'a tall giraffe-like lamp post', 'a small ant on the floor']
CHARS = [('Chinu', 'a 7-year-old girl'), ('Raju', 'a 9-year-old boy with large spectacles'), ('Dadi', 'a 70-year-old grandmother'), ('Moti', 'a round, fluffy street dog'), ('Tukku', 'a small robot shaped like a pressure cooker'),
         ('Bablu', 'a tired delivery rider'), ('Meera', 'a college student carrying a big portfolio'), ('Gappu', 'a chubby pet rabbit')]
ACTIONS = ['tries to catch a kite stuck in a tall tree', 'carries a very full glass of milk up the stairs', 'sees a huge dog for the first time', 'tries to blow out candles on a cake in strong wind',
           'slips on a banana peel but saves the ice-cream', 'reaches for a jar on the top shelf', 'wakes up late and rushes to catch the school bus', 'finds a frog inside a shoe',
           'tries to fold a large map in the wind', 'jumps over a puddle and misjudges the distance', 'opens a gift box and something springs out', 'tries to take a selfie with a monkey']
def q1(rng):
    k = rng.choice(['pov', 'seq', 'pov', 'mem'])
    if k == 'pov':
        place = PLACES[rng.integers(len(PLACES))]; pov = POVS[rng.integers(len(POVS))]
        p = (f'Draw <b>{place}</b> as seen from the point of view of <b>{pov}</b>. Show at least four people (or animals) doing different things, with clear body language and expressions. '
             'The viewpoint must be obvious from the drawing: use the correct perspective, eye level and foreshortening. Show the setting with relevant props.')
        crit = [('Point of view, perspective and foreshortening', 5), ('Human figures: action, gesture, expression', 5), ('Composition, environment and props', 5), ('Line quality, light and shade', 5)]
    elif k == 'seq':
        nm, who = CHARS[rng.integers(len(CHARS))]; act = ACTIONS[rng.integers(len(ACTIONS))]
        p = (f'<b>{nm}</b> is {who}. In <b>four frames</b>, draw {nm} as {nm.split()[0]} {act}. Show the anticipation before the action, the action, and the reaction after it. '
             'Keep the character consistent (proportions, clothes, features) across the frames, and exaggerate poses and expressions the way an animator would. Number the frames.')
        crit = [('Character consistency across frames', 5), ('Anticipation, action and follow-through', 5), ('Expression and exaggeration', 5), ('Clarity of sequence and line quality', 5)]
    else:
        objs = ['an auto-rickshaw turning a corner, seen from a low angle', 'a pressure cooker whistling on a gas stove, seen from above at 45°', 'a bicycle leaning on a wall, seen from the rear wheel',
                'a ceiling fan seen from directly below a bed', 'a staircase seen from the bottom step, looking up', 'a hand holding a smartphone, seen from the person\'s own eyes',
                'a pair of worn-out sports shoes, one lying on its side', 'a school bag spilling its contents onto a desk']
        p = (f'From memory, draw <b>{objs[rng.integers(len(objs))]}</b>. Include the hands or figure of whoever is using it. Use correct perspective and proportion, and render material and texture with pencil shading.')
        crit = [('Perspective and proportion', 5), ('Observation and detail from memory', 5), ('Human interaction and gesture', 5), ('Rendering: light, shade and texture', 5)]
    return dict(n=1, type='Sketching', prompt=p, materials='Black/graphite pencils only. No colour.', minutes=25, criteria=crit)

# ---------------- Q2 Creativity ----------------
SYMS = ['bike', 'umbrella', 'key', 'clock', 'cat', 'rocket', 'bus', 'megaphone', 'camera', 'lightbulb', 'anchor', 'feather', 'scissors', 'balloon', 'music', 'bird', 'fish', 'ghost', 'cloud-rain',
        'crown', 'gift', 'hammer', 'plane', 'sun', 'moon', 'footprints', 'glasses', 'coffee', 'mailbox', 'ticket', 'map', 'compass', 'dog', 'tent', 'sailboat', 'snail', 'shell', 'guitar', 'magnet', 'tree-palm', 'turtle', 'rabbit', 'bell', 'flower', 'drum', 'book-open', 'train-front', 'paintbrush']
def icon_png(name, size=120):
    p = f'{ICONS}/{name}.svg'
    svg = open(p).read().replace('stroke="currentColor"', 'stroke="#1d1d1f"').replace('stroke-width="2"', 'stroke-width="1.6"')
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size))).convert('RGBA')
def symbol_strip(names, path):
    n = len(names); W = 170 * n + 20; im = Image.new('RGB', (W, 222), 'white'); d = ImageDraw.Draw(im)
    for i, nm in enumerate(names):
        x = 20 + i * 170; d.rectangle([x, 16, x + 150, 166], outline=(40, 40, 40), width=2)
        ic = icon_png(nm, 110); im.paste(ic, (x + 20, 36), ic)
        d.text((x + 75, 196), str(i + 1), fill=(40, 40, 40), font=font(34, 'Inter', 'SemiBold'), anchor='mm')
    im.save(path)
ELEMENTS = [('a circle and a short straight line', 'circle'), ('a triangle', 'triangle'), ('two parallel lines', 'lines'), ('a spiral', 'spiral'), ('a semicircle', 'semi'), ('a zig-zag line', 'zig'),
            ('a square with one rounded corner', 'rsq'), ('three dots in a row', 'dots')]
def element_img(code, path):
    im = Image.new('RGB', (260, 200), 'white'); d = ImageDraw.Draw(im); c = (25, 25, 25)
    if code == 'circle': d.ellipse([70, 50, 150, 130], outline=c, width=5); d.line([170, 150, 220, 150], fill=c, width=5)
    elif code == 'triangle': d.polygon([(130, 30), (60, 160), (200, 160)], outline=c, width=5)
    elif code == 'lines': d.line([60, 60, 200, 60], fill=c, width=5); d.line([60, 120, 200, 120], fill=c, width=5)
    elif code == 'spiral':
        t = np.linspace(0, 5 * np.pi, 300); r = 4 + 6 * t; d.line(list(zip(130 + r * np.cos(t) * 0.9, 100 + r * np.sin(t) * 0.9)), fill=c, width=5)
    elif code == 'semi': d.arc([60, 40, 200, 180], 180, 360, fill=c, width=5); d.line([60, 110, 200, 110], fill=c, width=5)
    elif code == 'zig': d.line([(40, 140), (80, 60), (120, 140), (160, 60), (200, 140)], fill=c, width=5)
    elif code == 'rsq': d.rounded_rectangle([70, 40, 190, 160], radius=0, outline=c, width=5); d.rectangle([150, 120, 195, 165], fill='white'); d.arc([110, 80, 190, 160], 0, 90, fill=c, width=5)
    else:
        for x in (80, 130, 180): d.ellipse([x - 10, 90, x + 10, 110], fill=c)
    im.save(path)
def q2(rng, out):
    k = rng.choice(['story', 'story', 'ten'])
    if k == 'story':
        names = list(rng.choice(SYMS, 6, replace=False)); symbol_strip(names, f'{out}/b2.png')
        p = ('Create a story in <b>four frames</b> that uses <b>any four</b> of the six symbols shown. Each chosen symbol must play a real part in the story, not sit in the background. '
             'Give the story a title. Write the symbol numbers you used next to each frame. Do not add any text inside the frames except sound effects.')
        crit = [('Originality of the idea', 5), ('Use and transformation of the symbols', 5), ('Humour or surprise; story flow', 5), ('Visual clarity of frames and title', 5)]
        return dict(n=2, type='Creativity', prompt=p, materials='Pencils, colour pencils, crayons or sketch pens. No water colours.', minutes=24, criteria=crit, figs=['b2.png'], figcaps=['Symbols 1–6'])
    el, code = ELEMENTS[rng.integers(len(ELEMENTS))]; element_img(code, f'{out}/b2.png')
    p = (f'The figure shows <b>{el}</b>. In ten boxes, turn this element into <b>ten different objects, scenes or characters</b>. Add as few lines as possible, and keep the element recognisable in each. '
         'Give every box a short, witty title.')
    crit = [('Originality and range of ideas', 6), ('Economy of added lines', 4), ('Wit of titles and surprise', 5), ('Drawing clarity', 5)]
    return dict(n=2, type='Creativity', prompt=p, materials='Pencils or black sketch pen.', minutes=22, criteria=crit, figs=['b2.png'], figcaps=['Given element'])

# ---------------- Q3 Visual sensitivity ----------------
ICONSETS = [('a metro station', ['ticket counter', 'lift', 'drinking water', 'lost and found']), ('a hospital', ['emergency', 'pharmacy', 'X-ray', 'waiting area']),
            ('a cooking app', ['boil', 'chop', 'fry', 'serve']), ('a weather app for farmers', ['light rain', 'hailstorm', 'strong wind', 'heat wave']),
            ('a national park', ['no plastic', 'bird watching', 'campfire allowed', 'drinking water']), ('a laundry machine panel', ['quick wash', 'woollens', 'rinse only', 'child lock']),
            ('a music app', ['shuffle', 'repeat once', 'lyrics', 'sleep timer']), ('a railway coach', ['charging point', 'emergency chain', 'luggage rack', 'reserved for women']),
            ('a museum', ['audio guide', 'no flash photography', 'wheelchair route', 'cloakroom']), ('an e-scooter dashboard', ['battery low', 'eco mode', 'headlight', 'service due']),
            ('a library', ['return books', 'quiet zone', 'printing', 'reference only']), ('a smart kitchen stove', ['simmer', 'timer', 'gas leak', 'boil-over alert']),
            ('a school sports day', ['relay race', 'sack race', 'first aid', 'prize desk']), ('a co-working space', ['phone booth', 'printer', 'pantry', 'nap pod'])]
FONT_STYLES = [('Anton', 'AFR'), ('ArchivoBlack', 'KTM'), ('PlayfairDisplay', 'RAG'), ('Jost', 'OBS'), ('JosefinSans', 'WAN'), ('DMSerifDisplay', 'BEL')]
def font_sample(fam, letters, path):
    fp = {'Anton': '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf', 'ArchivoBlack': '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'}.get(fam, f'{FD}/{fam}.ttf')
    if not os.path.exists(fp): fp = f'{FD}/PlayfairDisplay.ttf'
    f = ImageFont.truetype(fp, 170)
    try: f.set_variation_by_name('Bold')
    except Exception: pass
    im = Image.new('RGB', (900, 260), 'white'); d = ImageDraw.Draw(im); d.text((450, 130), '  '.join(letters), fill=(15, 15, 15), font=f, anchor='mm'); im.save(path)
def q3(rng, out):
    k = rng.choice(['icons', 'icons', 'icons', 'font', 'logo'])
    if k == 'icons':
        ctx, funcs = ICONSETS[rng.integers(len(ICONSETS))]
        p = (f'Design a set of <b>four icons</b> for {ctx}: <b>{", ".join(funcs[:-1])} and {funcs[-1]}</b>. Use only black (solid shapes and/or strokes) inside four equal squares. '
             'All four must look like one family: same stroke weight, corner treatment, level of detail and visual style. Write the meaning below each square.')
        crit = [('Consistency of visual language across the set', 6), ('Recognisability of each meaning', 6), ('Simplicity and economy', 4), ('Craft: clean execution in black', 4)]
        return dict(n=3, type='Visual Sensitivity', prompt=p, materials='Black pencil or black sketch pen only.', minutes=22, criteria=crit)
    if k == 'font':
        fam, letters = FONT_STYLES[rng.integers(len(FONT_STYLES))]; font_sample(fam, list(letters), f'{out}/b3.png')
        new = ''.join(rng.choice(list('BCDEGHJMNPSUXYZ'), 4, replace=False))
        p = (f'The figure shows three letters from one typeface. Study its stroke contrast, terminals, proportions and spacing. Draw the letters <b>{", ".join(new)}</b> in the same style, large, and set the word '
             f'"<b>{new}</b>" as it would appear on a shop sign.')
        crit = [('Faithfulness to the style (contrast, terminals, proportion)', 8), ('Consistency between new letters', 5), ('Spacing of the word', 3), ('Craft and neatness', 4)]
        return dict(n=3, type='Visual Sensitivity', prompt=p, materials='Pencil and black sketch pen.', minutes=22, criteria=crit, figs=['b3.png'], figcaps=['Given letters'])
    orgs = [('Kala Kendra, a community art centre', 'KK'), ('Pani Bachao, a water-saving campaign', 'PB'), ('Cycle Saathi, a bicycle-sharing service', 'CS'), ('Hasta, a handloom co-operative', 'H'),
            ('Udaan, a kite festival', 'U'), ('Annapurna, a community kitchen', 'A')]
    o, ini = orgs[rng.integers(len(orgs))]
    p = (f'Design a logo for <b>{o}</b> that is built from the letter{"s" if len(ini) > 1 else ""} <b>{ini}</b>. Show three quick explorations, then develop the best one in black, and show it once at stamp size (2 cm).')
    crit = [('Concept: link between letters and meaning', 6), ('Visual simplicity and memorability', 5), ('Works at small size', 4), ('Exploration and craft', 5)]
    return dict(n=3, type='Visual Sensitivity', prompt=p, materials='Black pencil or sketch pen.', minutes=22, criteria=crit)

# ---------------- Q4 Form sensitivity (form images rendered separately) ----------------
PRODUCTS = ['a single-seat chair for a living room', 'a table lamp', 'an insulated tea flask', 'a portable Bluetooth speaker', 'a planter for a balcony railing', 'a door handle for a clinic',
            'a perfume bottle', 'a pen and phone stand for a desk', 'a ride-on toy for a 3-year-old', 'a kettle', 'a hand-held vacuum cleaner', 'a bird feeder', 'a sitar-shaped bookshelf', 'a night lamp for a child',
            'a rice dispenser for a kitchen', 'a coat hanger stand', 'a bicycle bell', 'a water bottle for trekking']
def q4(rng, out, form_png):
    prod = PRODUCTS[rng.integers(len(PRODUCTS))]
    p = (f'The figure shows an abstract form. Derive <b>{prod}</b> from this form. The character of the form must stay clearly visible in your product. '
         'Draw the product in two views (one 3D view and one other view of your choice), show how it is used with a hand or a human figure, and add the details that make it work (joints, openings, buttons, base). '
         'Render the surfaces with light and shade.')
    crit = [('Form retained and transformed meaningfully', 5), ('Form fits the function and use', 5), ('Relevant details and scale with the user', 5), ('Surface rendering: light, shade, material', 5)]
    return dict(n=4, type='Form Sensitivity', prompt=p, materials='Pencils; colour optional.', minutes=25, criteria=crit, figs=[form_png], figcaps=['Given form'])

# ---------------- Q5 Problem identification ----------------
SCEN = ['elderly people boarding and getting off a city bus', 'a family using a public toilet at a busy railway station', 'a delivery rider handing over an order at a gated apartment complex',
        'students eating lunch in a crowded college canteen', 'a street vendor selling fruit from a handcart through the monsoon', 'patients and attendants in a government hospital OPD queue',
        'a parent travelling on the metro with a baby in a pram', 'a visually impaired person using an ATM', 'residents charging electric scooters in a housing society',
        'a farmer bringing produce to a mandi (wholesale market)', 'a wedding guest finding food and seating at a large buffet', 'tourists using a hand-drawn heritage-walk map',
        'a home cook using a two-burner gas stove in a small kitchen', 'commuters buying tickets at a crowded suburban railway counter', 'a school child crossing a busy road outside the school gate',
        'people waiting for a shared auto-rickshaw at night', 'a shopkeeper running a small kirana store during a festival rush', 'office workers sharing one pantry in a co-working space',
        'devotees leaving footwear outside a crowded temple', 'a wheelchair user visiting a shopping mall']
def q5(rng):
    sc = SCEN[rng.integers(len(SCEN))]
    if rng.random() < 0.55:
        p = (f'Observe the situation of <b>{sc}</b>. Identify <b>five distinct problems</b> that people face. For each, make a quick sketch that shows the problem clearly and write a one-line caption. '
             '<b>Do not propose solutions.</b> Mark the problem you think is most serious and say why in one line.')
        crit = [('Insight: real, non-obvious problems', 6), ('Range: problems from different angles (user, system, environment)', 5), ('Visual clarity of each problem sketch', 5), ('Severity reasoning', 4)]
    else:
        p = (f'Think about <b>{sc}</b>. (a) Identify three problems and frame each as a "<b>How can we…</b>" statement. (b) Pick one statement and sketch <b>two different design solutions</b> for it, '
             'with short notes on how each would work. (This is the format introduced in 2026.)')
        crit = [('Quality of problem framing ("How can we…")', 6), ('Relevance and severity of chosen problems', 4), ('Two distinct, feasible solutions', 6), ('Clarity of sketches and notes', 4)]
    return dict(n=5, type='Problem Identification', prompt=p, materials='Pencils; colour optional.', minutes=24, criteria=crit)

def make_set(rng, out, form_png):
    os.makedirs(out, exist_ok=True)
    return [q1(rng), q2(rng, out), q3(rng, out), q4(rng, out, form_png), q5(rng)]
