"""Phase H final check: every screen in light, dark and the largest text size (iPhone text scale capped at 1.35 by
the app), measured with the audit's MEASURE (words, taps under 44 pt, font sizes, axe) plus overflow and clipped text.
Reduce Motion: a separate pass with prefers-reduced-motion checks nothing is still animating after the screen settles.
Writes /tmp/ux/h_<mode>_<screen>.png and /tmp/ux/h_metrics.json. Run with the local server on port 8765."""
import re, json, os, sys, datetime, copy
exec(open('test/ux_audit.py').read().split("EVE = '")[0])
EVE = '2026-12-30T18:30:00+02:00'; MORN = '2026-12-30T08:15:00+02:00'
SCREENS = [('today', '#today', []), ('week', '#week', []), ('coach', '#coach', []), ('you', '#you', []),
           ('progress', '#progress', [])] + [('progress-' + k, '#progress-' + k, []) for k in ['goals', 'muscles', 'strength', 'runs', 'consistency', 'more']] + \
          [('pup', '#pup', []), ('settings', '#settings', [])] + [('settings-' + k, '#settings-' + k, []) for k in ['pause', 'training', 'today', 'coach', 'connections', 'profile', 'account', 'advanced']] + \
          [('friends', '#friends', []), ('friends-menu', '#friends', ['[data-fx=fmenu]']), ('chat', '#chat-' + FRIEND, [])] + \
          [('build-' + k, '#build-' + k, []) for k in ['week', 'gym', 'runs', 'sports', 'more']] + \
          [('tennis-open', '#today', ['[data-a=open][data-k=tennis]']), ('finish', '#today', ['[data-a=done][data-k=tennis]'])]
CLIP = r"""(()=>{const out=[];document.querySelectorAll('#app *, nav.tabs *').forEach(e=>{const s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden'||e.closest('svg')||e.matches('input,textarea,select,.quick,.quick *,.bsteps,.bsteps *'))return;
  if(e.children.length===0&&e.textContent.trim()&&e.scrollWidth>e.clientWidth+1&&s.overflow!=='visible'&&s.textOverflow!=='clip')out.push(e.tagName.toLowerCase()+'.'+[...e.classList].join('.')+': '+e.textContent.trim().slice(0,30))});
  return {overflow:document.scrollingElement.scrollWidth>innerWidth+1,clipped:[...new Set(out)].slice(0,6)}})()"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    fxp = b.new_page(); fxp.goto('http://localhost:8765/test/blank.html'); PROG = fxp.evaluate(H + ';window.__FX.program'); fxp.close()
    modes = sys.argv[1].split(',') if len(sys.argv) > 1 else ['light', 'dark', 'big']
    for mode in [m for m in modes if m != 'motion']:
        th = 'dark' if mode == 'dark' else 'light'
        # sign-in and sign-up
        for nm, fresh in [('signin', False), ('signup', True)]:
            state.clear(); state.update(copy.deepcopy(FX0)); state['programs'] = PROG
            pg = page(b, th, EVE, signed=False, fresh=fresh); pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500)
            if mode == 'big': pg.evaluate("document.documentElement.style.fontSize='21.6px';document.documentElement.classList.add('bigtext')"); pg.wait_for_timeout(200)
            pg.add_script_tag(content=AXE); m = pg.evaluate(MEASURE); m.update(pg.evaluate(CLIP)); m.pop('text', None)
            pg.screenshot(path=f'{OUT}/h_{mode}_{nm}.png', full_page=True); res[f'{mode}_{nm}'] = m; pg.close()
        for nm, hv, acts in SCREENS + [('today-morning', '#today', [])]:
            state.clear(); state.update(copy.deepcopy(FX0)); state['programs'] = PROG
            if nm == 'coach': state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
            pg = page(b, th, MORN if nm == 'today-morning' else EVE)
            if nm != 'today-morning': pg.add_init_script("try{localStorage.setItem('rs_ck','2026-12-30')}catch(e){}")
            pg.goto('http://localhost:8765/index.html' + hv); settle(pg)
            if nm != 'today-morning': pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            if mode == 'big': pg.evaluate("document.documentElement.style.fontSize='21.6px';document.documentElement.classList.add('bigtext')"); pg.wait_for_timeout(300)
            for a in acts:
                q = pg.query_selector(a)
                if not q: res[f'{mode}_{nm}'] = {'error': 'missing ' + a}; break
                q.click(); pg.wait_for_timeout(600)
            pg.add_script_tag(content=AXE); m = pg.evaluate(MEASURE); m.update(pg.evaluate(CLIP)); m.pop('text', None)
            pg.screenshot(path=f'{OUT}/h_{mode}_{nm}.png', full_page=True); res[f'{mode}_{nm}'] = m; pg.close()
    if 'motion' in modes or len(sys.argv) == 1:
        ctx = b.new_context(reduced_motion='reduce', viewport={'width': 390, 'height': 844})
        for nm, hv, acts in [('today', '#today', []), ('finish', '#today', ['[data-a=done][data-k=tennis]']), ('you', '#you', []), ('friends', '#friends', [])]:
            state.clear(); state.update(copy.deepcopy(FX0)); state['programs'] = PROG
            pg = ctx.new_page(); pg.clock.install(time=datetime.datetime.fromisoformat(EVE)); pg.clock.resume()
            pg.add_init_script("try{localStorage.setItem('rs_intro','1');localStorage.setItem('rs_seen','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
            pg.route(SB + '/**', handle); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
            pg.goto('http://localhost:8765/index.html' + hv); pg.wait_for_timeout(2500)
            for a in acts:
                q = pg.query_selector(a)
                if q: q.click(); pg.wait_for_timeout(200)
            run = pg.evaluate("document.getAnimations().filter(a=>a.playState==='running'&&(a.effect&&a.effect.getTiming().iterations===Infinity||a.effect.getTiming().duration>1)).map(a=>(a.animationName||a.transitionProperty||'anim')+' on '+(a.effect.target&&a.effect.target.className||'').toString().slice(0,30))")
            res['motion_' + nm] = {'running': run}; pg.close()
    b.close()
json.dump(res, open(f'{OUT}/h_metrics.json', 'w'), indent=1)
bad = 0
for k, m in res.items():
    if 'error' in m: print(k, 'ERROR', m['error']); bad += 1; continue
    if k.startswith('motion_'):
        print(f'{k:28s} running {m["running"]}'); bad += bool(m['running']); continue
    issues = []
    if m.get('tapsUnder44'): issues.append(f'small {m["tapsUnder44"]} {m.get("smallTaps", m.get("smallSel", []))[:3]}')
    if m.get('axe'): issues.append('axe ' + ','.join(m['axe'].keys()))
    if m.get('overflow'): issues.append('OVERFLOW')
    if m.get('clipped'): issues.append('clipped ' + '; '.join(m['clipped'][:3]))
    bad += bool(issues)
    print(f'{k:28s} words {m["words"]:4d} first {m["wordsFirstView"]:3d}  ' + (' | '.join(issues) if issues else 'ok'))
print('screens with issues:', bad)
