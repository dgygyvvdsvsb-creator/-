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
    (27.0, 31.0, "SIXTY-SIXTH. / KAI BLOCKS / YOUR SHOT.", {"BLOCKS"}, R_),
    (31.0, 35.0, "SEVENTY-THIRD. / KAI ONE ON ONE / WITH LEO… / SAVE!", {"SAVE!"}, G_),
    (35.0, 39.0, "EIGHTY-FIRST. / YOUR CHIP… / DANTE TIPS IT OVER.", {"CHIP…", "OVER."}, Y_),
    (39.0, 42.0, "EIGHTY-SEVENTH. / KAI FROM DISTANCE… / POST!", {"POST!"}, R_),
    (42.0, 45.0, "EIGHTY-NINTH. / STILL ONE–ONE.", {"EIGHTY-NINTH.", "ONE–ONE."}, R_),
    (45.0, 48.0, "YOU WIN THE BALL / FROM KAI.", {"WIN"}, G_),
    (48.0, 52.0, "AND LEO / LEAVES HIS GOAL. / TWO ON ONE.", {"LEAVES", "TWO"}, B_),
    (52.0, 56.0, "ONLY DANTE / IN FRONT. / LEO'S FREE / ON YOUR LEFT.", {"DANTE", "FREE"}, B_),
    (56.0, 60.0, "SHOOT, AND IT'S / YOUR GOAL. / PASS, AND IT'S HIS.", {"SHOOT,", "PASS,"}, Y_),
    (60.0, 63.0, "EGO OR TEAM? / COMMENT BELOW.", {"EGO", "TEAM?"}, Y_),
]
PLAN_END, TOTAL = 63.0, 65.0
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
    """behind Leo: the ball dies on his boot, Kai rushes out, Leo chips him"""
    c = Cam(camX=0.0, camH=1.8, hor=470)
    img = backdrop(470, stadium=True)
    pitch_persp(img, c, Zgoal=18)
    goal3d(img, c, 18)
    hit, chip = .6, 1.4
    drop = arc((-3.5, 1.0, 6.0), (0.25, 5.9, 0.4), apex=0.0)
    kz = lerp(17.6, 11.5, ease_in_out(clamp((u - hit) / (chip - hit))))
    if u < chip + .1:
        put(img, c, kai(pose="run" if u > hit else "ready", phase=t * 2.6), -0.4, kz)
    else:
        keeper_world(img, c, -0.4, 11.5, -1, clamp((u - chip - .1) / 1.0) * .5, sprite=kai(pose="reach", mouth="open"))
    lob = arc((0.3, 6.1, 0.1), (0.5, 18.3, 1.2), apex=3.2)
    if u < hit:
        a = clamp(u / hit) ** 1.3
        ball_trail(img, c, drop, a, .15); ball_at(img, c, *at(drop, a), shadow_=False)
    elif u < chip:
        ball_at(img, c, 0.3, 6.1, 0.11)
        if u < hit + .3:
            bx, by = c.p(0.25, 5.9, 0.4)
            glow_ring(img, bx, by, 40 + 200 * (u - hit) / .3, .9 * (1 - (u - hit) / .3), (255, 255, 210))
    else:
        a = clamp((u - chip) / .9)
        pretty_arc(img, c, lob, a); ball_trail(img, c, lob, a, .12); ball_at(img, c, *at(lob, a))
    pose = "kick" if (u < hit + .2 or chip - .15 < u < chip + .25) else "stand"
    sprite_at(img, c, leo(view="back", pose=pose, phase=.3 if u < chip - .15 else clamp((u - chip + .15) / .3) * .6), -0.9, 5.2, height_m=1.6)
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
    c = Cam(camX=0.0, camH=1.5, hor=500)
    img = backdrop(500, stadium=True)
    pitch_persp(img, c, Zgoal=None)
    k = ease_in_out(clamp((u - .5) / 1.4))
    put(img, c, hero(mouth="flat", gloves=k < .5), -0.75, 4.2, sh=.45)
    put(img, c, leo_gk(mouth="smile") if k >= .5 else leo(mouth="flat"), 0.75, 4.2, sh=.45)
    if 0 < k < 1:
        x, y = c.p(lerp(-0.45, 0.45, k), 4.15, 0.85 + .2 * math.sin(k * math.pi))
        d = ImageDraw.Draw(img)
        for ox in (-22, 10):
            d.rounded_rectangle([x + ox, y - 16, x + ox + 26, y + 18], 6, fill=ORANGE, outline=OL, width=3)
    lower("2ND HALF", "LEO IN GOAL · YOU UP FRONT", spring(u - .3, 13, 7))
    return cam(img, 1.0 + .05 * clamp(u / T), FW / 2, 900)


