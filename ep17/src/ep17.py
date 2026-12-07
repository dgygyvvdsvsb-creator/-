"""EP17 'TRUST' — written from scratch (no EP16 scenes reused).
Only the series' drawing engine (ep6 persp/style sprites, demo grade) is shared so the look stays the same.
python3 ep17.py storyboard OUTDIR | frames OUTDIR t1,t2,...

Offside logic (kept exact on screen): Kai (#1, defender) is the second-last opponent, Dante (#11, keeper) the last.
At the CONTACT frame of YOU's pass, Leo is in the opponents' half and nearer the goal line than both the ball and Kai.
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../ep6/src"), os.path.join(HERE, "../../ep5/src"), os.path.join(HERE, "../../demo_style/src")]
from persp import *
from persp import pretty_arc
import ep6
import demo
from PIL import Image, ImageDraw, ImageFilter

EP = 17
PLATFORM = os.environ.get("PLATFORM", "tiktok")
W_, Y_, G_, R_, B_, T_ = (250, 250, 250), C_Y, C_G, C_R, C_B, (60, 210, 190)
GREEN, PURPLE, WHITE, BLK = (40, 168, 74), (130, 70, 200), (245, 245, 250), (34, 34, 42)
NAVY = (14, 20, 50)
REFK = (28, 28, 32)
G = 26.0                       # their goal line in the broadcast shots (camera at Z=0, high in the stand)

# ------------------------------------------------------------------ script  (start, end, text with / chunks, key words, key colour)
LINES = [
    (0.0, 3.0, "", set(), Y_),                                                   # YOU CHOSE TRUST stamp speaks
    (3.0, 7.0, "DANTE'S DIVE… / FINGERTIPS! / IT COMES BACK TO YOU.", {"DIVE…", "FINGERTIPS!", "YOU."}, R_),
    (7.0, 11.0, "TWO AGAINST TWO. / LAST CHANCE.", {"TWO.", "LAST"}, Y_),
    (11.0, 16.0, "KAI SEES YOU / LOOKING FOR LEO… / SO HE DROPS BACK. / THE PASS LOOKS SAFE.", {"KAI", "LEO…", "BACK.", "SAFE."}, R_),
    (16.0, 21.0, "LAST TIME / YOU WENT ALONE. / THIS TIME… / YOU TRUST HIM.", {"ALONE.", "TRUST"}, T_),
    (21.0, 25.0, "YOU PLAY IT— / KAI STEPS UP.", {"PLAY", "UP."}, R_),
    (25.0, 29.0, "", set(), R_),                                                 # VAR + OFFSIDE stamp
    (29.0, 34.0, "KAI: / \"I DIDN'T CHASE HIM. / I WAITED FOR YOU.\"", {"KAI:", "WAITED", "YOU.\""}, R_),
    (34.0, 37.0, "FREE KICK / FROM WHERE LEO STOOD. / DANTE PLAYS IT SHORT… / YOU STEAL IT.", {"WHERE", "SHORT…", "STEAL"}, T_),
    (37.0, 42.0, "THIS TIME YOU WAIT. / LEO IS LEVEL. PASS. / DANTE HOLDS IT. / FULL TIME.", {"WAIT.", "LEVEL.", "HOLDS", "FULL"}, R_),
    (42.0, 46.0, "YOU DROP TO ONE HUNDRED EIGHT. / LEO TO FORTY-SIX.", {"EIGHT.", "FORTY-SIX."}, R_),
    (46.0, 51.0, "LEO: / \"WE LOST. / BUT YOU PASSED TO ME. / FIRST TIME / YOU REALLY TRUSTED ME.\"", {"LEO:", "PASSED", "TRUSTED"}, T_),
    (51.0, 55.0, "NEXT TIME… / FOUR AGAINST FOUR.", {"FOUR."}, Y_),
]
PLAN_END, TOTAL = 55.0, 57.0


# ------------------------------------------------------------------ cast
def you(**kw):
    kw.setdefault("bracelet", True)
    return person(Kit(GREEN, WHITE, GREEN, 0), skin="light", hair="dark", style="short", **kw)


def leo(**kw):
    return person(Kit(GREEN, WHITE, GREEN, 9), skin="tan", hair="black", style="curly", **{"gloves": True, **kw})


def dante(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 11), skin="tan", hair="black", style="short", **{"gloves": True, **kw})


def kai(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 1), skin="light", hair="blond", style="spiky", **kw)


def ref_signal(up=True):
    """referee facing the camera, whistle in his mouth, ONE arm straight up (offside / indirect free kick signal)"""
    base = ref(pose="stand", mouth="open")
    if not up:
        return base
    out = base.copy()
    d = ImageDraw.Draw(out)
    d.rectangle([18, 20, 23, 29], fill=(0, 0, 0, 0))            # take the hanging right arm away
    d.line([(18, 19), (18, 29)], fill=OL)                         # close the torso edge
    d.rectangle([18, 1, 21, 20], fill=OL)                         # the raised arm: outline …
    d.rectangle([19, 5, 20, 19], fill=REFK)                       # … black sleeve …
    d.rectangle([19, 2, 20, 4], fill=(205, 150, 110))             # … hand at the top
    return out


def ref(**kw):
    """referee / assistant: all black kit, no number"""
    return person(Kit(REFK, REFK, REFK, None), skin="tan", hair="dark", style="bald", **kw)


# ------------------------------------------------------------------ crisp UI layer (drawn at 720, after the grade)
UI = []
VIEW = [1.0, 360.0, 640.0]          # zoom of the shot the scene returned: world-anchored UI follows it


def zcam(img, z=1.0, cx=360, cy=640, dx=0, dy=0):
    VIEW[:] = [z, cx, cy]
    return cam(img, z, cx, cy, dx=dx, dy=dy)


def tp(x, y):
    z, cx, cy = VIEW
    return z * (x - cx) + cx, z * (y - cy) + cy


def ui(fn):
    UI.append(fn)


def chip(x, y, text, col, size=20):
    def f(im, x=x, y=y):
        x, y = tp(x, y)
        x = min(700 - size * len(text) * .33, max(20 + size * len(text) * .33, x))
        d = ImageDraw.Draw(im)
        fo = font(800, size)
        w = d.textlength(text, font=fo)
        d.rounded_rectangle([x - w / 2 - 10, y - size * .8, x + w / 2 + 10, y + size * .8], 10, fill=(12, 16, 40), outline=col, width=3)
        d.text((x, y), text, font=fo, fill=col, anchor="mm")
    ui(f)


def chip_at(c, X, Z, text, col, up=1.7):
    x, y = c.p(X, Z, up)
    pass                                   # no labels over players (user rule)


def stamp(text, col, k, y=640, size=72, fg=None, rot=0):
    """flat colour stamp (yellow 'YOU CHOSE TRUST', red 'OFFSIDE')"""
    def f(im):
        if k <= .03:
            return
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        s = max(8, int(size * min(1.25, k)))
        fo = font(900, s)
        w = d.textlength(text, font=fo)
        d.rounded_rectangle([360 - w / 2 - 26, y - s * .78, 360 + w / 2 + 26, y + s * .78], 16, fill=col, outline=OL, width=6)
        d.text((360, y), text, font=fo, fill=fg or OL, anchor="mm")
        if rot:
            lay = lay.rotate(rot, center=(360, y), resample=Image.BICUBIC)
        im.alpha_composite(lay)
    ui(f)


def plate(text, col, k, y=640, size=60, sub=None):
    def f(im):
        if k <= .03:
            return
        d = ImageDraw.Draw(im)
        s = max(8, int(size * min(1.2, k)))
        fo = font(900, s)
        w = d.textlength(text, font=fo)
        d.rounded_rectangle([360 - w / 2 - 30, y - s * .9, 360 + w / 2 + 30, y + s * .9 + (40 if sub else 0)], 20,
                            fill=NAVY, outline=col, width=7)
        d.text((360, y), text, font=fo, fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        if sub and k > .8:
            d.text((360, y + s * .75 + 12), sub, font=font(700, 24), fill=W_, anchor="mm")
    ui(f)


def bars(k=1.0):
    def f(im):
        h = int(150 * k)
        if h > 1:
            ImageDraw.Draw(im).rectangle([0, 1280 - h, 720, 1280], fill=(6, 6, 10))
    ui(f)


def score_at(t):
    if t >= 40.4:
        return "FT  0–1"
    if t >= 34.0:
        return "90+3  0–1"
    return "90+1  0–1"


def clock(t):
    txt = score_at(t)
    col = R_

    def f(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([500, 268, 700, 316], 12, fill=(10, 14, 32), outline=col, width=3)
        d.text((600, 292), txt, font=font(800, 22), fill=W_, anchor="mm")
    ui(f)


# ------------------------------------------------------------------ world helpers
def world(camX=0.0, camH=2.3, hor=430, Zg=G, stadium=True, goal=True):
    img = backdrop(hor, stadium=stadium).convert("RGBA")
    c = Cam(camX=camX, camH=camH, hor=hor)
    pitch_persp(img, c, Zgoal=Zg)
    if goal and Zg is not None:
        goal3d(img, c, Zg)
    return img, c


def tv(camX=0.0):
    """high broadcast camera looking at their goal: all four players and the box readable"""
    return world(camX, 9.0, 300, G)


def actors(img, c, acts):
    """acts: (X, Z, sprite | 'ball', Y, height) — drawn far to near, so a farther ball is hidden by a nearer player"""
    for X, Z, sp, Y, h in sorted(acts, key=lambda a: -a[1]):
        if sp == "ball":
            ball_at(img, c, X, Z, Y)
        else:
            ground_shadow(img, c, X, Z, .42)
            sprite_at(img, c, sp, X, Z, Y=Y, height_m=h)


def put(img, c, sp, X, Z, Y, h=1.6, rot=0.0):
    """sprite scaled for depth and rotated about its own centre at world (X,Z,Y) (dives, falls)"""
    s = h * c.k(Z) / 31.0
    im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.NEAREST)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.NEAREST)
    x, y = c.p(X, Z, Y)
    img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def touch(t, P=.5, a=.25, b=.55):
    """ball distance ahead of a dribbler: tapped every P s, rolls out, gets caught up"""
    f = (t % P) / P
    return a + b * math.sin(math.pi * f) ** .8


def dim(img, k=.55, tint=(10, 14, 40, 70)):
    g = img.convert("L").convert("RGBA")
    out = Image.blend(img, g, k)
    out.alpha_composite(Image.new("RGBA", img.size, tint))
    return out


def blurbg(img, k=4, a=90):
    img = img.filter(ImageFilter.GaussianBlur(k))
    img.alpha_composite(Image.new("RGBA", img.size, (8, 10, 24, a)))
    return img


def flag(img, x, y, s, up=1.0):
    """assistant referee's flag held at screen point (x,y) — the hand; s = px per sprite pixel; up: 0 down .. 1 raised high"""
    d = ImageDraw.Draw(img)
    ang = lerp(.25 * math.pi, -.5 * math.pi, up)              # down-forward → straight up
    L = 17 * s
    ex, ey = x + L * math.cos(ang) * .35, y + L * math.sin(ang)
    d.line([(x, y), (ex, ey)], fill=OL, width=max(2, int(s * .9)))
    fw, fh = 5 * s, 3.4 * s
    pts = [(ex, ey), (ex + fw, ey), (ex + fw, ey + fh), (ex, ey + fh)]
    d.polygon(pts, fill=(250, 206, 40), outline=OL)
    d.rectangle([ex + fw / 2, ey, ex + fw, ey + fh / 2], fill=(235, 60, 60))
    d.rectangle([ex, ey + fh / 2, ex + fw / 2, ey + fh], fill=(235, 60, 60))


