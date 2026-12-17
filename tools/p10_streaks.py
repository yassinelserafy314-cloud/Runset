import pathlib,sys
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html');s=p.read_text()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
# ---- CSS
rep(".vbtn{display:inline-flex",""".team{display:flex;align-items:center;gap:12px;padding:12px 0;border-top:1px solid rgba(20,22,16,.08)}.team:first-child{border-top:0;padding-top:2px}
.team .fl{font:800 30px/1 Archivo,system-ui,sans-serif;font-stretch:80%;min-width:62px;text-align:center}.team .fl small{display:block;font:600 11px/1.3 Inter,system-ui,sans-serif;color:#6b6f63}
.team .tm{flex:1;min-width:0}.team .tm b{display:block}.team .tm small{display:block;color:#6b6f63;font-size:12.5px;margin-top:2px}
.tst{display:inline-flex;gap:6px;margin-top:6px;flex-wrap:wrap}.tst span{font-size:12px;font-weight:600;padding:3px 8px;border-radius:999px;background:rgba(20,22,16,.06)}.tst span.ok{background:#c8ee27}
.vbtn{display:inline-flex""")
# ---- session streak: server history + live today
rep("function pushStats(force){","""/* ---------- session streak (all activities combined) ----------
   +1 for every session finished; a planned session missed on a past day resets to 0.
   Rest days, cancelled and moved sessions never break it; extra sessions count. Today can only add. */
const SS={rows:null,at:0};
async function loadDayStatus(force){const sb=sbx();if(!sb||!myId()||(!force&&Date.now()-SS.at<60000))return;SS.at=Date.now();
  try{const r=await sb.from('day_status').select('day,planned,done,extra').eq('user_id',myId()).order('day');if(!r.error){SS.rows=r.data||[];safeRender()}}catch(e){}}
function sessionStreak(){
  const td=today(),rows=(SS.rows||[]).filter(r=>r.day<td);let cur=0,best=0;
  rows.forEach(r=>{if(r.planned>r.done)cur=0;else cur+=r.done+r.extra;best=Math.max(best,cur)});
  const pl=main(plan(td)),l=L(td),dn=pl.filter(p=>isDone(l,p.k)).length;
  const ex=['gym','run',...Object.keys(l).filter(k=>!NONSP.includes(k))].filter(k=>(k==='gym'?l.gym&&l.gym.done:l[k]&&l[k].done)&&!pl.some(p=>p.k===k)).length;
  cur+=dn+ex;best=Math.max(best,cur);return{cur,best,ready:!!SS.rows}}
function pushStats(force){""")
rep("""${o.freezes?`<span class="chip">${o.freezes} streak freeze""","""${(()=>{const q=sessionStreak();return q.ready?`<span class="chip ${q.cur?'hot':''}">${q.cur?'🔥 '+q.cur+' session'+(q.cur===1?'':'s')+' in a row':'Session streak: finish your next one'}</span>`:''})()}${o.freezes?`<span class="chip">${o.freezes} streak freeze""")
rep("""<div><div class="num">${o.streak}</div><span>Week streak · best ${o.bestStreak}</span></div>""","""<div><div class="num">${o.streak}</div><span>Week streak · best ${o.bestStreak}</span></div><div><div class="num">${sessionStreak().cur}</div><span>Session streak · best ${sessionStreak().best}</span></div>""")
# refresh status after saves and on reopen
rep(".then(()=>{S.dirty[date]=false;setSave('Saved')}",".then(()=>{S.dirty[date]=false;setSave('Saved');clearTimeout(flush.ss);flush.ss=setTimeout(()=>{loadDayStatus(true);if(FR.teams)loadFriends(true)},2500)}")
rep("document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'){refreshRecentLogs();loadHealth(true)}});",
    "document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'){refreshRecentLogs();loadHealth(true);loadDayStatus(true)}});")
