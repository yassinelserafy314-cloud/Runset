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
# ---- added Dec 2026: gaps filled using the public-domain free-exercise-db catalogue as a checklist (names, muscles, equipment); cues written for Runset ----
kb-front-squat|Double kettlebell front squat|squat|kb|2|quads,glutes,core|k|Bells in the rack position, elbows in, sit straight down.
sumo-squat|Dumbbell sumo squat|squat|db|kb|1|quads,glutes|kb|Wide stance, toes out, weight hangs between the legs, knees push out.
zercher-squat|Zercher squat|squat|bb|3|quads,glutes,upperback,core|k|Bar in the crooks of the elbows, stay tall, sit down between the heels.
landmine-squat|Landmine squat|squat|landmine|1|quads,glutes|kb|Hold the bar end at your chest, lean into it slightly, sit down and stand.
band-squat|Banded squat|squat|band|1|quads,glutes|kb|Stand on the band, ends at the shoulders, squat to a comfortable depth.
bb-box-squat|Barbell box squat|squat|bb+box|2|quads,glutes,hamstrings|k|Sit back to the box, pause without relaxing, drive up.
sumo-deadlift|Sumo deadlift|hinge|bb|kb|2|glutes,quads,hamstrings|k|Wide stance, hands inside the knees, chest up, push the floor apart.
kb-sl-deadlift|Single-leg kettlebell deadlift|hinge|kb|1|hamstrings,glutes,core|kbu|Bell in the opposite hand, hinge on one leg, hips square.
landmine-rdl|Landmine Romanian deadlift|hinge|landmine|1|hamstrings,glutes|ku|Hold the bar end, hips back, flat back, stand tall.
band-good-morning|Band good morning|hinge|band|1|hamstrings,lowerback,glutes|k|Band under the feet and behind the neck, hinge with a flat back.
reverse-hyper|Reverse hyperextension|hinge|bench|machine|ball|1|glutes,hamstrings,lowerback|k|Chest on the bench, legs hang, lift them to body height, lower slowly.
kb-clean|Kettlebell clean|power|kb|2|glutes,hamstrings,upperback|k|Hike back, drive the hips, let the bell roll onto the forearm softly.
kb-snatch|Kettlebell snatch|power|kb|3|glutes,hamstrings,shoulders|k|Hike back, hips snap, punch the hand up as the bell floats overhead.
mb-chest-pass|Medicine ball chest pass|power|mb|1|chest,triceps,shoulders|bk|Throw the ball hard from the chest into a wall, catch, repeat.
mb-overhead-throw|Medicine ball overhead throw|power|mb|1|lats,core,shoulders|k|Ball overhead, step and throw it down into the wall with the whole body.
mb-scoop-toss|Medicine ball scoop toss|power|mb|2|glutes,core,obliques|k|Side-on to the wall, load the back hip, rotate and scoop the ball into the wall.
mb-shot-put|Medicine ball shot put|power|mb|2|chest,shoulders,obliques|ku|Ball at the shoulder, rotate from the back hip and push it into the wall.
skater-jump|Skater jump|power|bw|1|glutes,quads|bu|Jump sideways from one leg to the other, land softly and hold for a second.
lateral-box-jump|Lateral box jump|power|box|2|quads,glutes,calves|b|Stand beside the box, jump up sideways, step down.
tuck-jump|Tuck jump|power|bw|2|quads,calves,core|b|Jump high, bring the knees to the chest, land soft and quiet.
pogo-hop|Pogo hops|power|bw|1|calves|b|Stiff ankles, quick small bounces off the balls of the feet.
split-jump|Split squat jump|power|bw|2|quads,glutes|bu|From a split stance, jump and switch legs in the air, land soft.
plyo-pushup|Plyometric push-up|power|bw|3|chest,triceps,shoulders|bk|Push hard enough for the hands to leave the floor, land with soft elbows.
med-ball-lateral-throw|Medicine ball lateral wall throw|power|mb|1|obliques,core|ku|Side-on, rotate from the hips and throw the ball into the wall, catch and repeat.
kb-goblet-lunge|Goblet reverse lunge|lunge|kb|db|1|quads,glutes,core|bu|Hold the weight at the chest, step back, back knee down softly.
deficit-reverse-lunge|Deficit reverse lunge|lunge|box|box+db|2|glutes,quads|bu|Front foot on a low step, step back into a deeper lunge.
landmine-reverse-lunge|Landmine reverse lunge|lunge|landmine|1|quads,glutes|bu|Hold the bar end at the chest, step back, drive up through the front foot.
bb-reverse-lunge|Barbell reverse lunge|lunge|bb|2|quads,glutes|bu|Bar on the upper back, step back, stay tall.
step-down|Heel tap step-down|lunge|box|1|quads|bu|Stand on the step, lower the other heel to the floor slowly, knee over toes.
rings-split-squat|Assisted split squat (rings or band)|lunge|rings|band|1|quads,glutes|bu|Hold the straps lightly for balance, lower straight down.
skater-squat|Skater squat|lunge|bw|db|3|quads,glutes|bu|On one leg, lower the back knee toward the floor behind you.
band-glute-bridge|Banded glute bridge|glute|band|1|glutes|kb|Band above the knees, push the knees out as you bridge up.
ball-glute-bridge|Stability ball glute bridge|glute|ball|1|glutes,hamstrings|kb|Shoulders on the ball, lift the hips level, squeeze at the top.
kb-hip-thrust|Kettlebell hip thrust|glute|kb+bench|1|glutes|kb|Bell on the hips, upper back on the bench, drive up and pause.
glute-kickback|Cable glute kickback|glute|cable|band|1|glutes|kbu|Ankle strap on, small lean, kick back without arching.
sl-ball-curl|Single-leg ball hamstring curl|hamcurl|ball|3|hamstrings,glutes|kbu|One heel on the ball, hips up, roll it in and out.
band-leg-curl|Band leg curl|hamcurl|band|1|hamstrings|kb|Lie face down, band around the ankle, curl the heel to the glutes.
sl-leg-extension|Single-leg leg extension|quadiso|machine|1|quads|bu|One leg at a time, lift to straight, lower slowly.
band-leg-extension|Band leg extension|quadiso|band|1|quads|b|Seated, band around the ankle, straighten the knee, lower slowly.
bb-calf-raise|Barbell calf raise|calf|bb|2|calves|k|Bar on the back, balls of the feet on a plate, full range.
leg-press-calf|Calf press on the leg press|calf|machine|1|calves|kb|Balls of the feet at the bottom of the plate, press through the toes.
db-shoulder-press-1arm|One-arm dumbbell shoulder press|vpush|db|1|shoulders,triceps,core|bu|Standing, press one dumbbell overhead, ribs down, no lean.
kb-press|Kettlebell overhead press|vpush|kb|2|shoulders,triceps|b|Bell in the rack, elbow under the wrist, press straight up.
kb-push-press|Kettlebell push press|vpush|kb|2|shoulders,triceps,quads|b|Small knee dip, drive with the legs, press the bell up.
landmine-press-standing|Standing landmine press|vpush|landmine|1|shoulders,chest,triceps|sb|Staggered stance, press the bar end up and forward.
cable-shoulder-press|Cable shoulder press|vpush|cable|1|shoulders,triceps|sbk|Handles at the shoulders, press up, keep the ribs down.
band-shoulder-press|Band shoulder press|vpush|band|1|shoulders,triceps|sbk|Stand on the band, press up overhead.
z-press|Seated dumbbell Z press|vpush|db|3|shoulders,triceps,core|k|Sit on the floor legs straight, press overhead without leaning back.
decline-pushup|Decline push-up|hpush|bench|box|2|chest,shoulders,triceps|bk|Feet on a bench, straight body, lower the chest to the floor.
ring-pushup|Ring push-up|hpush|rings|2|chest,triceps,core|bk|Rings near the floor, body straight, press up and turn the rings out.
deficit-pushup|Deficit push-up|hpush|bw|2|chest,triceps|bk|Hands on two plates or dumbbells, lower below hand height.
db-close-press|Close-grip dumbbell press|hpush|db+bench|1|triceps,chest|sbk|Dumbbells touching, elbows tucked, press up together.
landmine-chest-press|Landmine chest press|hpush|landmine|1|chest,triceps,shoulders|sbk|Hold the bar end with both hands at the chest, press forward and up.
band-pushup|Banded push-up|hpush|band|2|chest,triceps|bk|Band across the back under the hands, push up against it.
decline-db-press|Decline dumbbell press|hpush|db+bench|2|chest,triceps|bk|Slight decline, lower to the lower chest, press up.
bb-row-underhand|Underhand barbell row|hpull|bb|2|lats,upperback,biceps|k|Palms up, hinge, pull the bar to the belly.
kb-row|Kettlebell row|hpull|kb|kb+bench|1|lats,upperback|bku|Hand on a bench, pull the bell to the hip.
seal-row|Seal row|hpull|db+bench|bb+bench|2|upperback,lats|bk|Lie face down on a raised bench, row without the chest leaving it.
t-bar-row|T-bar row|hpull|landmine|machine|2|upperback,lats|k|Straddle the bar, hinge, pull the handle to the chest.
cable-row-wide|Wide-grip cable row|hpull|cable|1|upperback,reardelts|bk|Wide bar, pull to the lower chest, squeeze the shoulder blades.
high-cable-row|Kneeling high cable row|hpull|cable|1|lats,upperback|bk|Kneel, pull the handles from high down to the chest.
feet-elevated-ring-row|Feet-elevated ring row|hpull|rings+box|2|upperback,lats,biceps|bk|Feet on a box, body straight, pull the chest to the rings.
ez-bar-row|EZ-bar row|hpull|bb|2|upperback,lats|k|Hinge, flat back, pull the bar to the lower ribs.
ring-pullup|Ring pull-up|vpull|rings|3|lats,biceps,upperback|bk|Hang from the rings, pull up as the rings turn naturally.
chinup-band|Band-assisted chin-up|vpull|bar+band|1|lats,biceps|bk|Palms toward you, band under the knees, chest to the bar.
kneeling-pulldown|Half-kneeling one-arm pulldown|vpull|cable|1|lats|bku|Kneel, pull the handle down to the side of the chest.
band-pulldown|Band lat pulldown|vpull|band+bar|band|1|lats|bk|Band anchored high, pull it down to the chest, elbows to the ribs.
ez-pulldown|Close-grip lat pulldown|vpull|cable|machine|1|lats,biceps|bk|Close or V-bar grip, pull to the upper chest, lean back slightly.
cable-pullover|Rope cable pullover|vpull|cable|1|lats|bk|Arms nearly straight, pull the rope from overhead to the thighs.
incline-db-fly|Incline dumbbell fly|fly|db+bench|1|chest,shoulders|bk|Bench at 30 degrees, soft elbows, open wide and squeeze up.
low-cable-fly|Low-to-high cable fly|fly|cable|1|chest,shoulders|bk|Handles low, sweep up and together to chest height.
ring-fly|Ring fly|fly|rings|3|chest,core|bk|Rings low, body straight, open the arms slowly and squeeze back.
cable-y-raise|Cable Y raise|latraise|cable|1|shoulders,upperback|sbk|Cross the cables, lift up and out into a Y.
lu-raise|Lu raise|latraise|db|2|shoulders|bk|Light dumbbells, raise to the side and keep going overhead.
db-upright-row|Dumbbell high pull|latraise|db|kb|2|shoulders,upperback|bk|Pull the weights up to chest height, elbows lead.
cable-rear-delt-fly|Cable rear delt fly|reardelt|cable|1|reardelts,upperback|sbk|Cross the cables, pull them back and apart at shoulder height.
band-face-pull|Band face pull|reardelt|band|1|reardelts,upperback|sbk|Band at face height, pull to the eyes, thumbs back.
prone-w-raise|Prone W raise|reardelt|bench|db+bench|1|upperback,reardelts|sbk|Chest on an incline bench, squeeze the elbows down and back into a W.
band-external-rotation|Band external rotation|cuff|band|1|shoulders|sbku|Elbow at the side on a towel, rotate the hand out against the band.
cable-internal-rotation|Cable internal rotation|cuff|cable|band|1|shoulders|sbku|Elbow at the side, rotate the hand in across the belly.
er-90|External rotation at 90 degrees|cuff|band|cable|db|2|shoulders|sbku|Elbow at shoulder height, rotate the hand up slowly.
scap-pullup|Scapular pull-up|cuff|bar|1|lats,upperback|sbk|Hang with straight arms, pull the shoulder blades down, hold, relax.
db-scaption|Dumbbell scaption|cuff|db|1|shoulders,upperback|bk|Thumbs up, raise the arms in a slight V to shoulder height.
kb-bottoms-up-press|Bottoms-up kettlebell press|cuff|kb|3|shoulders,forearms,core|bu|Hold the bell upside down, keep it steady and press up.
ez-curl|EZ-bar curl|biceps|bb|1|biceps,forearms|bk|Elbows by the sides, curl up, lower slowly.
concentration-curl|Concentration curl|biceps|db|1|biceps|bku|Seated, elbow on the inner thigh, curl and squeeze.
zottman-curl|Zottman curl|biceps|db|2|biceps,forearms|bk|Curl up palms up, turn palms down at the top, lower slowly.
rope-hammer-curl|Rope hammer curl|biceps|cable|1|biceps,forearms|bk|Rope on a low cable, palms facing, curl up.
spider-curl|Spider curl|biceps|db+bench|2|biceps|bk|Chest on an incline bench, arms hang, curl without swinging.
reverse-curl|Reverse curl|biceps|bb|db|1|forearms,biceps|bk|Palms down, curl up slowly.
ring-curl|Ring biceps curl|biceps|rings|2|biceps|bk|Lean back holding the rings, curl your body up to the hands.
db-kickback|Dumbbell triceps kickback|triceps|db|1|triceps|bku|Hinge, upper arm by the side, straighten the elbow fully.
ez-skull|EZ-bar skull crusher|triceps|bb+bench|2|triceps|bk|Lower the bar to the forehead, elbows still, press back up.
rope-overhead-ext|Rope overhead triceps extension|triceps|cable|1|triceps|bk|Face away, rope behind the head, straighten the arms forward.
ring-dip|Ring dip (assisted)|triceps|rings|rings+band|3|triceps,chest|bk|Hold the rings steady at the sides, lower slowly, press up.
kb-overhead-ext|Kettlebell overhead triceps extension|triceps|kb|db|1|triceps|bk|Hold the bell by the horns overhead, lower behind the head, press up.
band-overhead-ext|Band overhead triceps extension|triceps|band|1|triceps|bk|Band anchored low behind, straighten the arms overhead.
ring-plank|Ring plank|antiext|rings|2|core|bk|Forearms in the rings, body straight, keep the rings still.
ball-rollout|Stability ball rollout|antiext|ball|1|core|bk|Forearms on the ball, roll forward with a straight body, pull back.
ring-fallout|Ring fallout|antiext|rings|3|core,lats|bk|Lean into the rings with straight arms, let them go forward, pull back.
long-lever-plank|Long-lever plank|antiext|bw|2|core|bk|Elbows forward of the shoulders, squeeze everything tight.
band-pallof-iso|Pallof hold|antirot|band|cable|1|core,obliques|bk|Press the handle out and hold, do not let it pull you round.
landmine-rotation|Landmine rotation|antirot|landmine|2|obliques,core,shoulders|k|Arms long, move the bar end side to side by turning the hips.
mb-russian-twist|Medicine ball Russian twist|antirot|mb|1|obliques,core|k|Lean back slightly, turn the ball side to side with the chest.
single-arm-farmer-march|Suitcase march|antilat|db|kb|1|obliques,core|bku|Weight in one hand, march on the spot slowly without leaning.
side-plank-reach|Side plank with reach-through|antilat|bw|2|obliques,core,shoulders|bku|From a side plank, thread the top arm under the body and back.
cable-side-bend|Cable side bend|antilat|cable|db|1|obliques|ku|Stand side-on, bend away from the cable and come back tall.
ball-pike|Stability ball pike|flex|ball|3|core,shoulders|bk|Feet on the ball in a push-up, lift the hips up into a pike.
ball-knee-tuck|Stability ball knee tuck|flex|ball|2|core|bk|Feet on the ball in a push-up, pull the knees to the chest.
hanging-leg-raise|Hanging leg raise|flex|bar|3|core|k|Hang still, lift straight legs to hip height or higher, lower slowly.
ankle-weight-leg-raise|Weighted lying leg raise|flex|bw|2|core|k|Ankle weights on, lower the legs slowly, back stays down.
v-up|V-up|flex|bw|2|core|k|Lift the legs and chest together, reach for the toes.
cable-crunch-standing|Standing cable crunch|flex|cable|1|core|k|Rope from high, crunch the ribs down toward the hips.
kb-rack-carry|Single kettlebell rack carry|carry|kb|1|core,obliques,shoulders|bku|Bell in the rack on one side, walk tall without leaning.
overhead-carry|Overhead carry|carry|db|kb|2|shoulders,core|bku|Arm locked overhead, walk slowly with the ribs down.
mb-bear-hug-carry|Medicine ball bear-hug carry|carry|mb|1|core,upperback|k|Hug the ball to the chest, walk tall.
band-adduction|Band adduction|adductor|band|cable|1|glutes|kb|Band around the ankle, pull the leg across the body.
adductor-squeeze|Adductor ball squeeze|adductor|ball|mb|1|glutes|kb|Lie on your back, knees bent, squeeze the ball hard and hold.
band-hip-abduction|Seated banded abduction|abductor|band|1|glutes|kb|Band above the knees, push them apart, hold briefly.
cable-abduction|Cable hip abduction|abductor|cable|band|1|glutes|kbu|Ankle strap on, lift the leg out to the side, lower slowly.
side-lying-leg-raise|Side-lying leg raise|abductor|bw|1|glutes|kbu|Lie on your side, lift the top leg slightly back and up, no rolling.
# ---- added Dec 2026: full-gym machines, cables, barbell and Smith machine ----
smith-squat|Smith machine squat|squat|machine|1|quads,glutes|bk|Feet slightly forward, sit straight down under the bar, drive up.
smith-front-squat|Smith machine front squat|squat|machine|2|quads,glutes,core|bk|Bar on the front of the shoulders, elbows high, sit down tall.
pendulum-squat|Pendulum squat|squat|machine|2|quads,glutes|b|Back on the pad, sink deep with the knees forward, drive through the whole foot.
vsquat|V-squat machine|squat|machine|1|quads,glutes|b|Shoulders under the pads, lower under control, push without locking the knees.
leg-press-narrow|Narrow-stance leg press|squat|machine|1|quads|bk|Feet low and close on the plate, lower deep, press through the heels.
leg-press-wide|Wide-stance leg press|squat|machine|1|glutes,quads|bk|Feet high and wide, toes out, lower until the hips stay down.
sl-leg-press|Single-leg leg press|lunge|machine|2|quads,glutes|bku|One foot in the middle of the plate, lower slowly, press up.
pause-squat|Pause back squat|squat|bb|3|quads,glutes,lowerback|k|Hold two seconds at the bottom without relaxing, then drive up.
safety-bar-squat|Safety bar squat|squat|bb|2|quads,glutes,upperback|bk|Hands on the handles, stay tall, sit down between the heels.
goblet-box-squat|Goblet box squat|squat|db+box|kb+box|1|quads,glutes|kb|Hold the weight at the chest, sit to touch the box, stand up.
smith-split-squat|Smith machine split squat|lunge|machine|1|quads,glutes|bu|Bar on the back, step into a split stance, lower straight down.
smith-rfess|Smith machine Bulgarian split squat|lunge|machine+bench|2|quads,glutes|bu|Back foot on a bench, bar on the back, drop straight down.
smith-reverse-lunge|Smith machine reverse lunge|lunge|machine|1|glutes,quads|bu|Step back under the bar, back knee to the floor softly, drive up.
db-walking-lunge|Dumbbell walking lunge|lunge|db|2|quads,glutes|bu|Dumbbells at the sides, long steps, back knee close to the floor.
bb-walking-lunge|Barbell walking lunge|lunge|bb|3|quads,glutes,core|bu|Bar on the back, long controlled steps, stay tall.
bb-step-up|Barbell step-up|lunge|bb+box|3|quads,glutes|bu|Bar on the back, whole foot on the box, drive up through the heel.
db-bulgarian|Dumbbell Bulgarian split squat|lunge|db+bench|2|quads,glutes|bu|Dumbbells at the sides, back foot on the bench, drop straight down.
rack-pull|Rack pull|hinge|bb|2|glutes,hamstrings,upperback,lowerback|k|Bar on pins just below the knee, push the hips forward to stand tall.
deficit-deadlift|Deficit deadlift|hinge|bb+box|3|glutes,hamstrings,quads,lowerback|k|Stand on a low plate, brace, push the floor away.
paused-deadlift|Paused deadlift|hinge|bb|3|glutes,hamstrings,lowerback|k|Pause just below the knee for two seconds, then finish the lift.
smith-rdl|Smith machine Romanian deadlift|hinge|machine|1|hamstrings,glutes|k|Soft knees, hips back, bar slides close to the legs.
cable-rdl|Cable Romanian deadlift|hinge|cable|1|hamstrings,glutes|kb|Low cable with a bar, hips back, flat back, stand by squeezing the glutes.
glute-ham-raise|Glute-ham raise|hamcurl|machine|3|hamstrings,glutes|kb|Knees on the pad, lower forward with a straight body, curl back up.
hip-thrust-machine|Hip thrust machine|glute|machine|1|glutes|kb|Back on the pad, belt over the hips, drive up and pause.
smith-hip-thrust|Smith machine hip thrust|glute|machine+bench|1|glutes,hamstrings|kb|Upper back on the bench, bar on the hips, drive up and squeeze.
glute-kickback-machine|Glute kickback machine|glute|machine|1|glutes|kbu|Chest on the pad, push the foot back and up, no arching.
cable-pull-through-rope|Rope pull-through|glute|cable|1|glutes,hamstrings|kb|Rope between the legs, hinge back, snap the hips forward.
bb-glute-bridge|Barbell glute bridge|glute|bb|1|glutes,hamstrings|kb|Lie under the bar, feet flat, drive the hips up and squeeze.
seated-leg-curl|Seated leg curl|hamcurl|machine|1|hamstrings|kb|Thigh pad down tight, curl fully, lower slowly.
lying-leg-curl|Lying leg curl|hamcurl|machine|1|hamstrings|kb|Hips pressed into the pad, curl to the glutes, lower slowly.
sl-leg-curl|Single-leg leg curl|hamcurl|machine|cable|1|hamstrings|kbu|One leg at a time, full curl, slow on the way down.
standing-leg-curl|Standing cable leg curl|hamcurl|cable|1|hamstrings|kbu|Ankle strap on, curl the heel up behind you, hips still.
smith-calf-raise|Smith machine calf raise|calf|machine|1|calves|k|Balls of the feet on a plate, full stretch, pause at the top.
donkey-calf|Donkey calf raise|calf|machine|2|calves|k|Hinged over with the pad on the hips, full range.
standing-calf-machine|Standing calf raise machine|calf|machine|1|calves|k|Shoulders under the pads, all the way down and up.
smith-bench|Smith machine bench press|hpush|machine+bench|1|chest,triceps,shoulders|bk|Bar to the lower chest, shoulder blades back, press up.
smith-incline|Smith machine incline press|hpush|machine+bench|1|chest,shoulders,triceps|bk|Bench at about 30 degrees, bar to the upper chest, press up.
close-grip-bench|Close-grip bench press|hpush|bb+bench|2|triceps,chest|bk|Hands shoulder-width, elbows tucked, bar to the lower chest.
pause-bench|Pause bench press|hpush|bb+bench|3|chest,triceps|bk|Pause one second on the chest without sinking, then press.
decline-bb-bench|Decline barbell bench press|hpush|bb+bench|2|chest,triceps|bk|Slight decline, bar to the lower chest, press up.
incline-machine-press|Incline machine chest press|hpush|machine|1|chest,shoulders|sbk|Handles at the upper chest, press up and forward.
hammer-chest-press|Plate-loaded chest press|hpush|machine|1|chest,triceps|sbk|Handles at mid-chest, press without the shoulders rolling forward.
cable-incline-press|Incline cable press|hpush|cable+bench|1|chest,shoulders|bk|Low cables, bench inclined, press up and together.
sa-cable-press|One-arm cable chest press|hpush|cable|1|chest,core|bku|Staggered stance, press one handle forward without twisting.
weighted-dip|Weighted dip|hpush|bar|machine|3|chest,triceps|b|Weight on a belt, lean forward slightly, lower to elbows at 90 degrees.
assisted-dip|Assisted dip machine|hpush|machine|1|chest,triceps|b|Knees on the pad, lower to elbows at 90 degrees, press up.
smith-ohp|Smith machine shoulder press|vpush|machine|1|shoulders,triceps|bk|Seated, bar in front of the face, press up, ribs down.
push-press|Barbell push press|vpush|bb|2|shoulders,triceps,quads|b|Small knee dip, drive with the legs, press the bar overhead.
seated-bb-press|Seated barbell overhead press|vpush|bb+bench|2|shoulders,triceps|k|Back on an upright bench, bar from the chin to overhead.
viking-press|Viking press machine|vpush|machine|landmine|2|shoulders,triceps|bk|Handles at the shoulders, press up and slightly forward.
neutral-db-press|Seated dumbbell press (neutral grip)|vpush|db+bench|1|shoulders,triceps|sbk|Palms facing each other, press up, elbows slightly forward.
machine-lateral-raise|Lateral raise machine|latraise|machine|1|shoulders|bk|Pads on the outer arms, raise to shoulder height, lower slowly.
cable-lateral-behind|Behind-the-back cable lateral raise|latraise|cable|2|shoulders|bku|Cable behind the body, raise out to the side to shoulder height.
seated-db-lateral|Seated dumbbell lateral raise|latraise|db|1|shoulders|bk|Sit tall, raise to the side with soft elbows, no swing.
incline-lateral|Incline side-lying lateral raise|latraise|db+bench|2|shoulders|bku|Lie on the side on an incline bench, raise the arm out.
cable-front-raise|Cable front raise|vpush|cable|1|shoulders|bk|Low cable, raise straight arms to shoulder height.
db-front-raise|Dumbbell front raise|vpush|db|1|shoulders|bk|Thumbs up, raise to shoulder height, lower slowly.
cable-upright-row|Cable upright row|latraise|cable|2|shoulders,upperback|bk|Rope or bar, pull up to chest height with the elbows leading.
reverse-cable-fly|Reverse cable crossover|reardelt|cable|1|reardelts,upperback|sbk|Cross the cables at chest height, pull them back and wide.
db-rear-delt-row|Dumbbell rear delt row|reardelt|db+bench|1|reardelts,upperback|bku|Chest on an incline bench, row with the elbow wide.
cable-rear-delt-row|Cable rear delt row|reardelt|cable|1|reardelts,upperback|bk|Rope at face height, pull with elbows high and wide.
bb-shrug|Barbell shrug|reardelt|bb|1|upperback|k|Shoulders straight up to the ears, hold, lower slowly.
db-shrug|Dumbbell shrug|reardelt|db|1|upperback|k|Arms long, shrug straight up, pause, lower.
pendlay-row|Pendlay row|hpull|bb|3|upperback,lats|k|Bar on the floor each rep, flat back, row hard to the lower chest.
yates-row|Underhand Smith row|hpull|machine|2|lats,upperback,biceps|k|Hinge to 45 degrees, palms up, pull to the belly.
chest-supported-tbar|Chest-supported T-bar row|hpull|machine|1|upperback,lats|bk|Chest on the pad, pull the handles to the ribs, squeeze.
seated-row-machine|Seated row machine|hpull|machine|1|upperback,lats|bk|Chest on the pad, pull the handles back, shoulder blades together.
iso-row-machine|One-arm row machine|hpull|machine|1|lats,upperback|bku|Chest on the pad, row one handle to the hip.
low-row-vbar|Close-grip cable row|hpull|cable|1|lats,upperback|bk|V-handle, sit tall, pull to the belly, no rocking.
meadows-cable-row|Single-arm cable row (standing)|hpull|cable|1|lats,upperback|bku|Staggered stance, row the handle to the hip, no twisting.
db-row-heavy|Kroc row|hpull|db+bench|3|lats,upperback,forearms|ku|Heavy dumbbell, hand on the bench, controlled high-rep rows.
assisted-pullup-machine|Assisted pull-up machine|vpull|machine|1|lats,biceps|bk|Knees on the pad, pull the chest up to the bar, lower slowly.
weighted-pullup|Weighted pull-up|vpull|bar|3|lats,biceps,upperback|bk|Weight on a belt, pull the chest to the bar, full hang.
neutral-pullup|Neutral-grip pull-up|vpull|bar|2|lats,biceps|sbk|Palms facing, pull the chest up to the handles.
wide-pulldown|Wide-grip lat pulldown|vpull|cable|machine|1|lats,upperback|bk|Wide bar, pull to the upper chest, elbows down and back.
underhand-pulldown|Underhand lat pulldown|vpull|cable|machine|1|lats,biceps|bk|Palms toward you, pull to the upper chest.
machine-pulldown|Plate-loaded pulldown|vpull|machine|1|lats|bk|Pull the handles down to the shoulders, chest tall.
lat-prayer|Cable lat prayer|vpull|cable|1|lats|bk|Kneel, arms nearly straight, pull the rope down to the thighs.
db-pullover-bench|Cross-bench dumbbell pullover|vpull|db+bench|2|lats,chest|bk|Upper back across the bench, lower the weight behind the head, pull back over.
machine-fly|Machine chest fly|fly|machine|1|chest|sbk|Soft elbows, bring the handles together, open slowly.
high-cable-fly|High-to-low cable fly|fly|cable|1|chest|bk|Handles high, sweep down and together to the lower chest.
sa-cable-fly|One-arm cable fly|fly|cable|1|chest|bku|One handle, sweep across the body, stretch slowly back.
db-fly-flat|Flat dumbbell fly|fly|db+bench|1|chest|bk|Soft elbows, open wide to a stretch, squeeze back together.
svend-press|Plate squeeze press|fly|bw|1|chest|sbk|Squeeze a plate between the palms, press it straight out and back.
ez-preacher|EZ-bar preacher curl|biceps|bb+bench|machine|1|biceps|bk|Arms on the pad, curl up, lower all the way slowly.
machine-preacher|Preacher curl machine|biceps|machine|1|biceps|bk|Arms on the pad, curl up, full stretch at the bottom.
machine-curl|Biceps curl machine|biceps|machine|1|biceps|bk|Elbows lined up with the pivot, curl and squeeze.
bayesian-curl|Behind-the-body cable curl|biceps|cable|2|biceps|bku|Face away from a low cable, arm behind you, curl forward.
high-cable-curl|High cable curl|biceps|cable|1|biceps|bk|Arms out at shoulder height, curl the handles to the head.
drag-curl|Barbell drag curl|biceps|bb|2|biceps|bk|Drag the bar up the body, elbows going back.
cable-bar-curl|Straight-bar cable curl|biceps|cable|1|biceps,forearms|bk|Low cable with a bar, elbows by the sides, curl up.
db-preacher|One-arm dumbbell preacher curl|biceps|db+bench|1|biceps|bku|Arm on an incline bench, curl up, lower slowly.
wrist-curl|Wrist curl|biceps|db|bb|1|forearms|bk|Forearms on the thighs, curl the wrist up, lower slowly.
reverse-wrist-curl|Reverse wrist curl|biceps|db|bb|1|forearms|bk|Palms down, lift the backs of the hands up.
v-bar-pushdown|V-bar pushdown|triceps|cable|1|triceps|bk|Elbows pinned to the sides, push down to straight arms.
reverse-pushdown|Reverse-grip pushdown|triceps|cable|1|triceps|bk|Palms up on the bar, elbows still, push down.
sa-pushdown|One-arm cable pushdown|triceps|cable|1|triceps|bku|Handle in one hand, push down and slightly out.
cable-kickback|Cable triceps kickback|triceps|cable|1|triceps|bku|Hinge, upper arm still, straighten the arm back.
machine-dip|Triceps dip machine|triceps|machine|1|triceps|bk|Elbows back, press the handles down to straight arms.
machine-tri-ext|Triceps extension machine|triceps|machine|1|triceps|bk|Elbows on the pad, straighten fully, return slowly.
jm-press|JM press|triceps|bb+bench|machine+bench|3|triceps|bk|Close grip, lower the bar toward the chin with elbows forward, press.
bb-skull|Barbell skull crusher|triceps|bb+bench|2|triceps|bk|Lower the bar behind the forehead, elbows still, press up.
decline-situp|Weighted decline sit-up|flex|bench|2|core|k|Feet locked on a decline bench, hold a plate at the chest, curl up.
ab-crunch-machine|Ab crunch machine|flex|machine|1|core|k|Crunch the ribs down to the hips, pause, return slowly.
captains-chair|Captain's chair knee raise|flex|machine|bar|1|core|bk|Back on the pad, lift the knees to the chest, lower slowly.
cable-woodchop-high|High-to-low cable woodchop|antirot|cable|1|obliques,core|k|Rotate from the hips, pull the handle diagonally down across the body.
landmine-anti-rot|Landmine anti-rotation press|antirot|landmine|2|core,obliques|bk|Hold the bar end at the chest, press out and resist the twist.
cable-side-plank-row|Side plank cable row|antilat|cable|3|obliques,lats|bku|In a side plank, row a low cable with the top arm.
roman-chair-side|Roman chair side bend|antilat|machine|2|obliques|ku|Side-on in the chair, lower to the side, lift back level.
weighted-plank|Weighted plank|antiext|bw|2|core|bk|Plate on the upper back, body straight, breathe and brace.
sled-pull|Sled pull|carry|sled|1|quads,hamstrings,upperback|kb|Walk backwards pulling the sled, short quick steps.
sled-drag-forward|Sled drag|carry|sled|1|quads,glutes,calves|kb|Harness on, walk forward, drive through the balls of the feet.
trap-bar-carry|Trap bar carry|carry|machine|bb|2|forearms,upperback,core|k|Stand tall inside the bar, walk with short quick steps.
assault-bike-sprint|Air bike sprint|power|machine|1|quads,glutes|bk|Short all-out sprint, then easy pedalling to recover.
rower-sprint|Rowing machine sprint|power|machine|1|lats,quads,glutes|k|Legs, then hips, then arms; short hard intervals.
hang-power-clean|Hang power clean|power|bb|3|glutes,hamstrings,upperback|k|From mid-thigh, jump the hips through, catch the bar on the shoulders.
db-snatch|Dumbbell snatch|power|db|2|glutes,hamstrings,shoulders|ku|From between the feet, drive the hips and punch the dumbbell overhead.
trap-bar-jump|Trap bar jump|power|machine|bb|3|quads,glutes|b|Light trap bar, quick dip, jump high, land soft.
hip-adduction-cable|Cable hip adduction|adductor|cable|1|glutes|kbu|Ankle strap on the inside leg, pull it across the body.
copenhagen-short|Short-lever Copenhagen plank|adductor|bench|1|glutes,core|bku|Knee on the bench, lift the hips, hold.
abductor-standing|Standing cable abduction|abductor|cable|1|glutes|kbu|Ankle strap on the outside leg, lift it out to the side.
"""

lib = []
for line in L.strip().split('\n'):
    if line.startswith('#'): continue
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
order = list(PATTERNS)
lib.sort(key=lambda x: (order.index(x['pattern']), x['level'], x['name'].lower()))  # neutral order: pattern, level, name
json.dump({'patterns': PATTERNS, 'equipment': EQUIP, 'exercises': lib}, open(os.path.join(here, 'exercises.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(lib), 'exercises,', sum('video' in x for x in lib), 'with video')
