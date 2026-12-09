"""Stage 4 · animation transitions. python3 ep19/tests/stage4_transitions.py
Logs the pose every player is drawn in, every frame, for EP18 scenes 7, 14 and 16, in two versions:
  EP18 = frames18.team's rule (run if storyboard speed > 1.2 m/s else stand, face = team side),
  EP19 = fbs19.team (pose from the Track: stand / walk = half stride / run, face from the run).
Then the transition checks (jump_pose, flicker, turn_flip) and the count of stand<->run switches.
Only scene 7 carries EP18's own kick/keeper overrides; in 14 and 16 the kicks, header and catch are drawn by EP18's
scene code, which this test does not run, so those shots show the movement layer only.
Output: ep19/out/tests/stage4_timeline.png (one row per player; grey stand, blue walk, green run, yellow other, red tick = flip).
"""
import os

from PIL import Image, ImageDraw

from common import X, E, F, P, OUT, board, over7

FPS = 30
SHOTS = {"7": over7, "14": lambda g: {}, "16": lambda g: {}}
COL = {"stand": (120, 120, 120), "walk": (60, 130, 200), "run": (60, 200, 90)}


def old_rows(sid, over_fn):
    rows = {}
    s = next(x for x in P.SHOTS if x["id"] == sid)
    for i in range(int(s["dur"] * FPS) + 1):
        g = i / FPS
        ov = over_fn(g)
        for n in s["paths"]:
            o = ov.get(n) or {}
            pose = o.get("pose") or ("run" if F.speed(sid, n, g) > 1.2 else "stand")
            face = o.get("face") or ("up" if P.TEAM[n] == "G" else "down")
            rows.setdefault(n, []).append((i, pose, face))
    return rows


def new_rows(B, sid, over_fn):
    B.rec = X.transitions.Recorder()
    s = B.shots[sid]
    c = E.cam7(0.0)
    for i in range(int(s["dur"] * FPS) + 1):
        g = i / FPS
        X.team(B, sid, g, c, frame=i, over={k: v for k, v in over_fn(g).items() if v}, ball=False)
    tr = B.tracks(sid)
    # for the timeline only: a 'run' sprite at walking pace is a walk (half stride)
    return {n: [(f, "walk" if p == "run" and tr[n].state(f / FPS)["gait"] == "walk" else p, d) for f, p, d in v]
            for n, v in B.rec.rows.items()}


def check(rows):
    r = X.transitions.Recorder()
    r.rows = {n: [(f, "run" if p == "walk" else p, d) for f, p, d in v] for n, v in rows.items()}
    return r.check(FPS)


def switches(rows):
    return sum(1 for v in rows.values() for a, b in zip(v, v[1:]) if {a[1], b[1]} in ({"stand", "run"}, {"stand", "walk"}))


def main():
    B = board()
    tl = []
    print("== stage 4 · transitions")
    for sid, fn in SHOTS.items():
        o, n = old_rows(sid, fn), new_rows(B, sid, fn)
        io, inn = check(o), check(n)
        print(f"\n-- scene {sid}: stand<->run switches EP18 {switches(o)}, EP19 {switches(n)}")
        X.checks.report(io, f"scene {sid} EP18 rule")
        X.checks.report(inn, f"scene {sid} EP19 / FBS")
        tl.append((sid, o, n))
    draw(tl)


def draw(tl, px=3, rh=12):
    names = list(P.TEAM)
    W = max(len(next(iter(o.values()))) for _, o, _ in tl) * px + 70
    H = len(tl) * (2 * len(names) * rh + 50)
    im = Image.new("RGB", (W, H), (16, 16, 24))
    d = ImageDraw.Draw(im)
    y = 4
    for sid, o, n in tl:
        for tag, rows in (("EP18", o), ("EP19", n)):
            d.text((4, y), f"s{sid} {tag}", fill=(255, 255, 0))
            y += 14
            for name in names:
                v = sorted(rows.get(name, []))
                d.text((4, y), name, fill=(220, 220, 220))
                for k, (f, pose, face) in enumerate(v):
                    d.rectangle([66 + f * px, y + 1, 66 + f * px + px - 1, y + rh - 3], fill=COL.get(pose, (230, 200, 40)))
                    if k and face and v[k - 1][2] and face != v[k - 1][2]:
                        d.rectangle([66 + f * px, y - 1, 66 + f * px + 1, y + rh - 1], fill=(240, 50, 50))
                y += rh
            y += 4
        y += 6
    out = os.path.join(OUT, "stage4_timeline.png")
    im.crop((0, 0, W, y)).save(out)
    print("  ->", out)


if __name__ == "__main__":
    main()
