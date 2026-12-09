"""render EP18 to 1080x1920 30 fps (picture only): PLATFORM=tiktok|youtube python3 render18.py OUT.mp4 [t0 t1]"""
import sys, subprocess
from multiprocessing import Pool
import ep18 as E

FPS = 30


def job(i):
    return E.frame_hd(i / FPS).tobytes()


if __name__ == "__main__":
    out = sys.argv[1]
    a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    b = float(sys.argv[3]) if len(sys.argv) > 3 else E.TOTAL
    idx = range(int(round(a * FPS)), int(round(b * FPS)))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, by in enumerate(pool.imap(job, idx, chunksize=6)):
            p.stdin.write(by)
            if k % 150 == 0:
                print(k, "/", len(idx), flush=True)
    p.stdin.close()
    p.wait()
