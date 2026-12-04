"""EP14 'Swap' — every shot is real animation (no freeze frames).
python3 ep14.py storyboard OUTDIR      -> storyboard sheets
"""
import sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cast14 import *
import cast14

EP = 14
YLW, TEAL = (250, 206, 40), (60, 210, 190)
R_, G_, BLUE = (240, 80, 80), (110, 222, 120), (92, 196, 252)
GX, GY = L, Wd / 2                 # our goal (Block S defends X = 105)

# ------------------------------------------------------------------ script (planned timing, warped to the voice later)
LINES = [
    (0.0, 3.0, "YOU KEPT / YOUR POINTS. / NOW EINAR HAS / ONE CHANCE.", {"KEPT", "ONE", "CHANCE."}, YLW),
    (3.0, 7.0, "DOCTOR BASTIAN / SPRINTS IN. / HE TOUCHES / THE KNEE. / EINAR SCREAMS.", {"BASTIAN", "SCREAMS."}, BLUE),
    (7.0, 11.0, "\"I CAN FIX IT. / BUT NOT TONIGHT.\" / MEDICS CARRY / HIM OFF.", {"FIX", "TONIGHT.\""}, G_),
    (11.0, 14.6, "LEO WALKS PAST. / \"I PASSED TO YOU. / YOU KEPT / EVERYTHING.\"", {"PASSED", "EVERYTHING.\""}, R_),
    (14.6, 17.4, "THEN THE TUNNEL / LIGHTS UP. / TWO PLAYERS / WALK OUT.", {"TUNNEL", "TWO"}, YLW),
    (17.4, 21.0, "DANTE ROSSI, / STRIKER, 84. / KAI LUND, / KEEPER, 79.", {"84.", "79."}, YLW),
    (21.0, 24.0, "TWO AGAINST TWO. / LOSE, / AND YOU GO HOME.", {"TWO", "HOME."}, R_),
    (24.0, 26.8, "ONE MORE RULE. / AT HALF-TIME, / YOU SWAP.", {"SWAP."}, BLUE),
    (26.8, 29.8, "DANTE FLIES / PAST LEO. / LEO DOESN'T / EVEN TRY.", {"DOESN'T", "TRY."}, R_),
    (29.8, 32.6, "ONE ON ONE. / YOU SPREAD BIG. / SAVE!", {"SAVE!"}, G_),
    (32.6, 35.8, "DANTE AGAIN. / SAVE… / REBOUND. / GOAL. / ZERO–ONE.", {"REBOUND.", "ZERO–ONE."}, R_),
    (35.8, 37.6, "HALF-TIME. / YOU SWAP.", {"SWAP."}, BLUE),
    (37.6, 40.6, "YOU GIVE LEO / YOUR GLOVES. / WITHOUT / A WORD.", {"GLOVES."}, C_O),
    (40.6, 43.0, "SECOND HALF. / NOW YOU'RE / THE STRIKER.", {"STRIKER."}, G_),
    (43.0, 47.6, "YOU SHOOT. / KAI SAVES. / ALONE UP FRONT… / NOW YOU KNOW / HOW LEO FELT.", {"SAVES.", "ALONE", "LEO"}, BLUE),
    (47.6, 50.0, "EIGHTY-NINTH / MINUTE. / STILL ZERO–ONE.", {"EIGHTY-NINTH", "ZERO–ONE."}, R_),
    (50.0, 53.6, "YOU GET THE BALL. / DANTE AHEAD. / KAI / OFF HIS LINE.", {"DANTE", "OFF"}, YLW),
    (53.6, 57.6, "THEN LEO / LEAVES HIS GOAL. / HE'S RUNNING UP. / LIKE YOU DID.", {"LEAVES", "RUNNING"}, G_),
    (57.6, 61.2, "SHOOT / FROM DISTANCE? / TAKE DANTE ON? / OR PASS TO LEO?", {"SHOOT", "TAKE", "PASS"}, YLW),
    (61.2, 64.0, "SHOOT, DRIBBLE / OR PASS? / COMMENT BELOW.", {"SHOOT,", "DRIBBLE", "PASS?"}, YLW),
]
PLAN_END = 64.0
TOTAL = 67.0

_BG = {}


def ease(x):
    return ease_in_out(clamp(x))


def stadium():
    if "st" not in _BG:
        _BG["st"] = night_stadium(vip=False).convert("RGBA")
    return _BG["st"].copy()


def pitch(cam_, tunnel=True):
    img = stadium()
    ground(img, cam_)
    markings(img, cam_)
    if tunnel:
        draw_tunnel(img, cam_)
    return img


def draw_tunnel(img, cam_, lit=0.0):
    """players' tunnel in the touchline wall at X 50.5..54.5, Y = -3"""
    if cam_.cam_xyz((52.5, -3, 1))[2] < 1:
        return
    d = ImageDraw.Draw(img, "RGBA")
    q = lambda X, Z: cam_.p((X, -3.0, Z))[0]
    d.polygon([q(48.5, 0), q(56.5, 0), q(56.5, 3.6), q(48.5, 3.6)], fill=(46, 48, 64), outline=OL)
    d.polygon([q(50.5, 0), q(54.5, 0), q(54.5, 2.7), q(50.5, 2.7)], fill=(18, 18, 26) if lit < .05 else (int(60 + 180 * lit), int(60 + 170 * lit), int(70 + 140 * lit)))
    a, b = q(49.0, 2.9), q(56.0, 3.5)
    d.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), "GUARDIAN", font=font(800, int(clamp(abs(b[0] - a[0]) / 8, 10, 60))), fill=(250, 140, 40), anchor="mm")


