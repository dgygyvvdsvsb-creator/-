"""STAGE 5 · EP19 test clips (NOT the episode, NOT a full render). python3 ep19/tests/stage5_scenes.py [name ...]

Short clips of the approved SCRIPT_v2 storyboard (ep19/storyboard/positions19.py) drawn through FBS19 on the EP18
engine layer (read-only). Each clip: an mp4 at 30 fps + a key-frame sheet. A burnt-in label says TEST and the game
time, so a clip can never be mistaken for the episode. Cameras here are test framings; the plan names the final ones.

  heavy    A 1.2–8.4   s01–s03   the short pass, #3's heavy touch, he chases it, shields against #17
  receive  A 8.0–10.4  s05–s06   sole drag away from #17, 6 m pass, #8 receives and looks up
  slide    A 12.6–16.4 s07       Leo's shot, Dante's slide block, the ball loops to Kai, Kai gathers
  you      B 5.0–13.0  s14–s16   2 on 1: YOU stays up, side-steps, low dive, holds it on the grass, gets up
  combo    B 15.8–27.0 s18–s21   YOU drops it and passes, #3 one touch, #8, Leo's check and spin, 1–1
  montage  M14 / M27 / M38 s09–s11 with the minute chips
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../storyboard"))
sys.path.insert(0, HERE)
from common import mp4                                  # noqa: E402
import positions19 as P                                 # noqa: E402
import ui19 as U                                        # noqa: E402
import poses19 as Q                                     # noqa: E402

X, B = P.board()
F = X.F
OUT = os.path.join(HERE, "../out/tests/stage5")
os.makedirs(OUT, exist_ok=True)
FPS = 30
KICKS = {"short_pass", "long_pass", "shot", "dribble_touch", "small_touch", "heavy_touch", "sole_drag",
         "backheel (sole drag)"}
LEFT = {"N6", "N17"}                                    # left-footed in EP18 (kickL)


def ball_xz(sid, t):
    x, z, _ = B.ball(sid).at(t)
    return x, z


def smooth_ball(sid, t, w=.5, n=11):
    pts = [ball_xz(sid, t + w * (k / (n - 1) * 2 - 1)) for k in range(n)]
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


def cam_up(sid, back=9.5, h=4.6, hor=320, zmin=-6.0, xoff=0.0):
    def f(t):
        x, z = smooth_ball(sid, t)
        return F.SCam(.6 * x + xoff, max(zmin, z - back), h, hor, f=950)
    return f


def cam_down(sid, back=9.5, h=4.6, hor=320, zmax=46.0):
    def f(t):
        x, z = smooth_ball(sid, t)
        return F.SCam(.6 * x, min(zmax, z + back), h, hor, down=True, f=950)
    return f


def fixed(c):
    return lambda t: c


def kick_over(sid, n, t):
    """a kick pose around each of his touches: wind-up .18 s before, follow-through .12 s after. A keeper (who waits
    in 'ready') straightens up to 'stand' for .15 s before and after: ready -> stand -> kick -> stand -> ready."""
    for tt, who, part, label in (B.ball(sid).touches if B.ball(sid) else ()):
        if who != n or label not in KICKS:
            continue
        lo = tt - .18 if tt - .18 >= .1 else 0.0             # a kick right at the cut starts on the first frame
        hi = tt + .12
        for _, s2, g0, _, _ in P.SCENES:                     # a cut 1-3 frames off the wind-up / follow-through:
            if s2 == sid and lo - .1 < g0 <= lo:             # snap to the cut, so no pose is shown for one frame
                lo = g0
            if s2 == sid and hi - .1 <= g0 < hi:
                hi = g0
        if lo <= t < hi:
            return dict(pose="kickL" if n in LEFT else "kick", phase=F._seg([(tt - .18, .3), (tt, .75), (tt + .12, 1.0)], t))
        if n in ("YOU", "KAI") and (tt - .33 <= t < tt - .18 or tt + .12 <= t < tt + .27):
            return dict(pose="stand")
    return None


def speed(sid, n, t):
    vx, vz = B.tracks(sid)[n].vel(t)
    return math.hypot(vx, vz)


def over(sid, t, c):
    o = {}
    for n in B.tracks(sid):
        d = {}
        f = P.face_at(sid, n, t)
        if f in ("up", "down"):
            d["face"] = f
        k = kick_over(sid, n, t)
        if k:
            d.update(k)
        elif n in ("YOU", "KAI") and speed(sid, n, t) < 1.2:
            d["pose"] = "ready"
        o[n] = d
    sp = SPECIAL.get(sid)
    if sp:
        sp(o, t, c)
    return o


def special_A(o, t, c):
    if 3.2 <= t < 7.65:                                  # #3 shields: low, arms out, back to #17 (then stands to drag it)
        o["N3"].update(pose="ready")
    if 8.12 <= t < 8.47:                                 # after the drag he settles, then passes
        o["N3"].update(pose="stand")
    if 14.0 <= t < 15.4:                                 # Dante's slide (render 3: starts as Leo winds up, leg meets the
        k = F._seg([(14.0, 0), (14.22, 1)], t)           # ball 0.12 s after it left Leo's foot), leaning 35°, then flat (75°)
        k2 = F._seg([(14.6, 0), (14.85, 1)], t)          # to the end of s07: the 'sit' pose read as standing
        sp = F.sprite("DANTE", c, "down", pose="kick", phase=1.0)
        o["DANTE"] = sp.rotate(-int(35 * k + 40 * k2) * F.screen_dir(c, 1), resample=Image.NEAREST, expand=True)
        LABEL["DANTE"] = "slide"
    elif 15.4 <= t < 15.6:                               # s08 (after the cut): up on one hip, then on his feet
        o["DANTE"] = dict(pose="sit", face="up")
    if t >= 15.7:
        o["KAI"] = dict(pose="hold", face="down")
    elif 15.35 <= t < 15.7:
        o["KAI"] = dict(pose="hold" if c.down else "catch", face="down")


def tilt(sp, c, dirX, deg):
    """EP19 layer: a standing sprite tipped toward the side of a dive (world dirX), the in-between frame of a
    take-off: set -> tilt -> dive. Kept on its feet (the dive sprite takes over 2 frames later)."""
    return sp.rotate(-deg * F.screen_dir(c, dirX), resample=Image.NEAREST, expand=True)


def head_down(sp):
    """EP19 layer (style.person untouched): a front-view player looking DOWN at the grass. The eye whites and pupils
    become skin, each eye is redrawn as a closed lid one row lower, and the head (hair + face) drops 1 px into the
    collar: chin down. Works on the 24 x 39 front sprite."""
    out = sp.copy()
    a = out.load()
    W, H = out.size
    eyes = [(x, y) for y in range(8, 17) for x in range(W) if a[x, y][3] and a[x, y][:3] in ((250, 250, 250), (24, 20, 28))]
    if not eyes:
        return out
    skin = a[eyes[0][0], max(y for _, y in eyes) + 1]
    for x, y in eyes:
        a[x, y] = skin
    low = max(y for _, y in eyes)
    for x in sorted({x for x, _ in eyes}):
        a[x, low] = (24, 20, 28, 255)                     # lids, cast down
    head = out.crop((0, 0, W, low + 4))
    out.paste((0, 0, 0, 0), (0, 0, W, 1))
    out.alpha_composite(head, (0, 1))
    return out


def special_B(o, t, c):
    if 14.3 <= t < 15.8:                                 # render 3: "#3 LOOKS AT THE GRASS" — head down, not at us
        o["N3"] = head_down(F.sprite("N3", c, "down", pose="stand"))
        LABEL["N3"] = "head_down"
    if 6.5 <= t < 9.0:                                   # set through the shot (8.88): reacts 4 frames later, ball 2 m out
        o["YOU"].update(pose="ready", face="up")          # stays on his feet, side-steps
    if 9.0 <= t < 9.1:                                   # render 3: take-off in-between (30°, 3 frames), then the dive
        o["YOU"] = tilt(F.sprite("YOU", c, "up", pose="ready"), c, -1, 30)
        LABEL["YOU"] = "takeoff"
    elif 9.1 <= t < 9.3:
        o["YOU"] = F.dive_sprite("YOU", c, "up", -1)
        LABEL["YOU"] = "dive"
    elif 9.3 <= t < 11.5:
        o["YOU"] = F.dive_sprite("YOU", c, "up", -1)       # on the grass, ball held at his hands (no rebound)
        LABEL["YOU"] = "lying"
    elif 11.5 <= t < 12.3:
        o["YOU"] = dict(pose="sit", face="up")
    elif 12.3 <= t < 16.8:
        o["YOU"] = dict(pose="hold", face="up")
    elif 16.8 <= t < 17.3:
        o["YOU"] = dict(pose="stand", face="up")
    if 25.6 <= t < 27.5:
        o["LEO"] = dict(pose="celebrate", face="down")
    elif 27.5 <= t < 27.9:
        o["LEO"] = dict(pose="stand", face="down")      # he turns, looks for #3
    elif t >= 27.9:                                      # and points at him
        o["LEO"] = point_at(c, "B", t, "LEO", "N3")
        LABEL["LEO"] = "point"
    if 24.95 <= t < 25.25:                               # set: Kai plants his feet before the dive
        o["KAI"] = dict(pose="ready", face="down")
    if 25.25 <= t < 25.32:                               # render 3: take-off — body already tipping (30°), arms out
        o["KAI"] = tilt(F.sprite("KAI", c, "down", pose="ready"), c, -1, 30)
        LABEL["KAI"] = "takeoff"
    elif 25.32 <= t < 25.7:                              # low shot, far corner: Leo is faster — the ball is past him
        o["KAI"] = F.dive_sprite("KAI", c, "down", -1)
        LABEL["KAI"] = "dive"
    elif t >= 25.7:
        o["KAI"] = F.landed_sprite("KAI", c, "down", -1)
        LABEL["KAI"] = "lying"


def special_M(o, t, c):
    """the montage: #17 never watches the ball. He watches #3."""
    ps = {n: tr.at(t) for n, tr in B.tracks(CUR[0]).items()}
    o["N17"]["look"] = F.look_at(c, ps["N17"], ps["N3"])


