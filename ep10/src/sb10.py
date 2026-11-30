"""EP10 storyboard key frames (EP9 'Proyecto Guardian' look). python3 sb10.py OUTDIR"""
import sys, os, math, random
from cast10 import *

EP = 10
CHK = ((18, 30, 28), (23, 37, 34))
WALL, WALL_L = (76, 79, 88), (68, 71, 80)
G1, G2 = (58, 104, 68), (53, 96, 63)


def new(col=(0, 0, 0)):
    return Image.new("RGBA", (FW, FH), col + (255,))


def checker(img, cols=CHK, s=56, y0=0, y1=FH):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1, s):
        for x in range(0, FW, s):
            d.rectangle([x, y, x + s - 1, y + s - 1], fill=cols[((x + y) // s) % 2])


def wall(img, y1, y0=0):
    d = ImageDraw.Draw(img)
    d.rectangle([0, y0, FW, y1], fill=WALL)
    for i, y in enumerate(range(y0 + 40, y1, 46)):
        d.line([(0, y), (FW, y)], fill=WALL_L, width=3)
        off = 0 if i % 2 else 60
        for x in range(off, FW, 120):
            d.line([(x, y), (x, y + 46)], fill=WALL_L, width=3)
    d.rectangle([0, y0, 22, y1], fill=(48, 50, 58)); d.rectangle([FW - 22, y0, FW, y1], fill=(48, 50, 58))
    for x in range(40, FW, 172):
        d.rectangle([x, y0 + 10, x + 80, y0 + 22], fill=(250, 246, 220))


def turf(img, y0, y1=FH, line=True, ly=None):
    d = ImageDraw.Draw(img)
    for i, y in enumerate(range(y0, y1, 44)):
        d.rectangle([0, y, FW, y + 43], fill=G1 if i % 2 else G2)
    if line:
        ly = ly or y0 + 160
        d.rectangle([0, ly, FW, ly + 5], fill=(236, 240, 236))


def crowd_rows(img, y0, rows=3, seed=3, scale=3):
    rnd = random.Random(seed)
    kits = [(WHT, "light"), (GREY, "tan"), (YEL, "brown"), ((60, 110, 210), "light"), ((210, 52, 56), "dark"), (BLK, "mid")]
    for r in range(rows):
        for i in range(9):
            c, sk = rnd.choice(kits)
            sp = person(Kit(c, WHT, c), skin=sk, hair=rnd.choice(["dark", "black", "blond", "brown"]),
                        style="short", blink=rnd.random() < .1)
            paste(img, sp, scale, 40 + i * 82 + (r % 2) * 40, y0 + r * 120)


MASK = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "mask_ep9.png")).convert("RGBA")


def mask_face(img, cx, cy, sc=7, tint=None, glitch=0):
    """the director's screen, taken 1:1 from EP9 (437x313 at sc=7). tint -> red alarm frame around the screen"""
    k = sc / 7
    m = MASK if abs(k - 1) < 1e-3 else MASK.resize((round(MASK.width * k), round(MASK.height * k)), Image.NEAREST)
    x, y = int(cx - m.width / 2), int(cy - m.height / 2)
    if tint:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x - 16, y - 16, x + m.width + 16, y + m.height + 16], 10, fill=(220, 40, 40))
        d.rectangle([x - 4, y - 4, x + m.width + 4, y + m.height + 4], fill=(22, 18, 28))
    img.alpha_composite(m, (x, y))


def cap(img, text, keys=(), keycol=C_Y, size=50, y=108):
    ws = []
    for w in text.split():
        k = w.strip(".,!?…").upper()
        ws.append((w, 0, keycol if k in keys else C_W))
    caption(img, ws, 1, size=size, y=y)


def finish(img, text, keys=(), keycol=C_Y):
    banner(img, EP)
    cap(img, text, keys, keycol)
    return img


