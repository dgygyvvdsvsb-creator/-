"""EP11 signature frame: the hero's low diving catch (pose from the creator's reference photo), EP9/EP10 look."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ep10", "src"))
from sb10 import *

GRN, GRN_D = (40, 168, 74), (30, 128, 56)
SK, SK_D = (240, 196, 160), (214, 164, 128)
HAIR, HAIR_D = (176, 126, 62), (140, 96, 44)
O, O_D = (252, 140, 27), (206, 98, 14)
WH, WH_D = (245, 245, 250), (205, 205, 215)


def hero_lowdive(blink=False):
    """side view, flying low to screen-right, both gloves on the ball (ball drawn by the caller at BALL)"""
    im = Image.new("RGBA", (48, 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c)
    # trailing upper leg: straight back
    R(10, 11, 15, 13, SK); R(3, 10, 9, 12, GRN); R(3, 10, 9, 10, WH)      # thigh skin, green sock with white top
    R(0, 9, 2, 13, (30, 30, 36)); R(0, 13, 2, 13, (250, 250, 250))        # boot + sole
    # lower leg: knee bent, boot on the grass
    R(10, 14, 15, 16, SK); R(6, 15, 9, 20, GRN); R(6, 15, 9, 15, WH)
    R(4, 20, 9, 22, (30, 30, 36)); R(4, 22, 9, 22, (250, 250, 250))
    # shorts
    R(13, 10, 19, 16, WH); R(13, 15, 19, 16, WH_D)
    # torso, horizontal, stretched
    R(19, 9, 31, 16, GRN); R(19, 14, 31, 16, GRN_D)
    R(23, 10, 25, 13, (250, 250, 250)); R(24, 11, 24, 12, GRN)             # the 0 on his side
    # head, lifted, looking at the ball
    R(30, 3, 37, 10, SK); R(30, 8, 37, 10, SK_D)
    R(29, 1, 36, 4, HAIR); R(28, 2, 30, 7, HAIR)
    for x, y in ((27, 0), (29, -1), (31, 0), (33, -1), (26, 2)):         # spikes flying back
        if y >= 0:
            d.point((x, y), fill=HAIR)
    R(26, 1, 27, 2, HAIR_D); R(24, 3, 25, 3, HAIR_D)
    if blink:
        R(35, 6, 36, 6, OL)
    else:
        d.point((35, 5), fill=(40, 160, 70)); d.point((35, 6), fill=OL)
    R(34, 4, 36, 4, OL)                                                    # focused brow
    R(36, 8, 37, 8, (150, 40, 50))                                         # mouth (effort)
    # arms reaching forward
    R(31, 10, 34, 12, GRN); R(35, 11, 39, 12, SK)                          # top arm
    R(31, 13, 34, 15, GRN_D); R(35, 14, 38, 15, SK)                        # bottom arm
    d.point((38, 12), fill=(225, 30, 40)); d.point((37, 12), fill=(225, 30, 40))   # red bracelet, right wrist
    # gloves around the ball (ball centre ~ (44, 15), r 4)
    R(39, 9, 44, 12, O); R(39, 12, 40, 12, O_D)                            # top glove over the ball
    R(39, 16, 44, 19, O); R(39, 19, 44, 19, O_D)                           # bottom glove under it
    for x in (41, 43):
        d.point((x, 9), fill=(255, 190, 90))
    return outline(im)


BALL = (43.0, 14.5)


_BGC = {}


def frame(t=0.0, rain_on=True, text=True, rot=0.0, dy=0.0, ball_xy=None, splash=True, ring_on=True, land=0.0, dx=0.0):
    img = new()
    # background: ad boards + blurred crowd, wet floodlit pitch (low camera, at grass level)
    def mk():
        im = new((20, 24, 36)); wall(im, 520); tint(im, (0, 0, 20), 110)
        crowd_rows(im, 470, 2, seed=21, scale=3)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 520, FW, 620], fill=(30, 50, 110))
        for x, txt in ((60, "GUARDIAN"), (380, "BLOCK S · BLOCK A")):
            d.text((x, 570), txt, font=font(800, 40), fill=(220, 226, 240), anchor="lm")
        im = im.filter(ImageFilter.GaussianBlur(5))
        turf(im, 620, line=False)
        d = ImageDraw.Draw(im)
        # the goal line and the post are well BEHIND him: he came off his line before diving
        d.rectangle([0, 752, FW, 758], fill=(236, 240, 236))                # goal line (further back)
        d.rectangle([696, 450, 714, 760], fill=OL); d.rectangle([699, 450, 711, 757], fill=(250, 250, 252))   # post, smaller (farther)
        nt = Image.new("RGBA", im.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(nt)
        for x in range(714, FW + 20, 18):
            nd.line([(x, 450), (x, 756)], fill=(255, 255, 255, 80), width=2)
        for y in range(450, 757, 18):
            nd.line([(714, y), (FW, y)], fill=(255, 255, 255, 80), width=2)
        d.line([(0, 880), (FW, 880)], fill=(70, 120, 76), width=3)          # his footprints line in the wet grass
        im.alpha_composite(nt)
        return im
    if 'bg' not in _BGC:
        _BGC['bg'] = mk()
    img = _BGC['bg'].copy()
    # spotlight from the floodlights
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([60, 640, 720, 1120], fill=(255, 246, 210, 40))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(40)))
    S = 13
    sp = hero_lowdive()
    x0, y0 = 40, 1010 - sp.height * S                                        # boot just touching the grass
    y0 += dy
    x0 = int(x0 + dx)
    shadow(img, x0 + sp.width * S * 0.55, 1018, sp.width * S * 0.85 * (1 - min(abs(dy), 300) / 600), 36, 120)
    # splash off the wet grass
    for k in range(14 if splash else 0):
        a = math.pi + k / 13 * math.pi
        r = 60 + 25 * (k % 3)
        d2 = ImageDraw.Draw(img)
        px, py = x0 + 150 + math.cos(a) * r * 1.6, 1005 + math.sin(a) * r * 0.5
        d2.rectangle([px - 4, py - 4, px + 4, py + 4], fill=(200, 230, 255))
    speed(img, x0 + 560, 830, n=26, a=90, r0=260, r1=700, seed=3)
    if rot:
        bs = big(sp, S).rotate(rot, resample=Image.NEAREST, expand=True)
        cx, cy = x0 + sp.width * S / 2, y0 + sp.height * S / 2
        img.alpha_composite(bs, (int(cx - bs.width / 2), int(cy - bs.height / 2)))
        if ball_xy:
            draw_ball(img, ball_xy[0], ball_xy[1] + 8 * 6.5, 8)
        if rain_on:
            rain(img, t, a=90, n=160)
        vignette(img, a=150)
        return img.convert("RGB")
    img.alpha_composite(big(sp, S), (x0, int(y0)))
    bx, by = x0 + BALL[0] * S, y0 + BALL[1] * S
    if ball_xy:
        draw_ball(img, ball_xy[0], ball_xy[1] + 8 * 6.5, 8)
        if rain_on:
            rain(img, t, a=90, n=160)
        vignette(img, a=150)
        return img.convert("RGB")
    draw_ball(img, bx, by + 8 * 6.5, 8)
    # re-draw the top glove over the ball so the ball sits IN the hands
    g = big(sp, S).crop((39 * S, 8 * S, 46 * S, 13 * S))
    img.alpha_composite(g, (x0 + 39 * S, int(y0 + 8 * S)))
    g2 = big(sp, S).crop((39 * S, 15 * S, 46 * S, 21 * S))
    img.alpha_composite(g2, (x0 + 39 * S, int(y0 + 15 * S)))
    if ring_on:
        ring(img, bx, by, 105, C_Y, 200, 10)
    if rain_on:
        rain(img, t, a=90, n=160)
    vignette(img, a=150)
    if not text:
        return img.convert("RGB")
    banner(img, 11)
    caption(img, [("BOTH", 0, C_W), ("GLOVES.", 0, C_Y), ("ON", 0, C_W), ("THE", 0, C_W), ("BALL.", 0, C_Y)], 1)
    return img.convert("RGB")


if __name__ == "__main__":
    frame().save(sys.argv[1])
