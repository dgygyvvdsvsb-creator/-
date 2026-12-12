"""EP20 · COMPOSITION STILLS for the whole episode (v1.3, 62.5 s). Still frames only: no clip, no render, no voice.

  python3 ep20/tests/frames20.py            -> ep20/out/frames/EP20_frames_C01.png … C10.png (phone-size tiles, 390 px)
                                              + EP20_frames_overview.png (every frame, 195 px) + frames_flags.txt

Each frame is drawn with the same functions as the tests (tests20.py, read-only imports of EP18/EP19 drawing code).
Scenes 1, 3, 5, 6 reuse the tested shots; the rest is built here from the storyboard v1.3.
Every live frame lists its REQUIRED elements; the checker projects them through the frame's camera and flags
  - a player shorter than 40 px on the phone (74 px in the 720-px frame),
  - the ball smaller than 6 px on the phone (11 px in the frame),
  - anything required within 50 px of the side edges, under the TikTok bottom band (y > 1088) or off-screen.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tests20 as T                                        # noqa: E402

F, S, U = T.F, T.S, T.U
Path, body, sp, cap, draw, window = T.Path, T.body, T.sp, T.cap, T.draw, T.window
GREEN, PURPLE, Y_, W_ = T.GREEN, T.PURPLE, F.Y_, F.W_
OUT = os.path.join(HERE, "../out/frames")
os.makedirs(OUT, exist_ok=True)
NAVY = (10, 14, 32)
PHONE = 390 / 720
ORANGE = (252, 150, 40)


def ui(im, chip=True):
    F.banner(im, 20)
    if chip:
        U.score_chip(im, "2ND HALF · 1–1")
    return im


# ================================================================ drawn inserts (coarse 144 x 256 grid, x5)
def _canvas(bg_stripes=True):
    g = Image.new("RGB", (144, 256), (40, 138, 68))
    d = ImageDraw.Draw(g)
    if bg_stripes:
        for i, y in enumerate(range(0, 256, 18)):
            d.rectangle([0, y, 144, y + 17], fill=(46, 150, 74) if i % 2 else (40, 138, 68))
    return g, d


def _outline(layer):
    """1-px dark outline around everything drawn on an RGBA layer (series rule: dilate the alpha)"""
    a = layer.split()[3]
    from PIL import ImageFilter
    ring_ = a.filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", layer.size, (22, 18, 30, 0))
    out.putalpha(ring_)
    out.alpha_composite(layer)
    return out


def _px_ball(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(248, 248, 248, 255))
    d.ellipse([cx - r * .35, cy - r * .35, cx + r * .35, cy + r * .35], fill=(30, 30, 40, 255))
    for a in range(0, 360, 72):
        x = cx + math.cos(math.radians(a + 18)) * r * .78
        y = cy + math.sin(math.radians(a + 18)) * r * .78
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(30, 30, 40, 255))


def _colors(name):
    """kit colours sampled from the series sprite (front view, standing)"""
    c = F.SCam(0, 10, 1.3, 520, down=False, f=900)
    s = F.sprite(name, c, "down", pose="stand").convert("RGBA")
    W, H = s.size
    px = s.load()
    col = lambda y: px[W // 2 - 4, y][:3]
    return dict(short=col(int(H * .66)), skin=col(int(H * .78)), sock=col(int(H * .88)), boot=col(H - 2))


def feet17(mode):
    """the shared drawn close-up of #17's feet. mode 'flat' (S4: both feet planted, weight even, he does not bite)
    or 'lean' (S8b: weight on the LEFT leg — knee bent, heel down — right leg out front-right on the toe)"""
    k = _colors("N17")
    g, d0 = _canvas()
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d0.rectangle([0, 150, 144, 152], fill=(236, 240, 232))          # a touchline-white mowing edge as a ground cue
    if mode == "flat":
        legs = [((46, 40), (44, 200)), ((98, 40), (100, 200))]        # (hip, ankle) — straight, wide, planted
    else:
        legs = [((44, 40), (52, 206)), ((98, 40), (122, 176))]        # left: under the body; right: out, on the toe
    for i, ((hx, hy), (ax, ay)) in enumerate(legs):
        d.rectangle([hx - 19, 0, hx + 19, hy + 4], fill=k["short"] + (255,))           # shorts
        knee = ((hx + ax) / 2 + (8 if mode == "lean" and i == 0 else 0), (hy + ay) / 2 + 6)
        d.line([(hx, hy), knee], fill=k["skin"] + (255,), width=30)
        d.line([knee, (ax, ay - 30)], fill=k["sock"] + (255,), width=28)
        d.line([(hx, hy + 8), (hx, hy + 12)], fill=W_ + (255,), width=20) if False else None
        d.rectangle([knee[0] - 14, knee[1] + 6, knee[0] + 14, knee[1] + 12], fill=(240, 240, 240, 255))   # sock band
        if mode == "lean" and i == 1:                                  # on the toe: boot tilted, heel up
            d.polygon([(ax - 12, ay - 30), (ax + 14, ay - 26), (ax + 24, ay + 2), (ax - 2, ay + 4)], fill=k["boot"] + (255,))
        else:
            d.rectangle([ax - 14, ay - 30, ax + 20, ay], fill=k["boot"] + (255,))     # boot flat on the grass
            d.rectangle([ax - 14, ay - 4, ax + 20, ay], fill=(200, 200, 200, 255))    # studs/sole
    lay = _outline(lay)
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))                     # contact shadows = where the weight is
    ds = ImageDraw.Draw(sh)
    for i, ((hx, hy), (ax, ay)) in enumerate(legs):
        heavy = mode == "flat" or i == 0
        w = 26 if heavy else 12
        ds.ellipse([ax - w, ay - 6, ax + w + 6, ay + 8], fill=(0, 40, 10, 150 if heavy else 70))
    g = g.convert("RGBA")
    g.alpha_composite(sh)
    g.alpha_composite(lay)
    return g.convert("RGB").resize((720, 1280), Image.NEAREST)


def macro_touch(k):
    """S8g macro (0.4 s test): #3's right boot, OUTSIDE of the foot pushes the ball left-forward. k 0 before,
    .5 contact, 1 after"""
    c3 = _colors("N3")
    g, _ = _canvas()
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fx = 96 - 10 * min(1, k * 2)                                         # the foot swings in (right -> left)
    d.line([(fx + 30, 0), (fx + 6, 150)], fill=c3["skin"] + (255,), width=24)
    d.line([(fx + 6, 110), (fx, 176)], fill=c3["sock"] + (255,), width=22)
    d.rectangle([fx - 30, 172, fx + 18, 200], fill=c3["boot"] + (255,))
    d.rectangle([fx - 30, 196, fx + 18, 200], fill=(200, 200, 200, 255))
    bx = 56 - 40 * max(0, k - .5) * 2                                    # the ball leaves to the left after contact
    by = 186 - 30 * max(0, k - .5) * 2
    _px_ball(d, bx, by, 15)
    lay = _outline(lay)
    g = g.convert("RGBA")
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([bx - 16, 196, bx + 18, 206], fill=(0, 40, 10, 120))
    g.alpha_composite(sh)
    g.alpha_composite(lay)
    return g.convert("RGB").resize((720, 1280), Image.NEAREST)


def gloves(im, cx, cy, s=1.0, closed=False):
    """YOU's orange gloves in the POV shot (S4b): two big mitts coming up toward the ball"""
    lay = Image.new("RGBA", (144, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    gx, gy = cx / 5, cy / 5
    gap = 22 if closed else 14
    for sgn in (-1, 1):
        x0 = gx + sgn * gap - 11
        d.rounded_rectangle([x0, gy, x0 + 22, gy + 26], 5, fill=ORANGE + (255,))
        d.rectangle([x0 + 2, gy + 26, x0 + 20, gy + 60], fill=(40, 170, 80, 255))    # green sleeves (shirt #0)
        d.rectangle([x0, gy + 18, x0 + 22, gy + 22], fill=(210, 100, 20, 255))
    lay = _outline(lay).resize((720, 1280), Image.NEAREST)
    im.paste(lay, (0, 0), lay)
    return im


# ================================================================ helpers
def P_(name, x, z, Y=0.0, ball=False):
    return (name, x, z, Y, ball)


FRAMES = []                                                # dict(t, scene, shot, fn, changed, note)


def frame(t, scene, shot, changed, note=""):
    def deco(fn):
        FRAMES.append(dict(t=t, scene=scene, shot=shot, fn=fn, changed=changed, note=note))
        return fn
    return deco


def ring_on(rings, x, z, col, k=1.0):
    rings.append((x, z, col, k))


# ================================================================ S01 (tested, R1 accepted) 0.0–4.0
def s1(u):
    def f():
        im = ui(T.s01(u))
        g = T.s1_game(u)
        cam = next(cf for t0, t1, cf in T.S1_CAMS if t0 <= u < t1) if u < 4.0 else T.S1_CAMS[-1][2]
        c = cam(g)
        bx, bz, _ = T.s1_ball(g)
        req = [P_("#3", *T.S1["N3"].at(g)[:2])] + ([P_("#8", *T.S1["N8"].at(g)[:2])] if u >= 1.25 else []) + \
              [P_("ball", bx, bz, .11, True)]
        return im, c, req
    return f


for u, shot in ((0.0, "1а"), (0.95, "1а"), (1.3, "1б"), (2.6, "1б"), (3.9, "1б")):
    frame(u, 1, shot, False)(s1(u))


# ================================================================ S02 (split: 2a / 2b) 4.0–7.0
S2 = dict(
    YOU=Path([(4.0, 2.5, 3.5), (5.0, 1.0, 2.4), (7.0, .5, 2.0)]),
    N3=Path([(4.0, 1.5, 11.0), (7.0, 1.6, 13.0)]),
    N17=Path([(4.0, 2.0, 11.8), (7.0, 1.9, 15.6)]),
    N6=Path([(4.0, .7, 11.8), (7.0, .4, 16.0)]),
    N8=Path([(4.0, .7, 18.5), (7.0, 1.0, 26.5)]),
    LEO=Path([(4.0, 5.5, 24.0), (7.0, 5.0, 28.0)]),
    DANTE=Path([(4.0, 4.5, 22.0), (7.0, 3.5, 27.5)]),
    KAI=Path([(4.0, .3, 38.4), (7.0, .2, 38.8)]),
)


def s2(t):
    def f():
        c = (F.SCam(.8, -7.0 + .7 * (t - 4.0), 7.5, 300, down=False, f=900) if t < 5.4 else
             F.SCam((S2["N8"].at(t)[0] + S2["LEO"].at(t)[0]) / 2, S2["N8"].at(t)[1] - 7.5, 2.4, 600, down=False, f=800))
        acts = []
        for n, face in (("N3", "up"), ("N17", "up"), ("N6", "up"), ("N8", "up"), ("LEO", "up"), ("DANTE", "down"),
                        ("KAI", "down")):
            acts.append((*S2[n].at(t)[:2], body(n, S2[n], t, face)[2], 0))
        yp = "reach" if 5.0 <= t < 5.4 else None
        acts.append((*S2["YOU"].at(t)[:2], body("YOU", S2["YOU"], t, "up", pose=yp)[2], 0))
        x8, z8, d8 = S2["N8"].at(t)
        bx, bz = x8 + .1, z8 + .55 + .25 * math.sin(d8 * 2)
        rings, chips = [], []
        for n, col, t0 in (("YOU", GREEN, 4.7), ("N3", GREEN, 4.85), ("N8", GREEN, 5.55), ("LEO", GREEN, 5.7)):
            x, z, _ = S2[n].at(t)
            ring_on(rings, x, z, col, window(t, t0, t0 + .6) or (1.0 if t >= t0 and t < 7.0 and n in ("N8", "LEO") and t >= 5.4 else 0))
        yx, yz, _ = S2["YOU"].at(t)
        chips.append((yx, yz, "YOU", GREEN, window(t, 4.2, 5.2)))

        def after(im):
            if t >= 4.2:
                cap(im, "LOSE — AND THEY TAKE ONE OF YOU.", keys=("ONE", "OF", "YOU."))
            ui(im)
        im = draw(c, acts, rings, chips, ball=(bx, bz, 0), after=after)
        req = ([P_("YOU", yx, yz), P_("#3", *S2["N3"].at(t)[:2])] if t < 5.4 else
               [P_("#8", x8, z8), P_("LEO", *S2["LEO"].at(t)[:2]), P_("ball", bx, bz, .11, True)])
        return im, c, req
    return f


for t, shot in ((4.0, "2а"), (5.0, "2а"), (5.35, "2а"), (5.45, "2б"), (5.8, "2б"), (6.95, "2б")):
    frame(t, 2, shot, True, "разделено на 2а/2б")(s2(t))


# ================================================================ S03 (tested + R5 ball insert 8.4–9.05) 7.0–12.0
def _cam3_insert(u):
    bx, bz, _ = T.s3_ball(u) or (0, 0, 0)
    return F.SCam(bx - .5, bz - 2.3, .32, 760, down=False, f=900)


S3_CAMS_V13 = [(0.0, .75, T._c3a1), (.75, 1.4, T.S3_CAMS[1][2]), (1.4, 2.05, _cam3_insert), (2.05, 5.01, T.S3_CAMS[2][2])]


def s3(u):
    def f():
        old = T.S3_CAMS
        T.S3_CAMS[:] = S3_CAMS_V13
        try:
            im = T.s03(u)
        finally:
            T.S3_CAMS[:] = old_cams
        ui(im, chip=u < T.T_TAC)
        cam = next(cf for t0, t1, cf in S3_CAMS_V13 if t0 <= u < t1)
        c = cam(u)
        if u >= T.T_TAC:
            return im, None, None
        b = T.s3_ball(u)
        req = [P_("#8", *T.S3["N8"].at(u)[:2])] if u < 1.4 else []
        if b is not None:
            req.append(P_("ball", b[0], b[1], .11, True))
        if 2.05 <= u:
            req += [P_("KAI", *T.S3["KAI"].at(u)[:2]), P_("LEO", *T.S3["LEO"].at(u)[:2])]
        return im, c, req
    return f


old_cams = list(T.S3_CAMS)
for u, shot, ch in ((0.0, "3а1", False), (.9, "3а2", False), (1.4, "3а2→вставка", True), (1.45, "вставка мяча", True),
                    (1.75, "вставка мяча", True), (2.0, "вставка мяча", True), (2.4, "3б", False), (3.8, "3б", False),
                    (4.1, "схема", False), (4.95, "схема", False)):
    frame(7.0 + u, 3, shot, ch, "R5: вставка мяча" if ch else "")(s3(u))


# ================================================================ S04 (P3) 12.0–18.5
def ball4(t):
    """Kai's long kick (2.2, 35.6) at 12.0 -> apex 9 m -> caught (0.3, 6.4) at 13.2, h 1.9; held; roll 13.6 ->
    (1.5, 12.3) at 15.6; #3's touch 15.8 -> 0.5 m off; #17's poke 16.6 -> squirts to (1.05, 12.65); #17 takes it 17.4"""
    if t < 13.2:
        k = (t - 12.0) / 1.2
        x = 2.2 + (.3 - 2.2) * k
        z = 35.6 + (6.4 - 35.6) * k
        h = 4 * 9.0 * k * (1 - k) + 1.9 * k
        return x, z, h
    if t < 13.6:
        return .3, 6.2, 1.1
    if t < 15.6:
        k = (t - 13.6) / 2.0
        k = 1 - (1 - k) ** 1.6
        return .3 + 1.2 * k, 6.0 + 6.3 * k, 0
    if t < 15.8:
        return 1.5, 12.3, 0
    if t < 16.6:
        k = min(1, (t - 15.8) / .3)
        return 1.5 + .15 * k, 12.3 + .45 * k, 0
    if t < 17.4:
        k = min(1, (t - 16.6) / .4)
        return 1.65 + (1.05 - 1.65) * k, 12.75 + (12.65 - 12.75) * k, 0
    x, z, _ = S4["N17"].at(t)
    return x + .05, z - .45, 0


S4 = dict(
    YOU=Path([(12.0, 0, 1.0), (13.1, .3, 6.1), (13.6, .3, 6.2), (14.6, .3, 5.5), (18.5, .3, 5.5)]),
    N3=Path([(12.0, 1.5, 12.5), (18.5, 1.5, 12.5)]),
    N17=Path([(12.0, 2.3, 13.1), (16.6, 2.3, 13.1), (17.4, .95, 13.3), (18.5, .9, 13.3)]),
    N6=Path([(12.0, .7, 19.8), (18.5, .5, 19.5)]),
    N8=Path([(12.0, .3, 19.0), (18.5, .3, 19.0)]),
    LEO=Path([(12.0, 3.6, 34.0), (18.5, -1.5, 24.0)]),
    DANTE=Path([(12.0, 2.6, 31.0), (18.5, 1.5, 22.0)]),
    KAI=Path([(12.0, 2.2, 35.6), (18.5, .4, 38.6)]),
)
S4_CAMS = [(12.0, 12.8, lambda t: F.SCam(0.0, -5.0, 5.0, 320, down=False, f=820)),
           (12.8, 13.4, lambda t: F.SCam(.3, 5.6, .9, 1000, down=False, f=700)),
           (13.4, 14.8, lambda t: F.SCam(.9, 3.2, 1.9, 470, down=False, f=900)),
           (14.8, 16.0, None),
           (16.0, 17.2, lambda t: F.SCam(1.7, 8.4, 1.4, 500, down=False, f=900)),
           (17.2, 18.51, lambda t: F.SCam(.8, -3.0, 4.0, 330, down=False, f=820))]


def s4(t):
    def f():
        cam = next(cf for t0, t1, cf in S4_CAMS if t0 <= t < t1)
        if cam is None:                                       # 4г: the drawn insert of #17's feet
            im = feet17("flat")
            ui(im)
            if t >= 15.4:
                cap(im, "#17 DOESN'T MOVE.", keys=("DOESN'T", "MOVE."))
            return im, None, None
        c = cam(t)
        pov = 12.8 <= t < 13.4
        acts = []
        if not pov:
            if t < 13.1:
                yspec = body("YOU", S4["YOU"], t, "up")[2]
            elif t < 13.6:
                yspec = dict(name="YOU", face="up", pose="hold")
            elif t < 13.9:
                yspec = dict(name="YOU", face="up", pose="kick", phase=1.0)
            else:
                yspec = dict(name="YOU", face="up", pose="stand")
            acts.append((*S4["YOU"].at(t)[:2], yspec, 0))
        p3 = "ready" if 15.2 <= t < 15.7 else ("kickL" if 15.7 <= t < 16.0 else "stand")
        s3 = sp(c, dict(name="N3", face="down", pose=p3))
        if t >= 16.7:
            s3 = S.head_down(s3) if not c.down else s3
        acts.append((*S4["N3"].at(t)[:2], s3, 0))
        p17 = "ready" if t < 16.4 else ("kick" if t < 16.8 else None)
        acts.append((*S4["N17"].at(t)[:2], body("N17", S4["N17"], t, "down", pose=p17, phase=1.0)[2], 0))
        for n, face in (("N6", "up"), ("N8", "down"), ("LEO", "down"), ("DANTE", "down"), ("KAI", "down")):
            acts.append((*S4[n].at(t)[:2], body(n, S4[n], t, face)[2], 0))
        b = ball4(t)
        show_ball = not (13.2 <= t < 13.6 and not pov)
        bx, bz, bh = b

        def after(im):
            if pov:
                sx, sy = c.p(bx, bz, bh)
                if t >= 13.05:
                    gloves(im, sx, sy - 10 if t < 13.2 else sy - 40, closed=t >= 13.2)
            if 13.6 <= t < 15.4:
                cap(im, "YOU GIVE IT TO HIM AGAIN.", keys=("AGAIN.",))
            if 16.6 <= t < 17.6:
                cap(im, "GONE.", keys=("GONE.",))
            ui(im)
        im = draw(c, acts, ball=(bx, bz, bh) if show_ball else None, after=after)
        req = [P_("ball", bx, bz, bh, True)] if show_ball else []
        if 13.4 <= t < 14.8:
            req += [P_("#3", *S4["N3"].at(t)[:2]), P_("#17", *S4["N17"].at(t)[:2])]
        if 16.0 <= t:
            req += [P_("#3", *S4["N3"].at(t)[:2]), P_("#17", *S4["N17"].at(t)[:2])]
        if t >= 17.2 or t < 12.8:
            req += [P_("YOU", *S4["YOU"].at(t)[:2])]
        return im, c, req
    return f


for t, shot in ((12.05, "4а"), (12.75, "4а"), (12.85, "4б POV"), (13.1, "4б POV"), (13.3, "4б POV"),
                (13.45, "4в"), (13.9, "4в"), (14.75, "4в"), (14.85, "4г вставка"), (15.6, "4г вставка"),
                (16.05, "4д"), (16.65, "4д"), (17.15, "4д"), (17.25, "4е"), (18.45, "4е")):
    frame(t, 4, shot, True, "П3")(s4(t))


# ================================================================ S05 (tested, R3) 18.5–25.5 + #3 reaction 22.6–23.4
def s5(u):
    def f():
        t = 18.5 + u
        if 4.1 <= u < 4.9:                                    # 5р: #3's reaction — hands on his head
            c = F.SCam(.5, 13.5, 1.4, 520, down=True, f=900)
            x3, z3, _ = T.P5["N3"].at(4.5)
            acts = [(x3, z3, dict(name="N3", face="up", pose="celebrate"), 0),
                    (*T.P5["N17"].at(4.5)[:2], dict(name="N17", face="up", pose="stand"), 0),
                    (-.1, -.35, dict(name="YOU", face="up", pose="hold"), 0)]
            im = draw(c, acts, after=lambda im: ui(im))
            return im, c, [P_("#3", x3, z3)]
        if u >= 4.9:                                          # 5д: YOU with the ball, #6 getting up
            c = F.SCam(.5, 6.0, 1.5, 480, down=True, f=900)
            yx, yz, ys, yY = T.you5(5.4)
            acts = [(yx, yz, ys, yY), (-1.0, 1.2, dict(name="N6", face="up", pose="sit" if u < 5.6 else "stand"), 0),
                    (*T.P5["N3"].at(5.5)[:2], dict(name="N3", face="down", pose="stand"), 0),
                    (*T.P5["N17"].at(5.5)[:2], dict(name="N17", face="down", pose="stand"), 0)]
            bx, bz, bh = T.ball5(5.4, (yx, yz, yY), c)
            im = draw(c, acts, ball=(bx, bz, bh), after=lambda im: ui(im))
            return im, c, [P_("YOU", yx, yz), P_("ball", bx, bz, bh, True)]
        im = T.s05(u)
        ui(im)
        cam = next(cf for t0, t1, cf in T.S5_CAMS if t0 <= u < t1)
        c = cam(u)
        yx, yz, ys, yY = T.you5(u)
        b = T.ball5(u, (yx, yz, yY), c)
        req = [P_("ball", *b, True)]
        if u >= 1.4:
            req.append(P_("YOU", yx, yz))
        else:
            req.append(P_("#17", *T.P5["N17"].at(u)[:2]))
        return im, c, req
    return f


for u, shot, ch in ((0.3, "5а", False), (1.1, "5б", False), (1.6, "5в", False), (1.95, "5в ловля", False),
                    (3.0, "5в #6", False), (4.15, "5р реакция #3", True), (4.85, "5р реакция #3", True),
                    (4.95, "5д", False), (6.9, "5д", False)):
    frame(18.5 + u, 5, shot, ch, "новый план 5р" if ch else "")(s5(u))


# ================================================================ S06 (tested, P2 + R4) 25.5–28.5
def s6(u):
    def f():
        im = T.s06(u)
        ui(im)
        if T.T_MEM0 <= u < T.T_MEM1:
            return im, None, None
        c = T._cam6(u)
        return im, c, [P_("#3", *T.P6["N3"].at(u)[:2])]
    return f


for u, shot in ((0.0, "6а"), (.5, "6а"), (1.35, "память EP19"), (1.9, "память EP19"), (2.2, "6б"), (2.95, "6б")):
    frame(25.5 + u, 6, shot, False)(s6(u))


# ================================================================ S07 (7a / 7b Leo / 7c; #17 shifted) 28.5–31.5
S7 = dict(
    YOU=Path([(28.5, 0, .8), (30.3, 0, .8), (30.8, 0, 1.6), (31.5, 0, .8)]),
    LEO=Path([(28.5, -5.0, 21.0), (31.5, -5.0, 21.0)]),
    DANTE=Path([(28.5, -3.0, 24.0), (31.5, -3.2, 23.6)]),
    N3=Path([(28.5, 1.0, 10.0), (31.5, 1.0, 10.0)]),
    N17=Path([(28.5, 1.6, 11.0), (31.5, 1.6, 11.0)]),                 # shifted 0.6 m: not hidden behind #3
    N8=Path([(28.5, 0, 19.0), (31.5, 0, 19.0)]),
    N6=Path([(28.5, .2, 19.8), (31.5, .2, 19.8)]),
    KAI=Path([(28.5, .2, 38.6), (31.5, .2, 38.6)]),
)


def ball7(t):
    if t < 30.3:
        return .42, .85, .95
    k = min(1, (t - 30.3) / 1.4)
    k = 1 - (1 - k) ** 1.5
    return 1.0 * k, 1.2 + 8.4 * k, 0


def s7(t):
    def f():
        leo_shot = 29.3 <= t < 29.8
        c = (F.SCam(-4.6, 16.5, 1.5, 480, down=False, f=950) if leo_shot else
             F.SCam(.55, -.2, 1.8, 470, down=False, f=600))
        look = -1 if t < 29.8 else 0
        if t < 30.3:
            yspec = dict(name="YOU", face="up", pose="hold", look=look)
        elif t < 30.6:
            yspec = dict(name="YOU", face="up", pose="kick", phase=1.0)
        else:
            yspec = body("YOU", S7["YOU"], t, "up")[2]
        acts = [(*S7["YOU"].at(t)[:2], yspec, 0),
                (*S7["LEO"].at(t)[:2], dict(name="LEO", face="down", pose="reach"), 0),
                (*S7["DANTE"].at(t)[:2], dict(name="DANTE", face="down", pose="ready"), 0),
                (*S7["N3"].at(t)[:2], dict(name="N3", face="down", pose="ready"), 0),
                (*S7["N17"].at(t)[:2], dict(name="N17", face="down", pose="ready"), 0),
                (*S7["N8"].at(t)[:2], dict(name="N8", face="down", pose="stand"), 0),
                (*S7["N6"].at(t)[:2], dict(name="N6", face="down", pose="stand"), 0),
                (*S7["KAI"].at(t)[:2], dict(name="KAI", face="down", pose="ready"), 0)]
        b = ball7(t)
        chips = [(*S7["LEO"].at(t)[:2], "LEO", GREEN, 1.0 if leo_shot else 0)]

        def after(im):
            if 28.8 <= t < 30.1:
                cap(im, "LEO'S FREE.", keys=("FREE.",))
            if t >= 30.1:
                cap(im, "YOU ROLL IT TO THREE.", keys=("THREE.",))
            ui(im)
        im = draw(c, acts, chips=chips, ball=b, after=after)
        if leo_shot:
            req = [P_("LEO", *S7["LEO"].at(t)[:2])]
        else:
            req = [P_("LEO", *S7["LEO"].at(t)[:2]), P_("#3", *S7["N3"].at(t)[:2]), P_("#17", *S7["N17"].at(t)[:2])]
            req.append(P_("ball", *b, True))
        return im, c, req
    return f


for t, shot in ((28.55, "7а"), (29.2, "7а"), (29.35, "7б Leo"), (29.75, "7б Leo"), (29.85, "7в"), (30.6, "7в"),
                (31.45, "7в")):
    frame(t, 7, shot, True, "7б + сдвиг #17")(s7(t))


# ================================================================ S08 (new cameras for а, в, г, д, е, ж, и) 31.5–45.0
S8 = dict(
    N3=Path([(31.5, 1.0, 10.0), (35.5, 1.0, 10.0), (36.3, -1.2, 13.2), (39.0, -3.2, 22.5), (40.5, -3.4, 24.0),
             (41.4, -3.3, 24.3), (42.4, -.5, 30.5), (45.0, .6, 34.0)]),
    N17=Path([(31.5, 1.4, 10.8), (34.9, 1.4, 10.8), (35.1, 2.0, 10.2), (35.6, 2.0, 10.2), (37.0, -.6, 13.5),
              (39.5, -2.4, 20.0), (45.0, -2.0, 24.0)]),
    DANTE=Path([(31.5, -2.0, 26.0), (37.0, -2.0, 26.0), (40.5, -3.0, 25.0), (45.0, -2.6, 26.0)]),
    LEO=Path([(31.5, -1.0, 27.0), (37.0, -1.0, 27.0), (41.5, .6, 31.1), (45.0, 1.6, 33.0)]),
    KAI=Path([(31.5, -.4, 38.8), (42.6, -.4, 38.8)]),
    N8=Path([(31.5, 0, 19.5), (45.0, 1.8, 24.5)]),
    N6=Path([(31.5, .3, 20.3), (45.0, 1.2, 25.0)]),
)


def ball8(t):
    if t < 35.5:
        x3, z3, _ = S8["N3"].at(t)
        return x3 + .2, z3 - .3, 0
    if t < 36.3:
        k = (t - 35.5) / .8
        k = 1 - (1 - k) ** 1.5
        return 1.2 + (-1.8 - 1.2) * k, 9.7 + (13.8 - 9.7) * k, 0
    if t < 41.4:
        x3, z3, d = S8["N3"].at(t)
        return x3 + .1, z3 + .6 + .2 * math.sin(d * 2.2), 0
    if t < 42.0:
        k = (t - 41.4) / .6
        return -3.3 + (.6 + 3.3) * k, 24.9 + (31.0 - 24.9) * k, 0
    if t < 42.5:
        return .6, 31.3, 0
    if t < 43.1:                                              # the shot: 14 m/s, h .5 at the line
        k = (t - 42.5) / .6
        return .6 + (2.2 - .6) * k, 31.3 + (40.0 - 31.3) * k, .5 * k
    k = min(1, (t - 43.1) / .4)                               # fingertips: 0.25 m right of the post, over the line
    return 2.2 + .55 * k, 40.0 + 1.2 * k, .5 + .1 * k


def kai8(t, c):
    x, z, _ = S8["KAI"].at(t)
    if t < 42.75:
        return x, z, dict(name="KAI", face="down", pose="ready"), 0
    if t < 43.35:                                             # the long dive to his right (+x), fingertips at 43.1
        k = (t - 42.75) / .6
        spr = F.dive_sprite("KAI", c, "down", 1)
        return x + 2.2 * k, z + .6 * k, spr, .6 * math.sin(math.pi * min(1, k * 1.1))
    spr = F.landed_sprite("KAI", c, "down", 1)
    return 1.8, 39.4, spr, S.ground_lift(spr)


def cam8(t):
    if t < 35.8:                                              # а / в / г: from our side, #3 face-on, #17 at his shoulder
        return F.SCam(1.4, 6.0, 1.0, 540, down=False, f=900)
    if t < 37.0:                                              # г: pull back with the touch
        k = (t - 35.8) / 1.2
        return F.SCam(1.4 - 2.2 * k, 6.0 - 1.0 * k, 1.0 + 3.0 * k, int(540 - 160 * k), down=False, f=900 - 100 * k)
    if t < 41.5:                                              # д / е / ж: high behind #3, follows the dribble
        x3, z3, _ = S8["N3"].at(min(t, 40.5))
        return F.SCam(x3 + .8, z3 - 6.3, 5.0, 330, down=False, f=800)
    if t < 42.8:                                              # з: behind Leo (unchanged)
        return F.SCam(.6, 26.0, 1.6, 470, down=False, f=900)
    return F.SCam(1.6, 43.0, 1.0, 560, down=True, f=650)       # и: behind Kai's goal, wider


def s8(t):
    def f():
        if 33.5 <= t < 34.1:
            im = feet17("lean")
            return ui(im), None, None
        if 35.4 <= t < 35.8:
            im = macro_touch((t - 35.4) / .4)
            return ui(im), None, None
        c = cam8(t)
        acts = []
        f3 = "down" if t < 35.6 else "up"
        p3 = "ready" if t < 35.5 else (None if t >= 35.7 else "kickL")
        acts.append((*S8["N3"].at(t)[:2], body("N3", S8["N3"], t, f3, pose=p3, phase=1.0)[2], 0))
        f17 = "down" if t < 36.2 else "up"
        p17 = "ready" if t < 34.9 else ("kick" if t < 35.6 else ("stand" if t < 36.2 else None))
        acts.append((*S8["N17"].at(t)[:2], body("N17", S8["N17"], t, f17, pose=p17, phase=1.0)[2], 0))
        for n, face in (("DANTE", "down"), ("N8", "up"), ("N6", "up")):
            acts.append((*S8[n].at(t)[:2], body(n, S8[n], t, face)[2], 0))
        pl = "kick" if 42.35 <= t < 42.7 else None
        acts.append((*S8["LEO"].at(t)[:2], body("LEO", S8["LEO"], t, "up", pose=pl, phase=1.0)[2], 0))
        acts.append(kai8(t, c))
        b = ball8(t)
        chips = [(*S8["DANTE"].at(t)[:2], "DANTE", PURPLE, window(t, 37.0, 38.0))]

        def after(im):
            if t >= 43.7:
                cap(im, "FINGERTIPS.", keys=("FINGERTIPS.",))
            ui(im)
        im = draw(c, acts, chips=chips, ball=b, after=after)
        req = [P_("ball", *b, True)] if t < 43.4 else []
        if t < 41.5:
            req.append(P_("#3", *S8["N3"].at(t)[:2]))
        if t < 35.8:
            req.append(P_("#17", *S8["N17"].at(t)[:2]))
        if 37.0 <= t < 41.5:
            req.append(P_("DANTE", *S8["DANTE"].at(t)[:2]))
        if 40.0 <= t < 42.8:
            req.append(P_("LEO", *S8["LEO"].at(t)[:2]))
        if t >= 42.8:
            kx, kz, _, _ = kai8(t, c)
            req.append(P_("KAI", kx, kz))
        return im, c, req
    return f


for t, shot in ((31.55, "а"), (33.4, "а"), (33.6, "б вставка ног"), (34.2, "в"), (35.2, "в выпад #17"),
                (35.45, "г макро до"), (35.6, "г макро касание"), (35.75, "г макро после"), (35.85, "г отъезд"),
                (36.9, "г отъезд"), (37.1, "д"), (38.9, "д"), (39.8, "е"), (40.6, "ж"), (41.45, "ж пас"),
                (41.9, "з"), (42.5, "з удар"), (42.85, "и"), (43.1, "и пальцы"), (43.6, "и"), (44.9, "и")):
    ch = shot.split()[0] in ("а", "в", "г", "д", "е", "ж", "и", "б")
    frame(t, 8, shot, ch, "новая камера" if ch else "")(s8(t))


# ================================================================ S09 (9а, 9в fixed; 9б camera set; 9г longer lens + ring)
S9 = dict(
    DANTE=Path([(45.0, 3.0, 41.0), (47.0, 2.9, 40.1), (54.0, 2.9, 40.1)]),
    N3=Path([(45.0, 2.0, 37.0), (49.1, 3.6, 34.6), (62.5, 3.6, 34.6)]),
    LEO=Path([(45.0, 1.6, 33.0), (54.0, .2, 22.0), (62.5, -.2, 18.0)]),
    N8=Path([(45.0, 1.8, 24.5), (54.0, .4, 18.0), (62.5, .2, 15.0)]),
    N6=Path([(45.0, 1.2, 25.0), (54.0, -1.0, 16.0), (62.5, -1.2, 13.0)]),
    N17=Path([(45.0, -2.0, 24.0), (54.0, -2.0, 15.0), (62.5, -2.0, 12.0)]),
    YOU=Path([(45.0, 0, .8), (62.5, 0, .8)]),
)
KAI9 = (1.8, 39.4)


def cam9(t):
    if t < 47.0:
        return F.SCam(2.2, 44.5, 1.3, 540, down=True, f=800)          # 9а — Kai, Dante, #3 all in frame
    if t < 49.0:
        return F.SCam(1.4, 34.4, .9, 560, down=False, f=1000)         # 9б — in the field, Kai face-on
    if t < 52.0:
        return F.SCam(3.9, 38.6, 1.4, 500, down=True, f=950)          # 9в — behind #3 (Kai's side)
    return F.SCam(.5, -3.6, 2.9, 400, down=False, f=2000)              # 9г / 10а — longer lens


def s9_acts(t, c):
    acts = []
    if t < 48.0:
        spr = F.landed_sprite("KAI", c, "down", 1)
        acts.append((*KAI9, spr, S.ground_lift(spr)))
    else:
        acts.append((*KAI9, dict(name="KAI", face="down", pose="sit", look=1), 0))
    acts.append((*S9["DANTE"].at(t)[:2], dict(name="DANTE", face="down", pose="hold"), 0))
    if t < 49.1:
        acts.append((*S9["N3"].at(t)[:2], body("N3", S9["N3"], t, "down")[2], 0))
    else:
        turned = t >= 50.2
        acts.append((*S9["N3"].at(t)[:2], dict(name="N3", face="up" if turned else "down", pose="stand"), 0))
    for n in ("LEO", "N8", "N6", "N17"):
        acts.append((*S9[n].at(t)[:2], body(n, S9[n], t, "down")[2], 0))
    if t >= 52.0:
        acts.append((*S9["YOU"].at(t)[:2], dict(name="YOU", face="up", pose="stand"), 0))
    return acts


def s9(t, s10=False):
    def f():
        c = cam9(t)
        acts = s9_acts(t, c)
        rings = []
        x3, z3, _ = S9["N3"].at(t)
        if t >= 52.0:
            ring_on(rings, x3, z3, Y_, 1.0)
        dx, dz, _ = S9["DANTE"].at(t)
        ball = (dx, dz - .25, .85)

        def after(im):
            if 47.3 <= t < 50.2:
                cap(im, "IF WE WIN — WE TAKE HIM.", keys=("TAKE", "HIM."), col=(235, 225, 255))
            if 50.7 <= t < 52.0:
                cap(im, "HE HEARD IT.", keys=("HEARD",))
            if s10:
                vote10(im, c, t)
            ui(im)
        im = draw(c, acts, rings, ball=ball, after=after)
        if t < 47.0:
            req = [P_("KAI", *KAI9), P_("DANTE", dx, dz), P_("#3", x3, z3)]
        elif t < 49.0:
            req = [P_("KAI", *KAI9)]
        elif t < 52.0:
            req = [P_("#3", x3, z3)]
        else:
            req = [P_("#3", x3, z3), P_("LEO", *S9["LEO"].at(t)[:2])]
        return im, c, req
    return f


def vote10(im, c, t):
    """arrows from YOU's gloves: 1 -> #3, 2 -> past #3 to Leo; two cards at the arrow ends; comment box"""
    d = ImageDraw.Draw(im, "RGBA")
    yx, yz, _ = S9["YOU"].at(t)
    gx, gy = c.p(yx + .25, yz, 1.0)
    gx, gy = max(60, min(660, gx)), min(1060, gy)
    x3, z3, _ = S9["N3"].at(t)
    lx, lz, _ = S9["LEO"].at(t)
    ends = [c.p(x3, z3, .8), c.p(lx, lz, .8)]
    cols = [Y_, (90, 168, 240)]
    for i, ((ex, ey), col, t0) in enumerate(zip(ends, cols, (54.5, 55.0))):
        k = min(1, max(0, (t - t0) / .6))
        if k <= 0:
            continue
        mx, my = gx + (ex - gx) * k, gy + (ey - gy) * k
        d.line([(gx, gy), (mx, my)], fill=col + (235,), width=12)
        if k >= 1:
            ux, uy = (ex - gx), (ey - gy)
            L = math.hypot(ux, uy)
            ux, uy = ux / L, uy / L
            d.polygon([(ex + ux * 22, ey + uy * 22), (ex - uy * 18, ey + ux * 18), (ex + uy * 18, ey - ux * 18)],
                      fill=col + (255,))
    texts = [("1", "KEEP TRUSTING #3.", "HE SHINES. THEY WANT HIM MORE."),
             ("2", "STOP FEEDING #3 THE BALL.", "HE'S SAFE. BUT HE SAW YOU STOP.")]
    for i, ((n, t1, t2), col, t0, (cx, cy)) in enumerate(zip(texts, cols, (54.8, 55.3), ((380, 330), (400, 960)))):
        k = U._pop(min(1, max(0, (t - t0) / .3)))
        if k <= 0:
            continue
        w, h = 520 * k, 140 * k
        x0, y0 = cx - w / 2, cy - h / 2
        d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 18, fill=NAVY + (240,), outline=col, width=5)
        if k > .9:
            d.ellipse([x0 + 16, y0 + 22, x0 + 80, y0 + 86], fill=col, outline=(22, 18, 30), width=4)
            d.text((x0 + 48, y0 + 54), n, font=F.font(900, 44), fill=(22, 18, 30), anchor="mm")
            size = 34
            while d.textlength(t1, font=F.font(900, size)) > w - 120 and size > 20:
                size -= 1
            d.text((x0 + 98, y0 + 52), t1, font=F.font(900, size), fill=col, anchor="lm")
            d.text((x0 + 98, y0 + 108), t2, font=F.font(800, 24), fill=W_, anchor="lm")
    if t >= 57.5:
        typed = "1 or 2?"[:max(0, min(7, int((t - 57.5) / 1.2 * 7)))]
        U.comment_box(im, typed, True)
    if t >= 54.0:
        cap(im, "THEY WANT HIM.", keys=("WANT", "HIM."))


for t, shot, ch in ((45.05, "9а", True), (46.9, "9а", True), (47.05, "9б", True), (48.5, "9б", True),
                    (49.05, "9в", True), (50.5, "9в", True), (51.95, "9в", True), (52.05, "9г", True),
                    (53.9, "9г", True)):
    frame(t, 9, shot, ch, "камера")(s9(t))
for t in (54.1, 55.0, 55.8, 58.0, 62.4):
    frame(t, 10, "10а", True, "камера + кольцо")(s9(t, s10=True))


# ================================================================ checker + sheets
def check(c, req):
    flags = []
    if c is None or not req:
        return flags
    for name, x, z, Y, isball in req:
        if c.depth(z) < .3:
            flags.append(f"{name}: за камерой")
            continue
        sx, sy = c.p(x, z, Y)
        k = c.k(z)
        hpx = (.22 if isball else 1.6) * k
        top = sy - (0 if isball else hpx)
        if sx < 0 or sx > 720 or sy < 0 or top > 1280:
            flags.append(f"{name}: вне кадра")
            continue
        ph = hpx * PHONE
        if isball and hpx < 11:
            flags.append(f"{name}: {ph:.0f}px на телефоне")
        if not isball and hpx < 74:
            flags.append(f"{name}: {ph:.0f}px на телефоне")
        if sx < 50 or sx > 670:
            flags.append(f"{name}: у края")
        if sy > 1088 and not isball and top > 1088:
            flags.append(f"{name}: в нижней полосе TikTok")
    return flags


def build():
    log = []
    tiles = []
    for fr in sorted(FRAMES, key=lambda r: r["t"]):
        im, c, req = fr["fn"]()
        fl = check(c, req)
        tiles.append((fr, im, fl))
        log.append(f"{fr['t']:5.2f}  С{fr['scene']:<2} {fr['shot']:<16} {'ИЗМ' if fr['changed'] else '   '}  "
                   + ("; ".join(fl) if fl else "ok"))
    with open(os.path.join(OUT, "frames_flags.txt"), "w") as fh:
        fh.write("\n".join(log) + "\n")
    from PIL import ImageFont
    DJ = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    lab = DJ(17)

    def sheet(items, tw, cols, path, title):
        th = int(tw * 1280 / 720)
        head = 54
        rows = (len(items) + cols - 1) // cols
        sh = Image.new("RGB", (cols * (tw + 8) + 8, 60 + rows * (th + head + 10)), (8, 10, 22))
        d = ImageDraw.Draw(sh)
        d.text((10, 14), title, font=DJ(24), fill=W_)
        for i, (fr, im, fl) in enumerate(items):
            x = 8 + (i % cols) * (tw + 8)
            y = 60 + (i // cols) * (th + head + 10)
            sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + head))
            col = (240, 80, 80) if fl else ((250, 206, 40) if fr["changed"] else (120, 200, 140))
            d.rectangle([x - 3, y + head - 3, x + tw + 2, y + head + th + 2], outline=col, width=3)
            d.text((x, y + 2), f"{fr['t']:.2f} с · С{fr['scene']} · {fr['shot']}", font=lab, fill=col)
            note = ("⚠ " + "; ".join(fl)) if fl else (fr["note"] or "без изменений")
            d.text((x, y + 26), note[:62], font=DJ(13), fill=col if fl else (190, 190, 205))
        sh.save(path)

    for sc in range(1, 11):
        items = [x for x in tiles if x[0]["scene"] == sc]
        cols = min(len(items), 5)
        sheet(items, 390, cols, os.path.join(OUT, f"EP20_frames_C{sc:02d}.png"),
              f"EP20 · С{sc} · кадры в размере телефона (390 px). Рамка: жёлтая — изменено, зелёная — без изменений, "
              f"красная — флаг")
    sheet(tiles, 150, 14, os.path.join(OUT, "EP20_frames_overview.png"),
          "EP20 v1.3 · вся серия 0–62,5 с · ключевые кадры (жёлтые — изменённые, красные — флаги)")
    return log


if __name__ == "__main__":
    print("\n".join(build()))
