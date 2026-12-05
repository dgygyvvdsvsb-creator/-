"""EP15 'Long Pass' — script v7 (approved): 2 v 2 only (you + Leo vs Dante + Kai), no extra players.
1st half: you GK, Leo ST | Kai GK, Dante ST.   2nd half (swap, both teams): Leo GK, you ST | Dante GK, Kai ST.
Reference look (EP6 engine). python3 ep15v3.py storyboard OUTDIR | frames OUTDIR t1,t2,...
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep15v2 as B
from ep15v2 import *          # engine, cast, helpers (over_shoulder, top_board, navy_card, label, lower, big_word, UI ...)
from persp import *
from persp import ball_trail, pretty_arc

LINES = [
    (0.0, 3.0, "YOU CHOSE / THE PASS. / FORTY METRES. / OVER DANTE.", {"PASS.", "FORTY"}, Y_),
    (3.0, 6.0, "LEO KILLS IT. / CHIPS KAI. / GOAL!", {"KILLS", "GOAL!"}, G_),
    (6.0, 8.0, "ONE–ONE.", {"ONE–ONE."}, Y_),
    (8.0, 13.0, "HALF-TIME. / SWAP! / KEEPERS GO UP FRONT. / STRIKERS GO IN GOAL. / BOTH TEAMS.", {"SWAP!", "BOTH"}, T_),
    (13.0, 17.0, "ONE MORE RULE: / ONLY THE ONE / WHO SCORES THE WINNER / STAYS IN THE CAMP.", {"ONLY", "WINNER", "STAYS"}, R_),
    (17.0, 20.0, "YOU GIVE LEO / YOUR GLOVES.", {"GLOVES."}, B_),
    (20.0, 24.0, "FIFTY-SECOND. / YOU BEAT KAI… / SHOOT… / DANTE SAVES.", {"BEAT", "SAVES."}, Y_),
    (24.0, 27.0, "FIFTY-EIGHTH. / KAI GOES PAST YOU. / LEO SAVES.", {"PAST", "SAVES."}, G_),
    (27.0, 33.0, "SIXTY-SIXTH. / KAI BLOCKS / YOUR SHOT.", {"BLOCKS"}, R_),
    (33.0, 37.0, "SEVENTY-THIRD. / KAI ONE ON ONE / WITH LEO… / SAVE!", {"SAVE!"}, G_),
    (37.0, 41.0, "EIGHTY-FIRST. / YOUR CHIP… / DANTE TIPS IT OVER.", {"CHIP…", "OVER."}, Y_),
    (41.0, 44.0, "EIGHTY-SEVENTH. / KAI FROM DISTANCE… / POST!", {"POST!"}, R_),
    (44.0, 47.0, "EIGHTY-NINTH. / STILL ONE–ONE.", {"EIGHTY-NINTH.", "ONE–ONE."}, R_),
    (47.0, 50.0, "YOU WIN THE BALL / FROM KAI.", {"WIN"}, G_),
    (50.0, 54.0, "AND LEO / LEAVES HIS GOAL. / TWO ON ONE.", {"LEAVES", "TWO"}, B_),
    (54.0, 58.0, "ONLY DANTE / IN FRONT. / LEO'S FREE / ON YOUR LEFT.", {"DANTE", "FREE"}, B_),
    (58.0, 62.0, "SHOOT, AND IT'S / YOUR GOAL. / PASS, AND IT'S HIS.", {"SHOOT,", "PASS,"}, Y_),
    (62.0, 65.0, "EGO OR TEAM? / COMMENT BELOW.", {"EGO", "TEAM?"}, Y_),
]
PLAN_END, TOTAL = 65.0, 67.0
B.LINES, B.PLAN_END, B.TOTAL = LINES, PLAN_END, TOTAL


def dante_gk(**kw):
    return dante(**{"gloves": True, **kw})


def kai_st(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 1), skin="light", hair="blond", style="spiky", **kw)


def hero_st(**kw):
    return hero(**{"gloves": False, **kw})


def set_attack(Zg=30, camH=2.0, hor=450, camX=0.0):
    """broadcast-ish view down the pitch toward a goal at Zg"""
    c = Cam(camX=camX, camH=camH, hor=hor)
    img = backdrop(hor, stadium=True)
    pitch_persp(img, c, Zgoal=Zg)
    goal3d(img, c, Zg)
    return img, c


YOUC, KAIC, LEOC, DANC = (90, 230, 120), (200, 150, 255), (90, 230, 120), (200, 150, 255)


def tag(img, c, X, Z, text, col, Y=1.8):
    """small name pill over a player's head (team colour outline) — who is who, at a glance"""
    x, y = c.p(X, Z, 0.0)
    y = y - 1.5 * c.k(Z) - 24                     # just above the visible head (sprite canvas has empty top rows)
    d = ImageDraw.Draw(img)
    fo = font(800, 18)
    w = d.textlength(text, font=fo)
    d.rounded_rectangle([x - w / 2 - 9, y - 14, x + w / 2 + 9, y + 14], 8, fill=(14, 18, 40), outline=col, width=2)
    d.text((x, y), text, font=fo, fill=col, anchor="mm")


def dribble(pos, u, u0=0.0, u1=99.0, P=.5, fx=.28, fz=.35):
    """a real dribble: every P seconds the foot touches the ball, it rolls ahead and the player catches up with it.
    pos(u) -> (X, Z) of the player. Returns the ball (X, Z). Between touches the ball runs ahead (ease-out)."""
    if u <= u0:
        X, Z = pos(u0); return X + fx, Z + fz
    n = int((min(u, u1) - u0) / P)
    ta, tb = u0 + n * P, u0 + (n + 1) * P
    f = clamp((min(u, u1) - ta) / P)
    (xa, za), (xb, zb) = pos(ta), pos(tb)
    g = 1 - (1 - f) ** 3                       # pushed ahead fast, slows down, foot meets it again at the next touch
    return xa + (xb - xa) * g + fx, za + (zb - za) * g + fz


def touch_pose(u, u0=0.0, P=.5):
    """True on the frames where the foot is on the ball (for a short kick pose)"""
    return u >= u0 and ((u - u0) % P) < .12