CUR = [None]
LABEL = {}                                               # name -> pose label of a ready (custom) sprite this frame
def point_at(c, sid, t, who, target, face="down"):
    """the pointing arm on the side of the target as the camera sees it (front view)"""
    tr = B.tracks(sid)
    sp = F.sprite(who, c, face, pose="stand")
    right = c.p(*tr[target].at(t))[0] > c.p(*tr[who].at(t))[0]
    return Q.point(sp) if right else Q.point_left(sp)


def special_HT(o, t, c):
    if .6 <= t < .9:
        o["KAI"] = dict(pose="stand", face="down")
    elif .9 <= t < 2.3:                                  # "#17. STAY ON #3." — the arm toward #3
        o["KAI"] = point_at(c, "HT", t, "KAI", "N3")
        LABEL["KAI"] = "point"
    elif 2.3 <= t < 2.6:
        o["KAI"] = dict(pose="stand", face="down")


SPECIAL = {"A": special_A, "B": special_B, "M14": special_M, "M27": special_M, "M38": special_M, "HT": special_HT}
MINUTE = {"M14": "14'", "M27": "27'", "M38": "38'"}


DIVES = {("B", "YOU"): (9.05, 9.3, .15), ("B", "KAI"): (25.32, 25.7, .25)}


def lift(sid, n, t):
    """a diving body rises on a parabola, then lies on the grass"""
    d = DIVES.get((sid, n))
    if d and d[0] <= t < d[1]:
        return d[2] * math.sin(math.pi * (t - d[0]) / (d[1] - d[0]))
    return 0.0


