"""EP10 'Only One Glove' — animated episode in the EP9 Proyecto Guardian look.
python3 ep10.py 0.0,3.2,... sheet.png   -> contact sheet of frames at those times"""
import sys, math, random
import numpy as np
from sb10 import *

R_ = (240, 80, 80)
G_ = (110, 222, 120)
BLUE = (92, 196, 252)

# ------------------------------------------------------------------ voice lines (planned timing; re-timed to the voice later)
LINES = [
    # (start, end, text, key words, key colour)
    (0.0, 3.5, "TWO KEEPERS. ONE GOAL. / ONLY ONE / OF YOU / STAYS.", {"GOAL", "ONE", "STAYS"}, C_Y),
    (3.5, 6.0, "YOU CHOSE / TO FIGHT / FOR THE GLOVES.", {"FIGHT", "GLOVES"}, C_Y),
    (6.0, 9.5, "THE SCREEN / SPEAKS. / TEN MINUTES. / TWO KEEPERS. / ONE GOES HOME.", {"TEN", "HOME"}, R_),
    (9.5, 12.0, "YOUR RANK: / THREE HUNDRED. / DEAD LAST.", {"THREE", "HUNDRED", "LAST"}, R_),
    (12.0, 14.5, "YOU STEP / INTO THE GOAL. / RAFA / DOESN'T MOVE.", {"GOAL", "MOVE"}, C_Y),
    (14.5, 16.0, "NOBODY / GIVES WAY.", {"WAY"}, C_Y),
    (16.0, 18.0, "KICK-OFF. / CRUZ IS / ALREADY GONE.", {"CRUZ", "GONE"}, C_Y),
    (18.0, 19.5, "EINAR DOESN'T / UNDERSTAND / THE CALL.", {"UNDERSTAND"}, BLUE),
    (19.5, 21.0, "BENALI / HITS IT / FIRST TIME.", {"FIRST", "TIME"}, C_O),
    (21.0, 22.5, "YOU BOTH JUMP. / YOU HIT / EACH OTHER.", {"HIT"}, R_),
    (22.5, 24.0, "ZERO–ONE.", {"ZERO–ONE"}, R_),
    (24.0, 27.5, "RAFA CRIES. / LEO SHOOTS ALONE. / SALAS DOESN'T / EVEN DIVE.", {"CRIES", "ALONE", "DIVE"}, BLUE),
    (27.5, 30.0, "THEN THE SCREEN / AGAIN. / CHOOSE ONE KEEPER. / NOW.", {"KEEPER", "NOW"}, R_),
    (30.0, 32.5, "YOU LOOK / AT RAFA. / GIVE ME / THE GOAL.", {"GOAL"}, C_Y),
    (32.5, 35.0, "HE THROWS / HIS GLOVES / AT YOUR FEET.", {"GLOVES"}, C_O),
    (35.0, 37.3, "BENALI. / THE CANNON. / YOU FLY.", {"CANNON", "FLY"}, C_O),
    (37.3, 41.0, "FINGERTIPS. / OFF THE POST.", {"FINGERTIPS", "POST"}, C_Y),
    (41.0, 45.0, "YOU THROW / IT LONG. / LEO RUNS. / ONE–ONE.", {"LONG", "ONE–ONE"}, G_),
    (45.0, 52.0, "TEN SECONDS. / CRUZ, / ONE ON ONE. / RAFA SLIDES BACK… / AND STOPS IT. / WITH HIS HANDS.", {"TEN", "SECONDS", "HANDS"}, R_),
    (52.0, 54.5, "PENALTY. / LAST KICK.", {"LAST", "KICK"}, R_),
    (54.5, 59.5, "THE SCREEN: / SAVE IT, / AND RAFA / GOES HOME. / LET IT IN, / AND YOU DO.", {"SAVE", "RAFA", "LET", "YOU"}, C_Y),
    (59.5, 64.5, "WHAT DO / YOU DO? / COMMENT BELOW.", {"DO", "COMMENT"}, C_Y),
]
TOTAL = 68.5


def chunks_of(text):
    if "/" in text:
        return [c.split() for c in text.split("/")]
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w[-1] in ".,:?!…" or len(cur) == 3:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def caption_at(img, t):
    for li, (s0, e0, text, keys, kc) in enumerate(LINES):
        if s0 <= t < e0:
            break
    else:
        return
    ch = chunks_of(text)
    if WORD_T is None:
        return
    wt = WORD_T[li]
    k, starts = 0, []
    for c in ch:
        starts.append([wt[k + j] for j in range(len(c))]); k += len(c)
    ci = 0
    for i, st in enumerate(starts):
        if t >= st[0] - 0.08 or i == 0:
            ci = i
    ws = []
    for word, st in zip(ch[ci], starts[ci]):
        col = kc if word.strip(".,!?…:").upper() in keys else C_W
        ws.append((word, 0 if (li == 0 and ci == 0) and word in ("TWO", "KEEPERS.") else st, col))
    caption(img, ws, t)


# ------------------------------------------------------------------ cached backgrounds
_BG = {}


def bg(key, fn):
    if key not in _BG:
        _BG[key] = fn()
    return _BG[key].copy()


def stadium(key, wall_h, crowd_y, turf_y, line_y, seed):
    def mk():
        im = new(); wall(im, wall_h); crowd_rows(im, crowd_y, 1, seed=seed, scale=3); turf(im, turf_y, ly=line_y)
        return im
    return bg(key, mk)


def _mk_chk():
    im = new(); checker(im); return im


def _mk_wall():
    im = new(); wall(im, FH); return im


def _mk_kick():
    im = new(); wall(im, 420); crowd_rows(im, 380, 1, seed=9, scale=3); turf(im, 420, ly=600); return im


def _mk_salas():
    im = new(); wall(im, 460); crowd_rows(im, 420, 1, seed=7, scale=3); turf(im, 460, ly=1000)
    goal_front(im, FW / 2, 1000, 600, 330, depth=50); return im


def _mk_cry():
    im = new(); wall(im, 360); turf(im, 360, line=False); return im


def ease(x):
    return ease_in_out(clamp(x))


