"""EP15 'Long Pass' (vote EP14: PASS).
EP14 engine + anime elimination-camp staging: field-vision freeze, eye glow, auras, impact frames, manga panels.
python3 ep15.py storyboard OUTDIR | frames OUTDIR t1,t2,...
"""
import sys, os, math, random, json
HERE15 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE15, "..", "..", "ep14", "src"))
import numpy as np
import style as _style
_style.FRONT_NUMBERS = False                      # user rule: shirt numbers on the back only
from ep14 import *
import ep14
from PIL import ImageChops, ImageOps

EP = 15
YLW, TEAL = (250, 206, 40), (60, 210, 190)
R_, G_, BLUE = (240, 80, 80), (110, 222, 120), (92, 196, 252)
GREEN_GLOW, RED_GLOW, GOLD_L = (90, 255, 140), (255, 70, 60), (255, 214, 80)
NAVY = (10, 16, 40)

# ------------------------------------------------------------------ script (planned timing; warped to the voice later)
LINES = [
    (0.0, 3.0, "YOU CHOSE / THE PASS. / FORTY METRES. / ONE KICK.", {"PASS.", "ONE"}, YLW),
    (3.0, 7.0, "TIME STOPS. / YOUR EYES / BURN GREEN. / EVERY PLAYER / IS A PIECE.", {"STOPS.", "GREEN."}, G_),
    (7.0, 10.6, "DANTE BLOCKS / THE SHORT BALL. / KAI GUARDS / HIS GOAL. / ONE LANE / IS OPEN.", {"BLOCKS", "GUARDS", "OPEN."}, YLW),
    (10.6, 11.8, "YOU HIT IT.", {"HIT"}, YLW),
    (11.8, 15.2, "OVER DANTE. / OVER THE / HALFWAY LINE. / FORTY METRES / IN THE RAIN.", {"OVER", "FORTY"}, YLW),
    (15.2, 17.8, "LEO KILLS IT / DEAD, MID-AIR. / KAI RUSHES OUT.", {"DEAD,", "MID-AIR.", "KAI"}, BLUE),
    (17.8, 21.0, "LEO CHIPS HIM. / GOAL! / ONE–ONE.", {"CHIPS", "GOAL!", "ONE–ONE."}, G_),
    (21.0, 24.8, "YOUR CARD: / SEVENTY-SEVEN… / EIGHTY-TWO. / LEO LOOKS BACK. / AND NODS.", {"EIGHTY-TWO.", "NODS."}, YLW),
    (24.8, 28.2, "HALF-TIME. / THE SWAP. / YOU GIVE LEO / YOUR GLOVES.", {"SWAP.", "GLOVES."}, BLUE),
    (28.2, 33.2, "THEN THE SCREEN / LIGHTS UP. / NEW RULE. / ONLY THE ONE WHO / SCORES THE WINNER / GOES THROUGH.", {"RULE.", "ONLY", "WINNER"}, R_),
    (33.2, 36.4, "SECOND HALF. / YOU'RE THE STRIKER. / DANTE MARKS YOU.", {"STRIKER.", "DANTE"}, YLW),
    (36.4, 40.2, "FIRST TOUCH… / HE KNOCKS YOU DOWN. / SECOND TOUCH… / DOWN AGAIN.", {"DOWN.", "AGAIN."}, R_),
    (40.2, 43.2, "AND LEO? / IN GOAL… / HE SAVES / EVERYTHING.", {"SAVES", "EVERYTHING."}, G_),
    (43.2, 46.6, "EIGHTY-NINTH MINUTE. / ONE–ONE. / A DRAW SENDS YOU / BOTH HOME.", {"EIGHTY-NINTH", "HOME."}, R_),
    (46.6, 50.2, "YOUR EYES / BURN AGAIN. / YOU SEE IT. / YOU SLIP PAST DANTE.", {"AGAIN.", "SLIP"}, G_),
    (50.2, 54.2, "ONLY KAI / IN FRONT. / AND TO YOUR LEFT… / LEO. HE LEFT HIS GOAL. / HE'S FREE.", {"KAI", "LEO.", "FREE."}, BLUE),
    (54.2, 58.4, "SHOOT, AND GO / THROUGH ALONE? / OR PASS, AND SEND / LEO THROUGH / INSTEAD OF YOU?", {"SHOOT,", "PASS,"}, YLW),
    (58.4, 61.0, "EGO OR TEAM? / COMMENT BELOW.", {"EGO", "TEAM?"}, YLW),
]
PLAN_END = 61.0
TOTAL = 64.0


# ================================================================== FX
def scaled(sp, s):
    return sp.resize((max(1, round(sp.width * s)), max(1, round(sp.height * s))), Image.NEAREST)


def _place(sp_s, x, by):
    return int(x - sp_s.width / 2), int(by - sp_s.height)


def vision_grade(img, k):
    """field vision: the world drains into a dark navy duotone (k 0..1)"""
    if k <= 0:
        return img
    a = np.asarray(img.convert("RGB"), np.float32)
    lum = (a @ np.array([.299, .587, .114], np.float32))[..., None] / 255
    duo = np.array(NAVY, np.float32) * (1 - lum) + np.array((70, 120, 200), np.float32) * lum * .75
    out = a * (1 - k) + duo * k
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def glow_mask(img, sp_s, pos, col, grow=7, blur=12, a=1.0):
    m = Image.new("L", img.size, 0)
    m.paste(sp_s.split()[3], pos)
    m = m.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
    lay = Image.new("RGBA", img.size, col + (0,))
    lay.putalpha(m.point(lambda v: int(min(255, v * 1.6 * a))))
    img.alpha_composite(lay)


def vis_player(img, sp, x, by, col, k=1.0, s=None):
    """a player as a glowing piece on the board: dark navy body, bright outline, soft glow"""
    s = s or sc(by) * k
    im = scaled(sp, s)
    pos = _place(im, x, by + 2 * s)
    glow_mask(img, im, pos, col, grow=9, blur=14, a=.8)
    al = im.split()[3]
    inner = Image.blend(Image.new("RGBA", im.size, (14, 22, 52, 255)), im, .3)
    inner.putalpha(al)
    edge = ImageChops.subtract(al.filter(ImageFilter.MaxFilter(5)), al)
    ol = Image.new("RGBA", im.size, col + (255,)); ol.putalpha(edge)
    big = Image.new("RGBA", (im.width + 8, im.height + 8), (0, 0, 0, 0))
    img.alpha_composite(inner, pos)
    m = Image.new("L", img.size, 0); m.paste(al.filter(ImageFilter.MaxFilter(5)), pos)
    lay = Image.new("RGBA", img.size, col + (0,)); lay.putalpha(ImageChops.subtract(m, Image.new("L", img.size, 0)))
    e = Image.new("L", img.size, 0); e.paste(edge, pos)
    lay.putalpha(e)
    img.alpha_composite(lay)


def aura(img, sp, s, x, by, col, t, strength=1.0, flames=26, seed=1):
    """anime aura: soft coloured glow around the silhouette + chunky pixel flames rising off it"""
    im = scaled(sp, s)
    pos = _place(im, x, by)
    glow_mask(img, im, pos, col, grow=13, blur=18, a=.9 * strength)
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(seed)
    px = max(4, int(s * 1.0))
    for _ in range(flames):
        fx = pos[0] + rr.uniform(.1, .9) * im.width
        ph = (t * rr.uniform(.9, 1.6) + rr.random()) % 1
        fy = pos[1] + im.height * rr.uniform(.2, .7) - ph * im.height * .65
        sz = px * rr.choice((1, 1, 2))
        al = int(230 * (1 - ph) * strength)
        c2 = tuple(min(255, int(v * 1.15 + 40)) for v in col)
        d.rectangle([fx, fy, fx + sz, fy + sz], fill=c2 + (al,))
    img.alpha_composite(im, pos)