def frame(sid, t, cam, label, fi=None):
    CUR[0] = sid
    LABEL.clear()
    c = cam(t)
    img = F.world(c)
    F.goals(img, c, False)
    ov = over(sid, t, c)
    skip = ()
    sh = shuffle(sid, t)
    if sh:
        skip = ("YOU",)
    X.HELD.clear()
    acts = X.team(B, sid, t, c, over=ov, frame=fi, skip=skip, ball=B.ball(sid) is not None)
    if sh:
        (x, z), pose = sh
        acts.append((x, z, F.sprite("YOU", c, "up", pose=pose), 0, 1.6))
        if fi is not None:
            B.rec.log(fi, "YOU", pose, "up")
    if fi is not None:
        for n, lab in LABEL.items():
            B.rec.log(fi, n, lab)
    if sid == "B":
        acts = [(a[0], a[1], a[2], a[3] + _lift_for(a, sid, t), *a[4:]) for a in acts]
    on_grass = {id(ov[n]) for n, lab in LABEL.items() if lab in ("slide", "lying") and n in ov}
    acts = [(a[0], a[1], a[2], ground_lift(a[2]), *a[4:]) if id(a[2]) in on_grass else a for a in acts]
    F.draw_actors(img, c, acts)
    for X_, Z_, _, Y_, _h in X.HELD:                     # render 3: the ball in a keeper's hands casts no 2nd shadow
        F.ball_at(img, c, X_, Z_, Y_, shadow_=False)
    X.HELD.clear()
    F.goals(img, c, True)
    im = img.convert("RGB")
    if sid in MINUTE and label is not None:
        U.minute(im, MINUTE[sid], k=min(1.0, t / .25))
    if label is None:
        return im
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1190, 720, 1280], fill=(10, 14, 32))
    d.text((20, 1200), f"TEST · {label}", fill=(255, 220, 60))
    d.text((20, 1230), f"{sid}  game {t:5.2f} s   (not the episode)", fill=(255, 255, 255))
    return im


