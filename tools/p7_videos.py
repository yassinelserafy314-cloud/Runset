import pathlib, sys
p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html')
s = p.read_text()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} match(es), found {n}: {old[:70]!r}')
    s = s.replace(old, new)

# ---------- CSS ----------
rep(".ex h4{font-size:17px}",
    ".ex h4{font-size:17px}\n"
    ".vbtn{display:inline-flex;align-items:center;gap:5px;border:0;background:rgba(20,22,16,.07);color:inherit;font:600 12px/1 Inter,system-ui,sans-serif;padding:6px 10px 6px 8px;border-radius:999px;margin:6px 0 2px;cursor:pointer}\n"
    ".vbtn i{width:0;height:0;border-left:7px solid currentColor;border-top:4.5px solid transparent;border-bottom:4.5px solid transparent;display:inline-block}\n"
    ".vbtn.no{opacity:.6}\n"
    ".vsh{position:fixed;inset:0;z-index:40;background:rgba(10,12,6,.55);display:flex;align-items:flex-end;justify-content:center;padding:12px;animation:fade .25s ease}\n"
    ".vsh .sh{text-align:left}\n"
    ".vsh h2{margin:0 0 4px;font-size:22px}\n"
    ".vfr{position:relative;width:100%;aspect-ratio:16/9;border-radius:18px;overflow:hidden;background:#111;margin:12px 0}\n"
    ".vfr iframe{position:absolute;inset:0;width:100%;height:100%;border:0}\n"
    ".vsh .vin{display:flex;gap:8px;margin-top:8px}\n"
    ".vsh .vin input{flex:1;min-width:0}\n"
    ".vsh .lnk{font-size:13px}")