def speed(img, cx, cy, n=26, col=(255, 255, 255), a=120, r0=200, r1=700, seed=1):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rnd = random.Random(seed)
    for i in range(n):
        ang = rnd.random() * math.tau
        r = r0 + rnd.random() * 80
        d.line([(cx + math.cos(ang) * r, cy + math.sin(ang) * r), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=col + (a,), width=rnd.choice([3, 5, 7]))
    img.alpha_composite(ov)


def vignette(img, col=(0, 0, 0), a=150):
    m = Image.new("L", img.size, 0); d = ImageDraw.Draw(m)
    d.ellipse([-200, -100, FW + 200, FH + 100], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGBA", img.size, col + (a,))
    dark.putalpha(ImageChops.invert(m).point(lambda v: v * a // 255))
    img.alpha_composite(dark)


def tint(img, col, a):
    img.alpha_composite(Image.new("RGBA", img.size, col + (a,)))


def ring(img, x, y, r, col=(255, 255, 255), a=200, w=8):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([x - r, y - r, x + r, y + r], outline=col + (a,), width=w)
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))


def goal_side(img, x, by, h, w_depth=110, side="right"):
    """goal seen from the side-front for the diagonal shots"""
    d = ImageDraw.Draw(img)
    s = 1 if side == "right" else -1
    net = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(net)
    x2 = x + s * w_depth
    nd.polygon([(x, by - h), (x2, by - h + 30), (x2, by), (x, by)], fill=(255, 255, 255, 40))
    for i in range(0, 9):
        t = i / 8
        nd.line([(x + s * w_depth * t, by - h + 30 * t), (x + s * w_depth * t, by)], fill=(255, 255, 255, 110), width=2)
    for yy in range(int(by - h), int(by), 22):
        nd.line([(x, yy), (x2, yy + 30 * (by - yy) / h * 0)], fill=(255, 255, 255, 110), width=2)
    img.alpha_composite(net)
    d.rectangle([x - 8, by - h - 8, x + 8, by], fill=OL); d.rectangle([x - 4, by - h - 4, x + 4, by], fill=(250, 250, 252))
    d.line([(x, by - h), (x2, by - h + 30)], fill=OL, width=12); d.line([(x, by - h), (x2, by - h + 30)], fill=(250, 250, 252), width=6)


def goal_front(img, cx, by, w, h, depth=60, net_hit=None):
    """goal seen from in front (keeper view / behind-the-scorer view) with a 3D net"""
    d = ImageDraw.Draw(img)
    x0, x1 = cx - w / 2, cx + w / 2
    net = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(net)
    bx0, bx1, bt = x0 + depth * .6, x1 - depth * .6, by - h + depth
    nd.polygon([(x0, by - h), (x1, by - h), (bx1, bt), (bx1, by - 6), (bx0, by - 6), (bx0, bt)], fill=(255, 255, 255, 36))
    step = w / 18
    for i in range(19):
        xx = bx0 + (bx1 - bx0) * i / 18
        nd.line([(xx, bt), (xx, by - 6)], fill=(255, 255, 255, 100), width=2)
    for yy in range(int(bt), int(by), 18):
        nd.line([(bx0, yy), (bx1, yy)], fill=(255, 255, 255, 100), width=2)
    nd.line([(x0, by - h), (bx0, bt)], fill=(255, 255, 255, 140), width=3)
    nd.line([(x1, by - h), (bx1, bt)], fill=(255, 255, 255, 140), width=3)
    img.alpha_composite(net)
    pw = max(8, int(w / 40))
    for xx in (x0 - pw / 2, x1 - pw / 2):
        d.rectangle([xx - 4, by - h - 4, xx + pw + 4, by], fill=OL); d.rectangle([xx, by - h, xx + pw, by], fill=(250, 250, 252))
    d.rectangle([x0 - pw / 2 - 4, by - h - pw - 4, x1 + pw / 2 + 4, by - h + 4], fill=OL)
    d.rectangle([x0 - pw / 2, by - h - pw, x1 + pw / 2, by - h], fill=(250, 250, 252))


def board(img, x, y, w, h, lines, border=(240, 90, 60)):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], 22, fill=border)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(10, 10, 16))
    for (txt, sz, col, yy) in lines:
        d.text((x + w / 2, y + yy), txt, font=font(800, sz), fill=col, anchor="mm")


