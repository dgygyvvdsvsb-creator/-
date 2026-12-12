"""EP20 · short isolated TEST clips (not the episode, not a full render, no voice, no SFX).

Built on the existing EP18/EP19 drawing functions (imported read-only); everything new lives in this file.
Engine (ep6), EP01–EP19 code and outputs are untouched.

  python3 ep20/tests/tests20.py s01|s03|s05|s06 [frames t...]
      clip  -> ep20/out/tests/clips/EP20_test_<scene>.mp4 + <scene>_phone_sheet.png (frames at phone size)
      frames-> ep20/out/tests/clips/<scene>_<t>.png (full size)
"""
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../ep19/tests"))
import stage6_scenes as S6                               # noqa: E402

S, F, U = S6.S, S6.F, S6.U
W_, Y_ = F.W_, F.Y_
FPS = 30
OUT = os.path.join(HERE, "../out/tests/clips")
WORK = "/tmp/claude-0/s/293483766540/scratchpad/ep20_clips"
os.makedirs(OUT, exist_ok=True)
GREEN = (60, 220, 110)
PURPLE = (190, 120, 255)
STRIDE = 1.5                                             # metres per full run cycle (feet do not slide)


# ---------------------------------------------------------------- motion helpers
class Path:
    """piecewise-linear track [(t, x, z), ...]; run phase from the distance travelled"""

    def __init__(self, keys):
        self.k = keys
        self.cum = [0.0]
        for (t0, x0, z0), (t1, x1, z1) in zip(keys, keys[1:]):
            self.cum.append(self.cum[-1] + math.hypot(x1 - x0, z1 - z0))

    def at(self, t):
        k = self.k
        if t <= k[0][0]:
            return k[0][1], k[0][2], 0.0
        for i, ((t0, x0, z0), (t1, x1, z1)) in enumerate(zip(k, k[1:])):
            if t <= t1:
                a = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                x, z = x0 + (x1 - x0) * a, z0 + (z1 - z0) * a
                return x, z, self.cum[i] + math.hypot(x - x0, z - z0)
        return k[-1][1], k[-1][2], self.cum[-1]

    def speed(self, t):
        a, b = self.at(t - .05), self.at(t + .05)
        return (b[2] - a[2]) / .1


def body(name, path, t, face, pose=None, **kw):
    """sprite kwargs: run when moving (phase from distance), else the given pose (default stand)"""
    x, z, d = path.at(t)
    if pose is None:
        pose = "run" if path.speed(t) > .6 else "stand"
    if pose == "run":
        kw["phase"] = (d / STRIDE) % 1.0
    return x, z, dict(name=name, face=face, pose=pose, **kw)


def sp(c, spec):
    spec = dict(spec)
    name, face = spec.pop("name"), spec.pop("face")
    return F.sprite(name, c, face, **spec)


def ring(img, c, x, z, col, k=1.0):
    if k <= 0 or c.depth(z) < .8:
        return
    sx, sy = c.p(x, z)
    r = .62 * c.k(z) * min(1.0, k * 1.6)
    d = ImageDraw.Draw(img, "RGBA")
    for w, a in ((max(3, int(r * .10)), 230),):
        d.ellipse([sx - r, sy - r * .32, sx + r, sy + r * .32], outline=col + (a,), width=w)


def chip(im, c, x, z, text, col, k=1.0):
    """number/name tag above the head, never on the face"""
    if k <= 0 or c.depth(z) < .8:
        return
    sx, sy = c.p(x, z, 1.8)
    if not (10 <= sx <= 710 and 200 <= sy <= 1230):
        return                                            # not on screen: no tag
    s = U._pop(min(1.0, k))
    d = ImageDraw.Draw(im)
    fo = F.font(900, max(1, int(30 * s)))
    w = d.textlength(text, font=fo)
    sx = max(w / 2 + 14, min(706 - w / 2, sx))
    sy = max(330, sy - 30)
    d.rounded_rectangle([sx - w / 2 - 12, sy - 22, sx + w / 2 + 12, sy + 20], radius=10, fill=(10, 14, 32),
                        outline=col, width=3)
    d.text((sx, sy), text, font=fo, fill=col, anchor="mm")


def cap(im, text, keys=(), y=170, size=54, col=None):
    F.caption(im, [(w, 0, Y_ if w in keys else (col or W_)) for w in text.split()], 1.0, y=y, size=size)


def window(t, t0, t1):
    """0..1 pop-in, 1 while shown, 0 outside"""
    if t < t0 or t >= t1:
        return 0.0
    return min(1.0, (t - t0) / .18)


