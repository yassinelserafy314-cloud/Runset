"""Patch 6: Whoop connection in Settings, recovery card on Today."""
import pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
s = P.read_text()
def sw(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: raise SystemExit(f'{c} matches (want {n}) for: {old[:90]!r}')
    s = s.replace(old, new)

# Settings: Whoop row
sw('<div class="srow"><div><b>Notifications</b>',
   '<div class="srow"><div><b>Whoop</b><small id="whoopst">Recovery, strain and sleep from your Whoop</small></div><button class="btn ghost sm" data-rs="whoop" id="whoopbtn">Connect</button></div><div class="srow" id="whooprow2" style="display:none"><div><small>Syncs every hour</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn ghost sm" data-rs="whoopsync">Sync now</button><button class="lnk" style="color:var(--red)" data-rs="whoopoff">Disconnect</button></div></div><div class="srow"><div><b>Notifications</b>')

# Settings handlers
sw("  if(a==='grants'){", r"""  if(a==='whoop'){if(b.dataset.on==='1')return;b.disabled=true;const st=document.getElementById('whoopst');st.textContent='Opening Whoop…';
    const r=await RS.sb.functions.invoke('whoop/start',{method:'POST'});b.disabled=false;
    if(r.error||!r.data||!r.data.url){let m='';try{m=(await r.error.context.json()).error}catch(x){}st.textContent='Couldn’t start: '+(m||(r.error&&r.error.message)||'try again');return}
    location.href=r.data.url;return}
  if(a==='whoopsync'){b.disabled=true;b.textContent='Syncing…';const r=await RS.sb.functions.invoke('whoop/sync',{method:'POST'});b.disabled=false;b.textContent='Sync now';
    if(r.error){say('Sync failed. Try again later.');return}say('Whoop synced');window.HD=null;window.loadHealth&&loadHealth(true);return}
  if(a==='whoopoff'){if(!confirm('Disconnect Whoop? Your past recovery data stays in Runset.'))return;await RS.sb.functions.invoke('whoop/disconnect',{method:'POST'});say('Whoop disconnected');
    const bt=document.getElementById('whoopbtn');bt.dataset.on='0';bt.textContent='Connect';document.getElementById('whooprow2').style.display='none';document.getElementById('whoopst').textContent='Recovery, strain and sleep from your Whoop';return}
  if(a==='grants'){""")

# status check when Settings shows
sw("  new MutationObserver(upd).observe(document.getElementById('app'),{childList:true})}",
   """  new MutationObserver(upd).observe(document.getElementById('app'),{childList:true})}
new MutationObserver(async()=>{const bt=document.getElementById('whoopbtn');if(!bt||bt.dataset.chk||!window.RS||!RS.uid())return;bt.dataset.chk='1';
  try{const r=await RS.sb.rpc('whoop_status');const w=r.data&&r.data[0];if(w&&w.connected){bt.dataset.on='1';bt.textContent='Connected ✓';document.getElementById('whooprow2').style.display='';
    document.getElementById('whoopst').textContent=w.last_error?'Last sync had a problem: '+w.last_error.slice(0,80):w.last_sync?'Last synced '+new Date(w.last_sync).toLocaleString([], {weekday:'short',hour:'2-digit',minute:'2-digit'}):'Connected, first sync pending'}}catch(x){}
}).observe(document.getElementById('app'),{childList:true});
(function(){const q=new URLSearchParams(location.search),w=q.get('whoop');if(!w)return;history.replaceState(null,'',location.pathname+location.hash);
  const msg={connected:'Whoop connected 🎉 Recovery shows on Today.',cancelled:'Whoop connection cancelled.',expired:'That Whoop link expired. Try Connect again.',error:'Whoop connection failed. Try again.'}[w];
  if(msg)setTimeout(()=>{const d=document.createElement('div');d.className='toast';d.textContent=msg;document.body.append(d);setTimeout(()=>d.remove(),3500)},1200)})();""")

# Today: recovery card
sw("  const weekNote=!before&&weekCfg(w).note;", r"""  if(isToday){loadHealth(false);const hc=recoveryHTML(date,plan(date));if(hc)h+=hc}
  const weekNote=!before&&weekCfg(w).note;""")

# helpers before events
sw("/* ---------- events ---------- */", r"""/* ---------- health (Whoop) ---------- */
window.HD=null;let hdLoading=false,hdAt=0;
async function loadHealth(force){if(hdLoading||!window.RS||!RS.uid())return;if(!force&&HD&&Date.now()-hdAt<300000)return;hdLoading=true;
  try{const r=await RS.sb.from('health_daily').select('*').gte('day',addD(today(),-13)).order('day');if(!r.error){HD=r.data||[];hdAt=Date.now();if(S.view==='today')safeRender()}}catch(x){}hdLoading=false}
window.loadHealth=loadHealth;
function recoveryHTML(date,items){if(!HD||!HD.length)return'';const t=HD.find(x=>x.day===date),y=HD.find(x=>x.day===addD(date,-1));
  if(!t||t.recovery==null){const last=HD.filter(x=>x.recovery!=null).slice(-1)[0];return last?`<div class="card rec"><div class="rech"><div class="ring" style="--p:0;--c:var(--soft)">–</div><div><b>Recovery</b><small>Waiting for last night’s score from Whoop. Open the Whoop app to sync it.</small></div></div></div>`:''}
  const p=t.recovery,col=p>=67?'#2fa84f':p>=34?'#e7b416':'#d64532',zone=p>=67?'Green':p>=34?'Yellow':'Red';
  const has=k=>items.some(x=>x.k===k),sp=items.some(x=>!['run','gym','task'].includes(x.k));
  let tip=p>=67?'Green light: you’re ready to push today’s session.':p>=34?'Train as planned, but keep the effort controlled.':'Low recovery: go easy today.';
  if(p<34){if(has('gym'))tip+=' Do one set fewer per exercise and stop 3 reps short.';else if(has('run'))tip+=' Keep the run very easy, or walk it.';else if(sp)tip+=' Play, but skip extra drills.';else tip+=' A walk and early night will help most.'}
  if(t.calibrating)tip='Whoop is still learning your baseline, so the first scores are rough. '+tip;
  const hrs=t.sleep_hours!=null?Math.floor(t.sleep_hours)+'h '+String(Math.round((t.sleep_hours%1)*60)).padStart(2,'0')+'m':null;
  const bars=HD.slice(-7).map(x=>{const v=x.recovery;const c=v==null?'var(--soft)':v>=67?'#2fa84f':v>=34?'#e7b416':'#d64532';return`<i title="${esc(x.day)}: ${v==null?'no score':v+'%'}" style="height:${v==null?6:Math.max(8,v*0.36)}px;background:${c}"></i>`}).join('');
  return`<div class="card rec"><div class="rech"><div class="ring" style="--p:${p};--c:${col}"><span>${p}<small>%</small></span></div><div><b>Recovery · ${zone}</b><small>${esc(tip)}</small></div></div>
  <div class="recm">${t.hrv!=null?`<span><em>HRV</em><b>${Math.round(t.hrv)}</b> ms</span>`:''}${t.rhr!=null?`<span><em>Resting HR</em><b>${Math.round(t.rhr)}</b></span>`:''}${hrs?`<span><em>Sleep</em><b>${hrs}</b>${t.sleep_perf!=null?' · '+t.sleep_perf+'%':''}</span>`:''}${y&&y.strain!=null?`<span><em>Strain yesterday</em><b>${y.strain}</b></span>`:''}</div>
  <div class="spark" aria-label="Recovery, last 7 days">${bars}</div></div>`}

/* ---------- events ---------- */""")

# CSS
sw("/* social */", r"""/* recovery */
.rec .rech{display:flex;gap:14px;align-items:center}
.rec .rech small{display:block;color:var(--mute);font-size:14px;margin-top:2px}
.ring{--p:50;--c:#2fa84f;flex:none;width:68px;height:68px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--c) calc(var(--p)*1%),rgba(118,118,128,.16) 0);position:relative;font-family:Archivo,sans-serif;font-weight:800;font-size:20px}
.ring::before{content:'';position:absolute;inset:7px;border-radius:50%;background:#fff}
.ring span,.ring{z-index:0}.ring span{position:relative}.ring small{font-size:11px}
.recm{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin-top:14px}
.recm span{background:var(--soft);border-radius:14px;padding:8px 10px;font-size:13px}
.recm em{display:block;font-style:normal;color:var(--mute);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.03em}
.recm b{font-size:18px;font-family:Archivo,sans-serif}
.spark{display:flex;align-items:flex-end;gap:6px;height:40px;margin-top:12px}
.spark i{flex:1;border-radius:6px 6px 3px 3px}
/* social */""")
P.write_text(s)
print('ok')
