# EP19 — render 2 review

Render 2: `out/render2/EP19_render2_novoice.mp4` (67.8 s, no voice, SFX, −18.8 LUFS / −1.3 dBTP).
Render 1 unchanged since commit 41f0cc4. Full renders used: 2 of 5.

## Checks
- Pose transitions, whole episode: 0 critical / 0 major / 8 minor (run turn-flips).
- All 136 frames at 0.5 s looked at by me; independent QA agent (frames + 30 fps strips): READY NO.
- I re-checked the agent's MAJOR items at 30 fps myself (s07, s21, s02).

## Render-1 fixes — confirmed in render 2
heavy touch freeze + caption on the touch; ball held in the gloves; goal into the back of the net with bulge and
push-in, chip flips on the goal; vote UI x ≤ 605, y ≤ 1082, card 1 pulses; Dante chases facing the goal; score chip
in the montage and at half-time; save: YOU starts the dive 2 frames after the ball leaves #6's foot.

## New MAJOR findings (not fixed yet — need the user's decision)
| # | where | finding | verified by me at 30 fps | proposed fix (story unchanged) |
|---|---|---|---|---|
| 1 | s07 15.0–15.6 s | Leo's shot is not visible: Dante's slide reaches the ball as Leo receives it (shot 14.05, deflection 14.09 game); the ball rides on Dante's body ~0.2 s | yes | Leo: visible wind-up and kick ~0.25 s before the block; Dante's leg meets the ball 2–3 frames after it leaves Leo's foot; deflection leaves at once |
| 2 | s21 48.73–48.83 s | the ball passes over Kai's gloves in the dive — reads as a keeper error, not "LEO IS FASTER" | yes (ball and gloves overlap at 48.77) | Kai's dive one ball-width behind the ball's path (fingertips miss), a 2-frame take-off pose |
| 3 | s17 38.0–39.4 s | "#3 LOOKS AT THE GRASS" — #3 looks into the camera | yes (held pose) | head-down pose for #3 (EP19 layer) |
| 4 | s02 2.4–3.6 s | heavy touch still small: ~1.3 m, dies in ~0.3 s, then the ball drifts back toward #3 | partly: the ball goes away and dies, the backward drift is the control snap | longer roll (2.5–3 m, slower decay), #3 takes 3–4 steps after it; s03 positions move with it |
| 5 | s07 14.2–16.8 s | the attack is filmed toward YOU's goal; Kai's goal is not in frame before the block | geometry is correct; readability is the issue | pan/camera so Kai's goal is in frame before the block |

## MINOR (agent)
both keeper dives jump from upright to flat in one frame; s04 card #3's disc hidden under #17; pitch looks short in
some wides; s06 ball between #8's legs from behind; s17 YOU has two shadows; s23 "HALF-TIME." twice; vote end card
~7 s with little motion.
