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


GAZE = []          # (name, view, look, pose) of every sprite of the current still: the eye-contact audit


def back_hold(sp):
    """keeper seen from BEHIND, ball held in front of the chest with both hands (EP18 layer; style.person untouched).
    style.person draws 'catch' for the front view only: in the back view its gloves land across the back, which reads
    as arms crossed behind him. Here the elbows bend forward (short upper arms, forearms hidden by the body) and the
    right glove shows on the outer side of the ball, which is drawn BEHIND the sprite (see held_ball)."""
    out = sp.copy()
    a = out.load()
    for y in range(22, 29):
        for x in list(range(0, 7)) + list(range(17, 24)):
            if not (x == 6 and y < 26):
                a[x, y] = (0, 0, 0, 0)
    OLc, SK, GL, GLD, CUF, H = ((87, 71, 65, 255), (240, 196, 160, 255), (252, 140, 27, 255), (206, 98, 14, 255),
                                (250, 250, 250, 255), (20, 50, 32, 255))
    for x, col in ((3, OLc), (4, SK), (5, SK)):
        a[x, 22] = col
    a[4, 23] = a[5, 23] = OLc
    for y in range(22, 26):
        a[6, y] = H                                   # torso edges, no loose arm pixels left
        a[17, y] = H
    pix = {(18, 22): SK, (19, 22): SK, (20, 22): SK, (18, 23): OLc, (19, 23): OLc,
           (20, 23): OLc, (21, 22): OLc, (22, 22): OLc, (23, 22): OLc,       # forearm forward-out
           (21, 23): CUF, (22, 23): CUF, (23, 23): OLc,                     # cuff
           (21, 24): GL, (22, 24): GL, (23, 24): OLc,                       # glove on the ball's outer side
           (21, 25): GLD, (22, 25): GLD, (23, 25): OLc,
           (21, 26): OLc, (22, 26): OLc}
    for k, v in pix.items():
        a[k] = v
    return out


def hold_up(sp):
    """keeper seen from BEHIND with the ball raised in his right hand, ready to distribute (EP18 layer).
    The ball is part of the sprite, sitting on the glove: it can never float apart from the hand."""
    out = sp.copy()
    a = out.load()
    for y in range(15, 29):
        for x in range(18, 24):
            a[x, y] = (0, 0, 0, 0)
    G, I, H, E, C, M, O, V, L = ((23, 62, 37, 255), (40, 168, 74, 255), (20, 50, 32, 255), (240, 196, 160, 255),
                                 (87, 71, 65, 255), (91, 53, 22, 255), (252, 140, 27, 255), (206, 98, 14, 255),
                                 (250, 250, 250, 255))
    Z, R, K = (18, 14, 22, 255), (245, 245, 250, 255), (40, 40, 46, 255)
    for y in range(17, 29):
        if a[17, y][3] and a[17, y][:3] in ((252, 140, 27), (206, 98, 14), (91, 53, 22), (76, 40, 18), (225, 30, 40)):
            a[17, y] = (0, 0, 0, 0)                        # no glove scraps left by the hand that went up
    for y in range(17, 26):
        a[17, y] = H                                       # torso's right edge
    for y in range(15, 21):                                # sleeve: shoulder -> elbow, 3 px like the other arm
        a[18, y] = I
        a[19, y] = I
        a[20, y] = G
    a[18, 21] = a[19, 21] = G
    for y in range(11, 15):                                # forearm up
        a[18, y] = C
        a[19, y] = E
        a[20, y] = E
        a[21, y] = C
    for y in (8, 9, 10):                                   # glove under the ball, palm up
        a[17, y] = M
        a[22, y] = M
        for x in (18, 19, 20, 21):
            a[x, y] = O if y < 10 else V
    for x in (18, 19, 20, 21):
        a[x, 11] = L if x in (19, 20) else C
    ball = ["..ZZZ..", ".ZRRRZ.", ".ZRKRZ.", ".ZRRRZ.", "..ZZZ.."]   # 5 px = 0.21 m, the ball's real size
    for j, row in enumerate(ball):
        for i, ch in enumerate(row):
            if ch != ".":
                a[17 + i, 3 + j] = {"Z": Z, "R": R, "K": K}[ch]
    return out


def screen_dir(c, dirX):
    """+1 if a move along world +X goes screen-right for this camera"""
    return dirX * (-1 if c.down else 1)


def dive_sprite(name, c, face, dirX, **kw):
    """style 'dive' (arms over the head, body tilted 70 deg) turned toward the side he really dives to"""
    sp = sprite(name, c, face, pose="dive", **kw)          # style rotates it head-to-the-right
    return sp if screen_dir(c, dirX) > 0 else sp.transpose(Image.FLIP_LEFT_RIGHT)


def landed_sprite(name, c, face, dirX, **kw):
    """after a diving save: on the ground, BOTH arms still stretched out toward the ball he pushed away
    (style 'reach' turned 90 deg). Replaces 'lying', whose arms lie along the body and vanish."""
    sp = sprite(name, c, face, pose="reach", **kw)
    return sp.rotate(-90 if screen_dir(c, dirX) > 0 else 90, resample=Image.NEAREST, expand=True)