def scoreboard(img, y, score, clock, clock_col=C_W, k=1.0):
    d = ImageDraw.Draw(img)
    w = 560; x0 = FW / 2 - w / 2
    d.rounded_rectangle([x0 - 6, y - 6, x0 + w + 6, y + 186], 24, fill=(240, 90, 60))
    d.rounded_rectangle([x0, y, x0 + w, y + 180], 20, fill=(10, 10, 16))
    f = font(800, 34)
    d.text((x0 + 90, y + 46), "BLOCK S", font=f, fill=(110, 222, 120), anchor="mm")
    d.text((x0 + w - 90, y + 46), "BLOCK A", font=f, fill=(240, 80, 80), anchor="mm")
    d.text((FW / 2, y + 46), score, font=font(800, 44), fill=C_W, anchor="mm")
    d.text((FW / 2, y + 126), clock, font=font(800, 74), fill=clock_col, anchor="mm")


def ranking(img, y0, rows, hi=None, hi_col=(240, 80, 80), arrow=None):
    d = ImageDraw.Draw(img)
    x0, w = 70, FW - 140
    d.rounded_rectangle([x0 - 6, y0 - 6, x0 + w + 6, y0 + 86 * len(rows) + 70], 22, fill=(240, 90, 60))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 86 * len(rows) + 64], 18, fill=(10, 10, 16))
    d.text((FW / 2, y0 + 34), "GUARDIAN RANKING", font=font(800, 30), fill=C_Y, anchor="mm")
    for i, (rk, name, blk) in enumerate(rows):
        yy = y0 + 70 + i * 86
        if hi == i:
            d.rounded_rectangle([x0 + 12, yy, x0 + w - 12, yy + 74], 12, fill=hi_col)
        else:
            d.rounded_rectangle([x0 + 12, yy, x0 + w - 12, yy + 74], 12, fill=(28, 30, 40))
        d.text((x0 + 40, yy + 37), rk, font=font(800, 32), fill=C_W, anchor="lm")
        d.text((x0 + 170, yy + 37), name, font=font(800, 32), fill=C_W, anchor="lm")
        d.text((x0 + w - 40, yy + 37), blk, font=font(700, 28), fill=(220, 220, 230), anchor="rm")
    if arrow:
        (ax, ay), txt, col = arrow
        d.polygon([(ax - 110, ay + 26), (ax - 70, ay - 30), (ax - 30, ay + 26)], fill=col, outline=OL, width=5)
        d.text((ax + 30, ay), txt, font=font(800, 64), fill=col, anchor="mm", stroke_width=6, stroke_fill=OL)


def ball(img, x, y, size=4):
    draw_ball(img, x, y + size * 6.5, size)


# =============================================================== panels
def p_h1():   # hook frame 0: two keepers collide mid-air for one ball, frozen
    img = new(); wall(img, 560); crowd_rows(img, 470, 1, seed=8, scale=3); turf(img, 560, ly=980)
    goal_side(img, 610, 1060, 460, 110)
    speed(img, 380, 640, n=30, a=110)
    for x in (250, 520):
        shadow(img, x, 1080, 170)
    ring(img, 380, 520, 80, C_Y, 230, 10)
    paste(img, hero(pose="reach"), 12, 250, 920, rot=-38)
    paste(img, rafa(pose="reach", mouth="open"), 12, 510, 900, rot=38)
    ball(img, 380, 485, 6)
    return finish(img, "TWO KEEPERS. ONE GOAL.", {"GOAL"})


def p_h2():
    img = new(); checker(img)
    scoreboard(img, 470, "0 – 0", "00:10", clock_col=(240, 80, 80))
    tint(img, (200, 0, 0), 30)
    return finish(img, "TWO KEEPERS. ONE GOAL.", {"GOAL"})


def p_h3():   # Benali volleys, the ball flies at the camera
    img = new(); wall(img, 520); crowd_rows(img, 450, 1, seed=4, scale=3); turf(img, 520, ly=760)
    paste(img, benali(pose="kick", phase=.62, mouth="open"), 11, 380, 980)
    shadow(img, 380, 985, 200)
    speed(img, 360, 760, n=34, a=140, r0=140)
    ball(img, 560, 470, 16)
    img = flash(img, 0.18)
    return finish(img, "ONLY ONE OF YOU", {"ONE"})


