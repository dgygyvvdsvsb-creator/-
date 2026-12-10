# EP19 — Stage 8: scene 21 (KAI COMES OUT)

## Variants tried (frames at game time 24.4–27.37, phone size)
| variant | camera | result |
|---|---|---|
| stage 7 (was) | behind Kai's net, low `SCam(1.0,45.0,2.4,360,down)` | net grid fills ~70 % of frame, Leo/Kai tiny |
| A1/A2/A3 | behind the shooter, `z0` 18.5–20.5 | goal, Kai and ball clear; but #3 runs past the lens at the end (giant head bottom-right) or Leo is cut at the right edge |
| **FINAL** | behind the shooter, camera ahead of #3 and #8: `SCam(1.8, 21.0, 3.4, 560, f=760)`, zoom 1.0→1.2 on Leo–Kai | Leo, Dante, Kai, ball and the goal visible all 3 s; the ball is seen entering the net; no near-camera intruder |
| rejected | Kai's side, high (`down=True`, camH 5–6.5) | Leo/Kai big, but the goal being scored in is behind the camera and the far goal on screen is YOU's goal — reads as the wrong goal |

## Files
- `tests/stage6_scenes.py`: CAM["s21"], ZOOM["s21"] only. SCRIPT_v2, positions, timing unchanged.
- `out/tests/stage8/c20_goal.mp4` (s19–s22, 11.6 s, TEST), `strips/s21_final.png`, `strips/s21_compare.png`.

## Checks
- c20_goal pose transitions: 0 critical / 0 major / 1 minor (N8 turn flip, s19, existing).
- positions19: 0 CRITICAL / 0 MAJOR; continuity19 OK; test_fbs 21/21; guard19 OK; budget 67.8 s; full renders 0 of 5.
- Looked at: 14 frames incl. both cuts (s20→s21 f185/f186, s21→s22 f275/f276) + 7-frame variant strips.

## Known trade-off
s20 and s22 look from Kai's end (−z); s21 now looks from the shooter (+z): a reverse-angle cut. No left/right action spans the cut and the goal is in frame from the first s21 frame, but the attack direction on screen flips (toward camera → away).
