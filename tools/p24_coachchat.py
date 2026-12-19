p='index.html';s=open(p).read()
def rep(o,n,cnt=1):
    global s
    assert s.count(o)==cnt,(s.count(o),o[:90]); s=s.replace(o,n)
# vCoach: no separate feed box; plan check becomes a quick chip
rep("  const feedRows=(CO.rows||[]).slice(0,3),newN=feedRows.filter(x=>x._new).length;\n","")
a=s.index("  const cn=S.cfg&&S.cfg.coach,ck=`<div class=\"top\">");b=s.index("\n",s.index("  const feed=aiOn()",a))+1;s=s[:a]+s[b:]
rep("  if(AI.msgs===null)loadAIChat();\n  app.innerHTML=","  if(AI.msgs===null)loadAIChat();\n  const keep=document.getElementById('aimsgs')?window.scrollY:null;\n  app.innerHTML=")
rep("  ${feed}<div class=\"msgs\" id=\"aimsgs\"></div>","  <div class=\"msgs\" id=\"aimsgs\"></div>")
rep("<form class=\"chin\" id=\"aif\"><div class=\"quick\">${['How did this week go?'","<form class=\"chin\" id=\"aif\"><div class=\"quick\"><button type=\"button\" data-fx=\"crun\" ${CO.busy?'disabled':''}>${CO.busy?'Checking your plan…':'Check my plan now'}</button>${['How did this week go?'")
rep("  renderAIChat(true)}\nfunction renderAIChat(scroll){","  renderAIChat(keep==null);if(keep!=null)window.scrollTo(0,keep)}\nfunction renderAIChat(scroll){")
# timeline: chat messages + coach messages (decisions) + block note, in time order
rep("""  const list=AI.msgs||[];
  el.innerHTML=(AI.msgs===null?'<p class="mute">Loading…</p>':!list.length?'<p class="mute" style="text-align:center;margin-top:30px">Ask anything about your training: how you’re doing, why the plan looks the way it does, or to change something.</p>':'')+
    list.map(m=>`<div class="msg ${m.role==='user'?'me':'ai'}"><p>${esc(m.content)}</p></div>`).join('')+""",
"""  const list=AI.msgs||[],now=Date.now(),ts=x=>x?new Date(x).getTime():now;
  const items=[...list.map((m,i)=>({t:ts(m.created_at),i,h:`<div class="msg ${m.role==='user'?'me':'ai'}"><p>${esc(m.content)}</p></div>`})),
    ...(CO.rows||[]).map((d,i)=>({t:ts(d.created_at),i:-1-i,h:coachMsg(d)}))];
  const cn=S.cfg&&S.cfg.coach;if(cn&&S.cfg.start)items.push({t:new Date(S.cfg.start+'T06:00:00').getTime(),i:-999,h:`<div class="msg ai cmsg"><div class="ctag">Note for this block</div><p>${esc(cn)}</p></div>`});
  items.sort((a,b)=>a.t-b.t||a.i-b.i);
  let lastDay='';const dayLab=t=>{const d=ds(new Date(t));return d===today()?'Today':d===addD(today(),-1)?'Yesterday':shortDay(d)};
  el.innerHTML=(AI.msgs===null?'<p class="mute">Loading…</p>':!items.length?'<p class="mute" style="text-align:center;margin-top:30px">Ask anything about your training: how you’re doing, why the plan looks the way it does, or to change something.</p>':'')+
    items.map(x=>{const dl=dayLab(x.t),sep=dl!==lastDay?`<div class="dsep"><span>${esc(dl)}</span></div>`:'';lastDay=dl;return sep+x.h}).join('')+""")
# coach message bubble (was a card in the box)
rep("function coachHTML0(){",r'''const coachMsg=d=>`<div class="msg ai cmsg${d._new?' fresh':''}"><div class="ctag">${d.changed?(d.undone_at?'Plan change · undone':'Changed your plan'):'Recommendation'} · ${new Date(d.created_at).toLocaleTimeString([], {hour:'numeric',minute:'2-digit'})}${d._new?' <i>New</i>':''}</div>
  <p class="ct">${esc(d.title)}</p>${d.summary?`<p>${esc(d.summary)}</p>`:''}
  ${d.reasoning?`<details><summary>Why</summary><p style="font-size:13px;margin:6px 0">${esc(d.reasoning)}</p>${d.expected?`<p style="font-size:13px;margin:0"><b>Expecting:</b> ${esc(d.expected)}</p>`:''}${d.outcome?`<p style="font-size:13px;margin:6px 0 0"><b>Result:</b> ${esc(d.outcome)}</p>`:''}</details>`:''}
  <div class="acts"><button class="btn ghost sm ${d.feedback==='up'?'on':''}" data-fx="cfb" data-id="${d.id}" data-v="up" aria-pressed="${d.feedback==='up'}" aria-label="Good call">👍</button><button class="btn ghost sm ${d.feedback==='down'?'on':''}" data-fx="cfb" data-id="${d.id}" data-v="down" aria-pressed="${d.feedback==='down'}" aria-label="Bad call">👎</button>${d.changed&&!d.undone_at?`<button class="btn ghost sm" data-fx="cundo" data-id="${d.id}">Undo</button>`:''}</div>
  ${CO.note===d.id?`<div class="cnote"><input id="cnote" maxlength="300" placeholder="What should the coach do differently? (optional)" value="${esc(d.feedback_note||'')}" aria-label="Note for your coach"><button class="btn sm" data-fx="cnote" data-id="${d.id}">Send</button></div>`:d.feedback_note?`<p class="when" style="margin-top:6px">Your note: ${esc(d.feedback_note)}</p>`:''}</div>`;
function coachHTML0(){''')
css='''.msg.cmsg{max-width:88%}.msg .ctag{font-size:12px;font-weight:600;color:#5a7000;margin-bottom:4px}.msg .ctag i{font-style:normal;background:#ff5a1f;color:#fff;border-radius:999px;padding:1px 7px;margin-left:4px}
.msg .ct{font-weight:700;margin-bottom:4px!important}.msg.cmsg p+p{margin-top:4px}
.msg.cmsg details{margin-top:6px}.msg.cmsg details>summary{font-size:13px;font-weight:600;color:var(--mute);min-height:32px}
.msg.cmsg .acts{display:flex;gap:6px;margin-top:8px}.msg.cmsg .acts .btn{min-height:36px;padding:0 12px}
.msg.cmsg.fresh{box-shadow:0 0 0 2px rgba(200,238,39,.9)}
.dsep{align-self:center;margin:10px 0 4px;font-size:12px;color:var(--mute);font-weight:600}
'''
i=s.index('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