def glow_eyes(sp, eye=(40, 160, 70), to=(170, 255, 180)):
    """recolour the hero's green eyes to a burning glow; returns (sprite, list of eye pixel coords)"""
    sp = sp.copy()
    px = sp.load()
    pts = []
    for yy in range(sp.height):
        for xx in range(sp.width):
            r, g, b, a = px[xx, yy]
            if a and (r, g, b) == eye:
                pts.append((xx, yy))
    out = []
    for (xx, yy) in pts:                                   # the eye is 1x2: light top + dark bottom pixel
        px[xx, yy] = to + (255,)
        if yy + 1 < sp.height and px[xx, yy + 1][3]:
            px[xx, yy + 1] = (90, 220, 120, 255)
        out.append((xx, yy + .5))                          # glow centre = middle of the whole eye
    return sp, out


def eye_closeup(img, t, s=34, cy=1150, burn=1.0):
    """the hero's face filling the frame, eyes burning green with a trail"""
    sp, pts = glow_eyes(face_of(hero, gloves=False))
    im = scaled(sp, s)
    x0, y0 = int(FW / 2 - im.width / 2), int(cy - im.height)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for (ex, ey) in pts:
        cx, cy_ = x0 + (ex + .5) * s, y0 + (ey + .5) * s
        for i in range(6):                                 # light trail streaming sideways
            r = s * (1.6 - i * .2)
            d.ellipse([cx - r - i * s * 1.2, cy_ - r * .6, cx + r - i * s * 1.2, cy_ + r * .6], fill=GREEN_GLOW + (int(120 * burn * (1 - i / 6)),))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(im, (x0, y0))
    glow_mask(img, Image.new("RGBA", (1, 1)), (0, 0), GREEN_GLOW, a=0)  # (no-op keeps the call shape)
    lay2 = Image.new("RGBA", img.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay2)
    for (ex, ey) in pts:
        cx, cy_ = x0 + (ex + .5) * s, y0 + (ey + .5) * s
        d2.ellipse([cx - s * 1.4, cy_ - s * 1.4, cx + s * 1.4, cy_ + s * 1.4], fill=GREEN_GLOW + (int(160 * burn),))
    img.alpha_composite(lay2.filter(ImageFilter.GaussianBlur(10)))
    return img


def impact_invert(img):
    g = ImageOps.grayscale(img.convert("RGB"))
    g = ImageOps.invert(g).point(lambda v: 255 if v > 140 else (0 if v < 70 else v))
    return g.convert("RGBA")


def panels(img_list, t, gap=14):
    """three diagonal manga panels (top / middle / bottom) with white gutters"""
    out = new((250, 250, 250))
    polys = [[(0, 0), (FW, 0), (FW, 330), (0, 470)],
             [(0, 470 + gap), (FW, 330 + gap), (FW, 820), (0, 940)],
             [(0, 940 + gap), (FW, 820 + gap), (FW, FH), (0, FH)]]
    for k, (pimg, poly) in enumerate(zip(img_list, polys)):
        sh = int(30 * (1 - ease_out(clamp(t * 5 - k * .6))))     # each panel slams in
        m = Image.new("L", (FW, FH), 0)
        ImageDraw.Draw(m).polygon([(x + (sh if k % 2 else -sh), y) for x, y in poly], fill=255)
        out.paste(pimg, (0, 0), m)
        ImageDraw.Draw(out).line(poly + [poly[0]], fill=OL, width=6)
    return out


def manga_speed(img, cx, cy, t, n=40, col=(255, 255, 255), a=170, seed=3):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(seed + int(t * 12))
    for _ in range(n):
        ang = rr.random() * math.tau
        r0, r1 = rr.uniform(220, 360), rr.uniform(700, 1100)
        w = rr.choice((3, 5, 8))
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=col + (a,), width=w)


def lane(img, pts, col, upto=1.0, w=10, glow=True):
    """glowing pass lane through screen points"""
    n = max(2, int(len(pts) * clamp(upto)))
    p = pts[:n]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line(p, fill=col + (230,), width=w * 3, joint="curve")
    if glow:
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    d2 = ImageDraw.Draw(img)
    d2.line(p, fill=OL, width=w + 6, joint="curve")
    d2.line(p, fill=col, width=w, joint="curve")
    return p[-1]


def red_x(img, x, y, r=26, k=1.0):
    if k <= 0:
        return
    r *= min(1.2, k)
    d = ImageDraw.Draw(img)
    for a, b in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
        d.line([a, b], fill=OL, width=16); d.line([a, b], fill=RED_GLOW, width=9)


def big_text(img, txt, y, col, k, size=110):
    if k <= .05:
        return
    d = ImageDraw.Draw(img)
    d.text((FW / 2, y), txt, font=font(800, max(10, int(size * min(k, 1.2)))), fill=col, anchor="mm", stroke_width=9, stroke_fill=OL)


def pill_top(img, text, col=YLW, y=250):
    d = ImageDraw.Draw(img)
    f = font(800, 28)
    w = d.textlength(text, font=f) + 60
    d.rounded_rectangle([FW / 2 - w / 2, y, FW / 2 + w / 2, y + 54], 14, fill=(14, 16, 30), outline=col, width=4)
    d.text((FW / 2, y + 27), text, font=f, fill=col, anchor="mm")


def bez(p0, p1, p2, n=40):
    return [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0],
             (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1]) for s in [i / (n - 1) for i in range(n)]]



# ================================================================== reference look (remi_sport examples) — overrides
NAVY_TOP, NAVY_BOT, CELL_A, CELL_B = (5, 8, 26), (25, 37, 90), (47, 58, 100), (49, 60, 102)
_NAV = {}


