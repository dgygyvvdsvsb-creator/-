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


def kick_phase(t):
    return clamp((t - CONTACT) / .55 + .45)           # .45 of the swing = foot on the ball exactly at CONTACT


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
BX, BY, BR = 400, 880, 92                                               # the ball at rest in the close-up (screen)
MACRO_DBG = {}                                                          # t -> (toe, contact point, toe dir, ball)


def macro_flight(t, c, off):
    """the close-up's ball after contact: leaves the foot fast (ease-out) and lands on its REAL projected world
    position (shrinking with distance) by the cut, so the next shot continues it exactly"""
    b = ball_world(MACRO_END)                                          # the point the next shot starts from
    k = ease_out(clamp((t - CONTACT) / (MACRO_END - CONTACT)))
    wx, wy = c.p(b[0], b[1] - off, b[2])
    wr = max(6, .16 * c.k(b[1] - off))
    return lerp(BX, wx, k), lerp(BY, wy, k), lerp(BR, wr, k)         # one straight line on screen: no zigzag


def strike_scene(t):
    """returns (720 image, crop box, shake, cam, offset) for the strike clip time t. ONE ball in world metres across
    all three cameras (ball_world): each camera only changes where we stand."""
    b = ball_world(t)
    if t < MACRO_END:                                                   # MACRO: boot-and-ball insert, ankle height
        off = YOU0[1] - 2.0
        img, c = ground_world(camX=.6, camH=.28, hor=700, Zg=G - off)
        put_actors(img, c, off, [(*DANTE, E.dante(pose="ready"), 0, 1.6), (*KAI0, E.kai(pose="ready"), 0, 1.6)])
        leg = leg_art(SKIN["light"][0], E.GREEN, short=E.WHITE)            # YOU's kit: white shorts, green socks
        flight = macro_flight(t, c, off) if t >= CONTACT else None
        f1 = macro_flight(MACRO_END, c, off)                          # where the ball really goes: the kick direction
        kick_dir = (f1[0] - BX, f1[1] - BY)
        MACRO_DBG[t] = boot_insert(img, leg, kick_phase(t), (BX, BY), kick_dir, px=30, ball_r=BR, flight=flight, side=1) + (flight,)
        if t >= CONTACT:
            cp = MACRO_DBG[t][1]
            impact_lines(img, cp[0], cp[1], CONTACT, t, 12)          # the flash sits on the contact point
        box = aim_box(t / MACRO_END, (BX, BY), z1=1.15, anchor=(380, 860), lead=.5)
        return img, box, shake(t, CONTACT, .2, 8), c, off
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


CLIPS = {"push": clip_push, "strike": clip_strike, "top": clip_top, "phone": clip_phone}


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
        times = {"push": [0, 1.7, 3.4], "strike": [.3, .66, 1.1, 1.4, 1.7, 2.2, 2.6, 3.0], "top": [.8, 2.2, 3.5], "phone": [.3, 1.5, 3.0]}
        for nm in names:
            for t in times[nm]:
                CLIPS[nm](t)[0].resize((360, 640), Image.LANCZOS).save(os.path.join(out, f"{nm}_{t:.2f}.png"))
    else:
        for nm in names:
            render(nm, out)
