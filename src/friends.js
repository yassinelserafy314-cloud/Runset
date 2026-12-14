/* ---------- friends: board, feed, reactions, nudges, chat ---------- */
const FR={board:null,reqIn:[],reqOut:[],cheers:[],invite:null,share:null,loading:false,err:null,at:0,sent:{},feed:[],reacts:{},threads:[],tab:'feed'};
const CH={with:null,msgs:[],loading:false,chan:null};
const REACTS=['👏','🔥','💪','😂','🐶'];
const sbx=()=>window.RS&&RS.sb;
const myId=()=>window.RS&&RS.uid&&RS.uid();
function friendPet(p,lv){p=p||{};const breed=BREEDS[p.breed]?p.breed:'golden';return{name:p.name||'Pup',breed,coat:coatOf(breed,p.coat).key,equip:p.equip||{neck:'collar'},stage:stageOf(lv||1)}}
const unreadCount=()=>FR.threads.reduce((a,t)=>a+(t.unread||0),0);
const nameOf=id=>{if(id===myId())return'You';const r=(FR.board||[]).find(x=>x.user_id===id);return r?(r.name||'A friend'):'A friend'};
const rowOf=id=>(FR.board||[]).find(x=>x.user_id===id);
function ago2(t){const m=Math.round((Date.now()-new Date(t))/6e4);return m<1?'just now':m<60?m+'m ago':m<1440?Math.round(m/60)+'h ago':Math.round(m/1440)+'d ago'}

async function loadFriends(force){
  const sb=sbx();if(!sb||FR.loading)return;if(!force&&Date.now()-FR.at<20000&&FR.board)return;
  FR.loading=true;FR.err=null;
  try{
    const me=myId();
    const r=await Promise.all([
      sb.rpc('friend_board'),
      sb.from('workout_requests').select('*').eq('to_user',me).eq('status','pending').order('created_at'),
      sb.from('workout_requests').select('*').eq('from_user',me).in('status',['pending','accepted','declined']).order('created_at',{ascending:false}).limit(20),
      sb.from('cheers').select('*').or(`to_user.eq.${me},from_user.eq.${me}`).gte('day',addD(today(),-6)).order('created_at',{ascending:false}),
      sb.from('invites').select('code').eq('owner',me).order('created_at').limit(1),
      sb.from('profiles').select('share').eq('id',me).maybeSingle(),
      sb.from('events').select('*').gte('day',addD(today(),-13)).order('created_at',{ascending:false}).limit(40),
      sb.rpc('chat_threads')]);
    const e=r.find(x=>x.error);if(e)throw e.error;
    const [b,ri,ro,ch,inv,pr,ev,th]=r;
    FR.board=b.data||[];FR.reqIn=ri.data||[];FR.reqOut=ro.data||[];
    FR.cheers=(ch.data||[]).filter(c=>c.to_user===me);
    FR.sent={};(ch.data||[]).filter(c=>c.from_user===me&&c.day===today()).forEach(c=>{FR.sent[c.to_user+(c.kind||'cheer')]=1});
    FR.share=(pr.data&&pr.data.share)||{prs:false,details:false};
    FR.invite=inv.data&&inv.data[0]?inv.data[0].code:null;
    FR.feed=ev.data||[];FR.threads=th.data||[];
    FR.reacts={};
    if(FR.feed.length){const rr=await sb.from('reactions').select('*').in('event_id',FR.feed.map(x=>x.id));(rr.data||[]).forEach(x=>{(FR.reacts[x.event_id]=FR.reacts[x.event_id]||[]).push(x)})}
    FR.at=Date.now();
  }catch(x){FR.err='Couldn’t load friends. Check your connection.'}
  FR.loading=false;if(['friends','today','chat'].includes(S.view))safeRender();
}
function inviteURL(){return FR.invite?location.origin+location.pathname.replace(/index\.html$/,'')+'start/?invite='+FR.invite:''}

