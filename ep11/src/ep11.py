"""EP11 'The Secret' — animated episode (EP9/EP10 look).
python3 ep11.py 0.0,3.2,... sheet.png   -> contact sheet of frames at those times"""
import sys, math, random, os, json
import numpy as np
from sb11 import *
import sb11
sb11.NOCAP[0] = True

R_, G_, BLUE = (240, 80, 80), (110, 222, 120), (92, 196, 252)

LINES = [
    (0.0, 2.0, "YOU SAVED IT. / AND THAT'S / THE WORST PART.", {"SAVED", "WORST"}, R_),
    (2.0, 5.0, "BEFORE TONIGHT ENDS, / RAFA TELLS YOU / ONE SECRET.", {"SECRET"}, C_Y),
    (5.0, 7.0, "MOST OF YOU SAID: / SAVE IT.", {"SAVE", "IT"}, C_Y),
    (7.0, 10.0, "LAST KICK. / BENALI. / THE CANNON. / RAIN.", {"CANNON"}, C_O),
    (10.0, 13.0, "HE ALWAYS / HITS IT HIGH. / ALWAYS.", {"HIGH", "ALWAYS"}, C_O),
    (13.0, 16.0, "SO YOU / STAY UP… / AND WAIT.", {"UP", "WAIT"}, C_Y),
    (16.0, 18.5, "HE LOOKS / AT YOUR / TOP CORNER.", {"TOP", "CORNER"}, C_Y),
    (18.5, 21.5, "THEN HE HITS IT / LOW. HARD. / YOUR LEFT.", {"LOW", "LEFT"}, R_),
    (21.5, 23.5, "YOU DROP / LIKE A STONE.", {"DROP", "STONE"}, C_Y),
    (23.5, 25.5, "BOTH GLOVES. / ON THE BALL.", {"GLOVES", "BALL"}, C_Y),
    (25.5, 27.5, "IT DOESN'T / MOVE.", {"MOVE"}, C_Y),
    (27.5, 30.5, "FINAL WHISTLE. / ONE–ONE. / BLOCK S SURVIVES.", {"SURVIVES"}, G_),
    (30.5, 33.0, "THEN THE SCREEN / REMEMBERS / THE RULE.", {"RULE"}, R_),
    (33.0, 36.0, "RAFA. / NUMBER THIRTEEN. / YOU GO HOME.", {"RAFA", "HOME"}, R_),
    (36.0, 39.0, "NOBODY CELEBRATES. / NOT EVEN YOU.", {"NOBODY"}, C_Y),
    (39.0, 42.0, "RAFA PACKS / HIS BAG. / NO GLOVES INSIDE.", {"GLOVES"}, C_O),
    (42.0, 44.5, "AT THE GATE, / HE STOPS.", {"STOPS"}, C_Y),
    (44.5, 47.0, "YOU WALK OVER. / YOU OWE / HIM THAT.", {"OWE"}, C_Y),
    (47.0, 50.0, "HE GIVES YOU / HIS RED / HEADBAND.", {"RED", "HEADBAND"}, R_),
    (50.0, 53.5, "YOUR RANK JUMPS. / TWO HUNDRED TWELVE… / TO NINETY-NINE.", {"NINETY-NINE"}, G_),
    (53.5, 56.5, "TOP HUNDRED. / SAFE. / FOR NOW.", {"SAFE"}, G_),
    (56.5, 59.0, "THEN RAFA / WHISPERS / THE SECRET.", {"SECRET"}, C_Y),
    (59.0, 62.0, "THE MAN / BEHIND THE MASK… / HAS A PHOTO.", {"MASK", "PHOTO"}, C_Y),
    (62.0, 65.0, "A YOUNG KEEPER. / ORANGE GLOVES. / RED STRING.", {"ORANGE", "RED"}, C_O),
    (65.0, 67.0, "YOUR GRANDAD.", {"GRANDAD"}, C_Y),
    (67.0, 71.0, "DO YOU TELL / GRANDAD TONIGHT… / OR ASK / THE MASK FIRST?", {"GRANDAD", "MASK"}, C_Y),
    (71.0, 72.5, "COMMENT BELOW.", {"COMMENT"}, C_Y),
]
PLAN_END = 72.5
TOTAL = 75.0


def chunks_of(text):
    return [c.split() for c in text.split("/")]


# ------------------------------------------------------------------ cache
_BG = {}


def bg(key, fn):
    if key not in _BG:
        _BG[key] = fn()
    return _BG[key].copy()


def _mk_chk():
    im = new(); checker(im); return im


