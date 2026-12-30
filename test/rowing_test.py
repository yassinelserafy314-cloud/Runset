"""On-water rowing: builder preset, Today card, piece timer, logging, Apple-Health-style done card, share card data."""
import re, json, time, sys, os, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
OUT = '/tmp/row'; os.makedirs(OUT, exist_ok=True)
DOW = (datetime.date.today().weekday() + 1) % 7  # JS getDay
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme='light')
    pg = ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); prog = pg.evaluate(H + ';window.__FX.program')
    prog['sports'] = [{"id": "s-row", "name": "Rowing", "emoji": "🚣", "kind": "row", "row": {"warm": 10, "reps": 4, "on": 8, "unit": "min", "spm": 22, "rest": 3, "cool": 5}, "days": [DOW], "time": "06:30", "min": 56, "place": "Nile, Maadi"}]
    prog.pop('tennisDays', None); state['programs'] = prog
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(2500)
    t = pg.inner_text('#app')
    res['card_title'] = 'Rowing · 4 × 8 min' in t
    res['desc'] = '22 strokes/min' in t and 'about' in t
    pg.screenshot(path=OUT + '/today.png', full_page=True)
    pg.click('[data-a=rowtimer]'); pg.wait_for_timeout(400)
    res['timer'] = pg.inner_text('#timer .lab') if pg.query_selector('#timer.show') else None
    pg.click('#timer [data-a=tskip]'); pg.wait_for_timeout(1300)
    res['timer2'] = pg.inner_text('#timer .lab') if pg.query_selector('#timer.show') else None
    pg.click('#timer [data-a=tstop]'); pg.wait_for_timeout(200)
    pg.click('[data-a=open][data-k="s-row"]'); pg.wait_for_timeout(300)
    pg.fill('[data-in="s-row.km"]', '8.4'); pg.press('[data-in="s-row.km"]', 'Tab')
    pg.fill('[data-in="s-row.min"]', '52'); pg.press('[data-in="s-row.min"]', 'Tab')
    pg.fill('[data-in="s-row.spm"]', '22'); pg.press('[data-in="s-row.spm"]', 'Tab'); pg.wait_for_timeout(300)
    pg.click('[data-a=done][data-k="s-row"]'); pg.wait_for_timeout(600)
    if not pg.query_selector('.finsheet'): errs.append('no finish sheet after rowing')
    else: pg.click('.finsheet [data-a=finclose]'); pg.wait_for_timeout(300)
    res['done_line'] = pg.inner_text('.item.done[data-k="s-row"] .mute')
    pg.screenshot(path=OUT + '/done.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 700})
    # builder
    pg.goto('http://localhost:8765/index.html#build'); pg.wait_for_timeout(900)
    pg.click('[data-bx=step][data-v=sports]'); pg.wait_for_timeout(200)
    res['builder_row'] = pg.query_selector('[data-bx=skind][data-v=row].on') is not None
    pg.click('[data-bx=runit][data-v=m]'); pg.wait_for_timeout(300)
    res['builder_dist'] = pg.evaluate("[...document.querySelectorAll('.bsport .mute')].map(x=>x.textContent).find(x=>/strokes/.test(x))")
    el = pg.query_selector('.bsport'); el.scroll_into_view_if_needed(); el.screenshot(path=OUT + '/builder.png')
    print(json.dumps(res, indent=1)); print('errors', errs); b.close()
