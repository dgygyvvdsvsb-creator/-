# EP19 — fixes after render 2 (checked with short clips, no full render)

Full renders used: 2 of 5. ElevenLabs: 0 credits. Nothing published. Script, events, score and scene lengths unchanged (67.8 s).

## Must-fix
| # | Scene | Before (render 2) | Now | Where |
|---|---|---|---|---|
| 1 | s07 | Dante's slide reached the ball as Leo received it; the ball rode on Dante for ~0.2 s: read as a tackle | Leo receives 13.85, winds up, shoots 14.20; the ball is 1.4 m clear of his foot; Dante's outstretched leg meets it 14.32 (4 frames later); it loops up and away on the side of his leg, never over his body | positions19 `ball_A`, Dante path; stage5 `special_A` slide timing |
| 2 | s21 | ball drawn over Kai's gloves at 48.77 | Kai is still set (ready) when the ball passes him (25.20); take-off frame 25.25, dive 25.32–25.70: beaten by pace, no contact | stage5 `special_B`, `DIVES`, new `tilt()` |
| 3 | s17 | #3 looked at the camera on "#3 LOOKS AT THE GRASS" | eyes cast down, chin dropped 1 px (`head_down`) | stage5 `head_down` |

## Wanted
| # | Scene | Now | Where |
|---|---|---|---|
| 4 | s02 | heavy touch 2.4 m (was 1.3 m) over 1.0 s, dying on the grass; #3 freezes 0.35 s, then chases 1.6 m; shield spot, #17's approach and the sole-drag moved with it | positions19 `ball_A`, N3 + N17 paths |
| 5 | s07 | camera behind Leo, looking toward Kai's goal: the goal is in frame from the first frame; Leo and Dante apart on screen; push-in 1.45 | stage6 `CAM`/`ZOOM` s07 |

## Minor
- Keepers' take-off: set → tilted 30° (3 frames YOU, 2 frames Kai) → dive. FBS transitions: `ready→takeoff→dive` added.
- s04 card: #3's disc pushed clear of #17's (diagram only).
- s17: the held ball no longer draws a second shadow under YOU.
- s23: the board shows only the score; "HALF-TIME." is the caption only.
- s26: a slow 4 % push-in of the background behind the cards.

## Checks run
- positions19: 0 critical / 0 major in every shot (A: 5 minor).
- continuity19: OK in every shot. test_fbs: 21/21. guard19: OK (nothing outside ep19/, fbs/, rules/).
- Clips (out/tests/render3_fixes): c01_frame0 0/0/0, c07_slide 0/0/1, c12_realtime 0/0/1, c16_getup 0/0/1, c20_goal 0/0/2, c26_vote 0/0/0 (critical/major/minor pose transitions; minors = turn flips).
- Frame by frame (30 fps): s07 14.10–14.53, s21 25.15–25.58, the save 8.87–9.30, s02 2.40–3.80 (key frames). Key frames only: s17, s04, s23, s26.
- render1 and render2 files unchanged.