# ---- teams: load with friends
rep("      sb.rpc('chat_threads')]);","      sb.rpc('chat_threads'),\n      sb.rpc('my_teams')]);")
rep("    const [b,ri,ro,ch,inv,pr,ev,th]=r;","    const [b,ri,ro,ch,inv,pr,ev,th,tm]=r;FR.teams=tm.data||[];")
TEAMS=r"""function teamsHTML(){
  const T=FR.teams||[],inc=T.filter(t=>t.status==='pending'&&!t.invited_by_me),act=T.filter(t=>t.status==='active'),out=T.filter(t=>t.status==='pending'&&t.invited_by_me);
  let h='';
  if(inc.length)h+=`<div class="card"><h3>Team streak invites</h3>${inc.map(t=>`<div class="req"><div><b>🔥 ${esc(t.partner_name)}</b><small>wants a team streak. If either of you misses a planned session, it resets.</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn sm" data-fx="teamyes" data-id="${t.id}">Accept</button><button class="btn sm ghost" data-fx="teamno" data-id="${t.id}">No</button></div></div>`).join('')}</div>`;
  if(act.length||out.length){
    const st=(n,p,d)=>p?`<span class="${d>=p?'ok':''}">${esc(n)} ${d>=p?'✓':d+'/'+p}</span>`:`<span>${esc(n)} · rest</span>`;
    h+=`<div class="sec"><h2>Team streaks</h2><em>Both finish, or it resets</em></div><div class="card">${act.map(t=>`<div class="team"><div class="fl">${t.streak?'🔥'+t.streak:'0'}<small>${t.streak===1?'day':'days'}</small></div><div class="tm"><b>You + ${esc(t.partner_name)}</b><small>Best ${t.best} · ${t.today_ok?'today’s locked in':t.me_planned+t.partner_planned?'today in progress':'rest day for both'}</small><div class="tst">${st('You',t.me_planned,t.me_done)}${st(t.partner_name,t.partner_planned,t.partner_done)}</div></div><button class="lnk" style="font-size:12px" data-fx="teamend" data-id="${t.id}" data-n="${esc(t.partner_name)}">End</button></div>`).join('')}
      ${out.map(t=>`<div class="team"><div class="fl">⏳</div><div class="tm"><b>Waiting for ${esc(t.partner_name)}</b><small>Invite sent</small></div><button class="lnk" style="font-size:12px" data-fx="teamend" data-id="${t.id}" data-n="${esc(t.partner_name)}">Cancel</button></div>`).join('')}</div>`}
  return h}
function vFriends(){"""
rep("function vFriends(){",TEAMS)
rep("  // board\n","  h+=teamsHTML();\n  // board\n")
# friend row: team button
rep("""<button class="cheerbtn ${FR.sent[id+'nudge']?'on':''}" data-fx="nudge" data-id="${id}" aria-label="Nudge ${esc(r.name)}">👋</button>""",
    """<button class="cheerbtn ${FR.sent[id+'nudge']?'on':''}" data-fx="nudge" data-id="${id}" aria-label="Nudge ${esc(r.name)}">👋</button>${(FR.teams||[]).some(t=>t.partner===id)?'':`<button class="cheerbtn" data-fx="team" data-id="${id}" data-n="${esc(r.name)}" aria-label="Start a team streak with ${esc(r.name)}">🔥</button>`}""")
rep("""    if(a==='reload'){loadFriends(true);return}""","""    if(a==='reload'){loadFriends(true);return}
    if(a==='team'){if(!confirm('Start a team streak with '+(b.dataset.n||'this friend')+'? If either of you misses a planned session, it resets for both.'))return;const r=await sb.rpc('team_invite',{friend:id});if(r.error)throw r.error;toast('Team streak invite sent');loadFriends(true);return}
    if(a==='teamyes'||a==='teamno'){const r=await sb.rpc('team_respond',{t:id,accept:a==='teamyes'});if(r.error)throw r.error;toast(a==='teamyes'?'Team streak started 🔥':'Invite declined');loadFriends(true);return}
    if(a==='teamend'){if(!confirm('End your team streak with '+(b.dataset.n||'this friend')+'? This can’t be undone.'))return;const r=await sb.rpc('team_end',{t:id});if(r.error)throw r.error;toast('Team streak ended');loadFriends(true);return}""")
rep("💬 chat · 📋 ask for a workout","💬 chat · 📋 ask for a workout · 🔥 team streak")
p.write_text(s);print('ok')
