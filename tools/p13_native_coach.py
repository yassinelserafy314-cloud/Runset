# Built-in AI coach in the app: consent screen (names Anthropic, lists the data), Settings switch,
# "Ask your coach" chat, "Check my plan" button. Plus privacy policy section.
p='index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)

# ---------- CSS ----------
rep(".coachc .cd+.cd{",""".aish{text-align:left}.aish h2{margin:2px 0 6px}.aish ul{margin:8px 0 10px;padding-left:20px;font-size:14px}.aish li{margin:4px 0}.aish p{font-size:14px;margin:6px 0}.aish .row{display:flex;gap:10px;margin-top:14px}.aish .row .btn{flex:1}
.coachc .top{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}.coachc .top .btn{flex:1}
.msg.ai{background:linear-gradient(135deg,rgba(236,247,196,.95),rgba(255,255,255,.9))}.msg.ai p{white-space:pre-wrap}.msg.think p{color:#6d6e66;font-style:italic}
.coachc .cd+.cd{""")

# ---------- state, calls, consent ----------
rep("const CO={rows:null,at:0,note:null};","""const CO={rows:null,at:0,note:null,busy:false};
const AI={msgs:null,busy:false,loading:false};
const aiOn=()=>!!(S.set&&S.set.ai&&S.set.ai.on);
async function callCoach(body){const sb=sbx();if(!sb)throw new Error('Not connected');
  const r=await sb.functions.invoke('coach',{body});
  if(r.error){let m='Your coach couldn’t answer right now. Try again in a minute.';try{const j=await r.error.context.json();if(j&&j.error)m=j.error}catch(e){}throw new Error(m)}
  return r.data}
function aiSheet(){if(document.getElementById('aisheet'))return;
  document.body.insertAdjacentHTML('beforeend',`<div class="sheet" id="aisheet" role="dialog" aria-modal="true" aria-labelledby="aiT"><div class="sh aish">
  <h2 id="aiT">🐾 Turn on your AI coach?</h2>
  <p>Your coach reviews your training every evening, adjusts your plan when your recovery or sessions call for it, explains why, and learns from how its changes worked out. You can also chat with it.</p>
  <p><b>To do this, Runset sends this data to Anthropic</b>, the company that makes the Claude AI model, through Runset's own server:</p>
  <ul><li>Your training plan, and the workouts, sets, runs, sports, check-ins and habits you log</li>
  <li>Recovery, HRV, resting heart rate, sleep and strain from Whoop, and runs from Apple Health, if you connected them</li>
  <li>Your first name, your feedback on the coach's changes, and the messages you send the coach</li></ul>
  <p>It's used only to coach you. It isn't used for ads, and it isn't shared with anyone else. Your email and friends are never sent.</p>
  <p class="mute" style="font-size:13px">You can turn this off any time in Settings. Without it, Runset still adjusts lighter days from your recovery with simple rules. <a href="privacy/" target="_blank" rel="noopener">Privacy policy</a></p>
  <div class="row"><button class="btn ghost" data-ai="no">Not now</button><button class="btn acc" data-ai="yes">Allow AI coach</button></div></div></div>`);
  setTimeout(()=>{const b=document.querySelector('#aisheet [data-ai=yes]');b&&b.focus()},50)}
document.addEventListener('click',e=>{const b=e.target.closest('[data-ai]');if(!b)return;const v=b.dataset.ai;const sh=document.getElementById('aisheet');if(sh)sh.remove();
  if(v==='yes'){S.set={...S.set,ai:{on:true,at:new Date().toISOString(),v:1}};saveSet();toast('AI coach on. It checks your plan every evening');render()}});
function aiOff(){S.set={...S.set,ai:{...(S.set.ai||{}),on:false,off_at:new Date().toISOString()}};saveSet();toast('AI coach off');render()}
async function coachRun(){if(CO.busy)return;CO.busy=true;render();
  try{const r=await callCoach({action:'run'});toast(r.changed?'Your coach updated your plan':'Plan checked: '+(r.summary||'no changes needed').slice(0,80));if(r.changed){window.RS&&RS.refresh&&RS.refresh()}await loadCoach(true)}
  catch(e){toast(e.message)}CO.busy=false;render()}
/* ---------- coach chat ---------- */
async function loadAIChat(){const sb=sbx();if(!sb||!myId()||AI.loading)return;AI.loading=true;
  try{const r=await sb.from('coach_messages').select('id,role,content,created_at').eq('user_id',myId()).order('created_at',{ascending:false}).limit(60);if(!r.error)AI.msgs=(r.data||[]).reverse()}catch(e){}AI.loading=false;if(S.view==='coach')renderAIChat(true)}
function vCoach(){
  if(!aiOn()){app.innerHTML=`<div class="chat"><header class="chh"><a class="icon-btn" href="#today" aria-label="Back">‹</a><div><b>Your AI coach</b><small>Off</small></div></header><div class="card" style="margin-top:16px"><p>Turn on the AI coach to chat with it.</p><button class="btn acc full" data-fx="aion" style="margin-top:10px">Turn on AI coach</button></div></div>`;return}
  if(AI.msgs===null)loadAIChat();
  app.innerHTML=`<div class="chat"><header class="chh"><a class="icon-btn" href="#today" aria-label="Back">‹</a><span class="fav sm" aria-hidden="true">🐾</span><div><b>Your AI coach</b><small>Knows your plan, sessions and recovery</small></div></header>
  <div class="msgs" id="aimsgs"></div>
  <form class="chin" id="aif"><div class="quick">${['How did this week go?','I feel sore today','Make tomorrow easier','Why this plan?'].map(q=>`<button type="button" data-aq="${esc(q)}">${esc(q)}</button>`).join('')}</div>
  <div class="chrow"><textarea id="aitxt" rows="1" maxlength="1000" placeholder="Ask your coach" aria-label="Message your coach"></textarea><button class="btn" type="submit" aria-label="Send" ${AI.busy?'disabled':''}>Send</button></div></form></div>`;
  renderAIChat(true)}
function renderAIChat(scroll){const el=document.getElementById('aimsgs');if(!el)return;
  const list=AI.msgs||[];
  el.innerHTML=(AI.msgs===null?'<p class="mute">Loading…</p>':!list.length?'<p class="mute" style="text-align:center;margin-top:30px">Ask anything about your training: how you’re doing, why the plan looks the way it does, or to change something.</p>':'')+
    list.map(m=>`<div class="msg ${m.role==='user'?'me':'ai'}"><p>${esc(m.content)}</p></div>`).join('')+(AI.busy?'<div class="msg ai think" role="status"><p>Coach is looking at your data…</p></div>':'');
  if(scroll)window.scrollTo(0,document.body.scrollHeight)}
async function sendAI(t){t=t.trim();if(!t||AI.busy)return;AI.msgs=AI.msgs||[];AI.msgs.push({role:'user',content:t});AI.busy=true;renderAIChat(true);
  try{const r=await callCoach({action:'chat',message:t});AI.msgs.push({role:'assistant',content:r.reply});if(r.changed){window.RS&&RS.refresh&&RS.refresh();loadCoach(true)}}
  catch(e){AI.msgs.push({role:'assistant',content:'⚠️ '+e.message})}
  AI.busy=false;if(S.view==='coach')vCoach()}
document.addEventListener('submit',e=>{if(e.target.id!=='aif')return;e.preventDefault();const ta=document.getElementById('aitxt');const v=ta.value;ta.value='';sendAI(v)});
document.addEventListener('click',e=>{const b=e.target.closest('[data-aq]');if(b)sendAI(b.dataset.aq)});
document.addEventListener('keydown',e=>{if(e.target.id==='aitxt'&&e.key==='Enter'&&!e.shiftKey&&!/iPhone|iPad|Android/.test(navigator.userAgent)){e.preventDefault();document.getElementById('aif').requestSubmit()}});""")

