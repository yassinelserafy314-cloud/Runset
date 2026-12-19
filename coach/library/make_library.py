# Runset exercise library. Edit here, then run: python3 coach/library/make_library.py
# Fields: id | name | pattern | equipment needed (any one set listed with "|" between options, "+" joins items needed together)
#         | level 1-3 | muscles | flags (s = shoulder-friendly, k = knee-friendly, b = easy on the lower back, u = one side at a time) | cue
import json, os

PATTERNS = {
 'squat': 'Squat (knee-dominant, both legs)', 'hinge': 'Hip hinge (deadlift family)', 'lunge': 'Single-leg / lunge',
 'glute': 'Glute bridge and hip thrust', 'hamcurl': 'Hamstring curl', 'quadiso': 'Knee extension', 'calf': 'Calves',
 'hpush': 'Horizontal push (chest)', 'vpush': 'Vertical push (overhead)', 'hpull': 'Horizontal pull (rows)', 'vpull': 'Vertical pull',
 'fly': 'Chest fly', 'latraise': 'Side delts', 'reardelt': 'Rear delts and upper back', 'cuff': 'Shoulder health (rotator cuff, scapula)',
 'biceps': 'Biceps', 'triceps': 'Triceps', 'antiext': 'Core: anti-extension', 'antirot': 'Core: anti-rotation', 'antilat': 'Core: side (anti-lateral flexion)',
 'flex': 'Core: flexion and hip flexors', 'carry': 'Loaded carry', 'power': 'Power and jumps', 'adductor': 'Inner thigh', 'abductor': 'Outer hip',
}
EQUIP = {'bw': 'bodyweight', 'db': 'dumbbells', 'kb': 'kettlebell', 'bb': 'barbell and rack', 'cable': 'cable machine', 'machine': 'gym machine',
         'band': 'resistance band', 'bench': 'bench', 'bar': 'pull-up bar', 'rings': 'rings or suspension trainer', 'box': 'box or step',
         'landmine': 'landmine (barbell in a corner)', 'ball': 'stability ball', 'wheel': 'ab wheel', 'sled': 'sled', 'mb': 'medicine ball'}

