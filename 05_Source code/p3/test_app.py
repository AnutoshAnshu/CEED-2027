import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import json, subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '-d', (CEED_ROOT + '/p3/app')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
U = 'http://localhost:8765/'
D = '2026-12-02'
day = json.load(open(f'{CEED_ROOT}/p3/app/data/days/{D}.json'))
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('dialog', lambda d: d.accept())
    pg.goto(U); pg.wait_for_timeout(1200); pg.screenshot(path='/tmp/t_home.png', full_page=True)
    pg.goto(U + '#day/' + D); pg.wait_for_timeout(600); pg.screenshot(path='/tmp/t_day.png', full_page=True)
    pg.goto(U + '#a/' + D + '/exam'); pg.wait_for_timeout(800)
    for i, q in enumerate(day['partA']):
        if q['sec'] == 'NAT': pg.fill('#nat', str(q['ans']['v'])); pg.dispatch_event('#nat', 'input')
        elif q['sec'] == 'MCQ': pg.locator('.opt').nth(q['ans']).click()
        else:
            for a in q['ans']: pg.locator('.opt').nth(a).click()
        if i in (0, 9, 20, 30): pg.wait_for_timeout(300); pg.screenshot(path=f'/tmp/t_q{i}.png', full_page=True)
        if i < 43: pg.locator('.bbar button.p').click()
    pg.wait_for_timeout(1200)  # let per-question timer accrue on last question
    pg.locator('.top button.p').click(); pg.wait_for_timeout(1500)
    pg.screenshot(path='/tmp/t_res.png', full_page=True)
    print('result heading:', pg.locator('h1').first.inner_text())
    # Part B
    pg.goto(U + '#b/' + D); pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/t_b.png', full_page=True)
    # PYQ 2024: answer per key, submit
    man = json.load(open((CEED_ROOT + '/p3/app/data/manifest.json'))); P = man['pyq']['2024']
    pg.goto(U + '#pyq/2024'); pg.wait_for_timeout(800)
    rows = pg.locator('.sheet .r')
    for q in range(1, P['n'] + 1):
        k = P['ans'][str(q)]; r = rows.nth(q - 1)
        if k.get('drop'): continue
        if 'min' in k or 'acc' in k: r.locator('input').fill(str(k.get('acc', [k.get('min')])[0])); r.locator('input').dispatch_event('input')
        elif isinstance(k['v'], list):
            for L in k['v']: rows.nth(q - 1).locator('button.o', has_text=L).click(); rows = pg.locator('.sheet .r')
        else: rows.nth(q - 1).locator('button.o', has_text=k['v']).click(); rows = pg.locator('.sheet .r')
    pg.locator('.top button.p').click(); pg.wait_for_timeout(1000)
    print('pyq 2024:', pg.locator('h2').first.inner_text())
    pg.screenshot(path='/tmp/t_pyq.png', full_page=False)
    # lightbox
    pg.goto(U + '#a/' + D + '/learn'); pg.wait_for_timeout(800); pg.locator('.fig img').first.click(); pg.wait_for_timeout(300)
    print('lightbox:', pg.evaluate("getComputedStyle(document.querySelector('#lb')).display"))
    pg.goto(U + '#progress'); pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/t_prog.png', full_page=True)
    pg.goto(U + '#pacing'); pg.wait_for_timeout(500)
    b.close()
srv.terminate()
print('errors:', errs)