def _mk_wall():
    im = new(); wall(im, FH); return im


def still(fn):
    return bg(fn.__name__, lambda: fn().convert("RGBA"))


def ease(x):
    return ease_in_out(clamp(x))


def arc(p0, p1, h, k):
    k = clamp(k)
    return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - 4 * h * k * (1 - k))


def push(img, u, T, z=0.08, cx=FW / 2, cy=FH / 2):
    return cam(img, 1 + z * ease(u / T), cx, cy)


# ================================================================== scenes f(u, T)
def s_h_sig(u, T):
    img = bg("sig", lambda: lowdive.frame(text=False).convert("RGBA"))
    tint(img, (220, 0, 0), 38 if int(u / 0.1) % 2 == 0 else 18)
    return push(img, u, T, 0.12, 560, 860)


def s_h_gloves(u, T):
    img = still(p11)
    return push(img, u, T, 0.15, FW / 2, 640)


def s_h_mask(u, T):
    img = bg("wall", _mk_wall)
    mask_face(img, FW / 2 + (6 if int(u * 30) % 3 == 0 else 0), 640, 10.5, tint=True)
    tint(img, (220, 0, 0), 40)
    return push(img, u, T, 0.1, FW / 2, 640)


def s_h_rafa(u, T):
    img = bg("cry", lambda: (lambda im: (wall(im, 360), turf(im, 360, line=False), im)[2])(new()))
    sp = rafa(mouth="sad", gloves=False)
    paste(img, sp, 30, FW / 2, 1700)
    top = 1700 - sp.height * 30
    d = ImageDraw.Draw(img)
    for ex in (9, 13):
        x = FW / 2 - sp.width * 15 + ex * 30
        L = (u * 200) % 150
        d.rectangle([x, top + 15 * 30, x + 29, top + 15 * 30 + 30 + L], fill=(120, 190, 255))
    return push(img, u, T, 0.1, FW / 2, 700)


def s_bench(u, T):
    def mk():
        im = new(); wall(im, 560); turf(im, 560, ly=760)
        d = ImageDraw.Draw(im)
        for x in (90, 600):
            d.rectangle([x, 1060, x + 26, 1250], fill=OL); d.rectangle([x + 5, 1060, x + 21, 1250], fill=(120, 80, 50))
        d.rectangle([40, 1030, 680, 1066], fill=OL); d.rectangle([44, 1034, 676, 1062], fill=(160, 110, 66))   # seat, behind him
        shadow(im, 360, 1250, 560, 40)
        return im
    img = bg("bench2", mk)
    sp = rafa(pose="sit", mouth="flat", gloves=False, blink=1.4 < u < 1.5)
    S_ = 18
    # hips (sprite row 28) on the seat top (y 1040), shins hanging to the grass
    paste(img, sp, S_, 360, 1040 + (sp.height - 28) * S_ + 3 * math.sin(u * 3))
    vignette(img, a=120)
    return push(img, u, T, 0.25, 360, 900)


def s_vote(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 380), "MOST OF YOU SAID", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    k = spring(clamp(u / 0.4))
    x, y, w, h = 200, 450 + 300 * (1 - k), 320, 400
    d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], 22, fill=C_Y)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(34, 30, 70))
    paste(img, hero(pose="reach"), 6, x + 140, y + 340, rot=-30)
    paste(img, rafa(mouth="sad", gloves=False), 5, x + 250, y + 330)
    if u > 0.6:
        c = spring(clamp((u - 0.6) / 0.3)); r = 45 * c
        d.ellipse([x + w - 25 - r, y + 15 - r, x + w - 25 + r, y + 15 + r], fill=(60, 200, 90), outline=OL, width=5)
        if c > 0.8:
            d.line([(x + w - 45, y + 15), (x + w - 28, y + 33), (x + w + 2, y - 5)], fill=C_W, width=10)
    d.text((FW / 2, y + h + 60), "SAVE IT", font=font(800, 48), fill=C_Y, anchor="mm", stroke_width=5, stroke_fill=OL)
    return img


GL_Y, BAR_Y, POST_L, POST_R = 1150, 770, 6, 714      # goal line, crossbar, posts (keeper scale 8)
SPOT = (FW / 2, 650)
BEN_X = FW / 2 - 28                                  # Benali stands behind-left of the ball, strikes with his LEFT foot (screen-right)


