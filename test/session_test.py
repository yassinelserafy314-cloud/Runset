"""Phase D: session cards and the finish sheet. Run card collapsed with one main action; a run marked done on a past
day gets its distance, minutes and effort from the finish sheet and shows them on the done card; old 1-10 run efforts
show as their word; the sheet goes away when you leave Today and does not come back; a new best shows on the gym
finish sheet; the gym exercise keeps target and last time with cues behind the i button."""
import re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.clock.install(time=datetime.datetime.fromisoformat('2027-01-01T10:30:00+02:00')); pg.clock.resume()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2027-01-01');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    # an earlier, lighter swing so today's heavier one is a new best
    state['logs']['2026-12-24'] = {'gym': {'session': 2, 'done': True, 'sets': {'kb-swing': [{'kg': 12, 'reps': 10, 'done': True}]}}}
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(2500)
    if pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    R = 'window.rsToday'

    def go(d):
        pg.evaluate("d=>{const R=window.rsToday;R.S().date=d;R.render()}", d); pg.wait_for_timeout(500)

    # yesterday (Thu 31 Dec) has a run and gym
    go('2026-12-31')
    run = pg.query_selector('.card.item:has([data-a=done][data-k=run])')
    if not run: errors.append('collapsed run card has no Mark run done on a past day')
    if pg.query_selector('[data-in="run.km"]'): errors.append('run fields show before Details')
    # open run form while gym is first unfinished? Run comes first here, so check lime on the open form later
    pg.click('[data-a=done][data-k=run]'); pg.wait_for_timeout(600)
    if not pg.query_selector('.finsheet'): errors.append('no finish sheet for a run marked done')
    else:
        pg.fill('.finsheet [data-in="run.km"]', '3.4'); pg.press('.finsheet [data-in="run.km"]', 'Tab')
        pg.fill('.finsheet [data-in="run.min"]', '24'); pg.press('.finsheet [data-in="run.min"]', 'Tab'); pg.wait_for_timeout(300)
        pg.click('.finsheet [data-a=rpe][data-v="5"]'); pg.wait_for_timeout(300)
        if not pg.query_selector('.finsheet'): errors.append('sheet closed while entering run details')
        pg.click('.finsheet [data-a=finclose]'); pg.wait_for_timeout(400)
    line = pg.inner_text('.item.done[data-k=run] .mute') if pg.query_selector('.item.done[data-k=run]') else ''
    if '3.4 km' not in line or '24 min' not in line or 'Medium effort' not in line: errors.append('done run card: %r' % line)
    saved = pg.evaluate("window.rsToday.M('2026-12-31').run")
    if saved.get('rpe') != 5 or str(saved.get('km')) not in ('3.4',) : errors.append('run saved as %s' % saved)
    # an older 1-10 value shows as its word
    pg.evaluate("(()=>{const R=window.rsToday;R.M('2026-12-31').run.rpe=6;R.render()})()"); pg.wait_for_timeout(300)
    if 'Hard effort' not in pg.inner_text('.item.done[data-k=run] .mute'): errors.append('old rpe 6 not shown as Hard')
    # gym: info button, target and last time, new best on the finish sheet
    pg.click('[data-a=open][data-k=gym]'); pg.wait_for_timeout(500)
    if not pg.query_selector('.ex .exr .cue'): errors.append('exercise has no last-time line')
    if pg.query_selector('.ex .exm'): errors.append('exercise cues show before i is tapped')
    if not re.search(r'\d+ of \d+ sets', pg.inner_text('.card.item:has([data-a=finish]) .head')): errors.append('no sets counter in the session header')
    pg.click('[data-a=exinfo]'); pg.wait_for_timeout(300)
    if not pg.query_selector('.ex .exm'): errors.append('i does not open the cues')
    pg.fill('[data-in=kg][data-ex=kb-swing][data-i="0"]', '20'); pg.press('[data-in=kg][data-ex=kb-swing][data-i="0"]', 'Tab'); pg.wait_for_timeout(200)
    pg.click('[data-a=set][data-ex=kb-swing][data-i="0"]'); pg.wait_for_timeout(300)
    if pg.query_selector('#timer [data-a=tstop]'): pg.evaluate("document.querySelector('#timer [data-a=tstop]').click()"); pg.wait_for_timeout(200)
    if pg.query_selector('[data-a=logall]'): pg.click('[data-a=logall]'); pg.wait_for_timeout(300)
    if pg.query_selector('.sheet'): errors.append('a gear sheet opened during the gym session')
    pg.click('[data-a=finish]'); pg.wait_for_timeout(600)
    if not pg.query_selector('.finsheet .finpr li'): errors.append('no new best on the gym finish sheet')
    if pg.query_selector('.sheet'): errors.append('gear sheet stacked on the finish sheet')
    # leaving Today drops the sheet; coming back does not bring it back, and the gear sheet follows
    pg.evaluate("location.hash='#progress'"); pg.wait_for_timeout(800)
    pg.evaluate("location.hash='#today'"); pg.wait_for_timeout(800)
    if pg.query_selector('.finsheet'): errors.append('finish sheet came back after leaving Today')
    if not pg.query_selector('.sheet'): errors.append('new gear sheet did not follow the finish sheet')
    b.close()
print('errors:', errors)