def put(img, c, sp, X, Z, Y=0.0, h=1.6, sh=.42):
    ground_shadow(img, c, X, Z, sh)
    sprite_at(img, c, sp, X, Z, Y=Y, height_m=h)


def draw_actors(img, c, actors):
    for X, Z, sp in sorted(actors, key=lambda a: -a[1]):
        put(img, c, sp, X, Z)


# ================================================================== FIRST HALF
LONG = arc((0.35, 3.2, 0.1), (-4.0, 26.0, 0.6), apex=3.0)


def s01_pass(t, u, T):
    """hook, frame 0: the ball already high over Dante's jump, on its way to Leo; Kai in goal"""
    c = Cam(camX=0.0, camH=2.3, hor=430)
    img = backdrop(430, stadium=True)
    pitch_persp(img, c, Zgoal=42)
    goal3d(img, c, 42)
    a = .3 + .45 * clamp(u / T)
    jump = .55 * math.sin(clamp((u + .4) / 1.6) * math.pi)
    draw_actors(img, c, [(0.3, 40.5, kai(pose="ready")), (-4.0, 26.0, leo(pose="run", phase=t * 2.4))])
    put(img, c, dante(pose="spread" if jump > .1 else "ready", mouth="open"), 1.0, 9.0, Y=-jump if False else 0)
    pretty_arc(img, c, LONG, a)
    ball_trail(img, c, LONG, a, .08)
    ball_at(img, c, *at(LONG, a))
    sprite_at(img, c, hero(view="back", pose="kick", phase=.95, gloves=True), 0.0, 2.6, height_m=1.6)
    x, y = c.p(-4.0, 26.0, 2.4); label(x, y - 30, "LEO", Y_)
    lower("44' · YOU 0–1 BLOCK D", "2 v 2 · SELECTION MATCH")
    return cam(img, 1.0 + .04 * u / T, FW / 2, 900)


def s02_goal(t, u, T):
    """behind Leo: the long ball drops right onto his boot (first touch kills it), Kai rushes out, Leo chips him"""
    c = Cam(camX=0.0, camH=1.8, hor=470)
    img = backdrop(470, stadium=True)
    pitch_persp(img, c, Zgoal=18)
    goal3d(img, c, 18)
    LX, LZ = -0.9, 5.2                         # Leo
    FX, FZ = LX + .3, LZ + .45                 # his right boot, just in front of him
    hit, chip = .6, 1.45
    drop = arc((-3.5, 1.0, 6.0), (FX, FZ, 0.35), apex=0.0)
    kz = lerp(17.6, 11.5, ease_in_out(clamp((u - hit) / (chip - hit))))
    if u < chip + .1:
        put(img, c, kai(pose="run" if u > hit else "ready", phase=t * 2.6), -0.4, kz)
    else:
        keeper_world(img, c, -0.4, 11.5, -1, clamp((u - chip - .1) / 1.0) * .5, sprite=kai(pose="reach", mouth="open"))
    lob = arc((FX, FZ + .1, 0.1), (0.3, 18.3, 1.2), apex=3.2)
    # Leo: waits (ready), cushions it (small touch), sets it, back-lift, strikes through it
    if u < hit - .12:
        sp = leo(view="back", pose="ready")
    elif u < hit + .2:
        sp = leo(view="back", pose="kick", phase=.25)                      # soft first touch
    elif u < chip - .3:
        sp = leo(view="back", pose="stand")
    elif u < chip + .3:
        sp = leo(view="back", pose="kick", phase=clamp((u - chip + .3) / .45))  # back-lift -> contact -> follow-through
    else:
        sp = leo(view="back", pose="stand")
    if u < hit:
        a = clamp(u / hit) ** 1.3
        ball_trail(img, c, drop, a, .15); ball_at(img, c, *at(drop, a), shadow_=False)
    elif u < chip:
        bz = 0.35 * max(0.0, 1 - (u - hit) / .15)                         # dies on the boot, drops to the grass
        ball_at(img, c, FX, FZ + .1 * clamp((u - hit) / .3), max(.11, bz))
        if u < hit + .3:
            bx, by = c.p(FX, FZ, 0.3)
            glow_ring(img, bx, by, 40 + 160 * (u - hit) / .3, .9 * (1 - (u - hit) / .3), (255, 255, 210))
    else:
        a = clamp((u - chip) / .9)
        pretty_arc(img, c, lob, a); ball_trail(img, c, lob, a, .12); ball_at(img, c, *at(lob, a))
        if u - chip < .28:                                                 # the strike: flash + lines on the boot
            bx, by = c.p(FX, FZ + .1, 0.1)
            impact_lines(img, bx, by, T + chip, t, 10)
            glow_ring(img, bx, by, 30 + 150 * (u - chip) / .28, .9 * (1 - (u - chip) / .28), (255, 255, 210))
    sprite_at(img, c, sp, LX, LZ, height_m=1.6)
    if u > chip + .9:
        big_word("GOAL!", G_, 700, spring(u - chip - .9, 13, 7))
    return img


def s03_score(t, u, T):
    img = ep6.navy_bg()
    ui(lambda im: ep6._scoreboard_raw(im, 520, "YOU", "D", 1, 1, "45'", spring(u, 13, 7), "L", t))
    return img


