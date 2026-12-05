"""EP11 'The Secret' storyboard key frames (EP9/EP10 look). python3 sb11.py OUTDIR SHEETDIR"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ep10", "src"))
from sb10 import *
import sb10
import lowdive

EP = 11
sb10.EP = 11
R_, G_, BLUE = (240, 80, 80), (110, 222, 120), (92, 196, 252)


NOCAP = [False]


def fin(img, text, keys=(), kc=C_Y):
    if NOCAP[0]:
        return img
    banner(img, EP)
    cap(img, text, keys, kc)
    return img


def sig(text, keys, kc=C_Y, red=False):
    img = lowdive.frame(text=False).convert("RGBA")
    if red:
        tint(img, (220, 0, 0), 60)
    return fin(img, text, keys, kc)


def stadium_night():
    im = new((16, 18, 28)); wall(im, 520); tint(im, (0, 0, 20), 90); turf(im, 520, ly=640)
    return im


def p01():
    return sig("YOU SAVED IT. AND THAT'S THE WORST PART.", {"SAVED", "WORST"}, R_, red=True)


def p02():
    img = new(); wall(img, 560); turf(img, 560, ly=760)
    d = ImageDraw.Draw(img)
    for x in (90, 560):
        d.rectangle([x, 1100, x + 26, 1250], fill=OL); d.rectangle([x + 5, 1100, x + 21, 1250], fill=(120, 80, 50))
    paste(img, rafa(pose="sit", mouth="flat", gloves=False), 18, 360, 1240)
    d.rectangle([40, 1080, 680, 1112], fill=OL); d.rectangle([44, 1084, 676, 1108], fill=(160, 110, 66))
    vignette(img, a=120)
    return fin(img, "BEFORE TONIGHT ENDS, RAFA TELLS YOU ONE SECRET.", {"SECRET"})


def p03():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 380), "MOST OF YOU SAID", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    x, y, w, h = 200, 450, 320, 400
    d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], 22, fill=C_Y)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(34, 30, 70))
    paste(img, hero(pose="reach"), 6, x + 140, y + 340, rot=-30)
    paste(img, rafa(mouth="sad", gloves=False), 5, x + 250, y + 330)
    d.ellipse([x + w - 70, y - 30, x + w + 20, y + 60], fill=(60, 200, 90), outline=OL, width=5)
    d.line([(x + w - 45, y + 15), (x + w - 28, y + 33), (x + w + 2, y - 5)], fill=C_W, width=10)
    d.text((FW / 2, y + h + 60), "SAVE IT", font=font(800, 48), fill=C_Y, anchor="mm", stroke_width=5, stroke_fill=OL)
    return fin(img, "MOST OF YOU SAID: SAVE IT.", {"SAVE", "IT"})


def p04():
    img = stadium_night()
    d = ImageDraw.Draw(img); d.ellipse([FW / 2 - 8, 800, FW / 2 + 8, 812], fill=(236, 240, 236))
    paste(img, benali(), 8, FW / 2, 790); ball(img, FW / 2, 770, 3)
    rain(img, 0.4, a=80)
    paste(img, hero(view="back", pose="ready"), 22, FW / 2, 1560)
    vignette(img, a=170)
    return fin(img, "LAST KICK. BENALI. THE CANNON. RAIN.", {"CANNON"}, C_O)


def profile_card(img, y, sprite_fn, name, role, grade, rows, note, accent):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y, FW, y + 4], fill=accent)
    face = sprite_fn().crop((3, 6, 21, 20))
    img.alpha_composite(big(face, 14), (20, y + 10))
    d.text((300, y + 40), "PROFILE", font=font(800, 24), fill=accent)
    d.text((300, y + 80), name, font=font(800, 34), fill=C_W)
    d.text((300, y + 120), role, font=font(800, 24), fill=accent)
    d.rounded_rectangle([300, y + 160, 410, y + 260], 14, outline=accent, width=4, fill=(10, 10, 16))
    d.text((355, y + 185), "TOTAL", font=font(700, 18), fill=C_W, anchor="mm")
    d.text((355, y + 225), grade, font=font(800, 52), fill=C_W, anchor="mm")
    for k, (a, b) in enumerate(rows):
        d.text((430, y + 170 + k * 26), a, font=font(700, 16), fill=(170, 175, 190))
        d.text((530, y + 170 + k * 26), b, font=font(800, 17), fill=C_W)
    d.text((300, y + 290), note, font=font(700, 22), fill=C_W)


def p05():
    img = new((44, 24, 14))
    profile_card(img, 330, benali, "YOUSSEF BENALI", "ST · \"THE CANNON\"", "B",
                 [("AGE", "16"), ("HEIGHT", "1.83 m"), ("FROM", "Marseille"), ("WEAPON", "Volley")], "Always hits it high.", C_O)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 680, FW, 1030], fill=(10, 10, 16))
    d.text((FW / 2, 760), "SHOT", font=font(800, 40), fill=C_W, anchor="mm")
    d.text((FW / 2, 840), "S+", font=font(800, 110), fill=C_Y, anchor="mm", stroke_width=6, stroke_fill=OL)
    ring(img, FW / 2, 840, 110, C_Y, 220, 10)
    d.text((FW / 2, 985), "HIGH 99%", font=font(800, 34), fill=C_O, anchor="mm")
    return fin(img, "HE ALWAYS HITS IT HIGH. ALWAYS.", {"HIGH", "ALWAYS"}, C_O)


def p06():
    img = stadium_night()
    d = ImageDraw.Draw(img); d.rectangle([0, 1180, FW, 1192], fill=(236, 240, 236))
    paste(img, hero(pose="ready", mouth="flat"), 30, FW / 2, 1900)
    rain(img, 0.7, a=80)
    for x in (230, 490):
        d.line([(x, 1240), (x, 1270)], fill=(255, 255, 255), width=6)
    return fin(img, "SO YOU STAY UP… AND WAIT.", {"UP", "WAIT"})


def p07():
    img = new((20, 20, 28))
    by = 1750; S_ = 44
    sp = benali(look=1)
    paste(img, sp, S_, FW / 2, by)
    x0, top = FW / 2 - sp.width * S_ / 2, by - sp.height * S_
    d = ImageDraw.Draw(img)
    for ex in (9, 13):                                   # eye whites so the look reads on dark skin
        X, Y = x0 + ex * S_, top + 13 * S_
        d.rectangle([X - S_ // 2, Y, X + 2 * S_ - 1, Y + 2 * S_ - 1], fill=(245, 245, 245))
        d.rectangle([X + S_, Y, X + 2 * S_ - 1, Y + S_ + S_ // 2], fill=OL)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.line([(520, 760), (700, 240)], fill=(255, 200, 60, 180), width=10)
    img.alpha_composite(ov)
    vignette(img, a=160)
    return fin(img, "HE LOOKS AT YOUR TOP CORNER.", {"TOP", "CORNER"})


def p08():
    img = stadium_night()
    d = ImageDraw.Draw(img)
    for k in range(40):
        x = 120 + k * 10; y = 1100 + random.Random(k).randint(-30, 30)
        d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=(200, 230, 255))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.line([(0, 1110), (430, 1100)], fill=(255, 255, 255, 120), width=30)
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(10)))
    ball(img, 500, 1030, 11)
    speed(img, 500, 1100, n=24, a=100, seed=8)
    rain(img, 0.2, a=80)
    return fin(img, "THEN HE HITS IT LOW. HARD. YOUR LEFT.", {"LOW", "LEFT"}, R_)


def p09():
    img = lowdive.frame(text=False).convert("RGBA")
    img = img.crop((0, 240, FW, FH)).resize((FW, FH - 240))
    base = new((20, 24, 36)); base.alpha_composite(img, (0, 240))
    tint(base, (0, 0, 30), 60)
    speed(base, 360, 760, n=30, a=110, seed=4)
    return fin(base, "YOU DROP LIKE A STONE.", {"DROP", "STONE"})


def p10():
    return sig("BOTH GLOVES. ON THE BALL.", {"GLOVES", "BALL"})


def p11():
    img = new((10, 12, 20))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([60, 300, 700, 940], fill=(255, 240, 200, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
    ball(img, FW / 2, 640, 26)
    g = glove_sprite()
    paste(img, g, 22, 180, 1000, rot=-70)
    paste(img, g.transpose(Image.FLIP_LEFT_RIGHT), 22, 540, 1000, rot=70)
    d = ImageDraw.Draw(img)
    for k in range(30):
        rr = random.Random(k)
        x, y = rr.randint(40, 680), rr.randint(260, 1200)
        d.ellipse([x - 5, y - 9, x + 5, y + 9], fill=(170, 210, 255))
    return fin(img, "IT DOESN'T MOVE.", {"MOVE"})


def p12():
    img = new(); checker(img)
    scoreboard(img, 470, "1 – 1", "00:00", clock_col=G_)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 760), "BLOCK S SURVIVES", font=font(800, 46), fill=G_, anchor="mm", stroke_width=6, stroke_fill=OL)
    return fin(img, "FINAL WHISTLE. ONE–ONE. BLOCK S SURVIVES.", {"SURVIVES"}, G_)


def p13():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 600, 9.8, tint=True)
    return fin(img, "THEN THE SCREEN REMEMBERS THE RULE.", {"RULE"}, R_)


def p14():
    img = new(); checker(img)
    ranking(img, 330, [("#98", "TANAKA", "BLOCK A"), ("#99", "S0 · YOU", "BLOCK S"),
                       ("#100", "VARGAS", "BLOCK S"), ("#13", "MORENO", "BLOCK S")], hi=3)
    d = ImageDraw.Draw(img)
    d.line([(90, 700), (630, 700)], fill=(255, 255, 255), width=8)
    d.text((FW / 2, 840), "GO HOME", font=font(800, 64), fill=R_, anchor="mm", stroke_width=6, stroke_fill=OL)
    return fin(img, "RAFA. NUMBER THIRTEEN. YOU GO HOME.", {"RAFA", "HOME"}, R_)


def p15():
    img = new(); wall(img, 700); turf(img, 700, ly=900)
    for x, fn, kw in ((150, einar, {"look": 0}), (360, hero, {"mouth": "sad"}), (570, leo, {"look": -1})):
        paste(img, fn(**kw), 9, x, 1150)
        shadow(img, x, 1155, 140)
    vignette(img, a=140)
    return fin(img, "NOBODY CELEBRATES. NOT EVEN YOU.", {"NOBODY"})


def p16():
    img = new((210, 214, 220))
    d = ImageDraw.Draw(img)
    for x in range(0, FW, 120):                                       # lockers
        d.rectangle([x + 6, 200, x + 114, 900], fill=(90, 110, 140), outline=OL, width=4)
        d.rectangle([x + 20, 260, x + 100, 270], fill=(60, 74, 96))
        d.rectangle([x + 90, 520, x + 100, 560], fill=(200, 200, 210))
    for i, y in enumerate(range(900, FH, 60)):
        for x in range(0, FW, 60):
            d.rectangle([x, y, x + 59, y + 59], fill=(176, 184, 196) if (x // 60 + i) % 2 else (160, 168, 182), outline=(120, 126, 140), width=3)
    d.rectangle([40, 900, 680, 950], fill=(160, 110, 66), outline=OL, width=4)   # bench
    d.rounded_rectangle([180, 760, 540, 900], 30, fill=(40, 44, 60), outline=OL, width=6)   # the bag
    d.rectangle([200, 790, 520, 870], fill=(26, 28, 40))
    d.rounded_rectangle([300, 800, 420, 860], 10, outline=(252, 140, 27), width=4)          # empty glove space (dashed look)
    d.line([(330, 650), (360, 760)], fill=OL, width=10); d.line([(390, 650), (360, 760)], fill=OL, width=10)
    paste(img, rafa(pose="stand", mouth="sad", gloves=False), 9, 560, 1000)
    return fin(img, "RAFA PACKS HIS BAG. NO GLOVES INSIDE.", {"GLOVES"}, C_O)


def black_car(img, x, y, s=1.0):
    d = ImageDraw.Draw(img)
    w, h = 420 * s, 150 * s
    d.rounded_rectangle([x, y - h, x + w, y], 26, fill=(20, 20, 26), outline=OL, width=5)
    d.rounded_rectangle([x + 70 * s, y - h - 90 * s, x + w - 80 * s, y - h + 10], 30, fill=(20, 20, 26), outline=OL, width=5)
    d.rectangle([x + 100 * s, y - h - 70 * s, x + w - 110 * s, y - h], fill=(60, 70, 90))
    for cx in (x + 90 * s, x + w - 90 * s):
        d.ellipse([cx - 45 * s, y - 45 * s, cx + 45 * s, y + 45 * s], fill=(30, 30, 36), outline=OL, width=5)
        d.ellipse([cx - 18 * s, y - 18 * s, cx + 18 * s, y + 18 * s], fill=(120, 120, 130))
    d.rectangle([x + w - 20, y - h + 30, x + w - 4, y - h + 50], fill=(255, 230, 140))


def gate_bg():
    img = new((30, 34, 50))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, FW, 520], fill=(22, 26, 44))
    for k in range(40):
        rr = random.Random(k); d.point((rr.randint(0, FW), rr.randint(0, 400)), fill=(230, 230, 240))
    d.rectangle([0, 300, FW, 760], fill=(110, 112, 120))
    for x in range(60, FW, 60):
        d.rectangle([x, 520, x + 10, 760], fill=(40, 40, 48))
    d.rectangle([0, 510, FW, 524], fill=(40, 40, 48))
    d.rectangle([250, 360, 470, 470], fill=(20, 20, 26)); d.rectangle([330, 380, 390, 450], fill=(252, 140, 27))
    d.text((FW / 2, 340), "GUARDIAN", font=font(800, 34), fill=(70, 72, 84), anchor="mm")
    d.rectangle([0, 760, FW, FH], fill=(70, 72, 80))
    for x in range(0, FW, 160):
        d.rectangle([x + 40, 1000, x + 120, 1010], fill=(230, 230, 230))
    return img


def p17():
    img = gate_bg()
    black_car(img, 260, 980, 1.0)
    paste(img, rafa(mouth="flat", gloves=False), 8, 200, 980)
    return fin(img, "AT THE GATE, HE STOPS.", {"STOPS"})


def p18():
    img = gate_bg()
    black_car(img, 300, 900, 0.7)
    paste(img, rafa(gloves=False), 5, 260, 900)
    paste(img, hero(view="back", pose="run", phase=0.3), 20, 360, 1500)
    return fin(img, "YOU WALK OVER. YOU OWE HIM THAT.", {"OWE"})


def p19():
    img = new((24, 26, 40))
    d = ImageDraw.Draw(img)
    sk, skh = (205, 150, 110), (240, 196, 160)
    d.rounded_rectangle([-40, 640, 330, 760], 40, fill=sk, outline=OL, width=8)            # Rafa's hand from the left
    d.rounded_rectangle([390, 700, 760, 820], 40, fill=skh, outline=OL, width=8)          # hero's hand from the right
    d.rectangle([650, 690, 760, 830], fill=(40, 168, 74))
    d.rectangle([600, 700, 640, 820], fill=(225, 30, 40))                                  # red bracelet
    d.rounded_rectangle([240, 670, 500, 730], 16, fill=(222, 40, 44), outline=OL, width=6) # the headband
    d.line([(260, 700), (480, 700)], fill=(255, 120, 120), width=6)
    ring(img, 370, 700, 160, C_Y, 160, 8)
    return fin(img, "HE GIVES YOU HIS RED HEADBAND.", {"RED", "HEADBAND"}, R_)


def p20():
    img = new(); checker(img)
    ranking(img, 330, [("#97", "SILVA", "BLOCK B"), ("#98", "TANAKA", "BLOCK A"),
                       ("#99", "S0 · YOU", "BLOCK S"), ("#100", "VARGAS", "BLOCK S")], hi=2, hi_col=(40, 150, 70),
            arrow=((FW / 2, 860), "+113", G_))
    return fin(img, "TWO HUNDRED TWELVE… TO NINETY-NINE.", {"NINETY-NINE"}, G_)


def p21():
    img = new((10, 12, 22))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(330, 0), (390, 0), (620, 1180), (100, 1180)], fill=(255, 250, 220, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1000, FW, FH], fill=(30, 60, 40))
    d.ellipse([200, 1080, 520, 1160], fill=(60, 100, 66))
    paste(img, hero(mouth="flat"), 9, 360, 1130)
    d.rounded_rectangle([200, 300, 520, 360], 18, fill=(40, 150, 70))
    d.text((FW / 2, 330), "TOP 100 · SAFE", font=font(800, 30), fill=C_W, anchor="mm")
    return fin(img, "TOP HUNDRED. SAFE. FOR NOW.", {"SAFE"}, G_)


def p22():
    img = gate_bg()
    black_car(img, 200, 1300, 1.6)
    paste(img, rafa(mouth="open", gloves=False, look=1), 26, 250, 1700)
    vignette(img, a=170)
    return fin(img, "THEN RAFA WHISPERS THE SECRET.", {"SECRET"})


def photo84(img, cx, cy, w):
    h = w * 1.25
    d = ImageDraw.Draw(img)
    d.rectangle([cx - w / 2 - 22, cy - h / 2 - 22, cx + w / 2 + 22, cy + h / 2 + 22], fill=(120, 80, 40), outline=OL, width=6)
    d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(214, 196, 160))
    ph = Image.new("RGBA", (int(w), int(h)), (190, 170, 130, 255)); pd = ImageDraw.Draw(ph)
    pd.rectangle([0, h * 0.62, w, h], fill=(120, 140, 90))
    yg = P(Kit((34, 120, 60), (240, 240, 240), (34, 120, 60), 1), "light", "short", (70, 46, 30), gloves=True, bracelet=True,
           pose="celebrate", mouth="smile")
    s = max(2, int(w / 40))
    sp = big(yg, s)
    ph.alpha_composite(sp, (int(w / 2 - sp.width / 2), int(h * 0.95 - sp.height)))
    ph = Image.blend(ph.convert("RGB"), Image.new("RGB", ph.size, (200, 170, 120)), 0.25).convert("RGBA")
    img.alpha_composite(ph, (int(cx - w / 2), int(cy - h / 2)))
    d.text((cx, cy + h / 2 + 12), "1984", font=font(800, int(w / 9)), fill=(80, 50, 30), anchor="mm")


def p23():
    img = new((8, 8, 12))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 900, FW, FH], fill=(50, 34, 24)); d.line([(0, 900), (FW, 900)], fill=(80, 56, 40), width=6)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([100, 300, 620, 1000], fill=(255, 230, 170, 50))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(50)))
    photo84(img, 380, 720, 220)
    mask_face(img, 240, 380, 3.5, tint=True)
    return fin(img, "THE MAN BEHIND THE MASK… HAS A PHOTO.", {"MASK", "PHOTO"})


def p24():
    img = new((20, 16, 12))
    photo84(img, FW / 2, 700, 480)
    return fin(img, "A YOUNG KEEPER. ORANGE GLOVES. RED STRING.", {"ORANGE", "RED"}, C_O)


def p25():
    img = new(); wall(img, FH)
    paste(img, hero(mouth="open"), 40, FW / 2, 1900)
    speed(img, FW / 2, 700, n=30, a=90, seed=9)
    return fin(img, "YOUR GRANDAD.", {"GRANDAD"})


def p26():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 140, 400, FW / 2 + 140, 444], 14, fill=(220, 50, 50))
    d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for x, col, t1, t2, kind in ((70, C_Y, "TELL GRANDAD", "CALL HIM TONIGHT", 0), (380, BLUE, "ASK THE MASK", "GO TO THE SCREEN", 1)):
        d.rounded_rectangle([x - 6, 470, x + 276, 830], 22, fill=col)
        d.rounded_rectangle([x, 476, x + 270, 824], 18, fill=(34, 30, 70))
        if kind == 0:
            paste(img, hero(pose="phone"), 6, x + 135, 790)
        else:
            mask_face(img, x + 135, 600, 2.6)
            paste(img, hero(view="back"), 5, x + 135, 800)
        d.text((x + 135, 870), t1, font=font(800, 30), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, 910), t2, font=font(700, 20), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    d.text((120, 1020), "ASK|", font=font(800, 34), fill=OL, anchor="lm")
    return fin(img, "DO YOU TELL GRANDAD… OR ASK THE MASK FIRST?", {"GRANDAD", "MASK"})


def p27():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 12", font=font(800, 90), fill=C_Y, anchor="mm", stroke_width=7, stroke_fill=OL)
    d.rounded_rectangle([FW / 2 - 170, 670, FW / 2 + 170, 770], 26, fill=(254, 44, 85), outline=OL, width=5)
    d.text((FW / 2, 720), "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    paste(img, glove_sprite(), 10, FW / 2 + 60, 1000, rot=-10)
    return fin(img, "COMMENT BELOW.", {"COMMENT"})


PANELS = [
    ("1", "0.0", "ХУК: кадр сейва, красная вспышка", p01), ("2", "2.0", "Rafa смотрит в камеру (петля)", p02),
    ("3", "5.0", "Голосование SAVE IT", p03), ("4", "7.0", "Пенальти глазами вратаря", p04),
    ("5", "10.0", "Профиль Benali: всегда верх", p05), ("6", "13.0", "Герой ждёт на линии", p06),
    ("7", "16.0", "Глаза Benali в верхний угол", p07), ("8", "18.5", "Удар низом по мокрой траве", p08),
    ("9", "21.5", "Герой падает (слоу-мо)", p09), ("10", "23.5", "КАДР СЕЙВА целиком", p10),
    ("11", "25.5", "Макро: перчатки, капли", p11), ("12", "27.5", "Табло 1–1, Block S живы", p12),
    ("13", "30.5", "Маска вспоминает правило", p13), ("14", "33.0", "#13 Rafa домой", p14),
    ("15", "36.0", "Никто не празднует", p15), ("16", "39.0", "Раздевалка: сумка без перчаток", p16),
    ("17", "42.0", "У ворот: чёрная машина", p17), ("18", "44.5", "Герой идёт к Rafa", p18),
    ("19", "47.0", "Красная повязка из рук в руки", p19), ("20", "50.0", "Рейтинг #212 → #99", p20),
    ("21", "53.5", "Один на поле ночью: TOP 100", p21), ("22", "56.5", "Rafa шепчет у машины", p22),
    ("23", "59.0", "Стол в темноте, фото в рамке", p23), ("24", "62.0", "Фото: молодой дед, 1984", p24),
    ("25", "65.0", "Лицо героя: шок", p25), ("26", "67.0", "Голосование: TELL / ASK", p26),
    ("27", "71.0", "Комментарий + PART 12", p27),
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
        d.text((20, 45), f"EP11 «THE SECRET» · storyboard v1 · {gi + 1}/{len(groups)}", font=F(800, 34), fill=(250, 206, 40), anchor="lm")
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
        W.save(f"{out}/EP11_storyboard_v1_{gi + 1}.png")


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
