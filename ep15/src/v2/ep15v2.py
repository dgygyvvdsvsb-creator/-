"""EP15 'Long Pass' v2 — rebuilt on the APPROVED EP6 / style-demo engine (persp) with reference staging:
small sprites in perspective, bright pitch, over-the-shoulder decisions with yellow curved lines + small labels,
navy UI screens, two faces close-up, lower-third info bars. No rain, no glow/aura/eye-fire, no manga panels.
python3 ep15v2.py storyboard OUTDIR | frames OUTDIR t1,t2,...
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../../ep6/src"), os.path.join(HERE, "../../../ep5/src"),
                os.path.join(HERE, "../../../demo_style/src")]
from persp import *
from persp import ball_trail, pretty_arc
import ep6
from style import (person, Kit, hero, caption, banner, FW, FH, font, big, paste, draw_ball, flash, cam, shake, spring,
                   glow_ring, impact_lines, clamp, lerp, ease_out, ease_in_out, OL)
import demo
from PIL import Image, ImageDraw

EP = 15
W_, Y_, G_, R_, B_, T_ = (250, 250, 250), C_Y, C_G, C_R, C_B, (60, 210, 190)
GREY, BLK, ORANGE, PURPLE, GREEN = (128, 128, 140), (34, 34, 42), (250, 132, 30), (130, 70, 200), (40, 168, 74)
NAVY_CARD = (14, 20, 50)
PLATFORM = os.environ.get("PLATFORM", "tiktok")
FOLLOW = "SUBSCRIBE" if PLATFORM == "youtube" else "FOLLOW"

# ------------------------------------------------------------------ script: (start, end, chunks, key words, key colour)
LINES = [
    (0.0, 3.0, "YOU CHOSE / THE PASS. / FORTY METRES. / ONE KICK.", {"PASS.", "ONE"}, Y_),
    (3.0, 7.0, "TIME SLOWS. / YOU READ / THE WHOLE PITCH. / EVERY PLAYER / IS A PIECE.", {"SLOWS.", "PIECE."}, G_),
    (7.0, 10.6, "DANTE BLOCKS / THE SHORT BALL. / KAI GUARDS / HIS GOAL. / ONE LANE / IS OPEN.", {"BLOCKS", "GUARDS", "OPEN."}, Y_),
    (10.6, 11.8, "YOU HIT IT.", {"HIT"}, Y_),
    (11.8, 15.2, "OVER DANTE. / OVER THE / HALFWAY LINE. / FORTY METRES / THROUGH THE AIR.", {"OVER", "FORTY"}, Y_),
    (15.2, 17.8, "LEO KILLS IT / DEAD. / KAI RUSHES OUT.", {"DEAD.", "KAI"}, B_),
    (17.8, 21.0, "LEO CHIPS HIM. / GOAL! / ONE–ONE.", {"CHIPS", "GOAL!", "ONE–ONE."}, G_),
    (21.0, 24.8, "YOUR CARD: / SEVENTY-SEVEN… / EIGHTY-TWO. / LEO LOOKS BACK. / AND NODS.", {"EIGHTY-TWO.", "NODS."}, Y_),
    (24.8, 28.2, "HALF-TIME. / THE SWAP. / YOU GIVE LEO / YOUR GLOVES.", {"SWAP.", "GLOVES."}, B_),
    (28.2, 33.2, "THEN THE SCREEN / LIGHTS UP. / NEW RULE. / ONLY THE ONE WHO / SCORES THE WINNER / GOES THROUGH.", {"RULE.", "ONLY", "WINNER"}, R_),
    (33.2, 36.4, "SECOND HALF. / YOU'RE THE STRIKER. / DANTE MARKS YOU.", {"STRIKER.", "DANTE"}, Y_),
    (36.4, 40.2, "FIRST TOUCH… / HE KNOCKS YOU DOWN. / SECOND TOUCH… / DOWN AGAIN.", {"DOWN.", "AGAIN."}, R_),
    (40.2, 43.2, "AND LEO? / IN GOAL… / HE SAVES / EVERYTHING.", {"SAVES", "EVERYTHING."}, G_),
    (43.2, 46.6, "EIGHTY-NINTH MINUTE. / ONE–ONE. / A DRAW SENDS YOU / BOTH HOME.", {"EIGHTY-NINTH", "HOME."}, R_),
    (46.6, 50.2, "YOU READ IT / AGAIN. / YOU SEE THE GAP. / YOU SLIP PAST DANTE.", {"AGAIN.", "GAP.", "SLIP"}, G_),
    (50.2, 54.2, "ONLY KAI / IN FRONT. / AND TO YOUR LEFT… / LEO. HE LEFT HIS GOAL. / HE'S FREE.", {"KAI", "LEO.", "FREE."}, B_),
    (54.2, 58.4, "SHOOT, AND GO / THROUGH ALONE? / OR PASS, AND SEND / LEO THROUGH / INSTEAD OF YOU?", {"SHOOT,", "PASS,"}, Y_),
    (58.4, 61.0, "EGO OR TEAM? / COMMENT BELOW.", {"EGO", "TEAM?"}, Y_),
]
PLAN_END, TOTAL = 61.0, 64.0


# ------------------------------------------------------------------ cast (EP6 sprite family, numbers on the back only)
def leo(**kw):
    return person(Kit(GREEN, (245, 245, 250), GREEN, 9), skin="tan", hair="black", style="curly", **kw)


def dante(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 11), skin="tan", hair="black", style="short", **kw)


def kai(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 1), skin="light", hair="blond", style="spiky", **{"gloves": True, **kw})


def mate(n, **kw):
    return person(Kit(GREEN, (245, 245, 250), GREEN, n), skin={4: "brown", 6: "light", 7: "dark"}.get(n, "tan"),
                  hair="dark", style="short", **kw)


def opp(n, **kw):
    return person(Kit(GREY, BLK, GREY, n), skin={5: "dark", 8: "light"}.get(n, "tan"), hair="black", style="short", **kw)


def leo_gk(**kw):
    return person(Kit(GREEN, (245, 245, 250), GREEN, 9), skin="tan", hair="black", style="curly", **{"gloves": True, **kw})


# ------------------------------------------------------------------ overlay helpers (drawn on the crisp UI layer)
UI = []


def ui(fn):
    UI.append(fn)


def label(x, y, text, col):
    def f(im):
        d = ImageDraw.Draw(im)
        fo = font(800, 22)
        w = d.textlength(text, font=fo)
        d.rounded_rectangle([x - w / 2 - 12, y - 18, x + w / 2 + 12, y + 18], 10, fill=(14, 18, 40), outline=col, width=3)
        d.text((x, y), text, font=fo, fill=col, anchor="mm")
    ui(f)


def lower(title, sub, k=1.0):
    ui(lambda im: ep6._lower_third_raw(im, title, sub, k))


def big_word(text, col, y=640, k=1.0, size=96):
    def f(im):
        if k <= .02:
            return
        d = ImageDraw.Draw(im)
        d.text((FW / 2, y), text, font=font(800, int(size * min(1.0, k))), fill=col, anchor="mm", stroke_width=6, stroke_fill=OL)
    ui(f)


# ------------------------------------------------------------------ sets
def over_shoulder(t, hero_sp, X_d=1.2, Z_d=9.5, dante_sp=None, leo_xz=(-6.5, 22), leo_sp=None, kai_xz=(0.3, 40.5),
                  kai_sp=None, Zg=42, mates=True):
    """reference signature: our player's back big at the bottom, the pitch ahead receding to the goal + crowd"""
    c = Cam(camX=0.0, camH=2.3, hor=430)
    img = backdrop(430, stadium=True)
    pitch_persp(img, c, Zgoal=Zg)
    goal3d(img, c, Zg)
    actors = []
    if kai_xz:
        actors.append((kai_xz[0], kai_xz[1], kai_sp or kai(pose="ready")))
    if mates:
        actors += [(4.5, 26, mate(4, view="back", pose="stand")), (-3.0, 31, opp(5, pose="stand"))]
    if leo_xz:
        actors.append((leo_xz[0], leo_xz[1], leo_sp or leo(pose="run", phase=t * 2.4)))
    if X_d is not None:
        actors.append((X_d, Z_d, dante_sp or dante(pose="ready")))
    for X, Z, sp in sorted(actors, key=lambda a: -a[1]):
        ground_shadow(img, c, X, Z, .42)
        sprite_at(img, c, sp, X, Z, height_m=1.6)
    return img, c