# ---------- coach card: CTA when off, actions when on ----------
rep("""  if(!rows.length)return`<div class="card coachc"><h4>🐾 Your AI coach</h4><p class="mute" style="font-size:14px;margin:0">Every morning it reads your Whoop recovery, sleep and last sessions, adjusts your plan if needed, and tells you why here. It grades its own calls later, so it gets better at coaching you.</p></div>`;""",
"""  const acts=aiOn()?`<div class="top"><a class="btn ghost sm" href="#coach">💬 Ask your coach</a><button class="btn ghost sm" data-fx="crun" ${CO.busy?'disabled':''}>${CO.busy?'Checking…':'Check my plan'}</button></div>`:`<div class="top"><button class="btn acc sm" data-fx="aion">Turn on AI coach</button></div>`;
  if(!rows.length)return`<div class="card coachc"><h4>🐾 Your AI coach</h4><p class="mute" style="font-size:14px;margin:0">Every evening it reads your recovery, sleep and sessions, adjusts your plan if needed, and tells you why here. It grades its own calls later, so it gets better at coaching you.</p>${acts}</div>`;""")
rep("""<em>AI</em></div><div class="card coachc">${rows.map(""","""<em>AI</em></div><div class="card coachc">${rows.map(""")
rep("""<p class="when" style="margin-top:6px">Your note: ${esc(d.feedback_note)}</p>`:''}</div>`).join('')}</div>`}""",
"""<p class="when" style="margin-top:6px">Your note: ${esc(d.feedback_note)}</p>`:''}</div>`).join('')}${acts}</div>`}""")
# fx handlers (inside the app click listener, before data needs sb)
rep("    if(a==='cfb'){","""    if(a==='aion'){aiSheet();return}
    if(a==='aioff'){aiOff();return}
    if(a==='crun'){await coachRun();return}
    if(a==='cfb'){""")

