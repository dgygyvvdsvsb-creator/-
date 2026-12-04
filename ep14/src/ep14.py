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
    (32.6, 35.8, "DANTE AGAIN. / LOW AND HARD. / YOU DIVE… / TOO LATE. / ZERO–ONE.", {"HARD.", "LATE.", "ZERO–ONE."}, R_),
    (35.8, 38.6, "LEO SHRUGS. / \"YOUR GOAL, / KEEPER.\"", {"SHRUGS.", "KEEPER.\""}, R_),
    (38.6, 41.0, "FORTY-FOURTH MINUTE. / ONE MINUTE / TO HALF-TIME.", {"FORTY-FOURTH", "HALF-TIME."}, YLW),
    (41.0, 44.0, "DANTE SHOOTS AGAIN. / YOU CATCH IT. / CLEAN.", {"CATCH", "CLEAN."}, G_),
    (44.0, 47.6, "BALL DOWN. / YOU LOOK UP. / DANTE IN FRONT. / KAI / OFF HIS LINE.", {"DANTE", "OFF"}, YLW),
    (47.6, 51.4, "AND LEO… / FOR THE FIRST TIME… / HE'S RUNNING. / CALLING FOR IT.", {"FIRST", "RUNNING."}, G_),
    (51.4, 55.0, "SHOOT IT LONG? / TAKE DANTE ON? / OR PASS TO LEO?", {"SHOOT", "TAKE", "PASS"}, YLW),
    (55.0, 58.0, "SHOOT, DRIBBLE / OR PASS? / COMMENT BELOW.", {"SHOOT,", "DRIBBLE", "PASS?"}, YLW),
]
PLAN_END = 58.0
TOTAL = 61.0

_BG = {}


def ease(x):
    return ease_in_out(clamp(x))


HERE = os.path.dirname(os.path.abspath(__file__))     # (the star imports above overwrite HERE with EP13's folder)
import lowdive


# ================================================================== 2D staging helpers (EP11–EP13 look)
# The pitch starts at y = 560 (horizon of night_stadium). Depth rule used everywhere:
#   sprite scale  s(y) = (y - 560) / 45   (a player whose feet are at y)
#   goal height   = 1.2 x keeper height = 37 * s ;  goal width = 2 x height
#   ball diameter = 0.3 * s * 13 px
F_, HC = 900.0, 2.18          # focal length (px) and camera height (m): one camera model for every pitch shot
H = 560.0                      # horizon line on screen
GOAL_W, GOAL_H = 3.6, 1.8      # youth goal: height = 1.2 x a keeper (1.5 m), width = 2 x height
BOARDS_BEHIND = 4.0            # metres from the goal line to the advertising boards


def y_of(dm):
    return H + F_ * HC / dm


def d_of(y):
    return F_ * HC / max(1.0, y - H)


def x_of(X, dm, cx=FW / 2):
    return cx + F_ * X / dm


def sc(y):
    """sprite scale for a player whose feet are at screen y (1.5 m kid = 31 art px)"""
    return max(.6, (y - H) * 1.5 / (31 * HC))


def spr(img, sp, s, x, by, rot=0, alpha=1.0):
    w, h = max(1, round(sp.width * s)), max(1, round(sp.height * s))
    im = sp.resize((w, h), Image.NEAREST)
    if rot:
        im = im.rotate(rot, resample=Image.NEAREST, expand=True)
    if alpha < 1:
        im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    img.alpha_composite(im, (int(x - im.width / 2), int(by - im.height)))
    return im


def P2(img, sp, x, by, k=1.0, sh=True, rot=0):
    """a player standing at screen x with his feet at by, sized by depth"""
    s = sc(by) * k
    if sh:
        shadow(img, x, by - 2, 15 * s, 4 * s, 100)
    return spr(img, sp, s, x, by + 2 * s, rot=rot)       # +2 art px: empty margin under the boots


def ball2(img, x, gy, z=0.0, k=1.0):
    """ball (0.22 m) on the ground at depth gy, lifted z px; shadow shrinks with height"""
    s = 0.22 * F_ / d_of(gy) / 13 * k
    shadow(img, x, gy, 12 * s * max(.3, 1 - z / 400), 3 * s, 90)
    draw_ball(img, x, gy - z, s)


def goal2(img, cx, by, **kw):
    """goal standing on the goal line at screen y = by, real size for its depth"""
    dm = d_of(by)
    h, w = GOAL_H * F_ / dm, GOAL_W * F_ / dm
    goal_front(img, cx, by, w, h, depth=max(8, h * .2), **kw)
    return h


def gline(img, pts, cx=FW / 2, w=0.12):
    """a white line on the grass through world points (X lateral m, distance m)"""
    d = ImageDraw.Draw(img)
    sp = [(x_of(X, dm, cx), y_of(dm)) for X, dm in pts if dm > .4]
    for (p0, p1), (X, dm) in zip(zip(sp, sp[1:]), pts[1:]):
        d.line([p0, p1], fill=W_, width=max(2, int(F_ * w / max(dm, .6))))


_WIDE = {}


