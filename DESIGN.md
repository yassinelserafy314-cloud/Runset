# Runset design rules

Every screen follows these rules. When a change needs something that is not here, add it here first.
Sources and reasoning: the UI and UX plan doc (Claude Docs, "Runset UI and UX audit and redesign plan").

## Brand (direction A, chosen 29 Dec 2026)

- Lime fills, it never writes. Lime is for the main button, progress and selected states. Lime as text uses lime ink.
- Ground is flat and calm: no gradient washes behind screens. Cards are white (light) or `#161813` (dark).
- Readiness is drawn as a track (a rounded stadium shape), not a circle. The logo and app icon get their own session after the Today redesign.
- Archivo is only for big numbers (set wide, `font-stretch:112%`). The wordmark is not typed: it is the logo file (see Logo). Everything else uses the iPhone's own font.

## The readiness track

`trackSVG(p, colour, inner)` in index.html draws it; the logo will be drawn from the same shape.

- A running-track (stadium) outline: width to height 1.74 : 1 (132 x 76 at default size, set in rem so it grows with text), stroke = height / 7.6, fully round ends.
- The background track is `--soft`. Progress runs clockwise from the start of the top straight, in the zone colour, always paired with the zone word.
- A number appears inside only when it is real (Whoop recovery). Check-in states fill the whole track in the state colour and show a word (Good, OK, Easy, Gentle). Before a check-in, the track itself is the Check in button.

## Today (and every other day)

Every day uses the same layout. The readiness track, the done-for-today hero and the tomorrow row are today-only. On past days the check-in shows as a form under "Also" (to fill in or fix); future days have no check-in.

