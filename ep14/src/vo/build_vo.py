"""raw/lNN.mp3 -> trimmed, pauses tightened, atempo -> ep14_voice.wav + lines.json (start/end/segs)"""
import numpy as np, subprocess, json, wave, sys
sr = 44100; TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.12; GAP = .18; MAXP = .2
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def voiced(x, thr=.02, win=.02):
    n = int(win * sr); e = np.array([np.abs(x[i:i + n]).max() for i in range(0, len(x), n)])
    return e > thr, n
out = []; lines = []; t = 0.0
for k in range(18):
    x = load(f"raw/l{k:02d}.mp3")
    v, n = voiced(x)
    idx = np.where(v)[0]; x = x[max(0, idx[0] - 1) * n:(idx[-1] + 2) * n]
    v, n = voiced(x)
    # tighten long pauses inside the line, record speech segments
    pieces, segs, cur, i = [], [], 0, 0
    runs = []; s = None
    for j, b in enumerate(v):
        if b and s is None: s = j
        if not b and s is not None: runs.append((s, j)); s = None
    if s is not None: runs.append((s, len(v)))
    merged = []
    for a, b in runs:
        if merged and (a - merged[-1][1]) * n / sr < .12: merged[-1] = (merged[-1][0], b)
        else: merged.append((a, b))
    lt = t; y = []
    for m, (a, b) in enumerate(merged):
        if m:
            gap = min((a - merged[m - 1][1]) * n / sr, MAXP); y.append(np.zeros(int(gap * sr), np.float32)); lt += gap
        seg = x[a * n:b * n]; y.append(seg); segs.append([round(lt, 3), round(lt + len(seg) / sr, 3)]); lt += len(seg) / sr
    y = np.concatenate(y)
    lines.append({"start": round(t, 3), "end": round(t + len(y) / sr, 3), "segs": segs})
    out.append(y); out.append(np.zeros(int(GAP * sr), np.float32)); t += len(y) / sr + GAP
a = np.concatenate(out); a /= max(1e-6, np.abs(a).max() / .95)
w = wave.open("ep14_voice.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
json.dump(lines, open("lines.json", "w"))
print("voice", round(t, 2), "s;", [len(l["segs"]) for l in lines])