def whistle_waves(x, y, k):
    def f(im):
        if k <= 0:
            return
        d = ImageDraw.Draw(im)
        for i in range(3):
            r = 26 + 22 * i + 10 * k
            d.arc([x - r, y - r, x + r, y + r], -40, 40, fill=W_, width=6)
    ui(f)


# ------------------------------------------------------------------ the freeze EP16 ended on (re-staged fresh)
FZ = 12.0                                           # EP16 GZ: goal line in the strike shots
SHOT16 = arc((0.5, 2.9, .1), (2.05, FZ - .05, 1.72), apex=0.9, curve=-1.5, n=80)   # EP16 SHOT, unchanged
A_FREEZE = .35 + .51 * clamp(3.99 / 3.6)            # EP16 shot_a(58.99): where the ball is in EP16's last frame
DIVE_X, DIVE_Y, DIVE_ROT, DIVE_Z = 1.05, .55 + .36, -58.0, FZ - .4   # EP16 dante_dive at f = 1 (full stretch)


def strike_view():
    return world(0.0, 3.4, 400, FZ)                 # EP16 strike_world(high=True)


def freeze_cam(c):
    gx, gy = c.p(0.9, 8.0, 0.8)
    return lerp(1.25, 1.4, ease_in_out(clamp(3.99 / 4.0))), gx, gy


def curl16(img, c, a, span=1.0):
    """EP16 curl_trace, same parameters: white streak along the flown path"""
    if a <= .01:
        return
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    n = 40
    a0 = max(0.0, a - span)
    pts = [c.p(*at(SHOT16, lerp(a0, a, i / n))) for i in range(n + 1)]
    for i in range(n):
        f = i / n
        z = at(SHOT16, lerp(a0, a, f))[1]
        w = max(2, int(.07 * c.k(z) * (.3 + .7 * f)))
        d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, int(40 + 160 * f)), width=w)
    img.alpha_composite(ov)


