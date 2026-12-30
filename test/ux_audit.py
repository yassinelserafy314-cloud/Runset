"""UI/UX audit capture: every screen and main state at iPhone size (390x844), light and dark, full-page screenshots
plus measurements per screen: words on the whole screen and in the first view, screens of scrolling, tap targets and how
many are under 44x44 pt, font sizes used and how much text is under 13 px, cards, distinct text colours, and axe-core
accessibility violations. Writes /tmp/ux/<theme>_<screen>.png and /tmp/ux/metrics.json."""
import re, json, os, sys, datetime, copy
exec(open('test/e2e.py').read().split('def run():')[0])
OUT = '/tmp/ux'; os.makedirs(OUT, exist_ok=True)
AXE = open('/tmp/node_modules/axe-core/axe.min.js').read()
FX0 = copy.deepcopy(state)
MEASURE = r"""(async()=>{
 const vh=innerHeight, root=document.body, vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0.05};
 const words=t=>(t.match(/[\p{L}\p{N}][\p{L}\p{N}'’.,:%/+-]*/gu)||[]).length;
 // text runs: every text node with letters, its parent style and position
 const tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n,all=0,first=0,small=0,sizes={},colors=new Set(),weights={};
 while(n=tw.nextNode()){const t=n.nodeValue.trim();if(!t)continue;const p=n.parentElement;if(!p||p.closest('script,style,svg title,#intro')||!vis(p))continue;
   const w=words(t);if(!w)continue;const s=getComputedStyle(p),fs=parseFloat(s.fontSize),r=p.getBoundingClientRect(),y=r.top+scrollY;
   all+=w;if(y<vh)first+=w;if(fs<13)small+=w;sizes[fs]=(sizes[fs]||0)+w;colors.add(s.color);weights[s.fontWeight]=(weights[s.fontWeight]||0)+w}
 const taps=[...document.querySelectorAll('button,a[href],input,select,textarea,summary,[data-a],[data-fx],[data-rs],[data-bx],[role=button]')].filter(vis).filter(e=>!e.closest('#intro'));
 // exempt, as WCAG 2.5.8 and Apple allow: a link inside a sentence, and a checkbox or switch whose whole label row is the target (44 pt tall)
 const inline=e=>(e.tagName==='A'||(e.tagName==='BUTTON'&&getComputedStyle(e).display==='inline'))&&e.parentElement&&/^(P|SMALL|SPAN|LI|LABEL)$/.test(e.parentElement.tagName)&&e.parentElement.textContent.trim().length>e.textContent.trim().length+12;
 const inLabel=e=>{const l=e.closest('label');return l&&l.getBoundingClientRect().height>=44};
 const smallEl=taps.filter(e=>{const r=e.getBoundingClientRect();return (r.width<44||r.height<44)&&!inline(e)&&!inLabel(e)});
 const smallT=smallEl.map(e=>(e.getAttribute('aria-label')||e.textContent||e.tagName).trim().slice(0,24)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height));
 const sel=e=>e.tagName.toLowerCase()+(e.classList.length?'.'+[...e.classList].join('.'):'')+(e.dataset.a?'[a='+e.dataset.a+']':'')+' < '+(e.parentElement?(e.parentElement.tagName.toLowerCase()+(e.parentElement.classList.length?'.'+[...e.parentElement.classList].join('.'):'')):'');
 const smallSel=[...new Set(smallEl.map(e=>sel(e)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height)))];
 const cards=[...document.querySelectorAll('#app .card, #app .cd, #app .item')].filter(vis).length;
 const sections=[...document.querySelectorAll('#app h2, #app .sec')].filter(vis).length;
 let axe={};try{const r=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']},resultTypes:['violations']});
   r.violations.forEach(v=>axe[v.id]={impact:v.impact,n:v.nodes.length,help:v.help,eg:v.nodes.slice(0,3).map(x=>(x.target||[]).join(' ').slice(0,80))})}catch(e){axe={error:String(e)}}
 return {text:(document.querySelector(".sheet,.cksheet")?document.querySelector(".sheet,.cksheet").innerText+"\n=====\n":"")+document.body.innerText,words:all,wordsFirstView:first,wordsUnder13px:small,screens:+(document.scrollingElement.scrollHeight/vh).toFixed(1),taps:taps.length,tapsUnder44:smallT.length,smallTaps:smallT.slice(0,12),smallSel,
   fontSizes:Object.fromEntries(Object.entries(sizes).sort((a,b)=>+a[0]-+b[0])),weights,textColours:colors.size,cards,sections,axe}})()"""

