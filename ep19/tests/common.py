"""shared test setup: EP18's storyboard (read-only) through the EP19 integration layer"""
import contextlib
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../src"))
import fbs19 as X                                       # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import ep18 as E                                    # noqa: E402  (EP18 scene code, read-only: cameras, ball7)
F = X.F
P = F.P
OUT = os.path.join(HERE, "../out/tests")
os.makedirs(OUT, exist_ok=True)
SITU = [((a, b), P.CONTACT[k]) for s, a, b, t0, t1, k, _ in P.SITUATIONS]


def board():
    return X.Board(P.SHOTS, P.TEAM, rest_start=("7",))


def over7(g):
    """EP18 s07's own pose overrides (kicks, keeper), identical in both versions so only the movement differs"""
    return {"YOU": dict(pose="ready", face="up"), "N3": dict(face="up"),
            "DANTE": dict(face="down", pose="kick", phase=X._seg_val([(.2, .3), (.45, 1.0)], g)) if .2 <= g < .5 else {},
            "N6": dict(face="down", pose="kickL", phase=X._seg_val([(1.3, .3), (1.55, 1.0)], g)) if 1.3 <= g < 1.6 else {},
            "N17": dict(face="down", pose="kickL", phase=X._seg_val([(3.45, .3), (3.75, 1.0)], g)) if 3.45 <= g < 3.8 else {}}


def mp4(pattern, out, fps=30):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pattern, "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "16", out], check=True)
