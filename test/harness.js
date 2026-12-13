// Fake window.claude db for local screenshots
window.__FX = {
  program: {"block":1,"boss":{"day":4,"run":1200,"text":"After a 5 min walk, run 20 minutes easy.","title":"Boss fight: 20-minute run","week":4},
  "coach":"Sunday is run-only plus a quick gym check, no lifting yet. Your first gym session is Tuesday (Gym A, full body).",
  "desk":["Chin tucks, 10","Wall chest stretch, 30 sec each side","Upper back opener, 8 reps"],
  "gymDays":{"0":"A","2":"B","4":"C"},
  "habits":[{"id":"nosnooze","name":"Up with no snooze"},{"id":"water","name":"3 L water"},{"id":"protein","name":"Protein every meal"},{"id":"sleep","name":"7+ h sleep"}],
  "overrides":{"2026-12-13":{"gym":null,"tasks":[{"id":"gym-check","short":"Gym check","text":"Clear the space and look over the equipment. Then send Claude your dumbbell range.","time":"After your run","title":"Gym check (no workout)"}]},"2026-12-15":{"gym":"A"}},
  "runDays":[0,4],"runs":[{"reps":6,"run":60,"walk":120,"warm":300},{"reps":6,"run":120,"walk":90,"warm":300},{"reps":5,"run":180,"walk":90,"warm":300},{"reps":3,"run":300,"walk":120,"warm":300}],
  "sessions":{
   "A":{"name":"Gym A · Full body","short":"Gym A","length":"50–55 min","focus":"Full body: legs, chest, back and core","exercises":[
    {"cue":"One dumbbell held at your chest. Sit between your heels, chest tall.","fields":["kg","reps"],"id":"goblet-squat","muscles":["quads","glutes","core"],"name":"Goblet squat","rest":90,"sets":3,"target":"10","targets":"Quads and glutes"},
    {"cue":"Bench at 30°. Elbows about 45° from your body.","fields":["kg","reps"],"id":"incline-db-press","muscles":["chest","shoulders","triceps"],"name":"Incline dumbbell press","rest":90,"sets":3,"target":"10","targets":"Upper chest, front shoulders, triceps"},
    {"cue":"Hand and knee on the bench.","fields":["kg","reps"],"id":"db-row","muscles":["lats","upperback","biceps"],"name":"One-arm dumbbell row","rest":75,"sets":3,"target":"10 each side","targets":"Lats and upper back, biceps"},
    {"cue":"Heavy dumbbell in each hand.","fields":["kg","sec"],"id":"farmer","muscles":["forearms","upperback","core"],"name":"Farmer carry","rest":60,"sets":3,"target":"40 sec","targets":"Grip, traps and core"}]},
   "B":{"name":"Gym B · Upper + posture","short":"Gym B","length":"50–55 min","focus":"Upper body","exercises":[{"cue":"x","fields":["reps"],"id":"pushup","muscles":["chest"],"name":"Push-ups","rest":75,"sets":3,"target":"max minus 2","targets":"Chest"}]},
   "C":{"name":"Gym C · Lower + core","short":"Gym C","length":"50–55 min","focus":"Lower body","exercises":[{"cue":"x","fields":["kg","reps"],"id":"kb-swing","muscles":["glutes"],"name":"Kettlebell swing","rest":60,"sets":3,"target":"10","targets":"Glutes"}]}},
  "start":"2026-12-13","tennisDays":[1,3,6],"times":{"gym":"7:30 · home gym","run":"7:00","tennis":"7:00"},
  "warmup":["Brisk walk, 3 min","Band pull-aparts, 2 × 15"],
  "weeks":[{"note":"Gym starts Tuesday with Gym A. Find your working weights.","rir":3},{"note":"Same weights.","rir":3},{"note":"Add a little weight.","rir":2},{"deload":true,"note":"Lighter week.","rir":3}]},
  settings: null,
  logs: {"2026-12-13":{"check":{"energy":2,"shoulder":3,"sleep":5.5,"sore":1},"date":"2026-12-13","habits":{"nosnooze":true},"run":{"ah":{"id":"X","km":2.5,"min":25},"done":true,"km":2.5,"min":25,"rpe":5,"ts":1797142697117},"water":1}}
};
(function(){
  const FX=window.__FX;
  const snap=(v)=>({exists:v!=null,data:()=>JSON.parse(JSON.stringify(v)),metadata:{fromCache:false}});
  const db={
    doc:(p)=>({onSnapshot:(cb)=>{setTimeout(()=>cb(snap(p==='config/program'?FX.program:FX.settings)),30);return()=>{}},set:(v)=>{if(p==='config/settings')FX.settings=v;return Promise.resolve()}}),
    collection:()=>({onSnapshot:(cb)=>{setTimeout(()=>cb({docs:Object.entries(FX.logs).map(([id,d])=>({id,data:()=>d})),metadata:{fromCache:false}}),40);return()=>{}}})
  };
  window.claude={use:async(k)=>k==='db'?db:null};
})();