def checker(img, *a, **k):
    """navy UI background of the examples: dark top -> blue bottom, big soft checker cells, centre glow"""
    if "n" not in _NAV:
        bg = Image.new("RGB", (FW, FH))
        arr = np.zeros((FH, FW, 3), np.float32)
        t = np.linspace(0, 1, FH)[:, None, None]
        arr[:] = np.array(NAVY_TOP, np.float32) * (1 - t) + np.array(NAVY_BOT, np.float32) * t
        cs = 64
        yy, xx = np.mgrid[0:FH, 0:FW]
        cell = ((yy // cs + xx // cs) % 2 == 1)[..., None]
        arr = arr + cell * 9.0 * np.clip(t * 1.3, .25, 1)
        g = np.exp(-(((xx - FW / 2) / 420.0) ** 2 + ((yy - FH * .55) / 520.0) ** 2))[..., None]
        arr = arr + g * np.array((14, 22, 46), np.float32)
        _NAV["n"] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    img.paste(_NAV["n"], (0, 0))


def pfont(s):
    return ImageFont.truetype(os.path.join(HERE15, "..", "..", "ep10", "src", "fonts", "Silkscreen-700.ttf"), s)


def banner(img, ep):
    """small pixel-font series line like the examples: 'EP. 15 · FROM ZERO TO' white + 'LEGEND' gold"""
    d = ImageDraw.Draw(img)
    f = pfont(20)
    a, b = f"EP. {ep} · FROM ZERO TO ", "LEGEND"
    wa, wb = d.textlength(a, font=f), d.textlength(b, font=f)
    x = (FW - wa - wb) / 2
    d.text((x, 64), a, font=f, fill=(225, 228, 240), stroke_width=2, stroke_fill=OL)
    d.text((x + wa, 64), b, font=f, fill=(226, 190, 78), stroke_width=2, stroke_fill=OL)


SB_LOW = [False]


def scorebug(img, score="0–0", clock="12'", ht=False, col=None):
    """match info as a small dark pill with a yellow border, under the caption (never over a player)"""
    d = ImageDraw.Draw(img)
    y = 252 if not SB_LOW[0] else 316
    txt = f"S {score} D · " + ("HALF-TIME" if ht else clock.upper())
    f = font(800, 26)
    w = d.textlength(txt, font=f) + 56
    d.rounded_rectangle([FW / 2 - w / 2, y, FW / 2 + w / 2, y + 52], 12, fill=(12, 16, 32), outline=YLW, width=4)
    d.text((FW / 2, y + 26), txt, font=f, fill=C_W, anchor="mm")


def tag(img, x, y, text, col=YLW):
    """pixel-font label pill on the pitch (examples: 'GROSSE OCCASION', 'DEMARQUE')"""
    d = ImageDraw.Draw(img)
    f = pfont(18)
    w = d.textlength(text, font=f) + 22
    d.rounded_rectangle([x - w / 2, y - 16, x + w / 2, y + 16], 6, fill=(14, 18, 34), outline=col, width=3)
    d.text((x, y), text, font=f, fill=col, anchor="mm")


def ring(img, x, y, r, col, w=5, a=255):
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([x - r, y - r * .32, x + r, y + r * .32], outline=col + (a,), width=w)


_rain14 = rainfx


def rainfx(img, u, a=70, n=150, speed_=1500):
    _rain14(img, u, a * .45, int(n * .7), speed_)


# ================================================================== shared sets
LOOK_GY = 650                     # their goal, closer than EP14 so the box reads in perspective
LOOK_CX = FW / 2 + 90
HK = .74                           # over-the-shoulder player smaller, like the examples (play stays visible)
BALL0 = (405, 1238)               # ball on the grass at the hero's right foot (over-the-shoulder)
DANTE0 = (430, 900)
LEO0 = (150, 690)
KAI0 = (FW / 2 + 110, 690)


def lookup_set(u, vis=0.0, kick=None, rain_u=None):
    """over the keeper's shoulder (EP14 s15): Dante a few metres ahead, Leo far left, Kai off his line.
    vis > 0: field-vision rendering (navy world, glowing pieces)."""
    img = goal_bg(LOOK_CX, LOOK_GY, spot=False)
    rainfx(img, u if rain_u is None else rain_u, 50)
    if vis > 0:                                        # time stops: the world dims, players keep their colours
        img = Image.blend(img, Image.new("RGBA", img.size, (8, 12, 34, 255)), .45 * vis)
    leo_sp = leo(view="side", pose="run", phase=u * 3) if kick is not None else leo(pose="stand")
    dx = DANTE0[0] + (0 if vis > .5 else 30 * math.sin(u * 2.4))
    pieces = [(kai(pose="ready"), KAI0[0], KAI0[1], RED_GLOW), (leo_sp, LEO0[0], LEO0[1], GREEN_GLOW),
              (dante(pose="ready", mouth="flat"), dx, DANTE0[1], RED_GLOW)]
    for sp, x, y, col in pieces:
        if vis > .5:
            ring(img, x, y, 34 * sc(y) / 3, YLW if col == GREEN_GLOW else R_, w=4)
        P2(img, sp, x, y)
    if kick is None:
        ball2(img, *BALL0)
        hsp = hero(view="back", pose="stand", gloves=True)
    else:
        hsp = hero(view="back", pose="kick", phase=kick, gloves=True)
        if kick < .55:
            ball2(img, *BALL0)
    spr(img, hsp, sc(1262) * HK, 300, 1262)
    return img


def lookup_pts():
    """screen points for the lanes in the lookup set"""
    bx, by = BALL0[0], BALL0[1] - 10
    short = bez((bx, by), (440, 1060), (DANTE0[0], DANTE0[1] - 40))
    goal = bez((bx, by), (420, 900), (KAI0[0], KAI0[1] - 40))
    long_ = bez((bx, by), (250, 260), (LEO0[0] + 10, LEO0[1] - 60), 60)   # high arc: clearly over Dante's hands
    return short, goal, long_


# ================================================================== scenes  f(u, T) -> RGBA
def s01_hook(u, T):
    """frame 0 = the long-pass swing, aura on, gold lane already drawn; cut to the burning eyes; back to the swing"""
    if u < 1.05 or u >= 2.1:
        v = u if u < 1.05 else u - 2.1
        img = lookup_set(u, kick=lerp(.15, .35, clamp(v / 1.0)))
        _, _, long_ = lookup_pts()
        lane(img, long_, GOLD_L, upto=.35 + .65 * clamp(v / .9))
        hsp = hero(view="back", pose="kick", phase=lerp(.15, .35, clamp(v / 1.0)), gloves=True)
        aura(img, hsp, sc(1262) * HK, 300, 1262, (200, 255, 210), u, .45, flames=8, seed=11)
        img = cam(img, 1.06 + .05 * v, 300, 1050)
    else:
        img = new(NAVY); checker(img)
        img = eye_closeup(img, u)
        manga_speed(img, FW / 2, 900, u, n=36, col=GREEN_GLOW, a=150)
    pill_top(img, "YOU CHOSE: PASS", YLW)
    SB_LOW[0] = True
    scorebug(img, "0–1", "44'")
    SB_LOW[0] = False
    return img


def s02_vision(u, T):
    """time stops: the world drains into navy, every player becomes a glowing piece; rain hangs in the air"""
    k = clamp(u / .6)
    img = lookup_set(0.0, vis=k, rain_u=.31)
    if k < .5:
        img = cam(img, 1 + .02 * u, FW / 2, 800)
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(7)                              # hanging raindrops catch the light
    for _ in range(60):
        x, y = rr.uniform(0, FW), rr.uniform(300, FH)
        d.rectangle([x, y, x + 3, y + 9], fill=(170, 220, 255, int(160 * k)))
    if u > 1.2:                                         # a heartbeat ring around the hero
        ph = (u - 1.2) % .9
        glow_ring(img, 260, 1000, 60 + 400 * ph, .5 * (1 - ph / .9), GREEN_GLOW)
    return cam(img, 1 + .03 * u / T, 300, 1000)


def s03_lanes(u, T):
    """the board: the short ball is blocked by Dante, the shot by Kai — one gold lane opens to Leo"""
    img = lookup_set(0.0, vis=1.0, rain_u=.31)
    short, goal, long_ = lookup_pts()
    t1, t2, t3 = .2, T * .35, T * .62
    if u > t1:
        e = lane(img, short, (200, 60, 60), clamp((u - t1) / .4), w=8, glow=False)
        red_x(img, *e, k=spring(u - t1 - .4, 14, 7) if u > t1 + .4 else 0)
    if u > t2:
        e = lane(img, goal, (200, 60, 60), clamp((u - t2) / .4), w=8, glow=False)
        red_x(img, *e, k=spring(u - t2 - .4, 14, 7) if u > t2 + .4 else 0)
    if u > t3:
        lane(img, long_, GOLD_L, clamp((u - t3) / .6), w=12)
        if u > t3 + .6:
            tag(img, 330, 470, "OPEN", YLW)
    if u > t1 + .5:
        tag(img, 600, 1000, "BLOCKED", R_)
    return cam(img, 1 + .05 * u / T, 300, 900)


def s04_hit(u, T):
    """the strike in normal colour (no manga panels, no inverted/white frames): over the shoulder, boot through the
    ball, glow ring + impact lines at contact, short shake; camera eases back as the ball climbs the gold lane"""
    hit = .22
    kick = lerp(.35, .55, clamp(u / hit)) if u < hit else lerp(.55, .9, clamp((u - hit) / .5))
    img = lookup_set(u, kick=kick)
    _, _, long_ = lookup_pts()
    if u >= hit:
        v = clamp((u - hit) / (T - hit))
        upto = .05 + .35 * ease_out(v)
        lane(img, long_, GOLD_L, upto=upto, w=6)
        i = int(upto * (len(long_) - 1))
        bx, by = long_[i]
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(1, 6):
            j = max(0, i - 2 * k); qx, qy = long_[j]; r = 16 - 2 * k
            d.ellipse([qx - r, qy - r, qx + r, qy + r], fill=(255, 255, 255, 90 - 15 * k))
        draw_ball(img, bx, by, lerp(2.2, 1.6, v))
    if hit <= u < hit + .3:
        k = (u - hit) / .3
        glow_ring(img, BALL0[0], BALL0[1] - 12, 30 + 240 * k, 1 - k, (255, 255, 210))
        speed(img, BALL0[0], BALL0[1] - 12, n=16, a=int(150 * (1 - k)), r0=70, r1=260, seed=4)
    dx, dy = shake(u, hit, .15, 7)
    z = lerp(1.45, 1.0, ease_in_out(clamp((u - hit) / (T - hit)))) if u >= hit else 1.45
    img = cam(img, z, lerp(380, FW / 2, clamp((u - hit) / (T - hit))), lerp(1140, 800, clamp((u - hit) / (T - hit))), dx=dx, dy=dy)
    scorebug(img, "0–1", "44'")                         # after the camera: the bar never moves
    return img


def s05_flight(u, T):
    """over the shoulder the ball sails over Dante's jump; side tracking: it crosses the halfway line in the rain"""
    if u < 1.6:
        v = u / 1.6
        img = goal_bg(LOOK_CX, LOOK_GY, spot=False)
        P2(img, kai(pose="ready"), *KAI0)
        P2(img, leo(view="side", pose="run", phase=u * 3), LEO0[0] - 60 * v, LEO0[1] - 8 * v)
        jump = math.sin(clamp((v - .1) / .5) * math.pi) * 70
        P2(img, dante(pose="spread" if jump > 5 else "ready", mouth="open"), DANTE0[0], DANTE0[1] - jump)
        shadow(img, DANTE0[0], DANTE0[1], 80, 14, 60) if jump > 5 else None
        _, _, long_ = lookup_pts()
        upto = .4 + .6 * clamp(v)                      # carries on exactly where scene 4 left the ball
        i = int(upto * (len(long_) - 1))
        bx, by = long_[i]
        lane(img, long_, GOLD_L, upto=upto, w=6)
        d = ImageDraw.Draw(img, "RGBA")
        for k in range(1, 6):
            j = max(0, i - 2 * k); qx, qy = long_[j]; r = 16 - 2 * k
            d.ellipse([qx - r, qy - r, qx + r, qy + r], fill=(255, 255, 255, 90 - 15 * k))
        draw_ball(img, bx, by, lerp(1.6, 1.0, v))
        spr(img, hero(view="back", pose="kick", phase=.9, gloves=True), sc(1262) * HK, 300, 1262)
        rainfx(img, u, 60)
        img = cam(img, 1 + .05 * v, FW / 2, 800)
        scorebug(img, "0–1", "44'")                     # same bar as scene 4: the cut is invisible
        return img
    v = u - 1.6
    off = 400 + v * 1500
    img = stadium_pan(off)
    touch_lines(img, off, X0=2.0)
    bx = 360 + 40 * math.sin(v * 2)
    by = 520 + 90 * clamp(v / (T - 1.6))
    for i in range(6):                                  # trail
        draw_ball(img, bx - 60 * (i + 1), by - 6 * (i + 1), 1.8) if i == 0 else None
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(1, 7):
        d.ellipse([bx - 40 * i - 14, by - 4 * i - 10, bx - 40 * i + 14, by - 4 * i + 18], fill=(255, 255, 255, 120 - 16 * i))
    shadow(img, bx + 30, 1200, 60, 12, 70)
    draw_ball(img, bx, by, 2.2)
    speed(img, bx, by, n=18, a=90, r0=120, r1=500, seed=15)
    rainfx(img, u, 70, speed_=2600)
    scorebug(img, "0–1", "44'")
    return img


def s06_chest(u, T):
    """manga-panel framing with our sprite: Leo airborne kills the ball on his boot -> over Leo's shoulder: Kai sprints out"""
    if u < 1.5:
        """manga-panel framing with OUR sprite: Leo big and airborne, arm out, knee up — the ball dies on his boot"""
        hit, land = .5, 1.05
        S = 16
        if u < hit:
            ph = lerp(.55, .85, clamp(u / hit))
        else:
            ph = .85
        air = 70 * math.sin(clamp(u / land) * math.pi)            # jump: up, hang, down
        pose_ = "strikeF" if u < land else "stand"
        sp = leo(view="front", pose=pose_, phase=ph, mouth="open")
        lx, ground = FW / 2 + 20, 1210
        x0, y0 = lx - sp.width * S / 2, ground - sp.height * S - air
        foot = (x0 + 14.5 * S, y0 + 30 * S)                       # the raised boot (art px 14.5, 30)
        img = stadium_pan(900)
        img = Image.blend(img, new((10, 16, 44)), .35)
        R = 6.5 * 6.5
        shadow(img, lx, ground + 4, 170, 26, 90)
        if u < hit:                                               # ball drops from the sky, top-left
            w = clamp(u / hit) ** 1.5
            bx, by = lerp(-40, foot[0], w), lerp(-60, foot[1] - R + 8, w)
            d = ImageDraw.Draw(img, "RGBA")
            for i in range(1, 7):
                w2 = max(0., w - i * .045)
                qx, qy = lerp(-40, foot[0], w2), lerp(-60, foot[1] - R + 8, w2)
                d.ellipse([qx - R + i * 3, qy - R + i * 3, qx + R - i * 3, qy + R - i * 3], fill=(255, 255, 255, 110 - 15 * i))
            manga_speed(img, foot[0], foot[1], u, n=22, a=70)
        elif u < land:                                            # dead on the boot: one tiny pop, stays there
            v = u - hit
            bx = foot[0]
            by = foot[1] - R + 8 - 22 * math.sin(clamp(v / .3) * math.pi) * (v < .3)
        else:                                                     # he lands, the ball drops at his feet
            v = clamp((u - land) / .25)
            bx = foot[0] + 20 * v
            by = lerp(foot[1] - R + 8, ground + 30 - R, v * v)
        spr(img, sp, S, lx, ground - air)
        shadow(img, bx, ground + 30, 60, 12, 70) if u >= land else None
        draw_ball(img, bx, by + R, 6.5)
        if hit <= u < hit + .35:
            k = (u - hit) / .35
            glow_ring(img, bx, by, 40 + 260 * k, 1 - k, (255, 255, 210))
            dd = ImageDraw.Draw(img, "RGBA")
            for ang in (-160, -125, -55, -20, 200):               # little ink ticks round the contact
                a_ = math.radians(ang)
                dd.line([(bx + math.cos(a_) * 48, by + math.sin(a_) * 48), (bx + math.cos(a_) * 84, by + math.sin(a_) * 84)],
                        fill=(255, 255, 255, int(255 * (1 - k))), width=6)
        rainfx(img, u, 60)
        scorebug(img, "0–1", "44'")
        if hit <= u < hit + .05:
            img = flash(img, .55)
        dx, dy = shake(u, hit, .18, 8)
        return cam(img, 1.0 + .05 * u, FW / 2, 900, dx=dx, dy=dy)
    v = u - 1.5
    img = goal_bg(FW / 2, 640)
    ky = lerp(652, 820, ease(v / (T - 1.5)))
    P2(img, kai(pose="run", phase=u * 3.2, mouth="open"), FW / 2 + 20, ky)
    ball2(img, 410, 1238)
    spr(img, leo(view="back", pose="run", phase=u * 3), sc(1262) * HK, 320, 1262)
    rainfx(img, u, 60)
    scorebug(img, "0–1", "44'")
    return cam(img, 1 + .06 * v, FW / 2, 900)


def s07_chip(u, T):
    """over Leo's shoulder: Kai dives at his feet, the chip floats over him and drops into the net — 1-1"""
    gy = 640
    img = goal_bg(FW / 2, gy)
    kick, over, line, net = .55, 1.0, 1.45, 1.6
    kx0, ky0 = FW / 2 + 20, 820
    if u < kick:
        P2(img, kai(pose="run", phase=u * 3.2, mouth="open"), kx0, lerp(800, ky0, u / kick))
    else:                                               # low block dive toward the ball, lands on the grass
        f = clamp((u - kick) / .35)
        sp = kai(pose="reach", mouth="open").rotate(lerp(-30, -90, f), resample=Image.NEAREST, expand=True)
        spr(img, sp, sc(ky0), kx0 + 60 * f, ky0 + 10 * f)
    if u < kick:
        bx, bgy, z = 410, 1238, 0
    elif u < line:
        w = (u - kick) / (line - kick)
        bx, bgy = lerp(410, FW / 2 - 40, w), lerp(1238, gy + 6, w)
        z = 330 * math.sin(math.pi * w) * (1 - .25 * w)
    else:
        w = clamp((u - line) / (net - line))
        bx, bgy, z = FW / 2 - 40, gy - 10 * w, 0
    if u >= line:
        bul = 10 * math.exp(-(u - net) * 5) * abs(math.sin((u - net) * 18)) if u >= net else 0
        ball2(img, bx, bgy - bul, z)
        goal2(img, FW / 2, gy)
    else:
        ball2(img, bx, bgy, z)
    spr(img, leo(view="back", pose="kick" if u < kick + .4 else "celebrate", phase=clamp((u - kick + .3) / .4)), sc(1262) * HK, 320, 1262)
    rainfx(img, u, 60)
    scorebug(img, "1–1" if u >= net else "0–1", "44'")
    if net <= u < net + .1:
        img = flash(img, .4, (140, 255, 160))
    if u > net:
        big_text(img, "GOAL!", 520, G_, spring(u - net, 16, 6))
    dx, dy = shake(u, net, .3, 14)
    return cam(img, 1 + .04 * u / T, FW / 2, 900, dx=dx, dy=dy)


def s08_card(u, T):
    """rating card 77 -> 82 (ASSIST), then Leo's close-up: he looks back and nods"""
    if u < 2.0:
        img = new(); checker(img)
        k = spring(u, 14, 7)
        up = u > 1.0
        rating_card(img, FW / 2, lerp(1500, 700, clamp(k, 0, 1.1)), "YOU", 82 if up else 77,
                    GOLD if up else (170, 60, 60), face_of(hero, gloves=False), s=1.8, glow=GREEN_GLOW if up else None)
        if up:
            glow_ring(img, FW / 2, 700, 100 + 400 * (u - 1.0), .6 * clamp(1 - (u - 1.0)), GREEN_GLOW)
            plaque(img, 1080, "+5 · ASSIST", G_)
        return cam(img, 1 + .05 * u, FW / 2, 700)
    v = u - 2.0
    img = stadium()
    nod = 14 * math.sin(clamp((v - .5) / .5) * math.pi)
    sp = leo(mouth="flat", blink=(int(v * 3) % 7 == 0), look=-1 if v < .4 else 0)
    spr(img, sp, 16, FW / 2, 1320 + nod)
    rainfx(img, u, 60)
    scorebug(img, "1–1", "45'")
    return cam(img, 1 + .04 * v, FW / 2, 900)


def arm(d, side, reach, sleeve, skin, y, s=14):
    """a forearm from the frame edge (side -1 = from the left). returns the hand centre"""
    base = -40 if side < 0 else FW + 40
    hx = FW / 2 - side * (60 + 200 * (1 - reach))
    x0, x1 = sorted((base, hx))
    d.rectangle([x0, y - 3 * s, x1, y + 3 * s], fill=OL)
    d.rectangle([x0 + (0 if side < 0 else 4), y - 3 * s + 6, x1 - (4 if side < 0 else 0), y + 3 * s - 6], fill=skin)
    sx0, sx1 = (base, base + side * -1 * 0) if False else (x0, x0 + 6 * s) if side < 0 else (x1 - 6 * s, x1)
    d.rectangle([sx0, y - 3 * s - 4, sx1, y + 3 * s + 4], fill=OL)
    d.rectangle([sx0 + 4, y - 3 * s, sx1 - 4, y + 3 * s], fill=sleeve)
    d.rectangle([hx - 3 * s, y - 4 * s, hx + 3 * s, y + 3 * s], fill=OL)
    d.rectangle([hx - 3 * s + 5, y - 4 * s + 5, hx + 3 * s - 5, y + 3 * s - 5], fill=skin)
    return hx, y


def s09_swap(u, T):
    """half-time whistle on the scoreboard -> close-up of hands: your hand gives Leo the gloves, his hand takes them"""
    if u < 1.1:
        img = stadium().filter(ImageFilter.GaussianBlur(4))
        d = ImageDraw.Draw(img)
        k = spring(u, 15, 7)
        w, h = 560 * min(k, 1.1), 260 * min(k, 1.1)
        d.rounded_rectangle([FW / 2 - w / 2, 640 - h / 2, FW / 2 + w / 2, 640 + h / 2], 26, fill=(14, 16, 26), outline=YLW, width=6)
        if k > .7:
            d.text((FW / 2 - 130, 590), "S", font=font(800, 56), fill=(160, 160, 175), anchor="mm")
            d.text((FW / 2, 590), "1–1", font=font(800, 80), fill=C_W, anchor="mm")
            d.text((FW / 2 + 130, 590), "D", font=font(800, 56), fill=ORANGE, anchor="mm")
            d.rounded_rectangle([FW / 2 - 130, 650, FW / 2 + 130, 720], 14, fill=(200, 40, 50))
            d.text((FW / 2, 686), "HALF-TIME", font=font(800, 36), fill=C_W, anchor="mm")
        rainfx(img, u, 50)
        return cam(img, 1 + .08 * u, FW / 2, 640)
    v = (u - 1.1) / (T - 1.1)
    img = stadium().filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(img)
    give = clamp(v / .45)                              # your hand comes in holding the gloves
    take = .55                                         # Leo's hand closes on them
    yl, yr = 940, 980
    hl = arm(d, -1, give if v < take else lerp(1, .2, clamp((v - take) / .45)), (40, 168, 74), (240, 200, 160), yl)
    hr = arm(d, 1, clamp((v - .25) / .3) if v < take else lerp(1, .5, clamp((v - take) / .45)), (128, 128, 140), (190, 140, 100), yr)
    holder = hl if v < take else hr
    g = glove_sprite()
    paste(img, g, 9, holder[0] - 30, holder[1] + 70)
    paste(img, g, 9, holder[0] + 40, holder[1] + 80)
    if take <= v < take + .08:
        glow_ring(img, holder[0], holder[1], 40 + 600 * (v - take), .6, YLW)
    rainfx(img, u, 40)
    return cam(img, 1 + .05 * v, FW / 2, 900)


def s10_rule(u, T):
    """the director's screen: NEW RULE — only the scorer of the winner goes through; two faces turn to each other"""
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 500, 7, tint=True)
    k = spring(u - .3, 14, 7) if u > .3 else 0
    if k > .05:
        board(img, 70, 720, 580, 230, [("NEW RULE", 44, R_, 50), ("WINNER'S SCORER GOES THROUGH", 24, C_W, 120),
                                         ("THE OTHER GOES HOME", 24, YLW, 172)], border=(220, 50, 50))
    look = clamp((u - T * .6) / .3)
    paste(img, face_of(hero, gloves=False, look=1 if look > .5 else 0), 7, 190, 1250)
    paste(img, face_of(leo, look=-1 if look > .5 else 0), 7, 530, 1250)
    dx, dy = shake(u, .45, .25, 12)
    return cam(img, 1 + .04 * u / T, FW / 2, 700, dx=dx, dy=dy)


def s11_vs(u, T):
    """diagonal split: YOU (striker now, green aura) vs DANTE 84 'THE BULL' (red aura)"""
    img = new(); checker(img)
    red = new((120, 18, 22))
    m = Image.new("L", (FW, FH), 0); ImageDraw.Draw(m).polygon([(0, 760), (FW, 520), (FW, FH), (0, FH)], fill=255)
    img.paste(red, (0, 0), m)
    d = ImageDraw.Draw(img)
    k1 = spring(u, 14, 7); k2 = spring(u - .35, 14, 7) if u > .35 else 0
    x1 = lerp(-200, 220, clamp(k1, 0, 1.1)); x2 = lerp(FW + 200, 500, clamp(k2, 0, 1.1))
    aura(img, hero(gloves=False, mouth="flat"), 11, x1, 760, GREEN_GLOW, u, .6, flames=10, seed=3)
    if k2 > .05:
        aura(img, dante(mouth="smile"), 11, x2, 1240, (255, 120, 60), u, .6, flames=10, seed=5)
    d = ImageDraw.Draw(img)
    d.line([(0, 770), (FW, 530)], fill=C_W, width=12)
    d.text((470, 420), "YOU · ST", font=font(800, 44), fill=G_, anchor="mm", stroke_width=6, stroke_fill=OL)
    if k2 > .5:
        d.text((230, 1000), "DANTE 84", font=font(800, 48), fill=ORANGE, anchor="mm", stroke_width=6, stroke_fill=OL)
        d.text((230, 1060), "THE BULL", font=font(800, 30), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    scorebug(img, "1–1", "52'")
    dx, dy = shake(u, .5, .25, 10)
    return cam(img, 1 + .04 * u / T, FW / 2, 700, dx=dx, dy=dy)


def s12_duels(u, T):
    """two lost duels: side tracking shoulder charge from behind; over-the-shoulder block tackle head-on"""
    half = T / 2
    if u < half:
        off = 1200 + u * 700
        img = stadium_pan(off)
        touch_lines(img, off, X0=-8.0)
        hit = .9
        hx = 380
        if u < hit:
            tap = (u * 2.6) % 1
            P2(img, dante(view="side", pose="run", phase=u * 3.4, mouth="open"), lerp(60, 300, u / hit), 1150)
            P2(img, hero(view="side", pose="run", phase=u * 3.0, gloves=False), hx, 1190)
            ball2(img, hx + 70 + 40 * ease_out(clamp(tap / .6)), 1190)
        else:
            f = clamp((u - hit) / .3)
            P2(img, dante(view="side", pose="run", phase=u * 3.4), 300 + 80 * f, 1150)
            sp = hero(pose="hurt", gloves=False, mouth="open").rotate(lerp(0, -90, f), resample=Image.NEAREST, expand=True)
            spr(img, sp, sc(1190), hx + 70 * f, 1190 + 10 * f)
            ball2(img, hx + 110 + 260 * f, 1195)
        rainfx(img, u, 60)
        scorebug(img, "1–1", "58'")
        img = img if not (hit <= u < hit + .1) else flash(img, .4, (255, 50, 50))
        dx, dy = shake(u, hit, .25, 14)
        return cam(img, 1.0, dx=dx, dy=dy)
    v = u - half
    img = goal_bg(FW / 2, 620)
    P2(img, kai(pose="ready"), FW / 2 + 10, 632)
    hit = .8
    dy_ = lerp(900, 1110, ease(clamp(v / hit)))
    if v < hit:
        P2(img, dante(pose="run", phase=v * 3.4, mouth="open"), 430, dy_)
        ball2(img, 430, 1215)
        spr(img, hero(view="back", pose="stand", gloves=False), sc(1262) * HK, 320, 1262)
    else:
        f = clamp((v - hit) / .3)
        P2(img, dante(pose="ready", mouth="smile"), 430, 1110)
        ball2(img, 430 - 60 * f, 1215 - 160 * f)
        sp = hero(view="back", pose="stand", gloves=False).rotate(lerp(0, 70, f), resample=Image.NEAREST, expand=True)
        spr(img, sp, sc(1262) * HK, 250 - 40 * f, 1262 + 40 * f)
    rainfx(img, u, 60)
    scorebug(img, "1–1", "67'")
    if hit <= v < hit + .1:
        img = flash(img, .45, (255, 50, 50))
    dx, dy = shake(v, hit, .25, 16)
    return cam(img, 1 + .04 * v, FW / 2, 1000, dx=dx, dy=dy)


def s13_leo_saves(u, T):
    """over Dante's shoulder on OUR goal: Leo (gloves, #9 on his back) catches one, then tips the next one wide"""
    gy = 640
    img = goal_bg(FW / 2, gy)
    half = T / 2
    v = u if u < half else u - half
    shot, arrive = .35, .7
    second = u >= half
    kx, ky = FW / 2 + 10, 700
    if not second:
        caught = v >= arrive
        P2(img, leo(pose="catch" if v > shot + .1 else "ready", gloves=True, mouth="flat"), kx, ky)
        s = sc(ky)
        chest = ky - 10 * s
        if v < shot:
            ball2(img, 440, 1222)
        elif not caught:
            w = (v - shot) / (arrive - shot)
            ball2(img, lerp(440, kx, w), lerp(1222, ky, w), lerp(0, ky - chest, w) + 50 * math.sin(math.pi * w))
        else:
            ball2(img, kx, ky, ky - chest)
        if arrive <= v < arrive + .25:
            glow_ring(img, kx, chest, 20 + 200 * (v - arrive), .7, (255, 255, 210))
        dx, dy = shake(v, arrive, .15, 6)
    else:
        f = clamp((v - shot) / .35)
        if v < shot:
            P2(img, leo(pose="ready", gloves=True), kx, ky)
            ball2(img, 440, 1222)
        else:
            s = sc(ky)
            sp = leo(pose="reach", gloves=True, mouth="open").rotate(lerp(-20, -80, f), resample=Image.NEAREST, expand=True)
            shadow(img, kx + 150 * f, ky, 30 * s, 5 * s, 100)
            spr(img, sp, s, kx + 150 * f, ky + 4 * s - 40 * math.sin(math.pi * f))
            w = clamp((v - shot) / .3)
            if w < 1:
                ball2(img, lerp(440, kx + 210, w), lerp(1222, ky - 10, w), 120 * w)
            else:
                w2 = v - shot - .3
                ball2(img, kx + 210 + 600 * w2, ky - 10 - 40 * w2, 120 + 300 * w2)
                if w2 < .3:
                    glow_ring(img, kx + 210, ky - 120, 30 + 300 * w2, .8, (255, 255, 210))
        dx, dy = shake(v, shot + .3, .2, 10)
    spr(img, dante(view="back", pose="run" if v < shot - .15 else "kick", phase=v * 3 if v < shot - .15 else clamp((v - shot + .15) / .3)),
        sc(1262) * HK, 300, 1262)
    rainfx(img, u, 60)
    scorebug(img, "1–1", "74'" if not second else "81'")
    return cam(img, 1.0, dx=dx, dy=dy)


def s14_clock(u, T):
    img = stadium().filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(img)
    k = spring(u, 15, 7)
    w, h = 560 * min(k, 1.1), 260 * min(k, 1.1)
    d.rounded_rectangle([FW / 2 - w / 2, 620 - h / 2, FW / 2 + w / 2, 620 + h / 2], 26, fill=(14, 16, 26), outline=YLW, width=6)
    if k > .7:
        d.text((FW / 2 - 130, 570), "S", font=font(800, 56), fill=(160, 160, 175), anchor="mm")
        d.text((FW / 2, 570), "1–1", font=font(800, 80), fill=C_W, anchor="mm")
        d.text((FW / 2 + 130, 570), "D", font=font(800, 56), fill=ORANGE, anchor="mm")
        sec = 56 + int(u * 2)
        mm, ss = (88, sec) if sec < 60 else (89, sec - 60)
        d.rounded_rectangle([FW / 2 - 110, 630, FW / 2 + 110, 700], 14, fill=(200, 40, 50))
        d.text((FW / 2, 666), f"{mm}:{ss:02d}", font=font(800, 44), fill=C_W, anchor="mm")
    if u > T * .5:
        plaque(img, 900, "DRAW = BOTH GO HOME", R_)
    dx, dy = shake(u, T * .5 + .05, .2, 8)
    rainfx(img, u, 50)
    return cam(img, 1 + .08 * u / T, FW / 2, 640, dx=dx, dy=dy)


def s15_nutmeg(u, T):
    """eyes burn again (close-up) -> over the shoulder: the ball rolls between Dante's legs, you run round him"""
    if u < 1.2:
        img = new(NAVY); checker(img)
        img = eye_closeup(img, u)
        manga_speed(img, FW / 2, 900, u, n=36, col=GREEN_GLOW, a=150)
        return cam(img, 1 + .05 * u, FW / 2, 900)
    v = u - 1.2
    img = goal_bg(FW / 2, 620)
    P2(img, kai(pose="ready"), FW / 2 + 10, 640)
    dy = 1000
    push, thru = .35, .75
    # ball: from your foot, between Dante's feet, out behind him
    if v < push:
        bx, bgy = 380, 1215
    elif v < thru:
        w = (v - push) / (thru - push); bx, bgy = 380 + (430 - 380) * w, lerp(1215, dy - 4, w)
    else:
        w = clamp((v - thru) / .5); bx, bgy = 430 + 20 * w, lerp(dy - 4, 860, w)
    behind = v >= thru
    if behind:
        ball2(img, bx, bgy)
    P2(img, dante(pose="ready", mouth="open" if v > thru else "flat", look=1 if v > thru else 0), 430, dy)
    if not behind:
        ball2(img, bx, bgy)
    hx = lerp(300, 600, ease(clamp((v - push) / 1.2)))
    hy = lerp(1262, 1120, ease(clamp((v - push) / 1.2)))
    hsp = hero(view="back", pose="run" if v > push else "kick", phase=v * 3 if v > push else .5, gloves=False)
    aura(img, hsp, sc(hy), hx, hy, (200, 255, 210), u, .45, flames=8, seed=21)
    if thru <= v < thru + .1:
        img = flash(img, .3, (140, 255, 160))
    rainfx(img, u, 60)
    scorebug(img, "1–1", "89'")
    return cam(img, 1 + .05 * v, FW / 2, 950)


def s16_free(u, T):
    """over your shoulder: only Kai in front, coming out -> side tracking: Leo (gloves on) sprinting up to your left"""
    half = T * .45
    if u < half:
        img = goal_bg(FW / 2, 620)
        ky = lerp(640, 760, ease(u / half))
        P2(img, kai(pose="ready" if u > half * .5 else "run", phase=u * 3, mouth="flat"), FW / 2 + 10, ky)
        ball2(img, 420, 1215 - 10 * math.sin(u * 8))
        spr(img, hero(view="back", pose="run", phase=u * 2.4, gloves=False), sc(1262) * HK, 320, 1262)
        rainfx(img, u, 60)
        scorebug(img, "1–1", "89'")
        return cam(img, 1 + .06 * u, FW / 2, 900)
    v = u - half
    off = 2000 + v * 900
    img = stadium_pan(off)
    touch_lines(img, off, X0=-14.0)
    P2(img, leo(view="side", pose="run", phase=u * 3.6, mouth="open", gloves=True), 360, 1190)
    speed(img, 140, 1000, n=14, a=80, r0=60, r1=300, seed=16)
    rainfx(img, u, 60)
    scorebug(img, "1–1", "89'")
    return img


def s17_board(u, T):
    """top-down board, their goal at the TOP: you with the ball, Kai coming out, Dante behind you,
    Leo free to your left, our goal empty at the bottom. Two paths: EGO (shoot) / TEAM (pass)"""
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 330, FW - 70, 1060
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(36, 112, 62), outline=OL, width=6)
    for i in range(8):
        if i % 2:
            d.rectangle([x0 + 6, y0 + 6 + i * (y1 - y0) / 8, x1 - 6, y0 + (i + 1) * (y1 - y0) / 8], fill=(40, 124, 68))
    L_ = 40.0
    Wp = lambda X, Y: (lerp(x0 + 20, x1 - 20, Y / 30), lerp(y0 + 20, y1 - 20, X / L_))
    for X in (0, L_):
        a, b = Wp(X, 12), Wp(X, 18)
        yy = y0 - 2 if X == 0 else y1 - 6
        d.rectangle([a[0], yy, b[0], yy + 8], fill=C_W)
    for X0, X1 in ((0, 7), (L_ - 7, L_)):
        a, b = Wp(X0, 7), Wp(X1, 23)
        d.rectangle([a[0], a[1], b[0], b[1]], outline=C_W, width=3)
    mid = Wp(L_ / 2, 0)[1]
    d.line([(x0 + 6, mid), (x1 - 6, mid)], fill=C_W, width=3)
    d.ellipse([FW / 2 - 70, mid - 70, FW / 2 + 70, mid + 70], outline=C_W, width=3)

    def dot(X, Y, col, n, ring=None):
        p = Wp(X, Y)
        d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=col, outline=OL, width=4)
        d.text(p, str(n), font=font(800, 20), fill=OL if sum(col) > 400 else C_W, anchor="mm")
        if ring:
            r = 32 + 4 * math.sin(u * 6)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=ring, width=4)
    dot(4.5, 15.5, (150, 100, 210), 1)                      # Kai, coming out
    dot(13.5, 17.5, (30, 30, 38), 11)                       # Dante, beaten, behind you
    dot(10.5, 15, (40, 168, 74), 0, ring=YLW)               # you, ball at your feet
    dot(10.5, 7.5, (128, 128, 140), 9, ring=TEAL)           # Leo, free to your left
    eg = Wp(38.5, 15)
    d.text((eg[0], eg[1] - 2), "EMPTY", font=font(800, 22), fill=R_, anchor="mm", stroke_width=4, stroke_fill=OL)
    for i, (t0, lab, col) in enumerate(((.3, "EGO", YLW), (T * .5, "TEAM", TEAL))):
        k = clamp((u - t0) / .6)
        if k <= 0:
            continue
        js = [j / 24 for j in range(int(24 * k) + 1)]
        if lab == "EGO":
            pts = [Wp(lerp(10.5, 0, s), lerp(15, 18, s) + 3 * math.sin(math.pi * s)) for s in js]
        else:
            pts = [Wp(lerp(10.5, 10.5, s), lerp(15, 8.3, s)) for s in js]
            if k >= 1:
                pts += [Wp(lerp(10.5, 0, s), lerp(7.5, 13, s)) for s in [j / 12 for j in range(1, 13)]]
        if len(pts) > 1:
            d.line(pts, fill=OL, width=14); d.line(pts, fill=col, width=8)
            ex, ey = pts[-1] if lab == "EGO" else Wp(10.5, 8.3)
            ox_, oy_ = {"EGO": (70, 0), "TEAM": (0, -62)}[lab]
            d.text((ex + ox_, ey + oy_), lab, font=font(800, 32), fill=col, anchor="mm", stroke_width=5, stroke_fill=OL)
    return cam(img, 1 + .06 * u / T, FW / 2, 700)