def sprite(name, c, face="auto", **kw):
    """face: world direction the player looks at: 'up' (+Z) / 'down' (-Z); default: his team's attack.
    pose 'hold' = keeper holding the ball in front of the chest: front view -> style 'catch', back view -> back_hold."""
    if face == "auto":
        face = "up" if name in GREEN else "down"
    view = "back" if (face == "up") != c.down else "front"
    kw.setdefault("view", view)
    if name in ("LEO", "DANTE"):
        kw.setdefault("gloves", False)
    if name in ("YOU", "KAI"):
        kw.setdefault("gloves", True)
    if kw.get("pose") == "catch" and kw["view"] == "back":
        raise ValueError(f"{name}: 'catch' seen from behind draws the hands behind the back; use pose='hold'")
    GAZE.append((name, kw["view"], kw.get("look", 0), kw.get("pose", "stand")))
    if kw.get("pose") == "hold_up":
        if kw["view"] != "back":
            raise ValueError("hold_up is drawn for the back view only")
        kw["pose"] = "stand"
        return hold_up(SPR[name](**kw))
    if kw.get("pose") == "hold":
        if kw["view"] == "back":
            kw["pose"] = "stand"
            return back_hold(SPR[name](**kw))
        kw["pose"] = "catch"
    return SPR[name](**kw)


def held_ball(c, X, Z, view):
    """the ball in the keeper's hands, in front of his chest: behind him (farther from the camera) when we see his
    back, peeking out at screen-right under the forearm; in front of him when we see his face"""
    away = 1 if not c.down else -1                      # +Z is away from an 'up' camera
    if view == "back":
        return (X + .37 * away, Z + .22 * away, "ball", .56, 0)
    return (X, Z - .22 * away, "ball", .92, 0)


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
    for a in sorted(acts, key=lambda a: -c.depth(a[1])):
        X, Z, sp, Y, h = a[:5]
        if c.depth(Z) < .6:
            continue
        if sp == "ball":
            if Y > .3:
                ground_shadow(img, c, X, Z, .12)          # a ball in the air keeps its shadow on the grass
            if len(a) > 5:                                # a rolling / flying ball: same place and size, turned
                k = c.k(Z)
                r = max(6, .16 * k)
                sx, sy = c.p(X, Z)
                from persp import shadow
                shadow(img, sx, sy, r * 2.2 / (1 + Y * .6), r * .6, 70)
                x, y = c.p(X, Z, Y)
                draw_ball_spin(img, x, y + r, r / 6.5, a[5])
            else:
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
            o.setdefault("phase", t * 2.8 + sum(map(ord, n)) % 7 * .13)   # deterministic (hash() is salted per run)
            view = o.get("view") or ("back" if ((face if face != "auto" else ("up" if n in GREEN else "down")) == "up") != c.down else "front")
            if "look" not in o:
                dx = bx - c.p(x, z)[0]
                o["look"] = 0 if abs(dx) < 60 or view == "back" else (1 if dx > 0 else -1)
            sp = sprite(n, c, face, **o)
            if o.get("pose") == "hold_up":
                ball = False                                  # the ball is in his raised hand, inside the sprite
            if o.get("pose") == "hold" and ball:
                acts.append(held_ball(c, x, z, view))
                ball = False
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


def still(fid, scene, sec, text, keys=(), kc=Y_, uiscene=False, chunk=-1, axis=None):
    """axis: name -> why a face toward the lens is right here (his target really is on the camera's axis)"""
    def deco(fn):
        FR.append(dict(fid=fid, scene=scene, sec=sec, text=text, keys=set(keys), kc=kc, fn=fn, ui=uiscene, chunk=chunk,
                       axis=axis or {}))
        return fn
    return deco


@still("f01", 1, 0.25, "")
def f01():
    c = SCam(-8.6, 15.5, 1.3, 560, down=True, f=1800)
    img = world(c)
    k = .55
    gx, gz, gy = lerp(-7.6, -9.4, k), lerp(9.5, 6.2, k), 1.25 + .7 * math.sin(k * math.pi)
    acts = [(-9.6, 6, sprite("YOU", c, "up", gloves=False, pose="catch", mouth="open",
                                     look=look_at(c, (-9.6, 6), (gx, gz))), 0, 1.6),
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
            (-8.6, 25.5, sprite("KAI", c, "down", gloves=False, pose="catch", mouth="flat",
                                          look=look_at(c, (-8.6, 25.5), (-10.0, 21.5))), 0, 1.6)]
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


@still("f10", 7, 24.0, "THEY START FAST. / #17 SHOOTS EARLY. / YOU CATCH IT.", keys=("#17", "EARLY."), kc=R_, chunk=1,
       axis={"N17": "shoots at our goal, which is where the camera stands"})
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


@still("f17", 13, 42.2, '#8: "I WAS FREE!"', keys=("FREE!\"",), kc=R_)
def f17():
    c = SCam(-3, 14, 1.4, 600, down=True)
    img = world(c).filter(ImageFilter.GaussianBlur(5))
    ep6.face_closeup(img, N.new_B(mouth="open", look=0), 34, 360, 1500, brows="angry")
    E.bars()
    clock("3'  0–1")
    return img


@still("f18", 14, 49.0, "LEO IS OPEN. / #8 DOESN'T SEE HIM.", keys=("LEO", "OPEN.", "DOESN'T"), kc=R_,
       axis={"KAI": "keeper in his goal, watches the ball coming his way", "N6": "far, chases toward the ball"})
def f18():
    img, c = shot14(2.55)                                      # #8 between touches, head down, Leo free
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


@still("f21", 16, 58.8, "KAI GOES LONG. / LEO WINS IT.", keys=("LEO", "WINS"), kc=G_,
       axis={"KAI": "far; watches his own long ball land", "N6": "far; runs toward the header"})
