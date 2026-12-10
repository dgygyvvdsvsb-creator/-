"""FBS 1.0 — player movement: from storyboard waypoints to a body state every frame.

Pure maths, no drawing. Works in pitch metres (X sideways, Z along the pitch, Y up), the same space as
ep6/persp.py and ep18/storyboard/positions.py. Nothing in EP1-EP18 imports this file.

Why this exists (audit of EP18): players moved by linear interpolation between waypoints (velocity jumps at every
waypoint, no acceleration or braking), and the run cycle was `phase = t * 2.8` — independent of the distance covered,
so feet slide whenever the speed is not the one the cycle was tuned for. Here:
  - the path is smoothed (continuous velocity, holds come to a real stop);
  - the gait phase is driven by DISTANCE (one cycle = two steps), so feet never skate;
  - every frame gets a movement mode (idle / walk / run / sprint, accelerating, braking, turning, backpedal,
    sidestep) and a body lean that follows the acceleration.
"""
import math

FPS = 30
G = 9.81

# gait by speed (m/s)                      walk   jog    run    sprint
GAIT_LIMITS = [("idle", 0.3), ("walk", 2.0), ("jog", 4.5), ("run", 6.5), ("sprint", 99.0)]
MAX_SPEED = 8.5           # m/s, youth sprint (same as positions.MAX_RUN)
MAX_ACCEL = 6.0           # m/s², first steps of a sprint
MAX_DECEL = 8.0           # m/s², hard stop with a planted foot
FIRST_STEP_ACCEL = 9.0    # m/s², the PEAK a smooth start may reach on its first step (a spline start peaks there)
BRAKE_DECEL = 2.5         # m/s²: from here on the braking pose (planted front foot, lean back) is shown
ACCEL_LEAN = 1.5          # m/s²: from here on the "pushing off" lean is shown
TURN_RATE = 200.0         # deg/s: a faster change of heading counts as a turn (hips and head lead)
BACKPEDAL_SPEED = 3.0     # m/s: fastest allowed run with the back to the direction of travel


def step_length(v):
    """metres per step at speed v (one full gait cycle = 2 steps)"""
    return min(1.9, max(0.55, 0.45 + 0.19 * v))


def gait(v):
    for name, lim in GAIT_LIMITS:
        if v < lim:
            return name
    return "sprint"