def s04_swap(t, u, T):
    """navy: SWAP — keeper <-> striker, shown for BOTH teams"""
    img = ep6.navy_bg()
    rows = [(430, "YOU", G_, hero(gloves=True), "GK", "ST", leo(), "ST", "GK"),
            (780, "BLOCK D", R_, kai(), "GK", "ST", dante(), "ST", "GK")]
    for i, (y, team, col, a_sp, a0, a1, b_sp, b0, b1) in enumerate(rows):
        k = spring(u - .6 - i * .9, 13, 7)
        if k < .05:
            continue
        navy_card(img, 60, y - 40, 660, y + 270, col, k)
        if k < .7:
            continue
        sw = ease_in_out(clamp((u - 1.4 - i * .9) / .8))       # the two swap places
        xa, xb = lerp(200, 520, sw), lerp(520, 200, sw)
        paste(img, a_sp, 5, xa, y + 200)
        paste(img, b_sp, 5, xb, y + 200)

        def f(im, y=y, team=team, col=col, xa=xa, xb=xb, a0=a0, a1=a1, b0=b0, b1=b1, sw=sw):
            d = ImageDraw.Draw(im)
            d.text((FW / 2, y - 6), team, font=font(800, 34), fill=col, anchor="mm")
            for x, r0, r1 in ((xa, a0, a1), (xb, b0, b1)):
                tag = r1 if sw > .5 else r0
                d.rounded_rectangle([x - 34, y + 214, x + 34, y + 246], 8, fill=(250, 206, 40) if tag == "GK" else (60, 210, 190))
                d.text((x, y + 230), tag, font=font(800, 22), fill=(14, 16, 30), anchor="mm")
            d.text((FW / 2, y + 110), "⇄", font=font(800, 60), fill=W_, anchor="mm") if False else \
                d.text((FW / 2, y + 110), "<>", font=font(800, 44), fill=W_, anchor="mm")
        ui(f)
    big_word("SWAP!", T_, 330, spring(u - .2, 13, 7), 84)
    return img


def s05_rule(t, u, T):
    img = ep6.navy_bg()
    k = spring(u - .1, 13, 7)
    navy_card(img, 80, 420, 640, 960, R_, k)
    if k > .7:
        def f(im):
            dd = ImageDraw.Draw(im)
            dd.text((FW / 2, 500), "NEW RULE", font=font(800, 64), fill=R_, anchor="mm", stroke_width=4, stroke_fill=OL)
            dd.line([(150, 560), (570, 560)], fill=(80, 90, 130), width=3)
            for i, (s, col) in enumerate((("ONLY THE ONE WHO", W_), ("SCORES THE WINNER", Y_), ("STAYS IN THE CAMP", W_))):
                if u > .9 + i * .6:
                    dd.text((FW / 2, 640 + i * 70), s, font=font(800, 40), fill=col, anchor="mm")
            if u > 2.9:
                dd.rounded_rectangle([150, 860, 570, 930], 16, fill=(60, 14, 20), outline=R_, width=4)
                dd.text((FW / 2, 895), "THE OTHER GOES HOME", font=font(800, 28), fill=R_, anchor="mm")
        ui(f)
    return img


def s06_gloves(t, u, T):
    """you pull your gloves off, hold the pair out at hand height, Leo takes them and puts them on — one pair only"""
    c = Cam(camX=0.0, camH=1.5, hor=500)
    img = backdrop(500, stadium=True)
    pitch_persp(img, c, Zgoal=None)
    k = ease_in_out(clamp((u - .6) / 1.2))          # 0: on your hands, 0..1: the pair travels in your hand to Leo, 1: on Leo
    put(img, c, hero(mouth="flat", gloves=k <= 0), -0.75, 4.2, sh=.45)
    put(img, c, leo_gk(mouth="smile") if k >= 1 else leo(mouth="flat"), 0.75, 4.2, sh=.45)
    if 0 < k < 1:
        ps = 1.6 * c.k(4.2) / 31.0                   # one sprite pixel on screen -> gloves the same size as on the sprites
        x, y = c.p(lerp(-0.42, 0.42, k), 4.2, 0.78)
        d = ImageDraw.Draw(img)
        gw, gh, lw = 4 * ps, 5 * ps, max(2, int(ps * .7))
        for ox, side in ((-gw - ps, -1), (ps, 1)):    # the pair, held together: palm + cuff + thumb
            x0 = x + ox
            d.rectangle([x0, y - gh / 2, x0 + gw, y + gh / 2], fill=ORANGE, outline=OL, width=lw)
            d.rectangle([x0, y + gh / 2 - 1.4 * ps, x0 + gw, y + gh / 2], fill=(250, 250, 250), outline=OL, width=lw)
            tx = x0 - 1.6 * ps if side < 0 else x0 + gw
            d.rectangle([tx, y - .6 * ps, tx + 1.6 * ps, y + 1.2 * ps], fill=ORANGE, outline=OL, width=lw)
    tag(img, c, -0.75, 4.2, "YOU", YOUC); tag(img, c, 0.75, 4.2, "LEO", LEOC)
    lower("2ND HALF", "LEO IN GOAL · YOU UP FRONT", spring(u - .3, 13, 7))
    return cam(img, 1.0 + .05 * clamp(u / T), FW / 2, 900)


# ================================================================== SECOND HALF (only the 4 of them)
def minute_tag(m):
    lower(f"{m} · YOU 1–1 BLOCK D", "2ND HALF")


