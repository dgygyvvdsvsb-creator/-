"""EP19 · continuity of the approved storyboard (no render). python3 ep19/tests/continuity19.py

For every scene: who owns the ball and where it is at the scene's first and last game second, and the largest jump
of any player or of the ball between two frames (1/30 s) inside each sequence. Scenes of one sequence are windows of
ONE game clock, so a cut between them cannot teleport anything; the montage and half-time are explicit time jumps
(minute chips / HT board). Exit code 1 if a frame-to-frame jump is impossible (player > 0.45 m, ball > 1.2 m per frame:
13.5 m/s and 36 m/s)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../storyboard"))
import positions19 as P                                 # noqa: E402

X, B = P.board()
bad = 0
print(f"{'scene':5s} {'seq':4s} {'game':>11s}  {'owner in -> out':22s} ball in -> out")
for sc, sid, g0, g1, screen in P.SCENES:
    if sid not in B.shots:
        print(f"{sc:5s} {sid:4s} {'':>11s}  UI card, {screen:.1f} s")
        continue
    b = B.ball(sid)
    if b is None:
        print(f"{sc:5s} {sid:4s} {g0:5.2f}-{g1:5.2f}  no ball in play (half-time talk)")
        continue
    o0, o1 = B.owner(sid, g0 + 1e-3), B.owner(sid, max(g0, g1 - 1e-3))
    p0, p1 = b.at(g0), b.at(g1)
    print(f"{sc:5s} {sid:4s} {g0:5.2f}-{g1:5.2f}  {str(o0):9s} -> {str(o1):9s}  "
          f"({p0[0]:5.2f},{p0[1]:5.2f},{p0[2]:.2f}) -> ({p1[0]:5.2f},{p1[1]:5.2f},{p1[2]:.2f})")
print()
for s in P.SHOTS:
    sid, T = s["id"], s["dur"]
    tr, b = B.tracks(sid), B.ball(sid)
    if b is None:
        class _B:
            def at(self, t):
                return (0.0, 0.0, 0.0)
        b = _B()
    worst = ("", 0.0, 0.0)
    wb = (0.0, 0.0)
    n = int(T * 30)
    for i in range(n):
        t, u = i / 30, (i + 1) / 30
        for k, track in tr.items():
            d = math.dist(track.at(t), track.at(u))
            if d > worst[1]:
                worst = (k, d, t)
        d = math.dist(b.at(t), b.at(u))
        if d > wb[0]:
            wb = (d, t)
    ok = worst[1] <= .45 and wb[0] <= 1.2
    bad += not ok
    print(f"{sid:4s} max player step {worst[1]:.2f} m/frame ({worst[0]} @ {worst[2]:.2f}s) · "
          f"max ball step {wb[0]:.2f} m/frame (@ {wb[1]:.2f}s) · {'OK' if ok else 'JUMP'}")
sys.exit(1 if bad else 0)
