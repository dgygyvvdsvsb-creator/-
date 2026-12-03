"""EP13 storyboard v3 — action-first, dynamic angles. python3 sb13b.py PANELDIR SHEETDIR [ids]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sb13 import *
import sb13


def dutch(img, deg, z=1.18):
    """tilted camera"""
    r = img.convert("RGB").rotate(deg, resample=Image.BICUBIC, center=(FW / 2, FH / 2))
    return cam(r.convert("RGBA"), z)


def scorebug(img, score="0–0", clock="89:58", extra=None):
    """small broadcast bug top-left under the caption area"""
    d = ImageDraw.Draw(img)
    x, y = 24, 330
    d.rounded_rectangle([x, y, x + 270, y + 50], 10, fill=(14, 16, 26), outline=C_Y, width=3)
    d.rectangle([x + 8, y + 12, x + 30, y + 38], fill=(40, 168, 74)); d.rectangle([x + 240, y + 12, x + 262, y + 38], fill=(230, 230, 236))
    d.text((x + 135, y + 25), f"S {score} A", font=font(800, 24), fill=C_W, anchor="mm")
    d.rounded_rectangle([x + 280, y, x + 380, y + 50], 10, fill=(200, 40, 50))
    d.text((x + 330, y + 25), clock, font=font(800, 22), fill=C_W, anchor="mm")
    if extra:
        d.rounded_rectangle([x, y + 58, x + 380, y + 98], 10, fill=(200, 40, 50))
        d.text((x + 190, y + 78), extra, font=font(800, 20), fill=C_W, anchor="mm")


def low_stadium():
    """camera at grass level: big sky + floodlights, horizon low"""
    img = night_stadium(vip=False)
    return cam(img, 1.0, dy=-180)


def motion_blur_bg(img, k=18):
    return img.filter(ImageFilter.BoxBlur(3)).transform(img.size, Image.AFFINE, (1, 0, 0, 0, 1, 0)).filter(ImageFilter.GaussianBlur(1))


# ---------------------------------------------------------------- panels
def q01():   # tracking shot from behind-low: keeper sprinting away from his own goal (goal behind us, huge)
    img = night_stadium(vip=False)
    speed(img, FW / 2, 700, n=36, a=120, r0=180, seed=1)
    put(img, hero, 15, 380, 1050, view="back", pose="run", phase=.3)
    shadow(img, 380, 1060, 220)
    # his own goal in the foreground, empty: posts at the frame edges, net close to the lens
    d = ImageDraw.Draw(img)
    for x in (16, FW - 40):
        d.rectangle([x - 6, 300, x + 30, FH], fill=OL); d.rectangle([x, 300, x + 24, FH], fill=(250, 250, 252))
    d.rectangle([0, 290, FW, 330], fill=OL); d.rectangle([0, 296, FW, 324], fill=(250, 250, 252))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for x in range(-40, FW + 40, 70):
        od.line([(x, 330), (x - 30, FH)], fill=(255, 255, 255, 60), width=4)
    img.alpha_composite(ov)
    rain_heavy(img, 1, 70)
    img = dutch(img, -6)
    scorebug(img, "0–0", "89:58")
    plaque(img, 1150, "NOW OR NEVER")
    return fin(img, "YOU VOTED: GO UP. IT'S NOW OR NEVER.", {"GO", "UP.", "NOW", "NEVER."})


def q02():   # he sprints AT the camera, the comment pops over the action
    img = night_stadium(vip=False)
    speed(img, FW / 2, 900, n=40, a=120, r0=200, seed=2)
    put(img, hero, 26, FW / 2, 1500, pose="run", phase=.75, mouth="open")
    rain_heavy(img, 2, 70)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 400, 520, 560], 24, fill=(250, 250, 252), outline=OL, width=6)
    d.polygon([(140, 560), (190, 560), (150, 600)], fill=(250, 250, 252), outline=OL)
    d.ellipse([84, 430, 134, 480], fill=(180, 186, 200))
    d.text((150, 455), "Go up, it's", font=font(800, 34), fill=OL, anchor="lm")
    d.text((150, 510), "now or never", font=font(800, 34), fill=OL, anchor="lm")
    d.rounded_rectangle([60, 610, 520, 660], 14, fill=(40, 40, 52))
    d.rounded_rectangle([60, 610, 60 + 460 * .64, 660], 14, fill=C_Y)
    d.text((76, 635), "GO UP 64%", font=font(800, 24), fill=OL, anchor="lm")
    d.text((506, 635), "36%", font=font(800, 22), fill=C_W, anchor="rm")
    return fin(img, "A GOALKEEPER LEAVES HIS GOAL IN THE NINETIETH MINUTE.", {"GOALKEEPER", "NINETIETH"})


def q03():   # high diagonal broadcast: the whole pitch, keeper crossing halfway, both boxes visible
    img = topdown_grass(3)
    d = ImageDraw.Draw(img)
    W_ = (232, 238, 232)
    d.polygon([(120, 200), (640, 200), (760, 1250), (-40, 1250)], outline=W_, width=6)
    d.line([(60, 700), (700, 700)], fill=W_, width=6)
    d.ellipse([260, 640, 460, 760], outline=W_, width=6)
    d.polygon([(250, 200), (470, 200), (500, 330), (220, 330)], outline=W_, width=5)
    d.polygon([(170, 1250), (550, 1250), (520, 1080), (200, 1080)], outline=W_, width=5)
    d.rectangle([330, 1250, 390, 1262], fill=(250, 250, 252))
    for fn, x, y in ((cruz, 300, 280), (benali, 400, 300), (ten, 350, 360), (einar, 280, 420), (salas, 360, 215)):
        paste(img, fn(), 3, x, y)
    put(img, hero, 6, 380, 760, pose="run", phase=.3)
    d.line([(380, 1180), (380, 770)], fill=(110, 222, 120), width=6)
    img = dutch(img, 8, 1.12)
    scorebug(img, "0–0", "89:59", "DRAW = BOTH BLOCKS OUT")
    return fin(img, "IF THIS CORNER FAILS, HIS WHOLE TEAM GOES HOME.", {"FAILS,", "HOME."}, R_)


def q04():   # low angle, tilted: Block A grinning down at him
    img = low_stadium()
    for x, fn, sc, by in ((140, cruz, 20, 1500), (560, benali, 20, 1520), (350, ten, 14, 1150)):
        put(img, fn, sc, x, by, mouth="grin")
    over_head(img, 140, 720, 84, s=1.6); over_head(img, 560, 740, 86, s=1.6)
    img = dutch(img, 7)
    return fin(img, "EVERYONE LAUGHS. A KEEPER IN THE BOX?", {"LAUGHS.", "KEEPER"})


def q05():   # over Leo's shoulder at the corner flag, the box ahead on a diagonal
    img = night_stadium(vip=False)
    d = ImageDraw.Draw(img)
    W_ = (232, 238, 232)
    d.line([(0, 760), (FW, 640)], fill=W_, width=6)                       # goal line
    d.line([(200, 730), (560, 1280)], fill=W_, width=6)                   # box edge
    goal_front(img, 470, 680, 220, 120, depth=24)
    for x, y, fn in ((330, 820, cruz), (430, 800, einar), (520, 840, benali), (400, 880, ten), (470, 690, salas)):
        paste(img, fn(view="back" if fn is not salas else "front"), 4, x, y)
    put(img, hero, 5, 600, 900, 74, (60, 180, 90), view="back")
    d.line([(60, 1280), (60, 860)], fill=(240, 240, 240), width=8)
    d.polygon([(64, 860), (150, 890), (64, 920)], fill=(250, 200, 40), outline=OL)
    paste(img, leo(view="back"), 24, 190, 1600)
    ball(img, 290, 1220, 6)
    rain_heavy(img, 5, 60)
    return fin(img, "LEO TAKES IT. LEO NEVER PASSES.", {"NEVER"}, BLUE)


def q06():   # Leo's strike, ground level, the ball curling up into the lights
    img = low_stadium()
    paste(img, leo(pose="strikeF", phase=.7, mouth="open"), 24, 300, 1450)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    pts = [(lerp(420, 700, t), lerp(1320, 380, t) - 160 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
    for i in range(30):
        od.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 40 + i * 6), width=14)
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(3)))
    ball(img, 690, 400, 5)
    img = dutch(img, -8)
    return fin(img, "BUT TONIGHT… HE PASSES.", {"PASSES."}, G_)


def q07():   # extreme close-up: green eyes, the ball reflected
    img, x0, top = angry_hero(70, 700 - 13 * 70 + 39 * 70)
    g = grey_world(img)
    eye_fire(g, x0, top, 70)
    d = ImageDraw.Draw(g)
    for ex in (9, 13):
        X, Y = x0 + ex * 70 + 20, top + 13 * 70 + 30
        d.ellipse([X, Y, X + 26, Y + 26], fill=(250, 250, 250), outline=OL, width=3)
    g = dutch(g, 5, 1.1)
    return fin(g, "YOUR EYES BURN GREEN. YOU SEE IT BEFORE IT LANDS.", {"GREEN.", "BEFORE"}, G_)


def q08():   # worm's-eye: he rises above everyone, silhouetted against a floodlight
    img = new((10, 12, 24))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([200, 150, 520, 470], fill=(255, 250, 220, 230))
    od.ellipse([60, 20, 660, 620], fill=(255, 250, 220, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(30)))
    for x, fn in ((110, benali), (610, ten)):
        paste(img, fn(pose="celebrate", mouth="open"), 22, x, 1500)
    put(img, hero, 18, FW / 2, 1080, pose="celebrate", mouth="open")
    ball(img, FW / 2 + 20, 300, 7)
    speed(img, FW / 2, 700, n=30, a=100, seed=8)
    img = dutch(img, -5)
    return fin(img, "YOU JUMP HIGHER THAN ANYONE.", {"HIGHER"})


def q09():   # EPIC: bicycle kick, side profile, tilted, frozen rain
    img = sb13.p08()
    img = dutch(img, 12, 1.15)
    return fin(img, "BICYCLE KICK.", {"BICYCLE", "KICK."})


def q10():   # Salas' POV: the ball rockets at the lens, his gloves in the foreground
    img = night_stadium(vip=False)
    speed(img, FW / 2, 640, n=40, a=140, r0=100, seed=10)
    ball(img, FW / 2, 560, 22)
    g = glove_sprite()
    paste(img, g, 22, 120, 1500, rot=40); paste(img, g.transpose(Image.FLIP_LEFT_RIGHT), 22, 600, 1500, rot=-40)
    img = flash(img, .1)
    return fin(img, "GOAL.", {"GOAL."}, G_)


def q11():   # inside the net: bulge, Salas on the floor
    img = sb13.p09()
    return fin(img, "THE KEEPER SCORES.", {"SCORES."}, G_)


def q12():   # over his shoulder looking BACK: his empty goal far away, Cruz already sprinting
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 640, 260, 140, depth=26)
    put(img, cruz, 6, 470, 800, 84, pose="run", phase=.3)
    ball(img, 510, 780, 1.6)
    paste(img, hero(view="back", mouth="open"), 30, 180, 1900)
    img = dutch(img, -7)
    scorebug(img, "1–0", "89:50")
    return fin(img, "ONE–NIL. TEN SECONDS LEFT. YOUR GOAL IS EMPTY.", {"TEN", "EMPTY."}, R_)


def q13():   # tracking side shot: Cruz at full speed, motion-blurred background
    img = night_stadium(vip=False).filter(ImageFilter.GaussianBlur(5))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(500, FH, 40):
        od.line([(0, y), (FW, y)], fill=(255, 255, 255, 30), width=3)
    img.alpha_composite(ov)
    put(img, cruz, 20, 380, 1300, 84, pose="run", phase=.3, mouth="open")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([420, 470, 640, 520], 12, fill=(220, 50, 50))
    d.text((530, 495), "FASTEST", font=font(800, 26), fill=C_W, anchor="mm")
    ball(img, 560, 1260, 6)
    img = dutch(img, 4)
    return fin(img, "CRUZ. THE FASTEST PLAYER HERE. SPRINTING AT IT.", {"FASTEST"}, R_)


def q14():   # the hero sprinting back toward camera, desperate, rain in his face
    img = night_stadium(vip=False)
    speed(img, FW / 2, 800, n=40, a=110, r0=160, seed=14)
    put(img, hero, 24, FW / 2, 1550, pose="run", phase=.25, mouth="open")
    rain_heavy(img, 14, 100)
    vignette(img, (120, 0, 0), 140)
    return fin(img, "YOU'LL NEVER MAKE IT BACK.", {"NEVER"}, R_)


def q15():   # ground level on the goal line: Einar sliding at the lens, ball coming
    img = low_stadium()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1150, FW, 1160], fill=(236, 240, 236))
    paste(img, einar(pose="reach", mouth="open"), 18, 360, 1250, rot=-85)
    splashes(img, 360, 1230, 260, 30, 15)
    ball(img, 520, 980, 9)
    speed(img, 520, 1000, n=20, a=100, seed=15)
    img = dutch(img, 6)
    return fin(img, "EINAR THROWS HIMSELF IN FRONT OF THE BALL.", {"EINAR"}, BLUE)


def q16():
    img = sb13.p14()
    img = dutch(img, -10, 1.15)
    return fin(img, "IT SMASHES INTO HIS KNEE.", {"KNEE."}, R_)


def q17():   # final whistle: low angle on Block A dropping to their knees, rain
    img = low_stadium()
    for x, fn, sc, by in ((120, cruz, 14, 1350), (360, benali, 18, 1500), (600, ten, 14, 1360)):
        paste(img, fn(pose="sit", mouth="sad"), sc, x, by)
    rain_heavy(img, 17, 90)
    scorebug(img, "1–0", "FT")
    return fin(img, "FINAL WHISTLE. BLOCK S WINS. BLOCK A GOES HOME.", {"WINS.", "HOME."}, G_)


def q18():   # hero in the rain, the 81 floating big above his head
    img = night_stadium(vip=False)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([140, 420, 580, 1100], fill=(255, 230, 140, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(50)))
    sp = put(img, hero, 16, FW / 2, 1300, gloves=False)
    over_head(img, FW / 2, 1300 - sp.height, 81, GOLD, s=2.4)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 90, 560, FW / 2 + 90, 600], 12, fill=(40, 150, 70))
    d.text((FW / 2, 580), "TOP 50", font=font(800, 24), fill=C_W, anchor="mm")
    rain_heavy(img, 18, 70)
    return fin(img, "YOUR RATING: EIGHTY-ONE. TOP FIFTY.", {"EIGHTY-ONE.", "TOP"})


def q19():   # high angle: Einar down, the hero kneeling beside him
    img = topdown_grass(19)
    sp = einar(pose="hurt", mouth="sad").rotate(90, resample=Image.NEAREST, expand=True)
    paste(img, sp, 16, 330, 1080)
    paste(img, hero(pose="sit", gloves=False, mouth="sad"), 11, 610, 1300)
    rain_heavy(img, 19, 60)
    img = dutch(img, 9, 1.15)
    vignette(img, a=170)
    return fin(img, "BUT EINAR DOESN'T GET UP.", {"DOESN'T"}, R_)


def q20():   # the mask's rule on the stadium screen, seen from the pitch (low angle)
    img = low_stadium()
    mask_face(img, FW / 2, 520, 7, tint=True)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 690, 580, 760], 16, fill=(200, 40, 50))
    d.text((FW / 2, 725), "INJURED = OUT", font=font(800, 40), fill=C_W, anchor="mm")
    paste(img, hero(view="back", gloves=False), 20, 160, 1600)
    rain_heavy(img, 20, 70)
    return fin(img, "INJURED PLAYERS GO HOME. UNLESS SOMEONE GIVES HIM THEIR POINTS.", {"HOME.", "POINTS."}, R_)


def q21():
    img = sb13.p18b()
    return fin(img, "KNOW A DOCTOR WHO CAN FIX HIS KNEE? NAME HIM BELOW.", {"DOCTOR", "BELOW."}, BLUE)


def q22():   # over his shoulder at the screen: your 81 sliding over to Einar
    img = low_stadium()
    d = ImageDraw.Draw(img)
    d.rectangle([60, 300, 660, 760], fill=(14, 14, 20), outline=OL, width=8)
    rating_card(img, 220, 530, "S0", 60, (170, 60, 60), face_of(hero), s=1.0)
    rating_card(img, 500, 530, "EINAR", 73, (60, 180, 90), face_of(einar), s=1.0)
    d.polygon([(320, 510), (380, 530), (320, 550)], fill=C_Y)
    paste(img, hero(view="back", gloves=False), 26, 200, 1900)
    return fin(img, "GIVE EINAR YOUR POINTS… AND DROP TO THE BOTTOM?", {"GIVE", "BOTTOM?"})


def q23():
    img = sb13.p20()
    img = dutch(img, -5, 1.12)
    return fin(img, "OR KEEP THEM… AND WATCH HIM LEAVE?", {"KEEP", "LEAVE?"}, BLUE)


def q24():
    img = sb13.p21()
    return fin(img, "GIVE OR KEEP? AND NAME THE DOCTOR WHO SAVES EINAR.", {"GIVE", "KEEP?", "DOCTOR"})


PANELS = [
    ("1", "0.0", "ХУК: камера за бегущим вратарём, наклон, NOW OR NEVER", q01), ("2", "2.0", "Бежит на камеру + комментарий зрителя", q02),
    ("3", "5.0", "Сверху по диагонали: всё поле, DRAW = OUT", q03), ("4", "7.0", "Снизу, наклон: соперники смеются", q04),
    ("5", "9.0", "Через плечо Leo у флажка", q05), ("6", "11.0", "Удар Leo с земли, мяч в свет", q06),
    ("7", "13.0", "Глаза крупно, мяч в отражении", q07), ("8", "16.0", "Снизу: выше всех в луче", q08),
    ("9", "18.0", "ЭПИК: удар через себя, наклон", q09), ("10", "20.0", "Глазами Salas: мяч в камеру", q10),
    ("11", "21.0", "Камера в сетке: ГОЛ", q11), ("12", "23.0", "Через плечо назад: пустые ворота", q12),
    ("13", "26.0", "Cruz в ведении, смаз фона", q13), ("14", "29.0", "Герой бежит назад на камеру", q14),
    ("15", "31.0", "С линии ворот: подкат Einar", q15), ("16", "33.5", "Удар в колено", q16),
    ("17", "35.5", "Снизу: Block A на коленях, FT", q17), ("18", "39.0", "81 над головой под дождём", q18),
    ("19", "42.0", "Сверху: Einar лежит, герой рядом", q19), ("20", "44.5", "Экран маски с поля: INJURED = OUT", q20),
    ("21", "48.0", "Карточка врача", q21), ("22", "51.0", "Через плечо: очки перетекают", q22),
    ("23", "55.0", "Einar хромает к машине", q23), ("24", "59.0", "GIVE / KEEP + врач", q24),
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
        d.text((20, 45), f"EP13 (65 s) · storyboard v3 ACTION · {gi + 1}/{len(groups)}", font=F(800, 30), fill=(250, 206, 40), anchor="lm")
        for i, (sid, t, note, fn) in enumerate(grp):
            p = Image.open(f"{src}/q{sid.zfill(2)}.png").resize((PW, PH), Image.LANCZOS)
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
        W.save(f"{out}/EP13_storyboard_v3_{gi + 1}.png")


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(src, exist_ok=True); os.makedirs(out, exist_ok=True)
    only = sys.argv[3:] or None
    _fin = sb13.fin
    sb13.fin = lambda img, *a, **k: img          # panels reused from v2 come without captions
    for sid, t, note, fn in PANELS:
        if only and sid not in only:
            continue
        fn().convert("RGB").save(f"{src}/q{sid.zfill(2)}.png")
    if not only:
        sheets(src, out)
    print("done")
