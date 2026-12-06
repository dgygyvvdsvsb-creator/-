"""EP16 'EGO: The Awakening' — written from scratch (no EP15 scenes reused).
Only the series' drawing engine (ep6 persp/style sprites, demo grade) is shared so the look stays the same.
python3 ep16.py storyboard OUTDIR | frames OUTDIR t1,t2,...
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../ep6/src"), os.path.join(HERE, "../../ep5/src"), os.path.join(HERE, "../../demo_style/src")]
from persp import *
from persp import pretty_arc, ball_trail
import ep6
import demo
from PIL import Image, ImageDraw, ImageFilter

EP = 16
PLATFORM = os.environ.get("PLATFORM", "tiktok")
W_, Y_, G_, R_, B_, T_ = (250, 250, 250), C_Y, C_G, C_R, C_B, (60, 210, 190)
GREEN, PURPLE, WHITE, BLK = (40, 168, 74), (130, 70, 200), (245, 245, 250), (34, 34, 42)
NAVY = (14, 20, 50)
ZG = 30.0                      # their goal line, metres from where the move starts

# ------------------------------------------------------------------ script  (start, end, text with / chunks, key words, key colour)
LINES = [
    (0.0, 3.5, "89:00. / ONE–ONE. / ONE LAST CHANCE.", {"89:00.", "LAST"}, Y_),
    (3.5, 7.0, "DANTE: / \"YOU CAN'T / BEAT ME ALONE!\"", {"DANTE:", "ALONE!\""}, R_),
    (7.0, 10.5, "BUT LEO IS FREE. / ONE PASS… / EMPTY NET.", {"FREE.", "EMPTY"}, B_),
    (10.5, 14.5, "\"WHY ALWAYS DEPEND / ON SOMEONE ELSE? / BE THE ONE / EVERYONE DEPENDS ON.\"", {"ELSE?", "ONE", "ON.\""}, Y_),
    (14.5, 18.0, "TWO PATHS. / \"THIS TIME… / I'LL DECIDE.\"", {"PATHS.", "DECIDE.\""}, Y_),
    (18.0, 21.5, "YOU SHOW HIM / YOUR LEFT… / AND CUT RIGHT.", {"LEFT…", "RIGHT."}, Y_),
    (21.5, 25.0, "DANTE RUSHES OUT. / TOO FAR. / STOP. / START.", {"RUSHES", "FAR.", "STOP.", "START."}, R_),
    (25.0, 28.5, "YOU'RE PAST HIM. / HE CHASES… / TOO LATE.", {"PAST", "CHASES…", "LATE."}, G_),
    (28.5, 31.0, "", set(), Y_),                                  # EGO — ACTIVATED plate speaks for itself
    (31.0, 35.0, "DANTE SCRAMBLES BACK. / YOU TAKE / ONE TOUCH TOO MANY. / HE'S ON HIS LINE.", {"BACK.", "TOO", "LINE."}, R_),
    (35.0, 39.0, "DANTE: / \"YOUR EGO / MADE YOU STRONGER… / BUT PREDICTABLE.\"", {"DANTE:", "STRONGER…", "PREDICTABLE.\""}, R_),
    (39.0, 43.0, "LEO: / \"YOU! / I'M OPEN!\"", {"LEO:", "OPEN!\""}, B_),
    (43.0, 47.0, "YOU LOOK AT THE GOAL. / \"NOT THIS TIME.\"", {"GOAL.", "\"NOT"}, Y_),
    (47.0, 49.5, "", set(), B_),                                  # Leo: silent reaction, no words
    (49.5, 52.0, "YOUR EYES. / ONLY THE GOAL.", {"EYES.", "GOAL."}, Y_),
    (52.0, 55.0, "YOU STRIKE. / FULL POWER!", {"STRIKE.", "POWER!"}, Y_),
    (55.0, 59.0, "BUT DANTE / THROWS HIMSELF / INTO ITS PATH.", {"DANTE", "PATH."}, R_),
    (59.0, 63.0, "IS EGO / ENOUGH / TO WIN?", {"EGO", "WIN?"}, Y_),
    (63.0, 66.0, "", set(), Y_),                                  # black screen + TO BE CONTINUED
    (66.0, 71.0, "A — EGO. / B — TRUST. / COMMENT A OR B.", {"EGO.", "TRUST.", "A", "B."}, Y_),
]
PLAN_END, TOTAL = 71.0, 73.0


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


# ------------------------------------------------------------------ crisp UI layer (drawn at 720, after the grade)
UI = []


def ui(fn):
    UI.append(fn)


def tag(x, y, text, col):
    def f(im):
        d = ImageDraw.Draw(im)
        fo = font(800, 20)
        w = d.textlength(text, font=fo)
        d.rounded_rectangle([x - w / 2 - 10, y - 16, x + w / 2 + 10, y + 16], 10, fill=(12, 16, 40), outline=col, width=3)
        d.text((x, y), text, font=fo, fill=col, anchor="mm")
    ui(f)


def tag_over(c, X, Z, text, col):
    x, y = c.p(X, Z, 0.0)
    tag(x, y - 1.5 * c.k(Z) - 26, text, col)


def lower(title, sub, k, col=Y_):
    def f(im):
        if k <= .02:
            return
        d = ImageDraw.Draw(im)
        w = 560 * min(1.0, k)
        d.rounded_rectangle([360 - w / 2, 336, 360 + w / 2, 432], 16, fill=(10, 14, 32), outline=col, width=5)
        if k > .6:
            d.text((360, 368), title, font=font(800, 30), fill=col, anchor="mm")
            d.text((360, 406), sub, font=font(700, 22), fill=W_, anchor="mm")
    ui(f)


def plate(text, col, k, y=640, size=70, sub=None):
    """navy stamp plate (no glow)"""
    def f(im):
        if k <= .02:
            return
        d = ImageDraw.Draw(im)
        fo = font(900, int(size * min(1.2, k)))
        w = d.textlength(text, font=fo)
        h = size * min(1.2, k)
        d.rounded_rectangle([360 - w / 2 - 34, y - h * .9, 360 + w / 2 + 34, y + h * .9 + (40 if sub else 0)], 20,
                            fill=NAVY, outline=col, width=7)
        d.text((360, y), text, font=fo, fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        if sub and k > .8:
            d.text((360, y + h * .75 + 10), sub, font=font(700, 24), fill=W_, anchor="mm")
    ui(f)


def bars(k):
    """cinematic letterbox for close-ups"""
    def f(im):
        h = int(150 * k)
        if h > 1:
            d = ImageDraw.Draw(im)
            d.rectangle([0, 1280 - h, 720, 1280], fill=(6, 6, 10))
    ui(f)


def clock(img, t, u):
    """small match clock top-right of the play area, ticking 89:00 → 89:xx"""
    s = int(clamp(t / 63) * 52)
    txt = f"89:{s:02d}"

    def f(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([520, 268, 700, 316], 12, fill=(10, 14, 32), outline=R_, width=3)
        d.text((610, 292), txt + "  1–1", font=font(800, 22), fill=W_, anchor="mm")
    ui(f)


# ------------------------------------------------------------------ world helpers
def world(camX=0.0, camH=2.3, hor=430, Zg=ZG, stadium=True, goal=True):
    img = backdrop(hor, stadium=stadium).convert("RGBA")
    c = Cam(camX=camX, camH=camH, hor=hor)
    pitch_persp(img, c, Zgoal=Zg)
    if goal and Zg is not None:
        goal3d(img, c, Zg)
    return img, c


def draw_actors(img, c, actors):
    """actors: (X, Z, sprite or 'ball', Y, height) — drawn far to near"""
    for X, Z, sp, Y, h in sorted(actors, key=lambda a: -a[1]):
        if sp == "ball":
            ball_at(img, c, X, Z, Y)
        elif sp == "reach":                      # Dante still running (feet on the grass), arms out for the ball
            ground_shadow(img, c, X, Z, .42)
            sprite_at(img, c, dante(view="back", pose="ready", look=1), X, Z, height_m=1.6)
        elif sp == "slide":                      # Dante on the grass after his lunge, arms toward your left
            ground_shadow(img, c, X, Z, .6)
            place(img, c, dante(pose="lying", mouth="open").transpose(Image.FLIP_LEFT_RIGHT), X, Z, .2)
        else:
            ground_shadow(img, c, X, Z, 0.42)
            sprite_at(img, c, sp, X, Z, Y=Y, height_m=h)


def lead(t, P=.5, a=.25, b=.6):
    """distance the ball runs ahead of the dribbler: touch every P s, ball rolls out and the runner catches up"""
    f = (t % P) / P
    return a + b * math.sin(math.pi * f) ** .8


# ------------------------------------------------------------------ scenes f(t, u, T) — u = seconds into the scene
def s01_last(t, u, T):
    """over your shoulder at full speed: Dante rushing out, Leo free on the left"""
    zg = 22.0 - 1.6 * u                                   # the goal comes closer: you are running at it
    img, c = world(0.0, 2.6, 430, zg)
    dz = lerp(zg - 1.0, zg - 6.0, ease_out(clamp(u / T)))
    lz = 9.0 + .4 * u
    act = [(0.1, dz, dante(pose="ready", mouth="open"), 0, 1.6),
           (-2.4, lz, leo(view="back", pose="run", phase=t * 2.8, look=1 if u > 1.2 else 0), 0, 1.6),
           (0.5, 3.55 + lead(t, .5, .15, .5), "ball", 0.11, 0),
           (0.0, 3.4, you(view="back", pose="run", phase=t * 2.8), 0, 1.6)]
    draw_actors(img, c, act)
    ring_on_grass(img, c, 0.1, dz, .8, col=R_)
    if u > 1.2:
        tag_over(c, -2.4, lz, "FREE", B_)
    lower("89:00 — ONE LAST CHANCE", "1–1 · ONLY THE SCORER STAYS", spring(u + .4, 13, 7), R_)
    if u < 2.8:
        k = spring(u + .25, 14, 7) * (1 if u < 2.5 else clamp((2.8 - u) / .3))

        def f(im, k=k):
            if k < .05:
                return
            d = ImageDraw.Draw(im)
            fo = font(800, max(6, int(30 * min(1.1, k))))
            txt = "YOU CHOSE EGO."
            w = d.textlength(txt, font=fo)
            d.rounded_rectangle([360 - w / 2 - 18, 452, 360 + w / 2 + 18, 496], 14, fill=Y_, outline=OL, width=4)
            d.text((360, 474), txt, font=fo, fill=OL, anchor="mm")
        ui(f)
    return cam(img, 1.0 + .03 * u, 360, 700)


def s02_dante(t, u, T):
    """low angle on Dante: arms wide, shouting at you"""
    img, c = world(0.0, 0.9, 620, 13.0)
    sh = shake(t, 3.5 + 1.0, .3, 6)
    act = [(0.0, 5.5, dante(pose="ready" if int(u * 3) % 2 else "spread", mouth="open"), 0, 1.6)]
    draw_actors(img, c, act)
    ball_at(img, c, 0.5, 2.6, 0.11)
    return cam(img, 1.05 + .05 * u, 360, 640, dx=sh[0], dy=sh[1])


def s03_free(t, u, T):
    """high broadcast view: the whole picture — Leo free, Dante out, Kai far behind"""
    img, c = world(-1.0, 9.0, 300, ZG)
    hz = 15.0 + 1.0 * u
    act = [(0.0, hz + lead(t), "ball", .11, 0),
           (0.0, hz, you(view="back", pose="run", phase=t * 2.8), 0, 1.6),
           (0.4, 21.5, dante(pose="ready"), 0, 1.6),
           (-4.6, hz + .6, leo(view="back", pose="run", phase=t * 2.8 + .3, look=1), 0, 1.6),
           (1.8, hz - 6.0, kai(view="back", pose="run", phase=t * 3.0), 0, 1.6)]
    draw_actors(img, c, act)
    ring_on_grass(img, c, -4.6, hz + .6, .9, col=B_)
    if u > .9:
        pretty_arc(img, c, arc((-4.6, hz + 1.2, .1), (-0.6, ZG - .3, .1), apex=0.0), clamp((u - .9) / 1.0), col=T_)
    tag_over(c, -4.6, hz + .6, "FREE", B_)
    if u > 2.0:
        x, y = c.p(-0.8, ZG, 2.2)
        tag(x, y - 30, "EMPTY NET", T_)
    return cam(img, 1.0 + .04 * u, 300, 520)


def face_bg(t, dark=.45):
    img, c = world(0.0, 1.6, 520, 16.0)
    sprite_at(img, c, dante(pose="ready"), 0.2, 12.0, height_m=1.6)
    img = img.filter(ImageFilter.GaussianBlur(5))
    img.alpha_composite(Image.new("RGBA", img.size, (8, 10, 24, int(255 * dark))))
    return img


def s04_voice(t, u, T):
    """slow push into your face; heartbeat"""
    img = face_bg(t)
    beat = max(0, math.sin(t * 7.5)) ** 8
    ep6.face_closeup(img, you(mouth="flat", blink=(u % 2.2) < .1, look=-1 if u < 1.4 else 0),
                     int(30 + 3 * u + 2 * beat), 360, 1760, brows="angry", sweat=1, t=t)
    img.alpha_composite(Image.new("RGBA", img.size, (70, 0, 0, int(60 * beat))))
    bars(1.0)
    return cam(img, 1.0 + .05 * u, 360, 820)


def s05_paths(t, u, T):
    """two lines from your boot: PASS to Leo (teal) and SHOOT at goal (yellow); PASS gets crossed out"""
    img, c = world(0.0, 2.3, 430, 20.0)
    act = [(0.3, 15.0, dante(pose="ready"), 0, 1.6),
           (-2.6, 10.0, leo(view="back", pose="stand", look=1), 0, 1.6),
           (0.5, 2.85, "ball", .11, 0),
           (0.0, 2.6, you(view="back", pose="stand", look=-1 if u < 1.6 else 0), 0, 1.6)]
    pas = arc((0.5, 2.85, .1), (-2.4, 9.8, .1), apex=0.0)
    sho = arc((0.5, 2.85, .1), (1.8, 20.0, 1.5), apex=0.6, curve=-.8)
    a1, a2 = clamp(u / .7), clamp((u - .6) / .7)
    pretty_arc(img, c, pas, a1, col=T_)
    if a2 > 0:
        pretty_arc(img, c, sho, a2)
    draw_actors(img, c, act)
    if a1 >= 1:
        x, y = c.p(-2.4, 9.8, 0)
        tag(x + 30, y + 40, "PASS", T_)
    if a2 >= 1:
        x, y = c.p(1.8, 20.0, 2.5)
        tag(x + 30, y - 24, "SHOOT · ALONE", Y_)
    if u > 2.3:                                           # 'I'll decide' — the pass line gets a red X
        k = spring(u - 2.3, 14, 7)
        x, y = c.p(-0.8, 6.4, .1)

        def f(im, x=x, y=y, k=k):
            d = ImageDraw.Draw(im)
            r = 34 * min(1.2, k)
            for s in (-1, 1):
                d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=OL, width=16)
                d.line([(x - r, y - s * r), (x + r, y + s * r)], fill=R_, width=9)
        ui(f)
    return cam(img, 1.0 + .03 * u, 360, 700)


def s06_feint(t, u, T):
    """reverse angle from behind Dante: you come at the camera, show left (screen-right), cut right (screen-left)"""
    img, c = world(0.0, 1.7, 470, None, goal=False)
    f1, f2 = ease_in_out(clamp((u - .4) / .9)), ease_out(clamp((u - 1.5) / .6))
    hx = .7 * f1 - 2.0 * f2                               # your right = screen-left (you face the camera)
    hz = lerp(11.0, 7.6, clamp(u / T))
    dx = .6 + .4 * ease_in_out(clamp((u - .7) / .9)) - .15 * f2  # Dante leans the wrong way
    bx = hx - .25 - .2 * f2
    act = [(bx, hz - lead(t, .45, .3, .45), "ball", .11, 0),
           (hx, hz, you(pose="run", phase=t * 2.8, mouth="flat"), 0, 1.6),
           (dx, 3.4, dante(view="back", pose="ready"), 0, 1.6)]
    draw_actors(img, c, act)
    if 1.5 < u < 1.9:
        x, y = c.p(bx, hz, .2)
        impact_lines(img, x, y, 1.5, u, 8)
    return cam(img, 1.02 + .03 * u, 360, 640)


def s07_bite(t, u, T):
    """Dante is no real keeper: he charges off his line, comes TOO FAR, can't stop and stumbles;
    you drag the ball back (STOP)… then go round him (START)"""
    img, c = world(0.3, 2.6, 420, 16.0)
    # you
    hz = 4.8 + .3 * min(u, .8) + (0 if u < 1.9 else 3.2 * ease_out(clamp((u - 1.9) / 1.6)))
    hx = .5 + 1.5 * ease_out(clamp((u - 1.9) / 1.0))
    stop = .8 <= u < 1.9
    # Dante: sprint out from his line, overrun to your left, stumble and sit
    run = ease_in_out(clamp(u / 1.15))
    dz = lerp(15.4, 5.0, run) + (0 if u < 2.1 else 2.2 * ease_in_out(clamp((u - 2.1) / 1.4)))
    dx = lerp(0.2, -0.9, run) + (0 if u < 2.1 else 1.4 * ease_in_out(clamp((u - 2.1) / 1.4)))
    if u < 1.15:
        dsp = dante(pose="run", phase=t * 3.4, mouth="open")
    elif u < 2.1:                                   # skids to a halt on the wrong side, wrong-footed
        dsp = dante(pose="stand", mouth="open", look=1)
    else:                                           # turns and chases back toward his empty goal
        dsp = dante(view="back", pose="run", phase=t * 3.6)
    acts = [(dx, dz, dsp, 0, 1.6)]
    bz = hz + (.22 if stop else .25 + lead(t, .4, .05, .4))
    bx = hx + .45 - (.12 if stop else 0)
    acts += [(bx, bz, "ball", .11, 0), (hx, hz, you(view="back", pose="stand" if stop else "run", phase=t * 3.2), 0, 1.6)]
    draw_actors(img, c, acts)
    if 1.15 <= u < 1.6:
        x, y = c.p(dx, dz, 0)
        impact_lines(img, x, y, 1.15, u, 8)
    if .6 < u < 1.9:
        x, y = c.p(dx, dz, 0.0)
        tag(x, y - 1.5 * c.k(dz) - 26, "TOO FAR", R_)
    if stop:
        x, y = c.p(hx, hz, 1.8)
        tag(x, y - 24, "STOP", R_)
    elif 1.9 <= u < 2.8:
        x, y = c.p(hx, hz, 1.8)
        tag(x, y - 24, "START", G_)
    return cam(img, 1.0 + .04 * u, 360, 680)


def s08_past(t, u, T):
    """you're through; Dante sprints after you flat out (no jump) — but he can't close the gap"""
    img, c = world(0.0, 3.5, 400, 14.5 - 1.0 * u)
    dz = 6.3 - .1 * u - (0 if u < 1.8 else .8 * ease_in_out(clamp((u - 1.8) / 1.5)))   # gap grows
    dx = -1.3 + .4 * clamp(u / 1.5)
    act = [(0.45, 7.15 + lead(t, .5, .15, .5), "ball", .11, 0),
           (0.0, 7.0, you(view="back", pose="run", phase=t * 3.0), 0, 1.6),
           (dx, dz, dante(view="back", pose="run", phase=t * 4.2, look=1), 0, 1.6)]
    draw_actors(img, c, act)
    if u > 2.3:
        tag_over(c, dx, dz, "TOO LATE", R_)
    return cam(img, 1.0 + .03 * u, 360, 700)


def s09_ego(t, u, T):
    """frozen run behind a navy stamp: EGO — ACTIVATED (bass hit, no glow)"""
    img = s08_past(28.4, 3.4, 3.5)
    UI.clear()
    img = img.convert("L").convert("RGBA")
    img.alpha_composite(Image.new("RGBA", img.size, (10, 14, 40, 150)))
    k = spring(u - .05, 16, 6)
    plate("EGO — ACTIVATED", Y_, k, 640, 62)
    sh = shake(u, .05, .3, 14)
    return cam(img, 1.08 - .03 * u, 360, 700, dx=sh[0], dy=sh[1])


def s10_what(t, u, T):
    """Dante's shocked face, then he scrambles up and sprints back to his goal"""
    if u < 1.6:
        img = face_bg(t, .3)
        ep6.face_closeup(img, dante(mouth="open", look=1), int(28 + 2 * u), 360, 1560, brows="worried")
        bars(1.0)
        sh = shake(u, 0, .25, 10)
        return cam(img, 1.04, 360, 820, dx=sh[0], dy=sh[1])
    v = u - 1.6
    img, c = world(0.0, 2.6, 420, 16.0)
    up = 1.0
    dz = 4.0 + 3.2 * ease_in_out(clamp((v - .4) / 2.0))
    sp = dante(pose="sit", mouth="open") if up < 1 else dante(view="back", pose="run", phase=t * 3.2)
    act = [(-1.2, dz, sp, 0, 1.6),
           (1.4, 8.0 + 1.2 * v, you(view="back", pose="run", phase=t * 2.6), 0, 1.6),
           (2.0, 8.3 + 1.2 * v + lead(t), "ball", .11, 0)]
    draw_actors(img, c, act)
    return cam(img, 1.0 + .03 * v, 360, 680)