def rainfx(img, u, a=70, n=150, speed=1500):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(5)
    for _ in range(n):
        x0, y0, L_ = rr.randint(-60, FW), rr.randint(0, FH), rr.randint(18, 36)
        y = (y0 + u * speed) % (FH + 60) - 60
        d.line([(x0, y), (x0 + L_ * .25, y + L_)], fill=(200, 215, 240, a), width=2)


def scorebug(img, score="0–0", clock="12'", ht=False, col=None):
    d = ImageDraw.Draw(img)
    x, y = 24, 330
    d.rounded_rectangle([x, y, x + 270, y + 50], 10, fill=(14, 16, 26), outline=YLW, width=3)
    d.rectangle([x + 8, y + 12, x + 30, y + 38], fill=(128, 128, 140)); d.rectangle([x + 240, y + 12, x + 262, y + 38], fill=ORANGE)
    d.text((x + 135, y + 25), f"S {score} D", font=font(800, 24), fill=C_W, anchor="mm")
    d.rounded_rectangle([x + 280, y, x + 390, y + 50], 10, fill=col or (200, 40, 50))
    d.text((x + 335, y + 25), "HALF-TIME" if ht else clock, font=font(800, 18 if ht else 22), fill=C_W, anchor="mm")


def lower(img, title, sub=None, y=1010, col=YLW):
    d = ImageDraw.Draw(img)
    f1, f2 = font(800, 30), font(700, 22)
    w = max(d.textlength(title, font=f1), d.textlength(sub or "", font=f2)) + 60
    h = 96 if sub else 62
    d.rounded_rectangle([FW / 2 - w / 2, y, FW / 2 + w / 2, y + h], 16, fill=(14, 16, 30), outline=col, width=4)
    d.text((FW / 2, y + 30), title, font=f1, fill=col, anchor="mm")
    if sub:
        d.text((FW / 2, y + 68), sub, font=f2, fill=C_W, anchor="mm")


def put(img, cam_, sp, X, Y, Z=0.0, **kw):
    return put_sprite(img, cam_, sp, X, Y, Z, **kw)


def ball3(img, cam_, X, Y, Z=0.0):
    return ball_at(img, cam_, X, Y, Z, draw_ball)


def lerp3(a, b, t):
    return tuple(lerp(a[i], b[i], t) for i in range(3))


def parab(a, b, t, h):
    p = lerp3(a, b, t)
    return (p[0], p[1], p[2] + 4 * h * t * (1 - t))


def stretch_y(sp, k):
    return sp


# ------------------------------------------------------------------ positions
EIN = (103.0, 33.2)                    # Einar on the grass by our goal line
HERO_K = (101.6, 35.2)                 # hero kneeling beside him
BAS_K = (102.9, 31.9)                  # where Bastian kneels (behind Einar from the mid-shot camera)
ROUTE = [(84.0, 1.0), (96.0, 22.0), (102.9, 31.4)]


def route(s):
    s = clamp(s)
    if s < .6:
        k = s / .6
        return lerp(ROUTE[0][0], ROUTE[1][0], k), lerp(ROUTE[0][1], ROUTE[1][1], k)
    k = (s - .6) / .4
    return lerp(ROUTE[1][0], ROUTE[2][0], k), lerp(ROUTE[1][1], ROUTE[2][1], k)


def einar_lying(mouth="sad"):
    return lying_of(einar, mouth=mouth)


# ================================================================== scenes  f(u, T) -> RGBA
def s01_hook(u, T):
    """3 cuts: Bastian at the low camera / Einar + hero / wide run. KEEP 100% bar on top."""
    k = int(u / (T / 3)); k = min(k, 2); v = u - k * T / 3; tt = T / 3
    s = lerp(0.0, 0.55, u / T)                       # Bastian's progress along the route through the whole hook
    if k == 0:
        bx, by = route(s)
        c = Cam((97.5, 17.5, 0.55), (bx - 1.0, by - 1.5, 1.4), fov=46)
        img = pitch(c)
        put(img, c, bastian(pose="run", phase=u * 3.2, mouth="open"), bx, by)
    elif k == 1:
        c = Cam((99.2, 37.6, 1.5 - .15 * v / tt), (103.0, 33.0, .25), fov=44)
        img = pitch(c)
        goal(img, c, GX, -1)
        put(img, c, einar_lying("open" if int(u * 5) % 2 else "sad"), *EIN)
        put(img, c, hero(pose="kneel", look=-1, mouth="sad"), *HERO_K)
        bx, by = route(s)
        put(img, c, bastian(pose="run", phase=u * 3.2), bx, by)
    else:
        bx, by = route(s)
        c = Cam((88 + 3 * v / tt, -11, 9), (bx + 2.5, by + 6, 0), fov=50)
        img = pitch(c)
        goal(img, c, GX, -1)
        put(img, c, einar_lying(), *EIN)
        put(img, c, hero(pose="kneel"), *HERO_K)
        put(img, c, bastian(pose="run", phase=u * 3.2), bx, by)
    rainfx(img, u)
    vote_bar(img, u)
    return img