def arc(p0, p1, h, k):
    """point along a gravity arc from p0 to p1 with apex height h (pixels, up)"""
    k = clamp(k)
    return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - 4 * h * k * (1 - k))


def S(img, u, sid):
    return 1 + 0 * u


# ================================================================== scenes  f(u, T) -> RGBA (u = seconds into the scene)
def s_h1(u, T):
    img = stadium("h1", 560, 470, 560, 980, 8)
    goal_side(img, 610, 1060, 460, 110)
    speed(img, 380, 640, n=30, a=110, seed=int(u * 20))
    for x in (250, 520):
        shadow(img, x, 1080, 170)
    k = u / T
    ring(img, 380, 520, 80 + 10 * math.sin(u * 30), C_Y, 230, 10)
    paste(img, hero(pose="reach"), 12, 250 + 8 * k, 920, rot=-38)
    paste(img, rafa(pose="reach", mouth="open"), 12, 510 - 8 * k, 900, rot=38)
    ball(img, 380, 485, 6)
    return cam(img, 1 + 0.08 * k, 380, 560)


def s_h2(u, T):
    img = bg("chk", _mk_chk)
    k = spring(clamp(u / 0.25))
    blink = int(u / 0.12) % 2 == 0
    scoreboard(img, 470 - 200 * (1 - k), "1 – 1", "00:10", clock_col=R_ if blink else C_W)
    tint(img, (200, 0, 0), int(30 + 30 * blink))
    return img


def s_h3(u, T):
    img = stadium("h3", 520, 450, 520, 760, 4)
    kp = clamp(u / 0.18)
    paste(img, benali(pose="kick", phase=lerp(0.2, 0.75, kp), mouth="open"), 11, 380, 980)
    shadow(img, 380, 985, 200)
    if u >= 0.15:
        f = clamp((u - 0.15) / 0.33)
        speed(img, 360, 760, n=34, a=140, r0=140, seed=int(u * 30))
        ball(img, lerp(450, 560, f), lerp(920, 430, f), lerp(4, 22, f ** 1.6))
        if u < 0.21:
            img = flash(img, 0.35)
    else:
        ball(img, 450, 930, 4)
    return img


def s_h4(u, T):
    img = bg("wall", _mk_wall)
    jit = 4 if int(u * 30) % 4 == 0 else 0
    mask_face(img, FW / 2 + jit, 640, 10.5)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    yy = int(470 + (u * 900) % 340)
    d.rectangle([140, yy, 580, yy + 10], fill=(255, 255, 255, 40))
    img.alpha_composite(ov)
    return cam(img, 1 + 0.12 * u / T, FW / 2, 640)


NAMES = ["SALAS", "VARGAS", "MORENO", "HALL", "BENALI", "CRUZ", "OTERO", "KANE", "DIALLO", "ROSSI", "IBARRA", "NOVAK",
         "SILVA", "ALONSO", "MEYER", "TANAKA", "PEREZ", "LUND", "OKAFOR", "GARCIA"]


def rank_rows(top):
    rows = []
    for r in range(top, top + 4):
        if r == 300:
            rows.append(("#300", "S0 · YOU", "BLOCK S"))
        else:
            n = NAMES[r % len(NAMES)]
            rows.append((f"#{r}", n, "BLOCK " + "ASBCD"[r % 5]))
    return rows


def s_rankdown(u, T, fast=False):
    img = bg("chk", _mk_chk)
    k = clamp(u / (0.25 if fast else 1.4))
    top = int(lerp(1 if not fast else 280, 297, ease_out(k)))
    rows = rank_rows(top)
    hi = 3 if top == 297 else None
    blink = int(u / 0.15) % 2 == 0
    ranking(img, 330, rows, hi=hi, hi_col=R_ if blink or not fast else (150, 40, 40))
    return img


def s_h5(u, T):
    return s_rankdown(u, T, fast=True)


def face_close(sp_fn, u, T, look=0, mouth="flat", bgkey="wall", y=1900):
    img = bg(bgkey, _mk_wall)
    blink = 0.3 < (u % 1.7) < 0.38
    paste(img, sp_fn(look=look, mouth=mouth, blink=blink), 40, FW / 2, y)
    return img


def s_h6(u, T):
    img = face_close(hero, u, T)
    speed(img, FW / 2, 700, n=18, a=60, seed=int(u * 20))
    return cam(img, 1 + 0.12 * u / T, FW / 2, 800)


def s_h6b(u, T):
    img = face_close(rafa, u, T, mouth="open")
    speed(img, FW / 2, 700, n=18, a=60, seed=int(u * 20 + 7))
    return cam(img, 1 + 0.12 * u / T, FW / 2, 800)


def s_h7(u, T):
    img = new((10, 12, 20))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([60, 300, 700, 940], fill=(255, 240, 200, 60))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
    k = clamp(u / T)
    paste(img, glove_sprite(), int(lerp(24, 30, k)), 360, 1300, rot=lerp(-10, -25, k))
    speed(img, 360, 600, n=30, a=110, seed=int(u * 20))
    return img


def s_vote(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    d.text((FW / 2, 380), "MOST OF YOU SAID", font=font(800, 40), fill=C_W, anchor="mm", stroke_width=5, stroke_fill=OL)
    k = spring(clamp(u / 0.4))
    x, y, w, h = 200, 450 + 300 * (1 - k), 320, 400
    d.rounded_rectangle([x - 6, y - 6, x + w + 6, y + h + 6], 22, fill=C_Y)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(34, 30, 70))
    paste(img, hero(pose="ready", blink=0.9 < u < 1.0), 6, x + 110, y + 330)
    paste(img, rafa(blink=1.4 < u < 1.5), 6, x + 230, y + 330)
    if u > 0.7:
        c = spring(clamp((u - 0.7) / 0.3))
        r = 45 * c
        d.ellipse([x + w - 25 - r, y + 15 - r, x + w - 25 + r, y + 15 + r], fill=(60, 200, 90), outline=OL, width=5)
        if c > 0.8:
            d.line([(x + w - 45, y + 15), (x + w - 28, y + 33), (x + w + 2, y - 5)], fill=C_W, width=10)
    d.text((FW / 2, y + h + 60), "FIGHT FOR THE GLOVES", font=font(800, 40), fill=C_Y, anchor="mm", stroke_width=5, stroke_fill=OL)
    return img


