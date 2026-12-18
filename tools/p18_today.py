import re
p='index.html'; s=open(p).read()
def rep(o,n,cnt=1):
    global s
    assert s.count(o)==cnt,(s.count(o),o[:80]); s=s.replace(o,n)

# --- 1. vToday: new order ---
a=s.index("  let h=header(title,sub,true);\n  h+=`<a class=\"card hero\"")
b=s.index("  app.innerHTML=h;\n}\n",a)
new=r'''  let h=header(title,sub,true);
  h+=streakLine(o,W,w);
  const weekNote=!before&&weekCfg(w).note;
  const items=plan(date),l=L(date),mi=main(items),dn=mi.filter(p=>isDone(l,p.k)).length;
  const nextP=isToday?items.find(p=>!isDoneP(l,p)&&p.k!=='task'):null;S.nextK=nextP?nextP.k:null;
  h+=`<div class="sec"><h2>${isToday?'Today’s plan':'Plan'}</h2>${mi.length?`<em>${dn} of ${mi.length} done</em>`:''}</div>`;
  if(weekNote)h+=`<p class="wknote"><b>Week ${w+1} of ${c.weeks.length}</b> · ${esc(weekNote)}</p>`;
  if(!items.length)h+=`<div class="card item"><h3>${before?'Block 1 starts soon':'Rest day'}</h3><p class="mute" style="margin-top:6px">${before?'Your first session is on '+DOW[pd(c.start).getDay()]+'. Get a good night’s sleep.':'Recovery is part of the plan. A walk is a nice extra.'}</p></div>`;
  items.forEach(p=>{h+=p.k==='gym'?cGym(date,p.s,w):p.k==='run'?cRun(date):p.k==='task'?cTask(date,p.t):cSport(date,p.k)});
  const uo=dayOv(date);if(!before)sports().forEach(x=>{if(uo[x.id]!==false)return;const mv=mvOf(uo,x.id);
    h+=`<div class="card item off">${kr(x.id,'<span class="time">'+(mv?'Moved to '+esc(shortDay(mv)):'Cancelled')+'</span>')}<div class="head"><div><h3>No ${esc(x.name.toLowerCase())} today</h3><div class="mute">${mv?'Your session is on '+esc(shortDay(mv))+' instead.':'Doesn’t count against your week or streak.'}</div></div><button class="btn ghost sm" data-a="sundo" data-s="${esc(x.id)}" data-d="${date}">Undo</button></div></div>`});
  if(isToday){h+=coachLine();loadHealth(false);const hc=recoveryHTML(date,items);if(hc)h+=hc;
    loadFriends(false);const uc=FR.cheers.filter(x=>!x.seen),nd=uc.filter(x=>x.kind==='nudge'),cc=uc.filter(x=>x.kind!=='nudge'),um=unreadCount(),t=um&&FR.threads.find(x=>x.unread);
    const so=[nd.length&&`👋 <b>${esc(nameOf(nd[0].from_user))}</b>${nd.length>1?' +'+(nd.length-1):''} nudged you`,cc.length&&`👏 <b>${esc(nameOf(cc[0].from_user))}</b>${cc.length>1?' +'+(cc.length-1):''} cheered you on`,um&&`💬 ${um} new message${um>1?'s':''}${t?' from <b>'+esc(nameOf(t.friend))+'</b>':''}`].filter(Boolean);
    if(so.length)h+=`<a class="soline" href="${um&&!nd.length&&!cc.length&&t?'#chat-'+t.friend:'#friends'}">${so.join('<span class="dot">·</span>')}<i aria-hidden="true">›</i></a>`}
  const dl=[ST('showCheck',true)&&cCheck(date),ST('showWater',true)&&cWater(date),ST('showHabits',true)&&cHabits(date),ST('showDesk',true)&&cDesk(date)].filter(Boolean);
  if(dl.length)h+=`<div class="sec"><h2>Daily</h2><em>Bonus XP</em></div><div class="card daily">${dl.join('')}</div>`;
'''
s=s[:a]+new+s[b:]

