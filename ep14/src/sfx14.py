"""EP14 sound effects (no music)."""
import numpy as np, wave, sys
import ep14 as E
sr = 44100; N = int((E.TOTAL + 0.1) * sr); out = np.zeros(N, np.float32); rng = np.random.default_rng(13)
ST = {fn.__name__: s for s, _, fn in E.SCENES}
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
bed(0, ST["s_outro"], 0.03, 40)
thud(0, 1.8); whoosh(.3)
for k in range(9): step(.2 + k * .28, .8)
for k in range(8): step(ST["s02_doctor"] + k * .3, .7)
for k in range(3): beat(ST["s03_fix"] + .4 + k * .9, .7)
siren(ST["s03_fix"] + 2.0, 1.4, .7)
slap(ST["s04_leo"] + .5, .8)
for k in range(8): step(ST["s05_tunnel"] + k * .32, .9)
roar(ST["s05_tunnel"] + .3, 2.2, .6)
for k in range(2): ping(ST["s06_cards"] + .4 + k * 1.4)
glitch(ST["s07_vs"] + .1, .3); thud(ST["s07_vs"] + .2, 1.6)
whistle(ST["s08_rule"] + .2, .6)
for k in range(4): step(ST["s09_past_leo"] + k * .3, .9)
kick(ST["s10_save1"] + .5, 1.2); whoosh(ST["s10_save1"] + .6); slap(ST["s10_save1"] + 1.1, 1.3)
kick(ST["s11_goal"] + .3, 1.4); whoosh(ST["s11_goal"] + .5, 1.3); net(ST["s11_goal"] + 1.0); thud(ST["s11_goal"] + 1.2, 1.2)
whistle(ST["s12_ht"] + .1, 1.0)
slap(ST["s13_gloves"] + .8, .8); ping(ST["s13_gloves"] + 1.6)
for k in range(8): step(ST["s14_striker"] + k * .28, 1.0)
for k in range(3): beat(ST["s15_kai"] + .3 + k * .9, .9)
for k in range(5): tick(ST["s16_clock"] + k * .5, 1.2)
for k in range(3): beat(ST["s17_ots"] + .3 + k * .8, 1.0)
for k in range(10): step(ST["s18_leo_up"] + k * .3, .8)
whoosh(ST["s18_leo_up"] + 2.0, 1.2)
for k in range(3): tick(ST["s19_tactic"] + .5 + k * .9)
whoosh(ST["s20_vote"] + .1); whoosh(ST["s20_vote"] + .3)
for k in range(10): add(ST["s20_vote"] + .5 + k * .14, lp(noise(.02), 2) * env(int(.02 * sr), .001, .008), .2)
slap(ST["s_outro"] + 1.3, .6); ping(ST["s_outro"] + 1.32)
for s_, _, _ in E.SCENES[1:]: whoosh(s_, 0.45)
out[-int(.4 * sr):] *= np.linspace(1, 0, int(.4 * sr)); out /= max(1, np.abs(out).max() / 0.9)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("sfx ok")
