"""Audit capture, part 2: a gym day and a run day opened, the exercise video sheet, and a finished day."""
import re, json, os, datetime, copy
exec(open('test/ux_audit.py').read().split("EVE = '")[0])
EVE = '2026-12-30T18:30:00+02:00'
metrics = json.load(open(f'{OUT}/metrics.json'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    fxp = b.new_page(); fxp.route(re.compile(r'https://fonts\..*'), lambda r: r.abort()); fxp.goto('http://localhost:8765/test/blank.html'); state['programs'] = fxp.evaluate(H + ';window.__FX.program'); fxp.close()
    for th in os.environ.get('THEMES','light,dark').split(','):
        for k in ['gym', 'run']:
            pg = page(b, th, EVE); pg.goto('http://localhost:8765/index.html'); settle(pg); pg.keyboard.press('Escape')
            for step in [0, 1, 1, 1, 1, 1, 1, -7, -1, -1]:
                if step: pg.click('[data-a=day][data-v="%d"]' % (1 if step > 0 else -1)) if abs(step) == 1 else [pg.click('[data-a=day][data-v="-1"]') for _ in range(7)]; pg.wait_for_timeout(250)
                q = pg.query_selector(f'#app [data-a=open][data-k={k}]')
                if q: break
            if not q: print('no', k, 'day'); pg.close(); continue
            q.click(); pg.wait_for_timeout(700); shot(pg, th, 'day_' + k, metrics)
            if k == 'gym':
                v = pg.query_selector('#app [data-vid]')
                if v:
                    v.click(); pg.wait_for_timeout(800); shot(pg, th, 'video_sheet', metrics, full=False)
            pg.close()
    b.close()
json.dump(metrics, open(f'{OUT}/metrics.json', 'w'), indent=1)