def s07_52(t, u, T):
    """you dribble at Kai (real touches), he stabs at the ball and misses, you go round him on the left, shoot — Dante saves"""
    img, c = set_attack(Zg=17, camH=2.0, hor=450)
    lunge, shot = .95, 2.0
    def hp(v):                                  # your run: at Kai, then a cut to the left past him
        v = clamp(v / shot)
        return lerp(-0.2, -1.6, ease_in_out(clamp((v - .4) / .4))), lerp(5.8, 9.4, v)
    hx, hz = hp(u)
    phase = clamp((u - shot - .05) / 1.4)
    keeper_world(img, c, 0.0, 16.6, 1, phase if u > shot else 0.0, sprite=dante_gk(pose="ready") if u < shot + .1 else
                 (dante_gk(pose="reach", mouth="open") if phase < .68 else dante_gk(pose="catch")))
    # Kai: square on to the right of your line, stabs a foot across, misses, turns and chases
    if u < lunge:
        ksp, kpos = kai_st(pose="ready", mouth="flat"), (0.9, 8.6)
    elif u < lunge + .45:
        w = clamp((u - lunge) / .3)
        ksp, kpos = kai_st(pose="kick", phase=w, mouth="open"), (lerp(0.9, 0.4, w), 8.6)
    else:
        w = u - lunge - .45
        ksp, kpos = kai_st(view="back", pose="run", phase=t * 2.6, look=-1), (0.4 - .4 * w, 8.6 + .6 * w)
    kicking = shot - .12 < u < shot + .25
    pose = "kick" if kicking or (touch_pose(u, 0.0, .5) and u < shot - .3) else "run"
    hsp = hero_st(view="back", pose=pose, phase=clamp((u - shot + .12) / .3) if kicking else (.3 if pose == "kick" else t * 2.6))
    for X, Z, sp in sorted([(hx, hz, hsp), (kpos[0], kpos[1], ksp)], key=lambda a: -a[1]):
        put(img, c, sp, X, Z)
    if u < shot + .3:
        tag(img, c, hx, hz, "YOU", YOUC); tag(img, c, *kpos, "KAI", KAIC)
    if u < shot:
        ball_at(img, c, *dribble(hp, u, 0.0, shot, P=.5), 0.11)
        sprite_at(img, c, hsp, hx, hz, height_m=1.6)          # ball is AHEAD of you: your legs in front of it
    else:
        sp0 = dribble(hp, shot - 1e-3, 0.0, shot, P=.5)
        s_path = arc((sp0[0], sp0[1], 0.1), (1.6, 16.7, 1.0), apex=0.3)
        a = clamp((u - shot) / .35)
        if a < 1 or phase < .3:
            ball_trail(img, c, s_path, a, .2); ball_at(img, c, *at(s_path, a))
    if u > shot + .4 and u < shot + .9:
        x, y = c.p(1.5, 16.6, 1.0); glow_ring(img, x, y, 40 + 200 * (u - shot - .4) / .5, .8 * (1 - (u - shot - .4) / .5), (255, 255, 210))
    minute_tag("52'")
    return cam(img, 1.05 + .08 * clamp(u / T), FW / 2, 820)


def s08_58(t, u, T):
    """their attack toward OUR goal: Kai goes past you, Leo saves"""
    img, c = set_attack(Zg=17, camH=2.0, hor=450)
    beat, shot = .9, 1.6
    kz = lerp(3.5, 9.0, clamp(u / shot))
    kx = lerp(0.0, 1.3, ease_in_out(clamp((u - .5) / .7)))
    if u < beat:
        put(img, c, hero_st(pose="ready"), 0.0, 8.0)
    phase = clamp((u - shot - .05) / 1.3)
    keeper_world(img, c, 0.0, 16.6, -1, phase if u > shot else 0.0, sprite=leo_gk(pose="ready") if u < shot + .1 else
                 (leo_gk(pose="reach", mouth="open") if phase < .68 else leo_gk(pose="catch", mouth="smile")))
    if u >= beat:
        put(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=1), -.9, 8.0 + .8 * (u - beat))
    put(img, c, kai_st(view="back", pose="kick" if shot - .1 < u < shot + .25 else "run",
                       phase=clamp((u - shot + .1) / .3) if shot - .1 < u < shot + .25 else t * 2.6), kx, kz)
    s_path = arc((kx - .28, kz + .35, 0.1), (-1.6, 16.7, 0.9), apex=0.3)
    if u < shot + .3:
        tag(img, c, kx, kz, "KAI", KAIC)
        tag(img, c, 0.0 if u < beat else -.9, 8.0 if u < beat else 8.0 + .8 * (u - beat), "YOU", YOUC)
    tag(img, c, 0.0, 16.6, "LEO", LEOC)
    kp = lambda v: (lerp(0.0, 1.3, ease_in_out(clamp((clamp(v, 0, shot) - .5) / .7))), lerp(3.5, 9.0, clamp(v / shot)))
    if u < shot:
        ball_at(img, c, *dribble(kp, u, 0.0, shot, P=.5, fx=-.28), 0.11)
    else:
        a = clamp((u - shot) / .35)
        if a < 1 or phase < .3:
            ball_trail(img, c, s_path, a, .2); ball_at(img, c, *at(s_path, a))
    lower("58' · LEO IN GOAL", "SAVE 1", spring(u - shot - .4, 13, 7))
    return cam(img, 1.05, FW / 2, 820)


def slide_sprite(kitfn=None, sock=PURPLE, skin=(240, 196, 160), shirt=PURPLE, shorts=BLK, hair=(240, 204, 96), **kw):
    """ONE body sliding: hips on the grass, torso leaning far back (diagonal), head low on the right looking at the ball,
    leading leg straight along the grass to the LEFT (toe up), trailing leg folded under, hand planted behind.
    Drawn in the person() pixel grammar (flat colours, one shade, 1-px dark outline). 39 px tall canvas, feet baseline 37."""
    import numpy as np
    W, H = 44, 39
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c)
    sh = lambda c, k=.78: tuple(int(v * k) for v in c)
    # legs: same length as a standing player's legs (~10 px), the leading one straight along the grass to the LEFT
    R(17, 35, 22, 36, sh(sock)); R(15, 35, 16, 36, (230, 230, 230))            # trailing leg folded under
    R(20, 31, 23, 34, skin); R(20, 34, 23, 34, sh(skin))                        # thigh
    R(15, 31, 19, 34, sock); R(15, 34, 19, 34, sh(sock)); R(17, 31, 17, 34, (250, 250, 250))
    R(11, 31, 14, 34, (240, 240, 240)); R(11, 34, 14, 34, (150, 150, 158)); R(10, 29, 11, 31, (240, 240, 240))
    # shorts on the grass
    R(19, 32, 27, 36, shorts); R(24, 34, 27, 36, sh(shorts))
    # torso reclined low (~25 deg): a slide is low to the ground — the whole body is about half a standing player
    d.line([(24, 33), (33, 29)], fill=shirt, width=6)
    d.line([(26, 35), (34, 31)], fill=sh(shirt), width=2)
    # arm planted behind him on the grass, front arm across for balance
    d.line([(36, 30), (40, 35)], fill=shirt, width=2); R(40, 34, 42, 36, skin)
    d.line([(28, 30), (23, 31)], fill=shirt, width=2); R(21, 30, 22, 32, skin)
    # head sits ON the shoulders (same 7-8 px head as every sprite), neck hidden by the collar, looking left at the ball
    R(32, 21, 40, 29, skin); R(39, 22, 40, 29, sh(skin))
    R(31, 19, 41, 21, hair); R(40, 19, 41, 26, hair)
    R(33, 28, 36, 29, sh(shirt))                                           # collar joins head and torso
    R(33, 24, 33, 25, (22, 18, 28)); R(34, 24, 34, 25, (250, 250, 250))
    R(36, 24, 36, 25, (22, 18, 28)); R(37, 24, 37, 25, (250, 250, 250))
    R(34, 27, 36, 27, (150, 60, 60))
    # 1-px dark outline around the whole silhouette
    a = np.array(im)
    m = a[..., 3] > 0
    ring = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ring |= np.roll(np.roll(m, dy, 0), dx, 1)
    ring &= ~m
    a[ring] = (22, 18, 28, 255)
    return Image.fromarray(a, "RGBA")


