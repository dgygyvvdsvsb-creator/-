"""EP12 'Midnight Match' storyboard key frames (EP9-EP11 look). python3 sb12.py PANELDIR SHEETDIR [ids]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep11", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep10", "src"))
from sb11 import *
import sb11, sb10, lowdive
import style as _st
from PIL import ImageOps

EP = 12


def ten(**kw):
    """Block A #10, from EP12 on in Block A's WHITE outfield kit (only their keeper Salas wears black)"""
    from cast10 import P as _P
    return _P(Kit(WHT, WHT, WHT, 10, num_col=(30, 30, 40)), "light", "short", (60, 40, 28), **kw)
sb10.EP = 12
R_, G_, BLUE, GOLD = (240, 80, 80), (110, 222, 120), (92, 196, 252), (236, 196, 92)
EYE_G = (90, 255, 140)


def fin(img, text, keys=(), kc=C_Y):
    banner(img, EP)
    cap(img, text, keys, kc)
    return img


# ------------------------------------------------------------------ cast extras
def grandad_cane(mouth="flat", look=0, wet=True):
    g = grandad(pose="stand", mouth=mouth, look=look)
    W, H = 30, 48
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = 6, 9
    im.alpha_composite(cane(11), (ox + 1, oy + 22))
    im.alpha_composite(g, (ox, oy))
    d = ImageDraw.Draw(im)
    sk = SKIN["old"][0]
    d.rectangle([ox + 3, oy + 24, ox + 5, oy + 26], fill=sk)
    d.rectangle([ox + 2, oy + 24, ox + 2, oy + 26], fill=OL)
    if wet:                                                        # rain-darkened cardigan
        px = im.load()
        for y in range(H):
            for x in range(W):
                r, g_, b, a = px[x, y]
                if a and (r, g_, b) in ((150, 98, 58), (116, 76, 45)):
                    px[x, y] = (int(r * .78), int(g_ * .78), int(b * .82), a)
    return im


# ------------------------------------------------------------------ night stadium
def night_stadium(vip=True, lights=True):
    img = new((8, 10, 22))
    d = ImageDraw.Draw(img)
    for y in range(0, 520):                                        # sky gradient
        k = y / 520
        d.line([(0, y), (FW, y)], fill=(int(8 + 16 * k), int(10 + 18 * k), int(22 + 30 * k)))
    # stands: tiers of empty seats
    for i, y in enumerate(range(300, 560, 26)):
        c = (40 + i * 3, 44 + i * 3, 62 + i * 3)
        d.rectangle([0, y, FW, y + 22], fill=c)
        for x in range(8 + (i % 2) * 12, FW, 24):
            d.rectangle([x, y + 4, x + 14, y + 16], fill=(70 + i * 4, 30, 40))     # red seats
    if vip:                                                         # the one lit VIP box
        d.rectangle([220, 300, 500, 450], fill=(14, 14, 20), outline=OL, width=6)
        d.rectangle([234, 314, 486, 436], fill=(255, 214, 140))
        d.rounded_rectangle([318, 360, 402, 436], 16, fill=(16, 14, 18))          # silhouette body
        d.ellipse([332, 318, 388, 372], fill=(16, 14, 18))                         # head
        d.rectangle([344, 338, 356, 344], fill=(255, 40, 50)); d.rectangle([364, 338, 376, 344], fill=(255, 40, 50))   # the mask's eyes
        d.rectangle([234, 420, 486, 436], fill=(120, 90, 60))                      # balcony rail
    if lights:
        for x in (60, FW - 60):                                      # floodlight towers
            d.rectangle([x - 6, 40, x + 6, 560], fill=(30, 32, 44))
            d.rectangle([x - 50, 20, x + 50, 70], fill=(40, 42, 56), outline=OL, width=4)
            for k in range(4):
                d.rectangle([x - 42 + k * 22, 28, x - 26 + k * 22, 62], fill=(255, 252, 230))
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for x in (60, FW - 60):
            od.polygon([(x - 40, 60), (x + 40, 60), (FW / 2 + 260, 1280), (FW / 2 - 260, 1280)], fill=(255, 250, 220, 26))
            od.ellipse([x - 120, -40, x + 120, 160], fill=(255, 250, 220, 70))
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    for i, y in enumerate(range(560, FH, 48)):                          # wet pitch
        d.rectangle([0, y, FW, y + 47], fill=(40, 86, 54) if i % 2 else (36, 78, 50))
    d.rectangle([0, 560, FW, 566], fill=(225, 232, 228))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)   # wet sheen
    od.ellipse([120, 700, 600, 980], fill=(200, 220, 255, 26))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(30)))
    return img


