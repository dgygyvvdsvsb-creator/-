"""EP19 · PROTOTYPE of the new opening (first ~12 s) — presentation redesign, NOT the episode, NOT a full render.

Built only from the approved EP19 scenes (same tracks, ball, poses, FBS layer); new here are cameras, the order of
showing (flash-forward), a slow-down on the heavy touch, face close-ups, character tags and the stake line.
Nothing in the engine, EP01–EP18 or the published EP19 files is changed.

  python3 ep19/tests/proto_opening.py frames u...     single frames at prototype seconds u
  python3 ep19/tests/proto_opening.py clip           all frames -> out/tests/proto_opening/proto_opening.mp4 (+ SFX)

Decisions used (creator, 12.12.2026): R1 stake = "LOSE — AND THEY TAKE ONE OF YOU." (the EP18 transfer rule, not
elimination); R2 short tags from established behaviour only; R3 (Kai's 27' save) not touched here.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage6_scenes as S6                               # noqa: E402
import ep17                                              # noqa: E402

S, F, B, U = S6.S, S6.F, S6.B, S6.U
W_, Y_ = F.W_, F.Y_
FPS = 30
OUT = os.path.join(HERE, "../out/tests/proto_opening")
os.makedirs(OUT, exist_ok=True)
NOVOICE = os.path.join(HERE, "../out/render3/EP19_render3_novoice.mp4")   # SFX source (read only)


def at(sid, who, t):
    return B.tracks(sid)[who].at(t)


# ---------- expressions (EP19 layer: sprite kwargs through the existing SPECIAL hook) ----------
FACE = {}          # (sid, who) -> [(t0, t1, kwargs)]


def _with_faces(sid, base):
    def f(o, t, c):
        if base:
            base(o, t, c)
        for (s, who), spans in FACE.items():
            if s != sid or not isinstance(o.get(who), dict):
                continue
            for t0, t1, kw in spans:
                if t0 <= t < t1:
                    o[who].update(kw)
    return f


for _sid in ("A", "B"):
    S.SPECIAL[_sid] = _with_faces(_sid, S.SPECIAL.get(_sid))

FACE[("A", "N3")] = [(2.45, 3.6, dict(mouth="open"))]          # the heavy touch: shock
FACE[("A", "YOU")] = [(0.0, 0.8, dict(look=1))]          # looks at #3 (the "sad" mouth read as a grin at 2x)


# ---------- small drawing helpers ----------
def cap(im, text, keys=(), y=150, size=50):
    F.caption(im, [(w, 0, Y_ if w in keys else W_) for w in text.split()], 1.0, y=y, size=size)


def sub(im, text, y=262, size=24, col=W_):
    d = ImageDraw.Draw(im)
    d.text((360, y), text, font=F.font(800, size), fill=col, anchor="mm", stroke_width=4, stroke_fill=(10, 14, 32))


def tag(im, x, y, name, trait, k=1.0, col=Y_):
    """character tag: NAME · TRAIT in a navy chip with a tick down to the player's head (x, y = head on screen)"""
    if k <= 0:
        return
    s = U._pop(k)
    d = ImageDraw.Draw(im)
    fo, fb = F.font(800, int(22 * s) or 1), F.font(900, int(24 * s) or 1)
    w = d.textlength(trait, font=fo) + d.textlength(name + "  ", font=fb)
    x = max(w / 2 + 20, min(700 - w / 2, x))
    y0 = y - 62
    d.line([(x, y0 + 18), (x, y - 8)], fill=col, width=3)
    d.rounded_rectangle([x - w / 2 - 14, y0 - 20, x + w / 2 + 14, y0 + 18], 10, fill=(10, 14, 32), outline=col, width=3)
    xl = x - w / 2
    d.text((xl, y0), name, font=fb, fill=col, anchor="lm")
    d.text((xl + d.textlength(name + "  ", font=fb), y0), trait, font=fo, fill=W_, anchor="lm")


def stamp(im, text, k):
    if k <= 0:
        return
    s = U._pop(k)
    d = ImageDraw.Draw(im)
    fo = F.font(900, int(46 * s) or 1)
    w = d.textlength(text, font=fo)
    d.rounded_rectangle([360 - w / 2 - 26, 1010 - 44, 360 + w / 2 + 26, 1010 + 44], 14, fill=(10, 14, 32), outline=Y_, width=5)
    d.text((360, 1010), text, font=fo, fill=Y_, anchor="mm")


def flash(im, a):
    if a <= 0:
        return im
    return Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), min(1.0, a))


def zoom_on(im, c, X, Z, Y, k, dy=0):
    x, y = c.p(X, Z, Y)
    out = ep17.zcam(im.convert("RGBA"), k, x, y + dy).convert("RGB")
    return out