def freeze16():
    """EP16's final frozen frame, rebuilt with EP16's own numbers (checked pixel-for-pixel against EP16)"""
    img, c = strike_view()
    ground_shadow(img, c, DIVE_X, DIVE_Z, .5)
    put(img, c, dante(pose="reach", mouth="open"), DIVE_X, DIVE_Z, DIVE_Y, rot=DIVE_ROT)
    curl16(img, c, A_FREEZE)
    ball_at(img, c, *at(SHOT16, A_FREEZE))
    z, gx, gy = freeze_cam(c)
    return dim(cam(img, z, gx, gy))


def s01_trust(t, u, T):
    """EP16's last frame, grey; yellow stamp YOU CHOSE TRUST"""
    img = freeze16()
    stamp("YOU CHOSE TRUST.", Y_, spring(u - .2, 14, 7), 980, 52, rot=-4)
    return img


A_HIT = .93                                         # the same curler, a hand further on: it meets Dante's fingertips


def s02_save(t, u, T):
    """the SAME dive continues from EP16's freeze: fingertips at A_HIT, the ball deflects to screen-right
    and stays in play; then the broadcast view: it rolls out to the right side of the box, YOU collects it"""
    if u < 1.6:
        img, c = strike_view()
        f = clamp((u - .25) / 1.0)                      # after the touch Dante falls out of the same dive
        Xd = lerp(DIVE_X, 1.45, ease_out(f))
        Yd = lerp(DIVE_Y, .3, ease_in_out(f))
        rot = lerp(DIVE_ROT, -88, ease_out(f))
        ground_shadow(img, c, Xd, DIVE_Z, .5)
        put(img, c, dante(pose="reach", mouth="open"), Xd, DIVE_Z, Yd, rot=rot)
        P0 = at(SHOT16, A_HIT)
        out = arc(P0, (4.4, 7.2, .1), apex=.6, n=30)
        if u < .25:
            a = lerp(A_FREEZE, A_HIT, u / .25)
            curl16(img, c, a)
            ball_at(img, c, *at(SHOT16, a))
        else:
            curl16(img, c, A_HIT)
            ball_at(img, c, *at(out, clamp((u - .25) / 1.2)))
            if u < .6:
                x, y = c.p(*P0)
                impact_lines(img, x, y, .25, u, 12)
        z0, gx, gy = freeze_cam(c)
        k = ease_in_out(clamp((u - .3) / 1.0))
        sh = shake(u, .25, .25, 10)
        return zcam(img, lerp(z0, 1.12, k), lerp(gx, 400, k), lerp(gy, 640, k), dx=sh[0], dy=sh[1])
    v = u - 1.6
    img, c = tv(1.5)
    br = arc((2.4, 25.4, .1), (4.5, 16.0, .1), apex=0, n=20)        # from the right post out to the right of the box
    a = ease_out(clamp(v / 1.8))
    bx, bz, _ = at(br, a)
    run = clamp(v / 1.8)
    hz = lerp(17.4, 15.6, ease_out(run))
    hx = lerp(2.8, 4.2, ease_out(run))
    acts = [(1.6, 25.0, dante(pose="sit" if v < .9 else "ready"), 0, 1.6),
            (-1.4, 20.6, kai(pose="ready"), 0, 1.6),
            (-3.6, 20.8, leo(view="back", pose="ready", look=1), 0, 1.6),
            (hx, hz, you(view="back", pose="run" if run < 1 else "stand", phase=t * 2.8), 0, 1.6),
            (bx, bz if run < 1 else 16.95, "ball", .11, 0),
            (5.4, 22.0, ref(pose="stand"), 0, 1.6)]
    actors(img, c, acts)
    return zcam(img, 1.35 + .02 * v, 400, 720)


# ------------------------------------------------------------------ the 2v2 build-up (one continuous geometry, s03–s07)
def setup(t):
    """positions on the broadcast pitch from 7 s to 25 s: returns dict of (X,Z)"""
    # Kai: level with Leo, DROPS BACK to invite the pass, then STEPS UP just as the pass is struck
    drop = ease_in_out(clamp((t - 13.6) / 1.8))
    step = ease_out(clamp((t - (PASS_T - .45)) / .4))
    kai_ = (lerp(-1.4, -0.6, drop), 20.5 + .9 * drop - 2.0 * step)
    # Leo: times his run along Kai's line (onside), then bursts beyond as the pass is played
    leo_ = leo_xz(t, drop)
    # YOU: holds the ball at the right side of the box, two quick steps into the pass at PASS_T
    you_ = (4.2, 15.6 + .5 * ease_in_out(clamp((t - (PASS_T - .7)) / .5)))
    return {"kai": kai_, "leo": leo_, "you": you_, "dante": (0.0, 25.2), "ref": (-6.5, 17.5)}


PASS_T = 21.3                                       # contact frame
CHECK0, CHECK1, GO = 16.3, 17.6, PASS_T - .75          # Leo: check run toward the ball, wait, then the run in behind


def leo_xz(t, drop):
    if t < CHECK0:                                   # level with Kai, shadowing his drop
        return (-3.6, 20.5 + .9 * drop)
    if t < CHECK1:                                   # short check run toward the ball (facing the camera)
        k = ease_in_out((t - CHECK0) / (CHECK1 - CHECK0))
        return (lerp(-3.6, -3.0, k), lerp(21.4, 19.2, k))
    if t < GO:
        return (-3.0, 19.2)
    dt = min(t - GO, 1.6)                            # sprint in behind
    return (lerp(-3.0, -2.4, dt / 1.6), 19.2 + 3.3 * dt)


def leo_look(t):
    """sprite args for Leo in the build-up: run cycle only while he moves"""
    if CHECK0 <= t < CHECK1:
        return dict(view="back", pose="run", phase=t * 2.8, look=1)
    if t >= GO:
        return dict(view="back", pose="run", phase=t * 2.8)
    return dict(view="back", pose="ready", look=1)
PASS = arc((4.55, 16.95, .1), (-2.2, 24.6, .1), apex=.0, n=40)


def pass_a(t):
    return clamp((t - PASS_T) / 1.3)


VAR_OFF = 7.0                                       # the VAR / slow-mo camera: same play, nearer and higher, so the depth gap reads


def var_cam():
    return world(1.0, 11.0, 30, G - VAR_OFF, stadium=False)


