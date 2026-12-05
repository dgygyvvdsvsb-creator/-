"""python3 render15.py OUT.mp4 [AUDIO.wav] — EP15 (script v7) at 1080x1920, frames rendered in parallel straight into ffmpeg.
PLATFORM=youtube switches the outro button to SUBSCRIBE."""
import sys, os, subprocess
from multiprocessing import Pool
import ep15v3  # noqa: F401  (installs the v7 scenes into ep15v2)
import ep15v2 as B
NF = int(B.TOTAL * 30)


def work(i):
    return B.frame_hd((i + .5) / 30).convert("RGB").tobytes()


if __name__ == "__main__":
    out = sys.argv[1]
    aud = sys.argv[2] if len(sys.argv) > 2 else None
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-"]
    if aud:
        cmd += ["-i", aud, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for k, b in enumerate(pool.imap(work, range(NF), chunksize=6)):
            p.stdin.write(b)
            if k % 300 == 0:
                print(k, "/", NF, flush=True)
    p.stdin.close(); p.wait()
    print("done", out)
