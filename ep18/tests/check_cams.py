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
# the strike close-up: boot, contact point and flight on ONE line, taken from the ball's real path
def scene(t):
    C.MACRO_DBG.clear()
    C.strike_scene(t)
    return C.MACRO_DBG[t]
fr = 1 / 30
tc = C.CONTACT
toe_b, cp, d, _ = scene(tc - fr)
toe_c, cp_c, d_c, _ = scene(tc)
_, _, _, fl1 = scene(tc + fr)
B = (C.BX, C.BY)
back = ((B[0] - cp[0]) * d[0] + (B[1] - cp[1]) * d[1])
check(abs(back - C.BR) < .5 and math.dist(B, cp) - C.BR < .5, f"contact point is on the BACK of the ball, opposite the flight ({back:.1f} px of r {C.BR})")
check(math.dist(toe_c, cp_c) < 1.0, f"toe is exactly at the contact point at contact (off {math.dist(toe_c, cp_c):.2f} px)")
ang = lambda v: math.degrees(math.atan2(v[1], v[0]))
toe_dir = (toe_c[0] - toe_b[0], toe_c[1] - toe_b[1])
ball_dir = (fl1[0] - B[0], fl1[1] - B[1])
diff = abs((ang(toe_dir) - ang(ball_dir) + 180) % 360 - 180)
check(diff < 3, f"the boot moves where the ball goes: {ang(toe_dir):.1f} vs {ang(ball_dir):.1f} deg (diff {diff:.2f})")
# the ball goes forward = up the screen, toward the goal (camera is behind the player)
_, _, _, fend = scene(C.MACRO_END - 1e-4)
check(ball_dir[1] < 0 and fend[1] < C.BY - 300, f"ball leaves UP the screen toward the goal, not sideways (dy {ball_dir[1]:.1f}, ends at y {fend[1]:.0f})")
# the flight is one straight line on screen, and the toe never moves backwards along the kick line
pts = [scene(t)[3] for t in [tc + i * fr for i in range(1, int((C.MACRO_END - tc) * 30))]]
dev = max(abs((p[0] - B[0]) * d[1] - (p[1] - B[1]) * d[0]) for p in pts)
check(dev < 1.0, f"ball flies in a straight line in the close-up (max {dev:.2f} px off the kick line)")
toes = [scene(t)[0] for t in [i * fr for i in range(int(C.MACRO_END * 30))]]
prog = [(p[0] - cp[0]) * d[0] + (p[1] - cp[1]) * d[1] for p in toes]
check(all(b >= a - 1e-6 for a, b in zip(prog, prog[1:])), "toe only moves forward along the kick line (back-swing -> contact -> follow-through)")
# and the close-up's ball lands exactly on its real projected position at the cut
img, box, sh, c, off = C.strike_scene(C.MACRO_END - 1e-4)
b_ = C.ball_world(C.MACRO_END)
wx, wy = c.p(b_[0], b_[1] - off, b_[2])
check(math.dist(fend[:2], (wx, wy)) < 1.0, f"close-up: ball reaches its real screen position at the cut (off by {math.dist(fend[:2], (wx, wy)):.2f} px)")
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
