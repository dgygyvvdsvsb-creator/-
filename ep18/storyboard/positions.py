"""EP18 production storyboard: positions of all eight players and the ball, shot by shot.

The single source for the coordinates in ep18/STORYBOARD_v4.md.
  python3 positions.py          -> run the checks
  python3 positions.py --sheet  -> also draw the top-down sheet (schematics, not episode frames)

Pitch 40 x 25 m. Our goal at Z = 0 (bottom), theirs at Z = 40. X: minus = left, plus = right, seen from our goal.
Goal 5 m wide (X -2.5..2.5). Penalty area 16 x 7 m (|X| <= 8, Z <= 7 at our end, Z >= 33 at theirs). Spot Z = 5 / 35.
Paths are waypoints (t, x, z) in GAME seconds; the screen time of each scene is in the storyboard text.
"""
import math, os, sys

GREEN = ["YOU", "N3", "N8", "LEO"]
PURPLE = ["KAI", "DANTE", "N6", "N17"]
ALL = GREEN + PURPLE
LABEL = {"YOU": "Y", "N3": "3", "N8": "8", "LEO": "L", "KAI": "K", "DANTE": "D", "N6": "6", "N17": "17"}
MAX_RUN = 8.5      # m/s, sprint
MAX_BALL = 30.0    # m/s
NEAR = 1.5         # m, a player "has" the ball

