"""FBS · tactical GEOMETRY checks (no AI: the director places the players, this only measures the picture).

Every function takes a snapshot: {name: (x, z)} of all players, plus a team map {name: "G" / "P"}.
Rules: rules/TACTICS_AND_TEAM_RULES.md.
"""
import math

from .checks import Issue


def lane_blocker(a, b, others, width=1.0):
    """the player among `others` who stands in the passing lane a -> b (within `width` m of the segment, between
    the two ends), or None. a, b: (x, z)."""
    ax, az = a
    bx, bz = b
    L2 = (bx - ax) ** 2 + (bz - az) ** 2
    best = None
    for n, (x, z) in others.items():
        if L2 < 1e-9:
            continue
        k = ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L2
        if not 0.08 < k < 0.92:
            continue
        d = math.hypot(x - (ax + k * (bx - ax)), z - (az + k * (bz - az)))
        if d < width and (best is None or d < best[1]):
            best = (n, d)
    return best[0] if best else None


def clusters(snap, radius=3.0, size=3, allowed=()):
    """groups of `size`+ players all within `radius` m of one of them (allowed: names that may crowd, e.g. a duel)"""
    out = []
    for n, p in snap.items():
        near = sorted(m for m, q in snap.items() if math.dist(p, q) < radius)
        if len(near) >= size and not set(near) <= set(allowed) and near not in out:
            out.append(near)
    return [g for g in out if not any(set(g) < set(h) for h in out)]     # only the largest group, not its parts


def team_shape(snap, team, side, keeper):
    """(depth, width) of one team's outfield players in metres"""
    pts = [p for n, p in snap.items() if team.get(n) == side and n != keeper]
    if len(pts) < 2:
        return 0.0, 0.0
    return max(p[1] for p in pts) - min(p[1] for p in pts), max(p[0] for p in pts) - min(p[0] for p in pts)


def check_snapshot(snap, team, keepers, t, owner=None, allowed=(), max_depth=20.0, min_width=6.0):
    """the rules that can be measured on one frame: no crowd of 3+ without a duel; each team's outfield block not
    deeper than max_depth (compact) and not narrower than min_width when it has the ball (width)."""
    out = []
    for g in clusters(snap, allowed=allowed):
        out.append(Issue("MAJOR", "crowd", f"{', '.join(g)} within 3 m of each other", t))
    for side, keeper in keepers.items():
        depth, width = team_shape(snap, team, side, keeper)
        if depth > max_depth:
            out.append(Issue("MINOR", "stretched", f"team {side} outfield {depth:.1f} m deep (> {max_depth})", t))
        if owner is not None and team.get(owner) == side and width < min_width:
            out.append(Issue("MINOR", "narrow", f"team {side} in possession only {width:.1f} m wide", t))
    return out


def expect_blocked(snap, passer, receiver, blocker, team, t, width=1.0):
    """the script says `blocker` closes the pass passer -> receiver: check that the picture shows it"""
    opp = {n: p for n, p in snap.items() if team.get(n) != team.get(passer)}
    who = lane_blocker(snap[passer], snap[receiver], opp, width)
    if who != blocker:
        return [Issue("CRITICAL", "lane", f"script: {blocker} closes {passer} -> {receiver}; picture: "
                                          f"{who or 'nobody'} is in the lane", t)]
    return []


def expect_open(snap, passer, receiver, team, t, width=1.0):
    """the script says the pass passer -> receiver is on: nobody of the other team in the lane"""
    opp = {n: p for n, p in snap.items() if team.get(n) != team.get(passer)}
    who = lane_blocker(snap[passer], snap[receiver], opp, width)
    return [Issue("CRITICAL", "lane", f"script: {passer} -> {receiver} is open; picture: {who} is in the lane", t)] \
        if who else []