def draw_hero_back(img, c, sp, X=0.0, Z=2.6):
    sprite_at(img, c, sp, X, Z, height_m=1.6)


LONG = arc((0.35, 3.2, 0.1), (-6.3, 21.6, 0.5), apex=3.0)
SHORT = arc((0.35, 3.2, 0.1), (1.0, 9.0, 0.3), apex=0.2)
TO_GOAL = arc((0.35, 3.2, 0.1), (0.3, 40.0, 0.6), apex=0.6)


def score_bar(sl, sr, minute, k=1.0):
    lower(f"{minute} · YOU {sl}–{sr} BLOCK D", "SELECTION MATCH", k)


def top_board(t, marks=(), arrows=(), title=None):
    """top-down tactical pitch on navy (reference 'map' screens)"""
    img = ep6.navy_bg()
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 90, 330, 630, 1130
    for i, y in enumerate(range(y0, y1, 50)):
        d.rectangle([x0, y, x1, min(y1, y + 50)], fill=(42, 150, 72) if i % 2 else (36, 132, 60))
    d.rectangle([x0, y0, x1, y1], outline=(250, 250, 250), width=4)
    my = (y0 + y1) / 2
    d.line([(x0, my), (x1, my)], fill=(250, 250, 250), width=4)
    d.ellipse([FW / 2 - 70, my - 70, FW / 2 + 70, my + 70], outline=(250, 250, 250), width=4)
    for yy, sg in ((y0, 1), (y1, -1)):
        d.rectangle(sorted([FW / 2 - 140, FW / 2 + 140]) and [FW / 2 - 140, min(yy, yy + sg * 120), FW / 2 + 140, max(yy, yy + sg * 120)],
                    outline=(250, 250, 250), width=4)
        d.rectangle([FW / 2 - 60, min(yy, yy + sg * 45), FW / 2 + 60, max(yy, yy + sg * 45)], outline=(250, 250, 250), width=4)
        d.rectangle([FW / 2 - 50, min(yy, yy - sg * 14), FW / 2 + 50, max(yy, yy - sg * 14)], fill=(250, 250, 250))
    for (a, b, col, k) in arrows:
        if k <= 0:
            continue
        pts = [(lerp(a[0], b[0], s), lerp(a[1], b[1], s) - 120 * math.sin(math.pi * s) * (1 if col == Y_ else 0))
               for s in [i / 30 * clamp(k) for i in range(31)]]
        if col == Y_:
            d.line(pts, fill=OL, width=12); d.line(pts, fill=col, width=7)
        else:
            for i in range(0, len(pts) - 1, 2):
                d.line([pts[i], pts[i + 1]], fill=col, width=7)
    for (x, y, sp, col, lab, k) in marks:
        if k <= 0:
            continue
        if col:
            d.ellipse([x - 34, y - 14, x + 34, y + 14], outline=col, width=5)
        s = big(sp, 3)
        img.alpha_composite(s, (int(x - s.width / 2), int(y - s.height + 6)))
        d = ImageDraw.Draw(img)
        if lab:
            label(x, y + 40, lab, col or W_)
    return img