def pen_bg():
    im = new((16, 18, 28)); wall(im, 400); tint(im, (0, 0, 20), 90)
    crowd_rows(im, 370, 1, seed=31, scale=3); tint(im, (0, 0, 20), 60)
    turf(im, 400, line=False)
    d = ImageDraw.Draw(im)
    d.line([(0, 560), (FW, 560)], fill=(236, 240, 236), width=4)                    # 18-yard line far away
    d.ellipse([SPOT[0] - 7, SPOT[1] - 4, SPOT[0] + 7, SPOT[1] + 4], fill=(236, 240, 236))
    d.rectangle([0, GL_Y, FW, GL_Y + 8], fill=(236, 240, 236))                     # goal line at the keeper
    return im


def goal_frame(img):
    """posts and crossbar around the keeper + the back net between us and him"""
    d = ImageDraw.Draw(img)
    for x in (POST_L, POST_R):
        d.rectangle([x - 12, BAR_Y - 12, x + 12, GL_Y + 6], fill=OL); d.rectangle([x - 8, BAR_Y - 8, x + 8, GL_Y + 4], fill=(250, 250, 252))
    d.rectangle([POST_L - 12, BAR_Y - 12, POST_R + 12, BAR_Y + 12], fill=OL)
    d.rectangle([POST_L - 8, BAR_Y - 8, POST_R + 8, BAR_Y + 8], fill=(250, 250, 252))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)
    for x in range(-80, FW + 80, 40):                                              # back net, close to the lens
        nd.line([(lerp(FW / 2, x, 0.82), BAR_Y + 20), (x, FH)], fill=(255, 255, 255, 55), width=3)
    for y in range(BAR_Y + 20, FH, 40):
        nd.line([(0, y), (FW, y)], fill=(255, 255, 255, 55), width=3)
    nd.line([(POST_L, BAR_Y), (-60, 560)], fill=(255, 255, 255, 120), width=6)       # side-net stanchions toward us
    nd.line([(POST_R, BAR_Y), (FW + 60, 560)], fill=(255, 255, 255, 120), width=6)
    img.alpha_composite(ov)


def benali_far(img, pose="stand", phase=0.0, **kw):
    sp = benali(pose=pose, phase=phase, **kw)
    paste(img, sp, 5, BEN_X, SPOT[1] - 4)


def s_penalty(u, T):
    img = bg("pen2", pen_bg)
    if u < 1.0:                                     # he dribbles in: little touches with his LEFT foot, the ball rolls ahead
        k = ease(u)
        bx = lerp(BEN_X + 110, BEN_X, k)
        by_ = SPOT[1] - 4 - 30 * (1 - k)
        paste(img, benali(pose="run", phase=u * 3), 5, bx, by_)
        tap = (u * 3.0) % 1.0                                                 # a touch every 0.33 s
        lead = 10 + 26 * ease_out(clamp(tap / 0.6)) - 16 * clamp((tap - 0.6) / 0.4)
        ball_x = lerp(bx + 28, SPOT[0], clamp((u - 0.7) / 0.3)) - lead * (1 - clamp((u - 0.7) / 0.3))
        ball(img, ball_x, lerp(SPOT[1] - 30 * (1 - k), SPOT[1], clamp((u - 0.7) / 0.3)), 1.6)
    else:
        benali_far(img, blink=2.2 < u < 2.3)
        ball(img, SPOT[0], SPOT[1], 1.6)
    paste(img, hero(view="back", pose="ready"), 8, FW / 2 + 4 * math.sin(u * 2.2), GL_Y + 4)
    goal_frame(img)
    rain(img, u, a=80)
    vignette(img, a=150)
    beat = 1 + 0.02 * max(0, math.sin(u * 2 * math.pi * 1.2)) ** 8
    return cam(img, beat * (1 + 0.05 * u / T), FW / 2, 900)


def s_profile(u, T):
    img = new((44, 24, 14))
    k = ease_out(clamp(u / 0.4))
    lay = new((44, 24, 14))
    profile_card(lay, 330, benali, "YOUSSEF BENALI", "ST · \"THE CANNON\"", "B",
                 [("AGE", "16"), ("HEIGHT", "1.83 m"), ("FROM", "Marseille"), ("WEAPON", "Volley")], "Always hits it high.", C_O)
    img.alpha_composite(lay, (int(-FW * (1 - k)), 0))
    if u > 0.6:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 680, FW, 1030], fill=(10, 10, 16))
        d.text((FW / 2, 760), "SHOT", font=font(800, 40), fill=C_W, anchor="mm")
        c = spring(clamp((u - 0.6) / 0.35))
        d.text((FW / 2, 840), "S+", font=font(800, max(8, int(110 * c))), fill=C_Y, anchor="mm", stroke_width=6, stroke_fill=OL)
        ring(img, FW / 2, 840, 110 + 8 * math.sin(u * 8), C_Y, 220, 10)
        if u > 1.4:
            d.text((FW / 2, 985), "HIGH 99%", font=font(800, 34), fill=C_O, anchor="mm")
    return push(img, u, T, 0.1, FW / 2, 700)


