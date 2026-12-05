"""EP15 sound: effects + a low original music bed (synthesised here, nothing licensed). python3 sfx15.py OUT.wav"""
import sys, wave
import numpy as np
import ep15v3  # noqa: F401
import ep15v2 as B

sr = 44100
N = int((B.TOTAL + .2) * sr)
fx = np.zeros(N, np.float32); mu = np.zeros(N, np.float32)
rng = np.random.default_rng(15)
ST = {fn.__name__: s for s, _, fn in B.SCENES}


def add(buf, t, sig, g=1.0):
    i = int(t * sr)
    if 0 <= i < N:
        n = min(len(sig), N - i); buf[i:i + n] += g * sig[:n]


lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
noise = lambda d: rng.standard_normal(int(d * sr)).astype(np.float32)
xs = lambda d: np.arange(int(d * sr)) / sr


def env(n, a=.005, r=.2):
    t = np.arange(n) / sr; return np.minimum(1, t / a) * np.exp(-t / r)


def tone(f, d, r=.08):
    x = xs(d); return np.sin(2 * np.pi * f * x) * env(len(x), .003, r)


def kick(t, g=1):          # boot on ball
    x = xs(.25)
    add(fx, t, np.sin(2 * np.pi * (150 * np.exp(-x * 18) + 60) * x) * np.exp(-x * 14) + .3 * noise(.25) * np.exp(-x * 60), .55 * g)


def thud(t, g=1):
    x = xs(.4); add(fx, t, np.sin(2 * np.pi * (90 * np.exp(-x * 5)) * x) * np.exp(-x * 9), .6 * g)


def whoosh(t, g=1, d=.3):
    n = int(d * sr); add(fx, t - .08, lp(noise(d), 10) * np.sin(np.linspace(0, np.pi, n)) ** 2, .2 * g)


def roar(t, d=1.6, g=1):
    n = int(d * sr); add(fx, t, lp(noise(d), 30) * np.sin(np.linspace(0, np.pi, n)) ** .7, .35 * g)


def whistle(t, d=.5):
    x = xs(d)
    add(fx, t, np.sin(2 * np.pi * (2700 + 60 * np.sin(2 * np.pi * 30 * x)) * x) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .05), .12)


def net(t):
    add(fx, t, lp(noise(.6), 3) * env(int(.6 * sr), .02, .18), .25)


def slap(t, g=1):          # glove save
    add(fx, t, lp(noise(.08), 3) * env(int(.08 * sr), .001, .03), .5 * g)


def clang(t):              # post
    for f, a in ((520, .25), (1310, .15), (2090, .08)):
        add(fx, t, tone(f, 1.0, .35), a)
    kick(t, .6)


def slide(t, d=.55):       # studs on wet grass
    n = int(d * sr); add(fx, t, lp(noise(d), 4) * np.linspace(1, .2, n), .22)


def step(t, g=1):
    add(fx, t, lp(noise(.06), 6) * env(int(.06 * sr), .002, .02), .3 * g)


def steps(t0, n, dt=.28, g=.8):
    for k in range(n): step(t0 + k * dt, g)


def ping(t):
    add(fx, t, tone(880, .15), .2); add(fx, t, tone(1320, .15), .2)


def tick(t, g=1):
    add(fx, t, tone(2000, .05, .015), .15 * g)


def heart(t, g=1):
    thud(t, .5 * g); thud(t + .16, .32 * g)


# crowd bed under the match, quiet on the blue cards
def bed(t0, t1, g, k=40):
    n = int((t1 - t0) * sr); s = lp(noise(t1 - t0), k)[:n]
    f = np.minimum(1, np.minimum(np.arange(n) / (.3 * sr), (n - np.arange(n)) / (.3 * sr))); add(fx, t0, s * f, g)


