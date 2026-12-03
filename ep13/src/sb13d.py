"""EP13 storyboard v6: panels on a REAL pitch (pitch3d) — 3, 5, 6, 8, 13, 19."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sb13c import *
import sb13c, sb13b, sb13
from pitch3d import *

YLW = (250, 206, 40)


def scene(cam):
    img = night_stadium(vip=False)
    ground(img, cam)
    markings(img, cam)
    return img


def label(img, xy, text, col=YLW, size=24):
    d = ImageDraw.Draw(img)
    f = font(800, size)
    tw = d.textlength(text, font=f)
    d.text((xy[0] - tw / 2, xy[1] - 14), text, font=f, fill=col, stroke_width=4, stroke_fill=OL)


def d03():   # broadcast camera high in the stand on the touchline side, looking at the box around X=0
    cam = Cam((12, 6, 6), (5, 32, -0.5), fov=40)
    img = scene(cam)
    goal(img, cam, 0, 1)
    flag(img, cam, 0, 0)
    put_sprite(img, cam, salas(), 0.6, 34)
    for X, Y, fn in ((5.5, 31, cruz), (7, 36, benali), (8.5, 33, ten), (6.5, 39, einar)):
        put_sprite(img, cam, fn(view="back"), X, Y)
    put_sprite(img, cam, leo(), 0.6, 0.8)
    ball_at(img, cam, 0.9, 1.2, 0, draw_ball)
    put_sprite(img, cam, hero(pose="run", phase=.3), 19, 30)
    path3d(img, cam, [(21, 29, 0), (11, 32, 0)], col=(110, 222, 120), w=6)
    pill(img, "DRAW = BOTH BLOCKS OUT", col=R_)
    rain_heavy(img, 3, 50)
    return fin(img, "IF THIS CORNER FAILS, HIS WHOLE TEAM GOES HOME.", {"FAILS,", "HOME."}, R_)


def d05():   # over Leo's shoulder at the corner flag (0,0): goal line runs away, box on the right
    cam = Cam((-1.0, -4.9, 2.6), (6, 30, -0.5), fov=36)
    img = scene(cam)
    goal(img, cam, 0, 1)
    flag(img, cam, 0, 0)
    put_sprite(img, cam, salas(), 0.8, 34.5)
    for X, Y, fn in ((5, 31, cruz), (6.5, 36, benali), (8, 33.5, ten), (6, 39, einar)):
        put_sprite(img, cam, fn(), X, Y)
    put_sprite(img, cam, hero(), 9.5, 30)
    path3d(img, cam, lob((0.9, 0.7, 0.1), (9.3, 30, 1.8), 6))
    ball_at(img, cam, 0.9, 0.7, 0, draw_ball)                       # ball on the corner arc, to his right
    put_sprite(img, cam, leo(view="back"), -0.7, -0.6, shadow_on=False)
    lp = cam.p((9.5, 30, 2.9))[0]; label(img, lp, "KEEPER")
    return fin(img, "LEO TAKES IT. LEO NEVER PASSES.", {"NEVER"}, BLUE)


def d06():   # facing Leo from inside the box: he swings at the corner, the arrow shows the ball curling into the box
    cam = Cam((3.0, 3.2, 1.4), (0.8, 0.9, 0.2), fov=52)
    img = scene(cam)
    flag(img, cam, 0, 0)
    goal(img, cam, 0, 1)
    put_sprite(img, cam, leo(pose="strikeF", phase=.7, mouth="open"), 0.7, 1.0)
    pts = path3d(img, cam, lob((1.25, 1.2, 0.2), (2.9, 1.6, 2.8), 0.5), col=(255, 255, 255), w=6)
    ball_at(img, cam, 1.7, 1.3, 0.9, draw_ball)                   # struck, rising past him toward the box
    if pts:
        label(img, (min(FW - 120, pts[-1][0]), max(250, pts[-1][1] + 40)), "INTO THE BOX", col=C_W)
    return fin(img, "BUT TONIGHT… HE PASSES.", {"PASSES."}, G_)


def d08():   # from the penalty spot towards the goal: the keeper rises above two defenders, Salas behind
    cam = Cam((12.5, 34, 2.0), (0, 34, 0.6), fov=52)
    img = scene(cam)
    goal(img, cam, 0, 1)
    put_sprite(img, cam, salas(pose="ready"), 0.8, 33.4)
    put_sprite(img, cam, benali(view="back", pose="celebrate"), 7.5, 32.8)
    put_sprite(img, cam, ten(view="back", pose="celebrate"), 7.5, 35.4)
    put_sprite(img, cam, hero(view="back", pose="celebrate"), 6.8, 34.1, Z=0.9)
    ball_at(img, cam, 6.2, 34.1, 2.9, draw_ball)
    return fin(img, "YOU JUMP HIGHER THAN ANYONE.", {"HIGHER"})


def d13():   # from the touchline at halfway: Cruz crossing the centre circle towards the far EMPTY goal (X=105)
    cam = Cam((54.5, 21.5, 1.6), (58.5, 26.5, 0.2), fov=52)
    img = scene(cam)
    gp = goal(img, cam, L, -1)
    label(img, (gp[0], gp[1] - 10), "EMPTY", col=R_)
    put_sprite(img, cam, cruz(pose="run", phase=.3, mouth="open"), 57, 26)
    ball_at(img, cam, 58.6, 26.4, 0, draw_ball)
    path3d(img, cam, [(59, 27, 0), (103, 34, 0)], col=R_, w=6)
    tp = cam.p((57, 26, 2.3))[0]
    over_head(img, tp[0], tp[1] + 30, 84, s=1.2)
    return fin(img, "CRUZ. THE FASTEST PLAYER HERE. SPRINTING AT IT.", {"FASTEST"}, R_)


def d19():   # in front of Block S's own goal (X=105): Einar lying on the line, the hero beside him
    cam = Cam((97.5, 31.0, 1.9), (104.0, 34.2, 0.2), fov=48)
    img = scene(cam)
    goal(img, cam, L, -1)
    put_sprite(img, cam, einar(pose="lying", mouth="sad"), 103.4, 33.6, height_m=1.0)
    put_sprite(img, cam, hero(pose="sit", gloves=False, mouth="sad"), 102.6, 35.2, height_m=1.3)
    ball_at(img, cam, 104.6, 31.0, 0, draw_ball)
    rain_heavy(img, 19, 60)
    return fin(img, "BUT EINAR DOESN'T GET UP.", {"DOESN'T"}, R_)


REPL = {"3": d03, "5": d05, "6": d06, "8": d08, "13": d13, "19": d19}

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(src, exist_ok=True); os.makedirs(out, exist_ok=True)
    sb13.fin = lambda img, *a, **k: img
    only = sys.argv[3:] or None
    P = [(s, t, n, REPL.get(s, f)) for s, t, n, f in sb13c.PANELS]
    for sid, t, note, fn in P:
        if only and sid not in only:
            continue
        fn().convert("RGB").save(f"{src}/q{sid.zfill(2)}.png")
    if not only:
        sb13b.PANELS = P
        sb13b.sheets(src, out)
        for i in (1, 2, 3):
            p = f"{out}/EP13_storyboard_v3_{i}.png"
            if os.path.exists(p):
                os.replace(p, f"{out}/EP13_storyboard_v6_{i}.png")
    print("done")
