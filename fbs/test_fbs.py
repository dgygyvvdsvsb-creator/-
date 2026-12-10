"""python3 fbs/test_fbs.py — unit tests of FBS 1.0 + regressions built from real EP18 errors.

The regressions use EP18's own numbers (positions, cameras, the voice's word timings). Each one runs the check on the
version that reached a full render (it must FAIL) and on the fixed version (it must PASS). If a check stops catching
an error that once cost a re-render, this file says so.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from fbs import Track, Ball, jump, R, checks, body, motion  # noqa: E402

RESULTS = []


def case(name):
    def deco(fn):
        try:
            fn()
            RESULTS.append((True, name, ""))
        except AssertionError as e:
            RESULTS.append((False, name, str(e)))
        return fn
    return deco


def levels(issues):
    return {i.level for i in issues}


# ------------------------------------------------------------------ movement
@case("track: passes through every waypoint at its time")
def _():
    tr = Track([(0, 0, 0), (1, 2, 3), (2, 2, 6), (3, 0, 8)])
    for t, x, z in tr.w:
        assert math.dist(tr.at(t), (x, z)) < 1e-9


@case("track: velocity is continuous (no jump at a waypoint)")
def _():
    tr = Track([(0, 0, 0), (1, 0, 4), (2, 3, 7), (3, 3, 9)])
    for t in (1.0, 2.0):
        a, b = tr.vel(t - 1e-3), tr.vel(t + 1e-3)
        assert math.dist(a, b) < 0.1, (t, a, b)


@case("track: ends='carry' keeps him running through a scene cut; v_in/v_out match two scenes exactly")
def _():
    a = Track([(0, 0, 0), (1, 0, 5)], "A", ends="carry")
    assert abs(a.state(0.02)["speed"] - 5) < .2 and abs(a.state(.98)["speed"] - 5) < .2
    b = Track([(1, 0, 5), (2, 0, 9)], "A", v_in=a.vel(.98), ends="carry")
    assert math.dist(a.vel(.98), b.vel(1.02)) < .3
    assert Track([(0, 0, 0), (1, 0, 5)]).state(0.0)["speed"] < .1            # default unchanged: starts at rest


@case("track: a hold is a real stop, he starts again from rest")
def _():
    tr = Track([(0, 0, 0), (1, 0, 4), (2, 0, 4), (3, 0, 8)])
    assert tr.state(1.0)["speed"] < .05 and tr.state(2.0)["speed"] < .05
    assert tr.state(1.5)["mode"] == "idle"


@case("track: gait phase follows the distance, so feet never skate")
def _():
    tr = Track([(0, 0, 0), (1, 0, 0), (5, 0, 20), (6, 0, 20)])
    for t in (1.5, 2.5, 3.0, 4.5):                      # cycles per second == speed / (2 * step length) at every speed
        rate = (tr.cycles(t + .01) - tr.cycles(t - .01)) / .02
        v = tr.state(t)["speed"]
        assert abs(rate - v / (2 * motion.step_length(max(v, .5)))) < .02, (t, rate, v)
    assert abs(tr.state(3.0)["phase"] - tr.cycles(3.0) % 1.0) < 1e-9
    assert tr.cycles(.9) == 0.0                           # standing: the legs do not move


@case("track: accelerating leans in, braking leans back")
def _():
    tr = Track([(0, 0, 0), (2, 0, 10), (2.8, 0, 11.2)])
    st = [tr.state(i / 30) for i in range(1, 84)]
    acc = [s for s in st if s["motion"] == "accelerate"]
    brk = [s for s in st if s["motion"] == "brake"]
    assert acc and brk, "no accelerate/brake phase found"
    assert acc[0]["t"] < brk[0]["t"]
    # at the same speed, the braking body leans back compared to the accelerating one
    a = min(acc, key=lambda s: abs(s["speed"] - 3)); b = min(brk, key=lambda s: abs(s["speed"] - a["speed"]))
    assert b["lean"] < a["lean"] - 3, (a["lean"], b["lean"])


@case("track: backpedal / sidestep are recognised from the facing")
def _():
    tr = Track([(0, 0, 10), (2, 0, 6)])                   # moves toward -Z
    assert tr.state(1.0, facing=0.0)["mode"] == "backpedal"
    assert tr.state(1.0, facing=90.0)["mode"] == "sidestep"
    assert tr.state(1.0)["mode"] == "forward"


@case("jump: crouch -> flight -> landing; height from the air time")
def _():
    y, ph, _ = jump(0.10, 0.0)
    assert ph == "crouch" and y < 0
    y, ph, _ = jump(0.15 + 0.225, 0.0)
    assert ph == "flight" and abs(y - motion.G * .45 ** 2 / 8) < 1e-6
    assert jump(0.15 + .45 + .05, 0.0)[1] == "land"
    assert jump(2.0, 0.0)[1] == "stand"


@case("sprites: idle stands, walk takes a half stride, sprint a full one; the phase never jumps back")
def _():
    from fbs import sprites
    tr = Track([(0, 0, 0), (1, 0, 0.0001), (3, 0, 3), (6, 0, 25), (7, 0, 26)], "N8")
    assert sprites.run_kwargs(tr, .5)[0]["pose"] == "stand"
    walk = [sprites.run_kwargs(tr, 1.2 + i / 30)[0] for i in range(12)]
    run = [sprites.run_kwargs(tr, 4.5 + i / 30)[0] for i in range(12)]
    assert max(abs(math.sin(k["phase"] * math.tau)) for k in walk if k["pose"] == "run") <= .51
    assert max(abs(math.sin(k["phase"] * math.tau)) for k in run) > .9
    cyc = [tr.cycles(i / 30) for i in range(0, 211)]
    assert all(b >= a - 1e-9 for a, b in zip(cyc, cyc[1:]))
    assert sprites.run_kwargs(tr, 4.5)[1] > sprites.run_kwargs(tr, 1.5)[1] - 1e-9


# ------------------------------------------------------------------ ball
@case("ball: a ground pass arrives on time, slower than it left")
def _():
    b = Ball(0, 0)
    v0 = b.roll(0.0, (0, 12), 1.2, who="A", label="short_pass")
    assert math.dist(b.at(1.2)[:2], (0, 12)) < 1e-6 and abs(b.at(.6)[2] - R) < 1e-9
    assert math.hypot(*b.vel(1.19)[:2]) < math.hypot(*b.vel(0.01)[:2])
    assert 6 <= v0 <= 15


@case("ball: a lofted ball follows gravity and lands where aimed")
def _():
    b = Ball(0, 0)
    v, apex = b.fly(0.0, (0, 30, R), 2.0, who="K", label="long_pass")
    assert math.dist(b.at(2.0), (0, 30, R)) < 1e-6
    assert abs(apex - (R + motion.G * 4 / 8)) < 1e-6
    assert b.at(1.0)[2] > b.at(0.5)[2] > R


@case("ball: bounce_out bounces lower each time, then rolls and stops")
def _():
    b = Ball(0, 0)
    b.fly(0.0, (0, 10, 2.0), 0.8, who="A", label="header")
    end = b.bounce_out()
    assert abs(end[2] - R) < 1e-9
    tops = [s for s in b.segs if s.label == "bounce"]
    hs = [max(s.at(s.t0 + k * (s.t1 - s.t0) / 20)[2] for k in range(21)) for s in tops]
    assert hs == sorted(hs, reverse=True) and len(hs) >= 1, hs
    assert math.hypot(*b.vel(b.end_time() + .5)[:2]) < 1e-6
    assert not checks.check_ball(b, 0, b.end_time())


# ------------------------------------------------------------------ checks on synthetic cases
@case("check_dribble: a glued ball is caught, a touched ball passes")
def _():
    tr = Track([(0, 0, 0), (0.0001, 0, 0.0001), (3, 0, 12)], "N8")
    glued = lambda t: (tr.at(t)[0], tr.at(t)[1] + .4, R)
    assert "MAJOR" in levels(checks.check_dribble(glued, tr, .5, 2.5, [.5, 1.0, 1.5, 2.0, 2.5]))

    touches = [0.5 + .45 * i for i in range(5)]

    def touched(t):
        k = max(i for i, a in enumerate(touches) if a <= t) if t >= touches[0] else 0
        a = touches[k]
        b = touches[min(k + 1, len(touches) - 1)] if k + 1 < len(touches) else a + .45
        u = (t - a) / (b - a)
        e = .45 * u + .55 * (1 - (1 - u) ** 3)
        fa, fb = tr.at(a)[1] + .3, tr.at(b)[1] + .3
        return 0.0, fa + (fb - fa) * e, R
    iss = checks.check_dribble(touched, tr, touches[0], touches[-1], touches)
    assert "MAJOR" not in levels(iss), iss


@case("check_player: a storyboard sprint from a standstill is flagged (no first steps)")
def _():
    tr = Track([(0, 0, 0), (1.0, 0, 9)], "LEO")
    codes = {i.code for i in checks.check_player(tr, 0, 1)}
    assert "too_fast" in codes or "launch" in codes, codes
    ok = Track([(0, 0, 0), (2.5, 0, 9)], "LEO")
    assert not [i for i in checks.check_player(ok, 0, 2.5) if i.level != "MINOR"]


@case("check_player: a fast run facing backwards is flagged (STYLE_GUIDE rule 3)")
def _():
    tr = Track([(0, 0, 20), (2, 0, 10)], "N6")
    assert "backwards_run" in {i.code for i in checks.check_player(tr, 0, 2, facing=0.0)}


@case("check_sync: action late against its word is CRITICAL")
def _():
    words = [("you", 24.7), ("catch", 24.9)]
    assert levels(checks.check_sync([(26.1, "catch")], words)) == {"CRITICAL"}    # 1.2 s late
    assert levels(checks.check_sync([(25.4, "catch")], words)) == {"CRITICAL"}    # 0.5 s late
    assert not checks.check_sync([(24.85, "catch")], words)
    assert not checks.check_sync([(24.5, "catch")], words)                         # seen, then named


@case("check_on_screen: ball above the frame or in TikTok's UI zone is flagged")
def _():
    assert checks.check_on_screen([(1.0, "ball", (300, 120))])
    assert checks.check_on_screen([(1.0, "card", (300, 1200))])
    assert not checks.check_on_screen([(1.0, "ball", (360, 700))])


# ------------------------------------------------------------------ regressions from EP18 (real data)
def _ep18():
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ep18", "src"))
    import io
    import contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        import ep18 as E
    return E


@case("EP18 regression — 'LEO WINS IT': the v2 header (ball on Dante) fails, the v5 header passes")
def _():
    E = _ep18()
    ps, _ = E.pos("16", 1.7)
    (lx, lz), (dx, dz) = ps["LEO"], ps["DANTE"]
    tracks = {"LEO": Track.still(lx, lz, "LEO"), "DANTE": Track.still(dx, dz, "DANTE")}
    T = 1.7

    def header_ball(point):
        b = Ball(0.0, 38.2, owner="KAI")
        b.fly(0.3, point, T - 0.3, who="KAI", part="foot", label="punt")
        b.fly(T, (0.05, 5.35, R), 1.0, who="LEO", part="head", label="header")
        return b
    # v2 (rendered): header point beside Leo, toward Dante; Dante seen from behind (facing +Z); lifts .55 / .25
    old = header_ball((lx + .15, lz + .55, 2.25))
    lift_old = {"LEO": lambda t: .55, "DANTE": lambda t: .25}
    face_old = {"LEO": 0.0, "DANTE": 0.0}
    bad = checks.check_contacts(old, tracks, face_old, lift_old) + \
        checks.check_aerial(old, T, "LEO", "DANTE", tracks, face_old, lift_old)
    assert "CRITICAL" in levels(bad), bad
    # v5 (published): on top of Leo's head, Leo jumps higher, Dante faces him
    new = header_ball((lx - .05, lz - .05, 2.3))
    lift_new = {"LEO": lambda t: .6, "DANTE": lambda t: .15}
    face_new = {"LEO": 0.0, "DANTE": 180.0}
    good = checks.check_contacts(new, tracks, face_new, lift_new) + \
        checks.check_aerial(new, T, "LEO", "DANTE", tracks, face_new, lift_new)
    assert not [i for i in good if i.level == "CRITICAL" and i.t == T], good


def _scene_start(E, name):
    return next(s0 for s0, T, fn in E.SCENES if fn.__name__ == name)


def _words(E, line):
    return [(w, s) for w, s, e in E.WORDS[line]]


def _inv(W, g):
    for (u0, g0), (u1, g1) in zip(W, W[1:]):
        if g0 <= g <= g1:
            return u0 + (u1 - u0) * (g - g0) / max(1e-9, g1 - g0)
    return W[-1][0]


@case("EP18 regression — '#17 SHOOTS EARLY / YOU CATCH IT': v2 timing (game time = screen time) fails, v5 passes")
def _():
    E = _ep18()
    s0 = _scene_start(E, "s07")
    words = _words(E, 7)
    strike, catch = 3.6, 4.4                                  # game times of #17's strike and of the ball in the gloves
    old = checks.check_sync([(s0 + strike, "shoots"), (s0 + catch, "catch")], words)
    assert "CRITICAL" in levels(old), old
    new = checks.check_sync([(s0 + _inv(E.W7, strike), "shoots"), (s0 + _inv(E.W7, catch), "catch")], words)
    assert not new, new


@case("EP18 regression — 'KAI CATCHES IT': v2 timing (catch 0.6 s after the word) fails, v5 passes")
def _():
    E = _ep18()
    s0 = next(a for a, T, fn in E.SCENES if fn.__name__ == "s14")
    T = next(T for a, T, fn in E.SCENES if fn.__name__ == "s14")
    words = _words(E, 15)
    catch = 3.75
    old_u = catch * (T - .25) / 4.4                           # v2: g = u * 4.4 / (T - .25)
    assert "CRITICAL" in levels(checks.check_sync([(s0 + old_u, "catches")], words))
    assert not checks.check_sync([(s0 + _inv(E.W14(T), catch), "catches")], words)


@case("ball: heavy_touch rolls away 1.3 m and dies; its speed is inside the heavy-touch window")
def _():
    b = Ball(0.0, 0.3, t=0.0, owner="A")
    b.control(0.0, "A")
    b.heavy_touch(0.1, "A", (0.9, 1.25), T=0.7)
    x, z, _ = b.at(0.8)
    assert abs(math.dist((x, z), (0.9, 1.25)) ) < 1e-6
    v0 = math.hypot(*b.vel(0.11)[:2])
    from fbs.ball import SPEED
    lo, hi = SPEED["heavy_touch"]
    assert lo <= v0 <= hi, v0
    v1 = math.hypot(*b.vel(0.79)[:2])
    assert v1 < 0.25 * v0, (v0, v1)


if __name__ == "__main__":
    for ok, name, msg in RESULTS:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n       {msg}"))
    bad = sum(not ok for ok, *_ in RESULTS)
    print(f"\n{len(RESULTS) - bad}/{len(RESULTS)} passed")
    sys.exit(1 if bad else 0)