SHOTS = [
    dict(id="6", title="kick-off line-up", dur=0.0, paths={
        "YOU": [(0, 0, 1)], "N3": [(0, 0, 8)], "N8": [(0, -7, 12)], "LEO": [(0, 5, 17)],
        "KAI": [(0, 0, 39)], "DANTE": [(0, 0, 20.5)], "N6": [(0, 0, 28)], "N17": [(0, -6, 24)]},
        ball=[(0, 0, 20, "DANTE")]),
    dict(id="7", title="#17 shoots early, YOU catches", dur=4.6, paths={
        "YOU": [(0, 0, 1), (3.0, -0.3, 1.0), (4.6, 0.3, 1.2)],
        "N3": [(0, 0, 8), (4.0, -4.5, 6), (4.6, -4.5, 6)],
        "N8": [(0, -7, 12), (1.8, -3.5, 21), (4.6, -6, 19)],
        "LEO": [(0, 5, 17), (4.6, 5, 16)],
        "KAI": [(0, 0, 39), (4.6, 0, 36)],
        "DANTE": [(0, 0, 20.5), (0.4, 0, 20.4), (4.6, -1, 14)],
        "N6": [(0, 0, 28), (0.9, 0, 26), (4.6, 0, 24)],
        "N17": [(0, -6, 24), (3.0, -8, 18), (3.6, -8, 16.5), (4.6, -8, 15.8)]},
        ball=[(0, 0, 20, "DANTE"), (0.4, 0, 20, "DANTE"), (0.9, 0, 26, "N6"), (1.5, 0, 25.7, "N6"),
              (3.0, -8, 18, "N17"), (3.6, -8, 16.5, "N17"), (4.4, 0.3, 1.4, "YOU"), (4.6, 0.3, 1.4, "YOU")]),
    dict(id="8", title="YOU holds: Leo runs, #8 free short, Dante watches YOU", dur=5.0, paths={
        "YOU": [(0, 0.3, 1.2), (3.5, 0, 2.5), (5.0, 0, 3)],
        "N3": [(0, -4.5, 6), (5.0, 0, 9)],
        "N8": [(0, -6, 19), (3.0, -6, 10), (5.0, -6, 10)],
        "LEO": [(0, 5, 16), (2.5, 5, 17), (5.0, 6, 23)],
        "KAI": [(0, 0, 36), (5.0, 0, 37)],
        "DANTE": [(0, -1, 14), (4.0, 0, 21), (5.0, 0, 21)],
        "N6": [(0, 0, 24), (5.0, 2, 20)],
        "N17": [(0, -8, 15.8), (5.0, -7, 22)]},
        ball=[(0, 0.3, 1.4, "YOU"), (5.0, 0, 3, "YOU")]),
    dict(id="9", title="YOU goes long, Dante steps back and chests it", dur=1.8, paths={
        "YOU": [(0, 0, 3), (1.8, 0, 3)],
        "N3": [(0, 0, 9), (1.8, 0, 9)],
        "N8": [(0, -6, 10), (1.8, -6, 13)],
        "LEO": [(0, 6, 23), (1.8, 6, 27)],
        "KAI": [(0, 0, 37), (1.8, 0, 37)],
        "DANTE": [(0, 0, 21), (0.9, 2, 24), (1.8, 3, 25)],
        "N6": [(0, 2, 20), (1.8, 4, 19)],
        "N17": [(0, -7, 22), (1.8, -7, 21)]},
        ball=[(0, 0, 3, "YOU"), (0.5, 0, 3, "YOU"), (1.8, 3, 25, "DANTE")], air=[1]),
    dict(id="10", title="counter: #3 closes the pass, Dante goes himself", dur=3.0, paths={
        "YOU": [(0, 0, 3), (2.0, 0, 1), (3.0, -0.5, 1)],
        "N3": [(0, 0, 9), (1.5, 1, 10.5), (3.0, 1, 10.5)],
        "N8": [(0, -6, 13), (3.0, -5, 12)],
        "LEO": [(0, 6, 27), (3.0, 5, 20)],
        "KAI": [(0, 0, 37), (3.0, 0, 37)],
        "DANTE": [(0, 3, 25), (3.0, -2, 10)],
        "N6": [(0, 4, 19), (3.0, 4, 12)],
        "N17": [(0, -7, 21), (3.0, -6, 16)]},
        ball=[(0, 3, 25, "DANTE"), (3.0, -2, 10, "DANTE")]),
    dict(id="12", title="save, rebound, #6 scores 0-1 (scene 11 = top-down of this shot)", dur=1.6, paths={
        "YOU": [(0, -0.5, 1), (0.55, 1.5, 0.5), (1.6, 1.6, 0.4)],
        "N3": [(0, 1, 10.5), (1.6, 1.5, 7)],
        "N8": [(0, -5, 12), (1.6, -4, 9)],
        "LEO": [(0, 5, 20), (1.6, 4.5, 16)],
        "KAI": [(0, 0, 37), (1.6, 0, 37)],
        "DANTE": [(0, -2, 10), (1.6, -1.5, 7)],
        "N6": [(0, 4, 12), (1.15, 3, 4.3), (1.6, 2.6, 3.6)],
        "N17": [(0, -6, 16), (1.6, -5, 12)]},
        ball=[(0, -2, 10, "DANTE"), (0.55, 1.8, 0.4, "YOU"), (1.15, 3, 4, "N6"), (1.6, -2, 0, "GOAL")]),
    dict(id="14", title="our kick-off: #8 beats #17, misses Leo, Kai catches", dur=4.4, reset=True, paths={
        "YOU": [(0, 0, 1), (4.4, 0, 3)],
        "N3": [(0, 0, 10), (4.4, 0, 12)],
        "N8": [(0, -3, 19.5), (1.0, -3.5, 21.5), (2.0, -3.5, 23.5), (3.0, -1.5, 24.5), (4.4, -1.2, 25.2)],
        "LEO": [(0, 0, 20), (3.5, -5, 30), (4.4, -5.5, 31)],
        "KAI": [(0, 0, 39), (3.6, -0.5, 38.5), (4.4, -0.5, 38.5)],
        "DANTE": [(0, 1.5, 21), (3.0, 0.5, 25.5), (4.4, 0.5, 25.5)],
        "N6": [(0, 1.5, 30), (3.0, -0.5, 26.6), (4.4, -1, 27)],
        "N17": [(0, -4, 24), (1.6, -4.9, 23.2), (2.4, -4.6, 24.2), (3.0, -2.9, 25.4), (4.4, -3, 22.5)]},   # presses #8 from his left, never through him
        ball=[(0, 0, 20, "LEO"), (0.2, 0, 20, "LEO"), (1.0, -3.5, 21.5, "N8"), (2.0, -3.5, 23.5, "N8"),
              (3.0, -1.5, 24.5, "N8"), (3.8, -0.5, 38.5, "KAI"), (4.4, -0.5, 38.5, "KAI")]),
    dict(id="15", title="Kai holds the ball and gives the plan", dur=5.0, paths={
        "YOU": [(0, 0, 3), (5.0, 0, 2)],
        "N3": [(0, 0, 12), (5.0, 0, 11)],
        "N8": [(0, -1.2, 25.2), (5.0, -4, 21)],
        "LEO": [(0, -5.5, 31), (5.0, -1, 21)],
        "KAI": [(0, -0.5, 38.5), (5.0, 0, 38.5)],
        "DANTE": [(0, 0.5, 25.5), (2.0, 2, 27), (5.0, 0, 21)],
        "N6": [(0, -1, 27), (3.0, -1, 34), (5.0, -1, 34)],
        "N17": [(0, -3, 22.5), (3.0, -4.6, 24.0), (5.0, -4, 26)]},   # steps round Leo's run
        ball=[(0, -0.5, 38.5, "KAI"), (5.0, 0, 38.5, "KAI")]),
    dict(id="16", title="Kai long, Leo wins the header, ball rolls to YOU", dur=3.6, paths={
        "YOU": [(0, 0, 2), (3.6, 0, 5)],
        "N3": [(0, 0, 11), (3.6, -3.5, 9)],
        "N8": [(0, -4, 21), (3.6, -5, 17)],
        "LEO": [(0, -1, 21), (1.7, -0.6, 20.4), (2.3, -0.9, 21.4), (3.6, 1.5, 21.5)],   # lands, steps back round Dante
        "KAI": [(0, 0, 38.5), (3.6, 0, 37.5)],
        "DANTE": [(0, 0, 21), (1.7, -0.1, 20.75), (3.6, 0.2, 20.0)],   # shoulder to shoulder with Leo at the header
        "N6": [(0, -1, 34), (3.6, -0.5, 27)],
        "N17": [(0, -4, 26), (3.6, -3, 19)]},
        ball=[(0, 0, 38.5, "KAI"), (0.3, 0, 38.5, "KAI"), (1.7, -0.5, 20.3, "LEO"), (3.6, 0, 5, "YOU")], air=[1]),
    dict(id="17", title="Kai's plan on the pitch; #3 steps into the space", dur=3.2, paths={
        "YOU": [(0, 0, 5), (3.2, 0, 5)],
        "N3": [(0, -3.5, 9), (1.4, -3.5, 9), (3.2, 2, 12)],
        "N8": [(0, -5, 17), (3.2, -7, 13)],
        "LEO": [(0, 1.5, 21.5), (3.2, 6, 23)],
        "KAI": [(0, 0, 37.5), (3.2, 0, 37)],
        "DANTE": [(0, 0.2, 20.0), (3.2, 4, 20)],
        "N6": [(0, -0.5, 27), (3.2, 0, 20)],
        "N17": [(0, -3, 19), (3.2, -6, 14)]},
        ball=[(0, 0, 5, "YOU"), (3.2, 0, 5, "YOU")]),
]


