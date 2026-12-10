"""FBS 1.0 — the ball: one timeline of physical segments, every touch named (who, which body part).

Pure maths, no drawing. Pitch metres, Y up; y is the height of the ball's CENTRE above the grass (resting = R).
A Ball is built in time order from events:
    b = Ball(x, z)                                  # resting at kick-off
    b.roll(t, (x, z), T, who="N8", part="foot")     # ground pass / shot along the grass (friction slows it)
    b.fly(t, (x, z, y), T, who="KAI", part="foot")  # lofted ball on a gravity arc to a point in the air
    b.bounce_out(e=.55)                             # it lands: bounces with restitution, then rolls and stops
    b.control(t, who, part)                         # trapped dead at a body part (chest, foot) or caught (hands)
Every segment remembers the touch that started it, so the checks can ask: was the ball really at that player's
foot / head / hands at that moment?

Audit of EP18: each scene had its own hand-made ball function (ball7, ball9, ball14, ball16 ...), with the contact
point computed separately from the players. Twice the contact landed on the wrong player (the header on Dante) or
before/after the voice. Here the contact is data, so it can be checked automatically.
"""
import math

G = 9.81
R = 0.11                  # ball radius (m)
GRASS_DECEL = 2.2         # m/s², a pass rolling on short wet grass (stylised: readable on a 40 m pitch)

# speeds that read right on screen (m/s); a check flags anything outside
SPEED = {
    "dribble_touch": (2.0, 9.0),
    "heavy_touch": (1.5, 6.0),       # a first touch that bounces away from the receiver (EP19 #3)
    "short_pass": (6.0, 15.0),
    "long_pass": (10.0, 24.0),
    "shot": (13.0, 30.0),
    "header": (4.0, 14.0),
    "punt": (14.0, 28.0),
}


class Seg:
    def __init__(self, t0, t1, kind, fn, who=None, part=None, label=None):
        self.t0, self.t1, self.kind, self.fn = t0, t1, kind, fn
        self.who, self.part, self.label = who, part, label

    def at(self, t):
        return self.fn(min(max(t, self.t0), self.t1))