def navy_card(img, x0, y0, x1, y1, col, k=1.0):
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * k / 2, (y1 - y0) * k / 2
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], 22, fill=NAVY_CARD, outline=col, width=6)
    return d


# ------------------------------------------------------------------ scenes f(t, u, T) ; u = seconds into the scene
def s01_hook(t, u, T):
    """frame 0 = the most dramatic moment: the long ball already curving to Leo; then the swing builds"""
    img, c = over_shoulder(t, None)
    pretty_arc(img, c, LONG, clamp(.45 + u / 2.4))
    ring_on_grass(img, c, -6.5, 22, .9)
    ball_at(img, c, 0.35, 3.2, 0.11)
    draw_hero_back(img, c, hero(view="back", pose="kick", phase=lerp(.25, .45, clamp(u / T)), gloves=True))
    x, y = c.p(-6.5, 22, 2.4); label(x + 20, y - 30, "LEO", Y_)
    score_bar(0, 1, "44'")
    return cam(img, 1.0 + .04 * u / T, FW / 2, 900)


def s02_read(t, u, T):
    """time slows: top-down board, every player becomes a piece and gets ringed one by one"""
    k = lambda a: clamp((u - a) / .35)
    marks = [(FW / 2 + 20, 1080, hero(gloves=True), Y_, "YOU", k(.2)),
             (FW / 2 + 60, 930, dante(), R_, "DANTE 84", k(.9)),
             (FW / 2 - 10, 420, kai(), R_, "KAI 79", k(1.6)),
             (190, 640, leo(), Y_, "LEO", k(2.3)),
             (520, 700, mate(4), None, None, 1.0), (300, 560, opp(5), None, None, 1.0), (560, 520, opp(8), None, None, 1.0)]
    img = top_board(t, marks)
    return img


def s03_lanes(t, u, T):
    img, c = over_shoulder(t, None)
    a1, a2, a3 = clamp(u / .7), clamp((u - 1.1) / .7), clamp((u - 2.2) / .8)
    if a1 > 0:
        dotted_path(img, c, SHORT, a1, col=(230, 60, 60)); ring_on_grass(img, c, 1.2, 9.5, .9, col=(230, 60, 60))
        if a1 >= 1:
            x, y = c.p(1.2, 9.5, 2.3); label(x + 100, y - 10, "BLOCKED", R_)
    if a2 > 0:
        dotted_path(img, c, TO_GOAL, a2, col=(230, 60, 60)); ring_on_grass(img, c, 0.3, 40.5, .8, col=(230, 60, 60))
        if a2 >= 1:
            x, y = c.p(0.3, 40.5, 2.4); label(x + 70, y - 20, "KAI", R_)
    if a3 > 0:
        pretty_arc(img, c, LONG, a3); ring_on_grass(img, c, -6.5, 22, .9)
        if a3 >= 1:
            x, y = c.p(-6.5, 22, 2.4); label(x + 20, y - 30, "LEO · FREE", Y_)
    ball_at(img, c, 0.35, 3.2, 0.11)
    draw_hero_back(img, c, hero(view="back", pose="stand", gloves=True))
    lower("ONE LANE", "40 M · OVER DANTE", spring(u - 2.6, 13, 7))
    return cam(img, 1.0 + .05 * u / T, FW / 2, 900)


def s04_hit(t, u, T):
    hit = .25
    img, c = over_shoulder(t, None)
    kp = lerp(.35, .62, clamp(u / hit)) if u < hit else lerp(.62, .95, clamp((u - hit) / .5))
    a = .1 + clamp((u - hit) / (T - hit)) * .25
    if u < hit:
        ball_at(img, c, 0.35, 3.2, 0.11)
    else:
        pretty_arc(img, c, LONG, .02 + a)
        ball_trail(img, c, LONG, a, .08)
        ball_at(img, c, *at(LONG, a))
    draw_hero_back(img, c, hero(view="back", pose="kick", phase=kp, gloves=True))
    if hit <= u < hit + .35:
        bx, by = c.p(0.35, 3.2, 0.3)
        glow_ring(img, bx, by, 40 + 260 * (u - hit) / .35, .9 * (1 - (u - hit) / .35), (255, 255, 210))
        impact_lines(img, bx, by, T + hit, t, 12)
    dx, dy = shake(t, T + hit, .2, 8)
    return cam(img, 1.25 - .2 * clamp(u / T), FW / 2 + 20, 1000, dx, dy)