def at(path, t):
    if t <= path[0][0]:
        return path[0][1:]
    for (t0, x0, z0), (t1, x1, z1) in zip(path, path[1:]):
        if t0 <= t <= t1:
            k = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
    return path[-1][1:]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ------------------------------------------------------------------ contact between players
HARD = 0.45          # centres closer than this = one body inside the other: never allowed
CONTACT = {          # smallest centre distance per situation (m)
    "move": 1.0,         # ordinary movement, opponents
    "teammate": 0.8,     # moving next to a teammate
    "marking": 0.7,      # defensive approach, pressing
    "duel": 0.5,         # challenge for the ball
    "shoulder": 0.45,    # shoulder to shoulder
    "aerial": 0.45,      # jumping together for a high ball
}
TEAM = {"YOU": "G", "LEO": "G", "N3": "G", "N8": "G", "KAI": "P", "DANTE": "P", "N6": "P", "N17": "P"}
SITUATIONS = [       # (shot, a, b, t0, t1, kind, why)
    ("14", "N8", "N17", 1.0, 3.0, "marking", "#17 presses #8 from his left while #8 dribbles"),
    ("16", "DANTE", "LEO", 0.0, 1.2, "marking", "both read Kai's long ball and fight for position under it"),
    ("16", "DANTE", "LEO", 1.2, 2.1, "aerial", "Leo and Dante jump together for Kai's long ball"),
    ("16", "DANTE", "LEO", 2.1, 2.6, "shoulder", "after landing they lean on each other, then separate"),
]


