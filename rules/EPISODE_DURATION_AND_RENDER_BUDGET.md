# EPISODE DURATION & RENDER BUDGET RULES

Status: **in force from EP19** (the user's rule, 2026-12-09). Tool: `ep19/src/budget19.py`.
Related: `PRODUCTION_PIPELINE.md` (steps 9–15), `ANIMATION_QUALITY_RULES.md`, contradiction П2 in
`AUDIT_2026-12-09.md` (the older 63–75 s / 60–70 s figures; the user decides П2 separately, this file does not
close it).

## Purpose
Every episode fits the platform format, and is made with at most five full video renders.

## Duration (mandatory)
1. Hard maximum: **75 s** per episode. Longer only with the user's separate permission.
2. Target: **60–70 s**.
3. If the story beat fits well into 55–65 s, do not stretch it.
4. Never speed up an important football action just to save time (a shot still takes 0.6–0.8 s, a run keeps its
   real speed).
5. Never cut an important story beat, an emotional reaction or a piece of football logic to fit the time.
6. Plan the timing of every scene BEFORE the full animation, including intro, transitions, the ending (vote cards,
   follow/subscribe) and pauses.
7. No extra scenes without a reason.
8. Before every full render, show the user a table: duration of each scene + total (`budget19.py plan`).

## Render budget (mandatory)
A **full render** = the whole episode rendered to a video file (novoice or voiced). Five per episode:

| # | Purpose |
|---|---|
| 1 | first assembly and check |
| 2 | main fixes |
| 3 | improved version |
| 4 | final build |
| 5 | reserve for critical fixes |

- Do not spend a full render on what single frames, short test clips (one scene) or automatic checks can show.
- Before every full render: run the available checks (`positions.py`, FBS checks, `check_cams.py`, key frames).
- A CRITICAL error found → stop, fix, re-check with frames/clips, only then the next full render.
- A 6th full render needs the user's permission; `budget19.py render` refuses it without `--override "<reason>"`.
- Not counted: key-frame PNGs, contact sheets from existing videos, test clips of one scene, the TikTok/YouTube
  export of an already rendered video (re-encode only), audio mixes.

## Forbidden
- Stretching with empty pauses or repeated shots to reach 60 s.
- Speeding up a football action (fast-forward, fewer frames) to save time.
- Starting a full render without the duration table and the checks.
- Rendering the whole episode to check one scene.

## Examples
Right: s05 is 2.4 s too long → shorten the idle walk before the kick, keep the kick 0.7 s.
Wrong: s05 is 2.4 s too long → play the kick at 1.5× speed.
Right: the plan gives 58 s and every beat is told → ship 58 s (not below 55 s without a reason).
Wrong: the plan gives 58 s → add a 4 s slow pan to reach 62 s.

## Check criteria
- `budget19.py plan` prints OK / TOO LONG (> 75 s) / ABOVE TARGET (70–75 s) / SHORT (< 55 s).
- `ep19/RENDER_LOG.json` lists every full render with its number, time, reason and checks run.

## Engine limits
Rendering a 75 s episode takes ~9 min in this container; scene-level clips take 10–60 s. Duration is measured from
the scene table (`SCENES` durations) and confirmed with `ffprobe` on the rendered file.

## Status
Rules: in force. Tool: `ep19/src/budget19.py` (plan table, render log, limit of 5). Wired into EP19 production:
when EP19's scene table exists (it depends on the EP18 vote).
