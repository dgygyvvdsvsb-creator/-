"""EP19 sound: synthesised SFX only (no music, series rule). Synth helpers copied from ep18/src/sfx18.py
(EP18 is not imported or changed). Events come from the FBS ball touches of each sequence, mapped onto
the screen timeline of positions19.SCENES (screen u = game t - g0, as in stage6_scenes.game_t).
python3 ep19/src/sfx19.py OUT.wav            -> SFX only (render 1 has no voice yet)"""
import sys, os, math, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../tests"))
import stage6_scenes as S6                                  # noqa: E402
P = S6.P
ROWS = list(P.SCENES)
TOTAL = sum(r[4] for r in ROWS)
SR = 48000
N = int((TOTAL + .5) * SR)
rng = np.random.default_rng(19)
fx = np.zeros(N, np.float32)
def env(n, a=.004, r=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def put(buf, t, x, g=1.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    x = x[:N - i]
    buf[i:i + len(x)] += g * x


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def tone(f, d, r=.2, a=.004):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * math.pi * f * t) * env(len(t), a, r)).astype(np.float32)


def noise(d, r=.1, fc=3000, a=.002):
    n = max(64, int(d * SR))
    x = lowpass(rng.normal(0, 1, n).astype(np.float32), fc)
    x /= max(1e-6, np.abs(x).max())
    return (x * env(n, a, r)).astype(np.float32)


def mx(*parts):
    out = np.zeros(max(len(p) for p in parts), np.float32)
    for p in parts:
        out[:len(p)] += p
    return out


def touch():
    return mx(.5 * noise(.08, .03, 2500), tone(140, .12, .05) * .6)


def kick():
    return mx(1.0 * noise(.16, .05, 3000), tone(85, .3, .1), tone(58, .35, .18) * .7)


def whoosh(d=.35):
    n = int(d * SR)
    x = lowpass(rng.normal(0, 1, n).astype(np.float32), 1200)
    x /= max(1e-6, np.abs(x).max())
    return (x * np.sin(np.linspace(0, math.pi, n)) ** 2 * .6).astype(np.float32)


def heart():
    return mx(tone(48, .18, .07) * 1.2, tone(60, .12, .05) * .6)


def boom():
    t = np.arange(int(1.2 * SR)) / SR
    f = 70 * np.exp(-t * 2.5) + 38
    return mx((np.sin(2 * math.pi * np.cumsum(f) / SR) * env(len(t), .003, .45) * 1.4).astype(np.float32), noise(.2, .05, 2000) * .5)


def stamp():
    return mx(noise(.12, .04, 2500) * .9, tone(220, .15, .06) * .4)


def ping(f=880):
    return mx(tone(f, .3, .12) * .4, tone(f * 2, .2, .06) * .15)


def click():
    return mx(noise(.03, .008, 6000) * .8, tone(1800, .03, .01) * .3)


def whistle(d=.45):
    t = np.arange(int(d * SR)) / SR
    f = 2900 + 120 * np.sin(2 * math.pi * 28 * t)
    w = np.sin(2 * math.pi * np.cumsum(f) / SR) * (.75 + .25 * np.sin(2 * math.pi * 28 * t))
    e = np.minimum(1, t / .015) * np.minimum(1, (d - t) / .04)
    return (w * e * .35).astype(np.float32)


def catch():
    return mx(noise(.1, .03, 1800) * 1.1, tone(110, .15, .05) * .5)


def thud():
    return mx(tone(70, .2, .08) * 1.0, noise(.08, .03, 900) * .6)


def step():
    return mx(noise(.05, .02, 1500) * .35, tone(90, .06, .02) * .25)


def velcro():
    n = int(.22 * SR)
    x = rng.normal(0, 1, n).astype(np.float32) * (np.sin(np.linspace(0, math.pi, n)) ** .5)
    x *= (np.sin(np.arange(n) / SR * 2 * math.pi * 55) > 0)
    return (x * .25).astype(np.float32)


