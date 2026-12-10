"""STAGE 6 · EP19 all 26 scenes with their FINAL cameras, captions and UI — as key frames and short clips.
NOT the episode and NOT a full render: every frame carries a TEST bar; clips cover only the moments asked for.

  python3 ep19/tests/stage6_scenes.py sheet            3 frames per scene (start / middle / end) at phone size
  python3 ep19/tests/stage6_scenes.py clip NAME        one of CLIPS (short test clip, mp4 + per-frame pose check)
  python3 ep19/tests/stage6_scenes.py frames SC u...   single frames of scene SC at screen seconds u

Screen time u inside a scene maps 1:1 to game time (g0 + u), except the stop frame s04, the stills s25 and the
UI scenes s23 / s26. Cameras are functions of game time; ZOOM gives an optional push-in on one player.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage5_scenes as S                                # noqa: E402
from common import mp4                                   # noqa: E402
import ep17                                              # noqa: E402

F, B, P, U, X = S.F, S.B, S.P, S.U, S.X
OUT = os.path.join(HERE, "../out/tests/" + os.environ.get("EP19_STAGE", "stage7"))
os.makedirs(OUT, exist_ok=True)
FPS = 30
W_, Y_, G_, R_ = F.W_, F.Y_, F.G_, F.R_


def at(sid, who, t):
    return B.tracks(sid)[who].at(t)


def shoulder(sid, who="YOU", back=2.4, h=2.6, zmin=0.4, dx=.6):
    """over YOU's right shoulder, looking up the pitch (EP18 CAM17 style), riding with him"""
    def f(t):
        x, z = at(sid, who, t)
        return F.SCam(x + dx, max(zmin, z - back), h, 370, f=900)
    return f


def mix(sid, a, b, k=.55, back=12.0, h=6.0, dx=0.0):
    """camera on the run of player a, but wide enough to keep the ball b readable"""
    def f(t):
        if b == "ball":
            bx, bz = S.smooth_ball(sid, t)
        else:
            bx, bz = at(sid, b, t)
        ax, az = at(sid, a, t)
        x, z = k * ax + (1 - k) * bx, k * az + (1 - k) * bz
        return F.SCam(.7 * x + dx, z - back, h, 320, f=950)
    return f