function feedHTML(){
  if(!FR.feed.length)return`<div class="card"><p class="mute">Nothing yet. Finished sessions from you and your friends show up here.</p></div>`;
  return`<div class="card"><ul class="feed">${FR.feed.map(ev=>{const rs=FR.reacts[ev.id]||[],mine=rs.find(x=>x.user_id===myId()),r=rowOf(ev.user_id);
    const counts={};rs.forEach(x=>{counts[x.emoji]=(counts[x.emoji]||0)+1});
    return`<li><span class="fav sm">${pupSVG(friendPet(r&&r.pet,r&&r.level),{mini:true,still:true})}</span><div class="fm"><p><b>${esc(nameOf(ev.user_id))}</b> ${esc(ev.text)}</p><small>${ago2(ev.created_at)}${rs.length?' · '+Object.entries(counts).map(([k,n])=>k+(n>1?' '+n:'')).join('  '):''}</small>
      <div class="rx">${REACTS.map(em=>`<button class="${mine&&mine.emoji===em?'on':''}" data-fx="react" data-id="${ev.id}" data-e="${em}" aria-label="React ${em}">${em}</button>`).join('')}</div></div></li>`}).join('')}</ul></div>`}

function chatsHTML(){
  const fr=(FR.board||[]).filter(r=>!r.is_me);
  if(!fr.length)return`<div class="card"><p class="mute">Add a friend to start chatting.</p></div>`;
  const list=fr.map(r=>({r,t:FR.threads.find(t=>t.friend===r.user_id)})).sort((a,b)=>(b.t?+new Date(b.t.last_at):0)-(a.t?+new Date(a.t.last_at):0));
  return`<div class="card"><ul class="threads">${list.map(({r,t})=>`<li><a href="#chat-${r.user_id}"><span class="fav sm">${pupSVG(friendPet(r.pet,r.level),{mini:true,still:true})}</span><div class="fm"><b>${esc(r.name||'Friend')}</b><small>${t?(t.last_from_me?'You: ':'')+esc(t.last_body.slice(0,60)):'Say hi 👋'}</small></div>${t?`<span class="tm">${ago2(t.last_at).replace(' ago','')}</span>`:''}${t&&t.unread?`<span class="ub">${t.unread}</span>`:''}</a></li>`).join('')}</ul></div>`}