def s_rule(u, T):
    def mk():
        im = new(); wall(im, 700); turf(im, 700, line=False); crowd_rows(im, 800, 4, seed=2, scale=4)
        return im
    img = bg("rule", mk)
    flick = 4 if int(u * 30) % 9 == 0 else 0
    mask_face(img, FW / 2 + flick, 400, 7)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    yy = int(260 + (u * 300) % 290); od.rectangle([200, yy, 520, yy + 8], fill=(255, 255, 255, 40)); img.alpha_composite(ov)
    if u > 1.6:
        k = spring(clamp((u - 1.6) / 0.3))
        secs = 600 - max(0, int((u - 2.2) * 1))
        board(img, 160, 960 + 200 * (1 - k), 400, 110, [(f"{secs // 60:02d}:{secs % 60:02d}", 60, C_Y, 55)])
    return cam(img, 1 + 0.14 * ease(u / T), FW / 2, 520)


def s_rank300(u, T):
    return s_rankdown(u, T)


def s_line(u, T):
    def mk():
        im = new(); wall(im, 460); crowd_rows(im, 420, 1, seed=6, scale=3); turf(im, 460, ly=640)
        for x, sp in ((150, cruz()), (330, ten()), (560, benali())):
            paste(im, sp, 4, x, 600)
        return im
    img = bg("line", mk)
    bump = max(0, math.sin(u * 5)) * 14
    paste(img, hero(view="back", pose="ready"), 13, 250 + bump, 1150)
    paste(img, rafa(view="back", pose="ready"), 13, 470 - bump * 0.6, 1150)
    for x in (250, 470):
        shadow(img, x, 1155, 200)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)
    for x in range(-60, FW + 60, 64):
        nd.line([(x, 260), (x + 20, FH)], fill=(255, 255, 255, 70), width=3)
    for y in range(260, FH, 64):
        nd.line([(0, y), (FW, y)], fill=(255, 255, 255, 70), width=3)
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    for x in (30, FW - 52):
        d.rectangle([x - 4, 250, x + 26, FH], fill=OL); d.rectangle([x, 254, x + 22, FH], fill=(250, 250, 252))
    d.rectangle([0, 246, FW, 280], fill=OL); d.rectangle([0, 250, FW, 276], fill=(250, 250, 252))
    return cam(img, 1 + 0.06 * u / T, FW / 2, 900)


def s_stare(u, T):
    img = bg("wall", _mk_wall)
    beat = 1 + 0.025 * max(0, math.sin(u * 2 * math.pi * 1.3)) ** 8
    paste(img, rafa(look=2, mouth="flat"), 22, 190, 1500)
    paste(img, hero(look=-2, mouth="flat"), 22, 530, 1500)
    vignette(img, a=140)
    return cam(img, beat * (1 + 0.04 * u / T), FW / 2, 700)


def s_kickoff(u, T):
    img = bg("kick", _mk_kick)
    paste(img, einar(look=-1 if u < 1.2 else 1), 9, 520, 980)
    shadow(img, 520, 990, 140)
    x = lerp(-60, 820, clamp((u - 0.25) / 1.6))
    paste(img, cruz(pose="run", phase=u * 3.2), 10, x, 1060)
    shadow(img, x, 1070, 140)
    ball(img, x + 95, 1010, 4)
    if 0.25 < u < 1.9:
        speed(img, x - 120, 900, n=12, a=90, r0=60, r1=300, seed=int(u * 20))
    return img


def s_einar(u, T):
    img = bg("kick", _mk_kick)
    turn = u > 0.55
    sp = einar(view="back" if turn else "front", look=1)
    paste(img, sp, 13, FW / 2, 1150)
    shadow(img, FW / 2, 1160, 220)
    x = lerp(-120, 900, clamp((u - 0.25) / 0.5))
    paste(img, cruz(pose="run", phase=u * 4), 10, x, 1000)
    ball(img, x + 95, 950, 4)
    speed(img, x - 100, 900, n=10, a=80, r0=60, r1=260, seed=int(u * 20))
    return cam(img, 1.04, FW / 2, 900)


def s_volley(u, T):
    img = stadium("h3", 520, 450, 520, 760, 4)
    hit = 0.75
    if u < hit:
        bx, by = arc((-40, 860), (470, 900), 110, u / hit)
        ph = lerp(0.1, 0.3, u / hit)
        size = lerp(3, 4, u / hit)
    else:
        f = clamp((u - hit) / 0.35)
        bx, by = lerp(470, 900, f), lerp(900, 640, f)
        ph = lerp(0.55, 0.9, clamp((u - hit) / 0.2))
        size = 4
    paste(img, benali(pose="kick", phase=ph, mouth="open"), 13, 360, 1080)
    shadow(img, 360, 1085, 230)
    ball(img, bx, by, size)
    if hit <= u < hit + 0.07:
        img = flash(img, 0.3)
    if u >= hit:
        speed(img, 470, 900, n=16, a=110, seed=int(u * 20))
    dx, dy = shake(u, hit, 0.2, 10)
    return cam(img, 1, dx=dx, dy=dy)


def s_crash(u, T):
    img = stadium("h1", 560, 470, 560, 980, 8)
    goal_side(img, 610, 1060, 460, 110)
    hit = 0.45
    k = clamp(u / hit)
    if u < hit:
        hx, rx = lerp(60, 300, k), lerp(700, 450, k)
        hy, ry = lerp(1060, 960, ease_out(k)), lerp(1040, 950, ease_out(k))
        bxy = (lerp(380, 455, k), lerp(560, 640, k))
    else:
        f = clamp((u - hit) / 0.9)
        hx, rx = 300 - 40 * f, 450 + 40 * f
        hy, ry = 960 + 160 * f * f, 950 + 170 * f * f
        bxy = (lerp(455, 700, f), lerp(640, 960, f))
    for x in (hx, rx):
        shadow(img, x, 1080, 170)
    paste(img, hero(pose="reach", mouth="open"), 12, hx, hy, rot=-62)
    paste(img, rafa(pose="reach", mouth="open"), 12, rx, ry, rot=58)
    ball(img, *bxy, 5)
    if u >= hit:
        speed(img, 380, 700, n=30, col=(255, 80, 80), a=150, seed=int(u * 20))
        vignette(img, (200, 0, 0), 200 if u < hit + 0.3 else 120)
        if u < hit + 0.08:
            img = flash(img, 0.5)
    dx, dy = shake(u, hit, 0.3, 16)
    return cam(img, 1.05, 380, 700, dx, dy)