def p_h4():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 640, 10.5)
    return finish(img, "ONLY ONE OF YOU", {"ONE"})


def p_h5():
    img = new(); checker(img)
    ranking(img, 330, [("#297", "SALAS", "BLOCK A"), ("#298", "VARGAS", "BLOCK S"),
                       ("#299", "MORENO", "BLOCK S"), ("#300", "S0 · YOU", "BLOCK S")], hi=3)
    return finish(img, "STAYS.", {"STAYS"}, (240, 80, 80))


def p_h6():   # close-up faces, cut-cut (hero here)
    img = new(); wall(img, FH)
    s = hero(mouth="flat")
    paste(img, s, 40, FW / 2, 1900)
    speed(img, FW / 2, 700, n=18, a=60)
    return finish(img, "STAYS.", {"STAYS"}, (240, 80, 80))


def p_vote():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 380), "MOST OF YOU SAID", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    x, y, w, h = 200, 450, 320, 400
    d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], 22, fill=C_Y)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(34, 30, 70))
    paste(img, hero(pose="ready"), 6, x + 110, y + 330); paste(img, rafa(), 6, x + 230, y + 330)
    d.ellipse([x + w - 70, y - 30, x + w + 20, y + 60], fill=(60, 200, 90), outline=OL, width=5)
    d.line([(x + w - 45, y + 15), (x + w - 28, y + 33), (x + w + 2, y - 5)], fill=C_W, width=10)
    d.text((FW / 2, y + h + 60), "FIGHT FOR THE GLOVES", font=font(800, 40), fill=C_Y, anchor="mm", stroke_width=5, stroke_fill=OL)
    return finish(img, "YOU CHOSE TO FIGHT.", {"FIGHT"})


def p_rule():
    img = new(); wall(img, 700); mask_face(img, FW / 2, 400, 7)
    turf(img, 700, line=False); crowd_rows(img, 800, 4, seed=2, scale=4)
    board(img, 160, 960, 400, 110, [("10:00", 60, C_Y, 55)])
    return finish(img, "ONE GOES HOME.", {"HOME"}, (240, 80, 80))


def p_line():   # behind the goal: both keepers on the line, shoulder to shoulder
    img = new(); wall(img, 460); crowd_rows(img, 420, 1, seed=6, scale=3); turf(img, 460, ly=640)
    for x, sp in ((150, cruz()), (330, ten()), (560, benali())):
        paste(img, sp, 4, x, 600)
    paste(img, hero(view="back", pose="ready"), 13, 250, 1150)
    paste(img, rafa(view="back", pose="ready"), 13, 470, 1150)
    for x in (250, 470):
        shadow(img, x, 1155, 200)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)
    for x in range(-60, FW + 60, 64):
        nd.line([(x, 260), (x + 20, FH)], fill=(255, 255, 255, 70), width=3)
    for y in range(260, FH, 64):
        nd.line([(0, y), (FW, y)], fill=(255, 255, 255, 70), width=3)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    for x in (30, FW - 52):
        d.rectangle([x - 4, 250, x + 26, FH], fill=OL); d.rectangle([x, 254, x + 22, FH], fill=(250, 250, 252))
    d.rectangle([0, 246, FW, 280], fill=OL); d.rectangle([0, 250, FW, 276], fill=(250, 250, 252))
    return finish(img, "RAFA DOESN'T MOVE.", {"MOVE"})


def p_kick():   # Cruz flies past Einar
    img = new(); wall(img, 420); crowd_rows(img, 380, 1, seed=9, scale=3); turf(img, 420, ly=600)
    paste(img, einar(pose="stand", look=-1), 9, 520, 980)
    paste(img, cruz(pose="run", phase=.25), 10, 230, 1060)
    speed(img, 230, 900, n=14, a=90, r0=150, r1=400)
    ball(img, 330, 1010, 4)
    for x, y in ((520, 990), (230, 1070)):
        shadow(img, x, y, 140)
    return finish(img, "CRUZ IS ALREADY GONE.", {"CRUZ"})