def stadium(boards=566):
    """the creator's reference pitch (style_refs, remi_sport): navy top, tiers of big colourful pixel fans,
    red/white ad band at `boards`, then saturated striped grass that widens toward us"""
    boards = int(boards)
    key = ("st", boards)
    if key not in _WIDE:
        sys.path.append(os.path.join(HERE, "..", "..", "ep6", "src"))
        import persp
        img = persp.backdrop(hor=boards, stadium=True).convert("RGBA")
        d = ImageDraw.Draw(img)
        dm, i = d_of(boards + 2), 0                  # mowing stripes 3 m deep, true perspective
        while True:
            y0, y1 = y_of(dm), y_of(max(.5, dm - 3))
            d.rectangle([0, int(y0), FW, int(y1) + 1], fill=(42, 150, 72) if i % 2 else (36, 132, 60))
            if y1 >= FH:
                break
            dm -= 3; i += 1
            if dm <= .5:
                break
        d.rectangle([0, boards - 4, FW, boards + 2], fill=W_)
        _WIDE[key] = img
    return _WIDE[key].copy()


def goal_bg(cx, gy, box=True, spot=True):
    """background for any shot with a goal: boards 4 m behind the goal line, goal line, 5.5 m box, 16.5 m box"""
    D = d_of(gy)
    img = stadium(y_of(D + BOARDS_BEHIND))
    hw = GOAL_W / 2
    gline(img, [(-60, D), (60, D)], cx)
    if box:
        for depth, ext in ((5.5, 5.5), (16.5, 16.5)):
            if D - depth > .5:
                gline(img, [(-hw - ext, D), (-hw - ext, D - depth), (hw + ext, D - depth), (hw + ext, D)], cx)
            else:
                for sgn in (-1, 1):
                    gline(img, [(sgn * (hw + ext), D), (sgn * (hw + ext), .6)], cx)
        if spot and D - 11 > 4:
            x, y = x_of(0, D - 11, cx), y_of(D - 11)
            r = max(2, F_ * .11 / (D - 11))
            ImageDraw.Draw(img).ellipse([x - r * 2, y - r, x + r * 2, y + r], fill=W_)
    goal2(img, cx, gy)
    return img


def stadium_pan(off):
    """side tracking shot: same reference pitch (horizontal mowing stripes); the crowd strip scrolls
    with the camera (parallax), small grass marks slide past faster near us"""
    if "pan" not in _WIDE:
        a = stadium(566)
        w = Image.new("RGBA", (FW * 2, FH))
        w.paste(a, (0, 0)); w.paste(a.transpose(Image.FLIP_LEFT_RIGHT), (FW, 0))
        _WIDE["pan"] = w
    o = int(off * .5) % FW
    img = _WIDE["pan"].crop((o, 0, o + FW, FH))
    top = _WIDE["pan"].crop((0, 566, FW, FH))           # grass stays put (stripes run along the pitch)
    img.paste(top, (0, 566))
    d = ImageDraw.Draw(img)
    rr = random.Random(3)
    for _ in range(70):                                  # grass marks at random depths, speed ~ 1/distance
        y = rr.uniform(600, FH)
        k = (y - H) / (FH - H)
        x = (rr.uniform(0, 3000) - off * 1.8 * k) % (FW + 200) - 100
        w = 10 + 30 * k
        d.rectangle([x, y, x + w, y + 3 + 4 * k], fill=(30, 118, 52))
    return img


def touch_lines(img, off, X0=6.0, py=1200):
    """side tracking from the near touchline: the halfway line (runs away from us, converges to the horizon)
    and the centre circle slide past with the camera. off = screen shift at the runner's depth (py)."""
    camX = off * d_of(py) / F_
    Xl = X0 - camX
    gline(img, [(Xl, dm) for dm in (1.2, 2, 4, 8, 16, 32, 70)])
    pts = [(Xl + 9.15 * math.cos(t), 34 + 9.15 * math.sin(t)) for t in [i / 40 * math.tau for i in range(41)]]
    gline(img, pts, w=.16)


def ease(x):
    return ease_in_out(clamp(x))


def einar_lying(mouth="sad"):
    return lying_of(einar, mouth=mouth)


def stadium_vip():
    if "vip" not in _WIDE:
        _WIDE["vip"] = night_stadium(vip=True).convert("RGBA")
    return _WIDE["vip"].copy()


def rainfx(img, u, a=70, n=150, speed_=1500):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(5)
    for _ in range(n):
        x0, y0, L_ = rr.randint(-60, FW), rr.randint(0, FH), rr.randint(18, 36)
        y = (y0 + u * speed_) % (FH + 60) - 60
        d.line([(x0, y), (x0 + L_ * .25, y + L_)], fill=(200, 215, 240, int(a * .55)), width=2)


def scorebug(img, score="0–0", clock="12'", ht=False, col=None):
    d = ImageDraw.Draw(img)
    x, y = 24, 330
    d.rounded_rectangle([x, y, x + 270, y + 50], 10, fill=(14, 16, 26), outline=YLW, width=3)
    d.rectangle([x + 8, y + 12, x + 30, y + 38], fill=(128, 128, 140)); d.rectangle([x + 240, y + 12, x + 262, y + 38], fill=ORANGE)
    d.text((x + 135, y + 25), f"S {score} D", font=font(800, 24), fill=C_W, anchor="mm")
    d.rounded_rectangle([x + 280, y, x + 390, y + 50], 10, fill=col or (200, 40, 50))
    d.text((x + 335, y + 25), "HALF-TIME" if ht else clock, font=font(800, 18 if ht else 22), fill=C_W, anchor="mm")