def net_overlay(img, hx, hy, amp):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)

    def disp(x, y):
        r = math.hypot(x - hx, y - hy)
        k = amp * math.exp(-(r / 260) ** 2)
        return x + (x - hx) * k * 0.002 * 0, y + k
    for x in range(-40, FW + 40, 46):
        pts = [disp(x + 30 * y / FH, y) for y in range(0, FH + 1, 40)]
        nd.line(pts, fill=(255, 255, 255, 150), width=4)
    for y in range(0, FH, 46):
        pts = [disp(x, y + 20 * x / FW) for x in range(0, FW + 1, 40)]
        nd.line(pts, fill=(255, 255, 255, 150), width=4)
    img.alpha_composite(ov)


def s_net(u, T):
    def mk():
        im = new(); wall(im, 420); crowd_rows(im, 380, 1, seed=1, scale=3); turf(im, 420, ly=700)
        for x, y, fn, fl in ((200, 1060, hero, False), (520, 1090, rafa, True)):
            shadow(im, x, y + 4, 260, 40)
            paste(im, lying(fn, flip=fl, mouth="sad"), 8, x, y)
        return im
    img = bg("net", mk)
    hit = 0.3
    if u < hit:
        f = u / hit
        bx, by, sz = lerp(470, 520, f), lerp(800, 540, f), lerp(5, 13, f)
        amp = 0
    else:
        g = u - hit
        amp = 60 * math.exp(-g * 5) * math.cos(g * 18)
        # the ball drops down the net right in front of the lens and out of frame
        fall = clamp((g - 0.15) / 0.6)
        by = 540 + amp * 0.6 + 900 * fall ** 2
        bx, sz = 520 + 30 * fall, 13
    ball(img, bx, by, sz)
    net_overlay(img, 520, 600, amp)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1180, FW, 1200], fill=OL); d.rectangle([0, 1184, FW, 1196], fill=(250, 250, 252))
    if hit <= u < hit + 0.07:
        img = flash(img, 0.4)
    dx, dy = shake(u, hit, 0.25, 12)
    return cam(img, 1, dx=dx, dy=dy)


def s_cry(u, T):
    img = bg("cry", _mk_cry)
    sp = rafa(mouth="sad", blink=int(u * 3) % 3 == 0)
    paste(img, sp, 30, FW / 2, 1700)
    top = 1700 - sp.height * 30
    d = ImageDraw.Draw(img)
    for ex in (9, 13):
        x = FW / 2 - sp.width * 15 + ex * 30
        L = (u * 160) % 150
        d.rectangle([x, top + 15 * 30, x + 29, top + 15 * 30 + 30 + L], fill=(120, 190, 255))
        d.rectangle([x + 6, top + 15 * 30, x + 12, top + 15 * 30 + 30 + L], fill=(200, 230, 255))
    return cam(img, 1 + 0.05 * u / T, FW / 2, 700)


def s_leo_alone(u, T):
    img = stadium("leo", 420, 380, 420, 640, 11)
    hit = 0.3
    paste(img, leo(pose="kick", phase=lerp(0.2, 0.9, clamp(u / 0.45)), mouth="open"), 12, 300, 1100)
    shadow(img, 300, 1105, 200)
    paste(img, einar(look=1), 5, 140, 760)
    if u < hit:
        ball(img, 380, 1060, 4)
    else:
        f = clamp((u - hit) / 0.8)
        bx, by = arc((380, 1060), (690, 420), 220, f)
        ball(img, bx, by, lerp(4, 1.5, f))
    return img


def s_salas(u, T):
    img = bg("salas", _mk_salas)
    f = clamp(u / 0.6)
    caught = f >= 1
    paste(img, salas(pose="catch" if caught else "stand"), 10, FW / 2, 990)
    shadow(img, FW / 2, 1000, 150)
    if caught:
        ball(img, FW / 2 + 2, 830, 3.2)
    else:
        bx, by = arc((FW / 2 + 60, 1400), (FW / 2 + 2, 830), 120, f)
        ball(img, bx, by, lerp(9, 3.2, f))
    return cam(img, 1 + 0.05 * u / T, FW / 2, 850)


def s_choose(u, T):
    img = bg("wall", _mk_wall)
    mask_face(img, FW / 2, 560, 9.8, tint=True)
    k = spring(clamp((u - 0.5) / 0.3))
    if u > 0.5:
        board(img, 160, 900 + 200 * (1 - k), 400, 110, [("05:00", 60, R_, 55)])
    if int(u / 0.25) % 2 == 0:
        tint(img, (220, 0, 0), 40)
    dx, dy = shake(u, 0.0, 0.3, 14)
    return cam(img, 1 + 0.14 * ease(u / T), FW / 2, 700, dx, dy)


def s_ots(u, T, throw=False):
    def mk():
        im = new(); wall(im, 600); turf(im, 600, ly=760)
        return im
    img = bg("ots", mk)
    shadow(img, 470, 1015, 160)
    if not throw:
        paste(img, rafa(mouth="sad", blink=1.2 < u < 1.3), 11, 470, 1010)
    else:
        rel = 0.5
        paste(img, rafa(mouth="sad", gloves=u < rel, pose="stand" if u < rel - 0.25 or u > rel + 0.3 else "celebrate"), 11, 470, 1010)
        g = glove_sprite()
        if u >= rel:
            f = clamp((u - rel) / 0.55)
            for k, (tx, rot) in enumerate(((450, 20), (520, -15))):
                if f < 1:
                    gx, gy = arc((470 + k * 40, 820), (tx, 1110), 90, f)
                    paste(img, g, 5, gx, gy, rot=rot + 400 * f)
                else:
                    shadow(img, tx, 1112, 70, 14)
                    paste(img, g, 5, tx, 1110 - 12 * abs(math.sin((u - rel - 0.55) * 9)) * math.exp(-(u - rel - 0.55) * 5), rot=rot + 90)
    paste(img, hero(view="back"), 26, 170, 1500)
    return cam(img, 1 + 0.16 * ease(u / T), 420, 950)