def s_wait(u, T):
    def mk():
        im = stadium_night()
        goal_front(im, FW / 2, 1180, 700, 380, depth=60)
        d = ImageDraw.Draw(im); d.rectangle([0, 1180, FW, 1190], fill=(236, 240, 236))
        return im
    img = bg("wait2", mk)
    hop = abs(math.sin(u * 5)) * 18
    shadow(img, FW / 2, 1188, 160)
    paste(img, hero(pose="ready", mouth="flat", blink=1.9 < u < 2.0), 9, FW / 2, 1186 - hop)
    rain(img, u, a=80)
    return push(img, u, T, 0.35, FW / 2, 1000)


def s_eyes(u, T):
    img = still(p07)
    return push(img, u, T, 0.15, 470, 700)


def s_low(u, T):
    img = bg("pen2", pen_bg)
    kick = 0.45
    p0 = (SPOT[0], SPOT[1])
    p1 = (330, 860)                                 # curl: bends toward the keeper's left, wide of his body
    p2 = (60, GL_Y - 40)                            # left corner, low
    if u < kick:
        benali_far(img, pose="strikeF", phase=lerp(0.0, 0.5, u / kick))
        ball(img, SPOT[0], SPOT[1], 1.6)
        hero_x = FW / 2
        step = ease(clamp(u / kick))
    else:
        step = 1.0
        benali_far(img, pose="strikeF", phase=lerp(0.55, 1.0, clamp((u - kick) / 0.3)))
        g = u - kick
        f = 0.6 * clamp(g / 0.3) if g < 0.3 else 0.6 + 0.12 * (1 - math.exp(-(g - 0.3) * 2.0))   # fast… then time slows, still in front of him
        bez = lambda q: ((1 - q) ** 2 * p0[0] + 2 * (1 - q) * q * p1[0] + q * q * p2[0],
                         (1 - q) ** 2 * p0[1] + 2 * (1 - q) * q * p1[1] + q * q * p2[1])
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(18):                                                       # curling trail + spray off the wet grass
            q = f - k * 0.018
            if q > 0:
                sx, sy = bez(q)
                w = 3 + 14 * q
                d.ellipse([sx - w, sy - w * 0.5, sx + w, sy + w * 0.5], fill=(200, 230, 255, int(180 - k * 9)))
        bx, by = bez(f)
        sz = lerp(1.6, 6.5, f ** 1.3)
        shadow(img, bx + 4, by + sz * 6.5 - 2, sz * 16, sz * 3.2, 130)             # on the grass: it skids, it doesn't fly
        ball(img, bx, by, sz)
        speed(img, bx, by, n=18, a=110, r0=60, r1=420, seed=int(u * 25))
        if g < 0.07:
            img = flash(img, 0.35)
        hero_x = FW / 2 - 40 * clamp((g - 0.3) / 0.6)                            # he starts to shift his weight left
    # off his line: ~1 m forward (smaller, higher), the goal frame stays behind him
    paste(img, hero(view="back", pose="run" if step < 1 else "ready", phase=u * 3), 8 if step < 0.5 else 7, hero_x, GL_Y + 4 - 90 * step)
    shadow(img, hero_x, GL_Y + 8 - 90 * step, 110, 20, 90)
    goal_frame(img)
    rain(img, u * (1 if u < kick + 0.3 else 0.4), a=80)
    dx, dy = shake(u, kick, 0.25, 12)
    if u > kick + 0.3:
        vignette(img, (0, 0, 30), 120)                                            # slow-motion cue
    return cam(img, 1 + 0.06 * ease(u / T), FW / 2, 950, dx, dy)


