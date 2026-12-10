# EP19 — stage 7: final pre-render visual check

Final edit and full render: **not done, not allowed yet.** Full renders used **0 of 5**. ElevenLabs credits **0**.
Nothing published. SCRIPT_v2 story and order unchanged.

## Duration (`python3 ep19/src/budget19.py plan ep19/scenes_v2.json`)
**67.8 s** total, inside the 60–70 s target. Changed scene lengths (total unchanged):
s12 3.0 → **2.6**, s13 2.2 → **2.6**, s14 3.0 → **2.7**, s15 2.6 → **2.9**.

## Evidence (ep19/out/tests/stage7/)
- `EP19_stage7_tests.mp4` (45.5 s, TEST bar) = c01_frame0, c07_slide, c12_realtime, c16_getup, c20_goal, c24_order.
- `strips/g1…g7` before / during / after frames; `sheet_1…5.png` all 26 scenes at phone size.

## Fixes
1. **Cuts s12/s13 at 2.6 s, s14/s15 at 7.9 s.** The steal (3.25) now comes 0.65 s after the cut, the pass
   #17 → #6 (8.40) 0.50 s after. Captions moved with the action: "#17 KNEW." 0.8 s into s13 (after the steal),
   "LOW." at the shot (1.0 s into s15), "HELD." at the catch (1.5 s). (`strips/g2`, `g3`)
2. **Save causality.** #6 strikes at 8.88. Frames 8.867 / 8.90 / 8.933 / 8.967 / 9.00 / 9.033: YOU still set,
   the ball visibly leaving #6 (2 m out by 9.03). YOU's dive starts 9.05 (first dive frame 9.067), the ball
   reaches his hands 9.30. To make that possible the shot is a side-foot finish of 0.42 s (≈13 m/s) instead of
   0.27 s (20 m/s, which left no human reaction time). Same shot, same corner, same result. (`strips/g1`)
3. **Kai (s24).** Push-ins of 1.2 and 1.35 were tested: each one cuts Kai or #3 out of the frame while he
   points, so no push-in. Instead the camera is re-centred (horizon lower, 0.6 m to the right): Kai, #17
   and #3 are all in frame for the whole order, and the players sit mid-screen, not in the top third. (`strips/g6`)
4. **Dante after the slide (s07).** No sitting pose any more: the slide sprite keeps rotating to 75°, so he
   ends flat on the grass with the tackling leg out until the cut; in s08 he gets up off the main action.
   Only EP19 code changed. (`strips/g4`)
5. **s20 ball.** From our side Dante stood exactly between the camera and Leo (no sideways camera position
   separates them, the engine cannot turn the camera). s20 is now shot from Kai's end: Leo is nearer than
   Dante, the ball at his foot nearer still: visible in every frame through the first touch and the spin,
   with a slow push-in on Leo. (`strips/g5`)
6. **Score chip.** Moved from the ad boards (y 282, left) to a small centred chip under the episode banner
   (y 100–132): never over the boards or the play. (all sheets)

## Re-checks (all on the current code)
| check | result |
|---|---|
| `storyboard/positions19.py` (motion, contact, tactics, FBS 1.0) | all sequences 0 CRITICAL / 0 MAJOR; MINOR: M27 2, M38 1, B 17 |
| `tests/continuity19.py` (ball and players frame to frame) | OK, all sequences (player ≤ 0.19 m/frame, ball ≤ 0.92 m/frame) |
| pose transitions in the 6 clips | 0 CRITICAL / 0 MAJOR; 1 MINOR turn-flip per clip |
| `fbs/test_fbs.py` | 21/21 |
| `tests/guard19.py` | OK: nothing outside ep19/, fbs/, rules/ and the allowed guides changed since 5bc0b20; no EP01–EP18 imports fbs |
| `src/budget19.py` | 67.8 s; renders 0 of 5 |

EP01–EP18 and the shared engine (ep6 style/persp, ep17, ep18 frames18): no change since the rollback point
5bc0b20. The only file under ep18/ changed since then is `ep18/PUBLISH.md` (the publication links,
before the FBS work; on guard19's allowed list).

## How each motion was checked
I cannot play video; "frame by frame" = individual frames at 30 fps looked at.
- **Frame by frame:** the save (8.867–9.30, every frame around the shot), both cuts in s12–s15, frame 0 → arrival at #3.
- **Key frames (6–9 per action) + automatic:** Dante's slide and the s07/s08 cut, s20 (8 frames incl. the
  first touch), Kai's order (7), #3 → #8 → Leo → goal → point (9).
- **Phone sheets (3 frames per scene) + automatic:** all other scenes, including the montage and s23/s26 UI.
- **Automatic only:** turn-flips, contact distances and speeds between the frames I looked at.
- **Not checked:** sound and voice (not made yet).

## Retention pass (sheets)
Every scene changes something within 1.5–3 s: a pass, a steal, a save, a cut to a new angle or a caption.
Low point s16–s17 (held ball, nobody free), re-hook s18 ("AGAIN"), payoff s21 (1–1), twist s24–s25 (the order
#3 does not hear), vote s26. No static stretch over 3 s outside the end card.

## Remaining issues
1. **s21 "KAI COMES OUT":** shot from low behind the net; Leo and Kai are small on a phone (not changed in this stage).
2. **Kai's gesture** stays modest: a raised orange glove. A keeper's glove has no visible finger.
3. **s25 / s01:** YOU's head and shoulder very large at the edge (intended over-the-shoulder).
4. **Turn-flips:** 5 MINOR (the engine has no side view).
5. **The shot is now 13 m/s:** realistic for a side-foot finish from 6 m, but less "powerful" than before.
