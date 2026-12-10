"""EP19 voice: cut the George take (vo/george.mp3, one take) into the 40 caption lines by the Scribe word timings
(vo/scribe_words.json) and place each line on the render timeline at its caption's start.
python3 vo19.py            -> vo/lines.json + a placement report (drift of each line after its caption)
Placement: line i starts at max(caption start + LEAD, end of line i-1 + GAP); played at TEMPO (pitch kept)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))

TEMPO = 1.25
LEAD = 0.05
GAP = 0.06
MAXGAP = 0.08           # pauses inside a line are cut to this (word-to-word), before the tempo
# spoken words per caption line, in order (audio tags left out)
SPOKEN = [
    "You said: short.", "Nobody knows his first touch.", "Heavy.", "Seventeen is on him.", "He doesn't panic.",
    "One metre from nil–two.", "Simple. Six metres.", "The space Seventeen left.", "Eight has time.",
    "For once, he looks up.", "First real attack.", "Dante blocks it.", "But Seventeen saw that touch.",
    "Two touches.", "Seventeen isn't watching the ball.", "Every time. Two touches.",
    "Forty-three. Short again. Cleaner.", "But he waits.", "Seventeen knew.", "Two on one.",
    "You stay on your feet.", "Low.", "Held.", "You look for Leo. Covered.", "Three looks at the grass.",
    "You give it to him. Again.", "Seventeen is behind him.", "One touch. To Eight.", "Eight looks up.",
    "Leo shows… and spins.", "Kai comes out. Leo is faster.", "One–one!", "Leo points.", "At Three.",
    "Half-time.", "Seventeen. Stay on Three.", "Don't give him space.", "You heard it. He didn't.",
    "What do you tell Three?", "Comment one or two.",
]


def caption_starts():
    import stage6_scenes as S6
    t, out = 0.0, []
    for sc, sid, g0, g1, d in S6.P.SCENES:
        out += [t + c[0] for c in S6.CAPS.get(sc, [])]
        t += d
    return out, t


def cut():
    ws = [w for w in json.load(open(os.path.join(HERE, "vo", "scribe_words.json")))["words"]
          if w.get("type", "word") == "word" and not w["text"].startswith("[") and not w["text"].endswith("]")]
    lines, k = {}, 0
    for i, s in enumerate(SPOKEN):
        n = len(s.split())
        chunk = ws[k:k + n]
        k += n
        got = " ".join(w["text"] for w in chunk)
        assert got.lower().strip(".,!?…") == s.lower().strip(".,!?…"), (i, got, s)
        lines[i] = {"span": [chunk[0]["start"], chunk[-1]["end"]], "words": [[w["text"], w["start"], w["end"]] for w in chunk]}
    assert k == len(ws), (k, len(ws))
    return lines


def pieces(line):
    """the line as (start, end) cuts of the take: one per word, inner pauses capped at MAXGAP"""
    ws = line["words"]
    out = []
    for j, (_, a, b) in enumerate(ws):
        a = max(0.0, a - .03) if j == 0 else a
        b = b + .06 if j == len(ws) - 1 else min(b + MAXGAP, ws[j + 1][1])
        out.append((a, b))
    return out


def place(lines, caps, total):
    out, prev = [], 0.0
    for i, cs in enumerate(caps):
        d = sum(b - a for a, b in pieces(lines[i])) / TEMPO
        t = max(cs + LEAD, prev + GAP)
        out.append((i, cs, t, t + d, 0, 0))
        prev = t + d
    return out


if __name__ == "__main__":
    caps, total = caption_starts()
    assert len(caps) == len(SPOKEN), (len(caps), len(SPOKEN))
    L = cut()
    json.dump(L, open(os.path.join(HERE, "vo", "lines.json"), "w"), indent=1)
    P = place(L, caps, total)
    worst = 0.0
    for i, cs, t, e, a, b in P:
        nxt = caps[i + 1] if i + 1 < len(caps) else total
        late = t - cs
        over = e - nxt
        worst = max(worst, late)
        flag = "  <- LATE" if late > .35 else ("  <- runs past next caption" if over > .25 else "")
        print(f"{i:2d} cap {cs:5.2f}  voice {t:5.2f}-{e:5.2f}  late {late:+.2f}  over {over:+.2f}  {SPOKEN[i]}{flag}")
    print(f"tempo {TEMPO}: worst start delay {worst:.2f} s, voice ends {P[-1][3]:.2f} of {total:.1f} s")


def build(out_wav, sfx_wav, sr=48000):
    """voice track (lines placed, pauses capped, TEMPO) mixed over the SFX (ducked to 55 % while a line plays)"""
    import subprocess
    import tempfile
    import wave
    import numpy as np

    def dec(path, af=None):
        cmd = ["ffmpeg", "-loglevel", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
        return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)

    take = dec(os.path.join(HERE, "vo", "george.mp3"))
    caps, total = caption_starts()
    L = {int(k): v for k, v in json.load(open(os.path.join(HERE, "vo", "lines.json"))).items()}
    P = place(L, caps, total)
    n = int(total * sr) + sr
    vo = np.zeros(n, np.float32)
    duck = np.ones(n, np.float32)
    with tempfile.TemporaryDirectory() as td:
        for i, cs, t, e, _, _ in P:
            raw = np.concatenate([take[int(a * sr):int(b * sr)] for a, b in pieces(L[i])])
            f = os.path.join(td, "l.wav")
            with wave.open(f, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
                w.writeframes((np.clip(raw, -1, 1) * 32767).astype(np.int16).tobytes())
            seg = dec(f, f"atempo={TEMPO}")
            k = int(t * sr)
            seg = seg[:n - k].copy()
            fade = min(len(seg), int(.01 * sr))
            seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
            vo[k:k + len(seg)] += seg
            duck[max(0, k - int(.08 * sr)):k + len(seg) + int(.1 * sr)] = .55
    fx = dec(sfx_wav)
    fx = np.pad(fx, (0, max(0, n - len(fx))))[:n]
    k = int(.06 * sr)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")            # smooth the ducking
    mix = (vo * 1.0 + fx * duck * .8)[:int(total * sr)]
    mix /= max(1e-6, np.abs(mix).max() / .95)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
    return P
