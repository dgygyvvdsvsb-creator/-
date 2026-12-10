"""EP19 · integration of the Football Behavior System (fbs/) into the episode engine.

Staged and reversible. Every system has a switch; FBS19_OFF="motion,ball,tactics,transitions" (any subset) turns
it off and the scene falls back to EP18's behaviour (frames18.team / linear storyboard / per-scene ball):

    stage 1  motion       players move on fbs.Track (accelerate, brake, steps from distance, face where they run)
    stage 2  ball         the ball is an fbs.Ball built from the storyboard (who touches it, with what, physics)
    stage 3  tactics      geometry checks of every storyboard frame (crowds, lanes the script names)
    stage 4  transitions  every drawn pose is logged; jumps between poses and one-frame flickers are reported

EP01–EP18 are not modified: this module only IMPORTS ep18/src/frames18.py (sprites, world, camera, actors).
The storyboard format is EP18's: SHOTS = [dict(id, dur, paths={name: [(t, x, z)]}, ball=[(t, x, z, owner)])].
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
sys.path[:0] = [ROOT, os.path.join(ROOT, "ep18/src")]

import frames18 as F                                    # noqa: E402  (read-only use of the EP18 engine layer)
from fbs import body, Track, Ball, R, checks, sprites, tactics, transitions   # noqa: E402

OFF = {s.strip() for s in os.environ.get("FBS19_OFF", "").split(",") if s.strip()}
STAGES = ("motion", "ball", "tactics", "transitions")


def on(stage):
    return stage not in OFF


# ------------------------------------------------------------------ the storyboard as tracks
class Board:
    """one storyboard (an episode's SHOTS) seen through fbs. team: name -> 'G' / 'P'; keepers: names."""

    def __init__(self, shots, team, keepers=("YOU", "KAI"), ends="carry", rest_start=()):
        self.shots = {s["id"]: s for s in shots}
        self.team = team
        self.keepers = set(keepers)
        self.ends = ends
        self.rest_start = set(rest_start)          # shot ids that start from a standstill (kick-off, restart)
        self._tracks = {}
        self._balls = {}
        self.rec = transitions.Recorder()

    # stage 1 ------------------------------------------------------------
    def tracks(self, sid):
        if sid not in self._tracks:
            s = self.shots[sid]
            tr = {}
            for n, path in s["paths"].items():
                if len(path) == 1:
                    tr[n] = Track.still(path[0][1], path[0][2], n)
                    continue
                v_in = (0.0, 0.0) if sid in self.rest_start else None
                tr[n] = Track(path, n, ends=self.ends, v_in=v_in)
            self._tracks[sid] = tr
        return self._tracks[sid]

    def pos(self, sid, t):
        """{name: (x, z)}, ball (x, z) — the same contract as frames18.pos"""
        if not on("motion"):
            return F.pos(sid, t) if sid in {s["id"] for s in F.P.SHOTS} else _linear(self.shots[sid], t)
        ps = {n: tr.at(t) for n, tr in self.tracks(sid).items()}
        if on("ball") and sid in self._balls:
            x, z, _ = self._balls[sid].at(t)
            return ps, (x, z)
        if "ball" not in self.shots[sid]:                   # no ball in play (half-time)
            return ps, (0.0, 20.0)
        return ps, _linear(self.shots[sid], t)[1]

    # stage 2 ------------------------------------------------------------
    def set_ball(self, sid, ball):
        self._balls[sid] = ball

    def ball(self, sid):
        return self._balls.get(sid)

    def build_ball(self, sid, air=None, parts=None, dribble_every=0.45):
        """an fbs.Ball from the storyboard's ball list.
        Between two entries: same owner and he moves -> dribble (separate touches); same owner, same spot -> held
        at his feet; a new owner -> a pass along the grass, or through the air if `air` names its start time:
        air = {t0: arrival height y}. parts = {t: body part} for touches that are not the foot (chest, head, hands)."""
        air, parts = air or {}, parts or {}
        B = self.shots[sid]["ball"]
        tr = self.tracks(sid)
        b = Ball(B[0][1], B[0][2], t=B[0][0], owner=B[0][3])
        for (t0, x0, z0, o0), (t1, x1, z1, o1) in zip(B, B[1:]):
            if t1 <= t0:
                continue
            if o1 == o0:
                if math.dist((x0, z0), (x1, z1)) > .15 and o0 in tr:
                    b.dribble(tr[o0], t0, t1, o0, every=dribble_every)
                elif parts.get(t0) in ("hands", "hands_high"):
                    b.carry(t0, t1, lambda t, p=(x1, z1): (p[0], p[1], 1.0), o0, part="hands")
                continue
            part = parts.get(t0, "foot")
            if o1 in tr and parts.get(t1, "foot") in ("foot", "instep"):
                # the storyboard gives the receiver's centre: the ball arrives at his foot, as the drawing faces him
                x1, z1, _ = body.part_point(tr[o1].at(t1), self.facing(sid)[o1](t1), "foot")
            if t0 in air:
                b.fly(t0, (x1, z1, air[t0]), t1 - t0, who=o0, part=part, label=f"{o0} -> {o1}")
            else:
                b.roll(t0, (x1, z1), t1 - t0, who=o0, part=part, label=f"{o0} -> {o1}")
            b.control(t1, o1, parts.get(t1, "foot"))
        self._balls[sid] = b
        return b

    def owner(self, sid, t):
        """who had the ball last at t: from the built Ball's touches, else the storyboard's ball list"""
        b = self._balls.get(sid)
        if b is not None:
            return _owner_ball(b, t)
        return _owner(self.shots[sid], t) if "ball" in self.shots[sid] else None

    def facing(self, sid):
        """name -> fn(t) in degrees (0 = +Z): the same rule the drawing uses (_face), for the contact checks"""
        out = {}
        for n, tr in self.tracks(sid).items():
            def f(t, n=n, tr=tr):
                if n not in self.keepers and on("motion"):
                    vx, vz = tr.vel(t)
                    if math.hypot(vx, vz) >= .6:
                        return math.degrees(math.atan2(vx, vz))
                return 0.0 if self.team.get(n) == "G" else 180.0
            out[n] = f
        return out

    # checks --------------------------------------------------------------
    def check(self, sid, situations=(), facing=None, lift=None, expect=()):
        """all measurable rules of one storyboard shot. expect: [(t, 'blocked'|'open', passer, receiver, blocker)]"""
        s = self.shots[sid]
        tr = self.tracks(sid)
        t0, t1 = 0.0, max(s["dur"], 0.0)
        iss = []
        for n, track in tr.items():
            iss += checks.check_player(track, t0, t1, role="keeper" if n in self.keepers else "outfield")
        iss += checks.check_bodies(tr, t0, t1, allowed=dict(situations) if situations else None)
        b = self._balls.get(sid)
        if b is not None:
            iss += checks.check_ball(b, t0, t1)
            iss += checks.check_ball_through(b, tr, t0, t1)
            iss += checks.check_kick_direction(b, tr, facing or self.facing(sid))
            iss += checks.check_contacts(b, tr, facing or self.facing(sid), lift)
        if on("tactics"):
            for k in range(int(t1 * 2) + 1):                         # every 0.5 s of game time
                t = k / 2
                snap = {n: track.at(t) for n, track in tr.items()}
                owner = self.owner(sid, t)
                kp = {side: next((n for n in self.keepers if self.team.get(n) == side), None) for side in ("G", "P")}
                iss += tactics.check_snapshot(snap, self.team, kp, t, owner=owner,
                                              allowed=tuple(n for pair, _ in situations for n in pair) if situations else ())
            for t, kind, a, r, blk in expect:
                snap = {n: track.at(t) for n, track in tr.items()}
                iss += tactics.expect_blocked(snap, a, r, blk, self.team, t) if kind == "blocked" else \
                    tactics.expect_open(snap, a, r, self.team, t)
        return iss


def _owner_ball(ball, t):
    own = None
    for tt, who, part, label in ball.touches:
        if tt <= t and who:
            own = who
    return own


def _owner(shot, t):
    own = None
    for e in shot["ball"]:
        if e[0] <= t:
            own = e[3]
    return own


def _linear(shot, t):
    def at(path):
        if t <= path[0][0]:
            return path[0][1:3]
        for (a, x0, z0), (b, x1, z1) in zip(path, path[1:]):
            if a <= t <= b:
                k = 0 if b == a else (t - a) / (b - a)
                return x0 + (x1 - x0) * k, z0 + (z1 - z0) * k
        return path[-1][1:3]
    B = [(e[0], e[1], e[2]) for e in shot["ball"]]
    return {n: at(p) for n, p in shot["paths"].items()}, at(B)


# ------------------------------------------------------------------ drawing (stage 1 + 4 on top of frames18)
def _face(board, sid, name, t):
    """'up' (+Z) / 'down' (−Z): where he runs (STYLE_GUIDE rule 3), averaged over ±0.15 s so a short wobble does
    not flip him; standing or a keeper: his team's attack direction (as in EP18)."""
    default = "up" if board.team.get(name) == "G" else "down"
    if not on("motion") or name in board.keepers:
        return default
    tr = board.tracks(sid)[name]
    vz = (tr.at(t + .15)[1] - tr.at(t - .15)[1]) / .3
    vx = (tr.at(t + .15)[0] - tr.at(t - .15)[0]) / .3
    if math.hypot(vx, vz) < .6 or abs(vz) < .5 * abs(vx):
        return default                                  # standing, or running across: keep the team's direction
    return "up" if vz > 0 else "down"


HELD = []   # front-view held balls of the current frame: stage5.frame draws them with no shadow


def team(board, sid, t, c, frame=None, over=None, skip=(), ball=True, ball_y=.11):
    """frames18.team with fbs: pose/phase from the Track (steps from distance, walk = half stride), the push-off
    lift, the facing from the run. With FBS19_OFF=motion it IS frames18.team (EP18 behaviour)."""
    if not on("motion"):
        acts = F.team(sid, t, c, over=over, skip=skip, ball=ball, ball_y=ball_y)
        _log(board, frame, acts, over)
        return acts
    over = over or {}
    ps, b = board.pos(sid, t)
    bx = c.p(b[0], b[1])[0]
    acts = []
    for n, (x, z) in ps.items():
        if n in skip:
            continue
        o = over.get(n, {})
        lift = 0.0
        if hasattr(o, "size"):                           # a ready sprite
            sp = o
            pose = "custom"
        else:
            o = dict(o)
            face = o.pop("face", None) or _face(board, sid, n, t)
            if "pose" not in o:
                kw, lift = sprites.run_kwargs(board.tracks(sid)[n], t, seed=n)
                o.update(kw)
            view = o.get("view") or ("back" if (face == "up") != c.down else "front")
            if "look" not in o:
                dx = bx - c.p(x, z)[0]
                o["look"] = 0 if abs(dx) < 60 or view == "back" else (1 if dx > 0 else -1)
            pose = o.get("pose", "stand")
            sp = F.sprite(n, c, face, **o)
            if pose == "hold" and ball:
                hb = F.held_ball(c, x, z, view)
                if view == "front":                      # render 3: drawn after the bodies, without a ground
                    HELD.append(hb)                      # shadow (draw_actors gave the held ball a 2nd shadow)
                else:
                    acts.append(hb)
                ball = False
            if frame is not None and on("transitions"):
                board.rec.log(frame, n, pose, face)
        acts.append((x, z, sp, lift, 1.6))
    if ball:
        bb = board.ball(sid) if on("ball") else None
        if bb is not None:
            X, Z, Y = bb.at(t)
            acts.append((X, Z, "ball", Y, 0, F.spin(lambda g: bb.at(g), 0.0, t, c)))
        else:
            acts.append((b[0], b[1], "ball", ball_y, 0))
    return acts


def _log(board, frame, acts, over):
    if frame is None or not on("transitions"):
        return
    for n, o in (over or {}).items():
        if isinstance(o, dict):
            board.rec.log(frame, n, o.get("pose", "run/stand"), o.get("face"))


def _seg_val(keys, t):
    """piecewise-linear key interpolation (same as frames18._seg)"""
    return F._seg(keys, t)
