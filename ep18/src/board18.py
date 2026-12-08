"""EP18 — STORYBOARD ONLY (spoiler-free, for approval). python3 board18.py OUTDIR

Scenes 1-6 (the set-up) are drawn with the series' engine (EP17 helpers imported, EP17 itself unchanged).
Scenes 7-13 hold the episode's outcomes: they are shown as locked panels with the shot type only.
The four new players are the DRAFT concepts A-D (ep18/concepts); shirt numbers stand in for names until approved.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../concepts"), os.path.join(HERE, "../../ep17/src")]
import new_players as N                       # adds the concept palettes; must come before the sprites are drawn
import ep17 as E
from ep17 import (world, tv, actors, ui, stamp, plate, bars, blurbg, dim, zcam, tp, you, leo, kai, dante, ref,
                  silhouette, NAVY, W_, Y_, G_, R_, T_)
import ep6, demo
from persp import arc, at, ball_at, ground_shadow, sprite_at
from style import font, caption, banner, lerp, clamp, ease_in_out, ease_out, spring, OL, impact_lines
from PIL import Image, ImageDraw

A, B, C, D = N.new_A, N.new_B, N.new_C, N.new_D
EP = 18
PURPLE = (130, 70, 200)

# ------------------------------------------------------------------ the spoiler-free script (scenes 1-6)
LINES = [
    (0.0, 3.2, "TWO NEW TEAMMATES. / ONE BALL.", {"TWO", "NEW", "ONE"}, Y_),
    (3.2, 7.4, "MOST OF YOU SAID: / TRUST WAS WORTH IT. / SO NOW… / TRUST TWO STRANGERS.", {"TRUST", "STRANGERS."}, G_),
    (7.4, 11.6, "FOUR COUNTRIES. / FOUR LANGUAGES. / ONE IN COMMON: / ENGLISH. KIND OF.", {"FOUR", "ENGLISH."}, Y_),
    (11.6, 15.6, "#4: “ICI! ICI!” / #8: “AQUI!” / YOU: “ENGLISH… / PLEASE!”", {"“ICI!", "ICI!”", "“AQUI!”", "PLEASE!”"}, R_),
    (15.6, 19.6, "KAI DOESN'T SHOUT. / TWO FINGERS. / AND THEY ALL MOVE.", {"KAI", "TWO", "MOVE."}, R_),
    (19.6, 23.6, "THEY MOVE AS ONE. / YOU MOVE AS THREE.", {"ONE.", "THREE."}, R_),
]
SECRET = [
    ("07", "23.6–28", "WIDE BROADCAST + CLOSE-UP", "The first big misunderstanding between partners. What it costs: secret."),
    ("08", "28–32", "QUIET · CLOSE-UPS, NEAR SILENCE", "Low point: three faces, nobody understands anybody."),
    ("09", "32–37", "CLOSE-UP · DETAIL SHOT", "Re-hook: somebody notices a teammate's habit — no words needed."),
    ("10", "37–42", "OVER-THE-SHOULDER (YOU)", "They try it. Result: secret."),
    ("11", "42–47", "RIVAL CLOSE-UP · SLOW-MO", "Twist (~70 %): the rivals are smarter than they look."),
    ("12", "47–53", "FREEZE + TWO VOTE CARDS ON THE PITCH", "The viewers' choice: two TACTICAL moves for YOU."),
    ("13", "53–57", "COMMENT BOX · FOLLOW", "Comment your choice · SEE YOU IN PART 19"),
]


# ------------------------------------------------------------------ helpers
def clock(txt):
    def f(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([500, 268, 700, 316], 12, fill=(10, 14, 32), outline=R_, width=3)
        d.text((600, 292), txt, font=font(800, 22), fill=W_, anchor="mm")
    ui(f)


def run(sp_fn, t, **kw):
    return sp_fn(pose="run", phase=t * 2.8, **kw)


def mid(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))


# ------------------------------------------------------------------ 1 · kick-off chaos (broadcast, in motion from frame 0)
PASS0, PASS1 = .55, 1.45                     # YOU's pass: struck at u .55, arrives at the meeting point at u 1.45
MEET = (0.0, 17.6)
A0, B0 = (-2.5, 14.8), (2.9, 14.9)


def s01_kickoff(t, u, T):
    img, c = tv(.3)
    k_pass = clamp((u - PASS0) / (PASS1 - PASS0))
    kA = ease_in_out(clamp((u - .35) / 1.15))
    a_pos = mid(A0, (MEET[0] - .32, MEET[1]), kA)
    b_pos = mid(B0, (MEET[0] + .32, MEET[1]), kA)
    bump = u > 1.5
    if bump:                                  # they bounce off each other, each a step back; the ball runs on
        r = ease_out(clamp((u - 1.5) / .4))
        a_pos = (a_pos[0] - .45 * r, a_pos[1] - .25 * r)
        b_pos = (b_pos[0] + .45 * r, b_pos[1] - .2 * r)
    if u < PASS0:
        ball = (0.62, 11.95, .11)
    elif u < PASS1:
        ball = at(arc((0.62, 11.95, .11), (MEET[0], MEET[1], .11), apex=0, n=30), ease_out(k_pass))
    else:                                     # past both of them, slowing, toward purple #17
        k = ease_out(clamp((u - PASS1) / 1.6))
        ball = (lerp(MEET[0], .5, k), lerp(MEET[1], 20.0, k), .11)
    d_pos = mid((0.8, 21.2), (0.55, 20.4), ease_in_out(clamp((u - 1.6) / 1.2)))
    kicking = PASS0 - .1 <= u < PASS0 + .25
    acts = [(0.0, 25.3, dante(pose="ready"), 0, 1.6),
            (-1.3, 20.2, kai(pose="ready", look=-1 if u > 1.4 else 0), 0, 1.6),
            (2.5, 19.6, C(pose="ready"), 0, 1.6),
            (*d_pos, D(pose="run" if 1.6 < u < 2.8 else "ready", phase=t * 2.6), 0, 1.6),
            (*a_pos, A(view="back", pose="run" if not bump else "stand", phase=t * 2.8, look=1 if bump else 0), 0, 1.6),
            (*b_pos, B(view="back", pose="run" if not bump else "stand", phase=t * 2.8 + .5, look=-1 if bump else 0), 0, 1.6),
            (0.4, 11.5, you(view="back", pose="kick" if kicking else "stand", phase=clamp((u - PASS0 + .1) / .35)), 0, 1.6),
            (-6.6, 15.8, ref(pose="stand"), 0, 1.6),
            (ball[0], ball[1], "ball", ball[2], 0)]
    actors(img, c, acts)
    if 1.5 < u < 1.9:
        x, y = c.p(MEET[0], MEET[1] - .1, 1.0)
        impact_lines(img, x, y, 1.5, u, 10)
    clock("1'  0–0")
    return zcam(img, 1.45 + .04 * u, 360, 700)


# ------------------------------------------------------------------ 2 · the vote, then the two strangers are revealed
def s02_vote(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    if u < 1.9:
        stamp("YOU SAID: TRUST WAS WORTH IT.", Y_, spring(u - .1, 13, 7), 560, 34, rot=-3)
        ui(lambda im: ImageDraw.Draw(im).text((360, 660), "(vote result: placeholder)", font=font(700, 22), fill=(170, 176, 200), anchor="mm"))
        return img
    s_ = 9
    k = ease_out(clamp((u - 2.0) / .5))
    rev = clamp((u - 2.9) / .6)               # dark silhouettes fill with colour: the two new teammates
    for side, sp in ((-1, A()), (1, B())):
        big = sp.resize((sp.width * s_, sp.height * s_), Image.NEAREST)
        sil = silhouette(sp).resize(big.size, Image.NEAREST)
        x = int(360 + side * lerp(560, 170, k) - big.width // 2)
        img.alpha_composite(Image.blend(sil, big, rev), (x, 1010 - big.height))
    for side, sp in ((-1, you()), (1, leo())):
        small = sp.resize((sp.width * 6, sp.height * 6), Image.NEAREST)
        img.alpha_composite(small, (int(360 + side * 60 - small.width // 2), 1060 - small.height))
    if rev >= 1:
        ui(lambda im: ImageDraw.Draw(im).text((360, 1100), "#4 · #8 · NEW", font=font(800, 30), fill=G_, anchor="mm"))
    return img


# ------------------------------------------------------------------ 3 · four countries, four languages (cards)
CARDS = [(A, "#4", "SENEGAL", "WOLOF · FRENCH", G_), (B, "#8", "BRAZIL", "PORTUGUESE", G_),
         (C, "#6", "INDONESIA", "INDONESIAN", PURPLE), (D, "#17", "POLAND", "POLISH", PURPLE)]


def s03_countries(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    d = ImageDraw.Draw(img)
    for i, (mk, num, country, lang, col) in enumerate(CARDS):
        k = spring(u - .15 - .45 * i, 13, 7)
        if k < .05:
            continue
        y = 430 + i * 190
        x0 = int(lerp(-600, 70, min(1.0, k)))
        d.rounded_rectangle([x0, y - 80, x0 + 580, y + 80], 22, fill=NAVY, outline=col, width=6)
        head = mk().crop((0, 0, 24, 21)).resize((24 * 6, 21 * 6), Image.NEAREST)
        img.alpha_composite(head, (x0 + 18, y - 70))

        def f(im, x0=x0, y=y, num=num, country=country, lang=lang, col=col):
            dd = ImageDraw.Draw(im)
            dd.text((x0 + 190, y - 34), f"{num}  {country}", font=font(800, 32), fill=W_, anchor="lm")
            dd.text((x0 + 190, y + 12), "SPEAKS: " + lang, font=font(700, 22), fill=(190, 196, 220), anchor="lm")
            dd.text((x0 + 190, y + 46), "+ SOME ENGLISH", font=font(800, 22), fill=Y_, anchor="lm")
        ui(f)
    ui(lambda im: ImageDraw.Draw(im).text((360, 1210), "countries & numbers: draft", font=font(700, 18), fill=(150, 156, 180), anchor="mm"))
    return img


# ------------------------------------------------------------------ 4 · language chaos (close-ups, dialogue in captions only)
def s04_chaos(t, u, T):
    img, c = tv(0)
    img = blurbg(img, 5)
    if u < 1.3:
        ep6.face_closeup(img, A(mouth="open", look=1), int(30 + 2 * u), 360, 1640, brows="angry")
    elif u < 2.5:
        ep6.face_closeup(img, B(mouth="open", look=-1), int(30 + 2 * (u - 1.3)), 360, 1640, brows="angry")
    else:
        ep6.face_closeup(img, you(mouth="open", look=0), int(31 + 2 * (u - 2.5)), 360, 1640, brows="worried")
    bars()
    clock("2'  0–0")
    return zcam(img, 1.02 + .02 * u, 360, 820)


# ------------------------------------------------------------------ 5 · Kai: two fingers, and the rivals shift without a word
def kai_signal():
    """Kai facing the camera, his right arm up with two fingers (screen-left in the front view)"""
    base = kai(pose="stand", mouth="flat")
    out = base.copy()
    dd = ImageDraw.Draw(out)
    sk = (240, 196, 160)
    dd.rectangle([0, 20, 5, 29], fill=(0, 0, 0, 0))            # the hanging arm away
    dd.line([(5, 19), (5, 29)], fill=OL)
    dd.rectangle([2, 0, 5, 20], fill=OL)                          # raised arm outline
    dd.rectangle([3, 7, 4, 19], fill=PURPLE)                      # sleeve
    dd.rectangle([3, 3, 4, 6], fill=sk)                           # hand
    dd.point((3, 1), fill=sk); dd.point((3, 2), fill=sk); dd.point((5, 1), fill=OL)
    dd.point((4, 2), fill=OL)
    dd.rectangle([5, 1, 5, 2], fill=sk)                            # second finger
    return out


def s05_kai(t, u, T):
    if u < 1.6:
        img, c = tv(0)
        img = blurbg(img, 5)
        sp = kai_signal() if u > .5 else kai(mouth="flat")
        ep6.face_closeup(img, sp, 21, 380, 1400, brows="angry")
        bars()
        clock("3'  0–0")
        return zcam(img, 1.02 + .02 * u, 360, 820)
    img, c = tv(.3)
    k = ease_in_out(clamp((u - 1.8) / 1.4))
    acts = [(0.0, 25.3, dante(pose="ready", look=-1), 0, 1.6),
            (-1.3, 20.0, kai_signal() if u < 2.6 else kai(pose="ready"), 0, 1.6),
            (*mid((2.5, 19.6), (1.4, 18.6), k), C(pose="run" if 0 < k < 1 else "ready", phase=t * 2.6), 0, 1.6),
            (*mid((0.8, 21.0), (-0.2, 19.0), k), D(pose="run" if 0 < k < 1 else "ready", phase=t * 2.6 + .4), 0, 1.6),
            (-1.9, 16.4, A(view="back", pose="stand", look=1), 0, 1.6),
            (2.4, 16.2, B(view="back", pose="stand", look=-1), 0, 1.6),
            (0.6, 12.6, you(view="back", pose="stand"), 0, 1.6),
            (0.75, 12.85, "ball", .11, 0),
            (-6.6, 15.8, ref(pose="stand"), 0, 1.6)]
    actors(img, c, acts)
    clock("3'  0–0")
    return zcam(img, 1.45 + .03 * u, 360, 700)


# ------------------------------------------------------------------ 6 · top-down: they move as one, we move as three
def s06_board(t, u, T):
    img = ep6.navy_bg().convert("RGBA")
    d = ImageDraw.Draw(img)
    X0, Y0, Wd, Hd = 110, 300, 500, 820
    for i in range(10):
        d.rectangle([X0, Y0 + i * Hd / 10, X0 + Wd, Y0 + (i + 1) * Hd / 10], fill=(48, 150, 72) if i % 2 else (42, 138, 66))
    d.rectangle([X0, Y0, X0 + Wd, Y0 + Hd], outline=W_, width=4)
    d.line([(X0, Y0 + Hd / 2), (X0 + Wd, Y0 + Hd / 2)], fill=W_, width=3)
    d.ellipse([X0 + Wd / 2 - 60, Y0 + Hd / 2 - 60, X0 + Wd / 2 + 60, Y0 + Hd / 2 + 60], outline=W_, width=3)
    for gy, s in ((Y0, 1), (Y0 + Hd, -1)):
        d.rectangle([X0 + Wd / 2 - 120, gy if s > 0 else gy - 110, X0 + Wd / 2 + 120, gy + 110 if s > 0 else gy], outline=W_, width=3)
        d.rectangle([X0 + Wd / 2 - 50, gy - 14 if s > 0 else gy, X0 + Wd / 2 + 50, gy if s > 0 else gy + 14], fill=W_)
    P = lambda x, y: (X0 + Wd / 2 + x * Wd / 12, Y0 + Hd - y * Hd / 28)
    k = ease_in_out(clamp((u - .6) / 1.4))
    purple = [("1", (-1.3, 20.0), (-0.6, 17.6)), ("6", (2.5, 19.6), (1.2, 17.2)), ("17", (0.8, 21.0), (0.2, 18.4))]
    green = [("0", (0.6, 12.6), (0.6, 12.6)), ("4", (-1.9, 16.4), (-3.8, 18.2)), ("8", (2.4, 16.2), (3.9, 14.0))]
    for team, col in ((purple, PURPLE), (green, (40, 168, 74))):
        for num, p0, p1 in team:
            x, y = P(*mid(p0, p1, k))
            if k > .05 and p0 != p1:
                x0, y0 = P(*p0)
                d.line([(x0, y0), (x, y)], fill=(255, 214, 60) if col == PURPLE else (250, 250, 250), width=5)
            d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col, outline=OL, width=4)
            d.text((x, y), num, font=font(800, 20), fill=W_, anchor="mm")
    for num, (x_, y_) in (("11", (0.0, 25.3)), ("9", (0.0, 1.2))):     # keepers: Dante, Leo in our goal
        x, y = P(x_, y_)
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(252, 140, 27), outline=OL, width=4)
        d.text((x, y), num, font=font(800, 20), fill=OL, anchor="mm")
    if k > .9:                                 # the purple block: one shape
        pts = [P(-0.6, 17.6), P(1.2, 17.2), P(0.2, 18.4)]
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(pts, fill=(255, 214, 60, 70), outline=(255, 214, 60, 255))
        img.alpha_composite(lay)
    return img


def s_secret(n, tm, shot, what):
    img = ep6.navy_bg().convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 360, 660, 940], 28, fill=(12, 16, 40), outline=(90, 96, 130), width=6)
    # padlock
    d.rounded_rectangle([300, 430, 420, 520], 16, fill=Y_, outline=OL, width=5)
    d.arc([318, 380, 402, 470], 180, 360, fill=Y_, width=14)
    d.text((360, 476), "?", font=font(900, 50), fill=OL, anchor="mm")
    d.text((360, 580), f"SCENE {n} · {tm} s", font=font(800, 34), fill=W_, anchor="mm")
    d.text((360, 640), shot, font=font(800, 24), fill=Y_, anchor="mm")
    words, line, y = what.split(), "", 710
    for w in words:
        if d.textlength(line + " " + w, font=font(700, 24)) > 540 and line:
            d.text((360, y), line, font=font(700, 24), fill=(210, 214, 232), anchor="mm"); y += 34; line = w
        else:
            line = (line + " " + w).strip()
    d.text((360, y), line, font=font(700, 24), fill=(210, 214, 232), anchor="mm")
    d.text((360, 900), "SECRET — you watch it fresh", font=font(800, 22), fill=R_, anchor="mm")
    banner(img, EP)
    return img.convert("RGB")


SCENE_FNS = [s01_kickoff, s02_vote, s03_countries, s04_chaos, s05_kai, s06_board]
UI_SCENES = {s02_vote, s03_countries, s06_board}


def caption_at(img, li, t):
    s0, e0, text, keys, kc = LINES[li]
    ch = [c.split() for c in text.split("/")]
    n = sum(len(c) for c in ch)
    v0, v1 = s0 + .05, e0 - .3
    words, k = [], 0
    for c in ch:
        words.append([(w, v0 + (v1 - v0) * (k + j) / n) for j, w in enumerate(c)]); k += len(c)
    ci = 0
    for i, c in enumerate(words):
        if t >= c[0][1] - .05:
            ci = i
    caption(img, [(w, st, kc if w in keys else W_) for w, st in words[ci]], t, size=58, wrap=640)


def frame(t):
    li = next(i for i, l in enumerate(LINES) if l[0] <= t < l[1])
    s0, e0 = LINES[li][:2]
    fn = SCENE_FNS[li]
    E.UI.clear(); E.VIEW[:] = [1.0, 360.0, 640.0]
    img = fn(t, t - s0, e0 - s0).convert("RGB")
    img = demo.post(ep6.grade(img), t, fn in UI_SCENES).convert("RGBA")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for f in E.UI:
        f(lay)
    banner(lay, EP)
    caption_at(lay, li, t)
    img.alpha_composite(lay)
    return img.convert("RGB")


PICKS = {0: [.05, .35, .52, .8], 1: [.3, .75, .95], 2: [.4, .95], 3: [.15, .45, .8], 4: [.2, .6, .9], 5: [.15, .9]}


def storyboard(out):
    os.makedirs(out, exist_ok=True)
    PW, PH = 300, 533
    picks = []
    for i, (s0, e0, text, *_) in enumerate(LINES):
        for f in PICKS[i]:
            t = s0 + (e0 - s0) * f
            picks.append((f"{i + 1:02d} · {t:.1f}s", text.replace(" / ", " "), frame(t)))
    for n, tm, shot, what in SECRET:
        picks.append((f"{n} · {tm}s · SECRET", shot, s_secret(n, tm, shot, what)))
    per = 12
    paths = []
    for sh in range(0, len(picks), per):
        part = picks[sh:sh + per]
        cols, rows = 4, (len(part) + 3) // 4
        sheet = Image.new("RGB", (cols * (PW + 16) + 16, rows * (PH + 110) + 16), (24, 26, 36))
        d = ImageDraw.Draw(sheet)
        for j, (head, txt, im) in enumerate(part):
            x, y = 16 + (j % cols) * (PW + 16), 16 + (j // cols) * (PH + 110)
            sheet.paste(im.resize((PW, PH), Image.LANCZOS), (x, y))
            d.text((x, y + PH + 8), head, font=font(800, 20), fill=Y_)
            words, line, ly = txt.split(), "", y + PH + 34
            for w in words:
                if d.textlength(line + " " + w, font=font(600, 16)) > PW and line:
                    d.text((x, ly), line, font=font(600, 16), fill=W_); ly += 20; line = w
                else:
                    line = (line + " " + w).strip()
            d.text((x, ly), line, font=font(600, 16), fill=W_)
        p = os.path.join(out, f"EP18_storyboard_{sh // per + 1}.png")
        sheet.save(p); paths.append(p)
    return paths


if __name__ == "__main__":
    if sys.argv[1] == "frames":
        os.makedirs(sys.argv[2], exist_ok=True)
        for tt in sys.argv[3].split(","):
            frame(float(tt)).save(os.path.join(sys.argv[2], f"f_{float(tt):05.1f}.png"))
    else:
        print(storyboard(sys.argv[1]))