def _hermite(p0, p1, m0, m1, s):
    s2, s3 = s * s, s * s * s
    return ((2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * m0 + (-2 * s3 + 3 * s2) * p1 + (s3 - s2) * m1)


HOLD_EPS = 0.05          # m: two waypoints closer than this are the same spot (a hold)


def _monotone(a, b, c, h0, h1):
    """Fritsch–Butland tangent for one axis: zero where the run turns back on that axis, otherwise a weighted
    harmonic mean of the two slopes. The curve then never overshoots a waypoint, so a player never drifts backwards
    before he sets off (plain Catmull-Rom did, with uneven waypoint spacing)."""
    d0, d1 = (b - a) / h0, (c - b) / h1
    if d0 * d1 <= 0:
        return 0.0
    w0, w1 = 2 * h1 + h0, h1 + 2 * h0
    return (w0 + w1) / (w0 / d0 + w1 / d1)


class Track:
    """a player's path. waypoints: [(t, x, z), ...] in game seconds (the storyboard format).
    Two consecutive waypoints at the same spot = a hold: he decelerates into it and stands still.
    The curve passes through every waypoint at its time; the velocity is continuous (cubic Hermite, monotone
    Fritsch–Butland tangents: no overshoot; zero tangent at the ends and at holds)."""

    def __init__(self, waypoints, name="", ends="stop", v_in=None, v_out=None):
        """ends: "stop" (default) — he stands at the first and last waypoint; "carry" — he is already moving: the
        end velocity continues the neighbouring segment (a scene cut in the middle of a run). v_in / v_out (m/s,
        (vx, vz)) set the end velocities exactly, e.g. from the previous scene's Track, so a cut never jolts him."""
        self.name = name
        self.w = [(float(t), float(x), float(z)) for t, x, z in waypoints]
        n = len(self.w)
        self.m = []
        for i in range(n):
            if i == 0 or i == n - 1:
                given = v_in if i == 0 else v_out
                if given is not None:
                    self.m.append((float(given[0]), float(given[1])))
                elif ends == "carry" and n > 1:
                    (ta, xa, za), (tb, xb, zb) = (self.w[0], self.w[1]) if i == 0 else (self.w[-2], self.w[-1])
                    still = math.dist((xa, za), (xb, zb)) < HOLD_EPS
                    self.m.append((0.0, 0.0) if still else ((xb - xa) / (tb - ta), (zb - za) / (tb - ta)))
                else:
                    self.m.append((0.0, 0.0))
                continue
            (ta, xa, za), (tb, xb, zb), (tc, xc, zc) = self.w[i - 1], self.w[i], self.w[i + 1]
            if math.dist((xa, za), (xb, zb)) < HOLD_EPS or math.dist((xb, zb), (xc, zc)) < HOLD_EPS:
                self.m.append((0.0, 0.0))          # arriving at / leaving a hold: a real stop
                continue
            self.m.append((_monotone(xa, xb, xc, tb - ta, tc - tb), _monotone(za, zb, zc, tb - ta, tc - tb)))
        self._dist = None
        self._cyc = None

    @classmethod
    def still(cls, x, z, name=""):
        return cls([(0.0, x, z)], name)

    def at(self, t):
        w = self.w
        if len(w) == 1:
            return w[0][1], w[0][2]
        if t <= w[0][0]:                    # before / after the path he keeps his end velocity (0 for "stop" ends),
            u = t - w[0][0]                 # so speeds and accelerations measured at a scene cut stay real
            return w[0][1] + self.m[0][0] * u, w[0][2] + self.m[0][1] * u
        if t >= w[-1][0]:
            u = t - w[-1][0]
            return w[-1][1] + self.m[-1][0] * u, w[-1][2] + self.m[-1][1] * u
        for i in range(len(w) - 1):
            t0, x0, z0 = w[i]
            t1, x1, z1 = w[i + 1]
            if t0 <= t <= t1:
                h = t1 - t0
                s = (t - t0) / h
                (mx0, mz0), (mx1, mz1) = self.m[i], self.m[i + 1]
                return _hermite(x0, x1, mx0 * h, mx1 * h, s), _hermite(z0, z1, mz0 * h, mz1 * h, s)
        return w[-1][1], w[-1][2]

    def vel(self, t, dt=1 / 120):
        a, b = self.at(t - dt), self.at(t + dt)
        return (b[0] - a[0]) / (2 * dt), (b[1] - a[1]) / (2 * dt)

    def acc(self, t, dt=1 / 60):
        a, b = self.vel(t - dt), self.vel(t + dt)
        return (b[0] - a[0]) / (2 * dt), (b[1] - a[1]) / (2 * dt)

    def distance(self, t):
        """metres covered from the first waypoint to t (sampled at 120 Hz, cached)"""
        if self._dist is None:
            t0, t1 = self.w[0][0], self.w[-1][0]
            n = max(1, int((t1 - t0) * 120))
            d, cyc, acc, ph, prev = [0.0], [0.0], 0.0, 0.0, self.at(t0)
            dt = (t1 - t0) / n
            if dt <= 0:                      # a still track (one waypoint): no distance, no steps
                n = 0
            for i in range(1, n + 1):
                cur = self.at(t0 + dt * i)
                step = math.dist(prev, cur)
                acc += step
                ph += step / (2 * step_length(max(step / dt, .5)))   # cycles ACCUMULATE: one cycle = two steps
                d.append(acc)
                cyc.append(ph)
                prev = cur
            self._dist = (t0, t1, n, d)
            self._cyc = cyc
        t0, t1, n, d = self._dist
        if t <= t0 or n == 0:
            return 0.0
        if t >= t1:
            return d[-1]
        f = (t - t0) / (t1 - t0) * n
        i = int(f)
        return d[i] + (d[min(n, i + 1)] - d[i]) * (f - i)

    def cycles(self, t):
        """run-cycle count at t (one cycle = two steps), accumulated over the distance with the step length of the
        speed at each moment: the phase never jumps backwards when he speeds up or slows down"""
        self.distance(t)
        t0, t1, n, _ = self._dist
        if t <= t0 or n == 0:
            return 0.0
        if t >= t1:
            return self._cyc[-1]
        f = (t - t0) / (t1 - t0) * n
        i = int(f)
        return self._cyc[i] + (self._cyc[min(n, i + 1)] - self._cyc[i]) * (f - i)

    def heading(self, t):
        """direction of travel in degrees (0 = +Z, 90 = +X); None when standing"""
        vx, vz = self.vel(t)
        if math.hypot(vx, vz) < 0.3:
            return None
        return math.degrees(math.atan2(vx, vz))

    def state(self, t, facing=None):
        """the body state at t.
        facing: degrees the CHEST points to (None = along the run). A defender tracking back or a keeper shuffling
        passes his own facing; the mode then says how he moves relative to it."""
        vx, vz = self.vel(t)
        v = math.hypot(vx, vz)
        ax, az = self.acc(t)
        along = (ax * vx + az * vz) / v if v > 1e-6 else 0.0         # acceleration along the run
        h = self.heading(t)
        f = h if facing is None else facing
        mode = "idle" if v < 0.3 else "forward"
        if v >= 0.3 and f is not None and h is not None:
            rel = abs((h - f + 180) % 360 - 180)
            mode = "forward" if rel < 50 else ("sidestep" if rel < 130 else "backpedal")
        h0, h1 = self.heading(t - .05), self.heading(t + .05)
        turn = 0.0 if h0 is None or h1 is None else abs((h1 - h0 + 180) % 360 - 180) / .1
        phase_of = "accelerate" if along > ACCEL_LEAN else ("brake" if along < -BRAKE_DECEL else "steady")
        lean = 0.0
        if v >= 0.3:
            lean = 4.0 + 6.0 * min(1.0, v / MAX_SPEED)                 # forward lean grows with speed
            lean += max(-12.0, min(8.0, 1.6 * along))                   # pushing off leans in, braking leans back
        return dict(t=t, pos=self.at(t), vel=(vx, vz), speed=v, accel=along, heading=h, facing=f, mode=mode,
                    gait=gait(v), phase=self.cycles(t) % 1.0,
                    lean=lean, motion=phase_of, turning=turn > TURN_RATE, turn_rate=turn)


def jump(t, t0, crouch=0.15, air=0.45, land=0.15, height=None):
    """a two-footed jump that starts its preparation at t0.
    Phases: crouch (knees bend, body 8 cm lower) -> take-off -> flight on a parabola -> landing (squash) -> recover.
    The height follows from the air time (h = g T² / 8) unless given. Returns (y, phase, squash 0..1)."""
    h = G * air * air / 8 if height is None else height
    u = t - t0
    if u < 0:
        return 0.0, "stand", 0.0
    if u < crouch:
        k = math.sin(math.pi * u / crouch)
        return -0.08 * k, "crouch", k
    u -= crouch
    if u < air:
        s = u / air
        return 4 * h * s * (1 - s), "flight", 0.0
    u -= air
    if u < land:
        k = math.sin(math.pi * u / land)
        return -0.06 * k, "land", k
    return 0.0, "recover" if u < land + 0.2 else "stand", 0.0
