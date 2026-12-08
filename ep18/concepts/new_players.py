"""EP18 — four NEW players: first visual concepts (DRAFT, not canon).

Brand-new characters, unrelated to anyone in EP01-EP17. Built with the series' own sprite function person() (same
24x39 body, same outline, same face construction), so they share the project's look and work with the existing
animation (life.py team standard v1 and the part renderer). Only hair, skin tone, face details, boots and socks are
new; the body is the standard one.

Nothing here changes style.py: the four new skin tones are added to the palette at runtime, in this module only.
Working labels A-D; names, numbers, nationalities, characters and abilities are NOT fixed yet.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../ep6/src"), os.path.join(HERE, "../../ep5/src"),
                os.path.join(HERE, "../../demo_style/src"), os.path.join(HERE, "../../ep17/src")]
import style
from style import person, Kit, shade

# the two teams' kits exactly as in EP17 (ours green / white shorts, theirs purple / black shorts)
GREEN, PURPLE, WHITE, BLK = (40, 168, 74), (130, 70, 200), (245, 245, 250), (34, 34, 42)

# four new skin tones, clearly apart from each other and from the existing cast (light, tan)
style.SKIN.update({
    "nA_deep":   ((82, 52, 40), (62, 38, 28)),        # A: deep brown
    "nB_golden": ((184, 124, 78), (156, 100, 60)),    # B: warm golden brown
    "nC_brown":  ((140, 92, 62), (114, 72, 46)),      # C: medium brown
    "nD_pale":   ((252, 224, 210), (230, 194, 178)),  # D: very fair, pinkish, freckles
})


def _boots(col):
    """colour the boots: the boot's upper (row 26 of the standing legs, white + outline) becomes `col`, the sole row
    stays dark. Works for the stand / ready poses (the ones the team layer uses)."""
    def f(d, ox, oy):
        im = d._image
        y = oy + 26
        for x in range(ox, ox + 18):
            if im.getpixel((x, y))[:3] in ((240, 240, 240), style.OL) and im.getpixel((x, y))[3]:
                d.point((x, y), fill=col)
    return f


def _fade(hair, skin):
    """a short skin fade: half hair, half the darker skin tone"""
    return tuple((a + b) // 2 for a, b in zip(hair, skin))


def _recolor(src, dst, rows):
    def f(d, ox, oy):
        im = d._image
        for y in rows:
            for x in range(im.width):
                if im.getpixel((x, oy + y))[:3] == src:
                    d.point((x, oy + y), fill=dst)
    return f


def _socks_down(sock, skin):
    """socks rolled down to the ankle: shin shows, a thick roll just above the boot"""
    def f(d, ox, oy):
        im = d._image
        for y in (22, 23):
            for x in range(im.width):
                c = im.getpixel((x, oy + y))[:3]
                if c in (sock, (250, 250, 250)):
                    d.point((x, oy + y), fill=skin)
        for x in range(im.width):
            c = im.getpixel((x, oy + 24))[:3]
            if c == sock:
                d.point((x, oy + 24), fill=shade(sock, 1.15))
    return f


def _socks_up(sock, skin):
    """socks pulled up over the knee: two rows of the thigh become sock"""
    def f(d, ox, oy):
        im = d._image
        for y in (20, 21):
            for x in range(im.width):
                if im.getpixel((x, oy + y))[:3] == skin:
                    d.point((x, oy + y), fill=sock)
    return f


def _pupils(col):
    """eye colour: the pupil pixels (24, 20, 28) inside the eye rows become `col`"""
    def f(d, ox, oy):
        im = d._image
        for y in (oy + 3, oy + 4):
            for x in range(ox + 4, ox + 14):
                if im.getpixel((x, y))[:3] == (24, 20, 28):
                    d.point((x, y), fill=col)
    return f


def _back_look(d, ox, oy, look, skin, brow):
    """back view, head turned over the shoulder: cheek, eye and brow drawn again on top of the new hair (same pixels
    person() draws), so life.py's head turns keep working with these hairstyles"""
    if not look:
        return
    sk, skd = style.SKIN[skin]
    R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
    if look > 0:
        R(10, 2, 12, 7, sk); R(13, 3, 13, 4, sk)
        R(11, 3, 12, 4, (250, 250, 250)); R(12, 3, 12, 4, (24, 20, 28))
        R(10, 1, 12, 1, brow); R(8, 3, 8, 4, skd)
    else:
        R(5, 2, 7, 7, sk); R(4, 3, 4, 4, sk)
        R(5, 3, 6, 4, (250, 250, 250)); R(5, 3, 5, 4, (24, 20, 28))
        R(5, 1, 7, 1, brow); R(9, 3, 9, 4, skd)


