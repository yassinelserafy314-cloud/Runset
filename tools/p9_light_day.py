import pathlib,sys,re
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html');s=p.read_text()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
rep("const weekCfg=w=>{const W=S.cfg.weeks;return W[Math.min(Math.max(w,0),W.length-1)]};",
    "const weekCfg=(w,date)=>{const W=S.cfg.weeks,b=W[Math.min(Math.max(w,0),W.length-1)];if(date&&((S.cfg.overrides||{})[date]||{}).light&&!b.deload)return{...b,deload:true,light:true,rir:Math.min(5,(+b.rir||2)+1)};return b};")
rep("const setsFor=(ex,w)=>weekCfg(w).deload?","const setsFor=(ex,w,date)=>weekCfg(w,date).deload?")
# suggest()
rep("const wc=weekCfg(w),u=unit==='sec'?' sec':'';","const wc=weekCfg(w,date),u=unit==='sec'?' sec':'';const LW=wc.light?'Low recovery today':'Lighter week';")
rep("out.note=wc.deload?'Lighter week: same as last time'","out.note=wc.deload?LW+': same as last time'")
rep("out.note='Lighter week: same weight, one set fewer'","out.note=LW+': same weight, one set fewer'")
# gym preview + session: pass the date through
a=s.index('function gymPreview(date,s,w){');b=s.index('function',s.index('exs.forEach(ex=>{',a)+20)
seg=s[a:b]
seg=seg.replace('setsFor(ex,w)','setsFor(ex,w,date)')
seg=seg.replace("${weekCfg(w).deload?' · one set fewer this week':''}","${weekCfg(w,date).light?' · one set fewer today (low recovery)':weekCfg(w,date).deload?' · one set fewer this week':''}")
seg=seg.replace("${weekCfg(w).deload?'lighter week':'leave '+weekCfg(w).rir+' reps in reserve'}","${weekCfg(w,date).light?'lighter today (low recovery) · leave '+weekCfg(w,date).rir+' in reserve':weekCfg(w).deload?'lighter week':'leave '+weekCfg(w).rir+' reps in reserve'}")
seg=seg.replace("Leave ${weekCfg(w).rir} reps in reserve","Leave ${weekCfg(w,date).rir} reps in reserve")
s=s[:a]+seg+s[b:]
print('light refs',s.count('weekCfg(w,date)'))
p.write_text(s)