def situation(sid, a, b, t):
    for s_, x, y, t0, t1, kind, _ in SITUATIONS:
        if s_ == sid and {x, y} == {a, b} and t0 <= t <= t1:
            return kind, CONTACT[kind]
    kind = "teammate" if TEAM[a] == TEAM[b] else "move"
    return kind, CONTACT[kind]


def check():
    bad, n = [], 0

    def ok(cond, msg):
        nonlocal n
        n += 1
        if not cond:
            bad.append(msg)

    prev = None
    for s in SHOTS:
        sid, P, B = s["id"], s["paths"], s["ball"]
        ok(set(P) == set(ALL), f"S{sid}: all eight players present")
        # bodies never pass through each other; how close they may come depends on the football situation
        prev_rel = {}
        for i in range(int(round(s["dur"] / .1)) + 1):
            tt = min(s["dur"], i * .1)
            pts = {p: at(P[p], tt) for p in P}
            names = sorted(pts)
            for a_ in range(len(names)):
                for b_ in range(a_ + 1, len(names)):
                    A, B_ = names[a_], names[b_]
                    d_ = dist(pts[A], pts[B_])
                    kind, lim = situation(sid, A, B_, tt)
                    ok(d_ >= HARD, f"S{sid} {A}/{B_}: bodies overlap, {d_:.2f} m at {tt:.1f}")
                    ok(d_ >= lim, f"S{sid} {A}/{B_}: {d_:.2f} m at {tt:.1f} < {lim} ({kind})")
                    rel = (pts[B_][0] - pts[A][0], pts[B_][1] - pts[A][1])
                    pr = prev_rel.get((A, B_))
                    if pr and d_ < 1.0:              # their order flipped within 0.1 s while close: one ran through the other
                        ok(pr[0] * rel[0] + pr[1] * rel[1] > 0, f"S{sid} {A}/{B_}: pass through each other at {tt:.1f}")
                    prev_rel[(A, B_)] = rel
        for p, path in P.items():
            ok(path[0][0] == 0 and abs(path[-1][0] - s["dur"]) < 1e-9 or s["dur"] == 0, f"S{sid} {p}: path covers the shot")
            for (t0, *a), (t1, *b) in zip(path, path[1:]):
                v = dist(a, b) / (t1 - t0)
                ok(v <= MAX_RUN, f"S{sid} {p}: {v:.1f} m/s > {MAX_RUN}")
            for t, x, z in path:
                ok(abs(x) <= 12.5 and 0 <= z <= 40, f"S{sid} {p}: off the pitch at {t}")
        for t, x, z in P["YOU"]:
            ok(abs(x) <= 8 and z <= 7, f"S{sid}: YOU out of his area at t={t}")
        for t, x, z in P["KAI"]:
            ok(abs(x) <= 8 and z >= 33, f"S{sid}: KAI out of his area at t={t}")
        for (t0, *a, _), (t1, *b, _) in zip(B, B[1:]):
            v = dist(a, b) / (t1 - t0)
            ok(v <= MAX_BALL, f"S{sid} ball: {v:.1f} m/s")
        for t, x, z, who in B:
            if who in ALL:
                d = dist((x, z), at(P[who], t))
                ok(d <= NEAR, f"S{sid} t={t}: ball {d:.1f} m from {who}")
        if prev is not None and not s.get("reset"):
            for p in ALL:
                d = dist(prev["paths"][p][-1][1:], P[p][0][1:])
                ok(d < 0.01, f"S{prev['id']}->S{sid} {p}: jumps {d:.2f} m")
            d = dist(prev["ball"][-1][1:3], B[0][1:3])
            ok(d < 0.01 or prev["ball"][-1][3] == "GOAL", f"S{prev['id']}->S{sid} ball jumps {d:.2f} m")
        prev = s
    # the facts the script states
    s17 = SHOTS[-1]["paths"]
    end = {p: s17[p][-1][1:] for p in ALL}
    ok(7.5 <= dist(end["N3"], end["N6"]) <= 9 and 7.5 <= dist(end["N3"], end["N17"]) <= 9,
       "final freeze: #6 and #17 about 8 m from #3")
    ok(all(dist(end["N3"], end[q]) > 7 for q in PURPLE), "final freeze: nobody marks #3")
    for s in SHOTS:      # the hook of the episode: #3 never touches the ball (checked along the ball's path too)
        B = s["ball"]
        for i, ((t0, x0, z0, _), (t1, x1, z1, _)) in enumerate(zip(B, B[1:] or B)):
            if i in s.get("air", []):
                continue      # lofted ball: passes over heads
            for k in range(11):
                t = t0 + (t1 - t0) * k / 10
                bp = (x0 + (x1 - x0) * k / 10, z0 + (z1 - z0) * k / 10)
                ok(dist(bp, at(s["paths"]["N3"], t)) > 2.0, f"S{s['id']} t={t:.2f}: #3 within 2 m of the ball")
    goals = sum(1 for s in SHOTS for *_, w in s["ball"] if w == "GOAL")
    ok(goals == 1, "exactly one goal in EP18 (0-1)")
    return n, bad


