"""EP13 'Keeper Goes Up' — animated episode (65 s). python3 ep13.py 0.0,3.2,... sheet.png"""
import sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sb13, sb13b, sb13c, sb13d
from sb13d import *
from pitch3d import *

_noop = lambda img, *a, **k: img
for _m in (sb13, sb13b, sb13c, sb13d):
    _m.fin = _noop

LINES = [
    (0.0, 2.0, "YOU VOTED: GO UP. / IT'S NOW / OR NEVER.", {"GO", "UP.", "NOW", "NEVER."}, C_Y),
    (2.0, 5.0, "A GOALKEEPER / LEAVES HIS GOAL / IN THE NINETIETH / MINUTE.", {"GOALKEEPER", "NINETIETH"}, C_Y),
    (5.0, 7.5, "IF THIS CORNER FAILS, / HIS WHOLE TEAM / GOES HOME.", {"FAILS,", "HOME."}, R_),
    (7.5, 9.5, "EVERYONE LAUGHS. / A KEEPER / IN THE BOX?", {"LAUGHS.", "KEEPER"}, C_Y),
    (9.5, 12.0, "LEO TAKES IT. / LEO NEVER / PASSES.", {"NEVER"}, BLUE),
    (12.0, 13.5, "BUT TONIGHT… / HE PASSES.", {"PASSES."}, G_),
    (13.5, 16.5, "YOUR EYES / BURN GREEN. / YOU SEE IT / BEFORE IT LANDS.", {"GREEN.", "BEFORE"}, G_),
    (16.5, 18.5, "YOU JUMP / HIGHER / THAN ANYONE.", {"HIGHER"}, C_Y),
    (18.5, 20.0, "BICYCLE / KICK.", {"BICYCLE", "KICK."}, C_Y),
    (20.0, 22.5, "GOAL. / THE KEEPER / SCORES.", {"GOAL.", "SCORES."}, G_),
    (22.5, 25.5, "ONE–NIL. / TEN SECONDS LEFT. / YOUR GOAL / IS EMPTY.", {"TEN", "EMPTY."}, R_),
    (25.5, 28.5, "CRUZ. / THE FASTEST / PLAYER HERE. / SPRINTING AT IT.", {"FASTEST"}, R_),
    (28.5, 30.5, "YOU'LL NEVER / MAKE IT BACK.", {"NEVER"}, R_),
    (30.5, 33.0, "EINAR THROWS / HIMSELF / IN FRONT / OF THE BALL.", {"EINAR"}, BLUE),
    (33.0, 34.5, "IT SMASHES / INTO HIS KNEE.", {"KNEE."}, R_),
    (34.5, 37.5, "FINAL WHISTLE. / BLOCK S WINS. / BLOCK A / GOES HOME.", {"WINS.", "HOME."}, G_),
    (37.5, 40.0, "YOUR RATING: / EIGHTY-ONE. / TOP FIFTY.", {"EIGHTY-ONE.", "TOP"}, C_Y),
    (40.0, 42.0, "BUT EINAR / DOESN'T GET UP.", {"DOESN'T"}, R_),
    (42.0, 46.5, "THE SCREEN: / INJURED PLAYERS / GO HOME. / UNLESS SOMEONE / GIVES HIM / THEIR POINTS.", {"HOME.", "POINTS."}, R_),
    (46.5, 50.0, "KNOW A DOCTOR / WHO CAN SAVE / HIS KNEE? / NAME HIM BELOW.", {"DOCTOR", "BELOW."}, BLUE),
    (50.0, 53.0, "GIVE EINAR / YOUR POINTS… / AND DROP / TO THE BOTTOM?", {"GIVE", "BOTTOM?"}, C_Y),
    (53.0, 56.0, "OR KEEP THEM… / AND WATCH / HIM LEAVE?", {"KEEP", "LEAVE?"}, BLUE),
    (56.0, 61.0, "GIVE OR KEEP? / AND NAME / THE DOCTOR / WHO SAVES EINAR. / COMMENT BELOW.", {"GIVE", "KEEP?", "DOCTOR"}, C_Y),
]
PLAN_END = 61.0
TOTAL = 64.0

_BG = {}


def still(fn):
    k = fn.__name__
    if k not in _BG:
        _BG[k] = fn().convert("RGBA")
    return _BG[k].copy()


def ease(x):
    return ease_in_out(clamp(x))