# ---------- library + helpers (before the gym preview) ----------
LIB = r"""
/* ---------- how-to videos ---------- */
const VID={'goblet-squat':'6mf0oa2GGUc','incline-db-press':'sh5ZsRpEZCw','db-row':'ufhQhwyrx-4','db-rdl':'3USggQXRw_U','face-pull':'7z65m-qWJrA','pallof':'Te5VAYXy0wQ','farmer':'OalyeWGbRb0','lat-pulldown':'trZQjegcRx0','landmine-press':'H94pwr-7iN0','cs-row':'h2Xafysr43E','pushup':'mECzqUIDWfU','ext-rot':'vjUE_9BsPUU','db-curl':'cldwA5ljehI','rope-pushdown':'vPeQu_L-1n0','plank':'mwlp75MS6Rg','kb-swing':'yeB_J0rqc5Q','bb-rdl':'Roe2hOnzXf4','rfess':'26AroIY4eqQ','hip-thrust':'GHzDf35dl6w','calf-raise':'KRJIKsY02nE','side-plank':'44ND4bOB-T0','ab-wheel':'9ZCoAbI7uX0'};
/* name words → library key, so friends' and custom exercises with the same move get a video too */
const VIDN=[[/goblet/,'goblet-squat'],[/incline.*(db|dumbbell).*press/,'incline-db-press'],[/chest.?supported/,'cs-row'],[/(one|single|1).?arm.*row|(db|dumbbell) row/,'db-row'],[/barbell.*(romanian|rdl)/,'bb-rdl'],[/romanian|rdl/,'db-rdl'],[/face.?pull/,'face-pull'],[/pallof/,'pallof'],[/farmer/,'farmer'],[/pulldown/,'lat-pulldown'],[/landmine/,'landmine-press'],[/scapular/,null],[/push.?up/,'pushup'],[/external rot/,'ext-rot'],[/hammer/,null],[/(db|dumbbell|bicep).*curl/,'db-curl'],[/pushdown/,'rope-pushdown'],[/side plank/,'side-plank'],[/^plank|\bplank$/,'plank'],[/kettlebell swing|kb swing/,'kb-swing'],[/rear.?foot|bulgarian/,'rfess'],[/hip thrust/,'hip-thrust'],[/calf raise/,'calf-raise'],[/ab wheel|rollout/,'ab-wheel']];
function ytId(v){v=String(v||'').trim();if(/^[\w-]{11}$/.test(v))return v;const m=v.match(/(?:youtu\.be\/|[?&]v=|\/(?:embed|shorts|live)\/)([\w-]{11})/);return m?m[1]:null}
function vidOf(ex){if(!ex)return null;if(ex.video)return ytId(ex.video);if(VID[ex.id])return VID[ex.id];const n=String(ex.name||'').toLowerCase().replace(/^(warm-up|activation|stretch):\s*/,'');for(const[r,k]of VIDN)if(r.test(n))return k?VID[k]:null;return null}
const vBtn=(s,ex)=>{const v=vidOf(ex);return`<button class="vbtn ${v?'':'no'}" data-vid="${esc(s)}" data-vex="${esc(ex.id)}" aria-label="How to do ${esc(ex.name)}"><i></i>${v?'How to':'Add video'}</button>`};
function vClose(){const o=document.getElementById('vsheet');if(o)o.remove();document.removeEventListener('keydown',vKey)}
function vKey(e){if(e.key==='Escape')vClose()}
function vOpen(s,exId,edit){
  vClose();const sess=S.cfg&&S.cfg.sessions&&S.cfg.sessions[s];const ex=sess&&sess.exercises.find(x=>x.id===exId);if(!ex)return;
  const v=vidOf(ex),q=encodeURIComponent(ex.name.replace(/^(warm-up|activation|stretch):\s*/i,'')+' proper form');
  const form=`<div class="vin"><input id="vurl" type="url" inputmode="url" placeholder="Paste a YouTube link" value="${esc(ex.video||'')}" autocomplete="off"><button class="btn acc sm" data-vsave="1">Save</button></div>`;
  const body=v&&!edit
    ?`<div class="vfr"><iframe src="https://www.youtube-nocookie.com/embed/${v}?playsinline=1&rel=0&modestbranding=1" title="${esc(ex.name)} how-to video" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>${ex.cue?`<p class="mute" style="margin:0 0 10px">${esc(ex.cue)}</p>`:''}<div class="row" style="flex-wrap:nowrap;justify-content:space-between"><button class="lnk" data-vedit="1">Use a different video</button><a class="lnk" href="https://www.youtube.com/watch?v=${v}" target="_blank" rel="noopener">Open in YouTube</a></div>`
    :`<p class="mute" style="margin:6px 0 4px">${v?'Paste a link to the video you’d rather use for this exercise.':'No video for this one yet. Find one you like on YouTube, copy its link, then paste it here.'}</p><a class="btn ghost full" style="margin-top:8px" href="https://www.youtube.com/results?search_query=${q}" target="_blank" rel="noopener">Search YouTube</a>${form}${ex.video?'<button class="lnk" style="margin-top:10px" data-vclear="1">Remove my link (use the default)</button>':''}`;
  document.body.insertAdjacentHTML('beforeend',`<div class="vsh" id="vsheet" role="dialog" aria-modal="true" aria-labelledby="vT" data-s="${esc(s)}" data-ex="${esc(exId)}"><div class="sh"><div class="row" style="flex-wrap:nowrap;justify-content:space-between;align-items:flex-start"><div><h2 id="vT">${esc(ex.name)}</h2><div class="mute" style="font-size:13px">${esc(ex.targets||'How to do it')}</div></div><button class="icon-btn" data-vclose="1" aria-label="Close">✕</button></div>${body}</div></div>`);
  document.addEventListener('keydown',vKey);
}
async function vSave(s,exId,url){
  const c=clone(S.cfg),ex=c.sessions[s]&&c.sessions[s].exercises.find(x=>x.id===exId);if(!ex)return;
  if(url){const id=ytId(url);if(!id){toast('That doesn’t look like a YouTube link');return}ex.video='https://youtu.be/'+id}else delete ex.video;
  try{await S.db.doc('config/program').set(c);S.cfg=c;toast(url?'Video saved':'Back to the default video');render();vOpen(s,exId)}catch(e){toast('Couldn’t save, try again')}
}
document.addEventListener('click',e=>{
  const t=e.target.closest('[data-vid],[data-vclose],[data-vedit],[data-vsave],[data-vclear],.vsh');if(!t)return;
  if(t.dataset.vid!=null){e.preventDefault();e.stopPropagation();vOpen(t.dataset.vid,t.dataset.vex);return}
  const sh=document.getElementById('vsheet');if(!sh)return;
  if(t.classList.contains('vsh')){if(e.target===t)vClose();return}
  if(t.dataset.vclose!=null){vClose();return}
  if(t.dataset.vedit!=null){vOpen(sh.dataset.s,sh.dataset.ex,true);return}
  if(t.dataset.vsave!=null){const u=document.getElementById('vurl');vSave(sh.dataset.s,sh.dataset.ex,(u&&u.value||'').trim());return}
  if(t.dataset.vclear!=null){vSave(sh.dataset.s,sh.dataset.ex,'');return}
},true);
"""
rep("function gymPreview(date,s,w){", LIB + "function gymPreview(date,s,w){")

# ---------- button in the preview list and in the live session ----------
rep("h+=`<li><div class=\"top\"><b>${esc(ex.name)}</b><span>${n} × ${esc(ex.target)}</span></div>${ex.targets?`<div class=\"mtg\" style=\"font-size:13px;margin-top:2px\">${esc(ex.targets)}</div>`:''}`;",
    "h+=`<li><div class=\"top\"><b>${esc(ex.name)}</b><span>${n} × ${esc(ex.target)}</span></div>${ex.targets?`<div class=\"mtg\" style=\"font-size:13px;margin-top:2px\">${esc(ex.targets)}</div>`:''}${vidOf(ex)?vBtn(s,ex):''}`;")
rep("<div class=\"cue\">${esc(ex.cue)}</div><div class=\"cue\">${esc(lastTxt)}</div></div></div>`;",
    "<div class=\"cue\">${esc(ex.cue)}</div><div class=\"cue\">${esc(lastTxt)}</div>${vBtn(s,ex)}</div></div>`;")

# ---------- builder: video link field ----------
rep("<details class=\"bmore\"><summary>Cue and muscles</summary>${tIn(`sessions.${k}.exercises.${i}.cue`,e.cue,'Cue','How to do it well',160)}",
    "<details class=\"bmore\"><summary>Cue, video and muscles</summary>${tIn(`sessions.${k}.exercises.${i}.cue`,e.cue,'Cue','How to do it well',160)}${tIn(`sessions.${k}.exercises.${i}.video`,e.video,'Video link',vidOf(e)?'Has a default video; paste to replace':'Paste a YouTube link',120)}")

p.write_text(s)
print('ok')