def s_drop(u, T):
    """slow motion side view: push-off from almost upright, rotating along an arc into the low-dive pose, the ball skids in"""
    f = ease(u / T)
    rot = lerp(68, 3, ease(clamp(u / (T * 0.85))))
    dx = lerp(-80, 0, f)
    dy = lerp(-30, -6, f) - 70 * math.sin(math.pi * clamp(u / T))                   # small arc: up off the line, then down
    S_ = 13
    tx, ty = 40 + lowdive.BALL[0] * S_, 1010 - 26 * S_ + lowdive.BALL[1] * S_
    bx, by = lerp(900, tx + 30, f), lerp(ty + 50, ty, f)
    img = lowdive.frame(u * 0.3, text=False, rot=rot, dy=dy, dx=dx, ball_xy=(bx, by), splash=False, ring_on=False).convert("RGBA")
    if u < 0.25:                                                                     # push-off: turf spray from the boots
        d = ImageDraw.Draw(img)
        for k in range(10):
            rr = random.Random(k)
            px, py = 120 + rr.randint(-60, 60), 1000 - rr.randint(0, 80) * (u / 0.25)
            d.rectangle([px - 5, py - 5, px + 5, py + 5], fill=(80, 120, 70))
    return cam(img, 1.14 - 0.1 * f, 400, 820)


def s_catch(u, T):
    land = 0.55
    if u < land:
        img = lowdive.frame(u, text=False, dy=-10 + 10 * (u / land) ** 2, splash=False).convert("RGBA")
    else:
        img = lowdive.frame(u, text=False, dy=40, splash=True).convert("RGBA")
    if u < 0.1:
        img = flash(img, 0.45)
    if land <= u < land + 0.08:
        img = flash(img, 0.3, (200, 230, 255))
    dx, dy = shake(u, land, 0.3, 14)
    return cam(img, 1 + 0.1 * ease(u / T), 560, 860, dx, dy)


def s_macro(u, T):
    def mk():
        im = new((10, 12, 20))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.ellipse([60, 300, 700, 940], fill=(255, 240, 200, 60))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
        return im
    img = bg("macro", mk)
    ball(img, FW / 2, 640, 26)
    g = glove_sprite()
    sq = 4 * math.sin(min(u, 0.4) / 0.4 * math.pi / 2)
    paste(img, g, 22, 180 + sq, 1000, rot=-70)
    paste(img, g.transpose(Image.FLIP_LEFT_RIGHT), 22, 540 - sq, 1000, rot=70)
    d = ImageDraw.Draw(img)
    for k in range(30):                              # raindrops falling in slow motion
        rr = random.Random(k)
        x, y = rr.randint(40, 680), (rr.randint(0, 1280) + u * 90) % 1280
        d.ellipse([x - 5, y - 9, x + 5, y + 9], fill=(170, 210, 255))
    return img


def s_score(u, T):
    img = bg("chk", _mk_chk)
    secs = 1 if u < 0.6 else 0
    scoreboard(img, 470, "1 – 1", f"00:0{secs}", clock_col=G_ if secs == 0 else C_W)
    if u > 0.6:
        c = spring(clamp((u - 0.6) / 0.35))
        d = ImageDraw.Draw(img)
        d.text((FW / 2, 760), "BLOCK S SURVIVES", font=font(800, max(8, int(46 * c))), fill=G_, anchor="mm", stroke_width=6, stroke_fill=OL)
        if u < 0.7:
            img = flash(img, 0.25, (110, 222, 120))
    return push(img, u, T, 0.1, FW / 2, 600)


def s_rule(u, T):
    img = bg("wall", _mk_wall)
    mask_face(img, FW / 2 + (4 if int(u * 30) % 7 == 0 else 0), 600, 9.8, tint=True)
    if int(u / 0.3) % 2 == 0:
        tint(img, (220, 0, 0), 30)
    return push(img, u, T, 0.14, FW / 2, 640)


def s_cross(u, T):
    img = bg("chk", _mk_chk)
    ranking(img, 330, [("#211", "SILVA", "BLOCK B"), ("#212", "S0 · YOU", "BLOCK S"),
                       ("#213", "KANE", "BLOCK A"), ("#13", "MORENO", "BLOCK S")], hi=3)
    d = ImageDraw.Draw(img)
    k = clamp((u - 0.4) / 0.5)
    if k > 0:
        d.line([(90, 700), (lerp(90, 630, k), 700)], fill=(255, 255, 255), width=8)
    if u > 1.0:
        c = spring(clamp((u - 1.0) / 0.3))
        d.text((FW / 2, 840), "GO HOME", font=font(800, max(8, int(64 * c))), fill=R_, anchor="mm", stroke_width=6, stroke_fill=OL)
    dx, dy = shake(u, 0.9, 0.25, 10)
    return cam(img, 1 + 0.1 * ease(u / T), FW / 2, 600, dx, dy)


