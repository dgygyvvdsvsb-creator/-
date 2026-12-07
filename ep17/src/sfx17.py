"""EP17 sound: synthesised SFX + a low original pad (D minor), written fresh for this episode.
python3 sfx17.py OUT.wav  -> also writes OUT_fx.npy / OUT_mu.npy stems (for ducking under the voice later)"""
import sys, math, wave
import numpy as np
import ep17 as E

SR = 48000
N = int(E.TOTAL * SR) + SR
rng = np.random.default_rng(17)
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
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += k * (x[i] - s); y[i] = s
    return y


def tone(f, d, r=.2, a=.004):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * math.pi * f * t) * env(len(t), a, r)).astype(np.float32)


def noise(d, r=.1, k=.3, a=.002):
    n = int(d * SR)
    return (lp(rng.normal(0, 1, n).astype(np.float32), k) * env(n, a, r)).astype(np.float32)


def mx(*parts):
    out = np.zeros(max(len(p) for p in parts), np.float32)
    for p in parts:
        out[:len(p)] += p
    return out


def touch():
    return mx(.5 * noise(.08, .03, .5), tone(140, .12, .05) * .6)


def kick():
    return mx(1.1 * noise(.16, .05, .6), tone(85, .3, .1), tone(58, .35, .18) * .7)


def whoosh(d=.35):
    n = int(d * SR)
    return (lp(rng.normal(0, 1, n).astype(np.float32), .15) * np.sin(np.linspace(0, math.pi, n)) ** 2 * .7).astype(np.float32)


def heart():
    return mx(tone(48, .18, .07) * 1.2, tone(60, .12, .05) * .6)


def boom():
    t = np.arange(int(1.2 * SR)) / SR
    f = 70 * np.exp(-t * 2.5) + 38
    return mx((np.sin(2 * math.pi * np.cumsum(f) / SR) * env(len(t), .003, .45) * 1.5).astype(np.float32), noise(.2, .05, .4) * .5)


def stamp():
    return mx(noise(.12, .04, .5) * .9, tone(220, .15, .06) * .4)


def ping(f=880):
    return mx(tone(f, .3, .12) * .4, tone(f * 2, .2, .06) * .15)


def whistle(d=.45):
    """referee's pea whistle: ~2.9 kHz with a fast warble"""
    t = np.arange(int(d * SR)) / SR
    f = 2900 + 120 * np.sin(2 * math.pi * 28 * t)
    w = np.sin(2 * math.pi * np.cumsum(f) / SR) * (.75 + .25 * np.sin(2 * math.pi * 28 * t))
    e = np.minimum(1, t / .015) * np.minimum(1, (d - t) / .04)
    return mx((w * e * .35).astype(np.float32), noise(d, d, .9) * .05)


def flagflap():
    return whoosh(.22) * .8


def catch():
    return mx(noise(.1, .03, .35) * 1.1, tone(110, .15, .05) * .5)


def crowd(d):
    return lp(rng.normal(0, 1, int(d * SR)).astype(np.float32), .06)


# ---------------------------------------------------------------- crowd bed: tense, swells at the pass, groans at the flag, hushed at VAR
bed = crowd(E.TOTAL + 1)
t = np.arange(len(bed)) / SR
lvl = np.interp(t, [0, 3, 7, 11, 16, 21.0, 21.8, 22.6, 23.3, 25, 29, 35, 36.4, 38.2, 39.3, 39.8, 40.5, 42, 46, 99],
                   [.25, .45, .5, .4, .45, .6, .9, .95, .55, .15, .35, .45, .8, .8, .95, .5, .7, .3, 0, 0])
fx[:len(bed)] += (bed[:N] * lvl[:N] * .5).astype(np.float32)
put(fx, 22.75, crowd(1.4) * np.linspace(1, 0, int(1.4 * SR)) ** 1.5, .9)          # groan at the flag
put(fx, 39.85, crowd(1.6) * np.linspace(1, 0, int(1.6 * SR)) ** 1.2, .8)           # groan: Dante holds it

for a, b, bpm in ((0, 3, 80), (16, 21, 112), (25, 29, 70), (47.5, 49.4, 66)):
    x = a
    while x < b:
        put(fx, x, heart(), .7); put(fx, x + .22, heart(), .45); x += 60 / bpm

put(fx, 0.2, stamp(), .7)                                         # YOU CHOSE TRUST
put(fx, 3.25, catch(), .8); put(fx, 3.0, whoosh(.5), .6)         # fingertip
for tt in (4.75, 5.6, 6.4):
    put(fx, tt, touch(), .35)                                     # rebound bounces / YOU controls it
for a, b, P in ((7, 11, .55), (13.4, 16, .6), (16, 18, .55), (19.0, 21.2, .55)):
    x = math.ceil(a / P) * P
    while x < b:
        put(fx, x, touch(), .45); x += P