def build(t, u, cx=360, cy=640, z=1.0, freeze=False, near=False):
    img, c = var_cam() if near else tv(.4)
    P = setup(t)
    if near:
        P = {k: (v[0], v[1] - VAR_OFF) for k, v in P.items()}
    yx, yz = P["you"]
    kicking = PASS_T - .25 <= t < PASS_T + .35
    if t < PASS_T or freeze:
        ball = (4.55, 16.95 if freeze or t > PASS_T - .7 else 16.2, .11)          # still at YOU's foot
    else:
        ball = at(PASS, pass_a(t))
    if near:
        ball = (ball[0], ball[1] - VAR_OFF, ball[2])
    acts = [(*P["dante"], dante(pose="ready"), 0, 1.6),
            (*P["kai"], kai(pose="run" if 13.6 < t < 15.4 or PASS_T - .45 < t < PASS_T + .2 else "ready", phase=t * 2.4, look=1 if t < PASS_T - .5 else 0), 0, 1.6),
            (*P["leo"], leo(**leo_look(t)), 0, 1.6),
            (yx, yz, you(view="back", pose="kick" if kicking else ("run" if PASS_T - .7 <= t < PASS_T - .25 and not freeze else "stand"), phase=t * 2.8, look=-1 if 11 < t < 20 and int(t / 1.5) % 2 else 0), 0, 1.6),
            (*P["ref"], ref(pose="stand"), 0, 1.6),
            (ball[0], ball[1], "ball", ball[2], 0)]
    actors(img, c, acts)
    return img, c, P


def s03_2v2(t, u, T):
    """wide: YOU on the ball, Leo level with Kai (onside), Dante on his line, the referee on the right"""
    img, c, P = build(t, u)
    if u > .6:
        pass                                   # no labels over players (user rule)
    if u > 1.4:
        pass                                   # no labels over players (user rule)
    if u > 2.2:
        pass                                   # no labels over players (user rule)
    return zcam(img, 1.4 + .03 * u, 360, 700)


def s04_kai(t, u, T):
    """close-up: Kai's eyes go YOU → Leo… then wide: he drifts toward YOU, the lane to Leo glows open"""
    if u < 2.4:
        img, c = tv(0)
        img = blurbg(img, 5)
        look = 1 if (u % 1.2) < .6 else -1
        ep6.face_closeup(img, kai(mouth="flat", look=look), int(30 + 2 * u), 360, 1640, brows="angry")
        bars()
        return zcam(img, 1.02 + .02 * u, 360, 820)
    img, c, P = build(t, u)
    k = clamp((u - 2.9) / .9)
    if k > 0:
        lane = arc((3.75, 15.9, .1), (P["leo"][0] + .3, P["leo"][1] + 1.0, .1), apex=0, n=30)
        pretty_arc(img, c, lane, k, col=T_)
        actors(img, c, [(*P["kai"], kai(pose="run" if u < 4 else "ready", phase=t * 2.4, look=1), 0, 1.6),
                        (*P["leo"], leo(view="back", pose="stand", look=1), 0, 1.6)])
    x, y = c.p(*P["kai"], 2.4)
    if 2.6 < u < 4.2:
        def arrow(im, x=x, y=y):
            x, y = tp(x, y)
            d = ImageDraw.Draw(im)
            d.line([(x, y - 10), (x, y - 60)], fill=R_, width=7)
            d.polygon([(x, y - 74), (x - 12, y - 54), (x + 12, y - 54)], fill=R_)
        ui(arrow)
    if u > 3.8:
        x, y = c.p(-1.0, 19.5, .1)
        pass                                   # no labels over players (user rule)
    return zcam(img, 1.4 + .03 * u, 360, 700)


def s05_choice(t, u, T):
    """Leo goes; YOU's eyes: goal → Leo; flash of EP16 'NOT THIS TIME'; YOU sets to pass"""
    if u < 1.6:
        img, c, P = build(t, u)
        pass                                   # no labels over players (user rule)
        return zcam(img, 1.55, 380, 720)
    if u < 3.0:
        img, c = tv(0)
        img = blurbg(img, 5, 110)
        look = 0 if u < 2.0 else -1
        ep6.face_closeup(img, you(mouth="flat", look=look), 34, 360, 1680, brows="worried" if u > 2.0 else "angry")
        bars()
        if 2.0 <= u < 2.6:                                  # flash: last time, alone
            fl = dim(img, .9, (60, 0, 0, 90))
            img = fl
            plate("“NOT THIS TIME.”", R_, spring(u - 2.0, 16, 7), 520, 46, sub="EP16")
        return zcam(img, 1.0 + .03 * u, 360, 820)
    img, c, P = build(t, u, )
    lane = arc((3.75, 15.9, .1), (P["leo"][0] + .3, P["leo"][1] + 2.0, .1), apex=0, n=30)
    pretty_arc(img, c, lane, clamp((u - 3.0) / .6), col=T_)
    actors(img, c, [(*P["you"], you(view="back", pose="stand", look=-1), 0, 1.6)])
    if u > 3.8:
        x, y = c.p(*P["you"], 1.9)
        pass                                   # no labels over players (user rule)
    return zcam(img, 1.45, 400, 720)


