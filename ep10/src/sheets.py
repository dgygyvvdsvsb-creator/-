"""Assemble the EP10 storyboard into labelled sheets. python3 sheets.py PANELDIR OUTDIR"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
import sb10
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
F = lambda w, s: ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fonts", f"Poppins-{w}.ttf"), s)
PW, PH, LH, C = 360, 640, 130, 3
groups = [sb10.PANELS[i:i + 9] for i in range(0, len(sb10.PANELS), 9)]
for gi, grp in enumerate(groups):
    rows = (len(grp) + C - 1) // C
    W = Image.new("RGB", (C * PW + (C + 1) * 12, 90 + rows * (PH + LH + 12)), (14, 16, 22))
    d = ImageDraw.Draw(W)
    d.text((20, 45), f"EP10 «ONLY ONE GLOVE» · storyboard v3 · {gi + 1}/{len(groups)}", font=F(800, 34), fill=(250, 206, 40), anchor="lm")
    for i, (sid, t, note, fn) in enumerate(grp):
        idx = sb10.PANELS.index((sid, t, note, fn))
        p = Image.open(f"{src}/{idx:02d}_{sid}.png").resize((PW, PH), Image.LANCZOS)
        x = 12 + (i % C) * (PW + 12); y = 90 + (i // C) * (PH + LH + 12)
        W.paste(p, (x, y))
        d.rectangle([x, y + PH, x + PW, y + PH + LH], fill=(28, 30, 40))
        d.rounded_rectangle([x + 10, y + PH + 12, x + 100, y + PH + 52], 10, fill=(250, 206, 40))
        d.text((x + 55, y + PH + 32), f"#{sid}", font=F(800, 24), fill=(14, 16, 22), anchor="mm")
        d.text((x + 115, y + PH + 32), f"{t} s", font=F(700, 24), fill=(200, 205, 220), anchor="lm")
        words = note.split(); lines, cur = [], ""
        for w in words:
            if len(cur + " " + w) > 26:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        for k, ln in enumerate(lines[:2]):
            d.text((x + 12, y + PH + 70 + k * 30), ln, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20), fill=(245, 245, 250))
    W.save(f"{out}/EP10_storyboard_v3_{gi + 1}.png")
print("ok")