def s_silent(u, T):
    def mk():
        im = new(); wall(im, 700); turf(im, 700, ly=900)
        return im
    img = bg("silent", mk)
    for x, fn, kw in ((150, einar, {"look": 0}), (360, hero, {"mouth": "sad"}), (570, leo, {"look": -1})):
        paste(img, fn(blink=1.0 < (u + x / 300) % 2.2 < 1.1, **kw), 9, x, 1150 + 2 * math.sin(u * 2 + x))
        shadow(img, x, 1155, 140)
    vignette(img, a=140)
    return push(img, u, T, 0.12, 360, 1000)


def s_locker(u, T):
    img = still(p16)
    return push(img, u, T, 0.25, 360, 820)


def s_gate(u, T):
    img = bg("gate", gate_bg)
    black_car(img, 260, 980, 1.0)
    walk = u < 1.4
    x = lerp(60, 200, clamp(u / 1.4))
    paste(img, rafa(pose="run" if walk else "stand", phase=u * 3, mouth="flat", gloves=False), 8, x, 980)
    return push(img, u, T, 0.06, 300, 900)


def s_walk(u, T):
    img = bg("gate", gate_bg)
    black_car(img, 300, 900, 0.7)
    paste(img, rafa(gloves=False, look=-1), 5, 260, 900)                       # still wears it (hand-over is next)
    f = u / T
    paste(img, hero(view="back", pose="run", phase=u * 2.5, gloves=False), int(lerp(22, 16, f)), 360, lerp(1560, 1380, f))
    return img


def s_headband(u, T):
    img = new((24, 26, 40))
    d = ImageDraw.Draw(img)
    sk, skh = (205, 150, 110), (240, 196, 160)
    k = ease(clamp((u - 0.4) / 1.4))
    d.rounded_rectangle([-40, 640, 330, 760], 40, fill=sk, outline=OL, width=8)
    d.rounded_rectangle([lerp(560, 390, ease(clamp(u / 0.6))), 700, 800, 820], 40, fill=skh, outline=OL, width=8)
    d.rectangle([650, 690, 760, 830], fill=(40, 168, 74))
    d.rectangle([600, 700, 640, 820], fill=(225, 30, 40))
    hx = lerp(240, 400, k); hy = lerp(670, 712, k)
    d.rounded_rectangle([hx, hy, hx + 260, hy + 60], 16, fill=(222, 40, 44), outline=OL, width=6)
    d.line([(hx + 20, hy + 30), (hx + 240, hy + 30)], fill=(255, 120, 120), width=6)
    ring(img, hx + 130, hy + 30, 160, C_Y, int(160 * k), 8)
    return push(img, u, T, 0.1, 400, 720)


def s_rankup(u, T):
    img = bg("chk", _mk_chk)
    k = ease_out(clamp(u / 1.6))
    top = int(lerp(210, 97, k))
    rows = []
    for r in range(top, top + 4):
        rows.append((f"#{r}", ["SILVA", "TANAKA", "OTERO", "KANE", "DIALLO", "ROSSI"][r % 6], "BLOCK " + "ASBCD"[r % 5]))
    you = 2
    rows[you] = (f"#{top + 2}", "S0 · YOU", "BLOCK S")
    ranking(img, 330, rows, hi=you, hi_col=(40, 150, 70), arrow=((FW / 2, 860), f"+{212 - (top + 2)}", G_) if u > 0.2 else None)
    return img


def s_night(u, T):
    def mk():
        im = new((10, 12, 22))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.polygon([(330, 0), (390, 0), (620, 1180), (100, 1180)], fill=(255, 250, 220, 60))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 1000, FW, FH], fill=(30, 60, 40))
        d.ellipse([200, 1080, 520, 1160], fill=(60, 100, 66))
        d.rounded_rectangle([200, 300, 520, 360], 18, fill=(40, 150, 70))
        d.text((FW / 2, 330), "TOP 100 · SAFE", font=font(800, 30), fill=C_W, anchor="mm")
        return im
    img = bg("night2", mk)
    sp = hero(mouth="flat", gloves=False, blink=1.6 < u < 1.7)
    paste(img, sp, 9, 360, 1130)
    left, top = 360 - sp.width * 9 / 2, 1130 - sp.height * 9
    d = ImageDraw.Draw(img)
    hx, hy = left + 3 * 9, top + 25 * 9                       # his right hand (screen-left)
    sway = 6 * math.sin(u * 2.5)
    d.rectangle([hx - 8 + sway / 2, hy, hx + 10 + sway, hy + 70], fill=(222, 40, 44), outline=OL, width=3)   # the red headband, hanging
    if int(u * 7) % 13 == 0:
        tint(img, (0, 0, 0), 60)
    return push(img, u, T, 0.15, 360, 1000)