# ================================================================== SECOND HALF (only the 4 of them)
def minute_tag(m):
    lower(f"{m} · YOU 1–1 BLOCK D", "2ND HALF")


def s07_52(t, u, T):
    """you take Kai on, go past him, shoot — Dante flies and saves"""
    img, c = set_attack(Zg=17, camH=2.0, hor=450)
    beat, shot = 1.1, 1.9
    hz = lerp(3.5, 9.0, clamp(u / shot))
    hx = lerp(0.0, -1.4, ease_in_out(clamp((u - .6) / .8)))
    kx = 0.0 + .5 * clamp((u - .6) / .6)
    kz = lerp(8.0, 8.4, clamp(u / beat))
    if u < beat:
        put(img, c, kai_st(pose="ready"), kx, kz)
    phase = clamp((u - shot - .05) / 1.4)
    keeper_world(img, c, 0.0, 16.6, 1, phase if u > shot else 0.0, sprite=dante_gk(pose="ready") if u < shot + .1 else
                 (dante_gk(pose="reach", mouth="open") if phase < .68 else dante_gk(pose="catch")))
    if u >= beat:
        put(img, c, kai_st(view="back", pose="run", phase=t * 2.6, look=-1), kx + .3, kz - .4 * (u - beat))
    put(img, c, hero_st(view="back", pose="kick" if shot - .1 < u < shot + .25 else "run",
                        phase=clamp((u - shot + .1) / .3) if shot - .1 < u < shot + .25 else t * 2.6), hx, hz)
    s_path = arc((hx + .3, hz + .4, 0.1), (1.6, 16.7, 1.0), apex=0.3)
    if u < shot:
        ball_at(img, c, hx + .35, hz + .5, 0.11)
    else:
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
    s_path = arc((kx - .2, kz + .4, 0.1), (-1.6, 16.7, 0.9), apex=0.3)
    if u < shot:
        ball_at(img, c, kx - .3, kz + .5, 0.11)
    else:
        a = clamp((u - shot) / .35)
        if a < 1 or phase < .3:
            ball_trail(img, c, s_path, a, .2); ball_at(img, c, *at(s_path, a))
    lower("58' · LEO IN GOAL", "SAVE 1", spring(u - shot - .4, 13, 7))
    return cam(img, 1.05, FW / 2, 820)