function vFriends(){
  loadFriends(false);
  let h=topbar()+`<div class="ttl"><div class="tr"><h1>Friends</h1></div><p>Train together: cheer, nudge, chat and compare.</p></div><div class="save" id="save"></div>`;
  if(FR.err)h+=`<div class="banner">${esc(FR.err)} <button class="lnk" data-fx="reload">Try again</button></div>`;
  if(!FR.board){app.innerHTML=h+'<p class="mute">Loading…</p>';return}
  const unseen=FR.cheers.filter(c=>!c.seen);
  if(unseen.length)h+=`<div class="card"><h3>For you</h3>${unseen.map(c=>`<div class="req"><div><b>${c.kind==='nudge'?'👋':esc(c.emoji)} ${esc(nameOf(c.from_user))}</b><small>${c.kind==='nudge'?'nudged you: time to train?':'cheered you on'} · ${c.day===today()?'today':shortDay(c.day)}</small></div>${c.kind==='nudge'?`<a class="btn ghost sm" href="#chat-${c.from_user}">Reply</a>`:''}</div>`).join('')}<button class="btn ghost sm full" style="margin-top:8px" data-fx="seen">Got it</button></div>`;
  if(FR.reqIn.length)h+=`<div class="sec"><h2>Workout requests</h2></div><div class="card">${FR.reqIn.map(r=>`<div class="req"><div><b>${esc(nameOf(r.from_user))}</b><small>wants a copy of ${esc(r.session_name)}</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn sm" data-fx="share" data-id="${r.id}">Share</button><button class="btn ghost sm" data-fx="decline" data-id="${r.id}">No</button></div></div>`).join('')}</div>`;
  const acc=FR.reqOut.filter(r=>r.status==='accepted');
  if(acc.length)h+=`<div class="sec"><h2>Shared with you</h2></div><div class="card">${acc.map(r=>`<div class="req"><div><b>${esc(r.session_name)}</b><small>from ${esc(nameOf(r.to_user))}</small></div><button class="btn sm" data-fx="import" data-id="${r.id}">Add to my program</button></div>`).join('')}</div>`;
  // board
  const rows=[...FR.board].map(r=>{const fresh=r.week_start===weekStartOf(today());return{...r,done:fresh?r.week_done:0,planned:fresh?r.week_planned:0}})
    .sort((a,b)=>(b.planned?b.done/b.planned:0)-(a.planned?a.done/a.planned:0)||b.done-a.done||b.xp-a.xp);
  h+=`<div class="sec"><h2>This week</h2><em>${rows.length} ${rows.length===1?'person':'people'}</em></div><div class="card"><ul class="fb">${rows.map((r,i)=>{const pct=r.planned?Math.min(1,r.done/r.planned):0,id=r.user_id;
    return`<li class="${r.is_me?'me':''}"><span class="rk">${i+1}</span><span class="fav">${pupSVG(friendPet(r.pet,r.level),{mini:true,still:true})}</span><div class="fm"><b>${esc(r.is_me?'You':r.name||'Friend')}</b><small>Level ${r.level} · ${r.streak?r.streak+'-week streak':'no streak yet'} · ${r.done}/${r.planned||0} sessions</small><div class="fbar"><i style="width:${(pct*100).toFixed(0)}%"></i></div>${r.last_session&&!r.is_me?`<small>Last: ${esc(r.last_session.text)}</small>`:''}${r.prs&&r.prs.length&&!r.is_me?`<small>Best: ${esc(r.prs[0].text)}</small>`:''}
      ${r.is_me?'':`<div class="facts"><button class="cheerbtn ${FR.sent[id+'cheer']?'on':''}" data-fx="cheer" data-id="${id}" aria-label="Cheer ${esc(r.name)}">👏</button><button class="cheerbtn ${FR.sent[id+'nudge']?'on':''}" data-fx="nudge" data-id="${id}" aria-label="Nudge ${esc(r.name)}">👋</button><a class="cheerbtn" href="#chat-${id}" aria-label="Chat with ${esc(r.name)}">💬</a>${(r.sessions||[]).length?`<button class="cheerbtn" data-fx="ask" data-id="${id}" aria-label="Request a workout from ${esc(r.name)}">📋</button>`:''}</div>`}</div></li>
    ${S.ask===id?`<li><div class="fm"><small>Ask ${esc(r.name)} for a copy of:</small><div class="pills sm" style="margin-top:6px">${r.sessions.map(s=>`<button class="pill" data-fx="askgo" data-id="${id}" data-k="${esc(s.key)}" data-n="${esc(s.name)}">${esc(s.name)}</button>`).join('')}</div></div></li>`:''}`}).join('')}</ul>
    ${rows.length<2?'<p class="mute" style="margin-top:8px">Invite a friend below to start comparing.</p>':'<p class="mute" style="font-size:12px;margin-top:8px">👏 cheer · 👋 nudge to train · 💬 chat · 📋 ask for a workout</p>'}</div>`;
  const pend=FR.reqOut.filter(r=>r.status==='pending');
  if(pend.length)h+=`<p class="mute" style="font-size:13px;margin:8px 4px">Waiting on: ${pend.map(r=>esc(r.session_name)+' from '+esc(nameOf(r.to_user))).join(', ')}</p>`;
  // feed / chats
  const un=unreadCount();
  h+=`<div class="seg ftabs" style="margin-top:22px"><button class="${FR.tab==='feed'?'on':''}" data-fx="tab" data-v="feed">Activity</button><button class="${FR.tab==='chats'?'on':''}" data-fx="tab" data-v="chats">Chats${un?` <span class="ub">${un}</span>`:''}</button></div>`;
  h+=FR.tab==='chats'?chatsHTML():feedHTML();
  // invite + sharing
  h+=`<div class="sec"><h2>Invite</h2></div><div class="card">${FR.invite?`<p class="mute" style="font-size:14px;margin-bottom:10px">Anyone who opens this link and signs in becomes your friend.</p><div class="invite"><input readonly value="${esc(inviteURL())}" aria-label="Invite link"><button class="btn sm" data-fx="shareinv">Share</button></div>`:`<button class="btn full" data-fx="mkinv">Create invite link</button>`}</div>`;
  h+=`<div class="sec"><h2>What friends see</h2></div><div class="card"><div class="srow"><div><b>Pup, level, streak, sessions</b><small>Plus “finished Gym A” style posts in Activity</small></div></div>
    <div class="srow"><div><b>Personal records</b><small>Your best lifts</small></div><button class="tog ${FR.share.prs?'on':''}" data-fx="sh" data-k="prs" role="switch" aria-checked="${!!FR.share.prs}" aria-label="Share personal records"></button></div>
    <div class="srow"><div><b>Session details</b><small>Distances, times and sets in your posts</small></div><button class="tog ${FR.share.details?'on':''}" data-fx="sh" data-k="details" role="switch" aria-checked="${!!FR.share.details}" aria-label="Share session details"></button></div>
    <p class="mute" style="font-size:13px;margin-top:8px">Check-ins (sleep, energy, pain) are never shared. Chats are only between the two of you.</p></div>`;
  const fr=rows.filter(r=>!r.is_me);
  if(fr.length)h+=`<details class="card" style="margin-top:16px"><summary>Manage friends</summary>${fr.map(r=>`<div class="req"><b>${esc(r.name||'Friend')}</b><button class="lnk" style="color:var(--red)" data-fx="unfriend" data-id="${r.user_id}">Remove</button></div>`).join('')}</details>`;
  app.innerHTML=h;
}

