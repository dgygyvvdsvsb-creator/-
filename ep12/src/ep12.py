"""EP12 'Midnight Match' — animated episode. python3 ep12.py 0.0,3.2,... sheet.png"""
import sys, math, random, os, json
import numpy as np
from sb12 import *
import sb12
sb12.fin = lambda img, text, keys=(), kc=None: img          # panels without baked captions

LINES = [
    (0.0, 2.5, "YOU TOLD GRANDAD. / NOW THE MASK / WANTS YOU OUT.", {"GRANDAD", "OUT."}, R_),
    (2.5, 4.5, "GRANDAD CAME / TO THE GATE / IN THE RAIN.", {"GRANDAD", "RAIN"}, BLUE),
    (4.5, 7.0, "HE LOOKED / AT THE SCREEN… / AND SAID / ONE NAME.", {"ONE", "NAME"}, R_),
    (7.0, 9.5, "THE MASK: / MIDNIGHT. / ELIMINATION MATCH. / NOW.", {"MIDNIGHT", "NOW"}, R_),
    (9.5, 12.0, "BLOCK S / AGAINST BLOCK A. / THE LOSING BLOCK / GOES HOME.", {"HOME"}, R_),
    (12.0, 15.0, "YOUR RATING: / FIFTY-NINE. / LOWEST / ON THE PITCH.", {"FIFTY-NINE", "LOWEST"}, R_),
    (15.0, 17.5, "AND THE MASK / IS WATCHING / FROM THE STAND.", {"MASK", "WATCHING"}, R_),
    (17.5, 20.0, "KICK-OFF. / CRUZ GOES / PAST EINAR.", {"CRUZ", "AGAIN"}, C_Y),
    (20.0, 21.5, "BENALI. / VOLLEY.", {"VOLLEY"}, C_O),
    (21.5, 23.5, "YOU GET / A FINGERTIP TO IT. / BARELY.", {"FINGERTIP", "BARELY"}, C_Y),
    (23.5, 25.5, "YOU HIT / THE WET GRASS. / HARD.", {"HARD"}, R_),
    (25.5, 28.0, "FIFTY-NINE. / THE WORST / KEEPER HERE.", {"WORST"}, R_),
    (28.0, 30.0, "AND YOU HEAR / GRANDAD'S VOICE.", {"GRANDAD'S", "VOICE"}, BLUE),
    (30.0, 34.5, "KEEPERS AREN'T / MADE BY SAVES. / THEY'RE MADE BY / GETTING BACK UP.", {"GETTING", "BACK", "UP."}, C_Y),
    (34.5, 36.5, "SO YOU / GET UP.", {"UP."}, C_Y),
    (36.5, 40.0, "AND YOU / MAKE A PROMISE. / NOT TO GRANDAD. / TO YOURSELF.", {"PROMISE.", "YOURSELF."}, C_Y),
    (40.0, 44.0, "I WILL BE / THE BEST KEEPER / IN THE WORLD. / WHATEVER IT COSTS.", {"BEST", "KEEPER", "WORLD."}, C_Y),
    (44.0, 46.0, "THAT'S WHEN / YOUR EYES CHANGE.", {"EYES", "CHANGE."}, G_),
    (46.0, 48.0, "YOU SEE THE SHOT / BEFORE / IT HAPPENS.", {"BEFORE"}, G_),
    (48.0, 50.0, "SAVE. / SAVE. / SAVE.", {"SAVE."}, G_),
    (50.0, 52.0, "SIXTY-FIVE. / SEVENTY. / SEVENTY-FOUR.", {"SEVENTY-FOUR."}, G_),
    (52.0, 56.5, "BUT IT'S STILL / ZERO–ZERO. / AND ZERO–ZERO / SENDS BOTH / BLOCKS HOME.", {"ZERO–ZERO.", "ZERO–ZERO", "HOME."}, R_),
    (56.5, 58.5, "LAST MINUTE. / CORNER / FOR BLOCK S.", {"LAST", "CORNER"}, C_Y),
    (58.5, 61.5, "DO YOU RUN UP… / AND LEAVE / YOUR GOAL EMPTY?", {"RUN", "EMPTY?"}, R_),
    (61.5, 65.0, "OR STAY BACK… / AND TRUST LEO, / THE BOY WHO / NEVER PASSES?", {"TRUST", "NEVER"}, BLUE),
    (65.0, 67.0, "GO UP, / OR STAY. / COMMENT BELOW.", {"GO", "UP,", "STAY."}, C_Y),
]
PLAN_END = 67.0
TOTAL = 71.5