# ---------- settings switch ----------
rep("  h+=`<div class=\"sec\"><h2>Connections</h2>","""  h+=`<div class="sec"><h2>AI coach</h2></div><div class="card"><div class="srow"><div><b>AI coach</b><small>${aiOn()?'On. Reviews your plan every evening; uses Anthropic’s Claude':'Off. Turn on to get an AI coach that adjusts your plan and explains why'}</small></div><button class="tog ${aiOn()?'on':''}" data-fx="${aiOn()?'aioff':'aion'}" role="switch" aria-checked="${aiOn()}" aria-label="AI coach"></button></div>${aiOn()?'<div class="srow"><div><b>Chat with your coach</b><small>Ask about your plan or ask for changes</small></div><a class="btn ghost sm" href="#coach">Open</a></div>':''}</div>`;
  h+=`<div class="sec"><h2>Connections</h2>""")

# ---------- routing ----------
rep("else if(S.view==='chat')vChat();else vToday();","else if(S.view==='chat')vChat();else if(S.view==='coach')vCoach();else vToday();")
rep("S.view=['week','progress','settings','pup','build','friends'].includes(v)?v:","S.view=['week','progress','settings','pup','build','friends','coach'].includes(v)?v:")
rep("const on=a.dataset.t===(S.view==='build'?'week':S.view==='chat'?'friends':S.view);","const on=a.dataset.t===(S.view==='build'?'week':S.view==='chat'?'friends':S.view==='coach'?'today':S.view);")
open(p,'w').write(s)

# ---------- privacy policy ----------
q='privacy/index.html';t=open(q).read()
def rp(a,b):
    global t
    assert t.count(a)==1,a[:60];t=t.replace(a,b)
rp("Last updated 14 December 2026","Last updated 18 December 2026")
rp("""<li>If you connect Runset to your own Claude,""","""<li><b>AI coach (only if you turn it on):</b> to coach you, Runset's server sends your training plan and logs (workouts, sets, runs, sports, check-ins, habits), your Whoop and Apple Health numbers (recovery, HRV, resting heart rate, sleep, strain, runs), your first name, your feedback on the coach's changes, and messages you send the coach to Anthropic, PBC, which provides the Claude AI model. Anthropic processes this only to produce the coach's replies and plan changes for you. Your email address and your friends are never sent. Coach chats, decisions and lessons are stored in Runset so the coach can learn what works for you.</li>
<li>If you connect Runset to your own Claude,""")
rp("<li>We don't give anyone else access to your Whoop data.</li>","<li>We don't give anyone else access to your Whoop or Apple Health data, except Anthropic for the AI coach if you turn it on.</li>")
rp("""<li><b>Revoke Claude access</b>""","""<li><b>Turn the AI coach off</b> any time in Settings → AI coach. Nothing more is sent after that.</li>
<li><b>Revoke Claude access</b>""")
open(q,'w').write(t)
print('ok')