def p_crash():   # the collision, now in motion + red flash
    img = new(); wall(img, 560); crowd_rows(img, 470, 1, seed=8, scale=3); turf(img, 560, ly=980)
    goal_side(img, 600, 980, 330, 120)
    paste(img, hero(pose="reach", mouth="open"), 12, 300, 960, rot=-62)
    paste(img, rafa(pose="reach", mouth="open"), 12, 450, 950, rot=58)
    ball(img, 640, 880, 5)
    speed(img, 380, 700, n=30, col=(255, 80, 80), a=150)
    vignette(img, (200, 0, 0), 200)
    return finish(img, "YOU HIT EACH OTHER.", {"HIT"}, (240, 80, 80))


def p_net():   # camera inside the net: 0-1, two keepers on the grass
    img = new(); wall(img, 420); crowd_rows(img, 380, 1, seed=1, scale=3); turf(img, 420, ly=700)
    paste(img, hero(pose="lying"), 8, 230, 1080); paste(img, rafa(pose="lying"), 8, 480, 1100)
    ball(img, 520, 520, 13)
    d = ImageDraw.Draw(img)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)
    for x in range(-40, FW + 40, 46):
        nd.line([(x, 0), (x + 30, FH)], fill=(255, 255, 255, 150), width=4)
    for y in range(0, FH, 46):
        nd.line([(0, y), (FW, y + 20)], fill=(255, 255, 255, 150), width=4)
    img.alpha_composite(ov)
    d.rectangle([0, 1180, FW, 1200], fill=OL); d.rectangle([0, 1184, FW, 1196], fill=(250, 250, 252))
    return finish(img, "ZERO – ONE.", {"ZERO", "ONE"}, (240, 80, 80))


def p_low():   # Rafa cries on the grass (close)
    img = new(); wall(img, 360); turf(img, 360, line=False)
    sp = rafa(mouth="sad")
    paste(img, sp, 30, FW / 2, 1700)
    top = 1700 - sp.height * 30
    d = ImageDraw.Draw(img)
    for ex in (9, 13):
        x = FW / 2 - sp.width * 15 + ex * 30
        d.rectangle([x, top + 15 * 30, x + 29, top + 18 * 30], fill=(120, 190, 255))
        d.rectangle([x + 6, top + 15 * 30, x + 12, top + 18 * 30], fill=(200, 230, 255))
    return finish(img, "RAFA CRIES.", {"CRIES"}, (92, 196, 252))


def p_choose():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 560, 9.8, tint=True)
    board(img, 160, 900, 400, 110, [("05:00", 60, (240, 80, 80), 55)])
    return finish(img, "CHOOSE ONE KEEPER. NOW.", {"KEEPER", "NOW"}, (240, 80, 80))


def p_ots():   # over the shoulder: hero looks at Rafa, gloves thrown at his feet
    img = new(); wall(img, 600); turf(img, 600, ly=760)
    paste(img, rafa(mouth="sad"), 11, 470, 1010)
    shadow(img, 470, 1015, 160)
    g = Image.new("RGBA", (6, 5), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rectangle([0, 0, 5, 4], fill=(252, 140, 27)); gd.rectangle([0, 4, 5, 4], fill=(206, 98, 14))
    g = outline(g)
    paste(img, g, 9, 330, 1080, rot=20); paste(img, g, 9, 390, 1090, rot=-15)
    paste(img, hero(view="back"), 26, 170, 1500)
    return finish(img, "GIVE ME THE GOAL.", {"GOAL"})


def p_cannon():
    img = new(); wall(img, 520); crowd_rows(img, 450, 1, seed=12, scale=3); turf(img, 520, ly=760)
    paste(img, benali(pose="kick", phase=.62, mouth="open"), 14, 330, 1100)
    shadow(img, 330, 1105, 240)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.line([(430, 1040), (585, 815)], fill=(255, 140, 40, 200), width=40)
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(8)))
    ball(img, 600, 780, 7)
    img = flash(img, .15)
    return finish(img, "THE CANNON.", {"CANNON"}, C_O)