def chunks_of(text):
    return [c.split() for c in text.split("/")]


_BG = {}


def bg(key, fn):
    if key not in _BG:
        _BG[key] = fn()
    return _BG[key].copy()


def still(fn):
    return bg(fn.__name__, lambda: fn().convert("RGBA"))


def ease(x):
    return ease_in_out(clamp(x))


def push(img, u, T, z=0.08, cx=FW / 2, cy=FH / 2, dx=0, dy=0):
    return cam(img, 1 + z * ease(u / T), cx, cy, dx, dy)


def rain_anim(img, u, a=90, n=220, speed_=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(7)
    for _ in range(n):
        x0, y0, L = rr.randint(-60, FW), rr.randint(0, FH), rr.randint(18, 40)
        y = (y0 + u * 1600 * speed_) % (FH + 60) - 60
        x = x0 + (y - y0) * 0.25 * 0
        d.line([(x, y), (x + L * .25, y + L)], fill=(200, 215, 240, a), width=2)


def _mk_night():
    return night_stadium(vip=False)


def _mk_chk():
    im = new(); checker(im); return im


# ================================================================== scenes  f(u, T)
def s_h_face(u, T):
    img = still(p01)
    if int(u / 0.1) % 2 == 0:
        tint(img, (255, 0, 0), 25)
    plaque(img, 300, "YOU CHOSE: TELL GRANDAD")
    return push(img, u, T, 0.1, FW / 2, 900)


def s_h_mask(u, T):
    img = still(p04)
    dx = 6 if int(u * 30) % 3 == 0 else 0
    return push(img, u, T, 0.12, FW / 2, 600, dx=dx)


def s_h_card(u, T):
    img = bg("chk", _mk_chk)
    k = spring(clamp(u / 0.3))
    rating_card(img, FW / 2, 640 - 200 * (1 - k), "S0 · YOU", 59, (170, 60, 60), face_of(hero), s=1.9, glow=(255, 60, 60))
    return img


def s_h_eyes(u, T):
    img, x0, top = angry_hero(60, 700 - 13 * 60 + 39 * 60)
    g = grey_world(img)
    eye_fire(g, x0, top, 60, power=min(1.0, 0.4 + u * 2), seed=int(u * 14))
    return push(g, u, T, 0.15, FW / 2, 760)


def s_h_save(u, T):
    img = still(p20)
    plaque(img, 250, "YOU CHOSE: TELL GRANDAD")
    return push(img, u, T, 0.12, 480, 900)


def s_gate(u, T):
    def mk():
        im = gate_bg()
        return im
    img = bg("gate", mk)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    sw = 40 * math.sin(u * 2)
    od.polygon([(720, 880), (720, 1040), (380 + sw, 1160), (380 + sw, 1080)], fill=(255, 240, 180, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(12)))
    x = lerp(420, 300, ease(clamp(u / 1.2)))
    paste(img, grandad_cane(look=1), 12, x, 1180 + (4 * abs(math.sin(u * 6)) if u < 1.2 else 0))
    shadow(img, x, 1185, 200)
    rain_anim(img, u)
    vignette(img, a=150)
    return push(img, u, T, 0.08, 300, 1000)


def s_name(u, T):
    def mk():
        im = new((10, 8, 14))
        mask_face(im, FW / 2, 500, 7, tint=True)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.polygon([(140, 540), (580, 540), (720, 1280), (0, 1280)], fill=(255, 40, 40, 50))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
        return im
    img = bg("name", mk)
    speaking = 1.3 < u < 1.9
    paste(img, grandad_cane(mouth="open" if speaking and int(u * 8) % 2 else "flat"), 22, FW / 2, 1500)
    tint(img, (200, 0, 0), 35)
    rain_anim(img, u, 90)
    return push(img, u, T, 0.14, FW / 2, 1050)


def s_midnight(u, T):
    img = new(); wall(img, FH)
    mask_face(img, FW / 2 + (4 if int(u * 30) % 7 == 0 else 0), 520, 9.8, tint=True)
    if u > 0.8:
        k = spring(clamp((u - 0.8) / 0.3))
        board(img, 110, 860 + 250 * (1 - k), 500, 190, [("MIDNIGHT", 64, R_, 70), ("ELIMINATION MATCH", 34, C_W, 145)])
    dx, dy = shake(u, 0.8, 0.25, 10)
    return cam(img, 1 + 0.08 * ease(u / T), FW / 2, 700, dx, dy)


def s_vs(u, T):
    img = new((120, 18, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 640, FW, FH], fill=(30, 34, 46))
    d.rectangle([0, 630, FW, 650], fill=C_W)
    ka, kb = ease_out(clamp(u / 0.4)), ease_out(clamp((u - 0.3) / 0.4))
    d.text((FW / 2, 330), "BLOCK A", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for x, fn in ((130, cruz), (280, ten), (430, salas), (580, benali)):
        paste(img, fn(), 7, x - FW * (1 - ka), 600)
    d.text((FW / 2, 800), "BLOCK S", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for x, fn in ((180, einar), (360, hero), (540, leo)):
        paste(img, fn(), 7, x + FW * (1 - kb), 1100)
    if u > 0.6:
        c = spring(clamp((u - 0.6) / 0.3))
        d.text((FW / 2, 700), "VS", font=font(800, max(8, int(110 * c))), fill=C_Y, anchor="mm", stroke_width=8, stroke_fill=OL)
    if u > 1.2:
        plaque(img, 1140, "THE LOSING BLOCK GOES HOME", R_)
    return img


def s_ratings(u, T):
    img = bg("chk", _mk_chk)
    for k, (x, n, o, fn, ps) in enumerate(((140, "SALAS", 88, salas, "GK"), (290, "BENALI", 86, benali, "ST"),
                                            (440, "CRUZ", 84, cruz, "RW"), (590, "VARGAS", 76, leo, "ST"))):
        kk = spring(clamp((u - k * 0.18) / 0.3))
        if kk > 0.02:
            rating_card(img, x, 440 - 260 * (1 - kk), n, o, GOLD, face_of(fn), s=0.95, pos=ps)
    if u > 1.0:
        kk = spring(clamp((u - 1.0) / 0.35))
        pulse = 1 + 0.03 * math.sin(u * 10)
        rating_card(img, FW / 2, 830 + 300 * (1 - kk), "S0 · YOU", 59, (170, 60, 60), face_of(hero), s=1.55 * pulse, glow=(255, 60, 60))
    if u > 1.6:
        ImageDraw.Draw(img).text((FW / 2, 1070), "LOWEST ON THE PITCH", font=font(800, 34), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    return img


def s_vip(u, T):
    img = bg("stadium_vip", night_stadium)
    if int(u * 3) % 4 == 3:                                      # the mask's eyes blink
        d = ImageDraw.Draw(img)
        d.rectangle([344, 338, 376, 344], fill=(16, 14, 18))
    rain_anim(img, u, 80)
    f = ease(u / T)
    return cam(img, 1 + 0.9 * f, 360, lerp(640, 380, f))


def s_cruz(u, T):
    img = bg("night", _mk_night)
    paste(img, einar(look=-1 if u < 1.1 else 1), 10, 520, 1010); shadow(img, 520, 1020, 150)
    x = lerp(-80, 820, clamp((u - 0.2) / 1.7))
    paste(img, cruz(pose="run", phase=u * 3.4), 12, x, 1120); shadow(img, x, 1130, 170)
    ball(img, x + 110, 1080, 4)
    if 0.2 < u < 1.9:
        speed(img, x - 120, 950, n=14, a=100, r0=60, r1=320, seed=int(u * 20))
    rain_anim(img, u, 70)
    return img


def s_volley(u, T):
    img = bg("night", _mk_night)
    hit = 0.45
    if u < hit:
        bx, by = lerp(-40, 450, u / hit), lerp(700, 1080, u / hit) - 200 * math.sin(math.pi * u / hit)
        paste(img, benali(pose="kick", phase=lerp(0.1, 0.35, u / hit), mouth="open"), 13, 330, 1180)
        ball(img, bx, by, 4)
    else:
        f = clamp((u - hit) / 0.5)
        paste(img, benali(pose="kick", phase=lerp(0.6, 0.95, clamp((u - hit) / 0.2)), mouth="open"), 13, 330, 1180)
        speed(img, 360, 820, n=34, a=140, r0=140, seed=int(u * 25))
        ball(img, lerp(450, 600, f), lerp(1080, 420, f), lerp(4, 22, f ** 1.5))
        if u < hit + 0.07:
            img = flash(img, 0.35)
    shadow(img, 330, 1185, 230)
    rain_anim(img, u, 70)
    dx, dy = shake(u, hit, 0.25, 12)
    return cam(img, 1, dx=dx, dy=dy)


def s_tip(u, T):
    def mk():
        im = night_stadium(vip=False)
        goal_front(im, FW / 2, 1120, 700, 380, depth=60)
        return im
    img = bg("tipgoal", mk)
    touch, post = 0.45, 0.6
    k = clamp(u / touch)
    hx = lerp(360, 470, ease_out(k))
    hy = lerp(1118, 960, ease_out(k)) if u < touch else 960 + 160 * clamp((u - touch) / .7) ** 2
    rot = lerp(0, -66, ease_out(k))
    shadow(img, hx, 1125, 200)
    paste(img, hero(pose="reach", mouth="open"), 8, hx, hy, rot=rot)
    if u < touch:                                             # in the air all the way to his fingertips
        f = u / touch
        bx, by, sz = lerp(420, 650, f), lerp(1180, 770, f) - 120 * math.sin(math.pi * f), lerp(14, 4.5, f)
    elif u < post:
        f = (u - touch) / (post - touch); bx, by, sz = lerp(650, 692, f), lerp(770, 800, f), 4.5
    else:                                                     # off the post and wide, held long enough to read
        f = clamp((u - post) / 1.1); bx, by, sz = lerp(692, 860, f), lerp(800, 1040, f) - 90 * math.sin(math.pi * f), 4.5
    ball(img, bx, by, sz)
    if post <= u < post + 0.3:
        d = ImageDraw.Draw(img)
        for kk in range(10):
            a_ = kk / 10 * math.pi - math.pi / 2
            d.line([(700, 800), (700 + math.cos(a_) * 70, 800 + math.sin(a_) * 70)], fill=(255, 240, 160), width=4)
        if u < post + 0.06:
            img = flash(img, 0.3)
    rain_anim(img, u, 70)
    dx, dy = shake(u, post, 0.25, 12)
    return cam(img, 1, dx=dx, dy=dy)


def s_grass(u, T):
    img = bg("grass", topdown_grass)
    f = clamp(u / 0.25)
    sp = hero(view="back", pose="ready", gloves=True).rotate(90, resample=Image.NEAREST, expand=True)
    paste(img, sp, int(lerp(21, 16, f)), FW / 2, lerp(1250, 1080, f))
    if u >= 0.25:
        g = u - 0.25
        d = ImageDraw.Draw(img)
        for k in range(3):
            r = 80 + g * 500 + k * 60
            d.ellipse([FW / 2 - r, 820 - r * .4, FW / 2 + r, 820 + r * .4], outline=(170, 200, 230), width=4)
        splashes(img, FW / 2, 820, 200 + g * 300, 30, 3)
    rain_anim(img, u, 70)
    vignette(img, a=170)
    dx, dy = shake(u, 0.25, 0.3, 16)
    return cam(img, 1 + 0.05 * u / T, FW / 2, 900, dx, dy)


def s_cracked(u, T):
    img = bg("grassb", p11_base)
    k = spring(clamp(u / 0.4))
    rating_card(img, FW / 2, 470 - 150 * (1 - k), "S0", 59, (150, 50, 50), face_of(hero, mouth="sad"), s=1.7,
                cracked=u > 0.8, glow=(255, 40, 40))
    dx, dy = shake(u, 0.8, 0.2, 8)
    return cam(img, 1, dx=dx, dy=dy)


def s_ghost(u, T):
    img = bg("grassb", p11_base)
    ghost = big(grandad_cane(mouth="smile", wet=False), 22)
    ghost = Image.blend(ghost.convert("RGB"), Image.new("RGB", ghost.size, (170, 200, 255)), 0.35).convert("RGBA")
    a_ = clamp(u / 1.0) * 0.5
    ghost.putalpha(big(grandad_cane(mouth="smile", wet=False), 22).split()[3].point(lambda v: int(v * a_)))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([140, 200, 580, 900], fill=(170, 200, 255, int(60 * clamp(u))))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    img.alpha_composite(ghost, (int(FW / 2 - ghost.width / 2), 180))
    rain_anim(img, u, 70)
    return push(img, u, T, 0.1, FW / 2, 800)


def s_memory(u, T):
    img = still(p14)
    f = clamp(u / T)
    ball(img, lerp(450, 300, f), 1100, 3)                       # Grandad rolls him a ball
    d = ImageDraw.Draw(img)
    rr = random.Random(int(u * 12))
    for _ in range(300):
        d.point((rr.randint(0, FW), rr.randint(0, FH)), fill=(240, 220, 190))
    return cam(img, 1.25 - 0.15 * ease(u / T), lerp(250, 470, ease(u / T)), 950)


def s_rise(u, T):
    img = bg("rise_bg", lambda: (lambda im: (im.alpha_composite(
        (lambda ov: (ImageDraw.Draw(ov).ellipse([160, 380, 560, 900], fill=(255, 250, 220, 80)), ov.filter(ImageFilter.GaussianBlur(50)))[1])(
            Image.new("RGBA", im.size, (0, 0, 0, 0)))), im)[1])(night_stadium(vip=False)))
    f = ease(clamp(u / 1.4))
    sp = hero(pose="hurt" if f < 0.5 else "stand", mouth="flat")
    paste(img, sp, 22, FW / 2, lerp(1750, 1450, f))
    d = ImageDraw.Draw(img)
    rr = random.Random(int(u * 10))
    for _ in range(18):
        x = FW / 2 + rr.randint(-240, 240); y = lerp(940, 640, f) + rr.randint(-60, 60)
        d.rectangle([x - 4, y - 8, x + 4, y + 8], fill=(220, 235, 255))
    rain_anim(img, u * 0.5, 80)
    return push(img, u, T, 0.06, FW / 2, 900)


def s_fist(u, T):
    img = still(p16)
    sq = 1 + 0.05 * max(0, math.sin(min(u % 1.6, 0.6) / 0.6 * math.pi))
    if (u % 1.6) < 0.3:
        splashes(img, FW / 2, 700, 220, 24, int(u * 3))
    rain_anim(img, u * 0.6, 70)
    return cam(img, sq * (1 + 0.1 * ease(u / T)), FW / 2, 1000)


def s_vow(u, T):
    img = still(p17)
    if 1.6 < u < 1.75 or 3.0 < u < 3.12:                      # eye twitch
        d = ImageDraw.Draw(img); d.rectangle([0, 690, FW, 760], fill=(240, 196, 160))
    rain_anim(img, u, 110)
    beat = 1 + 0.02 * max(0, math.sin(u * 2 * math.pi * 1.1)) ** 8
    return cam(img, beat * (1 + 0.35 * ease(u / T)), FW / 2, 740)


def s_ignite(u, T):
    catch = 0.45
    if u < 0.95:                                               # he catches it — and his eyes ignite on the catch
        img = bg("night", _mk_night)
        S = 12
        sp = hero(pose="catch" if u >= catch else "ready", mouth="flat")
        paste(img, sp, S, FW / 2, 1180)
        x0, top = FW / 2 - sp.width * S / 2, 1180 - sp.height * S
        cy_ = top + 21 * S
        if u < catch:
            f = u / catch
            ball(img, lerp(FW / 2 + 260, FW / 2, f), lerp(cy_ - 160, cy_, f) - 60 * math.sin(math.pi * f), lerp(9, 3.4, f))
        else:
            ball(img, FW / 2, cy_, 3.4)
            d_ = ImageDraw.Draw(img)
            for sx in (-1, 1):                                # both gloves clamped on the ball
                gx = FW / 2 + sx * 30
                d_.rectangle([gx - 20, cy_ - 6, gx + 20, cy_ + 40], fill=OL)
                d_.rectangle([gx - 16, cy_ - 2, gx + 16, cy_ + 36], fill=(252, 140, 27))
            g = grey_world(img)
            eye_fire(g, x0, top, S, power=clamp((u - catch) / 0.25), seed=int(u * 14))
            img = g
            if u < catch + 0.08:
                img = flash(img, 0.5, (150, 255, 180))
        z = 1 + 1.4 * ease(clamp((u - catch) / 0.5))
        return cam(img, z, FW / 2, top + 14 * S)
    img, x0, top = angry_hero(60, 700 - 13 * 60 + 39 * 60)
    g = grey_world(img)
    eye_fire(g, x0, top, 60, power=1.0, seed=int(u * 14))
    return push(g, u - 0.95, T - 0.95, 0.08, FW / 2, 760)


def s_foresee(u, T):
    def mk():
        im = night_stadium(vip=False)
        goal_front(im, FW / 2, 1180, 720, 380, depth=60)
        return im
    img = bg("foresee", mk)
    S = 9
    sp = hero(pose="ready", mouth="flat")
    paste(img, sp, S, FW / 2, 1175)
    x0, top = FW / 2 - sp.width * S / 2, 1175 - sp.height * S
    g = grey_world(img)
    ov = Image.new("RGBA", g.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    pts = [(lerp(640, 130, t), lerp(1265, 1140, t) + 40 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    n = int(30 * clamp(u / 1.0))
    for i in range(0, n - 1, 2):
        od.line([pts[i], pts[i + 1]], fill=EYE_G + (230,), width=12)
    if n >= 29:
        od.ellipse([100, 1110, 160, 1170], outline=EYE_G + (255,), width=8)
    g.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))
    ball(g, 650, 1240, 4)
    eye_fire(g, x0, top, S, power=1.0, seed=int(u * 14))
    return push(g, u, T, 0.06, FW / 2, 900)


def _lead_glove(tmp, side):
    a = np.array(tmp)
    m = (a[..., 0] > 240) & (abs(a[..., 1].astype(int) - 140) < 14) & (a[..., 2] < 60) & (a[..., 3] > 0)
    ys, xs = np.where(m)
    if not len(xs):
        return tmp.width / 2, tmp.height / 2
    i = xs.argmax() if side > 0 else xs.argmin()
    return xs[i], ys[i]


def s_saves(u, T):
    def mk():
        im = night_stadium(vip=False)
        goal_front(im, FW / 2, 1120, 680, 400, depth=60)
        return im
    img = bg("saves", mk)
    k = min(2, int(u / (T / 3)))
    v = (u % (T / 3)) / (T / 3)
    side = (-1, 1, -1)[k]
    S = 8
    sp = hero(pose="reach", mouth="open")
    tmp = Image.new("RGBA", (sp.width * S * 2, sp.height * S * 2), (0, 0, 0, 0))
    ox, oy = sp.width * S // 2, sp.height * S // 2
    tmp.alpha_composite(big(sp, S), (ox, oy))
    eye_fire(tmp, ox, oy, S, power=1.0, seed=int(u * 14))
    rot = -66 * side * ease_out(clamp(v / .6))
    tmp = tmp.rotate(rot, resample=Image.NEAREST)
    hx = FW / 2 + side * 160 * ease_out(clamp(v / .6))
    hy = 1000 - 80 * math.sin(math.pi * clamp(v / .8))
    px, py = int(hx - tmp.width / 2), int(hy - tmp.height / 2 - sp.height * S / 2)
    img.alpha_composite(tmp, (px, py))
    gx, gy = _lead_glove(tmp, side)
    gx, gy = px + gx + side * 18, py + gy
    f = clamp(v / .6)
    bx, by = lerp(FW / 2 - side * 40, gx, f), lerp(1060, gy - 20, f)
    if v > .6:                                               # parried away past the post
        g = clamp((v - .6) / .4)
        bx, by = gx + side * 200 * g, gy - 20 - 160 * g
    ball(img, bx, by, lerp(9, 4.5, f))
    if 0.6 <= v < 0.68:
        img = flash(img, 0.3, (150, 255, 180))
    speed(img, hx, 800, n=24, col=EYE_G, a=90, seed=int(u * 20))
    return img


def s_climb(u, T):
    img = bg("chk", _mk_chk)
    n = int(lerp(59, 74, ease_out(clamp(u / 1.2))))
    col = (int(lerp(170, 60, clamp(u / 1.2))), int(lerp(60, 180, clamp(u / 1.2))), int(lerp(60, 90, clamp(u / 1.2))))
    rating_card(img, FW / 2, 660, "S0 · YOU", n, col, face_of(hero), s=1.9, glow=(110, 255, 140), fire=True)
    d = ImageDraw.Draw(img)
    for k in range(3):
        if u > 0.2 + k * 0.3:
            d.polygon([(610, 520 - k * 60), (580, 560 - k * 60), (640, 560 - k * 60)], fill=G_)
    return img


def s_rule(u, T):
    if 1.1 < u < 2.0:                                         # cut: the mask leans in
        img = bg("stadium_vip", night_stadium)
        return cam(img, 2.2 + 0.3 * (u - 1.1), 360, 380)
    img = bg("chk", _mk_chk)
    secs = 30 + int(u)
    scoreboard(img, 380, "0 – 0", f"89:{min(59, secs):02d}", clock_col=R_)
    if u > 1.6:
        k = spring(clamp((u - 1.6) / 0.3))
        d = ImageDraw.Draw(img)
        w = 540 * k
        d.rounded_rectangle([FW / 2 - w / 2, 700, FW / 2 + w / 2, 900], 20, fill=(180, 20, 30), outline=OL, width=8)
        if k > 0.7:
            d.text((FW / 2, 760), "DRAW =", font=font(800, 50), fill=C_W, anchor="mm")
            d.text((FW / 2, 840), "BOTH BLOCKS OUT", font=font(800, 50), fill=C_W, anchor="mm")
    dx, dy = shake(u, 1.6, 0.3, 14)
    return cam(img, 1 + 0.06 * u / T, FW / 2, 640, dx, dy)


def s_corner(u, T):
    img = still(p23)
    return push(img, u, T, 0.25, 220, 720)


def s_runup(u, T):
    def mk():
        im = night_stadium(vip=False)
        goal_front(im, FW / 2, 640, 300, 170, depth=30)
        return im
    img = bg("runup", mk)
    f = ease(u / T)
    sc = int(lerp(10, 22, f))
    paste(img, hero(pose="run", phase=u * 3.2, mouth="open"), sc, FW / 2, lerp(1000, 1500, f))
    if u > 1.2:
        ImageDraw.Draw(img).text((FW / 2, 520), "EMPTY", font=font(800, 34), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    speed(img, FW / 2, 950, n=30, a=110, seed=int(u * 20))
    rain_anim(img, u, 70)
    return img


def s_leo(u, T):
    img = bg("leo_bg", lambda: night_stadium(vip=False).filter(ImageFilter.GaussianBlur(4)))
    paste(img, leo(look=1 if u > 1.5 else 0, mouth="flat", blink=2.2 < u < 2.3), 40, FW / 2, 1950)
    rain_anim(img, u, 90)
    vignette(img, a=170)
    return cam(img, 1 + 0.3 * ease(u / T), FW / 2 + 40 * math.sin(u), 700)


def s_cards(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    if u > 0.3:
        d.rounded_rectangle([FW / 2 - 150, 400, FW / 2 + 150, 444], 14, fill=(220, 50, 50))
        d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for i, (x, col, t1, t2, kind) in enumerate(((70, C_Y, "GO UP", "LEAVE THE GOAL EMPTY", 0), (380, BLUE, "STAY", "TRUST LEO", 1))):
        k = spring(clamp((u - 0.1 - 0.2 * i) / 0.35))
        if k <= 0.01:
            continue
        y0 = 470 + 300 * (1 - k) + 8 * math.sin(u * 3 + i * 1.6)
        d.rounded_rectangle([x - 6, y0, x + 276, y0 + 360], 22, fill=col)
        d.rounded_rectangle([x, y0 + 6, x + 270, y0 + 354], 18, fill=(34, 30, 70))
        if kind == 0:
            paste(img, hero(pose="run", phase=u * 3), 6, x + 135, y0 + 320)
            d.polygon([(x + 135, y0 + 50), (x + 115, y0 + 90), (x + 155, y0 + 90)], fill=col)
        else:
            paste(img, hero(pose="ready"), 5, x + 90, y0 + 320)
            paste(img, leo(view="back"), 5, x + 200, y0 + 320)
        d.text((x + 135, y0 + 400), t1, font=font(800, 40), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, y0 + 442), t2, font=font(700, 20), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    txt = "GO UP"[:max(0, int((u - 1.0) * 5))]
    d.text((120, 1020), txt + ("|" if int(u * 3) % 2 == 0 else ""), font=font(800, 34), fill=OL, anchor="lm")
    return img


def s_outro(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / 0.4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 13", font=font(800, max(8, int(90 * k))), fill=C_Y, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.3
    bx, by = FW / 2, 720 + 6 * math.sin(u * 4)
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=(60, 60, 72) if tapped else (254, 44, 85), outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - 0.4) / 0.8))) + (10 if 1.2 < u < 1.4 else 0)
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10)
    return img


SCENES = [
    (0.0, 0.55, s_h_save), (0.55, 0.45, s_h_mask), (1.0, 0.5, s_h_card), (1.5, 0.5, s_h_eyes), (2.0, 0.5, s_h_face),
    (2.5, 2.0, s_gate), (4.5, 2.5, s_name), (7.0, 2.5, s_midnight), (9.5, 2.5, s_vs), (12.0, 3.0, s_ratings),
    (15.0, 2.5, s_vip), (17.5, 2.5, s_cruz), (20.0, 1.5, s_volley), (21.5, 2.0, s_tip), (23.5, 2.0, s_grass),
    (25.5, 2.5, s_cracked), (28.0, 2.0, s_ghost), (30.0, 4.5, s_memory), (34.5, 2.0, s_rise), (36.5, 3.5, s_fist),
    (40.0, 4.0, s_vow), (44.0, 2.0, s_ignite), (46.0, 2.0, s_foresee), (48.0, 2.0, s_saves), (50.0, 2.0, s_climb),
    (52.0, 4.5, s_rule), (56.5, 2.0, s_corner), (58.5, 3.0, s_runup), (61.5, 3.5, s_leo), (65.0, 4.0, s_cards),
    (69.0, 2.5, s_outro),
]

# ------------------------------------------------------------------ re-time to the real voice (vo/lines.json)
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
if VOICE:                                            # hook: every shot <= 0.55 s across the first line
    _end = SCENES[5][0]
    _hk = [(s_h_save, .5), (s_h_mask, .45), (s_h_card, .5), (s_h_eyes, .5), (s_h_face, .5)]
    _t, _new = 0.0, []
    for fn_, d_ in _hk:
        _new.append((_t, d_, fn_)); _t += d_
    _new.append((_t, _end - _t, s_h_save))
    SCENES = _new + SCENES[5:]
STARTS = [s for s, _, _ in SCENES]


def word_times(li):
    s0, e0, text = LINES[li][:3]
    words = text.replace("/", " ").split()
    wts = [len(w) + 1 for w in words]
    segs = VOICE[li]["segs"] if VOICE else [(s0, s0 + (e0 - s0) * 0.9)]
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
        col = kc if word.strip(".,!?…:").upper() in {kk.strip(".,!?…:") for kk in keys} else C_W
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
    banner(img, 12)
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