def rating_card(img, cx, cy, name, ovr, col=GOLD, face=None, s=1.0, cracked=False, pos="GK", glow=None, fire=False):
    """FIFA-style card: the player big on top, his name, then the rating"""
    w, h = 150 * s, 220 * s
    x0, y0 = cx - w / 2, cy - h / 2
    pts = [(x0 + w * .12, y0), (x0 + w * .88, y0), (x0 + w, y0 + h * .1), (x0 + w, y0 + h * .82),
           (cx, y0 + h), (x0, y0 + h * .82), (x0, y0 + h * .1)]
    if glow:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.polygon([(px + (px - cx) * .14, py + (py - cy) * .14) for px, py in pts], fill=glow + (160,))
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(16 * s)))
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=OL)
    inner = [(px + (cx - px) * .05, py + (cy - py) * .05) for px, py in pts]
    d.polygon(inner, fill=col)
    light = tuple(min(255, c + 45) for c in col)
    d.polygon([(px + (cx - px) * .05, py + (cy - py) * .05) for px, py in pts[:3]] + [(x0 + w * .95, y0 + h * .3), (x0 + w * .05, y0 + h * .3)], fill=light)
    dark = (30, 26, 20) if sum(col) > 400 else (250, 250, 250)
    if face is not None:                                     # the player: head and shoulders, filling the card
        sc = max(1, int(w * .66 / face.width))
        f = big(face, sc)
        img.alpha_composite(f, (int(cx - f.width / 2), int(y0 + h * .06)))
        if fire:
            fx0, ftop = cx - f.width / 2 - 3 * sc, y0 + h * .06 - 6 * sc
            eye_fire(img, fx0, ftop, sc, power=.8)
        d = ImageDraw.Draw(img)
    by = y0 + h * .6
    d.rectangle([x0 + w * .08, by, x0 + w * .92, by + h * .1], fill=OL)
    d.text((cx, by + h * .05), name, font=font(800, int(17 * s)), fill=(250, 250, 250), anchor="mm")
    d.text((cx - w * .12, y0 + h * .8), str(ovr), font=font(800, int(44 * s)), fill=dark, anchor="mm")
    d.text((cx + w * .2, y0 + h * .79), pos, font=font(800, int(18 * s)), fill=dark, anchor="mm")
    if cracked:
        for a_, b_ in (((cx - w * .3, y0 + h * .1), (cx + w * .05, cy)), ((cx + w * .05, cy), (cx - w * .15, y0 + h * .9)),
                       ((cx + w * .05, cy), (cx + w * .35, cy + h * .15))):
            d.line([a_, b_], fill=OL, width=max(2, int(6 * s)))


def face_of(fn, **kw):
    """head and shoulders (with the shirt number) for the cards"""
    return fn(**kw).crop((3, 6, 21, 27))


def eye_fire(img, x0, top, S, power=1.0, color=EYE_G, trail=None, seed=0):
    """the awakening: eyes burn green — white-hot core, glow, flame tongues streaming OUTWARD from each eye
    (left eye to the left, right eye to the right, slightly up), sparks. Eyes sit at sprite x 9 / 13, y 13."""
    rr = random.Random(seed)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    flame = Image.new("RGBA", img.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(flame)
    hot = Image.new("RGBA", img.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hot)
    for ex, side in ((9, -1), (13, 1)):
        tx, ty = (trail if trail else (side, -0.32))
        X, Y = x0 + ex * S + S / 2, top + 14 * S
        gd.ellipse([X - 3.2 * S, Y - 2.2 * S, X + 3.2 * S, Y + 2.2 * S], fill=color + (int(170 * power),))
        for k in range(6):                                   # flame tongues
            L = (6 + k * 1.8) * S * (0.85 + rr.random() * 0.35)
            spread = (k - 2.5) * 0.45 * S
            base = [(X, Y - 0.7 * S), (X, Y + 0.7 * S)]
            tip = (X + tx * L, Y + ty * L + spread - k * 0.3 * S)
            fd.polygon(base + [tip], fill=color + (int((230 - k * 30) * power),))
            hd.polygon([(X, Y - 0.25 * S), (X, Y + 0.25 * S), (X + tx * L * .55, Y + ty * L * .55 + spread * .5)],
                       fill=(230, 255, 235, int(200 * power)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(max(4, S * .9))))
    img.alpha_composite(flame.filter(ImageFilter.GaussianBlur(max(1.5, S * .18))))
    img.alpha_composite(hot.filter(ImageFilter.GaussianBlur(max(1, S * .1))))
    d = ImageDraw.Draw(img)
    for ex in (9, 13):                                        # white-hot cores
        X, Y = x0 + ex * S, top + 13 * S
        d.rectangle([X, Y, X + S - 1, Y + 2 * S - 1], fill=(235, 255, 238))


def eyes_glow(img, x0, top, S, color=EYE_G, power=1.0):
    eye_fire(img, x0, top, S, power=power, color=color)


def grey_world(img, keep=None):
    g = ImageOps.grayscale(img.convert("RGB")).convert("RGBA")
    g = Image.blend(g, Image.new("RGBA", img.size, (20, 30, 40, 255)), 0.25)
    return g


def rain_heavy(img, seed=1, a=110):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(seed)
    for _ in range(260):
        x, y = rr.randint(-40, FW), rr.randint(0, FH)
        L = rr.randint(18, 40)
        d.line([(x, y), (x + L * .25, y + L)], fill=(200, 215, 240, a), width=2)


def splashes(img, cx, cy, r, n=16, seed=2):
    d = ImageDraw.Draw(img)
    rr = random.Random(seed)
    for k in range(n):
        a = rr.random() * math.tau
        rad = r * (0.5 + rr.random() * 0.7)
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * .45
        d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=(200, 230, 255))


