/* Runset web: Supabase sign-in plus a small database adapter that keeps the
   same doc()/collection() shape the app used inside Claude. */
(function(){
const URL_='https://rqkwcvilkpokxackjhvo.supabase.co';
const KEY='sb_publishable_vk0A7rlKZdQPPo3rFPj8Xw_HfgIKndc';
const sb=window.supabase.createClient(URL_,KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true}});
let user=null;
try{const iv=new URLSearchParams(location.search).get('invite');if(iv&&/^[a-f0-9]{6,32}$/.test(iv)){localStorage.setItem('rs_invite',iv);history.replaceState(null,'',location.pathname+location.hash)}}catch(e){}

/* ---------- local cache, so the app opens instantly and offline ---------- */
const ck=p=>'rs:'+user.id+':'+p;
const cget=p=>{try{const v=localStorage.getItem(ck(p));return v?JSON.parse(v):null}catch(e){return null}};
const cset=(p,v)=>{try{localStorage.setItem(ck(p),JSON.stringify(v))}catch(e){}};
const cclear=()=>{try{Object.keys(localStorage).filter(k=>k.startsWith('rs:')).forEach(k=>localStorage.removeItem(k))}catch(e){}};

/* ---------- adapter ---------- */
const TABLE={'config/program':'programs','config/settings':'settings'};
const has=o=>o&&typeof o==='object'&&Object.keys(o).length>0;
const snap=(data,fromCache)=>({exists:has(data),data:()=>data,metadata:{fromCache}});
const watchers=[],loaders={};
function refreshAll(){watchers.forEach(f=>f())}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')refreshAll()});

function doc(path){
  if(TABLE[path]){
    const t=TABLE[path];
    return{
      onSnapshot(cb,err){
        const c=cget(path);if(c)cb(snap(c,true));
        const load=async()=>{const{data,error}=await sb.from(t).select('data').eq('user_id',user.id).maybeSingle();
          if(error){err&&err(error);return}
          const d=(data&&data.data)||{};cset(path,d);cb(snap(d,false))};
        watchers.push(load);loaders[path]=load;load();
      },
      async set(obj){cset(path,obj);
        const{error}=await sb.from(t).upsert({user_id:user.id,data:obj},{onConflict:'user_id'});
        if(error)throw error}
    };
  }
  if(path.startsWith('logs/')){
    const day=path.slice(5);
    return{async set(obj){
      const all=cget('logs')||{};all[day]=obj;cset('logs',all);
      // merge on the server so anything added there (Whoop sleep, synced runs) is kept
      const{data,error}=await sb.rpc('save_log',{d:day,data:obj});
      if(error)throw error;
      if(data&&JSON.stringify(data)!==JSON.stringify(obj)){const a2=cget('logs')||{};a2[day]=data;cset('logs',a2);window.dispatchEvent(new CustomEvent('rs:log',{detail:{day,data}}))}}};
  }
  throw new Error('Unknown doc '+path);
}
function collection(name){
  if(name!=='logs')throw new Error('Unknown collection '+name);
  const toQ=(m,fromCache)=>({docs:Object.keys(m).map(id=>({id,data:()=>m[id]})),metadata:{fromCache}});
  return{onSnapshot(cb,err){
    const c=cget('logs');if(c)cb(toQ(c,true));
    const load=async()=>{const m={};let from=0;
      for(;;){const{data,error}=await sb.from('logs').select('day,data').eq('user_id',user.id).order('day').range(from,from+999);
        if(error){err&&err(error);return}
        data.forEach(r=>{m[r.day]=r.data});if(data.length<1000)break;from+=1000}
      cset('logs',m);cb(toQ(m,false))};
    watchers.push(load);load();
  }};
}