fixed = S.fixed
CAM = {
    "s01": shoulder("A", back=5.0, h=4.2, dx=1.1),        # high enough to see the ball leave YOU's foot
    "s02": S.cam_up("A", back=10, h=8.0, hor=300),
    "s03": S.cam_up("A", back=10, h=8.0, hor=300),
    "s05": S.cam_up("A"),
    "s06": S.cam_up("A"),
    "s07": fixed(F.SCam(2.6, 17.5, 3.2, 540, f=700)),   # render 3: behind Leo, toward Kai's goal (it is in frame)
    "s08": lambda t: F.SCam(1.0, 26.5, 4.0, 330, f=950) if t < 16.3 else F.SCam(1.6, 8.0, 3.2, 330, f=950),
    "s09": S.cam_up("M14"),
    "s10": fixed(F.SCam(-0.8, 12.0, 4.4, 320, f=950)),
    "s11": S.cam_up("M38"),
    "s12": shoulder("B", zmin=0.4),
    "s13": fixed(F.SCam(2.4, 2.6, 3.0, 340, f=950)),   # from our goal: #17 comes at us, face to camera
    "s14": fixed(F.SCam(0.3, 17.0, 5.5, 330, down=True, f=950)),   # behind #6 and #17: both runners and YOU
    "s15": fixed(F.SCam(-0.4, 12.5, 4.2, 330, down=True, f=950)),
    "s16": fixed(F.SCam(0.2, 1.0, 2.6, 360, f=900)),
    # s17: first YOU with the ball in his hands (the camera comes back to him), then his eyes: Leo covered, #3
    "s17": lambda t: F.SCam(-0.8, 5.4, 2.6, 330, down=True, f=950) if t < 14.3 else F.SCam(0.4, 0.2, 3.0, 370, f=900),
    "s18": shoulder("B", zmin=0.5),
    "s19": S.cam_up("B", back=10, h=6.0),
    # s20 from Kai's end: from our side Dante stood between the camera and Leo and hid him and the ball at the
    # first touch; from here Leo is nearer than Dante and the ball at his foot is nearer still
    "s20": fixed(F.SCam(2.6, 38.5, 4.0, 560, down=True, f=950)),
    # stage 8: from behind the shooter, camera ahead of #3/#8 so nobody passes the lens; the net no longer fills the frame
    "s21": fixed(F.SCam(1.8, 21.0, 3.4, 560, f=760)),
    "s22": fixed(F.SCam(4.6, 33.5, 2.6, 340, down=True, f=950)),   # behind Leo: his arm and #3 in one frame
    "s24": fixed(F.SCam(1.0, 11.0, 2.8, 520, f=950)),   # Kai, #17 and #3 in one frame, mid-screen
    "s25": shoulder("HT", back=2.0, h=2.4),
}
ZOOM = {   # scene -> fn(game t) -> (zoom, who, dy) or None
    "s02": lambda t: (1.8, "N3", -90),
    "s03": lambda t: (1.5, "N3", -90),
    "s17": lambda t: (1.6, pan("LEO", "N3", 14.6, 15.0, t), -40) if t >= 14.3 else None,
    "s06": lambda t: (1.6, "N8", -90),
    "s08": lambda t: (2.6, "N17", -110) if t >= 16.3 else None,
    "s07": lambda t: (1.45, mid3("LEO", "DANTE", "DANTE", t), -70, 0.5),   # render 3: Leo + Dante big, goal kept
    "s13": lambda t: (1.5, "N17", -90),
    "s21": lambda t: s21_zoom(t),   # stage 8 framing; render 2: push in on the net for the goal, back out for Leo
    "s20": lambda t: (1.0 + .45 * ease((t - 22.0) / .8), "LEO", -60, ease((t - 22.0) / .8)),   # push in on Leo for the check and spin, Leo to the middle
    "s24": lambda t: (S24_K, mid3("KAI", "N17", "N3", t), -40, 1.0),   # push-in that keeps Kai, #17 and #3
    "s25": lambda t: (1.2, "N3", -60),
}
CAPS = {   # scene -> [(first screen second, text, key words)]
    "s01": [(0.0, "YOU SAID: SHORT.", {"SHORT."}), (1.2, "NOBODY KNOWS HIS FIRST TOUCH.", {"FIRST", "TOUCH."})],
    "s02": [(0.1, "HEAVY.", {"HEAVY."})],      # render 2: on the touch, not after it
    "s03": [(0.0, "#17 IS ON HIM.", {"#17"}), (1.5, "HE DOESN'T PANIC.", {"PANIC."})],
    "s04": [(0.0, "ONE METRE FROM 0–2.", {"0–2."})],
    "s05": [(0.0, "SIMPLE. SIX METRES.", {"SIMPLE."}), (1.3, "THE SPACE #17 LEFT.", {"SPACE"})],
    "s06": [(0.0, "#8 HAS TIME.", {"TIME."}), (1.1, "FOR ONCE, HE LOOKS UP.", {"UP."})],
    "s07": [(0.0, "FIRST REAL ATTACK.", {"ATTACK."}), (1.3, "DANTE BLOCKS IT.", {"BLOCKS"})],
    "s08": [(0.6, "BUT #17 SAW THAT TOUCH.", {"#17", "SAW"})],
    "s09": [(0.0, "TWO TOUCHES.", {"TWO"})],
    "s10": [(0.0, "#17 ISN'T WATCHING THE BALL.", {"#17"})],
    "s11": [(0.0, "EVERY TIME — TWO TOUCHES.", {"TWO"})],
    "s12": [(0.0, "43'. SHORT AGAIN. CLEANER.", {"CLEANER."}), (1.8, "BUT HE WAITS.", {"WAITS."})],
    "s13": [(0.8, "#17 KNEW.", {"KNEW."})],                     # after the steal (game 3.25 = 0.65 s in)
    "s14": [(0.0, "TWO ON ONE.", {"TWO", "ONE."}), (1.4, "YOU STAY ON YOUR FEET.", {"FEET."})],
    "s15": [(1.0, "LOW.", {"LOW."}), (1.5, "HELD.", {"HELD."})],  # shot 8.88 = 0.98 s in, held 9.30
    "s16": [],
    "s17": [(0.0, "YOU LOOK FOR LEO. COVERED.", {"COVERED."}), (1.7, "#3 LOOKS AT THE GRASS.", {"GRASS."})],
    "s18": [(0.0, "YOU GIVE IT TO HIM. AGAIN.", {"AGAIN."})],
    "s19": [(0.0, "#17 IS BEHIND HIM.", {"#17"}), (1.3, "ONE TOUCH. TO #8.", {"ONE", "TOUCH."})],
    "s20": [(0.0, "#8 LOOKS UP.", {"UP."}), (1.6, "LEO SHOWS… AND SPINS.", {"SPINS."})],
    "s21": [(0.0, "KAI COMES OUT. LEO IS FASTER.", {"FASTER."}), (1.5, "ONE–ONE.", {"ONE–ONE."})],
    "s22": [(0.4, "LEO POINTS.", {"POINTS."}), (1.2, "AT #3.", {"#3."})],
    "s23": [(0.0, "HALF-TIME.", {"HALF-TIME."})],
    "s24": [(0.6, "KAI: \"#17. STAY ON #3.", {"#17.", "#3."}), (2.2, "DON'T GIVE HIM SPACE.\"", {"SPACE.\""})],
    "s25": [(0.0, "YOU HEARD IT. HE DIDN'T.", {"DIDN'T."})],
    "s26": [(0.0, "WHAT DO YOU TELL #3?", {"#3?"}), (3.6, "COMMENT 1 OR 2.", {"1", "2."})],
}
SCORE = {"A": "6' · 0–1", "B": "43' · 0–1", "M14": "14' · 0–1", "M27": "27' · 0–1", "M38": "38' · 0–1",
         "HT": "HT · 1–1"}   # render 2: the chip stays on through the montage and half-time