def f21():
    """behind Leo and Dante, looking up the pitch toward Kai: the long ball comes AT the viewer and at them, in front
    of their faces. Before: a down camera (front view) with the ball behind the camera -> both seemed to look at us."""
    c = SCam(-0.1, 13.5, 3.0, 430, f=1150)
    img = world(c)
    t = 1.62
    ps, b = pos("16", t)
    lx, lz = ps["LEO"]
    acts = team("16", t, c, ball=False, over={"LEO": dict(pose="ready", face="up", mouth="open"),
                                              "DANTE": dict(pose="ready", face="up")})
    acts = [(x, z, sp, (.55 if (x, z) == ps["LEO"] else .25 if (x, z) == ps["DANTE"] else Y), h) for x, z, sp, Y, h in acts]
    acts.append((lx + .15, lz + .55, "ball", 2.25, 0))     # dropping onto Leo's forehead, half a metre in front of him
    draw_actors(img, c, acts)
    clock("5'  0–1")
    return img


def look_at(c, src, dst):
    """front-view head turn from the screen positions: -1 screen-left, +1 screen-right (back view: 0)"""
    dx = c.p(*dst)[0] - c.p(*src)[0]
    return 0 if abs(dx) < 25 else (1 if dx > 0 else -1)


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


# ------------------------------------------------------------------ soft touch and a ball that rolls (EP18 layer)
def touch_sprite(name, c, face, leg, k, run_phase, **kw):
    """a dribbling touch, not a shot: the upper body keeps running (arms of 'run'), only the legs come from the
    engine's kick, and only through a short arc around the vertical (phase .40 -> .62 instead of .25 -> .95).
    k: 0 = foot arriving .. .5 = contact .. 1 = foot leaving."""
    top = sprite(name, c, face, pose="run", phase=run_phase, **kw)
    low = sprite(name, c, face, pose=leg, phase=lerp(.40, .62, k), **kw)
    out = top.copy()
    out.paste((0, 0, 0, 0), (0, 26, out.width, out.height))
    out.alpha_composite(low.crop((0, 26, low.width, low.height)), (0, 26))
    return out


_PHI = (1 + 5 ** .5) / 2
ICO = [(a, b, c_) for a, b, c_ in ((0, 1, _PHI), (0, -1, _PHI), (0, 1, -_PHI), (0, -1, -_PHI),
                                    (1, _PHI, 0), (-1, _PHI, 0), (1, -_PHI, 0), (-1, -_PHI, 0),
                                    (_PHI, 0, 1), (-_PHI, 0, 1), (_PHI, 0, -1), (-_PHI, 0, -1))]
ICO = [tuple(v / math.sqrt(1 + _PHI ** 2) for v in p) for p in ICO]   # the 12 black pentagons of a football
SPIN_RATE = .5          # stylised: half the true rolling rate, so 12 fps does not strobe (trajectory untouched)


def _rot(axis, th):
    x, y, z = axis
    n = math.sqrt(x * x + y * y + z * z) or 1
    x, y, z = x / n, y / n, z / n
    cs, sn, C = math.cos(th), math.sin(th), 1 - math.cos(th)
    return ((cs + x * x * C, x * y * C - z * sn, x * z * C + y * sn),
            (y * x * C + z * sn, cs + y * y * C, y * z * C - x * sn),
            (z * x * C - y * sn, z * y * C + x * sn, cs + z * z * C))


def draw_ball_spin(img, cx, by, size, M):
    """draw_ball of the engine (same outline, white, highlight, size) with its patches as real points on a sphere
    turned by the rotation M (camera space: x right, y down, z toward the viewer)"""
    r = size * 6.5
    S = 4
    n = int(r * 2 + 12)
    lay = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cc = n * S / 2
    R_ = r * S
    d.ellipse([cc - R_ - 3 * S, cc - R_ - 3 * S, cc + R_ + 3 * S, cc + R_ + 3 * S], fill=OL)
    d.ellipse([cc - R_, cc - R_, cc + R_, cc + R_], fill=(250, 250, 250))
    for v in ICO:
        w = [sum(M[i][j] * v[j] for j in range(3)) for i in range(3)]
        if w[2] < -.15:
            continue                                     # on the far side of the ball
        rad = R_ * .27 * (.35 + .65 * max(0, w[2]))      # foreshortened toward the rim
        d.regular_polygon((cc + w[0] * R_ * .95, cc + w[1] * R_ * .95, max(S, rad)), 5,
                          rotation=math.degrees(math.atan2(w[1], w[0])), fill=(50, 50, 60))
    d.ellipse([cc - R_ * 0.6, cc - R_ * 0.7, cc - R_ * 0.25, cc - R_ * 0.4], fill=(255, 255, 255))
    mask = Image.new("L", lay.size, 0)
    ImageDraw.Draw(mask).ellipse([cc - R_ - 3 * S, cc - R_ - 3 * S, cc + R_ + 3 * S, cc + R_ + 3 * S], fill=255)
    lay.putalpha(Image.composite(lay.split()[3], Image.new("L", lay.size, 0), mask))
    lay = lay.resize((n, n), Image.LANCZOS)
    img.alpha_composite(lay, (int(cx - n / 2), int(by - n / 2 - r)))


