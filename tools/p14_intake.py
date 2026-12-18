import re
p='index.html'; s=open(p).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old)); s=s.replace(old,new)

# CSS (first style block ends at line 35 -> use the big one: add before the 2nd </style>)
i=s.index('</style>',s.index('</style>')+1)
css='''
.inq h2{font-size:22px;line-height:1.2;margin:6px 0 4px}.inq .hint{color:#7d7d76;font-size:14px;margin:0 0 14px}.inq .prog{font-size:13px;color:#7d7d76;margin:4px 0 12px}
.inq .opts{display:flex;flex-direction:column;gap:8px}.inq .opts.days{flex-direction:row;flex-wrap:wrap}.inq .opts.days .o{flex:1 1 30%;justify-content:center}
.inq .o{display:flex;align-items:center;justify-content:flex-start;text-align:left;width:100%;min-height:52px;border:1.5px solid transparent;border-radius:16px;padding:0 16px;background:var(--soft);color:var(--ink);font:inherit;font-weight:600;cursor:pointer}
.inq .o.on{background:rgba(200,238,39,.45);border-color:#b3dd10}
.inq textarea,.inq input[type=text]{width:100%;border:1px solid var(--gb);border-radius:14px;padding:12px;font:inherit;font-size:16px;background:rgba(255,255,255,.8);min-height:52px}
.inq .nav{display:flex;gap:8px;margin-top:18px}.inq .nav .btn{flex:1}
'''
s=s[:i]+css+s[i:]

# routes
rep("'friends','coach'].includes(v)","'friends','coach','intake'].includes(v)")
rep("else if(S.view==='coach')vCoach();else vToday();","else if(S.view==='coach')vCoach();else if(S.view==='intake')vIntake();else vToday();")
rep("document.getElementById('aisheet')||S.view==='chat'||S.view==='coach'||","document.getElementById('aisheet')||S.view==='chat'||S.view==='coach'||S.view==='intake'||")
rep("const busy=S.view==='coach'||AI.busy||","const busy=S.view==='coach'||S.view==='intake'||IN.busy||AI.busy||")
rep("'chat'?'friends':S.view==='coach'?'today':S.view)","'chat'?'friends':S.view==='coach'||S.view==='intake'?'today':S.view)")

# state + consent hook
rep("const AI={msgs:null,busy:false,loading:false};","const AI={msgs:null,busy:false,loading:false};\nconst IN={step:0,a:{},busy:false,after:false,loaded:false};")
rep("toast('AI coach on. It checks your plan every evening');render()}});","toast('AI coach on. It checks your plan every evening');render();if(IN.after){IN.after=false;setTimeout(inBuild,60)}}else IN.after=false});")