L = """
goblet-squat|Goblet squat|squat|db|kb|1|quads,glutes,core|kb|Hold the weight at your chest, sit between your heels, knees track over toes.
bw-squat|Bodyweight squat|squat|bw|1|quads,glutes|kb|Sit back and down to a comfortable depth, chest up, whole foot on the floor.
box-squat|Box squat|squat|box|box+db|1|quads,glutes|kb|Sit back to touch the box lightly, then stand without rocking.
db-front-squat|Dumbbell front squat|squat|db|2|quads,glutes,core|k|Dumbbells on the shoulders, elbows high, squat between your heels.
bb-back-squat|Barbell back squat|squat|bb|2|quads,glutes,lowerback|k|Bar on the upper back, brace, sit down between your heels, drive up through mid-foot.
bb-front-squat|Barbell front squat|squat|bb|3|quads,glutes,core|k|Bar on the front of the shoulders, elbows high, stay upright.
heel-elevated-squat|Heel-elevated goblet squat|squat|db|db+box|1|quads|b|Heels on a plate or wedge, sit straight down, knees forward.
leg-press|Leg press|squat|machine|1|quads,glutes|bk|Feet shoulder-width, lower until the hips stay down, press without locking the knees.
hack-squat|Hack squat|squat|machine|2|quads,glutes|b|Back flat on the pad, lower under control, drive through the whole foot.
belt-squat|Belt squat|squat|machine|2|quads,glutes|b|Load hangs from the hips, squat upright with no load on the spine.
wall-sit|Wall sit|squat|bw|1|quads|bk|Back flat on the wall, thighs about parallel, hold and breathe.
spanish-squat|Spanish squat|squat|band|1|quads|k|Band behind the knees, sit back against its pull, shins vertical.
db-rdl|Dumbbell Romanian deadlift|hinge|db|1|hamstrings,glutes,lowerback|k|Soft knees, push the hips back, weights close to the legs, stop when the hamstrings stretch.
bb-rdl|Barbell Romanian deadlift|hinge|bb|2|hamstrings,glutes,lowerback|k|Bar close to the legs, hips back, flat back, stand by squeezing the glutes.
sl-rdl|Single-leg Romanian deadlift|hinge|db|kb|bw|2|hamstrings,glutes,core|kbu|Hinge on one leg, the back leg goes back as the chest goes down, hips square.
kb-deadlift|Kettlebell deadlift|hinge|kb|db|1|glutes,hamstrings,quads|k|Bell between the feet, hips back, flat back, stand tall.
trap-bar-deadlift|Trap bar deadlift|hinge|machine|bb|2|glutes,quads,hamstrings,lowerback|k|Stand in the middle, chest up, push the floor away.
bb-deadlift|Barbell deadlift|hinge|bb|3|glutes,hamstrings,lowerback,upperback|k|Bar over mid-foot, brace, pull the slack out, push the floor away.
good-morning|Good morning|hinge|bb|band|3|hamstrings,lowerback|k|Bar on the upper back, soft knees, hips back with a flat back.
back-extension|45-degree back extension|hinge|machine|bw|1|glutes,hamstrings,lowerback|k|Hinge at the hips over the pad, rise until the body is straight, no arching.
cable-pull-through|Cable pull-through|hinge|cable|band|1|glutes,hamstrings|kb|Face away, hinge back, snap the hips forward, squeeze the glutes.
kb-swing|Kettlebell swing|power|kb|2|glutes,hamstrings,core|k|Hike the bell back, snap the hips, let it float to chest height.
db-swing|Dumbbell swing|power|db|2|glutes,hamstrings,core|k|Hold one end, hinge and snap the hips like a kettlebell swing.
rfess|Rear-foot elevated split squat|lunge|db|bw|bench+db|2|quads,glutes|bu|Back foot on a bench, drop straight down, front knee over the foot.
split-squat|Split squat|lunge|bw|db|1|quads,glutes|bu|Staggered stance, lower the back knee straight down, push through the front foot.
reverse-lunge|Reverse lunge|lunge|bw|db|1|quads,glutes|kbu|Step back, both knees bend to about 90 degrees, push back up through the front foot.
walking-lunge|Walking lunge|lunge|bw|db|2|quads,glutes|bu|Long steps, back knee close to the floor, stay tall.
forward-lunge|Forward lunge|lunge|bw|db|2|quads,glutes|bu|Step forward, drop the back knee, push back to the start.
lateral-lunge|Lateral lunge|lunge|bw|db|1|quads,glutes|bu|Step wide, sit into one hip, the other leg stays straight.
step-up|Dumbbell step-up|lunge|box+db|box|1|quads,glutes|kbu|Whole foot on the box, drive up through the heel, control the way down.
lateral-step-up|Lateral step-up|lunge|box|1|quads,glutes|kbu|Stand side-on to the step, press up through the top leg only.
curtsy-lunge|Curtsy lunge|lunge|bw|db|2|glutes,quads|bu|Step back and across, hips square, lower under control.
pistol-box|Box pistol squat|lunge|box|3|quads,glutes|bu|On one leg, sit back to the box with the other leg forward.
cossack-squat|Cossack squat|lunge|bw|kb|2|quads,glutes|bu|Wide stance, sit into one side, the straight leg's toes point up.
hip-thrust|Barbell hip thrust|glute|bb+bench|db+bench|1|glutes,hamstrings|kb|Upper back on the bench, chin tucked, drive the hips up and squeeze for a second.
db-hip-thrust|Dumbbell hip thrust|glute|db+bench|1|glutes|kb|Weight on the hips, back on the bench, push up until the body is flat.
glute-bridge|Glute bridge|glute|bw|db|1|glutes,hamstrings|kb|Lie on your back, feet flat, push through the heels and squeeze.
sl-glute-bridge|Single-leg glute bridge|glute|bw|1|glutes,hamstrings|kbu|One foot down, one knee up, lift the hips level.
sl-hip-thrust|Single-leg hip thrust|glute|bench|2|glutes,hamstrings|kbu|Back on the bench, one leg working, hips stay level.
frog-pump|Frog pump|glute|bw|db|1|glutes|kb|Soles together, knees out, short powerful hip lifts.
db-leg-curl|Prone dumbbell leg curl|hamcurl|db+bench|2|hamstrings|kb|Lie face down, dumbbell between the feet, curl slowly.
leg-curl|Lying or seated leg curl|hamcurl|machine|1|hamstrings|kb|Hips down on the pad, curl fully, lower slowly.
slider-curl|Slider hamstring curl|hamcurl|bw|2|hamstrings,glutes|kb|Hips up, slide the heels in and out without dropping the hips.
ball-curl|Stability ball hamstring curl|hamcurl|ball|2|hamstrings,glutes|kb|Heels on the ball, lift the hips, roll the ball in and out.
nordic-curl|Nordic curl (assisted)|hamcurl|bw|band|3|hamstrings|b|Kneel with the feet anchored, lower forward as slowly as you can.
leg-extension|Leg extension|quadiso|machine|1|quads|b|Knee lined up with the pivot, lift to straight, lower slowly.
reverse-nordic|Reverse Nordic|quadiso|bw|2|quads|b|Kneel tall, lean back in a straight line from knees to head, return.
calf-raise|Standing calf raise|calf|bw|db|machine|1|calves|kb|Full stretch at the bottom, pause at the top.
sl-calf-raise|Single-leg calf raise|calf|bw|db|1|calves|kbu|On one foot on a step, all the way down and all the way up.
seated-calf|Seated calf raise|calf|machine|db+bench|1|calves|kb|Knees bent, weight on the thighs, full range.
tibialis-raise|Tibialis raise|calf|bw|1|calves|kb|Back on a wall, heels forward, lift the toes up hard.
pushup|Push-up|hpush|bw|1|chest,triceps,shoulders,core|bk|Body in a straight line, elbows about 45 degrees, chest to the floor.
incline-pushup|Incline push-up|hpush|bw|box|1|chest,triceps|bk|Hands on a bench or step, straight body, lower the chest to the edge.
knee-pushup|Knee push-up|hpush|bw|1|chest,triceps|bk|Knees down, straight line from knees to head.
db-bench|Dumbbell bench press|hpush|db+bench|1|chest,triceps,shoulders|bk|Shoulder blades back and down, lower to the chest, press up and slightly in.
neutral-db-bench|Neutral-grip dumbbell press|hpush|db+bench|1|chest,triceps|sbk|Palms facing each other, elbows close, press straight up.
incline-db-press|Incline dumbbell press|hpush|db+bench|1|chest,shoulders,triceps|bk|Bench at about 30 degrees, lower to the upper chest, press up.
db-floor-press|Dumbbell floor press|hpush|db|1|chest,triceps|sbk|Lie on the floor, elbows touch down softly, press up.
bb-bench|Barbell bench press|hpush|bb+bench|2|chest,triceps,shoulders|bk|Feet planted, shoulder blades pinched, bar to the lower chest.
incline-bb-bench|Incline barbell bench press|hpush|bb+bench|2|chest,shoulders,triceps|bk|Bench at about 30 degrees, bar to the upper chest.
machine-chest-press|Machine chest press|hpush|machine|1|chest,triceps|sbk|Handles at mid-chest, press without shrugging.
cable-chest-press|Standing cable chest press|hpush|cable|band|1|chest,triceps,core|bk|Staggered stance, press forward, ribs down.
landmine-press|Half-kneeling landmine press|vpush|landmine|1|shoulders,chest,triceps,core|sbk|Kneel on the same side as the bar, press up and forward, ribs down.
dips|Dips|hpush|machine|bar|2|chest,triceps|bk|Lean slightly forward, lower until the shoulders are level with the elbows.
db-shoulder-press|Seated dumbbell shoulder press|vpush|db+bench|1|shoulders,triceps|bk|Back supported, press up without arching, lower to the ears.
standing-db-press|Standing dumbbell shoulder press|vpush|db|2|shoulders,triceps,core|k|Squeeze the glutes, press overhead, ribs down.
arnold-press|Arnold press|vpush|db|2|shoulders,triceps|k|Start palms in, rotate as you press up.
bb-ohp|Barbell overhead press|vpush|bb|2|shoulders,triceps,core|k|Glutes tight, bar from the collarbone to overhead, head through at the top.
machine-shoulder-press|Machine shoulder press|vpush|machine|1|shoulders,triceps|bk|Handles at shoulder height, press up without arching.
pike-pushup|Pike push-up|vpush|bw|2|shoulders,triceps|bk|Hips high, lower the head towards the floor between the hands.
db-row|One-arm dumbbell row|hpull|db+bench|db|1|lats,upperback,biceps|sku|Hand and knee on the bench, pull the elbow to the hip, flat back.
cs-row|Chest-supported dumbbell row|hpull|db+bench|1|upperback,lats,reardelts|sbk|Chest on an incline bench, pull both elbows back and squeeze.
seated-cable-row|Seated cable row|hpull|cable|1|upperback,lats,biceps|sk|Tall chest, pull to the belly, shoulder blades back.
half-kneel-cable-row|Half-kneeling one-arm cable row|hpull|cable|band|1|lats,upperback,core|sbku|Tall posture, pull the elbow back without twisting.
bb-row|Barbell bent-over row|hpull|bb|2|upperback,lats,lowerback|sk|Hinge to about 45 degrees, pull the bar to the lower ribs.
ring-row|Ring or TRX row|hpull|rings|1|upperback,lats,biceps|sbk|Body straight, pull the chest to the hands, walk the feet forward to make it harder.
inverted-row|Inverted row|hpull|bb|bar|1|upperback,lats|sbk|Under a bar, body straight, pull the chest to the bar.
machine-row|Machine row|hpull|machine|1|upperback,lats|sbk|Chest on the pad, pull the handles back, pause.
band-row|Band row|hpull|band|1|upperback,lats|sbk|Anchor the band at chest height, pull the elbows back.
meadows-row|Landmine Meadows row|hpull|landmine|2|lats,upperback|sku|Stagger the stance, grab the end of the bar, row up and back.
lat-pulldown|Lat pulldown|vpull|cable|machine|1|lats,biceps,upperback|sbk|Lean back slightly, pull the bar to the upper chest, elbows down.
neutral-pulldown|Neutral-grip pulldown|vpull|cable|1|lats,biceps|sbk|Palms facing each other, pull to the chest, control the way up.
assisted-pullup|Band-assisted pull-up|vpull|bar+band|machine|1|lats,biceps,upperback|bk|Hang from the bar, band under the knees or feet, chest to the bar.
pullup|Pull-up|vpull|bar|3|lats,biceps,upperback|bk|Hang, pull the chest towards the bar, lower all the way.
chinup|Chin-up|vpull|bar|2|lats,biceps|bk|Palms facing you, pull the chin over the bar.
negative-pullup|Negative pull-up|vpull|bar|box|2|lats,biceps|bk|Jump or step to the top, lower yourself over 3-5 seconds.
sl-arm-pulldown|One-arm cable pulldown|vpull|cable|1|lats|sbku|Kneel, pull the elbow down to the side, stretch fully at the top.
straight-arm-pulldown|Straight-arm pulldown|vpull|cable|band|1|lats|sbk|Arms long, sweep the bar down to the thighs.
pullover|Dumbbell pullover|vpull|db+bench|2|lats,chest|bk|Arms nearly straight, lower behind the head only as far as comfortable.
db-fly|Dumbbell fly|fly|db+bench|1|chest|bk|Soft elbows, open wide until a chest stretch, hug back up.
cable-fly|Cable fly|fly|cable|1|chest|bk|Step forward, soft elbows, bring the hands together in front.
pec-deck|Pec deck|fly|machine|1|chest|bk|Elbows slightly bent, squeeze the handles together.
band-fly|Band chest fly|fly|band|1|chest|bk|Band behind you, arms open then close in front.
lateral-raise|Dumbbell lateral raise|latraise|db|1|shoulders|sbk|Slight lean forward, lift the arms out to shoulder height, lead with the elbows.
cable-lateral-raise|One-arm cable lateral raise|latraise|cable|1|shoulders|sbku|Cable from low, lift out to the side to shoulder height.
lean-lateral-raise|Leaning lateral raise|latraise|db|2|shoulders|sbku|Hold a post, lean away, raise the free arm to the side.
band-lateral-raise|Band lateral raise|latraise|band|1|shoulders|sbk|Stand on the band, raise the arms out to the side.
face-pull|Cable face pull|reardelt|cable|band|1|reardelts,upperback|sbk|Rope at face height, pull towards the eyes, elbows high and wide.
rear-delt-fly|Rear delt fly|reardelt|db|1|reardelts,upperback|sk|Hinge forward, arms out to the side with soft elbows.
reverse-pec-deck|Reverse pec deck|reardelt|machine|1|reardelts,upperback|sbk|Chest on the pad, open the arms back.
band-pull-apart|Band pull-apart|reardelt|band|1|reardelts,upperback|sbk|Arms straight in front, pull the band apart to the chest.
y-raise|Incline Y raise|reardelt|db+bench|1|upperback,reardelts|sbk|Chest on an incline bench, raise light weights up in a Y.
ext-rot|Cable external rotation|cuff|cable|band|1|reardelts|sbku|Elbow at your side on a towel, rotate the forearm out slowly.
side-lying-er|Side-lying external rotation|cuff|db|1|reardelts|sbku|Lie on your side, elbow on the hip, rotate the light weight up.
scap-pushup|Scapular push-up|cuff|bw|1|upperback,chest|sbk|Arms straight, let the chest sink between the shoulder blades, then push away.
wall-slide|Wall slide|cuff|bw|1|upperback,shoulders|sbk|Back and arms on the wall, slide the arms up and down.
prone-t|Prone T raise|cuff|bw|db+bench|1|upperback,reardelts|sbk|Face down, arms out in a T, lift with the thumbs up.
db-curl|Dumbbell curl|biceps|db|1|biceps,forearms|sbk|Elbows by your sides, curl without swinging.
hammer-curl|Hammer curl|biceps|db|1|biceps,forearms|sbk|Palms facing each other, curl up, lower slowly.
incline-curl|Incline dumbbell curl|biceps|db+bench|2|biceps|sbk|Lean back on an incline bench, arms hang, curl up.
cable-curl|Cable curl|biceps|cable|1|biceps|sbk|Stand tall, curl the bar to the chest.
bb-curl|Barbell curl|biceps|bb|1|biceps,forearms|sk|Elbows still, curl the bar up, no leaning back.
band-curl|Band curl|biceps|band|1|biceps|sbk|Stand on the band, curl up.
preacher-curl|Preacher curl|biceps|machine|db+bench|1|biceps|sbk|Upper arm on the pad, curl up, lower to nearly straight.
rope-pushdown|Rope pushdown|triceps|cable|1|triceps|sbk|Elbows pinned to your sides, push down and spread the rope.
bar-pushdown|Straight-bar pushdown|triceps|cable|1|triceps|sbk|Elbows still, push the bar down to the thighs.
band-pushdown|Band pushdown|triceps|band|1|triceps|sbk|Anchor high, elbows at your sides, push down.
oh-db-ext|Overhead dumbbell triceps extension|triceps|db|1|triceps|bk|One dumbbell overhead with both hands, lower behind the head, extend.
oh-cable-ext|Overhead cable triceps extension|triceps|cable|2|triceps|bk|Face away, elbows by the head, extend forward.
skullcrusher|Dumbbell skull crusher|triceps|db+bench|2|triceps|bk|Lying, lower the dumbbells beside the head, extend.
close-grip-pushup|Close-grip push-up|triceps|bw|2|triceps,chest|bk|Hands under the shoulders, elbows close to the body.
bench-dip|Bench dip|triceps|bench|1|triceps|bk|Hands on a bench behind you, lower until the elbows reach 90 degrees.
plank|Plank|antiext|bw|1|core|sbk|Forearms down, squeeze the glutes, straight line from head to heels.
rkc-plank|Hard-style plank|antiext|bw|2|core,glutes|sbk|Pull the elbows towards the toes and squeeze everything for short holds.
dead-bug|Dead bug|antiext|bw|1|core|sbk|Low back pressed to the floor, lower the opposite arm and leg slowly.
ab-wheel|Ab wheel rollout|antiext|wheel|2|core,lats|k|From the knees, roll out with a straight back, pull back with the abs.
body-saw|Body saw|antiext|bw|2|core|sk|Forearm plank with feet on sliders, rock forward and back.
hollow-hold|Hollow hold|antiext|bw|2|core|sk|Lower back down, arms and legs long and just off the floor.
stir-the-pot|Stir the pot|antiext|ball|3|core|sk|Forearms on a stability ball, draw small circles.
pallof|Pallof press|antirot|cable|band|1|core,obliques|sbk|Side-on to the cable, press out and hold without turning.
half-kneel-chop|Half-kneeling cable chop|antirot|cable|band|1|obliques,core|sbk|Pull from high to low across the body, hips stay square.
lift|Half-kneeling cable lift|antirot|cable|band|1|obliques,core|sbk|Pull from low to high across the body.
bird-dog|Bird dog|antirot|bw|1|core,lowerback,glutes|sbk|On hands and knees, reach the opposite arm and leg, no rocking.
renegade-row|Renegade row|antirot|db|2|core,upperback|bk|Plank on dumbbells, row one side without twisting the hips.
side-plank|Side plank|antilat|bw|1|obliques,core|sbk|Elbow under the shoulder, body straight, hips high.
copenhagen|Copenhagen plank (knee on bench)|antilat|bench|2|obliques|sbk|Top knee on the bench, lift the hips and hold.
suitcase-carry|Suitcase carry|carry|db|kb|1|obliques,core,forearms|sbku|One heavy weight in one hand, walk tall without leaning.
farmer|Farmer carry|carry|db|kb|1|forearms,upperback,core|sbk|Heavy weights in both hands, tall posture, short steps.
front-rack-carry|Front-rack carry|carry|kb|db|2|core,upperback|bk|Hold the weights at the shoulders, walk tall.
hanging-knee-raise|Hanging knee raise|flex|bar|2|core|sbk|Hang still, curl the knees to the chest, lower slowly.
lying-leg-raise|Lying leg raise|flex|bw|1|core|sk|Low back down, lower the legs only as far as the back stays flat.
reverse-crunch|Reverse crunch|flex|bw|1|core|sbk|Knees to the chest, curl the hips off the floor.
cable-crunch|Kneeling cable crunch|flex|cable|1|core|sk|Kneel, curl the ribs towards the hips, not the arms.
russian-twist|Russian twist|flex|bw|mb|2|obliques,core|s|Lean back with a flat back, rotate side to side under control.
mountain-climber|Mountain climber|flex|bw|1|core|bk|Plank, drive the knees in one at a time.
box-jump|Box jump|power|box|2|quads,glutes,calves|bs|Swing the arms, jump onto the box, land softly, step down.
broad-jump|Broad jump|power|bw|2|quads,glutes|bs|Swing and jump forward, land softly in a quarter squat.
squat-jump|Squat jump|power|bw|2|quads,glutes,calves|bs|Quarter squat, jump straight up, land quietly.
med-ball-slam|Medicine ball slam|power|mb|1|core,lats|k|Reach up, slam the ball down hard, catch and repeat.
med-ball-rot-throw|Medicine ball rotational throw|power|mb|2|obliques,core|k|Side-on to a wall, rotate from the hips and throw.
lateral-bound|Lateral bound|power|bw|2|glutes,quads|bsu|Jump sideways from one leg to the other, stick each landing.
burpee|Burpee|power|bw|2|quads,chest,core|b|Squat, kick back to a plank, step or jump in, jump up.
sled-push|Sled push|power|sled|1|quads,glutes,calves|bs|Arms long, lean in, drive with short powerful steps.
copenhagen-adduction|Side-lying adduction|adductor|bw|1|glutes|sbk|Lie on your side, lift the bottom leg up and down.
adductor-machine|Hip adduction machine|adductor|machine|1|glutes|sbk|Squeeze the pads together, return slowly.
banded-lateral-walk|Banded lateral walk|abductor|band|1|glutes|sbk|Band around the knees, half squat, small steps sideways.
clamshell|Clamshell|abductor|band|bw|1|glutes|sbk|Lie on your side, knees bent, open the top knee.
abductor-machine|Hip abduction machine|abductor|machine|1|glutes|sbk|Push the pads apart, pause, return slowly.
"""