def draw(c, acts, rings=(), chips=(), ball=None, after=None):
    """acts: [(x, z, sprite_or_spec, Y)], ball: (x, z, Y) or None"""
    img = F.world(c)
    F.goals(img, c, False)
    for (x, z, col, k) in rings:
        ring(img, c, x, z, col, k)
    al = []
    for a in acts:
        x, z, s, Y = a
        if isinstance(s, dict):
            s = sp(c, s)
        al.append((x, z, s, Y, 1.6))
    if ball is not None:
        al.append((ball[0], ball[1], "ball", ball[2], 0))
    F.draw_actors(img, c, al)
    F.goals(img, c, True)
    im = img.convert("RGB")
    for (x, z, text, col, k) in chips:
        chip(im, c, x, z, text, col, k)
    if after:
        after(im)
    return im


def lying_lift(sprite):
    return S.ground_lift(sprite)


# ---------------------------------------------------------------- S01 — the dummy (0.0–4.0)
# ball: straight line from YOU's roll through #3's feet to #8; decelerating roll
S1_P0, S1_P1 = (2.2, 5.6), (0.48, 18.5)              # runs on past #8's left side; he takes it turning
S1_L = math.hypot(S1_P1[0] - S1_P0[0], S1_P1[1] - S1_P0[1])
S1_V0, S1_A = 6.5, 1.08


def s1_game(u):
    """screen time -> game time: 0.5x slow-down on screen 0.75–1.15 around the ball passing #3's feet (game 0.89)"""
    if u < .75:
        return u
    if u < 1.15:
        return .75 + .5 * (u - .75)
    return u - .2


def s1_ball(g):
    s = min(S1_L, S1_V0 * g - .5 * S1_A * g * g)
    k = s / S1_L
    return S1_P0[0] + (S1_P1[0] - S1_P0[0]) * k, S1_P0[1] + (S1_P1[1] - S1_P0[1]) * k, s


S1 = dict(
    YOU=Path([(0, 2.5, 3.5), (1.0, 2.5, 3.5), (3.8, 1.8, 3.0)]),
    N3=Path([(0, 1.5, 11.0), (1.4, 1.5, 11.0), (3.8, 1.0, 13.0)]),
    N17=Path([(0, 2.9, 13.4), (.9, 2.1, 11.8), (1.1, 2.0, 11.6), (3.8, 2.1, 12.8)]),      # from behind-right
    N6=Path([(0, -1.6, 14.2), (.95, .6, 11.8), (1.15, .7, 11.6), (3.8, .4, 12.9)]),      # from behind-left
    N8=Path([(0, 1.0, 17.5), (2.2, 1.0, 17.6), (2.55, .7, 18.3), (3.8, .8, 20.3)]),
    DANTE=Path([(0, 4.5, 22.0), (3.8, 3.6, 22.8)]),
    LEO=Path([(0, 5.5, 24.0), (3.8, 5.5, 26.5)]),
    KAI=Path([(0, 0.0, 38.6), (3.8, 0.3, 38.4)]),
)
S1_CAMS = [(0.0, 1.25, lambda g: F.SCam(1.9 - .1 * min(g, 1.5), 3.6 + .8 * min(g, 1.5), .55, 640, down=False, f=900)),
           (1.25, 4.0, lambda g: F.SCam(1.7, max(24.1, S1['N8'].at(g)[1] + 6.5), 4.5, 300, down=True, f=900))]


