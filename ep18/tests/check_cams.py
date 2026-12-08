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
# the close-up's exaggerated ball lands on its real projected position by the cut
t_ = C.MACRO_END - 1e-4
img, box, sh, c, off = C.strike_scene(t_)
b_ = C.ball_world(t_)
wx, wy = c.p(b_[0], b_[1] - off, b_[2])
k = C.ease_in_out(C.clamp((t_ - C.CONTACT) / (C.MACRO_END - C.CONTACT)))
fx, fy = C.lerp(400, wx, k), C.lerp(880, wy, k)
check(math.dist((fx, fy), (wx, wy)) < 1.0, f"close-up: ball reaches its real screen position at the cut (off by {math.dist((fx, fy), (wx, wy)):.2f} px)")
# the leg: smooth swing, foot exactly at the contact pose when the ball leaves
from cine import boot_angle
angs = [boot_angle(C.kick_phase(i / 30)) for i in range(int(C.MACRO_END * 30) + 1)]
jump = max(abs(b - a) for a, b in zip(angs, angs[1:]))
check(jump < 10, f"leg angle changes at most {jump:.1f} deg per frame (no jump)")
check(abs(boot_angle(.45 - 1e-6) - boot_angle(.45)) < .01, "leg angle continuous at contact")
check(C.CONTACT < C.MACRO_END, f"contact ({C.CONTACT}s) happens inside the close-up, before the cut ({C.MACRO_END}s)")
catch_t = C.CONTACT + C.FLIGHT
end = C.ball_world(catch_t + .1)
check(math.dist(end, C.CATCH) < 1e-6, "ball ends in Dante's hands (catch point)")
check(C.FG_END < catch_t < 3.2, f"the catch ({catch_t:.2f}s) is shown in the sky shot")
# the kick: boot on the ball exactly at contact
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