def vote_bar(img, u):
    d = ImageDraw.Draw(img)
    y = 300
    d.rounded_rectangle([60, y, FW - 60, y + 54], 14, fill=(14, 16, 30), outline=OL, width=4)
    w = (FW - 128) * clamp(.35 + u * 1.5)
    d.rounded_rectangle([64, y + 4, 64 + w, y + 50], 11, fill=TEAL)
    d.text((90, y + 27), "KEEP 100%", font=font(800, 26), fill=OL, anchor="lm")
    d.text((FW - 84, y + 27), "GIVE 0%", font=font(800, 22), fill=(160, 166, 190), anchor="rm")


def s02_doctor(u, T):
    """tracking run (0..1.5) -> mid shot: he kneels, hands on the knee, Einar screams (red flash)"""
    if u < 1.5:
        s = lerp(.55, 1.0, u / 1.5)
        bx, by = route(s)
        c = Cam((bx - 6.5, by + 4.0, 1.6), (bx + 2.0, by + 1.0, .8), fov=50)
        img = pitch(c)
        goal(img, c, GX, -1)
        put(img, c, einar_lying(), *EIN)
        put(img, c, hero(pose="kneel"), *HERO_K)
        put(img, c, bastian(pose="run", phase=u * 3.4), bx, by)
        rainfx(img, u)
        return img
    v = u - 1.5
    touch = 1.2
    c = Cam((101.3, 38.8, 1.25), (102.6, 33.0, .35), fov=40)
    img = pitch(c)
    goal(img, c, GX, -1)
    pose = "walk" if v < .3 else ("kneel" if v < .7 else "kneelreach")
    put(img, c, bastian(pose=pose, phase=v * 2, mouth="flat"), *BAS_K)
    put(img, c, einar_lying("open" if v >= touch else "sad"), *EIN)
    put(img, c, hero(pose="kneel", mouth="open" if v >= touch else "sad"), *HERO_K)
    rainfx(img, u)
    dx, dy = shake(v, touch, .3, 14)
    img = cam(img, 1 + .05 * ease(v / (T - 1.5)), FW / 2, 760, dx, dy)
    if touch <= v < touch + .1:
        img = flash(img, .45, (255, 50, 50))
    return img


def two_faces(u, left_fn, right_fn, talk_left=True, tint=None):
    img = stadium().filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 560, FW, FH], fill=(34, 74, 48))
    for i, (fn, x) in enumerate(((left_fn, 190), (right_fn, 530))):
        talking = (i == 0) == talk_left
        mouth = ("open" if int(u * 7) % 2 else "flat") if talking else "sad"
        sp = fn(mouth=mouth, blink=(int(u * 3 + i) % 7 == 0)).crop((0, 4, 24, 27))
        S = 13
        bob = int(2 * math.sin(u * 3 + i))
        paste(img, sp, S, x, 1120 + bob)
    rainfx(img, u, 60)
    return img


def s03_fix(u, T):
    """two faces (Bastian talks) -> medics carry Einar off on a stretcher, Bastian walks beside"""
    if u < 1.9:
        img = two_faces(u, bastian, einar)
        return cam(img, 1 + .04 * u, FW / 2, 820)
    v = u - 1.9
    c = Cam((99.0 - .8 * v, 18.5, 1.6), (99.0 - .8 * v, 32.0, .8), fov=44)
    img = pitch(c)
    goal(img, c, GX, -1)
    X = 101.5 - 1.35 * v                                 # walking left (toward the tunnel side)
    put(img, c, hero(pose="stand", look=-1, mouth="sad"), 102.5, 35.5)
    put(img, c, bastian(pose="walk", phase=v * 1.6), X + .6, 33.6)
    # stretcher: front medic at X-1.1, back medic at X+1.1, poles at hand height
    stretcher(img, c, X, 32.4, v)
    rainfx(img, u)
    return img


def stretcher(img, c, X, Y, v):
    put(img, c, medic(dark=False, pose="carryR", phase=v * 1.6, view="front"), X + 1.15, Y)
    H = .78
    p = [c.p((X + dx, Y, H))[0] for dx in (-1.0, 1.0)]
    d = ImageDraw.Draw(img)
    w = max(4, int(c.F * .12 / c.cam_xyz((X, Y, H))[2]))
    d.line(p, fill=OL, width=w + 6); d.line(p, fill=(220, 90, 70), width=w)        # canvas
    sp = einar_lying("sad")
    _, z = c.p((X, Y, 0))
    S = max(1, int(round(c.F * 2.5 / z / 34)))
    s = big(sp, S)
    mx, my = (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2
    img.alpha_composite(s, (int(mx - s.width / 2), int(my - s.height + 4 * S)))
    put(img, c, medic(dark=True, pose="carryL", phase=v * 1.6 + .5), X - 1.15, Y)


def s04_leo(u, T):
    """frontal mid: Leo walks past the hero, shoulder bump at 55 %, walks on"""
    c = Cam((94.0, 34.6, 1.45), (102.0, 34.2, .95), fov=38)
    img = pitch(c)
    goal(img, c, GX, -1)
    bump = T * .5
    Yl = lerp(29.6, 39.0, u / T) if u < bump - .2 or u > bump + .5 else lerp(29.6, 39.0, (bump - .2) / T) + (u - (bump - .2)) * 1.2
    Yl = min(Yl, 39.0)
    hx = 0.0
    if bump <= u < bump + .25:
        hx = .22 * math.sin((u - bump) / .25 * math.pi)
    put(img, c, hero(pose="stand", look=-1 if u > bump else 1, mouth="sad"), 100.4, 34.2 - hx)
    put(img, c, leo_angry(pose="walk", phase=u * 1.8, mouth="flat"), 99.6, Yl)
    rainfx(img, u)
    dx, dy = shake(u, bump, .2, 8)
    return cam(img, 1.0 + .04 * u / T, FW / 2, 780, dx, dy)


def s05_tunnel(u, T):
    """low camera on the halfway line: the tunnel lights up, two players walk out toward us"""
    c = Cam((52.6, 9.5, .9), (52.6, -3.0, 1.6), fov=44)
    img = stadium()
    ground(img, c); markings(img, c)
    lit = clamp(u / .5)
    draw_tunnel(img, c, lit)
    if lit > 0:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        a, _ = c.p((52.5, -3, 1.3))
        od.ellipse([a[0] - 260, a[1] - 200, a[0] + 260, a[1] + 200], fill=(255, 230, 170, int(90 * lit)))
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(40)))
    w = clamp((u - .4) / (T - .4))
    Yw = lerp(-2.8, 2.6, w)
    put(img, c, dante(pose="walk", phase=u * 1.7), 51.6, Yw)
    put(img, c, kai(pose="walk", phase=u * 1.7 + .5), 53.6, Yw - .4)
    rainfx(img, u, 50)
    return img