def s01(u):
    g = s1_game(u)
    cam = next(cf for t0, t1, cf in S1_CAMS if t0 <= u < t1) if u < 4.0 else S1_CAMS[-1][2]
    c = cam(g)
    bx, bz, s = s1_ball(g)
    if g >= 2.55:                                         # #8 takes it on the turn and pushes it on (no jump)
        x8, z8, _ = S1["N8"].at(g)
        k = min(1.0, (g - 2.55) / .3)
        bx, bz = x8 - .22 + .12 * k, z8 + .2 + .35 * k
    acts = []
    acts.append((*S1["YOU"].at(g)[:2], body("YOU", S1["YOU"], g, "up", pose="kick" if g < .25 else "stand",
                                            phase=1.0)[2], 0))
    # #3: watches the ball, checks over his shoulders (eyes left, then right), opens his legs, lets it run
    look = -1 if .15 <= g < .38 else (1 if .45 <= g < .62 else 0)
    p3 = "ready" if .55 <= g < 1.25 else None
    x3, z3, sp3 = body("N3", S1["N3"], g, "down" if g < 1.4 else "up", pose=p3, look=look)
    acts.append((x3, z3, sp3, 0))
    # #17: presses into #3's back, then has to turn (slow): faces down until 1.6, a stand frame, then up
    f17 = "down" if g < 1.6 else "up"                     # slow turn: a stand frame, then he faces the ball
    p17 = None if g < .9 else ("ready" if g < 1.6 else ("stand" if g < 1.85 else None))
    acts.append((*S1["N17"].at(g)[:2], body("N17", S1["N17"], g, f17, pose=p17)[2], 0))
    f6 = "down" if g < 1.5 else "up"
    p6 = None if g < .95 else ("ready" if g < 1.5 else None)
    acts.append((*S1["N6"].at(g)[:2], body("N6", S1["N6"], g, f6, pose=p6)[2], 0))
    p8 = "ready" if g < 2.1 else ("stand" if g < 2.25 else None)
    acts.append((*S1["N8"].at(g)[:2], body("N8", S1["N8"], g, "down" if g < 2.2 else "up", pose=p8)[2], 0))
    for n, f in (("DANTE", "down"), ("LEO", "up"), ("KAI", "down")):
        acts.append((*S1[n].at(g)[:2], body(n, S1[n], g, f)[2], 0))
    rings, chips = [], []
    for n, col, t0 in (("N3", GREEN, 0.0), ("N17", PURPLE, .15), ("N6", PURPLE, .3)):
        x, z, _ = S1[n].at(g)
        rings.append((x, z, col, window(u, t0, 1.5)))
        chips.append((x, z, {"N3": "#3", "N17": "#17", "N6": "#6"}[n], col, window(u, t0, t0 + 1.2)))
    x8, z8, _ = S1["N8"].at(g)
    rings.append((x8, z8, GREEN, window(u, 1.25, 3.2)))
    chips.append((x8, z8, "#8", GREEN, window(u, 1.25, 2.6)))

    def after(im):
        if u < 1.25:
            cap(im, "THEY'RE BOTH GOING FOR HIM.", keys=("BOTH",))
        elif 2.4 <= u < 4.0:
            cap(im, "HE NEVER TOUCHED IT.", keys=("NEVER",))
        if .75 <= u < 1.15:
            ImageDraw.Draw(im).text((690, 1150), "0.5×", font=F.font(800, 22), fill=(200, 200, 210), anchor="rm")
    return draw(c, acts, rings, chips, ball=(bx, bz, 0), after=after)


# ---------------------------------------------------------------- S03 — Kai reads the pass (local 0.0–5.0 = 7.0–12.0)
S3 = dict(
    N8=Path([(0, .9, 25.6), (1.4, 1.1, 27.2), (2.0, 1.4, 28.4), (5.0, 1.4, 29.0)]),
    DANTE=Path([(0, 3.5, 27.5), (1.4, 2.1, 28.4), (1.7, 2.2, 28.8), (2.6, 2.9, 32.2), (5.0, 3.0, 33.6)]),  # turns, chases Leo
    LEO=Path([(0, 5.0, 28.0), (.7, 4.6, 29.6), (2.0, 3.4, 34.3), (2.45, 3.3, 35.15), (2.8, 3.4, 35.5),
              (5.0, 3.9, 34.6)]),                     # arrives half a step late, pulls up beside Kai
    KAI=Path([(0, 0.0, 39.0), (.6, 0.0, 39.0), (2.25, 2.2, 35.75), (5.0, 2.2, 35.75)]),
    N6=Path([(0, -2.0, 15.5), (5.0, -.6, 24.0)]),
    N3=Path([(0, 1.2, 16.0), (5.0, 1.0, 20.0)]),
    N17=Path([(0, 1.9, 16.8), (5.0, 1.6, 20.8)]),
)
S3_PASS, S3_ARRIVE = 1.4, 2.32
S3_B0, S3_B1 = (1.25, 27.55), (2.45, 35.55)


def s3_ball(t):
    if t < S3_PASS:                                       # dribble: touches every 0.5 s, ball 0.4–0.9 m ahead
        x, z, _ = S3["N8"].at(t)
        ph = (t % .5) / .5
        return x + .1, z + .4 + .5 * (1 - abs(1 - 2 * ph)), 0
    if t < S3_ARRIVE:
        a = (t - S3_PASS) / (S3_ARRIVE - S3_PASS)
        a = 1 - (1 - a) ** 1.25                           # slows a little on the grass
        return S3_B0[0] + (S3_B1[0] - S3_B0[0]) * a, S3_B0[1] + (S3_B1[1] - S3_B0[1]) * a, 0
    return None                                           # under Kai


def _c3a1(t):
    x, z, _ = S3["N8"].at(t)
    return F.SCam(x + .3, z + 3.4, 1.55, 520, down=True, f=1000)     # in front of #8: we see his eyes