# --- 2. helpers: streak line + coach line ---
anchor="function coachHTML(){"
helpers=r'''function streakLine(o,W,w){
  const st=o.streak?`🔥 <b>${o.streak}-week streak</b>`:'<b>Streak starts this week</b>';
  const wk=W&&W.planned?`${W.done} of ${W.planned} this week${W.hit?' · streak safe ✓':W.need>W.done?' · '+(W.need-W.done)+' more keeps it':''}`:'';
  const fz=SS.bank&&SS.bank.available?`<span class="fz" title="A missed day uses one automatically">🧊${SS.bank.available}</span>`:'';
  return`<a class="sline" href="#progress" aria-label="Your streak and progress"><span>${st}${wk?'<span class="dot">·</span>'+wk:''}</span>${fz}<i aria-hidden="true">›</i></a>`}
function coachLine(){
  if(noPlan())return coachHTML();
  if(!aiOn())return`<div class="cline off"><span class="ci" aria-hidden="true">${COACH_ICON}</span><div><small>AI coach</small><b>Off</b><span>Adjusts your plan from your recovery and sessions.</span></div><button class="btn acc sm" data-fx="aion">Turn on</button></div>`;
  if(CO.rows===null)loadCoach(false);
  const d=(CO.rows||[]).find(x=>!x.undone_at&&Date.now()-new Date(x.created_at)<7*864e5),nw=(CO.rows||[]).filter(x=>!x.seen_at&&!x.undone_at).length;
  const c=S.cfg||{};
  const [lab,ttl,sub]=d?['Your coach · '+agoTxt(d.created_at)+(d.changed?' · plan changed':''),d.title,d.summary||'']
    :c.coach?['Your coach · this block','Note for this block',c.coach]:['Your coach','Ask me anything','About your plan, a sore muscle, or a busy day.'];
  return`<a class="cline" href="#coach"><span class="ci" aria-hidden="true">${COACH_ICON}</span><div><small>${esc(lab)}</small><b>${esc(ttl)}</b>${sub?`<span>${esc(sub)}</span>`:''}</div>${nw?`<em class="nw">${nw} new</em>`:''}<i aria-hidden="true">›</i></a>`}
'''
rep(anchor,helpers+anchor)

# coach icon constant (same as bubble)
m=re.search(r'<span class="in" aria-hidden="true">(<svg viewBox="0 0 24 24">.*?</svg>)',s)
s=s.replace("const coachRows=rows=>","const COACH_ICON='"+m.group(1)+"';\nconst coachRows=rows=>",1)

# --- 3. coach screen: block note + check-my-plan live there now ---
rep("const feed=aiOn()&&feedRows.length?`<details class=\"feed\" ${newN?'open':''}><summary>From your coach${newN?`<span class=\"nw\">${newN} new</span>`:''}</summary><div class=\"card coachc\">${coachRows(feedRows)}</div></details>`:'';",
"const cn=S.cfg&&S.cfg.coach,ck=`<div class=\"top\"><button class=\"btn ghost sm\" data-fx=\"crun\" ${CO.busy?'disabled':''}>${CO.busy?'Checking…':'Check my plan now'}</button></div>`;\n  const feed=aiOn()&&(feedRows.length||cn)?`<details class=\"feed\" ${newN?'open':''}><summary>From your coach${newN?`<span class=\"nw\">${newN} new</span>`:''}</summary><div class=\"card coachc\">${coachRows(feedRows)}${cn?`<div class=\"cd\"><h4>Note for this block</h4><p style=\"margin-top:6px\">${esc(cn)}</p></div>`:''}${ck}</div></details>`:'';")

# --- 4. no bubble preview on Today (the coach line is already there) ---
rep("if(d&&FAB.preview)FAB.preview(d.title,n-1)","if(d&&FAB.preview&&S.view!=='today')FAB.preview(d.title,n-1)")