def head(c, sid, who, t, k=1.0, x0=None, y0=None):
    """screen point above a player's head, after a zcam(k) centred at (x0, y0)"""
    X, Z = at(sid, who, t)
    x, y = c.p(X, Z, 1.45)          # top of the drawn head (sprites are ~1.5 m tall on screen)
    if k != 1.0:
        x, y = k * (x - x0) + x0, k * (y - y0) + y0
    return x, y


# ---------- cameras ----------
def pov_goal(t):
    """N0: from just behind YOU in our goal, riding with him; the 2 on 1 comes at the lens"""
    x, z = at("B", "YOU", t)
    return F.SCam(x - .1, z - 2.1, 2.0, 380, f=740)


def face_cam(sid):
    """in front of YOU, looking back at him (our goal behind him)"""
    def f(t):
        x, z = at(sid, "YOU", t)
        return F.SCam(x + .2, z + 3.2, 1.7, 420, down=True, f=950)
    return f


# ---------- the segments: (name, screen seconds, fn(u) -> image) ----------
FREEZE = 8.80            # #6 sets to shoot (strike 8.88): the frame stops before the outcome


def n0(u):
    t = min(FREEZE, 6.85 + u)
    im = S.frame("B", t, pov_goal, None)
    c = pov_goal(t)
    ax, az = at("B", "N17", t)
    _, ty = c.p(ax, az, 0.6)
    k = 1.0 + .28 * S6.ease(min(u, 1.95) / 1.95)          # slow push-in toward the two runners (play speed unchanged)
    im = ep17.zcam(im.convert("RGBA"), k, 360, ty).convert("RGB")
    U.score_chip(im, "43' · 0–1")
    frozen = 6.85 + u >= FREEZE
    if frozen:
        im = ep17.dim(im.convert("RGBA"), .25).convert("RGB")
    cap(im, "ONE PASS.", {"PASS."}) if u < .9 else cap(im, "ONE PASS. TWO ON ONE.", {"TWO", "ONE."})
    if frozen:
        im = flash(im, 1.0 - (6.85 + u - FREEZE) / .18)
    return im


def n1(u):
    if u < .8:                                            # YOU's face: he picks #3
        t = u
        c = face_cam("A")(t)
        im = S.frame("A", t, face_cam("A"), None)
        X, Z = at("A", "YOU", t)
        x0, y0 = c.p(X, Z, 1.55)
        im = ep17.zcam(im.convert("RGBA"), 1.8, x0, y0 + 120).convert("RGB")
        U.score_chip(im, "6' · 0–1")
        stamp(im, "6' · HOW IT STARTED", u / .3)
        tag(im, 360, 900, "YOU", "THE KEEPER", (u - .25) / .3, col=(60, 200, 110))
        return im
    t = u                                                 # over YOU's shoulder: the short pass to #3
    c = S6.CAM["s01"](t)
    im = S.frame("A", t, S6.CAM["s01"], None)
    U.score_chip(im, "6' · 0–1")
    cap(im, "YOU SAID: SHORT.", {"SHORT."})
    x, y = head(c, "A", "N3", t)
    tag(im, x, y, "#3", "NOBODY PASSES TO HIM", (u - 1.0) / .3)
    return im


SLOW = (2.30, 2.62, .80)         # game window shown at 0.4x around the heavy touch (contact 2.45), screen seconds


def n2_t(u):
    a, b, d = SLOW
    if u < a - 2.2:                                       # 2.2 .. a at 1:1
        return 2.2 + u
    u2 = u - (a - 2.2)
    if u2 < d:
        return a + (b - a) * u2 / d
    return b + (u2 - d)


TOUCH_CAM = S.fixed(F.SCam(3.0, 3.2, 2.3, 430, f=900))   # low, 9 m short of #3: the heavy touch rolls screen-right


def n2(u):
    t = n2_t(u)
    c = TOUCH_CAM(t)
    im = S.frame("A", t, TOUCH_CAM, None)
    x0, y0 = c.p(3.25, 11.1, 0.5)
    im = ep17.zcam(im.convert("RGBA"), 2.0, x0, y0).convert("RGB")
    U.score_chip(im, "6' · 0–1")
    if t >= 2.45:
        cap(im, "HEAVY.", {"HEAVY."}, size=64)
    return im


def shield_cam(t):
    x, z = at("A", "N3", t)
    return F.SCam(x + 1.8, z - 8.0, 2.3, 430, f=900)    # beside #3: #17 not hidden behind him


def n3(u):
    t = 4.1 + u
    c = shield_cam(t)
    im = S.frame("A", t, shield_cam, None)
    X, Z = at("A", "N3", t)
    k = 1.7
    x0, y0 = c.p(X, Z, 0.6)
    y0 -= 110                                            # players a little lower in the frame, under the caption band
    im = ep17.zcam(im.convert("RGBA"), k, x0, y0).convert("RGB")
    U.score_chip(im, "6' · 0–1")
    cap(im, "HE DOESN'T PANIC.", {"PANIC."}) if u >= 1.2 else cap(im, "#17 IS ON HIM.", {"#17"})
    x, y = head(c, "A", "N17", t, k, x0, y0)
    tag(im, x, y, "#17", "READS EVERY TOUCH", u / .3, col=(190, 120, 255))
    return im


