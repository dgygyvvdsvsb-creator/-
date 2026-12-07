"""EP17 voice mix: cut the George take into lines by word timings (vo/lines.json: [[start,end],...] per voiced LINE index),
place each line at its scene start, duck music under the voice.  python3 mix17.py OUT.wav"""
import sys, json, subprocess, wave
import numpy as np
import ep17 as E
import sfx17 as S

SR = S.SR
HERE = __file__.rsplit("/", 1)[0]
TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
LEAD = {9: .4}                                      # line 9 starts just before its cut (it is the longest line)
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/vo/george.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le",
                      "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32)
spans = json.load(open(f"{HERE}/vo/lines.json"))         # {line_index: [t0, t1]} in the ORIGINAL take
voice = np.zeros(S.N, np.float32)
env = np.zeros(S.N, np.float32)
prev = 0.0
placed = {}
items = sorted(((int(k), v) for k, v in spans.items()))
nexts = [v[0] for _, v in items][1:] + [1e9]
for (li, (a, b)), nxt in zip(items, nexts):
    tail = max(.02, min(.12, nxt - b - .03))          # never take the start of the next line
    a, b, tail = a / TEMPO, b / TEMPO, tail / TEMPO
    seg = vo[int(max(0, a - .04) * SR):int((b + tail) * SR)].copy()
    fade = min(len(seg), int(.02 * SR))
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    st = max(E.LINES[li][0] + .12 - LEAD.get(li, 0.0), prev + .1)
    i = int(st * SR)
    voice[i:i + len(seg)] += seg[:S.N - i]
    env[i:i + len(seg)] = 1
    prev = st + len(seg) / SR
    placed[li] = (round(st, 2), round(prev, 2), round(E.LINES[li][1], 2))
k = int(.25 * SR)
duck = np.convolve(env, np.ones(k) / k, "same")
mix = voice * 1.0 + S.fx * .45 + S.mu * .5 * (1 - .6 * duck)
mix /= max(1e-6, np.abs(mix).max() / .95)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
json.dump({str(k): [v[0], v[1] - .1] for k, v in placed.items()}, open(f"{HERE}/vo/placed.json", "w"))
for li, v in placed.items():
    flag = "  OVER" if v[1] > v[2] + .05 else ""
    print(li, v, flag)
