# EP19 — render 1 review and fixes for render 2

Render 1: `out/render1/EP19_render1_novoice.mp4` (67.8 s, no voice, SFX, −18.8 LUFS / −1.2 dBTP). Kept unchanged.

## How it was checked
- All 136 frames at 0.5 s (4 contact sheets), by me.
- Independent QA agent on the same frames: READY NO, 6 MAJOR + 6 MINOR.
- Every MAJOR re-checked on the video at 30 fps before acting (frames at the disputed moments).

## MAJOR — verified and fixed (short clips in `out/tests/render2_fixes/`)
| # | finding | verified? | fix |
|---|---|---|---|
| 1 | heavy touch not readable | yes: #3 ran with the ball from the touch, gap ≤ 0.5 m; "HEAVY." came after the ball had stopped | #3 freezes 0.4 s, then chases (positions19 A path); "NOBODY KNOWS HIS FIRST TOUCH." moved to s01 at 1.2 s (ball in flight), "HEAVY." on the touch |
| 2 | "HELD." but ball beside gloves | yes | ball in the gloves at the head: (−1.9, 1.35, 0.35) |
| 3 | dive at the moment of the shot | **no** at 30 fps: shot 32.47 s, YOU set until 32.60, dive 32.67 (0.5 s sampling misled the agent) | none (stage-7 timing kept) |
| 4 | goal does not read | yes: ball stopped on the line by the post, chip flipped early | ball to the back of the net (−1.85, 41.25); EP19-layer net bulge; push-in on the net 25.15–26.3 s then back to Leo; chip flips at 25.85 |
| 5 | vote UI under TikTok's right buttons | yes: x 40–680 | cards and comment box x 24–604; card 1 pulses once "1" is typed |
| 6 | Dante runs backwards in s21 | yes: FACE B Dante "down" all scene | FACE B Dante turns "up" at 23.3 (he chases Leo) |

## MINOR — fixed
- score chip missing in the montage and at half-time: chips 14'/27'/38' · 0–1, HT · 1–1.
- static vote end: card 1 pulse.

## MINOR — left (not changed)
- s18: the ball leaves YOU's hands without a visible kick (his feet are below the over-the-shoulder frame).
- s17: YOU faces camera on "YOU LOOK FOR LEO"; #3's head not tilted on "LOOKS AT THE GRASS".
- s02/s08: header/caption near Kai far away.
- s24: Kai's talk has no mouth movement.
- frame 0: YOU set before the pass (stage-6 decision, approved).
- 7 run turn-flips (no side view in the engine).
- Leo leaves the frame for ~0.8 s during the goal push-in (the net has the focus).

## Checks after the fixes
positions19 0 CRITICAL / 0 MAJOR · continuity19 OK · test_fbs 21/21 · guard19 OK · plan 67.8 s ·
clips c01/c12/c20/c26: 0 critical, 0 major. Full renders used: 1 of 5.