def s_whisper(u, T):
    img = bg("gate", gate_bg)
    black_car(img, 200, 1300, 1.6)
    paste(img, rafa_nb(mouth="open" if int(u * 5) % 2 else "flat", look=1), 26, 250, 1700)
    vignette(img, a=170)
    return push(img, u, T, 0.18, 250, 1150)


def s_desk(u, T):
    img = still(p23)
    f = ease(u / T)
    return cam(img, lerp(1.45, 1.05, f), lerp(280, 380, f), lerp(420, 720, f))


def s_photo(u, T):
    img = still(p24)
    return push(img, u, T, 0.3, FW / 2, 640)


def s_face(u, T):
    img = bg("wall", _mk_wall)
    paste(img, hero(mouth="open"), 40, FW / 2, 1900)
    speed(img, FW / 2, 700, n=30, a=90, seed=int(u * 20))
    z = 1 + 0.3 * ease_out(clamp(u / 0.6))
    return cam(img, z, FW / 2, 800)


def s_cards(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    if u > 0.3:
        d.rounded_rectangle([FW / 2 - 140, 400, FW / 2 + 140, 444], 14, fill=(220, 50, 50))
        d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for i, (x, col, t1, t2, kind) in enumerate(((70, C_Y, "TELL GRANDAD", "CALL HIM TONIGHT", 0), (380, BLUE, "ASK THE MASK", "GO TO THE SCREEN", 1))):
        k = spring(clamp((u - 0.1 - 0.2 * i) / 0.35))
        if k <= 0.01:
            continue
        y0 = 470 + 300 * (1 - k) + 8 * math.sin(u * 3 + i * 1.6)
        d.rounded_rectangle([x - 6, y0, x + 276, y0 + 360], 22, fill=col)
        d.rounded_rectangle([x, y0 + 6, x + 270, y0 + 354], 18, fill=(34, 30, 70))
        if kind == 0:
            paste(img, hero(pose="phone"), 6, x + 135, y0 + 320)
        else:
            mask_face(img, x + 135, y0 + 130, 2.6)
            paste(img, hero(view="back"), 5, x + 135, y0 + 330)
        d.text((x + 135, y0 + 400), t1, font=font(800, 30), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, y0 + 440), t2, font=font(700, 20), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    if u < 2.0:
        txt = "TELL"[:max(0, int((u - 1.0) * 6))]
    elif u < 2.5:
        txt = "TELL"[:max(0, 4 - int((u - 2.0) * 10))]
    else:
        txt = "ASK THE MASK"[:max(0, int((u - 2.6) * 8))]
    d.text((120, 1020), txt + ("|" if int(u * 3) % 2 == 0 else ""), font=font(800, 34), fill=OL, anchor="lm")
    return img


def s_outro(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / 0.4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 12", font=font(800, max(8, int(90 * k))), fill=C_Y, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.6
    bx, by = FW / 2, 720 + 6 * math.sin(u * 4)
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=(60, 60, 72) if tapped else (254, 44, 85), outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - 0.6) / 0.9))) + (10 if 1.5 < u < 1.7 else 0)
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10)
    if tapped:
        for kk in range(10):
            a = kk / 10 * math.tau + u
            r = 220 + 30 * math.sin(u * 5 + kk)
            d.rectangle([bx + math.cos(a) * r - 5, by + math.sin(a) * r * 0.6 - 5, bx + math.cos(a) * r + 5, by + math.sin(a) * r * 0.6 + 5], fill=C_Y)
    return push(img, u, T, 0.08, FW / 2, 600)


SCENES = [
    (0.0, 0.5, s_h_sig), (0.5, 0.5, s_h_gloves), (1.0, 0.5, s_h_mask), (1.5, 0.5, s_h_rafa),
    (2.0, 3.0, s_bench), (5.0, 2.0, s_vote), (7.0, 3.0, s_penalty), (10.0, 3.0, s_profile), (13.0, 3.0, s_wait),
    (16.0, 2.5, s_eyes), (18.5, 2.5, s_low), (21.0, 2.8, s_drop), (23.8, 1.7, s_catch), (25.5, 2.0, s_macro),
    (27.5, 3.0, s_score), (30.5, 2.5, s_rule), (33.0, 3.0, s_cross), (36.0, 3.0, s_silent), (39.0, 3.0, s_locker),
    (42.0, 2.5, s_gate), (44.5, 2.5, s_walk), (47.0, 3.0, s_headband), (50.0, 3.5, s_rankup), (53.5, 3.0, s_night),
    (56.5, 2.5, s_whisper), (59.0, 3.0, s_desk), (62.0, 3.0, s_photo), (65.0, 2.0, s_face), (67.0, 4.5, s_cards),
    (71.5, 3.5, s_outro),
]

