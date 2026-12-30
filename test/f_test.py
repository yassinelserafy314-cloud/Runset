"""Phase F: Friends fold-outs stay open and their switches still work across redraws; the friend menu opens and
closes; You > Settings > Connections reaches the Whoop row by tapping; a Whoop return to #settings lands on
Connections; the program editor opens on the step a link asks for; Progress rows open their pages and come back."""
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
    pg.goto('http://localhost:8765/index.html#friends'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    # friend menu
    pg.click('[data-fx=fmenu]'); pg.wait_for_timeout(300)
    if not pg.query_selector('.fmenu [data-fx=nudge]'): errors.append('friend menu has no Nudge')
    pg.click('[data-fx=fmenu]'); pg.wait_for_timeout(300)
    if pg.query_selector('.fmenu'): errors.append('friend menu did not close')
    # what friends see: open, flip a switch, stays open and the switch changes
    pg.click('details[data-fold=frSee] summary'); pg.wait_for_timeout(300)
    before = pg.get_attribute('[data-fx=sh][data-k=names]', 'aria-checked')
    pg.click('[data-fx=sh][data-k=names]'); pg.wait_for_timeout(800)
    after = pg.get_attribute('[data-fx=sh][data-k=names]', 'aria-checked')
    if before == after: errors.append('share switch did not change (%s)' % after)
    if not pg.evaluate("document.querySelector('details[data-fold=frSee]').open"): errors.append('What friends see closed after a change')
    pg.evaluate("window.rsToday.render()"); pg.wait_for_timeout(300)
    if not pg.evaluate("document.querySelector('details[data-fold=frSee]').open"): errors.append('What friends see closed on redraw')
    # You > Settings > Connections by tapping
    pg.click('nav.tabs a[data-t=you]'); pg.wait_for_timeout(600)
    pg.click('.yrow[href="#settings"]'); pg.wait_for_timeout(600)
    pg.click('.yrow[href="#settings-connections"]'); pg.wait_for_timeout(800)
    if not pg.query_selector('#whoopbtn'): errors.append('no Whoop row under Connections')
    pg.click('.backl'); pg.wait_for_timeout(500)
    if pg.evaluate('location.hash') != '#settings': errors.append('back from Connections went to %s' % pg.evaluate('location.hash'))
    # Whoop return
    pg.goto('http://localhost:8765/index.html?whoop=cancelled#settings'); pg.wait_for_timeout(2000)
    if pg.evaluate('location.hash') != '#settings-connections' or not pg.query_selector('#whoopbtn'): errors.append('Whoop return did not land on Connections: %s' % pg.evaluate('location.hash'))
    # editor deep link
    pg.goto('http://localhost:8765/index.html#settings-training'); pg.wait_for_timeout(1200)
    pg.click('a[href="#build-sports"]'); pg.wait_for_timeout(900)
    if pg.evaluate("(document.querySelector('.bsteps button.on')||{}).dataset?.v") != 'sports': errors.append('Add or edit sports did not open the Sports step')
    if not pg.query_selector('[data-bx=addsport]'): errors.append('Sports step has no Add sport')
    pg.click('[data-bx=step][data-v=runs]'); pg.wait_for_timeout(300)
    if pg.query_selector('[data-bx=rmode][data-i="1"]'): errors.append('week 2 run editor shows before Change')
    # Progress rows
    pg.goto('http://localhost:8765/index.html#progress'); pg.wait_for_timeout(1200)
    rows = pg.evaluate("[...document.querySelectorAll('.yrow b')].map(x=>x.textContent)")
    if rows[:6] != ['Goals', 'Muscles', 'Strength', 'Runs', 'Consistency', 'More stats']: errors.append('Progress rows: %s' % rows)
    pg.click('.yrow[href="#progress-strength"]'); pg.wait_for_timeout(600)
    if pg.inner_text('.ttl h1') != 'Strength': errors.append('Strength page title: %r' % pg.inner_text('.ttl h1'))
    if pg.evaluate("[...document.querySelectorAll('#app h2')].filter(h=>h.offsetParent&&!h.classList.contains('vh')&&h.textContent==='Strength').length"): errors.append('Strength title shown twice')
    pg.click('.backl'); pg.wait_for_timeout(500)
    if pg.evaluate('location.hash') != '#progress': errors.append('back from Strength went to %s' % pg.evaluate('location.hash'))
    b.close()
print('errors:', errors)
