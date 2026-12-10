"""FBS 1.0 — automatic football checks. Run them on a scene's data BEFORE rendering.

Every check returns a list of Issue. Level CRITICAL = the football story on screen is wrong (the ball on the wrong
player, a contact that never happens, the event before/after its words), MAJOR = it looks wrong to a viewer
(teleport, glued ball, skating feet, the event off screen), MINOR = worth a look.

Each check exists because the error it catches reached a full render at least once (see FOOTBALL_BEHAVIOR_SYSTEM.md,
"error catalogue"): catching them here costs milliseconds, catching them after a render costs a re-render (~9 min)
and a QA round.
"""
import math

from . import body, motion
from .ball import SPEED, R


class Issue:
    def __init__(self, level, code, msg, t=None):
        self.level, self.code, self.msg, self.t = level, code, msg, t

    def __repr__(self):
        at = "" if self.t is None else f" @ {self.t:.2f}s"
        return f"{self.level:8s} {self.code:14s}{at}  {self.msg}"


def _facing(track, t, facing):
    if callable(facing):
        return facing(t)
    if facing is not None:
        return facing
    h = track.heading(t)
    return h if h is not None else 0.0


# ------------------------------------------------------------------ 1. contacts: the ball is where the touch is
def check_contacts(ball, tracks, facing=None, lift=None):
    """every named touch: the ball is at that player's body part at that moment.
    tracks: name -> Track; facing: name -> degrees or fn(t); lift: name -> fn(t) (jump height)."""
    out = []
    facing, lift = facing or {}, lift or {}
    for t, who, part, label in ball.touches:
        if who not in tracks or part not in body.PART:
            continue
        tr = tracks[who]
        h, v = body.miss(ball.at(t), tr.at(t), _facing(tr, t, facing.get(who)), part, lift.get(who, lambda _t: 0.0)(t))
        _, _, th, tv = body.PART[part]
        if h > th or v > tv:
            out.append(Issue("CRITICAL", "contact", f"{label}: ball {h:.2f} m / {v:.2f} m from {who}'s {part} "
                                                    f"(allowed {th} / {tv})", t))
        # nobody else is closer to that part than the toucher: the viewer sees who touches it
        for other, tr2 in tracks.items():
            if other == who:
                continue
            h2, v2 = body.miss(ball.at(t), tr2.at(t), _facing(tr2, t, facing.get(other)), part,
                               lift.get(other, lambda _t: 0.0)(t))
            if math.hypot(h2, v2) < math.hypot(h, v) - 0.05:
                out.append(Issue("CRITICAL", "wrong_player", f"{label}: the ball is closer to {other}'s {part} "
                                                             f"({math.hypot(h2, v2):.2f} m) than to {who}'s "
                                                             f"({math.hypot(h, v):.2f} m)", t))
    return out


# ------------------------------------------------------------------ 2. the ball never teleports, flies at sane speeds
def check_ball(ball, t0, t1, fps=motion.FPS, vmax=32.0):
    out = []
    n = int((t1 - t0) * fps)
    prev = ball.at(t0)
    for i in range(1, n + 1):
        t = t0 + i / fps
        cur = ball.at(t)
        d = math.dist(prev, cur)
        if d > vmax / fps:
            out.append(Issue("MAJOR", "teleport", f"ball jumps {d:.2f} m in one frame", t))
        if cur[2] < R - 1e-6:
            out.append(Issue("MAJOR", "underground", f"ball centre {cur[2]:.2f} m (below its radius)", t))
        prev = cur
    for s in ball.segs:
        if s.who and s.label in SPEED and s.t1 > s.t0:
            # just after the touch, but past the 1/120 s central difference: at t0 it would average the rest
            # before the kick with the flight after it and read half the speed
            v = math.hypot(*ball.vel(s.t0 + min(0.02, (s.t1 - s.t0) / 2))[:2])
            lo, hi = SPEED[s.label]
            if not lo <= v <= hi:
                out.append(Issue("MINOR", "ball_speed", f"{s.label} by {s.who} leaves at {v:.1f} m/s "
                                                       f"(reads right at {lo}-{hi})", s.t0))
    return out


def check_kick_direction(ball, tracks, facing=None, max_angle=100.0):
    """a pass or a shot leaves the foot roughly where the body faces (± max_angle°). A ball sent backwards from
    the foot is a back-heel: label the touch 'backheel' (and draw it) or turn the player. Heads, chests and hands
    are free (deflections)."""
    out, facing = [], facing or {}
    for t, who, part, label in ball.touches:
        if part not in ("foot", "instep") or who not in tracks or "backheel" in (label or "") \
                or label in ("control", "held", "dribble touch"):
            continue
        vx, vz, _ = ball.vel(t + 0.05)
        if math.hypot(vx, vz) < 1.0:
            continue
        f = _facing(tracks[who], t, facing.get(who))
        d = abs((math.degrees(math.atan2(vx, vz)) - f + 180) % 360 - 180)
        if d > max_angle:
            out.append(Issue("MAJOR", "kick_direction", f"{label}: the ball leaves {who}'s foot {d:.0f}° away from where "
                                                        f"he faces (a back-heel?)", t))
    return out