# --- 5. check-in collapses to one line once done ---
rep("  return`<div class=\"card\"><div class=\"dhead\"><h3>Morning check-in<small>${done?'Thanks, that helps me adjust your training.':'10 seconds. Helps me adjust your training.'}</small></h3></div>\n  ${sleepRow}\n  ${seg('energy','Energy',[1,2,3,4,5])}${seg('sore','Soreness',[1,2,3,4,5])}${seg('shoulder','Shoulder',[0,1,2,3,4,5])}\n  <p class=\"mute\" style=\"font-size:13px\">Energy 5 = great. Soreness and shoulder pain: 0–1 = none, 5 = a lot.</p></div>`;",
r'''  const body=`${sleepRow}${seg('energy','Energy',[1,2,3,4,5])}${seg('sore','Soreness',[1,2,3,4,5])}${seg('shoulder','Shoulder',[0,1,2,3,4,5])}<p class="mute" style="font-size:13px">Energy 5 = great. Soreness and shoulder pain: 0–1 = none, 5 = a lot.</p>`;
  const sl=ws?(+ws.sleep_hours).toFixed(1):c.sleep;
  if(done)return`<details class="card chk"><summary><div class="dhead"><h3>Checked in ✓<small>${[sl!=null&&sl!==''?sl+' h sleep':'',c.energy!=null?'energy '+c.energy:'',c.sore!=null?'soreness '+c.sore:'',c.shoulder!=null?'shoulder '+c.shoulder:''].filter(Boolean).join(' · ')}</small></h3><span class="lnk">Edit</span></div></summary>${body}</details>`;
  return`<div class="card"><div class="dhead"><h3>Morning check-in<small>10 seconds. Helps me adjust your training.</small></h3></div>${body}</div>`;''')

# --- 6. CSS ---
css=r'''
.sline{display:flex;align-items:center;gap:8px;margin:10px 0 0;padding:10px 14px;border-radius:16px;background:rgba(255,255,255,.55);border:1px solid var(--gb);font-size:14px;color:var(--ink);text-decoration:none}
.sline>span:first-child{flex:1;min-width:0}.sline .fz{font-size:13px;font-weight:600}.sline>i,.cline>i,.soline>i{font-style:normal;color:var(--mute);font-size:20px;line-height:1}
.dot{margin:0 6px;color:var(--mute)}
.wknote{margin:-2px 2px 4px;font-size:14px;color:var(--mute)}.wknote b{color:var(--ink);font-weight:600}
.cline{display:flex;align-items:center;gap:12px;margin:12px 0;padding:14px 16px;border-radius:22px;background:linear-gradient(135deg,rgba(214,255,90,.35),rgba(255,255,255,.6));border:1px solid var(--gb);box-shadow:var(--sh);color:var(--ink);text-decoration:none}
.cline .ci{flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:#d6ff5a}.cline .ci svg{width:22px;height:22px;fill:#16180c}
.cline>div{flex:1;min-width:0}.cline small{display:block;font-size:12px;color:var(--mute)}.cline b{display:block;font-size:16px;margin-top:1px}
.cline span:not(.ci){display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:13.5px;color:var(--mute);margin-top:2px}
.cline .nw{font-style:normal;font-size:12px;font-weight:700;background:#ff5a1f;color:#fff;border-radius:999px;padding:3px 8px;white-space:nowrap}
.cline.off{background:rgba(255,255,255,.55)}.cline.off .ci{background:rgba(17,17,17,.06)}
.soline{display:flex;align-items:center;gap:6px;margin:10px 0;padding:10px 14px;border-radius:16px;background:rgba(255,255,255,.45);border:1px solid var(--gb);font-size:14px;color:var(--ink);text-decoration:none}
.soline{flex-wrap:wrap}.soline>i{margin-left:auto}
.card.daily{padding:4px 18px}
.card.daily>.card{background:none;-webkit-backdrop-filter:none;backdrop-filter:none;border:0;box-shadow:none;border-radius:0;margin:0;padding:16px 0;border-top:1px solid var(--line)}
.card.daily>.card:first-child{border-top:0}
.card.daily .wc .num{font-size:30px}
details.chk>summary{list-style:none;cursor:pointer}details.chk>summary::-webkit-details-marker{display:none}
details.chk .lnk{font-size:14px;font-weight:600;color:var(--mute)}details.chk[open] .lnk{visibility:hidden}
details.chk[open]>summary{margin-bottom:8px}
'''
i=s.index('</style>'); s=s[:i]+css+s[i:]
open(p,'w').write(s); print('ok')
