"""EP18 camera tests: the four new camera tools on short fragments, BEFORE they go into the episode.
Uses the existing cast (YOU, Leo, Kai, Dante) in a neutral situation: no EP18 story here.
python3 cams.py OUTDIR [push|strike|top|phone|all] [--frames]
"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../ep17/src"), os.path.join(HERE, "../../ep6/src"),
                os.path.join(HERE, "../../ep5/src"), os.path.join(HERE, "../../demo_style/src")]
import ep17 as E                                   # cast + shared helpers only; EP17 itself is not changed
from cine import *
import ep6, demo
from PIL import Image, ImageDraw

FPS = 30
G = 26.0                                           # their goal line (world metres from the halfway reference)
YOU0 = (0.0, 14.0)                                 # YOU, back view, the ball on his right foot
BALL0 = (0.08, 14.22, .11)                          # at the kicking foot: 8 cm right, 22 cm ahead
KAI0 = (-1.2, 19.6)
LEO0 = (-3.0, 18.4)
DANTE = (0.0, 25.3)
CATCH = (0.15, 24.95, 1.05)                        # ball at Dante's chest (as in EP17)
SHOT = arc(BALL0, CATCH, apex=4.2, n=60)           # a lob: high enough for the sky shot
CONTACT = .62                                      # strike contact (s, in the strike clip)
FLIGHT = 2.1                                       # contact -> catch (s)


def grade_hd(img, t, box, sh=(0, 0), ui=False):
    img = demo.post(ep6.grade(img.convert("RGB")), t, ui)
    return hd_crop(img, box, *sh)


def label(img, text, sub=None):
    """test-only tag at the top (not part of the episode look)"""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 70, 1040, 190 if sub else 150], 22, fill=(10, 14, 36))
    d.text((540, 110), text, font=font(800, 46), fill=(255, 214, 60), anchor="mm")
    if sub:
        d.text((540, 162), sub, font=font(700, 30), fill=(235, 235, 245), anchor="mm")
    return img


def put_actors(img, c, off, acts):
    """acts in WORLD metres; off = how far the camera stands from world Z = 0 for this shot"""
    E.actors(img, c, [(X, Z - off, sp, Y, h) for X, Z, sp, Y, h in acts if Z - off > .45])   # behind the lens: not drawn


def ball_world(t):
    """one ball for the whole strike clip, in world metres: on the spot until contact, then along SHOT"""
    a = clamp((t - CONTACT) / FLIGHT)
    return BALL0 if t < CONTACT else at(SHOT, a)


# ------------------------------------------------------------------ test 1: aimed push vs old centre push (OTS)
def ots(t, u):
    off = YOU0[1] - 3.4
    img, c = E.world(0.0, 1.6, 480, G - off)
    put_actors(img, c, off, [(*DANTE, E.dante(pose="ready"), 0, 1.6), (*KAI0, E.kai(pose="ready"), 0, 1.6),
                             (*LEO0, E.leo(view="back", pose="stand"), 0, 1.6),
                             (*YOU0, E.you(view="back", pose="stand"), 0, 1.6), (BALL0[0], BALL0[1], "ball", .11, 0)])
    return img, c, off


def clip_push(t):
    T = 3.5
    u = t / T
    img, c, off = ots(t, u)
    old = grade_hd(img, t, centre_box(u, 1.12))
    new = grade_hd(img, t, aim_world(u, c, 0.0, G - off, 1.0, z1=1.30, anchor=(360, 470), lead=.6))
    out = Image.new("RGB", (1080, 1920), (8, 10, 24))
    out.paste(old.resize((530, 942), Image.LANCZOS), (5, 560))
    out.paste(new.resize((530, 942), Image.LANCZOS), (545, 560))
    d = ImageDraw.Draw(out)
    d.text((270, 520), "OLD: zoom to centre", font=font(800, 34), fill=(235, 235, 245), anchor="mm")
    d.text((810, 520), "NEW: push to the goal", font=font(800, 34), fill=(255, 214, 60), anchor="mm")
    return label(out, "TEST 1 · AIMED PUSH", "same shot, 3.5 s: the camera closes in on the target"), T


# ------------------------------------------------------------------ test 2: strike — MACRO -> BALL-FG -> SKY
MACRO_END, FG_END = .95, 1.5                                             # cut times inside the strike clip
MACRO_D = 2.4                                                           # strike camera: 2.4 m from the ball (kick_cam picks the side)
MACRO_DBG = {}                                                          # t -> (rig, toe px, contact px, ball px)


YOU_BACK = E.you(view="back", pose="stand")
PARTS = body_parts(YOU_BACK)                                            # YOU's own sprite cut into body parts
HEADS = {k: body_parts(E.you(view="back", pose="stand", look=k))["head"] for k in (-1, 0, 1)}


def strike_body(t, path=None, contact=None):
    """YOU's whole-body right-foot strike, solved from the ball's real path; world joints at clip time t"""
    contact = CONTACT if contact is None else contact
    path = path or ball_world
    kd = kick_dir(path(contact), path(contact + 1 / FPS))
    return kick_body(BALL0, kd, t - contact, face0=(0.0, 1.0))


def body_layer(rig, yc, size=(720, 1280)):
    """YOU alone on a transparent layer through camera yc, plus the per-part drawing records (for the checks)"""
    lay = Image.new("RGBA", size, (0, 0, 0, 0))
    st = []
    draw_body_kick(lay, yc.flat(), PARTS, body_to_cam(rig, yc), stats=st)
    return lay, st


def draw_you_kick(img, yc, rig, b):
    """draw YOU (whole body) + the ball b (X, Z, Y world) through the turned camera yc; head turns toward the target
    side when he looks up at it"""
    fc = yc.flat()
    rc = body_to_cam(rig, yc)
    rel = math.degrees(rig["face_t"]) - math.degrees(math.atan2(yc.sa, yc.ca))   # target vs view, deg to the left
    side = 0 if abs(rel) < 12 else (1 if rel < 0 else -1)
    rc["look_side"] = side if rig["look"] > .5 else 0
    bx, bz = yc.to_cam(b[0], b[1])
    toe, cp = draw_body_kick(img, fc, PARTS, rc, (bx, bz, b[2]), heads=HEADS)
    return toe, cp, fc.p(bx, bz, b[2])


def strike_scene(t):
    """returns (720 image, crop box, shake, cam, offset) for the strike clip time t. ONE ball in world metres across
    all three cameras (ball_world): each camera only changes where we stand."""
    b = ball_world(t)
    if t < MACRO_END:                                                   # MACRO: ankle height, behind-right, turned 30 deg
        yc = kick_cam(BALL0, kick_dir(ball_world(CONTACT), ball_world(CONTACT + 1 / FPS)), dist=MACRO_D)
        img = yaw_world(yc, Zg=G)
        fc = yc.flat()
        tc_ = lambda X, Z: yc.to_cam(X, Z)
        E.actors(img, fc, [(*tc_(*DANTE), E.dante(pose="ready"), 0, 1.6), (*tc_(*KAI0), E.kai(pose="ready"), 0, 1.6),
                           (*tc_(*LEO0), E.leo(view="back", pose="stand", look=1), 0, 1.6)])
        rig = strike_body(t)
        toe, cp, bpx = draw_you_kick(img, yc, rig, b)
        MACRO_DBG[t] = (rig, toe, cp, bpx)
        if t >= CONTACT:
            impact_lines(img, cp[0], cp[1], CONTACT, t, 12)          # the flash sits on the contact point
        box = aim_box(t / MACRO_END, yc.p(BALL0[0], BALL0[1], .11), z0=1.05, z1=1.18, anchor=(400, 860), lead=.6)
        return img, box, shake(t, CONTACT, .2, 8), yc, 0.0
    if t < FG_END:                                                      # BALL-FG: just behind the ball, it flies away
        b0 = ball_world(MACRO_END)
        off = b0[1] - 1.0
        img, c = ground_world(camX=b0[0] + .1, camH=b0[2] + .3, hor=760, Zg=G - off)
        put_actors(img, c, off, [(*DANTE, E.dante(pose="ready"), 0, 1.6), (*KAI0, E.kai(pose="ready", look=1), 0, 1.6),
                                 (*LEO0, E.leo(view="back", pose="stand", look=1), 0, 1.6),
                                 (*YOU0, E.you(view="back", pose="stand"), 0, 1.6), (b[0], b[1], "ball", b[2], 0)])
        box = aim_world((t - MACRO_END) / (FG_END - MACRO_END), c, b[0], b[1] - off, b[2], z1=1.12, anchor=(360, 560), lead=.3)
        return img, box, (0, 0), c, off
    top = at(SHOT, .5)                                                  # SKY: on the grass under the flight
    off = top[1] - 4.5
    img, c = sky_world(camX=.5, camH=.3, hor=1180, Zg=G - off)
    catch = t >= CONTACT + FLIGHT
    put_actors(img, c, off, [(*DANTE, E.dante(pose="catch" if t > CONTACT + FLIGHT - .25 else "ready"), 0, 1.6),
                             (*KAI0, E.kai(pose="ready", look=1), 0, 1.6), (b[0], b[1], "ball", b[2], 0)])
    if not catch:
        x, y = c.p(b[0], b[1] - off, b[2])
        stars_of_motion(img, x, y + 10, clamp((t - FG_END) / .8))
    box = aim_world((t - FG_END) / 1.7, c, b[0], b[1] - off, b[2], z1=1.10, anchor=(360, 640), lead=.2)
    return img, box, shake(t, CONTACT + FLIGHT, .2, 6), c, off


def clip_strike(t):
    T = 3.2
    img, box, sh, c, off = strike_scene(t)
    out = grade_hd(img, t, box, sh)
    name = "MACRO (ankle height)" if t < MACRO_END else ("BALL IN FOREGROUND" if t < FG_END else "SKY (worm's-eye)")
    return label(out, "TEST 2 · LOW CAMERAS", name), T


# ------------------------------------------------------------------ test 3: top-down tactics, then the same instant in perspective
KAI_STEP = (-1.2, 18.6)                     # Kai steps up 1 m: his line moves
LEO_RUN = [(-3.0, 18.4), (-3.6, 20.4), (-4.2, 22.6)]


def tactic_pos(t):
    k = ease_in_out(clamp(t / 1.2))
    kai = (lerp(KAI0[0], KAI_STEP[0], k), lerp(KAI0[1], KAI_STEP[1], k))
    m = ease_in_out(clamp((t - .6) / 1.6))
    if m < .5:
        a, b, f = LEO_RUN[0], LEO_RUN[1], m / .5
    else:
        a, b, f = LEO_RUN[1], LEO_RUN[2], (m - .5) / .5
    leo = (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
    return kai, leo


def clip_top(t):
    T = 4.0
    kai, leo_p = tactic_pos(min(t, 2.6))
    if t < 2.6:
        bd = Board(G, 11.0, 27.6, half_w=8.0, top=300, bottom=1180)
        img = board_frame(bd)
        bd.zone(img, -7.5, kai[1], 7.5, G - 4, col=(110, 222, 120), a=55, label="SPACE")
        bd.line_across(img, kai[1], col=(250, 206, 40), dash=True)
        bd.arrow(img, LEO_RUN, col=(110, 222, 120), upto=clamp((t - .4) / 1.4))
        bd.arrow(img, [BALL0[:2], LEO_RUN[-1]], col=(255, 255, 255), upto=clamp((t - 1.6) / .8), dashed=False, w=4)
        bd.player(img, *DANTE, E.PURPLE, (20, 18, 22), skin=(205, 150, 110), label="DANTE", facing=math.pi)
        bd.player(img, *kai, E.PURPLE, (230, 196, 90), label="KAI", facing=math.pi)
        bd.player(img, *leo_p, E.GREEN, (20, 18, 22), skin=(205, 150, 110), label="LEO")
        bd.player(img, *YOU0, E.GREEN, (40, 28, 24), label="YOU", ring=(255, 214, 60))
        bd.ball(img, *BALL0[:2])
        out = grade_hd(img, t, (0, 0, FW, FH), ui=True)
        return label(out, "TEST 3 · TACTICS FROM ABOVE", "same metres as the match shots"), T
    # the same instant from behind YOU: positions must match the board exactly
    v = t - 2.6
    off = YOU0[1] - 3.4
    img, c = E.world(-0.8, 1.6, 480, G - off)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).line([c.p(-9, kai[1] - off), c.p(9, kai[1] - off)], fill=(250, 206, 40, 220), width=5)
    img.alpha_composite(ov)
    put_actors(img, c, off, [(*DANTE, E.dante(pose="ready"), 0, 1.6), (*kai, E.kai(pose="ready"), 0, 1.6),
                             (*leo_p, E.leo(view="back", pose="stand", look=1), 0, 1.6),
                             (*YOU0, E.you(view="back", pose="stand", look=-1), 0, 1.6), (BALL0[0], BALL0[1], "ball", .11, 0)])
    box = aim_world(v / 1.4, c, leo_p[0], leo_p[1] - off, .8, z1=1.22, anchor=(300, 560), lead=.5)
    return label(grade_hd(img, t, box), "TEST 3 · SAME MOMENT, BEHIND YOU", "push aimed at Leo, the target of the pass"), T


# ------------------------------------------------------------------ test 4: replay inside a phone
def clip_phone(t):
    T = 3.4
    rt = .25 + (t * .55) % 1.0                                            # the strike, in slow motion, looping
    img, box, sh, c, off = strike_scene(rt)
    shot = demo.post(ep6.grade(img.convert("RGB")), rt, False)
    x0, y0, x1, y1 = box
    shot = shot.resize((FW * 2, FH * 2), Image.NEAREST).crop((int(x0 * 2), int(y0 * 2), int(x1 * 2), int(y1 * 2))).resize((FW, FH), Image.BOX)
    ui = phone_replay(shot, k=t / .5, label="REPLAY", likes=int(1200 + 9000 * ease_out(clamp(t / T))), t=t)
    out = grade_hd(ui, t, (0, 0, FW, FH), ui=True)
    return label(out, "TEST 4 · REPLAY IN A PHONE", "only when the story needs it (everyone saw it)"), T


# ------------------------------------------------------------------ test 5: the same sprite, three different kicks
KICKS = [("FORWARD", "low drive at the goal", (0.5, 25.6, .5), .5),
         ("DIAGONAL LEFT", "through pass into Leo's run", (-4.2, 22.6, .11), .25),
         ("DIAGONAL RIGHT", "pass wide right, 60 deg", (7.2, 18.5, .11), .25)]
KICK_T, KICK_C = 2.2, .95                                               # each kick: 2.2 s, contact at 0.95 s
KICK_CAM_D, KICK_CAM_H, KICK_HOR = 4.2, .95, 560                       # whole body in frame: hip-height camera


def kick_path(i, contact=KICK_C):
    _, _, tgt, apex = KICKS[i]
    path = arc(BALL0, tgt, apex=apex, n=40)
    dur = math.dist(BALL0[:2], tgt[:2]) / 13.0                          # 13 m/s
    return lambda tt: BALL0 if tt < contact else at(path, clamp((tt - contact) / dur))


def clip_kicks(t):
    T = KICK_T * len(KICKS)
    i = min(len(KICKS) - 1, int(t / KICK_T))
    lt = t - KICK_T * i
    bw = kick_path(i)
    b = bw(lt)
    kd = kick_dir(bw(KICK_C), bw(KICK_C + 1 / FPS))
    yc = kick_cam(BALL0, kd, dist=KICK_CAM_D, camH=KICK_CAM_H, hor=KICK_HOR)
    img = yaw_world(yc, Zg=G)
    fc = yc.flat()
    tc_ = lambda X, Z: yc.to_cam(X, Z)
    E.actors(img, fc, [(*tc_(*DANTE), E.dante(pose="ready"), 0, 1.6), (*tc_(*KAI0), E.kai(pose="ready"), 0, 1.6),
                       (*tc_(*LEO_RUN[-1]), E.leo(view="back", pose="stand", look=1), 0, 1.6)])
    rig = strike_body(lt, path=bw, contact=KICK_C)
    toe, cp, _ = draw_you_kick(img, yc, rig, b)
    if lt >= KICK_C:
        impact_lines(img, cp[0], cp[1], KICK_C, lt, 10)
    box = aim_box(clamp(lt / KICK_T), yc.p(BALL0[0], BALL0[1], .6), z0=1.0, z1=1.08, anchor=(360, 1000), lead=.6)
    out = grade_hd(img, t, box, shake(lt, KICK_C, .2, 6))
    d = ImageDraw.Draw(out)
    d.text((540, 1650), rig["phase"], font=font(900, 54), fill=(255, 214, 60), anchor="mm")
    return label(out, "TEST 5 · WHOLE-BODY KICKS", f"{KICKS[i][0]}: {KICKS[i][1]}"), T


# ------------------------------------------------------------------ test 6: the team is alive (supporting players)
# The hero's pass to Leo exactly as in test 5 (same functions, untouched). Around him, a separate light layer (life.py):
# Leo reads the pass and starts his run, Kai defends, Dante shifts along his line, the referee just stands there.
from life import Player
from persp import ground_shadow
TEAM_T, TEAM_C = 3.4, 1.4                                              # clip length, contact
TEAM_PATH = kick_path(1, contact=TEAM_C)                                # the through pass into Leo's run
TEAM_ARRIVE = TEAM_C + math.dist(BALL0[:2], KICKS[1][2][:2]) / 13.0    # ball reaches Leo's spot
REF0 = (1.5, 20.6)


def _ball_xz(t):
    b = TEAM_PATH(t)
    return b[0], b[1]


def _leo_path(t):
    u = ease_in_out(clamp((t - (TEAM_C - .55)) / (TEAM_ARRIVE + .03 - (TEAM_C - .55))))
    pts = [(x, z, 0.0) for x, z in LEO_RUN]
    return at(pts, u)[:2] if u > 0 else LEO_RUN[0]


def _kai_path(t):                                                      # reacts .25 s after the pass, closes Leo down
    u = ease_in_out(clamp((t - (TEAM_C + .25)) / 1.3))
    return (lerp(KAI0[0], -3.0, u), lerp(KAI0[1], 21.4, u))


def _dante_path(t):                                                    # keeper shifts toward the ball's side
    bx = _ball_xz(t - .15)[0]
    return (clamp(bx * .25, -1.2, 1.2), DANTE[1])


TEAM = {
    "leo": Player(lambda **kw: E.leo(**kw), "back", _leo_path, TEAM_T, seed=9, gloves=True,
                  stance=lambda t: clamp((t - (TEAM_C - 1.0)) / .3) * (1 - clamp((t - TEAM_ARRIVE - .2) / .6)) * .8,
                  look_at=_ball_xz),
    "kai": Player(lambda **kw: E.kai(**kw), "front", _kai_path, TEAM_T, seed=1,
                  stance=lambda t: .55 + .45 * clamp((t - (TEAM_C - .5)) / .4), look_at=_ball_xz),
    "dante": Player(lambda **kw: E.dante(**kw), "front", _dante_path, TEAM_T, seed=11, gloves=True,
                    stance=lambda t: .8 + .2 * clamp((t - (TEAM_C - .6)) / .4), look_at=_ball_xz),
    "ref": Player(lambda **kw: E.ref(**kw), "front", lambda t: REF0, TEAM_T, seed=4, look_at=_ball_xz),
}
ROLES = {"leo": ("RECEIVER", (90, 220, 120)), "kai": ("DEFENDER", (190, 140, 255)),
         "dante": ("GOALKEEPER", (190, 140, 255)), "ref": ("IDLE (referee)", (235, 235, 245)),
         "you": ("HERO (unchanged)", (255, 214, 60))}
TEAM_CAM = YawCam(-0.4, YOU0[1] - 4.4, 7.0, camH=3.6, hor=330)


def team_scene(t, alive=True):
    """the 720 image of test 6 and the screen points of each player's head (for the tags)"""
    yc = TEAM_CAM
    img = yaw_world(yc, Zg=G)
    fc = yc.flat()
    b = TEAM_PATH(t)
    rig = strike_body(t, path=TEAM_PATH, contact=TEAM_C)
    items, heads = [], {}
    still = {"leo": E.leo(view="back", pose="stand", look=1), "kai": E.kai(pose="ready"),
             "dante": E.dante(pose="ready"), "ref": E.ref(pose="stand")}
    for name, pl in TEAM.items():
        X, Z = pl.path(t) if alive else (pl.path(0.0) if name != "dante" else DANTE)
        xr, zr = yc.to_cam(X, Z)
        heads[name] = fc.p(xr, zr, 1.95)

        def f(name=name, pl=pl, xr=xr, zr=zr):
            ground_shadow(img, fc, xr, zr, .42)
            if alive:
                pl.draw(img, yc, t)
            else:
                sprite_at(img, fc, still[name], xr, zr)
        items.append((zr, f))
    bx, bz = yc.to_cam(b[0], b[1])
    items.append((bz + .02, lambda: ball_at(img, fc, bx, bz, b[2])))
    rc = body_to_cam(rig, yc)                                           # the hero: same call as draw_you_kick
    rel = math.degrees(rig["face_t"]) - math.degrees(math.atan2(yc.sa, yc.ca))
    side = 0 if abs(rel) < 12 else (1 if rel < 0 else -1)
    rc["look_side"] = side if rig["look"] > .5 else 0
    hz = rc["pelvis"][2]
    items.append((hz, lambda: draw_body_kick(img, fc, PARTS, rc, None, heads=HEADS)))
    heads["you"] = fc.p(rc["neck"][0], rc["neck"][2], rc["neck"][1] + .40)
    for _, f in sorted(items, key=lambda it: -it[0]):
        f()
    return img, heads, rig


