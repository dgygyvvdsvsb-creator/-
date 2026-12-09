"""STAGE 2 · ball. python3 ep19/tests/stage2_ball.py
EP18 scene 7's ball rebuilt from the storyboard as touches (fbs.Ball via Board.build_ball), checked, and drawn
next to EP18's hand-made ball7(). Movement = stage 1 in BOTH halves, so only the ball differs."""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import X, E, F, OUT, board, over7, mp4, SITU   # noqa: E402

B = board()
ball = B.build_ball("7", air={1.5: X.R, 3.6: 1.0}, parts={4.4: "hands"})
print("touches:")
for t, who, part, label in ball.touches:
    print(f"   {t:4.2f}  {who:6s} {part:6s} {label}")
iss = B.check("7", situations=SITU)
X.checks.report([i for i in iss if i.code not in ("launch", "stop_dead")], "stage 2 · scene 7 ball + contacts")
for t, lbl in ((0.65, "pass"), (2.25, "long ball"), (4.0, "shot")):
    v = ball.vel(t)
    print(f"   {lbl:10s} speed {sum(q * q for q in v) ** .5:5.1f} m/s, height {ball.at(t)[2]:.2f} m at {t}s")

T, FPS = 4.6, 30
fdir = os.path.join(OUT, "s2_frames")
os.makedirs(fdir, exist_ok=True)
strip = []
for i in range(int(T * FPS) + 1):
    g = i / FPS
    c = E.cam7(g)
    halves = []
    for mode in ("old", "new"):
        img = F.world(c)
        F.goals(img, c, False)
        ov = {k: v for k, v in over7(g).items() if v}
        acts = X.team(B, "7", g, c, over=ov, ball=(mode == "new"))
        if mode == "old":
            bx, bz, by = E.ball7(g)
            acts.append((bx, bz, "ball", by, 0, F.spin(E.ball7, 0.0, g, c)))
        F.draw_actors(img, c, acts)
        F.goals(img, c, True)
        halves.append(img.convert("RGB"))
    w, h = halves[0].size
    sbs = Image.new("RGB", (w * 2 + 8, h))
    sbs.paste(halves[0], (0, 0)); sbs.paste(halves[1], (w + 8, 0))
    d = ImageDraw.Draw(sbs)
    d.text((20, h - 40), f"EP18 ball7()  g={g:.2f}", fill=(255, 255, 0)); d.text((w + 28, h - 40), "EP19 fbs.Ball", fill=(255, 255, 0))
    sbs.save(os.path.join(fdir, f"f_{i:04d}.png"))
    if 2.9 <= g <= 3.75:                                   # #17's control, dribble and shot, every frame
        x, y = c.p(*B.tracks("7")["N17"].at(g))
        box = (int(x) - 90, int(y) - 200, int(x) + 90, int(y) + 40)
        strip.append((halves[0].crop(box), halves[1].crop(box), g))
mp4(os.path.join(fdir, "f_%04d.png"), os.path.join(OUT, "stage2_ball_s07.mp4"))
cw, ch = strip[0][0].size
sheet = Image.new("RGB", (cw * len(strip), ch * 2 + 30), (10, 10, 20))
for k, (a, b, g) in enumerate(strip):
    sheet.paste(a, (k * cw, 15)); sheet.paste(b, (k * cw, ch + 30))
    ImageDraw.Draw(sheet).text((k * cw + 4, 0), f"{g:.2f}", fill=(255, 255, 0))
sheet.save(os.path.join(OUT, "stage2_strip_N17.png"))