def rain_move(img, u, a=70, n=160):
    d = ImageDraw.Draw(img, "RGBA")
    rr = random.Random(5)
    for _ in range(n):
        x0, y0, L_ = rr.randint(-60, FW), rr.randint(0, FH), rr.randint(18, 36)
        y = (y0 + u * 1500) % (FH + 60) - 60
        d.line([(x0, y), (x0 + L_ * .25, y + L_)], fill=(200, 215, 240, a), width=2)


def S(fn, z=0.08, cx=FW / 2, cy=FH / 2, rain=False, hit=None, shake_amp=12, flash_col=None, drift=0):
    """a panel with camera motion: push-in, optional drift, hit (shake + flash) at time `hit`"""
    def f(u, T):
        img = still(fn)
        if rain:
            rain_move(img, u)
        dx, dy = shake(u, hit, .25, shake_amp) if hit is not None else (0, 0)
        img = cam(img, 1 + z * ease(u / T), cx + drift * (u / T), cy, dx, dy)
        if hit is not None and hit <= u < hit + .07:
            img = flash(img, .35, flash_col or (255, 255, 255))
        return img
    f.__name__ = "S_" + fn.__name__
    return f


# ---------------------------------------------------------------- real animations on the pitch
def a_corner(u, T):
    """over Leo's shoulder: the cross flies along the yellow curve to the keeper"""
    cam_ = Cam((-1.0, -4.9, 2.6), (6, 30, -0.5), fov=36)
    if "corner_bg" not in _BG:
        img = scene(cam_)
        goal(img, cam_, 0, 1); flag(img, cam_, 0, 0)
        put_sprite(img, cam_, salas(), 0.8, 34.5)
        for X, Y, fn in ((5, 31, cruz), (6.5, 36, benali), (8, 33.5, ten), (6, 39, einar)):
            put_sprite(img, cam_, fn(), X, Y)
        put_sprite(img, cam_, hero(), 9.5, 30)
        _BG["corner_bg"] = img
    img = _BG["corner_bg"].copy()
    kick = 1.2
    path = lob((0.9, 0.7, 0.1), (9.3, 30, 1.8), 6)
    if u < kick:
        path3d(img, cam_, path, col=(250, 206, 40, ), w=6)
        ball_at(img, cam_, 0.9, 0.7, 0, draw_ball)
        put_sprite(img, cam_, leo(view="back", pose="run", phase=u * 2.5), -0.7 + .4 * (u / kick), -0.6 + .3 * (u / kick), shadow_on=False)
    else:
        k = clamp((u - kick) / 1.1)
        n = int(30 * k)
        path3d(img, cam_, path[:max(2, n + 1)], col=(250, 206, 40), w=6)
        P = path[min(30, n)]
        ball_at(img, cam_, *P, draw_ball)
        put_sprite(img, cam_, leo(view="back", pose="kickL", phase=.8), -0.3, -0.3, shadow_on=False)
    lp = cam_.p((9.5, 30, 2.9))[0]; label(img, lp, "KEEPER")
    rain_move(img, u, 50)
    return img


def a_jump(u, T):
    cam_ = Cam((12.5, 34, 2.0), (0, 34, 0.6), fov=52)
    if "jump_bg" not in _BG:
        img = scene(cam_); goal(img, cam_, 0, 1)
        put_sprite(img, cam_, salas(pose="ready"), 0.8, 33.4)
        _BG["jump_bg"] = img
    img = _BG["jump_bg"].copy()
    f = math.sin(math.pi * clamp(u / T))
    put_sprite(img, cam_, hero(view="back", pose="celebrate"), 6.8, 34.1, Z=1.3 * f)
    put_sprite(img, cam_, benali(view="back", pose="celebrate"), 7.5, 32.8, Z=.5 * f)
    put_sprite(img, cam_, ten(view="back", pose="celebrate"), 7.5, 35.4, Z=.45 * f)
    bz = lerp(6.5, 3.2, clamp(u / T))
    ball_at(img, cam_, 6.3, 34.1, bz, draw_ball)
    return img


def a_cruz(u, T):
    """tracking camera along the touchline, Cruz sprinting toward the empty goal at X=105"""
    X = lerp(52, 66, u / T)
    cam_ = Cam((X - 3.5, 19.5, 1.7), (X + 1.5, 27, 0.1), fov=52)
    img = scene(cam_)
    gp = goal(img, cam_, L, -1)
    if cam_.cam_xyz((L, Wd / 2, 0))[2] > 1:
        label(img, (gp[0], gp[1] - 10), "EMPTY", col=R_)
    put_sprite(img, cam_, cruz(pose="run", phase=u * 3, mouth="open"), X, 26)
    tap = (u * 3) % 1
    ball_at(img, cam_, X + 1.0 + .6 * ease_out(clamp(tap / .6)), 26.4, 0, draw_ball)
    tp = cam_.p((X, 26, 2.4))[0]
    over_head(img, tp[0], tp[1] + 30, 84, s=1.2)
    return img