def s_gloves(u, T):
    return s_ots(u, T, throw=True)


def s_cannon(u, T):
    img = stadium("cannon", 520, 450, 520, 760, 12)
    hit = 0.55
    if u < hit:
        x = lerp(200, 330, u / hit)
        paste(img, benali(pose="run", phase=u * 3, mouth="open"), 14, x, 1100)
        ball(img, 470, 1050, 5)
    else:
        f = clamp((u - hit) / 0.35)
        paste(img, benali(pose="kick", phase=lerp(0.5, 0.95, clamp((u - hit) / 0.2)), mouth="open"), 14, 330, 1100)
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        bx, by = lerp(470, 780, f), lerp(1050, 600, f)
        d.line([(lerp(470, bx, 0.3), lerp(1050, by, 0.3)), (bx, by)], fill=(255, 140, 40, 200), width=40)
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(8)))
        ball(img, bx, by, 7)
        if u < hit + 0.08:
            img = flash(img, 0.4)
    shadow(img, 330, 1105, 240)
    dx, dy = shake(u, hit, 0.3, 16)
    return cam(img, 1, dx=dx, dy=dy)


def s_fly(u, T):
    def mk():
        im = new((14, 16, 24)); wall(im, 560); tint(im, (0, 0, 10), 120)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.polygon([(300, 0), (420, 0), (720, 1280), (0, 1280)], fill=(255, 250, 220, 50))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))
        turf(im, 1060, line=False); goal_side(im, 620, 1060, 520, 100)
        return im
    img = bg("fly", mk)
    k = u / T
    speed(img, 380, 600, n=40, a=130, seed=int(u * 25))
    paste(img, hero(pose="reach", mouth="open"), 14, lerp(300, 350, k), lerp(940, 890, k), rot=-58)
    ball(img, lerp(700, 600, k), lerp(300, 330, k), 6)
    ring(img, lerp(700, 600, k), lerp(340, 370, k), 80, C_Y, 230, 10)
    shadow(img, 340, 1080, 300)
    return cam(img, 1 + 0.05 * k, 450, 600)


def s_tip(u, T):
    def mk():
        im = new((10, 12, 20))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.ellipse([60, 300, 700, 940], fill=(255, 240, 200, 70))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(60)))
        return im
    img = bg("tip", mk)
    hit = 0.3
    speed(img, 470, 560, n=46, a=140, r0=260, seed=int(u * 25))
    paste(img, glove_sprite(), 30, 250 + 20 * clamp(u / hit), 1400 - 20 * clamp(u / hit), rot=-32)
    if u < hit:
        ball(img, lerp(620, 480, u / hit), lerp(380, 470, u / hit), 21)
    else:
        f = clamp((u - hit) / 0.4)
        ball(img, 480 + 30 * f, 470 - 60 * f, 21)
        ring(img, 410, 590, 60 + 60 * f, C_Y, int(240 * (1 - f)), 12)
        impact_lines(img, 410, 590, hit, hit + 0.05, n=16)
        if u < hit + 0.06:
            img = flash(img, 0.35)
    return img


def glove_tip(sp):
    """rightmost orange glove pixel of a (rotated, scaled) sprite"""
    a = np.array(sp)
    m = (abs(a[..., 0].astype(int) - 252) < 8) & (abs(a[..., 1].astype(int) - 140) < 10) & (a[..., 3] > 0)
    ys, xs = np.where(m)
    i = xs.argmax()
    return xs[i], ys[i]


def s_front(u, T):
    def mk():
        im = new(); wall(im, 470); crowd_rows(im, 430, 1, seed=5, scale=3); turf(im, 470, ly=1060)
        goal_front(im, FW / 2, 1060, 680, 400, depth=60)
        return im
    img = bg("front", mk)
    touch, post = 0.12, 0.32
    k = clamp(u / touch)
    if u < touch:
        kx, ky = lerp(420, 430, k), 940
    else:
        g = clamp((u - touch) / 0.7)
        kx, ky = lerp(430, 480, g), 940 + 140 * g * g
    rot = -66
    sp = hero(pose="reach", mouth="open")
    shadow(img, kx, 1075, 260)
    s_ = paste(img, sp, 11, kx, ky, rot=rot)
    tx, ty = glove_tip(s_)
    tx += int(kx - s_.width / 2); ty += int(ky - s_.height)
    if u < touch:                                   # held on the glove tips (the macro shot's moment)
        bx, by, sz = tx + 22, ty, 4.5
    elif u < post:                                  # tipped onto the inside of the right post
        f = (u - touch) / (post - touch)
        bx, by, sz = lerp(tx + 22, 690, f), lerp(ty, 820, f), 4.5
    else:                                           # off the post, out wide
        f = clamp((u - post) / 0.4)
        bx, by, sz = lerp(690, 790, f), lerp(820, 980, f) - 60 * math.sin(math.pi * f), 4.5
    ball(img, bx, by, sz)
    if u < 0.06 or post <= u < post + 0.06:
        img = flash(img, 0.3)
    if post <= u < post + 0.25:
        impact_lines(img, 700, 840, post, u, n=10)
    dx, dy = shake(u, post, 0.25, 12)
    return cam(img, 1, dx=dx, dy=dy)