# ------------------------------------------------------------------ A — our team: tall flat-top, ear stud, gold boots
A_HAIR = (22, 18, 22)


def _hair_A(view, look=0):
    def f(d, ox, oy):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        sk, skd = style.SKIN["nA_deep"]
        fade = _fade(A_HAIR, skd)
        if view == "front":
            R(5, -6, 12, -1, A_HAIR)                      # tall flat-top block (the silhouette)
            R(5, -6, 12, -6, shade(A_HAIR, 1.6))          # flat crown edge
            R(5, 0, 12, 0, A_HAIR)                        # hairline
            R(5, 1, 5, 2, fade); R(12, 1, 12, 2, fade)    # faded sides
            R(6, 0, 6, 0, sk)                             # shaved part line on his right
            P(13, 5, (220, 222, 232))                     # silver stud, left ear
        else:
            R(5, -6, 12, 1, A_HAIR); R(5, -6, 12, -6, shade(A_HAIR, 1.6))
            R(5, 2, 12, 5, fade)                          # faded back and sides
            R(9, -1, 9, 1, skd)                           # part line
            P(4, 5, (220, 222, 232))
        if view != "front":
            _back_look(d, ox, oy, look, "nA_deep", shade(A_HAIR, .55))
    return f


def new_A(**kw):
    view = kw.get("view", "front")
    ex = [_hair_A(view, kw.get("look", 0)), _boots((246, 196, 40))]
    kw["extra"] = ex + kw.get("extra", [])
    return person(Kit(GREEN, WHITE, GREEN, 3), skin="nA_deep", hair="black", style="none", **kw)


# ------------------------------------------------------------------ B — our team: top bun, shaved sides, socks rolled down, black boots
B_HAIR = (40, 28, 24)


def _hair_B(view, look=0):
    def f(d, ox, oy):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        side = _fade(B_HAIR, style.SKIN["nB_golden"][1])
        if view == "front":
            R(6, -1, 11, 0, B_HAIR)                       # slicked back on top
            R(5, 0, 5, 2, side); R(12, 0, 12, 2, side)    # shaved sides
            R(7, -5, 10, -2, B_HAIR)                      # the bun (silhouette)
            R(7, -5, 10, -5, shade(B_HAIR, 1.4))
            R(7, -2, 10, -2, (245, 245, 250))             # white hair tie
        else:
            R(6, -1, 11, 2, B_HAIR); R(5, 0, 5, 5, side); R(12, 0, 12, 5, side); R(6, 3, 11, 5, side)
            R(7, -5, 10, -2, B_HAIR); R(7, -2, 10, -2, (245, 245, 250))
        # broad, heavy brows (front only)
        if view == "front":
            R(5, 2, 7, 2, shade(B_HAIR, .8)); R(10, 2, 12, 2, shade(B_HAIR, .8))
        if view != "front":
            _back_look(d, ox, oy, look, "nB_golden", shade(B_HAIR, .8))
    return f


def new_B(**kw):
    view = kw.get("view", "front")
    sk = style.SKIN["nB_golden"][0]
    ex = [_hair_B(view, kw.get("look", 0)), _socks_down(GREEN, sk), _boots((30, 30, 36))]
    kw["extra"] = ex + kw.get("extra", [])
    return person(Kit(GREEN, WHITE, GREEN, 8), skin="nB_golden", hair="black", style="none", **kw)


# ------------------------------------------------------------------ C — rivals: swept quiff with a side fade, socks over the knee, orange boots
C_HAIR = (26, 22, 30)


