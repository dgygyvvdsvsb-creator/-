"""Align the EP11 narration to the 22 script lines: speech segments (silencedetect) grouped by DP on expected length;
word times spread over the line's speech-only time. Writes vo/lines.json."""
import re, subprocess, json, sys
sys.argv = sys.argv[:1]
import ep11 as ep10

def segments(path, noise="-35dB", d=0.25):
    out = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", out).groups()[2]) + 60 * int(re.search(r"Duration: (\d+):(\d+)", out).group(2))
    segs, cur = [], 0.0
    if st and st[0] < 0.05:
        cur = en[0]; st, en = st[1:], en[1:]
    for s, e in zip(st, en):
        if s - cur > 0.05:
            segs.append((cur, s))
        cur = e
    if dur - cur > 0.1:
        segs.append((cur, dur))
    return segs

segs = segments("vo/ep11_voice.mp3")
texts = [l[2].replace("/", " ") for l in ep10.LINES]
w = [len(re.sub(r"[^A-Z0-9 ]", "", t)) + 6 for t in texts]
speech = sum(e - s for s, e in segs)
exp = [speech * x / sum(w) for x in w]
n, m = len(segs), len(texts)
INF = 1e18
best = [[INF] * (m + 1) for _ in range(n + 1)]; arg = [[0] * (m + 1) for _ in range(n + 1)]
best[0][0] = 0
for i in range(1, n + 1):
    for j in range(1, m + 1):
        for k in range(j - 1, i):
            if best[k][j - 1] >= INF:
                continue
            dur = sum(e - s for s, e in segs[k:i])
            gap_bonus = 0 if i == n else -0.6 * (segs[i][0] - segs[i - 1][1])   # prefer breaking on long pauses
            c = best[k][j - 1] + ((dur - exp[j - 1]) / max(exp[j - 1], .4)) ** 2 + gap_bonus
            if c < best[i][j]:
                best[i][j], arg[i][j] = c, k
groups, i = [], n
for j in range(m, 0, -1):
    k = arg[i][j]; groups.append((k, i)); i = k
groups.reverse()
out = []
for (k, i), t in zip(groups, texts):
    sg = segs[k:i]
    out.append({"text": t, "start": round(sg[0][0], 3), "end": round(sg[-1][1], 3), "segs": [[round(a, 3), round(b, 3)] for a, b in sg]})
    print(f"{sg[0][0]:6.2f}-{sg[-1][1]:6.2f} [{i - k}] {t}")
json.dump(out, open("vo/lines.json", "w"), indent=1)