/* ---------- chat ---------- */
async function loadChat(id){
  const sb=sbx(),me=myId();if(!sb||!id)return;CH.loading=true;
  const r=await sb.from('messages').select('*').or(`and(from_user.eq.${me},to_user.eq.${id}),and(from_user.eq.${id},to_user.eq.${me})`).order('created_at',{ascending:false}).limit(150);
  CH.loading=false;if(r.error){toast('Couldn’t load messages');return}
  CH.msgs=(r.data||[]).reverse();
  if(CH.msgs.some(m=>m.to_user===me&&!m.read_at)){await sb.rpc('mark_read',{other:id});const t=FR.threads.find(x=>x.friend===id);if(t)t.unread=0}
  if(S.view==='chat'&&CH.with===id){renderChat(true)}
}
function vChat(){
  const id=CH.with,r=rowOf(id);if(!FR.board)loadFriends(true);
  let h=`<div class="chat"><header class="chh"><a class="icon-btn" href="#friends" aria-label="Back to friends">‹</a><span class="fav sm">${pupSVG(friendPet(r&&r.pet,r&&r.level),{mini:true,still:true})}</span><div><b>${esc(r?r.name:'Chat')}</b><small>${r?'Level '+r.level+(r.streak?' · '+r.streak+'-week streak':''):''}</small></div></header>
  <div class="msgs" id="msgs">${CH.loading&&!CH.msgs.length?'<p class="mute">Loading…</p>':''}</div>
  <form class="chin" id="chf"><div class="quick">${['💪 Let’s go!','🏃 Run tomorrow?','🔥 Nice session!','😴 Rest day today'].map(q=>`<button type="button" data-fx="quick" data-v="${esc(q)}">${esc(q)}</button>`).join('')}</div>
  <div class="chrow"><textarea id="chtxt" rows="1" maxlength="1000" placeholder="Message ${esc(r?r.name:'')}" aria-label="Message"></textarea><button class="btn" type="submit" aria-label="Send">Send</button></div></form></div>`;
  app.innerHTML=h;renderChat(true);
}
function renderChat(scroll){const el=document.getElementById('msgs');if(!el)return;const me=myId();let last='';
  el.innerHTML=(CH.msgs.length?'':'<p class="mute" style="text-align:center;margin-top:30px">No messages yet. Say hi 👋</p>')+CH.msgs.map(m=>{const d=String(m.created_at).slice(0,10),sep=d!==last?`<div class="dsep">${d===today()?'Today':shortDay(d)}</div>`:'';last=d;
    const t=new Date(m.created_at);return sep+`<div class="msg ${m.from_user===me?'me':''} ${m.pending?'pend':''}"><p>${esc(m.body)}</p><small>${pad(t.getHours())+':'+pad(t.getMinutes())}${m.from_user===me&&m.read_at?' · Seen':''}</small></div>`}).join('');
  if(scroll&&document.body.scrollHeight>innerHeight+20)window.scrollTo(0,document.body.scrollHeight)}