def clip_team(t, alive=True):
    img, heads, rig = team_scene(t, alive)
    box = (0, 0, FW, FH)
    out = grade_hd(img, t, box)
    d = ImageDraw.Draw(out)
    for name, (x, y) in heads.items():
        txt, col = ROLES[name]
        vx, vy = to_view(box, x, y)
        vx, vy = vx * 1.5, vy * 1.5 - 30
        fo = font(800, 24)
        w = d.textlength(txt, font=fo)
        vx = min(1070 - w / 2 - 12, max(10 + w / 2 + 12, vx))
        d.rounded_rectangle([vx - w / 2 - 10, vy - 18, vx + w / 2 + 10, vy + 18], 9, fill=(12, 16, 40), outline=col, width=3)
        d.text((vx, vy), txt, font=fo, fill=col, anchor="mm")
    d.text((540, 1840), ("AFTER: " if alive else "BEFORE: ") + rig["phase"], font=font(900, 44),
           fill=(255, 214, 60) if alive else (200, 200, 210), anchor="mm")
    return label(out, "TEST 6 · THE TEAM IS ALIVE", "after: supporting players move  ·  hero unchanged"
                 if alive else "before: supporting players as still sprites"), TEAM_T


def clip_team_before(t):
    return clip_team(t, alive=False)


CLIPS = {"push": clip_push, "strike": clip_strike, "top": clip_top, "phone": clip_phone, "kicks": clip_kicks, "team": clip_team,
         "team_before": clip_team_before}


def render(name, out):
    fn = CLIPS[name]
    _, T = fn(0.0)
    n = int(T * FPS)
    path = os.path.join(out, f"test_{name}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / FPS)[0].convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    print(path)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    which = sys.argv[2] if len(sys.argv) > 2 else "all"
    names = list(CLIPS) if which == "all" else [which]
    if "--frames" in sys.argv:
        times = {"push": [0, 1.7, 3.4], "strike": [.3, .66, 1.1, 1.4, 1.7, 2.2, 2.6, 3.0], "top": [.8, 2.2, 3.5], "phone": [.3, 1.5, 3.0], "kicks": [.3, .62, .8, 1.8, 2.12, 2.3, 3.3, 3.62, 3.8]}
        for nm in names:
            for t in times[nm]:
                CLIPS[nm](t)[0].resize((360, 640), Image.LANCZOS).save(os.path.join(out, f"{nm}_{t:.2f}.png"))
    else:
        for nm in names:
            render(nm, out)
