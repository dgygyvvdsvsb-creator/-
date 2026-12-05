"""Cut the vidIQ voiceover into its 26 lines, trim silence, rejoin with short gaps; write vo/ep12_voice.wav + vo/lines.json"""
import json, subprocess, numpy as np, wave
STARTS = [0, 4.04898, 6.478367, 9.795918, 14.628571, 19.069388, 23.118367, 25.887347, 28.891429, 30.850612, 33.697959,
          36.466939, 39.941224, 41.978776, 46.341224, 47.830204, 52.035918, 56.006531, 58.279184, 60.708571, 63.634286,
          67.683265, 72.75102, 75.598367, 78.759184, 83.278367, 86.674286]
sr = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "vo/ep12_voice_raw.mp3", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
win = int(0.02 * sr)
env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
thr = 0.012
GAP = {0: .45, 2: .45, 5: .5, 6: .55, 12: .4, 13: .6, 16: .7, 17: .4, 20: .5, 21: .5, 24: .45}
out, lines, t = [], [], 0.0
for i in range(26):
    a, b = int(STARTS[i] * sr), min(len(x), int(STARTS[i + 1] * sr))
    e = env[a:b]
    idx = np.where(e > thr)[0]
    s0, s1 = (idx[0], idx[-1]) if len(idx) else (0, b - a)
    s0, s1 = max(0, s0 - int(.04 * sr)), min(b - a, s1 + int(.06 * sr))
    seg = x[a + s0:a + s1]
    # internal speech segments (pauses > 0.22 s) for word timing
    ee = e[s0:s1] > thr
    segs, on, st, quiet = [], False, 0, 0
    for k, v in enumerate(ee):
        if v and not on:
            on, st = True, k
        if v:
            quiet = 0
        elif on:
            quiet += 1
            if quiet > int(.22 * sr):
                segs.append((st, k - quiet)); on = False
    if on:
        segs.append((st, len(ee)))
    segs = [[round(t + p / sr, 3), round(t + q / sr, 3)] for p, q in segs if q - p > int(.05 * sr)] or [[round(t, 3), round(t + len(seg) / sr, 3)]]
    lines.append({"start": round(t, 3), "end": round(t + len(seg) / sr, 3), "segs": segs})
    out.append(seg)
    t += len(seg) / sr
    g = GAP.get(i, .3)
    out.append(np.zeros(int(g * sr), np.float32)); t += g
y = np.concatenate(out)
TEMPO = 1.17
w = wave.open("vo/_slow.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "vo/_slow.wav", "-af", f"atempo={TEMPO}", "vo/ep12_voice.wav"], check=True)
for l in lines:
    l["start"] = round(l["start"] / TEMPO, 3); l["end"] = round(l["end"] / TEMPO, 3)
    l["segs"] = [[round(a / TEMPO, 3), round(b / TEMPO, 3)] for a, b in l["segs"]]
json.dump(lines, open("vo/lines.json", "w"), indent=1)
print("voice", round(len(y) / sr / TEMPO, 2), "s")
for l in lines[:5]: print(l)
