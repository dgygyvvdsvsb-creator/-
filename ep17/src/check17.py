"""python3 check17.py — prints the offside geometry straight from ep17.py and checks the rules (numbers for SCRIPT.md)"""
import ep17 as E

P = E.setup(E.PASS_T)
kai, leo, dante = P["kai"], P["leo"], P["dante"]
ball_z = 16.95                                    # the ball at YOU's foot on the contact frame (build, freeze=True)
kai_line, leo_line = kai[1] - .15, leo[1] + .25   # the VAR lines: Kai's back foot, Leo's leading foot
spot = E.offence_spot()
cut = E.fk_cut_point()
print(f"contact frame t = {E.PASS_T:.2f} s (Leo sprint: {E.GO:.2f} s + {E.PASS_T - E.GO:.2f} s at 3.3 m/s from 19.2 m)")
print(f"Kai   body {kai[1]:.2f} m   yellow line (back foot)   {kai_line:.2f} m")
print(f"Leo   body {leo[1]:.2f} m   red line (leading foot)   {leo_line:.2f} m")
print(f"ball  {ball_z:.2f} m   Dante {dante[1]:.2f} m (last opponent)")
print(f"offence spot (free kick) = ({spot[0]:.2f}, {spot[1]:.2f})")
print(f"free kick: short to Kai {E.FK_KAI}, YOU steals it at ({cut[0]:.2f}, {cut[1]:.2f})")
assert dante[1] > kai[1]                          # Kai is the second-last opponent
assert leo[1] > kai[1] and leo[1] > ball_z        # Leo offside at contact
assert spot == leo                                # free kick from where Leo stood
assert abs(8.0 - E.LZ_LINE) < 1e-9                # last pass: Leo level with Kai -> onside
print("OK")
