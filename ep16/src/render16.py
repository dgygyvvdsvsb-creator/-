"""render EP16 to 1080x1920 30 fps: python3 render16.py OUT.mp4 [audio.wav]"""
import sys, subprocess, os
from multiprocessing import Pool
import ep16 as E

FPS = 30


def job(i):
    return E.frame_hd(i / FPS).tobytes()


if __name__ == "__main__":
    out = sys.argv[1]
    audio = sys.argv[2] if len(sys.argv) > 2 else None
    n = int(E.TOTAL * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(job, range(n), chunksize=8)):
            p.stdin.write(b)
            if k % 300 == 0:
                print(k, "/", n, flush=True)
    p.stdin.close()
    p.wait()
