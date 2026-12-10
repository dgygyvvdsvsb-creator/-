"""FBS 1.0 — where a player's body parts are, in pitch metres, so a touch can be checked against them.

Matches the series' sprites drawn with height_m = 1.6 (persp.sprite_at): head top at 1.6 m.
The ball centre touches a part when it is about one ball radius away from that part's surface; the tolerances below
are generous on purpose (a pixel sprite is not exact), but a ball on the WRONG player is always far outside them.
"""
import math

from .ball import R

HEIGHT = 1.6
PART = {                  # (forward m, height m of the ball centre at contact, horizontal tol, vertical tol)
    "foot": (0.30, R, 0.45, 0.30),
    "instep": (0.35, R, 0.45, 0.30),
    "thigh": (0.30, 0.65, 0.40, 0.30),
    "chest": (0.22, 1.15, 0.40, 0.30),
    "head": (0.05, HEIGHT + R, 0.35, 0.30),
    "hands": (0.35, 1.05, 0.50, 0.45),      # a keeper's catch in front of the chest
    "hands_high": (0.15, 2.05, 0.50, 0.45),
    "palm": (0.40, 0.90, 0.60, 0.70),       # a diving save: anywhere along the stretched arm
    "dive_low": (0.75, 0.20, 0.45, 0.35),   # a low diving catch, facing = the dive direction: hands at arm's length
                                            # beyond the head, on the ball at the grass (EP19 s15)
}


def part_point(pos, facing_deg, part, lift=0.0, side=0.0):
    """centre of the ball when it touches `part` of a player standing at pos (x, z), chest toward facing_deg
    (0 = +Z, 90 = +X), lifted `lift` m off the grass (a jump). side: + = his right foot/hand."""
    fwd, y, _, _ = PART[part]
    a = math.radians(facing_deg or 0.0)
    fx, fz = math.sin(a), math.cos(a)
    rx, rz = fz, -fx                     # his right
    s = 0.15 * side if part in ("foot", "instep", "hands", "palm") else 0.0
    return pos[0] + fx * fwd + rx * s, pos[1] + fz * fwd + rz * s, y + lift


def miss(ball_p, pos, facing_deg, part, lift=0.0):
    """(horizontal miss, vertical miss) of the ball against the part; both <= the part's tolerances = a real touch.
    The side (left/right foot or hand) is free: the horizontal miss is measured to the nearer side."""
    _, _, th, tv = PART[part]
    best = None
    for side in (-1.0, 0.0, 1.0):
        x, z, y = part_point(pos, facing_deg, part, lift, side)
        h = math.hypot(ball_p[0] - x, ball_p[1] - z)
        if best is None or h < best[0]:
            best = (h, abs(ball_p[2] - y))
    return best


def touches(ball_p, pos, facing_deg, part, lift=0.0):
    _, _, th, tv = PART[part]
    h, v = miss(ball_p, pos, facing_deg, part, lift)
    return h <= th and v <= tv