bed(0, ST["s03_score"], .03); bed(ST["s06_gloves"], ST["s18_vote"], .03)
# 1-2 first half: the long pass, Leo kills it and chips Kai
thud(0, 1.6); whoosh(.25, 1.2, .5); roar(.4, 2.0, .5)
thud(ST["s02_goal"] + .6, .8); kick(ST["s02_goal"] + 1.6); net(ST["s02_goal"] + 2.3); roar(ST["s02_goal"] + 2.3, 2.2, 1.1)
ping(ST["s03_score"] + .2)
whistle(ST["s04_swap"] + .1, .6); whistle(ST["s04_swap"] + .8, .9)
for k in range(2): whoosh(ST["s04_swap"] + 1.6 + k * 1.2, 1.0)
thud(ST["s05_rule"] + .3, 1.4); heart(ST["s05_rule"] + 1.6, .8); heart(ST["s05_rule"] + 2.6, .8)
slap(ST["s06_gloves"] + .6, .5); slap(ST["s06_gloves"] + 1.8, .7); whistle(ST["s06_gloves"] + 2.6, .4)
# second half chances
s = ST["s07_52"]; steps(s, 7); kick(s + 1.9); slap(s + 2.5); roar(s + 2.5, 1.4, .7)
s = ST["s08_58"]; steps(s, 6); kick(s + 1.6); slap(s + 2.1); roar(s + 2.1, 1.4, .7)
s = ST["s09_66"]; steps(s, 8, .27); slide(s + 2.2); thud(s + 2.8, 1.2); kick(s + 2.8, .7); roar(s + 3.0, 1.8, .8)
s = ST["s10_73"]; steps(s, 7); kick(s + 2.0); slap(s + 2.2, 1.2); roar(s + 2.3, 1.4, .8)
s = ST["s11_81"]; kick(s + .9, .8); whoosh(s + 1.2, .8, .6); slap(s + 1.9); roar(s + 2.0, 1.6, .9)
s = ST["s12_87"]; kick(s + .7, 1.1); clang(s + 1.25); roar(s + 1.3, 1.6, 1.0)
s = ST["s13_89"]; thud(s + .1, 1.2); [tick(s + .5 + k * .5) for k in range(5)]
s = ST["s14_win"]; steps(s, 4); kick(s + 1.1, .9); thud(s + 1.1, .8); roar(s + 1.3, 1.5, .8)
s = ST["s15_two_v_one"]; steps(s, 13, .3); whoosh(s + .1); roar(s + .5, 3.0, .5)
for k in range(8): heart(ST["s16_front"] + .2 + k * .55, .7 + .05 * k)
for k in range(7): heart(ST["s17_choice"] + .1 + k * .5, 1.0)
s = ST["s18_vote"]; whoosh(s); [tick(s + .2 + k * .12, .7) for k in range(18)]
ping(ST["s_outro"] + .3); slap(ST["s_outro"] + 1.0, .6)
for sc in ("s02_goal", "s04_swap", "s05_rule", "s06_gloves", "s07_52", "s08_58", "s09_66", "s10_73", "s11_81",
           "s12_87", "s13_89", "s14_win", "s15_two_v_one", "s16_front", "s17_choice", "s18_vote", "s_outro"):
    whoosh(ST[sc], .6)

# ---- music: low, original. A minor drone + soft pulse; tension rises after the swap, stops dead for the choice
bpm = 96; beat_ = 60 / bpm
roots = [55.0, 55.0, 43.65, 49.0]          # A1 A1 F1 G1


def pad(t0, d, f, g):
    x = xs(d)
    w = sum(np.sin(2 * np.pi * f * m * x + m) / m for m in (1, 2, 3, 4)) + .5 * np.sin(2 * np.pi * f * 1.5 * x)
    a = np.minimum(1, np.minimum(x / .25, (d - x) / .3))
    add(mu, t0, w * a, g)


def pulse(t, f, g):
    x = xs(.35); add(mu, t, np.sin(2 * np.pi * f * x) * np.exp(-x * 9) * np.minimum(1, x / .004), g)


bar = 4 * beat_
t = 0.0; i = 0
while t < ST["s_outro"]:
    sec = t >= ST["s07_52"]
    hold = ST["s16_front"] <= t < ST["s18_vote"]           # the decision: drone only, the heart carries it
    pad(t, bar + .3, roots[i % 4], .05 if not sec else .06)
    if not hold:
        for b in range(4):
            pulse(t + b * beat_, roots[i % 4] * 2, .10 if sec else .07)
            if sec:
                pulse(t + b * beat_ + beat_ / 2, roots[i % 4] * 4, .03)
    t += bar; i += 1
pad(ST["s_outro"], B.TOTAL - ST["s_outro"], 55.0, .05)

np.save(sys.argv[1].replace(".wav", "_fx.npy"), fx); np.save(sys.argv[1].replace(".wav", "_mu.npy"), lp(mu, 6))
mix = fx + .55 * lp(mu, 6)
mix /= max(1e-6, np.abs(mix).max()) / .89
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print("ok", sys.argv[1], round(N / sr, 2))