S3_CAMS = [(0.0, .75, _c3a1),
           (.75, 2.05, lambda t: F.SCam(1.8, 19.5, 6.2, 290, down=False, f=760)),   # high, behind #8: all four
           (2.05, 5.01, lambda t: F.SCam(1.8, 22.0, 6.0, 280, down=False, f=1150))]  # behind the play: Kai, ball, Leo
T_TAC = 4.1                                               # P1: 0.9 s tactical diagram 4.1–5.0 (replaces most of 3c)


def kai_sprite(c, t):
    x, z, _ = S3["KAI"].at(t)
    if t < .6:
        return x, z, dict(name="KAI", face="down", pose="ready"), 0
    if t < 2.15:
        return x, z, body("KAI", S3["KAI"], t, "down")[2], 0
    if t < 3.35:                                          # down on the ball: dive sprite toward +x, flat on the grass
        spr = F.dive_sprite("KAI", c, "down", 1)
        return x + .15, z - .1, spr, S.ground_lift(spr) if t >= 2.3 else .25
    if t < 3.6:                                           # sits up, ball in his gloves
        return x, z, dict(name="KAI", face="down", pose="sit"), 0
    spec = dict(name="KAI", face="down", pose="hold")
    if t >= 3.75:                                         # up, points at #8 (screen side follows the camera)
        sp_ = F.sprite("KAI", c, "down", pose="catch" if not c.down else "stand")
        from poses19 import point
        return x, z, point(sp_), 0
    return x, z, spec, 0


def s03(t):
    cam = next(cf for t0, t1, cf in S3_CAMS if t0 <= t < t1)
    c = cam(t)
    acts = []
    head_up = .6 <= t < 1.6
    x8_, z8_, spec8 = body("N8", S3["N8"], t, "up", pose="kick" if 1.25 <= t < 1.55 else None,
                           phase=min(1, (t - 1.25) / .25))
    spr8 = sp(c, spec8)
    if t < .6 and c.down:                                 # dribbling head down (his habit), front view
        spr8 = S.head_down(spr8)
    acts.append((x8_, z8_, spr8, 0))
    acts.append((*S3["DANTE"].at(t)[:2], body("DANTE", S3["DANTE"], t, "down")[2], 0))
    lx, lz, _ = S3["LEO"].at(t)
    acts.append((lx, lz, body("LEO", S3["LEO"], t, "up" if t < 3.2 else "down")[2], 0))
    acts.append(kai_sprite(c, t))
    for n, f in (("N6", "down"), ("N3", "up"), ("N17", "down")):
        acts.append((*S3[n].at(t)[:2], body(n, S3[n], t, f)[2], 0))
    b = s3_ball(t)
    if b is None:                                         # the ball under Kai's gloves, at his chest side
        kx, kz, _ = S3["KAI"].at(t)
        b = (S3_B1[0], S3_B1[1], 0) if t < 3.35 else None
    if b is None:
        kx, kz, _ = S3["KAI"].at(t)
        b = (kx, kz - .22, .92) if c.down else ((kx + .1, kz + .25, .45) if t < 3.6 else (kx + .37, kz + .22, .56))
    rings, chips = [], []
    kx, kz, _ = S3["KAI"].at(t)
    lx, lz, _ = S3["LEO"].at(t)
    chips.append((kx, kz, "KAI", PURPLE, window(t, 0.0, 1.2)))
    chips.append((lx, lz, "LEO", GREEN, window(t, 0.0, 1.2)))
    rings.append((kx, kz, PURPLE, window(t, .75, 1.7)))  # Kai's start: the moment #8 looks up
    x8, z8, _ = S3["N8"].at(t)
    x6, z6, _ = S3["N6"].at(t)
    rings.append((x8, z8, GREEN, window(t, 3.75, T_TAC)))
    chips.append((x8, z8, "#8", GREEN, window(t, 3.75, T_TAC)))

    def after(im):
        if .75 <= t < 2.4:
            cap(im, "KAI SAW IT FIRST.", keys=("FIRST.",))
        if t >= 3.7:
            cap(im, "#6 — TAKE #8.", keys=("#6", "#8."), col=(235, 225, 255))
    if t >= T_TAC:
        return tactical(S3_TAC, t - T_TAC, after)
    return draw(c, acts, rings, chips, ball=b, after=after)


# ---------------------------------------------------------------- P1: tactical diagram (top-down, positions from the shot)
def _tac_pos(n):
    return S3[n].at(T_TAC)[:2]