def plaque(img, y, text, col=C_Y, bg=(14, 14, 22)):
    d = ImageDraw.Draw(img)
    f = font(800, 30)
    w = d.textlength(text, font=f) + 50
    d.rounded_rectangle([FW / 2 - w / 2 - 5, y - 5, FW / 2 + w / 2 + 5, y + 55], 16, fill=col)
    d.rounded_rectangle([FW / 2 - w / 2, y, FW / 2 + w / 2, y + 50], 13, fill=bg)
    d.text((FW / 2, y + 25), text, font=f, fill=col, anchor="mm")


# ================================================================== panels
def p01():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 640, 9.0, tint=True)
    tint(img, (200, 0, 0), 70)
    sp = hero(mouth="flat", look=0)
    paste(img, sp, 30, FW / 2, 1900)
    tint(img, (255, 30, 30), 30)
    vignette(img, (40, 0, 0), 190)
    plaque(img, 300, "YOU CHOSE: TELL GRANDAD")
    return fin(img, "YOU TOLD GRANDAD. NOW THE MASK WANTS BLOOD.", {"GRANDAD", "BLOOD"}, R_)


def p02():
    img = gate_bg()
    d = ImageDraw.Draw(img)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)      # taxi headlights behind him
    od.polygon([(720, 880), (720, 1040), (380, 1160), (380, 1080)], fill=(255, 240, 180, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(12)))
    paste(img, grandad_cane(look=1), 12, 300, 1180)
    shadow(img, 300, 1185, 200)
    rain_heavy(img, 3)
    vignette(img, a=150)
    return fin(img, "GRANDAD CAME TO THE GATE IN THE RAIN.", {"GRANDAD", "RAIN"}, BLUE)


def p03():
    img = new((10, 8, 14))
    mask_face(img, FW / 2, 500, 7, tint=True)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(140, 540), (580, 540), (720, 1280), (0, 1280)], fill=(255, 40, 40, 50))    # red light pouring down
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
    paste(img, grandad_cane(mouth="open"), 22, FW / 2, 1500)
    tint(img, (200, 0, 0), 35)
    rain_heavy(img, 4, 90)
    return fin(img, "HE LOOKED AT THE SCREEN… AND SAID ONE NAME.", {"ONE", "NAME"}, R_)


def p04():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 520, 9.8, tint=True)
    board(img, 110, 860, 500, 190, [("MIDNIGHT", 64, R_, 70), ("ELIMINATION MATCH", 34, C_W, 145)])
    return fin(img, "MIDNIGHT. ELIMINATION MATCH. NOW.", {"MIDNIGHT", "NOW"}, R_)