def s11_chase(t, u, T):
    """Kai closes in, Dante back on his line — then Dante's close-up: 'predictable'"""
    if u >= 1.4:
        v = u - 1.4
        img = face_bg(t, .3)
        ep6.face_closeup(img, dante(mouth="smile", look=-1 if v < 1.2 else 0), int(28 + 1.5 * v), 360, 1560, brows="angry")
        bars(1.0)
        return cam(img, 1.02 + .02 * v, 360, 820)
    zg = 17.0 - .5 * u
    img, c = world(0.0, 3.5, 400, zg)
    dz = lerp(zg - 2.5, zg - .4, ease_out(clamp(u / 2.2)))
    kz = lerp(1.0, 5.0, ease_out(clamp(u / T)))             # Kai comes into frame from behind the camera
    act = [(0.0, dz, dante(view="back", pose="run", phase=t * 3) if u < 2.2 else dante(pose="ready"), 0, 1.6),
           (-2.2, 9.0, leo(view="back", pose="run", phase=t * 2.6, look=1), 0, 1.6),
           (0.45, 6.15 + lead(t, .7, .15, .3), "ball", .11, 0),
           (0.0, 6.0, you(view="back", pose="run", phase=t * 1.8), 0, 1.6)]
    if kz > 2.2:
        act.append((1.1, kz, kai(view="back", pose="run", phase=t * 3.2), 0, 1.6))
    draw_actors(img, c, act)
    if u > 2.2:
        tag_over(c, 0.0, dz, "BACK ON HIS LINE", R_)
    return cam(img, 1.0 + .03 * u, 360, 700)


