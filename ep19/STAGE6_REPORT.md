# EP19 — stage 6: scene tests (gestures, slide, s16, frame 0, s12–s15, risks)

Final edit and full render: **not done, not allowed yet.** Full renders used: **0 of 5**
(`python3 ep19/src/budget19.py status`). ElevenLabs credits: **0**. Nothing published.
Story order of SCRIPT_v2 unchanged; screen total still **67.8 s** (`budget19.py plan ep19/scenes_v2.json`).

## Evidence (ep19/out/tests/stage6/)
| file | what it shows |
|---|---|
| `EP19_stage6_tests.mp4` (45.2 s, TEST bar on every frame) | the six clips below joined |
| `c01_frame0.mp4` s01–s02 | frame 0, the pass, arrival at #3 on the cut, heavy touch |
| `c07_slide.mp4` s07–s08 | Dante's slide inside the scene, loop to Kai, #17 close-up |
| `c12_realtime.mp4` s12–s15 | steal, 2 on 1, save — at real speed |
| `c16_getup.mp4` s15–s17 | YOU gets up off camera, ball in his hands when we come back |
| `c20_goal.mp4` s19–s22 | #3 → #8 → Leo, goal, Leo's gesture |
| `c24_order.mp4` s24–s25 | Kai's order with the gesture |
| `strips/g1…g7` | before / during / after frames (gestures, slide, get-up, frame 0, s13/s20, s05 caption) |
| `sheet_1…5.png` | all 26 scenes, 3 frames each, at phone size |

## Fixes in this stage
1. **Frame 0 (s01):** the ball was hidden behind YOU's body. Camera moved to his right side and higher; the
   dribble touch now runs off his right foot (0.25 m to the side). Frame 0: ball at YOU's foot; pass 1.35 s;
   ball at #3 2.35 s; cut 2.40 s.
2. **s03:** players were tiny → push-in 1.5 on #3.
3. **s13 "#17 KNEW.":** #17 was seen from behind → camera now from our goal; he comes at the camera, face visible, with the ball.
4. **s14 "TWO ON ONE":** #6 started at the camera position (cut off) → camera 4.5 m further back and higher;
   #17, #6, #3 and YOU all in frame.
5. **s15 save — logic error found:** YOU started his dive 0.18 s *before* #6 shot (a guess, against
   "YOU STAY ON YOUR FEET"). Now he stays set until the shot (8.88 s) and dives at 8.90 s.
6. **s16 → s17:** s17 had no YOU and no ball (and a stray head at the lens). Now s17 opens on YOU holding the
   ball (front), then cuts to his eyes: Leo covered by Dante, slow pan to #3 looking at the grass.
7. **s20:** slow push-in on Leo (1.0 → 1.45) for the check and spin; ball readable as it comes.
8. **s22 Leo's gesture:** was shot from in front, the arm read as a wave toward camera. Camera now behind Leo:
   his raised arm and #3 in the distance in one frame.
9. **s24 Kai's gesture:** Kai was hidden behind #8 and #17 was out of frame during the order. Kai stands 1.9 m
   wider; wider camera with a light push-in on Kai–#17; Kai, #17 and #3 all in frame.
10. **Dante's slide (s07):** after the slide he "sat" seen from behind = read as standing. He now sits facing the
    ball's loop (front view).
11. **One-frame poses at cuts (MAJOR flicker):** #17 at s14/s15 and Leo at s20/s21 showed a pose for one frame
    because a kick began/ended 1–2 frames from the cut. Kick timing now snaps to the cut.
12. **s05 caption:** "THE SPACE #17 LEFT." (see `strips/g7_s05_caption.png`).

## s05 caption — both variants
- **THE SPACE #17 LEFT. (used):** #17 left his man #8 to press #3; #8 receives in that empty zone. Accurate — it names the zone the pass goes into.
- **THE MAN #17 LEFT.:** also accurate, but it names the player, not the space; the next line "#8 HAS TIME." already says it.

## s12–s15 in real time (c12_realtime.mp4)
Checked frame by frame every 0.1 s; the clip is at real speed (no speed-up).
- Steal at 3.25 s comes 0.25 s after the s12→s13 cut: the eye needs ~0.3–0.5 s to find the new frame.
  **Proposal:** s12 2.6 s / s13 2.6 s (cut at 2.6). Total unchanged.
- #6's shot at 8.88 s comes 0.68 s after the s14→s15 cut: readable. No change proposed.
- Pass #17 → #6 at 8.4 s is 0.2 s after the cut: readable only as "the ball is now at #6".
  **Proposal:** s14 2.7 s / s15 2.9 s (cut at 7.9). Total unchanged.
Not applied — waiting for approval (scene lengths are part of the approved plan).

## Checks run (all on the current code)
| check | result |
|---|---|
| `storyboard/positions19.py` | all sequences 0 CRITICAL / 0 MAJOR (MINOR: M27 2, M38 1, B 17) |
| `tests/continuity19.py` | OK all sequences (player ≤ 0.19 m/frame, ball ≤ 0.92 m/frame) |
| pose transitions, 6 clips | 0 CRITICAL / 0 MAJOR; MINOR: one turn-flip per clip (runner turning) |
| `fbs/test_fbs.py` | 21/21 |
| `tests/guard19.py` | OK: nothing outside ep19/, fbs/, rules/ changed; no EP01–EP18 imports fbs |
| `src/budget19.py` | 67.8 s, inside 60–70; renders 0/5 |

## How each motion was checked
I cannot play video. "Watched whole" below means: every frame of the clip exists and was checked by the
transition recorder, and I looked at dense frame sheets (every 0.1 s) of the moment.
- **Dense frame-by-frame (0.1 s) + automatic:** frame 0 → pass → arrival (s01/s02); steal (s12/s13); 2 on 1 and
  save (s14/s15); YOU's get-up off camera (s15–s17).
- **Key frames only (before / during / after) + automatic:** Dante's slide (6 frames); Leo's gesture (5);
  Kai's gesture (6); s13; s20 (5); s05 caption.
- **Sheets only (3 frames per scene) + automatic:** montage s09–s11, s18, s19, s21, s23, s25, s26.
- **Not tested in this stage:** sound, voice, s04/s23/s26 animation timing (UI only, unchanged).

## Remaining issues
1. **Kai's gesture** is small on a phone (raised glove, no finger visible — he is a keeper). Option: a 1.0 s
   close-up of Kai inside s24 (no time change).
2. **Dante sitting** reads only fairly: the engine's sit pose is a front view with short legs.
3. **s20 end:** at Leo's first touch (24.3 s) the ball is behind Dante for ~0.3 s.
4. **s25 / s01:** YOU's shoulder/head at the frame edge is large and cut — intended over-the-shoulder, but strong.
5. **Score chip** sits over the ad boards (y 282) — readable, minor.
6. **Turn-flips** (a runner switching front/back view while running): 5 MINOR, engine has no side view.
7. Proposals above for the s12/s13 and s14/s15 cuts.
