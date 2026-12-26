"""Coach chat in dark mode: input panel colors, header stays in view while scrolling."""
import re, json, time, sys, os
exec(open('test/e2e.py').read().split('def run():')[0])
OUT = '/tmp/cd'; os.makedirs(OUT, exist_ok=True)
state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
MSGS = [{"role": ("user" if i % 2 == 0 else "assistant"), "content": ("How did my week go? " if i % 2 == 0 else "Good week. You hit every gym set and your run felt easy, so next week adds one interval. ") * 2, "created_at": "2026-12-26T1%d:00:00Z" % (i % 10)} for i in range(16)]
def h6(route):
    u = route.request.url
    if '/rest/v1/coach_messages' in u and route.request.method == 'GET': return route.fulfill(json=MSGS)
    return handle(route)
THEME = sys.argv[1] if len(sys.argv) > 1 else 'dark'
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_theme','%s');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" % THEME)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', h6); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(2500)
    pg.goto('http://localhost:8765/index.html#coach'); pg.wait_for_timeout(1200)
    pg.screenshot(path=OUT + '/%s_bottom.png' % THEME)
    pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(300); pg.evaluate('window.scrollTo(0,700)'); pg.wait_for_timeout(400)
    pg.screenshot(path=OUT + '/%s_mid.png' % THEME)
    res['header_top_after_scroll'] = pg.evaluate("(()=>{const h=document.querySelector('.chh');return h?Math.round(h.getBoundingClientRect().top):null})()")
    res['scrollY'] = pg.evaluate('scrollY')
    res['chin_bg'] = pg.evaluate("getComputedStyle(document.querySelector('.chin')).backgroundColor")
    res['ta_bg'] = pg.evaluate("getComputedStyle(document.querySelector('.chrow textarea')).backgroundColor")
    res['quick_bg'] = pg.evaluate("getComputedStyle(document.querySelector('.quick button')).backgroundColor")
    print(json.dumps(res, indent=1)); print('errors', errs); b.close()
