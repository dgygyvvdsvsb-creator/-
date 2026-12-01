"""EP11 sound effects (no music)."""
import numpy as np, wave, sys
import ep11 as E
sr = 44100; N = int((E.TOTAL + 0.1) * sr); out = np.zeros(N, np.float32); rng = np.random.default_rng(11)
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

# rain under the whole penalty/save block, crowd bed in the match
bed(0, ST["s_score"] + 1.0, 0.04, 4)
bed(ST["s_penalty"], ST["s_score"], 0.04, 40)
# hook
thud(0, 1.8); slap(0.02, 1.2); whoosh(0.5); slap(0.55); glitch(1.0, .3, 1.4); whoosh(1.5)
# bench / vote
for k in range(3): beat(ST["s_bench"] + .3 + k * .9, .6)
ping(ST["s_vote"] + .7)
# penalty
for k in range(4): step(ST["s_penalty"] + .1 + k * .22, .7)
for k in range(3): beat(ST["s_penalty"] + 1.2 + k * .7, 1.0)
whoosh(ST["s_profile"]); ping(ST["s_profile"] + .65)
for k in range(5): beat(ST["s_wait"] + .2 + k * .6, 1.0)
for k in range(3): beat(ST["s_eyes"] + .2 + k * .8, 1.2)
kick(ST["s_low"] + .5, 1.6); whoosh(ST["s_low"] + .6, 1.6)
x = np.arange(int(.9 * sr)) / sr; add(ST["s_low"] + .6, lp(noise(.9), 3)[:len(x)] * np.exp(-x * 2), .18)   # skid spray
whoosh(ST["s_drop"] + .1, 2.0); slap(ST["s_catch"], 2.0); thud(ST["s_catch"] + .05, 1.4)
add(ST["s_macro"] + .1, tone(220, 1.2, .8), .06)
whistle(ST["s_score"] + .6, .9); roar(ST["s_score"] + .7, 1.6, 1.2)
glitch(ST["s_rule"], .35); siren(ST["s_rule"] + .2, 1.6, 1.0)
add(ST["s_cross"] + .4, lp(noise(.4), 2) * np.linspace(1, 0, int(.4 * sr)), .15); thud(ST["s_cross"] + 1.0, 1.0)
for k in range(3): beat(ST["s_silent"] + .3 + k * .9, .5)
add(ST["s_locker"] + .6, lp(noise(.7), 2) * np.sin(np.linspace(0, np.pi, int(.7 * sr))), .12)   # zip
for k in range(6): step(ST["s_gate"] + k * .23, .6)
add(ST["s_gate"] + .2, tone(110, 2.0, 1.5), .05)                                                # engine idle
for k in range(8): step(ST["s_walk"] + k * .3, .8)
whoosh(ST["s_headband"] + .5); ping(ST["s_headband"] + 1.8)
for k in range(10): tick(ST["s_rankup"] + k * .15)
ping(ST["s_rankup"] + 1.6); roar(ST["s_rankup"] + 1.6, 1.0, .5)
bed(ST["s_night"], ST["s_cards"], 0.025, 4)
add(ST["s_whisper"] + .3, lp(noise(1.2), 2)[:int(1.2 * sr)] * .3, .2)
glitch(ST["s_desk"], .2); for_ = None
for k in range(3): beat(ST["s_photo"] + .3 + k * .8, 1.0)
whoosh(ST["s_face"], 2.0); thud(ST["s_face"] + .05, 1.6)
whoosh(ST["s_cards"] + .1); whoosh(ST["s_cards"] + .3)
for k in range(14): add(ST["s_cards"] + 1.0 + k * .14, lp(noise(.02), 2) * env(int(.02 * sr), .001, .008), .2)
slap(ST["s_outro"] + 1.6, .6); ping(ST["s_outro"] + 1.62)
for s_ in E.STARTS[1:]: whoosh(s_, 0.45)
out[-int(.4 * sr):] *= np.linspace(1, 0, int(.4 * sr)); out /= max(1, np.abs(out).max() / 0.9)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("sfx ok")
