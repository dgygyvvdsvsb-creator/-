"""Side-view bicycle kick for the hero (reference: the creator's clip). Pixel figure built from limbs around the hips."""
import math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep10", "src"))
from style import *

GRN, GRN_D = (40, 168, 74), (30, 128, 56)
SK, SKD = (240, 196, 160), (214, 164, 128)
HAIR = (176, 126, 62)
WH = (245, 245, 250)
O = (252, 140, 27)
BOOT = (30, 30, 36)


def _limb(d, x0, y0, ang, L, w, cols):
    """draw a limb of length L (pixels) from (x0,y0) at angle ang (deg, 0 = up, clockwise)"""
    a = math.radians(ang)
    pts = []
    for i in range(L + 1):
        x, y = x0 + math.sin(a) * i, y0 - math.cos(a) * i
        c = cols[min(len(cols) - 1, int(i / (L + 1) * len(cols)))]
        d.rectangle([round(x - w / 2), round(y - w / 2), round(x + w / 2 - .01), round(y + w / 2 - .01)], fill=c)
        pts.append((x, y))
    return pts[-1]


KEYS = [  # phase, torso, kick leg, support leg, arm1, arm2
    (0.00, 0, 200, 180, 160, 200),       # takeoff: upright, back to the goal (goal is screen-left), facing right
    (0.30, -40, 60, 170, 120, 240),       # swing leg kicks up, body starts to fall back
    (0.55, -95, 20, 120, 60, 200),        # horizontal, scissors
    (0.70, -130, -10, 70, 30, 170),       # CONTACT: head low, kicking foot straight up over the body
    (0.85, -110, -40, 40, 10, 150),       # follow-through
    (1.00, -90, 150, 170, 200, 250),      # landed on the back, hands down
]


def _lerp_keys(p):
    for (a, *va), (b, *vb) in zip(KEYS, KEYS[1:]):
        if a <= p <= b:
            t = (p - a) / (b - a)
            t = t * t * (3 - 2 * t)
            return [x + (y - x) * t for x, y in zip(va, vb)]
    return list(KEYS[-1][1:])


def bicycle_sprite(p):
    """returns (sprite, kicking-foot tip in sprite px, hip in sprite px)"""
    torso, kick, sup, a1, a2 = _lerp_keys(p)
    N = 60
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hx, hy = N / 2, N / 2
    _limb(d, hx, hy, sup, 13, 3, [WH, SK, SK, GRN, BOOT])                  # far leg
    shoulder = _limb(d, hx, hy, torso, 10, 7, [WH, GRN, GRN, GRN])          # shorts -> shirt
    _limb(d, shoulder[0], shoulder[1], a2, 8, 2, [GRN, SK, O, O])           # far arm
    t = math.radians(torso)
    hcx, hcy = shoulder[0] + math.sin(t) * 4, shoulder[1] - math.cos(t) * 4
    d.ellipse([hcx - 4, hcy - 4, hcx + 4, hcy + 4], fill=SK)               # head
    d.pieslice([hcx - 4.5, hcy - 4.5, hcx + 4.5, hcy + 4.5], torso - 90 - 100, torso - 90 + 100, fill=HAIR)
    foot = _limb(d, hx, hy, kick, 14, 3, [WH, SK, SK, GRN, GRN, BOOT])     # kicking leg (near)
    _limb(d, shoulder[0], shoulder[1], a1, 8, 2, [GRN, SK, O, O])          # near arm, red string
    d.point((round(shoulder[0] + math.sin(math.radians(a1)) * 6), round(shoulder[1] - math.cos(math.radians(a1)) * 6)), fill=(225, 30, 40))
    # number 0 on the back
    bx, by = hx + math.sin(t) * 5, hy - math.cos(t) * 5
    d.rectangle([bx - 1, by - 1, bx + 1, by + 1], outline=WH)
    return outline(im), foot, (hx, hy)
