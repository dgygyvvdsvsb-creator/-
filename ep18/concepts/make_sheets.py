"""concept sheets for the four new EP18 players (DRAFT). python3 make_sheets.py OUTDIR"""
import os, sys
os.environ.setdefault("PLATFORM", "tiktok")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import new_players as N
import ep17 as E
import ep6
from style import font, big, shadow, OL, C_Y
from PIL import Image, ImageDraw

W, H = 1080, 1920
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../out/concepts")
os.makedirs(OUT, exist_ok=True)
WH, GR = (255, 255, 255), (200, 205, 225)

INFO = {
    "A": dict(team="OUR TEAM (green)", origin="Senegal · Dakar (draft) · Wolof, French + English", num=4,
              lines=[("SILHOUETTE", "tall flat-top: the tallest head on the pitch"),
                     ("HAIR", "black high-top, faded sides, shaved part line"),
                     ("FACE", "deep brown skin, straight heavy brows"),
                     ("KIT", "green #4 (number is a placeholder)"),
                     ("DETAILS", "silver ear stud · gold boots")]),
    "B": dict(team="OUR TEAM (green)", origin="Brazil · Recife (draft) · Portuguese + English", num=8,
              lines=[("SILHOUETTE", "small top bun above the head"),
                     ("HAIR", "dark brown, pulled back, shaved sides, white hair tie"),
                     ("FACE", "warm golden-brown skin, broad brows"),
                     ("KIT", "green #8 (placeholder), socks rolled down to the ankle"),
                     ("DETAILS", "bare shins · black boots")]),
    "C": dict(team="RIVALS (purple)", origin="Indonesia · Surabaya (draft) · Indonesian + English", num=6,
              lines=[("SILHOUETTE", "asymmetric quiff swept to one side"),
                     ("HAIR", "black, swept up, a lock over one brow, side fade"),
                     ("FACE", "medium brown skin, thin raised brows"),
                     ("KIT", "purple #6 (placeholder), socks pulled over the knee"),
                     ("DETAILS", "long purple socks · orange boots")]),
    "D": dict(team="RIVALS (purple)", origin="Poland · Gdańsk (draft) · Polish + English", num=17,
              lines=[("SILHOUETTE", "chin-length hair: the widest head"),
                     ("HAIR", "auburn, chin length, white sports headband"),
                     ("FACE", "very fair skin, freckles, light blue eyes"),
                     ("KIT", "purple #17 (placeholder)"),
                     ("DETAILS", "headband · freckles · black boots")]),
}


def page():
    return ep6.navy_bg().resize((W, H), Image.NEAREST).convert("RGBA")


def header(img, title, sub):
    d = ImageDraw.Draw(img)
    d.text((W / 2, 64), "FROM ZERO TO LEGEND · EP18", font=font(800, 30), fill=C_Y, anchor="mm")
    d.text((W / 2, 126), title, font=font(800, 60), fill=WH, anchor="mm", stroke_width=4, stroke_fill=OL)
    d.text((W / 2, 180), sub, font=font(700, 24), fill=GR, anchor="mm")
    d.rounded_rectangle([W - 250, 30, W - 30, 74], 12, fill=(200, 50, 70), outline=OL, width=3)
    d.text((W - 140, 52), "DRAFT · NOT CANON", font=font(800, 20), fill=WH, anchor="mm")


def tile(img, x, y, w, h, sp, scale, label, sub="", field=True):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(14, 20, 50), outline=(60, 80, 140), width=3)
    if field:
        for k in range(6):
            yy = y + h * .55 + k * (h * .45 - 60) / 6
            d.rectangle([x + 6, yy, x + w - 6, yy + (h * .45 - 60) / 6], fill=(42, 150, 72) if k % 2 else (36, 132, 60))
    s = big(sp, scale)
    cx, by = x + w / 2, y + h - 70
    shadow(img, cx, by, s.width * .55, 18, 80)
    img.alpha_composite(s, (int(cx - s.width / 2), int(by - s.height)))
    d = ImageDraw.Draw(img)
    d.text((x + w / 2, y + h - 44), label, font=font(800, 24), fill=C_Y, anchor="mm")
    if sub:
        d.text((x + w / 2, y + h - 18), sub, font=font(700, 16), fill=GR, anchor="mm")


def silhouette(sp):
    out = Image.new("RGBA", sp.size, (230, 232, 245, 255))
    out.putalpha(sp.getchannel("A"))
    return out