def p05():
    img = new((120, 18, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 640, FW, FH], fill=(30, 34, 46))
    d.rectangle([0, 630, FW, 650], fill=C_W)
    d.text((FW / 2, 330), "BLOCK A", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for x, fn in ((130, cruz), (280, ten), (430, salas), (580, benali)):
        paste(img, fn(), 7, x, 600)
    d.text((FW / 2, 700), "VS", font=font(800, 110), fill=C_Y, anchor="mm", stroke_width=8, stroke_fill=OL)
    d.text((FW / 2, 800), "BLOCK S", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for x, fn in ((180, einar), (360, hero), (540, leo)):
        paste(img, fn(), 7, x, 1100)
    plaque(img, 1140, "THE LOSING BLOCK GOES HOME", R_)
    return fin(img, "BLOCK S AGAINST BLOCK A. THE LOSING BLOCK GOES HOME.", {"HOME"}, R_)


def p06():
    img = new(); checker(img)
    for k, (x, n, o, fn, ps) in enumerate(((140, "SALAS", 88, salas, "GK"), (290, "BENALI", 86, benali, "ST"), (440, "CRUZ", 84, cruz, "RW"), (590, "VARGAS", 76, leo, "ST"))):
        rating_card(img, x, 440, n, o, GOLD, face_of(fn), s=0.95, pos=ps)
    rating_card(img, FW / 2, 830, "S0 · YOU", 59, (170, 60, 60), face_of(hero), s=1.55, glow=(255, 60, 60))
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 1060), "LOWEST ON THE PITCH", font=font(800, 34), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    return fin(img, "YOUR RATING: FIFTY-NINE. LOWEST ON THE PITCH.", {"FIFTY-NINE", "LOWEST"}, R_)


def p07():
    img = night_stadium()
    img = cam(img, 1.0)
    rain_heavy(img, 6, 80)
    return fin(img, "AND THE MASK IS WATCHING FROM THE STAND.", {"MASK", "WATCHING"}, R_)


def p08():
    img = night_stadium(vip=False)
    paste(img, einar(look=-1), 10, 520, 1010); shadow(img, 520, 1020, 150)
    paste(img, cruz(pose="run", phase=.25), 12, 240, 1120); shadow(img, 240, 1130, 170)
    ball(img, 360, 1080, 4)
    speed(img, 140, 950, n=16, a=110, r0=60, r1=360, seed=4)
    rain_heavy(img, 7, 70)
    return fin(img, "KICK-OFF. CRUZ GOES PAST EINAR. AGAIN.", {"CRUZ", "AGAIN"})


def p09():
    img = night_stadium(vip=False)
    paste(img, benali(pose="kick", phase=.62, mouth="open"), 13, 330, 1180)
    shadow(img, 330, 1185, 230)
    speed(img, 360, 820, n=34, a=140, r0=140, seed=5)
    ball(img, 560, 520, 18)
    rain_heavy(img, 8, 70)
    img = flash(img, 0.12)
    return fin(img, "BENALI. VOLLEY.", {"VOLLEY"}, C_O)


def p10():
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 1120, 700, 380, depth=60)
    paste(img, hero(pose="reach", mouth="open"), 8, 470, 960, rot=-66)
    d = ImageDraw.Draw(img)
    ball(img, 690, 760, 4.5)
    impact_lines(img, 700, 780, 0, .05, n=12)
    for k in range(10):                                          # sparks off the post
        a = k / 10 * math.pi - math.pi / 2
        d.line([(700, 780), (700 + math.cos(a) * 70, 780 + math.sin(a) * 70)], fill=(255, 240, 160), width=4)
    rain_heavy(img, 9, 70)
    return fin(img, "YOU GET A FINGERTIP TO IT. BARELY.", {"FINGERTIP", "BARELY"})


def topdown_grass(seed=10):
    img = new((34, 74, 46))
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(0, FW, 90)):
        d.rectangle([x, 0, x + 89, FH], fill=(38, 82, 52) if i % 2 else (34, 74, 46))
    rr = random.Random(seed)
    for _ in range(14):                                          # puddles reflecting the floodlights
        x, y, w = rr.randint(0, FW), rr.randint(200, FH), rr.randint(60, 160)
        d.ellipse([x - w, y - w * .4, x + w, y + w * .4], fill=(60, 96, 120))
        d.ellipse([x - w * .5, y - w * .2, x - w * .1, y], fill=(150, 180, 210))
    return img


def p11():
    img = topdown_grass()
    sp = hero(view="back", pose="ready", gloves=True).rotate(90, resample=Image.NEAREST, expand=True)   # face down: we see his back
    paste(img, sp, 16, FW / 2, 1080)
    splashes(img, FW / 2, 820, 260, 30, 3)
    for k in range(40):                                           # rain rings on the grass
        rr = random.Random(k)
        x, y = rr.randint(0, FW), rr.randint(150, FH)
        ImageDraw.Draw(img).ellipse([x - 10, y - 4, x + 10, y + 4], outline=(170, 200, 230), width=2)
    vignette(img, a=170)
    return fin(img, "YOU HIT THE WET GRASS. HARD.", {"HARD"}, R_)


def p12():
    img = p11_base()
    rating_card(img, FW / 2, 470, "S0", 59, (150, 50, 50), face_of(hero, mouth="sad"), s=1.7, cracked=True, glow=(255, 40, 40))
    return fin(img, "FIFTY-NINE. THE WORST KEEPER HERE.", {"WORST"}, R_)


def p11_base():
    img = topdown_grass()
    sp = hero(view="back", pose="ready", gloves=True).rotate(90, resample=Image.NEAREST, expand=True)
    paste(img, sp, 16, FW / 2, 1180)
    vignette(img, a=190)
    rain_heavy(img, 12, 60)
    return img


def p13():
    img = night_stadium(vip=False)
    ghost = big(grandad_cane(mouth="smile", wet=False), 26)
    ghost = Image.blend(ghost.convert("RGB"), Image.new("RGB", ghost.size, (170, 200, 255)), 0.35).convert("RGBA")
    a = big(grandad_cane(mouth="smile", wet=False), 26).split()[3].point(lambda v: int(v * 0.45))
    ghost.putalpha(a)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([120, 260, 600, 1000], fill=(170, 200, 255, 40))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    img.alpha_composite(ghost, (int(FW / 2 - ghost.width / 2), 200))
    paste(img, hero(pose="hurt"), 8, FW / 2, 1200)
    rain_heavy(img, 13, 70)
    return fin(img, "AND YOU HEAR GRANDAD'S VOICE.", {"GRANDAD'S", "VOICE"}, BLUE)