def s12_leo(t, u, T):
    """Leo in the foreground, turned toward you, both arms up: 'I'm open!'; you ahead on the right with the ball"""
    img, c = world(-1.2, 1.9, 460, 16.0)
    lz = 3.8 + .5 * u
    hz = 7.6 + .5 * u
    act = [(0.1, 15.6, dante(pose="ready"), 0, 1.6),
           (0.9 + .45, hz + .3 + lead(t, .5, .05, .35), "ball", .11, 0),
           (0.9, hz, you(view="back", pose="run", phase=t * 2.4), 0, 1.6),
           (-2.3, lz, leo(view="back", pose="celebrate" if int(u * 2.5) % 2 else "run", phase=t * 2.6, look=1, mouth="open"), 0, 1.6)]
    draw_actors(img, c, act)
    sh = shake(u, 1.0, .3, 8)
    return cam(img, 1.03 + .03 * u, 360, 700, dx=sh[0], dy=sh[1])


def s13_goal(t, u, T):
    """over your shoulder: you look left at Leo… then only at the goal"""
    img, c = world(0.0, 2.3, 430, 12.0)
    look = -1 if u < 1.6 else 0
    act = [(0.0, 11.6, dante(pose="ready"), 0, 1.6),
           (-2.2, 8.0, leo(pose="celebrate", mouth="open"), 0, 1.6),
           (0.5, 2.85, "ball", .11, 0),
           (0.0, 2.6, you(view="back", pose="stand", look=look), 0, 1.6)]
    draw_actors(img, c, act)
    if u > 1.6:
        x, y = c.p(0.0, 12.0, 1.0)
        k = spring(u - 1.6, 12, 7)
        ui(lambda im, x=x, y=y, k=k: ImageDraw.Draw(im).ellipse(
            [x - 150 * k, y - 80 * k, x + 150 * k, y + 80 * k], outline=Y_, width=5) if k > .05 else None)
    z = 1.0 + (.12 * ease_in_out(clamp((u - 1.6) / 1.6)))
    return cam(img, z, 360, 520)