def drop_sprite(kitfn, **kw):
    """the moment he goes down: kick pose, body dropped low"""
    sp = kitfn(pose="kick", phase=.85, **kw)
    out = Image.new("RGBA", sp.size, (0, 0, 0, 0))
    out.alpha_composite(sp.crop((0, 0, sp.width, sp.height - 4)), (0, 4))
    return out


def place_wide(img, c, sp, X, Z, h=1.6):
    """like sprite_at but for a wider-than-24 sprite (keeps the person scale, feet on the grass)"""
    s = h * c.k(Z) / 31.0
    w, hh = max(1, int(sp.width * s)), max(1, int(sp.height * s))
    im = sp.resize((w, hh), Image.NEAREST)
    x, y = c.p(X, Z, 0.0)
    img.alpha_composite(im, (int(x - w * .45), int(y - 37 * s)))


def grass_spray(img, c, X, Z, t, k, seed=3):
    """clumps of grass + water kicked up behind the slide, and a skid mark on the pitch"""
    import random as _r
    rr = _r.Random(seed + int(t * 20))
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(int(18 * k)):
        x, y = c.p(X + rr.uniform(.2, 1.4), Z + rr.uniform(-.2, .2), rr.uniform(0, .5))
        sz = rr.choice((4, 6, 8))
        d.rectangle([x, y, x + sz, y + sz], fill=rr.choice(((70, 170, 80, 230), (40, 120, 50, 230), (230, 240, 230, 200))))


def s09_66(t, u, T):
    """66': you shape to shoot — Kai comes across and makes a proper slide tackle: plants, drops on his hip,
    slides with the leg straight along the grass, boot takes the ball; you stumble over him"""
    c = Cam(camX=0.4, camH=2.4, hor=440)
    img = backdrop(440, stadium=True)
    pitch_persp(img, c, Zgoal=24)
    goal3d(img, c, 24)
    drop, contact, stop = 2.2, 2.8, 3.35
    # you: dribbling away from camera toward goal, then the shot swing meets nothing, then you go over him
    hz = lerp(5.0, 9.6, clamp(u / contact))
    hsp = None
    if u < contact - .15:
        hsp = hero_st(view="back", pose="run", phase=t * 2.6, look=1 if u > 1.2 else 0)
        put(img, c, hsp, -0.4, hz)
    elif u < stop + .3:
        put(img, c, hero_st(view="back", pose="kick", phase=clamp((u - contact + .15) / .35)), -0.4, 9.6)
    else:
        put(img, c, hero_st(pose="hurt", mouth="open"), -1.0, 9.8, sh=.55)
    # Kai: runs at you, plants, drops, slides right-to-left across your path
    if u < drop:
        kx, kz = lerp(2.0, 1.6, clamp(u / drop)), lerp(14.0, 9.2, clamp(u / drop))
        put(img, c, kai_st(pose="run", phase=t * 2.8, mouth="flat"), kx, kz)
    else:
        w = clamp((u - drop) / (stop - drop))
        kx, kz = lerp(1.5, 0.2, ease_out(w)), 9.2
        ground_shadow(img, c, kx + .2, kz, .75)
        if u < stop + .9:
            # skid mark behind him on the wet grass
            x0, y0 = c.p(kx + .4, kz, 0); x1, y1 = c.p(1.4, kz, 0)
            ImageDraw.Draw(img, "RGBA").line([(x0, y0), (x1, y1)], fill=(120, 200, 120, 120), width=10)
            place_wide(img, c, slide_sprite(kai_st, mouth="open"), kx, kz)
            if u < stop:
                grass_spray(img, c, kx, kz, t, 1 - w * .6)
        else:
            place_wide(img, c, slide_sprite(kai_st, mouth="flat"), kx, kz)
    if u < drop:
        tag(img, c, -0.4, hz, "YOU", YOUC); tag(img, c, kx, kz, "KAI", KAIC)
    # the ball: at your feet, then the slide takes it — pops away to the left
    if u < contact:
        hp9 = lambda v: (-0.4, lerp(5.0, 9.6, clamp(v / contact)))
        bx9, bz9 = dribble(hp9, u, 0.0, contact - .5, P=.55, fx=.25, fz=.35)
        if u > contact - .5:                      # last touch sets it for the shot
            bx9, bz9 = lerp(bx9, -0.15, clamp((u - contact + .5) / .3)), lerp(bz9, 9.25, clamp((u - contact + .5) / .3))
        ball_at(img, c, bx9, bz9, 0.11)
        if hsp is not None and bz9 > hz:
            sprite_at(img, c, hsp, -0.4, hz, height_m=1.6)
    else:
        w = clamp((u - contact) / .7)
        ball_at(img, c, lerp(-0.15, -3.4, w), lerp(9.25, 7.2, w), .11 + .9 * math.sin(w * math.pi))
        if u - contact < .3:
            bx, by = c.p(-0.15, 9.25, 0.2)
            impact_lines(img, bx, by, T + contact, t, 12)
            glow_ring(img, bx, by, 40 + 160 * (u - contact) / .3, .9 * (1 - (u - contact) / .3), (255, 255, 210))
    if u > contact + .15:
        big_word("BLOCKED", R_, 440, spring(u - contact - .15, 13, 7), 70)
    # camera: wide build-up, then in on the tackle, slight ease back
    z = 1.0 if u < 1.4 else (lerp(1.0, 1.45, ease_in_out(clamp((u - 1.4) / .7))) if u < 4.2 else lerp(1.45, 1.3, ease_in_out(clamp((u - 4.2) / 1.0))))
    fx, fy = c.p(0.5, 9.5, 0.6)
    dx, dy = shake(t, T + contact, .2, 7)
    minute_tag("66'")
    return cam(img, z, lerp(FW / 2, fx, clamp((u - 1.4) / .7)), lerp(900, fy, clamp((u - 1.4) / .7)), dx, dy)


