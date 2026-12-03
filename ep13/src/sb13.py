"""EP13 'Keeper Goes Up' storyboard (cut B, 65 s). python3 sb13.py PANELDIR SHEETDIR [ids]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep12", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep11", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep10", "src"))
from sb12 import *
import sb12, sb10

EP = 13
sb10.EP = 13


def fin(img, text, keys=(), kc=C_Y):
    banner(img, EP)
    cap(img, text, keys, kc)
    return img


def over_head(img, x, top, n, col=GOLD, s=1.0):
    """'real-life rating' floating over a player's head"""
    d = ImageDraw.Draw(img)
    w, h = 64 * s, 40 * s
    d.rounded_rectangle([x - w / 2 - 3, top - h - 14, x + w / 2 + 3, top - 11], 10, fill=OL)
    d.rounded_rectangle([x - w / 2, top - h - 11, x + w / 2, top - 14], 8, fill=col)
    dark = (30, 26, 20) if sum(col) > 400 else C_W
    d.text((x, top - h / 2 - 12), str(n), font=font(800, int(28 * s)), fill=dark, anchor="mm")
    d.polygon([(x - 8, top - 14), (x + 8, top - 14), (x, top - 4)], fill=col)


def put(img, fn, S, x, by, n=None, col=GOLD, rot=0, **kw):
    sp = fn(**kw)
    s_ = paste(img, sp, S, x, by, rot=rot)
    if n is not None:
        over_head(img, x, by - s_.height, n, col, s=max(.7, S / 9))
    return s_


def goal_bg(cam_y=640):
    im = night_stadium(vip=False)
    return im


# ================================================================== panels
def p01():   # hook: keeper sprinting away from his empty goal
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 700, 300, 165, depth=30)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 580), "EMPTY", font=font(800, 30), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    put(img, hero, 13, FW / 2, 1160, pose="run", phase=.25, mouth="open")
    speed(img, FW / 2, 950, n=30, a=110, seed=1)
    rain_heavy(img, 1, 70)
    score_bar(img, 380, "S", "A", "0–0", "89:58")
    plaque(img, 1190, "NOW OR NEVER")
    return fin(img, "YOU VOTED: GO UP. A GOALKEEPER LEAVES HIS GOAL.", {"GO", "UP.", "GOAL."})


def p01b():   # the viewer's comment that decided it (no name)
    img = bg_ = night_stadium(vip=False).filter(ImageFilter.GaussianBlur(6))
    tint(img, (0, 0, 0), 90)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 420), "YOU DECIDED", font=font(800, 36), fill=C_Y, anchor="mm", stroke_width=5, stroke_fill=OL)
    d.rounded_rectangle([70, 500, 650, 760], 28, fill=(250, 250, 252), outline=OL, width=8)
    d.ellipse([100, 540, 170, 610], fill=(180, 186, 200))
    d.text((195, 575), "Go up, it's", font=font(800, 44), fill=OL, anchor="lm")
    d.text((195, 640), "now or never", font=font(800, 44), fill=OL, anchor="lm")
    d.text((610, 715), "top comment", font=font(700, 22), fill=(220, 50, 70), anchor="rm")
    hx, hy = 452, 715
    d.ellipse([hx - 14, hy - 10, hx, hy + 2], fill=(220, 50, 70)); d.ellipse([hx - 2, hy - 10, hx + 12, hy + 2], fill=(220, 50, 70))
    d.polygon([(hx - 14, hy - 3), (hx + 12, hy - 3), (hx - 1, hy + 12)], fill=(220, 50, 70))
    d.rounded_rectangle([140, 830, 580, 900], 18, fill=(40, 40, 52))
    d.rounded_rectangle([140, 830, 140 + 440 * .64, 900], 18, fill=C_Y)
    d.text((160, 865), "GO UP 64%", font=font(800, 30), fill=OL, anchor="lm")
    d.text((560, 865), "STAY 36%", font=font(800, 26), fill=C_W, anchor="rm")
    return fin(img, "IT'S NOW OR NEVER.", {"NOW", "NEVER."})


