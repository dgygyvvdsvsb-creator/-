"""EP13 storyboard v4 — the creator's reference camera style: level, frontal, over-the-shoulder + trajectory lines.
python3 sb13c.py PANELDIR SHEETDIR"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sb13b import *
import sb13, sb13b

YL = (250, 206, 40)


def pitch_ahead(crowd=True):
    """straight-ahead pitch receding to a goal, crowd strip behind (reference over-the-shoulder background)"""
    img = night_stadium(vip=False)
    d = ImageDraw.Draw(img)
    W_ = (232, 238, 232)
    d.line([(150, 640), (570, 640)], fill=W_, width=5)                      # goal line (far)
    d.polygon([(60, 640), (660, 640), (760, 900), (-40, 900)], outline=W_, width=5)   # box
    d.polygon([(250, 640), (470, 640), (490, 700), (230, 700)], outline=W_, width=4)
    d.ellipse([352, 790, 368, 798], fill=W_)
    goal_front(img, FW / 2, 640, 230, 120, depth=24)
    return img


def traj(img, pts, col=YL, w=8, label=None, lab_at=None):
    d = ImageDraw.Draw(img)
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=col, width=w)
    if label:
        x, y = lab_at or pts[-1]
        f = font(800, 24)
        tw = d.textlength(label, font=f)
        d.text((x - tw / 2, y - 14), label, font=f, fill=col, stroke_width=4, stroke_fill=OL)


def curve(p0, p1, h, n=30):
    return [(lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t) - 4 * h * t * (1 - t)) for t in [i / n for i in range(n + 1)]]


def pill(img, text, y=300, col=YL):
    d = ImageDraw.Draw(img)
    f = font(800, 22)
    w = d.textlength(text, font=f) + 40
    d.rounded_rectangle([FW / 2 - w / 2, y, FW / 2 + w / 2, y + 44], 10, fill=(14, 16, 26), outline=col, width=3)
    d.text((FW / 2, y + 22), text, font=f, fill=C_W, anchor="mm")


# ---------------------------------------------------------------- panels
def c01():   # frontal: keeper sprints toward us, his empty goal behind him
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 680, 300, 165, depth=30)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 560), "EMPTY", font=font(800, 30), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    put(img, hero, 14, FW / 2, 1150, pose="run", phase=.25, mouth="open")
    shadow(img, FW / 2, 1158, 200)
    rain_heavy(img, 1, 60)
    pill(img, "0–0 · 89:58 · NOW OR NEVER")
    return fin(img, "YOU VOTED: GO UP. IT'S NOW OR NEVER.", {"GO", "UP.", "NOW", "NEVER."})


def c03():   # elevated straight broadcast wide
    img = night_stadium(vip=False)
    d = ImageDraw.Draw(img)
    W_ = (232, 238, 232)
    d.line([(0, 860), (FW, 860)], fill=W_, width=5)
    d.ellipse([FW / 2 - 120, 800, FW / 2 + 120, 920], outline=W_, width=5)
    for x, fn in ((120, cruz), (230, ten), (470, benali), (600, einar)):
        paste(img, fn(), 4, x, 760)
    put(img, hero, 6, FW / 2, 900, pose="run", phase=.3)
    pill(img, "DRAW = BOTH BLOCKS OUT", col=R_)
    return fin(img, "IF THIS CORNER FAILS, HIS WHOLE TEAM GOES HOME.", {"FAILS,", "HOME."}, R_)


def c04():   # straight frontal: three grinning faces side by side
    img = night_stadium(vip=False)
    for x, fn, n in ((130, cruz, 84), (360, benali, 86), (590, ten, 80)):
        sp = put(img, fn, 14, x, 1200, mouth="grin")
        over_head(img, x, 1200 - sp.height, n, s=1.4)
    return fin(img, "EVERYONE LAUGHS. A KEEPER IN THE BOX?", {"LAUGHS.", "KEEPER"})


def c05():   # OVER-THE-SHOULDER: Leo from behind at the corner, curved yellow cross to the keeper
    img = pitch_ahead()
    for x, y, fn in ((300, 700, cruz), (420, 690, benali), (360, 730, ten), (480, 720, einar)):
        paste(img, fn(view="back"), 4, x, y)
    paste(img, salas(), 4, FW / 2, 652)
    put(img, hero, 5, 560, 760, view="back")
    traj(img, curve((250, 1220), (560, 700), 260), label="KEEPER", lab_at=(600, 650))
    paste(img, leo(view="back"), 20, 200, 1420)
    ball(img, 250, 1200, 5)
    d = ImageDraw.Draw(img)
    d.text((120, 980), "NEVER PASSES", font=font(800, 22), fill=BLUE, stroke_width=4, stroke_fill=OL)
    return fin(img, "LEO TAKES IT. LEO NEVER PASSES.", {"NEVER"}, BLUE)


def c06():   # frontal mid: Leo strikes, the ball rising
    img = night_stadium(vip=False)
    put(img, leo, 14, 300, 1200, pose="strikeF", phase=.7, mouth="open")
    shadow(img, 300, 1205, 200)
    traj(img, curve((380, 1150), (660, 520), 200), col=(255, 255, 255), w=5)
    ball(img, 660, 520, 4)
    return fin(img, "BUT TONIGHT… HE PASSES.", {"PASSES."}, G_)


def c08():   # straight frontal: he rises above both defenders
    img = night_stadium(vip=False)
    for x, fn in ((180, benali), (540, ten)):
        paste(img, fn(pose="celebrate", mouth="open"), 12, x, 1200)
    put(img, hero, 12, FW / 2, 880, pose="celebrate", mouth="open")
    shadow(img, FW / 2, 1210, 200)
    ball(img, FW / 2 + 10, 420, 5)
    return fin(img, "YOU JUMP HIGHER THAN ANYONE.", {"HIGHER"})


def c12():   # OVER-THE-SHOULDER back: his own goal far ahead, Cruz running at it with a red line
    img = pitch_ahead()
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 500), "EMPTY", font=font(800, 30), fill=R_, anchor="mm", stroke_width=5, stroke_fill=OL)
    paste(img, cruz(view="back", pose="run", phase=.3), 6, 430, 860)
    ball(img, 410, 830, 1.8)
    traj(img, [(410, 840), (380, 660)], col=R_, label="FASTEST", lab_at=(520, 880))
    paste(img, hero(view="back"), 16, FW / 2, 1450)
    pill(img, "1–0 · 89:50", col=G_)
    return fin(img, "ONE–NIL. TEN SECONDS LEFT. YOUR GOAL IS EMPTY.", {"TEN", "EMPTY."}, R_)


def c13():   # straight side-on: Cruz sprinting
    img = night_stadium(vip=False)
    put(img, cruz, 14, 360, 1200, 84, pose="run", phase=.3, mouth="open")
    ball(img, 480, 1160, 4)
    speed(img, 200, 1000, n=14, a=90, r0=60, r1=300, seed=13)
    return fin(img, "CRUZ. THE FASTEST PLAYER HERE. SPRINTING AT IT.", {"FASTEST"}, R_)


def c15():   # frontal on the goal: Einar's slide on the line
    img = night_stadium(vip=False)
    goal_front(img, FW / 2, 1080, 680, 380, depth=60)
    paste(img, einar(pose="reach", mouth="open"), 11, 380, 1100, rot=-80)
    shadow(img, 380, 1105, 260)
    ball(img, 470, 920, 5)
    splashes(img, 380, 1100, 200, 24, 13)
    return fin(img, "EINAR THROWS HIMSELF IN FRONT OF THE BALL.", {"EINAR"}, BLUE)


def c17():   # frontal: Block A on their knees
    img = night_stadium(vip=False)
    for x, fn in ((150, cruz), (360, benali), (570, ten)):
        paste(img, fn(pose="sit", mouth="sad"), 11, x, 1200)
    pill(img, "FULL TIME · 1–0", col=G_)
    return fin(img, "FINAL WHISTLE. BLOCK S WINS. BLOCK A GOES HOME.", {"WINS.", "HOME."}, G_)


def c19():   # straight: Einar on the grass, the hero kneeling next to him
    img = night_stadium(vip=False)
    paste(img, einar(pose="lying", mouth="sad"), 9, 300, 1180)
    paste(img, hero(pose="sit", gloves=False, mouth="sad"), 10, 520, 1200)
    shadow(img, 380, 1190, 360)
    rain_heavy(img, 19, 60)
    return fin(img, "BUT EINAR DOESN'T GET UP.", {"DOESN'T"}, R_)


def c22():   # over-the-shoulder at the stadium screen
    img = night_stadium(vip=False)
    d = ImageDraw.Draw(img)
    d.rectangle([80, 320, 640, 760], fill=(14, 14, 20), outline=OL, width=8)
    rating_card(img, 230, 540, "S0", 60, (170, 60, 60), face_of(hero), s=1.0)
    rating_card(img, 490, 540, "EINAR", 73, (60, 180, 90), face_of(einar), s=1.0)
    d.polygon([(330, 520), (390, 540), (330, 560)], fill=C_Y)
    paste(img, hero(view="back", gloves=False), 22, FW / 2, 1560)
    return fin(img, "GIVE EINAR YOUR POINTS… AND DROP TO THE BOTTOM?", {"GIVE", "BOTTOM?"})


def nofx(fn):
    """reuse a v2 panel as is (level camera)"""
    def g():
        _f = sb13.fin; sb13.fin = lambda img, *a, **k: img
        img = fn(); sb13.fin = _f
        return img
    return g


def c02():
    return sb13b.q02()


def c07():
    img, x0, top = angry_hero(60, 700 - 13 * 60 + 39 * 60)
    g = grey_world(img)
    eye_fire(g, x0, top, 60)
    return fin(g, "YOUR EYES BURN GREEN. YOU SEE IT BEFORE IT LANDS.", {"GREEN.", "BEFORE"}, G_)


def c09():
    return fin(nofx(sb13.p08)(), "BICYCLE KICK.", {"BICYCLE", "KICK."})


def c10():
    return sb13b.q10()


def c11():
    return fin(nofx(sb13.p09)(), "GOAL. THE KEEPER SCORES.", {"GOAL.", "SCORES."}, G_)


def c14():
    return sb13b.q14()


def c16():
    return fin(nofx(sb13.p14)(), "IT SMASHES INTO HIS KNEE.", {"KNEE."}, R_)


def c18():
    return sb13b.q18()


def c20():
    return sb13b.q20()


def c21():
    return sb13b.q21()


def c23():
    return fin(nofx(sb13.p20)(), "OR KEEP THEM… AND WATCH HIM LEAVE?", {"KEEP", "LEAVE?"}, BLUE)


def c24():
    return sb13b.q24()


PANELS = [
    ("1", "0.0", "Фронтально: бежит от пустых ворот", c01), ("2", "2.0", "На камеру + комментарий зрителя", c02),
    ("3", "5.0", "Общий план с трибуной: DRAW = OUT", c03), ("4", "7.0", "Фронтально: трое смеются", c04),
    ("5", "9.0", "ЧЕРЕЗ ПЛЕЧО Leo + жёлтая дуга паса", c05), ("6", "11.0", "Фронтально: удар Leo", c06),
    ("7", "13.0", "Глаза крупно", c07), ("8", "16.0", "Выпрыгивает выше всех", c08),
    ("9", "18.0", "ЭПИК: удар через себя", c09), ("10", "20.0", "Глазами Salas: мяч в камеру", c10),
    ("11", "21.0", "Камера в сетке: ГОЛ", c11), ("12", "23.0", "ЧЕРЕЗ ПЛЕЧО: свои ворота пусты, Cruz", c12),
    ("13", "26.0", "Cruz сбоку", c13), ("14", "29.0", "Бежит назад на камеру", c14),
    ("15", "31.0", "Фронтально: подкат Einar", c15), ("16", "33.5", "Удар в колено", c16),
    ("17", "35.5", "Block A на коленях, FT", c17), ("18", "39.0", "81 над головой", c18),
    ("19", "42.0", "Einar лежит, герой рядом", c19), ("20", "44.5", "Экран маски: INJURED = OUT", c20),
    ("21", "48.0", "Карточка врача", c21), ("22", "51.0", "Через плечо: экран с очками", c22),
    ("23", "55.0", "Einar уходит к машине", c23), ("24", "59.0", "GIVE / KEEP + врач", c24),
]

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(src, exist_ok=True); os.makedirs(out, exist_ok=True)
    sb13.fin = lambda img, *a, **k: img
    for sid, t, note, fn in PANELS:
        fn().convert("RGB").save(f"{src}/q{sid.zfill(2)}.png")
    sb13b.PANELS = PANELS
    import builtins
    sheets_src = sb13b.sheets
    sheets_src(src, out)
    for i in (1, 2, 3):
        p = f"{out}/EP13_storyboard_v3_{i}.png"
        if os.path.exists(p):
            os.replace(p, f"{out}/EP13_storyboard_v4_{i}.png")
    print("done")
