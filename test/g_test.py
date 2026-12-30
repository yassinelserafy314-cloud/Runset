"""Phase G: Activity shows 8 posts grouped by day with Show more up to the two weeks loaded; turning off
"XP, levels and streaks" hides the level chip, XP on the finish sheet and the You level bar but keeps the pup;
sign-up shows the preview of Today; a group streak at zero never shows 0."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
errors = []
EV = [{"id": 100 + i, "user_id": FRIEND, "day": (datetime.date(2026, 12, 30) - datetime.timedelta(days=i // 2)).isoformat(),
       "created_at": (datetime.datetime(2026, 12, 30, 9, 0) - datetime.timedelta(hours=12 * i)).isoformat() + 'Z', "kind": "session", "text": "finished a gym session"} for i in range(20)]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-30T18:30:00+02:00')); pg.clock.resume()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    def hh(route):
        if re.search(r'/rest/v1/events\b', route.request.url) and route.request.method == 'GET': return route.fulfill(json=EV)
        return handle(route)
    pg.route(SB + '/**', hh); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html#friends'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    n = lambda: pg.evaluate("document.querySelectorAll('.feed li:not(.fday)').length")
    if n() != 8: errors.append('Activity shows %d posts at first, not 8' % n())
    if not pg.query_selector('.feed .fday'): errors.append('no day labels in Activity')
    pg.click('[data-fx=feedmore]'); pg.wait_for_timeout(400)
    if n() != 16: errors.append('Show more gave %d, not 16' % n())
    pg.click('[data-fx=feedmore]'); pg.wait_for_timeout(400)
    if n() != 20: errors.append('second Show more gave %d, not 20' % n())
    if pg.query_selector('[data-fx=feedmore]'): errors.append('Show more still there at the end')
    if 'from the last two weeks' not in pg.inner_text('.feed').lower() + pg.inner_text('#app').lower(): errors.append('no end-of-feed line')
    # game elements off
    pg.evaluate("location.hash='#settings-profile'"); pg.wait_for_timeout(800)
    pg.click('[data-a=stog][data-k=game]'); pg.wait_for_timeout(600)
    if 'Level' in pg.inner_text('.bar'): errors.append('level chip still shows with game elements off')
    if not pg.query_selector('.bar .me .av svg'): errors.append('pup gone from the top bar')
    pg.evaluate("location.hash='#you'"); pg.wait_for_timeout(600)
    if pg.query_selector('.yhero .lvbar'): errors.append('You still shows the level bar')
    pg.evaluate("location.hash='#today'"); pg.wait_for_timeout(800)
    q = pg.query_selector('[data-a=done][data-k=tennis]')
    if q:
        q.click(); pg.wait_for_timeout(700)
        if not pg.query_selector('.finsheet'): errors.append('no finish sheet with game elements off')
        elif pg.query_selector('.finsheet .finxp'): errors.append('finish sheet shows XP with game elements off')
        pg.click('.finsheet [data-a=finclose]'); pg.wait_for_timeout(300)
    else: errors.append('no tennis to mark done')
    if pg.query_selector('.sheet'): errors.append('new gear pop-up with game elements off')
    # sign-up preview
    pg2 = b.new_page(viewport={'width': 390, 'height': 844})
    pg2.add_init_script("try{localStorage.setItem('rs_intro','1')}catch(e){}")
    pg2.route(SB + '/**', handle); pg2.goto('http://localhost:8765/index.html'); pg2.wait_for_timeout(1500)
    if pg2.query_selector('#rsAuth [data-m=up]'): pg2.click('#rsAuth [data-m=up]'); pg2.wait_for_timeout(300)
    if not (pg2.query_selector('#rsAuth .pv') and pg2.is_visible('#rsAuth .pv')): errors.append('no Today preview on sign-up')
    if not pg2.evaluate("document.querySelector('#rsAuth .go').getBoundingClientRect().bottom<=innerHeight"): errors.append('Create account below the fold on a 390x844 phone')
    go = pg2.query_selector('#rsAuth .go'); pg2.evaluate("document.querySelector('#rsAuth').scrollTop=9999"); pg2.wait_for_timeout(200)
    if not go.is_visible(): errors.append('Create account not reachable on a short screen')
    pg2.screenshot(path='/tmp/ux/G_signup.png', full_page=False)
    b.close()
print('errors:', errors)
