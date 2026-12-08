# From Zero to Legend — CINEMA GUIDE (camera, framing, cutting)

Companion to `STYLE_GUIDE.md` (look, colours, text) and `PRODUCTION_RULES.md` (football logic). This file is about
**where the camera stands and why**. It copies the reference creator's *filmmaking grammar* only. Our characters, kits,
stadium, story and voice stay ours.

Source: the 8 reference episodes in `style_refs/example_1..8.mp4`, analysed 2026-12-08. Cuts were found with ffmpeg
scene detection (threshold 0.30), and one frame per shot was checked by eye. The shot board is
`style_refs/shot_types.png`: 16 shot types, each labelled with its video and timestamp. Numbers marked "≈" were
measured on frames by hand and are approximate.

## 1. What the references actually do (measured)

| Measure | References (ex1–8) | Our EP17 |
|---|---|---|
| Shots per video (same detector) | 9–24, 64–87 s long; median ≈ 1 cut every 5 s (the detector misses soft cuts) | 16 in 57 s, 1 every 3.6 s |
| Camera push inside a shot | **≈ 25–30 % zoom over 3–5 s**, aimed at the target (goal, wall, ball). ex5 0.2→4.7 s: goal ≈ 1.3× wider. ex8 0.2→3.0 s: wall ≈ 1.27× wider | `zcam(1.0 + .03*u)`: ≈ 3 %/s, so ≈ 10 % per shot, aimed at screen centre |
| Camera yaw (looking along / across the pitch) | Used often: G, H, J, M on the board have diagonal touchlines, with the goal at the side of frame | Never. The camera always looks straight down +Z, so lines always converge to the centre |
| Camera height variety | ankle (C, L), knee (D, E, J), eye (A, B, I), high (F, O), top-down (H) | eye (1.5–2.4 m), broadcast (9 m), VAR (11 m) |
| Reverse angle (from the goal toward the play) | E (ex1 5.3–6.0 s: keeper dives toward the camera, post in the foreground) | Never |
| Foreground object filling the frame | C, D (ball/boot huge), L (keeper silhouette at the bottom) | Only the fist bump and the faces |

**Conclusion:** our cut rate is already at the reference level. The gap is **variety of camera position** (height, yaw,
reverse) and **stronger, aimed pushes**, not more cuts.

## 2. Shot library (use these names in SCRIPT.md)

Each row: purpose, then how the reference frames it (board letter, video, time), then how to build it in our engine.

| Code | Shot | Purpose | Reference | Our engine (persp `Cam` / `world`) |
|---|---|---|---|---|
| **OTS** | Over the shoulder | Every decision: the hero sees the goal, so the audience sees the choice | A ex5 0–4.9 s; B ex8 0–3 s | Already have it. `world(0, 1.6, 470–500, G)`, hero at Z 3–4 bottom centre, back view. **Push 25 % toward the goal** (`push`, §5) |
| **MACRO** | Boot + ball, ankle height | The instant of a strike or touch. ≤ 0.4 s | C ex1 2.1–2.4 s | New: camH 0.25, ball at Z 1.2, hor ≈ 300, foot sprite cut by the frame. Impact lines |
| **BALL-FG** | Ball huge in the foreground, players behind | The flight of a shot or pass; shows its direction | D ex1 2.4–5.3 s | New: ball at Z 1.5–2.5 moving away, camH 1.0 |
| **GOAL-REV** | From beside or behind the goal toward the shooter | Keeper saves and shots on target | E ex1 5.3–6.0 s | New: mirror world (§5). Post and net in the foreground, keeper front view diving toward the lens |
| **WIDE-HIGH** | Behind the shooter, high, whole box | Where the shot goes, keeper position | F ex2 42.4–43.8 s | Already have it: `tv()` (camH 9) |
| **SIDE** | Low side view along the goal line, camera yawed ≈ 60–90° | Clear direction of a run or dribble; offside lines | G ex5 57.5–62.4 s; H ex7 10.3–15.4 s | New: yaw in `Cam` (§5). Needs side-view sprites; until then use ≈ 35° yaw with front/back sprites |
| **TOP** | Top-down tactical | Positions and the offside trap, run arrows | H ex7 10.3 s, ex7 17.9–20.2 s | New, cheap: flat 2D pitch on navy, top-view dots/heads, dashed arrows |
| **MID2** | Straight frontal mid, 1–2 players full body | Dialogue beats and reactions | I ex2 11.3–17.8 s | Have it: `world(0, 1.7, 470, 20)` with front sprites |
| **HERO-LOW** | Low angle, hero big at a side third, others small behind | Hero moment before the action; confidence | J ex2 39.0–39.8 s | New: camH 0.8, hero at Z 2.2, X ±0.9; yaw ≈ 20° once yaw exists |
| **BACK-CU** | Hero's back close, number huge | Dribble and duel from behind, tension | K ex2 43.8–45.3 s | Have it (hero at Z 2.0). Use more |
| **SKY** | Worm's-eye: ball tiny in the sky, players small at the bottom | Suspense before the decisive moment, last-minute ball | L ex1 46.2 s | New: camH 0.3, hor ≈ 1250 (horizon near the bottom), crowd tier fills the middle, ball high |
| **DUEL** | Diagonal two-shot | Tackle or 1v1; the contact | M ex1 10.7–12.8 s | Have the sprites. Needs yaw ≈ 30° for diagonal lines |
| **PIP** | Replay inside a phone/TV frame | "Everyone saw it", the social consequence | N ex5 15.3–21.0 s, 51.0–53.6 s | New, cheap: render the scene, shrink it into `navy_bg` + phone frame |
| **PANEL** | Score, table, card, choice | Information | O, P | Have them all |

