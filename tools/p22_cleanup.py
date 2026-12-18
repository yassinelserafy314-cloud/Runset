p='index.html';s=open(p).read()
def rep(o,n,cnt=1):
    global s
    assert s.count(o)==cnt,(s.count(o),o[:90]); s=s.replace(o,n)

# 1. one primary button style: lime
rep(".btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;background:#111;color:#fff;border-radius:999px;padding:0 20px;min-height:50px;font-weight:600;text-decoration:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 8px 18px -10px rgba(0,0,0,.55)}",
".btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;background:linear-gradient(180deg,var(--lime2),var(--lime));color:#111;border-radius:999px;padding:0 20px;min-height:50px;font-weight:600;text-decoration:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 8px 16px -10px rgba(110,140,0,.8)}")

# 2. Plan: drop the week list that repeats the calendar
a=s.index("  h+=`<div class=\"sec\"><h2>Week ${w+1}</h2>");b=s.index("  h+='</div>';\n",a)+len("  h+='</div>';\n");s=s[:a]+s[b:]

# 3. Settings: grouped and shorter
n=s.index("function acctHTML(){");e=s.index("\n",n)+1
s=s[:n]+r'''const WHOOP_ROWS=`<div class="srow"><div><b>Whoop</b><small id="whoopst">Recovery, strain and sleep from your Whoop</small></div><button class="btn ghost sm" data-rs="whoop" id="whoopbtn">Connect</button></div><div class="srow" id="whooprow2" style="display:none"><div><small>Syncs every hour</small></div><div class="row" style="flex-wrap:nowrap"><button class="btn ghost sm" data-rs="whoopsync">Sync now</button><button class="lnk" style="color:var(--red)" data-rs="whoopoff">Disconnect</button></div></div>`;
function acctHTML(){return `<div class="sec"><h2>Account</h2></div><div class="card"><div class="srow"><div><b>Signed in</b><small>${esc(RS.email())}</small></div><button class="btn ghost sm" data-rs="signout">Sign out</button></div><div class="srow"><div><b>Notifications</b><small id="pushst">Messages, nudges, cheers and requests on this phone</small></div><button class="btn ghost sm" data-rs="push" id="pushbtn">Turn on</button></div></div>`+(S.cfg?'':`<div class="sec"><h2>Connections</h2></div><div class="card">${WHOOP_ROWS}</div>`)}
function advHTML(){return`<div class="srow"><div><b>Claude connector</b><small>Let your own Claude read and edit your plan. In Claude: Settings → Connectors → Add custom connector, then paste this address.</small></div><button class="btn ghost sm" data-rs="copymcp">Copy</button></div><div class="srow"><div><b>Connected apps</b><small id="grants">Apps you’ve allowed into your Runset account</small></div><button class="btn ghost sm" data-rs="grants">Show</button></div>`}
'''+s[e:]
rep("  if(SY.state==='off')return'Syncing works when Runset is opened from Claude.';",
    "  if(SY.state==='off')return'Runs from Apple Health are added automatically when your account is linked through athletedata. Full Apple Health support comes with the iPhone app.';")

n=s.index("function vSettings(){");e=s.index("\n  app.innerHTML=h;\n}\n",n)
body=s[n:e].split('\n')
def line(prefix):
    for x in body:
        if x.startswith(prefix):return x
    raise Exception(prefix)
prof=line("  h+=`<div class=\"sec\"><h2>Profile</h2>")
times=line("  h+=`<div class=\"sec\"><h2>Session times</h2>")
sports=line("  h+=`<div class=\"sec\"><h2>Sports</h2>")
water=line("  h+=`<div class=\"sec\"><h2>Water</h2>")
today_=line("  h+=`<div class=\"sec\"><h2>Today screen</h2>")
habits=line("  h+=`<div class=\"sec\"><h2>Habits</h2>")
timer=line("  h+=`<div class=\"sec\"><h2>Workout timer</h2>")
ai=line("  h+=`<div class=\"sec\"><h2>AI coach</h2>")
conn=line("  h+=`<div class=\"sec\"><h2>Connections</h2>")
data=line("  h+=`<div class=\"sec\"><h2>Your data</h2>")
prog=line("  h+=`<div class=\"sec\"><h2>Program</h2>")
foot=line("  h+=`<p class=\"mute\" style=\"text-align:center")
# new Connections: Whoop rows + Apple Health
appleRow=conn[conn.index('<div class="srow"><div><b>Apple Health runs</b>'):conn.index('<div class="srow"><div><b>Whoop</b>')]
conn2="  h+=`<div class=\"sec\"><h2>Connections</h2></div><div class=\"card\">${WHOOP_ROWS}"+appleRow+"</div>`;"
# Your data -> inside Advanced card (strip its own heading/card wrapper)
dataRow=data[data.index('<div class="srow">'):data.rindex('</div>`;')]
grp=lambda t,sub,inner:f"  h+=`<details class=\"sgrp\"><summary><span>{t}<small>{sub}</small></span></summary>`;\n{inner}\n  h+=`</details>`;"
head="\n".join(body[:4])
newbody=head+"\n"+"\n".join([prof,ai,conn2,"  h+=acctHTML();",
  grp('Training','Session times, sports, program, workout timer',"\n".join([times,sports,prog,timer])),
  grp('Today screen','What shows on Today, habits, water',"\n".join([today_,habits,water])),
  grp('Advanced','Claude connector, connected apps, backup',"  h+=`<div class=\"card\" style=\"margin-top:10px\">${advHTML()}"+dataRow+"</div>`;"),
  foot])
assert body[3].startswith("  let h=header("),body[3]
s=s[:n]+newbody+s[e:]
css='''details.sgrp{margin-top:14px;border-radius:22px;background:rgba(255,255,255,.45);border:1px solid var(--gb);padding:4px 16px 12px}
details.sgrp>summary{padding:12px 0 6px;min-height:52px}details.sgrp>summary span{display:block;font-size:17px;font-weight:700}details.sgrp>summary small{display:block;font-size:13px;color:var(--mute);font-weight:500;margin-top:2px}
details.sgrp:not([open]){padding-bottom:4px}details.sgrp .sec:first-child{margin-top:8px}
'''
i=s.index('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s)

p='src/rs.js';t=open(p).read()
o="#rsAuth .go{background:#111;color:#fff}"
assert t.count(o)==1;t=t.replace(o,"#rsAuth .go{background:linear-gradient(180deg,#e2ff6a,#c8ee27);color:#111}")
open(p,'w').write(t);print('ok')