def s09_66(t, u, T):
    """side broadcast: your shot, Kai slides in and blocks it"""
    c = Cam(camX=0.0, camH=2.6, hor=440)
    img = backdrop(440, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=14)
    shot, block = 1.5, 1.75
    hx = lerp(-2.6, -0.6, clamp(u / shot))
    put(img, c, hero_st(pose="kick" if shot - .1 < u < shot + .3 else "run",
                        phase=clamp((u - shot + .1) / .3) if shot - .1 < u < shot + .3 else t * 2.6, look=1), hx, 9.0)
    kx = lerp(2.4, 0.5, clamp(u / block))
    if u < block - .2:
        put(img, c, kai_st(pose="run", phase=t * 2.6), kx, 9.2)
    else:
        # slide tackle: scale the UPRIGHT sprite to 1.6 m first, then tilt it — keeps his real size (no squashing)
        k_ = c.k(9.2); s_ = 1.6 * k_ / 31.0
        sp = kai_st(pose="kick", phase=.5, mouth="open")
        sp = sp.resize((max(1, int(sp.width * s_)), max(1, int(sp.height * s_))), Image.NEAREST)
        sp = sp.rotate(-72, expand=True, resample=Image.NEAREST)         # slide: feet first toward the ball (screen left), head up right
        ground_shadow(img, c, kx, 9.2, .7)
        gx, gy = c.p(kx, 9.2, 0.0)
        img.alpha_composite(sp, (int(gx - sp.width / 2), int(gy - sp.height + 4)))
    if u < shot:
        ball_at(img, c, hx + .45, 8.9, 0.11)
    else:
        a = clamp((u - shot) / (block - shot))
        if u < block:
            ball_at(img, c, lerp(hx + .45, kx - .2, a), 8.9, 0.2)
        else:
            w = clamp((u - block) / .6)
            ball_at(img, c, lerp(kx - .2, kx + 3.0, w), lerp(8.9, 5.0, w), .2 + 1.4 * math.sin(w * math.pi))
            bx, by = c.p(kx - .2, 8.9, 0.3)
            if u - block < .3:
                impact_lines(img, bx, by, T + block, t, 12)
                glow_ring(img, bx, by, 40 + 160 * (u - block) / .3, .9 * (1 - (u - block) / .3), (255, 255, 210))
    big_word("BLOCKED", R_, 470, spring(u - block - .2, 13, 7), 70) if u > block + .2 else None
    dx, dy = shake(t, T + block, .2, 8)
    minute_tag("66'")
    return cam(img, 1.12, FW / 2, 900, dx, dy)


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
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=1), rx - 1.8, rz - 2.2)   # chasing: head turned RIGHT to Kai
    put(img, c, kai_st(view="back", pose="kick" if shot - .05 < u < shot + .2 else "run",
                       phase=clamp((u - shot + .05) / .2) if shot - .05 < u < shot + .2 else t * 2.6), rx, rz)
    if u < shot:
        ball_at(img, c, rx - .3, rz + .3, 0.11)
    else:
        sh_ = arc((rx - .2, rz + .4, 0.1), (-0.2, lz - .05, 0.45), apex=.1)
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
        w = clamp((u - chip - .2) / .9)
        dzz = lerp(14.5, 17.3, w)
        yy = .9 * math.sin(w * math.pi * .8)
        ground_shadow(img, c, 0.2, dzz, .5)
        sprite_at(img, c, dante_gk(pose="reach", mouth="open"), 0.2, dzz, Y=yy, height_m=1.6)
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
    put(img, c, leo_gk(pose="ready" if u < shot + .2 else "reach", mouth="open"), lerp(0, .6, clamp((u - shot) / .4)), 23.5)
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6, look=1), -1.8, 10.5)
    put(img, c, kai_st(view="back", pose="kick" if shot - .1 < u < shot + .25 else "stand",
                       phase=clamp((u - shot + .1) / .3)), 0.6, 8.0)
    path = arc((0.4, 8.4, 0.1), (2.45, 24.0, 1.1), apex=1.0)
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
    """side mid shot: you nick the ball off Kai"""
    c = Cam(camX=0.0, camH=2.2, hor=450)
    img = backdrop(450, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=12)
    tk = 1.1
    kx = lerp(-2.4, -0.3, clamp(u / tk))
    hx = lerp(2.0, 0.4, clamp(u / tk))
    if u < tk:
        put(img, c, kai_st(pose="run", phase=t * 2.6, view="front"), kx, 7.6)
        put(img, c, hero_st(pose="run", phase=t * 2.6), hx, 7.9)
        ball_at(img, c, kx + .45, 7.5, 0.11)
    else:
        w = clamp((u - tk) / 1.0)
        put(img, c, kai_st(pose="stand", mouth="open"), -0.3 - .2 * w, 7.6)
        put(img, c, hero_st(pose="run", phase=t * 2.6, mouth="open"), 0.4 + 2.2 * w, 7.9)
        ball_at(img, c, 0.9 + 2.2 * w, 7.8, 0.11)
        if u - tk < .3:
            x, y = c.p(0.1, 7.6, 0.2)
            glow_ring(img, x, y, 40 + 160 * (u - tk) / .3, .9 * (1 - (u - tk) / .3), (255, 255, 210))
            impact_lines(img, x, y, T + tk, t, 10)
    lower("89' · BALL WON", "YOU", spring(u - tk - .2, 13, 7))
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
    put(img, c, leo_gk(view="back", pose="run", phase=t * 2.8), -4.0, lz)
    put(img, c, hero_st(view="back", pose="run", phase=t * 2.6), 0.8, lerp(19.0, 25.5, v))
    ball_at(img, c, 1.1, lerp(19.6, 26.1, v), 0.11)
    if u > 1.2:
        x, y = c.p(-4.0, lz, 2.6); label(x, y - 20, "LEO", B_)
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
    ball_at(img, c, 0.4, 3.2, 0.11)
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
    ball_at(img, c, 0.4, 3.2, 0.11)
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
B.MULTI = {s01_pass: [.1, .8], s02_goal: [.3, .85], s04_swap: [.85], s05_rule: [.9], s07_52: [.4, .75], s08_58: [.4, .8],
           s09_66: [.6], s10_73: [.45, .7], s11_81: [.4, .7], s12_87: [.6], s14_win: [.6], s15_two_v_one: [.85],
           s16_front: [.7], s17_choice: [.95], s18_vote: [.6]}

if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        os.makedirs(sys.argv[2], exist_ok=True)
        B.storyboard(sys.argv[2])
    elif sys.argv[1] == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for x in sys.argv[3].split(","):
            B.frame(float(x)).save(f"{sys.argv[2]}/t{float(x):05.2f}.png")
