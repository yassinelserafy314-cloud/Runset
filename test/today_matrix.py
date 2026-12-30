"""Today screen in each of its states, light and dark: screenshots to /tmp/ux/tm_<theme>_<state>.png plus a short
text summary per state (first-view words, lime buttons in the first view, the readiness track's word). Not part of the
pass/fail suite: it is for looking at the redesign. Run with the local server on port 8765."""
import re, json, os, sys, datetime, copy
exec(open('test/ux_audit.py').read().split("EVE = '")[0])
OUT = '/tmp/ux'
T = '2026-12-30'
def days(n):
    d = datetime.date.fromisoformat(T); return [(d - datetime.timedelta(days=i)).isoformat() for i in range(n - 1, -1, -1)]
def hd(vals, cal=False):
    return [{"day": d, "recovery": v, "hrv": 50 + i, "rhr": 58, "sleep_hours": 7.2, "sleep_perf": 88, "strain": 11.3, "calibrating": cal} for i, (d, v) in enumerate(zip(days(len(vals)), vals))]
DEC = [{"id": "d1", "created_at": "2026-12-30T05:00:00Z", "title": "Today's run is easier", "summary": "Recovery dipped two days in a row, so the intervals drop by one.", "changed": True, "seen_at": None, "undone_at": None}]
STATES = {
    'ask_evening':   dict(when='2026-12-30T18:30:00+02:00'),
    'ask_morning':   dict(when='2026-12-30T08:30:00+02:00', sheet=True),
    'ck_good':       dict(when='2026-12-30T10:30:00+02:00', check={'energy': 4, 'sore': 2, 'sleep': 7.5}),
    'ck_low':        dict(when='2026-12-30T10:30:00+02:00', check={'energy': 1, 'sore': 3, 'sleep': 5}),
    'ck_pain':       dict(when='2026-12-30T10:30:00+02:00', check={'energy': 3, 'sore': 2, 'shoulder': 4}, watch=[{'part': 'shoulder', 'since': '2026-12-20'}]),
    'whoop_green':   dict(when='2026-12-30T10:30:00+02:00', hd=hd([55, 60, 70, 64, 72, 68, 81])),
    'whoop_red':     dict(when='2026-12-30T10:30:00+02:00', hd=hd([55, 60, 70, 64, 40, 35, 22])),
    'whoop_calib':   dict(when='2026-12-30T10:30:00+02:00', hd=hd([60, 66], cal=True)),
    'whoop_waiting': dict(when='2026-12-30T07:30:00+02:00', hd=[x for x in hd([55, 60, 70, 64, 72, 68, 1]) if x['day'] != T]),
    'all_done':      dict(when='2026-12-30T20:30:00+02:00', check={'energy': 4, 'sore': 2}, log={'tennis': {'done': True, 'min': 90, 'rating': 4}}),
    'two_one_done':  dict(when='2026-12-31T19:00:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}, log={'run': {'done': True, 'km': 3.2, 'min': 22}}),
    'coach_on':      dict(when='2026-12-30T10:30:00+02:00', ai=True, dec=DEC),
    'menu_open':     dict(when='2026-12-30T10:30:00+02:00', check={'energy': 4, 'sore': 2}, menu=True),
    'yesterday':     dict(when='2026-12-31T10:30:00+02:00', today='2026-12-31', go=-1, logday='2026-12-30'),
    'tomorrow':      dict(when='2026-12-30T10:30:00+02:00', check={'energy': 4, 'sore': 2}, go=1),
    'run_gym_day':   dict(when='2026-12-31T07:30:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}),
    'run_details':   dict(when='2026-12-31T07:30:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}, act=['[data-a=open][data-k=run]']),
    'gym_open':      dict(when='2026-12-31T07:30:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}, act=['[data-a=open][data-k=gym]']),
    'gym_info':      dict(when='2026-12-31T07:30:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}, act=['[data-a=open][data-k=gym]', '[data-a=exinfo]']),
    'fin_gym':       dict(when='2026-12-31T07:30:00+02:00', today='2026-12-31', check={'energy': 4, 'sore': 2}, act=['[data-a=open][data-k=gym]', '[data-a=logall]', '[data-a=finish]']),
    'fin_tennis':    dict(when='2026-12-30T18:30:00+02:00', check={'energy': 4, 'sore': 2}, act=['[data-a=done][data-k=tennis]']),
    'fin_run_past':  dict(when='2027-01-01T10:30:00+02:00', today='2027-01-01', go=-1, act=['[data-a=done][data-k=run]']),
    'paused':        dict(when='2026-12-30T10:30:00+02:00', pause={'from': '2026-12-29', 'to': '2027-01-03', 'kind': 'sick'}),
}
only = sys.argv[1:] or list(STATES)
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    fxp = b.new_page(); fxp.route(re.compile(r'https://fonts\..*'), lambda r: r.abort()); fxp.goto('http://localhost:8765/test/blank.html')
    PROG = fxp.evaluate(H + ';window.__FX.program'); fxp.close()
    for th in ['light', 'dark']:
        for name in only:
            st = STATES[name]; day = st.get('today', T)
            state.clear(); state.update(copy.deepcopy(FX0)); state['programs'] = PROG
            lg = dict(state['logs'].get(day, {}))
            if st.get('check'): lg['check'] = st['check']
            for k, v in (st.get('log') or {}).items(): lg[k] = v
            state['logs'][day] = lg
            if st.get('watch'): state['settings']['watch'] = st['watch']
            if st.get('ai'): state['settings']['ai'] = {'on': True, 'v': 2, 'at': '2026-12-20T10:00:00Z'}
            if st.get('pause'): state['settings']['pauses'] = [st['pause']]
            HDv, DECv = st.get('hd'), st.get('dec')
            def mk(HDv, DECv):
              def hh(route):
                u = route.request.url
                if '/rest/v1/health_daily' in u: return route.fulfill(json=HDv or [])
                if '/rpc/whoop_status' in u and HDv is not None: return route.fulfill(json=[{"connected": True, "connected_at": "2026-12-14T18:00:00Z", "last_sync": "2026-12-30T05:00:00Z", "last_error": None}])
                if '/rest/v1/coach_decisions' in u and route.request.method == 'GET': return route.fulfill(json=DECv or [])
                return handle(route)
              return hh
            hh = mk(HDv, DECv)
            pg = page(b, th, st['when'])
            if not st.get('sheet'): pg.add_init_script("try{localStorage.setItem('rs_ck','%s')}catch(e){}" % day)
            pg.route(re.compile(r'^https?://(?!localhost)'), lambda r: r.abort())
            pg.unroute(SB + '/**'); pg.route(SB + '/**', hh)
            pg.goto('http://localhost:8765/index.html#today'); settle(pg)
            if st.get('go'):
                pg.click('[data-a=day][data-v="%d"]' % st['go']); pg.wait_for_timeout(500)
            for sel in st.get('act', []):
                q = pg.query_selector(sel)
                assert q, 'missing ' + sel + ' in ' + name
                q.click(); pg.wait_for_timeout(500)
            if st.get('menu'):
                q = pg.query_selector('[data-a=smenu]')
                if q: q.click(); pg.wait_for_timeout(300)
            info = pg.evaluate(r"""(()=>{const vh=innerHeight,vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<vh&&r.bottom>0};
              const words=t=>(t.match(/[\p{L}\p{N}][\p{L}\p{N}'’.,:%/+-]*/gu)||[]).length;let fv=0;
              const w=document.createTreeWalker(document.querySelector('#app'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(e&&vis(e)&&getComputedStyle(e).visibility!=='hidden')fv+=words(n.textContent)}
              const lime=[...document.querySelectorAll('#app .btn,#app button')].filter(e=>vis(e)&&/rgb\(200, 238, 39\)/.test(getComputedStyle(e).backgroundColor)).map(e=>e.innerText.trim().slice(0,24));
              const tw=document.querySelector('.rtkv');return {firstViewWords:fv,limeFirstView:lime,track:tw?tw.innerText:null,sheet:!!document.querySelector('.cksheet'),
              overflow:document.scrollingElement.scrollWidth>innerWidth}})()""")
            pg.add_script_tag(content=AXE)
            ax = pg.evaluate("(async()=>{const r=await axe.run(document,{resultTypes:['violations']});return r.violations.map(v=>v.id+':'+v.nodes.length+':'+v.nodes.map(n=>n.html.slice(0,140)).join(' | '))})()")
            info['axe'] = ax
            res[th + '_' + name] = info
            pg.screenshot(path=f'{OUT}/tm_{th}_{name}.png', full_page=True); pg.close()
    b.close()
for k, v in res.items(): print(k, v)
json.dump(res, open(OUT + '/today_matrix.json', 'w'), indent=1)