def scene_row(sc):
    return next(r for r in P.SCENES if r[0] == sc)


def game_t(sc, u):
    _, sid, g0, g1, screen = scene_row(sc)
    if sid == "UI" or g1 <= g0:
        return sid, g0
    return sid, min(g1, g0 + u)


def caption(im, sc, u):
    lines = [c for c in CAPS.get(sc, []) if c[0] <= u]
    if not lines:
        return
    _, text, keys = lines[-1]
    F.caption(im, [(w, 0, Y_ if w in keys else W_) for w in text.split()], 1.0, y=150, size=50)


def zoom(im, sc, sid, t, c):
    z = ZOOM.get(sc)
    zz = z(t) if z else None
    if not zz:
        return im
    k, who, dy = zz[:3]
    centre = len(zz) > 3 and zz[3]
    x, y = c.p(*(who(sid) if callable(who) else at(sid, who, t)))
    y += dy
    dx = 0.0
    if centre and k > 1.0:
        # pan the crop so the target moves toward the middle, but never past the edge of the drawn frame
        nw = 720 / k
        base = x - nw * (x / 720)                          # crop left edge without a pan
        dx = (360 - x) * centre
        dx = max(-(720 - nw - base) * k, min(base * k, dx))
    return ep17.zcam(im.convert("RGBA"), k, x, y, dx=dx).convert("RGB")


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def pan(a, b, t0, t1, t):
    """zoom centre moving smoothly from player a to player b between game t0 and t1"""
    k = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    k = k * k * (3 - 2 * k)
    def f(sid):
        (ax, az), (bx, bz) = at(sid, a, t), at(sid, b, t)
        return ax + (bx - ax) * k, az + (bz - az) * k
    return f


S24_K = 1.0     # tested 1.2 and 1.35: Kai or #3 leaves the frame (s24k test) -> no push-in


def mid3(a, b, d, t):
    def f(sid):
        ps = [at(sid, n, t) for n in (a, b, d)]
        return sum(p[0] for p in ps) / 3, sum(p[1] for p in ps) / 3
    return f


def s21_zoom(t):
    g = ease((t - 25.15) / .45) * (1 - ease((t - 26.3) / .6))          # 0 -> 1 on the shot, back to 0 after the goal
    m = mid("LEO", "KAI", t)
    def who(sid):
        mx_, mz = m(sid)
        return mx_ + (-1.6 - mx_) * g, mz + (40.8 - mz) * g
    return (1.0 + .2 * ease((t - 24.4) / .6) + .6 * g, who, -40 * (1 - g), 1.0)


