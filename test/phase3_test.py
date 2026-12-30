"""Phase 3: Keep my plan setting, Describe a workout (mocked coach), cheer pop."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
OUT = '/tmp/p3'; os.makedirs(OUT, exist_ok=True)
state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
DRAFT = {"name": "Push day", "focus": "Chest, shoulders and triceps", "note": "",
         "exercises": [{"name": "Dumbbell bench press", "sets": 3, "target": "8-10", "rest": 90},
                       {"name": "Seated dumbbell shoulder press", "sets": 3, "target": "10", "rest": 90},
                       {"name": "Zorbatron press", "sets": 2, "target": "12", "rest": 60}]}
calls = []
def h5(route):
    u = route.request.url
    if '/functions/v1/coach' in u:
        calls.append(route.request.post_data); time.sleep(0.3)
        return route.fulfill(json=DRAFT)
    return handle(route)
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', h5); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(2500)
    pg.goto('http://localhost:8765/index.html#settings-coach'); pg.wait_for_timeout(900)
    res['keep_toggle'] = pg.query_selector('[data-k=keepPlan]') is not None
    if res['keep_toggle']:
        pg.click('[data-k=keepPlan]'); pg.wait_for_timeout(500)
        res['keep_saved'] = state['settings'].get('keepPlan')
    pg.goto('http://localhost:8765/index.html#build'); pg.wait_for_timeout(900)
    pg.click('[data-bx=step][data-v=gym]'); pg.wait_for_timeout(200)
    pg.click('[data-bx=desc]'); pg.wait_for_timeout(300)
    pg.click('[data-bx=descgo]'); pg.wait_for_timeout(200)
    res['short_err'] = pg.inner_text('.bdesc .ferr') if pg.query_selector('.bdesc .ferr') else None
    pg.fill('#bdtext', 'Push day, 45 minutes, dumbbells only'); pg.click('[data-bx=descgo]'); pg.wait_for_timeout(1800)
    res['coach_call'] = json.loads(calls[-1]) if calls else None
    res['open_session'] = pg.inner_text('.bsess.open .bhead') if pg.query_selector('.bsess.open .bhead') else None
    res['exercises'] = pg.evaluate("[...document.querySelectorAll('.bsess.open .bexh b')].map(x=>x.textContent)")
    pg.screenshot(path=OUT + '/draft.png', full_page=True)
    print(json.dumps(res, indent=1)); print('errors', errs); b.close()
