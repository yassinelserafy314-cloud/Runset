import re
p='index.html'; s=open(p).read()
def rep(o,n,cnt=1):
    global s
    assert s.count(o)==cnt,(s.count(o),o[:90]); s=s.replace(o,n)

# --- tab bar: Today, Plan, Friends, You ---
a=s.index('<a href="#pup" data-t="pup">');b=s.index('</a>',a)+4; pup=s[a:b]; s=s[:a]+s[b:]
a=s.index('<a href="#progress" data-t="progress">');b=s.index('</a>',a)+4; s=s[:a]+s[b:]
a=s.index('<a href="#settings" data-t="settings">');b=s.index('</a>',a)+4; s=s[:a]+s[b:]
you='<a href="#progress" data-t="you" id="youtab"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="3.6"/><path d="M4.5 20.5c.8-4 3.8-6.2 7.5-6.2s6.7 2.2 7.5 6.2"/></svg>You<span class="dot"></span></a>\n'
rep('</nav>\n<a id="coachfab"',you+'</nav>\n<a id="coachfab"')

# --- route: pup/progress map to the You tab; remember last segment ---
rep("const on=a.dataset.t===(S.view==='build'?'week':S.view==='chat'?'friends':S.view==='coach'||S.view==='intake'?'today':S.view);",
"const on=a.dataset.t===(S.view==='build'?'week':S.view==='chat'?'friends':S.view==='coach'||S.view==='intake'?'today':S.view==='pup'||S.view==='progress'?'you':S.view);")
rep("function route(){S.chkEdit=null;","function route(){S.chkEdit=null;{const h=(location.hash||'').slice(1);if(h==='pup'||h==='progress'){S.youSeg=h;const yt=document.getElementById('youtab');if(yt)yt.setAttribute('href','#'+h)}}")
rep("const tab=document.querySelector('nav.tabs a[data-t=\"pup\"]');","const tab=document.querySelector('nav.tabs a[data-t=\"you\"]');")

# --- top bar: settings gear next to the level pill ---
rep('<a class="me" href="#pup" aria-label="Your pup, level ${lv}">',
'<span class="tbr"><a class="icon-btn gear" href="#settings" aria-label="Settings"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg></a><a class="me" href="#pup" aria-label="Your pup, level ${lv}">')
rep('<span class="av">${pupSVG(petCfg(),{mini:true,still:true})}</span></a></header>','<span class="av">${pupSVG(petCfg(),{mini:true,still:true})}</span></a></span></header>')

# --- You segments on Pup and Progress ---
seg="const youSeg=t=>`<div class=\"yseg\" role=\"tablist\"><a href=\"#progress\" role=\"tab\" aria-selected=\"${t==='progress'}\" class=\"${t==='progress'?'on':''}\">Progress</a><a href=\"#pup\" role=\"tab\" aria-selected=\"${t==='pup'}\" class=\"${t==='pup'?'on':''}\">Pup &amp; gear${newIds().length?'<i class=\"ndot\"></i>':''}</a></div>`;\n"
rep("function vPup(){",seg+"function vPup(){")
rep("  let h=header(esc(pet.name),esc(BREEDS[pet.breed].n)+' · '+stgName(pet.breed,st)+' · Level '+lv,false);",
    "  let h=header(esc(pet.name),esc(BREEDS[pet.breed].n)+' · '+stgName(pet.breed,st)+' · Level '+lv,false)+youSeg('pup');")
rep("  let h=header('Progress',RANKS[Math.min(lv-1,9)]+' · '+o.total.toLocaleString()+' XP',false);",
    "  let h=header('Progress',RANKS[Math.min(lv-1,9)]+' · '+o.total.toLocaleString()+' XP',false)+youSeg('progress');")

# --- remove outdated "Friends · Coming soon" from Pup ---
a=s.index("  h+=`<div class=\"sec\"><h2>Friends</h2><em>Coming soon</em></div>");b=s.index("\n",a)+1; s=s[:a]+s[b:]

# --- achievements: one place. Wardrobe shows what earns each item; Progress links there ---
rep("const reqText=it=>it.req.lvl?(it.req.lvl===1?'Starter gear':'Reach level '+it.req.lvl):'Earn “'+it.req.ach+'”';",
    "const reqText=it=>{if(it.req.lvl)return it.req.lvl===1?'Starter gear':'Reach level '+it.req.lvl;const a=ACH.find(x=>x.n===it.req.ach);return a?a.d:'Earn “'+it.req.ach+'”'};")
a=s.index("  h+=`<div class=\"sec\"><h2>Achievements</h2>");b=s.index("\n",a)+1
s=s[:a]+"  h+=`<a class=\"sline\" href=\"#pup\" style=\"margin-top:24px\"><span><b>Gear and achievements</b><small>${un.length} of ${ITEMS.length} unlocked · see what earns the rest</small></span><i aria-hidden=\"true\">›</i></a>`;\n"+s[b:]

# --- CSS ---
css=r'''
.tbr{display:flex;align-items:center;gap:8px}
.icon-btn.gear{text-decoration:none;color:var(--ink)}.icon-btn.gear svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.yseg{display:flex;gap:4px;padding:4px;margin:14px 0 4px;border-radius:999px;background:rgba(17,17,17,.06)}
.yseg a{position:relative;flex:1;text-align:center;padding:10px 0;border-radius:999px;font-weight:600;font-size:15px;color:var(--mute);text-decoration:none;transition:background .25s,color .25s}
.yseg a.on{background:#fff;color:var(--ink);box-shadow:0 2px 8px rgba(0,0,0,.08)}
.yseg .ndot{position:absolute;top:8px;margin-left:4px;width:8px;height:8px;border-radius:50%;background:#ff5a1f}
'''
i=s.index('</style>'); s=s[:i]+css+s[i:]
open(p,'w').write(s); print('ok')
# follow-up: stats3 2x2, yseg spacing (applied inline)