def n4(u):
    t = 6.6 + u
    c = face_cam("A")(t)
    im = S.frame("A", t, face_cam("A"), None)
    X, Z = at("A", "YOU", t)
    x0, y0 = c.p(X, Z, 1.55)
    im = ep17.zcam(im.convert("RGBA"), 1.55 + .1 * u, x0, y0 + 170).convert("RGB")
    im = ep17.dim(im.convert("RGBA"), .25).convert("RGB")
    U.score_chip(im, "6' · 0–1")
    cap(im, "LOSE — AND THEY TAKE ONE OF YOU.", {"LOSE", "ONE", "YOU."}, size=46)
    if u > .35:
        sub(im, "THE WINNERS PICK ONE PLAYER FOR THEIR TEAM.", y=300, size=22)
    return im


def n5(u):
    """back into the published EP19: s05 (#3 -> #8) as it is"""
    im = S6.render("s05", u, test=False)
    return im


SEG = [("N0 flash-forward", 2.2, n0), ("N1 face+pass", 2.2, n1), ("N2 heavy touch", 2.4, n2),
       ("N3 shield", 2.5, n3), ("N4 stake", 1.4, n4), ("N5 = s05", 1.6, n5)]
# SFX of each segment, from the published render 3 timeline: pieces (src screen second or None = silence, length, tempo).
# In scenes s01–s03 screen time = game time A; s14 starts at screen 28.8 = game B 5.2.
SFX = [
    [(30.45, FREEZE - 6.85, 1.0), (None, 2.2 - (FREEZE - 6.85), 1.0)],                     # N0, silence on the freeze
    [(0.0, 2.2, 1.0)],                                                                      # N1
    [(2.2, SLOW[0] - 2.2, 1.0), (SLOW[0], SLOW[1] - SLOW[0], (SLOW[1] - SLOW[0]) / SLOW[2]),
     (SLOW[1], 2.4 - (SLOW[0] - 2.2) - SLOW[2], 1.0)],                                       # N2, slowed touch
    [(4.1, 2.5, 1.0)],                                                                      # N3
    [(None, 1.4, 1.0)],                                                                     # N4 (stake: silence)
    [(9.4, 1.6, 1.0)],                                                                      # N5 = s05
]


def frame_at(T, test=True):
    t0 = 0.0
    for name, d, fn in SEG:
        if T < t0 + d or name == SEG[-1][0]:
            im = fn(min(d - 1e-6, T - t0))
            F.banner(im, 19)
            if test:
                dd = ImageDraw.Draw(im)
                dd.rectangle([0, 1210, 720, 1280], fill=(10, 14, 32))
                dd.text((20, 1222), f"PROTOTYPE · {name} · {T:5.2f} s", fill=(255, 220, 60))
                dd.text((20, 1248), "not the episode · no voice", fill=(255, 255, 255))
            return im
        t0 += d


def total():
    return sum(d for _, d, _ in SEG)


def sfx(path):
    """SFX bed lifted from the published render 3 (that file has no voice); silence on the freeze and the stake."""
    filt, labels, i = [], [], 0
    for pieces in SFX:
        for src, d, tempo in pieces:
            if src is None:
                filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]")
            else:
                chain = f"[0:a]atrim={src:.3f}:{src + d:.3f},asetpts=PTS-STARTPTS"
                if tempo != 1.0:
                    tt = tempo
                    while tt < .5:
                        chain += ",atempo=0.5"
                        tt /= .5
                    chain += f",atempo={tt:.4f}"
                filt.append(chain + f",aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
            labels.append(f"[a{i}]")
            i += 1
    filt.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", NOVOICE, "-filter_complex", ";".join(filt), "-map", "[out]",
                    path], check=True)


def clip():
    fdir = os.path.join(OUT, "frames")
    os.makedirs(fdir, exist_ok=True)
    n = int(round(total() * FPS))
    for i in range(n):
        frame_at(i / FPS).save(os.path.join(fdir, f"f_{i:04d}.png"))
    wav = os.path.join(OUT, "sfx.wav")
    sfx(wav)
    out = os.path.join(OUT, "proto_opening.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fdir, "f_%04d.png"),
                    "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", out], check=True)
    print(out, n, "frames", f"{n / FPS:.2f} s")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "frames"
    if cmd == "frames":
        for u in sys.argv[2:]:
            frame_at(float(u)).save(os.path.join(OUT, f"p_{float(u):05.2f}.png"))
    elif cmd == "clip":
        clip()