def a_bicycle(u, T):
    img = still(sb13.p08)
    rot = lerp(-25, 25, ease(u / T))
    img = img.rotate(rot * .2, resample=Image.BICUBIC, center=(FW / 2, 640))
    if u > T - .2:
        img = flash(img, .5)
    return cam(img, 1 + .12 * ease(u / T), FW / 2, 700)


def a_goal(u, T):
    if u < .6:
        img = still(sb13b.q10)
        return cam(img, 1 + .5 * (u / .6), FW / 2, 560)
    img = still(sb13.p09)
    dx, dy = shake(u, .6, .3, 16)
    if u < .68:
        img = flash(img, .5, (255, 240, 200))
    return cam(img, 1.0, dx=dx, dy=dy)


def a_hook(u, T):
    shots = [S(sb13c.c01, .1, rain=True), S(sb13c.c07, .12, cy=760), S(sb13c.c14, .1), S(sb13c.c01, .18, cy=900)]
    k = min(3, int(u / (T / 4)))
    return shots[k](u - k * T / 4, T / 4)


def a_outro(u, T):
    img = new(); checker(img)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / .4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 14", font=font(800, max(8, int(90 * k))), fill=C_Y, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.3
    bx, by = FW / 2, 720
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=(60, 60, 72) if tapped else (254, 44, 85), outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - .4) / .8)))
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10)
    return img


SCENES = [
    (0.0, 2.0, a_hook),
    (2.0, 3.0, S(sb13b.q02, .1)),
    (5.0, 2.5, S(sb13d.d03, .15, cx=300, cy=700, rain=True)),
    (7.5, 2.0, S(sb13c.c04, .1, cy=1000)),
    (9.5, 2.5, a_corner),
    (12.0, 1.5, S(sb13d.d06, .12, hit=.3)),
    (13.5, 3.0, S(sb13c.c07, .25, cy=760)),
    (16.5, 2.0, a_jump),
    (18.5, 1.5, a_bicycle),
    (20.0, 2.5, a_goal),
    (22.5, 3.0, S(sb13c.c12, .1, cy=900)),
    (25.5, 3.0, a_cruz),
    (28.5, 2.0, S(sb13c.c14, .15, rain=True)),
    (30.5, 2.5, S(sb13c.c15, .12, hit=1.6)),
    (33.0, 1.5, S(sb13c.c16, .1, hit=.2, flash_col=(255, 60, 60))),
    (34.5, 3.0, S(sb13c.c17, .1, cy=1000, rain=True)),
    (37.5, 2.5, S(sb13c.c18, .15, cy=700)),
    (40.0, 2.0, S(sb13d.d19, .12, rain=True)),
    (42.0, 4.5, S(sb13c.c20, .12, cy=600)),
    (46.5, 3.5, S(sb13c.c21, .08, cy=640)),
    (50.0, 3.0, S(sb13c.c22, .1, cy=700)),
    (53.0, 3.0, S(sb13c.c23, .12, rain=True)),
    (56.0, 5.0, S(sb13c.c24, .05)),
    (61.0, 3.0, a_outro),
]

_VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo", "lines.json")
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
    def warp(t):
        return t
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
    kk = {x.strip(".,!?…:") for x in keys}
    ws = [(w, 0 if (li == 0 and ci == 0) else st, kc if w.strip(".,!?…:").upper() in kk else C_W) for w, st in zip(ch[ci], starts[ci])]
    caption(img, ws, t)


def frame(t):
    i = 0
    for k, s in enumerate(STARTS):
        if t >= s:
            i = k
    s0, T, fn = SCENES[i]
    img = fn(t - s0, T).convert("RGBA")
    if i > 0 and t - s0 < .05:
        img = flash(img, .18)
    banner(img, 13)
    if t < CAP_END:
        caption_at(img, t)
    return img.convert("RGB")


if __name__ == "__main__":
    ts = [float(x) for x in sys.argv[1].split(",")]
    ims = [frame(x).resize((240, 427)) for x in ts]
    out = Image.new("RGB", (240 * min(6, len(ims)), 427 * ((len(ims) + 5) // 6)))
    for k, im in enumerate(ims):
        out.paste(im, (240 * (k % 6), 427 * (k // 6)))
    out.save(sys.argv[2])
    print("TOTAL", round(TOTAL, 2))