def p02():
    img = new(); checker(img)
    scoreboard(img, 380, "0 – 0", "89:58", clock_col=R_)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 700, 630, 900], 20, fill=(180, 20, 30), outline=OL, width=8)
    d.text((FW / 2, 760), "DRAW =", font=font(800, 50), fill=C_W, anchor="mm")
    d.text((FW / 2, 840), "BOTH BLOCKS OUT", font=font(800, 50), fill=C_W, anchor="mm")
    return fin(img, "IF THIS CORNER FAILS, HIS WHOLE TEAM GOES HOME.", {"FAILS,", "HOME."}, R_)


def p03():   # everyone laughs — ratings over heads
    img = night_stadium(vip=False)
    for x, fn, n in ((150, cruz, 84), (330, benali, 86), (520, ten, 80)):
        put(img, fn, 10, x, 1150, n, mouth="grin")
    rain_heavy(img, 3, 60)
    return fin(img, "EVERYONE LAUGHS. A KEEPER IN THE BOX?", {"LAUGHS.", "KEEPER"})


def p04():
    _f = sb12.fin; sb12.fin = lambda img, *a, **k: img
    img = sb12.p23(); sb12.fin = _f
    return fin(img, "LEO TAKES IT. LEO NEVER PASSES.", {"NEVER"}, BLUE)


def p05():   # Leo looks at the hero, the cross curls in
    img = night_stadium(vip=False).filter(ImageFilter.GaussianBlur(3))
    paste(img, leo(look=1, mouth="flat"), 34, FW / 2, 1900)
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(lerp(120, 640, t), 560 - 260 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    for i in range(0, 30):
        d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 120), width=6)
    ball(img, 640, 540, 4)
    return fin(img, "BUT TONIGHT… HE PASSES.", {"PASSES."}, G_)


def p06():   # eyes burn green, the ball's landing spot drawn in the air
    img, x0, top = angry_hero(52, 700 - 13 * 52 + 39 * 52)
    g = grey_world(img)
    eye_fire(g, x0, top, 52)
    d = ImageDraw.Draw(g, "RGBA")
    pts = [(lerp(-40, 560, t), 620 - 160 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    for i in range(0, 30, 2):
        d.line([pts[i], pts[i + 1]], fill=EYE_G + (230,), width=10)
    d.ellipse([530, 590, 590, 650], outline=EYE_G + (255,), width=8)
    return fin(g, "YOUR EYES BURN GREEN. YOU SEE IT BEFORE IT LANDS.", {"GREEN.", "BEFORE"}, G_)


def p07():   # jumps higher than anyone
    img = night_stadium(vip=False)
    for x, fn, y in ((200, benali, 1150), (520, ten, 1160)):
        put(img, fn, 11, x, y, pose="celebrate", mouth="open")
    put(img, hero, 12, 360, 860, pose="celebrate", mouth="open")
    shadow(img, 360, 1170, 200)
    ball(img, 380, 330, 5)
    speed(img, 360, 600, n=20, a=90, seed=7)
    return fin(img, "YOU JUMP HIGHER THAN ANYONE.", {"HIGHER"})


def p08():   # EPIC: bicycle kick frozen at the top
    img = new((10, 12, 22))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(300, 0), (420, 0), (720, 1280), (0, 1280)], fill=(255, 250, 220, 55))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
    sp = hero(pose="kick", phase=0.85, mouth="open")
    big_ = big(sp, 16).rotate(180, resample=Image.NEAREST, expand=True)            # upside-down: overhead kick
    img.alpha_composite(big_, (int(FW / 2 - big_.width / 2), 520))
    x0 = FW / 2 - big_.width / 2
    ball(img, 250, 520, 7)
    impact_lines(img, 270, 560, 0, .05, n=14)
    d = ImageDraw.Draw(img)
    rr = random.Random(8)
    for _ in range(60):                                     # rain drops hanging in the air (time stopped)
        x, y = rr.randint(0, FW), rr.randint(200, 1250)
        d.ellipse([x - 4, y - 8, x + 4, y + 8], fill=(190, 215, 255))
    return fin(img, "BICYCLE KICK.", {"BICYCLE", "KICK."})