def spin(ballfn, t0, t, c, dt=.02):
    """rotation of a ball that has travelled ballfn(t0..t) = (x, z, y): rolling angle = path length / radius,
    axis = up x velocity (camera space). Purely visual: the path is read, never changed."""
    L, prev = 0.0, ballfn(t0)
    tt = t0
    while tt < t - 1e-9:
        tt = min(t, tt + dt)
        cur = ballfn(tt)
        L += math.dist(prev, cur)
        prev = cur
    a, b = ballfn(max(t0, t - .04)), ballfn(t)
    vx, vz = b[0] - a[0], b[1] - a[1]
    if math.hypot(vx, vz) < 1e-6:
        vx, vz = 0.0, 1.0
    s, away = screen_dir(c, 1), (1 if not c.down else -1)
    vxc, vzc = s * vx, -away * vz                         # camera space, z toward the viewer
    return _rot((-vzc, 0, vxc), SPIN_RATE * L / .11)


# ------------------------------------------------------------------ dribbling: separate touches, the ball runs ahead
def _path(shot, who):
    return next(x for x in P.SHOTS if x["id"] == shot)["paths"][who]


def _dir(path, t, t0, t1):
    a, b = P.at(path, max(t0, t - .06)), P.at(path, min(t1, t + .06))
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz)
    return (dx / n, dz / n) if n > 1e-6 else (0.0, -1.0)


def dribble(shot, who, t, t0, t1, c, touch=.5, lead=.3):
    """ball of a player who dribbles from t0 to t1 along his storyboard path.
    Each touch (every ~`touch` s, the interval fitted to the run) kicks the ball from his foot to the point his
    foot will reach at the next touch. The ball leaves fast and slows on the grass (ease-out), so between touches it
    rolls up to ~0.6 m ahead of him and he catches up; its speed and direction come from his own movement, so
    turns and accelerations carry over. Returns (x, z, u): u = 0 at a touch .. 1 just before the next one."""
    path = _path(shot, who)
    n = max(1, round((t1 - t0) / touch))
    dt = (t1 - t0) / n
    sgn = screen_dir(c, 1)

    def foot(tt):
        """in front of the striking (screen-right) foot. When he runs away from the camera the ball ahead of him
        would hide behind his body, so it stays wider, on the outside of that foot (as with an outside-foot dribble)."""
        x, z = P.at(path, tt)
        d = _dir(path, tt, t0, t1)
        away = c.depth(z + d[1]) > c.depth(z)
        side = (.32 if away else .14) * sgn
        return x + lead * d[0] + side * abs(d[1]), z + lead * d[1]
    k = min(n - 1, max(0, int((t - t0) / dt)))
    ta = t0 + k * dt
    u = min(1.0, max(0.0, (t - ta) / dt))
    # leaves the foot at ~2x his speed, the grass slows it to ~0.45x before he reaches it: never stops, never flies
    e = .45 * u + .55 * (1 - (1 - u) ** 3)
    (ax, az), (bx, bz) = foot(ta), foot(ta + dt)
    return lerp(ax, bx, e), lerp(az, bz, e), u


def dribble_actor(name, c, face, u, leg, **kw):
    """the dribbler's sprite: a soft touch around contact (u > .82 arriving, u < .18 leaving), running between"""
    if u > .82:
        return touch_sprite(name, c, face, leg, (u - .82) / .36, u, **kw)
    if u < .18:
        return touch_sprite(name, c, face, leg, .5 + u / .36, u, **kw)
    return sprite(name, c, face, pose="run", phase=u, **kw)


# ------------------------------------------------------------------ scene shots: ONE function per shot, t = game time
# Every still, strip and test clip of a scene is drawn by the same function, so neighbouring frames cannot disagree.

def _seg(keys, t):
    """piecewise-linear value over [(t, v), ...]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return lerp(v0, v1, 0 if t1 == t0 else (t - t0) / (t1 - t0))
    return keys[-1][1]


CAM8 = dict(z0=-1.0, camH=2.0, hor=420, f=900)                 # over YOU's right shoulder, the pitch goes up


def cam8(t):
    """scene 8: longer lens behind YOU's right shoulder: his raised ball at the left edge, Dante in the middle,
    Leo's run on the right, Kai's goal at the top = the direction of attack"""
    return SCam(1.0, -.8, 1.9, 430, f=1100)


CAM8B = SCam(-5.0, 0.0, 1.8, 470, f=1200)                     # scene 8 cut: YOU's eyes on #8, short and free
CAM9 = SCam(.9, -.5, 1.7, 450, f=900)                         # scene 9: behind YOU, the kick out of his hands


def shot8(t, c=None):
    """S8: YOU walks out with the ball raised (it is his), Leo runs behind #6 again, #8 comes short and waves,
    Dante walks back to the centre circle with his eyes on YOU. Both goals are on the pitch axis: ours behind the
    camera, Kai's at the top of the frame."""
    c = c or cam8(t)
    img = world(c)
    goals(img, c, False)
    ps, _ = pos("8", t)
    over = {"YOU": dict(pose="hold_up", face="up"),
            "N8": dict(pose="celebrate", face="down", mouth="open", look=look_at(c, ps["N8"], ps["YOU"])),
            "DANTE": dict(face="down", look=0 if t > 3.5 else look_at(c, ps["DANTE"], ps["LEO"])),
            "LEO": dict(face="up", pose="run"), "KAI": dict(pose="stand", face="down")}
    acts = team("8", t, c, over=over)
    draw_actors(img, c, acts)
    return img, c