def check_ball_through(ball, tracks, t0, t1, fps=motion.FPS, radius=0.28, grace=0.15):
    """a ball low enough to hit legs (y < 0.9 m) never passes through a player who is not touching it: within
    `radius` m of his centre, except the last toucher for `grace` s after his touch and the next one as it arrives."""
    out = []
    touches = sorted(ball.touches)
    for i in range(int((t1 - t0) * fps) + 1):
        t = t0 + i / fps
        x, z, y = ball.at(t)
        if y > 0.9:
            continue
        last = max((tt for tt in touches if tt[0] <= t), default=None)
        nxt = min((tt for tt in touches if tt[0] > t), default=None)
        for n, tr in tracks.items():
            if last and n == last[1] and t - last[0] < grace:
                continue
            if nxt and n == nxt[1] and nxt[0] - t < grace:
                continue
            if last and n == last[1] and last[3] in ("control", "dribble touch", "held", "pick up"):
                continue                                   # the ball is at his own feet / in his hands
            if math.dist((x, z), tr.at(t)) < radius:
                out.append(Issue("MAJOR", "through_body", f"the ball ({y:.2f} m high) goes through {n}", t))
    seen, res = set(), []
    for iss in out:
        k = (iss.msg.split(" goes through ")[1], round(iss.t))
        if k not in seen:
            seen.add(k)
            res.append(iss)
    return res


# ------------------------------------------------------------------ 3. dribble: separate touches, never glued
def check_dribble(ball_fn, track, t0, t1, touch_times, facing=None, fps=motion.FPS):
    """ball_fn(t) -> (x, z, y): the dribbled ball; touch_times: when his foot meets it.
    Glued = the ball keeps the same distance to his feet; a real dribble breathes between touches."""
    out = []
    ds = []
    for i in range(int((t1 - t0) * fps) + 1):
        t = t0 + i / fps
        p, b = track.at(t), ball_fn(t)
        ds.append(math.hypot(b[0] - p[0], b[1] - p[1]))
    if ds and max(ds) - min(ds) < 0.2:
        out.append(Issue("MAJOR", "glued_ball", f"ball stays {min(ds):.2f}-{max(ds):.2f} m from {track.name}: "
                                                "it moves with him instead of being touched", t0))
    if ds and max(ds) > 2.0:
        out.append(Issue("MAJOR", "lost_ball", f"ball runs {max(ds):.1f} m ahead of {track.name} while he dribbles", t0))
    gaps = [b - a for a, b in zip(touch_times, touch_times[1:])]
    for g, a in zip(gaps, touch_times):
        v = track.state(a)["speed"]
        lo, hi = (0.25, 0.9) if v > 3 else (0.35, 1.3)
        if not lo <= g <= hi:
            out.append(Issue("MINOR", "touch_rhythm", f"{g:.2f} s between touches at {v:.1f} m/s (expected {lo}-{hi})", a))
    for t in touch_times:
        f = _facing(track, t, facing)
        if not body.touches(ball_fn(t), track.at(t), f, "foot"):
            h, v = body.miss(ball_fn(t), track.at(t), f, "foot")
            out.append(Issue("MAJOR", "air_touch", f"dribble touch {h:.2f} m from {track.name}'s foot", t))
    return out


def _grade(value, limit):
    """up to 30 % over a physical limit reads as 'quick', not as wrong: MINOR. Beyond that it is a visible jolt: MAJOR"""
    return "MAJOR" if value > 1.3 * limit else "MINOR"


# ------------------------------------------------------------------ 4. players: speeds, accelerations, turns, facing
def check_player(track, t0, t1, facing=None, role="outfield", fps=motion.FPS):
    out = []
    n = int((t1 - t0) * fps)
    for i in range(n + 1):
        t = t0 + i / fps
        s = track.state(t, _facing(track, t, facing) if facing is not None else None)
        if s["speed"] > motion.MAX_SPEED + .1:
            out.append(Issue(_grade(s["speed"], motion.MAX_SPEED), "too_fast", f"{track.name} {s['speed']:.1f} m/s "
                                                                    f"(max {motion.MAX_SPEED})", t))
        if s["accel"] > motion.FIRST_STEP_ACCEL:
            out.append(Issue(_grade(s["accel"], motion.FIRST_STEP_ACCEL), "launch",
                             f"{track.name} accelerates {s['accel']:.1f} m/s² (max {motion.FIRST_STEP_ACCEL} on the "
                             "first step): add a waypoint / give him longer to get going", t))
        if s["accel"] < -motion.MAX_DECEL - .5:
            out.append(Issue(_grade(-s["accel"], motion.MAX_DECEL + .5), "stop_dead",
                             f"{track.name} brakes {-s['accel']:.1f} m/s² (max {motion.MAX_DECEL}): "
                             "let him brake over more distance", t))
        if s["mode"] == "backpedal" and s["speed"] > motion.BACKPEDAL_SPEED and role != "keeper":
            out.append(Issue("MAJOR", "backwards_run", f"{track.name} runs {s['speed']:.1f} m/s facing away from "
                                                       "his direction (STYLE_GUIDE rule 3)", t))
        if s["turning"] and s["speed"] > 5.0:
            out.append(Issue("MINOR", "sharp_turn", f"{track.name} turns {s['turn_rate']:.0f}°/s at {s['speed']:.1f} m/s "
                                                    "(slow down into a turn)", t))
    # de-duplicate per code: report the first frame of each run of the same problem
    seen, res = set(), []
    for iss in out:
        k = (iss.code, round(iss.t * 2) / 2)
        if k not in seen:
            seen.add(k)
            res.append(iss)
    return res