/* ---------- sign-in screen ---------- */
const css=`#rsAuth{position:fixed;inset:0;z-index:999;display:flex;align-items:center;justify-content:center;padding:24px;background:var(--bg,#f4f5f0);font:var(--fs-body,1.0625rem)/1.45 -apple-system,system-ui,sans-serif;color:var(--ink,#0e0f0c)}
#rsAuth .box{width:100%;max-width:360px;display:flex;flex-direction:column;gap:12px}
#rsAuth img{width:200px;margin:0 auto 8px;display:block}
#rsAuth img.dk,[data-theme=dark] #rsAuth img.lt{display:none}
[data-theme=dark] #rsAuth img.dk{display:block}
#rsAuth h1{font-size:var(--fs-title,1.375rem);font-weight:700;text-align:center;margin:0}
#rsAuth p{margin:0;text-align:center;color:var(--mute,#62635b);font-size:var(--fs-sub,0.9375rem)}
#rsAuth{align-items:flex-start;overflow-y:auto}#rsAuth .box{margin:auto}
#rsAuth .pv{display:grid;grid-template-columns:auto 1fr;gap:10px 14px;align-items:center;padding:14px;border-radius:20px;background:var(--glass,#fff);box-shadow:0 10px 30px -18px rgba(0,0,0,.35);margin:4px 0 6px}
#rsAuth .pvt{width:74px;height:43px;border-radius:999px;border:6px solid var(--good,#2e9e5b);display:grid;place-items:center;font-weight:800;font-size:var(--fs-sub,0.9375rem)}
#rsAuth .pvx small{display:block;color:var(--mute,#62635b);font-size:var(--fs-cap,.75rem);font-weight:700}#rsAuth .pvx b{font-size:var(--fs-sub,0.9375rem)}
#rsAuth .pvc{grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;border-radius:14px;background:var(--soft,#eceee6)}
#rsAuth .pvc b{display:block;font-size:var(--fs-sub,0.9375rem)}#rsAuth .pvc small{color:var(--mute,#62635b);font-size:var(--fs-cap,.75rem)}
#rsAuth .pvc i{font-style:normal;font-weight:700;font-size:var(--fs-cap,.75rem);padding:8px 12px;border-radius:999px;background:var(--lime,#c8ee27);color:#111;white-space:nowrap}
@media (max-height:760px){#rsAuth .pvc{display:none}#rsAuth .pv{padding:10px 14px}}@media (max-height:700px){#rsAuth .pv{display:none}}
#rsAuth input{font:inherit;font-size:var(--fs-body,1.0625rem);color:inherit;border:0;border-radius:14px;padding:14px;background:rgba(118,118,128,.12);width:100%;box-sizing:border-box}
#rsAuth button{font:inherit;font-weight:600;border:0;border-radius:999px;padding:14px;cursor:pointer}
#rsAuth .go{background:#c8ee27;color:#0e0f0c;min-height:50px}
#rsAuth .go:disabled{opacity:.5}
#rsAuth .link{background:none;color:inherit;text-decoration:underline;padding:6px;font-weight:500;font-size:var(--fs-sub,0.9375rem);min-height:44px}
#rsAuth .msg{min-height:20px;font-size:var(--fs-sub,0.9375rem);text-align:center;color:var(--mute,#62635b);background:none;border:0;padding:0;max-width:none;align-self:auto;border-radius:0}
#rsAuth .msg.err{color:#c8331f}
#rsAuth .fl{display:block;text-align:left;font-size:var(--fs-fn,0.8125rem);font-weight:700;color:var(--ink2,#2a2a26);margin:6px 2px -4px}
#rsAuth .fl small{font-weight:400;color:var(--mute,#62635b);margin-left:4px}
#rsAuth .agree{display:flex;gap:10px;align-items:center;min-height:44px;font-size:var(--fs-fn,0.8125rem);line-height:1.4;color:var(--ink2,#44443f);text-align:left}
#rsAuth .agree input{width:24px;height:24px;flex:none;margin:0;padding:0;accent-color:#3f5200}
#rsAuth .agree a{color:inherit}
[data-theme=dark] #rsAuth .agree input{accent-color:#c8ee27}`;
const TERMS_V=1;

