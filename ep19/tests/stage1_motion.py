"""STAGE 1 · motion. python3 ep19/tests/stage1_motion.py
EP18 scene 7 (kick-off), same camera, same poses for the kicks and the keeper, same ball:
left = EP18 (frames18.team: linear paths, legs at t*2.8), right = EP19 (fbs.Track + sprites.run_kwargs).
Outputs ep19/out/tests/stage1_motion_s07.mp4, stage1_strip_N8.png and the numbers."""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import X, E, F, OUT, board, over7, mp4, SITU   # noqa: E402

B = board()
T, FPS = 4.6, 30
fdir = os.path.join(OUT, "s1_frames")
os.makedirs(fdir, exist_ok=True)


def frame(g, mode, i):
    c = E.cam7(g)
    img = F.world(c)
    F.goals(img, c, False)
    ov = {k: v for k, v in over7(g).items() if v}
    if mode == "old":
        acts = F.team("7", g, c, over={**{k: dict(face="down") for k in ("DANTE", "N6", "N17")}, **ov,
                                       "N8": dict(face="up" if g < 1.6 else "down")}, ball=False)
    else:
        acts = X.team(B, "7", g, c, frame=i, over=ov, ball=False)
    bx, bz, by = E.ball7(g)
    acts.append((bx, bz, "ball", by, 0, F.spin(E.ball7, 0.0, g, c)))
    F.draw_actors(img, c, acts)
    F.goals(img, c, True)
    return img.convert("RGB"), c


strip = []
for i in range(int(T * FPS) + 1):
    g = i / FPS
    a, c = frame(g, "old", i)
    b, _ = frame(g, "new", i)
    w, h = a.size
    sbs = Image.new("RGB", (w * 2 + 8, h), (0, 0, 0))
    sbs.paste(a, (0, 0)); sbs.paste(b, (w + 8, 0))
    d = ImageDraw.Draw(sbs)
    d.text((20, h - 40), f"EP18  g={g:.2f}", fill=(255, 255, 0)); d.text((w + 28, h - 40), "EP19 / FBS", fill=(255, 255, 0))
    sbs.save(os.path.join(fdir, f"f_{i:04d}.png"))
    if i % 3 == 0 and g <= 2.4:                             # #8: standstill -> 9.6 m run -> turn
        x, y = c.p(*B.tracks("7")["N8"].at(g))
        box = (int(x) - 70, int(y) - 190, int(x) + 70, int(y) + 30)
        strip.append((a.crop(box), b.crop(box), g))
mp4(os.path.join(fdir, "f_%04d.png"), os.path.join(OUT, "stage1_motion_s07.mp4"))
cw, ch = strip[0][0].size
sheet = Image.new("RGB", (cw * len(strip), ch * 2 + 30), (10, 10, 20))
for k, (a, b, g) in enumerate(strip):
    sheet.paste(a, (k * cw, 15)); sheet.paste(b, (k * cw, ch + 30))
    ImageDraw.Draw(sheet).text((k * cw + 4, 0), f"{g:.1f}s", fill=(255, 255, 0))
sheet.save(os.path.join(OUT, "stage1_strip_N8.png"))

# numbers: what the checks say about scene 7 as it moves now
iss = B.check("7", situations=SITU)
X.checks.report(iss, "stage 1 · scene 7 (EP19 movement)")
rec = B.rec.check()
X.checks.report(rec, "stage 4 preview · poses drawn in scene 7")
for n, tr in B.tracks("7").items():
    st = [tr.state(k / 30) for k in range(1, int(T * 30))]
    print(f"  {n:6s} top speed {max(s['speed'] for s in st):4.1f} m/s  peak accel {max(s['accel'] for s in st):5.1f}  "
          f"peak brake {-min(s['accel'] for s in st):5.1f}")