def vote_bar(img, u):
    d = ImageDraw.Draw(img)
    y = 300
    d.rounded_rectangle([60, y, FW - 60, y + 54], 14, fill=(14, 16, 30), outline=OL, width=4)
    w = (FW - 128) * clamp(.35 + u * 1.5)
    d.rounded_rectangle([64, y + 4, 64 + w, y + 50], 11, fill=TEAL)
    d.text((90, y + 27), "KEEP 100%", font=font(800, 26), fill=OL, anchor="lm")
    d.text((FW - 84, y + 27), "GIVE 0%", font=font(800, 22), fill=C_W, anchor="rm", stroke_width=3, stroke_fill=OL)


def by_goal(u, mouth_e="sad", hero_mouth="sad", bastian_pose=None, bx=360, v=0.0, bview=None, bmouth="flat"):
    """EP13 c19: in front of our goal — Einar on the goal line, the hero kneeling next to him (+ Bastian)"""
    gy = 1000
    img = goal_bg(FW / 2, gy)
    P2(img, einar_lying(mouth_e), 300, 1100, sh=False)
    shadow(img, 300, 1098, 300, 40, 110)
    if bastian_pose:
        view = bview or ("back" if bastian_pose.startswith("kneel") else "front")
        P2(img, bastian(pose=bastian_pose, phase=v * 2, view=view, mouth=bmouth), bx, 1215)
    P2(img, hero(pose="kneel", gloves=True, mouth=hero_mouth, look=1 if bastian_pose is None else 0), 540, 1120)
    return img


# ================================================================== scenes  f(u, T) -> RGBA
def s01_hook(u, T):
    """3 cuts — (EP13 c01) Bastian sprints at us / (c19) Einar + hero by the goal / (c03) wide broadcast"""
    k = min(2, int(u / (T / 3))); v = u - k * T / 3; tt = T / 3
    if k == 0:                                         # sprinting at the camera: feet 760 -> 1180, grows
        img = goal_bg(FW / 2 + 120, 700)
        y = lerp(930, 1230, v / tt)
        P2(img, bastian(pose="run", phase=u * 3.4, mouth="open"), FW / 2 - 20, y)
        rainfx(img, u)
    elif k == 1:
        img = by_goal(u, "open" if int(u * 6) % 2 else "sad", "open")
        rainfx(img, u)
        img = cam(img, 1 + .06 * v / tt, FW / 2, 1000)
    else:                                              # elevated wide: he crosses the pitch toward the goal (top right)
        img = goal_bg(560, 640)
        P2(img, einar_lying(), 540, 662, sh=False)
        P2(img, hero(pose="kneel"), 600, 668)
        x, y = lerp(140, 420, v / tt), lerp(980, 820, v / tt)
        P2(img, bastian(view="side", pose="run", phase=u * 3.4), x, y)
        rainfx(img, u)
    vote_bar(img, u)
    return img


def s02_doctor(u, T):
    """(EP13 c13) side-on tracking run -> (c19) he kneels behind Einar, hands on the knee, Einar screams"""
    if u < 1.6:
        off = u * 900
        img = stadium_pan(off)
        touch_lines(img, off)
        P2(img, bastian(view="side", pose="run", phase=u * 3.6, mouth="flat"), 360, 1190)
        speed(img, 140, 1000, n=14, a=80, r0=60, r1=300, seed=14)
        rainfx(img, u)
        return img
    v = u - 1.6
    touch = 1.0
    pose = "walk" if v < .3 else ("kneel" if v < .6 else "kneelreach")
    bx = lerp(120, 230, clamp(v / .3))
    img = by_goal(u, "open" if v >= touch else "sad", "open" if v >= touch else "sad", bastian_pose=pose, bx=bx, v=v)
    rainfx(img, u)
    dx, dy = shake(v, touch, .3, 14)
    img = cam(img, 1 + .05 * ease(v / (T - 1.6)), FW / 2, 1000, dx, dy)
    if touch <= v < touch + .1:
        img = flash(img, .45, (255, 50, 50))
    return img


def two_faces(u, left_fn, right_fn, talk_left=True):
    """(EP13 c04) straight frontal: two big faces side by side"""
    img = stadium()
    for i, (fn, x) in enumerate(((left_fn, 200), (right_fn, 520))):
        talking = (i == 0) == talk_left
        mouth = ("open" if int(u * 7) % 2 else "flat") if talking else "sad"
        sp = fn(mouth=mouth, blink=(int(u * 3 + i) % 7 == 0))
        spr(img, sp, 14, x, 1260 + int(2 * math.sin(u * 3 + i)))
    rainfx(img, u, 60)
    return img


def s03_fix(u, T):
    """two faces (Bastian talks) -> frontal: the stretcher crosses right -> left, Bastian walks behind it"""
    if u < 1.9:
        img = by_goal(u, "sad", "sad", bastian_pose="kneel", bx=230, bview="front", bmouth="open" if int(u * 7) % 2 else "flat")
        rainfx(img, u)
        return cam(img, 1.25 + .05 * u, 300, 1080)
    v = u - 1.9
    gy = 900
    img = goal_bg(600, gy)
    P2(img, hero(pose="stand", gloves=True, mouth="sad", look=-1), 620, 960)                 # watching, by the goal
    x = lerp(560, 160, v / (T - 1.9))
    P2(img, bastian(view="sideL", pose="walk", phase=v * 1.8), x - 150, 1030)                                # leading the way
    stretcher2(img, x, 1120, v)
    rainfx(img, u)
    return img


