"""Checks for the new camera tools (run before using them in EP18): python3 check_cams.py"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cams as C
from cine import aim_box, to_view, FW, FH

ok = True


def check(cond, msg):
    global ok
    print(("OK   " if cond else "FAIL ") + msg)
    ok &= bool(cond)


# 1. aimed push: the target stays on screen, lands where asked, crop never leaves the drawn image
rng = random.Random(1)
bad = 0
for _ in range(2000):
    tgt = (rng.uniform(60, 660), rng.uniform(200, 1200))
    anc = (rng.uniform(200, 520), rng.uniform(400, 900))
    u = rng.random()
    box = aim_box(u, tgt, z1=rng.uniform(1.05, 1.35), anchor=anc, lead=rng.uniform(0, 1))
    x0, y0, x1, y1 = box
    inside = -1e-6 <= x0 and -1e-6 <= y0 and x1 <= FW + 1e-6 and y1 <= FH + 1e-6
    vx, vy = to_view(box, *tgt)
    bad += not (inside and 0 <= vx <= FW and 0 <= vy <= FH)
check(bad == 0, f"aimed push: crop inside the image and target on screen (2000 random cases, {bad} bad)")
box = aim_box(1.0, (300, 500), z1=1.25, anchor=(360, 470), lead=1.0)
vx, vy = to_view(box, 300, 500)
check(abs(vx - 360) < .5 and abs(vy - 470) < .5, f"aimed push: target reaches its anchor at the end ({vx:.1f}, {vy:.1f})")

# 2. strike clip: one ball in world metres across MACRO -> BALL-FG -> SKY, no jumps
pts = [C.ball_world(i / 30) for i in range(int(3.2 * 30))]
step = max(math.dist(a, b) for a, b in zip(pts, pts[1:]))
check(step < .6, f"ball moves at most {step:.2f} m per frame (< 0.6)")
# continuity at each camera cut: the ball's world position across the cut moves no more than one normal frame step
for name, tc in (("MACRO -> BALL-FG", C.MACRO_END), ("BALL-FG -> SKY", C.FG_END)):
    a_, b_ = C.ball_world(tc - 1 / 30), C.ball_world(tc)
    check(math.dist(a_, b_) <= step + 1e-9, f"cut {name} at {tc}s: ball moves {math.dist(a_, b_):.2f} m across the cut")
# the strike: the WHOLE player is animated (kick_body): legs, pelvis, torso, head and arms, from the ball's real
# path. Checked for the chip in test 2 and the three kicks of test 5, at 120 samples per second.
from cine import kick_dir, kick_plan, THIGH, SHIN, ARM1, ARM2, L_LEG, JOINTS, S_BACK, S_LIFT, S_LAND, PHASES
fr = 1 / 30
def hdeg(v):                                  # heading in the ground plane, degrees (atan2(x, z))
    return math.degrees(math.atan2(v[0], v[2]))
def adiff(a, b):
    return (a - b + 180) % 360 - 180
cases = [("chip to Dante", C.ball_world, C.CONTACT)] + \
        [(C.KICKS[i][0].lower(), C.kick_path(i), C.KICK_C) for i in range(len(C.KICKS))]
SS = [i / 120 for i in range(-72, 117)]       # s = -0.60 .. 0.96
for name, path, tc in cases:
    kd = kick_dir(path(tc), path(tc + fr))
    body = lambda s_: C.strike_body(tc + s_, path=path, contact=tc)
    R = {s_: body(s_) for s_ in SS}
    rc = body(0.0)
    ball = [C.BALL0[0], C.BALL0[2], C.BALL0[1]]
    cp = rc["contact"]
    head_k = hdeg(kd)
    # -- 1. the foot on the ball
    back = [ball[i] - cp[i] for i in range(3)]
    check(abs(adiff(hdeg(back), head_k)) < 1.0 and math.dist(rc["toe"], cp) < 1e-6,
          f"{name}: toe exactly on the back of the ball at contact, opposite the flight")
    tv = [rc["toe"][i] - body(-1 / 120)["toe"][i] for i in range(3)]
    check(abs(adiff(hdeg(tv), head_k)) < 3.0, f"{name}: boot moves where the ball goes ({hdeg(tv):.1f} vs {head_k:.1f} deg)")
    # -- 2. a body that holds together: fixed limb lengths, nothing in the grass, no joint jumps
    err = 0.0
    for r in R.values():
        for a_, b_, l_ in (("hip", "knee", THIGH), ("knee", "toe", SHIN), ("phip", "pknee", THIGH), ("pknee", "pfoot", SHIN),
                           ("shL", "elL", ARM1), ("elL", "haL", ARM2), ("shR", "elR", ARM1), ("elR", "haR", ARM2)):
            err = max(err, abs(math.dist(r[a_], r[b_]) - l_))
    check(err < 1e-3, f"{name}: thighs, shins, upper arms and forearms keep their length ({err * 1000:.2f} mm)")
    low = min(r[k][1] for r in R.values() for k in JOINTS)
    check(low > -.01, f"{name}: no joint under the grass (lowest {low * 100:.1f} cm)")
    jump = {k: max(math.dist(R[a_][k], R[b_][k]) * 120 for a_, b_ in zip(SS, SS[1:])) for k in JOINTS if k != "contact"}
    fast = max(v for k, v in jump.items() if k not in ("toe", "knee"))
    check(jump["toe"] < 26 and fast < 8, f"{name}: smooth motion (boot max {jump['toe']:.0f} m/s, body joints max {fast:.1f} m/s)")
    # -- 3. feet: a foot on the grass never slides
    slide = 0.0
    for k in ("toe", "pfoot"):
        for a_, b_ in zip(SS, SS[1:]):
            if R[a_][k][1] < .005 and R[b_][k][1] < .005:
                slide = max(slide, math.hypot(R[b_][k][0] - R[a_][k][0], R[b_][k][2] - R[a_][k][2]))
    check(slide < 5e-4, f"{name}: feet on the grass never slide ({slide * 1000:.2f} mm)")
    # -- 4. the plant foot: lands before the contact, beside the ball, on the left of the kick line, stays there
    planted = [s_ for s_ in SS if -.12 <= s_ <= .5]
    pf = rc["pfoot"]
    side = ((pf[0] - ball[0]) * (-kd[2]) + (pf[2] - ball[2]) * kd[0]) / math.hypot(kd[0], kd[2])
    along = ((pf[0] - ball[0]) * kd[0] + (pf[2] - ball[2]) * kd[2]) / math.hypot(kd[0], kd[2])
    check(all(R[s_]["pfoot"][1] < 1e-6 for s_ in planted) and .2 < side < .4 and -.35 < along <= 0,
          f"{name}: plant foot down from -0.12 s to 0.50 s, {side * 100:.0f} cm left of the ball, {-along * 100:.0f} cm behind it")
    # -- 5. weight transfer and balance
    def ground(v): return [v[0], v[2]]
    st, end = R[SS[0]], R[SS[-1]]
    mid_st = [(st["toe"][0] + st["pfoot"][0]) / 2, (st["toe"][2] + st["pfoot"][2]) / 2]
    mid_end = [(end["toe"][0] + end["pfoot"][0]) / 2, (end["toe"][2] + end["pfoot"][2]) / 2]
    check(math.dist(ground(st["pelvis"]), mid_st) < .05 and math.dist(ground(end["pelvis"]), mid_end) < .05,
          f"{name}: balanced at the start and after the recovery (pelvis over the middle of both feet)")
    pk = body(-.42)["pelvis"]
    check(math.dist(ground(pk), ground(st["toe"])) < math.dist(ground(pk), ground(st["pfoot"])),
          f"{name}: weight shifts onto the kicking foot before the plant step (PREP)")
    pc_ = rc["pelvis"]
    d_pf = math.dist(ground(pc_), ground(pf))
    check(d_pf < .30, f"{name}: at contact the body is over the plant foot ({d_pf * 100:.0f} cm)")
    check(pc_[1] < st["pelvis"][1] - .04, f"{name}: knees bend into the strike (hips {st['pelvis'][1]:.2f} -> {pc_[1]:.2f} m)")
    # -- 6. turn of hips and shoulders toward the target
    a0 = math.degrees(st["sho_a"]); ah = math.degrees(rc["face_t"])
    check(abs(adiff(a0, 0.0)) < .5, f"{name}: stands facing the goal before the kick")
    check(abs(adiff(math.degrees(body(-.42)["sho_a"]), ah)) < 1, f"{name}: shoulders open to the target BEFORE the strike (-0.42 s)")
    check(abs(adiff(math.degrees(rc["sho_a"]), ah)) < 1 and abs(adiff(math.degrees(end["sho_a"]), ah)) < 1,
          f"{name}: shoulders square to the target at contact and at the end (turned {adiff(ah, a0):+.0f} deg from the start)")
    wind = adiff(math.degrees(body(S_BACK)["pel_a"]), ah); thru = adiff(math.degrees(body(.28)["pel_a"]), ah)
    check(wind < -15 and thru > 10, f"{name}: hips wind up ({wind:+.0f} deg) in the back-swing and turn through ({thru:+.0f} deg)")
    # -- 7. lean
    lf = math.degrees(rc["lean_f"]); ls = math.degrees(rc["lean_s"])
    lift_ball = math.degrees(math.asin(kd[1]))
    ok_lean = lf < 0 if lift_ball > 20 else lf > 5
    check(ok_lean and ls > 8, f"{name}: torso {'back' if lf < 0 else 'over the ball'} {abs(lf):.0f} deg, toward the plant leg {ls:.0f} deg at contact")
    # -- 8. arms balance the strike, then swap
    def in_body(r, k):                         # hand position in the shoulders' frame (forward, left)
        f = [-math.sin(r["sho_a"]), 0, math.cos(r["sho_a"])]; l = [-f[2], 0, f[0]]
        mid = [(r["shL"][i] + r["shR"][i]) / 2 for i in range(3)]
        v = [r[k][i] - mid[i] for i in range(3)]
        return v[0] * f[0] + v[2] * f[2], v[0] * l[0] + v[2] * l[2]
    check(in_body(rc, "haL")[1] > in_body(st, "haL")[1] + .25, f"{name}: plant-side arm out wide at contact (balance)")
    check(in_body(body(S_BACK), "haR")[0] < -.1 and in_body(body(.28), "haR")[0] > .1 and in_body(body(.28), "haL")[0] < -.1,
          f"{name}: kicking-side arm back in the back-swing, arms swap through the follow-through")
    # -- 9. head: up at the target in PREP, eyes on the ball at contact, up after the ball
    check(body(-.48)["look"] > .99 and rc["look_down"] > .99 and body(.5)["look"] > .99,
          f"{name}: head looks at the target, then down on the ball at contact, then up after it")
    # -- 10. phases in order
    seen = []
    for s_ in SS:
        if not seen or seen[-1] != R[s_]["phase"]:
            seen.append(R[s_]["phase"])
    check(seen == [p for p, _ in PHASES], f"{name}: phases " + " -> ".join(seen))
# the turned strike camera keeps the ball clear of the body (front/back sprites: yaw <= 35)
from cine import kick_cam
for name, path, tc in cases:
    kd = kick_dir(path(tc), path(tc + fr))
    yc = kick_cam(C.BALL0, kd, dist=C.MACRO_D)
    yaw = math.degrees(math.atan2(yc.sa, yc.ca))
    body_rel = max(abs(adiff(math.degrees(C.strike_body(tc + s_, path=path, contact=tc)["sho_a"]), yaw)) for s_ in SS)
    check(abs(yaw) <= 35.01 and body_rel <= 50, f"{name}: camera turned {yaw:.0f} deg; body never more than {body_rel:.0f} deg off the view (back sprite reads)")
check(C.CONTACT < C.MACRO_END, f"contact ({C.CONTACT}s) happens inside the close-up, before the cut ({C.MACRO_END}s)")
catch_t = C.CONTACT + C.FLIGHT
end = C.ball_world(catch_t + .1)
check(math.dist(end, C.CATCH) < 1e-6, "ball ends in Dante's hands (catch point)")
check(C.FG_END < catch_t < 3.2, f"the catch ({catch_t:.2f}s) is shown in the sky shot")

# 2b. the hero's LOOK: the posed body must be the same character as the sprite used in every episode.
# (The joint checks above prove the mechanics, not the look; these compare drawn pixels with the original.)
from PIL import Image, ImageChops
from persp import Cam, sprite_at
from cine import stand_body, draw_body_kick, body_to_cam, kick_cam, PX_M, FORESHORTEN_MIN
GREEN_BG = (40, 120, 60, 255)
cam0 = Cam(0.0, 1.0, 640)
for Z in (3.0, 6.0):                                  # 1. the reference pose IS the sprite
    a_ = Image.new("RGBA", (720, 1280), GREEN_BG); b_ = a_.copy()
    sprite_at(a_, cam0, C.YOU_BACK, 0.0, Z)
    draw_body_kick(b_, cam0, C.PARTS, stand_body(0.0, Z))
    best = None
    for dx in range(-3, 4):                           # sprite_at snaps to a 3 px grid
        for dy in range(-3, 4):
            bb = Image.new("RGBA", b_.size, GREEN_BG); bb.alpha_composite(b_, (dx, dy))
            d = ImageChops.difference(a_.convert("RGB"), bb.convert("RGB")).convert("L").point(lambda v: 255 if v > 30 else 0)
            n = sum(1 for v in d.get_flattened_data() if v)
            best = n if best is None else min(best, n)
    area = sum(1 for v in C.YOU_BACK.getchannel("A").get_flattened_data() if v) * (PX_M * cam0.k(Z)) ** 2
    check(best / area < .05, f"identity: hero built from his parts = the original sprite at {Z:.0f} m ({100 * best / area:.1f} % pixels differ, edge rounding)")
SP_AREA = sum(1 for v in C.YOU_BACK.getchannel("A").get_flattened_data() if v)
def dark_share(im):
    px = [p for p in im.get_flattened_data() if p[3]]
    return sum(1 for p in px if p[0] + p[1] + p[2] < 120) / max(1, len(px))
SP_DARK = dark_share(C.YOU_BACK)
SRC = {k: v.size for k, v in C.PARTS.items()}
shots = [("test 5 " + C.KICKS[i][0].lower(), C.kick_path(i), C.KICK_C, dict(dist=C.KICK_CAM_D, camH=C.KICK_CAM_H, hor=C.KICK_HOR))
         for i in range(len(C.KICKS))] + [("test 2 close-up", C.ball_world, C.CONTACT, dict(dist=C.MACRO_D))]
for name, path, tc, camkw in shots:
    kd = kick_dir(path(tc), path(tc + fr))
    yc = kick_cam(C.BALL0, kd, **camkw)
    worst_uni = worst_ratio = worst_scale = worst_gap = 0.0
    min_comp, areas, darks = 1.0, [], []
    for i in range(-18, 29):                          # every frame from PREP to SET
        r = C.strike_body(tc + i / 30, path=path, contact=tc)
        lay, st = C.body_layer(r, yc)
        by = {e["part"]: e for e in st}
        s0 = by["shorts"]["s"]
        for e in st:                                  # 2. one scale per part: width / height ratio of the sprite crop
            sw, sh_ = e["src"]
            worst_uni = max(worst_uni, abs(e["w"] / (sw * e["s"]) - 1))
            min_comp = min(min_comp, e["comp"])
            worst_scale = max(worst_scale, e["s"] / s0, s0 / e["s"])
        # 3. head and torso keep the sprite's proportion (head 12x10 on a 12x8 shirt)
        worst_ratio = max(worst_ratio, abs((by["head"]["h"] / by["torso"]["w"]) / (10 / 12) - 1))
        # 4. no gaps: every limb part starts exactly where its parent part was drawn
        for up_, lo in (("thighL", "shinL"), ("thighR", "shinR"), ("uaL", "faL"), ("uaR", "faR")):
            worst_gap = max(worst_gap, math.dist(by[up_]["end"], by[lo]["top"]))
        # 5. silhouette size and dark pixels per phase, relative to the sprite
        areas.append(sum(1 for v in lay.getchannel("A").get_flattened_data() if v) / (SP_AREA * s0 * s0))
        darks.append(dark_share(lay) / SP_DARK)
    rc_ = C.strike_body(tc, path=path, contact=tc)
    _, stc = C.body_layer(rc_, yc)
    toe_px = [e for e in stc if e["part"] == "shinR"][0]["end"]
    cp3 = body_to_cam(rc_, yc)["contact"]
    cp_px = yc.flat().p(cp3[0], cp3[2], cp3[1])
    bxz = yc.to_cam(C.BALL0[0], C.BALL0[1])
    ball_r = .16 * yc.flat().k(bxz[1])
    check(math.dist(toe_px, cp_px) < .35 * ball_r, f"{name}: on screen the drawn boot is on the ball's contact point ({math.dist(toe_px, cp_px):.1f} px, ball radius {ball_r:.0f} px)")
    check(worst_uni < .02, f"{name}: every part drawn at ONE scale (width = sprite width x scale, worst {worst_uni * 100:.1f} %)")
    check(min_comp >= FORESHORTEN_MIN - 1e-9, f"{name}: limbs never stretched; shortest foreshortening {min_comp * 100:.0f} % (>= {FORESHORTEN_MIN * 100:.0f} %)")
    check(worst_ratio < .12, f"{name}: head / torso proportion = sprite's (worst {worst_ratio * 100:.0f} %, perspective only)")
    check(worst_scale < 1.35, f"{name}: no part bigger than perspective allows (worst {worst_scale:.2f}x the hips' scale)")
    check(worst_gap < 1e-6, f"{name}: no gaps at knees and elbows ({worst_gap:.4f} px)")
    check(.75 < min(areas) and max(areas) < 1.15, f"{name}: silhouette size stays the hero's in every phase ({min(areas):.2f} .. {max(areas):.2f} x the sprite)")
    check(max(darks) < 1.3, f"{name}: no dark blocks (dark pixels at most {max(darks):.2f} x the sprite's share)")

# 2c. the team is alive (life.py): supporting players move, the hero stays exactly as he was
import json, hashlib, subprocess
from life import life_parts
E = C.E
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hero_hashes.json")))
same = 0
for key, hsh in H.items():
    i, f = int(key[1]), int(key.split("_")[1])
    bw = C.kick_path(i); kd = kick_dir(bw(C.KICK_C), bw(C.KICK_C + fr))
    yc = kick_cam(C.BALL0, kd, dist=C.KICK_CAM_D, camH=C.KICK_CAM_H, hor=C.KICK_HOR)
    lay, _ = C.body_layer(C.strike_body(f / 30, path=bw, contact=C.KICK_C), yc)
    same += hashlib.sha256(lay.tobytes()).hexdigest() == hsh
check(same == len(H), f"hero unchanged: {same}/{len(H)} hero frames pixel-identical to before this change")
changed = subprocess.run(["git", "-C", REPO, "diff", "--name-only", "d2d23c5", "--"], capture_output=True, text=True).stdout.split()
changed += subprocess.run(["git", "-C", REPO, "ls-files", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.split()
outside = [f for f in changed if not (f.startswith("ep18/") or f.startswith("fbs/") or f.startswith("rules/") or f in
                                      ("ep6/src/life.py", "CINEMA_GUIDE.md", "FOOTBALL_BEHAVIOR_SYSTEM.md", "STORY_STATE.md"))]
check(not outside, "only ep18/, the new fbs/ package, ep6/src/life.py and the guides changed (hero code cine.py and EP01-EP17 untouched)" + (f": {outside}" if outside else ""))
users = subprocess.run(["grep", "-rl", "--include=*.py", "-e", "from life import", "-e", "import life", REPO], capture_output=True, text=True).stdout.split()
check(all("/ep18/" in u for u in users), "no episode EP01-EP17 imports the new layer")
# each supporting character, built from his own sprite parts, is still his sprite
for name, mk, view, gl in (("Leo", E.leo, "back", True), ("Kai", E.kai, "front", False),
                           ("Dante", E.dante, "front", True), ("referee", E.ref, "front", False)):
    sp = mk(view=view, pose="stand")
    bare = mk(view=view, pose="stand", gloves=False) if gl else None
    a_ = Image.new("RGBA", (720, 1280), GREEN_BG); b_ = a_.copy()
    sprite_at(a_, cam0, sp, 0.0, 4.0)
    sb = stand_body(0.0, 4.0)
    if gl:                                            # gloved hands end 1 px lower (see life.Player.arm2)
        sb["haL"] = [sb["haL"][0], sb["haL"][1] - PX_M, sb["haL"][2]]; sb["haR"] = [sb["haR"][0], sb["haR"][1] - PX_M, sb["haR"][2]]
    draw_body_kick(b_, cam0, life_parts(sp, bare), sb)
    best = None
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            bb = Image.new("RGBA", b_.size, GREEN_BG); bb.alpha_composite(b_, (dx, dy))
            d = ImageChops.difference(a_.convert("RGB"), bb.convert("RGB")).convert("L").point(lambda v: 255 if v > 30 else 0)
            n = sum(1 for v in d.get_flattened_data() if v)
            best = n if best is None else min(best, n)
    area = sum(1 for v in sp.getchannel("A").get_flattened_data() if v) * (PX_M * cam0.k(4.0)) ** 2
    check(best / area < .06, f"{name}: drawn from his own sprite parts = his sprite ({100 * best / area:.1f} % pixels differ, edge rounding)")
TT = [i / 30 for i in range(int(C.TEAM_T * 30))]
yc6 = C.TEAM_CAM
for name, pl in C.TEAM.items():
    rigs = [pl.rig(t) for t in TT]
    # never frozen: the drawn player changes at least every 0.5 s
    prev, run, longest = None, 0, 0
    for t in TT:
        lay = Image.new("RGBA", (720, 1280), (0, 0, 0, 0)); pl.draw(lay, yc6, t)
        hsh = hashlib.md5(lay.tobytes()).hexdigest()
        run = run + 1 if hsh == prev else 0
        longest = max(longest, run); prev = hsh
    check(longest < 15, f"{name}: never frozen on screen (longest still stretch {longest / 30:.2f} s)")
    # a body that holds together and feet that don't slide
    err = max(max(abs(math.dist(r["hip"], r["knee"]) - THIGH), abs(math.dist(r["phip"], r["pknee"]) - THIGH),
                  abs(math.dist(r["knee"], r["toe"]) - SHIN), abs(math.dist(r["pknee"], r["pfoot"]) - SHIN),
                  abs(math.dist(r["shL"], r["elL"]) - ARM1), abs(math.dist(r["shR"], r["elR"]) - ARM1),
                  abs(math.dist(r["elL"], r["haL"]) - pl.arm2), abs(math.dist(r["elR"], r["haR"]) - pl.arm2)) for r in rigs)
    check(err < 1e-3, f"{name}: limb lengths are the sprite's ({err * 1000:.2f} mm)")
    sl = 0.0
    for k in ("toe", "pfoot"):
        for r0, r1 in zip(rigs, rigs[1:]):
            if r0[k][1] < .003 and r1[k][1] < .003:
                sl = max(sl, math.hypot(r1[k][0] - r0[k][0], r1[k][2] - r0[k][2]))
    check(sl < 5e-4, f"{name}: feet on the grass never slide ({sl * 1000:.2f} mm)")
# different rhythms: no two players sway together
sw = {n: [.022 * math.sin(math.tau * t / pl.sway_T + pl.sway_ph) for t in TT] for n, pl in C.TEAM.items()}
def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = math.sqrt(sum((x - ma) ** 2 for x in a)); vb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (va * vb or 1)
names = list(C.TEAM)
cmax = max(abs(corr(sw[a], sw[b])) for i, a in enumerate(names) for b in names[i + 1:])
pers = sorted(pl.sway_T for pl in C.TEAM.values())
check(cmax < .8 and min(b - a for a, b in zip(pers, pers[1:])) > .01,
      f"not one synchronous loop: own sway periods {', '.join(f'{p:.2f}' for p in pers)} s, max correlation {cmax:.2f}")
# football logic of each role
ball = lambda t: C._ball_xz(t)
ref = C.TEAM["ref"]
moved = max(math.dist(ref.path(t), C.REF0) for t in TT)
amp = max(abs(r["pelvis"][0] - C.REF0[0]) for r in (ref.rig(t) for t in TT))
check(moved < 1e-9 and .005 < amp < .05, f"referee (idle): stays on his spot, only small natural motion (sway {amp * 100:.1f} cm)")
kai = C.TEAM["kai"]
still_before = max(math.dist(kai.path(t), kai.path(0)) for t in TT if t < C.TEAM_C + .25)
check(still_before < 1e-9, "defender: doesn't run without a reason (holds until the pass is played)")
leo = C.TEAM["leo"]
d0 = math.dist(kai.path(C.TEAM_C), leo.path(C.TEAM_C)); d1 = math.dist(kai.path(C.TEAM_T - .1), leo.path(C.TEAM_T - .1))
check(d1 < d0 - .5, f"defender: reacts to the pass and closes down the receiver ({d0:.1f} m -> {d1:.1f} m)")
def side_ok(pl):
    good = n = 0
    for t in TT:
        g = pl.gaze(t); bx = ball(t - pl.lag)[0]; X = pl.path(t)[0]
        if abs(bx - X) > 1.0 and (pl.view == "front"):
            n += 1; good += g == (1 if bx > X else -1)
    return good, n
g, n = side_ok(kai)
check(n == 0 or g / n > .9, f"defender: head follows the ball ({g}/{n} frames)")
start = next(t for t in TT if math.dist(leo.path(t), leo.path(0)) > .02)
arrive = C.TEAM_ARRIVE
check(C.TEAM_C - .6 <= start < C.TEAM_C and math.dist(leo.path(arrive), ball(arrive)) < .5,
      f"receiver: reads the pass and starts his run {C.TEAM_C - start:.2f} s before the kick, at the ball when it arrives ({math.dist(leo.path(arrive), ball(arrive)):.2f} m)")
check(max(leo.stance(t) for t in TT if C.TEAM_C - .8 < t < C.TEAM_C) > .7, "receiver: gets into a ready stance before the pass")
dn = C.TEAM["dante"]
xs = [dn.path(t)[0] for t in TT]
check(all(abs(dn.path(t)[1] - C.DANTE[1]) < 1e-9 for t in TT) and min(xs) < -.8 and max(abs(x) for x in xs) <= 1.2,
      f"goalkeeper: stays on his line and shifts toward the ball's side ({min(xs):+.2f} m, ball goes left)")
g, n = side_ok(dn)
check(n == 0 or g / n > .9, f"goalkeeper: eyes on the ball ({g}/{n} frames)")

# 3. tactics: board and perspective shot read the same positions; nobody overlaps
for t in (0.0, .8, 1.6, 2.59):
    kai, leo = C.tactic_pos(t)
    d = min(math.dist(kai, leo), math.dist(kai, C.DANTE), math.dist(leo, C.YOU0), math.dist(kai, C.YOU0))
    check(d > 1.0, f"t={t:.2f}: players at least 1 m apart on the board (min {d:.2f} m)")
kai, leo = C.tactic_pos(2.6)
off = C.YOU0[1] - 3.4
from persp import Cam
cam = Cam(camX=-0.8, camH=1.6, hor=480)
k = lambda Z: cam.k(Z - off)
xs = {n: cam.p(X, Z - off)[0] for n, (X, Z) in {"kai": kai, "leo": leo, "dante": C.DANTE, "you": C.YOU0}.items()}
hw = {n: 12 / 31 * 1.6 * k(Z) for n, (X, Z) in {"kai": kai, "leo": leo, "dante": C.DANTE, "you": C.YOU0}.items()}
check(abs(xs["kai"] - xs["leo"]) > hw["kai"] + hw["leo"], f"behind-YOU shot: Kai and Leo don't overlap on screen ({xs['kai']:.0f} vs {xs['leo']:.0f} px)")
check(0 < xs["you"] < FW, f"behind-YOU shot: YOU is in frame (x {xs['you']:.0f})")
check(kai[1] < leo[1], "Leo ends beyond Kai's line (the line on the board is the same line in the shot)")

# 2d. TEAM ANIMATION STANDARD v1 (ep18/TEAM_ANIMATION_STANDARD.md): test 6 is the reference. Every supporting player's
# drawn frames are fingerprinted; a change to life.py or to the test-6 roles shows up here. To adopt a deliberate,
# approved new version of the standard: python3 check_cams.py --rebaseline-team (and bump the version in the doc).
TEAM_STD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "team_standard_v1.json")
def _team_prints():
    out = {}
    for name, pl in C.TEAM.items():
        for i, t in enumerate(TT):
            lay = Image.new("RGBA", (720, 1280), (0, 0, 0, 0)); pl.draw(lay, C.TEAM_CAM, t)
            out[f"{name}_{i:03d}"] = hashlib.sha256(lay.tobytes()).hexdigest()
    return out
TP = _team_prints()
if "--rebaseline-team" in sys.argv or not os.path.exists(TEAM_STD):
    json.dump(TP, open(TEAM_STD, "w"), indent=0, sort_keys=True)
    print(f"NOTE team standard fingerprints written: {os.path.basename(TEAM_STD)} ({len(TP)} frames)")
STD = json.load(open(TEAM_STD))
same = sum(STD.get(k) == v for k, v in TP.items())
check(same == len(STD) == len(TP), f"team animation standard v1 unchanged: {same}/{len(STD)} supporting-player frames identical to the reference")

print("ALL OK" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