- Order never changes with the time of day, only content: done-for-today hero (once everything planned is done, tasks included), readiness track, safety notes from the coach, the unread coach update (when the coach is on), plan (with any cancelled or moved cards), tomorrow row (after 17:00 or once today is done), Also today.
- Lime only on one session's main button: the next session today, the first unfinished one on other days.
- The morning check-in sheet opens by itself once a day (Yassin: without it people don't check in); its Later button is grey.
- Every session card is collapsed until opened: title, one line about it, any note that changes the plan (short run, rowing note), then Details plus one main action. Today the main action starts it (Track run, Start piece timer, Start session, or Mark done for sports); on other days it is Mark done. Rare actions (Cancelled, Move day) sit behind ⋯; the open form has Close.
- Streak lives in the top-bar chip with the level: the session streak, or the week streak when that is zero, shown only once streak data has loaded and hidden when both are zero. Freezes show with the session streak in Progress.
- Cheers, nudges and messages live on the Friends tab (its dot shows them), not on Today.

## Colour tokens

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--bg` | `#f4f5f0` | `#0b0c0a` | Screen ground |
| `--glass` | `#ffffff` | `#161813` | Cards |
| `--ink` | `#0e0f0c` | `#f1f3ea` | Text, icons |
| `--ink2` | `#3a3b36` | `#cdd0c3` | Secondary text that must stay strong |
| `--mute` | `#62635b` | `#9da093` | Quiet text (passes 4.5:1 on ground and cards) |
| `--lime` | `#c8ee27` | `#c8ee27` | Main action, progress, selected |
| `--limeink` | `#3f5200` | `#d4f55a` | Lime-coloured text and links |
| `--good` / `--low` | `#2e9e5b` / `#d2452e` | same | Status fills (readiness track, phase C), always with an icon or a word |
| `--up` | `#3d7a12` | `#8fd45a` (dark rule) | "Better than last week" text |

Never write a grey or lime as a hex in a rule; use the token, so dark mode and contrast stay right.
Text contrast: at least 4.5:1, or 3:1 for 18 pt and larger or bold. Check light and dark.

## Type: eight styles

Sizes are in rem. The root size follows the iPhone's text size setting (see the script at the top of index.html), so every style grows with it.

| Token | Size at default | Weight | Use |
| --- | --- | --- | --- |
| `--fs-display` | 48 | 800, Archivo wide | The one big number: timer, run distance, water |
| `--fs-large` | 34 | 800 | Screen title |
| `--fs-title` | 22 | 700–800 | Section title, session name, sheet title |
| `--fs-head` | 17 | 600–700 | Row and card title |
| `--fs-body` | 17 | 400 | Normal text, inputs |
| `--fs-sub` | 15 | 400–600 | Secondary line, buttons in rows |
| `--fs-fn` | 13 | 400–600 | Dates, units, notes, `<small>` |
| `--fs-cap` | 12 | 500–600 | Chart labels and tags only. Nothing smaller. |

Never write a font size in rem or px; use one of these tokens.

## Space and shape

- 4-point steps: `--s1` 4, `--s2` 8, `--s3` 12, `--s4` 16, `--s5` 24, `--s6` 32.
- Card padding 16. Gap between sections 24–32.
- Corner radius: cards `--r-card` (20), controls `--r-ctl` (12), pills fully round.
- One soft shadow (`--sh`) on cards at most. No stacked shadows, no gradients on buttons. (The floating coach button still has one; it goes when the coach becomes a tab in phase E.)
- A card only for something tapped or read as one unit. Otherwise content sits on the page under a heading.

## Touch and controls

- Every tap target is at least 44 x 44 pt. A link inside a sentence, and a checkbox or switch whose whole 44 pt row is the label, are the only exceptions.
- At least 8 pt between targets that sit side by side. Grids of cells (the calendar) are the exception: each cell is itself 44 pt.
- One main button per screen, full width, in thumb reach.
- Destructive or rare actions (cancel, move, delete, report) go in a menu or a secondary button, never next to the main action at the same weight.
- Switches: `.tog` (44 pt tall box, 32 pt track drawn inside).

## Accessibility

- One `<h1>` per screen, headings in order (h1, h2, h3).
- Every input has a visible label or an `aria-label` with the same words.
- Every icon-only button has an `aria-label`.
- Fixed elements outside `<main>` sit in a landmark (`<nav>`, `<aside>`, `<section aria-label>`).
- Respect Reduce Motion: animations stop (global rule at the top of the stylesheet).
- Big text: every screen must work at the largest standard text size (root 1.35x). Each screen redesigned in phases C–F must also reflow at 2x before the cap is raised.

## Words

- Professional, plain, short. No exclamation marks, no "oops", no "we", no filler ("simply", "just", "quickly").
- Buttons are verbs: Start, Log set, Finish, Save.
- At most one short sentence per block on a main screen. Reasons and tips go behind an info button or a one-time tip.
- Explain with the control or chart, not a legend: label bars and values directly.
- The pup's own speech and the preset chat replies are the two places allowed a playful tone and an exclamation mark.
- Safety and privacy lines are never cut or hidden: pain advice, pause rules, "never shared", location and delete-account warnings.
- One name per thing, everywhere:

| Use | Not |
| --- | --- |
| session | workout, training (exception, chosen by Yassin: the friend chip "Ask workout") |
| run | jog |
| check-in | survey, questionnaire |
| readiness | recovery score |
| plan | this week's schedule |
| program | block builder, routine |
| coach | assistant (keep "AI coach" where it is a disclosure: the switch in Settings, the coach screen title, consent and privacy) |
| reps to spare | reps in reserve, RIR |
| easy pace | conversational pace |
| XP, level, streak | points, rank |

## Checking a change

- `test/ux_audit.py` and `test/ux_audit2.py` measure words, tap sizes, font sizes and accessibility (axe) on every screen, light and dark. Targets: 0 taps under 44 pt, 0 axe issues, only the eight sizes.
- The full test suite must pass before a commit.

### Effort
Sports and runs ask "Effort" with four buttons: Easy, Medium, Hard, Max (two rows when space is tight). Sports store `effort` 1–4 (it replaced the 1–5 "How it went" on 30 Dec; older logs still show "felt N/5"). Runs keep storing `rpe` 1–10, because the coach and the connector read it: the words write 3, 5, 7, 9, and an older value shows as its word (1–3 Easy, 4–5 Medium, 6–7 Hard, 8–10 Max).

## Finish sheet
- Opens once, when a session is first marked done (gym Finish, Mark done, or saving a tracked run). Never on Save changes, a redraw or a new day.
- Shows the pup, "<Session> done", the XP this session added (total now minus the total without it, so new bests and bonuses are included), the level bar, then what is still worth entering: distance and minutes for runs and rowing, minutes and effort for sports, sets, exercises and new bests for gym.
- Share a card and Done. Escape and Done close it. It replaces the old "+80 XP" toast.

## Gym session
- Each exercise shows its name, sets × target, the target line, the last-time line, an i button and How to. Muscles, cues and the warm-up note open behind i.
- The header counts sets done ("3 of 12 sets"). Weight and reps are typed; there are no ± steppers (deferred, see the plan).

## Navigation (phase E)
- Five tabs: Today, Plan, Coach, Friends, You. Each is a place, not an action.
- Coach is a tab. When the AI coach is off, the tab shows what it does and one "Turn on AI coach" button (consent still comes from that flow). New coach changes show as a dot on the tab. The floating coach button is retired. While typing to the coach the tab bar hides so the keyboard and composer have room.
- You is a hub: the pup with level and XP, then rows for Progress, Pup and gear, Settings. Those screens have "‹ You" above the title. Settings left the top bar.
- The top bar holds the Runset mark and the level chip only.
- The program builder stays under Plan ("Edit program"); its step flow comes in phase F.
- Friend chats and the plan questions hide the tab bar; they are pushed screens with their own back or close button.

## Other screens (phase F)
- Progress: "In short", this week against last week, one chart (sessions per week), then rows that open Goals, Muscles, Strength, Runs, Consistency and More stats (#progress-<name>, "‹ Progress").
- Settings: two short lists of rows, most used first (Pause, Training, Today screen, AI coach, Connections; then Profile and look, Account, Advanced). Each opens its own page (#settings-<name>, "‹ Settings"). Rows show a value only when it helps (Pause On, AI coach On/Off).
- Friends: tap a friend's name to chat; one Cheer button; Chat, Nudge, Group streak and Ask workout behind ⋯. No zero stats (no "no streak yet", no 0 of 0). Without a group streak, one "Start a group streak" row; the rule shows in the form. "What friends see" folds like Manage friends.
- Program editor: five steps (Week, Gym, Runs, Sports, More) as tabs with "Next" at the end of each; Save works from any step. Runs: week 1 is the plan, later weeks show as rows ("Same as week 1") and open only to make an exception.

## Motivation and first run (phase G)
- Streaks forgive: only planned days count, rest days never break them, a freeze covers a missed day, and one past day a week can be fixed until the end of the next day. Pauses keep them safe.
- Never show or announce a broken streak. At zero, Progress shows the best streak instead of 0, the top bar shows none, and a group streak shows 🔥 "starts today".
- Settings > Profile and look > Game: "XP, levels and streaks". Off keeps the pup but hides the level chip, XP on the finish sheet and done card, the level bar, Bonus XP, the rank, and new-gear pop-ups.
- Sign-up shows one small preview of Today (readiness, then the next session). Tips stay where they apply (the first-session tip in the gym session), not as banners.
- Activity on Friends shows the newest 8 posts grouped by day; Show more adds 8 at a time up to the two weeks loaded, then "That's the last two weeks."

## Logo
- The logo is the readiness lap (the mark) with the runset wordmark, both leaning 12°. The lime is the lap done; the faded part still to go is the r of runset. Masters, icons and the guidelines are in `brand/kit` (`brand/kit/guidelines/runset-logo-guidelines.pdf`).
- In the app the logo is markup, not an image: `window.RS_LG` (mark and word) and `window.RS_LGM` (mark only), set in the `<head>`. Colours come from `--lg-a` (ink on light, lime on dark) and `--lg-w` (ink on light, paper on dark); the faded r is `--lg-a` at 25 %.
- The top bar shows the full logo, 22 px tall, and the mark alone below 360 px wide or at the largest text size. The share card uses `window.RS_LGCARD`.
- The startup intro picks up from the iPhone launch screen (`native/resources/splash-2732.png`: the faded lap, 640 px wide, centred on #111). First open: the lime runs round 70 % of the lap, the word slides in, and the logo flies to the top bar or the sign-in logo. Later launches only fill the lap.
- Never lime on a light background; never retype the word in a font: its r is custom.
