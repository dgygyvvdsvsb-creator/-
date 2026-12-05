"""Big 'manga panel' action pose in full colour pixel art: Leo kills a high ball on his instep, airborne.
Our own drawing (pose idea from a manga panel the creator sent), drawn on a small grid and scaled with NEAREST,
1-px dark outline + one shadow tone like every sprite of the series. Front view = NO shirt number (rule)."""
import math
from PIL import Image, ImageDraw

OL = (22, 18, 28)
SKIN, SKIN_D = (205, 150, 110), (176, 122, 86)
SHIRT, SHIRT_D = (128, 128, 140), (100, 100, 114)
SHORTS, SHORTS_D = (34, 34, 42), (20, 20, 28)
SOCK, SOCK_D = (128, 128, 140), (100, 100, 114)
BOOT, BOOT_L = (30, 30, 36), (240, 240, 246)
HAIR, HAIR_L = (26, 22, 24), (70, 62, 66)
W, H = 104, 124


def lerp(a, b, t):
    return a + (b - a) * t


def _mix(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


# joints at three key moments: 0 = leg rising, 1 = contact (boot under the ball), 2 = cushioned (foot drops with it)
K = [
    dict(head=(44, 22), sh_l=(35, 35), sh_r=(55, 34), hip_l=(45, 64), hip_r=(56, 63),
         el_l=(23, 30), ha_l=(10, 26), el_r=(63, 45), ha_r=(70, 54),
         kn_f=(68, 72), ft_f=(80, 92), kn_b=(41, 86), ft_b=(48, 106)),
    dict(head=(44, 19), sh_l=(35, 32), sh_r=(55, 31), hip_l=(45, 61), hip_r=(56, 60),
         el_l=(22, 25), ha_l=(8, 22), el_r=(64, 41), ha_r=(72, 49),
         kn_f=(71, 60), ft_f=(89, 72), kn_b=(39, 82), ft_b=(47, 103)),
    dict(head=(44, 21), sh_l=(35, 34), sh_r=(55, 33), hip_l=(45, 63), hip_r=(56, 62),
         el_l=(23, 29), ha_l=(10, 27), el_r=(63, 44), ha_r=(70, 52),
         kn_f=(70, 66), ft_f=(85, 82), kn_b=(40, 84), ft_b=(47, 104)),
]


def joints(p):
    """p 0..2 between the key poses"""
    i = min(1, int(p)); t = p - i
    t = t * t * (3 - 2 * t)
    return {k: _mix(K[i][k], K[i + 1][k], t) for k in K[0]}


def _limb(d, pts, w, col, shade):
    d.line(pts, fill=OL, width=w + 2, joint="curve")
    for p in pts:
        d.ellipse([p[0] - (w + 2) / 2, p[1] - (w + 2) / 2, p[0] + (w + 2) / 2, p[1] + (w + 2) / 2], fill=OL)
    d.line(pts, fill=col, width=w, joint="curve")
    for p in pts:
        d.ellipse([p[0] - w / 2 + .5, p[1] - w / 2 + .5, p[0] + w / 2 - .5, p[1] + w / 2 - .5], fill=col)
    d.line([(x + w / 3, y + w / 3) for x, y in pts], fill=shade, width=max(1, w // 3))


def pose(p, look=1):
    """returns the RGBA sprite (W x H art px) and the boot tip in art px"""
    j = joints(p)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # back arm (his left, behind the body)
    _limb(d, [j["sh_r"], j["el_r"], j["ha_r"]], 5, SKIN_D, SKIN_D)
    _limb(d, [j["sh_r"], _mix(j["sh_r"], j["el_r"], .55)], 7, SHIRT_D, SHIRT_D)
    # back leg (bent behind, in the air)
    _limb(d, [j["hip_l"], j["kn_b"]], 9, SKIN, SKIN_D)
    _limb(d, [j["kn_b"], j["ft_b"]], 7, SOCK, SOCK_D)
    bx, by = j["ft_b"]
    d.polygon([(bx - 5, by - 2), (bx + 5, by - 3), (bx + 6, by + 2), (bx - 5, by + 3)], fill=BOOT, outline=OL)
    # shorts + torso
    hl, hr, sl, sr = j["hip_l"], j["hip_r"], j["sh_l"], j["sh_r"]
    d.polygon([(hl[0] - 6, hl[1] - 3), (hr[0] + 6, hr[1] - 4), (hr[0] + 8, hr[1] + 9), (hl[0] + 4, hl[1] + 12), (hl[0] - 8, hl[1] + 9)],
              fill=SHORTS, outline=OL)
    d.line([(hl[0] + 3, hl[1] + 2), (hl[0] + 3, hl[1] + 11)], fill=SHORTS_D)
    d.polygon([(sl[0] - 3, sl[1] - 1), (sr[0] + 3, sr[1] - 2), (hr[0] + 5, hr[1] - 2), (hl[0] - 5, hl[1] - 1)],
              fill=SHIRT, outline=OL)
    d.polygon([(lerp(sl[0], hl[0], .5) + 12, lerp(sl[1], hl[1], .5)), (sr[0] + 2, sr[1]), (hr[0] + 4, hr[1] - 2), (hl[0] + 8, hl[1] - 2)],
              fill=SHIRT_D)                                   # one shadow tone on the far side
    nx = lerp(sl[0], sr[0], .5)
    d.polygon([(nx - 4, sl[1] - 1), (nx + 4, sr[1] - 1), (nx, sl[1] + 4)], fill=OL)       # V collar
    d.polygon([(nx - 3, sl[1] - 1), (nx + 3, sr[1] - 1), (nx, sl[1] + 2)], fill=SKIN_D)
    # front leg: the receiving one, knee high, instep under the ball
    kf, ff = j["kn_f"], j["ft_f"]
    _limb(d, [hr, kf], 10, SKIN, SKIN_D)
    _limb(d, [hr, _mix(hr, kf, .22)], 12, SHORTS, SHORTS_D)
    _limb(d, [kf, ff], 8, SOCK, SOCK_D)
    ang = math.atan2(ff[1] - kf[1], ff[0] - kf[0])
    ca, sa = math.cos(ang), math.sin(ang)
    boot = [(-2, -5), (9, -4), (11, 1), (8, 5), (-2, 5)]
    pts = [(ff[0] + x * ca - y * sa, ff[1] + x * sa + y * ca) for x, y in boot]
    d.polygon(pts, fill=BOOT, outline=OL)
    d.line([pts[1], pts[2]], fill=BOOT_L)                     # white boot detail
    tip = (ff[0] + 5 * ca + 6 * sa, ff[1] + 5 * sa - 6 * ca)  # top of the instep (boot local (5,-6))
    # front arm, out wide for balance
    _limb(d, [sl, j["el_l"], j["ha_l"]], 5, SKIN, SKIN_D)
    _limb(d, [sl, _mix(sl, j["el_l"], .5)], 7, SHIRT, SHIRT_D)
    hx, hy = j["ha_l"]
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=SKIN, outline=OL)
    # neck + head (eyes on the ball)
    hx, hy = j["head"]
    _limb(d, [(nx, sl[1] - 1), (hx + 1, hy + 6)], 5, SKIN_D, SKIN_D)
    d.ellipse([hx - 8, hy - 9, hx + 8, hy + 9], fill=SKIN, outline=OL)
    d.ellipse([hx - 7, hy - 8, hx + 7, hy + 8], fill=SKIN_D)
    d.ellipse([hx - 8, hy - 8, hx + 5, hy + 8], fill=SKIN)
    # long dark hair, swept by the jump
    d.polygon([(hx - 10, hy - 2), (hx - 9, hy - 10), (hx - 2, hy - 13), (hx + 7, hy - 12), (hx + 11, hy - 6),
               (hx + 10, hy + 2), (hx + 6, hy - 4), (hx + 1, hy - 5), (hx - 4, hy - 3), (hx - 7, hy + 4), (hx - 11, hy + 8)],
              fill=HAIR, outline=OL)
    for k in range(4):                                         # strands blown back (he is rising)
        x0 = hx - 7 + k * 4
        d.line([(x0 + 2, hy - 11), (x0 - 5, hy - 15 + (k % 2) * 2)], fill=OL, width=3)
        d.line([(x0 + 2, hy - 11), (x0 - 4, hy - 14 + (k % 2) * 2)], fill=HAIR, width=1)
    d.line([(hx - 3, hy - 9), (hx + 5, hy - 10)], fill=HAIR_L)
    # face: eyes look down-right at the ball, small open mouth (focus)
    for ex in (hx - 3, hx + 3):
        d.rectangle([ex, hy, ex + 1, hy + 1], fill=(250, 250, 250))
        d.point((ex + 1, hy + 1), fill=OL)
        d.line([(ex - 1, hy - 2), (ex + 2, hy - 2)], fill=OL)
    d.ellipse([hx - 1, hy + 4, hx + 2, hy + 6], fill=(120, 40, 40), outline=OL)
    return im, tip


def contact_marks(d, x, y, s, a=255):
    """little ink ticks around the boot at contact (manga 'tap' marks) — drawn on the full-res frame"""
    for ang, r0, r1 in ((-150, 1.2, 2.2), (-120, 1.3, 2.4), (-30, 1.2, 2.1), (20, 1.4, 2.3), (160, 1.3, 2.1)):
        a_ = math.radians(ang)
        d.line([(x + math.cos(a_) * r0 * s, y + math.sin(a_) * r0 * s), (x + math.cos(a_) * r1 * s, y + math.sin(a_) * r1 * s)],
               fill=(255, 255, 255, a), width=max(3, int(s * .18)))
