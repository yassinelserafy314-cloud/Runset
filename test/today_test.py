"""Today's phase rules (what shows besides the plan) for clock and progress cases, plus the redesigned blocks on a
real render: readiness track, one lime action, sport card collapsed with rare actions behind the menu."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-30T10:30:00+02:00')); pg.clock.resume()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    cases = [((8, 1, 0), {'done': False, 'tomorrow': False}), ((18, 1, 0), {'done': False, 'tomorrow': True}),
             ((18, 0, 0), {'done': False, 'tomorrow': True}), ((9, 0, 0), {'done': False, 'tomorrow': False}),
             ((9, 2, 2), {'done': True, 'tomorrow': True}), ((9, 2, 1), {'done': False, 'tomorrow': False}),
             ((23, 2, 2), {'done': True, 'tomorrow': True}), ((0, 1, 1), {'done': True, 'tomorrow': True})]
    for (hr, n, dn), want in cases:
        got = pg.evaluate('([h,n,d])=>window.rsToday.todayPhase(h,n,d)', [hr, n, dn])
        if got != want: errors.append('phase %s: %s != %s' % ((hr, n, dn), got, want))
    r = pg.evaluate("""(()=>{const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.top<innerHeight&&r.bottom>0};
      const lime=[...document.querySelectorAll('#app button,#app .btn')].filter(e=>vis(e)&&/rgb\\(200, 238, 39\\)/.test(getComputedStyle(e).backgroundColor)).length;
      return {track:!!document.querySelector('.rdy .trk'),lime,cancelHidden:!document.querySelector('[data-a=scancel]'),menu:!!document.querySelector('[data-a=smenu]'),
      tomorrow:!!document.querySelector('.tmrw'),progStrip:!!document.querySelector('.pstrip'),social:!!document.querySelector('.soline')}})()""")
    if not r['track']: errors.append('no readiness track')
    if r['lime'] != 1: errors.append('lime actions in first view: %d' % r['lime'])
    if not r['cancelHidden'] or not r['menu']: errors.append('cancel/move not behind the menu')
    if r['tomorrow']: errors.append('tomorrow row shown at 10:30 before anything is done')
    if r['progStrip'] or r['social']: errors.append('old streak card or social line still on Today')
    pg.click('[data-a=smenu]'); pg.wait_for_timeout(300)
    if not pg.query_selector('[data-a=scancel]'): errors.append('menu does not reveal Cancelled')
    pg.click('[data-a=done]'); pg.wait_for_timeout(800)
    if not pg.query_selector('.dhero'): errors.append('no done hero after marking the only session done')
    if not pg.query_selector('.tmrw'): errors.append('no tomorrow row once today is done')
    b.close()
print('errors:', errors)