async function sendMsg(body){body=body.trim();if(!body||!CH.with)return;const sb=sbx();
  const tmp={id:'t'+Date.now(),from_user:myId(),to_user:CH.with,body,created_at:new Date().toISOString(),pending:true};CH.msgs.push(tmp);renderChat(true);
  const r=await sb.from('messages').insert({to_user:CH.with,body}).select().single();
  const i=CH.msgs.indexOf(tmp);if(r.error){CH.msgs.splice(i,1);renderChat(true);toast(r.error.message.includes('row-level')?'You can only message friends':'Not sent. Try again.');return}
  CH.msgs[i]=r.data;renderChat(true);
  const t=FR.threads.find(x=>x.friend===CH.with);if(t){t.last_body=body;t.last_at=r.data.created_at;t.last_from_me=true}else FR.threads.push({friend:CH.with,last_body:body,last_at:r.data.created_at,last_from_me:true,unread:0})}
document.addEventListener('submit',e=>{if(e.target.id!=='chf')return;e.preventDefault();const ta=document.getElementById('chtxt');const v=ta.value;ta.value='';ta.style.height='';sendMsg(v);ta.focus()});
document.addEventListener('keydown',e=>{if(e.target.id==='chtxt'&&e.key==='Enter'&&!e.shiftKey&&!/iPhone|iPad|Android/.test(navigator.userAgent)){e.preventDefault();document.getElementById('chf').requestSubmit()}});
document.addEventListener('input',e=>{if(e.target.id==='chtxt'){e.target.style.height='auto';e.target.style.height=Math.min(140,e.target.scrollHeight)+'px'}});

/* live messages */
function startLive(){const sb=sbx(),me=myId();if(!sb||!me||CH.chan)return;
  try{CH.chan=sb.channel('msgs-'+me).on('postgres_changes',{event:'INSERT',schema:'public',table:'messages',filter:`to_user=eq.${me}`},p=>{const m=p.new;
    if(S.view==='chat'&&CH.with===m.from_user){CH.msgs.push(m);renderChat(true);sbx().rpc('mark_read',{other:m.from_user})}
    else{const t=FR.threads.find(x=>x.friend===m.from_user);if(t){t.unread=(t.unread||0)+1;t.last_body=m.body;t.last_at=m.created_at;t.last_from_me=false}else FR.threads.push({friend:m.from_user,last_body:m.body,last_at:m.created_at,last_from_me:false,unread:1});
      toast('💬 '+nameOf(m.from_user)+': '+m.body.slice(0,40));safeRender()}}).subscribe()}catch(x){}}
setInterval(()=>{if(document.visibilityState==='visible'&&['friends','today'].includes(S.view))loadFriends(false);if(document.visibilityState==='visible'&&S.view==='chat'&&CH.with)loadChat(CH.with)},30000);

