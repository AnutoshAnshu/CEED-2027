import os as _os_r; CEED_ROOT = _os_r.environ.get('CEED_ROOT', _os_r.path.dirname(_os_r.path.dirname(_os_r.path.abspath(__file__)))).replace(chr(92), '/')  # = '05_Source code' (was /home/claude)
import json, subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766', '-d', (CEED_ROOT + '/p3/app')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U = 'http://localhost:8766/'; man = json.load(open((CEED_ROOT + '/p3/app/data/manifest.json'))); errs = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    for y in ['2022', '2023', '2025', '2026']:
        P = man['pyq'][y]; pg.goto(U + '#pyq/' + y); pg.wait_for_timeout(700)
        for q in range(1, P['n'] + 1):
            k = P['ans'][str(q)]; r = pg.locator('.sheet .r').nth(q - 1)
            if k.get('drop'): continue
            if 'min' in k or 'acc' in k:
                v = k['acc'][0] if 'acc' in k else (k['min'] + k['max']) / 2
                r.locator('input').fill(str(v)); r.locator('input').dispatch_event('input')
            elif isinstance(k['v'], list):
                for L in k['v']: pg.locator('.sheet .r').nth(q - 1).locator('button.o', has_text=L).click()
            else: pg.locator('.sheet .r').nth(q - 1).locator('button.o', has_text=k['v']).click()
        # one deliberate wrong MCQ answer to check negative marking
        last = P['n']; k = P['ans'][str(last)]
        if not k.get('drop'):
            wrong = [L for L in 'ABCD' if L != k['v']][0]; pg.locator('.sheet .r').nth(last - 1).locator('button.o', has_text=wrong).click()
        pg.locator('.top button.p').click(); pg.wait_for_timeout(800)
        mcq = [s for s in P['secs'] if s['t'] == 'MCQ'][0]
        print(y, pg.locator('h2').first.inner_text(), '| expected', P['total'] - mcq['m'] - mcq['neg'] if not k.get('drop') else P['total'])
    b.close()
srv.terminate(); print('errors', errs)
