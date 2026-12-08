"""EP18 TEST STILLS (not the episode, not a render): one or two key frames per scene of STORYBOARD_v4.

  python3 frames18.py OUTDIR            -> f01..f23 PNG (720x1280) + EP18_test_stills_1/2.png contact sheets

Positions come from ep18/storyboard/positions.py (the same numbers as the top-down check).
The series engine (ep6 persp/style, EP17 helpers) is imported unchanged. The hero's animation is not touched:
YOU uses the existing person() poses only. New players: concepts A-D (#3, #8, #6, #17).
Storyboard world: pitch 40 x 25 m, our goal Z = 0, theirs Z = 40, X minus = left seen from our goal.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../concepts"), os.path.join(HERE, "../storyboard"), os.path.join(HERE, "../../ep17/src")]
import new_players as N
import positions as P
import ep17 as E
from ep17 import ui, stamp, plate, bars, zcam, you, leo, kai, dante, NAVY, W_, Y_, G_, R_
import ep6, demo
from persp import Cam, FOC, backdrop, pitch_persp, goal3d, sprite_at, ground_shadow, ball_at, arc, at, pretty_arc, dotted_path
from style import font, caption, banner, lerp, clamp, OL, FW, FH
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

EP = 18
PURPLE_T = (170, 90, 220)
LINE = (240, 244, 236)
OUT_EP15 = os.path.join(HERE, "../../ep15/out/EP15_TikTok.mp4")


# ------------------------------------------------------------------ camera in storyboard coordinates
class SCam(Cam):
    """camera at world (x0, z0), height camH, looking along +Z (up the pitch) or -Z (down=True, toward our goal)"""

    def __init__(self, x0, z0, camH, hor, down=False, f=FOC):
        super().__init__(-x0 if down else x0, camH, hor, f)
        self.z0, self.down = z0, down

    def tr(self, X, Z):
        return (-X, self.z0 - Z) if self.down else (X, Z - self.z0)

    def depth(self, Z):
        return self.tr(0, Z)[1]

    def p(self, X, Z, Y=0.0):
        xc, zc = self.tr(X, Z)
        return Cam.p(self, xc, zc, Y)

    def k(self, Z):
        return Cam.k(self, self.depth(Z))

    def flat(self):
        return Cam(self.camX, self.camH, self.hor, self.f)


def lines(img, c):
    d = ImageDraw.Draw(img)

    def L(X0, Z0, X1, Z1):
        n = 40
        pts = []
        for i in range(n + 1):
            X, Z = lerp(X0, X1, i / n), lerp(Z0, Z1, i / n)
            if c.depth(Z) > .5:
                pts.append(c.p(X, Z))
            elif len(pts) > 1:
                break
        if len(pts) > 1:
            d.line(pts, fill=LINE, width=max(2, int(.08 * c.k((Z0 + Z1) / 2))))
    for x in (-12.5, 12.5):
        L(x, 0, x, 40)
    for z in (0, 20, 40):
        L(-12.5, z, 12.5, z)
    for z0, z1 in ((0, 7), (40, 33)):
        L(-8, z0, -8, z1); L(8, z0, 8, z1); L(-8, z1, 8, z1)
    pts = [(3 * math.cos(a), 20 + 3 * math.sin(a)) for a in [i * math.tau / 48 for i in range(49)]]
    pts = [c.p(x, z) for x, z in pts if c.depth(z) > .5]
    if len(pts) > 1:
        d.line(pts, fill=LINE, width=max(2, int(.08 * c.k(20))))


def world(c):
    img = backdrop(c.hor, stadium=True).convert("RGBA")
    pitch_persp(img, c.flat(), None)
    lines(img, c)
    return img


def goals(img, c, near):
    """near=False: goals beyond the action (drawn before actors); near=True: goals between camera and action"""
    for Zg, back in ((40, True), (0, False)):
        dz = c.depth(Zg)
        if dz < 1.0:
            continue
        is_near = dz < 6
        if is_near == near:
            goal3d(img, c, Zg, back=back)


# ------------------------------------------------------------------ cast
SPR = {"YOU": you, "LEO": leo, "N3": N.new_A, "N8": N.new_B, "KAI": kai, "DANTE": dante, "N6": N.new_C, "N17": N.new_D}
GREEN = ("YOU", "LEO", "N3", "N8")


def sprite(name, c, face="auto", **kw):
    """face: world direction the player looks at: 'up' (+Z) / 'down' (-Z); default: his team's attack"""
    if face == "auto":
        face = "up" if name in GREEN else "down"
    view = "back" if (face == "up") != c.down else "front"
    kw.setdefault("view", view)
    if name in ("LEO", "DANTE"):
        kw.setdefault("gloves", False)
    if name in ("YOU", "KAI"):
        kw.setdefault("gloves", True)
    return SPR[name](**kw)