def card_flyin(img, u, t0, cx, cy, name, ovr, col, face, pos, sub, s=1.25):
    k = spring(u - t0, 14, 7) if u > t0 else 0
    if k < .05:
        return
    yy = lerp(FH + 300, cy, clamp(k, 0, 1.15))
    n = int(ovr * clamp((u - t0 - .2) / .6))
    rating_card(img, cx, yy, name, n, col, face, s=s, pos=pos, glow=col if u - t0 > .5 else None)
    d = ImageDraw.Draw(img)
    d.text((cx, yy + 170 * s / 1.25), sub, font=font(800, 24), fill=C_W, anchor="mm", stroke_width=4, stroke_fill=OL)


def s06_cards(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 420), "BLOCK D", font=font(800, 54), fill=ORANGE, anchor="mm", stroke_width=6, stroke_fill=OL)
    card_flyin(img, u, .1, 200, 720, "DANTE ROSSI", 84, (200, 110, 40), face_of(dante), "ST", "THE BULL")
    card_flyin(img, u, T * .5, 520, 720, "KAI LUND", 79, (150, 100, 210), face_of(kai), "GK", "THE SWEEPER")
    return img


def s07_vs(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    for i, (cx, nm, ov, col, fc, ps) in enumerate(((140, "YOU", 81, GOLD, face_of(hero), "GK"), (300, "LEO", 80, (150, 150, 165), face_of(leo), "ST"),
                                                 (420, "DANTE", 84, (200, 110, 40), face_of(dante), "ST"), (580, "KAI", 79, (150, 100, 210), face_of(kai), "GK"))):
        k = spring(u - i * .12, 14, 7) if u > i * .12 else 0
        if k > .05:
            rating_card(img, cx, lerp(-300, 640, clamp(k, 0, 1.1)), nm, ov, col, fc, s=.95, pos=ps)
    k = spring(u - .6, 16, 6) if u > .6 else 0
    if k > .05:
        d = ImageDraw.Draw(img)
        d.text((FW / 2, 440), "2 VS 2", font=font(800, max(10, int(96 * k))), fill=C_W, anchor="mm", stroke_width=8, stroke_fill=OL)
    st = T * .55
    dx = dy = 0
    if u > st:
        k2 = spring(u - st, 18, 6)
        dx, dy = shake(u, st + .12, .25, 14)
        f = font(800, max(10, int(64 * k2)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([FW / 2 - 250 * k2, 900 - 50 * k2, FW / 2 + 250 * k2, 900 + 50 * k2], 18, fill=(200, 40, 50), outline=OL, width=6)
        d.text((FW / 2, 900), "LOSE = OUT", font=f, fill=C_W, anchor="mm")
    return cam(img, 1.0, dx=dx, dy=dy)


def s08_rule(u, T):
    """the stadium screen: HALF-TIME · SWAP — the glove icon and the boot icon swap places"""
    img = stadium().filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 60, 360, FW - 60, 980
    d.rounded_rectangle([x0 - 14, y0 - 14, x1 + 14, y1 + 14], 18, fill=(30, 30, 40), outline=OL, width=6)
    d.rectangle([x0, y0, x1, y1], fill=(10, 12, 22))
    for y in range(y0, y1, 6):
        d.line([(x0, y), (x1, y)], fill=(18, 20, 34))
    d.text((FW / 2, y0 + 60), "HALF-TIME", font=font(800, 54), fill=BLUE, anchor="mm")
    d.text((FW / 2, y0 + 120), "KEEPER  ⇄  STRIKER", font=font(800, 32), fill=C_W, anchor="mm")
    S = 9
    paste(img, face_of(hero), S, 220, 820)
    paste(img, face_of(leo), S, 500, 820)
    k = ease(clamp((u - .6) / 1.0))
    # glove icon travels from the hero to Leo along an arc, the boot from Leo to the hero
    gx, gy = lerp(220, 500, k), 560 - 110 * math.sin(k * math.pi)
    bx, by_ = lerp(500, 220, k), 560 + 60 * math.sin(k * math.pi)
    paste(img, glove_sprite(), 4, gx, gy + 40)
    boot(img, bx, by_)
    rainfx(img, u, 40)
    return cam(img, 1 + .04 * u / T)


def boot(img, x, y):
    d = ImageDraw.Draw(img)
    d.polygon([(x - 40, y - 30), (x - 6, y - 30), (x - 6, y), (x + 44, y + 6), (x + 44, y + 24), (x - 40, y + 24)], fill=(30, 30, 38), outline=OL)
    d.rectangle([x - 40, y + 18, x + 44, y + 24], fill=(250, 250, 250))
    for sx in (-30, -10, 14, 34):
        d.rectangle([x + sx, y + 24, x + sx + 6, y + 30], fill=(200, 200, 210))


# ---- first half (hero in goal at X=105, Leo up front)
def dribble(img, c, X, Y, u, dirx=1, stride=.65, ahead=.9):
    tap = (u * 2.6) % 1
    ball3(img, c, X + dirx * (ahead + stride * ease_out(clamp(tap / .6))), Y + .3, 0)


def s09_past_leo(u, T):
    X = lerp(72, 86, u / T)
    c = Cam((X - 3.0, 16.0, 2.2), (X + 3.0, 31.0, .4), fov=50)
    img = pitch(c)
    goal(img, c, GX, -1)
    put(img, c, hero(pose="ready", gloves=True), 104.3, 34)
    look = 1 if X > 79 else 0
    put(img, c, leo(pose="stand", look=look), 79.0, 32.2)                    # Leo doesn't move
    put(img, c, dante(pose="run", phase=u * 3.2, mouth="open"), X, 30.6)
    dribble(img, c, X, 30.6, u)
    put(img, c, kai(), 2, 34)
    rainfx(img, u, 50)
    scorebug(img, "0–0", "12'")
    return img


def s10_save1(u, T):
    """over Dante's shoulder: the hero rushes out, spreads big, the shot hits him and flies wide"""
    c = Cam((88.2, 32.2, 1.7), (104.0, 34.0, .7), fov=40)
    img = pitch(c)
    goal(img, c, GX, -1)
    shot = 1.3
    Xd = lerp(91.0, 94.0, clamp(u / shot))
    hx = lerp(104.2, 100.6, ease(u / shot))
    pose = "run" if u < shot - .25 else "spread"
    put(img, c, hero(pose=pose, phase=u * 3, gloves=True, mouth="open" if u > shot else "flat"), hx, 34.0)
    if u < shot:
        dribble(img, c, Xd, 33.4, u, ahead=.8)
    else:
        v = u - shot
        if v < .18:
            P = lerp3((Xd + 1.0, 33.7, .1), (hx - .3, 34.0, .7), v / .18)
        else:
            w = v - .18
            P = (hx - .3 - 3.5 * w, 34.0 - 9 * w, max(0, .7 + 4 * w - 9.8 * w * w))
        ball3(img, c, *P)
        if .18 <= v < .45:
            p, _ = c.p((hx - .3, 34.0, .7))
            glow_ring(img, p[0], p[1], 40 + 300 * (v - .18), .8 * (1 - (v - .18) / .27), (255, 255, 210))
    put(img, c, dante(view="back", pose="run" if u < shot - .2 else "kick", phase=u * 3 if u < shot - .2 else clamp((u - shot + .2) / .4)), Xd, 33.4)
    rainfx(img, u, 50)
    scorebug(img, "0–0", "24'")
    if u > shot + .2:
        k = spring(u - shot - .2, 16, 6)
        d = ImageDraw.Draw(img)
        d.text((FW / 2, 620), "SAVE!", font=font(800, max(10, int(110 * min(k, 1.2)))), fill=G_, anchor="mm", stroke_width=9, stroke_fill=OL)
    dx, dy = shake(u, shot + .18, .25, 12)
    return cam(img, 1.0, dx=dx, dy=dy)


def s11_goal(u, T):
    """behind our net: low shot, diving parry, Dante taps in the rebound, ball in the net -> 0-1, card 81 -> 77"""
    c = Cam((108.6, 37.4, 1.55), (96.0, 33.0, .5), fov=46)
    img = pitch(c)
    s1, parry, tap, net = .35, .62, 1.55, 1.8
    # Dante: shoots from (95, 31.5), then runs onto the rebound at (100, 35)
    if u < tap:
        Xd = lerp(95.0, 99.4, clamp((u - s1) / (tap - s1)))
        Yd = lerp(31.5, 34.6, clamp((u - s1) / (tap - s1)))
    else:
        Xd, Yd = 99.4, 34.6
    # keeper: ready on the line -> low dive to Y 31.8 -> on the grass
    if u < s1:
        put(img, c, hero(pose="ready", gloves=True), 104.2, 34.0)
    else:
        k = clamp((u - s1) / (parry - s1 + .1))
        Yk = lerp(34.0, 31.6, ease_out(k))
        Zk = .5 * math.sin(math.pi * min(1, k)) if u < parry + .1 else 0
        put(img, c, hero(pose="dive" if u < 1.0 else "lying", gloves=True, mouth="open"), 104.0, Yk, Z=Zk, shadow_on=True)
    put(img, c, dante(pose="run" if s1 < u < tap else ("kick" if u >= tap else "stand"), phase=u * 3 if u < tap else .7), Xd, Yd)
    # ball
    if u < s1:
        P = (95.8, 31.8, 0)
    elif u < parry:
        P = lerp3((95.8, 31.8, .1), (104.0, 31.8, .2), (u - s1) / (parry - s1))
    elif u < tap:
        w = (u - parry) / (tap - parry)
        P = parab((104.0, 31.8, .2), (100.2, 34.8, 0), w, .6)
    elif u < net:
        P = lerp3((100.2, 34.8, .1), (106.0, 34.2, .6), (u - tap) / (net - tap))
    else:
        P = (106.2, 34.2, max(0, .6 - 3 * (u - net)))
    ball3(img, c, *P)
    goal(img, c, GX, -1)                                   # the net in front of the ball once it's in
    if parry <= u < parry + .25:
        p, _ = c.p((104.0, 31.8, .3)); glow_ring(img, p[0], p[1], 40 + 260 * (u - parry), .7, (255, 255, 210))
    rainfx(img, u, 50)
    scorebug(img, "0–1" if u >= net else "0–0", "38'")
    if u >= net:
        img = img if u > net + .1 else flash(img, .3, (255, 60, 60))
        k = spring(u - net - .5, 14, 7) if u > net + .5 else 0
        if k > .05:
            rating_card(img, FW / 2, lerp(1500, 860, clamp(k, 0, 1.1)), "YOU", 81 if u < net + 1.0 else 77, (170, 60, 60) if u > net + 1.0 else GOLD, face_of(hero), s=1.0)
    dx, dy = shake(u, net, .3, 16)
    return cam(img, 1.0, dx=dx, dy=dy)


def s12_ht(u, T):
    """half-time: whistle; the hero walks up the pitch, Leo walks back — they pass each other"""
    c = Cam((52.5, 22.0, 1.5), (52.5, 34.0, 1.0), fov=46)
    img = pitch(c)
    k = u / T
    put(img, c, leo(pose="walk", phase=u * 1.8, look=-1), lerp(49.0, 55.0, k), 33.0)
    put(img, c, hero(pose="walk", phase=u * 1.8 + .5, look=1, gloves=True), lerp(56.0, 50.0, k), 32.2)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "", ht=True, col=(40, 110, 200))
    return img


def s13_gloves(u, T):
    """close two-shot: the hero holds out the orange gloves, Leo takes them, hands touch, no words"""
    img = stadium().filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 560, FW, FH], fill=(36, 78, 50))
    S = 9
    give, take, back = .5, 1.3, 2.0
    hero_pose = "stand" if u < give else ("carryL" if u < back else "stand")
    leo_pose = "stand" if u < take - .4 else ("carryR" if u < back + .4 else "stand")
    has = u >= back
    paste(img, hero(pose=hero_pose, gloves=not (u >= take), mouth="sad"), S, 250, 1180)
    paste(img, leo(pose=leo_pose, gloves=has, look=-1 if u < back else 0), S, 475, 1180)
    if give <= u < back:                                   # the gloves sit in the meeting hands
        hx = 250 + 12 * S if u < take else 475 - 13 * S
        paste(img, glove_sprite(), 4, hx, 1180 - 19 * S + 40)
    rainfx(img, u, 60)
    return cam(img, 1 + .05 * u / T, FW / 2, 900)