def s_land(u, T):
    """top-down, goal at the bottom, he faces up the pitch: his LEFT = screen-left"""
    def mk():
        im = new(); turf(im, 0, line=False)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 980, FW, 990], fill=(236, 240, 236))
        nt = Image.new("RGBA", im.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(nt)
        for x in range(120, 661, 30):
            nd.line([(x, 990), (x, 1150)], fill=(255, 255, 255, 90), width=2)
        for y in range(990, 1151, 30):
            nd.line([(120, y), (660, y)], fill=(255, 255, 255, 90), width=2)
        im.alpha_composite(nt)
        d.ellipse([106, 972, 134, 1000], fill=(250, 250, 252), outline=OL, width=4)
        d.ellipse([646, 972, 674, 1000], fill=(250, 250, 252), outline=OL, width=4)
        return im
    img = bg("land2", mk)
    f = clamp(u / 0.18)
    sc = 11 if f >= 1 else 12
    shadow(img, 360, 905, lerp(200, 330, f), 50)
    paste(img, lying(hero, flip=True, mouth="open"), sc, 360, 905 - 60 * (1 - f))
    g = clamp(u / T)
    ball(img, lerp(110, 30, g), lerp(1000, 1130, g), 5)
    dx, dy = shake(u, 0.18, 0.2, 10)
    return cam(img, 1, dx=dx, dy=dy)


def s_rankup(u, T):
    img = bg("chk", _mk_chk)
    k = ease_out(clamp(u / 0.6))
    top = int(lerp(297, 210, k))
    rows = rank_rows(top)
    rows = [("#" + r[0][1:], r[1], r[2]) for r in rows]
    you = 2
    rows[you] = (f"#{top + 2}" if k < 1 else "#212", "S0 · YOU", "BLOCK S")
    ranking(img, 330, rows, hi=you, hi_col=(40, 150, 70),
            arrow=((FW / 2, 860), f"+{300 - (top + 2) if k < 1 else 88}", G_) if u > 0.1 else None)
    return img


def s_throw(u, T):
    def mk():
        im = new(); turf(im, 0, line=False)
        d = ImageDraw.Draw(im)
        d.rectangle([60, 180, FW - 60, 1240], outline=(236, 240, 236), width=6)
        d.line([(60, 710), (FW - 60, 710)], fill=(236, 240, 236), width=6)
        d.ellipse([FW / 2 - 90, 620, FW / 2 + 90, 800], outline=(236, 240, 236), width=6)
        d.rectangle([220, 1060, 500, 1240], outline=(236, 240, 236), width=6)
        d.rectangle([220, 180, 500, 360], outline=(236, 240, 236), width=6)
        return im
    img = bg("throw", mk)
    f = clamp((u - 0.15) / 1.0)
    leo_y = lerp(560, 420, f)
    heads = [(hero, FW / 2, 1200), (leo, 520, leo_y), (einar, 200, 900), (rafa, 470, 860),
             (cruz, 260, 560), (ten, 420, 640), (benali, 560, 960), (salas, FW / 2, 230)]
    for fn, x, y in heads:
        paste(img, fn().crop((0, 0, 24, 19)), 4, x, y)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    pts = [(FW / 2 + (520 - FW / 2) * t, 1150 + (430 - 1150) * t) for t in [i / 30 for i in range(31)]]
    n = int(30 * f)
    for i in range(0, n - 1, 2):
        od.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 220), width=8)
    img.alpha_composite(ov)
    bx, by = pts[min(30, n)]
    ball(img, bx, by - 30 * math.sin(math.pi * f), 3 + 2 * math.sin(math.pi * f))
    return img


def s_goal11(u, T):
    img = bg("salas", _mk_salas)
    hit, fl = 0.4, 0.4
    paste(img, salas(look=1 if u > hit + 0.2 else 0), 10, FW / 2, 990)
    shadow(img, FW / 2, 1000, 150)
    if u < hit:
        ball(img, 250, 1330, 6)
    elif u < hit + fl:
        f = (u - hit) / fl
        bx, by = arc((250, 1330), (615, 705), 80, f)
        ball(img, bx, by, lerp(6, 3, f))
    else:
        g = u - hit - fl
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(ov)
        r = 30 + 160 * min(g / 0.3, 1)
        nd.ellipse([615 - r, 720 - r * 0.6, 615 + r, 720 + r * 0.6], outline=(255, 255, 255, int(220 * max(0, 1 - g / 0.6))), width=8)
        img.alpha_composite(ov)
        ball(img, 610, 705 + min(1, g / 0.35) ** 2 * 270, 3)
        if g < 0.07:
            img = flash(img, 0.3)
    if u < hit - 0.15:                              # two quick run-up steps
        paste(img, leo(view="back", pose="run", phase=u * 4), 14, 150 + 100 * u, 1440 - 60 * u)
    else:
        paste(img, leo(view="back", pose="kick", phase=lerp(0.1, 0.95, clamp((u - hit + 0.15) / 0.3))), 14, 190, 1420)
    return cam(img, 1 + 0.04 * u / T, FW / 2, 850)


def s_nod(u, T):
    img = bg("wall", _mk_wall)
    dy = 30 * max(0, math.sin((u - 0.2) * 7)) if 0.2 < u < 0.65 else 0
    paste(img, leo(mouth="smile" if u > 0.5 else "flat", look=-1), 36, FW / 2, 1850 + dy)
    return img


def s_clock(u, T):
    img = bg("chk", _mk_chk)
    secs = 10 - int(u)
    blink = int(u / 0.15) % 2 == 0
    scoreboard(img, 470, "1 – 1", f"00:{secs:02d}", clock_col=R_ if blink else C_W)
    return cam(img, 1 + 0.06 * u / T, FW / 2, 560)


def s_1v1(u, T):
    def mk():
        im = new(); wall(im, 460); crowd_rows(im, 420, 1, seed=13, scale=3); turf(im, 460, ly=700)
        return im
    img = bg("1v1", mk)
    f = clamp(u / T)
    sc = lerp(5, 10, f)
    y = lerp(760, 1000, f)
    paste(img, cruz(pose="run", phase=u * 4), int(sc), FW / 2 + 40, y)
    ball(img, FW / 2 + 40, y - 4, sc * 0.45)
    shadow(img, FW / 2 + 40, y + 5, sc * 15)
    paste(img, hero(view="back", pose="ready"), 22, FW / 2 - 60, 1560)
    vignette(img, a=120)
    return img


