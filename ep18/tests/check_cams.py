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
# the strike: a 3D rig of the sprite's leg, solved from the ball's real path. Checked for the test shot and for
# the three kicks of test 5 (forward, diagonal left, diagonal right).
from cine import kick_dir, THIGH, SHIN, BALL_R
fr = 1 / 30
def hdeg(v):                                  # heading in the ground plane, degrees
    return math.degrees(math.atan2(v[0], v[2]))
cases = [("chip to Dante", C.ball_world)] + [(C.KICKS[i][0].lower(), C.kick_path(i)) for i in range(len(C.KICKS))]
for name, path in cases:
    kd = kick_dir(path(C.CONTACT), path(C.CONTACT + fr))
    rig = lambda t: C.strike_rig(t, path=path)
    rc = rig(C.CONTACT)
    ball = [C.BALL0[0], C.BALL0[2], C.BALL0[1]]                      # (X, Y, Z)
    cp = rc["contact"]
    back = [ball[i] - cp[i] for i in range(3)]
    hb = abs((hdeg(back) - hdeg(kd) + 180) % 360 - 180)
    check(hb < 1.0, f"{name}: contact point on the BACK of the ball, opposite the flight (heading off by {hb:.2f} deg)")
    check(math.dist(rc["toe"], cp) < 1e-3, f"{name}: toe exactly on the contact point at contact ({math.dist(rc['toe'], cp) * 1000:.1f} mm)")
    tb = rig(C.CONTACT - fr)["toe"]
    tv = [rc["toe"][i] - tb[i] for i in range(3)]
    dh = abs((hdeg(tv) - hdeg(kd) + 180) % 360 - 180)
    check(dh < 3.0, f"{name}: boot moves where the ball goes (ground heading {hdeg(tv):.1f} vs ball {hdeg(kd):.1f} deg)")
    lift_boot = math.degrees(math.atan2(tv[1], math.hypot(tv[0], tv[2])))
    lift_ball = math.degrees(math.asin(kd[1]))
    check(lift_boot <= 20.5 and (lift_ball <= 20.5 or cp[1] < ball[1]),
          f"{name}: lift — boot {lift_boot:.0f} deg, ball {lift_ball:.0f} deg" + (" (chip: struck under the centre)" if lift_ball > 20.5 else ""))
    tl, sl, gnd, fwd = [], [], [], []
    left = [-kd[2], 0, kd[0]]
    for i in range(int(C.MACRO_END * 30) + 1):
        r = rig(i * fr)
        tl.append(abs(math.dist(r["hip"], r["knee"]) - THIGH)); sl.append(abs(math.dist(r["knee"], r["toe"]) - SHIN))
        gnd.append(r["toe"][1])
        fwd.append(r["toe"][0] * kd[0] + r["toe"][2] * kd[2])
    check(max(tl) < 1e-3 and max(sl) < 1e-3, f"{name}: thigh and shin keep their length every frame (max error {max(max(tl), max(sl)) * 1000:.2f} mm)")
    check(min(gnd) > -.03, f"{name}: boot never goes into the grass (lowest {min(gnd) * 100:.1f} cm)")
    deep = fwd.index(min(fwd))                    # deepest point of the back-swing (the leg draws back first)
    after = fwd[deep:]
    check(deep < int(C.CONTACT * 30) and all(b >= a - 1e-3 for a, b in zip(after, after[1:])),
          f"{name}: leg draws back to {fwd[0] - fwd[deep]:.2f} m behind, then only moves forward through the ball")
    pf = rc["pfoot"]
    side = (pf[0] - ball[0]) * (-kd[2]) + (pf[2] - ball[2]) * kd[0]
    side /= math.hypot(kd[0], kd[2])
    check(.2 < side < .4 and abs(pf[1]) < 1e-6, f"{name}: plant foot on the ground, {side * 100:.0f} cm to the LEFT of the ball (right-footed)")
# the turned strike camera keeps the ball clear of the body: the body is on the other side of the kick line
for name, path in cases:
    kd = kick_dir(path(C.CONTACT), path(C.CONTACT + fr))
    from cine import kick_cam
    yc = kick_cam(C.BALL0, kd, dist=C.MACRO_D)
    yaw = math.degrees(math.atan2(yc.sa, yc.ca))
    check(abs(yaw) <= 35.01, f"{name}: strike camera turned {yaw:.0f} deg (<= 35, front/back sprites)")
check(C.CONTACT < C.MACRO_END, f"contact ({C.CONTACT}s) happens inside the close-up, before the cut ({C.MACRO_END}s)")
catch_t = C.CONTACT + C.FLIGHT
end = C.ball_world(catch_t + .1)
check(math.dist(end, C.CATCH) < 1e-6, "ball ends in Dante's hands (catch point)")
check(C.FG_END < catch_t < 3.2, f"the catch ({catch_t:.2f}s) is shown in the sky shot")
check(abs(C.kick_phase(C.CONTACT) - .45) < .02, f"kick swing is at the contact pose at contact ({C.kick_phase(C.CONTACT):.2f})")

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

print("ALL OK" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