def s05_flight(t, u, T):
    if u < 1.5:                                     # Dante jumps — the ball goes well over his hands
        img, c = over_shoulder(t, None, dante_sp=dante(pose="spread" if .2 < u < 1.1 else "ready", mouth="open"))
        a = .3 + .45 * clamp(u / 1.5)
        pretty_arc(img, c, LONG, a)
        ball_trail(img, c, LONG, a, .08)
        ball_at(img, c, *at(LONG, a))
        draw_hero_back(img, c, hero(view="back", pose="kick", phase=.95, gloves=True))
        return img
    v = u - 1.5                                     # elevated broadcast wide: the ball high over the halfway line
    c = Cam(camX=0.0, camH=5.5, hor=400)
    img = backdrop(400, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=24)
    path = arc((-3, 9, 0.1), (6, 34, 0.5), apex=7)
    a = .3 + .65 * clamp(v / (T - 1.5))
    pretty_arc(img, c, path, a)
    for X, Z, sp in ((-2.0, 13, dante(view="back", pose="stand")), (3.0, 19, mate(4, view="back", pose="run", phase=t * 2)),
                     (6.0, 32, leo(view="back", pose="run", phase=t * 2.4)), (-3.0, 25, opp(5, view="back", pose="run", phase=t * 2))):
        ground_shadow(img, c, X, Z, .35); sprite_at(img, c, sp, X, Z, height_m=1.6)
    ball_trail(img, c, path, a, .1)
    ball_at(img, c, *at(path, a))
    lower("40 METRES", "THE LONG BALL", spring(v - .3, 13, 7))
    return img


def s06_control(t, u, T):
    """behind Leo: the ball drops on his boot and dies; Kai comes off his line"""
    c = Cam(camX=0.0, camH=1.6, hor=470)
    img = backdrop(470, stadium=True)
    pitch_persp(img, c, Zgoal=22)
    goal3d(img, c, 22)
    hit = .9
    kz = lerp(21.0, 15.0, ease_in_out(clamp((u - hit) / 1.4)))
    ground_shadow(img, c, -1.6, kz, .4)
    sprite_at(img, c, kai(pose="run" if u > hit else "ready", phase=t * 2.6), -1.6, kz, height_m=1.6)
    ground_shadow(img, c, 0.0, 6.0, .5)
    sprite_at(img, c, leo(view="back", pose="kick" if u < hit + .25 else "stand", phase=.3), 0.0, 6.0, height_m=1.6)
    drop = arc((-4.0, 1.0, 6.0), (0.25, 5.9, 0.6), apex=0.0)
    if u < hit:
        a = clamp(u / hit) ** 1.3
        ball_trail(img, c, drop, a, .15)
        ball_at(img, c, *at(drop, a), shadow_=False)
    else:
        v = clamp((u - hit) / .3)
        ball_at(img, c, 0.3, 6.1, lerp(.6, .11, v * v))
        bx, by = c.p(0.25, 5.9, 0.6)
        if u < hit + .35:
            glow_ring(img, bx, by, 40 + 200 * (u - hit) / .35, .9 * (1 - (u - hit) / .35), (255, 255, 210))
    if u > hit + .6:
        x, y = c.p(-1.6, kz, 2.3); label(x, y - 24, "KAI", R_)
    lower("LEO · #9", "FIRST TOUCH: DEAD", spring(u - hit - .2, 13, 7))
    dx, dy = shake(t, T + hit, .2, 6)
    return cam(img, 1.0 + .08 * clamp(u / T), FW / 2, 880, dx, dy)


def s07_chip(t, u, T):
    if u < 2.1:
        c = Cam(camX=0.0, camH=1.8, hor=470)
        img = backdrop(470, stadium=True)
        pitch_persp(img, c, Zgoal=16)
        goal3d(img, c, 16)
        chip_t = .5
        if u < chip_t + .1:
            ground_shadow(img, c, -0.6, 12.5, .45); sprite_at(img, c, kai(pose="ready"), -0.6, 12.5, height_m=1.6)
        else:
            keeper_world(img, c, -0.6, 12.5, -1, clamp((u - chip_t - .1) / 1.2) * .6, sprite=None if False else kai(pose="reach", mouth="open"))
        path = arc((0.3, 6.1, 0.1), (0.6, 16.4, 1.4), apex=3.4)
        if u < chip_t:
            ball_at(img, c, 0.3, 6.1, 0.11)
        else:
            a = clamp((u - chip_t) / 1.0)
            pretty_arc(img, c, path, a)
            ball_trail(img, c, path, a, .12)
            ball_at(img, c, *at(path, a))
        sprite_at(img, c, leo(view="back", pose="kick" if u < chip_t + .3 else "stand", phase=clamp(u / chip_t) * .6), 0.0, 5.2, height_m=1.6)
        if u > chip_t + 1.0:
            bx, by = c.p(0.6, 16.4, 1.4)
            glow_ring(img, bx, by, 60 + 200 * clamp((u - chip_t - 1.0) / .4), .8 * (1 - clamp((u - chip_t - 1.0) / .4)), (255, 255, 210))
            big_word("GOAL!", G_, 700, spring(u - chip_t - 1.0, 13, 7))
        return img
    v = u - 2.1                                      # score panel
    img = ep6.navy_bg()
    ui(lambda im: ep6._scoreboard_raw(im, 520, "YOU", "D", 1, 1, "44:59", spring(v, 13, 7), "L", t))
    return img


