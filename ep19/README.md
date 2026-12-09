# EP19 — FBS integration layer

The episode itself is not written yet: its story depends on the EP18 vote (1 LONG TO LEO / 2 SHORT TO #3).
This folder holds the layer that EP19's scene code will use, tested on EP18's storyboard (read-only).

## Stages (each switchable off, each tested on its own)
| stage | what | in `src/fbs19.py` | test |
|---|---|---|---|
| 1 motion | smooth paths (`fbs.Track`, carry through cuts), steps from distance, walk = half stride, facing from the run | `Board.tracks/pos`, `team()` | `tests/stage1_motion.py` → `out/tests/stage1_motion_s07.mp4`, `stage1_strip_N8.png` |
| 2 ball | the ball built from touches: separate dribble touches, passes arrive at the receiver's foot, airborne passes, hands | `Board.build_ball/ball` | `tests/stage2_ball.py` → `stage2_ball_s07.mp4`, `stage2_strip_N17.png` |
| 3 tactics | crowds, team depth/width, the script's passing lanes (open / blocked by whom) — checks only, the director still places players | `Board.check(..., expect=)` | `tests/stage3_tactics.py` → `stage3_lanes.png` |
| 4 transitions | every drawn pose logged per frame; jump_pose / flicker / turn_flip | `board.rec` | `tests/stage4_transitions.py` → `stage4_timeline.png` |

Duration and render budget: `src/budget19.py` (rules/EPISODE_DURATION_AND_RENDER_BUDGET.md); log in `RENDER_LOG.json`
(created by the first full render).

## Rollback
- per stage, without touching code: `FBS19_OFF=motion,ball,tactics,transitions python3 ...` → `team()` IS EP18's
  `frames18.team`, the ball is the storyboard's, no tactics/transition checks;
- whole integration: `git checkout 5bc0b20 -- fbs` (local tag `fbs-before-ep19`; pushing tags is refused, so use the
  commit id). EP01–EP18 never import `fbs` (`tests/guard19.py`).

## Checks
```
python3 fbs/test_fbs.py                 # unit tests of the FBS package
python3 ep19/tests/guard19.py           # EP01–EP18, engine and hero code unchanged since 5bc0b20
python3 ep19/tests/stage1_motion.py     # ~1 min each, writes short clips, not full renders
python3 ep19/tests/stage2_ball.py
python3 ep19/tests/stage3_tactics.py
python3 ep19/tests/stage4_transitions.py
python3 ep19/src/budget19.py plan --ep18
```
