"""Stutter check: opening a tab should build the screen once and play its slide-in once, even when data arrives
during the slide-in. Network calls get realistic delays (random 150-900 ms). For each tab this counts:
  rebuilds - how many times #app's content was replaced in the 2.5 s after opening
  rises    - how many times the slide-in animation started on the screen's top-level blocks
  restarts - slide-ins that started again after the first round (this is the visible stutter)
  shift    - largest jump of the page content (layout shift score) after the first 300 ms"""
import re, json, time, random, os, sys
exec(open('test/e2e.py').read().split('def run():')[0])
random.seed(int(os.environ.get('SEED', '7')))
DELAY = os.environ.get('NODELAY') != '1'
def slow(route):
    if DELAY and '/rest/v1/' in route.request.url: time.sleep(random.uniform(0.15, 0.9))
    return handle(route)

PROBE = """
window.__m={rebuild:0,rise:0,firsts:new Set(),restart:0,shift:0,t0:performance.now()};
new MutationObserver(ms=>{for(const m of ms)if(m.target.id==='app'&&m.type==='childList'&&m.addedNodes.length>2){window.__m.rebuild++;break}}).observe(document.getElementById('app'),{childList:true});
document.addEventListener('animationstart',e=>{const el=e.target;if(e.animationName!=='rise'||!el.parentElement||el.parentElement.id!=='app')return;const m=window.__m;m.rise++;
  const key=[...el.parentElement.children].indexOf(el);if(m.firsts.has(key))m.restart++;else m.firsts.add(key)},true);
try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput&&performance.now()-window.__m.t0>300)window.__m.shift=Math.max(window.__m.shift,e.value)}).observe({type:'layout-shift',buffered:false})}catch(e){}
"""
RESET = "(()=>{const m=window.__m;m.rebuild=0;m.rise=0;m.firsts=new Set();m.restart=0;m.shift=0;m.t0=performance.now()})()"
TABS = ['friends', 'week', 'progress', 'pup', 'settings', 'today', 'friends', 'today']
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}")
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route(SB + '/**', slow); pg.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(400)
    pg.evaluate(PROBE)
    pg.fill('input[name=email]', 'y@x.com'); pg.fill('input[name=pw]', 'goodpass1'); pg.click('.go'); pg.wait_for_timeout(3500)
    res['signin->today'] = pg.evaluate("({rebuild:__m.rebuild,rise:__m.rise,restarts:__m.restart,shift:+__m.shift.toFixed(3)})")
    for i, t in enumerate(TABS):
        pg.evaluate(RESET)
        pg.evaluate("location.hash='%s'" % t); pg.wait_for_timeout(2500)
        res[f'{i}:{t}'] = pg.evaluate("({rebuild:__m.rebuild,rise:__m.rise,restarts:__m.restart,shift:+__m.shift.toFixed(3)})")
    # cold start while signed in (web, intro already seen): the screen should slide in once, with the program
    for name, native in [('cold_web', False), ('cold_iphone', True)]:
        pg2 = b.new_page(viewport={'width': 390, 'height': 844})
        init = "try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s);const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){}" % json.dumps(json.dumps(session))
        if native: init += "window.Capacitor={isNativePlatform:()=>true,Plugins:{},getPlatform:()=>'ios'};"
        init += "document.addEventListener('DOMContentLoaded',()=>{" + PROBE.replace('\n', ' ') + "});"
        pg2.add_init_script(init); pg2.on('pageerror', lambda e: errs.append(str(e)))
        pg2.route(SB + '/**', slow); pg2.route(re.compile(r'https://fonts\..*'), lambda r: r.abort())
        pg2.goto('http://localhost:8765/index.html'); pg2.wait_for_timeout(5000)
        res[name] = pg2.evaluate("({rise:__m.rise,restarts:__m.restart,shift:+__m.shift.toFixed(3),loadingSeen:window.__sawLoading||null})")
        pg2.close()
    res['errors'] = errs
    b.close()
bad = 0
for k, v in res.items():
    if isinstance(v, dict) and v.get('restarts'): bad += 1
    print(f'{k}: {v}')
print('tabs with a replayed slide-in:', bad)
