"""python3 render10.py OUT.mp4 AUDIO.wav  — renders all frames (4 procs) straight into ffmpeg"""
import sys, subprocess
from multiprocessing import Pool
import ep12 as ep10
NF = int(ep10.TOTAL * 30)


def work(i):
    return ep10.frame((i + .5) / 30).tobytes()


if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", "30", "-i", "-",
                          "-i", sys.argv[2], "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart",
                          sys.argv[1]], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(work, range(NF), chunksize=6)):
            p.stdin.write(b)
            if k % 300 == 0:
                print(k, "/", NF, flush=True)
    p.stdin.close(); p.wait()
    print("done", sys.argv[1])