def s18_vote(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([70, 330, FW - 70, 396], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
    words = ["EGO", "TEAM"]
    word = words[int(u / 1.1) % 2]
    n = int(len(word) * clamp((u % 1.1) / .5))
    d.text((104, 363), word[:n] + ("|" if int(u * 4) % 2 else ""), font=font(800, 30), fill=YLW, anchor="lm")
    for i, (x, lab, act, col, sub) in enumerate(((200, "EGO", "SHOOT", YLW, ("KAI 79 IN FRONT", "YOU STAY", "LEO GOES HOME")),
                                                 (520, "TEAM", "PASS", TEAL, ("OPEN GOAL", "LEO STAYS", "YOU GO HOME")))):
        k = spring(u - i * .12, 13, 7) if u > i * .12 else 0
        if k < .05:
            continue
        w, h = 280 * k, 420 * k
        y = 660 + 8 * math.sin(u * 3 + i * 2)
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18, fill=(14, 20, 50), outline=col, width=6)
        if k > .7:
            mini = hero(view="back", pose="kick", phase=.6, gloves=False) if lab == "EGO" else leo(view="side", pose="run", phase=.3, gloves=True)
            paste(img, mini, 5, x, y + 20)
            d = ImageDraw.Draw(img)
            d.text((x, y + 70), lab, font=font(800, 40), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
            d.text((x, y + 108), act, font=font(800, 22), fill=C_W, anchor="mm", stroke_width=3, stroke_fill=OL)
            for j, ln in enumerate(sub):
                d.text((x, y + 140 + 24 * j), ln, font=font(800, 18), fill=(R_ if "HOME" in ln else C_W), anchor="mm", stroke_width=3, stroke_fill=OL)
    secs = 59 - int(u)
    d.rounded_rectangle([FW / 2 - 190, 920, FW / 2 + 190, 970], 12, fill=(200, 40, 50))
    d.text((FW / 2, 945), f"VOTE CLOSES IN 23:59:{secs:02d}", font=font(800, 22), fill=C_W, anchor="mm")
    return img


def s_outro(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / .4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 16", font=font(800, max(8, int(90 * k))), fill=YLW, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.3
    bx, by = FW / 2, 720
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=(60, 60, 72) if tapped else (254, 44, 85), outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - .4) / .8)))
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10 + 10 * math.sin(u * 5) * clamp(u - 1.2))
    return cam(img, 1 + .04 * u / T, FW / 2, 600)


