"""Click sweep: on every screen, click every button (one of each kind) and collect page errors and console errors.
Skips buttons that leave the app, sign out, delete or disconnect. Dialogs (confirm) are dismissed. Each screen starts
from a fresh load. Light and dark. Prints every error with the screen and button that caused it."""
import re, json, time, os, sys
exec(open('test/e2e.py').read().split('def run():')[0])
SKIP = re.compile(r'signout|delacct|delete|whoopoff|whoop$|revoke|share|copymcp|reportu|block|unfriend|leave|logout|wipe|reset|discard|tstop', re.I)
SEL = '#app [data-a], #app [data-rs], #app [data-fx], #app [data-bx], #app [data-ck], #app [data-ch], #app summary, #app button'
VIEWS = ['today', 'today+1', 'today-1', 'today+3', 'week', 'progress', 'pup', 'settings', 'friends', 'build', 'chat-' + FRIEND, 'coach']
LIST = """(sel)=>{const seen=new Set(),out=[];document.querySelectorAll(sel).forEach((e,i)=>{if(e.closest('#vsheet,.sheet'))return;
  const ds=e.dataset,k=[e.tagName,ds.a||'',ds.rs||'',ds.fx||'',ds.bx||'',ds.ck||'',ds.ch||'',ds.v||'',ds.k||'',(e.textContent||'').trim().slice(0,18)].join('|');
  if(seen.has(k))return;seen.add(k);e.setAttribute('data-sweep',out.length);out.push(k)});return out}"""
def clear_sheets(pg):
    for _ in range(8):
        if not pg.query_selector('#app .sheet, #aisheet'): return
        if pg.query_selector('#aisheet [data-ai=yes]'): pg.click('#aisheet [data-ai=yes]')
        elif pg.query_selector('#pname'): pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]')
        elif pg.query_selector('#app .sheet [data-a=shclose]'): pg.click('#app .sheet [data-a=shclose]')
        else: return
        pg.wait_for_timeout(350)
errs = []
def run(theme):
    found = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for v in VIEWS:
            pg = b.new_page(viewport={'width': 390, 'height': 844})
            pg.add_init_script("try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_theme','%s');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s);const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('rs_ck',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))}catch(e){};window.open=()=>null;navigator.share=undefined;" % (theme, json.dumps(json.dumps(session))))
            cur = {'btn': 'load'}
            pg.on('pageerror', lambda e, v=v: errs.append((theme, v, cur['btn'], 'pageerror', str(e)[:300])))
            pg.on('console', lambda m, v=v: m.type == 'error' and not re.search(r'net::|Failed to load resource|ERR_|status of 4|status of 5|favicon|WebSocket connection', m.text) and errs.append((theme, v, cur['btn'], 'console', m.text[:300])))
            pg.on('dialog', lambda d: d.dismiss())
            pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.openfreemap|www\.youtube|runset\.fit).*'), lambda r: r.abort())
            pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
            state['settings']['ai'] = {'on': True, 'consent': {'v': 1, 'at': '2026-12-20T10:00:00Z'}} if v == 'coach' else {'on': False}
            base, off = (v if v.startswith('chat-') else v.split('+')[0].split('-')[0], v[len('today'):] if v.startswith('today') else '')
            pg.goto('http://localhost:8765/index.html#' + base); pg.wait_for_timeout(2500)
            clear_sheets(pg)
            if off:
                n = int(off); btn = '[data-a=day][data-v="%s"]' % ('1' if n > 0 else '-1')
                for _ in range(abs(n)): pg.click(btn); pg.wait_for_timeout(250)
            # first-time buddy and unlock sheets cover the screen: answer them
            clear_sheets(pg)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            keys = pg.evaluate(LIST, SEL)
            for i, k in enumerate(keys):
                if SKIP.search(k): continue
                cur['btn'] = k
                el = pg.query_selector('[data-sweep="%d"]' % i)
                if not el:
                    continue
                try:
                    if not el.is_visible(): continue
                    el.click(timeout=1500); pg.wait_for_timeout(180); found += 1
                except Exception as e:
                    continue
                # a sheet opened: click each kind of button inside it once
                sh = pg.evaluate("(()=>{const s=document.querySelector('#vsheet,.cksheet,#app .sheet');if(!s)return [];const seen=new Set(),o=[];s.querySelectorAll('button,[data-a],summary').forEach((e,i)=>{const k=[e.tagName,e.dataset.a||'',e.dataset.v||'',(e.textContent||'').trim().slice(0,14)].join('|');if(seen.has(k))return;seen.add(k);e.setAttribute('data-ssw',o.length);o.push(k)});return o})()")
                for j, sk in enumerate(sh[:10]):
                    if SKIP.search(sk) or re.search(r'close|shclose|Later|Done|Not now', sk): continue
                    q = pg.query_selector('[data-ssw="%d"]' % j)
                    if not q: continue
                    cur['btn'] = k + ' > ' + sk
                    try:
                        if q.is_visible(): q.click(timeout=1200); pg.wait_for_timeout(150); found += 1
                    except Exception: pass
                # back to the screen: close sheets/overlays, return to the view if it moved away
                pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
                for c in ['#vsheet [data-vclose]', '.cksheet [data-a=ckclose]', '#app .sheet [data-a=shclose]', '#trk [data-t=close]', '#trk [data-t=hide]']:
                    q = pg.query_selector(c)
                    if q and q.is_visible():
                        try: q.click(timeout=800)
                        except Exception: pass
                if not pg.evaluate("location.hash.slice(1)").startswith(base) and base != 'today':
                    pg.evaluate("location.hash='%s'" % base); pg.wait_for_timeout(300)
                clear_sheets(pg)
                # rebuilt screen: re-tag the remaining buttons
                pg.evaluate(LIST, SEL)
            pg.close()
        b.close()
    return found
n = run('light') + run('dark')
print('clicks:', n)
seen = set()
for e in errs:
    key = (e[1], e[3], e[4][:120])
    if key in seen: continue
    seen.add(key); print('ERR', e)
print('errors:', len(seen))