def ground_lift(sp):
    """lift for a rotated sprite (slide, lying) so its lowest pixel rests on the grass. draw_actors centres a
    rotated sprite at Y + .45 m (.15 m if it is wide, lying flat); 31 sprite px = 1.6 m."""
    alpha = sp.getchannel("A")
    box = alpha.getbbox()
    below = (box[3] - sp.height / 2) * 1.6 / 31.0           # metres from the centre down to the lowest pixel
    add = .15 if sp.width > sp.height * 1.4 else .45
    return below - add


SHUFFLE = {"B": (6.5, 8.6, .3, .1)}                      # YOU's side-steps: (t0, t1, step every, step lasts)


def shuffle(sid, t):
    """a keeper's side-step: hold the stance, then a quick step (feet come together), hold again. The drawn position
    follows the track in bursts, so the feet never slide while they are planted. -> ((x, z), pose) or None"""
    w = SHUFFLE.get(sid)
    if not w or not (w[0] <= t < w[1]):
        return None
    t0, t1, every, lasts = w
    k = int((t - t0) // every)
    tk = t0 + k * every
    u = min(1.0, (t - tk) / lasts)
    x, z = B.tracks(sid)["YOU"].at(min(t1, tk + u * every))
    return (x, z), ("stand" if u < 1.0 else "ready")


def _lift_for(a, sid, t):
    if isinstance(a[2], str):
        return 0.0
    for (q, n) in DIVES:
        if q == sid:
            x, z = B.tracks(sid)[n].at(t)
            if abs(a[0] - x) < 1e-6 and abs(a[1] - z) < 1e-6:
                return lift(sid, n, t)
    return 0.0


def clip(name, parts, keys):
    """parts: [(sid, g0, g1, cam, label)]; keys: game times (sid, t) for the sheet"""
    fdir = os.path.join(OUT, name)
    os.makedirs(fdir, exist_ok=True)
    i = 0
    B.rec = X.transitions.Recorder()
    cuts = []
    for sid, g0, g1, cam, label in parts:
        cuts.append(i)
        for k in range(int(round((g1 - g0) * FPS))):
            t = g0 + k / FPS
            frame(sid, t, cam, label, fi=i).save(os.path.join(fdir, f"f_{i:04d}.png"))
            i += 1
    X.checks.report(B.rec.check(FPS, cuts=cuts), f"{name} · pose transitions")
    mp4(os.path.join(fdir, "f_%04d.png"), os.path.join(OUT, f"{name}.mp4"))
    camfor = {(p[0]): p for p in parts}
    ims = []
    for sid, t in keys:
        p = next(p for p in parts if p[0] == sid and p[1] <= t <= p[2])
        ims.append(frame(sid, t, p[3], p[4]).resize((360, 640)))
    cols = min(4, len(ims))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 364, rows * 644), (0, 0, 0))
    for j, im in enumerate(ims):
        sheet.paste(im, ((j % cols) * 364, (j // cols) * 644))
    sheet.save(os.path.join(OUT, f"{name}_keys.png"))
    print(f"{name}: {i} frames, {i / FPS:.1f} s -> {OUT}/{name}.mp4")


def montage_chip(txt):
    return f"{txt}"


def stills():
    """#17 close-up (s08 / s13 / s25 'HE KNEW') and the half-time board (s23)"""
    import ep17
    ims = []
    for sid, t, txt in (("A", 15.6, "s08 #17 saw the touch"), ("B", 3.0, "s13 #17 knew"), ("M27", 1.0, "s10 #17 watches #3")):
        c = F.SCam(0.0, -2.0, 4.6, 320, f=950) if sid != "M27" else F.SCam(-0.8, 12.0, 4.4, 320, f=950)
        if sid == "A":
            c = F.SCam(1.6, 8.0, 3.2, 330, f=950)
        if sid == "B":
            c = F.SCam(1.5, 3.0, 3.2, 330, f=950)
        im = frame(sid, t, lambda g, c=c: c, txt)
        x, y = c.p(*B.tracks(sid)["N17"].at(t))
        ims.append(ep17.zcam(im.convert("RGBA"), 2.6, x, y - 110).convert("RGB"))
    hb = frame("B", 29.6, cam_up("B", back=10, h=6.0, zmin=-2.5), "s23 HT board")
    U.scoreboard(hb, "HALF-TIME", 1.0)
    ims.append(hb)
    sheet = Image.new("RGB", (4 * 364, 644))
    for j, im in enumerate(ims):
        sheet.paste(im.resize((360, 640)), (j * 364, 0))
    sheet.save(os.path.join(OUT, "stills_keys.png"))
    print("stills ->", os.path.join(OUT, "stills_keys.png"))


CLIPS = {
    "stills": stills,
    "heavy": lambda: clip("heavy", [("A", 1.2, 8.4, cam_up("A", back=10, h=8.0, hor=300), "s01-s03 short pass, heavy touch, shield")],
                          [("A", 1.4), ("A", 2.35), ("A", 2.7), ("A", 3.1), ("A", 3.4), ("A", 5.0), ("A", 6.8), ("A", 8.0)]),
    "receive": lambda: clip("receive", [("A", 7.8, 10.6, cam_up("A"), "s05-s06 sole drag, pass to #8")],
                            [("A", 8.0), ("A", 8.4), ("A", 8.65), ("A", 9.0), ("A", 9.35), ("A", 10.0)]),
    "slide": lambda: clip("slide", [("A", 12.6, 14.7, fixed(F.SCam(3.0, 33.0, 6.0, 330, down=True, f=950)), "s07 Leo shot, Dante slide"),
                                ("A", 14.7, 16.6, fixed(F.SCam(1.0, 26.5, 4.0, 330, f=950)), "s07-s08 the ball loops to Kai")],
                          [("A", 13.0), ("A", 13.85), ("A", 14.05), ("A", 14.2), ("A", 14.8), ("A", 15.4), ("A", 15.7), ("A", 16.3)]),
    "you": lambda: clip("you", [("B", 5.0, 10.8, fixed(F.SCam(-0.4, 12.5, 4.2, 330, down=True, f=950)),
                                 "s14-s15 2 on 1, low save, held"),
                                ("B", 10.8, 12.6, fixed(F.SCam(0.2, 1.0, 2.6, 360, f=900)),
                                 "s16 danger over: #17 and #6 turn back"),
                                ("B", 12.6, 13.6, fixed(F.SCam(-0.4, 12.5, 4.2, 330, down=True, f=950)),
                                 "s17 YOU up, ball in his hands")],
                        [("B", 6.6), ("B", 6.65), ("B", 8.6), ("B", 8.9), ("B", 9.2), ("B", 10.5), ("B", 11.5), ("B", 13.0)]),
    "combo": lambda: clip("combo", [("B", 15.8, 27.0, cam_up("B", back=10, h=6.0, zmin=-2.5), "s18-s21 #3 -> #8 -> Leo")],
                          [("B", 16.9), ("B", 17.5), ("B", 18.4), ("B", 19.3), ("B", 22.8), ("B", 23.6), ("B", 24.3),
                           ("B", 25.1), ("B", 25.4), ("B", 26.2)]),
    "montage": lambda: clip("montage", [("M14", 0, 1.6, cam_up("M14"), "s09 14' TWO TOUCHES"),
                                        ("M27", 0, 1.6, fixed(F.SCam(-0.8, 12.0, 4.4, 320, f=950)), "s10 27' #17 watches #3"),
                                        ("M38", 0, 1.6, cam_up("M38"), "s11 38' TWO TOUCHES")],
                            [("M14", 0.4), ("M14", 1.2), ("M27", 0.3), ("M27", 1.0), ("M38", 0.5), ("M38", 1.3)]),
}

if __name__ == "__main__":
    for n in sys.argv[1:] or CLIPS:
        CLIPS[n]()
