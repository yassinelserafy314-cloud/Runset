p='index.html';s=open(p).read()
n0=s.index("function vProgress(){");n1=s.index("\n}\n",n0)+3
L=s[n0:n1].split('\n')  # L[0]..L[23]='}' , L[24]=''
g=lambda i:L[i-1]+'\n'
new=g(1)+g(2)+g(3)+g(4)
new+="""  const tot=o.n.gym+o.n.run+o.n.sport;
  if(!tot){h+=`<div class="card"><h3>Your progress starts with your first session</h3><p class="mute" style="margin-top:6px">After it, this page shows what changed each week: sessions, sets, distance and new records, plus which muscles you trained.</p></div><a class="sline" href="#pup" style="margin-top:16px"><span><b>Gear and achievements</b><small>${un.length} of ${ITEMS.length} unlocked · see what earns the rest</small></span><i aria-hidden="true">›</i></a>`;app.innerHTML=h;return}
  h+=weekSumHTML(o,c);
  h+=`<div class="stats2" style="margin-top:8px"><div><div class="num">${o.streak}</div><span>Week streak · best ${o.bestStreak}</span></div><div><div class="num">${sessionStreak().cur}</div><span>Session streak · best ${sessionStreak().best}</span></div></div>`;
"""
new+=g(14)+g(12)+g(13)+g(15)+g(16)+g(17)+g(7)+g(8)+g(9)+g(10)+g(11)
new+="  h+=`<details class=\"more\"><summary>More stats</summary>`;\n"+g(6)+g(18)+g(19)+g(20)+g(21)+"  h+=`<p class=\"mute\" style=\"font-size:13px;margin:12px 2px 0\">${tot} sessions in total · ${o.total.toLocaleString()} XP</p></details>`;\n"
new+=g(22)+g(23)+"}\n"
helper=r'''function weekSumHTML(o,c){
  const cur=Math.max(wk(today()),0),sum=w=>{const st=addD(c.start,7*w),en=addD(st,7);let sets=0,km=0;
    for(let i=0;i<7;i++){const l=L(addD(st,i));if(l.gym&&l.gym.done!==false&&l.gym.sets)Object.values(l.gym.sets).forEach(a=>(a||[]).forEach(x=>{if(x&&x.done)sets++}));if(l.run&&l.run.done)km+=+l.run.km||0}
    const W=o.weeks[w]||{};return{ses:W.done||0,pl:W.planned||0,sets,km:Math.round(km*10)/10,prs:o.prs.filter(p=>p.date>=st&&p.date<en).length}};
  const a=sum(cur),b=cur>0?sum(cur-1):null;
  const d=(k,u)=>{if(!b)return'';const x=Math.round((a[k]-b[k])*10)/10;return x>0?`<i class="up">▲ ${x}${u||''}</i>`:x<0?`<i class="dn">▼ ${-x}${u||''}</i>`:'<i>same</i>'};
  const tile=(v,lab,k,u)=>`<div><b class="num">${v}</b><span>${lab}</span>${d(k,u)}</div>`;
  return`<div class="sec"><h2>This week</h2><em>${b?'vs last week':'week 1'}</em></div><div class="card wsum">${tile(a.ses+(a.pl?'<small>/'+a.pl+'</small>':''),'sessions','ses')}${tile(a.sets,'sets','sets')}${tile(a.km,'km run','km',' km')}${tile(a.prs,a.prs===1?'new record':'new records','prs')}</div>`}
'''
s=s[:n0]+helper+new+s[n1:]
# last time: clearer
o="const lastTxt=last?'Last time: '+last.sets.map("
assert s.count(o)==1
s=s.replace(o,"const lastTxt=last?'Last time ('+shortDay(last.date)+'): '+last.sets.map(")
css='''.wsum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;padding:16px 12px}
.wsum>div{text-align:center;min-width:0}.wsum b{display:block;font-size:26px;line-height:1.1}.wsum b small{font-size:14px;color:var(--mute);font-weight:600}
.wsum span{display:block;font-size:12px;color:var(--mute);margin-top:2px}.wsum i{display:block;font-style:normal;font-size:12px;font-weight:600;margin-top:4px;color:var(--mute)}
.wsum i.up{color:#3d8b1f}.wsum i.dn{color:#c8331f}
details.more{margin-top:24px}details.more>summary{font-weight:700;font-size:17px;padding:6px 2px}
'''
i=s.index('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