def sheet(path):
    from PIL import Image, ImageDraw, ImageFont
    F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    f_s, f_t, f_h = ImageFont.truetype(F, 13), ImageFont.truetype(F, 15), ImageFont.truetype(F, 22)
    S, M = 13, 18                       # px per metre, margin
    PW, PH = int(25 * S) + 2 * M, int(40 * S) + 2 * M + 46
    cols, rows = 5, 2
    W, H = cols * PW, rows * PH + 60
    img = Image.new("RGB", (W, H), (24, 28, 36))
    d = ImageDraw.Draw(img)
    d.text((16, 16), "EP18 storyboard v4 — top-down positions (schematics, not episode frames). "
           "Hollow = shot start, filled = shot end, line = path, dashed = ball.", font=f_h, fill=(235, 235, 235))
    col = {p: (60, 190, 90) for p in GREEN} | {p: (170, 90, 220) for p in PURPLE}
    for i, s in enumerate(SHOTS):
        ox, oy = (i % cols) * PW, 60 + (i // cols) * PH
        d.text((ox + M, oy + 4), f"S{s['id']}  {s['dur']:.1f} s", font=f_t, fill=(255, 210, 80))
        d.text((ox + M, oy + 24), s["title"][:44], font=f_s, fill=(220, 220, 220))
        top = oy + 46 + M

        def px(x, z):
            return ox + M + (x + 12.5) * S, top + (40 - z) * S
        d.rectangle([*px(-12.5, 40), *px(12.5, 0)], fill=(40, 105, 55), outline=(230, 230, 230), width=2)
        d.line([px(-12.5, 20), px(12.5, 20)], fill=(230, 230, 230), width=1)
        for zg, za in ((0, 7), (40, 33)):
            d.rectangle([*px(-8, max(zg, za)), *px(8, min(zg, za))], outline=(230, 230, 230), width=1)
            d.line([px(-2.5, zg), px(2.5, zg)], fill=(255, 255, 255), width=5)
        for p, pth in s["paths"].items():
            if len(pth) > 1:
                d.line([px(x, z) for _, x, z in pth], fill=col[p], width=2)
            x, z = px(*pth[0][1:])
            d.ellipse([x - 6, z - 6, x + 6, z + 6], outline=col[p], width=2)
        b = [px(x, z) for _, x, z, _ in s["ball"]]
        for a, c in zip(b, b[1:]):
            n = max(1, int(dist(a, c) / 8))
            for k in range(0, n, 2):
                d.line([(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n),
                        (a[0] + (c[0] - a[0]) * (k + 1) / n, a[1] + (c[1] - a[1]) * (k + 1) / n)], fill=(255, 255, 255), width=2)
        for p, pth in s["paths"].items():
            x, z = px(*pth[-1][1:])
            d.ellipse([x - 9, z - 9, x + 9, z + 9], fill=col[p], outline=(10, 10, 10), width=2)
            d.text((x, z), LABEL[p], font=f_s, fill=(255, 255, 255), anchor="mm")
        x, z = b[-1]
        d.ellipse([x - 4, z - 4, x + 4, z + 4], fill=(255, 255, 255), outline=(0, 0, 0))
    img.save(path)
    return path


if __name__ == "__main__":
    n, bad = check()
    for m in bad:
        print("FAIL", m)
    print(f"{n - len(bad)}/{n} checks passed")
    if "--sheet" in sys.argv:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "storyboard_v4")
        os.makedirs(out, exist_ok=True)
        print(sheet(os.path.normpath(os.path.join(out, "EP18_positions.png"))))
    sys.exit(1 if bad else 0)