# ------------------------------------------------------------------ re-time to the real voice (vo/lines.json), as in EP10
_VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo", "lines.json")
VOICE = json.load(open(_VO)) if os.path.exists(_VO) else None
if VOICE:
    _P = [l[0] for l in LINES] + [PLAN_END]
    _A = [0.0] + [v["start"] - 0.15 for v in VOICE[1:]] + [VOICE[-1]["end"] + 0.6]

    def warp(t):
        if t >= _P[-1]:
            return _A[-1] + (t - _P[-1])
        for k in range(len(_P) - 1):
            if _P[k] <= t < _P[k + 1]:
                return _A[k] + (t - _P[k]) * (_A[k + 1] - _A[k]) / (_P[k + 1] - _P[k])
        return t
    SCENES = [(warp(s0), warp(s0 + T) - warp(s0), fn) for s0, T, fn in SCENES]
    LINES = [(_A[k], _A[k + 1], *LINES[k][2:]) for k in range(len(LINES))]
    TOTAL = warp(TOTAL)
    CAP_END = _A[-1]
else:
    def warp(t):
        return t
    CAP_END = PLAN_END
def s_h_eyes(u, T):
    return s_eyes(u + 1.0, 2.5)


def s_h_ball(u, T):
    return s_low(0.62 + u * 0.5, 2.5)


if VOICE:                                            # hook: every shot <= 0.55 s across the whole first line
    _end = SCENES[4][0]
    _hk = [(s_h_sig, .5), (s_h_gloves, .45), (s_h_mask, .45), (s_h_rafa, .45), (s_h_eyes, .5), (s_h_ball, .5)]
    _t, _new = 0.0, []
    for fn_, d_ in _hk:
        _new.append((_t, d_, fn_)); _t += d_
    _new.append((_t, _end - _t, s_h_sig))
    SCENES = _new + SCENES[4:]
STARTS = [s for s, _, _ in SCENES]


def word_times(li):
    s0, e0, text = LINES[li][:3]
    words = text.replace("/", " ").split()
    wts = [len(w) + 1 for w in words]
    if VOICE:
        segs = VOICE[li]["segs"]
    else:
        segs = [(s0, s0 + (e0 - s0) * 0.9)]
    tot = sum(e - b for b, e in segs)
    out, acc = [], 0.0
    for wt in wts:
        pos = acc / sum(wts) * tot
        for b, e in segs:
            if pos <= e - b + 1e-6:
                out.append(b + pos); break
            pos -= e - b
        acc += wt
    return out


WORD_T = [word_times(k) for k in range(len(LINES))]


def caption_at(img, t):
    for li, (s0, e0, text, keys, kc) in enumerate(LINES):
        if s0 <= t < e0:
            break
    else:
        return
    ch = chunks_of(text)
    wt = WORD_T[li]
    k, starts = 0, []
    for c in ch:
        starts.append([wt[k + j] for j in range(len(c))]); k += len(c)
    ci = 0
    for i, st in enumerate(starts):
        if t >= st[0] - 0.08 or i == 0:
            ci = i
    ws = []
    for word, st in zip(ch[ci], starts[ci]):
        col = kc if word.strip(".,!?…:").upper() in keys else C_W
        ws.append((word, 0 if (li == 0 and ci == 0) else st, col))
    caption(img, ws, t)


def scene_at(t):
    i = 0
    for k, s in enumerate(STARTS):
        if t >= s:
            i = k
    return i


def frame(t):
    i = scene_at(t)
    s0, T, fn = SCENES[i]
    img = fn(t - s0, T).convert("RGBA")
    if i > 0 and t - s0 < 0.05:
        img = flash(img, 0.18)
    banner(img, 11)
    if t < CAP_END:
        caption_at(img, t)
    return img.convert("RGB")


if __name__ == "__main__":
    ts = [float(x) for x in sys.argv[1].split(",")]
    ims = [frame(x).resize((240, 427)) for x in ts]
    out = Image.new("RGB", (240 * min(6, len(ims)), 427 * ((len(ims) + 5) // 6)))
    for k, im in enumerate(ims):
        out.paste(im, (240 * (k % 6), 427 * (k // 6)))
    out.save(sys.argv[2])
    print("TOTAL", round(TOTAL, 2))