def s10_73(t, u, T):
    """Kai one on one, Leo rushes out and spreads big — saved"""
    img, c = set_attack(Zg=17, camH=3.2, hor=420, camX=0.6)
    shot, hit = 2.0, 2.2
    rz = lerp(4.0, 11.5, ease_in_out(clamp(u / shot)))
    rx = lerp(2.2, 1.3, clamp(u / shot))
    lz = lerp(16.6, 13.4, ease_out(clamp(u / shot)))
    spread = u > shot - .1
    put(img, c, leo_gk(pose="ready" if spread else "run", phase=t * 2.6, mouth="open" if spread else "flat"), 0.0, lz,
        h=1.6 * (1.08 if spread else 1.0), sh=.55)
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=1), rx - 1.2, rz - 3.2)   # chasing a step behind
    if u < hit + .3:
        tag(img, c, rx - 1.2, rz - 3.2, "YOU", YOUC)
        tag(img, c, rx, rz, "KAI", KAIC)
    tag(img, c, 0.0, lz, "LEO", LEOC)
    put(img, c, kai_st(view="back", pose="kick" if shot - .05 < u < shot + .2 else "run",
                       phase=clamp((u - shot + .05) / .2) if shot - .05 < u < shot + .2 else t * 2.6), rx, rz)
    rp = lambda v: (lerp(2.2, 1.3, clamp(v / shot)), lerp(4.0, 11.5, ease_in_out(clamp(v / shot))))
    if u < shot:
        ball_at(img, c, *dribble(rp, u, 0.0, shot, P=.5, fx=-.28, fz=.3), 0.11)
    else:
        sh_ = arc((rx - .28, rz + .3, 0.1), (-0.2, lz - .05, 0.45), apex=.1)
        defl = arc((-0.2, lz - .05, 0.45), (5.5, 18.5, 0.6), apex=1.6)
        if u < hit:
            a = (u - shot) / (hit - shot); ball_at(img, c, *at(sh_, a))
        else:
            a = clamp((u - hit) / .5)
            pretty_arc(img, c, defl, 1.0, from_=a); ball_at(img, c, *at(defl, a))
            hx, hy = c.p(-0.2, lz, 0.45)
            if u - hit < .35:
                glow_ring(img, hx, hy, 50 + 150 * (u - hit) / .35, .9 * (1 - (u - hit) / .35), (255, 255, 210))
                impact_lines(img, hx, hy, T + hit, t, 12)
    lower("73' · LEO", "SAVE 2", spring(u - hit - .3, 13, 7))
    return cam(img, 1.0 + .25 * ease_in_out(clamp((u - .6) / 1.2)), FW / 2 + 40, 860)


def s11_81(t, u, T):
    """your chip over the advancing Dante — he flies back and tips it over the bar"""
    img, c = set_attack(Zg=18, camH=1.9, hor=460)
    chip = .9
    dz = lerp(17.6, 14.5, clamp(u / chip))
    path = arc((-0.6, 7.0, 0.1), (0.4, 17.9, 2.2), apex=3.6)
    if u < chip + .2:
        put(img, c, dante_gk(pose="run", phase=t * 2.6), 0.0, dz)
    else:
        w = clamp((u - chip - .2) / .9)                 # back-pedal jump: up, fingertips, and DOWN onto the grass
        dzz = lerp(14.5, 17.0, w)
        yy = .8 * math.sin(w * math.pi)
        ground_shadow(img, c, 0.2, dzz, .5)
        if w < 1:
            sprite_at(img, c, dante_gk(pose="reach", mouth="open"), 0.2, dzz, Y=yy, height_m=1.6)
        else:                                           # landed: on the grass, then sits up
            sprite_at(img, c, dante_gk(pose="sit", mouth="open"), 0.2, dzz, height_m=1.6)
    if u < chip:
        ball_at(img, c, -0.6, 7.0, 0.11)
    else:
        a = clamp((u - chip) / 1.1)
        if a < .85:
            pretty_arc(img, c, path, a); ball_trail(img, c, path, a, .12); ball_at(img, c, *at(path, a))
        else:                                        # tipped: over the bar
            w = clamp((u - chip - .93) / .6)
            ball_at(img, c, 0.4, 17.9 + 1.5 * w, 2.0 + .8 * math.sin(w * math.pi) + .4 * w)
            if w < .5:
                x, y = c.p(0.4, 17.9, 2.0)
                glow_ring(img, x, y, 40 + 200 * w, .9 * (1 - w * 2), (255, 255, 210))
    sprite_at(img, c, hero_st(view="back", pose="kick" if u < chip + .3 else "stand", phase=clamp(u / chip) * .6), -0.9, 6.2, height_m=1.6)
    minute_tag("81'")
    return img


