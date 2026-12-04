import os, sys, subprocess
from multiprocessing import Pool
import demo
D = "/tmp/claude-0/s/293483766540/scratchpad/demo_frames"; os.makedirs(D, exist_ok=True)
TS = demo.timeline()
def work(k):
    demo.frame_hd(TS[k]).save(f"{D}/{k:05d}.png", compress_level=1)
if __name__ == "__main__":
    with Pool(os.cpu_count()) as p: list(p.imap_unordered(work, range(len(TS)), chunksize=6))
    src = "../../ep6/EP6_TikTok.mp4"; parts = []
    for i, (a, b) in enumerate(demo.SEGS):
        parts.append(f"[1:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[a{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1,loudnorm=I=-14:TP=-1[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{D}/%05d.png", "-i", src, "-filter_complex", fc,
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "animation", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", sys.argv[1]], check=True)