# ---- second half (hero up front, attacking X = 0; Leo in our goal at X = 105)
def s14_striker(u, T):
    X = lerp(60, 48, u / T)
    c = Cam((X + 4.0, 20.0, 2.0), (X - 4.0, 33.0, .5), fov=50)
    img = pitch(c)
    goal(img, c, 0, 1)
    put(img, c, kai(pose="ready"), 2.5, 34)
    put(img, c, dante(pose="run", phase=u * 3), X - 7 + 2 * u / T, 31.0)
    put(img, c, hero(pose="run", phase=u * 3, gloves=False, mouth="open"), X, 33.5)
    dribble(img, c, X, 33.5, u, dirx=-1)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "60'")
    return img


def s15_kai(u, T):
    """over the hero's shoulder: he shoots, Kai dives and holds it; then wide: the hero alone, nobody to pass to"""
    if u < 2.0:
        c = Cam((24.5, 35.2, 1.7), (0.0, 34.0, .8), fov=34)
        img = pitch(c)
        goal(img, c, 0, 1)
        kick = .55
        if u < kick:
            Pb = (20.0 - .8 * u, 34.2, 0)
        else:
            w = clamp((u - kick) / .7)
            Pb = parab((19.6, 34.2, .1), (0.6, 32.0, 1.2), w, .9)
        dv = clamp((u - kick - .2) / .5)
        if u < kick + .2:
            put(img, c, kai(pose="ready"), 1.2, 34.0)
        else:
            put(img, c, kai(pose="dive" if dv < 1 else "catch"), 1.0, lerp(34.0, 32.2, ease_out(dv)), Z=.8 * math.sin(math.pi * min(dv, 1)) if dv < 1 else 0)
        if u < kick + .7:
            ball3(img, c, *Pb)
        if kick + .7 <= u < kick + .95:
            p, _ = c.p((1.0, 32.2, 1.2)); glow_ring(img, p[0], p[1], 30 + 200 * (u - kick - .7), .7, (255, 255, 210))
        put(img, c, hero(view="back", pose="kick" if u < kick + .3 else "stand", phase=clamp(u / kick), gloves=False), 21.0, 34.6, shadow_on=False)
        rainfx(img, u, 50)
        scorebug(img, "0–1", "71'")
        return img
    v = u - 2.0
    c = Cam((30 - 2 * v, 70.0, 22.0), (24.0, 30.0, 0), fov=44)
    img = pitch(c)
    goal(img, c, 0, 1)
    put(img, c, hero(pose="stand", gloves=False, mouth="sad"), 22.0, 34.0)
    put(img, c, dante(pose="ready"), 18.0, 31.0)
    put(img, c, kai(pose="stand"), 3.0, 34.0)
    ball3(img, c, 3.4, 34.3, .9)
    d = ImageDraw.Draw(img, "RGBA")
    p, z = c.p((22.0, 34.0, 0))
    r = c.F * 12 / z
    d.ellipse([p[0] - r, p[1] - r * .45, p[0] + r, p[1] + r * .45], outline=(250, 206, 40, 200), width=4)
    lp, _ = c.p((22.0, 34.0, 3.0)); label(img, lp, "ALONE", col=BLUE)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "78'")
    return img