def s12_87(t, u, T):
    """Kai from distance, the ball cracks off the post"""
    img, c = set_attack(Zg=24, camH=2.0, hor=450, camX=-1.2)
    shot, post = .7, 1.25
    # Leo is no keeper, but he goes for it: shuffles, throws himself toward the post — can't reach it, the post saves him
    lph = min(.66, clamp((u - shot + .05) / 2.0))
    keeper_world(img, c, 0.0, 23.5, 1, lph, sprite=leo_gk(pose="ready", mouth="flat") if lph < .12 else leo_gk(pose="reach", mouth="open"))
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=1), -1.8, 10.5)
    put(img, c, kai_st(view="back", pose="kick" if shot - .1 < u < shot + .25 else "stand",
                       phase=clamp((u - shot + .1) / .3)), 0.6, 8.0)
    path = arc((0.4, 8.4, 0.1), (2.45, 24.0, 1.1), apex=1.0)
    tag(img, c, 0.6, 8.0, "KAI", KAIC); tag(img, c, -1.8, 10.5, "YOU", YOUC)
    if u < shot:
        ball_at(img, c, 0.4, 8.4, 0.11)
    elif u < post:
        a = clamp((u - shot) / (post - shot)); ball_trail(img, c, path, a, .15); ball_at(img, c, *at(path, a))
    else:
        w = clamp((u - post) / .8)
        ball_at(img, c, lerp(2.45, 5.0, w), lerp(24.0, 21.0, w), 1.1 + .6 * math.sin(w * math.pi))
        x, y = c.p(2.5, 24.0, 1.1)
        if w < .5:
            impact_lines(img, x, y, T + post, t, 12)
            glow_ring(img, x, y, 40 + 220 * w * 2, .9 * (1 - w * 2), (255, 255, 210))
        big_word("POST!", R_, 420, spring(u - post, 13, 7), 90)
    dx, dy = shake(t, T + post, .25, 9)
    minute_tag("87'")
    return cam(img, 1.1, FW / 2, 860, dx, dy)


def s13_89(t, u, T):
    img = ep6.navy_bg()
    ui(lambda im: ep6._scoreboard_raw(im, 480, "YOU", "D", 1, 1, "89'", spring(u, 13, 7), None, t))
    if u > 1.3:
        def f(im):
            d = ImageDraw.Draw(im)
            k = spring(u - 1.3, 13, 7)
            w = 270 * min(1, k)
            d.rounded_rectangle([FW / 2 - w, 780, FW / 2 + w, 866], 18, fill=(60, 14, 20), outline=R_, width=5)
            if k > .7:
                d.text((FW / 2, 823), "DRAW = BOTH GO HOME", font=font(800, 34), fill=R_, anchor="mm")
        ui(f)
    return img


def s14_win(t, u, T):
    """side mid shot: Kai dribbles at you, you step in and poke the ball off his foot, he stumbles, you turn away with it"""
    c = Cam(camX=0.0, camH=2.2, hor=450)
    img = backdrop(450, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=12)
    tk = 1.1
    kx = lerp(-2.6, -0.5, clamp(u / tk))
    if u < tk:
        hx = lerp(1.6, 0.5, clamp(u / tk))
        put(img, c, kai_st(pose="run", phase=t * 2.6, view="front", mouth="flat"), kx, 7.6)
        put(img, c, hero_st(pose="kick" if u > tk - .3 else "ready", phase=clamp((u - tk + .3) / .3), mouth="flat"), hx, 7.7)
        kp14 = lambda v: (lerp(-2.6, -0.5, clamp(v / tk)), 7.6)
        bx14, bz14 = dribble(kp14, u, 0.0, tk, P=.45, fx=.45, fz=-.1)
        ball_at(img, c, bx14, bz14, 0.11)
        tag(img, c, kx, 7.6, "KAI", KAIC); tag(img, c, hx, 7.7, "YOU", YOUC)
    else:
        w = clamp((u - tk) / 1.2)
        put(img, c, kai_st(pose="hurt", mouth="open"), -0.5 - .3 * w, 7.6, sh=.5)
        hx, hz = 0.5 + 1.6 * w, 7.7 + 2.5 * w
        put(img, c, hero_st(view="back", pose="run", phase=t * 2.6), hx, hz)
        hp14 = lambda v: (0.5 + 1.6 * clamp((v - tk) / 1.2), 7.7 + 2.5 * clamp((v - tk) / 1.2))
        ball_at(img, c, *dribble(hp14, u, tk, 99, P=.45, fx=.3, fz=.4), 0.11)
        sprite_at(img, c, hero_st(view="back", pose="run", phase=t * 2.6), hx, hz, height_m=1.6)
        tag(img, c, hx, hz, "YOU", YOUC)
        if u - tk < .3:
            x, y = c.p(0.1, 7.6, 0.2)
            glow_ring(img, x, y, 40 + 160 * (u - tk) / .3, .9 * (1 - (u - tk) / .3), (255, 255, 210))
            impact_lines(img, x, y, T + tk, t, 10)
    lower("89' · BALL WON", "YOU STEAL IT FROM KAI", spring(u - tk - .2, 13, 7))
    return cam(img, 1.15, FW / 2, 900)


def s15_two_v_one(t, u, T):
    """elevated wide: Leo abandons his goal (empty net behind), you on the ball, Dante alone at the far goal"""
    c = Cam(camX=0.0, camH=8.0, hor=360)
    img = backdrop(360, stadium=True)
    pitch_persp(img, c, Zgoal=44)
    goal3d(img, c, 44)
    v = clamp(u / T)
    lz = lerp(2.0, 18.0, v)
    put(img, c, dante_gk(pose="ready"), 0.0, 43.0)
    put(img, c, kai_st(view="back", pose="run", phase=t * 2.6, look=-1), 1.8, lerp(15.0, 22.0, v))
    put(img, c, leo_gk(view="back", pose="run", phase=t * 2.8), -2.8, lz)
    hz15 = lerp(19.0, 25.5, v)
    ball_at(img, c, 1.0, hz15 + .9 + .5 * (1 - (1 - (u % .5) / .5) ** 3) - .25, 0.11)
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6), 0.8, hz15)
    if u > 1.2:
        x, y = c.p(-2.8, lz, 2.6); label(x, y - 20, "LEO", B_)
    if u > 2.2:
        label(FW / 2, 1200, "OUR GOAL · EMPTY", R_)
    big_word("2 v 1", Y_, 560, spring(u - 2.6, 13, 7), 80) if u > 2.6 else None
    return img