class Ball:
    def __init__(self, x, z, t=0.0, owner=None):
        self.segs = []
        self.touches = []                         # (t, who, part, label)
        self._end = (t, (x, z, R), (0.0, 0.0, 0.0))
        self.owner = owner

    # ------------------------------------------------------------------ building
    def _push(self, seg, end_pos, end_vel):
        t_prev = self._end[0]
        if seg.t0 > t_prev + 1e-9:                # idle gap: the ball lies (or is held) where it was
            p = self._end[1]
            self.segs.append(Seg(t_prev, seg.t0, "rest", lambda t, p=p: p, label="rest"))
        self.segs.append(seg)
        self._end = (seg.t1, end_pos, end_vel)

    def _touch(self, t, who, part, label):
        if who:
            self.touches.append((t, who, part, label))

    def roll(self, t0, to, T, who=None, part="foot", arrive=0.35, label="pass"):
        """along the grass from where the ball is to `to` (x, z) in T seconds; it arrives at `arrive` x its start
        speed (constant deceleration). Returns the start speed (m/s)."""
        x0, z0, _ = self._end[1]
        D = math.hypot(to[0] - x0, to[1] - z0)
        v0 = 2 * D / (T * (1 + arrive)) if T > 0 else 0.0
        a = (v0 - arrive * v0) / T if T > 0 else 0.0
        ux, uz = ((to[0] - x0) / D, (to[1] - z0) / D) if D > 1e-9 else (0.0, 0.0)

        def fn(t, x0=x0, z0=z0, t0=t0):
            u = t - t0
            s = v0 * u - a * u * u / 2
            return x0 + ux * s, z0 + uz * s, R
        self._touch(t0, who, part, label)
        v1 = arrive * v0
        self._push(Seg(t0, t0 + T, "roll", fn, who, part, label), (to[0], to[1], R), (ux * v1, uz * v1, 0.0))
        return v0

    def heavy_touch(self, t0, who, to, T=0.7, part="foot"):
        """a first touch that does not kill the ball: it bounces off the foot and rolls `to` (x, z), dying almost
        to a stop (arrive 0.15). The receiver has to chase it: a visible mistake, not a pass."""
        return self.roll(t0, to, T, who=who, part=part, arrive=0.15, label="heavy_touch")

    def fly(self, t0, to, T, who=None, part="foot", label="lofted"):
        """a gravity arc from where the ball is to `to` (x, z, y) in T seconds. Returns (speed at launch, apex y)."""
        x0, z0, y0 = self._end[1]
        x1, z1, y1 = to
        vx, vz = (x1 - x0) / T, (z1 - z0) / T
        vy = (y1 - y0) / T + G * T / 2

        def fn(t, t0=t0):
            u = t - t0
            return x0 + vx * u, z0 + vz * u, y0 + vy * u - G * u * u / 2
        self._touch(t0, who, part, label)
        self._push(Seg(t0, t0 + T, "air", fn, who, part, label), (x1, z1, y1), (vx, vz, vy - G * T))
        apex = y0 + vy * vy / (2 * G) if vy > 0 else y0
        return math.sqrt(vx * vx + vz * vz + vy * vy), apex

    def bounce_out(self, e=0.55, mu=0.75, stop_speed=0.4, max_bounces=4):
        """the ball is in the air at the end of the last segment and falls to the grass: bounces (vertical speed x e,
        horizontal x mu on each impact), then rolls with grass friction until it stops."""
        t, (x, z, y), (vx, vz, vy) = self._end
        if y > R:                                        # finish the fall
            a, b, c = -G / 2, vy, y - R
            u = (-b - math.sqrt(b * b - 4 * a * c)) / (2 * a)
            self._ballistic(t, (x, z, y), (vx, vz, vy), u, "fall")
            t, (x, z, y), (vx, vz, vy) = self._end
        for _ in range(max_bounces):
            vy = -vy * e
            vx, vz = vx * mu, vz * mu
            if vy < 1.0:
                break
            u = 2 * vy / G
            self._ballistic(t, (x, z, R), (vx, vz, vy), u, "bounce")
            t, (x, z, y), (vx, vz, vy) = self._end
        v = math.hypot(vx, vz)
        if v > stop_speed:
            T = v / GRASS_DECEL
            D = v * T / 2
            self.roll(t, (x + vx / v * D, z + vz / v * D), T, who=None, arrive=0.0, label="roll out")
        return self._end[1]

    def _ballistic(self, t0, p, v, T, label):
        (x0, z0, y0), (vx, vz, vy) = p, v

        def fn(t, t0=t0):
            u = t - t0
            return x0 + vx * u, z0 + vz * u, max(R, y0 + vy * u - G * u * u / 2)
        end = (x0 + vx * T, z0 + vz * T, R)
        self._push(Seg(t0, t0 + T, "air", fn, label=label), end, (vx, vz, vy - G * T))

    def control(self, t, who, part="foot", at=None, label="control"):
        """the ball is stopped at a body part at t (a trap, a chest control, a catch). `at` = (x, z, y) where it is
        stopped (default: where the last segment brings it)."""
        p = at or self.at(t)
        self._touch(t, who, part, label)
        self._push(Seg(t, t, "rest", lambda tt, p=p: p, who, part, label), p, (0.0, 0.0, 0.0))
        self.owner = who

    def carry(self, t0, t1, fn, who, part="hands", label="held"):
        """the ball goes where a body part takes it (held by a keeper, a dribble computed elsewhere). fn(t) -> x, z, y"""
        self._touch(t0, who, part, label)
        self._push(Seg(t0, t1, "carry", fn, who, part, label), fn(t1), (0.0, 0.0, 0.0))

    def dribble(self, track, t0, t1, who, every=0.45, lead=0.45, part="foot"):
        """dribbling as SEPARATE touches: at each touch the ball is pushed ahead of the runner to where he will be
        at the next touch plus `lead` metres along his run; it rolls there and slows down; he catches it up.
        every: seconds between touches (0.25–0.9 running, 0.35–1.3 walking: see checks.check_dribble).
        Returns the touch times."""
        times, t = [], t0
        while t < t1 - 1e-6:
            times.append(t)
            t = min(t1, t + every)
        times.append(t1)
        for a, b in zip(times, times[1:]):
            px, pz = track.at(b)
            vx, vz = track.vel(b)
            v = math.hypot(vx, vz)
            ux, uz = (vx / v, vz / v) if v > .2 else (0.0, 0.0)
            self.roll(a, (px + ux * lead, pz + uz * lead), b - a, who=who, part=part, arrive=0.45, label="dribble touch")
        self.owner = who
        return times[:-1]

    # ------------------------------------------------------------------ reading
    def at(self, t):
        for s in self.segs:
            if s.t0 <= t <= s.t1:
                return s.at(t)
        if not self.segs or t < self.segs[0].t0:
            return self.segs[0].at(self.segs[0].t0) if self.segs else self._end[1]
        return self._end[1]

    def vel(self, t, dt=1 / 120):
        a, b = self.at(t - dt), self.at(t + dt)
        return tuple((q - p) / (2 * dt) for p, q in zip(a, b))

    def segment(self, t):
        for s in self.segs:
            if s.t0 <= t <= s.t1:
                return s
        return None

    def end_time(self):
        return self._end[0]

    def path_length(self, t0, t1, dt=1 / 120):
        """for the spin: rolling angle = path length / R"""
        L, prev, t = 0.0, self.at(t0), t0
        while t < t1 - 1e-9:
            t = min(t1, t + dt)
            cur = self.at(t)
            L += math.dist(prev, cur)
            prev = cur
        return L