def s16_clock(u, T):
    img = stadium().filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(img)
    k = spring(u, 15, 7)
    w, h = 560 * min(k, 1.1), 260 * min(k, 1.1)
    d.rounded_rectangle([FW / 2 - w / 2, 640 - h / 2, FW / 2 + w / 2, 640 + h / 2], 26, fill=(14, 16, 26), outline=YLW, width=6)
    if k > .7:
        d.text((FW / 2 - 130, 590), "S", font=font(800, 56), fill=(160, 160, 175), anchor="mm")
        d.text((FW / 2, 590), "0–1", font=font(800, 80), fill=C_W, anchor="mm")
        d.text((FW / 2 + 130, 590), "D", font=font(800, 56), fill=ORANGE, anchor="mm")
        sec = 54 + int(u * 2.4)
        mm, ss = (88, sec) if sec < 60 else (89, sec - 60)
        d.rounded_rectangle([FW / 2 - 110, 650, FW / 2 + 110, 720], 14, fill=(200, 40, 50))
        d.text((FW / 2, 686), f"{mm}:{ss:02d}", font=font(800, 44), fill=C_W, anchor="mm")
    rainfx(img, u, 50)
    return img


def s17_ots(u, T):
    """over the hero's shoulder, ball at his feet: Dante shadows him, Kai far off his line"""
    X = lerp(30.0, 27.0, u / T)
    c = Cam((X + 5.0, 34.6, 1.7), (0.0, 34.0, .5), fov=40)
    img = pitch(c)
    goal(img, c, 0, 1)
    put(img, c, kai(pose="ready"), 11.0, 34.4)
    Yd = 34.0 + .8 * math.sin(u * 2.2)
    put(img, c, dante(pose="ready", mouth="flat"), X - 6.0, Yd)
    dribble(img, c, X, 34.3, u, dirx=-1, stride=.3, ahead=.7)
    put(img, c, hero(view="back", pose="run", phase=u * 2.2, gloves=False), X, 34.6, shadow_on=False)
    p, _ = c.p((X - 6.0, Yd, 2.6)); over_head(img, p[0], p[1] + 20, 84, s=1.0)
    p, _ = c.p((11.0, 34.4, 2.4)); label(img, p, "OFF HIS LINE", col=R_)
    p, _ = c.p((0.0, 34.0, 2.6)); label(img, p, "EMPTY", col=YLW, size=20)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "89'")
    return img