function authScreen(mode){
  return new Promise(resolve=>{
    let m=mode||'in';
    const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
    const el=document.createElement('section');el.id='rsAuth';el.setAttribute('aria-label','Sign in to Runset');const appEl=document.getElementById('app');if(appEl)appEl.inert=true;document.body.appendChild(el);
    let keep={};
    const draw=(msg,isErr)=>{
      const t={in:['Sign in','Welcome back.','Sign in'],up:['Create your account','Train, level up your pup, and compare with friends.','Create account'],reset:['Reset password','We’ll email you a link to set a new one.','Send link'],newpw:['Set a new password','Choose a password with at least 8 characters.','Save password']}[m];
      el.innerHTML=`<form class="box" novalidate><img class="lt" src="${window.RS_BASE||''}icon-wordmark.png" alt="Runset"><img class="dk" src="${window.RS_BASE||''}icon-wordmark-dark.png" alt="Runset"><h1>${t[0]}</h1><p>${t[1]}</p>${m==='up'?'<div class="pv" role="img" aria-label="Preview of Today: how ready you are, then your next session"><span class="pvt" aria-hidden="true">Good</span><span class="pvx" aria-hidden="true"><small>Readiness</small><b>Train as planned</b></span><span class="pvc" aria-hidden="true"><span><b>Gym A · Full body</b><small>6 exercises · 50 min</small></span><i>Start session</i></span></div>':''}
        ${m==='up'?'<label class="fl" for="rsName">Your first name <small>shown to friends</small></label><input id="rsName" name="name" autocomplete="given-name" placeholder="e.g. Sara" maxlength="24" required>':''}
        ${m!=='newpw'?`${m==='up'?'<label class="fl" for="rsEmail">Email</label>':''}<input id="rsEmail" name="email" type="email" autocomplete="email" placeholder="${m==='up'?'you@example.com':'Email'}" required>`:''}
        ${m!=='reset'?`${m==='up'?'<label class="fl" for="rsPw">Password <small>at least 8 characters</small></label>':''}<input id="rsPw" name="pw" type="password" autocomplete="${m==='in'?'current-password':'new-password'}" placeholder="${m==='up'?'Choose a password':'Password'}" minlength="8" required>`:''}
        ${m==='up'?`<label class="agree"><input type="checkbox" name="agree"> <span>I have read and agree to the <a href="${window.RS_BASE||''}terms/" target="_blank" rel="noopener">Terms of Use</a> and the <a href="${window.RS_BASE||''}privacy/" target="_blank" rel="noopener">Privacy Policy</a>.</span></label>`:''}
        <button class="go" type="submit">${t[2]}</button>
        <div class="msg ${isErr?'err':''}" role="status">${msg||''}</div>
        ${m==='in'?'<button type="button" class="link" data-m="up">New here? Create an account</button><button type="button" class="link" data-m="reset">Forgot password</button>':''}
        ${m==='up'||m==='reset'?(m==='up'?'<button type="button" class="link" data-m="in">Already have an account? Sign in</button>':'<button type="button" class="link" data-m="in">Back to sign in</button>'):''}</form>`;
      {const F=el.querySelector('form');if(keep.name&&F.name)F.name.value=keep.name;if(keep.email&&F.email)F.email.value=keep.email;if(keep.pw&&F.pw&&msg)F.pw.value=keep.pw;if(keep.agree&&F.agree)F.agree.checked=true}
      el.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{m=b.dataset.m;draw()});
      el.querySelector('form').onsubmit=async e=>{
        e.preventDefault();const f=e.target,go=f.querySelector('.go'),v=n=>(f[n]&&f[n].value||'').trim();
        keep={name:v('name'),email:v('email'),pw:f.pw?f.pw.value:'',agree:!!(f.agree&&f.agree.checked)};
        go.disabled=true;let r;
        try{
          if(m==='in')r=await sb.auth.signInWithPassword({email:v('email'),password:f.pw.value});
          else if(m==='up'){if(!v('name')){draw('Please enter your first name. It’s what your friends will see.',true);const n=el.querySelector('[name=name]');if(n)n.focus();return}
            if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('email'))){draw('Please enter a valid email address.',true);return}
            if(!f.agree||!f.agree.checked){draw('Please agree to the Terms of Use to create an account.',true);return}
            if(f.pw.value.length<8){draw('Use at least 8 characters for the password.',true);return}
            r=await sb.auth.signUp({email:v('email'),password:f.pw.value,options:{data:{name:v('name'),terms_v:TERMS_V,terms_at:new Date().toISOString()},emailRedirectTo:(/^https?:/.test(location.origin)?location.origin+location.pathname:'https://runset.fit/')}});
            if(!r.error&&!r.data.session){m='in';draw('Check your email and tap the link to confirm, then sign in here.');return}}
          else if(m==='reset'){r=await sb.auth.resetPasswordForEmail(v('email'),{redirectTo:(/^https?:/.test(location.origin)?location.origin+location.pathname:'https://runset.fit/')});
            if(!r.error){m='in';draw('If that email has an account, a reset link is on its way.');return}}
          else if(m==='newpw'){if(f.pw.value.length<8){draw('Use at least 8 characters.',true);return}
            r=await sb.auth.updateUser({password:f.pw.value})}
        }catch(x){r={error:x}}
        if(r&&r.error){draw(r.error.message||'Something went wrong. Try again.',true);return}
        const{data}=await sb.auth.getSession();
        if(data.session){try{localStorage.setItem('rs_seen','1')}catch(e){}user=data.session.user;el.remove();if(appEl)appEl.inert=false;resolve(user)}else draw();
      };
    };
    draw();
  });
}