def s06_trap(t, u, T):
    """SLOW MOTION, close: Kai steps up one stride as the pass is struck — the yellow line moves with him, Leo is past it.
    then: flag up (insert), whistle (insert), the referee's arm up (insert)"""
    if u < 1.7:
        tt = PASS_T - .55 + u * 1.3 / 1.7                  # 1.3 s of play stretched over 1.7 s; contact at u ≈ .72
        img, c, P = build(tt, u, near=True)
        kz = P["kai"][1] - .15                             # Kai's back foot: the offside line follows him
        lz = P["leo"][1] + .25
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        after = tt >= PASS_T
        if after and lz > kz:
            d.polygon([c.p(-9, kz), c.p(9, kz), c.p(9, lz), c.p(-9, lz)], fill=(240, 80, 80, 70))
            d.line([c.p(-9, lz), c.p(9, lz)], fill=(240, 80, 80, 235), width=5)
        d.line([c.p(-9, kz), c.p(9, kz)], fill=(250, 206, 40, 235), width=6)
        img.alpha_composite(ov)
        actors(img, c, [(*P["kai"], kai(pose="run" if tt < PASS_T + .2 else "ready", phase=tt * 2.4), 0, 1.6),
                        (*P["leo"], leo(view="back", pose="run", phase=tt * 2.8), 0, 1.6)])
        if PASS_T <= tt < PASS_T + .35:                    # the contact
            x, y = c.p(P["you"][0] + .35, P["you"][1] + .85, .1)
            impact_lines(img, x, y, PASS_T, tt, 12)
        x, y = c.p(*P["kai"], 1.0)

        def down(im, x=x, y=y, k=clamp((tt - (PASS_T - .5)) / .5)):
            if k <= 0 or tt > PASS_T + .5:
                return
            x, y = tp(x, y)
            d = ImageDraw.Draw(im)
            x += 46
            d.line([(x, y - 20), (x, y + 40)], fill=R_, width=8)
            d.polygon([(x, y + 58), (x - 14, y + 36), (x + 14, y + 36)], fill=R_)
        ui(down)
        if after:
            ui(lambda im: (ImageDraw.Draw(im).rounded_rectangle([20, 268, 160, 316], 10, fill=(10, 14, 32), outline=W_, width=3),
                           ImageDraw.Draw(im).text((90, 292), "SLOW-MO", font=font(800, 20), fill=W_, anchor="mm")))
        return zcam(img, 1.0, 360, 640)
    if u < 2.4:                                          # assistant referee on the touchline, flag up
        img, c = world(0.0, 1.5, 560, None, goal=False)
        img = blurbg(img, 3, 40)
        sp = ref(pose="stand", look=1)
        s = 26
        big = sp.resize((sp.width * s, sp.height * s), Image.NEAREST)
        img.alpha_composite(big, (360 - big.width // 2 + 80, 1280 - big.height + 200))
        hx, hy = 360 - big.width // 2 + 80 + 3 * s, 1280 - big.height + 200 + (10 + 14) * s
        flag(img, hx, hy, s, up=ease_out(clamp((u - 1.7) / .3)))
        pass                                   # no labels over players (user rule)
        return zcam(img, 1.0, 360, 640)
    if u >= 3.2:                                          # referee signals the offence: whistle in, one arm straight up
        img, c = world(0.0, 1.5, 560, None, goal=False)
        img = blurbg(img, 4, 60)
        sp = ref_signal(up=ease_out(clamp((u - 3.2) / .25)) > .5)
        s_ = 20
        big = sp.resize((sp.width * s_, sp.height * s_), Image.NEAREST)
        x0, y0 = 360 - big.width // 2, 1280 - big.height + 120
        img.alpha_composite(big, (x0, y0))
        whistle_waves(x0 + 15 * s_, y0 + 15 * s_, clamp((u - 3.2) / .3))
        return zcam(img, 1.0 + .03 * (u - 3.2), 360, 700)
    img, c = world(0.0, 1.5, 560, None, goal=False)       # referee: whistle
    img = blurbg(img, 4, 60)
    ep6.face_closeup(img, ref(mouth="open"), 34, 360, 1680)
    x, y = 470, 900
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 40, y - 18, x + 30, y + 18], 8, fill=(200, 205, 215), outline=OL, width=5)
    whistle_waves(x + 30, y, clamp((u - 2.4) / .3))
    bars()
    return zcam(img, 1.0 + .04 * (u - 2.4), 360, 820)


def s07_var(t, u, T):
    """VAR: freeze on the contact frame; yellow line through Kai's back foot, red line on Leo; OFFSIDE"""
    img, c, P = build(PASS_T, 0, freeze=True, near=True)
    img = dim(img, .35, (10, 14, 40, 40))
    kz = P["kai"][1] - .15                               # Kai's back foot
    lz = P["leo"][1] + .25                               # Leo's leading foot
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    k1, k2 = clamp((u - .3) / .6), clamp((u - 1.0) / .6)
    for z, k, col in ((kz, k1, (250, 206, 40)), (lz, k2, (240, 80, 80))):
        if k <= 0:
            continue
        x0, y0 = c.p(-9, z)
        x1, y1 = c.p(lerp(-9, 9, k), z)
        d.line([(x0, y0), (x1, y1)], fill=col + (235,), width=6)
    if k2 >= 1:                                          # the gap, shaded
        a, b = c.p(-9, kz), c.p(9, kz)
        e, f2 = c.p(9, lz), c.p(-9, lz)
        d.polygon([a, b, e, f2], fill=(240, 80, 80, 60))
    img.alpha_composite(ov)
    actors(img, c, [(*P["kai"], kai(pose="run", phase=0), 0, 1.6), (*P["leo"], leo(view="back", pose="run", phase=.3), 0, 1.6)])
    if u > .9:
        x, y = c.p(6.0, kz)
        pass                                   # no labels over players (user rule)
    if u > 1.6:
        x, y = c.p(-6.5, lz)
        pass                                   # no labels over players (user rule)
        bx, by = c.p(*P["you"], 0)
        pass                                   # no labels over players (user rule)

    def var(im):
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle([20, 268, 190, 316], 10, fill=(10, 14, 32), outline=W_, width=3)
        dd.text((105, 292), "VAR · CHECK", font=font(800, 20), fill=W_, anchor="mm")
    ui(var)
    stamp("OFFSIDE", R_, spring(u - 2.2, 15, 7), 1170, 80, fg=W_, rot=-5)
    return zcam(img, 1.0, 360, 640)


# ------------------------------------------------------------------ after the trap
def s08_real(t, u, T):
    """Leo stops and looks back at YOU · YOU looks at Kai · Kai, calm, facing YOU, jogging back: 'I waited for you.'"""
    if u < 1.8:
        img, c = world(-1.0, 1.7, 470, 19.0)
        lz = 8.3
        actors(img, c, [(-2.6, lz, leo(pose="stand", mouth="sad"), 0, 1.6),
                        (-0.2, 18.2, dante(pose="ready"), 0, 1.6),
                        (-2.0, 14.5, "ball", .11, 0)])
        return zcam(img, 1.0 + .03 * u, 360, 700)
    if u < 3.2:
        img, c = world(0.0, 1.7, 470, 19.0)
        img = blurbg(img, 5, 100)
        ep6.face_closeup(img, you(mouth="flat", look=1), 34, 360, 1680, brows="worried")
        bars()
        return zcam(img, 1.0 + .03 * (u - 1.8), 360, 820)
    v = u - 3.2
    img, c = world(0.6, 1.7, 470, 19.0)
    kz = 5.0 + .9 * v
    actors(img, c, [(0.8, kz, kai(pose="run", phase=t * 1.2, mouth="smile"), 0, 1.6),
                    (-2.6, 8.4, leo(view="back", pose="stand"), 0, 1.6),
                    (-0.2, 18.2, dante(pose="ready"), 0, 1.6)])
    if v > .3:
        pass                                   # no labels over players (user rule)
    return zcam(img, 1.0 + .03 * v, 360, 720)


def offence_spot():
    """where Leo stood when the pass was played (place of the offence)"""
    return leo_xz(PASS_T, 1.0)


FK_KAI = (2.4, 19.8)                               # where Dante wants to play the short free kick
FK_CUT = .62                                        # fraction of that pass where YOU cuts it out
FK_A0, FK_A1 = .6, 1.6                              # u: the pass leaves Dante / would reach Kai


