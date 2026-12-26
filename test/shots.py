"""Screenshots of the main screens for design review.
Usage: python3 test/shots.py [outdir] [theme light|dark] [textscale 1.0]
Needs a static server on :8765."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
import datetime
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
THEME = sys.argv[2] if len(sys.argv) > 2 else 'light'
SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
os.makedirs(OUT, exist_ok=True)
days = [(datetime.date.today() - datetime.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
HDR = [{"day": d, "recovery": v, "hrv": 50 + i, "rhr": 58, "sleep_hours": 7.2, "sleep_perf": 88, "strain": 11.3 + i / 3, "calibrating": False}
       for i, (d, v) in enumerate(zip(days, [71, 55, 30, 64, 82, 45, 74]))]
NOWHOOP = os.environ.get('NOWHOOP')
if os.environ.get('RS_NAME'):
    state['settings']['name'] = os.environ['RS_NAME']; board[0]['name'] = os.environ['RS_NAME']
def h4(route):
    u = route.request.url
    if '/rest/v1/health_daily' in u: return route.fulfill(json=[] if NOWHOOP else HDR)
    if '/rpc/whoop_status' in u: return route.fulfill(json=[{"connected": True, "connected_at": "2026-12-14T18:00:00Z", "last_sync": "2026-12-14T18:30:00Z", "last_error": None}])
    return handle(route)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme='dark' if THEME == 'dark' else 'light')
    pg = ctx.new_page()
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_textscale','%s');localStorage.setItem('rs_theme','%s');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" % (SCALE, THEME))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', h4); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(500)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(2500)
    def shot(name, full=True):
        pg.wait_for_timeout(700); pg.screenshot(path=f'{OUT}/{name}.png', full_page=full)
    shot('today')
    for view in ['week', 'friends', 'progress', 'settings', 'pup']:
        pg.goto('http://localhost:8765/index.html#' + view); pg.wait_for_timeout(900); shot(view)
    pg.goto('http://localhost:8765/index.html#today'); pg.wait_for_timeout(900)
    if pg.query_selector('[data-a=rdy]'): pg.click('[data-a=rdy]'); shot('today_open', False); pg.click('[data-a=rdy]')
    for i in range(7):
        if pg.query_selector('[data-a=open][data-k=gym]'): break
        pg.click('[data-a=day][data-v="1"]'); pg.wait_for_timeout(300)
    btn = pg.query_selector('[data-a=open][data-k=gym]')
    if btn: btn.click(); shot('gym')
    pg.goto('http://localhost:8765/index.html#build'); pg.wait_for_timeout(900); shot('build')
    print('errors', errs); b.close()