def stretcher2(img, x, by, v):
    s = sc(by)
    half = 18 * s
    P2(img, medic(dark=False, view="sideL", pose="carry", phase=v * 1.8), x + half + 2 * s, by)          # back medic (right)
    y = by - 16 * s
    d = ImageDraw.Draw(img)
    d.rectangle([x - half, y - 2 * s, x + half, y + s], fill=OL)
    d.rectangle([x - half + s, y - s, x + half - s, y], fill=(220, 90, 70))
    spr(img, einar_lying("sad"), s * .72, x, y + 3 * s)
    P2(img, medic(dark=True, view="sideL", pose="carry", phase=v * 1.8 + .5), x - half - 2 * s, by)      # front medic (left)


def s04_leo(u, T):
    """(EP13 c04 framing) frontal: Leo walks in from the right, bumps the hero's shoulder, walks on out of frame left"""
    img = goal_bg(FW / 2, 780)
    bump = T * .5
    hx = 290 + (16 * math.sin(clamp((u - bump) / .25) * math.pi) * -1 if bump <= u < bump + .25 else 0)
    if u < bump:
        lx = lerp(700, 500, u / bump)
    else:
        lx = 500 - (u - bump) * 300
    P2(img, leo_angry(view="sideL", pose="walk", phase=u * 1.8), lx, 1140)                                   # a step behind him
    P2(img, hero(pose="stand", gloves=True, mouth="sad", look=1 if u < bump else -1), hx, 1200)
    rainfx(img, u)
    dx, dy = shake(u, bump, .2, 8)
    return cam(img, 1.0, dx=dx, dy=dy)


def s05_tunnel(u, T):
    """frontal on the stand: the tunnel lights up, two players walk out toward us (they grow with depth)"""
    img = stadium()
    d = ImageDraw.Draw(img)
    lit = clamp(u / .5)
    d.rectangle([240, 400, 480, 566], fill=(46, 48, 64), outline=OL, width=5)
    d.rectangle([272, 440, 448, 566], fill=(int(18 + 220 * lit), int(18 + 200 * lit), int(26 + 150 * lit)))
    d.text((FW / 2, 420), "GUARDIAN", font=font(800, 22), fill=ORANGE, anchor="mm")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(272, 566), (448, 566), (620, 1000), (100, 1000)], fill=(255, 230, 170, int(70 * lit)))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(30)))
    w = clamp((u - .4) / (T - .4))
    y = lerp(600, 980, w)
    P2(img, kai(pose="walk", phase=u * 1.7 + .5), FW / 2 + 12 * sc(y), y - 6)
    P2(img, dante(pose="walk", phase=u * 1.7), FW / 2 - 12 * sc(y), y)
    rainfx(img, u, 50)
    return img


def card_flyin(img, u, t0, cx, cy, name, ovr, col, face, pos, sub, s=1.4):
    k = spring(u - t0, 14, 7) if u > t0 else 0
    if k < .05:
        return
    yy = lerp(FH + 300, cy, clamp(k, 0, 1.15))
    n = int(ovr * clamp((u - t0 - .2) / .6))
    rating_card(img, cx, yy, name, n, col, face, s=s, pos=pos, glow=col if u - t0 > .5 else None)
    d = ImageDraw.Draw(img)
    d.text((cx, yy + 190), sub, font=font(800, 26), fill=C_W, anchor="mm", stroke_width=4, stroke_fill=OL)


def s06_cards(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 400), "BLOCK D", font=font(800, 54), fill=ORANGE, anchor="mm", stroke_width=6, stroke_fill=OL)
    card_flyin(img, u, .1, 200, 700, "DANTE ROSSI", 84, (200, 110, 40), face_of(dante), "ST", "THE BULL")
    card_flyin(img, u, T * .5, 520, 700, "KAI LUND", 79, (150, 100, 210), face_of(kai), "GK", "THE SWEEPER")
    return cam(img, 1 + .06 * u / T, FW / 2, 700)