def s16_front(t, u, T):
    """over your shoulder: Dante coming out, Leo free on your left, Kai beaten behind"""
    dz = lerp(41.0, 34.0, ease_in_out(clamp(u / T)))
    img, c = B.over_shoulder(t, None, X_d=None, leo_xz=(-3.2, lerp(9.0, 14.0, clamp(u / T))),
                             leo_sp=leo_gk(view="back", pose="run", phase=t * 2.8, look=1),
                             kai_xz=(0.0, dz), kai_sp=dante_gk(pose="run", phase=t * 2.4), Zg=42, mates=False)
    ring_on_grass(img, c, 0.0, dz, .9, col=(230, 60, 60))
    x, y = c.p(0.0, dz, 2.4); label(x + 70, y - 20, "DANTE", R_)
    if u > 1.8:
        x, y = c.p(-3.2, lerp(9.0, 14.0, clamp(u / T)), 2.4); label(x, y - 30, "LEO · FREE", B_)
    f = (u % .55) / .55
    ball_at(img, c, 0.8, 3.35 + .5 * (1 - (1 - f) ** 3), 0.11)
    sprite_at(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=-1 if u > 1.6 else 0), 0.0, 2.6, height_m=1.6)
    lower("89' · 1–1", "ONLY THE SCORER STAYS", spring(u - .3, 13, 7))
    return img


def s17_choice(t, u, T):
    img, c = B.over_shoulder(t, None, X_d=None, leo_xz=(-3.2, 14.0), leo_sp=leo_gk(view="back", pose="stand", look=1),
                             kai_xz=(0.0, 34.0), kai_sp=dante_gk(pose="ready"), Zg=42, mates=False)
    shoot = arc((0.4, 3.2, 0.1), (1.7, 41.8, 1.2), apex=0.8)
    pas = arc((0.4, 3.2, 0.1), (-3.0, 13.8, 0.1), apex=0.3)
    a1, a2 = clamp(u / .8), clamp((u - 1.4) / .8)
    if a1 > 0:
        pretty_arc(img, c, shoot, a1)
        if a1 >= 1:
            x, y = c.p(1.7, 41.8, 2.6); label(x + 30, y - 20, "SHOOT · YOUR GOAL", Y_)
    if a2 > 0:
        pretty_arc(img, c, pas, a2, col=T_)
        if a2 >= 1:
            x, y = c.p(-3.2, 14.0, 2.4); label(x + 30, y - 30, "PASS · HIS GOAL", T_)
    ring_on_grass(img, c, 0.0, 34.0, .9, col=(230, 60, 60))
    ball_at(img, c, 0.8, 3.5, 0.11)
    sprite_at(img, c, hero_st(view="back", pose="stand"), 0.0, 2.6, height_m=1.6)
    return img


def _pic(kind):
    bg = backdrop(430, stadium=True)
    cc = Cam(camX=0.0, camH=2.3, hor=430)
    pitch_persp(bg, cc, Zgoal=20); goal3d(bg, cc, 20)
    sprite_at(bg, cc, dante_gk(pose="ready"), 0.0, 16.0, height_m=1.6)
    sprite_at(bg, cc, leo_gk(view="back", pose="run", phase=.3), -3.0, 10.0, height_m=1.6)
    if kind == "EGO":
        pretty_arc(bg, cc, arc((0.3, 4.0, 0.1), (1.6, 19.8, 1.2), apex=0.6), 1.0)
    else:
        pretty_arc(bg, cc, arc((0.3, 4.0, 0.1), (-2.8, 9.8, 0.1), apex=0.3), 1.0, col=T_)
    sprite_at(bg, cc, hero_st(view="back", pose="stand"), 0.0, 3.4, height_m=1.6)
    return bg.crop((60, 300, 660, 1120)).resize((240, 328), Image.NEAREST).crop((0, 40, 240, 250))


B._pic = _pic


def s18_vote(t, u, T):
    img = ep6.navy_bg()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 330, 630, 396], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
    word = "EGO" if int(u / 1.2) % 2 == 0 else "TEAM"
    n = int(len(word) * clamp((u % 1.2) / 0.6))
    ui(lambda im: ImageDraw.Draw(im).text((122, 363), word[:n] + ("|" if int(t * 4) % 2 else ""), font=font(800, 30), fill=Y_, anchor="lm"))
    for i, (x, lab, col, s1, s2) in enumerate(((200, "EGO", Y_, "SHOOT PAST DANTE", "YOU STAY · LEO GOES HOME"),
                                               (520, "TEAM", T_, "PASS · EMPTY NET", "LEO STAYS · YOU GO HOME"))):
        k = spring(u - i * .12, 13, 7)
        if k < .05:
            continue
        navy_card(img, x - 148, 470, x + 148, 830, col, k)
        if k > .7:
            img.alpha_composite(_pic(lab), (x - 120, 490))
            ui(lambda im, x=x, lab=lab, col=col, s1=s1, s2=s2: (
                ImageDraw.Draw(im).text((x, 750), lab, font=font(800, 52), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL),
                ImageDraw.Draw(im).text((x, 862), s1, font=font(700, 17), fill=(220, 224, 240), anchor="mm"),
                ImageDraw.Draw(im).text((x, 888), s2, font=font(800, 16), fill=col, anchor="mm")))
    return img


SCENE_FNS = [s01_pass, s02_goal, s03_score, s04_swap, s05_rule, s06_gloves, s07_52, s08_58, s09_66, s10_73, s11_81, s12_87,
             s13_89, s14_win, s15_two_v_one, s16_front, s17_choice, s18_vote]
B.SCENES = [(a, b - a, f) for (a, b, *_), f in zip(LINES, SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, B.s_outro)]
B.UI_SCENES = {s03_score, s04_swap, s05_rule, s13_89, s18_vote, B.s_outro}
B.MULTI = {s01_pass: [.1, .8], s02_goal: [.3, .85], s04_swap: [.85], s05_rule: [.9], s06_gloves: [.38, .85], s07_52: [.4, .75], s08_58: [.4, .8],
           s09_66: [.3, .42, .52, .7], s10_73: [.45, .7], s11_81: [.4, .7], s12_87: [.6], s14_win: [.6], s15_two_v_one: [.85],
           s16_front: [.7], s17_choice: [.95], s18_vote: [.6]}

if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        os.makedirs(sys.argv[2], exist_ok=True)
        B.storyboard(sys.argv[2])
    elif sys.argv[1] == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for x in sys.argv[3].split(","):
            B.frame(float(x)).save(f"{sys.argv[2]}/t{float(x):05.2f}.png")