def s14_touch(t, u, T):
    """Leo, no words: close-up looking at you… then from behind him: he stops running, arms down, you go on alone"""
    if u < 1.2:
        img, c = world(-2.0, 1.6, 520, 16.0)
        sprite_at(img, c, you(view="back", pose="stand"), 0.6, 9.0, height_m=1.6)
        img = img.filter(ImageFilter.GaussianBlur(4))
        img.alpha_composite(Image.new("RGBA", img.size, (8, 10, 24, 90)))
        ep6.face_closeup(img, leo(mouth="flat" if u < .6 else "sad", look=1, gloves=True), int(28 + 1.5 * u), 360, 1600, brows="worried")
        bars(1.0)
        return cam(img, 1.02 + .02 * u, 360, 820)
    v = u - 1.2
    img, c = world(-0.4, 1.9, 450, 16.0)
    slow = clamp(v / .6)
    lz = 3.4 + .4 * (1 - (1 - slow) ** 2)
    hz = 8.6 + .9 * v
    act = [(0.1, 15.6, dante(pose="ready"), 0, 1.6),
           (1.35, hz + .3 + lead(t, .5, .05, .35), "ball", .11, 0),
           (0.9, hz, you(view="back", pose="run", phase=t * 2.4), 0, 1.6),
           (-1.5, lz, leo(view="back", pose="run" if slow < 1 else "stand", phase=t * 2.0 * (1 - slow), look=1), 0, 1.6)]
    draw_actors(img, c, act)
    return cam(img, 1.0 + .03 * v, 360, 700)