code=r'''
/* ---------- plan questions: the coach builds a first plan from short answers ---------- */
const INQ=[
 {id:'goal',q:'What’s your main goal?',t:'one',o:[['muscle','Build muscle'],['strength','Get stronger'],['fat','Lose fat'],['run','Run better'],['general','Stay fit and consistent']]},
 {id:'exp',q:'How much have you trained before?',t:'one',o:[['new','New to it'],['some','Some experience'],['pro','Experienced']]},
 {id:'days',q:'Which days can you train?',h:'Pick every day that could work. Your coach chooses from them.',t:'days'},
 {id:'mins',q:'How long can a session be?',t:'one',o:[['30','About 30 minutes'],['45','About 45 minutes'],['60','About an hour'],['90','90 minutes or more']]},
 {id:'equip',q:'Where will you train?',t:'one',o:[['gym','Full gym'],['home','Home: dumbbells and a bench'],['none','Little or no equipment']]},
 {id:'run',q:'Do you run?',t:'one',o:[['no','No, and I don’t want to'],['start','I want to start running'],['some','I run now and then'],['reg','I run regularly']]},
 {id:'sports',q:'Any sports or classes on fixed days?',h:'For example: tennis Mon and Wed 7am. Your coach won’t move them.',t:'text',max:200},
 {id:'limits',q:'Anything to protect or avoid?',h:'Pick any that apply. This stays private and is only used for your plan.',t:'many',o:[['knees','Knees'],['back','Lower back'],['shoulders','Shoulders'],['wrists','Wrists']],note:true},
 {id:'style',q:'How should your coach treat you?',t:'one',o:[['gentle','Gentle: ease me in'],['balanced','Balanced'],['firm','Firm: push me']]},
 {id:'more',q:'Anything else your coach should know?',h:'Optional.',t:'text',max:300}
];
const INDAYS=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
function inHas(q){const v=IN.a[q.id];return q.t==='days'||q.t==='many'?(v&&v.length):q.t==='text'?true:!!v}
function vIntake(){
  if(!IN.loaded){IN.loaded=true;const p=S.set&&S.set.profile;if(p){IN.a={...p};delete IN.a.at;delete IN.a.v}}
  const n=INQ.length,q=INQ[Math.min(IN.step,n-1)],last=IN.step>=n-1,v=IN.a[q.id];
  if(IN.busy){app.innerHTML=`<div class="inq"><div class="card" style="margin-top:16px;text-align:center"><h2>🐾 Building your plan…</h2><p class="hint">Your coach is turning your answers into sessions, days and runs. This can take up to a minute.</p></div></div>`;return}
  let body='';
  if(q.t==='one')body=`<div class="opts">${q.o.map(o=>`<button class="o ${v===o[0]?'on':''}" data-in="pick" data-v="${o[0]}" aria-pressed="${v===o[0]}">${esc(o[1])}</button>`).join('')}</div>`;
  else if(q.t==='many')body=`<div class="opts">${q.o.map(o=>`<button class="o ${(v||[]).includes(o[0])?'on':''}" data-in="tog" data-v="${o[0]}" aria-pressed="${(v||[]).includes(o[0])}">${esc(o[1])}</button>`).join('')}</div>${q.note?`<textarea id="inT" data-k="limitsNote" rows="2" maxlength="200" placeholder="Anything specific? (optional)" style="margin-top:10px" aria-label="Details">${esc(IN.a.limitsNote||'')}</textarea>`:''}`;
  else if(q.t==='days')body=`<div class="opts days">${INDAYS.map((d,i)=>`<button class="o ${(v||[]).includes(i)?'on':''}" data-in="day" data-v="${i}" aria-pressed="${(v||[]).includes(i)}">${d}</button>`).join('')}</div>`;
  else body=`<textarea id="inT" data-k="${q.id}" rows="3" maxlength="${q.max}" placeholder="Type here" aria-label="${esc(q.q)}">${esc(v||'')}</textarea>`;
  app.innerHTML=`<div class="inq"><header class="chh"><a class="icon-btn" href="#today" aria-label="Close">‹</a><div><b>Plan questions</b><small>${S.set&&S.set.profile?'Update your answers':'Takes about 2 minutes'}</small></div></header>
  <div class="card" style="margin-top:12px"><div class="prog">Question ${IN.step+1} of ${n}</div><h2>${esc(q.q)}</h2>${q.h?`<p class="hint">${esc(q.h)}</p>`:'<div style="height:10px"></div>'}${body}
  <div class="nav">${IN.step?'<button class="btn ghost" data-in="back">Back</button>':''}${last?`<button class="btn acc" data-in="build">Build my plan</button>`:`<button class="btn acc" data-in="next" ${inHas(q)?'':'disabled'}>Next</button>`}</div>
  ${last?'<p class="hint" style="margin:12px 0 0;font-size:12px">Your answers are sent to Anthropic’s Claude to build your plan, only if you allow the AI coach.</p>':''}</div></div>`}
document.addEventListener('click',e=>{const b=e.target.closest('[data-in]');if(!b||S.view!=='intake')return;const a=b.dataset.in,q=INQ[IN.step],v=b.dataset.v;
  if(a==='pick'){IN.a[q.id]=v;if(IN.step<INQ.length-1)IN.step++}
  else if(a==='tog'){const l=new Set(IN.a[q.id]||[]);l.has(v)?l.delete(v):l.add(v);IN.a[q.id]=[...l]}
  else if(a==='day'){const l=new Set(IN.a[q.id]||[]);l.has(+v)?l.delete(+v):l.add(+v);IN.a[q.id]=[...l].sort()}
  else if(a==='next'){if(IN.step<INQ.length-1)IN.step++}
  else if(a==='back'){if(IN.step)IN.step--}
  else if(a==='build'){inBuild();return}
  render();window.scrollTo(0,0)});
document.addEventListener('input',e=>{const t=e.target;if(t.id==='inT'&&S.view==='intake'){IN.a[t.dataset.k]=t.value}});
async function inBuild(){
  if(IN.busy)return;
  if(Object.keys((S.cfg&&S.cfg.sessions)||{}).length&&!confirm('This replaces your current gym sessions and weekly pattern with a new plan. Your sports, habits and history stay. Continue?'))return;
  if(!aiOn()){IN.after=true;aiSheet();return}
  IN.busy=true;render();
  const prof={...IN.a};S.set={...S.set,profile:{...prof,at:new Date().toISOString(),v:1}};saveSet();
  try{await callCoach({action:'build',profile:prof});toast('Your plan is ready');window.RS&&RS.refresh&&RS.refresh();loadCoach(true);IN.busy=false;IN.step=0;location.hash='#today'}
  catch(e){IN.busy=false;toast(e.message);if(S.view==='intake')render()}}
const noPlan=()=>!Object.keys((S.cfg&&S.cfg.sessions)||{}).length;
'''
rep("function aiOff(){",code+"\nfunction aiOff(){")

# CTA on Today
rep("function coachHTML(){\n  if(CO.rows===null)","function coachHTML(){return(noPlan()?`<div class=\"card coachc\"><h4>🐾 Let your coach build your plan</h4><p class=\"mute\" style=\"font-size:14px;margin:0\">Answer a few quick questions and your coach sets up your sessions, runs and weekly schedule.</p><div class=\"top\"><a class=\"btn acc sm\" href=\"#intake\">Start, about 2 minutes</a></div></div>`:'')+coachHTML0()}\nfunction coachHTML0(){\n  if(CO.rows===null)")
# Settings row
rep("${aiOn()?'<div class=\"srow\"><div><b>Chat with your coach</b>","<div class=\"srow\"><div><b>Plan questions</b><small>Your goals, days and equipment. Your coach can build a new plan from them</small></div><a class=\"btn ghost sm\" href=\"#intake\">${S.set&&S.set.profile?'Update':'Start'}</a></div>${aiOn()?'<div class=\"srow\"><div><b>Chat with your coach</b>")
open(p,'w').write(s)
print('ok')