def page(b, theme, when, signed=True, fresh=False, native=False):
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.clock.install(time=datetime.datetime.fromisoformat(when)); pg.clock.resume()
    init = "try{localStorage.setItem('rs_intro','1');localStorage.setItem('rs_theme','%s');" % theme
    if not fresh: init += "localStorage.setItem('rs_seen','1');"
    if signed: init += "localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s);" % json.dumps(json.dumps(session))
    init += "}catch(e){};"
    if native: init += "window.Capacitor={isNativePlatform:()=>true,Plugins:{},getPlatform:()=>'ios'};"
    pg.add_init_script(init)
    pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    return pg

def settle(pg, ms=2200):
    pg.wait_for_timeout(ms)
    if pg.query_selector('#pname'):
        pg.fill('#pname', 'Biscuit'); pg.click('[data-a=petgo]'); pg.wait_for_timeout(500)
    for _ in range(3):
        q = pg.query_selector('#app .sheet [data-a=shclose]')
        if q: q.click(); pg.wait_for_timeout(400)

def shot(pg, theme, name, metrics, full=True):
    pg.add_style_tag(content='*{animation-duration:0s!important;animation-delay:0s!important;transition:none!important;caret-color:transparent!important}')
    pg.wait_for_timeout(250)
    pg.evaluate(AXE)
    m = pg.evaluate(MEASURE)
    pg.screenshot(path=f'{OUT}/{theme}_{name}.png', full_page=full)
    metrics[f'{theme}_{name}'] = m
    print(f'{theme:5s} {name:14s} words {m["words"]:4d} (first view {m["wordsFirstView"]:3d}) screens {m["screens"]:4.1f} taps {m["taps"]:3d} small {m["tapsUnder44"]:3d} axe {len(m["axe"])}')

EVE = '2026-12-30T18:30:00+02:00'; MORN = '2026-12-30T08:15:00+02:00'
metrics = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for th in os.environ.get('THEMES','light,dark').split(','):
        state.clear(); state.update(copy.deepcopy(FX0))
        fxp = b.new_page(); fxp.route(re.compile(r'https://fonts\..*'), lambda r: r.abort()); fxp.goto('http://localhost:8765/test/blank.html'); state['programs'] = fxp.evaluate(H + ';window.__FX.program'); fxp.close()
        # sign in / create account
        pg = page(b, th, EVE, signed=False); pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500); shot(pg, th, 'signin', metrics); pg.close()
        pg = page(b, th, EVE, signed=False, fresh=True); pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500); shot(pg, th, 'signup', metrics); pg.close()
        # morning: check-in sheet over Today
        pg = page(b, th, MORN); pg.goto('http://localhost:8765/index.html'); settle(pg); shot(pg, th, 'today_checkin', metrics, full=False); pg.close()
        # main screens, evening
        for v in ['today', 'week', 'coach', 'you', 'progress', 'pup', 'settings', 'friends', 'chat-' + FRIEND, 'build']:
            pg = page(b, th, EVE); pg.goto('http://localhost:8765/index.html#' + v); settle(pg)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            shot(pg, th, v[:8].replace('-', ''), metrics)
            if v == 'today':
                # each plan item opened
                for k in ['gym', 'run']:
                    q = pg.query_selector(f'#app .item[data-k={k}] [data-a=open], #app .item[data-k={k}]')
                    if q:
                        try: q.click(timeout=1500); pg.wait_for_timeout(600); shot(pg, th, 'today_' + k, metrics)
                        except Exception as e: print('no', k, e)
                        pg.evaluate("location.hash='today'"); pg.wait_for_timeout(500)
                # exercise video sheet
                q = pg.query_selector('#app [data-vid]')
                if q:
                    try: q.click(timeout=1500); pg.wait_for_timeout(700); shot(pg, th, 'video_sheet', metrics, full=False); pg.keyboard.press('Escape')
                    except Exception: pass
            pg.close()
        # coach (AI on)
        state['settings']['ai'] = {'on': True, 'v': 9, 'at': '2026-12-20T10:00:00Z'}
        pg = page(b, th, EVE); pg.goto('http://localhost:8765/index.html#coach'); settle(pg); shot(pg, th, 'coach', metrics); pg.close()
        state['settings']['ai'] = {'on': False}
        # run tracker
        pg = page(b, th, EVE); pg.goto('http://localhost:8765/index.html'); settle(pg); pg.evaluate("trkOpen()"); pg.wait_for_timeout(1200); shot(pg, th, 'tracker', metrics, full=False); pg.close()
        # brand-new user: empty Today and the plan questions
        saved = copy.deepcopy(state)
        state['programs'] = None; state['settings'] = {}; state['logs'] = {}; user['user_metadata'] = {'terms_v': 1}
        pg = page(b, th, EVE); pg.goto('http://localhost:8765/index.html'); settle(pg); shot(pg, th, 'new_today', metrics)
        pg.evaluate("location.hash='intake'"); pg.wait_for_timeout(1200); shot(pg, th, 'new_intake', metrics); pg.close()
        state.clear(); state.update(saved)
    b.close()
json.dump(metrics, open(f'{OUT}/metrics.json', 'w'), indent=1)