def shot9(t, c=None):
    """S9: YOU drops the ball and kicks it out of his hands; the long ball flies 22 m toward Leo, and Dante, who
    stepped back before the kick, takes it on his chest."""
    c = c or CAM9
    img = world(c)
    goals(img, c, False)
    ps, _ = pos("9", t)
    yx, yz = ps["YOU"]
    if t < .3:
        you_o = dict(pose="hold", face="up")
    else:
        you_o = dict(pose="kick", face="up", phase=_seg([(.3, .2), (.5, .6), (.75, .95)], t))
    over = {"YOU": you_o, "DANTE": dict(face="down", pose="ready" if t > 1.45 else "run",
                                        look=look_at(c, ps["DANTE"], (yx, yz)) if t < 1.45 else 0),
            "LEO": dict(face="up", pose="run"), "KAI": dict(pose="stand", face="down")}
    acts = team("9", t, c, over=over, ball=t < .3)
    if t >= .3:
        if t < .5:                                             # dropped from the hands onto the foot
            acts.append((yx + .3, yz + .4, "ball", _seg([(.3, .95), (.5, .2)], t), 0))   # in front of the kicking (screen-right) foot
        else:
            k = min(1, (t - .5) / 1.3)
            dx, dz = ps["DANTE"]
            bx, bz = lerp(yx + .3, dx, k), lerp(yz + .4, dz - .25, k)
            by = lerp(.2, .8, k) + 8.0 * math.sin(math.pi * k)
            acts.append((bx, bz, "ball", by, 0))
    draw_actors(img, c, acts)
    return img, c


def shot9b(t=1.8):
    """S9 insert: low, in front of Dante: he kills YOU's long ball on his chest, arms wide (no hands!), while Leo
    arrives a step late behind him. Kai's goal behind them tells which way they attack."""
    c = SCam(3.6, 18.5, 1.3, 560, f=1100)
    img = world(c)
    goals(img, c, False)
    ps, _ = pos("9", t)
    dx, dz = ps["DANTE"]
    acts = team("9", t, c, ball=False, skip=("YOU", "N3", "N8"),
                over={"DANTE": dict(pose="ready", face="down", mouth="flat", look=0),
                      "LEO": dict(pose="run", face="up"), "KAI": dict(pose="stand", face="down")})
    acts.append((dx, dz - .3, "ball", .8, 0))                 # on his chest (sprite chest height), in front of him
    draw_actors(img, c, acts)
    return img, c


def ball10(t, c):
    bx, bz, _ = dribble("10", "DANTE", t, 0.0, 3.0, c)
    return bx, bz, .11


def shot10(t):
    """S10: low camera at our goal along the pitch axis. Dante dribbles at us (separate soft touches, the ball rolls
    ahead of him between them); #3 stands side-on in the lane Dante -> #6, arms wide, head turned to #6."""
    c = SCam(1.3, -1.0, 1.4, 620, f=1300)                    # longer lens: the three of them fill the frame
    img = world(c)
    ps, _ = pos("10", t)
    bx, bz, u = dribble("10", "DANTE", t, 0.0, 3.0, c)
    leg = "kickL" if c.p(bx, bz)[0] < c.p(*ps["DANTE"])[0] else "kick"     # the foot on the ball's side
    over = {"N3": dict(pose="ready", face="up", look=1), "DANTE": dribble_actor("DANTE", c, "down", u, leg),
            "N6": dict(pose="run", face="down", look=look_at(c, ps["N6"], ps["DANTE"]))}
    acts = team("10", t, c, over=over, skip=("KAI", "YOU"), ball=False)
    acts.append((bx, bz, "ball", .11, 0, spin(lambda tt: ball10(tt, c), 0.0, t, c)))
    draw_actors(img, c, acts)
    return img, c


def ball14(t, c):
    """S14 ball: Leo's pass (0.2-1.0), #8's dribble (1.0-2.85), set (2.85-3.0), the shot at Kai (3.0-3.8)"""
    ps, b = pos("14", t)
    if t < 1.0:
        return b[0], b[1], .11
    if t < 2.85:
        bx, bz, _ = dribble("14", "N8", t, 1.0, 2.85, c)
        return bx, bz, .11
    if t < 3.0:
        x8, z8 = ps["N8"]
        return x8 + .32 * screen_dir(c, 1), z8 + .38, .11
    k = min(1, (t - 3.0) / .8)
    return b[0], b[1], lerp(.11, 1.0, k) + 1.4 * math.sin(math.pi * k)


def shot14(t):
    """S14, high broadcast camera: Leo passes to #8 (1.0), #8 dribbles with his head down (1.0-2.85) while Leo runs
    free behind #17, then #8 shoots from 24 m straight at Kai (3.0 -> 3.8)."""
    c = SCam(-2.5, 9.0, 8.0, 300)
    img = world(c)
    goals(img, c, False)
    ps, b = pos("14", t)
    over = {"LEO": dict(pose="run", mouth="open", look=1), "KAI": dict(pose="catch" if t >= 3.75 else "ready"),
            "N17": dict(pose="run", face="up"), "N6": dict(pose="run", face="down"), "DANTE": dict(pose="run", face="up")}
    bx, bz, by = ball14(t, c)
    if t < 1.0:
        over["N8"] = dict(pose="run")
    elif t < 2.85:
        _, _, u = dribble("14", "N8", t, 1.0, 2.85, c)
        over["N8"] = dribble_actor("N8", c, "up", u, "kickL" if c.p(bx, bz)[0] < c.p(*ps["N8"])[0] else "kick")
    elif t < 3.0:
        over["N8"] = dict(pose="kick", phase=lerp(.25, .6, (t - 2.85) / .15))          # a real shot: full swing
    else:
        over["N8"] = dict(pose="kick", phase=lerp(.6, 1.0, min(1, (t - 3.0) / .2))) if t < 3.3 else dict(pose="stand")
    acts = team("14", t, c, ball=False, over=over)
    if t < 3.75:
        acts.append((bx, bz, "ball", by, 0, spin(lambda tt: ball14(tt, c), 0.0, t, c)))
    else:
        acts.append(held_ball(c, *ps["KAI"], "front"))
    draw_actors(img, c, acts)
    return img, c