def p14():
    img = new((120, 96, 70))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, FW, 520], fill=(170, 150, 120))
    for i, y in enumerate(range(520, FH, 50)):
        d.rectangle([0, y, FW, y + 49], fill=(110, 92, 64) if i % 2 else (100, 84, 58))     # muddy pitch
    for x in range(40, FW, 90):
        d.rectangle([x, 470, x + 10, 530], fill=(80, 64, 46))                                # fence
    d.rectangle([0, 490, FW, 498], fill=(80, 64, 46))
    kid = hero(pose="hurt", gloves=True)
    paste(img, kid, 9, 280, 1120)
    paste(img, grandad_cane(mouth="smile", wet=False), 12, 480, 1120)
    im = img.convert("RGB")
    im = Image.blend(im, Image.new("RGB", im.size, (180, 140, 90)), 0.25).convert("RGBA")
    d = ImageDraw.Draw(im)
    rr = random.Random(2)
    for _ in range(500):
        d.point((rr.randint(0, FW), rr.randint(0, FH)), fill=(240, 220, 190))
    vignette(im, (40, 20, 0), 200)
    return fin(im, "KEEPERS AREN'T MADE BY SAVES. THEY'RE MADE BY GETTING BACK UP.", {"GETTING", "BACK", "UP"})


def p15():
    img = night_stadium(vip=False)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)   # backlight rim
    od.ellipse([160, 380, 560, 900], fill=(255, 250, 220, 80))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(50)))
    sp = hero(pose="stand", mouth="flat")
    paste(img, sp, 22, FW / 2, 1450)
    d = ImageDraw.Draw(img)
    rr = random.Random(5)
    for _ in range(26):                                           # raindrops bouncing off his shoulders
        x = FW / 2 + rr.randint(-240, 240); y = 640 + rr.randint(-60, 80)
        d.rectangle([x - 4, y - 8, x + 4, y + 8], fill=(220, 235, 255))
    rain_heavy(img, 15, 70)
    return fin(img, "SO YOU GET UP.", {"UP"})


def p16():
    img = new((14, 16, 26))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([60, 300, 660, 1000], fill=(255, 240, 200, 50))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
    # a clenched glove: big orange fist, knuckles, the red string on the wrist
    f = Image.new("RGBA", (22, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    O, Od = (252, 140, 27), (206, 98, 14)
    d.rectangle([3, 4, 18, 14], fill=O)
    for k in range(4):
        d.rectangle([3 + k * 4, 2, 5 + k * 4, 5], fill=O); d.point((5 + k * 4, 5), fill=Od)
    d.rectangle([1, 8, 4, 13], fill=O); d.rectangle([15, 4, 18, 14], fill=Od)
    d.rectangle([4, 15, 17, 16], fill=(240, 240, 246))
    d.rectangle([5, 17, 16, 23], fill=(240, 196, 160)); d.rectangle([5, 18, 16, 19], fill=(225, 30, 40))
    f = outline(f)
    paste(img, f, 26, FW / 2, 1240)
    rain_heavy(img, 16, 60)
    vignette(img, a=160)
    return fin(img, "AND YOU MAKE A PROMISE. NOT TO GRANDAD. TO YOURSELF.", {"PROMISE", "YOURSELF"})


def angry_hero(S, by):
    img = new((18, 20, 30)); wall(img, FH); tint(img, (0, 0, 20), 120)
    sp = hero(mouth="flat")
    paste(img, sp, S, FW / 2, by)
    x0, top = FW / 2 - sp.width * S / 2, by - sp.height * S
    d = ImageDraw.Draw(img)
    for (a, b) in (((7, 12), (9, 13)), ((11, 13), (13, 12))):           # set, angry brows
        d.line([(x0 + a[0] * S, top + a[1] * S), (x0 + b[0] * S, top + b[1] * S)], fill=OL, width=S)
    d.rectangle([x0 + 10 * S, top + 18 * S, x0 + 12 * S, top + 18 * S + S // 2], fill=(120, 30, 40))   # jaw set
    return img, x0, top


def p17():
    img, x0, top = angry_hero(48, 700 - 13 * 48 + 39 * 48)
    rain_heavy(img, 17, 120)
    return fin(img, "I WILL BE THE BEST KEEPER IN THE WORLD. WHATEVER IT COSTS.", {"BEST", "KEEPER", "WORLD"})


def p18():
    img, x0, top = angry_hero(60, 700 - 13 * 60 + 39 * 60)
    g = grey_world(img)
    speed(g, FW / 2, top + 14 * 60, n=40, col=EYE_G, a=90, r0=260, seed=18)
    eye_fire(g, x0, top, 60, power=1.0, seed=18)
    return fin(g, "THAT'S WHEN YOUR EYES CHANGE.", {"EYES", "CHANGE"}, G_)


def p19():
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 1180, 720, 380, depth=60)
    S = 9
    sp = hero(pose="ready", mouth="flat")
    paste(img, sp, S, FW / 2, 1175)
    x0, top = FW / 2 - sp.width * S / 2, 1175 - sp.height * S
    g = grey_world(img)
    ov = Image.new("RGBA", g.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)      # the path he sees BEFORE the kick
    pts = [(lerp(560, 150, t) + 120 * t * (1 - t), lerp(1280, 820, t) - 200 * t * (1 - t)) for t in [i / 30 for i in range(31)]]
    for i in range(0, 30, 2):
        od.line([pts[i], pts[i + 1]], fill=EYE_G + (230,), width=12)
    od.ellipse([120, 790, 180, 850], outline=EYE_G + (255,), width=8)
    g.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))
    eye_fire(g, x0, top, S, power=1.0, seed=19)
    return fin(g, "YOU SEE THE SHOT BEFORE IT HAPPENS.", {"BEFORE"}, G_)


def p20():
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 1120, 680, 400, depth=60)
    speed(img, 470, 800, n=30, col=EYE_G, a=90, seed=20)
    S = 8
    for k, (x, y, r, a) in enumerate(((200, 1010, -70, 0.3), (340, 980, -60, 0.55), (480, 1000, -66, 1.0))):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sp = hero(pose="reach", mouth="open")
        tmp = Image.new("RGBA", (sp.width * S * 2, sp.height * S * 2), (0, 0, 0, 0))
        ox, oy = sp.width * S // 2, sp.height * S // 2
        tmp.alpha_composite(big(sp, S), (ox, oy))
        eye_fire(tmp, ox, oy, S, power=1.0, seed=20 + k)          # eyes burn on every save
        tmp = tmp.rotate(r, resample=Image.NEAREST, expand=False)
        if a < 1:
            tmp.putalpha(tmp.split()[3].point(lambda v: int(v * a)))
        img.alpha_composite(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2 - sp.height * S / 2)))
    ball(img, 610, 690, 4.5)
    ring(img, 610, 720, 70, EYE_G, 230, 10)
    return fin(img, "SAVE. SAVE. SAVE.", {"SAVE."}, G_)


