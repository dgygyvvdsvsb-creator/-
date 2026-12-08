"""the four concepts in the team animation standard v1 (life.py), unchanged: identity + a 3.4 s idle clip.
python3 idle_test.py OUTDIR  ->  OUTDIR/new_players_idle.mp4, new_players_identity.txt"""
import os, sys, math, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../tests")]
import new_players as N
import cams as C                                    # the test-6 camera / pitch / grading, nothing changed
from life import Player, life_parts
from persp import ground_shadow, sprite_at, ball_at, Cam
from cine import draw_body_kick, stand_body, PX_M
from style import font, lerp, clamp
from PIL import Image, ImageDraw, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../out/concepts")
os.makedirs(OUT, exist_ok=True)
T = 3.4
BALL = lambda t: (1.6 * math.sin(math.tau * t / 3.4), 20.2)         # a ball rolled across in front of them
SPOT = {"A": (-1.8, 18.6), "B": (1.0, 18.3), "C": (-1.0, 22.0), "D": (2.4, 22.2)}
VIEW = {"A": "back", "B": "back", "C": "front", "D": "front"}
PL = {k: Player(mk, VIEW[k], (lambda s: (lambda t: s))(SPOT[k]), T, seed=21 + 7 * i, look_at=BALL,
                stance=(lambda t: .35) if k in "CD" else (lambda t: .0))
      for i, (k, mk) in enumerate(N.NEW.items())}
CAM = C.YawCam(0.0, 13.0, 0.0, camH=3.2, hor=330)

# 1. identity: each one rebuilt from his parts = his sprite (same test as for the existing cast)
GREEN_BG = (40, 120, 60, 255)
cam0 = Cam(0.0, 1.0, 640)
lines = []
for k, mk in N.NEW.items():
    for view in ("front", "back"):
        sp = mk(view=view, pose="stand")
        a_ = Image.new("RGBA", (720, 1280), GREEN_BG); b_ = a_.copy()
        sprite_at(a_, cam0, sp, 0.0, 4.0)
        draw_body_kick(b_, cam0, life_parts(sp), stand_body(0.0, 4.0))
        best = None
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                bb = Image.new("RGBA", b_.size, GREEN_BG); bb.alpha_composite(b_, (dx, dy))
                d = ImageChops.difference(a_.convert("RGB"), bb.convert("RGB")).convert("L").point(lambda v: 255 if v > 30 else 0)
                n = sum(1 for v in d.get_flattened_data() if v)
                best = n if best is None else min(best, n)
        area = sum(1 for v in sp.getchannel("A").get_flattened_data() if v) * (PX_M * cam0.k(4.0)) ** 2
        pct = 100 * best / area
        lines.append(f"{'OK  ' if pct < 6 else 'FAIL'} {k} {view}: rebuilt from parts = sprite ({pct:.1f} % pixels differ)")
open(os.path.join(OUT, "new_players_identity.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))


# 2. idle clip, the standard v1 layer as it is
def frame(t):
    img = C.yaw_world(CAM, Zg=C.G)
    fc = CAM.flat()
    items = []
    for k, pl in PL.items():
        X, Z = pl.path(t)
        xr, zr = CAM.to_cam(X, Z)
        items.append((zr, lambda pl=pl, xr=xr, zr=zr: (ground_shadow(img, fc, xr, zr, .42), pl.draw(img, CAM, t))))
    bx, bz = CAM.to_cam(*BALL(t))
    items.append((bz, lambda: ball_at(img, fc, bx, bz, .11)))
    for _, f in sorted(items, key=lambda it: -it[0]):
        f()
    out = C.grade_hd(img, t, (0, 0, C.FW, C.FH))
    d = ImageDraw.Draw(out)
    for k, pl in PL.items():
        X, Z = pl.path(t)
        x, y = fc.p(*CAM.to_cam(X, Z), 0.0)
        vx, vy = C.to_view((0, 0, C.FW, C.FH), x, y)
        d.text((vx * 1.5, vy * 1.5 + 26), f"NEW {k}", font=font(800, 26), fill=(255, 214, 60), anchor="mm",
               stroke_width=3, stroke_fill=(12, 16, 40))
    return C.label(out, "NEW PLAYERS · CONCEPTS", "team animation standard v1 · idle, eyes on the ball")


tmp = os.path.join(OUT, "_idle"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i in range(int(T * 30)):
    frame(i / 30).convert("RGB").save(f"{tmp}/{i:04d}.png")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "30", "-i", f"{tmp}/%04d.png", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "new_players_idle.mp4")], check=True)
shutil.rmtree(tmp)
print("clip ->", os.path.join(OUT, "new_players_idle.mp4"))