lib = []
for line in L.strip().split('\n'):
    p = line.split('|')
    id_, name, pat = p[0], p[1], p[2]
    lv_i = next(i for i, x in enumerate(p) if i > 2 and x.isdigit())
    equip = [opt.split('+') for opt in p[3:lv_i]]
    level, muscles, flags, cue = int(p[lv_i]), p[lv_i + 1].split(','), p[lv_i + 2], p[lv_i + 3]
    assert pat in PATTERNS, (id_, pat)
    for o in equip:
        for e in o: assert e in EQUIP, (id_, e)
    for m in muscles: assert m in ['chest','shoulders','reardelts','triceps','biceps','forearms','lats','upperback','lowerback','core','obliques','glutes','quads','hamstrings','calves'], (id_, m)
    lib.append({'id': id_, 'name': name, 'pattern': pat, 'equip': equip, 'level': level, 'muscles': muscles,
                'shoulder_friendly': 's' in flags, 'knee_friendly': 'k' in flags, 'back_friendly': 'b' in flags, 'unilateral': 'u' in flags, 'cue': cue})
ids = [x['id'] for x in lib]; assert len(ids) == len(set(ids)), 'duplicate id'
names = [x['name'].lower() for x in lib]; assert len(names) == len(set(names)), 'duplicate name'
assert all(len(x['name']) <= 40 for x in lib), [x['name'] for x in lib if len(x['name']) > 40]
here = os.path.dirname(os.path.abspath(__file__))
vids = json.load(open(os.path.join(here, 'videos.json'))) if os.path.exists(os.path.join(here, 'videos.json')) else {}
for x in lib:
    if x['id'] in vids: x['video'] = vids[x['id']]['id']
json.dump({'patterns': PATTERNS, 'equipment': EQUIP, 'exercises': lib}, open(os.path.join(here, 'exercises.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(lib), 'exercises,', sum('video' in x for x in lib), 'with video')
