"""EP18 sound: synthesised SFX only (no music, series rule), placed on the ep18 timeline; and the voice mix.
python3 sfx18.py OUT.wav           -> SFX + George voice (vo/george.mp3 cut by vo/lines.json at ep18.TEMPO)
python3 sfx18.py OUT.wav novoice   -> SFX only"""
import sys, math, wave, json, subprocess, os
import numpy as np
import ep18 as E
from style import clamp

SR = 48000
N = int((E.TOTAL + .5) * SR)
rng = np.random.default_rng(18)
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


S = {fn.__name__: (s0, T) for s0, T, fn in E.SCENES}


def at(name, u):
    return S[name][0] + u


# ---------------------------------------------------------------- a small local match: a thin murmur, a few swells
bed = crowd(E.TOTAL + .5)[:N]
tt = np.arange(N) / SR
lv = [(0, .10), (at("s06", 0), .10), (at("s07", 0), .16), (at("s12", 2.6), .30), (at("s12", 3.3), .05), (at("s13", 4.0), .1),
      (at("s14", 0), .16), (at("s15", 0), .06), (at("s16", 0), .16), (at("s17", .3), .05), (at("s18", 0), .02), (E.TOTAL + 1, 0)]
fx += bed * np.interp(tt, [a for a, _ in lv], [b for _, b in lv]).astype(np.float32) * .55

for s0, T, fn in E.SCENES[1:]:                              # a soft whoosh on every cut
    put(fx, s0 - .08, whoosh(.25), .35)

# s01: sound hit at 0.0, the gloves fly, the catch
put(fx, 0.0, boom(), .7); put(fx, 0.0, stamp(), .6); put(fx, 0.0, whoosh(.45), .8)
put(fx, at("s01", .45), catch(), .9)
# s02: insert in/out, the velcro as he pulls on the right glove
s0, T = S["s02"]
put(fx, s0 + .75, ping(1320), .35); put(fx, s0 + 1.4, ping(990), .3)
put(fx, s0 + T - .6 + .25, velcro(), .9)
# s03: footsteps on the grass
s0, T = S["s03"]
for k in range(int(T / .42)):
    put(fx, s0 + .1 + k * .42, step(), .6)
# s04/s05: the screen hums, the four walk out
s0, T = S["s04"]
put(fx, s0, hum(T + E.SPL[5][0]), 1.0)
for k in range(8):
    put(fx, s0 + T - 1.5 + k * .19, step(), .45)
s0, T = S["s05"]
a = E.SPL[5][0]
put(fx, s0 + a + .02, whoosh(.4), .5); put(fx, s0 + a + .42, catch(), .8)
n = (T - a - .7) / 4
for i in range(4):
    put(fx, s0 + a + .7 + i * n, heart(), .8 if i == 3 else .5)
put(fx, s0 + a + .7 + 3 * n + .25, heart(), .5)
# s06: discs, whistle on "KNOWS"
s0, T = S["s06"]
for j in range(8):
    put(fx, s0 + .15 + j * .18, click(), .5)
wk = [w for w in E.WORDS[6] if w[0].lower().startswith("knows")][0][1]
put(fx, wk, whistle(.55), .9)
def inv(W, g):
    for (u0, g0), (u1, g1) in zip(W, W[1:]):
        if g0 <= g <= g1:
            return u0 + (u1 - u0) * (g - g0) / max(1e-6, g1 - g0)
    return W[-1][0]


# s07: Dante's roll back, #6's long ball, #17's early shot, YOU's catch
s0, T = S["s07"]
w7 = lambda g: s0 + inv(E.W7, g)
put(fx, w7(.3), touch(), .7); put(fx, w7(1.45), kick(), .8); put(fx, w7(1.5), whoosh(.6), .4)
put(fx, w7(3.05), touch(), .6); put(fx, w7(3.6), kick(), 1.0); put(fx, w7(3.62), whoosh(.5), .5)
put(fx, w7(4.4), catch(), 1.1)
# s08: breathing (soft noise swells) while YOU chooses
s0, T = S["s08"]
for k in range(int(T / .9)):
    put(fx, s0 + .2 + k * .9, whoosh(.45), .18)
# s09: the punt out of the hands (slow), the ball's whistle, Dante's chest
s0, T = S["s09"]
ins = E.INS9
put(fx, s0 + .5 * ins / .75, kick(), 1.0); put(fx, s0 + .5 * ins / .75 + .05, whoosh(1.2), .5)
put(fx, s0 + ins + (1.8 - 1.15) / .83 * (T - ins), thud(), 1.1)
# s10: Dante's touches, the strike
s0, T = S["s10"]
ts = T - .5
for k in range(6):
    put(fx, s0 + k * .5 * ts / 3.0, touch(), .55)
put(fx, s0 + ts + .05, kick(), 1.1); put(fx, s0 + ts, boom(), .4)
put(fx, at("s11", 0), click(), .8); put(fx, at("s11", .4), ping(660), .3)
# s12: fingertips, #6 first on it, the net
s0, T = S["s12"]