def follow(fn, shot, who, z=2.2, dy=-60):
    """the same shot, pushed in on one player (for checking a dribble frame by frame)"""
    def g(t):
        img, c = fn(t)
        x, y = c.p(*pos(shot, t)[0][who])
        return zcam(img, z, x, y + dy), c
    return g


def cam12(t):
    """high behind the shooter (heads stay below the goal); it slides right with the ball to the rebound"""
    return SCam(_seg([(0, -.5), (.55, .3), (1.15, 2.0)], t), 15.0, 3.6, 380, down=True, f=950)


def ball12(t):
    _, b = pos("12", t)
    by = (_seg([(0, .11), (.55, .45)], t) if t < .55 else
          lerp(.45, .11, (t - .55) / .6) + .7 * math.sin(math.pi * (t - .55) / .6) if t < 1.15 else
          _seg([(1.15, .11), (1.6, .45)], t))
    return b[0], b[1], by


def shot12(t, c=None):
    """S12, one take behind Dante's shot: the shot (0) -> YOU's dive and fingertip save (.55) -> the parry rolls
    out to the right -> #6 arrives first (1.15) -> #6 into the empty corner (1.6) while YOU is still down,
    arms toward the ball he pushed out. Ball heights follow the same story."""
    c = c or cam12(t)
    img = world(c)
    goals(img, c, False)
    ps, b = pos("12", t)
    yx, yz = ps["YOU"]
    acts = team("12", t, c, ball=False, skip=("KAI", "YOU"),
                over={"DANTE": dict(face="down", pose="kick" if t < .3 else "run", phase=_seg([(0, .55), (.3, 1.0)], t)),
                      "N6": dict(face="down", pose="kickL" if 1.05 <= t < 1.35 else "run",
                                 phase=_seg([(1.05, .2), (1.2, .85), (1.35, 1.0)], t)),
                      "N3": dict(face="down", pose="run")})
    if t < .25:
        acts.append((yx, yz, sprite("YOU", c, "up", pose="ready", look=look_at(c, (yx, yz), b)), 0, 1.6))
    elif t < .75:
        lift = .45 * math.sin(math.pi * (t - .25) / .5)
        # the storyboard point is where his HANDS meet the ball; the stretched body lies 0.6 m back along the dive
        acts.append((yx - .6 * min(1, (t - .25) / .3), yz, dive_sprite("YOU", c, "up", 1), lift - .2, 1.6))
    else:
        acts.append((yx - .6, yz, landed_sprite("YOU", c, "up", 1), 0, 1.6))
    acts.append((*ball12(t)[:2], "ball", ball12(t)[2], 0, spin(ball12, 0.0, t, c)))
    draw_actors(img, c, acts)
    goals(img, c, True)
    return img, c


CAM17 = SCam(0.6, 2.3, 2.6, 370, f=900)                       # over YOU's right shoulder, as in scene 8


def shot17(t, c=CAM17):
    """S17: YOU holds the ball up (it is his, the green keeper); Dante sits on the long ball, #17 on #8, #6 in the
    centre. #3 walks out of the left edge into the empty space and, at the end, turns to YOU with an open palm."""
    img = world(c)
    goals(img, c, False)
    ps, b = pos("17", t)
    over = {"YOU": dict(pose="hold_up", face="up"), "DANTE": dict(pose="ready", face="down"),
            "N6": dict(pose="ready", face="down"), "N17": dict(face="down"), "N8": dict(face="up"),
            "LEO": dict(face="up"), "KAI": dict(pose="stand", face="down")}
    if t >= 3.0:
        lk = look_at(c, ps["N3"], ps["YOU"])
        n3 = palm(N.new_A(pose="stand", view="front", look=-lk or 1))
        over["N3"] = n3.transpose(Image.FLIP_LEFT_RIGHT) if lk < 0 else n3
    else:
        over["N3"] = dict(face="up")
    acts = team("17", t, c, over=over)
    draw_actors(img, c, acts)
    return img, c


# ------------------------------------------------------------------ the stills drawn from the shots
ON_YOU = "by the script he looks at YOU, who stands at the camera"


@still("f11", 8, 27.8, "LEO RUNS. JUST LIKE BEFORE. / #8 IS FREE. SHORT.", keys=("LEO",), kc=G_, chunk=0,
       axis={"DANTE": ON_YOU, "KAI": "his goal; watches the ball in YOU's hand"})
def f11():
    img, c = shot8(3.8)
    clock("1'  0–0")
    ps, _ = pos("8", 3.8)
    (xl, yl), (xd, yd) = c.p(*ps["LEO"]), c.p(*ps["DANTE"])
    return zcam(img, 1.6, (xl + xd) / 2 + 60, (yl + yd) / 2 - 40)   # Leo's run past #6, Dante, Kai's goal behind them


