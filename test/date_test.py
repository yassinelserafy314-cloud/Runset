"""Calendar edge cases: the app is opened on tricky dates (New Year's Eve late at night, New Year's Day, a leap day,
Egypt's daylight-saving switch days, the last day of a month) and every tab must load without errors, Today must show
the right weekday and date, and stepping to the next/previous day must cross the boundary correctly."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
DAYS = ['2026-12-31T23:58:00+02:00', '2027-01-01T00:02:00+02:00', '2027-01-01T09:00:00+02:00', '2028-02-29T08:00:00+02:00',
        '2027-04-30T01:30:00+03:00', '2027-10-29T23:30:00+03:00', '2027-02-28T21:00:00+02:00']
DOW = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']; MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for iso in DAYS:
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Africa/Cairo')
        pg = ctx.new_page(); errs = []
        pg.clock.install(time=datetime.datetime.fromisoformat(iso))
        pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
        pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
        pg.goto('http://localhost:8765/index.html'); pg.clock.run_for(4000)
        try: pg.wait_for_selector('#app .ttl', timeout=8000)
        except Exception: pass
        pg.wait_for_timeout(800); pg.clock.run_for(400)   # data arrives in real time: let the check-in sheet open before pressing Escape
        if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.clock.run_for(600)
        pg.keyboard.press('Escape'); pg.clock.run_for(400)
        res.setdefault('escape_closes_checkin', []).append(pg.query_selector('#app .cksheet') is None)
        local = datetime.datetime.fromtimestamp(pg.evaluate('Date.now()')/1000, datetime.timezone(datetime.timedelta(hours=int(iso[-6:-3]))))
        want = f"{DOW[local.weekday()]} {local.day} {MON[local.month-1]}"
        head = pg.inner_text('#app .ttl')
        ok_today = want in head.replace('\n', ' ')
        pg.keyboard.press('Escape'); pg.click('[data-a=day][data-v="1"]'); pg.clock.run_for(400)
        nxt = local + datetime.timedelta(days=1)
        ok_next = f"{nxt.day} {MON[nxt.month-1]}" in pg.inner_text('#app .ttl').replace('\n', ' ')
        pg.keyboard.press('Escape'); pg.click('[data-a=day][data-v="-1"]'); pg.click('[data-a=day][data-v="-1"]'); pg.clock.run_for(400)
        prv = local - datetime.timedelta(days=1)
        ok_prev = f"{prv.day} {MON[prv.month-1]}" in pg.inner_text('#app .ttl').replace('\n', ' ')
        for t in ['week', 'progress', 'pup', 'friends', 'settings', 'today']:
            pg.evaluate("location.hash='%s'" % t); pg.clock.run_for(900)
        res[iso] = {'today': ok_today, 'next': ok_next, 'prev': ok_prev, 'errors': errs, 'head': head.replace('\n', ' ')[:60]}
        ctx.close()
    # left open overnight (or in the background on iPhone): Today must move to the new day
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Africa/Cairo'); pg = ctx.new_page()
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-30T23:50:00+02:00'))
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.clock.run_for(4000)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.clock.run_for(500)
    pg.clock.run_for(9 * 3600 * 1000); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); pg.clock.run_for(3000)
    h = pg.inner_text('#app .ttl').replace('\n', ' ')
    res['overnight'] = {'moves_to_new_day': h.startswith('Today') and '31 Dec' in h, 'head': h[:60]}
    ctx.close()
    b.close()
for k, v in res.items(): print(k, v)