def pos(shot, t):
    s = next(s for s in P.SHOTS if s["id"] == shot)
    out = {p: P.at(path, t) for p, path in s["paths"].items()}
    B = s["ball"]
    b = B[0][1:3]
    for (t0, x0, z0, _), (t1, x1, z1, _) in zip(B, B[1:]):
        if t0 <= t <= t1:
            k = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            b = (lerp(x0, x1, k), lerp(z0, z1, k))
    if t > B[-1][0]:
        b = B[-1][1:3]
    return out, b


def speed(shot, name, t):
    s = next(s for s in P.SHOTS if s["id"] == shot)
    a, b = P.at(s["paths"][name], max(0, t - .1)), P.at(s["paths"][name], t + .1)
    return math.hypot(a[0] - b[0], a[1] - b[1]) / .2


def draw_actors(img, c, acts):
    """acts: (X, Z, sprite | 'ball', Y, h) sorted far -> near along the camera's view"""
    for X, Z, sp, Y, h in sorted(acts, key=lambda a: -c.depth(a[1])):
        if c.depth(Z) < .6:
            continue
        if sp == "ball":
            ball_at(img, c, X, Z, Y)
        elif sp.size != (24, 39):                 # rotated sprite (dive, lying): keep its proportions
            ground_shadow(img, c, X, Z, .6)
            E.put(img, c, sp, X, Z, Y + (.15 if sp.width > sp.height * 1.4 else .45), h)   # lying flat / diving
        else:
            ground_shadow(img, c, X, Z, .42)
            sprite_at(img, c, sp, X, Z, Y=Y, height_m=h)


def team(shot, t, c, over=None, ball_y=.11, skip=(), ball=True):
    """everyone at the storyboard position; over: name -> dict(sprite kwargs) or a ready sprite"""
    over = over or {}
    ps, b = pos(shot, t)
    bx = c.p(b[0], b[1])[0]
    acts = []
    for n, (x, z) in ps.items():
        if n in skip:
            continue
        o = over.get(n, {})
        if isinstance(o, Image.Image):
            sp = o
        else:
            o = dict(o)
            face = o.pop("face", "auto")
            v = speed(shot, n, t)
            o.setdefault("pose", "run" if v > 1.2 else "stand")
            o.setdefault("phase", t * 2.8 + hash(n) % 7 * .13)
            view = o.get("view") or ("back" if ((face if face != "auto" else ("up" if n in GREEN else "down")) == "up") != c.down else "front")
            if "look" not in o:
                dx = bx - c.p(x, z)[0]
                o["look"] = 0 if abs(dx) < 60 or view == "back" else (1 if dx > 0 else -1)
            sp = sprite(n, c, face, **o)
        acts.append((x, z, sp, 0, 1.6))
    if ball:
        acts.append((b[0], b[1], "ball", ball_y, 0))
    return acts


