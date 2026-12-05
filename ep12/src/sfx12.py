"""EP11 sound effects (no music)."""
import numpy as np, wave, sys
import ep12 as E
sr = 44100; N = int((E.TOTAL + 0.1) * sr); out = np.zeros(N, np.float32); rng = np.random.default_rng(12)
ST = {fn.__name__: s for s, _, fn in E.SCENES}
W = E.warp
def add(t, sig, g=1.0):
    i = int(t * sr)
    if 0 <= i < N:
        n = min(len(sig), N - i); out[i:i + n] += g * sig[:n]
lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
noise = lambda d: rng.standard_normal(int(d * sr)).astype(np.float32)
def env(n, a=.005, r=.2):
    t = np.arange(n) / sr; return np.minimum(1, t / a) * np.exp(-t / r)
def tone(f, d, r=.08):
    x = np.arange(int(d * sr)) / sr; return np.sin(2 * np.pi * f * x) * env(len(x), .003, r)
def kick(t, g=1):
    x = np.arange(int(.25 * sr)) / sr
    add(t, np.sin(2 * np.pi * (150 * np.exp(-x * 18) + 60) * x) * np.exp(-x * 14) + .3 * noise(.25) * np.exp(-x * 60), .55 * g)
def thud(t, g=1):
    x = np.arange(int(.4 * sr)) / sr; add(t, np.sin(2 * np.pi * (90 * np.exp(-x * 5)) * x) * np.exp(-x * 9), .6 * g)
def whoosh(t, g=1):
    n = int(.3 * sr); add(t - .08, lp(noise(.3), 10) * np.sin(np.linspace(0, np.pi, n)) ** 2, .2 * g)
def roar(t, d=1.6, g=1):
    n = int(d * sr); add(t, lp(noise(d), 30) * np.sin(np.linspace(0, np.pi, n)) ** 0.7, .35 * g)
def bed(t0, t1, g, k=40):
    n = int((t1 - t0) * sr); s = lp(noise(t1 - t0), k)[:n]
    f = np.minimum(1, np.minimum(np.arange(n) / (.3 * sr), (n - np.arange(n)) / (.3 * sr))); add(t0, s * f, g)
def whistle(t, d=.5):
    x = np.arange(int(d * sr)) / sr
    add(t, np.sin(2 * np.pi * (2700 + 60 * np.sin(2 * np.pi * 30 * x)) * x) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .05), .12)
def glitch(t, d=.25, g=1):
    x = noise(d) * (np.sign(np.sin(2 * np.pi * 37 * np.arange(int(d * sr)) / sr)) * .5 + .5); add(t, lp(x, 2), .18 * g)
def siren(t, d=1.0, g=1):
    x = np.arange(int(d * sr)) / sr; f = 700 + 250 * (np.sin(2 * np.pi * 2.5 * x) > 0)
    add(t, np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * .5 * np.minimum(1, (d - x) / .1), .06 * g)
def beat(t, g=1):
    thud(t, .55 * g); thud(t + .16, .35 * g)
def tick(t, g=1):
    add(t, tone(2000, .05, .015), .15 * g)
def step(t, g=1):
    add(t, lp(noise(.06), 6) * env(int(.06 * sr), .002, .02), .3 * g)
def ping(t):
    add(t, tone(880, .15), .2); add(t, tone(1320, .15), .2)
def slap(t, g=1):
    add(t, lp(noise(.08), 3) * env(int(.08 * sr), .001, .03), .5 * g)

bed(0, E.TOTAL, 0.035, 4)                                   # rain the whole night
bed(ST["s_cruz"], ST["s_rule"] + 4, 0.03, 40)
thud(0, 1.8); glitch(0.55, .3, 1.4); siren(1.0, .5, 1.2); whoosh(1.5, 2); slap(2.2, 1.4)
for k in range(4): step(ST["s_gate"] + k * .3, .6)
for k in range(2): thud(ST["s_name"] + 1.3 + k * .35, .4)
glitch(ST["s_midnight"], .35); siren(ST["s_midnight"] + .8, 1.2)
whoosh(ST["s_vs"]); whoosh(ST["s_vs"] + .3); thud(ST["s_vs"] + .6, 1.2)
for k in range(5): tick(ST["s_ratings"] + k * .18)
thud(ST["s_ratings"] + 1.0, .9)
for k in range(3): beat(ST["s_vip"] + .3 + k * .7, .8)
whistle(ST["s_cruz"] + .05, .6)
for k in range(8): step(ST["s_cruz"] + .2 + k * .2, .6)
kick(ST["s_volley"] + .45, 1.6); whoosh(ST["s_volley"] + .5, 1.6)
whoosh(ST["s_tip"] + .1, 1.5); add(ST["s_tip"] + .75, tone(1250, .6, .25), .25); thud(ST["s_tip"] + .75, .6)
thud(ST["s_grass"] + .25, 2.0); add(ST["s_grass"] + .25, lp(noise(.5), 2) * env(int(.5 * sr), .001, .15), .4)
add(ST["s_cracked"] + .8, lp(noise(.15), 2) * env(int(.15 * sr), .001, .05), .5)
for k in range(3): beat(ST["s_ghost"] + .2 + k * .8, .5)
add(ST["s_memory"], tone(220, 4.0, 3.0), .03)
for k in range(3): beat(ST["s_rise"] + .2 + k * .7, .8)
for k in range(5): beat(ST["s_vow"] + .2 + k * .8, 1.1)
slap(ST["s_ignite"] + .45, 1.8); thud(ST["s_ignite"] + .45, 1.5)
x_ = np.arange(int(1.2 * sr)) / sr
add(ST["s_ignite"] + .5, np.sin(2 * np.pi * (200 + 500 * x_) * x_) * np.exp(-x_ * 2), .12)
whoosh(ST["s_foresee"] + .1, 1.2)
for k in range(3):
    t3 = ST["s_saves"] + (k + .6) * (E.SCENES[[f.__name__ for _, _, f in E.SCENES].index("s_saves")][1] / 3)
    kick(t3 - .35, .9); slap(t3, 1.4); whoosh(t3 - .2, 1.2)
for k in range(6): tick(ST["s_climb"] + k * .2)
ping(ST["s_climb"] + 1.2)
for k in range(6): tick(ST["s_rule"] + k * .5, 1.2)
thud(ST["s_rule"] + 1.6, 1.4); siren(ST["s_rule"] + 1.6, 1.4)
for k in range(3): beat(ST["s_corner"] + .2 + k * .6, 1.0)
for k in range(8): step(ST["s_runup"] + k * .3, .9)
for k in range(4): beat(ST["s_leo"] + .3 + k * .8, 1.1)
whoosh(ST["s_cards"] + .1); whoosh(ST["s_cards"] + .3)
for k in range(10): add(ST["s_cards"] + 1.0 + k * .14, lp(noise(.02), 2) * env(int(.02 * sr), .001, .008), .2)
slap(ST["s_outro"] + 1.3, .6); ping(ST["s_outro"] + 1.32)
for s_ in E.STARTS[1:]: whoosh(s_, 0.45)
out[-int(.4 * sr):] *= np.linspace(1, 0, int(.4 * sr)); out /= max(1, np.abs(out).max() / 0.9)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("sfx ok")