def s15_eyes(t, u, T):
    """extreme close-up on your eyes, letterboxed; the goal reflected as a tiny white frame"""
    img = face_bg(t, .5)
    ep6.face_closeup(img, you(mouth="flat"), 60, 360, 2500, brows="angry")
    bars(1.0)

    def f(im):
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 720, 330], fill=(6, 6, 10))
    ui(f)
    return cam(img, 1.0 + .04 * u, 360, 640)


GZ = 12.0                                         # goal line in the strike shots
SHOT = arc((0.5, 2.9, .1), (2.05, GZ - .05, 1.72), apex=0.9, curve=-1.5, n=80)   # curls out, then bends into the top corner
HIT = 1.6                                          # strike moment inside s16


def shot_a(t):
    """ball progress along SHOT: real speed off the boot, then slow motion as Dante takes off"""
    if t < 52.0 + HIT:
        return 0.0
    if t < 55.0:
        return .35 * clamp((t - 52.0 - HIT) / 1.4)
    return .35 + .51 * clamp((t - 55.0) / 3.6)


def place(img, c, sp, X, Z, Y, h=1.6, rot=0.0):
    """sprite scaled for depth, rotated about its own centre, centred at world point (X,Z,Y)"""
    s = h * c.k(Z) / 31.0
    im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.NEAREST)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.NEAREST)
    x, y = c.p(X, Z, Y)
    img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))