def _hair_C(view, look=0):
    def f(d, ox, oy):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        fade = _fade(C_HAIR, style.SKIN["nC_brown"][1])
        if view == "front":
            R(5, -1, 12, 0, C_HAIR)
            R(4, -3, 10, -2, C_HAIR)                      # quiff swept up and to his right (asymmetric silhouette)
            R(3, -4, 7, -4, C_HAIR)
            P(5, -3, shade(C_HAIR, 2.0)); P(8, -2, shade(C_HAIR, 2.0))
            R(11, 1, 12, 1, C_HAIR)                       # a lock falling over the left brow
            R(5, 1, 5, 2, fade); R(12, 2, 12, 2, fade)    # side fade
        else:
            R(5, -1, 12, 1, C_HAIR); R(4, -3, 10, -2, C_HAIR); R(3, -4, 7, -4, C_HAIR)
            R(5, 2, 12, 5, fade)
        if view != "front":
            _back_look(d, ox, oy, look, "nC_brown", shade(C_HAIR, .9))
    return f


def _brows_C(d, ox, oy):
    """thin, slightly raised brows: one pixel high, outer end lifted"""
    sk = style.SKIN["nC_brown"][0]
    R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
    R(6, 2, 7, 2, sk); R(10, 2, 11, 2, sk)
    bc = shade(C_HAIR, .9)
    R(6, 2, 6, 2, bc); R(7, 1, 7, 1, bc); R(10, 1, 10, 1, bc); R(11, 2, 11, 2, bc)


def new_C(**kw):
    view = kw.get("view", "front")
    sk = style.SKIN["nC_brown"][0]
    ex = [_hair_C(view, kw.get("look", 0)), _socks_up(PURPLE, sk), _boots((250, 120, 30))]
    if view == "front":
        ex.append(_brows_C)
    kw["extra"] = ex + kw.get("extra", [])
    return person(Kit(PURPLE, BLK, PURPLE, 6), skin="nC_brown", hair="black", style="none", **kw)


# ------------------------------------------------------------------ D — rivals: chin-length auburn hair, headband, freckles, light eyes
D_HAIR = (132, 62, 38)


def _hair_D(view, look=0):
    def f(d, ox, oy):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        hd = shade(D_HAIR, .8)
        band = (245, 245, 250)
        if view == "front":
            R(4, -3, 13, 0, D_HAIR)                       # full top
            R(3, 0, 4, 7, D_HAIR); R(13, 0, 14, 7, hd)    # down to the chin on both sides (wide silhouette)
            R(4, -1, 13, -1, band)                        # headband across the hairline
            P(6, -2, shade(D_HAIR, 1.3)); P(10, -3, shade(D_HAIR, 1.3))
        else:
            R(4, -3, 13, -3, D_HAIR); R(3, -2, 14, 7, D_HAIR); R(13, -1, 14, 7, hd)   # rounded crown
            R(3, -1, 14, -1, band)
            R(3, 7, 3, 7, (0, 0, 0, 0)); R(14, 7, 14, 7, (0, 0, 0, 0))
            P(6, 2, shade(D_HAIR, 1.3)); P(11, 4, shade(D_HAIR, 1.3))
        if view != "front":
            _back_look(d, ox, oy, look, "nD_pale", shade(D_HAIR, .75))
    return f


def _face_D(d, ox, oy):
    P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
    fr = (222, 150, 120)
    for x, y in ((5, 5), (6, 6), (11, 5), (12, 6), (8, 4)):  # freckles across nose and cheeks
        P(x, y, fr)
    R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
    R(6, 2, 7, 2, shade(D_HAIR, .75)); R(10, 2, 11, 2, shade(D_HAIR, .75))   # auburn brows, not black


def new_D(**kw):
    view = kw.get("view", "front")
    ex = [_hair_D(view, kw.get("look", 0)), _boots((34, 34, 42))]
    if view == "front":
        ex += [_face_D, _pupils((60, 120, 200))]
    kw["extra"] = ex + kw.get("extra", [])
    return person(Kit(PURPLE, BLK, PURPLE, 17), skin="nD_pale", hair="brown", style="none", **kw)


NEW = {"A": new_A, "B": new_B, "C": new_C, "D": new_D}