@still("f11b", 8, 28.6, "LEO RUNS. JUST LIKE BEFORE. / #8 IS FREE. SHORT.", keys=("#8", "FREE."), kc=G_, chunk=1,
       axis={"DANTE": ON_YOU, "KAI": "his goal; watches the ball in YOU's hand"})
def f11b():
    img, c = shot8(4.6, CAM8B)
    clock("1'  0–0")
    x, y = c.p(*pos("8", 4.6)[0]["N8"])
    return img


@still("f12", 9, 30.0, "YOU GO LONG. / DANTE ALREADY KNOWS.", keys=("LONG.",), kc=G_, chunk=0,
       axis={"KAI": "his goal; the long ball comes his way", "N6": "far; watches the kick",
             "N17": "far; watches the kick"})
def f12():
    img, c = shot9(.5)                                         # the contact: ball on the foot
    clock("2'  0–0")
    return img


@still("f12b", 9, 32.0, "YOU GO LONG. / DANTE ALREADY KNOWS.", keys=("DANTE", "KNOWS."), kc=R_, chunk=1,
       axis={"DANTE": "eyes on the ball at his chest; it comes from YOU, behind the camera",
             "KAI": "his goal; watches the ball", "N6": "watches the ball"})
def f12b():
    img, c = shot9b()
    clock("2'  0–0")
    return img


@still("f13", 10, 35.2, "ONLY #3 IS BACK. / HE CLOSES THE PASS. / DANTE GOES HIMSELF.", keys=("#3", "PASS."), kc=R_,
       chunk=1, axis={"DANTE": "runs with the ball straight at our goal = at the camera"})
def f13():
    img, c = shot10(2.55)
    clock("3'  0–0")
    return img


@still("f15", 12, 38.6, "YOU SAVE IT… / #6 IS ALREADY THERE.", keys=("SAVE",), kc=G_, chunk=0)
def f15():
    img, c = shot12(.55)
    clock("3'  0–0")
    x, y = c.p(1.2, .5)
    return zcam(img, 1.7, x, y - 40)                          # the save itself, big: hands on the ball


@still("f16", 12, 40.0, "#6 IS ALREADY THERE.", keys=("#6", "THERE."), kc=R_)
def f16():
    img, c = shot12(1.25)
    clock("3'  0–0")
    x, y = c.p(1.4, 2.4)
    return zcam(img, 1.3, x, y)                               # #6 hits the rebound, YOU still down                              # #6 on the rebound, YOU down, the empty corner


@still("f22", 17, 63.0, "AND #3 HAS NOT TOUCHED THE BALL. / BUT HE FOUND THE SPACE.", keys=("#3", "SPACE."), kc=Y_,
       axis={"KAI": "his goal; watches the ball in YOU's hand"})
def f22():
    img, c = shot17(2.6)
    clock("5'  0–1")
    return img


@still("f23", 17, 63.7, "YOU SEE HIM. / NOBODY ELSE DOES.", keys=("YOU", "HIM."), kc=Y_,
       axis={"KAI": "his goal; watches the ball in YOU's hand"})
def f23():
    img, c = shot17(3.2)
    x, y = c.p(*pos("17", 3.2)[0]["N3"])
    clock("5'  0–1")
    return zcam(img, 1.5, x - 40, y - 40)                     # YOU's look: push in on #3 and his open palm


@still("f24", 18, 66.0, "LONG TO LEO AGAIN? / OR SHORT TO #3? / COMMENT 1 OR 2.", keys=("1", "2.", "LEO", "#3?"), kc=Y_,
       axis={"KAI": "his goal; watches the ball in YOU's hand"})
def f24():
    img, c = shot17(3.2, SCam(0.6, 1.0, 3.2, 300, f=800))      # pulled back: the whole keeper, ball in hand, above the cards
    img = E.dim(img, .35)
    ps, b = pos("17", 3.2)
    hand = (.33, 5.0, 1.38)                                    # the ball in YOU's raised hand
    lp = arc(hand, (ps["LEO"][0], ps["LEO"][1], .2), apex=4.2, n=40)
    pretty_arc(img, c, lp, col=(120, 220, 140))
    grass_line(img, c, [(lerp(.33, ps["N3"][0], i / 10), lerp(5.6, ps["N3"][1] - .4, i / 10), 0) for i in range(11)],
               (255, 214, 60), w=8)

    def cards(im):
        d = ImageDraw.Draw(im)
        for i, (n, t1, plus, minus, col) in enumerate((("1", "LONG TO LEO", "+ YOUR BEST PASS", "− DANTE IS WAITING", G_),
                                                       ("2", "SHORT TO #3", "+ HE'S FREE", "− NOBODY KNOWS HIS FIRST TOUCH", Y_))):
            y = 1010 + i * 132
            d.rounded_rectangle([40, y, 680, y + 120], 18, fill=NAVY, outline=col, width=6)
            d.ellipse([60, y + 20, 140, y + 100], fill=col, outline=OL, width=4)
            d.text((100, y + 60), n, font=font(900, 44), fill=OL, anchor="mm")
            d.text((165, y + 28), t1, font=font(900, 34), fill=col, anchor="lm")
            d.text((165, y + 66), plus, font=font(800, 22), fill=W_, anchor="lm")
            d.text((165, y + 95), minus, font=font(800, 22), fill=(240, 150, 150), anchor="lm")
    ui(cards)
    return img