put(fx, 18.0, boom(), .5); put(fx, 18.0, whoosh(.6), .5)          # flash: NOT THIS TIME
put(fx, 21.72, kick(), 1.0)                                      # contact (slow-mo)
put(fx, 21.4, whoosh(.9), .4)
put(fx, 22.75, flagflap(), 1.0)                                  # flag up
put(fx, 23.45, whistle(.55), 1.0)                                # whistle
put(fx, 24.25, whistle(.3), .8)                                  # arm up
put(fx, 25.2, ping(1320), .5); put(fx, 25.45, ping(1320), .5)    # VAR beeps
put(fx, 27.2, stamp(), 1.0); put(fx, 27.2, boom(), .6)           # OFFSIDE
put(fx, 30.35, catch(), .7)                                      # Dante picks the ball up at Leo's feet
put(fx, 34.3, touch(), .5)                                       # Dante puts it down on the offence spot
put(fx, 34.75, kick(), .6)                                       # free kick, short to Kai
put(fx, 34.8, whoosh(.5), .35)                                   # YOU presses
put(fx, 35.3, touch(), .7)                                       # Kai's first touch
put(fx, 35.45, kick(), 1.0); put(fx, 35.45, stamp(), .5)         # YOU pokes it away
put(fx, 35.5, crowd(1.2) * np.linspace(1, 0, int(1.2 * SR)), .9)  # the crowd jumps
put(fx, 36.35, touch(), .8)                                      # YOU controls the loose ball
put(fx, 38.2, kick(), .7)                                        # YOU waits, Leo level: the pass
put(fx, 39.3, kick(), 1.0); put(fx, 39.32, whoosh(.45), .7)      # Leo's shot
put(fx, 39.8, catch(), 1.2)                                      # Dante holds it
put(fx, 40.5, whistle(.35), 1.0); put(fx, 40.9, whistle(.35), 1.0); put(fx, 41.3, whistle(.9), 1.0)   # full time
put(fx, 40.6, boom(), .6)                                        # YOU AND LEO LOSE
for k in range(9):
    put(fx, 42.6 + k * .13, tone(1500 - 60 * k, .05, .02), .35)  # YOU drops 99 -> 108
put(fx, 43.85, ping(440), .8)
for k in range(6):
    put(fx, 43.8 + k * .2, tone(1400 - 60 * k, .05, .02), .35)   # Leo drops 40 -> 46
put(fx, 45.05, ping(415), .8)
put(fx, 49.45, touch(), 1.0); put(fx, 49.45, ping(990), .6)      # fist bump
put(fx, 51.05, whoosh(.5), .6)                                   # silhouettes slide in
put(fx, 51.75, boom(), .8); put(fx, 51.75, stamp(), .6)          # NEXT: 4 VS 4
put(fx, 52.4, ping(1320), .5)
put(fx, 55.0, boom(), .7)                                        # outro
put(fx, 55.9, ping(1320), .7)                                    # follow tap

# ---------------------------------------------------------------- music: D-minor pad + soft pulse; builds to the pass, cuts out in the slow-mo, sad after the loss
chords = [(146.8, 174.6, 220), (116.5, 146.8, 174.6), (130.8, 164.8, 196), (110, 138.6, 164.8)]   # Dm Bb C A
bar = 60 / 90 * 4
x = 0.0
k = 0
while x < 57.0:
    for f in chords[k % 4]:
        n = int(bar * SR)
        tt = np.arange(n) / SR
        pad = (np.sin(2 * math.pi * f * tt) + .3 * np.sin(2 * math.pi * f * 2.002 * tt)) * np.minimum(1, tt / .4) * np.minimum(1, (bar - tt) / .4)
        put(mu, x, pad.astype(np.float32), .05)
    beats = 8 if 11 <= x < 21 else 4
    for j in range(beats):
        put(mu, x + j * bar / beats, tone(chords[k % 4][0] / 2, .25, .1), .3 if 11 <= x < 21 else .18)
    x += bar; k += 1
tm = np.arange(N) / SR
mu *= np.interp(tm, [0, 3, 11, 20.8, 21.3, 29, 30, 42, 44, 51, 55, 56.6, 60, 73],
                    [.5, .8, .9, 1, 0, 0, .6, .6, .7, .7, .5, 0, 0, 0]).astype(np.float32)

if __name__ == "__main__":
    out = sys.argv[1]
    np.save(out.replace(".wav", "_fx.npy"), fx); np.save(out.replace(".wav", "_mu.npy"), mu)
    mix = fx * .8 + mu * .6
    mix /= max(1e-6, np.abs(mix).max() / .9)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
    print("ok", len(mix) / SR)
