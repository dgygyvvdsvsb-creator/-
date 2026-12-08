"""Supporting players come alive: a light, separate motion layer for everyone who is NOT the hero.

The hero's whole-body kick (cine.kick_body / draw_body_kick) is not touched. Supporting players are posed with a much
simpler rig (no strike mechanics): idle breathing and weight shift, small foot adjustments, head that follows the
ball, a ready stance, side-steps and runs with planted feet. They are drawn with the same sprite-part renderer, so
they keep exactly their own sprites (any person(): front or back view). Every player gets his own rhythm (seeded),
so the team never moves in one synchronous loop.

Nothing in EP1-EP17 imports this file.
"""
import math
import random

from PIL import Image

from style import lerp, clamp, ease_in_out
from cine import (body_parts, stand_body, draw_body_kick, body_to_cam, _ik, _add, _norm, PX_M, THIGH, SHIN, ARM1,
                  ARM2, HIP_W, SHO_W, WAIST, TORSO, HEAD, L_LEG)

UP = [0.0, 1.0, 0.0]


def life_parts(sprite, bare=None):
    """the hero's part cut, with two additions for other characters (same pixels, nothing redrawn):
    - the head crop is as wide as the sprite: curly, spiky or capped hair sticks out of the hero's head box;
    - gloves (keepers): bare = the same character without gloves. The shirt comes from `bare`, and every pixel the
      gloves add (the difference between the two sprites) goes to the forearm, so a glove always moves with its hand."""
    p = dict(body_parts(bare or sprite))
    p["head"] = sprite.crop((0, 0, 24, 18))
    if bare is not None:
        g, b = sprite.load(), bare.load()
        for side, x0, x1 in (("L", 0, 7), ("R", 17, 24)):
            fa = Image.new("RGBA", (x1 - x0, 7), (0, 0, 0, 0))      # + row 28: the gloves' bottom outline
            q = fa.load()
            core = (2, 6) if side == "L" else (18, 22)
            for y in range(22, 29):
                for x in range(x0, x1):
                    if g[x, y] != b[x, y] or core[0] <= x < core[1]:
                        q[x - x0, y - 22] = g[x, y]
            p["fa" + side] = fa
    return p