def s07_vs(u, T):
    """(EP12 p05) VS screen: Block D on top, Block S below, red plaque"""
    img = new((120, 18, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 700, FW, FH], fill=(30, 34, 46))
    d.rectangle([0, 690, FW, 710], fill=C_W)
    d.text((FW / 2, 340), "BLOCK D", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for i, (x, sp, n) in enumerate(((250, dante(mouth="smile"), 84), (470, kai(), 79))):
        k = spring(u - .1 * i, 14, 7)
        yy = lerp(300, 640, clamp(k, 0, 1.1))
        paste(img, sp, 7, x, yy)
        d.text((x, yy + 26), f"{['DANTE', 'KAI'][i]} {n}", font=font(800, 26), fill=C_Y, anchor="mm", stroke_width=4, stroke_fill=OL)
    k = spring(u - .4, 16, 6) if u > .4 else 0
    if k > .05:
        d.text((FW / 2, 770), "2 VS 2", font=font(800, max(10, int(100 * min(k, 1.2)))), fill=C_Y, anchor="mm", stroke_width=8, stroke_fill=OL)
    d.text((FW / 2, 860), "BLOCK S", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    for i, (x, sp, n) in enumerate(((250, hero(gloves=True), 81), (470, leo(), 80))):
        k = spring(u - .25 - .1 * i, 14, 7) if u > .25 + .1 * i else 0
        if k > .05:
            yy = lerp(1500, 1110, clamp(k, 0, 1.1))
            paste(img, sp, 7, x, yy)
            d.text((x, yy + 26), f"{['YOU', 'LEO'][i]} {n}", font=font(800, 26), fill=C_Y, anchor="mm", stroke_width=4, stroke_fill=OL)
    st = T * .55
    dx = dy = 0
    if u > st:
        k2 = min(1.15, spring(u - st, 18, 6))
        dx, dy = shake(u, st + .12, .25, 14)
        plaque(img, 1185, "LOSE = YOU GO HOME", R_)
    return cam(img, 1 + .05 * u / T, FW / 2, 700, dx=dx, dy=dy)


def s08_rule(u, T):
    """(EP13 p18) the masked screen + a board: HALF-TIME · SWAP; glove and boot icons trade places"""
    img = new(); wall(img, FH)
    mask_face(img, FW / 2, 520, 7, tint=True)
    d = ImageDraw.Draw(img)
    board(img, 90, 760, 540, 170, [("HALF-TIME: SWAP", 44, BLUE, 52), ("KEEPER  <>  STRIKER", 28, C_W, 118)])
    k = ease(clamp((u - .7) / 1.0))
    paste(img, face_of(hero), 6, 200, 1230)
    paste(img, face_of(leo), 6, 520, 1230)
    gx, gy = lerp(200, 520, k), 1080 - 80 * math.sin(k * math.pi)
    bx_, by_ = lerp(520, 200, k), 1050 + 60 * math.sin(k * math.pi)
    paste(img, glove_sprite(), 3, gx, gy)
    boot(img, bx_, by_)
    return cam(img, 1 + .04 * u / T, FW / 2, 700)


def boot(img, x, y, s=.8):
    d = ImageDraw.Draw(img)
    P = lambda a, b: (x + a * s, y + b * s)
    d.polygon([P(-40, -30), P(-6, -30), P(-6, 0), P(44, 6), P(44, 24), P(-40, 24)], fill=(30, 30, 38), outline=OL)
    d.rectangle([P(-40, 18), P(44, 24)], fill=(250, 250, 250))


# ---- first half (hero in goal, Leo up front)
def s09_past_leo(u, T):
    """(EP13 c13) side-on tracking: Dante dribbles past Leo, who just stands there"""
    off = u * 700
    img = stadium_pan(off)
    touch_lines(img, off)
    lx = 1000 - u * 330                          # Leo stands still -> slides through the frame with the pitch
    P2(img, leo(pose="stand", look=-1 if lx < 300 else 1), lx, 1150)
    tap = (u * 2.6) % 1
    P2(img, dante(view="side", pose="run", phase=u * 3.2, mouth="open"), 330, 1200)
    ball2(img, 330 + 70 + 50 * ease_out(clamp(tap / .6)), 1200)
    speed(img, 120, 1000, n=12, a=80, r0=60, r1=300, seed=9)
    rainfx(img, u, 50)
    scorebug(img, "0–0", "12'")
    return img


def s10_save1(u, T):
    """(EP13 c12) over Dante's shoulder: our goal ahead, the hero rushes out and spreads big — SAVE"""
    img = goal_bg(FW / 2, 640)
    d = ImageDraw.Draw(img)
    shot = 2.05                                       # SAVE! lands on the word
    ky = lerp(648, 760, ease(u / shot))                # he comes off his line toward us
    P2(img, hero(pose="run" if u < shot - .25 else "spread", phase=u * 3, gloves=True, mouth="open" if u > shot else "flat"), FW / 2 + 10, ky)
    dy_ = lerp(0, 40, clamp(u / shot))
    if u < shot:
        tap = (u * 2.6) % 1
        ball2(img, 440, 1222 - dy_ * .5 - 22 * ease_out(clamp(tap / .6)))
    else:
        v = u - shot
        if v < .16:
            gy = lerp(1222 - dy_ * .5, ky, v / .16); x = lerp(440, FW / 2 + 10, v / .16)
            ball2(img, x, gy, z=lerp(0, 70, v / .16))
        else:
            w = v - .16
            ball2(img, FW / 2 + 10 - 900 * w, ky + 40 * w, z=70 + 500 * w - 900 * w * w)
        if .16 <= v < .45:
            glow_ring(img, FW / 2 + 10, ky - 80, 40 + 300 * (v - .16), .8 * (1 - (v - .16) / .29), (255, 255, 210))
    spr(img, dante(view="back", pose="run" if u < shot - .2 else "kick", phase=u * 3 if u < shot - .2 else clamp((u - shot + .2) / .4)), sc(1262), 250, 1262 - dy_ * .5)
    rainfx(img, u, 50)
    scorebug(img, "0–0", "24'")
    if u > shot + .2:
        k = spring(u - shot - .2, 16, 6)
        d = ImageDraw.Draw(img)
        d.text((FW / 2, 500), "SAVE!", font=font(800, max(10, int(110 * min(k, 1.2)))), fill=G_, anchor="mm", stroke_width=9, stroke_fill=OL)
    dx, dy = shake(u, shot + .16, .25, 12)
    return cam(img, 1.0, dx=dx, dy=dy)


def s11_goal(u, T):
    """frontal on our goal: Dante hits it low and hard first time, the hero dives — the ball beats his glove
    into the bottom corner, the net bulges -> 0-1, card 81 -> 77"""
    gy = 980
    img = goal_bg(FW / 2, gy)
    s = sc(gy)
    kick, line, net = 2.15, 2.75, 2.95                    # timed to the voice: 'you dive… too late. zero-one'
    post = FW / 2 + 300
    # ball path: Dante's foot -> just past the glove on the goal line -> back of the net
    if u < kick:
        bx, bgy, z = 330, 1165, 0
    elif u < line:
        w = (u - kick) / (line - kick); bx, bgy, z = lerp(330, post, w), lerp(1165, gy + 4, w), 26 * math.sin(math.pi * w * .8)
    elif u < net:
        w = (u - line) / (net - line); bx, bgy, z = lerp(post, post + 14, w), lerp(gy + 4, gy - 30, w), 14 * (1 - w)
    else:
        bx, bgy, z = post + 14, gy - 30, 0
    inside = u >= line
    if inside:
        bul = 10 * math.exp(-(u - net) * 5) * abs(math.sin((u - net) * 18)) if u >= net else 0
        ball2(img, bx, bgy - bul, z)
        goal2(img, FW / 2, gy)                              # net over the ball once it has crossed the line
    # keeper: ready -> dive to his left (screen right) -> on the grass, the ball past him
    take = kick + .08
    land = line + .2
    if u < take:
        P2(img, hero(pose="ready", gloves=True, mouth="flat"), FW / 2, gy)
    elif u < land:
        f = clamp((u - take) / (land - take))
        cxb = lerp(FW / 2, FW / 2 + 150, ease_out(f))
        lift = .3 * F_ / d_of(gy) * math.sin(math.pi * f)
        ang = lerp(-20, -88, ease_out(clamp(f * 1.6)))
        sp = hero(pose="reach", gloves=True, mouth="open").rotate(ang, resample=Image.NEAREST, expand=True)
        shadow(img, cxb, gy - 2, 34 * s, 5 * s, 110)
        spr(img, sp, s, cxb, gy + 2 * s - lift)
    else:
        sp = hero(pose="reach", gloves=True, mouth="sad").rotate(-90, resample=Image.NEAREST, expand=True)
        shadow(img, FW / 2 + 150, gy + 4 * s, 34 * s, 5 * s, 110)
        spr(img, sp, s, FW / 2 + 150, gy + 8 * s)
    if not inside:
        ball2(img, bx, bgy, z)
    # Dante, from behind, bottom left: run-up, strike, then arms up
    dpose = "run" if u < kick - .15 else ("kick" if u < net + .3 else "celebrate")
    P2(img, dante(view="back", pose=dpose, phase=u * 3 if dpose == "run" else clamp((u - kick + .15) / .4)),
       lerp(120, 185, clamp(u / kick)), lerp(1260, 1215, clamp(u / kick)))
    if kick <= u < kick + .1:
        glow_ring(img, 330, 1150, 30 + 300 * (u - kick), .7, (255, 255, 210))
    rainfx(img, u, 50)
    scorebug(img, "0–1" if u >= net else "0–0", "38'")
    if net <= u < net + .1:
        img = flash(img, .3, (255, 60, 60))
    k = spring(u - net - .6, 14, 7) if u > net + .6 else 0
    if k > .05:
        rating_card(img, 150, lerp(1500, 640, clamp(k, 0, 1.1)), "YOU", 81 if u < net + 1.05 else 77,
                    (170, 60, 60) if u > net + 1.05 else GOLD, face_of(hero), s=1.0)
    ddx, ddy = shake(u, net, .3, 16)
    return cam(img, 1.0 + .03 * u / T, FW / 2, 1000, dx=ddx, dy=ddy)


def s12_shrug(u, T):
    """(EP13 c04) two faces: Leo talks (shrugs), the hero listens"""
    img = stadium()
    for i, (fn, x) in enumerate(((leo_angry, 200), (hero, 520))):
        talking = i == 0
        mouth = ("open" if int(u * 7) % 2 else "smile") if talking else "sad"
        kw = {"gloves": True} if fn is hero else {}
        sp = fn(mouth=mouth, blink=(int(u * 3 + i) % 7 == 0), **kw)
        lift = int(10 * math.sin(clamp((u - .3) / .5) * math.pi)) if talking else 0     # the shrug
        spr(img, sp, 14, x, 1260 + int(2 * math.sin(u * 3 + i)) - lift)
    rainfx(img, u, 60)
    scorebug(img, "0–1", "39'")
    return cam(img, 1 + .05 * u / T, FW / 2, 900)


def s13_clock(u, T):
    img = stadium().filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(img)
    k = spring(u, 15, 7)
    w, h = 560 * min(k, 1.1), 260 * min(k, 1.1)
    d.rounded_rectangle([FW / 2 - w / 2, 640 - h / 2, FW / 2 + w / 2, 640 + h / 2], 26, fill=(14, 16, 26), outline=YLW, width=6)
    if k > .7:
        d.text((FW / 2 - 130, 590), "S", font=font(800, 56), fill=(160, 160, 175), anchor="mm")
        d.text((FW / 2, 590), "0–1", font=font(800, 80), fill=C_W, anchor="mm")
        d.text((FW / 2 + 130, 590), "D", font=font(800, 56), fill=ORANGE, anchor="mm")
        sec = 54 + int(u * 3)
        mm, ss = (43, sec) if sec < 60 else (44, sec - 60)
        d.rounded_rectangle([FW / 2 - 110, 650, FW / 2 + 110, 720], 14, fill=(200, 40, 50))
        d.text((FW / 2, 686), f"{mm}:{ss:02d}", font=font(800, 44), fill=C_W, anchor="mm")
    rainfx(img, u, 50)
    return cam(img, 1 + .08 * u / T, FW / 2, 640)


def s14_catch(u, T):
    """(EP13 c12) over Dante's shoulder: he shoots again, the hero catches it clean at the chest"""
    img = goal_bg(FW / 2, 640)
    shot, arrive = .9, 1.3
    kx, ky = FW / 2 + 10, 700
    caught = u >= arrive
    P2(img, hero(pose="catch" if u > shot + .15 else "ready", gloves=True, mouth="flat" if not caught else "smile"), kx, ky)
    s = sc(ky)
    chest = ky - 10 * s                              # gloves at belly height (catch pose hands at art row 22)
    if u < shot:
        tap = (u * 2.6) % 1
        ball2(img, 440, 1222 - 22 * ease_out(clamp(tap / .6)))
    elif not caught:
        w = (u - shot) / (arrive - shot)
        bx = lerp(440, kx, w); gy_ = lerp(1222, ky, w)
        z = lerp(0, ky - chest, w) + 60 * math.sin(math.pi * w)
        ball2(img, bx, gy_, z)
    else:
        ball2(img, kx, ky, ky - chest, k=1.0)
    if arrive <= u < arrive + .3:
        glow_ring(img, kx, chest, 20 + 200 * (u - arrive), .7, (255, 255, 210))
    spr(img, dante(view="back", pose="run" if u < shot - .2 else "kick", phase=u * 3 if u < shot - .2 else clamp((u - shot + .2) / .4)), sc(1262), 250, 1262)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "44'")
    dx, dy = shake(u, arrive, .15, 6)
    return cam(img, 1 + .05 * u / T, FW / 2, 900, dx=dx, dy=dy)


def s15_lookup(u, T):
    """over the KEEPER's shoulder, ball in his gloves: Dante a few metres ahead, Leo out left, Kai far out of his goal"""
    gy = 612                                       # their goal ~36 m away (2 v 2 pitch)
    img = goal_bg(FW / 2, gy, spot=False)
    kai_y = lerp(640, 652, ease(u / T))
    P2(img, kai(pose="ready"), FW / 2 + 40, kai_y)
    label(img, (FW / 2 + 40, kai_y - 70), "OFF HIS LINE", col=R_, size=22)
    ly = 690
    P2(img, leo(pose="stand", mouth="flat"), 150, ly)
    dxp = 430 + 30 * math.sin(u * 2.4)
    P2(img, dante(pose="ready", mouth="flat"), dxp, 900)
    over_head(img, dxp, 900 - 30 * sc(900), 84, s=1.0)
    hero_sp = hero(view="back", pose="stand", gloves=True)
    spr(img, hero_sp, 16, 300, 1470 + int(3 * math.sin(u * 2)))
    ball2(img, 300 + 160, 1262, 0, k=1.0)            # ball at his feet: he has put it down, ready to go
    rainfx(img, u, 50)
    scorebug(img, "0–1", "44'")
    return cam(img, 1 + .06 * u / T, FW / 2, 800)


def s16_leo_run(u, T):
    """(EP13 c13) side-on tracking: Leo sprints up the pitch for the first time, calling for the ball"""
    off = u * 820
    img = stadium_pan(off)
    touch_lines(img, off)
    P2(img, leo(view="side", pose="run", phase=u * 3.4, mouth="open" if int(u * 5) % 2 else "flat"), 360, 1190)
    speed(img, 140, 1000, n=14, a=80, r0=60, r1=300, seed=16)
    if u > .9:
        k = spring(u - .9, 14, 7)
        d = ImageDraw.Draw(img)
        d.text((560, 760), "HERE!", font=font(800, max(10, int(64 * min(k, 1.2)))), fill=YLW, anchor="mm", stroke_width=7, stroke_fill=OL)
    rainfx(img, u, 50)
    scorebug(img, "0–1", "44'")
    return img


def s17_tactic(u, T):
    """top-down board: our goal at the BOTTOM, the hero holds it; three options drawn one after another"""
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 330, FW - 70, 1060
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(36, 112, 62), outline=OL, width=6)
    for i in range(8):
        if i % 2:
            d.rectangle([x0 + 6, y0 + 6 + i * (y1 - y0) / 8, x1 - 6, y0 + (i + 1) * (y1 - y0) / 8], fill=(40, 124, 68))
    L_ = 40.0
    W = lambda X, Y: (lerp(x0 + 20, x1 - 20, Y / 30), lerp(y0 + 20, y1 - 20, X / L_))   # X 0 (their goal) .. 40 (ours)
    for X in (0, L_):
        a, b = W(X, 12), W(X, 18)
        yy = y0 - 2 if X == 0 else y1 - 6
        d.rectangle([a[0], yy, b[0], yy + 8], fill=C_W)
    for X0, X1 in ((0, 7), (L_ - 7, L_)):
        a, b = W(X0, 7), W(X1, 23)
        d.rectangle([a[0], a[1], b[0], b[1]], outline=C_W, width=3)
    mid = W(L_ / 2, 0)[1]
    d.line([(x0 + 6, mid), (x1 - 6, mid)], fill=C_W, width=3)
    d.ellipse([FW / 2 - 70, mid - 70, FW / 2 + 70, mid + 70], outline=C_W, width=3)

    def dot(X, Y, col, n, ring=None):
        p = W(X, Y)
        d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=col, outline=OL, width=4)
        d.text(p, str(n), font=font(800, 20), fill=OL if sum(col) > 400 else C_W, anchor="mm")
        if ring:
            r = 32 + 4 * math.sin(u * 6)
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=ring, width=4)
    leoX = lerp(24, 16, clamp(u / T))
    dot(9, 15, (150, 100, 210), 1)                            # Kai, off his line
    dot(32, 15 + 1.5 * math.sin(u * 3), (30, 30, 38), 11)     # Dante pressing
    dot(38, 15, (40, 168, 74), 0, ring=YLW)                   # you, ball in hand
    dot(leoX, 5, (128, 128, 140), 9)                          # Leo running up the left
    for i, (t0, lab, col) in enumerate(((.2, "SHOOT", YLW), (1.0, "DRIBBLE", TEAL), (1.8, "PASS", (250, 140, 60)))):
        k = clamp((u - t0) / .6)
        if k <= 0:
            continue
        js = [j / 24 for j in range(int(24 * k) + 1)]
        if lab == "SHOOT":
            pts = [W(lerp(38, 0, s), 15 + 5 * math.sin(math.pi * s)) for s in js]
        elif lab == "DRIBBLE":
            pts = [W(lerp(38, 26, s), 15 + 7 * math.sin(math.pi * s)) for s in js]
        else:
            pts = [W(lerp(38, leoX - 4, s), lerp(15, 5, s)) for s in js]
        if len(pts) > 1:
            d.line(pts, fill=OL, width=14); d.line(pts, fill=col, width=8)
            ex, ey = pts[-1]
            ox_, oy_ = {"SHOOT": (0, -34), "DRIBBLE": (70, 0), "PASS": (0, -36)}[lab]
            d.text((ex + ox_, ey + oy_), lab, font=font(800, 30), fill=col, anchor="mm", stroke_width=5, stroke_fill=OL)
    return cam(img, 1 + .06 * u / T, FW / 2, 700)