S3_TAC = dict(
    players=[("#8", "N8", GREEN), ("#3", "N3", GREEN), ("LEO", "LEO", GREEN),
             ("#6", "N6", PURPLE), ("#17", "N17", PURPLE), ("KAI", "KAI", PURPLE), ("DANTE", "DANTE", PURPLE)],
    hot=("#8", "#6", "#3", "#17"),                        # the four that carry the idea; the rest dimmed
    arrow=("N6", "N8"),                                   # #6 -> #8
    pair=("N17", "N3"),                                   # #17 stays on #3
    ball="KAI",
)
TAC_X, TAC_Z = (-6.5, 9.5), (16.0, 40.6)                  # the part of the pitch shown (our attack goes UP)


def tactical(spec, u, after=None):
    """0.9 s top-down board: dark UI background, pitch panel, team tokens, one arrow, one marking pair"""
    W, H = 720, 1280
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(H):                                    # UI gradient #05081A -> #19255A
        a = y / H
        d.line([(0, y), (W, y)], fill=(int(5 + 20 * a), int(8 + 29 * a), int(26 + 64 * a)))
    pop = .85 + .15 * U._pop(min(1.0, u / .12))
    y0, y1 = 300, 1170                                    # below the caption, above the TikTok UI band
    sc = (y1 - y0) / (TAC_Z[1] - TAC_Z[0])               # px per metre
    x0 = W / 2 - sc * (TAC_X[1] - TAC_X[0]) / 2
    x1 = W - x0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    def P(x, z):
        px = x0 + (x - TAC_X[0]) * sc
        py = y1 - (z - TAC_Z[0]) * sc
        return cx + (px - cx) * pop, cy + (py - cy) * pop
    # pitch panel: mowing stripes, lines, Kai's goal at the top
    (ax, ay), (bx, by) = P(TAC_X[0], TAC_Z[1]), P(TAC_X[1], TAC_Z[0])
    d.rounded_rectangle([ax - 8, ay - 8, bx + 8, by + 8], radius=14, fill=(14, 22, 52), outline=(70, 90, 150), width=3)
    for k in range(int(TAC_Z[0]), int(TAC_Z[1]) + 1, 3):
        (_, s0), (_, s1) = P(0, k), P(0, min(TAC_Z[1], k + 3))
        d.rectangle([ax, s1, bx, s0], fill=(46, 150, 74) if (k // 3) % 2 else (40, 138, 68))
    wl = (250, 250, 250, 230)
    lw = max(3, int(4 * pop))
    d.rectangle([ax, ay, bx, by], outline=wl, width=lw)
    _, zh = P(0, 20.0)
    d.line([(ax, zh), (bx, zh)], fill=wl, width=lw)        # halfway line
    (gx0, gy0), (gx1, gy1) = P(-6, 40), P(6, 33)
    d.rectangle([max(ax, gx0), gy0, min(bx, gx1), gy1], outline=wl, width=lw)
    (gx0, gy0), (gx1, gy1) = P(-2.5, 40.6), P(2.5, 40)
    d.rectangle([gx0, gy0, gx1, gy1], fill=(240, 240, 240, 200))
    if u < .1:
        if after:
            after(im)
        return im
    k = min(1.0, (u - .12) / .3)                           # arrow grows 0.12–0.42 s
    pos = {n: P(*_tac_pos(n)) for _, n, _ in spec["players"]}
    (px, py), (qx, qy) = pos[spec["pair"][0]], pos[spec["pair"][1]]   # tight marking: tokens side by side, not stacked
    L = math.hypot(px - qx, py - qy) or 1
    pos[spec["pair"][0]] = (qx + (px - qx) / L * 66, qy + (py - qy) / L * 66)
    # marking pair #17 -> #3: one thick purple link + ring around #3
    (px, py), (qx, qy) = pos[spec["pair"][0]], pos[spec["pair"][1]]
    d.line([(px, py), (qx, qy)], fill=PURPLE + (255,), width=8)
    d.ellipse([qx - 40, qy - 40, qx + 40, qy + 40], outline=PURPLE + (255,), width=6)
    # arrow #6 -> #8
    (px, py), (qx, qy) = pos[spec["arrow"][0]], pos[spec["arrow"][1]]
    L = math.hypot(qx - px, qy - py)
    ux, uy = (qx - px) / L, (qy - py) / L
    ex, ey = px + ux * (L - 44) * k, py + uy * (L - 44) * k
    d.line([(px + ux * 30, py + uy * 30), (ex, ey)], fill=Y_ + (255,), width=10)
    if k > .3:
        hx, hy = -uy, ux
        d.polygon([(ex + ux * 26, ey + uy * 26), (ex + hx * 20, ey + hy * 20), (ex - hx * 20, ey - hy * 20)],
                  fill=Y_ + (255,))
    if k >= 1:
        d.ellipse([qx - 40, qy - 40, qx + 40, qy + 40], outline=Y_ + (255,), width=6)
    # tokens
    fo = F.font(900, 30)
    for lab, n, col in spec["players"]:
        x, y = pos[n]
        hot = lab in spec["hot"]
        r = 30 if hot else 22
        al = 255 if hot else 120
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (al,), outline=(10, 14, 32, 255), width=4)
        f2 = fo if hot else F.font(900, 18)
        d.text((x, y), lab.lstrip("#") if hot else lab[0], font=f2, fill=(10, 14, 32, al), anchor="mm")
        if n == spec["ball"]:
            d.ellipse([x + r - 4, y - r - 10, x + r + 18, y - r + 12], fill=(250, 250, 250), outline=(10, 14, 32), width=3)
    if after:
        after(im)
    return im


# ---------------------------------------------------------------- S05 — chip over YOU, the catch (local 0–5.5 = 18.5–24.0)
T_SHOT = .4
Z0, APEX = 12.8, 4.2
_q = APEX / 1.9
_b = 2 * Z0 - 4 * _q * Z0
R5 = (-_b - math.sqrt(_b * _b - 4 * Z0 * Z0)) / 2
A5 = 1.9 / (Z0 * R5)
VX5 = (Z0 - (Z0 - R5) / 2) / math.sqrt(2 * APEX / 9.8)
X17, XGOAL = .9, .35                                      # the chip drifts slightly toward the middle
T_CATCH = None                                            # set below
YOU_RUN, YOU_TURN, Z_SET = 4.2, .2, .8


def ball5_flight(tt):
    z = Z0 - VX5 * tt
    h = A5 * (Z0 - z) * (z + R5)
    x = X17 + (XGOAL - X17) * (Z0 - z) / Z0
    return x, z, h


T_CATCH = next(i / 100 for i in range(400) if ball5_flight(i / 100)[2] <= 2.36 and ball5_flight(i / 100)[1] < 2)
JUMP = .32                                                # take-off .24 s before the catch, apex at the catch


def you5(t):
    """-> (x, z, sprite_spec, Y). t local; tt = time since the shot"""
    tt = t - T_SHOT
    if tt < YOU_TURN:                                     # standing 5.5 m out, watching #17
        return .3, 5.5, dict(name="YOU", face="up", pose="ready"), 0
    z = max(Z_SET, 5.5 - YOU_RUN * (tt - YOU_TURN))
    t_set = YOU_TURN + (5.5 - Z_SET) / YOU_RUN
    x = .3 + (XGOAL - .3) * min(1, (tt - YOU_TURN) / (t_set - YOU_TURN))
    if tt < YOU_TURN + .1:                                # the turn: one stand frame
        return x, z, dict(name="YOU", face="down", pose="stand"), 0
    if tt < t_set - .05:                                  # sprints at his goal, back to the play
        d = 5.5 - z
        return x, z, dict(name="YOU", face="down", pose="run", phase=(d / 1.6) % 1), 0
    if tt < T_CATCH - .24:                                # turns to face the ball, sets (looks up)
        return x, z, dict(name="YOU", face="up", pose="ready"), 0
    if tt < T_CATCH:                                      # take-off: arms go up
        k = (tt - (T_CATCH - .24)) / .24
        return x, z - .1 * k, dict(name="YOU", face="up", pose="reach"), JUMP * math.sin(k * math.pi / 2)
    if tt < T_CATCH + .22:                                # caught at full stretch, coming down, pushed back
        k = (tt - T_CATCH) / .22
        return x, z - .1 - .25 * k, dict(name="YOU", face="up", pose="reach"), JUMP * (1 - k * k)
    if tt < T_CATCH + .45:                                # lands, ball pulled to the chest
        return x, z - .35, dict(name="YOU", face="up", pose="hold"), 0
    return x, z - .35, dict(name="YOU", face="up", pose="hold"), 0


def ball5(t, you_xzY, c):
    tt = t - T_SHOT
    if tt < 0:
        x, z, _ = P5["N17"].at(t)
        return x + .05, z - .45, 0
    if tt < T_CATCH:
        return ball5_flight(tt)
    x, z, Y = you_xzY
    if tt < T_CATCH + .22:                                # in both gloves above his head
        return x, z, Y + 2.36 - JUMP
    if tt < T_CATCH + .45 or True:                        # at the chest (front of him = toward the pitch, +z)
        return x, z + .25, (.85 if tt < T_CATCH + .45 else .55)


P5 = dict(
    N17=Path([(0, .9, 13.3), (.35, .9, 12.85), (.6, .9, 12.6), (1.6, .7, 10.5), (5.5, .5, 7.5)]),
    N6=Path([(0, -2.2, 16.2), (T_SHOT - .15, -2.1, 15.6), (T_SHOT + 2.38, -1.0, 2.6), (T_SHOT + 2.9, -1.0, 1.2),
             (5.5, -1.0, 1.2)]),
    N3=Path([(0, 1.4, 11.6), (1.0, 1.2, 10.6), (5.5, 1.0, 9.0)]),
    N8=Path([(0, .2, 18.6), (5.5, .1, 14.0)]),
)


def n6_sprite(c, t):
    x, z, _ = P5["N6"].at(t)
    ts = T_SHOT + 2.2
    if t < ts:
        return x, z, body("N6", P5["N6"], t, "down")[2], 0
    if t < ts + .75:                                      # the slide: kicking leg out, body laid back, on the grass
        spr = F.sprite("N6", c, "down", pose="kick", phase=1.0)
        spr = spr.rotate(-70 * F.screen_dir(c, -1), resample=Image.NEAREST, expand=True)
        return x, z, spr, S.ground_lift(spr)
    return x, z, dict(name="N6", face="up", pose="sit"), 0


S5_CAMS = [(0.0, .95, lambda t: F.SCam(.1, 17.0, 1.6, 470, down=True, f=750)),
           (.95, 1.4, lambda t: F.SCam(.6, 15.0 - 1.2 * (t - .95), 2.4, 560, down=True, f=760)),
           (1.4, 5.51, lambda t: F.SCam(.9, 7.6, 1.1, 640, down=True, f=900))]


def s05(t):
    cam = next(cf for t0, t1, cf in S5_CAMS if t0 <= t < t1)
    c = cam(t)
    yx, yz, yspec, yY = you5(t)
    acts = [(yx, yz, yspec, yY)]
    p17 = "kickL" if T_SHOT - .15 <= t < T_SHOT + .2 else None
    acts.append((*P5["N17"].at(t)[:2], body("N17", P5["N17"], t, "down", pose=p17,
                                            phase=min(1, max(0, (t - T_SHOT + .15) / .3)))[2], 0))
    acts.append(n6_sprite(c, t))
    acts.append((*P5["N3"].at(t)[:2], body("N3", P5["N3"], t, "down", pose="stand" if t > 3.4 else None)[2], 0))
    acts.append((*P5["N8"].at(t)[:2], body("N8", P5["N8"], t, "down")[2], 0))
    b = ball5(t, (yx, yz, yY), c)

    def after(im):
        tt = t - T_SHOT
        if .5 <= t < 1.6:
            cap(im, "YOU'RE OFF YOUR LINE.", keys=("OFF",))
        if tt >= T_CATCH + .9:
            cap(im, "HELD.", keys=("HELD.",))
    return draw(c, acts, ball=b, after=after)


# ---------------------------------------------------------------- S06 + P2 — "I KNOW YOUR FIRST TOUCH." with the EP19 memory
# local 0–3.0 = series 25.5–28.5. 6a 0–1.3 · memory 1.3–2.1 (genuine EP19 render-3 frames, read only) · 6b 2.1–3.0
EP19_SRC = os.path.join(HERE, "../../ep19/out/render3/EP19_render3_novoice.mp4")
MEM_T0, MEM_LEN = 2.4, .8                               # EP19 s02: #3's heavy first touch, ball runs away from him
MEM_CROP = (120, 620, 720, 1250)                          # #3 and the ball; EP19 captions and header stay outside
T_MEM0, T_MEM1 = 1.3, 2.1
_MEM = []


def mem_frames():
    if not _MEM:
        wd = os.path.join(WORK, "ep19_mem")
        shutil.rmtree(wd, ignore_errors=True)
        os.makedirs(wd)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(MEM_T0), "-t", str(MEM_LEN), "-i", EP19_SRC,
                        "-vf", f"fps={FPS}", os.path.join(wd, "m_%03d.png")], check=True)
        _MEM.extend(Image.open(os.path.join(wd, f)).convert("RGB") for f in sorted(os.listdir(wd)))
    return _MEM