def p09():   # GOAL — camera in the net, Salas on the floor
    img = night_stadium(vip=False)
    paste(img, salas(pose="hurt", mouth="open"), 9, 520, 1160)
    shadow(img, 520, 1165, 180)
    ball(img, 330, 520, 14)
    net_overlay = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(net_overlay)
    for x in range(-40, FW + 40, 46):
        nd.line([(x, 0), (x + 30 + 60 * math.exp(-((x - 330) / 160) ** 2), FH)], fill=(255, 255, 255, 140), width=4)
    for y in range(0, FH, 46):
        nd.line([(0, y), (FW, y + 20)], fill=(255, 255, 255, 140), width=4)
    img.alpha_composite(net_overlay)
    img = flash(img, .15, (255, 240, 200))
    return fin(img, "GOAL. THE KEEPER SCORES.", {"GOAL.", "SCORES."}, G_)


def p10():
    img = new(); checker(img)
    scoreboard(img, 380, "1 – 0", "89:50", clock_col=C_Y)
    d = ImageDraw.Draw(img)
    goal_front(img, FW / 2, 1100, 300, 170, depth=30)
    d.text((FW / 2, 860), "YOUR GOAL: EMPTY", font=font(800, 40), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    return fin(img, "ONE–NIL. TEN SECONDS LEFT. YOUR GOAL IS EMPTY.", {"TEN", "EMPTY."}, R_)


def p11():   # Cruz sprinting at the empty goal
    img = night_stadium(vip=False)
    put(img, cruz, 13, 360, 1250, 84, pose="run", phase=.3, mouth="open")
    ball(img, 470, 1210, 4)
    speed(img, 360, 900, n=30, a=130, seed=11)
    rain_heavy(img, 11, 70)
    return fin(img, "CRUZ. THE FASTEST PLAYER HERE. SPRINTING AT IT.", {"FASTEST"}, R_)


def p12():   # top-down: the gap — he'll never make it
    img = new(); turf_ = topdown_grass(12)
    img = turf_
    d = ImageDraw.Draw(img)
    d.rectangle([60, 120, FW - 60, 1240], outline=(232, 238, 232), width=6)
    d.line([(60, 680), (FW - 60, 680)], fill=(232, 238, 232), width=6)
    d.rectangle([240, 1110, 480, 1240], outline=(232, 238, 232), width=6)
    d.rectangle([300, 1240, 420, 1262], fill=(250, 250, 252))
    for fn, x, y in ((cruz, 420, 860), (hero, 260, 420), (einar, 330, 1060)):
        paste(img, fn().crop((0, 0, 24, 19)), 5, x, y)
    ball(img, 430, 900, 3)
    od = ImageDraw.Draw(img, "RGBA")
    od.line([(420, 880), (360, 1230)], fill=(240, 80, 80, 220), width=8)
    od.line([(260, 440), (300, 900)], fill=(110, 222, 120, 200), width=8)
    d.text((FW / 2, 600), "TOO FAR", font=font(800, 48), fill=R_, anchor="mm", stroke_width=6, stroke_fill=OL)
    return fin(img, "YOU'LL NEVER MAKE IT BACK.", {"NEVER"}, R_)


def p13():   # Einar's sliding block on the goal line
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 1060, 680, 380, depth=60)
    paste(img, einar(pose="reach", mouth="open"), 11, 380, 1080, rot=-80)
    shadow(img, 380, 1085, 260)
    ball(img, 470, 900, 5)
    splashes(img, 380, 1080, 200, 24, 13)
    return fin(img, "EINAR THROWS HIMSELF IN FRONT OF THE BALL.", {"EINAR"}, BLUE)


def p14():   # impact on the knee, red flash
    img = new((60, 10, 14))
    d = ImageDraw.Draw(img)
    d.rectangle([260, 640, 460, 1180], fill=(244, 214, 196), outline=OL, width=8)     # Einar's leg (close)
    d.rectangle([260, 980, 460, 1180], fill=(240, 240, 246), outline=OL, width=8)     # sock
    ball(img, 520, 760, 20)
    impact_lines(img, 430, 820, 0, .05, n=16)
    vignette(img, (200, 0, 0), 220)
    return fin(img, "IT SMASHES INTO HIS KNEE.", {"KNEE."}, R_)