# ------------------------------------------------------------------ sequences: strips of stills and test clips
def shot7(t):
    """S7 end, behind our goal: #17's early shot, YOU catches it at his chest and keeps it there"""
    c = SCam(-1.0, -6.0, 3.0, 380, f=950)
    img = world(c)
    goals(img, c, False)
    ps, b = pos("7", t)
    pose = "ready" if t < 4.4 else "hold"
    acts = team("7", t, c, ball=pose == "hold", over={"YOU": dict(pose=pose, face="up"), "N3": dict(face="up"),
                                                      "N17": dict(pose="kickL", phase=.8) if 3.5 < t < 3.75 else {}})
    if pose != "hold":
        acts.append((b[0], b[1], "ball", _seg([(3.6, .2), (4.4, 1.0)], t), 0))
    draw_actors(img, c, acts)
    goals(img, c, True)
    return img, c


SEQ = {   # name: (shot, game times for the strip, clip span, clip speed)
    "s07_catch": (shot7, [3.6, 3.8, 4.0, 4.2, 4.4, 4.6], (3.4, 4.6), 1.0),
    "s08_choice": (shot8, [1.0, 2.0, 3.0, 3.8, 4.2, 4.6], (1.0, 5.0), 1.0),
    "s09_long": (shot9, [0.0, .4, .55, .9, 1.4, 1.8], (0.0, 1.8), 0.5),
    "s10_dante": (shot10, [0.5, 1.5, 2.2, 2.55, 2.8, 3.0], (0.0, 3.0), 1.0),
    "s10_dribble_close": (follow(shot10, "10", "DANTE", 2.2, -40), [1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6], (0.0, 3.0), 1.0),
    "s14_dribble": (follow(shot14, "14", "N8", 2.0, -30), [1.0, 1.15, 1.3, 1.45, 1.6, 1.75, 2.0, 2.85, 3.0], (0.0, 4.4), 1.0),
    "s12_save": (shot12, [0.0, .3, .55, .8, 1.15, 1.25, 1.6], (0.0, 1.6), 0.4),
    "s17_space": (shot17, [0.0, 1.0, 1.8, 2.4, 2.8, 3.2], (0.0, 3.2), 1.0),
}


def strip(name):
    fn, ts = SEQ[name][:2]
    tiles = []
    for t in ts:
        GAZE.clear()
        img = fn(t)[0].convert("RGB").resize((360, 640), Image.LANCZOS)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 360, 40], fill=(10, 14, 32))
        d.text((12, 20), f"{name}  t = {t:.2f} s", font=font(800, 20), fill=Y_, anchor="lm")
        tiles.append(img)
    sh = Image.new("RGB", (len(tiles) * 370 + 10, 700), (24, 26, 36))
    for i, tl in enumerate(tiles):
        sh.paste(tl, (10 + i * 370, 10))
    ImageDraw.Draw(sh).text((14, 676), f"{name}: sequence check, stills in game time (one shot function for every frame)",
                            font=font(800, 20), fill=W_, anchor="lm")
    return sh


def clip(name, path, fps=12):
    """silent TEST clip of one shot (540x960, label burned in): not the episode, no captions, no grade"""
    import subprocess
    import tempfile
    fn, _, (t0, t1), speed = SEQ[name]
    tmp = tempfile.mkdtemp()
    n = int((t1 - t0) / speed * fps) + 1
    for i in range(n):
        t = min(t1, t0 + i * speed / fps)
        GAZE.clear()
        img = fn(t)[0].convert("RGB").resize((540, 960), Image.LANCZOS)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 540, 36], fill=(10, 14, 32))
        d.text((10, 18), f"TEST CLIP {name}  t={t:.2f}s" + (f"  slow x{1 / speed:.1f}" if speed < 1 else ""),
               font=font(800, 18), fill=Y_, anchor="lm")
        img.save(os.path.join(tmp, f"{i:04d}.png"))
    for _ in range(fps // 2):                                  # hold the last frame half a second
        img.save(os.path.join(tmp, f"{n:04d}.png"))
        n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", path], check=True)
    return path


# ------------------------------------------------------------------ assemble
def render(fr):
    E.UI.clear(); E.VIEW[:] = [1.0, 360.0, 640.0]
    GAZE.clear()
    img = fr["fn"]().convert("RGB")
    fr["eye"] = [f"{n} ({p})" for n, v, lk, p in GAZE
                 if v == "front" and lk == 0 and p not in ("dive", "lying", "reach") and n not in fr["axis"]]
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
    FR.sort(key=lambda f: f["sec"])
    done = []
    for fr in FR:
        if only and fr["fid"] not in only:
            continue
        im = render(fr)
        im.save(os.path.join(out, f"{fr['fid']}_s{fr['scene']:02d}.png"))
        done.append((fr, im))
    for fr, _ in done:
        if fr.get("eye"):
            print("EYE-CONTACT CHECK", fr["fid"], fr["eye"])
    if not only:
        for f in os.listdir(out):
            if f.startswith("EP18_seq_"):
                os.remove(os.path.join(out, f))
        for k in SEQ:
            strip(k).save(os.path.join(out, f"EP18_seq_{k}.png"))
        if os.environ.get("CLIPS"):
            os.makedirs(os.path.join(out, "clips"), exist_ok=True)
            for k in SEQ:
                print(clip(k, os.path.join(out, "clips", f"EP18_test_{k}.mp4")))
        print(sheet(done[:13], os.path.join(out, "EP18_test_stills_1.png")))
        print(sheet(done[13:], os.path.join(out, "EP18_test_stills_2.png")))