let recovering=false;
sb.auth.onAuthStateChange(ev=>{if(ev==='PASSWORD_RECOVERY')recovering=true});

/* ---------- live: changes made elsewhere (Claude, Whoop, another phone) arrive instantly ---------- */
let liveOn=false;
function live(){if(liveOn||!user)return;liveOn=true;
  try{sb.channel('me-'+user.id)
    .on('postgres_changes',{event:'*',schema:'public',table:'programs',filter:`user_id=eq.${user.id}`},()=>{loaders['config/program']&&loaders['config/program']()})
    .on('postgres_changes',{event:'*',schema:'public',table:'settings',filter:`user_id=eq.${user.id}`},()=>{loaders['config/settings']&&loaders['config/settings']()})
    .on('postgres_changes',{event:'*',schema:'public',table:'logs',filter:`user_id=eq.${user.id}`},p=>{const r=p.new;if(!r||!r.day)return;
      const a=cget('logs')||{};a[r.day]=r.data;cset('logs',a);window.dispatchEvent(new CustomEvent('rs:log',{detail:{day:r.day,data:r.data}}))})
    .subscribe()}catch(e){}}

window.RS={
  sb,
  async connect(){
    const{data}=await sb.auth.getSession();
    if(recovering||/type=recovery/.test(location.hash)){user=data.session&&data.session.user;await authScreen('newpw')}
    else if(data.session){user=data.session.user;try{localStorage.setItem('rs_seen','1')}catch(e){}}
    else{let iv=null;try{iv=localStorage.getItem('rs_invite')}catch(e){}let seen=null;try{seen=localStorage.getItem('rs_seen')}catch(e){}await authScreen(iv||!seen?'up':'in')}
    if(location.hash.includes('access_token'))history.replaceState(null,'',location.pathname);
    live();
    return{doc,collection};
  },
  refresh(){return Promise.all(watchers.map(f=>f()))},
  email(){return user?user.email:''},
  uid(){return user?user.id:null},
  termsV(){return user&&user.user_metadata&&+user.user_metadata.terms_v||0},
  TERMS_V,
  async signOut(){try{if(window.rsBeforeSignOut)await Promise.race([window.rsBeforeSignOut(),new Promise(r=>setTimeout(r,4000))])}catch(e){}await sb.auth.signOut();cclear();location.hash='';location.reload()}
};
})();