def p15():   # final whistle: Block A on their knees
    img = night_stadium(vip=False)
    for x, fn in ((150, cruz), (330, benali), (520, ten)):
        paste(img, fn(pose="sit", mouth="sad"), 9, x, 1150)
    put(img, leo, 9, 640, 1150, 76, pose="celebrate")
    return fin(img, "FINAL WHISTLE. BLOCK S WINS. BLOCK A GOES HOME.", {"WINS.", "HOME."}, G_)


def p16():
    img = new(); checker(img)
    rating_card(img, FW / 2, 660, "S0 · YOU", 81, GOLD, face_of(hero), s=1.9, glow=(255, 220, 120))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 110, 920, FW / 2 + 110, 970], 14, fill=(40, 150, 70))
    d.text((FW / 2, 945), "TOP 50", font=font(800, 30), fill=C_W, anchor="mm")
    return fin(img, "YOUR RATING: EIGHTY-ONE. TOP FIFTY.", {"EIGHTY-ONE.", "TOP"}, C_Y)


def p17():   # Einar doesn't get up
    img = topdown_grass(17)
    sp = einar(pose="hurt", mouth="sad").rotate(90, resample=Image.NEAREST, expand=True)
    paste(img, sp, 16, FW / 2, 1100)
    paste(img, hero(view="back", gloves=False), 10, 600, 1500)
    rain_heavy(img, 17, 60)
    vignette(img, a=170)
    return fin(img, "BUT EINAR DOESN'T GET UP.", {"DOESN'T"}, R_)


def p18():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 480, 8, tint=True)
    board(img, 110, 820, 500, 190, [("INJURED = OUT", 50, R_, 70), ("…unless someone gives points", 26, C_W, 140)])
    return fin(img, "INJURED PLAYERS GO HOME. UNLESS SOMEONE GIVES HIM THEIR POINTS.", {"HOME.", "POINTS."}, R_)


def p18b():   # the DOCTOR card — viewers name the doctor
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([70, 380, 650, 1000], 30, fill=(240, 244, 250), outline=OL, width=8)
    d.rounded_rectangle([70, 380, 650, 470], 30, fill=(40, 120, 220))
    d.text((FW / 2, 425), "WANTED: A DOCTOR", font=font(800, 40), fill=C_W, anchor="mm")
    d.rectangle([310, 520, 410, 560], fill=(220, 40, 50)); d.rectangle([340, 490, 380, 590], fill=(220, 40, 50))  # red cross
    paste(img, einar(pose="hurt", mouth="sad"), 7, FW / 2, 820)
    d.text((FW / 2, 870), "Who can fix Einar's knee?", font=font(800, 30), fill=OL, anchor="mm")
    d.text((FW / 2, 920), "Most-liked doctor walks in next episode", font=font(700, 22), fill=(80, 80, 100), anchor="mm")
    d.rounded_rectangle([90, 1040, FW - 90, 1120], 18, fill=(246, 246, 250), outline=OL, width=4)
    d.text((120, 1080), "Dr. …|", font=font(800, 34), fill=OL, anchor="lm")
    return fin(img, "KNOW A DOCTOR WHO CAN FIX HIS KNEE? NAME HIM BELOW.", {"DOCTOR", "BELOW."}, BLUE)