def fk_ball(u):
    """the short free kick along the grass: offence spot -> Kai; returns (x, z, a)"""
    sx, sz = offence_spot()
    a = clamp((u - FK_A0) / (FK_A1 - FK_A0))
    return lerp(sx, FK_KAI[0], a), lerp(sz, FK_KAI[1], a), a


def fk_cut_point():
    sx, sz = offence_spot()
    return lerp(sx, FK_KAI[0], FK_CUT), lerp(sz, FK_KAI[1], FK_CUT)


def s09_restart(t, u, T):
    """indirect free kick FROM THE SPOT OF THE OFFENCE: Dante plays it short to Kai; YOU reads it,
    sprints into the lane and steals it in front of Kai (left foot, the ball comes from screen-left)"""
    img, c = tv(0.0)
    sx, sz = offence_spot()
    if u < 1.0:
        ring_on_grass(img, c, sx, sz, .7, col=Y_)
    cut_u = FK_A0 + FK_CUT * (FK_A1 - FK_A0)        # 1.32
    ix, iz = fk_cut_point()
    # Dante: behind the ball (deeper), two steps, plays it at FK_A0
    dk = ease_in_out(clamp(u / .5))
    dx, dz = sx + .15, lerp(sz + .9, sz + .35, dk)
    dpose = "kick" if FK_A0 - .1 < u < FK_A0 + .25 else ("run" if u < .5 else "ready")
    # YOU: starts on the right, reads it the moment Dante steps up, sprints AWAY from the camera into the lane
    yk = ease_in_out(clamp((u - .45) / (cut_u - .45)))
    yx, yz = lerp(1.2, ix + .2, yk), lerp(16.4, iz - .15, yk)
    if u > cut_u:                                   # carries it on a step, toward the goal
        k = ease_out(clamp((u - cut_u) / 1.0))
        yx, yz = lerp(ix + .2, ix + .3, k), lerp(iz - .15, iz + .45, k)
    if FK_A0 - .2 < u < cut_u - .1 or cut_u + .25 < u < cut_u + 1.0:
        ypose = "run"
    elif cut_u - .1 <= u <= cut_u + .25:
        ypose = "kickL"
    else:
        ypose = "stand"
    # Kai: comes toward the ball, then stops and turns when it is stolen
    kk = ease_in_out(clamp((u - .6) / .8))
    kx, kz = lerp(3.4, FK_KAI[0] + .3, kk), lerp(19.2, FK_KAI[1], kk)
    kpose = "run" if .6 < u < cut_u + .1 else "ready"
    # the ball
    if u < FK_A0:
        b = (sx, sz, .11)
    elif u < cut_u:
        bx, bz, _ = fk_ball(u); b = (bx, bz, .11)
    else:
        k = ease_out(clamp((u - cut_u) / 1.0))
        b = (lerp(ix, ix + .05, k), lerp(iz, iz + .65, k), .11)   # stays at YOU's left foot, ahead of him
    rx = lerp(sx - 1.0, sx - 2.6, ease_in_out(clamp((u - .2) / 1.0)))
    acts = [(dx, dz, dante(pose=dpose, phase=t * 2.6), 0, 1.6),
            (rx, sz + .6, ref(pose="run" if .2 < u < 1.2 else "stand", phase=t * 2), 0, 1.6),
            (kx, kz, kai(pose=kpose, phase=t * 2.4), 0, 1.6),
            (-3.4, 17.2, leo(view="back", pose="ready", look=1), 0, 1.6),
            (yx, yz, you(view="back", pose=ypose, phase=t * 3.0, look=-1 if u < cut_u else 0), 0, 1.6),
            (b[0], b[1], "ball", b[2], 0)]
    actors(img, c, acts)
    if cut_u <= u < cut_u + .3:
        x, y = c.p(ix, iz, .1)
        impact_lines(img, x, y, cut_u, u, 12)
    z = lerp(1.4, 1.6, ease_in_out(clamp((u - .9) / .6)))
    gx, gy = c.p(ix, iz)
    sh = shake(u, cut_u, .2, 6)
    return zcam(img, z, lerp(340, gx, .5), lerp(700, gy, .5), dx=sh[0], dy=sh[1])


LZ_LINE = 8.0                                       # Kai's line in the last-attack shot (goal at 15 m)


