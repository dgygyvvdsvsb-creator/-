"""EP10 sound effects (no music): stadium bed, hits, whooshes, glitches, sirens, heartbeat, net, post, rain."""
import numpy as np, wave, sys
import ep10 as E
sr = 44100; N = int((E.TOTAL + 0.1) * sr); out = np.zeros(N, np.float32); rng = np.random.default_rng(10)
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
def post(t):
    add(t, tone(1250, .6, .25), .25); add(t, tone(1870, .5, .18), .15); add(t, tone(2600, .3, .1), .1); thud(t, .6)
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
    add(t, tone(880, .15) + tone(1320, .15), .2)
def slide(t, d=.5):
    n = int(d * sr); add(t, lp(noise(d), 4) * np.linspace(1, 0, n), .22)

# stadium bed under the match parts
W = E.warp
bed(0, W(3.5), 0.05); bed(W(12), W(27.5), 0.05); bed(W(35), W(52), 0.05)
# ---- hook (a hit on every cut)
thud(0, 1.8); whoosh(0.02, 1.2); add(0, lp(noise(.3), 2) * env(int(.3 * sr), .001, .08), .4)
for t in (0.6, 0.72, 0.84, 0.96):
    tick(W(t))
kick(ST['s_h3'] + .15, 1.2); whoosh(ST['s_h3'] + .2, 1.4)
glitch(ST['s_h4'], .3, 1.4)
siren(ST['s_h5'], .5, 1.5)
whoosh(ST['s_h6']); whoosh(ST['s_h6b']); beat(ST['s_h7'], 1.2)
# ---- vote / rule / ranking
add(ST["s_vote"] + .75, lp(noise(.08), 3) * env(int(.08 * sr), .001, .03), .4); ping(ST["s_vote"] + .8)
glitch(ST["s_rule"], .35); glitch(ST["s_rule"] + 1.6, .2)
for k in range(8):
    tick(ST["s_rank300"] + k * 0.15, 0.8)
siren(ST["s_rank300"] + 1.4, .6)
# ---- shoulder to shoulder, stare
for k in range(3):
    step(ST["s_line"] + 0.3 + k * 0.63, 1.4)
for k in range(2):
    beat(ST["s_stare"] + 0.2 + k * 0.77)
# ---- kick-off, cross, volley, collision, goal
whistle(ST["s_kickoff"] + .05, .6); whoosh(ST["s_kickoff"] + .3, 1.2)
for k in range(8):
    step(ST["s_kickoff"] + .3 + k * .2, .6)
whoosh(ST["s_einar"] + .3, 1.5)
kick(ST["s_volley"] + .75, 1.3); roar(ST["s_volley"] + .8, 1.0, .6)
whoosh(ST["s_crash"] + .1, 1.2); thud(ST["s_crash"] + .45, 2.2); add(ST["s_crash"] + .45, lp(noise(.3), 2) * env(int(.3 * sr), .001, .08), .5)
net(ST["s_net"] + .3); roar(ST["s_net"] + .35, 1.4, 1.2)
# ---- low point
for k in range(3):
    add(ST["s_cry"] + .3 + k * .35, tone(300 - 20 * k, .25, .15), .05)
kick(ST["s_leo_alone"] + .3); add(ST["s_salas"] + .6, lp(noise(.1), 3) * env(int(.1 * sr), .001, .03), .5)
# ---- choose one keeper
glitch(ST["s_choose"], .3, 1.5); siren(ST["s_choose"] + .1, 2.2, 1.3)
for k in range(3):
    beat(ST["s_ots"] + .3 + k * .8, .8)
whoosh(ST["s_gloves"] + .5); thud(ST["s_gloves"] + 1.05, .7); thud(ST["s_gloves"] + 1.2, .4)
# ---- the cannon + the save
for k in range(3):
    step(ST["s_cannon"] + .1 + k * .15, 1)
kick(ST["s_cannon"] + .55, 2.0); whoosh(ST["s_cannon"] + .6, 2.0)
whoosh(ST["s_fly"] + .1, 1.8)
add(ST["s_tip"] + .3, lp(noise(.05), 2) * env(int(.05 * sr), .001, .02), .5)
post(ST["s_front"] + .55); roar(ST["s_front"] + .6, 1.8, 1.5)
thud(ST["s_land"] + .18, 1.2)
for k in range(5):
    tick(ST["s_rankup"] + k * .1)
ping(ST["s_rankup"] + .6)
whoosh(ST["s_throw"] + .2, 1.5); kick(ST["s_goal11"] + .25, 1.2); net(ST["s_goal11"] + .6); roar(ST["s_goal11"] + .6, 1.6, 1.4)
# ---- last ten seconds
for k in range(3):
    tick(ST["s_clock"] + k * 0.5, 1.5); beat(ST["s_clock"] + k * 0.5 + .05, .6)
for k in range(6):
    step(ST["s_1v1"] + k * .25, .9)
slide(ST["s_twist"] + .1, .7); thud(ST["s_twist"] + .8, 1.2)
whistle(ST["s_hands"] + .05, .9); roar(ST["s_hands"] + .2, 1.2, .8)
# ---- penalty: silence, rain, heartbeat
bed(ST["s_penalty"], ST["s_bench"] + 2, 0.035, 4)
for k in range(4):
    beat(ST["s_penalty"] + .3 + k * .83, 1.1)
glitch(ST["s_rule2"], .3); glitch(ST["s_rule2"] + 1.6, .2)
for k in range(3):
    beat(ST["s_bench"] + .2 + k * .7, .7)
# ---- choice + outro
whoosh(ST["s_cards"] + .1); whoosh(ST["s_cards"] + .3)
for k in range(7):
    add(ST["s_cards"] + 1.2 + k * 0.17, lp(noise(.02), 2) * env(int(.02 * sr), .001, .008), .2)
add(ST["s_outro"] + 1.6, lp(noise(.03), 2) * env(int(.03 * sr), .001, .01), .4); ping(ST["s_outro"] + 1.62)
for s_ in E.STARTS[1:]:
    whoosh(s_, 0.45)
out[-int(.4 * sr):] *= np.linspace(1, 0, int(.4 * sr)); out /= max(1, np.abs(out).max() / 0.9)
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("sfx ok")
