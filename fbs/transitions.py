"""FBS · animation state transitions: which pose may follow which, how long a pose must last, and a recorder that
logs every drawn pose per frame so a scene can be checked BEFORE the full render.
Rules: rules/PLAYER_MOVEMENT_RULES.md (transitions)."""
from .checks import Issue

# direct transitions that need no in-between pose (both ways unless noted)
ALLOWED = {
    ("stand", "run"), ("stand", "ready"), ("ready", "run"), ("ready", "catch"), ("ready", "reach"),
    ("ready", "dive"), ("dive", "lying"), ("lying", "stand"), ("lying", "ready"), ("catch", "hold"),
    ("hold", "stand"), ("hold", "run"), ("run", "kick"), ("run", "kickL"), ("stand", "kick"), ("stand", "kickL"),
    ("kick", "stand"), ("kickL", "stand"), ("ready", "stand"), ("reach", "dive"), ("reach", "ready"),
    ("stand", "hurt"), ("run", "hurt"), ("hurt", "lying"), ("catch", "stand"), ("ready", "hold"),
    ("stand", "celebrate"), ("run", "celebrate"),
    # EP19: a slide tackle and a keeper getting up with the ball he held on the grass
    ("run", "slide"), ("slide", "sit"), ("stand", "point"), ("celebrate", "stand"), ("sit", "stand"), ("lying", "sit"), ("sit", "hold"), ("dive", "lying"),
    # EP19 render 3: the keeper's take-off in-between (set -> tilted -> dive), #3 dropping his eyes to the grass
    ("ready", "takeoff"), ("takeoff", "dive"), ("stand", "head_down"),
}
MIN_FRAMES = 2            # a pose shown for one frame only reads as a flicker


def _ok(a, b):
    return a == b or (a, b) in ALLOWED or (b, a) in ALLOWED


class Recorder:
    """rec.log(frame, name, pose, face) inside the scene code (team19 does it); rec.check() afterwards"""

    def __init__(self):
        self.rows = {}

    def log(self, frame, name, pose, face=None):
        self.rows.setdefault(name, []).append((frame, pose, face))

    def check(self, fps=30, cuts=()):
        """cuts: frames where the shot changes (a pose may change freely across a cut)"""
        out = []
        cuts = set(cuts)
        for name, rows in self.rows.items():
            rows.sort()
            run_start = 0
            for i in range(1, len(rows)):
                f0, p0, d0 = rows[i - 1]
                f1, p1, d1 = rows[i]
                if f1 != f0 + 1 or f1 in cuts:
                    run_start = i
                    continue
                if p1 != p0:
                    if not _ok(p0, p1):
                        out.append(Issue("MAJOR", "jump_pose", f"{name}: {p0} -> {p1} without an in-between pose",
                                         f1 / fps))
                    held = i - run_start
                    if held < MIN_FRAMES and i > MIN_FRAMES:
                        out.append(Issue("MAJOR", "flicker", f"{name}: '{p0}' shown for {held} frame(s)", f1 / fps))
                    run_start = i
                if d0 and d1 and d0 != d1 and p0 == p1 == "run":
                    out.append(Issue("MINOR", "turn_flip", f"{name} flips {d0} -> {d1} while running", f1 / fps))
        return out
