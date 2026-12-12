"""EP20 · scene 5 physics check (a diagram, NOT animation/render): side view of #17's chip over YOU, YOU's run back,
the catch, and #6 following the shot. Units: metres, seconds; player sprites are 1.6 m (engine), goal 5 x 2 m.
  python3 ep20/tests/s05_physics.py   -> ep20/out/tests/s05_physics.png (+ table printed)"""
import math
import os

from PIL import Image, ImageDraw

G = 9.8
Z0, ZK0 = 12.8, 5.5          # shot from z=12.8; YOU starts 5.5 m off his line (he came out as #3's back-pass option)
APEX_H, R = 4.2, None      # a high chip: apex 4.2 m, 1.9 m at the line -> under the 2 m bar
_q = APEX_H / 1.9
_b = 2 * Z0 - 4 * _q * Z0
R = (-_b - math.sqrt(_b * _b - 4 * Z0 * Z0)) / 2
A = 1.9 / (Z0 * R)
Z_APEX = (Z0 - R) / 2
VX = (Z0 - Z_APEX) / math.sqrt(2 * APEX_H / G)       # horizontal speed so the rise time matches the apex height
REACH_STAND, REACH_JUMP = 2.0, 2.4                   # 1.6 m player: arms up / with a jump
BACK_SPEED = 4.2                                     # turn-and-sprint toward his goal (not a backpedal)
T_TURN = .20                                         # reads the chip, turns
Z_SET = .8                                           # where he plants and jumps


def ball(t):
    z = Z0 - VX * t
    return z, A * (Z0 - z) * (z + R)


def you(t):
    if t < T_TURN:
        return ZK0
    return max(Z_SET, ZK0 - BACK_SPEED * (t - T_TURN))


def six(t, z6=17.5, start=-.15, v=7.0):
    return max(1.0, z6 - v * max(0.0, t - start))


rows = []
t = 0.0
while t <= 2.6001:
    bz, bh = ball(t)
    rows.append((t, bz, bh, you(t), six(t)))
    t += .1
t_set = T_TURN + (ZK0 - Z_SET) / BACK_SPEED
t_catch = next(i / 100 for i in range(400) if A * (Z0 - (Z0 - VX * i / 100)) * ((Z0 - VX * i / 100) + R) <= 2.38 and Z0 - VX * i / 100 < 2)
print(f"VX={VX:.1f} m/s  apex z={Z_APEX:.2f} h={APEX_H}  ball over YOU's start (z=5.5): h={ball((Z0-5.5)/VX)[1]:.2f} m")
print(f"YOU planted at z={Z_SET} at t={t_set:.2f} s; ball reaches 2.38 m (catch height) at t={t_catch:.2f} s, z={ball(t_catch)[0]:.2f}, h={ball(t_catch)[1]:.2f} m "
      f"(jump reach {REACH_JUMP}); ball at the line h={ball(Z0/VX)[1]:.2f} m (bar 2.0)")
print(f"#6 at t_catch: z={six(t_catch):.1f};  at t_catch+0.8: z={six(t_catch + .8):.1f}")
for r in rows:
    print("t=%.1f  ball z=%5.2f h=%4.2f   YOU z=%4.2f   #6 z=%5.2f" % r)

# diagram
S, PAD = 60, 60
W, H = int(15 * S) + 2 * PAD, int(5 * S) + 2 * PAD + 140
im = Image.new("RGB", (W, H), (14, 20, 36))
d = ImageDraw.Draw(im)
X = lambda z: PAD + int(z * S)
Y = lambda h: PAD + int((4.5 - h) * S)
d.line([X(0), Y(0), X(15), Y(0)], fill=(60, 160, 70), width=3)
d.line([X(0), Y(0), X(0), Y(2.0)], fill=(255, 255, 255), width=4)            # post / bar height
d.line([X(0), Y(2.0), X(-0.8), Y(2.0)], fill=(255, 255, 255), width=4)
d.text((X(0) - 10, Y(2.0) - 22), "bar 2.0", fill=(255, 255, 255))
pts = [(X(ball(i / 50)[0]), Y(ball(i / 50)[1])) for i in range(int(Z0 / VX * 50) + 1)]
d.line(pts, fill=(255, 220, 60), width=3)
for tt in (0, .4, .8, 1.0, t_catch):
    bz, bh = ball(tt)
    d.ellipse([X(bz) - 6, Y(bh) - 6, X(bz) + 6, Y(bh) + 6], fill=(255, 255, 255))
    d.text((X(bz) + 8, Y(bh) - 18), f"{tt:.2f}s", fill=(255, 220, 60))
for tt, col in ((0, (120, 200, 120)), (.6, (120, 200, 120)), (t_set, (120, 255, 120))):
    z = you(tt)
    d.rectangle([X(z) - 6, Y(1.6), X(z) + 6, Y(0)], outline=col, width=2)
    d.text((X(z) - 20, Y(0) + 6), f"YOU {tt:.2f}", fill=col)
z = Z_SET
d.line([X(z), Y(1.6), X(z), Y(REACH_JUMP)], fill=(120, 255, 120), width=2)
d.text((X(z) + 8, Y(REACH_JUMP) - 4), f"jump reach {REACH_JUMP}", fill=(120, 255, 120))
for tt in (0, t_catch, t_catch + .8):
    z6 = six(tt)
    d.rectangle([X(z6) - 6, Y(1.6), X(z6) + 6, Y(0)], outline=(180, 120, 255), width=2)
    d.text((X(z6) - 14, Y(0) + 22), f"#6 {tt:.2f}", fill=(180, 120, 255))
d.text((PAD, H - 120), "EP20 s05 side view (z = metres from our goal line). Not an animation.", fill=(255, 255, 255))
d.text((PAD, H - 96), f"chip from z={Z0}, apex {APEX_H} m over z={Z_APEX:.1f}; YOU turns at {T_TURN}s, runs {BACK_SPEED} m/s, plants at z={Z_SET}",
       fill=(200, 200, 210))
d.text((PAD, H - 72), f"catch at t={t_catch:.2f}s, z={ball(t_catch)[0]:.2f}, h={ball(t_catch)[1]:.2f} m; #6 (from z=17.5, 7 m/s) is at z={six(t_catch):.1f} then",
       fill=(200, 200, 210))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out/tests/s05_physics.png")
im.save(OUT)
print("saved", OUT)
