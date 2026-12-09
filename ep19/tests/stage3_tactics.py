"""Stage 3 · tactics checks on EP18's storyboard (read-only), through the EP19 layer.

1. every shot, every 0.5 s: crowds (3+ players within 3 m without a duel), team depth, width in possession;
2. what the EP18 script SAYS about passing lanes, checked against the positions:
   s08 "#8 free short" -> YOU -> N8 open; s10 "#3 closes the pass" -> N3 in the lane DANTE -> N6;
3. a top-down sheet of the lanes (green = open, red = blocked, the blocker ringed) for a visual check.
Output: ep19/out/tests/stage3_lanes.png and the printed report.  Run: python3 ep19/tests/stage3_tactics.py
"""
import os

from PIL import Image, ImageDraw

from common import X, P, OUT, board

TACT = {"crowd", "stretched", "narrow", "lane"}


def situ(sid):
    return [((a, b), P.CONTACT[k]) for s, a, b, t0, t1, k, _ in P.SITUATIONS if s == sid]


def window(B, sid, test, step=0.1):
    """the game-time stretches of a shot where test(snap) holds"""
    tr, out, cur = B.tracks(sid), [], None
    dur = B.shots[sid]["dur"]
    for k in range(int(dur / step) + 1):
        t = k * step
        ok = test({n: track.at(t) for n, track in tr.items()})
        if ok and cur is None:
            cur = t
        if not ok and cur is not None:
            out.append((cur, t - step))
            cur = None
    if cur is not None:
        out.append((cur, dur))
    return out


def opp(snap, who):
    return {n: p for n, p in snap.items() if P.TEAM[n] != P.TEAM[who]}


def main():
    B = board()
    total = []
    print("== stage 3 · tactics on EP18 storyboard, every 0.5 s")
    for s in P.SHOTS:
        sid = s["id"]
        if s["dur"] <= 0:
            continue
        iss = [i for i in B.check(sid, situations=situ(sid)) if i.code in TACT]
        total += iss
        X.checks.report(iss, f"scene {sid} · {s['title']}")

    print("\n== what the script says about lanes")
    blocked = window(B, "10", lambda sn: X.tactics.lane_blocker(sn["DANTE"], sn["N6"], opp(sn, "DANTE")) == "N3")
    print(f"  s10 '#3 closes the pass DANTE -> N6': true at {', '.join(f'{a:.1f}-{b:.1f}s' for a, b in blocked) or 'NEVER'}")
    open8 = window(B, "8", lambda sn: X.tactics.lane_blocker(sn["YOU"], sn["N8"], opp(sn, "YOU")) is None)
    print(f"  s08 '#8 free short YOU -> N8': open at {', '.join(f'{a:.1f}-{b:.1f}s' for a, b in open8) or 'NEVER'}")
    exp = [(2.5, "open", "YOU", "N8", None)]
    if blocked:
        exp10 = [((blocked[0][0] + blocked[0][1]) / 2, "blocked", "DANTE", "N6", "N3")]
    else:
        exp10 = [(1.5, "blocked", "DANTE", "N6", "N3")]
    lane = [i for i in B.check("8", expect=exp) + B.check("10", expect=exp10) if i.code == "lane"]
    X.checks.report(lane, "lane expectations")

    sheet(B, [("8", 2.5, "YOU"), ("10", exp10[0][0], "DANTE"), ("14", 2.0, "N8"), ("16", 1.0, "KAI")])
    return total + lane


def sheet(B, picks, S=12):
    """top-down: x -12..12, z 0..42 m (our goal at the bottom), S px per metre"""
    W, H = 24 * S + 20, 42 * S + 40
    im = Image.new("RGB", (W * len(picks), H), (20, 20, 28))
    d = ImageDraw.Draw(im)
    for i, (sid, t, owner) in enumerate(picks):
        ox = i * W + 10

        def px(p):
            return ox + (p[0] + 12) * S, 30 + (42 - p[1]) * S
        d.rectangle([ox, 30, ox + 24 * S, 30 + 42 * S], fill=(38, 110, 52), outline=(230, 230, 230))
        d.line([px((-12, 20)), px((12, 20))], fill=(230, 230, 230))
        d.text((ox, 8), f"s{sid} @ {t:.1f}s  ball: {owner}", fill=(255, 255, 255))
        tr = B.tracks(sid)
        snap = {n: track.at(t) for n, track in tr.items()}
        for m, q in snap.items():
            if m == owner or P.TEAM[m] != P.TEAM[owner]:
                continue
            blk = X.tactics.lane_blocker(snap[owner], q, opp(snap, owner))
            d.line([px(snap[owner]), px(q)], fill=(230, 60, 60) if blk else (90, 240, 120), width=2)
            if blk:
                x, y = px(snap[blk])
                d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(255, 220, 0), width=2)
        for n, p in snap.items():
            x, y = px(p)
            c = (60, 200, 90) if P.TEAM[n] == "G" else (150, 80, 210)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c, outline=(0, 0, 0))
            d.text((x + 8, y - 6), n, fill=(255, 255, 255))
    out = os.path.join(OUT, "stage3_lanes.png")
    im.save(out)
    print("  ->", out)


if __name__ == "__main__":
    main()