def dante_dive(img, c, f, Z=GZ - .4):
    """Dante on his line: set, then a full-stretch dive to his left (screen-right) across the shot's path"""
    if f <= 0:
        ground_shadow(img, c, -0.1, Z, .42)
        sprite_at(img, c, dante(pose="ready"), -0.1, Z, height_m=1.6)
        return
    e = ease_out(f)
    Xc, Yc = lerp(-0.1, 1.05, e), .55 + .36 * math.sin(e * math.pi * .5)
    ground_shadow(img, c, Xc, Z, .5)
    place(img, c, dante(pose="reach", mouth="open"), Xc, Z, Yc, rot=-58 * ease_out(min(1, f * 1.5)))


def curl_trace(img, c, a, span=1.0):
    """white streak along the path the ball has flown: shows the curl"""
    if a <= .01:
        return
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    n = 40
    a0 = max(0.0, a - span)
    pts = [c.p(*at(SHOT, lerp(a0, a, i / n))) for i in range(n + 1)]
    for i in range(n):
        f = i / n
        z = at(SHOT, lerp(a0, a, f))[1]
        w = max(2, int(.07 * c.k(z) * (.3 + .7 * f)))
        d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, int(40 + 160 * f)), width=w)
    img.alpha_composite(ov)


def strike_world(t, u, high=False):
    img, c = world(0.0, 3.4, 400, GZ) if high else world(0.0, 2.0, 450, GZ)
    a = shot_a(t)
    f = clamp((t - 55.4) / 3.2) if t >= 55.4 else 0.0
    dante_dive(img, c, f)
    return img, c, a