SCENE_FNS = [s01_hook, s02_vision, s03_lanes, s04_hit, s05_flight, s06_chest, s07_chip, s08_card, s09_swap, s10_rule,
             s11_vs, s12_duels, s13_leo_saves, s14_clock, s15_nutmeg, s16_free, s17_board, s18_vote]
SCENES = [(LINES[i][0], LINES[i][1] - LINES[i][0], f) for i, f in enumerate(SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, s_outro)]

_VO = os.path.join(HERE15, "vo", "lines.json")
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
    CAP_END = PLAN_END
STARTS = [s for s, _, _ in SCENES]


def word_times(li):
    s0, e0, text = LINES[li][:3]
    words = text.replace("/", " ").split()
    wts = [len(w) + 1 for w in words]
    segs = VOICE[li]["segs"] if VOICE else [(s0, s0 + (e0 - s0) * .9)]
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
    ch = [c.split() for c in text.split("/")]
    wt = WORD_T[li]
    k, starts = 0, []
    for c in ch:
        starts.append([wt[k + j] for j in range(len(c))]); k += len(c)
    ci = 0
    for i, st in enumerate(starts):
        if t >= st[0] - .08 or i == 0:
            ci = i
    kk = {x.strip(".,!?…:\"") for x in keys}
    ws = [(w, 0 if (li == 0 and ci == 0) else st, kc if w.strip(".,!?…:\"").upper() in kk else C_W) for w, st in zip(ch[ci], starts[ci])]
    caption(img, ws, t)