def check_bodies(tracks, t0, t1, allowed=None, fps=motion.FPS):
    """no two bodies inside each other. allowed: {(a, b): min metres} for duels, aerial challenges, walls."""
    out, allowed = [], allowed or {}
    names = sorted(tracks)
    for i in range(int((t1 - t0) * fps) + 1):
        t = t0 + i / fps
        for a in range(len(names)):
            for b in range(a + 1, len(names)):
                A, B = names[a], names[b]
                lim = allowed.get((A, B), allowed.get((B, A), 0.8))
                d = math.dist(tracks[A].at(t), tracks[B].at(t))
                if d < min(lim, 0.45) or d < lim - 1e-9:
                    out.append(Issue("MAJOR" if d < 0.45 else "MINOR", "bodies", f"{A}/{B} {d:.2f} m apart (min {lim})", t))
    return out[:20]


# ------------------------------------------------------------------ 5. an aerial duel: the winner really wins it
def check_aerial(ball, t, winner, loser, tracks, facing=None, lift=None):
    facing, lift = facing or {}, lift or {}

    def gap(n):
        tr = tracks[n]
        h, v = body.miss(ball.at(t), tr.at(t), _facing(tr, t, facing.get(n)), "head", lift.get(n, lambda _t: 0.0)(t))
        return math.hypot(h, v)
    gw, gl = gap(winner), gap(loser)
    if gw >= gl:
        return [Issue("CRITICAL", "aerial", f"{winner} should win the header but the ball is closer to {loser}'s head "
                                            f"({gl:.2f} m vs {gw:.2f} m)", t)]
    if lift and lift.get(winner, lambda _t: 0)(t) <= lift.get(loser, lambda _t: 0)(t):
        return [Issue("MAJOR", "aerial", f"{winner} wins the header but does not jump higher than {loser}", t)]
    return []


# ------------------------------------------------------------------ 6. the action happens on its words
def check_sync(events, words, lead=0.5, lag=0.35):
    """events: [(screen_time, word)]: the action that the voice names, and the word it must land on.
    words: [(word, screen_start)] of the voice track (Scribe timings, already on the episode clock).
    The action may come up to `lead` s BEFORE the word (the viewer sees it, then the narrator names it, like a
    commentator) and at most `lag` s after it (the word announcing something that has not happened yet reads as a
    mistake). EP18's v2 had the catch 0.6 s and the shot 1.1 s after their words; both were caught in QA."""
    out = []
    for et, w in events:
        cands = [s for ww, s in words if ww.lower().strip(".,!?…\"'“”") == w.lower()]
        if not cands:
            out.append(Issue("MINOR", "sync", f"word '{w}' not in the voice track", et))
            continue
        s = min(cands, key=lambda s: abs(s - et))
        if not (s - lead <= et <= s + lag):
            out.append(Issue("CRITICAL", "sync", f"'{w}' is spoken at {s:.2f} s but the action is at {et:.2f} s "
                                                 f"({et - s:+.2f} s)", et))
    return out


# ------------------------------------------------------------------ 7. the action is on screen
SAFE = (40, 200, 680, 1088)      # 720x1280 frame: under the caption band, above TikTok's own UI (bottom 15 %)


def check_on_screen(points, safe=SAFE):
    """points: [(t, label, (sx, sy))] screen positions (after the zoom) of things the viewer must see at t:
    the ball at a contact, the scorer, the keeper's hands. Use the shot's own camera to project them."""
    out = []
    x0, y0, x1, y1 = safe
    for t, label, (x, y) in points:
        if not (x0 <= x <= x1 and y0 <= y <= y1):
            out.append(Issue("MAJOR", "off_screen", f"{label} at ({x:.0f}, {y:.0f}) is outside the safe frame", t))
    return out


def report(issues, title=""):
    order = {"CRITICAL": 0, "MAJOR": 1, "MINOR": 2}
    issues = sorted(issues, key=lambda i: (order[i.level], i.t or 0))
    head = f"== {title}: " if title else "== "
    crit = sum(i.level == "CRITICAL" for i in issues)
    maj = sum(i.level == "MAJOR" for i in issues)
    print(f"{head}{crit} critical, {maj} major, {len(issues) - crit - maj} minor")
    for i in issues:
        print("  ", i)
    return crit == 0 and maj == 0