def s16_strike(t, u, T):
    """over your shoulder: back-lift, STRIKE (impact, shake), the ball curls away toward the top corner"""
    img, c, a = strike_world(t, u)
    pose = "stand" if u < HIT - .35 else ("kick" if u < HIT + .45 else "stand")
    if a <= 0:
        ball_at(img, c, 0.5, 2.9, .11)
    else:                                           # always farther than you: drawn BEFORE you, you hide it
        curl_trace(img, c, a)
        ball_at(img, c, *at(SHOT, a))
    ground_shadow(img, c, 0.0, 2.7, .42)
    sprite_at(img, c, you(view="back", pose=pose), 0.0, 2.7, height_m=1.6)
    x, y = c.p(0.5, 2.9, .1)
    impact_lines(img, x, y, HIT, u, 12)
    sh = shake(u, HIT, .35, 16)
    return cam(img, 1.0 + .03 * u, 360, 700, dx=sh[0], dy=sh[1])


def s17_dive(t, u, T):
    """same angle, camera pushed in on the goal: slow motion — the curler bends toward the corner, Dante flies across"""
    img, c, a = strike_world(t, u, high=True)
    curl_trace(img, c, a, span=1.0)
    ball_at(img, c, *at(SHOT, a))
    gx, gy = c.p(0.9, 8.0, 0.8)
    z = lerp(1.25, 1.4, ease_in_out(clamp(u / T)))
    return cam(img, z, gx, gy)


def s18_freeze(t, u, T):
    """freeze frame a hair before the ball meets Dante's glove"""
    img = s17_dive(58.99, 3.99, 4.0)
    UI.clear()
    g = img.convert("L").convert("RGBA")
    img = Image.blend(img, g, .55)
    img.alpha_composite(Image.new("RGBA", img.size, (10, 14, 40, 70)))
    plate("IS EGO ENOUGH TO WIN?", Y_, spring(u - .3, 13, 7), 980, 44)
    return img


def s19_black(t, u, T):
    img = Image.new("RGBA", (FW, FH), (4, 4, 8, 255))
    txt = "TO BE CONTINUED..."
    n = int(len(txt) * clamp((u - .5) / 1.0))

    def f(im):
        ImageDraw.Draw(im).text((360, 640), txt[:n], font=font(800, 46), fill=W_, anchor="mm")
    ui(f)
    return img


def mini(kind):
    bg, c = world(0.0, 2.3, 430, 12.0)
    if kind == "A":
        sprite_at(bg, c, dante(pose="sit"), -0.6, 11.0)
        ball_at(bg, c, 0.6, 9.0, .11)
        pretty_arc(bg, c, arc((0.5, 3.6, .1), (1.5, 12.0, 1.0), apex=.4), 1.0)
        sprite_at(bg, c, you(view="back", pose="run", phase=.2), 0.0, 3.0)
    else:
        sprite_at(bg, c, dante(pose="sit"), -0.6, 11.0)
        sprite_at(bg, c, leo(view="back", pose="run", phase=.3), -3.0, 7.0)
        pretty_arc(bg, c, arc((0.5, 3.6, .1), (-2.8, 7.4, .1), apex=0), 1.0, col=T_)
        sprite_at(bg, c, you(view="back", pose="stand"), 0.0, 3.0)
    return bg.crop((60, 300, 660, 1120)).resize((240, 328), Image.NEAREST).crop((0, 40, 240, 250))