def s18_leo_up(u, T):
    """looking back at our goal: Leo, in the orange gloves, leaves it and sprints up toward us"""
    X = lerp(103.5, 90.0, ease_in_out(u / T) * .7 + .3 * u / T)
    c = Cam((X - 9.0, 37.0, 1.6), (X + 4.0, 34.0, .9), fov=46)
    img = pitch(c)
    goal(img, c, GX, -1)
    put(img, c, leo(pose="run", phase=u * 3.2, gloves=True, mouth="open"), X, 34.0)
    p, _ = c.p((GX, 34.0, 2.9)); label(img, p, "EMPTY", col=R_)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "89'")
    return img


def s19_tactic(u, T):
    """top-down tactical board on the navy: three options drawn one after another"""
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 330, FW - 70, 1060
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(36, 112, 62), outline=OL, width=6)
    for i in range(8):
        if i % 2:
            d.rectangle([x0 + 6, y0 + 6 + i * (y1 - y0) / 8, x1 - 6, y0 + (i + 1) * (y1 - y0) / 8], fill=(40, 124, 68))
    W = lambda X, Y: (lerp(x0 + 20, x1 - 20, Y / 68), lerp(y0 + 20, y1 - 20, X / 60))   # X 0..60 top->bottom
    gx0, gy0 = W(0, 28.5); gx1, _ = W(0, 39.5)
    d.rectangle([gx0, y0 - 8, gx1, y0 + 6], fill=C_W)                                      # their goal at the top
    a, b = W(16.5, 14), W(0, 54)
    d.rectangle([a[0], y0 + 6, b[0], a[1]], outline=C_W, width=3)
    d.line([(x0 + 6, W(52.5, 0)[1]), (x1 - 6, W(52.5, 0)[1])], fill=C_W, width=3)
    def dot(X, Y, col, n, ring=None):
        p = W(X, Y)
        d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=col, outline=OL, width=4)
        d.text(p, str(n), font=font(800, 20), fill=OL if sum(col) > 400 else C_W, anchor="mm")
        if ring:
            d.ellipse([p[0] - 32, p[1] - 32, p[0] + 32, p[1] + 32], outline=ring, width=4)
    leoX = lerp(58, 44, clamp(u / T))
    dot(10, 34, (150, 100, 210), 1)
    dot(21, 33 + 2 * math.sin(u * 3), (30, 30, 38), 11)
    dot(27, 34, (40, 168, 74), 0, ring=YLW)
    dot(leoX, 20, (128, 128, 140), 9)
    hp = W(27, 34)
    for i, (t0, lab, col) in enumerate(((.2, "SHOOT", YLW), (1.0, "DRIBBLE", TEAL), (1.8, "PASS", (250, 140, 60)))):
        k = clamp((u - t0) / .6)
        if k <= 0:
            continue
        if lab == "SHOOT":
            pts = [W(lerp(27, 0, s), lerp(34, 33, s)) for s in [j / 20 for j in range(int(20 * k) + 1)]]
            pts = [(x + 60 * math.sin(math.pi * j / 20), y) for j, (x, y) in enumerate(pts)]
        elif lab == "DRIBBLE":
            pts = [W(lerp(27, 15, s), 34 - 9 * math.sin(math.pi * s)) for s in [j / 20 for j in range(int(20 * k) + 1)]]
        else:
            pts = [W(lerp(27, leoX - 6, s), lerp(34, 20, s)) for s in [j / 20 for j in range(int(20 * k) + 1)]]
        if len(pts) > 1:
            d.line(pts, fill=OL, width=14); d.line(pts, fill=col, width=8)
            ex, ey = pts[-1]
            d.text((ex, ey - 34), lab, font=font(800, 30), fill=col, anchor="mm", stroke_width=5, stroke_fill=OL)
    return img