def hum(d):
    t = np.arange(int(d * SR)) / SR
    e = np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)
    return ((np.sin(2 * math.pi * 60 * t) * .5 + np.sin(2 * math.pi * 120 * t) * .25) * e * .25).astype(np.float32)


def crowd(d):
    x = lowpass(rng.normal(0, 1, int(d * SR)).astype(np.float32), 700)
    return x / max(1e-6, np.abs(x).max())




START = {}
_t = 0.0
for r in ROWS:
    START[r[0]] = _t
    _t += r[4]

bed = crowd(TOTAL + .5)[:N]
fx += bed * .10

LOUD = {"shot": (kick, 1.0), "long_pass": (kick, .8), "short_pass": (kick, .55), "heavy_touch": (touch, .9),
        "control": (touch, .55), "held": (catch, 1.0), "deflection": (thud, 1.0), "dribble_touch": (touch, .4),
        "dribble touch": (touch, .4), "small_touch": (touch, .45), "sole_drag": (touch, .4),
        "backheel (sole drag)": (touch, .7), "drop": (thud, .4), "pick up": (catch, .5)}


def screen_events():
    """(screen time, label, sid) of every ball touch that is on screen"""
    out = []
    for sc, sid, g0, g1, screen in ROWS:
        b = S6.B._balls.get(sid)
        if not b or g1 <= g0:
            continue
        last = g0 + screen
        for t, who, part, label in b.touches:
            if g0 <= t < last:
                out.append((START[sc] + t - g0, label, sid))
    seen, ev = set(), []
    for e in sorted(out):                                    # a touch repeated across a cut sounds once
        k = (round(e[0], 2), e[1])
        if k not in seen:
            seen.add(k); ev.append(e)
    return ev


EVENTS = screen_events()
for t, label, sid in EVENTS:
    fn, g = LOUD.get(label, (touch, .4))
    put(fx, t, fn(), g)
    if label in ("shot", "long_pass"):
        put(fx, t + .02, whoosh(.5), .45)

# scene cuts: a soft whoosh into the montage and into UI cards
for sc in ("s04", "s09", "s10", "s11", "s23", "s26"):
    put(fx, START[sc], whoosh(.3), .35)
for sc in ("s09", "s10", "s11", "s12"):
    put(fx, START[sc] + .05, stamp(), .5)                    # minute plates
# s13: steal -> crowd rises; s15: save held -> crowd swell
for sc, u, d, g in (("s13", .6, 1.6, .35), ("s15", 1.2, 1.8, .4)):
    put(fx, START[sc] + u, crowd(d) * np.linspace(1, 0, int(d * SR)) ** 1.5, g)
# s14: heartbeat while YOU waits on his feet
for k in range(3):
    put(fx, START["s14"] + .5 + k * .7, heart(), .9)
# goal: net + crowd roar (B 25.6 s is in s21, g0 24.4)
tg = START["s21"] + 25.6 - 24.4
put(fx, tg, mx(noise(.3, .12, 1200), tone(70, .25, .1)), .8)
put(fx, tg + .05, crowd(2.6) * np.linspace(1, 0, int(2.6 * SR)) ** 1.2, .9)
# half-time whistle, Kai's order (tense hum), the vote card clicks
put(fx, START["s23"] + .1, whistle(.7), 1.0)
put(fx, START["s24"], hum(3.8), .6)
put(fx, START["s25"] + .2, heart(), 1.0); put(fx, START["s25"] + .9, heart(), .9)
s26 = START["s26"]
for u in (.3, .9):
    put(fx, s26 + u, stamp(), .6)
for k in range(4):
    put(fx, s26 + 3.2 + k * .12, click(), .6)
put(fx, s26 + 4.4, ping(880), .4)

if __name__ == "__main__":
    path = sys.argv[1]
    mix = fx * .8
    mix /= max(1e-6, np.abs(mix).max() / .95)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
    print("ok", round(len(mix) / SR, 2), "s,", len(EVENTS), "ball sounds")