## 3. Which shot for which moment

| Moment | First choice | Then |
|---|---|---|
| Opening / hook | The episode's strongest action frame (OTS or GOAL-REV) | MACRO on the contact |
| Establishing a match | WIDE-HIGH 1 s → OTS | — |
| A decision (pass or shot) | OTS with the push toward the target + dashed option lines | — |
| A strike | MACRO (≤ 0.4 s) → BALL-FG | GOAL-REV for the save or goal |
| A save | GOAL-REV | MID2 reaction |
| A dribble / 1v1 | BACK-CU or DUEL | SIDE when the direction must be read |
| Offside / tactics | TOP (positions + line) | WIDE-HIGH freeze-frame |
| Reaction / emotion | MID2 face-on, slow push | — |
| Suspense before the end | SKY | Silence + heartbeat |
| Consequence (social, rank) | PIP / PANEL | — |

Rule: **never two consecutive shots from the same camera setup** (same height and same yaw) unless the second is a
deliberate push-in on the first.

## 4. Composition rules (from the frames)

- Top ≈ 20 % of the frame is free for the caption (sky, crowd or dark). In every OTS the goal sits at ≈ 30–40 % of the
  height, under the text.
- Hero in OTS: bottom centre, feet at ≈ 90–95 % of the height, ≈ 25–30 % of the frame tall, ball on the open side.
- Thirds: in HERO-LOW and DUEL the hero sits on a vertical third, never dead centre; the target is on the other third.
- Depth: every pitch shot has 3 layers: a big foreground (hero, post, ball), a mid layer (the action) and a background
  (crowd or trees). A shot without a foreground layer is the WIDE-HIGH only.
- Players never touch the frame edge, except a deliberate cut-off foreground (C, D, L, the post in E).
- Lines and goal stay visible in every pitch shot (our rule); with yaw they become diagonals, which is the point.

## 5. Camera motion and transitions

- Static camera: PANEL, TOP and MACRO.
- Every other shot: one **push** of 15–30 % over the shot, aimed at the *target* (goal, ball or face), not the frame
  centre. Ease-out. Lateral pan only to follow a moving ball (ex1 D).
- Shake 4–8 px only on contact (kick, save, tackle, whistle), decaying in ≈ 0.2 s.
- Transitions: hard cuts. On a strike: MACRO → BALL-FG → GOAL-REV in about 1 s, each a hard cut. No dissolves.
- **Screen direction (continuity):** our attack goes *up the screen* (away from the camera) in every forward shot.
  GOAL-REV is the only reverse: mirror X as well so the left post stays left in the viewer's mind, and cut into it only
  from a shot where the ball is already travelling toward the goal. In SIDE shots the attack goes left → right, always.

## 6. Director checklist per scene (write it in SCRIPT.md before coding)

For every scene, one line each:
1. What happens (one action).
2. What the viewer must feel.
3. Shot code (§2) + why.
4. Camera: X, height, horizon, yaw; target of the push.
5. Positions of every player and the ball, in metres (`PRODUCTION_RULES.md`).
6. Static or push; any shake.
7. Cut into the next scene: what links them (ball direction, eyeline, sound).

## 7. Engine work to unlock the new shots (`ep6/src/persp.py`, `style.py`)

In order of value per effort. None of it changes existing episodes: each is a new function or an optional argument
that defaults to today's behaviour.