def p_fly():   # EPIC: frozen mid-air dive, fingertips, spotlight
    img = new((14, 16, 24)); wall(img, 560)
    tint(img, (0, 0, 10), 120)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(300, 0), (420, 0), (720, 1280), (0, 1280)], fill=(255, 250, 220, 50))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
    turf(img, 1060, line=False)
    goal_side(img, 620, 1060, 520, 100)
    speed(img, 380, 600, n=40, a=130)
    paste(img, hero(pose="reach", mouth="open"), 14, 340, 900, rot=-58)
    ball(img, 585, 330, 6)
    ring(img, 600, 370, 80, C_Y, 230, 10)
    shadow(img, 340, 1080, 300)
    return finish(img, "YOU FLY.", {"FLY"})


def glove_sprite():
    """big orange keeper glove (Grandad's), fingers up, green cuff + red bracelet"""
    g = Image.new("RGBA", (18, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    O, Od, Ol = (252, 140, 27), (206, 98, 14), (255, 190, 90)
    for i, (x, top) in enumerate(((3, 3), (6, 1), (9, 1), (12, 3))):
        d.rectangle([x, top, x + 2, 10], fill=O); d.point((x, top), fill=Ol); d.line([(x + 2, top + 1), (x + 2, 10)], fill=Od)
    d.rectangle([2, 9, 14, 15], fill=O); d.rectangle([12, 9, 14, 15], fill=Od)
    d.rectangle([0, 8, 2, 12], fill=O); d.point((0, 8), fill=Ol)                 # thumb
    d.rectangle([3, 16, 13, 17], fill=(240, 240, 246))                           # wrist strap
    d.rectangle([4, 18, 12, 21], fill=(40, 168, 74)); d.rectangle([4, 18, 12, 18], fill=(225, 30, 40))
    return outline(g)


def p_tip():   # macro: the fingertips touch the ball, time frozen
    img = new((10, 12, 20))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([60, 300, 700, 940], fill=(255, 240, 200, 70))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
    speed(img, 470, 560, n=46, a=140, r0=260)
    paste(img, glove_sprite(), 30, 250, 1380, rot=-32)
    ball(img, 480, 470, 21)
    ring(img, 410, 590, 60, C_Y, 240, 12)
    impact_lines(img, 410, 590, 0, 0.05, n=16)
    return finish(img, "FINGERTIPS.", {"FINGERTIPS"})


def p_fingertips():  # FRONT view from the striker's side: keeper flies across the goal, ball onto the post
    img = new(); wall(img, 470); crowd_rows(img, 430, 1, seed=5, scale=3); turf(img, 470, ly=1060)
    goal_front(img, FW / 2, 1060, 680, 400, depth=60)
    speed(img, 470, 700, n=24, a=90, r0=220)
    shadow(img, 400, 1075, 260)
    paste(img, hero(pose="reach", mouth="open"), 11, 380, 1000, rot=-62)        # his left = screen-right
    ball(img, 652, 640, 5)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.line([(560, 690), (640, 665)], fill=(255, 255, 255, 160), width=10)          # tip deflection streak
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(3)))
    impact_lines(img, 676, 660, 0, .05, n=10)
    img = flash(img, .1)
    return finish(img, "FINGERTIPS. OFF THE POST.", {"FINGERTIPS", "POST"})


def p_land():   # top-down: the hero lies on the grass, the ball rolls out past the post
    img = new(); turf(img, 0, line=False)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 980, FW, 990], fill=(236, 240, 236))                          # goal line
    nt = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(nt)
    for x in range(60, 601, 30):
        nd.line([(x, 990), (x, 1150)], fill=(255, 255, 255, 90), width=2)
    for y in range(990, 1151, 30):
        nd.line([(60, y), (600, y)], fill=(255, 255, 255, 90), width=2)
    img.alpha_composite(nt)
    d.ellipse([46, 972, 74, 1000], fill=(250, 250, 252), outline=OL, width=4)
    d.ellipse([586, 972, 616, 1000], fill=(250, 250, 252), outline=OL, width=4)
    paste(img, hero(pose="lying", mouth="open"), 11, 330, 900)
    shadow(img, 330, 905, 300)
    ball(img, 660, 1060, 5)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for i in range(6):
        od.ellipse([620 - i * 16, 1000 - i * 26, 640 - i * 16, 1020 - i * 26], fill=(255, 255, 255, 120 - i * 18))
    img.alpha_composite(ov)
    return finish(img, "OFF THE POST.", {"POST"})


