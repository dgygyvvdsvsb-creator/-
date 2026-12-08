# Team animation standard — v1

Status: **adopted** (approved by the creator, 2026-12-08). Reference commit: `d0880cf`.
All further work on supporting-player animation starts from this version.
**The hero is out of scope: his animation (`cine.py` sections 2c/2e, `kick_body`, `draw_body_kick`, cameras, phases)
is not touched by this standard and must stay pixel-identical** (`ep18/tests/hero_hashes.json`).

## Reference material

- Video, after: `ep18/out/tests/test_team.mp4` · before (still sprites): `ep18/out/tests/test_team_before.mp4`
- Contact sheets: `ep18/out/tests/review/team_before_after.png`, `team_players_after.png`, `team_idle_referee.png`
- Every frame: `ep18/out/tests/frames/test_team/` (see `ep18/out/tests/FRAMES.md`)
- Code: `ep6/src/life.py` (the layer), `ep18/tests/cams.py` → `TEAM` (test 6 roles)
- Fingerprints of the reference: `ep18/tests/team_standard_v1.json` (every supporting player, every frame of test 6)

## 1. Principles

1. A separate, light layer for everyone who is not the hero. It never calls or changes the hero's kick code.
2. Every player is drawn from **his own sprite** (front or back view), cut into the same parts as the hero, each part at
   one scale, never stretched. No new characters, no redrawn pixels. Gloved keepers: shirt from the gloveless sprite,
   gloves ride on the forearms (hand 1 px lower).
3. Nobody is frozen: something changes on screen at least every 0.5 s.
4. Nobody moves without a football reason: idle players stay on their spot; movement comes from the role.
5. Feet are planted: a foot on the grass never slides; position changes are steps (walk: one foot in the air at a time;
   run > 1.2 m/s: a flight phase is allowed).
6. Every player has his own seeded rhythm, so the team never moves in one synchronous loop.

## 2. Idle motion (every player, values of v1)

| Motion | Value |
|---|---|
| Weight shift (pelvis sway) | ±2.2 cm, own period 2.3–3.7 s (×0.4 in the ready stance) |
| Breathing | ±0.8 cm, own period 2.8–4.4 s |
| Arm drift | ±1.2 cm |
| Foot adjustment | every 1.8–3.5 s, ≤ 4 cm sideways / 5 cm forward-back, 0.30 s, lift 3 cm |
| Head | turns (−1 / 0 / +1 sprite look) toward what he follows, own delay 0.10–0.22 s |
| Lean | 4° (+10° ready stance, +8° at full run) |

Ready stance (`stance` 0→1): knees bent 5 cm, feet 7 cm wider, arms out 11 cm and forward 10 cm.

## 3. Roles (as in test 6)

| Role | Behaviour | Checked |
|---|---|---|
| Idle (referee) | stays exactly on his spot; breathing, sway, foot adjustments, glances at the ball | not moved, sway 0.5–5 cm |
| Defender (Kai) | ready stance, holds his position until the pass; reacts 0.25 s after it and closes the receiver down over 1.3 s; head follows the ball | holds till the pass, distance to receiver shrinks, head on the ball |
| Receiver (Leo) | ready stance 1 s before the kick; starts his run 0.55 s before contact (visibly moving 0.47 s before), arrives with the ball; relaxes 0.2 s after receiving | starts before the kick, meets the ball, ready stance |
| Goalkeeper (Dante) | stays on his line in a ready stance; shifts with the ball (¼ of its X, at most ±1.2 m, 0.15 s behind); eyes on the ball | on the line, shifts, eyes on the ball |

## 4. Checks (must all pass: `python3 ep18/tests/check_cams.py`)

- Hero unchanged: hero frames pixel-identical to `hero_hashes.json`.
- Identity: each supporting character rebuilt from his parts = his sprite (< 6 % edge pixels).
- Never frozen, limb lengths = the sprite's, feet never slide, no synchronous loop (sway correlation < 0.8).
- Role logic as in section 3.
- **Standard unchanged:** test-6 frames of every supporting player identical to `team_standard_v1.json`.

## 5. Changing the standard

The standard is changed only deliberately and after visual approval:
1. make the change on a test scene, render before/after contact sheets;
2. after approval, run `python3 check_cams.py --rebaseline-team`, rename the fingerprint file to the new version
   (`team_standard_v2.json`, also in `check_cams.py`), bump the version and the reference commit here.

Without approval, a failing "standard unchanged" check means an unintended change: fix the code, not the fingerprints.

## 6. Known limits of v1

- Front/back sprites only: a run across the screen has no side-view sprite yet (postponed with the side camera).
- Head turns use the sprite's three looks (left / straight / right), no in-between.