def p21():
    img = new(); checker(img)
    rating_card(img, FW / 2, 660, "S0 · YOU", 74, (60, 180, 90), face_of(hero), s=1.9, glow=(110, 255, 140), fire=True)
    d = ImageDraw.Draw(img)
    for k, n in enumerate((59, 65, 70)):
        d.text((120, 420 + k * 120), str(n), font=font(800, 50), fill=(150, 160, 170), anchor="mm")
        d.line([(100, 440 + k * 120), (140, 400 + k * 120)], fill=R_, width=5)
    for k in range(3):
        d.polygon([(610, 520 - k * 60), (580, 560 - k * 60), (640, 560 - k * 60)], fill=G_)
    return fin(img, "SIXTY-FIVE. SEVENTY. SEVENTY-FOUR.", {"SEVENTY-FOUR"}, G_)


def p22():
    img = new(); checker(img)
    scoreboard(img, 380, "0 – 0", "89:30", clock_col=R_)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 700, 630, 900], 20, fill=(180, 20, 30), outline=OL, width=8)
    d.text((FW / 2, 760), "DRAW =", font=font(800, 50), fill=C_W, anchor="mm")
    d.text((FW / 2, 840), "BOTH BLOCKS OUT", font=font(800, 50), fill=C_W, anchor="mm")
    return fin(img, "BUT IT'S STILL ZERO–ZERO. AND ZERO–ZERO SENDS BOTH BLOCKS HOME.", {"ZERO–ZERO", "BOTH", "HOME"}, R_)