P6 = dict(                                                # camera between YOU and #3, looking up the pitch
    N3=Path([(0, 1.2, 9.5), (3.0, 1.2, 9.5)]),           # faces YOU (our goal): front view
    N17=Path([(0, 2.1, 7.9), (.55, 1.85, 9.6), (1.3, 1.6, 12.6), (3.0, 1.4, 16.5)]),   # jogs back past #3's shoulder
)


def _cam6(t):
    if t < T_MEM1:
        return F.SCam(1.6, 5.6, 1.3, 520, down=False, f=900)
    k = min(1.0, (t - T_MEM1) / .6)
    k = k * k * (3 - 2 * k)
    return F.SCam(1.6 - .3 * k, 5.6 + 1.1 * k, 1.3, 520, down=False, f=900 + 300 * k)   # push-in on #3, ≤ 1.6x


def s06_live(t):
    c = _cam6(t)
    acts = []
    s3 = F.sprite("N3", c, "down", pose="stand")
    if t >= T_MEM1 + .15:                                 # after the memory: his eyes drop
        s3 = S.head_down(s3)
    acts.append((*P6["N3"].at(t)[:2], s3, 0))
    acts.append((*P6["N17"].at(t)[:2], body("N17", P6["N17"], t, "up")[2], 0))
    def after(im):
        if t >= .35:
            cap(im, "I KNOW YOUR FIRST TOUCH.", keys=("FIRST", "TOUCH."), col=(235, 225, 255))
    return draw(c, acts, after=after)