def p_rank_up():
    img = new(); checker(img)
    ranking(img, 330, [("#210", "BENALI", "BLOCK A"), ("#211", "CRUZ", "BLOCK A"),
                       ("#212", "S0 · YOU", "BLOCK S"), ("#213", "MORENO", "BLOCK S")], hi=2, hi_col=(40, 150, 70),
            arrow=((FW / 2, 860), "+88", (110, 222, 120)))
    return finish(img, "FINGERTIPS.", {"FINGERTIPS"})


def p_throw():  # top-down: long throw to Leo
    img = new(); turf(img, 0, line=False)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 180, FW - 60, 1240], outline=(236, 240, 236), width=6)
    d.line([(60, 710), (FW - 60, 710)], fill=(236, 240, 236), width=6)
    d.ellipse([FW / 2 - 90, 620, FW / 2 + 90, 800], outline=(236, 240, 236), width=6)
    d.rectangle([220, 1060, 500, 1240], outline=(236, 240, 236), width=6)
    d.rectangle([220, 180, 500, 360], outline=(236, 240, 236), width=6)
    heads = [(hero, FW / 2, 1200), (leo, 520, 420), (einar, 200, 900), (rafa, 470, 860),
             (cruz, 260, 560), (ten, 420, 640), (benali, 560, 960), (salas, FW / 2, 230)]
    for fn, x, y in heads:
        s = fn().crop((0, 0, 24, 19))
        paste(img, s, 4, x, y)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    pts = [(FW / 2 + (520 - FW / 2) * t, 1150 + (420 - 1150) * t) for t in [i / 30 for i in range(31)]]
    for i in range(0, 30, 2):
        od.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 220), width=8)
    img.alpha_composite(ov)
    ball(img, 470, 520, 3)
    return finish(img, "YOU THROW IT LONG.", {"LONG"})


def p_goal11():
    img = new(); wall(img, 460); crowd_rows(img, 420, 1, seed=7, scale=3); turf(img, 460, ly=1000)
    goal_front(img, FW / 2, 1000, 560, 280, depth=50)
    paste(img, salas(), 7, FW / 2, 990)
    ball(img, 520, 730, 4)
    paste(img, leo(view="back", pose="kick", phase=.8), 16, 220, 1500)
    img = flash(img, .1)
    return finish(img, "ONE – ONE.", {"ONE"}, (110, 222, 120))


def p_twist():  # Rafa slides back and stops it with his hands on the line
    img = new(); wall(img, 460); crowd_rows(img, 420, 1, seed=3, scale=3); turf(img, 460, ly=1040)
    goal_front(img, FW / 2, 1040, 640, 330, depth=50)
    paste(img, rafa(pose="reach", mouth="open"), 11, 330, 1080, rot=-75)
    ball(img, 520, 830, 5)
    ring(img, 520, 860, 60, (240, 80, 80), 230, 10)
    paste(img, cruz(pose="run", phase=.6), 12, 600, 1340)
    img = flash(img, .2)
    return finish(img, "WITH HIS HANDS.", {"HANDS"}, (240, 80, 80))


def p_penalty():  # keeper POV: Benali at the spot, hero's back, rain
    img = new((16, 18, 28)); wall(img, 520)
    tint(img, (0, 0, 20), 90)
    turf(img, 520, ly=640)
    d = ImageDraw.Draw(img)
    d.ellipse([FW / 2 - 8, 800, FW / 2 + 8, 812], fill=(236, 240, 236))
    paste(img, benali(), 8, FW / 2, 790); ball(img, FW / 2, 770, 3)
    rain(img, 0.3, a=80)
    paste(img, hero(view="back", pose="ready"), 22, FW / 2, 1560)
    vignette(img, a=170)
    return finish(img, "PENALTY. LAST KICK.", {"LAST", "KICK"}, (240, 80, 80))