def s_twist(u, T):
    def mk():
        im = new(); wall(im, 460); crowd_rows(im, 420, 1, seed=3, scale=3); turf(im, 460, ly=1040)
        goal_front(im, FW / 2, 1040, 640, 330, depth=50)
        shadow(im, 170, 1126, 300, 30)
        paste(im, hero(pose="lying", mouth="open"), 9, 170, 1124)      # beaten, on the grass to one side
        return im
    img = bg("twist2", mk)
    shot, save = 0.35, 0.95
    # Rafa slides in from the right side of the box toward the line
    k = clamp((u - 0.15) / (save - 0.15))
    rx = lerp(760, 470, ease_out(k))
    shadow(img, rx, 1060, 240, 40)
    paste(img, rafa(pose="reach", mouth="open", gloves=False), 11, rx, 1050, rot=75)
    if u < shot:
        ball(img, 470, 1230, 5)
    elif u < save:
        f = (u - shot) / (save - shot)
        ball(img, lerp(470, 445, f), lerp(1230, 900, f), lerp(5, 4, f))
    else:
        ball(img, 445, 900, 4)
        ring(img, 445, 925, 55, R_, 230, 10)
    # Cruz from behind, striking toward the goal
    paste(img, cruz(view="back", pose="kick", phase=lerp(0.2, 0.95, clamp(u / (shot + 0.1)))), 15, 560, 1500)
    if save <= u < save + 0.08:
        img = flash(img, 0.45)
    return cam(img, 1 + 0.05 * u / T, 420, 950)


def s_hands(u, T):
    img = bg("cry", _mk_cry)
    paste(img, rafa(mouth="open", pose="catch", gloves=False), 26, FW / 2, 1560)
    ball(img, FW / 2, 1080, 11)
    if int(u / 0.2) % 2 == 0:
        vignette(img, (220, 0, 0), 190)
    dx, dy = shake(u, 0.0, 0.25, 14)
    return cam(img, 1 + 0.06 * u / T, FW / 2, 900, dx, dy)


def s_penalty(u, T):
    def mk():
        im = new((16, 18, 28)); wall(im, 520); tint(im, (0, 0, 20), 90); turf(im, 520, ly=640)
        d = ImageDraw.Draw(im); d.ellipse([FW / 2 - 8, 800, FW / 2 + 8, 812], fill=(236, 240, 236))
        paste(im, benali(), 8, FW / 2, 790)
        return im
    img = bg("pen", mk)
    ball(img, FW / 2, 770, 3)
    rain(img, u, a=80)
    sway = 6 * math.sin(u * 2.2)
    paste(img, hero(view="back", pose="ready"), 22, FW / 2 + sway, 1560)
    vignette(img, a=170)
    beat = 1 + 0.03 * max(0, math.sin(u * 2 * math.pi * 1.2)) ** 8
    return cam(img, beat * (1 + 0.08 * u / T), FW / 2, 800)


def s_rule2(u, T):
    img = bg("wall", _mk_wall)
    mask_face(img, FW / 2 + (3 if int(u * 30) % 11 == 0 else 0), 470, 7, tint=True)
    lines = [("SAVE IT", 44, G_, 60), ("#13 RAFA GOES HOME", 34, C_W, 120),
             ("LET IT IN", 44, R_, 210), ("#0 YOU GO HOME", 34, C_W, 270)]
    n = 2 if u < 1.6 else 4
    board(img, 90, 760, 540, 330, lines[:n])
    return cam(img, 1 + 0.15 * ease(u / T), FW / 2, 700)


def s_bench(u, T):
    def mk():
        im = new(); wall(im, 560); turf(im, 560, ly=760)
        d = ImageDraw.Draw(im)
        for x in (90, 560):                                            # bench legs
            d.rectangle([x, 1100, x + 26, 1250], fill=OL); d.rectangle([x + 5, 1100, x + 21, 1250], fill=(120, 80, 50))
        shadow(im, 340, 1250, 560, 40)
        return im
    img = bg("bench2", mk)
    d = ImageDraw.Draw(img)
    sp = rafa(pose="sit", mouth="sad", gloves=False, look=1, blink=int(u * 2) % 4 == 0)
    breathe = 4 * math.sin(u * 3)
    by = 1240 + breathe
    paste(img, sp, 18, 330, by)
    d.rectangle([40, 1080, 680, 1112], fill=OL); d.rectangle([44, 1084, 676, 1108], fill=(160, 110, 66))   # bench seat in front of the thighs
    top = by - sp.height * 18
    x = 330 - sp.width * 9 + 13 * 18
    L = (u * 90) % 70
    d.rectangle([x, top + 13 * 18, x + 17, top + 13 * 18 + 18 + L], fill=(120, 190, 255))
    return cam(img, 1 + 0.08 * u / T, 330, 900)


