"""FBS 1.0 · bridge from the motion model to the EXISTING sprite engine (ep6/src/style.person via each episode's sprite()).

Nothing in the engine changes. Scene code asks this module what to pass to sprite() and where to draw it:

    from fbs import Track, sprites
    LEO = Track([(0, 5, 17), (1.2, 5, 17), (3.0, 2, 24)], "LEO")          # waits, then runs (eases in and out)
    kw, dy = sprites.run_kwargs(LEO, t, seed="LEO")
    sp = sprite("LEO", c, face, **kw)
    acts.append((*LEO.at(t), sp, dy, 1.6))                                # dy: lift in metres (jump / bob)

What it fixes compared to EP18's team():
  - phase = t * 2.8 for everybody → feet cycle at the same rate whether he jogs or sprints (skating). Here the
    phase comes from the DISTANCE covered (Track.cycles), so the feet stay planted at any speed;
  - pose "run" switched on at v > 1.2 m/s with a full stride at once. Here the stride grows with speed
    ("walk" uses a smaller phase swing through the same run pose) and an idle player stands;
  - no vertical bob: a runner rises a little on each push-off (two bobs per cycle), more when sprinting.
"""
import math

from . import body, motion


def _seed_offset(seed):
    return (sum(map(ord, seed)) % 7) * .13 if seed else 0.0          # deterministic, like EP18's team()


def run_kwargs(track, t, facing=None, seed=""):
    """(kwargs for sprite(), lift in metres). kwargs has pose and phase; never face/view (the scene knows the camera)."""
    s = track.state(t, facing)
    # stand or move: the majority of 5 samples over ±2 frames, so speed hovering at the threshold (a turn through
    # zero, a slow start) changes the pose once, never for a single frame
    idle = sum(track.state(t + d / 30, facing)["gait"] == "idle" for d in (-2, -1, 0, 1, 2))
    if idle >= 3:
        return dict(pose="stand"), 0.0
    if s["gait"] == "idle":
        s = dict(s, gait="walk")
    phase = track.cycles(t) + _seed_offset(seed)
    if s["gait"] == "walk":
        # the engine's run legs are offset by round(2 sin(2π phase)) px; a walk takes half that stride: pick the
        # phase whose sine is half the running one (same rhythm, legs swing ±1 px instead of ±2)
        phase = math.asin(.5 * math.sin(phase * math.tau)) / math.tau
    bob = bob_height(s["speed"], track.cycles(t))
    return dict(pose="run", phase=phase % 1.0), bob


def bob_height(speed, cycles):
    """vertical rise of the body (m): two push-offs per cycle, 0 at walking pace, about 5 cm at a sprint"""
    amp = max(0.0, min(.05, (speed - 2.0) * .008))
    return amp * abs(math.sin(cycles * math.tau))


def jump_lift(t, t0, **kw):
    """(lift m, pose hint) for a header / keeper jump: the crouch dips, the flight is a parabola, the landing squashes.
    Use the lift as the actor's y and the hint to switch poses (crouch: 'ready', flight: 'catch'/'head', land: 'ready')."""
    y, ph, squash = motion.jump(t, t0, **kw)
    return y, ph


def screen_lean_px(track, t, px_per_m, facing=None):
    """how many screen pixels to shift the HEAD relative to the feet for the lean (accelerating = forward along the
    run, braking = back). The 24x39 sprite cannot rotate; scene code can shear the top half by this much."""
    s = track.state(t, facing)
    if s["gait"] == "idle":
        return 0.0
    return math.tan(math.radians(s["lean"])) * body.HEIGHT * .6 * px_per_m