def s20_vote(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    ui(lambda im: (ImageDraw.Draw(im).text((360, 318), "YOU CHOSE EGO.", font=font(800, 38), fill=Y_, anchor="mm"),
                   ImageDraw.Draw(im).text((360, 364), "NOW YOU MUST MAKE A DECISION.", font=font(700, 24), fill=W_, anchor="mm")))
    for i, (x, kind, title, col, s1, s2) in enumerate(((200, "A", "A — EGO", Y_, "BECOME THE MAIN WEAPON.", "PLAY FOR YOURSELF."),
                                                       (520, "B", "B — TRUST", T_, "BUILD A NEW CONNECTION", "WITH LEO."))):
        k = spring(u - i * .15, 13, 7)
        if k < .05:
            continue
        d = ImageDraw.Draw(img)
        w, h = 148 * k, 180 * k
        d.rounded_rectangle([x - w, 650 - h, x + w, 650 + h], 22, fill=NAVY, outline=col, width=6)
        if k > .7:
            img.alpha_composite(mini(kind), (x - 120, 490))
            ui(lambda im, x=x, title=title, col=col, s1=s1, s2=s2: (
                ImageDraw.Draw(im).text((x, 752), title, font=font(800, 36), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL),
                ImageDraw.Draw(im).text((x, 864), s1, font=font(800, 17), fill=col, anchor="mm"),
                ImageDraw.Draw(im).text((x, 888), s2, font=font(700, 17), fill=(220, 224, 240), anchor="mm")))
    word = "A" if int(u / 1.2) % 2 == 0 else "B"

    def box(im):
        d = ImageDraw.Draw(im)
        d.text((360, 924), "YOUR CHOICE DECIDES EP17.", font=font(800, 22), fill=W_, anchor="mm")
        d.rounded_rectangle([110, 948, 610, 1008], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
        d.text((142, 978), "COMMENT:  " + word + ("|" if int(t * 4) % 2 else ""), font=font(800, 28), fill=Y_, anchor="lm")
        d.text((360, 1036), "THIS TIME, YOU CONTROL THE STORY.", font=font(700, 19), fill=(200, 206, 230), anchor="mm")
    ui(box)
    return img


def s_outro(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    after = u > .9
    lab = ("SUBSCRIBED" if after else "SUBSCRIBE") if PLATFORM == "youtube" else ("FOLLOWING" if after else "+ FOLLOW")

    def f(im):
        d = ImageDraw.Draw(im)
        d.text((360, 470), "SEE YOU IN", font=font(800, 40), fill=W_, anchor="mm")
        d.text((360, 560), "PART 17", font=font(800, max(8, int(90 * min(1, spring(u, 13, 7))))), fill=Y_, anchor="mm", stroke_width=6, stroke_fill=OL)
        d.rounded_rectangle([200, 760, 520, 844], 20, fill=(60, 64, 90) if after else (234, 46, 72), outline=OL, width=4)
        d.text((360, 802), lab, font=font(800, 34), fill=W_, anchor="mm")
    ui(f)
    return img


SCENE_FNS = [s01_last, s02_dante, s03_free, s04_voice, s05_paths, s06_feint, s07_bite, s08_past, s09_ego, s10_what,
             s11_chase, s12_leo, s13_goal, s14_touch, s15_eyes, s16_strike, s17_dive, s18_freeze, s19_black, s20_vote]
SCENES = [(a, b - a, f) for (a, b, *_), f in zip(LINES, SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, s_outro)]
UI_SCENES = {s09_ego, s18_freeze, s19_black, s20_vote, s_outro}
NO_CLOCK = {s19_black, s20_vote, s_outro, s09_ego, s18_freeze, s15_eyes, s04_voice}


def scene_at(t):
    for i, (s0, T, fn) in enumerate(SCENES):
        if s0 <= t < s0 + T or i == len(SCENES) - 1:
            return i, fn, t - s0, T


_vp = os.path.join(HERE, "vo", "placed.json")
VOICE = {int(k): tuple(v) for k, v in __import__("json").load(open(_vp)).items()} if os.path.exists(_vp) else {}


def caption_at(img, t):
    hit = [li for li, (v0, v1) in VOICE.items() if v0 - .1 <= t < v1 + .3]      # a line stays up while it is being said
    for li, (s0, e0, text, keys, kc) in enumerate(LINES):
        if (hit and li == hit[-1]) or (not hit and s0 <= t < e0):
            break
    else:
        return
    if not text:
        return
    ch = [c.split() for c in text.split("/")]
    n = sum(len(c) for c in ch)
    v0, v1 = VOICE.get(li, (s0, e0 - .3))               # real voice span of this line, when the voice exists
    words, k = [], 0
    for c in ch:
        words.append([(w, v0 + (v1 - v0) * (k + j) / n) for j, w in enumerate(c)]); k += len(c)
    ci = 0
    for i, c in enumerate(words):
        if t >= c[0][1] - .05:
            ci = i
    ws = [(w, 0 if (li == 0 and ci == 0) else st, kc if w in keys else W_) for w, st in words[ci]]
    caption(img, ws, t, size=58, wrap=640)


def _render(t):
    i, fn, u, T = scene_at(t)
    UI.clear()
    img = fn(t, u, T).convert("RGB")
    if fn not in NO_CLOCK and t < PLAN_END:
        clock(None, t, u)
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


MULTI = {s08_past: [.15, .5, .85], s01_last: [.1, .45, .8], s03_free: [.3, .85], s05_paths: [.35, .85], s06_feint: [.3, .7], s07_bite: [.12, .25, .4, .75],
         s10_what: [.2, .85], s11_chase: [.2, .7], s13_goal: [.25, .8], s14_touch: [.25, .8], s16_strike: [.2, .4, .65],
         s17_dive: [.3, .75], s20_vote: [.8]}


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    for i, (s0, T, fn) in enumerate(SCENES):
        for f in MULTI.get(fn, [.6]):
            txt = LINES[i][2].replace(" / ", " ") if i < len(LINES) else "SEE YOU IN PART 17"
            picks.append((i + 1, s0 + T * f, txt or {8: "EGO — ACTIVATED", 13: "(LEO — SILENT REACTION)", 18: "TO BE CONTINUED..."}.get(i, "")))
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
        sheet.save(os.path.join(out, f"EP16_storyboard_{sh // per + 1}.png"))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "storyboard":
        storyboard(sys.argv[2])
    elif cmd == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for tt in sys.argv[3].split(","):
            frame_hd(float(tt)).save(os.path.join(sys.argv[2], f"f_{float(tt):05.1f}.png"))
