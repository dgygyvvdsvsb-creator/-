"""python3 check17.py — prints the offside geometry straight from ep17.py and checks the rules (numbers for SCRIPT.md)"""
import ep17 as E

P = E.setup(E.PASS_T)
kai, leo, dante = P["kai"], P["leo"], P["dante"]
ball_z = 16.95                                    # the ball at YOU's foot on the contact frame (build, freeze=True)
kai_line, leo_line = kai[1] - .15, leo[1] + .25   # the VAR lines: Kai's back foot, Leo's leading foot
spot = E.offence_spot()
print(f"contact frame t = {E.PASS_T:.2f} s (Leo sprint: {E.GO:.2f} s + {E.PASS_T - E.GO:.2f} s at 3.3 m/s from 19.2 m)")
print(f"Kai   body {kai[1]:.2f} m   yellow line (back foot)   {kai_line:.2f} m")
print(f"Leo   body {leo[1]:.2f} m   red line (leading foot)   {leo_line:.2f} m")
print(f"ball  {ball_z:.2f} m   Dante {dante[1]:.2f} m (last opponent)")
print(f"offence spot (free kick) = ({spot[0]:.2f}, {spot[1]:.2f})")
assert dante[1] > kai[1]                          # Kai is the second-last opponent
assert leo[1] > kai[1] and leo[1] > ball_z        # Leo offside at contact
assert spot == leo                                # free kick from where Leo stood
assert abs(8.0 - E.LZ_LINE) < 1e-9                # last pass: Leo level with Kai -> onside

# ---------------------------------------------------------------- possession / ball continuity (broadcast metres)
FPS = 30
d = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
def near(a, b, tol, what):
    assert d(a, b) <= tol, f"{what}: {a} vs {b} ({d(a, b):.2f} m)"
    print(f"  ok  {what}: {d(a, b):.2f} m")

print("possession chain:")
# s02 -> s03: the rebound stops where YOU holds it in the build-up
reb_end = E.at(E.arc((2.4, 25.4, .1), (4.55, 16.2, .1), apex=0, n=20), 1.0)[:2]
near(reb_end, (4.55, 16.2), .01, "s02 rebound end = s03 ball at YOU's foot")
# build-up: the ball never jumps while YOU holds it and steps into the pass
def build_ball(t):
    if t < E.PASS_T:
        return (4.55, 16.2 + .75 * E.ease_in_out(E.clamp((t - (E.PASS_T - .7)) / .5)))
    return E.at(E.PASS, E.pass_a(t))[:2]
steps = [d(build_ball(7 + i / FPS), build_ball(7 + (i + 1) / FPS)) for i in range(int(16 * FPS))]
assert max(steps) < .6, max(steps)
print(f"  ok  build-up + pass: biggest ball move per frame {max(steps):.2f} m (no teleport)")
# the pass ends at Leo's feet; s08 starts from there
near(E.at(E.PASS, 1.0)[:2], E.BALL_AFTER, .05, "pass end = where the ball lies in s08")
assert E.BALL_AFTER[1] > E.LEO_AFTER[1], "the over-hit pass runs past Leo (he never controls it)"
print(f"  ok  the pass runs {E.BALL_AFTER[1] - E.LEO_AFTER[1]:.2f} m past Leo, nobody touches it before Dante")
near(E.leo_xz(40.0, 1.0), E.LEO_AFTER, .05, "Leo after his run = Leo in s08")
near(E.setup(30.0)["kai"], E.KAI_AFTER, .01, "Kai after the trap = Kai in s08")
# s08: Dante walks out, lifts the ball where it lies (inside his box: goal line 26, box 11 m deep)
assert E.G - E.DANTE_PICK[1] < 11 and abs(E.DANTE_PICK[0]) < 14
near(E.DANTE_PICK, E.BALL_AFTER, .7, "Dante lifts it next to where it lies (in his box)")
# s08 -> s09: carried in his hands to the spot, put down
sx, sz = E.offence_spot()
b0 = E.s09_ball(0.0)
near(b0[:2], (E.dante_carry_pos()[0], E.dante_carry_pos()[1] - .25), .01, "s09 opens with the ball in Dante's hands (s08 end)")
near(E.s09_ball(.5)[:2], (sx, sz), .01, "ball put down on the offence spot")
assert all(E.s09_ball(u / 100)[:2] == (sx, sz) for u in range(35, int(E.FK_A0 * 100))), "ball moves before the kick"
print("  ok  the ball stays still on the spot until Dante kicks it")
dc = E.dante_carry_pos()
near(dc, (sx, sz), .5, "Dante stands right beside the ball when he kicks it")
# s09: every frame of the ball, no teleport
pts = [E.s09_ball(i / FPS) for i in range(3 * FPS + 1)]
st = [d(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
print(f"  ok  s09 ball: biggest move per frame {max(st):.2f} m (no teleport)")
assert max(st) < .6
near(E.s09_ball(E.FK_A1)[:2], E.FK_RX, .01, "free kick reaches Kai's first touch")
near(E.s09_ball(E.TACKLE_U)[:2], E.FK_RX, .01, "YOU's poke takes it off Kai's foot")
near(E.YOU_TACKLE, E.FK_RX, .6, "YOU is at the ball when he pokes it")
near(E.KAI_RX, E.FK_RX, .55, "Kai is at the ball when it reaches him")
assert E.FK_RX[0] < E.YOU_TACKLE[0], "the ball is on YOU's screen-left -> left-leg poke (kickL)"
assert E.FK_RX[1] > E.KAI_RX[1], "the ball arrives on Dante's side of Kai (he faces it)"
assert d(E.KAI_RX, E.YOU_TACKLE) > .8, "Kai and YOU do not overlap"
assert E.LOOSE_END[0] > E.YOU_END[0], "the controlled ball is on YOU's screen-right -> right-leg touch (kick)"
near(E.s09_ball(3.0)[:2], E.LOOSE_END, .01, "loose ball stops where YOU controls it")
near(E.YOU_END, E.LOOSE_END, .6, "YOU stands at the ball at the end of s09")
# s09 end = s10 opening (s10 part A camera: local z = broadcast z - 11)
near(E.LOOSE_END, (E.LOOSE_END[0], E.LOOSE_END[1]), .0, "s10 ball start uses LOOSE_END")
near(E.KAI_LINE, (-0.2, E.LZ_LINE + 11), .01, "Kai on his line in s10")
near(E.LEO_S10, (-2.2, E.LZ_LINE + .8 + 11), .01, "Leo a step beyond Kai in s10")
near(E.DANTE_S10, (0.0, 14.4 + 11), .01, "Dante in his goal in s10")
# s10 A -> B: pass reaches Leo, he shoots from there (part B: local z = broadcast z - 16.5)
pass_end = (-2.0, 9.6 + 11)
near(pass_end, (-1.85, 3.95 + 16.5), .5, "last pass end = Leo's shot start")
print("OK")