def p19():   # the trade: your card falls
    img = new(); checker(img)
    rating_card(img, 200, 640, "S0 · YOU", 60, (170, 60, 60), face_of(hero), s=1.3)
    rating_card(img, 520, 640, "EINAR", 73, (60, 180, 90), face_of(einar), s=1.3)
    d = ImageDraw.Draw(img)
    d.line([(290, 640), (420, 640)], fill=C_Y, width=10)
    d.polygon([(420, 620), (450, 640), (420, 660)], fill=C_Y)
    d.text((FW / 2 - 90, 900), "81", font=font(800, 60), fill=R_, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.polygon([(FW / 2 - 30, 880), (FW / 2 + 20, 900), (FW / 2 - 30, 920)], fill=R_, outline=OL)
    d.text((FW / 2 + 90, 900), "60", font=font(800, 60), fill=R_, anchor="mm", stroke_width=6, stroke_fill=OL)
    return fin(img, "GIVE EINAR YOUR POINTS… AND DROP TO THE BOTTOM?", {"GIVE", "BOTTOM?"})


def p20():   # or keep them: Einar limps to the black car
    img = gate_bg()
    black_car(img, 300, 1000, 1.0)
    paste(img, einar(mouth="sad"), 8, 230, 1000)
    paste(img, hero(view="back", gloves=False), 20, 560, 1560)
    rain_heavy(img, 20, 80)
    return fin(img, "OR KEEP THEM… AND WATCH HIM LEAVE?", {"KEEP", "LEAVE?"}, BLUE)


def p21():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 150, 400, FW / 2 + 150, 444], 14, fill=(220, 50, 50))
    d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for x, col, t1, t2, kind in ((70, C_Y, "GIVE", "YOU DROP TO 60", 0), (380, BLUE, "KEEP", "EINAR GOES HOME", 1)):
        d.rounded_rectangle([x - 6, 470, x + 276, 830], 22, fill=col)
        d.rounded_rectangle([x, 476, x + 270, 824], 18, fill=(34, 30, 70))
        paste(img, hero(gloves=False), 5, x + 90, 790); paste(img, einar(mouth="sad" if kind else "smile"), 5, x + 190, 790)
        d.text((x + 135, 870), t1, font=font(800, 40), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, 912), t2, font=font(700, 20), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    d.text((120, 1020), "GIVE|", font=font(800, 34), fill=OL, anchor="lm")
    d.rounded_rectangle([170, 1090, 550, 1140], 14, fill=(40, 120, 220))
    d.text((FW / 2, 1115), "+ NAME THE DOCTOR 🩺".replace("🩺", ""), font=font(800, 26), fill=C_W, anchor="mm")
    return fin(img, "GIVE OR KEEP? AND NAME THE DOCTOR WHO SAVES EINAR.", {"GIVE", "KEEP?", "DOCTOR"})


PANELS = [
    ("1", "0.0", "ХУК: бежит от пустых ворот, NOW OR NEVER", p01), ("1b", "2.0", "Комментарий зрителя + GO UP 64%", p01b),
    ("2", "3.5", "0–0 = оба блока домой", p02),
    ("3", "6.0", "Смеются; рейтинги над головами", p03), ("4", "8.5", "Leo у флажка", p04),
    ("5", "11.0", "Leo смотрит — и пасует", p05), ("6", "13.0", "Глаза: видит, куда упадёт", p06),
    ("7", "16.5", "Выпрыгивает выше всех", p07), ("8", "18.5", "ЭПИК: удар через себя", p08),
    ("9", "20.5", "ГОЛ: камера в сетке", p09), ("10", "23.0", "1–0, ворота пусты", p10),
    ("11", "26.5", "Cruz летит к пустым", p11), ("12", "29.5", "Сверху: не успевает", p12),
    ("13", "31.5", "Einar в подкате на линии", p13), ("14", "34.0", "Удар в колено", p14),
    ("15", "36.0", "Свисток: Block A домой", p15), ("16", "39.5", "Рейтинг 81, TOP 50", p16),
    ("17", "42.5", "Einar не встаёт", p17), ("18", "45.0", "INJURED = OUT", p18),
    ("18b", "48.0", "КАРТОЧКА ВРАЧА: назови в комментах", p18b), ("19", "51.0", "Отдать очки: 81 → 60", p19), ("20", "55.0", "Или Einar уезжает", p20),
    ("21", "59.0", "Голосование GIVE / KEEP", p21),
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
        d.text((20, 45), f"EP13 «KEEPER GOES UP» (B, 65 s) · storyboard v2 · {gi + 1}/{len(groups)}", font=F(800, 30), fill=(250, 206, 40), anchor="lm")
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
        W.save(f"{out}/EP13_storyboard_v2_{gi + 1}.png")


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