def s18_vote(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([70, 330, FW - 70, 396], 30, fill=(12, 16, 40), outline=(230, 232, 245), width=4)
    words = ["SHOOT", "DRIBBLE", "PASS"]
    wi = int(u / 1.1) % 3
    word = words[wi]
    n = int(len(word) * clamp((u % 1.1) / .5))
    d.text((104, 363), word[:n] + ("|" if int(u * 4) % 2 else ""), font=font(800, 30), fill=YLW, anchor="lm")
    for i, (x, lab, col, sub) in enumerate(((130, "SHOOT", YLW, ("40 M OUT.", "KAI GETS BACK?")), (360, "DRIBBLE", TEAL, ("DANTE IS 84.", "LOSE IT = GOAL")),
                                            (590, "PASS", (250, 140, 60), ("LEO NEVER", "PASSED TO YOU")))):
        k = spring(u - i * .12, 13, 7) if u > i * .12 else 0
        if k < .05:
            continue
        w, h = 210 * k, 350 * k
        y = 640 + 8 * math.sin(u * 3 + i * 2)
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18, fill=(14, 20, 50), outline=col, width=6)
        if k > .7:
            mini = {"SHOOT": hero(pose="kick", phase=.7, gloves=True), "DRIBBLE": hero(view="side", pose="run", phase=.25, gloves=True),
                    "PASS": leo(view="side", pose="run", phase=.3)}[lab]
            paste(img, mini, 5, x, y + 60)
            d = ImageDraw.Draw(img)
            d.text((x, y + 110), lab, font=font(800, 34), fill=col, anchor="mm", stroke_width=3, stroke_fill=OL)
            for j, ln in enumerate(sub):
                d.text((x, y + 152 + 28 * j), ln, font=font(800, 20), fill=C_W, anchor="mm", stroke_width=3, stroke_fill=OL)
    secs = 59 - int(u)
    d.rounded_rectangle([FW / 2 - 190, 890, FW / 2 + 190, 940], 12, fill=(200, 40, 50))
    d.text((FW / 2, 915), f"VOTE CLOSES IN 23:59:{secs:02d}", font=font(800, 22), fill=C_W, anchor="mm")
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
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10 + 10 * math.sin(u * 5) * clamp(u - 1.2))
    return cam(img, 1 + .04 * u / T, FW / 2, 600)


SCENE_FNS = [s01_hook, s02_doctor, s03_fix, s04_leo, s05_tunnel, s06_cards, s07_vs, s08_rule, s09_past_leo, s10_save1,
             s11_goal, s12_shrug, s13_clock, s14_catch, s15_lookup, s16_leo_run, s17_tactic, s18_vote]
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
        if fn in (s01_hook, s02_doctor, s03_fix, s14_catch, s11_goal, s15_lookup, s04_leo, s09_past_leo):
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
