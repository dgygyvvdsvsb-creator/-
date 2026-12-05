"""EP15 look test on the APPROVED EP6/style-demo engine (persp): reference staging, small sprites in perspective,
no rain / glow / auras / manga. Four frames: over-the-shoulder decision, wide flight, Leo's control, two faces."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../../ep6/src"), os.path.join(HERE, "../../../ep5/src"),
                os.path.join(HERE, "../../../demo_style/src")]
from persp import *
from persp import ball_trail, pretty_arc
import ep6
from style import person, Kit, hero, caption, banner, FW, FH
import demo
from PIL import Image, ImageDraw

W_, Y_, G_, R_, B_ = (250, 250, 250), C_Y, C_G, C_R, C_B
GREY, BLK, ORANGE, PURPLE = (128, 128, 140), (34, 34, 42), (250, 132, 30), (130, 70, 200)


def leo(**kw):
    return person(Kit(GREY, BLK, GREY, 9), skin="tan", hair="black", style="curly", **kw)


def dante(**kw):
    return person(Kit(BLK, BLK, ORANGE, 11, num_col=ORANGE), skin="tan", hair="black", style="short", **kw)


def kai(**kw):
    return person(Kit(PURPLE, BLK, PURPLE, 1), skin="light", hair="blond", style="spiky", **{"gloves": True, **kw})


def mate(n, **kw):
    return person(Kit(GREY, BLK, GREY, n), skin={4: "brown", 6: "light"}.get(n, "tan"), hair="dark", style="short", **kw)


def label(img, x, y, text, col):
    ep6.DEFER.append(lambda im: _label(im, x, y, text, col))


def _label(im, x, y, text, col):
    from style import font
    f = font(800, 22)
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - w / 2 - 12, y - 18, x + w / 2 + 12, y + 18], 10, fill=(14, 18, 40), outline=col, width=3)
    d.text((x - w / 2, y - 14), text, font=f, fill=col)


def finish(img, words, t=9.0):
    """reference post: grade -> post -> crisp HD; UI/captions on their own layer"""
    img = demo.post(ep6.grade(img.convert("RGB")), t, False)
    img = demo.push_hd(img, .5, 3)
    lay = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    for fn in ep6.DEFER:
        fn(lay)
    ep6.DEFER.clear()
    ep6.EP = 15
    banner(lay, 15)
    caption(lay, [(w, 0, c) for w, c in words], t, size=62, wrap=640)
    lay = lay.resize((1080, 1920), Image.LANCZOS)
    img = img.convert("RGBA"); img.alpha_composite(lay)
    return img.convert("RGB")


def f_decision():
    """ref signature: over the shoulder, pitch ahead, yellow curved pass line with small labels"""
    c = Cam(camX=0.0, camH=2.3, hor=430)
    img = backdrop(430, stadium=True)
    pitch_persp(img, c, Zgoal=42)
    goal3d(img, c, 42)
    ground_shadow(img, c, 0.3, 40.5, .45); sprite_at(img, c, kai(pose="ready"), 0.3, 40.5, height_m=1.6)
    for X, Z, n in ((4.5, 26, 4), (-6.0, 30, 6)):
        ground_shadow(img, c, X, Z, .4); sprite_at(img, c, mate(n, view="back", pose="stand"), X, Z, height_m=1.55)
    ground_shadow(img, c, 1.2, 9.5, .45); sprite_at(img, c, dante(pose="ready"), 1.2, 9.5, height_m=1.6)
    ground_shadow(img, c, -6.5, 22, .4); sprite_at(img, c, leo(pose="run", view="front", phase=.3), -6.5, 22, height_m=1.6)
    long_ = arc((0.35, 3.2, 0.1), (-6.3, 21.6, 0.5), apex=3.2)
    pretty_arc(img, c, long_, 1.0)
    short = arc((0.35, 3.2, 0.1), (1.0, 9.0, 0.3), apex=0.2)
    dotted_path(img, c, short, 1.0, col=(230, 60, 60))
    ring_on_grass(img, c, 1.2, 9.5, .9, col=(230, 60, 60))
    ring_on_grass(img, c, -6.5, 22, .9)
    x, y = c.p(-6.5, 22, 2.4); label(img, x + 20, y - 30, "LEO · FREE", Y_)
    x, y = c.p(1.2, 9.5, 2.3); label(img, x + 90, y - 10, "BLOCKED", (240, 80, 80))
    ball_at(img, c, 0.35, 3.2, 0.11)
    sprite_at(img, c, hero(view="back", pose="stand", gloves=True), 0.0, 2.6, height_m=1.6)
    ep6.DEFER.append(lambda im: ep6._lower_third_raw(im, "44' · 0–1 · BLOCK D", "ONE LANE IS OPEN", 1.0))
    return finish(img, [("ONE", W_), ("LANE", W_), ("IS", W_), ("OPEN.", Y_)])


def f_flight():
    """elevated broadcast wide: crowd on top, players small, the ball high in the sky over the halfway line"""
    c = Cam(camX=0.0, camH=5.5, hor=400)
    img = backdrop(380, stadium=True)
    pitch_persp(img, c, Zgoal=None, centre=24)
    path = arc((-3, 9, 0.1), (6, 34, 0.5), apex=7)
    pretty_arc(img, c, path, .62)
    for X, Z, sp in ((-2.0, 13, dante(view="back", pose="spread")), (3.0, 19, mate(4, view="back", pose="run", phase=.2)),
                     (6.0, 32, leo(view="back", pose="run", phase=.6)), (-3.0, 25, mate(6, view="back", pose="run", phase=.1))):
        ground_shadow(img, c, X, Z, .35); sprite_at(img, c, sp, X, Z, height_m=1.6)
    bx, by, bz = at(path, .62)
    ball_trail(img, c, path, .62, .1)
    ball_at(img, c, bx, by, bz)
    return finish(img, [("OVER", Y_), ("THE", W_), ("HALFWAY", W_), ("LINE.", W_)])


def f_control():
    """straight frontal mid shot: Leo kills it, Kai coming off his line behind"""
    c = Cam(camX=0.0, camH=1.6, hor=470)
    img = backdrop(470, stadium=True)
    pitch_persp(img, c, Zgoal=22)
    goal3d(img, c, 22)
    ground_shadow(img, c, -2.6, 15.5, .4); sprite_at(img, c, kai(pose="run", phase=.4), -2.6, 15.5, height_m=1.6)
    ground_shadow(img, c, 0.0, 6.0, .5)
    sprite_at(img, c, leo(view="back", pose="kick", phase=.35), 0.0, 6.0, height_m=1.6)
    bx, by = c.p(0.25, 5.9, 0.75)
    glow_ring(img, bx, by, 70, .8, (255, 255, 210))
    ball_at(img, c, 0.25, 5.9, 0.62, shadow_=False)
    ep6.DEFER.append(lambda im: ep6._lower_third_raw(im, "LEO · #9", "FIRST TOUCH, DEAD", 1.0))
    return finish(img, [("LEO", B_), ("KILLS", W_), ("IT", W_), ("DEAD.", Y_)])


def f_faces():
    """two faces side by side, straight on"""
    c = Cam(camX=0.0, camH=1.6, hor=520)
    img = backdrop(520, stadium=True)
    pitch_persp(img, c, Zgoal=None)
    ep6.face_closeup(img, hero(mouth="flat"), scale=18, cx=190, by=1380)
    ep6.face_closeup(img, leo(mouth="smile"), scale=18, cx=530, by=1380)
    return finish(img, [("LEO", B_), ("LOOKS", W_), ("BACK.", W_), ("AND", W_), ("NODS.", Y_)])


if __name__ == "__main__":
    out = sys.argv[1]
    ims = [f() for f in (f_decision, f_flight, f_control, f_faces)]
    for i, im in enumerate(ims):
        im.save(f"{out}/look_{i + 1}.png")
    sheet = Image.new("RGB", (4 * 540, 960))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((540, 960), Image.LANCZOS), (i * 540, 0))
    sheet.save(f"{out}/look_sheet.png")