def p23():
    """broadcast angle (high, from the side, like the creator's reference photo): the goal on the LEFT,
    the goal line running diagonally, the box in perspective, players packed in it, Leo at the far corner flag"""
    img = night_stadium(vip=False)
    d = ImageDraw.Draw(img)
    for i, y in enumerate(range(556, FH, 52)):
        d.rectangle([0, y, FW, y + 51], fill=(44, 92, 58) if i % 2 else (40, 84, 54))
    W_ = (232, 238, 232)
    gl = lambda t: (lerp(250, -10, t), lerp(560, 1280, t))               # goal line: far corner (t=0) -> near (t=1)
    d.line([gl(0), gl(1)], fill=W_, width=6)
    d.line([(250, 560), (FW, 560)], fill=W_, width=4)                     # far touchline
    # penalty area (18-yard box) in perspective
    A, C = gl(0.12), gl(0.62)
    B, D = (600, A[1] + 8), (FW + 120, C[1] + 30)
    d.line([A, B], fill=W_, width=5); d.line([B, D], fill=W_, width=5); d.line([C, D], fill=W_, width=5)
    # 6-yard box
    a6, c6 = gl(0.25), gl(0.45)
    b6, d6 = (a6[0] + 150, a6[1] + 4), (c6[0] + 175, c6[1] + 10)
    d.line([a6, b6], fill=W_, width=5); d.line([b6, d6], fill=W_, width=5); d.line([c6, d6], fill=W_, width=5)
    d.ellipse([400, 838, 418, 848], fill=W_)                              # penalty spot
    # the goal ON the goal line, net behind it (to the left)
    p1, p2 = gl(0.22), gl(0.42)
    H = 125
    net = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(net)
    back = lambda p: (p[0] - 95, p[1] - 14)
    nd.polygon([(p1[0], p1[1] - H), (p2[0], p2[1] - H), back(p2), back(p1)], fill=(255, 255, 255, 40))
    nd.polygon([p1, p2, back(p2), back(p1)], fill=(255, 255, 255, 30))
    for k in range(9):
        t = k / 8
        x0_, y0_ = lerp(p1[0], p2[0], t), lerp(p1[1], p2[1], t)
        nd.line([(x0_, y0_ - H), (x0_ - 95, y0_ - 14)], fill=(255, 255, 255, 120), width=2)
    for k in range(6):
        t = k / 5
        nd.line([(lerp(p1[0], back(p1)[0], t), lerp(p1[1] - H, back(p1)[1], t)),
                 (lerp(p2[0], back(p2)[0], t), lerp(p2[1] - H, back(p2)[1], t))], fill=(255, 255, 255, 120), width=2)
    img.alpha_composite(net)
    d = ImageDraw.Draw(img)
    for p in (p1, p2):
        d.rectangle([p[0] - 6, p[1] - H - 6, p[0] + 6, p[1]], fill=OL); d.rectangle([p[0] - 3, p[1] - H - 3, p[0] + 3, p[1]], fill=(250, 250, 252))
    d.line([(p1[0], p1[1] - H), (p2[0], p2[1] - H)], fill=OL, width=12); d.line([(p1[0], p1[1] - H), (p2[0], p2[1] - H)], fill=(250, 250, 252), width=6)
    paste(img, salas(pose="ready", view="back"), 3, lerp(p1[0], p2[0], .5) + 40, lerp(p1[1], p2[1], .5) + 6)
    # players packed in the box (Block A white/black, Block S grey), the near ones a little bigger
    # 4 v 4: only Block A's three outfielders and Einar can be in the box (the hero is back in his own goal)
    for x, y, fn in ((300, 700, cruz), (260, 770, einar), (330, 790, benali), (420, 740, ten)):
        paste(img, fn(view="back"), 3, x, y); shadow(img, x, y + 3, 44, 9, 90)      # facing the corner flag / the ball
    # Leo at the far corner flag, ball at his feet
    fx, fy = gl(0)
    d.line([(fx + 4, fy + 2), (fx + 4, fy - 80)], fill=(240, 240, 240), width=4)
    d.polygon([(fx + 6, fy - 80), (fx + 46, fy - 68), (fx + 6, fy - 56)], fill=(250, 200, 40), outline=OL)
    paste(img, leo(pose="ready"), 2, fx + 26, fy + 22)
    ball(img, fx + 44, fy + 16, 1.0)
    rain_heavy(img, 23, 55)
    return fin(img, "LAST MINUTE. CORNER FOR BLOCK S.", {"LAST", "CORNER"})


def p24():
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 640, 300, 170, depth=30)            # his own goal far behind, empty
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 520), "EMPTY", font=font(800, 34), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    paste(img, hero(pose="run", phase=.25, mouth="open"), 20, FW / 2, 1450)
    speed(img, FW / 2, 950, n=30, a=120, seed=24)
    rain_heavy(img, 24, 70)
    return fin(img, "DO YOU RUN UP… AND LEAVE YOUR GOAL EMPTY?", {"RUN", "EMPTY"}, R_)


def p25():
    img = night_stadium(vip=False)
    img = img.filter(ImageFilter.GaussianBlur(4))
    paste(img, leo(look=1, mouth="flat"), 40, FW / 2, 1950)
    rain_heavy(img, 25, 90)
    vignette(img, a=170)
    return fin(img, "OR STAY BACK… AND TRUST LEO, THE BOY WHO NEVER PASSES?", {"TRUST", "NEVER"}, BLUE)