# ------------------------------------------------------------------ HD output (STYLE_GUIDE "Image quality")
OW, OH = 1080, 1920
_yy = np.linspace(0, 1, FH)[:, None]
_xx = np.linspace(-1, 1, FW)[None, :]
VIG = (1 - 0.28 * np.clip((_xx ** 2 * 0.8 + ((_yy - 0.55) * 2) ** 2 * 0.6) - 0.25, 0, 1) ** 1.2)[..., None].astype(np.float32)
_RNG = np.random.default_rng(15)
GRAIN = [_RNG.normal(0, 1.6, (FH, FW, 1)).astype(np.float32) for _ in range(6)]


def grade(img, t):
    """cool grade + light vignette + very light grain (no blur, no bloom)"""
    a = np.asarray(img.convert("RGB"), np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 0.96
    sh = np.clip(1 - lum / 140.0, 0, 1)[..., None]
    a = a + sh * np.array([-4, 0, 9], np.float32)
    a = (a - 128) * 1.05 + 126
    a = a * VIG + GRAIN[int(t * 30) % len(GRAIN)]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def scene_at(t):
    i = 0
    for k, s in enumerate(STARTS):
        if t >= s:
            i = k
    s0, T, fn = SCENES[i]
    return fn(t - s0, T).convert("RGB")


def frame(t):
    """720x1280 preview frame (scene + banner + caption)"""
    img = grade(scene_at(t), t).convert("RGBA")
    banner(img, EP)
    if t < CAP_END:
        caption_at(img, t)
    return img.convert("RGB")


def frame_hd(t):
    img = grade(scene_at(t), t)
    big = img.resize((FW * 3, FH * 3), Image.NEAREST).resize((OW, OH), Image.BOX)
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    banner(lay, EP)
    if t < CAP_END:
        caption_at(lay, t)
    big = big.convert("RGBA")
    big.alpha_composite(lay.resize((OW, OH), Image.LANCZOS))
    return big.convert("RGB")


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    multi = {s01_hook: [.1, .5, .85], s04_hit: [.05, .6], s05_flight: [.25, .75], s06_chest: [.3, .8], s07_chip: [.3, .75],
             s08_card: [.3, .8], s09_swap: [.2, .75], s12_duels: [.2, .4, .7, .9], s13_leo_saves: [.3, .8],
             s15_nutmeg: [.2, .7], s16_free: [.25, .8], s02_vision: [.15, .7], s03_lanes: [.85]}
    for i, (s0, T, fn) in enumerate(SCENES[:-1]):
        for f in multi.get(fn, [.6]):
            picks.append((i + 1, s0 + T * f, LINES[i][2].replace(" / ", " ").replace("/", " ")))
    per = 12
    for sh in range(0, len(picks), per):
        part = picks[sh:sh + per]
        cols = 4
        rows = (len(part) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (PW + 16) + 16, rows * (PH + 110) + 16), (24, 26, 36))
        d = ImageDraw.Draw(sheet)
        for j, (n, t, txt) in enumerate(part):
            im = frame(t).resize((PW, PH), Image.LANCZOS)
            x, y = 16 + (j % cols) * (PW + 16), 16 + (j // cols) * (PH + 110)
            sheet.paste(im, (x, y))
            d.text((x + 6, y + PH + 6), f"{n}  ·  {t:.1f}s", font=font(800, 20), fill=YLW)
            words, line, yy = txt.split(), "", y + PH + 34
            for w in words:
                if d.textlength(line + " " + w, font=font(600, 16)) > PW - 10:
                    d.text((x + 6, yy), line, font=font(600, 16), fill=C_W); yy += 20; line = w
                else:
                    line = (line + " " + w).strip()
            d.text((x + 6, yy), line, font=font(600, 16), fill=C_W)
        sheet.save(os.path.join(out, f"EP15_storyboard_{sh // per + 1}.png"))
        print("sheet", sh // per + 1)


if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        storyboard(sys.argv[2])
    elif sys.argv[1] == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for t in sys.argv[3].split(","):
            frame(float(t)).save(os.path.join(sys.argv[2], f"t{float(t):05.1f}.png"))