def s06(t):
    if not (T_MEM0 <= t < T_MEM1):
        return s06_live(t)
    u = t - T_MEM0
    bg = s06_live(T_MEM0 - 1 / FPS)                       # the live shot holds, dimmed, behind the memory
    bg = Image.blend(bg, Image.new("RGB", bg.size, (5, 8, 26)), .62)
    fr = mem_frames()
    m = fr[min(len(fr) - 1, int(u * FPS))].crop(MEM_CROP)
    g = m.convert("L").convert("RGB")                     # memory look: a little desaturated, warm
    m = Image.blend(m, Image.merge("RGB", [g.split()[0].point(lambda v: min(255, v + 18)), g.split()[1],
                                           g.split()[2].point(lambda v: int(v * .85))]), .35)
    pop = .9 + .1 * U._pop(min(1.0, u / .12))
    w = int(560 * pop)
    h = int(w * m.height / m.width)
    m = m.resize((w, h), Image.NEAREST)
    x0, y0 = (720 - w) // 2, 640 - h // 2 + 40
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([x0 - 10, y0 - 10, x0 + w + 10, y0 + h + 10], radius=16, fill=(245, 245, 240))
    bg.paste(m, (x0, y0))
    fo = F.font(900, 30)
    d.rounded_rectangle([x0 + 14, y0 + 14, x0 + 150, y0 + 60], radius=10, fill=(10, 14, 32), outline=Y_, width=3)
    d.text((x0 + 82, y0 + 37), "EP. 19", font=fo, fill=Y_, anchor="mm")
    cap(bg, "I KNOW YOUR FIRST TOUCH.", keys=("FIRST", "TOUCH."), col=(235, 225, 255))
    return bg