def p26():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 150, 400, FW / 2 + 150, 444], 14, fill=(220, 50, 50))
    d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for x, col, t1, t2, kind in ((70, C_Y, "GO UP", "LEAVE THE GOAL EMPTY", 0), (380, BLUE, "STAY", "TRUST LEO", 1)):
        d.rounded_rectangle([x - 6, 470, x + 276, 830], 22, fill=col)
        d.rounded_rectangle([x, 476, x + 270, 824], 18, fill=(34, 30, 70))
        if kind == 0:
            paste(img, hero(pose="run", phase=.25), 6, x + 135, 790)
            d.polygon([(x + 135, 520), (x + 115, 560), (x + 155, 560)], fill=col)
        else:
            paste(img, hero(pose="ready"), 5, x + 90, 790)
            paste(img, leo(view="back"), 5, x + 200, 790)
        d.text((x + 135, 870), t1, font=font(800, 40), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, 912), t2, font=font(700, 20), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    d.text((120, 1020), "GO UP|", font=font(800, 34), fill=OL, anchor="lm")
    return fin(img, "GO UP, OR STAY. COMMENT BELOW.", {"GO", "UP", "STAY"})


PANELS = [
    ("1", "0.0", "ХУК: лицо в красном, плашка голосования", p01), ("2", "2.5", "Дед у ворот под дождём", p02),
    ("3", "4.5", "Дед под экраном: одно имя", p03), ("4", "7.0", "Маска: MIDNIGHT · ELIMINATION", p04),
    ("5", "9.5", "VS: проигравшие домой", p05), ("6", "12.0", "Рейтинги: ты 59, самый слабый", p06),
    ("7", "15.0", "Ночной стадион, маска в VIP-ложе", p07), ("8", "17.5", "Cruz проходит Einar", p08),
    ("9", "20.0", "Удар Benali с лёта", p09), ("10", "21.5", "Кончик пальца, мяч в штангу", p10),
    ("11", "23.5", "Лицом в мокрую траву (сверху)", p11), ("12", "25.5", "Треснувшая карточка 59", p12),
    ("13", "28.0", "Голос деда над полем", p13), ("14", "30.0", "Память EP2: «getting back up»", p14),
    ("15", "34.5", "Встаёт под прожектором", p15), ("16", "36.5", "Кулак и красная нить: клятва", p16),
    ("17", "40.0", "«Лучший вратарь мира»", p17), ("18", "44.0", "ГЛАЗА ВСПЫХИВАЮТ", p18),
    ("19", "46.0", "Видит удар заранее", p19), ("20", "48.0", "Три сейва (шлейф)", p20),
    ("21", "50.0", "Рейтинг 59 → 74", p21), ("22", "52.0", "0–0 = оба блока домой", p22),
    ("23", "56.5", "Последний угловой", p23), ("24", "58.5", "Бежит вперёд, ворота пусты", p24),
    ("25", "61.5", "Leo: эгоист", p25), ("26", "65.0", "Голосование GO UP / STAY", p26),
]


def sheets(src, out):
    F = lambda w, s: ImageFont.truetype(os.path.join(FONTDIR, f"Poppins-{w}.ttf"), s)
    CY = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    PW, PH, LH, C = 360, 640, 130, 3
    groups = [PANELS[i:i + 9] for i in range(0, len(PANELS), 9)]
    for gi, grp in enumerate(groups):
        rows = (len(grp) + C - 1) // C
        W = Image.new("RGB", (C * PW + (C + 1) * 12, 90 + rows * (PH + LH + 12)), (14, 16, 22))
        d = ImageDraw.Draw(W)
        d.text((20, 45), f"EP12 «MIDNIGHT MATCH» · storyboard v3 · {gi + 1}/{len(groups)}", font=F(800, 32), fill=(250, 206, 40), anchor="lm")
        for i, (sid, t, note, fn) in enumerate(grp):
            p = Image.open(f"{src}/{sid.zfill(2)}.png").resize((PW, PH), Image.LANCZOS)
            x = 12 + (i % C) * (PW + 12); y = 90 + (i // C) * (PH + LH + 12)
            W.paste(p, (x, y))
            d.rectangle([x, y + PH, x + PW, y + PH + LH], fill=(28, 30, 40))
            d.rounded_rectangle([x + 10, y + PH + 12, x + 100, y + PH + 52], 10, fill=(250, 206, 40))
            d.text((x + 55, y + PH + 32), f"#{sid}", font=F(800, 24), fill=(14, 16, 22), anchor="mm")
            d.text((x + 115, y + PH + 32), f"{t} s", font=F(700, 24), fill=(200, 205, 220), anchor="lm")
            words, lines, cur = note.split(), [], ""
            for w in words:
                if len(cur + " " + w) > 26:
                    lines.append(cur); cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for k, ln in enumerate(lines[:2]):
                d.text((x + 12, y + PH + 70 + k * 30), ln, font=ImageFont.truetype(CY, 20), fill=(245, 245, 250))
        W.save(f"{out}/EP12_storyboard_v3_{gi + 1}.png")


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(src, exist_ok=True); os.makedirs(out, exist_ok=True)
    only = sys.argv[3:] or None
    for sid, t, note, fn in PANELS:
        if only and sid not in only:
            continue
        fn().convert("RGB").save(f"{src}/{sid.zfill(2)}.png")
    if not only:
        sheets(src, out)
    print("done")