def s20_vote(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([70, 330, FW - 70, 396], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
    words = ["SHOOT", "DRIBBLE", "PASS"]
    wi = int(u / 1.1) % 3
    word = words[wi]
    n = int(len(word) * clamp((u % 1.1) / .5))
    d.text((104, 363), word[:n] + ("|" if int(u * 4) % 2 else ""), font=font(800, 30), fill=YLW, anchor="lm")
    for i, (x, lab, col, sub) in enumerate(((130, "SHOOT", YLW, "KAI MAY GET BACK"), (360, "DRIBBLE", TEAL, "DANTE IS 84"), (590, "PASS", (250, 140, 60), "LOSE IT = EMPTY GOAL"))):
        k = spring(u - i * .12, 13, 7) if u > i * .12 else 0
        if k < .05:
            continue
        w, h = 200 * k, 300 * k
        y = 640
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18, fill=(14, 20, 50), outline=col, width=6)
        if k > .7:
            mini = {"SHOOT": hero(view="back", pose="kick", phase=.6, gloves=False), "DRIBBLE": hero(pose="run", phase=.25, gloves=False),
                    "PASS": leo(pose="run", phase=.3, gloves=True)}[lab]
            paste(img, mini, 5, x, y + 60)
            d = ImageDraw.Draw(img)
            d.text((x, y + 110), lab, font=font(800, 34), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL)
            d.text((x, y + 180), sub, font=font(700, 16), fill=(200, 205, 225), anchor="mm")
    secs = 59 - int(u)
    d.rounded_rectangle([FW / 2 - 190, 880, FW / 2 + 190, 930], 12, fill=(200, 40, 50))
    d.text((FW / 2, 905), f"VOTE CLOSES IN 23:59:{secs:02d}", font=font(800, 22), fill=C_W, anchor="mm")
    return img


def s_outro(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / .4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 15", font=font(800, max(8, int(90 * k))), fill=YLW, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.3
    bx, by = FW / 2, 720
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=(60, 60, 72) if tapped else (254, 44, 85), outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - .4) / .8)))
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10)
    return img


SCENE_FNS = [s01_hook, s02_doctor, s03_fix, s04_leo, s05_tunnel, s06_cards, s07_vs, s08_rule, s09_past_leo, s10_save1,
             s11_goal, s12_ht, s13_gloves, s14_striker, s15_kai, s16_clock, s17_ots, s18_leo_up, s19_tactic, s20_vote]
SCENES = [(LINES[i][0], LINES[i][1] - LINES[i][0], f) for i, f in enumerate(SCENE_FNS)] + [(PLAN_END, TOTAL - PLAN_END, s_outro)]

_VO = os.path.join(HERE, "vo", "lines.json")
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


def frame(t):
    i = 0
    for k, s in enumerate(STARTS):
        if t >= s:
            i = k
    s0, T, fn = SCENES[i]
    img = fn(t - s0, T).convert("RGBA")
    banner(img, EP)
    if t < CAP_END:
        caption_at(img, t)
    return img.convert("RGB")


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    for i, (s0, T, fn) in enumerate(SCENES[:-1]):
        fr = [.5]
        if fn in (s01_hook, s02_doctor, s03_fix, s15_kai, s11_goal, s13_gloves):
            fr = [.2, .8] if fn is not s01_hook else [.05, .5, .9]
        for f in fr:
            picks.append((i + 1, s0 + T * f, LINES[i][2].replace(" / ", " ").replace("/", " ")))
    per = 8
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
        sheet.save(os.path.join(out, f"EP14_storyboard_{sh // per + 1}.png"))
        print("sheet", sh // per + 1)


if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        storyboard(sys.argv[2])
    elif sys.argv[1] == "frames":
        for t in sys.argv[3].split(","):
            frame(float(t)).save(os.path.join(sys.argv[2], f"t{float(t):05.1f}.png"))