def s08_card(t, u, T):
    if u < 2.0:
        img = ep6.navy_bg()
        k = spring(u, 13, 7)
        d = navy_card(img, 170, 330, 550, 1010, Y_, k)
        if k > .7:
            paste(img, hero(gloves=True, mouth="smile"), 9, FW / 2, 820)
            n = int(round(lerp(77, 82, clamp((u - .5) / .9))))
            ui(lambda im, n=n: ImageDraw.Draw(im).text((FW / 2, 900), str(n), font=font(800, 110), fill=Y_ if n == 82 else W_,
                                                     anchor="mm", stroke_width=5, stroke_fill=OL))
            ui(lambda im: ImageDraw.Draw(im).text((FW / 2, 980), "GK · AGE 15", font=font(700, 24), fill=(200, 205, 225), anchor="mm"))
            if u > 1.3:
                label(FW / 2, 400, "ASSIST  +5", G_)
        return img
    v = u - 2.0                                      # two faces side by side; Leo nods
    c = Cam(camX=0.0, camH=1.6, hor=520)
    img = backdrop(520, stadium=True)
    pitch_persp(img, c, Zgoal=None)
    nod = 12 * max(0, math.sin(clamp((v - .7) / .6) * math.pi * 2))
    ep6.face_closeup(img, hero(mouth="smile", gloves=True), scale=18, cx=190, by=1380)
    ep6.face_closeup(img, leo(mouth="flat"), scale=18, cx=530, by=1380 + nod)
    return img


def s09_swap(t, u, T):
    if u < 1.1:                                      # half-time whistle: score bar
        img = ep6.navy_bg()
        ui(lambda im: ep6._scoreboard_raw(im, 520, "YOU", "D", 1, 1, "HALF-TIME", spring(u, 13, 7), None, t))
        return img
    v = u - 1.1                                      # straight frontal mid shot: the gloves go from your hands to Leo's
    c = Cam(camX=0.0, camH=1.5, hor=500)
    img = backdrop(500, stadium=True)
    pitch_persp(img, c, Zgoal=None)
    k = ease_in_out(clamp((v - .4) / 1.2))
    for X, sp in ((-0.75, hero(mouth="flat", gloves=k < .5)), (0.75, leo_gk(mouth="smile") if k >= .5 else leo(mouth="flat"))):
        ground_shadow(img, c, X, 4.2, .45); sprite_at(img, c, sp, X, 4.2, height_m=1.6)
    if 0 < k < 1:
        x, y = c.p(lerp(-0.45, 0.45, k), 4.15, 0.85 + .2 * math.sin(k * math.pi))
        d = ImageDraw.Draw(img)
        for ox in (-22, 10):
            d.rounded_rectangle([x + ox, y - 16, x + ox + 26, y + 18], 6, fill=ORANGE, outline=OL, width=3)
    lower("HALF-TIME", "THE SWAP · LEO IN GOAL", spring(v - .2, 13, 7))
    return cam(img, 1.0 + .05 * clamp(v / 2), FW / 2, 900)


def s10_rule(t, u, T):
    """navy: a stadium screen lights up with the new rule"""
    img = ep6.navy_bg()
    k = spring(u - .3, 13, 7)
    d = navy_card(img, 80, 380, 640, 1060, R_, k)
    if k > .7:
        def f(im):
            dd = ImageDraw.Draw(im)
            dd.text((FW / 2, 470), "NEW RULE", font=font(800, 64), fill=R_, anchor="mm", stroke_width=4, stroke_fill=OL)
            dd.line([(150, 530), (570, 530)], fill=(80, 90, 130), width=3)
            for i, (s, col) in enumerate((("ONLY THE PLAYER WHO", W_), ("SCORES THE WINNER", Y_), ("GOES THROUGH", W_))):
                if u > 1.4 + i * .5:
                    dd.text((FW / 2, 610 + i * 70), s, font=font(800, 40), fill=col, anchor="mm")
            if u > 3.4:
                dd.rounded_rectangle([150, 880, 570, 960], 16, fill=(60, 14, 20), outline=R_, width=4)
                dd.text((FW / 2, 920), "THE OTHER GOES HOME", font=font(800, 30), fill=R_, anchor="mm")
        ui(f)
    return img


def s11_vs(t, u, T):
    img = ep6.navy_bg()
    for i, (x, sp, col, name, sub) in enumerate(((190, hero(mouth="flat"), G_, "YOU", "STRIKER · 82"),
                                                 (530, dante(mouth="flat"), R_, "DANTE", "THE BULL · 84"))):
        k = spring(u - .15 - i * .25, 13, 7)
        if k < .05:
            continue
        navy_card(img, x - 150, 420, x + 150, 980, col, k)
        if k > .7:
            paste(img, sp, 9, x, 860)
            ui(lambda im, x=x, name=name, col=col, sub=sub: (ImageDraw.Draw(im).text((x, 910), name, font=font(800, 44), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL),
                                                         ImageDraw.Draw(im).text((x, 955), sub, font=font(700, 22), fill=(220, 224, 240), anchor="mm")))
    if u > .8:
        big_word("VS", Y_, 700, spring(u - .8, 13, 7), 80)
    return img


