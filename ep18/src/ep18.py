"""EP18 «Old Knowledge» — the episode (STORYBOARD_v4, production candidate tag ep18-production-candidate-1).

Every action shot draws its frames with the shot functions of frames18.py (the same functions the approved test stills,
strips and clips came from); the scenes that only had stills are animated here around those stills.
Timeline: each scene lasts at least its storyboard time and long enough for its voice lines (George, one take,
vo/lines.json cut by word timings, played at TEMPO). Captions light up word by word from the real word timings.

  python3 ep18.py OUTDIR [t1,t2,...]      -> preview frames (720x1280) at those times
"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import frames18 as F
from frames18 import (SCam, world, goals, team, draw_actors, sprite, pos, _seg, held_ball, look_at, gloves_at, MASK,
                      topdown, discs, palm, spin, screen_dir, dive_sprite, landed_sprite, N, P)
import ep17 as E
from ep17 import ui, stamp, plate, zcam, you, leo, kai, dante, NAVY, W_, Y_, G_, R_
import ep6, demo
from persp import backdrop, ball_at, arc, pretty_arc, ground_shadow, sprite_at
from style import font, caption, banner, lerp, clamp, OL, FW, FH
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

EP = 18
PLATFORM = os.environ.get("PLATFORM", "tiktok")
TEMPO = 1.2
T_ = (60, 210, 190)
spring, ease_out, ease_in_out = E.spring, E.ease_out, E.ease_in_out


def ez(x):
    return ease_in_out(clamp(x))


# ------------------------------------------------------------------ voice
VO = {int(k): v for k, v in json.load(open(os.path.join(HERE, "vo", "lines.json"))).items()}


def vlen(i):
    a, b = VO[i]["span"]
    return (b - a) / TEMPO + .08


# caption text per voice line: chunks split by " / ", key words coloured
CAP = {
    0: ("", (), Y_),                                                        # the stamp is the text
    1: ("THE GLOVES / YOU GAVE HIM.", ("GLOVES",), Y_),
    2: ("BACK.", ("BACK.",), G_),
    3: ("LEO: / \"YOUR GOAL, / KEEPER.\"", ("LEO:", "KEEPER.\""), G_),
    4: ("NEW STAGE. / FOUR AGAINST FOUR.", ("STAGE.", "FOUR", "FOUR."), Y_),
    5: ("THE WINNERS CHOOSE / ONE OF THE LOSERS. / HE JOINS THEM.", ("WINNERS", "LOSERS.", "JOINS"), R_),
    6: ("TWO NEW FACES / ON EACH SIDE. / NOBODY KNOWS THEM. / NOT EVEN / THEIR TEAMMATES.", ("NEW", "NOBODY", "TEAMMATES."), Y_),
    7: ("THEY START FAST. / #17 SHOOTS EARLY. / YOU CATCH IT.", ("FAST.", "#17", "CATCH"), Y_),
    8: ("LEO RUNS. / JUST LIKE BEFORE. / #8 IS FREE. / SHORT.", ("LEO", "BEFORE.", "#8", "FREE.", "SHORT."), G_),
    9: ("YOU GO LONG… / DANTE ALREADY KNOWS.", ("LONG…", "DANTE", "KNOWS."), R_),
    10: ("ONLY #3 IS BACK. / HE CLOSES THE PASS. / DANTE GOES HIMSELF.", ("#3", "PASS.", "HIMSELF."), R_),
    11: ("#6 DOESN'T STOP.", ("#6", "STOP."), R_),
    12: ("YOU SAVE IT… / #6 IS ALREADY THERE. / 0–1.", ("SAVE", "#6", "0–1."), R_),
    13: ("#8: / \"I WAS FREE!\"", ("#8:", "FREE!\""), R_),
    14: ("DANTE: / \"FORTY METRES. / I REMEMBER.\"", ("DANTE:", "FORTY", "REMEMBER.\""), R_),
    15: ("#8 BEATS #17… / LEO IS OPEN. / #8 DOESN'T SEE HIM. / KAI CATCHES IT.", ("BEATS", "OPEN.", "DOESN'T", "KAI"), R_),
    16: ("KAI: / \"LEAVE #3. / THEY NEVER PASS TO HIM. / DANTE — LEO. / #17 — #8.\"", ("KAI:", "#3.", "NEVER", "LEO.", "#8.\""), R_),
    17: ("#6: / \"AND IF THEY DO?\"", ("#6:", "DO?\""), Y_),
    18: ("KAI: / \"THEN WE FIND OUT / WHO HE IS.\"", ("KAI:", "WHO", "IS.\""), Y_),
    19: ("KAI GOES LONG. / LEO WINS IT.", ("LONG.", "LEO", "WINS"), G_),
    20: ("#3 HASN'T TOUCHED THE BALL. / BUT HE FOUND THE SPACE. / ONLY YOU SEE HIM.", ("#3", "SPACE.", "YOU"), Y_),
    21: ("LONG TO LEO AGAIN? / OR SHORT TO #3? / COMMENT 1 OR 2.", ("LEO", "#3?", "1", "2."), Y_),
    22: ("", (), Y_),                                                       # the outro card is the text
}


# ------------------------------------------------------------------ helpers
def clock(txt):
    F.clock(txt)


def flash(k, col=(255, 255, 255)):
    """white flash, k = strength 0..1"""
    if k <= .02:
        return
    a = int(200 * clamp(k))
    ui(lambda im: im.alpha_composite(Image.new("RGBA", im.size, (*col, a))))


def blur_bg(c, r=5):
    return world(c).filter(ImageFilter.GaussianBlur(r))


def mouth(u, on=True):
    return ("open" if int(u * 9) % 2 else "flat") if on else "flat"


def talking(i, t):
    """is voice line i being spoken at absolute time t"""
    a, b = PLACED.get(i, (-1, -1))
    return a <= t <= b


def glove_icon(d, x, y, s, col=(246, 132, 30)):
    """one orange keeper glove (Grandad's), pixel style, fingers up: centre-bottom at (x, y)"""
    G = [".O.O.O.O..",
         "OaOaOaOaO.",
         "OaOaOaOaO.",
         "OaaaaaaaOO",
         "OaaaaaaaOaO",
         "OaaaaaaaaaO",
         "OaaaaaaaaO.",
         "OddddddddO.",
         "OccccccccO.",
         "OOOOOOOOOO."]
    cols = {"O": OL, "a": col, "d": (206, 98, 20), "c": (246, 246, 246)}
    x0, y0 = x - 5 * s, y - 10 * s
    for j, row in enumerate(G):
        for i, ch in enumerate(row):
            if ch in cols:
                d.rectangle([x0 + i * s, y0 + j * s, x0 + (i + 1) * s - 1, y0 + (j + 1) * s - 1], fill=cols[ch])


# ------------------------------------------------------------------ scene 1 · gloves fly (hook)
C1 = SCam(-8.1, 15.5, 1.3, 560, down=True, f=1700)
YOU1, LEO1 = (-9.6, 6.0), (-7.4, 9.6)


def s01(u, T):
    c = C1
    img = world(c)
    k = clamp(.3 + u / .45 * .7)                        # frame 0: the gloves are already in the air
    caught = u >= .45
    back = .3 * ez((u - .45) / .3)                      # half a step back with the catch
    yx, yz = YOU1[0], YOU1[1] - back
    gx, gz = lerp(-7.6, yx, k), lerp(9.5, yz + .25, k)
    gy = lerp(1.3, .78, k) + .7 * math.sin(k * math.pi)
    lk = look_at(c, (yx, yz), LEO1 if caught else (gx, gz))
    acts = [(yx, yz, sprite("YOU", c, "up", gloves=False, pose="catch", mouth="open" if not caught else "flat", look=lk), 0, 1.6),
            (LEO1[0], LEO1[1], sprite("LEO", c, "down", pose="fistL", phase=1.0 - ez((u - .5) / .35), look=0), 0, 1.6)]
    draw_actors(img, c, acts)
    if not caught:                                      # speed streaks behind the gloves
        d = ImageDraw.Draw(img)
        x, y = c.p(gx, gz, gy)
        x0, y0 = c.p(-7.6, 9.5, 1.3)
        for j in (-12, 0, 12):
            d.line([(x + (x0 - x) * .35, y + j + (y0 - y) * .35), (x + (x0 - x) * .12, y + j + (y0 - y) * .12)], fill=(255, 255, 255), width=4)
    gloves_at(img, c, gx, gz, gy, spin=25 * (1 - k) if not caught else 0)
    stamp("YOU SAID: TRUST WAS WORTH IT.", Y_, 1.0, 330, 34, rot=-3)
    x, y = c.p(yx, yz, .9)
    v = ez(u / .8)
    drift = .1 * max(0, u - .8) / max(.1, T - .8)       # keeps moving after the catch
    return zcam(img, 1.0 + .12 * v + drift, lerp(360, x, v), lerp(640, y, v))


# ------------------------------------------------------------------ scene 2 · whose gloves
INS = os.path.join(HERE, "../out/ep15_insert")


def ep15_insert(k):
    """EP15, half-time: YOU gives Leo the gloves (read-only frames of EP15_TikTok.mp4, 17.4-18.6 s)"""
    if not os.path.exists(os.path.join(INS, "i_022.png")):
        import subprocess
        os.makedirs(INS, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "16.5", "-t", "4", "-i",
                        os.path.join(HERE, "../../ep15/out/EP15_TikTok.mp4"), "-vf", "fps=10,scale=720:1280",
                        os.path.join(INS, "i_%03d.png")], check=True)
    i = 10 + int(round(clamp(k) * 12))
    src = Image.open(os.path.join(INS, f"i_{i:03d}.png")).convert("RGB")
    img = Image.new("RGBA", (FW, FH), (8, 8, 14, 255))
    ins = src.crop((40, 478, 680, 870))
    ins = ImageEnhance.Brightness(ImageEnhance.Color(ins).enhance(.6)).enhance(.8)
    w, h = ins.size
    d = ImageDraw.Draw(img)
    d.rectangle([360 - w // 2 - 10, 640 - h // 2 - 10, 360 + w // 2 + 10, 640 + h // 2 + 10], fill=(240, 240, 240))
    img.paste(ins, (360 - w // 2, 640 - h // 2))
    ui(lambda im: ImageDraw.Draw(im).text((360, 640 + h // 2 + 40), "EP. 15 · HALF-TIME", font=font(800, 24),
                                          fill=(200, 200, 210), anchor="mm"))
    return img


def hands(img, cx, cy, s, right_up=0.0, bob=0.0):
    """big_gloves of frames18 (YOU's hands holding the gloves); right_up > 0: the right glove is being pulled on,
    it rides up the hand (screen-right side) while the left hand stays"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    F.big_gloves(lay, cx, int(cy + bob), s)
    img.alpha_composite(lay.crop((0, 0, cx, FH)), (0, 0))
    img.alpha_composite(lay.crop((cx, 0, FW, FH)), (cx + int(s * 1.5 * right_up), int(-s * 5 * right_up)))
    return img


def s02(u, T):
    bgc = SCam(-11, 13, 1.4, 600, down=True)
    if u < .75 or 1.4 <= u < 1.75:
        img = blur_bg(bgc, 6)
        hands(img, 360, 900, 25, bob=4 * math.sin(u * 5))
        E.bars()
        return img
    if u < 1.4:
        k = (u - .75) / .65
        img = ep15_insert(k)
        flash(1 - (u - .75) / .08 if u < .83 else (1 - (1.4 - u) / .08 if u > 1.32 else 0))
        return img
    if u < T - .6:
        img = blur_bg(bgc, 5)
        v = u - 1.75
        m = "smile" if .45 < v < .75 else "flat"           # a short smile he hides at once
        ep6.face_closeup(img, you(gloves=True, mouth=m), 34, 360, 1500 + (5 if v > .2 else 0))   # shoulders drop: exhale
        E.bars()
        return zcam(img, 1.0 + .03 * v, 360, 900)
    img = blur_bg(bgc, 6)
    hands(img, 360, 900, 25, right_up=ez((u - (T - .6)) / .35))
    E.bars()
    return img


# ------------------------------------------------------------------ scene 3 · "Your goal, keeper"
def s03(u, T):
    k = u / T
    lx, lz = lerp(-8.6, -6.2, k), lerp(10.4, 13.2, k)
    c = SCam(-9.9 + .55 * (lx + 8.6), 1.0, 1.5, 470, f=1100)
    img = world(c)
    sx = c.p(lx, lz)[0] - c.p(-10.8, 6)[0]
    acts = [(-10.8, 6, sprite("YOU", c, "up", pose="stand", gloves=True, look=1 if sx > 0 else -1), 0, 1.6),
            (lx, lz, sprite("LEO", c, "up", pose="run", phase=u * 1.7, look=-1, mouth=mouth(u, talking(3, S0[3] + u))), 0, 1.6)]
    draw_actors(img, c, acts)
    if u > T - .45:                                     # the camera tilts up toward the screen over the stand
        v = ez((u - (T - .45)) / .45)
        img = img.transform(img.size, Image.AFFINE, (1, 0, 0, 0, 1, -900 * v), resample=Image.NEAREST, fillcolor=(10, 12, 26, 255))
        img = img.filter(ImageFilter.BoxBlur(int(1 + 10 * v)))
    return img


# ------------------------------------------------------------------ scene 4 · the mask: 4 v 4
C4 = SCam(-9.7, 9.5, 2.4, 800, f=1000)
NEWS = [("N3", -12.4, 19.0), ("N8", -10.6, 19.6), ("N6", -8.8, 20.6), ("N17", -7.0, 21.4)]


def mask_screen(img, u, scale=1.25):
    d = ImageDraw.Draw(img)
    d.rectangle([60, 300, 660, 760], fill=(18, 18, 24), outline=OL, width=8)
    d.rectangle([60, 760, 80, 790], fill=OL); d.rectangle([640, 760, 660, 790], fill=OL)
    s = scale * (1 + .015 * math.sin(u * 7))
    m = MASK.resize((int(MASK.width * s), int(MASK.height * s)), Image.NEAREST)
    img.alpha_composite(m, (360 - m.width // 2, 530 - m.height // 2))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    off = int(u * 40) % 8
    for y in range(306 + off, 754, 8):                  # scanlines, rolling
        dl.line([(68, y), (652, y)], fill=(0, 0, 0, 60), width=2)
    img.alpha_composite(lay)


def s04(u, T):
    c = C4
    img = world(c)
    mask_screen(img, u)
    tx, ty = c.p(-13.2, 20)
    ImageDraw.Draw(img).rectangle([tx - 110, ty - 120, tx + 10, ty + 4], fill=(14, 14, 20), outline=OL, width=5)
    acts = []
    out0 = T - 1.5                                      # they walk out on the last words
    for i, (n, x, z) in enumerate(NEWS):
        k = clamp((u - out0 - i * .15) / 1.1)
        if k <= 0:
            continue
        acts.append((lerp(-13.4, x, ease_out(k)), lerp(20.0, z, k), sprite(n, c, "up", pose="run" if k < 1 else "stand",
                                                                            phase=u * 1.8 + i * .3, look=0), 0, 1.6))
    draw_actors(img, c, acts)
    v = ez((u - (T - 1.4)) / 1.0)                       # tilt down from the screen to the tunnel
    return zcam(img, lerp(1.35, 1.0, v), 360, lerp(520, 640, v))


# ------------------------------------------------------------------ scene 5 · the transfer rule; gloves back to Kai; four looks
C5 = SCam(-9.2, 17.0, 1.5, 520, f=1300)


def s05(u, T):
    a = SPL[5][0]                                       # screen until the voice line is nearly done
    if u < a:                                           # RULE 2 as a card: one of the losers crosses to the winners
        img = ep6.navy_bg().convert("RGBA")
        m = MASK.resize((int(MASK.width * .7), int(MASK.height * .7)), Image.NEAREST)
        img.alpha_composite(m, (360 - m.width // 2, 330 - m.height // 2 + int(4 * math.sin(u * 5))))
        jt = [w for w in WORDS[5] if w[0] == "He"][0][1] - S0[5]
        k = ez((u - jt + .05) / .55)
        boxes = ((205, "WINNERS", G_, (40, 168, 74)), (515, "LOSERS", R_, (130, 70, 200)))
        d = ImageDraw.Draw(img)
        for x, lab, col, kit in boxes:
            d.rounded_rectangle([x - 135, 560, x + 135, 900], 22, fill=(14, 20, 50), outline=col, width=6)
        def tinted(col):
            a = you().getchannel("A")
            out = Image.new("RGBA", a.size, (*col, 255))
            out.putalpha(a)
            edge = a.filter(ImageFilter.MaxFilter(3))
            ol = Image.new("RGBA", a.size, (*OL, 255)); ol.putalpha(edge)
            ol.alpha_composite(out)
            return ol.resize((a.width * 4, a.height * 4), Image.NEAREST)
        bg_, bp_ = tinted((70, 190, 100)), tinted((160, 100, 230))
        for x, lab, col, kit in boxes:
            for j in (-1, 0, 1):
                if x == 515 and j == 1:
                    continue                            # that one is the player who moves
                if x == 205 and j == 1:
                    continue                            # the free place he takes
                sp_ = bg_ if x == 205 else bp_
                img.alpha_composite(sp_, (x + j * 78 - sp_.width // 2, 870 - sp_.height))
        mxx = lerp(515 + 78, 205 + 78, k)
        myy = 870 - 120 * math.sin(math.pi * k)
        img.alpha_composite(bp_, (int(mxx - bp_.width // 2), int(myy - bp_.height)))

        def labels(im):
            dd = ImageDraw.Draw(im)
            dd.text((360, 470), "RULE 2", font=font(900, 46), fill=Y_, anchor="mm", stroke_width=4, stroke_fill=OL)
            for x, lab, col, kit in boxes:
                dd.text((x, 600), lab, font=font(900, 30), fill=col, anchor="mm")
            if k > .05:
                dd.line([(470, 960), (250, 960)], fill=W_, width=6)
                dd.polygon([(236, 960), (256, 948), (256, 972)], fill=W_)
        ui(labels)
        return img
    if u < a + .7:
        v = u - a
        c = C5
        img = world(c)
        k = clamp(v / .42)
        caught = v >= .42
        dpos, kpos = (-10.0, 21.5), (-8.6, 25.5)
        acts = [(*dpos, sprite("DANTE", c, "up", pose="fistR", phase=1.0 - ez((v - .45) / .3)), 0, 1.6),
                (*kpos, sprite("KAI", c, "down", gloves=caught, pose="catch" if not caught or v < .65 else "stand",
                               mouth="flat", look=look_at(c, kpos, dpos)), 0, 1.6)]
        draw_actors(img, c, acts)
        if not caught:
            gloves_at(img, c, lerp(-9.6, -8.8, k), lerp(22.0, 24.9, k), lerp(1.3, 1.1, k) + .5 * math.sin(math.pi * k), spin=-25 * (1 - k))
        return zcam(img, 1.15, 360, 760)
    v = u - a - .7
    n = (T - a - .7) / 4
    i = min(3, int(v / n))
    w = v - i * n
    bgc = SCam(-12, 24, 1.4, 600, down=i in (0, 3))
    img = blur_bg(bgc, 5)
    if i == 0:
        ep6.face_closeup(img, dante(gloves=False, look=1, mouth="flat"), 32, 360, 1500, brows="angry")
    elif i == 1:
        ep6.face_closeup(img, kai(gloves=True, look=-1, mouth="flat"), 32, 360, 1500)
    elif i == 2:
        ep6.face_closeup(img, N.new_B(look=1, mouth="flat"), 32, 360, 1500, brows="angry")
    else:                                               # #3 looks at the grass and runs his boot over it, testing the pitch
        c = SCam(-4.0, 13.0, .9, 520, down=True, f=1500)
        img = world(c)
        ph = .32 + .1 * math.sin(w * 9)
        draw_actors(img, c, [(-4.0, 9.0, sprite("N3", c, "up", pose="kick", phase=ph, look=0, mouth="flat"), 0, 1.6)])
        return zcam(img, 1.25, *c.p(-4.0, 9.0, .5))
    return zcam(img, 1.0 + .03 * w, 360, 900)


# ------------------------------------------------------------------ scene 6 · top-down line-up
def s06(u, T):
    img = ep6.navy_bg().convert("RGBA")
    Pt = topdown(img)
    ps, b = pos("6", 0)
    order = ["YOU", "LEO", "KAI", "DANTE", "N3", "N8", "N6", "N17"]
    shown = {n: ps[n] for j, n in enumerate(order) if u > .15 + j * .18}
    hi = tuple(n for n in ("N3", "N8", "N6", "N17") if n in shown)
    discs(img, Pt, shown, b if u > .2 else None, hi=hi)
    if hi and u > 1.9:                                  # rings pulse on the four new players
        d = ImageDraw.Draw(img)
        r = 30 + 8 * abs(math.sin(u * 4))
        for n in hi:
            X, Y = Pt(*ps[n])
            d.ellipse([X - r, Y - r, X + r, Y + r], outline=Y_, width=3)
    d = ImageDraw.Draw(img)                             # "NOBODY KNOWS THEM": a "#N ?" tag pops beside each new face
    for i, n in enumerate(("N3", "N8", "N6", "N17")):
        k = clamp((u - 1.95 - i * .22) / .25)
        if k <= 0:
            continue
        sc = k * (1 + .3 * math.sin(math.pi * k))
        X, Y = Pt(*ps[n])
        f = font(900, max(8, int(30 * sc)))
        txt = "#" + n[1:] + " ?"
        w = d.textlength(txt, font=f)
        x0 = X + 34
        d.rounded_rectangle([x0, Y - 22 * sc, x0 + w + 20 * sc, Y + 22 * sc], int(10 * sc) + 1, fill=W_, outline=OL, width=3)
        d.text((x0 + 10 * sc, Y), txt, font=f, fill=OL, anchor="lm")
    return zcam(img, 1.0 + .12 * ez(u / T), 360, 760)


# ------------------------------------------------------------------ scene 7 · #17 shoots early, YOU catches
def ball7(g):
    _, b = pos("7", g)
    if .4 <= g < .9:
        y = .11
    elif 1.5 <= g < 3.0:
        y = .11 + 3.2 * math.sin(math.pi * (g - 1.5) / 1.5)       # the long ball behind #8
    elif 3.6 <= g < 4.4:
        k = (g - 3.6) / .8
        y = lerp(.2, 1.0, k) + .6 * math.sin(math.pi * k)
    else:
        y = .11
    if 3.0 <= g < 3.6:                                             # #17's touch: the ball runs a step ahead of him
        x17, z17 = pos("7", g)[0]["N17"]
        b = (x17 + .3, z17 - .45)
    return b[0], b[1], y


def cam7(g):
    z = _seg([(0, 20), (.9, 24.5), (1.5, 24.5), (3.0, 18.5), (3.6, 16), (4.3, 3.5)], g)
    x = _seg([(0, 0), (1.5, -1.5), (3.0, -6.2), (3.6, -6.2), (4.3, -1)], g)
    h = _seg([(0, 4.6), (3.6, 4.6), (4.3, 3.0)], g)
    return SCam(x, z - 9.5, h, int(_seg([(0, 320), (3.6, 320), (4.3, 380)], g)), f=950)


W7 = [(0, .1), (.8, 1.3), (2.0, 3.45), (2.3, 3.75), (2.75, 4.3), (3.25, 4.4), (4.6, 4.6)]   # game time on the voice:
# "SEVENTEEN SHOOTS" = #17's strike, "YOU CATCH IT" = the ball in the gloves (cut to behind the goal at 2.75)


def s07(u, T):
    g = _seg(W7, u)
    clock("1'  0–0")
    if u >= 2.75:
        img, c = F.shot7(g)
        yx, yz = pos("7", g)[0]["YOU"]
        x, y = c.p(yx, yz, .9)
        return zcam(img, 1.0 + .5 * ez((u - 3.3) / .4), x, y)
    c = cam7(g)
    img = world(c)
    goals(img, c, False)
    over = {"YOU": dict(pose="ready", face="up"), "N3": dict(face="up"), "N8": dict(face="up" if g < 1.6 else "down"),
            "DANTE": dict(face="down", pose="kick", phase=_seg([(.2, .3), (.45, 1.0)], g)) if .2 <= g < .5 else dict(face="down"),
            "N6": dict(face="down", pose="kickL", phase=_seg([(1.3, .3), (1.55, 1.0)], g)) if 1.3 <= g < 1.6 else dict(face="down"),
            "N17": dict(face="down", pose="kickL", phase=_seg([(3.45, .3), (3.75, 1.0)], g)) if 3.45 <= g < 3.8 else dict(face="down")}
    acts = team("7", g, c, over=over, ball=False)
    bx, bz, by = ball7(g)
    acts.append((bx, bz, "ball", by, 0, spin(ball7, 0.0, g, c)))
    draw_actors(img, c, acts)
    goals(img, c, True)
    return img


# ------------------------------------------------------------------ scene 8 · choice by habit
def s08(u, T):
    g = min(5.0, 1.0 + u * 4.0 / T)
    clock("1'  0–0")
    a, b = SPL[8]                                       # "#8 IS FREE. SHORT." = the cut to #8
    if a <= u < b:
        img, c = F.shot8(g, F.CAM8B)
        return zcam(img, 1.0 + .04 * (u - a), 360, 640)
    img, c = F.shot8(g)
    ps, _ = pos("8", g)
    (xl, yl), (xd, yd) = c.p(*ps["LEO"]), c.p(*ps["DANTE"])
    if u < a:
        return zcam(img, 1.0 + .05 * u / max(.1, a), 360, 640)
    v = ez((u - b) / max(.3, T - b))                     # slow push onto Dante, who watches YOU's face
    return zcam(img, lerp(1.05, 1.6, v), lerp(360, xd, v), lerp(640, yd - 40, v))


# ------------------------------------------------------------------ scene 9 · the long ball; Dante already knows
def ball9(t):
    ps, _ = pos("9", t)
    yx, yz = 0.0, 3.0
    k = clamp((t - .5) / 1.3)
    dx, dz = pos("9", 1.8)[0]["DANTE"]
    return lerp(yx + .3, dx, k), lerp(yz + .4, dz - .3, k), lerp(.2, .8, k) + 8.0 * math.sin(math.pi * k)


def shot9b(t):
    """frames18.shot9b with the ball arriving: it drops onto Dante's chest (1.8) and falls to his feet"""
    c = SCam(3.6, 18.5, 1.3, 560, f=1100)
    img = world(c)
    goals(img, c, False)
    ps, _ = pos("9", min(t, 1.8))
    dx, dz = ps["DANTE"]
    acts = team("9", min(t, 1.8), c, ball=False, skip=("YOU", "N3", "N8", "N6"),   # N6 stands at the camera
                over={"DANTE": dict(pose="ready", face="down", mouth="flat", look=0),
                      "LEO": dict(pose="run", face="up"), "KAI": dict(pose="stand", face="down")})
    if t < 1.8:
        bx, bz, by = ball9(t)
    else:
        k = clamp((t - 1.8) / .25)
        bx, bz, by = dx, lerp(dz - .3, dz - .55, k), lerp(.8, .11, k * k)
    acts.append((bx, bz, "ball", by, 0))
    draw_actors(img, c, acts)
    return img, c


INS9 = 1.1


def s09(u, T):
    clock("2'  0–0")
    ins = INS9                                          # the punt until the ball leaves the frame, then Dante under it
    if u < ins:
        img, c = F.shot9(.75 * u / ins)
        return img
    v = (u - ins) / (T - ins)
    img, c = shot9b(lerp(1.15, 1.98, v))
    return zcam(img, 1.15, 420, 700)                    # the low camera clips the centre circle at the left edge: crop it


# ------------------------------------------------------------------ scene 10 · Dante goes himself
def s10(u, T):
    clock("3'  0–0")
    ts = T - .5                                         # the strike
    if u < ts:
        img, c = F.shot10(3.0 * u / ts)
        return img
    # the strike, held: Dante's swing (right foot, the ball on his screen-left side), the ball leaving
    c = SCam(1.3, -1.0, 1.4, 620, f=1300)
    img = world(c)
    ps, _ = pos("10", 3.0)
    dx, dz = ps["DANTE"]
    v = u - ts
    over = {"N3": dict(pose="ready", face="up", look=1),
            "DANTE": sprite("DANTE", c, "down", pose="kick", phase=lerp(.45, .8, clamp(v / .15)), look=-1),
            "N6": dict(pose="run", face="down", look=look_at(c, ps["N6"], ps["DANTE"]))}
    acts = team("10", 3.0, c, over=over, skip=("KAI", "YOU"), ball=False)
    k = clamp((v - .08) / .4)
    acts.append((lerp(dx + .2, 1.0, k), lerp(dz - .4, 7.0, k), "ball", lerp(.12, .4, k), 0))
    draw_actors(img, c, acts)
    flash(1 - abs(v - .08) / .1 if v < .2 else 0)
    x, y = c.p(dx, dz, .6)
    return zcam(img, 1.0 + .25 * ez(v / .3), x, y)


# ------------------------------------------------------------------ scene 11 · top-down: #6 doesn't stop
def s11(u, T):
    img = ep6.navy_bg().convert("RGBA")
    Pt = topdown(img)
    ps, b = pos("12", 0)
    d = ImageDraw.Draw(img)
    p1 = clamp(u / .45)
    a, z = Pt(-2, 10), Pt(1.8, .4)
    if p1 > 0:
        e = (lerp(a[0], z[0], p1), lerp(a[1], z[1], p1))
        d.line([a, e], fill=OL, width=12); d.line([a, e], fill=W_, width=6)
    p2 = clamp((u - .35) / .6)
    run = [Pt(lerp(4, 3, i / 12), lerp(12, 4.3, i / 12)) for i in range(13)]
    m = int(p2 * 12)
    for i in range(0, m - 1, 2):
        d.line([run[i], run[i + 1]], fill=(255, 214, 60), width=8)
    if p2 >= 1:
        hx, hy = run[-1]
        d.polygon([(hx, hy + 18), (hx - 12, hy - 4), (hx + 12, hy - 4)], fill=(255, 214, 60))
    if u > .2:
        s3 = Pt(*ps["N3"]); sd = Pt(*ps["DANTE"])
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([s3, (sd[0] - 30, sd[1] - 20), (sd[0] + 20, sd[1] + 30)], fill=(250, 250, 250, 70))
        img.alpha_composite(lay)
    discs(img, Pt, ps, b, hi=("N6",))
    clock("3'  0–0")
    return img


# ------------------------------------------------------------------ scene 12 · the save, #6 first on it, 0-1
def ball12(t):
    if t <= 1.6:
        return F.ball12(t)
    k = clamp((t - 1.6) / .3)                           # on into the net, then it drops in the net
    return lerp(-2.0, -2.3, k), lerp(0.0, -.85, k), lerp(.45, .2, k) if k < 1 else max(.11, .2 - (t - 1.9) * .5)


def shot12(t):
    """frames18.shot12 (one take behind Dante's shot) carried on past the goal line: the ball ends in the net"""
    c = F.cam12(min(t, 1.6))
    img = world(c)
    goals(img, c, False)
    tt = min(t, 1.6)
    ps, b = pos("12", tt)
    yx, yz = ps["YOU"]
    acts = team("12", tt, c, ball=False, skip=("KAI", "YOU"),
                over={"DANTE": dict(face="down", pose="kick" if tt < .3 else "run", phase=_seg([(0, .55), (.3, 1.0)], tt)),
                      "N6": dict(face="down", pose="kickL" if 1.05 <= tt < 1.35 else ("stand" if t > 1.7 else "run"),
                                 phase=_seg([(1.05, .2), (1.2, .85), (1.35, 1.0)], tt)),
                      "N3": dict(face="down", pose="run" if t < 1.7 else "stand")})
    if t < .25:
        acts.append((yx, yz, sprite("YOU", c, "up", pose="ready", look=look_at(c, (yx, yz), b)), 0, 1.6))
    elif t < .75:
        lift = .45 * math.sin(math.pi * (t - .25) / .5)
        acts.append((yx - .6 * min(1, (t - .25) / .3), yz, dive_sprite("YOU", c, "up", 1), lift - .2, 1.6))
    else:
        acts.append((yx - .6, yz, landed_sprite("YOU", c, "up", 1), 0, 1.6))
    bx, bz, by = ball12(t)
    acts.append((bx, bz, "ball", by, 0, spin(ball12, 0.0, min(t, 1.9), c)))
    draw_actors(img, c, acts)
    goals(img, c, True)
    return img, c


G12 = [(0, 0), (.4, .3), (1.2, .75), (1.9, 1.6), (2.3, 2.1)]   # screen -> game: slow on the save


def s12(u, T):
    g = _seg(G12, u)
    clock("3'  0–1" if g >= 1.75 else "3'  0–0")
    img, c = shot12(g)
    if g >= 1.75:
        flash(1 - (g - 1.75) / .15 if g < 1.9 else 0)
    if g < .75:
        x, y = c.p(1.2, .5)
        return zcam(img, 1.0 + .35 * ez(u / .4), x, y - 40)
    x, y = c.p(lerp(1.2, .2, ez((g - .75) / .8)), lerp(.5, 1.5, ez((g - .75) / .8)))
    return zcam(img, 1.35 - .15 * ez((g - .75) / .8), x, y - 40)


# ------------------------------------------------------------------ scene 13 · reactions
A13 = 2.65


def s13(u, T):
    clock("3'  0–1")
    a = A13                                             # Leo's look gets a full beat (1.8-2.65), then Dante walks
    if u < 1.25:
        img = blur_bg(SCam(-3, 14, 1.4, 600, down=True), 5)
        ep6.face_closeup(img, N.new_B(mouth=mouth(u, talking(13, S0[13] + u)), look=0), 34, 360, 1500, brows="angry")
        E.bars()
        return zcam(img, 1.0 + .03 * u, 360, 900)
    if u < 1.8:                                         # YOU gets up, silent
        v = (u - 1.25) * .7 / .55
        c = SCam(1.6, 5.5, 1.2, 600, down=True, f=1300)
        img = world(c)
        goals(img, c, False)
        lk = look_at(c, (1.6, .5), (-4, 9))
        if v < .25:
            sp = landed_sprite("YOU", c, "up", 1)
        elif v < .5:
            sp = sprite("YOU", c, "up", pose="sit", look=lk)
        else:
            sp = sprite("YOU", c, "up", pose="stand", look=lk, mouth="flat")
        draw_actors(img, c, [(1.0 if v < .25 else 1.6, .5, sp, 0, 1.6), (-2.3, -.85, "ball", .11, 0)])
        goals(img, c, True)
        return zcam(img, 1.2, *c.p(.6, .4, .6))
    if u < a:                                           # Leo looks at #8, then at YOU, twice
        v = u - 1.8
        img = blur_bg(SCam(4.5, 12, 1.4, 600, down=True), 5)
        lk = [-1, 1, -1, 1][min(3, int(v / ((a - 1.8) / 4)))]
        ep6.face_closeup(img, leo(look=lk, mouth="flat", gloves=False), 34, 360, 1500, brows="worried")
        E.bars()
        return zcam(img, 1.0 + .04 * v, 360, 900)
    # Dante walks past YOU toward the centre without stopping: from the pitch, YOU small in his goal behind him
    v = (u - a) / max(.5, T - a)
    c = SCam(0.6, 15.0, 1.5, 520, down=True, f=1000)
    img = world(c)
    goals(img, c, False)
    dx, dz = lerp(-1.2, 3.0, v), lerp(5.0, 11.8, v)
    acts = [(1.6, .7, sprite("YOU", c, "up", pose="stand", look=look_at(c, (1.6, .7), (dx, dz)), mouth="flat"), 0, 1.6),
            (dx, dz, sprite("DANTE", c, "up", pose="run", phase=u * 1.6, look=-1, mouth="flat"), 0, 1.6),
            (-2.3, -.85, "ball", .11, 0)]
    draw_actors(img, c, acts)
    return zcam(img, 1.1, 360, 700)


# ------------------------------------------------------------------ scene 14 · #8 doesn't see Leo
def W14(T):
    return [(0, 0), (2.4, 3.0), (3.15, 3.75), (T, 4.4)]


def s14(u, T):
    clock("5'  0–1")
    g = _seg(W14(T), u)                                 # "LEO IS OPEN" wide, "DOESN'T SEE" = the strike,
    img, c = F.shot14(g)                                            # "KAI CATCHES" = the ball in Kai's gloves
    bx, bz, _ = F.ball14(g, c)
    x, y = c.p(bx, bz)
    wide = ez((u - 1.25) / .25) * (1 - ez((u - 2.0) / .3))
    k = 0.0
    if g > 3.0:                                         # the shot: follow it up to Kai, pushing in on the catch
        kx, ky = c.p(-.5, 38.5)
        k = ez((g - 3.0) / .8)
        x, y = lerp(x, kx, k), lerp(y, ky, k)
    lx, ly = c.p(*pos("14", g)[0]["LEO"])
    return zcam(img, lerp(1.4, 1.08, wide) + .6 * k, lerp(x, (x + lx) / 2, wide), lerp(y, (y + ly) / 2, wide) + 40)


# ------------------------------------------------------------------ scene 15 · Kai's plan
def s15(u, T):
    clock("5'  0–1")
    g = 5.0 * u / T
    t = S0[16] + u
    w16 = WORDS[16]
    b1 = w16[[w[0] for w in w16].index("Dante,")][1] - S0[16]
    b2 = w16[[w[0] for w in w16].index("Seventeen,")][1] - S0[16]
    b3 = PLACED[17][0] - S0[16] - .1
    b4 = PLACED[18][0] - S0[16] - .1
    ps, _ = pos("15", g)
    if u < b1 or u >= b4:
        img = blur_bg(SCam(0, 30, 1.6, 560), 4)
        ep6.face_closeup(img, kai(gloves=True, mouth=mouth(u, talking(16, t) or talking(18, t))), 32, 360, 1500)
        E.bars()
        return zcam(img, 1.0 + .02 * (u - (0 if u < b1 else b4)), 360, 900)
    if u < b3:                                          # "DANTE — LEO." / "#17 — #8.": the pairs he names
        pair = ("DANTE", "LEO") if u < b2 else ("N17", "N8")
        mx = (ps[pair[0]][0] + ps[pair[1]][0]) / 2
        mz = (ps[pair[0]][1] + ps[pair[1]][1]) / 2
        if pair[0] == "DANTE":                                         # wide apart: higher and wider, #8 stays low
            c = SCam(mx, mz - 11.0, 7.0, 330, f=900)
        else:
            c = SCam(mx + .5, mz - 10.0, 4.2, 380, f=1100)            # from behind our line: the pair he names
        img = world(c)
        goals(img, c, False)
        over = {n: dict(face="up" if n in F.GREEN else "down") for n in ps}
        over["KAI"] = dict(pose="hold", face="down")
        acts = team("15", g, c, over=over, ball=True, skip=("YOU", "N3"))
        draw_actors(img, c, acts)
        x, y = c.p(mx, mz, .8)
        return zcam(img, 1.25 if pair[0] != "DANTE" else 1.1, x, y)
    # "#6: AND IF THEY DO?" over Kai's shoulder
    c = SCam(-.6, 41.8, 1.8, 470, down=True, f=1100)
    img = world(c)
    goals(img, c, False)
    kx, kz = ps["KAI"]
    n6 = ps["N6"]
    acts = [(kx, kz, sprite("KAI", c, "down", pose="hold"), 0, 1.6), held_ball(c, kx, kz, "back"),
            (n6[0], n6[1], sprite("N6", c, "up", pose="stand", mouth=mouth(u, talking(17, t)), look=look_at(c, n6, (kx, kz))), 0, 1.6)]
    draw_actors(img, c, acts)
    goals(img, c, True)
    return zcam(img, 1.2, *c.p(n6[0] + .4, n6[1] + 1.5, .9))


# ------------------------------------------------------------------ scene 16 · Kai goes long, Leo wins it
def ball16(g):
    ps, _ = pos("16", 1.7)
    lx, lz = ps["LEO"]
    hx, hz, hy = lx - .05, lz - .05, 2.3                # the header point: on top of LEO's head (he jumps higher)
    if g < .3:
        return 0.0, 38.2, 1.0
    if g < 1.7:
        k = (g - .3) / 1.4
        return lerp(0.0, hx, k), lerp(38.2, hz, k), lerp(1.0, hy, k) + 7.0 * math.sin(math.pi * k)
    k = clamp((g - 1.7) / 1.85)
    e = 1 - (1 - k) ** 1.7
    x, z = lerp(hx, .05, e), lerp(hz, 5.35, e)
    if k < .4:
        y = lerp(hy, .11, k / .4) + 1.2 * math.sin(math.pi * k / .4)
    elif k < .7:
        y = .11 + .7 * math.sin(math.pi * (k - .4) / .3)
    elif k < .85:
        y = .11 + .2 * math.sin(math.pi * (k - .7) / .15)
    else:
        y = .11
    return x, z, y


def cam16(g):
    bz = ball16(g)[1]
    return SCam(-1.2, bz - 12.5, 6.5, 330, f=950)


G16 = [(0, 0), (1.3, 1.3), (1.85, 1.75)]


def s16(u, T):
    clock("5'  0–1")
    g = _seg(G16 + [(T, 3.6)], u)
    holding = g >= 3.55
    over = {"KAI": dict(pose="hold") if g < .3 else (dict(pose="kick", phase=_seg([(.3, .3), (.55, 1.0)], g)) if g < .6 else dict(pose="stand")),
            "YOU": dict(pose="hold" if holding else "ready", face="up")}
    lift = math.sin(math.pi * clamp((g - 1.45) / .4))
    if 1.3 <= u < 2.2:                                  # 0.75 s closer on the header, until the ball leaves Leo
        c = SCam(-0.1, 13.5, 3.0, 430, f=1150)
        over.update({"LEO": dict(pose="ready", face="up", mouth="open"), "DANTE": dict(pose="ready", face="down")})
        img = world(c)
        ps, _ = pos("16", g)
        acts = team("16", g, c, ball=False, over=over)
        acts = [(x, z, sp, (.6 * lift if (x, z) == ps["LEO"] else .15 * lift if (x, z) == ps["DANTE"] else Y), h)
                for x, z, sp, Y, h in acts]
        bx, bz, by = ball16(g)
        acts.append((bx, bz, "ball", by, 0))
        draw_actors(img, c, acts)
        if g >= 1.7:
            flash(.5 * (1 - (g - 1.7) / .05))
        return img
    c = cam16(g)
    img = world(c)
    goals(img, c, False)
    acts = team("16", g, c, ball=holding, over=over)
    if not holding:
        bx, bz, by = ball16(g)
        acts.append((bx, bz, "ball", by, 0, spin(ball16, 1.7, g, c) if g > 1.75 else None) if g > 1.75 else (bx, bz, "ball", by, 0))
    draw_actors(img, c, acts)
    goals(img, c, True)
    bx, bz, by = ball16(min(g, 3.5))
    x, y = c.p(bx, bz)
    return zcam(img, 1.25, x, y - 60)


# ------------------------------------------------------------------ scene 17 · #3 finds the space
def s17(u, T):
    clock("5'  0–1")
    end = T - .9
    g = min(3.2, u * 3.2 / end)
    img, c = F.shot17(g)
    ps, _ = pos("17", g)
    (xl, yl), (xd, yd) = c.p(*ps["LEO"]), c.p(*ps["DANTE"])
    x3, y3 = c.p(*ps["N3"])
    p = ez((g - 1.4) / .9)                              # YOU's look pans to #3
    z = lerp(1.3, 1.45, p)
    x, y = lerp((xl + xd) / 2, x3 - 20, p), lerp((yl + yd) / 2, y3 - 40, p)
    if u > end:                                         # the open palm, close
        v = ez((u - end) / .4)
        z, x, y = lerp(z, 1.9, v), lerp(x, x3 + 10, v), lerp(y, y3 - 70, v)
    return zcam(img, z, x, y)


# ------------------------------------------------------------------ scene 18 · the vote + end card
CV = SCam(0.6, 1.0, 3.2, 200, f=800)     # horizon raised: the hero stays above the comment box


def vote_cards(im, k1, k2):
    d = ImageDraw.Draw(im)
    for i, (n, t1, plus, minus, col, k) in enumerate((("1", "LONG TO LEO", "+ YOUR BEST PASS", "− DANTE IS WAITING", G_, k1),
                                                      ("2", "SHORT TO #3", "+ HE'S FREE", "− NOBODY KNOWS HIS FIRST TOUCH", Y_, k2))):
        if k <= .02:
            continue
        y = 884 + i * 104 + int(60 * (1 - min(1, k)))           # everything ends above y 1085 (TikTok's own UI below)
        d.rounded_rectangle([40, y, 680, y + 94], 16, fill=NAVY, outline=col, width=5)
        d.ellipse([58, y + 15, 122, y + 79], fill=col, outline=OL, width=4)
        d.text((90, y + 47), n, font=font(900, 38), fill=OL, anchor="mm")
        d.text((140, y + 22), t1, font=font(900, 30), fill=col, anchor="lm")
        d.text((140, y + 52), plus, font=font(800, 20), fill=W_, anchor="lm")
        d.text((140, y + 75), minus, font=font(800, 20), fill=(240, 150, 150), anchor="lm")


def comment_box(im, text, cursor):
    d = ImageDraw.Draw(im)
    Y = -90                                                         # moved up with the cards
    d.rounded_rectangle([60, 880 + Y, 660, 960 + Y], 36, fill=(250, 250, 252), outline=OL, width=4)
    d.text((100, 920 + Y), "Add comment…" if not text else text, font=font(800, 30), fill=(150, 150, 160) if not text else OL, anchor="lm")
    if cursor and text:
        w = d.textlength(text, font=font(800, 30))
        d.rectangle([104 + w, 902 + Y, 108 + w, 938 + Y], fill=OL)
    d.ellipse([590, 892 + Y, 646, 948 + Y], fill=(234, 46, 72))
    d.polygon([(608, 908 + Y), (608, 932 + Y), (630, 920 + Y)], fill=W_)


def s18(u, T):
    vt = VOTE_T
    if u < vt:
        img, c = F.shot17(3.2, CV)
        img = E.dim(img, .35 * ez(u / .3))
        ps, _ = pos("17", 3.2)
        hand = (.33, 5.0, 1.38)
        lp = arc(hand, (ps["LEO"][0], ps["LEO"][1], .2), apex=2.6, n=40)
        p1 = ez((u - .25) / .6)
        if p1 > .05:
            pretty_arc(img, c, lp[:max(2, int(len(lp) * p1))], col=(120, 220, 140))
        a2 = WORDS[21][[w[0] for w in WORDS[21]].index("Or")][1] - S0[21]
        p2 = ez((u - a2) / .5)
        if p2 > .05:
            F.grass_line(img, c, [(lerp(.33, ps["N3"][0], i / 10 * p2), lerp(5.6, ps["N3"][1] - .4, i / 10 * p2), 0)
                                  for i in range(11)], (255, 214, 60), w=8)
        k1, k2 = spring(u - .3, 13, 7), spring(u - a2, 13, 7)
        ac = WORDS[21][[w[0] for w in WORDS[21]].index("Comment")][1] - S0[21]
        typed = ""
        if u > ac:
            seq = "1 or 2?"
            typed = seq[:int((u - ac) / .12)]
        ui(lambda im: vote_cards(im, k1, k2))
        ui(lambda im: comment_box(im, typed, int(u * 3) % 2 == 0))
        return img
    # end card: your vote decides EP. 19 · follow (Grandad's glove taps it) · the two options
    v = u - vt
    img = ep6.navy_bg().convert("RGBA")
    tap = .9
    after = v > tap
    lab = ("SUBSCRIBED" if after else "SUBSCRIBE") if PLATFORM == "youtube" else ("FOLLOWING" if after else "+ FOLLOW")

    def f(im):
        d = ImageDraw.Draw(im)
        d.text((360, 330), "YOUR VOTE DECIDES", font=font(800, 34), fill=W_, anchor="mm")
        d.text((360, 400), "EP. 19", font=font(900, max(8, int(80 * min(1.05, spring(v, 13, 7))))), fill=Y_, anchor="mm",
               stroke_width=6, stroke_fill=OL)
        d.text((360, 500), "SEE YOU IN PART 19", font=font(800, 30), fill=(200, 206, 230), anchor="mm")
        d.rounded_rectangle([200, 570, 520, 654], 20, fill=(60, 64, 90) if after else (234, 46, 72), outline=OL, width=4)
        d.text((360, 612), lab, font=font(800, 34), fill=W_, anchor="mm")
        gy = lerp(820, 640, ez(v / tap)) + (8 if abs(v - tap) < .12 else 0)
        glove_icon(d, 470, gy + 60, 7)
        for i, (txt, col) in enumerate((("1  LONG TO LEO", G_), ("2  SHORT TO #3", Y_))):
            y = 790 + i * 92
            d.rounded_rectangle([130, y, 590, y + 72], 36, fill=NAVY, outline=col, width=5)
            d.text((360, y + 36), txt, font=font(900, 32), fill=col, anchor="mm")
        d.text((360, 1000), "VOTE IN THE COMMENTS 👇".replace(" 👇", ""), font=font(800, 30), fill=W_, anchor="mm")
    ui(f)
    return img


# ------------------------------------------------------------------ timeline
# (fn, storyboard seconds, [(voice line, offset in the scene)], clockless/UI scene)
SC = [
    (s01, 2.2, [(0, .08)]),
    (s02, 3.4, [(1, .12), (2, 2.85)]),
    (s03, 2.6, [(3, .3)]),
    (s04, 3.3, [(4, .15)]),
    (s05, 0.0, [(5, .1)]),
    (s06, 3.4, [(6, .1)]),
    (s07, 4.6, [(7, 1.05)]),
    (s08, 4.0, [(8, .15)]),
    (s09, 3.2, [(9, .2)]),
    (s10, 3.6, [(10, .1)]),
    (s11, 1.5, [(11, .1)]),
    (s12, 4.0, [(12, .1)]),
    (s13, 4.0, [(13, .1), (14, 2.3)]),
    (s14, 4.6, [(15, .1)]),
    (s15, 0.0, [(16, .15), (17, None), (18, None)]),
    (s16, 3.6, [(19, .15)]),
    (s17, 0.0, [(20, .15)]),
    (s18, 0.0, [(21, .3), (22, None)]),
]
UI_FNS = {s06, s11}
NO_CLOCK = {s01, s02, s03, s04, s05, s06, s18}
GAP = .14                                               # silence between two lines inside a scene

PLACED, WORDS, S0, SPL = {}, {}, {}, {}
SCENES = []
t0 = 0.0
for si, (fn, base, lines) in enumerate(SC):
    off_end = 0.0
    spl = []
    for li, off in lines:
        st = off if off is not None else off_end + GAP
        if fn is s18 and li == 22:
            st = off_end + .55                          # the end card comes in, then "See you in part nineteen"
        a0 = VO[li]["span"][0]
        PLACED[li] = (t0 + st, t0 + st + vlen(li))
        WORDS[li] = [(w, t0 + st + (ws - a0) / TEMPO, t0 + st + (we - a0) / TEMPO) for w, ws, we in VO[li]["words"]]
        S0[li] = t0
        spl.append(st)
        off_end = st + vlen(li)
    extra = {s05: 2.4, s15: .3, s17: .75, s18: .85}.get(fn, .25)     # s05: the gloves + four looks after the line
    T = max(base, off_end + extra)
    if fn is s18:
        VOTE_T = PLACED[22][0] - t0 - .45
    SCENES.append((t0, T, fn))
    SPL[si + 1] = spl
    t0 += T
TOTAL = t0
# per-scene cut points derived from the voice
SPL[5] = [PLACED[5][1] - S0[5] - .1]                   # the screen holds until "HE JOINS THEM", then the gloves
_w8 = [w[0] for w in WORDS[8]]
SPL[8] = [WORDS[8][_w8.index("Eight")][1] - S0[8] - .1, WORDS[8][_w8.index("Short.")][2] - S0[8] + .1]
SPL[13] = [0, PLACED[14][0] - S0[13] - .15]


def scene_at(t):
    for i, (s0, T, fn) in enumerate(SCENES):
        if s0 <= t < s0 + T or i == len(SCENES) - 1:
            return i, fn, t - s0, T


# ------------------------------------------------------------------ captions: whole chunk shown, each word lights up when spoken
def caption_at(img, t):
    cur = None
    for li, (a, b) in PLACED.items():
        if a - .12 <= t < b + .35 and CAP[li][0]:
            cur = li
    if cur is None:
        return
    text, keys, kc = CAP[cur]
    chunks = [c.split() for c in text.split("/")]
    spoken = WORDS[cur]
    toks = [w for c in chunks for w in c]
    real = [w for w in toks if not (w.endswith(":") and w.isupper()) and w != "—"]
    times, j = {}, 0
    for k, w in enumerate(toks):
        if w in real and j < len(spoken) and len(real) == len(spoken):
            times[k] = spoken[j][1]; j += 1
        else:
            times[k] = spoken[min(j, len(spoken) - 1)][1] if len(real) == len(spoken) else None
    if len(real) != len(spoken):                        # fall back to an even spread over the line
        a, b = PLACED[cur]
        for k in range(len(toks)):
            times[k] = a + (b - a) * k / len(toks)
    k, ci, flat = 0, 0, []
    for i, c in enumerate(chunks):
        flat.append([(w, times[k + j]) for j, w in enumerate(c)])
        k += len(c)
    for i, c in enumerate(flat):
        if t >= c[0][1] - .06:
            ci = i
    ws = [(w, st, kc if w in keys else W_) for w, st in flat[ci]]
    caption(img, ws, t, size=56, wrap=640)


# ------------------------------------------------------------------ frames
def _render(t):
    i, fn, u, T = scene_at(t)
    E.UI.clear()
    E.VIEW[:] = [1.0, 360.0, 640.0]
    F.GAZE.clear()
    img = fn(u, T).convert("RGB")
    return i, fn, u, T, img


def _ui_layer(t):
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    for f in E.UI:
        f(lay)
    banner(lay, EP)
    caption_at(lay, t)
    return lay


def frame_hd(t):
    i, fn, u, T, img = _render(t)
    still = fn in UI_FNS or (fn is s18 and u >= VOTE_T)
    img = demo.post(ep6.grade(img), t, still)
    img = demo.push_hd(img, clamp(u / max(.1, T)), i, still=True)      # every shot moves its own camera already
    out = img.convert("RGBA")
    out.alpha_composite(_ui_layer(t).resize((1080, 1920), Image.LANCZOS))
    return out.convert("RGB")


def frame(t):
    i, fn, u, T, img = _render(t)
    img = demo.post(ep6.grade(img), t, fn in UI_FNS).convert("RGBA")
    img.alpha_composite(_ui_layer(t))
    return img.convert("RGB")


if __name__ == "__main__":
    for s0, T, fn in SCENES:
        print(f"{fn.__name__}  {s0:6.2f} -> {s0 + T:6.2f}  ({T:.2f} s)")
    for li, (a, b) in sorted(PLACED.items()):
        print("  line", li, round(a, 2), round(b, 2))
    print("TOTAL", round(TOTAL, 2))
    if len(sys.argv) > 1:
        out = sys.argv[1]
        os.makedirs(out, exist_ok=True)
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [s0 + T * .5 for s0, T, _ in SCENES]
        for t in ts:
            frame(t).save(os.path.join(out, f"t{t:06.2f}.png"))