def s10_attack(t, u, T):
    """A: low behind YOU — Leo is a step BEYOND Kai's line (yellow): YOU WAITS; Leo checks back, level: the line turns
    green, YOU passes. B: behind Leo — shot, Dante catches it at his chest. C: final whistle — YOU AND LEO LOSE"""
    if u < 2.0:
        img, c = world(0.4, 2.8, 400, 15.0)
        if u < .6:
            lz, lview, lpose = LZ_LINE + .8, "back", "ready"
        elif u < 1.1:
            lz, lview, lpose = lerp(LZ_LINE + .8, LZ_LINE, ease_in_out((u - .6) / .5)), "back", "run"
        else:
            lz, lview, lpose = LZ_LINE + 1.5 * clamp((u - 1.3) / .7), "back", ("run" if u > 1.3 else "ready")
        level = u >= 1.1
        col = (110, 222, 120, 230) if level else (250, 206, 40, 230)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        dd.line([c.p(-9, LZ_LINE), c.p(9, LZ_LINE)], fill=col, width=6)
        if not level and lz > LZ_LINE + .05:
            dd.polygon([c.p(-9, LZ_LINE), c.p(9, LZ_LINE), c.p(9, lz), c.p(-9, lz)], fill=(240, 80, 80, 60))
        img.alpha_composite(ov)
        pz = arc((1.15, 4.6, .1), (-2.0, 9.6, .1), apex=0, n=30)
        acts = [(0.0, 14.4, dante(pose="ready"), 0, 1.6),
                (-0.2, LZ_LINE, kai(pose="ready", look=-1), 0, 1.6),
                (-2.2, lz, leo(view=lview, pose=lpose, phase=t * 2.8, look=1 if lview == "back" else 0), 0, 1.6),
                (0.8, 4.2, you(view="back", pose="kick" if 1.15 < u < 1.5 else "stand", look=-1 if u < 1.1 else 0), 0, 1.6)]
        b = (1.15, 4.6) if u < 1.25 else at(pz, clamp((u - 1.25) / .75))[:2]
        acts.append((b[0], b[1], "ball", .11, 0))
        actors(img, c, acts)
        return zcam(img, 1.0, 360, 640)
    if u < 3.4:
        w = u - 2.0
        img, c = world(-0.5, 2.4, 430, 9.5)
        shot = arc((-0.55, 3.95, .1), (0.15, 8.55, 1.05), apex=.45, n=30)
        a = clamp((w - .3) / .55)
        acts = [(0.15, 8.9, dante(pose="catch" if w > .75 else "ready"), 0, 1.6),
                (-0.9, 3.6, leo(view="back", pose="kick" if .2 < w < .6 else "stand"), 0, 1.6)]
        b = (-0.55, 3.95, .11) if a <= 0 else at(shot, a)
        acts.append((b[0], b[1], "ball", b[2], 0))        # depth-sorted: hidden by Leo's body, in front of Dante's chest
        actors(img, c, acts)
        if a >= 1:
            x, y = c.p(0.15, 8.55, 1.05)
            impact_lines(img, x, y, .85, w, 10)
        sh = shake(w, .85, .25, 10)
        return zcam(img, 1.05 + .04 * w, 360, 640, dx=sh[0], dy=sh[1])
    w = u - 3.4
    img, c = world(0.0, 1.5, 560, None, goal=False)
    img = blurbg(img, 4, 60)
    sp = ref(pose="celebrate", mouth="open")
    s_ = 22
    big = sp.resize((sp.width * s_, sp.height * s_), Image.NEAREST)
    img.alpha_composite(big, (360 - big.width // 2, 1280 - big.height + 120))
    whistle_waves(470, 760, clamp(w / .3))
    plate("YOU AND LEO LOSE.", R_, spring(w - .25, 14, 7), 520, 44, sub="FULL TIME · 0–1")
    return zcam(img, 1.0, 360, 640)


def card(img, y, sprite, who, r0, r1, k, col):
    """ranking card: face, name, rank counting down with a red arrow"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([80, y - 90, 640, y + 90], 22, fill=NAVY, outline=col, width=6)
    head = sprite.crop((3, 10, 21, 22)).resize((18 * 8, 12 * 8), Image.NEAREST)
    img.alpha_composite(head, (110, y - 48))
    r = int(round(lerp(r0, r1, k)))

    def f(im):
        dd = ImageDraw.Draw(im)
        dd.text((280, y - 34), who, font=font(800, 30), fill=W_, anchor="lm")
        dd.text((280, y + 26), f"#{r0}", font=font(800, 30), fill=(160, 166, 190), anchor="lm")
        dd.line([(378, y + 26), (414, y + 26)], fill=W_, width=5)
        dd.polygon([(426, y + 26), (410, y + 16), (410, y + 36)], fill=W_)
        dd.text((440, y + 26), f"#{r}", font=font(900, 44), fill=R_ if k > 0 else W_, anchor="lm", stroke_width=3, stroke_fill=OL)
        if k >= 1:
            x0, y0 = 590, y + 26
            dd.polygon([(x0 - 18, y0 - 12), (x0 + 18, y0 - 12), (x0, y0 + 14)], fill=R_, outline=OL)
            dd.text((x0, y0 - 34), f"−{r1 - r0}", font=font(800, 22), fill=R_, anchor="mm")
    ui(f)


def s11_rank(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    ui(lambda im: ImageDraw.Draw(im).text((360, 360), "RANKING", font=font(900, 54), fill=Y_, anchor="mm", stroke_width=4, stroke_fill=OL))
    ui(lambda im: ImageDraw.Draw(im).text((360, 412), "AFTER THE DEFEAT", font=font(700, 24), fill=W_, anchor="mm"))
    k1 = spring(u - .2, 13, 7)
    if k1 > .5:
        card(img, 560, you(), "YOU  #0", 99, 108, ease_in_out(clamp((u - .6) / 1.2)), G_)
    k2 = spring(u - 1.3, 13, 7)
    if k2 > .5:
        card(img, 800, leo(), "LEO  #9", 40, 46, ease_in_out(clamp((u - 1.8) / 1.2)), T_)
    return img


def s12_bond(t, u, T):
    """Leo walks up to YOU and faces him · close-up, a small smile · fist bump; TRUST — FIRST STEP"""
    if u < 1.3:
        img, c = world(0.0, 1.7, 470, 20.0)
        lz = lerp(7.0, 4.0, ease_out(clamp(u / 1.2)))
        actors(img, c, [(-0.3, lz, leo(pose="run" if u < 1.1 else "stand", phase=t * 1.6, mouth="flat"), 0, 1.6),
                        (0.6, 2.6, you(view="back", pose="stand"), 0, 1.6)])
        return zcam(img, 1.0 + .03 * u, 360, 700)
    if u < 3.3:
        img, c = world(0.0, 1.7, 470, 20.0)
        img = blurbg(img, 5, 90)
        m = "smile" if (u > 2.4 and int(u * 6) % 2) else ("open" if int(u * 6) % 2 else "flat")
        ep6.face_closeup(img, leo(mouth=m, gloves=True), int(32 + 1.2 * u), 360, 1680)
        bars()
        return zcam(img, 1.0 + .02 * u, 360, 820)
    v = u - 3.3
    img, c = world(0.0, 1.6, 500, 20.0)
    actors(img, c, [(-0.75, 3.4, leo(pose="stand", mouth="smile", look=1), 0, 1.6),
                    (0.75, 3.4, you(pose="stand", mouth="smile", look=-1), 0, 1.6)])
    x, y = c.p(0.0, 3.4, 1.05)
    k = spring(v - .15, 16, 7)
    d = ImageDraw.Draw(img)
    for s in (-1, 1):                                    # two fists meeting
        fx = x + s * lerp(70, 16, min(1, k))
        d.rounded_rectangle([fx - 16, y - 14, fx + 16, y + 14], 6, fill=(205, 150, 110) if s < 0 else (240, 196, 160), outline=OL, width=4)
    if k > .8:
        impact_lines(img, x, y, 3.45, u, 10)
    plate("TRUST — FIRST STEP", T_, spring(v - .35, 13, 7), 1010, 42, sub="LOST THE MATCH. GAINED A PARTNER.")
    return zcam(img, 1.05, 360, 760)


def silhouette(sp):
    """an unrevealed new player: the sprite's shape filled dark"""
    a = sp.getchannel("A")
    out = Image.new("RGBA", sp.size, (18, 20, 34, 255))
    out.putalpha(a)
    return out


def s13_teaser(t, u, T):
    """short announcement: NEXT — 4 VS 4. YOU and Leo, two unknown players slide in beside them"""
    img = ep6.navy_bg().convert("RGBA")
    s_ = 9
    row = [(-1, you(mouth="smile")), (1, leo(mouth="smile"))]
    for side, sp in row:
        big = sp.resize((sp.width * s_, sp.height * s_), Image.NEAREST)
        img.alpha_composite(big, (360 + side * 100 - big.width // 2, 980 - big.height))
    k = ease_out(clamp((u - .7) / .6))
    for side, sp in ((-1, you()), (1, leo())):
        big = silhouette(sp).resize((sp.width * s_, sp.height * s_), Image.NEAREST)
        x = 360 + side * lerp(560, 300, k)
        img.alpha_composite(big, (int(x - big.width // 2), 980 - big.height))

    def f(im):
        d = ImageDraw.Draw(im)
        a = clamp(u / .4)
        if a > 0:
            d.text((360, 400), "NEW FORMAT", font=font(800, 34), fill=W_, anchor="mm")
        if u > 1.4:
            kk = spring(u - 1.4, 13, 7)
            d.text((360, 500), "NEXT: 4 VS 4", font=font(900, max(8, int(78 * min(1.1, kk)))), fill=Y_, anchor="mm", stroke_width=6, stroke_fill=OL)
    ui(f)
    return img


def s_outro(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    after = u > .9
    lab = ("SUBSCRIBED" if after else "SUBSCRIBE") if PLATFORM == "youtube" else ("FOLLOWING" if after else "+ FOLLOW")

    def f(im):
        d = ImageDraw.Draw(im)
        d.text((360, 470), "SEE YOU IN", font=font(800, 40), fill=W_, anchor="mm")
        d.text((360, 560), "PART 18", font=font(800, max(8, int(90 * min(1, spring(u, 13, 7))))), fill=Y_, anchor="mm", stroke_width=6, stroke_fill=OL)
        d.rounded_rectangle([200, 760, 520, 844], 20, fill=(60, 64, 90) if after else (234, 46, 72), outline=OL, width=4)
        d.text((360, 802), lab, font=font(800, 34), fill=W_, anchor="mm")
    ui(f)
    return img


SCENE_FNS = [s01_trust, s02_save, s03_2v2, s04_kai, s05_choice, s06_trap, s07_var, s08_real, s09_restart, s10_attack,
             s11_rank, s12_bond, s13_teaser]
SCENES = [(a, b - a, f) for (a, b, *_), f in zip(LINES, SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, s_outro)]
UI_SCENES = {s01_trust, s07_var, s11_rank, s13_teaser, s_outro}
NO_CLOCK = {s01_trust, s11_rank, s12_bond, s13_teaser, s_outro}


def scene_at(t):
    for i, (s0, T, fn) in enumerate(SCENES):
        if s0 <= t < s0 + T or i == len(SCENES) - 1:
            return i, fn, t - s0, T


_vp = os.path.join(HERE, "vo", "placed.json")
VOICE = {int(k): tuple(v) for k, v in json.load(open(_vp)).items()} if os.path.exists(_vp) else {}


def caption_at(img, t):
    hit = [li for li, (v0, v1) in VOICE.items() if v0 - .1 <= t < v1 + .3]
    for li, (s0, e0, text, keys, kc) in enumerate(LINES):
        if (hit and li == hit[-1]) or (not hit and s0 <= t < e0):
            break
    else:
        return
    if not text:
        return
    ch = [c.split() for c in text.split("/")]
    n = sum(len(c) for c in ch)
    v0, v1 = VOICE.get(li, (s0, e0 - .3))
    words, k = [], 0
    for c in ch:
        words.append([(w, v0 + (v1 - v0) * (k + j) / n) for j, w in enumerate(c)]); k += len(c)
    ci = 0
    for i, c in enumerate(words):
        if t >= c[0][1] - .05:
            ci = i
    ws = [(w, st, kc if w in keys else W_) for w, st in words[ci]]
    caption(img, ws, t, size=58, wrap=640)


def _render(t):
    i, fn, u, T = scene_at(t)
    UI.clear()
    VIEW[:] = [1.0, 360.0, 640.0]
    img = fn(t, u, T).convert("RGB")
    if fn not in NO_CLOCK and t < PLAN_END and not ((fn is s06_trap and u > 1.7) or (fn is s10_attack and u > 3.4)):
        clock(t)
    return i, fn, u, T, img


def _ui_layer(t):
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    for f in UI:
        f(lay)
    banner(lay, EP)
    if t < PLAN_END:
        caption_at(lay, t)
    return lay


def frame_hd(t):
    i, fn, u, T, img = _render(t)
    still = fn in UI_SCENES
    img = demo.post(ep6.grade(img), t, still)
    img = demo.push_hd(img, clamp(u / max(.1, T)), i, still=still)
    out = img.convert("RGBA")
    out.alpha_composite(_ui_layer(t).resize((1080, 1920), Image.LANCZOS))
    return out.convert("RGB")


def frame(t):
    i, fn, u, T, img = _render(t)
    img = demo.post(ep6.grade(img), t, fn in UI_SCENES).convert("RGBA")
    img.alpha_composite(_ui_layer(t))
    return img.convert("RGB")


MULTI = {s01_trust: [.6], s02_save: [.05, .2, .45, .9], s03_2v2: [.75], s04_kai: [.2, .85], s05_choice: [.15, .48, .85],
         s06_trap: [.05, .17, .3, .52, .7, .9], s07_var: [.35, .9], s08_real: [.15, .4, .8], s09_restart: [.15, .4, .6, .9],
         s10_attack: [.08, .22, .3, .45, .6, .9], s11_rank: [.85], s12_bond: [.15, .5, .9], s13_teaser: [.85]}
NOTE = {0: "YOU CHOSE TRUST.", 6: "VAR CHECK — OFFSIDE"}


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    for i, (s0, T, fn) in enumerate(SCENES):
        for f in MULTI.get(fn, [.6]):
            txt = LINES[i][2].replace(" / ", " ") if i < len(LINES) else "SEE YOU IN PART 18"
            picks.append((i + 1, s0 + T * f, txt or NOTE.get(i, "")))
    per = 12
    for sh in range(0, len(picks), per):
        part = picks[sh:sh + per]
        cols, rows = 4, (len(part) + 3) // 4
        sheet = Image.new("RGB", (cols * (PW + 16) + 16, rows * (PH + 110) + 16), (24, 26, 36))
        d = ImageDraw.Draw(sheet)
        for j, (n, t, txt) in enumerate(part):
            im = frame(t).resize((PW, PH), Image.LANCZOS)
            x, y = 16 + (j % cols) * (PW + 16), 16 + (j // cols) * (PH + 110)
            sheet.paste(im, (x, y))
            d.text((x, y + PH + 8), f"{n:02d} · {t:.1f}s", font=font(800, 20), fill=Y_)
            words, line, ly = txt.split(), "", y + PH + 34
            for w in words:
                if d.textlength(line + " " + w, font=font(600, 16)) > PW and line:
                    d.text((x, ly), line, font=font(600, 16), fill=W_); ly += 20; line = w
                else:
                    line = (line + " " + w).strip()
            d.text((x, ly), line, font=font(600, 16), fill=W_)
        sheet.save(os.path.join(out, f"EP17_storyboard_{sh // per + 1}.png"))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "storyboard":
        storyboard(sys.argv[2])
    elif cmd == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for tt in sys.argv[3].split(","):
            frame(float(tt)).save(os.path.join(sys.argv[2], f"f_{float(tt):05.1f}.png"))