# ---------------------------------------------------------------- output
SCENES = {"s01": (s01, 4.0), "s03": (s03, 5.0), "s05": (s05, 5.5), "s06": (s06, 3.0)}


def clip(name):
    fn, dur = SCENES[name]
    wd = os.path.join(WORK, name)
    shutil.rmtree(wd, ignore_errors=True)
    os.makedirs(wd)
    n = int(round(dur * FPS))
    for i in range(n):
        im = fn(i / FPS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 1236, 720, 1280], fill=(10, 14, 32))
        d.text((16, 1246), f"EP20 TEST {name} · {i / FPS:4.2f} s · not the episode", fill=(255, 220, 60),
               font=F.font(700, 20))
        im.save(os.path.join(wd, f"f_{i:04d}.png"))
    out = os.path.join(OUT, f"EP20_test_{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(wd, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", out], check=True)
    # phone-size sheet: every 3rd frame (0.1 s) at 195 px wide (half of a 390 px phone) — and every frame list
    step = 3
    idx = list(range(0, n, step))
    cols = 10
    tw, th = 195, 347
    sheet = Image.new("RGB", (cols * (tw + 4), ((len(idx) + cols - 1) // cols) * (th + 22)), (10, 14, 32))
    dd = ImageDraw.Draw(sheet)
    for j, i in enumerate(idx):
        im = Image.open(os.path.join(wd, f"f_{i:04d}.png")).resize((tw, th), Image.LANCZOS)
        x, y = (j % cols) * (tw + 4), (j // cols) * (th + 22)
        sheet.paste(im, (x, y + 20))
        dd.text((x + 4, y + 2), f"{i / FPS:.2f}", fill=(255, 220, 60))
    sheet.save(os.path.join(OUT, f"{name}_sheet.png"))
    print("clip", out, n, "frames")


if __name__ == "__main__":
    name = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "frames":
        for a in sys.argv[3:]:
            t = float(a)
            SCENES[name][0](t).save(os.path.join(OUT, f"{name}_{t:.2f}.png"))
    else:
        clip(name)
