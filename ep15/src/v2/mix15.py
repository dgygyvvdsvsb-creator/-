"""python3 mix15.py OUT.wav — George narration (vo/george_full.mp3, cut per line by word timings in vo/lines.json)
placed on its scene, effects under it, the music ducked under the voice. Needs ../../out/sfx15_fx.npy / _mu.npy (run sfx15.py)."""
import sys, json, subprocess, wave
import numpy as np
import ep15v3  # noqa: F401
import ep15v2 as B

sr = 44100
HERE = __file__.rsplit("/", 1)[0] or "."
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/vo/george_full.mp3", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                     capture_output=True).stdout
v = np.frombuffer(raw, np.float32).copy()
spans = json.load(open(f"{HERE}/vo/lines.json"))
starts = [l[0] for l in B.LINES] + [B.PLAN_END]
fx = np.load(f"{HERE}/../../out/sfx15_fx.npy"); mu = np.load(f"{HERE}/../../out/sfx15_mu.npy")
N = len(fx); voice = np.zeros(N, np.float32)
t_prev = 0.0; placed = []
for k, (a, b) in enumerate(spans):
    seg = v[int(max(0, a - .04) * sr):int((b + .12) * sr)]
    fade = np.minimum(1, np.minimum(np.arange(len(seg)) / (.01 * sr), (len(seg) - np.arange(len(seg))) / (.03 * sr)))
    seg = seg * fade
    t0 = max(starts[k] + .12, t_prev + .1)
    i = int(t0 * sr); n = min(len(seg), N - i); voice[i:i + n] += seg[:n]
    t_prev = t0 + len(seg) / sr; placed.append((round(t0, 2), round(t_prev, 2), round(t0 - starts[k], 2)))
voice /= max(1e-6, np.abs(voice).max()) / .9
env = np.convolve((np.abs(voice) > .02).astype(np.float32), np.ones(int(.25 * sr)) / (.25 * sr), "same")
duck = 1 - .6 * np.clip(env * 3, 0, 1)                       # music ~ -8 dB more under the voice
mix = voice + .45 * fx + .5 * mu * duck
mix /= max(1e-6, np.abs(mix).max()) / .95
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
for k, p in enumerate(placed):
    print(k, p)
