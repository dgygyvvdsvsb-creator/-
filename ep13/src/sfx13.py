"""EP11 sound effects (no music)."""
import numpy as np, wave, sys
import ep13 as E
sr = 44100; N = int((E.TOTAL + 0.1) * sr); out = np.zeros(N, np.float32); rng = np.random.default_rng(13)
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
def net(t):
    add(t, lp(noise(.6), 3) * env(int(.6 * sr), .02, .18), .25)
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

bed(0, E.TOTAL, 0.035, 4)
bed(0, ST["a_outro"], 0.03, 40)
thud(0, 1.8); whoosh(.5); whoosh(1.0); whoosh(1.5)
for k in range(6): step(ST["S_q02"] + k * .3, .7)
for k in range(3): beat(ST["S_d03"] + .3 + k * .7, .8)
add(ST["S_c04"] + .2, lp(noise(1.2), 20)[:int(1.2 * sr)] * .5, .3)
for k in range(4): step(ST["a_corner_setup"] + .3 + k * .4, .7)
kick(ST["a_corner_kick"] + .15, 1.2); whoosh(ST["a_corner_kick"] + .2, 1.2)

for k in range(3): beat(ST["a_eyes"] + .3 + k * .8, 1.0)
whoosh(ST["a_jump"] + .2, 1.5)
whoosh(ST["a_bicycle"] + .2, 1.0)
kick(ST["a_goal"] + .05, 2.0); net(ST["a_goal"] + .6); thud(ST["a_goal"] + .6, 1.6); roar(ST["a_goal"] + .6, 2.0, 1.6)
for k in range(5): tick(ST["a_back"] + k * .5, 1.2)
for k in range(10): step(ST["a_cruz"] + k * .3, .8)
for k in range(8): step(ST["S_c14"] + k * .25, 1.0)
add(ST["a_slide"] + .1, lp(noise(1.0), 4) * np.linspace(1, 0, int(1.0 * sr)), .25); thud(ST["a_slide"] + 1.4, 1.6)
thud(ST["S_c16"] + .2, 2.0); slap(ST["S_c16"] + .2, 1.4)
whistle(ST["S_c17"] + .1, 1.0); roar(ST["S_c17"] + .2, 1.6, .9)
ping(ST["S_c18"] + .3)
for k in range(3): beat(ST["S_d19"] + .2 + k * .6, .7)
glitch(ST["a_mask"], .35); siren(ST["a_mask"] + .2, 1.6)
ping(ST["a_doctor"] + .3)
for k in range(4): tick(ST["a_points"] + .6 + k * .3)
for k in range(6): step(ST["S_c23"] + k * .4, .6)
whoosh(ST["a_vote"] + .1); whoosh(ST["a_vote"] + .3)
for k in range(10): add(ST["a_vote"] + .5 + k * .14, lp(noise(.02), 2) * env(int(.02 * sr), .001, .008), .2)
slap(ST["a_outro"] + 1.3, .6); ping(ST["a_outro"] + 1.32)
for s_ in E.STARTS[1:]: whoosh(s_, 0.45)
out[-int(.4 * sr):] *= np.linspace(1, 0, int(.4 * sr)); out /= max(1, np.abs(out).max() / 0.9)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("sfx ok")