function weekStartOf(d){const x=pd(d);x.setDate(x.getDate()-((x.getDay()+6)%7));return ds(x)}
app.addEventListener('click',async e=>{const b=e.target.closest('[data-fx]');if(!b)return;const a=b.dataset.fx,sb=sbx(),id=b.dataset.id;if(!sb)return;
  try{
    if(a==='reload'){loadFriends(true);return}
    if(a==='tab'){FR.tab=b.dataset.v;render();return}
    if(a==='quick'){sendMsg(b.dataset.v);return}
    if(a==='cheer'||a==='nudge'){const k=id+a;if(FR.sent[k]){toast(a==='cheer'?'Already cheered today':'Already nudged today');return}FR.sent[k]=1;render();
      const r=await sb.from('cheers').insert({to_user:id,emoji:a==='cheer'?'👏':'👋',kind:a});if(r.error&&r.error.code!=='23505')throw r.error;toast(a==='cheer'?'Cheer sent':'Nudge sent to '+nameOf(id));return}
    if(a==='react'){const eid=+id,em=b.dataset.e,list=FR.reacts[eid]=FR.reacts[eid]||[],mine=list.find(x=>x.user_id===myId());
      if(mine&&mine.emoji===em){list.splice(list.indexOf(mine),1);render();await sb.from('reactions').delete().eq('event_id',eid).eq('user_id',myId());return}
      if(mine)mine.emoji=em;else list.push({event_id:eid,user_id:myId(),emoji:em});render();
      const r=await sb.from('reactions').upsert({event_id:eid,user_id:myId(),emoji:em},{onConflict:'event_id,user_id'});if(r.error)throw r.error;return}
    if(a==='seen'){await sb.from('cheers').update({seen:true}).eq('to_user',myId()).eq('seen',false);FR.cheers.forEach(c=>c.seen=true);render();return}
    if(a==='ask'){S.ask=S.ask===id?null:id;render();return}
    if(a==='askgo'){const r=await sb.from('workout_requests').insert({to_user:id,session_key:b.dataset.k,session_name:b.dataset.n});if(r.error)throw r.error;S.ask=null;toast('Request sent to '+nameOf(id));loadFriends(true);return}
    if(a==='share'||a==='decline'){const rq=FR.reqIn.find(x=>String(x.id)===id);if(!rq)return;
      let sess=null;if(a==='share'){sess=S.cfg&&S.cfg.sessions&&S.cfg.sessions[rq.session_key];if(!sess){toast('That session isn’t in your program any more');return}sess=JSON.parse(JSON.stringify(sess))}
      const r=await sb.rpc('respond_request',{req_id:rq.id,accept:a==='share',session:sess});if(r.error)throw r.error;toast(a==='share'?'Shared':'Declined');loadFriends(true);return}
    if(a==='import'){const rq=FR.reqOut.find(x=>String(x.id)===id);if(!rq||!rq.payload)return;
      const c=JSON.parse(JSON.stringify(S.cfg&&Object.keys(S.cfg).length?S.cfg:blankProgram()));c.sessions=c.sessions||{};
      let n=Object.keys(c.sessions).length+1,key;do{key='S'+n++}while(c.sessions[key]);
      const p=rq.payload;c.sessions[key]={...p,name:(p.name||rq.session_name)+' ('+nameOf(rq.to_user)+')',short:(p.short||'Shared').slice(0,14)};
      await S.db.doc('config/program').set(c);S.cfg=c;S.bd=null;
      await sb.from('workout_requests').update({status:'imported'}).eq('id',rq.id);
      toast('Added. Pick a day for it in Program.');loadFriends(true);return}
    if(a==='mkinv'){const r=await sb.from('invites').insert({}).select('code').single();if(r.error)throw r.error;FR.invite=r.data.code;render();return}
    if(a==='shareinv'){const u=inviteURL();if(navigator.share){try{await navigator.share({title:'Train with me on Runset',text:'Join me on Runset, and our pups can compare progress.',url:u})}catch(x){}}else{try{await navigator.clipboard.writeText(u);toast('Link copied')}catch(x){toast('Copy the link above')}}return}
    if(a==='sh'){const k=b.dataset.k;FR.share={...FR.share,[k]:!FR.share[k]};render();const r=await sb.from('profiles').update({share:FR.share}).eq('id',myId());if(r.error)throw r.error;pushStats(true);return}
    if(a==='unfriend'){if(!confirm('Remove '+nameOf(id)+' as a friend?'))return;const r=await sb.rpc('remove_friend',{other:id});if(r.error)throw r.error;toast('Removed');loadFriends(true);return}
  }catch(x){toast((x&&x.message)||'Something went wrong. Try again.')}
});

/* ---------- publish my summary and activity posts ---------- */
let lastStats='';const postedEv=new Set();
function lastSessionText(){const ks=Object.keys(S.logs).sort().reverse();
  for(const k of ks){const l=S.logs[k];
    if(l.gym&&l.gym.done){const s=S.cfg&&S.cfg.sessions&&S.cfg.sessions[l.gym.session];let n=0;Object.values(l.gym.sets||{}).forEach(a=>(a||[]).forEach(x=>{if(x&&x.done)n++}));return{date:k,text:(s?s.name:'Gym')+' · '+n+' sets'}}
    if(l.run&&l.run.done)return{date:k,text:'Run'+(l.run.km?' · '+l.run.km+' km':'')+(l.run.min?' in '+l.run.min+' min':'')};
    for(const id in l)if(!NONSP.includes(id)&&l[id]&&l[id].done)return{date:k,text:sportOf(id).name+(l[id].min?' · '+l[id].min+' min':'')};
  }return null}