def s12_duels(t, u, T):
    """broadcast mid shot, twice: you take a touch, Dante goes through you, you're on the grass"""
    v = u % (T / 2)
    rep = int(u // (T / 2))
    c = Cam(camX=0.0, camH=2.6, hor=440)
    img = backdrop(440, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=14)
    hit = .8
    hx = lerp(-1.4, 0.0, clamp(v / hit))
    if v < hit:
        ground_shadow(img, c, hx, 8.0, .42)
        sprite_at(img, c, hero(view="side", pose="run", phase=t * 2.6, flip=False), hx, 8.0, height_m=1.6) if False else \
            sprite_at(img, c, hero(pose="run", phase=t * 2.6), hx, 8.0, height_m=1.6)
        ball_at(img, c, hx + 0.5, 7.8, 0.11)
        dxx = lerp(2.2, 0.6, clamp(v / hit))
        ground_shadow(img, c, dxx, 8.3, .45)
        sprite_at(img, c, dante(pose="run", phase=t * 2.6, mouth="open"), dxx, 8.3, height_m=1.65)
    else:
        w = clamp((v - hit) / .4)
        ground_shadow(img, c, 0.1, 8.0, .6)
        sprite_at(img, c, hero(pose="lying" if w > .5 else "hurt", mouth="open"), 0.1, 8.0, height_m=1.6)
        ground_shadow(img, c, 1.0 + 1.2 * w, 8.4, .45)
        sprite_at(img, c, dante(pose="run", phase=t * 2.6), 1.0 + 1.2 * w, 8.4, height_m=1.65)
        ball_at(img, c, 1.6 + 2.5 * w, 8.3, 0.11)
        bx, by = c.p(0.2, 8.0, 0.8)
        if v - hit < .3:
            impact_lines(img, bx, by, T + rep * T / 2 + hit, t, 10)
        if rep == 1:
            big_word("x2", R_, 420, spring(v - hit - .1, 13, 7), 110)
    dx, dy = shake(t, T + rep * T / 2 + hit, .2, 8)
    return cam(img, 1.08, FW / 2, 900, dx, dy)


def s13_saves(t, u, T):
    """Leo in goal, two saves (reference keeper dive)"""
    v = u % (T / 2)
    rep = int(u // (T / 2))
    side = -1 if rep == 0 else 1
    c = Cam(camX=0.0, camH=2.6, hor=440)
    img = backdrop(440, stadium=True)
    pitch_persp(img, c, Zgoal=16)
    goal3d(img, c, 16)
    phase = clamp((v - .25) / 1.2)
    keeper_world(img, c, 0.0, 15.6, side, phase, sprite=leo_gk(pose="ready") if phase < .12 else
                 (leo_gk(pose="reach", mouth="open") if phase < .68 else (leo_gk(pose="catch", mouth="smile"))))
    shot = arc((1.9, 6.6, 0.1), (side * 1.5, 15.5, 0.9), apex=0.3)
    a = clamp((v - .1) / .45)
    if a < 1:
        ball_trail(img, c, shot, a, .15); ball_at(img, c, *at(shot, a))
    sprite_at(img, c, dante(view="back", pose="kick", phase=clamp(v / .2)), 1.7, 6.0, height_m=1.6)
    lower("LEO · IN GOAL", f"{rep + 1} SAVE{'S' if rep else ''}", spring(v - .8, 13, 7))
    return img


def s14_89(t, u, T):
    img = ep6.navy_bg()
    ui(lambda im: ep6._scoreboard_raw(im, 460, "YOU", "D", 1, 1, "89'", spring(u, 13, 7), None, t))
    if u > 1.6:
        def f(im):
            d = ImageDraw.Draw(im)
            k = spring(u - 1.6, 13, 7)
            w = 260 * min(1, k)
            d.rounded_rectangle([FW / 2 - w, 760, FW / 2 + w, 850], 18, fill=(60, 14, 20), outline=R_, width=5)
            if k > .7:
                d.text((FW / 2, 805), "DRAW = BOTH GO HOME", font=font(800, 36), fill=R_, anchor="mm")
        ui(f)
    return img


def s15_slip(t, u, T):
    if u < 1.4:                                      # the read: top-down, a yellow arrow between Dante's legs
        marks = [(FW / 2, 1000, hero(), Y_, "YOU", 1.0), (FW / 2, 860, dante(), R_, "DANTE", 1.0),
                 (FW / 2 - 10, 420, kai(), None, None, 1.0)]
        return top_board(t, marks, arrows=[((FW / 2 - 6, 980), (FW / 2 + 40, 720), Y_, clamp(u / .8))])
    v = u - 1.4                                      # over the shoulder: the nutmeg
    nut = .7
    dz = 6.0
    hz = lerp(2.6, 7.5, clamp((v - nut) / 1.2)) if v > nut else 2.6
    img, c = over_shoulder(t, None, X_d=0.0, Z_d=dz, dante_sp=dante(pose="spread" if v < nut + .3 else "ready", mouth="open"),
                           leo_xz=None, kai_xz=(0.3, 40.5))
    bpath = arc((0.2, 3.2, 0.1), (0.1, 8.5, 0.1), apex=0.0)
    a = clamp((v - .2) / 1.0)
    hxx = -1.1 * clamp((v - nut + .3) / .5)
    ball_at(img, c, *at(bpath, a)) if a < 1 else ball_at(img, c, hxx + 0.3, hz + .6, 0.11)
    if v > nut:
        x, y = c.p(0.0, dz, 0.2); glow_ring(img, x, y, 30 + 160 * clamp((v - nut) / .4), .8 * (1 - clamp((v - nut) / .4)), (255, 255, 210))
    sprite_at(img, c, hero(view="back", pose="run", phase=t * 2.6), -1.1 * clamp((v - nut + .3) / .5), hz, height_m=1.6)
    return img


def s16_free(t, u, T):
    """only Kai in front; Leo has left his goal and comes up on your left, free"""
    lz = lerp(-8.0, 14.0, clamp(u / T))
    img, c = over_shoulder(t, None, X_d=None, leo_xz=None, kai_xz=(0.0, lerp(40.0, 34.0, clamp(u / T))),
                           kai_sp=kai(pose="run", phase=t * 2.4), Zg=42, mates=False)
    ring_on_grass(img, c, 0.0, lerp(40.0, 34.0, clamp(u / T)), .9, col=(230, 60, 60))
    if lz > 3.5:
        ground_shadow(img, c, -3.0, lz, .4)
        sprite_at(img, c, leo_gk(view="back", pose="run", phase=t * 2.6, look=1), -3.0, lz, height_m=1.6)
        if u > 2.3:
            x, y = c.p(-3.0, lz, 2.4); label(x, y - 24, "LEO · FREE", Y_)
    ball_at(img, c, 0.4, 3.2, 0.11)
    sprite_at(img, c, hero(view="back", pose="run", phase=t * 2.6, look=-1 if 1.6 < u < 2.8 else 0), 0.0, 2.6, height_m=1.6)
    lower("89'", "1–1 · ONLY THE KEEPER", spring(u - .3, 13, 7))
    return img


def s17_choice(t, u, T):
    """reference decision frame: two yellow lines from the ball, SHOOT and PASS"""
    img, c = over_shoulder(t, None, X_d=None, leo_xz=(-3.0, 14.0), leo_sp=leo_gk(view="back", pose="stand", look=1),
                           kai_xz=(0.0, 34.0), kai_sp=kai(pose="ready"), Zg=42, mates=False)
    shoot = arc((0.4, 3.2, 0.1), (1.6, 41.8, 1.2), apex=0.8)
    pas = arc((0.4, 3.2, 0.1), (-2.8, 13.8, 0.1), apex=0.3)
    a1, a2 = clamp(u / .8), clamp((u - 1.6) / .8)
    if a1 > 0:
        pretty_arc(img, c, shoot, a1)
        if a1 >= 1:
            x, y = c.p(1.6, 41.8, 2.6); label(x + 30, y - 20, "SHOOT", Y_)
    if a2 > 0:
        pretty_arc(img, c, pas, a2, col=T_)
        if a2 >= 1:
            x, y = c.p(-3.0, 14.0, 2.4); label(x + 20, y - 30, "PASS · LEO", T_)
    ring_on_grass(img, c, 0.0, 34.0, .9, col=(230, 60, 60))
    ball_at(img, c, 0.4, 3.2, 0.11)
    sprite_at(img, c, hero(view="back", pose="stand"), 0.0, 2.6, height_m=1.6)
    return img


def _pic(kind):
    pic = Image.new("RGBA", (240, 210), (0, 0, 0, 0))
    c = Cam(camX=0.0, camH=2.0, hor=60)
    sub = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    bg = backdrop(430, stadium=True)
    cc = Cam(camX=0.0, camH=2.3, hor=430)
    pitch_persp(bg, cc, Zgoal=20); goal3d(bg, cc, 20)
    sprite_at(bg, cc, kai(pose="ready"), 0.0, 17.0, height_m=1.6)
    if kind == "EGO":
        pretty_arc(bg, cc, arc((0.3, 4.0, 0.1), (1.6, 19.8, 1.2), apex=0.6), 1.0)
    else:
        sprite_at(bg, cc, leo_gk(view="back", pose="run", phase=.3), -3.2, 10.0, height_m=1.6)
        pretty_arc(bg, cc, arc((0.3, 4.0, 0.1), (-3.0, 9.8, 0.1), apex=0.3), 1.0, col=T_)
    sprite_at(bg, cc, hero(view="back", pose="stand"), 0.0, 3.4, height_m=1.6)
    crop = bg.crop((60, 300, 660, 1120)).resize((240, 328), Image.NEAREST).crop((0, 40, 240, 250))
    pic.alpha_composite(crop)
    return pic


def s18_vote(t, u, T):
    img = ep6.navy_bg()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 330, 630, 396], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
    word = "EGO" if int(u / 1.2) % 2 == 0 else "TEAM"
    n = int(len(word) * clamp((u % 1.2) / 0.6))
    ui(lambda im: ImageDraw.Draw(im).text((122, 363), word[:n] + ("|" if int(t * 4) % 2 else ""), font=font(800, 30), fill=Y_, anchor="lm"))
    for i, (x, lab, col, sub1, sub2) in enumerate(((200, "EGO", Y_, "SHOOT · KAI CLOSES THE ANGLE", "YOU STAY · LEO GOES HOME"),
                                                   (520, "TEAM", T_, "PASS · OPEN GOAL", "LEO STAYS · YOU GO HOME"))):
        k = spring(u - i * .12, 13, 7)
        if k < .05:
            continue
        navy_card(img, x - 148, 470, x + 148, 830, col, k)
        if k > .7:
            img.alpha_composite(_pic(lab), (x - 120, 490))
            ui(lambda im, x=x, lab=lab, col=col, s1=sub1, s2=sub2: (
                ImageDraw.Draw(im).text((x, 750), lab, font=font(800, 52), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL),
                ImageDraw.Draw(im).text((x, 862), s1, font=font(700, 16), fill=(220, 224, 240), anchor="mm"),
                ImageDraw.Draw(im).text((x, 886), s2, font=font(800, 16), fill=col, anchor="mm")))
    return img


def s_outro(t, u, T):
    img = ep6.navy_bg()
    big_word("PART 16", Y_, 560, spring(u, 13, 7), 90)
    tap = .9
    after = u > tap
    lab = ("SUBSCRIBED" if after else "SUBSCRIBE") if PLATFORM == "youtube" else ("FOLLOWING" if after else "+ FOLLOW")

    def f(im):
        dd = ImageDraw.Draw(im)
        dd.text((FW / 2, 470), "SEE YOU IN", font=font(800, 40), fill=W_, anchor="mm")
        dd.rounded_rectangle([200, 760, 520, 844], 20, fill=(60, 64, 90) if after else (234, 46, 72), outline=OL, width=4)
        dd.text((FW / 2, 802), lab, font=font(800, 34), fill=W_, anchor="mm")
    ui(f)
    if after and u < tap + .5:
        glow_ring(img, FW / 2, 802, 60 + 260 * (u - tap), .8 * (1 - (u - tap) / .5), Y_)
    return img


SCENE_FNS = [s01_hook, s02_read, s03_lanes, s04_hit, s05_flight, s06_control, s07_chip, s08_card, s09_swap, s10_rule,
             s11_vs, s12_duels, s13_saves, s14_89, s15_slip, s16_free, s17_choice, s18_vote]
SCENES = [(a, b - a, f) for (a, b, *_), f in zip(LINES, SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, s_outro)]
UI_SCENES = {s02_read, s08_card, s10_rule, s11_vs, s14_89, s18_vote, s_outro}


def scene_at(t):
    for i, (s0, T, fn) in enumerate(SCENES):
        if s0 <= t < s0 + T or i == len(SCENES) - 1:
            return i, fn, t - s0, T


# ------------------------------------------------------------------ captions (karaoke: chunk per ~1 s)
def caption_at(img, t):
    for li, (s0, e0, text, keys, kc) in enumerate(LINES):
        if s0 <= t < e0:
            break
    else:
        return
    ch = [c.split() for c in text.split("/")]
    n = sum(len(c) for c in ch)
    words, k = [], 0
    for c in ch:
        words.append([(w, s0 + (e0 - s0 - .3) * (k + j) / n) for j, w in enumerate(c)]); k += len(c)
    ci = 0
    for i, c in enumerate(words):
        if t >= c[0][1] - .05:
            ci = i
    kk = {x.strip(".,!?…:\"").upper() for x in keys}
    ws = [(w, 0 if (li == 0 and ci == 0) else st, kc if w.strip(".,!?…:\"").upper() in kk else W_) for w, st in words[ci]]
    caption(img, ws, t, size=62, wrap=640)


# ------------------------------------------------------------------ frames
def _render(t):
    i, fn, u, T = scene_at(t)
    UI.clear(); ep6.DEFER.clear()
    img = fn(t, u, T).convert("RGB")
    return i, fn, u, T, img


def _ui_layer(t):
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    for f in UI + ep6.DEFER:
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


MULTI = {s01_hook: [.1, .8], s02_read: [.75], s03_lanes: [.9], s04_hit: [.4], s05_flight: [.3, .8], s06_control: [.25, .8],
         s07_chip: [.45, .85], s08_card: [.4, .85], s09_swap: [.15, .75], s12_duels: [.15, .95], s13_saves: [.3, .8],
         s15_slip: [.2, .75], s16_free: [.8]}


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    for i, (s0, T, fn) in enumerate(SCENES[:-1]):
        for f in MULTI.get(fn, [.6]):
            picks.append((i + 1, s0 + T * f, LINES[i][2].replace(" / ", " ")))
    picks.append((19, PLAN_END + 1.5, "SEE YOU IN PART 16 · FOLLOW"))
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
            d.text((x + 6, y + PH + 6), f"{n}  ·  {t:.1f}s", font=font(800, 20), fill=Y_)
            line, yy = "", y + PH + 34
            for w in txt.split():
                if d.textlength(line + " " + w, font=font(600, 16)) > PW - 10:
                    d.text((x + 6, yy), line, font=font(600, 16), fill=W_); yy += 20; line = w
                else:
                    line = (line + " " + w).strip()
            d.text((x + 6, yy), line, font=font(600, 16), fill=W_)
        sheet.save(f"{out}/EP15v2_storyboard_{sh // per + 1}.png")
        print("sheet", sh // per + 1)


if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        storyboard(sys.argv[2])
    elif sys.argv[1] == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for x in sys.argv[3].split(","):
            frame(float(x)).save(f"{sys.argv[2]}/t{float(x):05.2f}.png")
