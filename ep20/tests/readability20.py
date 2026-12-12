"""EP20 · concept check (NOT the episode, NOT a render): is #3's dummy readable on a phone?

Still frames only, built from the existing EP18/EP19 drawing functions (read only; engine and EP01–EP19 untouched).
Three camera options x four moments of the dummy; each sheet also shows the frame at phone size (~390 px wide).
  python3 ep20/tests/readability20.py      -> ep20/out/tests/readability/*.png
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../ep19/tests"))
import stage6_scenes as S6                               # noqa: E402

F = S6.F
OUT = os.path.join(HERE, "../out/tests/readability")
os.makedirs(OUT, exist_ok=True)

# world: our goal z=0, Kai's z=40. YOU rolls from (0,4); #3 at (1.5,11) facing YOU (down); the ball runs on through
# his legs toward #8, free at (-2.5,17); #17 on #3's back-right, #6 closing from the left-front; Dante far, on Leo.
BALL = [(0.0, 0.0, 5.0), (1.0, 1.5, 11.0), (2.0, -2.2, 16.6)]      # (t, x, z) — through #3's feet at t=1.0


def ball(t):
    for (t0, x0, z0), (t1, x1, z1) in zip(BALL, BALL[1:]):
        if t <= t1:
            k = max(0.0, (t - t0) / (t1 - t0))
            return x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
    return BALL[-1][1:]


def actors(t, c, legs_open):
    bx, bz = ball(t)
    n17 = (2.6, 12.0 - .4 * min(t, 1.0))
    n6 = (-1.6 + 1.6 * min(t, 1.2), 8.8 + 1.0 * min(t, 1.2))
    acts = [
        (0.0, 4.0, F.sprite("YOU", c, "up", pose="stand"), 0, 1.6),
        (1.5, 11.0, F.sprite("N3", c, "down", pose="ready" if legs_open else "stand", look=1 if t < .6 else 0), 0, 1.6),
        (*n17, F.sprite("N17", c, "down", pose="run", phase=t * 3 % 1), 0, 1.6),
        (*n6, F.sprite("N6", c, "up", pose="run", phase=t * 3 % 1), 0, 1.6),
        (-2.5 + .3 * t, 17.0, F.sprite("N8", c, "down", pose="ready"), 0, 1.6),
        (5.5, 23.0, F.sprite("LEO", c, "up", pose="stand"), 0, 1.6),
        (5.0, 25.0, F.sprite("DANTE", c, "down", pose="stand"), 0, 1.6),
        (bx, bz, "ball", 0, 0),
    ]
    return acts


CAMS = {
    "A_low_behind_3": lambda: F.SCam(2.2, 15.0, 1.1, 520, down=True, f=900),       # low, behind #3, toward YOU
    "B_over_YOU": lambda: F.SCam(.3, 1.0, 1.6, 480, down=False, f=900),            # over YOU's shoulder, up the pitch
    "D_ball_eye": lambda: F.SCam(1.0, 6.6, .55, 600, down=False, f=900),           # ball's eye: low, in front of #3, up the pitch
    "E_behind_8": lambda: F.SCam(-2.0, 21.5, 2.2, 440, down=True, f=900),          # behind the free #8, toward #3 and YOU
}


def frame(t, cam, legs_open=True):
    c = cam()
    img = F.world(c)
    F.goals(img, c, False)
    F.draw_actors(img, c, actors(t, c, legs_open))
    F.goals(img, c, True)
    return img.convert("RGB")


def sheet(name, cam):
    ts = (.6, .95, 1.15, 1.6)
    full = [frame(t, cam) for t in ts]
    W = 300
    out = Image.new("RGB", (W * 4 + 50, 540 + 300), (10, 14, 32))
    d = ImageDraw.Draw(out)
    for i, (t, im) in enumerate(zip(ts, full)):
        out.paste(im.resize((W, int(W * 1280 / 720)), Image.LANCZOS).crop((0, 0, W, 533)), (10 + i * (W + 10), 30))
        d.text((14 + i * (W + 10), 8), f"{name}  t={t:.2f}", fill=(255, 220, 60))
    # phone-size crops of the key moment (ball between the legs), at 1:1 of a ~390 px wide phone screen
    ph = full[1].resize((390, 693), Image.LANCZOS)
    out.paste(ph.crop((0, 130, 390, 420)), (10, 560))
    d.text((410, 570), "phone size (390 px wide), t=0.95 — ball between #3's feet", fill=(255, 255, 255))
    full[1].save(os.path.join(OUT, f"{name}_t095_full.png"))
    out.save(os.path.join(OUT, f"{name}_sheet.png"))


if __name__ == "__main__":
    for n, c in CAMS.items():
        sheet(n, c)
    print("ok", OUT)