function eventsToPost(){const out=[],det=FR.share&&FR.share.details;
  for(let i=0;i<3;i++){const d=addD(today(),-i),l=S.logs[d];if(!l)continue;
    if(l.gym&&l.gym.done){const s=S.cfg.sessions&&S.cfg.sessions[l.gym.session];let n=0;Object.values(l.gym.sets||{}).forEach(a=>(a||[]).forEach(x=>{if(x&&x.done)n++}));out.push({day:d,key:'gym',kind:'gym',text:'finished '+(s?s.name:'a gym session')+(det&&n?' · '+n+' sets':'')+' 💪'})}
    if(l.run&&l.run.done)out.push({day:d,key:'run',kind:'run',text:(det&&l.run.km?'ran '+l.run.km+' km'+(l.run.min?' in '+l.run.min+' min':''):'went for a run')+' 🏃'});
    for(const id in l)if(!NONSP.includes(id)&&l[id]&&l[id].done){const sp=sportOf(id);out.push({day:d,key:'sp-'+id,kind:'sport',text:'played '+sp.name.toLowerCase()+(det&&l[id].min?' · '+l[id].min+' min':'')+' '+(sp.emoji||'')})}}
  const lv=S.o.level;if(lv>1)out.push({day:today(),key:'lv-'+lv,kind:'level',text:'reached level '+lv+' 🎉'});
  return out.filter(e=>!postedEv.has(e.day+e.key))}
function pushStats(force){
  const sb=sbx(),o=S.o;if(!sb||!o||!S.cfg||!S.logsReady||!myId())return;
  startLive();
  const ws=weekStartOf(today());let done=0,planned=0;const bt={};
  for(let i=0;i<7;i++){const d=addD(ws,i),l=L(d);main(plan(d)).forEach(p=>{const kk=isSp(p.k)?sportOf(p.k).name:p.k;bt[kk]=bt[kk]||[0,0];bt[kk][1]++;planned++;if(isDone(l,p.k)){done++;bt[kk][0]++}})}
  const exName=id=>{for(const s of Object.values(S.cfg.sessions||{}))for(const e of s.exercises||[])if(e.id===id)return e.name;return id};
  const prs=o.prs.slice(-5).reverse().map(p=>({text:exName(p.id)+' '+(p.kg?p.kg+' kg × ':'')+p.reps,date:p.date}));
  const pet=(S.set&&S.set.pet)||{},cfg=petCfg();
  const row={user_id:myId(),level:o.level,xp:o.total,streak:o.streak,week_start:ws,week_done:done,week_planned:planned,by_type:bt,ach:o.ach.filter(a=>a.got).map(a=>a.n),prs,last_session:lastSessionText(),
    sessions:Object.entries(S.cfg.sessions||{}).map(([key,s])=>({key,name:s.name}))};
  const prof={name:(S.set&&S.set.name)||'',pet:{name:pet.name||'Pup',breed:cfg.breed,coat:cfg.coat,equip:cfg.equip}};
  const evs=FR.share?eventsToPost():[];
  const sig=JSON.stringify([row,prof]);if(!force&&sig===lastStats&&!evs.length)return;lastStats=sig;
  clearTimeout(pushStats.t);pushStats.t=setTimeout(async()=>{try{await sb.from('stats').upsert(row,{onConflict:'user_id'});await sb.from('profiles').update(prof).eq('id',myId());
    if(evs.length){const r=await sb.from('events').upsert(evs,{onConflict:'user_id,day,key',ignoreDuplicates:true});if(!r.error)evs.forEach(e=>postedEv.add(e.day+e.key))}}catch(x){lastStats=''}},force?0:2500);
}
async function acceptPendingInvite(){let code=null;try{code=localStorage.getItem('rs_invite')}catch(x){}if(!code||!sbx())return;
  try{localStorage.removeItem('rs_invite')}catch(x){}
  const r=await sbx().rpc('accept_invite',{invite_code:code});
  if(r.error){toast(r.error.message||'Invite link didn’t work');return}
  if(r.data!=='self'){toast('You and '+r.data+' are now friends');FR.at=0;location.hash='friends'}}
