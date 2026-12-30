"""Phase E navigation: five tabs in order, the right tab lit on each screen, You hub rows and the back link, no
settings gear or floating coach button, a dot on the Coach tab for unseen coach changes (gone once Coach is open),
and the tab bar hiding while typing to the coach."""
import re, json, datetime, copy
exec(open('test/e2e.py').read().split('def run():')[0])
errors = []
DEC = [{"id": "d1", "created_at": "2026-12-30T05:00:00Z", "title": "Today's run is easier", "summary": "Recovery dipped.", "changed": True, "seen_at": None, "undone_at": None}]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-30T10:30:00+02:00')); pg.clock.resume()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    def hh(route):
        if '/rest/v1/coach_decisions' in route.request.url and route.request.method == 'GET': return route.fulfill(json=DEC)
        return handle(route)
    pg.route(SB + '/**', hh); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    tabs = pg.evaluate("[...document.querySelectorAll('nav.tabs a')].map(a=>a.textContent.trim())")
    if tabs != ['Today', 'Plan', 'Coach', 'Friends', 'You']: errors.append('tabs: %s' % tabs)
    if pg.query_selector('.bar .gear'): errors.append('settings gear still in the top bar')
    fab = pg.query_selector('#coachfab')
    if fab and fab.is_visible(): errors.append('floating coach button visible')
    pg.wait_for_timeout(800); pg.evaluate("window.rsToday.render()"); pg.wait_for_timeout(300)
    if not pg.query_selector('nav.tabs a[data-t=coach].badge'): errors.append('no dot on Coach for an unseen change')
    lit = {}
    for h in ['week', 'coach', 'friends', 'you', 'progress', 'pup', 'settings', 'build']:
        pg.evaluate("h=>location.hash=h", '#' + h); pg.wait_for_timeout(700)
        lit[h] = pg.evaluate("(document.querySelector('nav.tabs a.on')||{}).dataset?.t||null")
    want = {'week': 'week', 'coach': 'coach', 'friends': 'friends', 'you': 'you', 'progress': 'you', 'pup': 'you', 'settings': 'you', 'build': 'week'}
    if lit != want: errors.append('lit tab: %s' % lit)
    pg.evaluate("location.hash='#you'"); pg.wait_for_timeout(600)
    rows = pg.evaluate("[...document.querySelectorAll('.yrow b')].map(x=>x.textContent)")
    if rows != ['Progress', 'Pup and gear', 'Settings']: errors.append('You rows: %s' % rows)
    pg.click('.yrow[href="#settings"]'); pg.wait_for_timeout(600)
    if not pg.query_selector('.backl[href="#you"]'): errors.append('no back link on Settings')
    pg.click('.backl'); pg.wait_for_timeout(600)
    if pg.evaluate("location.hash") != '#you': errors.append('back link did not return to You')
    pg.evaluate("location.hash='#coach'"); pg.wait_for_timeout(1200)
    if pg.query_selector('nav.tabs a[data-t=coach].badge'): errors.append('Coach dot stays while on Coach')
    if not pg.is_visible('nav.tabs'): errors.append('tab bar hidden on the Coach tab')
    pg.focus('#aitxt'); pg.wait_for_timeout(300)
    if pg.is_visible('nav.tabs'): errors.append('tab bar still shows while typing to the coach')
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(300)
    if not pg.is_visible('nav.tabs'): errors.append('tab bar did not come back after typing (1)')
    pg.focus('#aitxt'); pg.keyboard.type('How did this week go?'); pg.wait_for_timeout(200)
    pg.click('#aif button[type=submit]'); pg.wait_for_timeout(800)
    if not pg.evaluate("[...document.querySelectorAll('.msg.me')].some(m=>m.textContent.includes('How did this week go?'))"): errors.append('Send while typing did not send')
    pg.evaluate("document.activeElement&&document.activeElement.blur()"); pg.wait_for_timeout(500)
    if not pg.is_visible('nav.tabs'): errors.append('tab bar did not come back after typing')
    b.close()
print('errors:', errors)
