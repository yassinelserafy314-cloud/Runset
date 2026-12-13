"""Patch 2: builder, friends, steady runs, stats publishing."""
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent
P = R / 'index.html'
s = P.read_text()

def sw(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit(f'{c} matches (want {n}) for: {old[:90]!r}')
    s = s.replace(old, new)

css = (R / 'src/builder.css').read_text()
sw("@keyframes hop{", css + "\n@keyframes hop{")

js = (R / 'src/builder.js').read_text() + '\n' + (R / 'src/friends.js').read_text()
sw("/* ---------- events ---------- */", js + "\n/* ---------- events ---------- */")

# views
sw("else if(S.view==='pup')vPup();else vToday();", "else if(S.view==='pup')vPup();else if(S.view==='build')vBuild();else if(S.view==='friends')vFriends();else vToday();\n  pushStats();")
sw("S.view=['week','progress','settings','pup'].includes(v)?v:'today';", "S.view=['week','progress','settings','pup','build','friends'].includes(v)?v:'today';if(S.view==='build'&&!S.bdDirty)S.bd=null;if(S.view==='friends')FR.at=0;")
sw("a.dataset.t===S.view;", "a.dataset.t===(S.view==='build'?'week':S.view);")

# tab
sw('<a href="#progress" data-t="progress">', '<a href="#friends" data-t="friends"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.2"/><path d="M3 19.5c.6-3.2 3-5 6-5s5.4 1.8 6 5"/><circle cx="17" cy="9" r="2.6"/><path d="M16 14.6c2.6-.2 4.5 1.4 5 4.4"/></svg>Friends<span class="dot"></span></a>\n<a href="#progress" data-t="progress">')

# empty states
sw("if(S.cfgState==='none')return'<div class=\"banner\">No program loaded yet. Ask Claude in chat to load your training block.</div>';",
   "if(S.cfgState==='none')return'<div class=\"card\"><h3>Welcome to Runset</h3><p class=\"mute\" style=\"margin:6px 0 14px\">Build your week: gym sessions, runs and any sports you play. Or ask your Claude to write a plan for you through the Runset connector.</p><a class=\"btn full\" href=\"#build\">Build my program</a></div>';")
sw("return'<div class=\"banner\">This page needs to be opened from Claude to save and load your training.</div>';",
   "return'<div class=\"banner\">Can’t reach your account right now. Check your connection and reopen the app.</div>';")

# settings program card
sw("<p class=\"mute\" style=\"font-size:14px;margin-top:8px\">Exercises, run plans and goals are written by Claude. To change them, ask in chat.</p></div>`;",
   "<a class=\"btn ghost sm full\" style=\"margin-top:8px\" href=\"#build\">Edit program</a></div>`;")
# plan footer
sw("<p class=\"mute\" style=\"font-size:14px;margin-top:12px\">Your program is written by Claude. To change exercises, days or goals, ask in chat.</p></div>`;",
   "<a class=\"btn ghost sm full\" style=\"margin-top:12px\" href=\"#build\">Edit program</a></div>`;")
sw("<a href=\"#settings\">Times &amp; days</a>", "<a href=\"#build\">Edit</a>")

# steady runs
sw("  return c.runs[Math.min(Math.max(w,0),c.runs.length-1)];\n}",
   "  const r=c.runs[Math.min(Math.max(w,0),c.runs.length-1)];\n  return r.steady?{...r,reps:1,run:(+r.min||20)*60,walk:0}:r;\n}")
sw("  for(let i=0;i<r.reps;i++){p.push({l:'Run',s:r.run,hi:1});p.push({l:i===r.reps-1?'Cool-down walk':'Walk',s:r.walk})}\n  return p;",
   "  for(let i=0;i<r.reps;i++){p.push({l:r.steady?'Steady run':'Run',s:r.run,hi:1});if(r.walk>0)p.push({l:i===r.reps-1?'Cool-down walk':'Walk',s:r.walk})}\n  return p.filter(x=>x.s>0);")
sw("const desc=r.boss?esc(r.text):`${r.reps} × (run ${mmss(r.run)}, walk ${mmss(r.walk)}) after a 5 min brisk walk · about ${Math.round(total/60)} min · conversational pace`;",
   "const desc=r.boss?esc(r.text):r.steady?`${r.min} min steady run${r.warm?' after a '+Math.round(r.warm/60)+' min brisk walk':''} · about ${Math.round(total/60)} min · conversational pace`:`${r.reps} × (run ${mmss(r.run)}, walk ${mmss(r.walk)}) after a ${Math.round((r.warm||300)/60)} min brisk walk · about ${Math.round(total/60)} min · conversational pace`;")
sw("const title=r.boss?esc(r.title):'Run / walk';", "const title=r.boss?esc(r.title):r.steady?'Steady run':'Run / walk';")
sw("if(p.k==='run'){const r=runFor(date);return r.boss?r.title:'Run / walk · '+r.reps+' × '+mmss(r.run)}",
   "if(p.k==='run'){const r=runFor(date);return r.boss?r.title:r.steady?'Steady run · '+r.min+' min':'Run / walk · '+r.reps+' × '+mmss(r.run)}")
sw("<td>${r.reps} × ${mmss(r.run)} / ${mmss(r.walk)}${", "<td>${r.steady?r.min+' min steady':r.reps+' × '+mmss(r.run)+' / '+mmss(r.walk)}${")

# cheers banner on Today
sw("  const weekNote=!before&&weekCfg(w).note;",
   "  if(isToday){loadFriends(false);const uc=FR.cheers.filter(x=>!x.seen);if(uc.length)h+=`<a class=\"banner\" href=\"#friends\" style=\"display:block;text-decoration:none\">👏 <b>${esc(nameOf(uc[0].from_user))}</b>${uc.length>1?' and '+(uc.length-1)+' more':''} cheered you on. Tap to see.</a>`}\n  const weekNote=!before&&weekCfg(w).note;")

# accept invite after logs load
sw("if(!q.metadata.fromCache&&!S.logsReady){S.logsReady=true;", "if(!q.metadata.fromCache&&!S.logsReady){S.logsReady=true;acceptPendingInvite();")

# friends tab badge
sw("if(tab)tab.classList.toggle('badge',newIds().length>0);", "if(tab)tab.classList.toggle('badge',newIds().length>0);\n  const ft=document.querySelector('nav.tabs a[data-t=\"friends\"]');if(ft)ft.classList.toggle('badge',FR.cheers.some(x=>!x.seen)||FR.reqIn.length>0);")

# description
sw("planning and logging gym workouts, outdoor runs and tennis sessions.", "planning and logging gym workouts, runs and your own sports, with friends.")

P.write_text(s)
print('ok', len(s))