# ------------------------------------------------------------------ UI
def clock(txt):
    def f(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([500, 268, 700, 316], 12, fill=(10, 14, 32), outline=R_, width=3)
        d.text((600, 292), txt, font=font(800, 22), fill=W_, anchor="mm")
    ui(f)


def gloves_at(img, c, X, Z, Y, spin=0.0):
    """grandad's orange gloves in flight, a tied pair, sized like the sprites' gloves"""
    s = 1.6 * c.k(Z) / 31.0
    x, y = c.p(X, Z, Y)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    gw, gh, lw = 4 * s, 5 * s, max(2, int(s * .7))
    for ox in (-gw - s * .6, s * .6):
        d.rectangle([x + ox, y - gh / 2, x + ox + gw, y + gh / 2], fill=(246, 132, 30), outline=OL, width=lw)
        d.rectangle([x + ox, y + gh / 2 - 1.4 * s, x + ox + gw, y + gh / 2], fill=(250, 250, 250), outline=OL, width=lw)
    if spin:
        lay = lay.rotate(spin, center=(x, y), resample=Image.NEAREST)
    img.alpha_composite(lay)


def grass_line(img, c, pts, col, w=10, dash=False):
    d = ImageDraw.Draw(img)
    sp = [c.p(*p) for p in pts]
    if dash:
        for i in range(0, len(sp) - 1, 2):
            d.line([sp[i], sp[i + 1]], fill=col, width=w)
    else:
        d.line(sp, fill=OL, width=w + 6)
        d.line(sp, fill=col, width=w)


# ------------------------------------------------------------------ the stills
FR = []


def still(fid, scene, sec, text, keys=(), kc=Y_, uiscene=False, chunk=-1):
    def deco(fn):
        FR.append(dict(fid=fid, scene=scene, sec=sec, text=text, keys=set(keys), kc=kc, fn=fn, ui=uiscene, chunk=chunk))
        return fn
    return deco


@still("f01", 1, 0.25, "")
def f01():
    c = SCam(-8.6, 15.5, 1.3, 560, down=True, f=1800)
    img = world(c)
    k = .55
    gx, gz, gy = lerp(-7.6, -9.4, k), lerp(9.5, 6.2, k), 1.25 + .7 * math.sin(k * math.pi)
    acts = [(-9.6, 6, sprite("YOU", c, "up", gloves=False, pose="catch", mouth="open", look=0), 0, 1.6),
            (-7.4, 9.6, sprite("LEO", c, "down", pose="fistL", phase=1.0, look=0), 0, 1.6)]
    draw_actors(img, c, acts)
    gloves_at(img, c, gx, gz, gy, spin=25)
    stamp("YOU SAID: TRUST WAS WORTH IT.", Y_, 1.0, 330, 34, rot=-3)
    return img


def big_gloves(img, cx, cy, s):
    """close-up: YOU's two hands holding grandad's orange gloves (a worn palm, white cuffs)"""
    O, OR, ORD, WEAR, CUF, SK, SKD = OL, (246, 132, 30), (206, 98, 20), (178, 84, 26), (246, 246, 246), (240, 196, 160), (214, 162, 128)
    G = ["..OOOOOOO...",
         ".OaaaaaaaO..",
         "OaaaaaaaaaO.",
         "OaaawwaaaaOO",
         "OaawwwaaaaOa",
         "OaaawaaaaaOa",
         "OaaaaaaaaaOO",
         "OddddddddO..",
         "OccccccccO..",
         "OccccccccO..",
         "OOOOOOOOOO..",
         ".OssssssO...",
         ".OssssssO...",
         ".OOOOOOOO..."]
    col = {"O": O, "a": OR, "d": ORD, "w": WEAR, "c": CUF, "s": SK}
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        x0 = cx + (-13 * s if side < 0 else 1 * s)
        for y, row in enumerate(G):
            r = row if side < 0 else row[::-1]
            for x, ch in enumerate(r):
                if ch in col:
                    d.rectangle([x0 + x * s, cy - 7 * s + y * s, x0 + (x + 1) * s - 1, cy - 7 * s + (y + 1) * s - 1], fill=col[ch])


@still("f02", 2, 2.9, "THE GLOVES YOU GAVE HIM. / BACK.")
def f02():
    img = backdrop(700, stadium=True).convert("RGBA").filter(ImageFilter.GaussianBlur(6))
    big_gloves(img, 360, 900, 25)
    E.bars()
    return img


@still("f03", 2, 3.5, "(insert from EP15, half-time)")
def f03():
    src = Image.open(os.path.join(HERE, "../out/tests/frames18/ep15_gloves_src.png")).convert("RGB").resize((FW, FH), Image.LANCZOS)
    img = Image.new("RGBA", (FW, FH), (8, 8, 14, 255))
    ins = src.crop((40, 478, 680, 870))
    ins = ImageEnhance.Color(ins).enhance(.6)
    ins = ImageEnhance.Brightness(ins).enhance(.8)
    w, h = ins.size
    d = ImageDraw.Draw(img)
    d.rectangle([360 - w // 2 - 10, 640 - h // 2 - 10, 360 + w // 2 + 10, 640 + h // 2 + 10], fill=(240, 240, 240))
    img.paste(ins, (360 - w // 2, 640 - h // 2))
    ui(lambda im: ImageDraw.Draw(im).text((360, 640 + h // 2 + 40), "EP. 15 · HALF-TIME", font=font(800, 24), fill=(200, 200, 210), anchor="mm"))
    return img


@still("f04", 2, 4.9, "")
def f04():
    c = SCam(-11, 13, 1.4, 600, down=True)
    img = world(c).filter(ImageFilter.GaussianBlur(5))
    ep6.face_closeup(img, you(gloves=True, mouth="smile"), 34, 360, 1500)
    E.bars()
    return img


@still("f05", 3, 7.6, 'LEO: "YOUR GOAL, KEEPER."', keys=("GOAL,", "KEEPER.\""), kc=G_)
def f05():
    c = SCam(-9.9, 1.0, 1.5, 470, f=1100)
    img = world(c)
    acts = [(-10.8, 6, sprite("YOU", c, "up", pose="stand"), 0, 1.6),
            (-7.6, 12.0, sprite("LEO", c, "up", pose="run", phase=.3, look=-1, mouth="open"), 0, 1.6)]
    draw_actors(img, c, acts)
    return img


MASK = Image.open(os.path.join(HERE, "../../ep10/src/assets/mask_ep9.png")).convert("RGBA")


@still("f06", 4, 11.5, "NEW STAGE. / FOUR AGAINST FOUR.", keys=("FOUR",))
def f06():
    c = SCam(-9.7, 9.5, 2.4, 800, f=1000)
    img = world(c)
    d = ImageDraw.Draw(img)
    # the screen above the stand
    d.rectangle([60, 300, 660, 760], fill=(18, 18, 24), outline=OL, width=8)
    d.rectangle([60, 760, 80, 790], fill=OL); d.rectangle([640, 760, 660, 790], fill=OL)
    m = MASK.resize((int(MASK.width * 1.25), int(MASK.height * 1.25)), Image.NEAREST)
    img.alpha_composite(m, (360 - m.width // 2, 530 - m.height // 2))
    # tunnel on the left touchline, the four new players walking out
    tx, ty = c.p(-13.2, 20)
    d.rectangle([tx - 110, ty - 120, tx + 10, ty + 4], fill=(14, 14, 20), outline=OL, width=5)
    acts = [(-12.4, 19.0, sprite("N3", c, "up", pose="stand", look=0), 0, 1.6),
            (-10.6, 19.6, sprite("N8", c, "up", pose="stand", look=0), 0, 1.6),
            (-8.8, 20.6, sprite("N6", c, "up", pose="stand", look=0), 0, 1.6),
            (-7.0, 21.4, sprite("N17", c, "up", pose="stand", look=0), 0, 1.6)]
    draw_actors(img, c, acts)
    return img


@still("f07", 5, 14.3, "THE WINNERS CHOOSE / ONE OF THE LOSERS. / HE JOINS THEM.", keys=("WINNERS", "LOSERS."), kc=R_)
def f07():
    c = SCam(-9.2, 17.0, 1.5, 520, f=1300)
    img = world(c)
    acts = [(-10.0, 21.5, sprite("DANTE", c, "up", pose="fistR", phase=1.0), 0, 1.6),
            (-8.6, 25.5, sprite("KAI", c, "down", gloves=False, pose="catch", mouth="flat"), 0, 1.6)]
    draw_actors(img, c, acts)
    gloves_at(img, c, -9.0, 24.6, 1.45, spin=-20)
    return img


@still("f08", 5, 16.0, "(four looks: Dante · Kai · #8 · #3)")
def f08():
    img = Image.new("RGBA", (FW, FH), (10, 12, 26, 255))
    looks = [("DANTE", dante(gloves=False, look=1, mouth="flat"), "angry", "LOOKS AT LEO"),
             ("KAI", kai(gloves=True, look=-1, mouth="flat"), None, "LOOKS AT YOU"),
             ("#8", N.new_B(look=1, mouth="flat"), "angry", "LOOKS AT #6"),
             ("#3", N.new_A(look=0, mouth="flat"), None, "LOOKS AT THE PITCH")]
    for i, (nm, sp, br, lab) in enumerate(looks):
        tile = backdrop(700, stadium=True).convert("RGBA").filter(ImageFilter.GaussianBlur(5)).resize((FW, FH))
        ep6.face_closeup(tile, sp, 30, 360, 1480, brows=br)
        tile = tile.crop((0, 380, FW, 1480)).resize((350, 535))
        x, y = 6 + (i % 2) * 358, 100 + (i // 2) * 545
        img.paste(tile, (x, y))

        def f(im, x=x, y=y, lab=lab):
            ImageDraw.Draw(im).text((x + 175, y + 505), lab, font=font(800, 24), fill=W_, anchor="mm", stroke_width=3, stroke_fill=OL)
        ui(f)
    return img


def topdown(img, arrows=False, show=None):
    """series top-down (the only place arrows are allowed); show: positions dict"""
    d = ImageDraw.Draw(img)
    X0, Y0, Wd, Hd = 130, 380, 460, 736
    for i in range(10):
        d.rectangle([X0, Y0 + i * Hd / 10, X0 + Wd, Y0 + (i + 1) * Hd / 10], fill=(48, 150, 72) if i % 2 else (42, 138, 66))
    d.rectangle([X0, Y0, X0 + Wd, Y0 + Hd], outline=W_, width=4)
    d.line([(X0, Y0 + Hd / 2), (X0 + Wd, Y0 + Hd / 2)], fill=W_, width=3)
    d.ellipse([X0 + Wd / 2 - 60, Y0 + Hd / 2 - 60, X0 + Wd / 2 + 60, Y0 + Hd / 2 + 60], outline=W_, width=3)
    Pt = lambda x, z: (X0 + Wd / 2 + x * Wd / 25, Y0 + Hd - z * Hd / 40)
    for zg, za in ((0, 7), (40, 33)):
        a, b = Pt(-8, za), Pt(8, zg)
        d.rectangle([a[0], min(a[1], b[1]), b[0], max(a[1], b[1])], outline=W_, width=3)
        g0, g1 = Pt(-2.5, zg), Pt(2.5, zg)
        d.rectangle([g0[0], g0[1] - 7, g1[0], g1[1] + 7], fill=W_)
    return Pt


NUM = {"YOU": "0", "N3": "3", "N8": "8", "LEO": "9", "KAI": "1", "DANTE": "11", "N6": "6", "N17": "17"}


def discs(img, Pt, ps, ball=None, hi=()):
    d = ImageDraw.Draw(img)
    for n, (x, z) in ps.items():
        X, Y = Pt(x, z)
        col = (40, 168, 74) if n in GREEN else (130, 70, 200)
        if n in ("YOU", "KAI"):
            col = (252, 140, 27)
        r = 24 if n not in hi else 28
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=col, outline=Y_ if n in hi else OL, width=5)
        d.text((X, Y), NUM[n], font=font(800, 20), fill=OL if n in ("YOU", "KAI") else W_, anchor="mm")
    if ball:
        X, Y = Pt(*ball)
        d.ellipse([X - 9, Y - 9, X + 9, Y + 9], fill=W_, outline=OL, width=3)


@still("f09", 6, 18.5, "TWO NEW FACES ON EACH SIDE. / NOBODY KNOWS THEM. / NOT EVEN THEIR TEAMMATES.",
       keys=("NEW", "NOBODY", "NOT"), uiscene=True)
def f09():
    img = ep6.navy_bg().convert("RGBA")
    Pt = topdown(img)
    ps, b = pos("6", 0)
    discs(img, Pt, ps, b, hi=("N3", "N8", "N6", "N17"))
    return img


@still("f10", 7, 24.0, "THEY START FAST. / #17 SHOOTS EARLY. / YOU CATCH IT.", keys=("#17", "EARLY."), kc=R_, chunk=1)
def f10():
    c = SCam(-1.0, -6.0, 3.0, 380, f=950)
    img = world(c)
    goals(img, c, False)
    t = 3.62
    acts = team("7", t, c, over={"N17": dict(pose="kickL", phase=.8), "YOU": dict(pose="ready", face="up"),
                                 "N3": dict(pose="ready", face="up"), "N8": dict(face="down")}, ball_y=.5)
    draw_actors(img, c, acts)
    goals(img, c, True)
    clock("1'  0–0")
    return img


@still("f11", 8, 27.8, "LEO RUNS. JUST LIKE BEFORE. / #8 IS FREE. SHORT.", keys=("LEO", "#8", "FREE."), kc=G_)
def f11():
    c = SCam(-1.5, -3.0, 2.2, 400, f=900)
    img = world(c)
    t = 4.6
    acts = team("8", t, c, ball=False, over={"YOU": dict(pose="stand", face="up"), "N8": dict(pose="celebrate", face="down", mouth="open"),
                                 "DANTE": dict(pose="stand", face="down", look=0), "N3": dict(pose="stand", face="down")})
    draw_actors(img, c, acts)
    ball_in_hand(img, c, *pos("8", t)[0]["YOU"])
    clock("1'  0–0")
    return img


@still("f11b", 8, 28.6, "LEO RUNS. JUST LIKE BEFORE. / #8 IS FREE. SHORT.", keys=("#8", "FREE."), kc=G_)
def f11b():
    c = SCam(-0.6, -3.0, 5.5, 420, f=2400)
    img = world(c)
    acts = team("8", 4.6, c, over={"DANTE": dict(pose="stand", face="down", look=0, mouth="flat")}, ball=False,
                skip=("YOU", "N3", "N8"))
    draw_actors(img, c, acts)
    clock("1'  0–0")
    return img


@still("f12b", 9, 32.0, "YOU GO LONG. / DANTE ALREADY KNOWS.", keys=("DANTE", "KNOWS."), kc=R_)
def f12b():
    c = SCam(3.8, 19.5, .9, 600, f=1300)
    img = world(c)
    acts = [(3, 25, sprite("DANTE", c, "down", pose="catch", mouth="flat"), 0, 1.6), (3.0, 24.7, "ball", .72, 0),
            (6, 27, sprite("LEO", c, "up", pose="run", phase=.4, look=-1), 0, 1.6)]
    draw_actors(img, c, acts)
    clock("2'  0–0")
    return img


@still("f12", 9, 31.0, "YOU GO LONG. / DANTE ALREADY KNOWS.", keys=("DANTE", "KNOWS."), kc=R_)
def f12():
    c = SCam(1.3, -4.0, 2.2, 470, f=1500)
    img = world(c)
    t = 1.05
    ps, b = pos("9", t)
    k = (t - .5) / 1.3
    by = 1.0 + 5.0 * math.sin(k * math.pi) * (1 - .25 * k)
    acts = team("9", t, c, over={"YOU": dict(pose="kick", phase=.95), "DANTE": dict(pose="ready", face="down")}, ball_y=by)
    draw_actors(img, c, acts)
    clock("2'  0–0")
    return img


@still("f13", 10, 35.2, "ONLY #3 IS BACK. / HE CLOSES THE PASS. / DANTE GOES HIMSELF.", keys=("#3", "DANTE"), kc=R_)
def f13():
    c = SCam(1.5, 1.6, 1.1, 560, f=1100)
    img = world(c)
    goals(img, c, False)
    t = 2.55
    acts = team("10", t, c, over={"N3": dict(pose="ready", face="up", look=-1),
                                  "DANTE": dict(pose="run")}, skip=("KAI", "YOU"))
    draw_actors(img, c, acts)
    goals(img, c, True)
    clock("3'  0–0")
    return img


@still("f14", 11, 36.8, "#6 DOESN'T STOP.", keys=("#6", "STOP."), kc=R_, uiscene=True)
def f14():
    img = ep6.navy_bg().convert("RGBA")
    Pt = topdown(img)
    ps, b = pos("12", 0)
    d = ImageDraw.Draw(img)
    a, z = Pt(-2, 10), Pt(1.8, .4)
    d.line([a, z], fill=OL, width=12); d.line([a, z], fill=W_, width=6)
    run = [Pt(lerp(4, 3, i / 12), lerp(12, 4.3, i / 12)) for i in range(13)]
    for i in range(0, 12, 2):
        d.line([run[i], run[i + 1]], fill=(255, 214, 60), width=8)
    hx, hy = run[-1]
    d.polygon([(hx, hy + 18), (hx - 12, hy - 4), (hx + 12, hy - 4)], fill=(255, 214, 60))
    # #3's look at Dante: a thin cone
    s3 = Pt(*ps["N3"]); sd = Pt(*ps["DANTE"])
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon([s3, (sd[0] - 30, sd[1] - 20), (sd[0] + 20, sd[1] + 30)], fill=(250, 250, 250, 70))
    img.alpha_composite(lay)
    discs(img, Pt, ps, b, hi=("N6",))
    clock("3'  0–0")
    return img


@still("f15", 12, 38.6, "YOU SAVE IT… / #6 IS ALREADY THERE.", keys=("SAVE",), kc=G_, chunk=0)
def f15():
    c = SCam(2.2, -4.5, 1.3, 520, f=1100)
    img = world(c)
    goals(img, c, False)
    t = .55
    ps, b = pos("12", t)
    acts = team("12", t, c, over={"YOU": dict(pose="dive", face="up"), "N3": dict(pose="run", face="down"),
                                  "N6": dict(pose="run", face="down")}, ball_y=.45, skip=("KAI",))
    draw_actors(img, c, acts)
    goals(img, c, True)
    clock("3'  0–0")
    return img


@still("f16", 12, 40.0, "#6 IS ALREADY THERE.", keys=("#6", "THERE."), kc=R_)
def f16():
    c = SCam(2.0, 9.5, 1.2, 520, down=True, f=1100)
    img = world(c)
    goals(img, c, False)
    t = 1.42
    acts = team("12", t, c, over={"YOU": dict(pose="lying", face="up"), "N6": dict(pose="kickL", phase=.9, face="down")},
                ball_y=.25, skip=("KAI", "N3", "DANTE"))
    draw_actors(img, c, acts)
    clock("3'  0–0")
    return img


@still("f17", 13, 42.2, '#8: "I WAS FREE!"', keys=("FREE!\"",), kc=R_)
def f17():
    c = SCam(-3, 14, 1.4, 600, down=True)
    img = world(c).filter(ImageFilter.GaussianBlur(5))
    ep6.face_closeup(img, N.new_B(mouth="open", look=0), 34, 360, 1500, brows="angry")
    E.bars()
    clock("3'  0–1")
    return img


@still("f18", 14, 49.0, "LEO IS OPEN. / #8 DOESN'T SEE HIM.", keys=("LEO", "OPEN.", "DOESN'T"), kc=R_)
def f18():
    c = SCam(-2.5, 9.0, 8.0, 300)
    img = world(c)
    goals(img, c, False)
    t = 3.0
    acts = team("14", t, c, ball=False, over={"N8": dict(pose="kick", phase=.85), "LEO": dict(pose="run", mouth="open", look=1),
                                  "KAI": dict(pose="ready"), "N17": dict(pose="run", face="up"),
                                  "N6": dict(pose="run", face="down"), "DANTE": dict(pose="run", face="up")})
    draw_actors(img, c, acts)
    x8, z8 = pos("14", t)[0]["N8"]
    ball_at(img, c, x8 + .45, z8 + .1, .15)
    clock("5'  0–1")
    return zcam(img, 1.3, 330, 700)


@still("f19", 15, 53.0, 'KAI: "LEAVE #3. / THEY NEVER PASS TO HIM."', keys=("LEAVE", "#3."), kc=R_)
def f19():
    c = SCam(0, 30, 1.6, 560)
    img = world(c).filter(ImageFilter.GaussianBlur(4))
    ep6.face_closeup(img, kai(gloves=True, mouth="open"), 32, 360, 1500)
    E.bars()
    clock("5'  0–1")
    return img


@still("f20", 15, 56.0, '#6: "AND IF THEY DO?" / KAI: "THEN WE FIND OUT WHO HE IS."', keys=("WHO", "IS.\""), kc=Y_)
def f20():
    c = SCam(0.8, 27.0, 1.6, 520, f=1200)
    img = world(c)
    goals(img, c, False)
    acts = [(0, 38.5, sprite("KAI", c, "down", pose="catch", look=-1, mouth="open"), 0, 1.6),
            (-1.0, 34, sprite("N6", c, "up", pose="stand", look=1, mouth="open"), 0, 1.6)]
    draw_actors(img, c, acts)
    ball_at(img, c, 0, 38.2, .62)
    clock("5'  0–1")
    return zcam(img, 1.1, 360, 760)


@still("f21", 16, 58.8, "KAI GOES LONG. / LEO WINS IT.", keys=("LEO", "WINS"), kc=G_)
def f21():
    c = SCam(-0.2, 31.0, 4.5, 360, down=True, f=1400)
    img = world(c)
    t = 1.7
    ps, b = pos("16", t)
    acts = team("16", t, c, over={"LEO": dict(pose="ready", face="up", mouth="flat", look=0), "DANTE": dict(pose="ready", face="up", look=0)},
                ball_y=2.3)
    acts = [(x, z, sp, (.55 if (x, z) == ps["LEO"] else .15 if (x, z) == ps["DANTE"] else Y), h) for x, z, sp, Y, h in acts]
    draw_actors(img, c, acts)
    clock("5'  0–1")
    return zcam(img, 1.25, 360, 640)


def palm(sp):
    """#3's gesture (front view, his left arm = screen right): elbow out, forearm down and out, the open palm
    turned to the keeper. Same skin and outline colours as concept A; the sleeve is untouched."""
    out = sp.copy()
    a = out.load()
    SK, PALM, OLc, EDGE = (82, 52, 40, 255), (176, 124, 98, 255), (37, 25, 26, 255), (20, 50, 32, 255)
    for y in range(22, 29):
        for x in range(18, 24):
            a[x, y] = (0, 0, 0, 0)
    pix = {(18, 22): SK, (19, 22): SK, (20, 22): OLc,
           (18, 23): OLc, (19, 23): SK, (20, 23): SK, (21, 23): OLc,
           (19, 24): OLc, (20, 24): SK, (21, 24): SK, (22, 24): OLc,
           (19, 25): OLc, (20, 25): PALM, (21, 25): PALM, (22, 25): SK, (23, 25): OLc,
           (19, 26): SK, (20, 26): PALM, (21, 26): PALM, (22, 26): PALM, (23, 26): OLc,
           (19, 27): OLc, (20, 27): SK, (21, 27): OLc, (22, 27): SK, (23, 27): OLc,
           (20, 28): OLc, (22, 28): OLc}
    for k, v in pix.items():
        a[k] = v
    a[17, 22] = a[17, 23] = EDGE
    return out


def ball_in_hand(img, c, X, Z):
    """keeper seen from behind, holding the ball in his right hand by the hip (screen right): never arms behind the back"""
    s = 1.6 * c.k(Z) / 31.0
    x, y = c.p(X, Z)
    from persp import draw_ball
    r = max(6, .16 * c.k(Z))
    draw_ball(img, x + 8.2 * s, y - 11.5 * s, r / 6.5)


def s17_world(t=3.2, palm_on=True, cam=None):
    c = cam or SCam(1.0, 0.3, 2.0, 430, f=1100)
    img = world(c)
    n3 = palm(N.new_A(pose="stand", view="front", look=0)) if palm_on else dict(pose="stand", face="down")
    acts = team("17", t, c, ball=False, over={"YOU": dict(pose="stand", face="up"), "N3": n3,
                                  "DANTE": dict(pose="ready", face="down"), "N17": dict(pose="ready", face="up"),
                                  "N6": dict(pose="ready", face="down"), "N8": dict(face="down", pose="stand"),
                                  "LEO": dict(face="down", pose="stand")})
    draw_actors(img, c, acts)
    if c.depth(5) > .6:
        ball_in_hand(img, c, 0, 5)
    return img, c


@still("f22", 17, 63.0, "AND #3 HAS NOT TOUCHED THE BALL. / BUT HE FOUND THE SPACE.", keys=("#3", "SPACE."), kc=Y_)
def f22():
    img, c = s17_world(cam=SCam(1.4, 0.3, 2.0, 430, f=1300))
    clock("5'  0–1")
    return img


@still("f23", 17, 63.7, "YOU SEE HIM. / NOBODY ELSE DOES.", keys=("YOU", "HIM."), kc=Y_)
def f23():
    c = SCam(2.4, 8.6, 1.3, 520, f=1100)
    img = world(c)
    ps, b = pos("17", 3.2)
    acts = [(x, z, sprite(n, c, "down" if n != "N17" else "up", pose="ready"), 0, 1.6) for n, (x, z) in ps.items()
            if n in ("N6", "DANTE", "LEO", "KAI")]
    acts.append((2.0, 12.0, palm(N.new_A(pose="stand", view="front", look=0)), 0, 1.6))
    draw_actors(img, c, acts)
    clock("5'  0–1")
    return img


@still("f24", 18, 66.0, "LONG TO LEO AGAIN? / OR SHORT TO #3? / COMMENT 1 OR 2.", keys=("1", "2.", "LEO", "#3?"), kc=Y_)
def f24():
    img, c = s17_world()
    img = E.dim(img, .35)
    ps, b = pos("17", 3.2)
    lp = arc((0, 5.6, 1.2), (ps["LEO"][0], ps["LEO"][1], .2), apex=3.2, n=40)
    pretty_arc(img, c, lp, col=(120, 220, 140))
    grass_line(img, c, [(lerp(0, ps["N3"][0], i / 10), lerp(5.6, ps["N3"][1] - .4, i / 10), 0) for i in range(11)],
               (255, 214, 60), w=8)

    def cards(im):
        d = ImageDraw.Draw(im)
        for i, (n, t1, plus, minus, col) in enumerate((("1", "LONG TO LEO", "+ YOUR BEST PASS", "− DANTE IS WAITING", G_),
                                                       ("2", "SHORT TO #3", "+ HE'S FREE", "− NOBODY KNOWS HIS FIRST TOUCH", Y_))):
            y = 900 + i * 150
            d.rounded_rectangle([40, y, 680, y + 130], 18, fill=NAVY, outline=col, width=6)
            d.ellipse([60, y + 25, 140, y + 105], fill=col, outline=OL, width=4)
            d.text((100, y + 65), n, font=font(900, 44), fill=OL, anchor="mm")
            d.text((165, y + 32), t1, font=font(900, 34), fill=col, anchor="lm")
            d.text((165, y + 72), plus, font=font(800, 22), fill=W_, anchor="lm")
            d.text((165, y + 102), minus, font=font(800, 22), fill=(240, 150, 150), anchor="lm")
    ui(cards)
    return img


# ------------------------------------------------------------------ assemble
def render(fr):
    E.UI.clear(); E.VIEW[:] = [1.0, 360.0, 640.0]
    img = fr["fn"]().convert("RGB")
    img = demo.post(ep6.grade(img), fr["sec"], fr["ui"]).convert("RGBA")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for f in E.UI:
        f(lay)
    banner(lay, EP)
    if fr["text"] and not fr["text"].startswith("("):
        ws = []
        chunk = fr["text"].split(" / ")[fr["chunk"]]
        for w in chunk.split():
            ws.append((w, 0, fr["kc"] if w in fr["keys"] else W_))
        caption(lay, ws, 1.0, size=50, wrap=640)
    img.alpha_composite(lay)
    return img.convert("RGB")


def sheet(items, path, cols=4):
    PW, PH = 300, 533
    rows = (len(items) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (PW + 16) + 16, rows * (PH + 64) + 16), (24, 26, 36))
    d = ImageDraw.Draw(sh)
    for j, (fr, im) in enumerate(items):
        x, y = 16 + (j % cols) * (PW + 16), 16 + (j // cols) * (PH + 64)
        sh.paste(im.resize((PW, PH), Image.LANCZOS), (x, y))
        d.text((x, y + PH + 8), f"{fr['fid']} · scene {fr['scene']} · {fr['sec']:.1f} s", font=font(800, 20), fill=Y_)
        d.text((x, y + PH + 34), "TEST STILL — not the episode", font=font(600, 15), fill=(170, 176, 200))
    sh.save(path)
    return path


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    done = []
    for fr in FR:
        if only and fr["fid"] not in only:
            continue
        im = render(fr)
        im.save(os.path.join(out, f"{fr['fid']}_s{fr['scene']:02d}.png"))
        done.append((fr, im))
    if not only:
        print(sheet(done[:12], os.path.join(out, "EP18_test_stills_1.png")))
        print(sheet(done[12:], os.path.join(out, "EP18_test_stills_2.png")))