def s_cards(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    if u > 0.3:
        d.rounded_rectangle([FW / 2 - 140, 400, FW / 2 + 140, 444], 14, fill=(220, 50, 50))
        d.text((FW / 2, 422), "VOTE BEFORE SUNDAY", font=font(800, 24), fill=C_W, anchor="mm")
    for i, (x, col, t1, t2, keep) in enumerate(((70, C_Y, "SAVE IT", "RAFA GOES HOME", True), (380, BLUE, "LET IT IN", "YOU GO HOME", False))):
        k = spring(clamp((u - 0.1 - 0.2 * i) / 0.35))
        if k <= 0.01:
            continue
        y0 = 470 + 300 * (1 - k) + 8 * math.sin(u * 3 + i * 1.6)
        d.rounded_rectangle([x - 6, y0, x + 276, y0 + 360], 22, fill=col)
        d.rounded_rectangle([x, y0 + 6, x + 270, y0 + 354], 18, fill=(34, 30, 70))
        paste(img, hero(pose="reach" if keep else "stand"), 6, x + 100, y0 + 320, rot=-30 if keep else 0)
        paste(img, rafa(mouth="sad" if keep else "smile", gloves=False), 5, x + 210, y0 + 320)
        if not keep:
            ball(img, x + 70, y0 + 90, 3)
        d.text((x + 135, y0 + 400), t1, font=font(800, 34), fill=col, anchor="mm", stroke_width=4, stroke_fill=OL)
        d.text((x + 135, y0 + 440), t2, font=font(700, 22), fill=C_W, anchor="mm")
    d.rounded_rectangle([90, 980, FW - 90, 1060], 18, fill=(246, 246, 250))
    if u < 2.6:                                     # types SAVE IT, deletes it, types LET IT IN: the viewer decides
        txt = "SAVE IT"[:max(0, int((u - 1.2) * 6))]
    elif u < 3.3:
        txt = "SAVE IT"[:max(0, 7 - int((u - 2.6) * 12))]
    else:
        txt = "LET IT IN"[:max(0, int((u - 3.4) * 7))]
    cur = "|" if int(u * 3) % 2 == 0 else ""
    d.text((120, 1020), txt + cur, font=font(800, 34), fill=OL, anchor="lm")
    return img


def s_outro(u, T):
    img = bg("chk", _mk_chk)
    d = ImageDraw.Draw(img)
    k = spring(clamp(u / 0.4))
    d.text((FW / 2, 420), "SEE YOU IN", font=font(800, 54), fill=C_W, anchor="mm", stroke_width=6, stroke_fill=OL)
    d.text((FW / 2, 500), "PART 11", font=font(800, 90 * k + 1), fill=C_Y, anchor="mm", stroke_width=7, stroke_fill=OL)
    tapped = u > 1.6
    bx, by = FW / 2, 720 + 6 * math.sin(u * 4)
    col = (60, 60, 72) if tapped else (254, 44, 85)
    d.rounded_rectangle([bx - 170, by - 50, bx + 170, by + 50], 26, fill=col, outline=OL, width=5)
    d.text((bx, by), "FOLLOWING" if tapped else "+ FOLLOW", font=font(800, 40), fill=C_W, anchor="mm")
    gy = lerp(1300, by + 40, ease_out(clamp((u - 0.6) / 0.9))) + (10 if 1.5 < u < 1.7 else 0)
    paste(img, glove_sprite(), 10, bx + 60, gy + 220, rot=-10)
    if tapped:
        for k in range(10):
            a = k / 10 * math.tau + u
            r = 220 + 30 * math.sin(u * 5 + k)
            d.rectangle([bx + math.cos(a) * r - 5, by + math.sin(a) * r * 0.6 - 5, bx + math.cos(a) * r + 5, by + math.sin(a) * r * 0.6 + 5], fill=C_Y)
    return cam(img, 1 + 0.08 * u / T, FW / 2, 600)


SCENES = [
    (0.0, 0.6, s_h1), (0.6, 0.4, s_h2), (1.0, 0.5, s_h3), (1.5, 0.4, s_h4), (1.9, 0.5, s_h5), (2.4, 0.4, s_h6),
    (2.8, 0.4, s_h6b), (3.2, 0.3, s_h7), (3.5, 2.5, s_vote), (6.0, 3.5, s_rule), (9.5, 2.5, s_rank300), (12.0, 2.5, s_line),
    (14.5, 1.5, s_stare), (16.0, 2.0, s_kickoff), (18.0, 1.5, s_einar), (19.5, 1.5, s_volley), (21.0, 1.5, s_crash),
    (22.5, 1.5, s_net), (24.0, 1.2, s_cry), (25.2, 1.2, s_leo_alone), (26.4, 1.1, s_salas), (27.5, 2.5, s_choose),
    (30.0, 2.5, s_ots), (32.5, 2.5, s_gloves), (35.0, 1.5, s_cannon), (36.5, 0.8, s_fly), (37.3, 0.7, s_tip),
    (38.0, 1.0, s_front), (39.0, 1.0, s_land), (40.0, 1.0, s_rankup), (41.0, 1.5, s_throw), (42.5, 1.5, s_goal11),
    (44.0, 1.0, s_nod), (45.0, 1.5, s_clock), (46.5, 1.5, s_1v1), (48.0, 2.0, s_twist), (50.0, 2.0, s_hands),
    (52.0, 2.5, s_penalty), (54.5, 3.0, s_rule2), (57.5, 2.0, s_bench), (59.5, 5.0, s_cards), (64.5, 4.0, s_outro),
]
# ------------------------------------------------------------------ re-time everything to the real voice (vo/lines.json)
import json as _json, os as _os
_VO = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "vo", "lines.json")
PLAN_END = 64.5
VOICE = None
if _os.path.exists(_VO):
    VOICE = _json.load(open(_VO))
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
    _hook = [0.55, 0.5, 0.55, 0.5, 0.55, 0.5, 0.5]           # every hook shot <= 0.55 s, the glove takes the rest
    _hs = [0.0]
    for d in _hook:
        _hs.append(_hs[-1] + d)
    _hook.append(SCENES[8][0] - _hs[-1])
    SCENES = [(_hs[k], _hook[k], SCENES[k][2]) for k in range(8)] + SCENES[8:]
    LINES = [(_A[k], _A[k + 1], *LINES[k][2:]) for k in range(len(LINES))]
    TOTAL = warp(TOTAL)
    OUTRO = warp(PLAN_END)

    def _word_times(k):
        """start time of every word of line k, spread over the line's speech-only time"""
        segs = VOICE[k]["segs"]
        words = LINES[k][2].replace("/", " ").split()
        wts = [len(w) + 1 for w in words]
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
    WORD_T = [_word_times(k) for k in range(len(LINES))]
else:
    def warp(t):
        return t
    OUTRO = PLAN_END
    WORD_T = None
STARTS = [s for s, _, _ in SCENES]


def scene_at(t):
    i = 0
    for k, s in enumerate(STARTS):
        if t >= s:
            i = k
    return i


def frame(t):
    i = scene_at(t)
    s0, T, fn = SCENES[i]
    img = fn(t - s0, T).convert("RGBA")
    if i > 0 and t - s0 < 0.05:                 # cut accent
        img = flash(img, 0.18)
    banner(img, 10)
    if t < OUTRO:
        caption_at(img, t)
    return img.convert("RGB")


if __name__ == "__main__":
    ts = [float(x) for x in sys.argv[1].split(",")]
    ims = [frame(x).resize((240, 427)) for x in ts]
    out = Image.new("RGB", (240 * min(6, len(ims)), 427 * ((len(ims) + 5) // 6)))
    for k, im in enumerate(ims):
        out.paste(im, (240 * (k % 6), 427 * (k // 6)))
    out.save(sys.argv[2])
    print("TOTAL", TOTAL)