class Player:
    """one supporting player.
    make(view, pose, look) -> sprite: the character's own sprite function (e.g. lambda **kw: E.kai(**kw)).
    view: "back" (faces +Z, away from the camera) or "front" (faces the camera).
    path(t) -> (X, Z): where he stands at clip time t (a constant for an idle player).
    stance(t) -> 0..1: 0 relaxed, 1 ready (knees bent, feet wider, arms out, leaning in).
    look_at(t) -> (X, Z) or None: what his eyes follow (the ball, the passer)."""

    def __init__(self, make, view, path, T, stance=lambda t: 0.0, look_at=None, seed=1, run_speed=2.2, gloves=False):
        self.view, self.path, self.stance, self.look_at = view, path, stance, look_at
        self.face = 1.0 if view == "back" else -1.0           # +Z or toward the camera (-Z)
        bare = make(view=view, pose="stand", gloves=False) if gloves else None
        self.parts = life_parts(make(view=view, pose="stand"), bare)
        self.arm2 = ARM2 + (PX_M if gloves else 0.0)          # a gloved hand ends 1 px lower (the glove's outline)
        self.heads = {k: life_parts(make(view=view, pose="stand", look=k))["head"] for k in (-1, 0, 1)}
        rng = random.Random(seed)
        # his own rhythm: no two players breathe, sway or glance together
        self.sway_T, self.sway_ph = rng.uniform(2.3, 3.7), rng.uniform(0, math.tau)
        self.breath_T, self.breath_ph = rng.uniform(2.8, 4.4), rng.uniform(0, math.tau)
        self.arm_ph = rng.uniform(0, math.tau)
        self.lag = rng.uniform(.10, .22)                       # how late his eyes follow
        self.T = T
        self.steps = self._schedule(rng, run_speed)

    # ---------------------------------------------------------------- feet: planted, never sliding
    def _home(self, t, side):
        """where a foot wants to be at time t: beside the pelvis line, wider in the ready stance"""
        X, Z = self.path(t)
        half = lerp(HIP_W, HIP_W + .07, self.stance(t))
        return [X + side * half, 0.0, Z]

    def _schedule(self, rng, run_speed):
        """a list per foot of (t_lift, t_land, from, to): steps are taken when the body has moved away from a foot
        (walking, side-steps, a run) or the stance changed; an idle player also shifts a foot now and then"""
        dt = 1 / 120
        feet = {-1: self._home(0.0, -1), 1: self._home(0.0, 1)}
        busy = {-1: -1.0, 1: -1.0}
        steps = {-1: [], 1: []}
        nxt_fidget = rng.uniform(.8, 2.0)
        t = 0.0
        last = 1
        while t < self.T + 1.0:
            p0, p1 = self.path(t), self.path(t + .12)
            speed = math.dist(p0, p1) / .12
            running = speed > 1.2
            dur = .30 if speed < 1.0 else (.24 if not running else .20)
            for side in (-last, last):
                if t < busy[side] or (not running and (t < busy[-1] or t < busy[1])):
                    continue                                   # walking: one foot in the air at a time; running: flight
                aim = self._home(t + dur * (.5 if speed < .3 else 1.0), side)
                if speed > .3:                                 # moving: land ahead along the way
                    aim = [aim[0] + (p1[0] - p0[0]) / .12 * dur * .5, 0.0, aim[2] + (p1[1] - p0[1]) / .12 * dur * .5]
                off = math.dist(feet[side], aim)
                if off > (.04 if speed < .3 else .08):
                    steps[side].append((t, t + dur, feet[side][:], aim))
                    feet[side] = aim
                    busy[side] = t + dur
                    last = side
                    break
            if speed < .3 and t > nxt_fidget and t > max(busy.values()) + .3:     # a small idle adjustment
                side = rng.choice((-1, 1))
                h = self._home(t, side)
                aim = [h[0] + rng.uniform(-.04, .04), 0.0, h[2] + rng.uniform(-.05, .05)]
                steps[side].append((t, t + .30, feet[side][:], aim))
                feet[side] = aim
                busy[side] = t + .30
                nxt_fidget = t + rng.uniform(1.8, 3.5)
            t += dt
        return steps

    def foot(self, t, side):
        pos = self._home(0.0, side)
        for t0, t1, a, b in self.steps[side]:
            if t < t0:
                break
            if t >= t1:
                pos = b
                continue
            u = (t - t0) / (t1 - t0)
            h = ease_in_out(clamp((u - .15) / .70))           # rises before it travels, stops before it lands
            lift = .06 * math.sin(math.pi * u) * (1.0 if math.dist(a, b) > .12 else .5)
            return [a[0] + (b[0] - a[0]) * h, lift, a[2] + (b[2] - a[2]) * h]
        return pos

    # ---------------------------------------------------------------- the pose
    def gaze(self, t):
        """-1 / 0 / 1: head turned to the screen-left / straight / screen-right toward what he follows"""
        if not self.look_at:
            return 0
        X, Z = self.path(t)
        tx, tz = self.look_at(t - self.lag)
        dx, dz = tx - X, tz - Z
        ang = math.degrees(math.atan2(dx, dz * self.face))     # angle of the target off the way he faces
        if self.view == "back":                                # target behind him: he looks over the shoulder
            if abs(ang) < 20:
                return 0
            return 1 if dx > 0 else -1
        return 0 if abs(dx) < .6 else (1 if dx > 0 else -1)

    def rig(self, t):
        X, Z = self.path(t)
        st = self.stance(t)
        f = [0.0, 0.0, self.face]                              # the way he faces
        sway = .022 * math.sin(math.tau * t / self.sway_T + self.sway_ph) * (1 - .6 * st)
        breath = .008 * math.sin(math.tau * t / self.breath_T + self.breath_ph)
        fl, fr = self.foot(t, -1), self.foot(t, 1)
        # a foot in the air never goes further than the leg reaches from its hip (it is pulled in, never stretched)
        def reach(ft, hx):
            hip = [hx, L_LEG * .985, (fl[2] + fr[2]) / 4 + Z / 2]
            if ft[1] <= 0.0:
                return ft
            d = math.dist(hip, ft)
            r = .97 * L_LEG
            return ft if d <= r else [hip[i] + (ft[i] - hip[i]) * r / d for i in range(3)]
        fl, fr = reach(fl, X - HIP_W), reach(fr, X + HIP_W)
        # weight over the support: the pelvis drifts toward a planted foot when the other one is in the air
        wx = (fl[0] + fr[0]) / 2
        if fl[1] > .005:
            wx = lerp(wx, fr[0], .35)
        if fr[1] > .005:
            wx = lerp(wx, fl[0], .35)
        p0, p1 = self.path(t), self.path(t + .1)
        speed = math.dist(p0, p1) / .1
        bob = .02 * abs(math.sin(math.tau * t * 1.6)) if speed > 1.0 else 0.0
        crouch = .05 * st + .02 * clamp(speed / 3)
        pel = [lerp(X, wx, .6) + sway, L_LEG * .985 - crouch + breath - bob, (fl[2] + fr[2]) / 2 * .5 + Z * .5]
        hk, hp = [pel[0] + HIP_W, pel[1], pel[2]], [pel[0] - HIP_W, pel[1], pel[2]]
        # legs: a foot can't be further than the leg; the pelvis sinks instead (knees bend)
        drop = 0.0
        for h_, ft in ((hk, fr), (hp, fl)):
            d = math.hypot(h_[0] - ft[0], h_[2] - ft[2])
            r = .985 * L_LEG
            if d < r:
                drop = max(drop, (h_[1] - ft[1]) - math.sqrt(r * r - d * d))
        pel[1] -= drop; hk[1] -= drop; hp[1] -= drop
        knee_pole = _norm(_add(f, UP, .2))
        kr, kl = _ik(hk, fr, THIGH, SHIN, knee_pole), _ik(hp, fl, THIGH, SHIN, knee_pole)
        # torso: leans into the ready stance and into a run, a little counter-sway
        lean_f = math.radians(4 + 10 * st + 8 * clamp(speed / 3))
        lean_s = -sway * 2.5
        waist = _add(pel, UP, WAIST)
        vx = p1[0] - p0[0]
        tdir = _norm([math.sin(lean_s) + vx * .8, math.cos(lean_f), f[2] * math.sin(lean_f)])
        neck = _add(waist, tdir, TORSO)
        head = _add(neck, tdir, HEAD)
        sx = lambda col: neck[0] + (col - 12.0) * PX_M
        shL, shR = [sx(5.0), neck[1], neck[2]], [sx(19.0), neck[1], neck[2]]
        # arms: hang like the sprite's; out and forward when ready; swing against the legs in a run
        swing = .10 * clamp(speed / 3) * math.sin(math.tau * t * 1.6 + self.arm_ph)
        drift = .012 * math.sin(math.tau * t / (self.sway_T * .8) + self.arm_ph)
        hand = lambda sh, side, ph: [sh[0] + side * (PX_M * .5 + .11 * st + drift),
                                     sh[1] - (ARM1 + self.arm2) * lerp(.99, .78, st),
                                     sh[2] + f[2] * (.10 * st) + side * ph * f[2]]
        haL, haR = hand(shL, -1, swing), hand(shR, 1, -swing)
        out = lambda side: _norm([side * 1.0, -.2, -f[2] * .5])
        elL, elR = _ik(shL, haL, ARM1, self.arm2, out(-1)), _ik(shR, haR, ARM1, self.arm2, out(1))
        return {"hip": hk, "knee": kr, "toe": fr, "contact": fr, "phip": hp, "pknee": kl, "pfoot": fl,
                "pelvis": pel, "waist": waist, "neck": neck, "head": head, "shL": shL, "shR": shR,
                "elL": elL, "elR": elR, "haL": haL, "haR": haR, "look": 0.0, "look_side": self.gaze(t)}

    def draw(self, img, yc, t, stats=None):
        """draw him through the (turned) camera yc at clip time t"""
        rc = body_to_cam(self.rig(t), yc)
        rc["look_side"] = self.gaze(t)
        draw_body_kick(img, yc.flat(), self.parts, rc, heads=self.heads, stats=stats)