def u12(g):
    G = E.G12
    for (u0, g0), (u1, g1) in zip(G, G[1:]):
        if g0 <= g <= g1:
            return u0 + (u1 - u0) * (g - g0) / (g1 - g0)
    return G[-1][0]


put(fx, s0 + u12(.02), kick(), .9)
put(fx, s0 + u12(.55), catch(), .9); put(fx, s0 + u12(.3), whoosh(.8), .4)
put(fx, s0 + u12(1.2), kick(), 1.0)
put(fx, s0 + u12(1.72), noise(.5, .25, 1200), .9); put(fx, s0 + u12(1.75), boom(), .5)
put(fx, s0 + u12(1.8), crowd(1.5) * np.linspace(1, 0, int(1.5 * SR)) ** 1.5, .35)
# s13: Dante's steps past YOU
s0, T = S["s13"]
a = E.A13
put(fx, s0 + 1.25, thud(), .5)                          # YOU gets up
for k in range(int((T - a) / .4)):
    put(fx, s0 + a + k * .4, step(), .55)
# s14: Leo's pass, #8's touches, the shot, Kai's catch
s0, T = S["s14"]
w14 = lambda g: s0 + inv(E.W14(T), g)
put(fx, w14(.2), touch(), .7)
for k in range(4):
    put(fx, w14(1.0 + k * 1.85 / 4), touch(), .55)
put(fx, w14(3.0), kick(), 1.0); put(fx, w14(3.02), whoosh(.5), .5); put(fx, w14(3.75), catch(), 1.0)
# s15: quiet; Kai claps his gloves once
put(fx, at("s15", .25), catch(), .7)
# s16: Kai's punt, the header, bounces, YOU's hands
s0, T = S["s16"]


def u16(g):
    G = E.G16 + [(T, 3.6)]
    for (u0, g0), (u1, g1) in zip(G, G[1:]):
        if g0 <= g <= g1:
            return u0 + (u1 - u0) * (g - g0) / (g1 - g0)
    return T


put(fx, s0 + u16(.32), kick(), 1.0); put(fx, s0 + u16(.35), whoosh(.8), .4)
put(fx, s0 + u16(1.7), thud(), 1.0); put(fx, s0 + u16(1.7), stamp(), .4)
for k in (.4, .7, .85):
    put(fx, s0 + u16(1.7 + 1.85 * k), touch(), .5)
put(fx, s0 + u16(3.55), catch(), 1.0)
# s17: #3's quiet steps, a heartbeat as YOU sees him
s0, T = S["s17"]
for k in range(6):
    put(fx, s0 + 1.0 + k * .35, step(), .3)
for k in range(3):
    put(fx, s0 + T - 1.6 + k * .55, heart(), .6)
# s18: freeze click, cards, typing, end card, the glove taps FOLLOW
s0, T = S["s18"]
put(fx, s0, click(), 1.0); put(fx, s0, boom(), .4)
put(fx, s0 + .3, ping(880), .4)
a2 = [w for w in E.WORDS[21] if w[0] == "Or"][0][1]
put(fx, a2, ping(1100), .4)
ac = [w for w in E.WORDS[21] if w[0] == "Comment"][0][1]
for k in range(7):
    put(fx, ac + k * .12, click(), .35)
put(fx, s0 + E.VOTE_T, boom(), .7); put(fx, s0 + E.VOTE_T, stamp(), .5)
put(fx, s0 + E.VOTE_T + .9, ping(1320), .7); put(fx, s0 + E.VOTE_T + .9, click(), .6)


# ---------------------------------------------------------------- voice
def voice():
    here = os.path.dirname(os.path.abspath(__file__))
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{here}/vo/george.mp3", "-af", f"atempo={E.TEMPO}", "-f", "f32le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    vo = np.frombuffer(raw, np.float32)
    out = np.zeros(N, np.float32)
    envv = np.zeros(N, np.float32)
    spans = {int(k): v["span"] for k, v in json.load(open(f"{here}/vo/lines.json")).items()}
    keys = sorted(spans)
    for li in keys:
        a, b = spans[li]
        nxt = spans[li + 1][0] if li + 1 in spans else b + .3
        tail = max(.03, min(.14, nxt - b - .03))
        a0, b0 = (a - .04) / E.TEMPO, (b + tail) / E.TEMPO
        seg = vo[int(a0 * SR):int(b0 * SR)].copy()
        fd = min(len(seg) // 2, int(.02 * SR))
        seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
        st = E.PLACED[li][0] - .04 / E.TEMPO
        i = int(st * SR)
        out[i:i + len(seg)] += seg[:N - i]
        envv[i:i + len(seg)] = 1
    return out, envv


if __name__ == "__main__":
    path = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "novoice":
        mix = fx * .8
    else:
        v, ev = voice()
        k = int(.25 * SR)
        duck = np.convolve(ev, np.ones(k) / k, "same")
        mix = v * 1.0 + fx * .5 * (1 - .35 * duck)
    mix /= max(1e-6, np.abs(mix).max() / .95)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
    print("ok", round(len(mix) / SR, 2), "s")
