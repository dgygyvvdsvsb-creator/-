"""EP16 sound: synthesised SFX + low original music (A minor), written fresh for this episode.
python3 sfx16.py OUT.wav  -> also writes OUT_fx.npy / OUT_mu.npy stems (for ducking under the voice later)"""
import sys, math
import numpy as np
import ep16 as E

SR = 48000
N = int(E.TOTAL * SR) + SR
rng = np.random.default_rng(16)
fx = np.zeros(N, np.float32)
mu = np.zeros(N, np.float32)


def env(n, a=.004, r=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)


def put(buf, t, x, g=1.0):
    i = int(t * SR)
    if i >= N:
        return
    x = x[:N - i]
    buf[i:i + len(x)] += g * x


def lp(x, k):
    """one-pole low-pass, k in (0,1): smaller = darker"""
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += k * (x[i] - s); y[i] = s
    return y


def tone(f, d, r=.2, a=.004):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * math.pi * f * t) * env(len(t), a, r)


def noise(d, r=.1, k=.3, a=.002):
    n = int(d * SR)
    return lp(rng.normal(0, 1, n).astype(np.float32), k) * env(n, a, r)


def mx(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n, np.float32)
    for p in parts:
        out[:len(p)] += p
    return out


def touch():          # boot on ball
    return mx(.5 * noise(.08, .03, .5), tone(140, .12, .05) * .6)


def kick():           # full strike
    return mx(1.2 * noise(.18, .05, .6), tone(80, .35, .12) * 1.2, tone(55, .4, .2) * .8)


def whoosh(d=.35):
    n = int(d * SR)
    x = lp(rng.normal(0, 1, n).astype(np.float32), .15)
    return x * np.sin(np.linspace(0, math.pi, n)) ** 2 * .7


def heart():
    return mx(tone(48, .18, .07) * 1.2, tone(60, .12, .05) * .6)


def boom():           # bass hit (EGO activated, black-screen impact)
    t = np.arange(int(1.2 * SR)) / SR
    f = 70 * np.exp(-t * 2.5) + 38
    return mx((np.sin(2 * math.pi * np.cumsum(f) / SR) * env(len(t), .003, .45) * 1.6).astype(np.float32), noise(.2, .05, .4) * .6)


def stamp():
    return mx(noise(.12, .04, .5) * .9, tone(220, .15, .06) * .4)


def skid():
    n = int(.4 * SR)
    return lp(rng.normal(0, 1, n).astype(np.float32), .5) * np.linspace(1, 0, n) ** 1.5 * .45


def ping(f=880):
    return mx(tone(f, .3, .12) * .4, tone(f * 2, .2, .06) * .15)


def crowd(d, lvl):
    n = int(d * SR)
    x = lp(rng.normal(0, 1, n).astype(np.float32), .06)
    return x * lvl


# ---------------------------------------------------------------- crowd bed (fades during the inner-voice part, roars back)
bed = crowd(E.TOTAL + 1, 1.0)
t = np.arange(len(bed)) / SR
lvl = np.interp(t, [0, 7, 10, 18, 19, 28.5, 31, 52, 53.6, 55, 59, 63, 66, 99],
                   [.5, .35, .12, .12, .4, .45, .6, .4, .8, .3, .12, 0, 0, 0])
fx[:len(bed)] += bed[:N] * lvl[:N] * .5

# heartbeat: 0-18 s, and again on the eyes / freeze
for a, b, bpm in ((0, 18, 96), (47, 52, 120), (59, 63, 70)):
    x = a
    while x < b:
        put(fx, x, heart(), .8); put(fx, x + .22, heart(), .5); x += 60 / bpm

# dribble touches: (from, to, period)
for a, b, P in ((0, 3.5, .5), (7, 10.5, .5), (18, 21.5, .45), (23.4, 25, .4), (25, 28.5, .5), (32.6, 35, .5),
                (35, 36.4, .7), (39, 43, .5)):
    x = math.ceil(a / P) * P
    while x < b:
        put(fx, x, touch(), .5); x += P
put(fx, 20.0, whoosh(.3), .8)                # the cut
put(fx, 22.5, skid(), 1.0)                   # Dante skids, too far
put(fx, 22.95, touch(), .6)                  # STOP: sole on the ball
put(fx, 23.4, whoosh(.25), .6)               # START
put(fx, 28.5, boom(), 1.0); put(fx, 28.55, stamp(), .8)   # EGO — ACTIVATED
put(fx, 31.0, whoosh(.2), .5)
put(fx, 36.4, whoosh(.3), .4)
put(fx, 48.0, touch(), .9)                   # one touch to set it
put(fx, 53.6, kick(), 1.0)                   # the strike
put(fx, 53.62, whoosh(.6), .9)
put(fx, 55.0, whoosh(1.6), .6)               # slow-motion flight
put(fx, 59.0, stamp(), .6)                   # freeze
put(fx, 63.0, boom(), 1.2)                   # black screen: the impact we don't see
for i in range(2):
    put(fx, 66.2 + i * .15, ping(660 + 220 * i), 1.0)
put(fx, 71.9, ping(1320), .8)                # follow tap

# ---------------------------------------------------------------- music: low A-minor pad + pulse; intensifies at 28.5, silent at the freeze
chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7), (164.8, 207.7, 246.9)]   # Am F G E
bar = 60 / 96 * 4
x = 0.0
k = 0
while x < 59.0:
    for f in chords[k % 4]:
        n = int(bar * SR)
        tt = np.arange(n) / SR
        pad = (np.sin(2 * math.pi * f * tt) + .3 * np.sin(2 * math.pi * f * 2.001 * tt)) * np.minimum(1, tt / .4) * np.minimum(1, (bar - tt) / .4)
        put(mu, x, pad.astype(np.float32), .05)
    beats = 8 if x >= 28.5 else 4                        # pulse doubles once the ego is 'activated'
    for j in range(beats):
        put(mu, x + j * bar / beats, tone(chords[k % 4][0] / 4, .25, .1), .35 if x >= 28.5 else .2)
    x += bar; k += 1
tm = np.arange(N) / SR
mu *= np.interp(tm, [0, 1, 10, 14, 18, 28.5, 52, 53.6, 58.5, 59, 66, 73], [.6, .8, .5, .5, .8, 1, 1, .7, .6, 0, 0, 0]).astype(np.float32)
# vote / outro: soft pad only
for j, f in enumerate((220, 261.6, 329.6)):
    n = int(7 * SR); tt = np.arange(n) / SR
    put(mu, 66.0, (np.sin(2 * math.pi * f * tt) * np.minimum(1, tt / .8) * np.minimum(1, (7 - tt) / 1.0)).astype(np.float32), .04)

if __name__ == "__main__":
    out = sys.argv[1]
    np.save(out.replace(".wav", "_fx.npy"), fx); np.save(out.replace(".wav", "_mu.npy"), mu)
    mix = fx * .8 + mu * .6
    mix /= max(1e-6, np.abs(mix).max() / .9)
    st = np.stack([mix, mix], 1)
    import wave
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print("ok", len(mix) / SR)