# ------------------------------------------------------------ page 0: the line-up and the silhouettes
p = page()
header(p, "FOUR NEW PLAYERS", "first concepts · 4 vs 4 · next to the existing cast")
d = ImageDraw.Draw(p)
rows = [("OUR TEAM", [(E.you(), "YOU", "existing"), (E.leo(), "LEO", "existing"), (N.new_A(), "NEW A", "concept"),
                      (N.new_B(), "NEW B", "concept")]),
        ("RIVALS", [(E.dante(), "DANTE", "existing"), (E.kai(), "KAI", "existing"), (N.new_C(), "NEW C", "concept"),
                    (N.new_D(), "NEW D", "concept")])]
y = 220
cw = (W - 16 * 5) / 4
for name, items in rows:
    d.text((40, y + 4), name, font=font(800, 28), fill=C_Y)
    y += 44
    for i, (sp, lab, sub) in enumerate(items):
        tile(p, 16 + i * (cw + 16), y, cw, 380, sp, 8, lab, sub)
    y += 396
d = ImageDraw.Draw(p)
d.text((W / 2, y + 30), "SILHOUETTES (all eight must read apart)", font=font(800, 28), fill=WH, anchor="mm")
y += 64
allsp = [E.you(), E.leo(), N.new_A(), N.new_B(), E.dante(), E.kai(), N.new_C(), N.new_D()]
labs = ["YOU", "LEO", "A", "B", "DANTE", "KAI", "C", "D"]
for i, sp in enumerate(allsp):
    s = big(silhouette(sp), 5)
    cx = 70 + i * 134
    p.alpha_composite(s, (int(cx - s.width / 2), int(y)))
    d.text((cx, y + s.height + 22), labs[i], font=font(800, 22), fill=C_Y if len(labs[i]) == 1 else GR, anchor="mm")
y += 260
d.text((W / 2, y + 10), "SKIN TONES — all different", font=font(800, 26), fill=WH, anchor="mm")
y += 40
import style
tones = [("YOU, KAI", "light"), ("LEO, DANTE", "tan"), ("A", "nA_deep"), ("B", "nB_golden"), ("C", "nC_brown"),
         ("D", "nD_pale")]
for i, (lab, k) in enumerate(tones):
    x = 60 + i * 165
    d.rounded_rectangle([x, y, x + 130, y + 56], 10, fill=style.SKIN[k][0], outline=OL, width=3)
    d.text((x + 65, y + 80), lab, font=font(800, 20), fill=C_Y if len(lab) == 1 else GR, anchor="mm")
p.convert("RGB").save(os.path.join(OUT, "new_players_0_lineup.png"))

# ------------------------------------------------------------ pages 1-4: one per concept
for n, (key, mk) in enumerate(N.NEW.items(), 1):
    inf = INFO[key]
    p = page()
    header(p, f"NEW PLAYER {key}", f"{inf['team']} · {inf['origin']}")
    cw = (W - 16 * 4) / 3
    items = [(mk(), "FRONT", ""), (mk(view="back"), "BACK", "number on the back"),
             (mk(view="back", look=1), "OVER THE SHOULDER", "head turn (animation)"),
             (mk(pose="ready"), "READY", "team-layer stance"), (mk(pose="run", phase=.25), "RUN", ""),
             (mk(mouth="grin"), "JOY", "")]
    for i, (sp, lab, sub) in enumerate(items):
        r, c = divmod(i, 3)
        tile(p, 16 + c * (cw + 16), 220 + r * 396, cw, 380, sp, 8, lab, sub)
    # close-up of the face
    y0 = 220 + 2 * 396
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([16, y0, 470, y0 + 640], 18, fill=(14, 20, 50), outline=(60, 80, 140), width=3)
    face = mk().crop((0, 0, 24, 21))
    fb = big(face, 17)
    p.alpha_composite(fb, (int(243 - fb.width / 2), y0 + 40))
    d = ImageDraw.Draw(p)
    d.text((243, y0 + 610), "CLOSE-UP", font=font(800, 24), fill=C_Y, anchor="mm")
    d.rounded_rectangle([486, y0, W - 16, y0 + 640], 18, fill=(14, 20, 50), outline=(60, 80, 140), width=3)
    yy = y0 + 34
    for k, v in inf["lines"]:
        d.text((510, yy), k, font=font(800, 22), fill=C_Y)
        yy += 32
        words, line = v.split(), ""
        for w_ in words:
            t = (line + " " + w_).strip()
            if d.textlength(t, font=font(700, 22)) > W - 16 - 530:
                d.text((510, yy), line, font=font(700, 22), fill=WH); yy += 30; line = w_
            else:
                line = t
        d.text((510, yy), line, font=font(700, 22), fill=WH)
        yy += 46
    d.text((510, y0 + 600), "name · character · role: not decided", font=font(700, 18), fill=GR)
    p.convert("RGB").save(os.path.join(OUT, f"new_players_{n}_{key}.png"))
print("sheets ->", OUT)