def p_rule2():
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 470, 7, tint=True)
    board(img, 90, 760, 540, 330, [("SAVE IT", 44, (110, 222, 120), 60), ("#13 RAFA GOES HOME", 34, C_W, 120),
                                    ("LET IT IN", 44, (240, 80, 80), 210), ("#0 YOU GO HOME", 34, C_W, 270)])
    return finish(img, "SAVE IT, AND RAFA GOES HOME.", {"SAVE", "RAFA"})


def p_cards():
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([FW / 2 - 140, 400, FW / 2 + 140, 444], 14, fill=(220, 50, 50))
    d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for x, col, t1, t2, keep in ((70, C_Y, "SAVE IT", "RAFA GOES HOME", True), (380, (92, 196, 252), "LET IT IN", "YOU GO HOME", False)):
        d.rounded_rectangle([x - 6, 470, x + 276, 830], 22, fill=col)
        d.rounded_rectangle([x, 476, x + 270, 824], 18, fill=(34, 30, 70))
        paste(img, hero(pose="reach" if keep else "stand"), 6, x + 100, 790, rot=-30 if keep else 0)
        paste(img, rafa(mouth="sad" if keep else "smile"), 5, x + 210, 790)
        if not keep:
            ball(img, x + 70, 560, 3)
        d.text((x + 135, 870), t1, font=font(800, 34), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, 910), t2, font=font(700, 22), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    d.text((120, 1020), "SAVE|", font=font(800, 34), fill=OL, anchor="lm")
    return finish(img, "WHAT DO YOU DO?", {"DO"})


PANELS = [
    ("H1", "0.0", "Кадр 0: двое вратарей застыли в воздухе", p_h1),
    ("H2", "0.5", "Табло 00:10 мигает", p_h2),
    ("H3", "1.0", "Benali, мяч в камеру", p_h3),
    ("H4", "1.5", "Маска, красный глитч", p_h4),
    ("H5", "2.0", "Рейтинг #300 красный", p_h5),
    ("H6", "2.5", "Лицо героя (потом Rafa)", p_h6),
    ("2", "3.5", "Итог голосования", p_vote),
    ("3", "6.0", "Маска: правило, 10:00", p_rule),
    ("5", "12.0", "Вид из-за ворот: оба на линии", p_line),
    ("7", "16.0", "Cruz проходит Einar", p_kick),
    ("10", "21.0", "Столкновение + красная вспышка", p_crash),
    ("11", "22.5", "Камера в сетке: 0–1", p_net),
    ("12", "24.0", "Rafa плачет", p_low),
    ("13", "27.5", "Маска: CHOOSE ONE KEEPER", p_choose),
    ("14", "30.0", "Через плечо: перчатки Rafa", p_ots),
    ("16", "35.0", "Пушка Benali", p_cannon),
    ("17", "36.5", "ЭПИК: прыжок в луче", p_fly),
    ("17b", "37.3", "Макро: кончики перчатки на мяче", p_tip),
    ("18", "38.0", "Спереди: летит через ворота, мяч в штангу", p_fingertips),
    ("18b", "39.0", "Сверху: лежит на траве, мяч за линией", p_land),
    ("19", "40.0", "Рейтинг #300 → #212", p_rank_up),
    ("20", "40.5", "Длинный выброс (сверху)", p_throw),
    ("21", "42.0", "Leo забивает: 1–1", p_goal11),
    ("25", "48.0", "ТВИСТ: Rafa руками на линии", p_twist),
    ("27", "52.0", "Пенальти из глаз вратаря", p_penalty),
    ("28", "54.5", "Маска: правило пенальти", p_rule2),
    ("30", "59.5", "Голосование", p_cards),
]

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "sb"
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2:] or None
    for i, (sid, t, note, fn) in enumerate(PANELS):
        if only and sid not in only:
            continue
        fn().convert("RGB").save(f"{OUT}/{i:02d}_{sid}.png")
    print("done")
