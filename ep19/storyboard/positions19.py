"""EP19 production storyboard (SCRIPT_v2, approved): all eight players and the ball, in GAME seconds.

Pitch 40 x 25 m, our goal Z = 0, X minus = our left (seen from our goal). Same names as EP18.
Sequences (one continuous game clock each; scenes are windows of it, see SCENES):
  A   6:00 · s01–s08   the short pass, heavy touch, shield, pass to #8, first attack, Kai catches
  M14 / M27 / M38      the montage moments (each its own short clock)
  B   43:00 · s12–s22  #3 waits, #17 steals, 2 on 1, YOU holds, YOU gives it to #3 again, #3 -> #8 -> Leo, 1–1
  HT  half-time · s24–s25  Kai's order, #17 walks off beside #3
Facing: FACE[sid][name] = [(t, 'up'|'down'), ...] where the body faces somewhere other than the run (receiving,
shielding, a keeper on his line); both the drawing and the contact checks use it.

  python3 positions19.py   -> FBS checks of every sequence (motion, ball, contacts, tactics, kick direction)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../.."))
from fbs import Ball, body  # noqa: E402

TEAM = {"YOU": "G", "LEO": "G", "N3": "G", "N8": "G", "KAI": "P", "DANTE": "P", "N6": "P", "N17": "P"}

SHOTS = [
    dict(id="A", title="6:00 — short to #3, heavy touch, shield, #8, first attack", dur=17.4, paths={
        "YOU": [(0, 0, 4.9), (0.7, 0.08, 5.9), (1.35, 0.12, 6.45), (1.8, 0.1, 6.4), (6.0, 0, 4.5), (17.4, 0, 5.0)],
        "N3": [(0, 2, 12), (2.35, 2.3, 12.0), (2.8, 2.33, 11.98), (3.1, 2.6, 11.75), (3.5, 3.35, 11.22), (3.85, 3.78, 10.95), (4.15, 3.9, 10.85), (7.8, 3.9, 10.85), (8.5, 3.55, 10.45),
               (9.6, 3.0, 11.2), (11.5, 4.2, 13.5), (14.0, 4.5, 15.5), (17.4, 3.5, 16.5)],
        "N8": [(0, -7, 13), (1.6, -7, 13), (5.0, -5, 11.5), (8.2, -3, 9.9), (9.2, -2.6, 9.6), (9.4, -2.6, 9.6),
               (10.6, -2.8, 11.0), (12.9, -2.6, 13.8), (15.0, -2.4, 14.5), (17.4, -2.2, 15.0)],
        "LEO": [(0, 6, 23), (8.0, 6, 24), (12.0, 5.6, 23.8), (13.85, 5, 24.3), (15.0, 5, 24.3), (17.4, 5.3, 24.5)],
        "KAI": [(0, 0, 37), (14.0, 0.3, 36.5), (15.7, 0.6, 36.3), (17.4, 0.4, 36.0)],
        "DANTE": [(0, 4, 20), (6.0, 4, 21), (11.0, 4.3, 23), (12.7, 4.6, 26.2), (13.45, 4.75, 27.0),
                  (13.75, 4.75, 26.85), (14.0, 4.65, 26.6), (14.3, 4.55, 26.05), (14.6, 4.5, 25.9),
                  (15.8, 4.5, 25.9), (17.4, 4.6, 25.5)],                    # goal-side, then a 1.2 m slide
        "N6": [(0, 0, 20), (3.0, 0.5, 18.5), (7.5, 1.5, 16), (11.0, -0.5, 15), (12.9, -1.2, 14.6), (15.7, -1.5, 15.5),
               (17.4, -4, 19)],
        "N17": [(0, -6, 14), (1.4, -6, 14), (2.9, -2, 13.8), (3.9, 1.6, 13), (4.4, 3.4, 12.15), (4.9, 4.2, 11.72), (5.5, 4.4, 11.55),
                (6.5, 4.45, 11.45), (7.6, 4.7, 10.9), (8.0, 4.65, 10.8), (8.6, 4.75, 10.7), (9.3, 4.3, 11.6),
                (10.2, 2.5, 12.6), (11.5, 1.6, 15.5), (12.9, 1.5, 17.5), (15.7, 1.6, 17.8), (17.4, 3, 19)]}),
    dict(id="M14", title="14' — #3 gets it from #8: two touches, back to YOU; #17 watches", dur=1.6, paths={
        "YOU": [(0, 0, 5)], "N3": [(0, 1, 12), (1.6, 1.0, 11.8)], "N8": [(0, -4, 16), (1.6, -4.3, 16.5)],
        "LEO": [(0, 5, 25), (1.6, 5.3, 25.5)], "KAI": [(0, 0, 37)], "DANTE": [(0, 4.5, 26), (1.6, 4.6, 26.4)],
        "N6": [(0, 0, 20), (1.6, 0.3, 19)], "N17": [(0, -3.5, 17.5), (1.6, -3.4, 17.2)]}),
    dict(id="M27", title="27' — Leo shoots, Kai catches; #17 watches #3, not the ball", dur=1.6, paths={
        "YOU": [(0, 0, 9)], "N3": [(0, 0, 18), (1.6, 0.2, 18.5)], "N8": [(0, -5, 25), (1.6, -4.8, 26)],
        "LEO": [(0, 2, 27), (0.3, 2, 27.2), (1.6, 2.2, 28)], "KAI": [(0, 0.2, 37.6), (0.6, 0.4, 38.0), (1.6, 0.4, 38.0)],
        "DANTE": [(0, 3, 29), (1.6, 2.8, 29.5)], "N6": [(0, -1, 24), (1.6, -1, 24.5)],
        "N17": [(0, -2, 21), (1.6, -2, 21)]}),
    dict(id="M38", title="38' — #3 two touches again; #17 is 3 m nearer #3 than #8", dur=1.6, paths={
        "YOU": [(0, 0, 4.5), (1.6, 0, 4.2)], "N3": [(0, 1, 13), (0.7, 1, 12.6), (1.6, 1.1, 12.9)],
        "N8": [(0, -7.5, 17), (1.6, -7.4, 17.4)], "LEO": [(0, 5, 24), (1.6, 5.2, 24.5)], "KAI": [(0, 0, 36)],
        "DANTE": [(0, 4.5, 25), (1.6, 4.5, 25.2)], "N6": [(0, 0, 20), (1.6, 0.2, 19.5)],
        "N17": [(0, -1.5, 15), (1.6, -1.2, 14.6)]}),
    dict(id="B", title="43:00 — #3 waits, steal, 2 on 1, YOU holds, short again, #3 -> #8 -> Leo, 1–1", dur=29.8,
         paths={
        "YOU": [(0, 0, 5), (1.5, 0, 4), (4.5, 0, 1.5), (6.5, 0.4, 2.6), (7.7, 0.45, 2.45), (8.25, 0.0, 2.25), (9.05, -0.6, 2.0),
                (9.15, -0.8, 1.8), (9.3, -1.2, 1.45), (11.5, -1.2, 1.45), (12.3, -1.3, 1.6), (15.9, -1.3, 1.6),
                (16.5, -1.3, 1.9), (16.9, -1.2, 2.5), (17.5, -0.95, 3.0), (18.5, -0.8, 3.5), (29.8, -0.5, 5)],
        "N3": [(0, 2.6, 10), (1.0, 3, 10.8), (1.6, 3.2, 10.15), (1.9, 3.2, 10.2), (3.2, 3.35, 11.0),
               (3.25, 3.35, 11.0), (3.7, 3.55, 11.25), (4.4, 3.45, 11.1), (6.3, 2.6, 9.5), (8.3, 2.0, 8.0),
               (9.0, 1.8, 7.8), (11.0, 2.5, 9.0), (12.5, 3, 10), (18.4, 3, 10), (21.0, 2.5, 14), (24.0, 2.6, 19),
               (27.0, 2.6, 22), (29.8, 2.8, 23)],
        "N8": [(0, -5, 17), (8.0, -5, 18), (16.0, -5, 17.5), (19.2, -3, 15), (21.0, -2.8, 16), (22.8, -2.8, 16.3),
               (25.0, -3.6, 18), (29.8, -3, 22.5)],
        "LEO": [(0, 5, 24), (17.0, 5, 24), (19.0, 4.5, 23.5), (21.0, 4, 23), (22.3, 4.1, 21.85), (22.65, 4.3, 21.8),
                (23.3, 4.6, 23.25), (23.8, 3.9, 25.2), (24.3, 2.85, 27.65), (24.9, 2.0, 30.3), (25.1, 1.85, 31.0),
                (25.6, 2.2, 32.2), (26.6, 4.2, 31.0), (27.5, 5.1, 29.8), (29.8, 5.2, 29.6)],
        "KAI": [(0, 0, 35), (21.0, 0, 36), (24.0, 0, 36), (24.4, 0.15, 35.6), (24.8, 0.7, 34.8), (25.2, 1.3, 34.1),
                (25.6, 1.5, 33.9), (29.8, 1.4, 34.2)],
        "DANTE": [(0, 4.5, 25), (21.0, 4.2, 24.5), (22.6, 3.8, 22.6), (23.0, 3.8, 22.4), (23.3, 3.7, 22.6),
                  (25.1, 2.6, 29.3), (25.8, 2.3, 30.6), (26.5, 1.4, 31.6), (29.8, 0.4, 33)],
        "N6": [(0, 0, 21), (3.3, 0, 20), (5.0, -1.5, 13), (7.2, -2.3, 8.5), (8.4, -2.3, 6.8), (9.4, -2.1, 5.6),
               (10.8, -2.0, 5.3), (13.0, -1.5, 8), (16.5, -0.8, 11), (18.4, -0.6, 11.5), (19.2, -1.4, 12.5),
               (20.5, -2.2, 14), (24.4, -3.4, 15.5), (29.8, -3.2, 19)],
        "N17": [(0, -2.5, 14), (1.0, -2, 13.2), (1.9, -0.9, 11.8), (2.6, 0.8, 10.9), (3.25, 2.7, 11.2),
                (3.6, 2.55, 10.9), (4.2, 2.4, 10.2), (5.2, 2.2, 8.5), (6.8, 1.5, 7.4), (8.2, 1.2, 7.0),
                (8.6, 1.2, 6.9), (9.4, 1.0, 6.5), (10.8, 0.9, 6.4), (13.0, 0.2, 6.6), (17.5, -1.2, 6.8),
                (18.7, 1.8, 9.0), (19.1, 2.6, 9.7), (20.0, 2.3, 11), (22.0, 2.0, 14), (25.0, 1.4, 16.5),
                (29.8, 1.0, 19.5)]}),
    dict(id="HT", title="half-time — Kai's order; #17 walks off a metre from #3", dur=3.8, paths={
        "YOU": [(0, -0.5, 6), (3.8, 1.5, 7.5)], "N3": [(0, 2, 19), (3.8, 5, 18)],
        "N8": [(0, -1, 22), (3.8, 1.5, 21)], "LEO": [(0, 2, 29), (3.8, 4.5, 27)],
        "KAI": [(0, -2.6, 22.4), (0.6, -2.6, 22.4), (2.4, -2.6, 22.4), (3.8, -0.6, 21.5)], "DANTE": [(0, 2.5, 28), (3.8, 4.5, 26)],
        "N6": [(0, 0, 23), (3.8, 2.5, 22)], "N17": [(0, -1, 21), (1.5, 1.2, 19.6), (3.8, 4.2, 18.8)]}),
]

FACE = {   # where a body faces when it is not simply where he runs
    "A": {"N3": [(0, "down"), (8.7, "up")], "N8": [(0, "down"), (9.6, "up")], "N17": [(0, "down")],
          "DANTE": [(0, "down")], "YOU": [(0, "up")]},
    "M14": {"N3": [(0, "down")], "N17": [(0, "down")], "N8": [(0, "down")]},
    "M27": {"N17": [(0, "down")]},
    "M38": {"N3": [(0, "down")]},
    "B": {"N3": [(0, "down"), (1.6, "up"), (4.1, "down"), (17.0, "up")], "N8": [(0, "down"), (19.6, "up")],
          "N17": [(0, "up"), (3.4, "down"), (17.6, "up"), (19.4, "up")], "N6": [(0, "down"), (12.0, "up")],
          "YOU": [(0, "up"), (9.05, "-x"), (11.55, "up")], "LEO": [(0, "up")], "DANTE": [(0, "down"), (23.3, "up")],
          "KAI": [(0, "down")]},
}

SITUATIONS = [   # (sequence, a, b, t0, t1, kind, why)
    ("A", "N3", "N17", 4.4, 8.7, "shoulder", "#3 shields the ball with his back to #17"),
    ("A", "LEO", "DANTE", 13.4, 15.0, "duel", "Dante's slide blocks Leo's shot"),
    ("HT", "KAI", "N17", 0.0, 3.8, "teammate", "Kai gives #17 the order"),
    ("A", "N8", "N6", 11.0, 13.2, "marking", "#6 presses #8 as he looks up"),
    ("B", "N3", "N17", 2.8, 3.8, "shoulder", "#17 steals from #3's blind side"),
    ("B", "N17", "YOU", 6.5, 8.6, "marking", "2 on 1: YOU comes out to #17"),
    ("B", "N6", "YOU", 8.6, 11.0, "marking", "#6 shoots from close range; YOU dives at his feet"),
    ("B", "N17", "N3", 18.4, 19.4, "marking", "#17 chases #3, too late"),
    ("B", "LEO", "DANTE", 21.0, 23.4, "marking", "Leo's check and spin with Dante on him"),
    ("B", "KAI", "DANTE", 25.2, 29.8, "teammate", "the ball is in the net: Kai and Dante by the post"),
    ("HT", "N17", "N3", 1.5, 3.8, "teammate", "#17 walks off a metre from #3 (different teams, no duel)"),
]
CONTACT = {"move": 1.0, "teammate": 0.8, "marking": 0.7, "duel": 0.5, "shoulder": 0.45, "aerial": 0.45}


def face_at(sid, name, t):
    keys = FACE.get(sid, {}).get(name)
    if not keys:
        return None
    cur = keys[0][1]
    for t0, f in keys:
        if t0 <= t:
            cur = f
    return cur


def _deg(f):
    """'up' +Z, 'down' −Z; '-x' / '+x' across the pitch (a keeper's dive: his chest turns to the ball)"""
    return {"up": 0.0, "down": 180.0, "-x": -90.0, "+x": 90.0}[f]


def facing_fns(board, sid):
    """name -> fn(t) degrees for the checks: FACE where given, else the drawing's rule"""
    base = board.facing(sid)
    out = {}
    for n in board.tracks(sid):
        out[n] = (lambda t, n=n, b=base[n]: _deg(face_at(sid, n, t)) if face_at(sid, n, t) else b(t))
    return out


def hands(board, sid, who, part="hands"):
    """fn(t) -> (x, z, y): where a keeper's hands hold the ball as he moves"""
    tr = board.tracks(sid)[who]

    def f(t):
        fc = face_at(sid, who, t) or ("up" if TEAM[who] == "G" else "down")
        return body.part_point(tr.at(t), _deg(fc), part)
    return f


def pick_up(board, sid, who, t0, t1, p0):
    """the ball goes from p0 on the ground into his hands between t0 and t1"""
    h = hands(board, sid, who)

    def f(t):
        k = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        x, z, y = h(t)
        return p0[0] + (x - p0[0]) * k, p0[1] + (z - p0[1]) * k, p0[2] + (y - p0[2]) * k
    return f


def foot(board, sid, who, t, part="foot"):
    tr = board.tracks(sid)[who]
    f = face_at(sid, who, t) or ("up" if TEAM[who] == "G" else "down")
    return body.part_point(tr.at(t), _deg(f), part)


# ------------------------------------------------------------------ the balls (built by hand: each touch is an event)
def ball_A(B):
    sid = "A"
    tr = B.tracks(sid)
    b = Ball(0.25, 5.2, t=0.0, owner="YOU")                                    # on his right foot: visible past his body
    b.control(0.0, "YOU")
    b.roll(0.0, (0.4, 6.85), 0.6, who="YOU", label="dribble_touch")            # frame 0: the ball leaves his foot
    b.roll(1.35, foot(B, sid, "N3", 2.35)[:2], 1.0, who="YOU", label="short_pass")
    b.control(2.35, "N3")
    b.heavy_touch(2.45, "N3", (4.0, 10.35), T=1.0)                              # HEAVY (render 3): 2.4 m off his foot
    b.control(4.0, "N3", at=(4.0, 10.35, 0.11))        # he freezes 0.35 s, then chases it down: 1.6 m in 0.75 s
    b.roll(8.0, (3.3, 10.0), 0.45, who="N3", label="sole_drag")                 # he turns away from the poke
    b.roll(8.65, foot(B, sid, "N8", 9.35)[:2], 0.7, who="N3", label="short_pass")
    b.control(9.35, "N8")
    b.dribble(tr["N8"], 9.35, 12.9, "N8", every=0.5)
    b.roll(12.9, foot(B, sid, "LEO", 13.85)[:2], 0.95, who="N8", label="long_pass")
    b.control(13.85, "LEO")
    b.roll(14.2, (3.85, 25.9), 0.12, who="LEO", label="shot")                  # render 3: a real shot, 1.4 m clear of his foot
    kai = hands(B, sid, "KAI")(15.7)
    b.fly(14.32, kai, 1.38, who="DANTE", part="block", label="deflection")     # ... then Dante's sliding leg: loops up
    b.control(15.7, "KAI", "hands", at=kai)                                      # into Kai's chest
    b.carry(15.7, 17.4, hands(B, sid, "KAI"), "KAI", part="hands")
    B.set_ball(sid, b)
    return b


def ball_M(B, sid):
    tr = B.tracks(sid)
    if sid == "M14":
        b = Ball(*foot(B, sid, "N8", 0.1)[:2], t=0.0, owner="N8")
        b.roll(0.1, foot(B, sid, "N3", 0.8)[:2], 0.7, who="N8", label="short_pass")
        b.control(0.8, "N3")
        b.roll(1.15, (1.3, 11.4), 0.25, who="N3", label="small_touch")        # the second touch
        b.roll(1.45, (0.1, 6.0), 0.6, who="N3", label="short_pass")            # back to YOU (arrives after the cut)
    elif sid == "M27":
        b = Ball(2.0, 27.5, t=0.0, owner="LEO")
        b.roll(0.2, foot(B, sid, "LEO", 0.2)[:2], 0.01, who="LEO", label="dribble_touch")
        b.fly(0.25, (0.4, 37.7, 1.05), 0.45, who="LEO", label="shot")
        b.control(0.7, "KAI", "hands")
        b.carry(0.7, 1.6, hands(B, sid, "KAI"), "KAI", part="hands")
    else:
        b = Ball(0.2, 5.0, t=0.0, owner="YOU")
        b.roll(0.0, foot(B, sid, "N3", 0.7)[:2], 0.7, who="YOU", label="short_pass")
        b.control(0.7, "N3")
        b.roll(1.2, (1.2, 12.0), 0.3, who="N3", label="small_touch")          # two touches, every time
    B.set_ball(sid, b)
    return b


def ball_B(B):
    sid = "B"
    tr = B.tracks(sid)
    b = Ball(0.0, 5.3, t=0.0, owner="YOU")
    b.roll(0.0, foot(B, sid, "N3", 1.0)[:2], 1.0, who="YOU", label="short_pass")
    b.control(1.0, "N3")                                                        # clean this time, facing YOU
    b.roll(1.9, (3.0, 11.4), 0.6, who="N3", arrive=.2, label="dribble_touch")   # he turns... and a second touch: he waits
    b.roll(3.25, foot(B, sid, "N17", 3.5)[:2], 0.25, who="N17", label="backheel (sole drag)")    # #17 from the blind side
    b.dribble(tr["N17"], 3.5, 8.3, "N17", every=0.55)
    b.roll(8.4, foot(B, sid, "N6", 8.85)[:2], 0.45, who="N17", label="short_pass")
    b.control(8.85, "N6")
    b.roll(8.88, (-1.9, 1.35), 0.42, who="N6", label="shot")                  # first time, side-foot, low, near post
    b.control(9.3, "YOU", "dive_low", at=(-1.9, 1.35, 0.35))              # render 2: in the gloves, not beside them
    b.carry(9.3, 11.5, lambda t: (-1.9, 1.35, 0.35), "YOU", part="dive_low")  # held on the grass: no rebound
    b.carry(11.5, 12.3, pick_up(B, sid, "YOU", 11.5, 12.3, (-1.9, 1.35, 0.35)), "YOU", part="dive_low",
            label="pick up")
    b.carry(12.3, 16.8, hands(B, sid, "YOU"), "YOU", part="hands")
    b.fly(16.8, (-1.0, 3.25, 0.11), 0.35, who="YOU", part="hands", label="drop")  # drops it in front of his feet
    b.control(17.15, "YOU")
    b.roll(17.5, foot(B, sid, "N3", 18.4)[:2], 0.9, who="YOU", label="short_pass")
    b.roll(18.4, foot(B, sid, "N8", 19.3)[:2], 0.9, who="N3", label="short_pass")   # ONE touch
    b.control(19.3, "N8")
    b.dribble(tr["N8"], 19.3, 22.8, "N8", every=0.6)
    b.roll(22.8, foot(B, sid, "LEO", 24.3)[:2], 1.5, who="N8", label="long_pass")
    b.roll(24.3, foot(B, sid, "LEO", 25.1)[:2], 0.8, who="LEO", label="dribble_touch")         # met in his stride, one touch on
    b.roll(25.1, (-2.0, 40.0), 0.5, who="LEO", label="shot")                    # low, far corner, past Kai
    b.roll(25.6, (-1.85, 41.25), 0.3, who=None, label="net")              # render 2: to the back of the net
    B.set_ball(sid, b)
    return b


SCENES = [   # (scene, sequence, game t0, game t1, screen seconds) — screen = game except the freeze and UI
    ("s01", "A", 0.0, 2.4, 2.4), ("s02", "A", 2.4, 5.0, 2.6), ("s03", "A", 5.0, 8.0, 3.0),
    ("s04", "A", 8.0, 8.0, 1.4), ("s05", "A", 8.0, 10.6, 2.6), ("s06", "A", 10.6, 12.8, 2.2),
    ("s07", "A", 12.8, 15.4, 2.6), ("s08", "A", 15.4, 17.4, 2.0),
    ("s09", "M14", 0.0, 1.6, 1.6), ("s10", "M27", 0.0, 1.6, 1.6), ("s11", "M38", 0.0, 1.6, 1.6),
    ("s12", "B", 0.0, 2.6, 2.6), ("s13", "B", 2.6, 5.2, 2.6), ("s14", "B", 5.2, 7.9, 2.7),
    ("s15", "B", 7.9, 10.8, 2.9), ("s16", "B", 10.8, 12.6, 1.8), ("s17", "B", 12.6, 15.8, 3.2),
    ("s18", "B", 15.8, 18.2, 2.4), ("s19", "B", 18.2, 21.0, 2.8), ("s20", "B", 21.0, 24.4, 3.4),
    ("s21", "B", 24.4, 27.4, 3.0), ("s22", "B", 27.4, 29.8, 2.4),
    ("s23", "UI", 0, 0, 1.6), ("s24", "HT", 0.0, 3.8, 3.8), ("s25", "HT", 3.8, 3.8, 1.8), ("s26", "UI", 0, 0, 7.2),
]


def board():
    sys.path.insert(0, os.path.join(HERE, "../src"))
    import fbs19 as X
    B = X.Board(SHOTS, TEAM, rest_start=("A", "M14", "M27", "M38", "B", "HT"))
    ball_A(B)
    for m in ("M14", "M27", "M38"):
        ball_M(B, m)
    ball_B(B)
    return X, B


WAIVERS = [   # (sequence, kind, who-substring, t0, t1, why) — rules that do not apply to this moment, said out loud
    ("B", "launch", "YOU", 9.05, 9.35, "a keeper's dive is a jump, not a run: take-off is explosive by design"),
    ("B", "stop_dead", "YOU", 9.05, 9.35, "a dive ends on the grass, not on the feet"),
    ("HT", "crowd", "", 0.0, 9.9, "half-time: the ball is dead, a team talk is a huddle"),
    ("A", "launch", "DANTE", 13.95, 14.3, "a slide tackle is a throw of the body, not a sprint start"),
    ("A", "stop_dead", "DANTE", 14.2, 14.9, "a slide ends on the grass: friction stops him"),
]


def waive(sid, i):
    for q, kind, who, t0, t1, why in WAIVERS:
        if q == sid and i.code == kind and who in i.msg and t0 <= i.t <= t1:
            return why
    return None


def check(verbose=True):
    X, B = board()
    allit = {}
    for s in SHOTS:
        sid = s["id"]
        situ = [((a, b), CONTACT[k]) for q, a, b, t0, t1, k, _ in SITUATIONS if q == sid]
        iss = B.check(sid, situations=situ, facing=facing_fns(B, sid))
        kept, waived = [], []
        for i in iss:
            why = waive(sid, i)
            (waived if why else kept).append((i, why))
        iss = [i for i, _ in kept]
        allit[sid] = iss
        if verbose and waived:
            for i, why in waived:
                print(f"   waived   {i.code:14s} @ {i.t:.2f}s  {i.msg}  <- {why}")
        if verbose:
            X.checks.report(iss, f"{sid} · {s['title']}")
    return allit


def timing():
    tot = sum(s[4] for s in SCENES)
    return tot


if __name__ == "__main__":
    check()
    print(f"\nscreen total {timing():.1f} s")
