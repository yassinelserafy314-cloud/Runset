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
      return {track:!!document.querySelector('.rdy .rtk'),lime,cancelHidden:!document.querySelector('[data-a=scancel]'),menu:!!document.querySelector('[data-a=smenu]'),
      tomorrow:!!document.querySelector('.tmrw'),progStrip:!!document.querySelector('.pstrip'),social:!!document.querySelector('.soline')}})()""")
    if not r['track']: errors.append('no readiness track')
    if r['lime'] != 1: errors.append('lime actions in first view: %d' % r['lime'])
    if not r['cancelHidden'] or not r['menu']: errors.append('cancel/move not behind the menu')
    if r['tomorrow']: errors.append('tomorrow row shown at 10:30 before anything is done')
    if r['progStrip'] or r['social']: errors.append('old streak card or social line still on Today')
    pg.click('[data-a=smenu]'); pg.wait_for_timeout(300)
    if not pg.query_selector('[data-a=scancel]'): errors.append('menu does not reveal Cancelled')
    pg.click('[data-a=scancel]'); pg.wait_for_timeout(500)
    u = pg.query_selector('[data-a=sundo]')
    if u: u.click(); pg.wait_for_timeout(500)
    else: errors.append('no Undo after Cancelled')
    if pg.query_selector('[data-a=scancel]'): errors.append('menu still open after Cancelled then Undo')
    # an unchecked task keeps the done hero away
    pg.evaluate("(()=>{const R=window.rsToday,S=R.S(),t=R.today();S.cfg.overrides=S.cfg.overrides||{};S.cfg.overrides[t]={...(S.cfg.overrides[t]||{}),tasks:[{id:'tx',short:'Physio',title:'Book physio',text:'Call the clinic',time:''}]};R.render()})()")
    pg.click('[data-a=done]'); pg.wait_for_timeout(800)
    # finish sheet: opens once, shows the XP this session added, asks effort, closes with Done and stays closed
    fin = pg.query_selector('.finsheet')
    if not fin: errors.append('no finish sheet after marking done')
    else:
        xp = pg.inner_text('.finxp > b')
        if not re.match(r'^\+\d+ XP$', xp) or xp == '+0 XP': errors.append('finish XP looks wrong: %r' % xp)
        if not pg.query_selector('.finsheet [data-a=seg][data-f$=".effort"]'): errors.append('finish sheet has no effort row')
        if pg.evaluate("document.activeElement&&document.activeElement.classList.contains('finp')") is not True: errors.append('finish sheet did not take focus')
        pg.click('.finsheet [data-a=seg][data-f$=".effort"][data-v="3"]'); pg.wait_for_timeout(300)
        if not pg.query_selector('.finsheet'): errors.append('finish sheet closed when effort was picked')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        if pg.query_selector('.finsheet'): errors.append('Escape did not close the finish sheet')
        pg.evaluate("window.rsToday.render()"); pg.wait_for_timeout(200)
        if pg.query_selector('.finsheet'): errors.append('finish sheet came back on redraw')
        if 'Hard effort' not in pg.inner_text('#app'): errors.append('effort picked on the sheet not shown on the done card')
    hasTask = pg.evaluate("window.rsToday.plan(window.rsToday.today()).some(p=>p.k==='task')")
    if hasTask and pg.query_selector('.dhero'): errors.append('done hero shows while a task is unchecked')
    if hasTask:
        pg.click('[data-a=task]'); pg.wait_for_timeout(600)
    if not pg.query_selector('.dhero'): errors.append('no done hero after everything is done')
    # low energy with everything done: no offer to make today lighter
    pg.evaluate("(()=>{const R=window.rsToday;R.M(R.today()).check={energy:1,sore:2};R.render()})()"); pg.wait_for_timeout(400)
    if pg.query_selector('[data-a=cklight]'): errors.append('offers a lighter session after the day is done')
    if not pg.query_selector('.tmrw'): errors.append('no tomorrow row once today is done')
    # run + gym day: lime only on the next session's main button
    pg.clock.set_system_time(datetime.datetime.fromisoformat('2026-12-31T06:30:00+02:00')); pg.evaluate("(()=>{const R=window.rsToday;R.S().date=R.today();R.render()})()"); pg.wait_for_timeout(600)
    lime = pg.evaluate("""[...document.querySelectorAll('#app .item .btn')].filter(e=>/rgb\\(200, 238, 39\\)/.test(getComputedStyle(e).backgroundColor)).map(e=>e.closest('.item').querySelector('h3').innerText.trim()+': '+e.innerText.trim())""")
    gymLime = [x for x in lime if x.startswith('Gym')]
    if gymLime: errors.append('gym button lime while the run is next: %s' % lime)
    b.close()
print('errors:', errors)