def mid(a, b, t):
    def f(sid):
        (ax, az), (bx, bz) = at(sid, a, t), at(sid, b, t)
        return (ax + bx) / 2, (az + bz) / 2
    return f


def unPt(Pt, X, Y):
    """inverse of the top-down projection (it is affine): screen -> pitch"""
    ox, oy = Pt(0, 0)
    ax, ay = Pt(1, 0)
    bx, by = Pt(0, 1)
    a, b, c_, d = ax - ox, bx - ox, ay - oy, by - oy
    det = a * d - b * c_
    X, Y = X - ox, Y - oy
    return ((d * X - b * Y) / det, (-c_ * X + a * Y) / det)


def topdown_s04():
    im = Image.new("RGB", (720, 1280), F.NAVY)
    Pt = F.topdown(im)
    t = 8.0
    ps = {n: tr.at(t) for n, tr in B.tracks("A").items()}
    b = B.ball("A").at(t)
    d = ImageDraw.Draw(im)
    x6, y6 = Pt(*ps["N6"])
    gx, gy = Pt(-1.0, 4.0)
    d.line([(x6, y6), (gx, gy)], fill=R_, width=8)                         # #6 ready to run at our goal
    d.polygon([(gx, gy + 18), (gx - 14, gy - 6), (gx + 14, gy - 6)], fill=R_)
    x17, y17 = Pt(*ps["N17"])
    bx, by = Pt(b[0], b[1])
    d.line([(x17, y17), (bx, by)], fill=Y_, width=4)                       # the 1 m between #17's toe and the ball
    dp = {n: ps[n] for n in ps}
    (a3, b3), (a7, b7) = Pt(*dp["N3"]), Pt(*dp["N17"])   # render 3: the card is a diagram — keep #3's disc clear of #17's
    gap = math.hypot(a3 - a7, b3 - b7)
    if gap < 64:
        ux, uy = ((a3 - a7) / gap, (b3 - b7) / gap) if gap > 1 else (-1.0, 0.0)
        m = (64 - gap) / 2
        dp["N3"], dp["N17"] = unPt(Pt, a3 + ux * m, b3 + uy * m), unPt(Pt, a7 - ux * m, b7 - uy * m)
    F.discs(im, Pt, dp, ball=(b[0], b[1]), hi=("N3", "N17"))
    return im


def ui_frame(sc, u):
    if sc == "s23":
        im = render_game("s22", 2.39, raw=True)
        im = ep17.dim(im.convert("RGBA"), .45).convert("RGB")
        U.scoreboard(im, "", min(1.0, u / .4))         # render 3: one HALF-TIME. only (the caption)
        return im
    if sc == "s26":
        im = render_game("s25", 1.79, raw=True)
        im = ep17.zcam(im.convert("RGBA"), 1.0 + .04 * ease(u / 7.2), 360, 700)   # render 3: a slow 4 % push-in behind the cards
        im = ep17.dim(im, .55).convert("RGB")
        U.vote_cards(im, min(1.0, u / .4), min(1.0, max(0.0, (u - .5) / .4)),
                     hi=(.5 + .5 * math.sin((u - 3.2) * 7)) if u > 3.2 else 0.0)   # render 2: card 1 pulses once "1" is typed
        txt = "1" if u > 3.2 else ""
        U.comment_box(im, txt, int(u * 3) % 2 == 0)
        return im
    raise KeyError(sc)


GOAL_T = 25.85          # render 2: the ball reaches the back of the net (positions19 ball_B 'net' roll ends 25.9)


def net_bulge(im, c, dt):
    """EP19 layer: the back net gives where the ball hits it — a damped spring of white mesh arcs around the ball
    (ep6 persp.goal3d is not touched)."""
    d = ImageDraw.Draw(im)
    amp = math.exp(-dt * 4.5) * abs(math.cos(dt * 18))
    if amp < .08:
        return
    x, y = c.p(-1.85, 41.4, 0.25)
    k = max(4.0, c.k(41.4) * .35)
    for r in (1.0, 1.7, 2.4):
        rr = k * r * (1 + .5 * amp)
        d.arc([x - rr, y - rr * .7, x + rr, y + rr * .7], 200, 340, fill=(250, 250, 250), width=max(2, int(k * .25)))


