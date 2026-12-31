"""Coach tab: opens and returns at the latest message, the last message sits just above the message box, a half-typed
message survives redraws and tab switches, the box grows with the text, quick replies and Enter wait while the coach answers,
and the reply scrolls into view."""
import sys, re, json, datetime
exec(open('test/e2e.py').read().split('def run():')[0])
dark = 'dark' in sys.argv
errors = []
MSGS = [{"id": i, "role": "user" if i % 2 == 0 else "assistant", "content": ("Question %d about my training?" % i) if i % 2 == 0 else ("Here's the plan:\n- **Tuesday**: Gym A, 45 min\n- Thursday: easy run 25 min\n\nKeep it easy today. Answer %d." % i), "created_at": "2026-12-%02dT0%d:00:00Z" % (20 + i // 4, i % 8)} for i in range(14)]
MOCK = """window.__calls=[];const _f=window.fetch;window.fetch=async(u,o)=>{if(String(u).includes('/functions/v1/coach')){const b=JSON.parse(o.body||'{}');__calls.push(b.message||b.action);await new Promise(r=>setTimeout(r,1200));if(b.message==='fail')return new Response(JSON.stringify({error:'Your coach is busy. Try again.'}),{status:500,headers:{'content-type':'application/json'}});return new Response(JSON.stringify({reply:"Sure. Here's what I'd do:\\n- Rest today\\n- Easy run tomorrow",changed:false}),{headers:{'content-type':'application/json'}})}return _f(u,o)};"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 390, 'height': 844}, has_touch=True)
    pg.clock.install(time=datetime.datetime.fromisoformat('2026-12-30T10:30:00+02:00')); pg.clock.resume()
    pg.add_init_script(MOCK);pg.add_init_script(("localStorage.setItem('rs_theme','dark');" if dark else '') + "try{localStorage.setItem('rs_seen','1');localStorage.setItem('rs_intro','1');localStorage.setItem('rs_ck','2026-12-30');localStorage.setItem('sb-rqkwcvilkpokxackjhvo-auth-token',%s)}catch(e){}" % json.dumps(json.dumps(session)))
    pg.on('pageerror', lambda e: errors.append(str(e)))
    def hh(route):
        if '/rest/v1/coach_messages' in route.request.url and route.request.method == 'GET': return route.fulfill(json=list(reversed(MSGS)))
        return handle(route)
    pg.route(SB + '/**', hh); pg.route(re.compile(r'https://(fonts\.|tiles\.|www\.youtube|runset\.fit).*'), lambda r: r.abort())
    pg.goto('http://localhost:8765/test/blank.html'); state['programs'] = pg.evaluate(H + ';window.__FX.program')
    state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
    pg.goto('http://localhost:8765/index.html#coach'); pg.wait_for_timeout(2500)
    def gap():
        return pg.evaluate("(()=>{const m=[...document.querySelectorAll('#aimsgs .msg')].pop();const c=document.querySelector('.chin');return Math.round(c.getBoundingClientRect().top-m.getBoundingClientRect().bottom)})()")
    def atbottom(): return pg.evaluate("Math.round(document.body.scrollHeight-innerHeight-scrollY)")
    out = {}
    out['open_gap'] = gap(); out['open_atbottom'] = atbottom()
    # switching to Coach: the message box stays pinned to the bottom of the screen while the view fades in
    pg.evaluate("location.hash='#week'"); pg.wait_for_timeout(700)
    pg.evaluate("location.hash='#coach'"); pg.wait_for_timeout(90)
    out['chin_pinned_while_entering'] = pg.evaluate("(()=>{const c=document.querySelector('.chin');const r=c.getBoundingClientRect();return Math.round(innerHeight-r.bottom)})()")
    pg.wait_for_timeout(900); out['open_atbottom2'] = atbottom()
    pg.click('#aitxt'); pg.keyboard.type('Half typed'); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(300)
    pg.evaluate("render()"); pg.wait_for_timeout(200)
    out['draft_after_blur_render'] = pg.evaluate("document.getElementById('aitxt').value")
    pg.evaluate("location.hash='#today'"); pg.wait_for_timeout(500); pg.evaluate("location.hash='#coach'"); pg.wait_for_timeout(600)
    out['draft_after_tab_switch'] = pg.evaluate("document.getElementById('aitxt').value"); out['return_atbottom'] = atbottom()
    pg.click('#aitxt'); pg.keyboard.press('Control+a'); pg.keyboard.press('Backspace')
    pg.keyboard.type('line one'); pg.keyboard.press('Shift+Enter'); pg.keyboard.type('line two'); pg.keyboard.press('Shift+Enter'); pg.keyboard.type('three')
    out['grow'] = pg.evaluate("[document.getElementById('aitxt').offsetHeight,document.getElementById('aitxt').scrollHeight]")
    pg.keyboard.press('Control+a'); pg.keyboard.press('Backspace'); pg.wait_for_timeout(100)
    out['shrink'] = pg.evaluate("document.getElementById('aitxt').offsetHeight")
    pg.keyboard.type('How did this week go?'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    out['think'] = bool(pg.query_selector('.msg.think')); out['quick_disabled'] = pg.evaluate("[...document.querySelectorAll('[data-aq]')].every(b=>b.disabled)")
    pg.keyboard.type('typed while waiting'); pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    out['enter_while_busy_keeps'] = pg.evaluate("document.getElementById('aitxt').value")
    pg.wait_for_timeout(1500)
    out['after_reply_atbottom'] = atbottom(); out['after_reply_text'] = pg.evaluate("document.getElementById('aitxt').value"); out['calls'] = pg.evaluate('__calls')
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(400); out['reply_gap'] = gap()
    want = {'open_gap': lambda v: 0 <= v <= 40, 'open_atbottom': lambda v: v <= 2, 'draft_after_blur_render': 'Half typed', 'draft_after_tab_switch': 'Half typed', 'return_atbottom': lambda v: v <= 2,
            'grow': lambda v: v[0] >= v[1] - 4, 'shrink': lambda v: v < 60, 'think': True, 'quick_disabled': True, 'enter_while_busy_keeps': 'typed while waiting', 'after_reply_atbottom': lambda v: v <= 2,
            'after_reply_text': 'typed while waiting', 'calls': ['How did this week go?'], 'reply_gap': lambda v: 0 <= v <= 40, 'chin_pinned_while_entering': lambda v: 70 <= v <= 100, 'open_atbottom2': lambda v: v <= 2}
    for k, w in want.items():
        ok = w(out[k]) if callable(w) else out[k] == w
        if not ok: errors.append('%s: %r' % (k, out[k]))
    b.close()
print('errors:', errors)