1. **`push(u, T, X, Z, Y, amount)`**: aimed push-in. Projects the target with `c.p`, then calls `zcam` with
   `cx, cy` = target and `z = 1 + amount * ease_out(u/T)`. Cheap. Biggest visible gain.
2. **Low and high presets**: `macro_cam()`, `sky_cam()`, `hero_low_cam()`: just new `Cam` heights and horizons.
   `backdrop` must accept a horizon near the bottom (SKY); this failed before with a negative horizon, so clamp it.
3. **TOP board**: a 2D pitch on navy with top-view heads and dashed arrows. Pure UI drawing.
4. **PIP**: render a scene into a phone frame on `navy_bg`.
5. **GOAL-REV**: a `mirror=True` flag in `world()`: transform X → −X, Z → Zg_back − Z, draw `goal3d(..., back=False)`
   near the lens and players in front view. Needs a check that ball and players keep their positions.
6. **Yaw**: `Cam(yaw=θ)` rotates (X, Z) before projecting. `pitch_persp` stripes are horizontal screen bands today and
   must become projected world polygons. Lines and goal already go through `c.p` and work as they are.
7. **Side-view sprites**: `person(view="side")` with run, kick and stand. The largest job, and the only way to get true
   SIDE shots. Until then, yaw ≤ 35° with front/back sprites still reads correctly.

Before a new shot type is used in an episode, render a test frame of it next to its reference frame from
`shot_types.png` and compare.

## 8. Status (2026-12-08)

Steps 1–4 are built in `ep6/src/cine.py` (new file; EP1–EP17 don't import it):
`aim_box` / `aim_world` / `hd_crop` (aimed push), `ground_world` + `kick_rig` (MACRO), `sky_world` (SKY),
`Board` (TOP), `phone_replay` (PIP). Test fragments: `ep18/tests/cams.py` → `ep18/out/tests/`, checks:
`ep18/tests/check_cams.py` (all OK). Not used in an episode yet: waiting for the creator's verdict on the tests.
Strike = whole-body animation (`kick_plan` / `kick_body` / `draw_body_kick`, sections 2c and 2e of `cine.py`).
**Rule: we animate OUR hero, we don't build a new one from his pixels.** The back-view sprite is cut at its joints into
its own crops (head, shirt, shorts, thighs, shins + boots, upper arms, forearms); every joint length is measured on the
sprite (thigh 5 px, shin 5 px to the ground row, arm 4 + 6 px, legs 6 px and shoulders 14 px apart); each part is drawn
at ONE scale, turned about its joint and chained on screen from the pelvis, so it is never stretched and no joint
floats. A limb pointing at the lens may only look shorter (foreshortening, down to 60 %). Standing, the rebuilt hero
is the original sprite (checked pixel by pixel). Phases: PREP (looks at the target, weight onto the kicking foot,
shoulders open to the target) → STEP (plant foot steps beside the ball, lands before the contact; kicking leg pushes
off and draws back, hips wind up) → STRIKE (toe on the back of the ball, opposite the flight; body over the ball,
plant-side arm out wide, eyes on the ball) → FOLLOW (leg carries on toward the target, hips turn through, arms swap)
→ RECOVER / SET (kicking foot lands ahead, plant foot steps up, upright, square to the target). Feet on the grass
never slide. Checks: `ep18/tests/check_cams.py` (mechanics + the hero's look); review: `ep18/out/tests/FRAMES.md`.
Limits: a true 90° side kick needs side-view sprites (step 7, postponed). For a chip the leg lifts at most 20°; the
ball's height comes from the low contact point.
Supporting players = a separate light layer, `ep6/src/life.py` (`Player`), test 6 in `ep18/tests/cams.py`. It never
touches the hero's kick code (his frames are checked against `ep18/tests/hero_hashes.json`). Same sprite-part renderer,
so everyone keeps his own sprite; gloved keepers take the shirt from the gloveless sprite and the gloves ride on the
forearms. Idle: breathing, weight shift, small foot adjustments, head turns toward the ball. Roles: a defender holds
until the pass, then closes down; a receiver gets ready and starts his run just before the kick; the keeper stays on
his line and shifts with the ball. Each player has his own seeded rhythm (no synchronous loop); feet are planted
(steps, never slides). Limits: front/back sprites only (no side-view run yet).
**Team animation standard v1** (adopted 2026-12-08): `ep18/TEAM_ANIMATION_STANDARD.md`. Supporting players in new
scenes are animated by that standard (test 6 is the reference, fingerprinted in `ep18/tests/team_standard_v1.json`);
the hero stays as he is. The standard changes only deliberately, after visual approval, as a new version.