def render_game(sc, u, raw=False, fi=None):
    sid, t = game_t(sc, u)
    if sc == "s04":
        return topdown_s04()
    cam = CAM[sc]
    c = cam(t)
    im = S.frame(sid, t, cam, None, fi=fi)
    if sc == "s21" and GOAL_T <= t < GOAL_T + .8:
        net_bulge(im, c, t - GOAL_T)
    im = zoom(im, sc, sid, t, c)
    if sid in S.MINUTE:
        U.minute(im, S.MINUTE[sid].strip(), k=min(1.0, u / .25))
    if sid in SCORE and not raw:
        U.score_chip(im, SCORE[sid] if not (sid == "B" and t >= GOAL_T) else "44' · 1–1")
    return im


def render(sc, u, fi=None, test=True):
    row = scene_row(sc)
    im = ui_frame(sc, u) if row[1] == "UI" else render_game(sc, u, fi=fi)
    F.banner(im, 19)
    caption(im, sc, u)
    if test:
        d = ImageDraw.Draw(im)
        d.rectangle([0, 1200, 720, 1280], fill=(10, 14, 32))
        sid, t = game_t(sc, u)
        d.text((20, 1210), f"TEST · {sc}  screen {u:4.2f}/{row[4]:.1f} s · {sid} game {t:5.2f}", fill=(255, 220, 60))
        d.text((20, 1240), "not the episode", fill=(255, 255, 255))
    return im


def sheet():
    """3 frames per scene, phone size (360 x 640 = what a phone shows at 1/2 of 720 x 1280)"""
    rows = []
    for sc, sid, g0, g1, screen in P.SCENES:
        rows.append([render(sc, u).resize((240, 427), Image.LANCZOS) for u in (0.1, screen / 2, screen - .05)])
    per = 6                                             # 6 scenes per sheet: 2 rows x 3 scenes x 3 frames
    for k in range(0, len(rows), per):
        part = rows[k:k + per]
        im = Image.new("RGB", (9 * 244 + 16, 2 * 431), (0, 0, 0))
        for i, r in enumerate(part):
            for j, f in enumerate(r):
                im.paste(f, ((i % 3) * (3 * 244 + 8) + j * 244, (i // 3) * 431))
        im.save(os.path.join(OUT, f"sheet_{k // per + 1}.png"))
    print("sheet ->", OUT)


def clip(name, scenes):
    fdir = os.path.join(OUT, name)
    os.makedirs(fdir, exist_ok=True)
    B.rec = X.transitions.Recorder()
    i, cuts = 0, []
    for sc in scenes:
        cuts.append(i)
        screen = scene_row(sc)[4]
        for k in range(int(round(screen * FPS))):
            render(sc, k / FPS, fi=i).save(os.path.join(fdir, f"f_{i:04d}.png"))
            i += 1
    X.checks.report(B.rec.check(FPS, cuts=cuts), f"{name} · pose transitions")
    mp4(os.path.join(fdir, "f_%04d.png"), os.path.join(OUT, f"{name}.mp4"))
    print(f"{name}: {i} frames, {i / FPS:.1f} s")


CLIPS = {
    "c01_frame0": ["s01", "s02"],            # who passes, arrival at #3 on the cut, heavy touch close
    "c07_slide": ["s07", "s08"],             # Dante's slide in the scene, the loop to Kai, #17 close-up
    "c12_realtime": ["s12", "s13", "s14", "s15"],   # read in real time
    "c16_getup": ["s15", "s16", "s17"],      # YOU gets up off camera; the ball when the camera comes back
    "c20_goal": ["s19", "s20", "s21", "s22"],  # camera on Leo, ball readable; Leo's gesture
    "c24_order": ["s24", "s25"],
    "c26_vote": ["s25", "s26"],               # render 2: cards clear of TikTok buttons, card 1 pulses             # Kai's gesture
}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "sheet":
        sheet()
    elif cmd == "clip":
        for n in sys.argv[2:]:
            clip(n, CLIPS[n])
    elif cmd == "frames":
        sc = sys.argv[2]
        for u in sys.argv[3:]:
            render(sc, float(u)).save(os.path.join(OUT, f"{sc}_{float(u):.2f}.png"))
