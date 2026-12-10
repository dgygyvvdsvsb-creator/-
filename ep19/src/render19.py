"""EP19 full render: all scenes of positions19.SCENES at 30 fps, no TEST overlay, piped to ffmpeg.
python3 ep19/src/render19.py OUT_novoice.mp4     (the caller records the render with budget19.py first)
Prints the pose-transition report for the whole episode."""
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../tests"))
import stage6_scenes as S6                                  # noqa: E402

out = sys.argv[1]
FPS = S6.FPS
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", str(FPS),
       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
S6.B.rec = S6.X.transitions.Recorder()
i, cuts, t0 = 0, [], time.time()
for sc, sid, g0, g1, screen in S6.P.SCENES:
    cuts.append(i)
    for k in range(int(round(screen * FPS))):
        im = S6.render(sc, k / FPS, fi=i, test=False).convert("RGB")
        p.stdin.write(im.tobytes())
        i += 1
    print(f"{sc} done, {i} frames, {time.time() - t0:.0f} s", flush=True)
p.stdin.close(); p.wait()
S6.X.checks.report(S6.B.rec.check(FPS, cuts=cuts), "EP19 full · pose transitions")
print(f"{out}: {i} frames, {i / FPS:.2f} s")
