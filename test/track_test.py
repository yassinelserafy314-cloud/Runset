"""Run tracking with simulated GPS: distance, pace, skipping weak fixes and GPS jumps, pause (gap not counted), save to the
day's run log with the route, the route drawing on the finished card, and coming back after the app was closed mid-run."""
import re, json, time, sys, os, math
exec(open('test/e2e.py').read().split('def run():')[0])
OUT = '/tmp/trk_shots'; os.makedirs(OUT, exist_ok=True)
STYLE = json.dumps({"version": 8, "sources": {}, "layers": [{"id": "bg", "type": "background", "paint": {"background-color": "#dfe3da"}}]})
LAT0, LNG0 = 30.0444, 31.2357
def north(m): return LAT0 + m / 111320.0

Q = "(()=>{const {RT,T,S,today,plan,polyDec,routeSVG,trkMs,trkSave}=rsTrk;return (%s)})()"
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, geolocation={'latitude': LAT0, 'longitude': LNG0, 'accuracy': 5}, permissions=['geolocation'])
    pg = ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.route(re.compile(r'https://tiles\.openfreemap\.org/.*'), lambda r: r.fulfill(body=STYLE, content_type='application/json'))
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(3000)
    pg.evaluate("trkOpen()"); pg.wait_for_timeout(1500)
    res['open'] = pg.query_selector('#trk') is not None
    res['gps_ready'] = pg.inner_text('#trk .rk-gps')
    pg.screenshot(path=OUT + '/ready.png')
    pg.click("#trk [data-t=start]"); pg.wait_for_timeout(300)
    res['interval_timer_started'] = pg.evaluate(Q % "!!T.iv")
    m = 0
    for i in range(40):  # 3 m every second, about 120 m
        m += 3; ctx.set_geolocation({'latitude': north(m), 'longitude': LNG0, 'accuracy': 6}); pg.wait_for_timeout(1000)
        if i == 10: ctx.set_geolocation({'latitude': north(m + 60), 'longitude': LNG0, 'accuracy': 120}); pg.wait_for_timeout(400)  # weak fix: skipped
        if i == 20: ctx.set_geolocation({'latitude': north(m + 600), 'longitude': LNG0, 'accuracy': 8}); pg.wait_for_timeout(400)  # jump: dropped
    res['dist_after_120m'] = round(pg.evaluate(Q % "RT.dist"))
    res['now_pace'] = pg.inner_text('#trk [data-tv=now]')
    res['avg_pace'] = pg.inner_text('#trk [data-tv=pace]')
    pg.screenshot(path=OUT + '/running.png')
    pg.click("#trk [data-t=pause]"); pg.wait_for_timeout(300)
    t_paused = pg.evaluate(Q % "trkMs()")
    for i in range(5):
        m += 10; ctx.set_geolocation({'latitude': north(m), 'longitude': LNG0, 'accuracy': 6}); pg.wait_for_timeout(600)
    res['paused_no_dist'] = round(pg.evaluate(Q % "RT.dist")) == res['dist_after_120m']
    res['paused_time_frozen'] = abs(pg.evaluate(Q % "trkMs()") - t_paused) < 50
    pg.click("#trk [data-t=resume]"); pg.wait_for_timeout(300)
    for i in range(10):
        m += 3; ctx.set_geolocation({'latitude': north(m), 'longitude': LNG0, 'accuracy': 6}); pg.wait_for_timeout(1000)
    res['dist_total'] = round(pg.evaluate(Q % "RT.dist"))
    res['segments'] = pg.evaluate(Q % "RT.segs.length")
    # hide to Today and back
    pg.click("#trk [data-t=hide]"); pg.wait_for_timeout(300)
    res['pill'] = pg.inner_text('#trkpill') if pg.query_selector('#trkpill') else None
    pg.click('#trkpill'); pg.wait_for_timeout(300)
    pg.click("#trk [data-t=finish]"); pg.wait_for_timeout(800)
    res['summary'] = pg.inner_text('#trk .rk-panel').replace('\n', ' | ')[:160]
    pg.screenshot(path=OUT + '/summary.png')
    pg.click("#trk [data-t=save]"); pg.wait_for_timeout(800)
    run = pg.evaluate(Q % "(()=>{const r=S.logs[today()].run;return {km:r.km,min:r.min,done:r.done,src:r.src,gps:r.gps,segs:r.gps.p.split(' ').map(x=>polyDec(x).length)}})()")
    res['saved'] = {k: run[k] for k in ('km', 'min', 'done', 'src')}
    res['saved_route_segments'] = run['segs']
    res['closed'] = pg.query_selector('#trk') is None and pg.query_selector('#trkpill') is None
    res['timer_stopped'] = pg.evaluate(Q % "!T.iv")
    res['local_copy_cleared'] = pg.evaluate(Q % "localStorage.getItem('rs_trk')") is None
    res['route_svg'] = pg.evaluate(Q % "routeSVG(S.logs[today()].run.gps).startsWith('<svg')")
    has_card = pg.evaluate(Q % "plan(today()).some(p=>p.k==='run')")
    res['card_shows_route'] = (pg.query_selector('.card[data-k=run] svg.rroute') is not None) if has_card else 'no run planned today (drawing checked above)'
    # app closed mid-run: comes back paused with the distance kept
    res['finish_sheet'] = pg.query_selector('.finsheet') is not None
    if res['finish_sheet']: pg.click('.finsheet [data-a=finclose]'); pg.wait_for_timeout(300)
    if not res['finish_sheet']: errs.append('no finish sheet after saving a tracked run')
    pg.evaluate("trkOpen()"); pg.wait_for_timeout(800); pg.click("#trk [data-t=start]"); pg.wait_for_timeout(300)
    for i in range(8):
        m += 3; ctx.set_geolocation({'latitude': north(m), 'longitude': LNG0, 'accuracy': 6}); pg.wait_for_timeout(1000)
    d_before = round(pg.evaluate(Q % "RT.dist"))
    pg.evaluate(Q % "trkSave(true)"); pg.reload(); pg.wait_for_timeout(5000)
    res['restored'] = pg.query_selector('#trk') is not None and pg.evaluate(Q % "RT.paused&&RT.on")
    res['restored_dist'] = (d_before, round(pg.evaluate(Q % "RT.dist")))
    pg.click("#trk [data-t=finish]"); pg.wait_for_timeout(300); pg.click("#trk [data-t=discard]"); pg.wait_for_timeout(200)
    res['discard_asks_twice'] = pg.query_selector('#trk') is not None
    pg.click("#trk [data-t=discard]"); pg.wait_for_timeout(400)
    res['discarded'] = pg.query_selector('#trk') is None and pg.evaluate(Q % "localStorage.getItem('rs_trk')") is None
    # dark mode look
    pg.evaluate("localStorage.setItem('rs_theme','dark')"); pg.reload(); pg.wait_for_timeout(3500)
    pg.evaluate("trkOpen()"); pg.wait_for_timeout(1500); pg.screenshot(path=OUT + '/dark_ready.png')
    res['errors'] = errs
    b.close()
for k, v in res.items(): print(f'{k}: {v}')
