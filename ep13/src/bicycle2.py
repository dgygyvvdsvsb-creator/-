"""Our hero IN PROFILE (EP11 low-dive style), built from chunky parts and posed for a real overhead (bicycle) kick.
Facing right; the goal is behind him (left). He falls back, the kicking leg goes over his head, the ball goes back-left."""
import math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep10", "src"))
from style import *

GRN, GRN_D = (40, 168, 74), (30, 128, 56)
SK, SKD = (240, 196, 160), (214, 164, 128)
HAIR, HAIR_D = (176, 126, 62), (140, 96, 44)
WH, WH_D = (245, 245, 250), (205, 205, 215)
O, O_D = (252, 140, 27), (206, 98, 14)
BOOT = (30, 30, 36)
N = 96
C = N // 2


def _leg():
    im = Image.new("RGBA", (5, 17), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 4, 4], fill=WH); d.rectangle([3, 0, 4, 4], fill=WH_D)          # shorts
    d.rectangle([1, 5, 3, 9], fill=SK); d.rectangle([3, 5, 3, 9], fill=SKD)          # thigh/knee
    d.rectangle([1, 10, 3, 13], fill=GRN); d.rectangle([1, 10, 3, 10], fill=WH)      # sock
    d.rectangle([0, 14, 4, 16], fill=BOOT); d.rectangle([0, 16, 4, 16], fill=(250, 250, 250))
    return im


def _arm(bracelet=False):
    im = Image.new("RGBA", (3, 11), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 2, 3], fill=GRN); d.rectangle([0, 4, 2, 7], fill=SK)
    if bracelet:
        d.rectangle([0, 7, 2, 7], fill=(225, 30, 40))
    d.rectangle([0, 8, 2, 10], fill=O); d.rectangle([2, 8, 2, 10], fill=O_D)
    return im


def _torso_head():
    im = Image.new("RGBA", (12, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # head (profile, facing right)
    d.rectangle([2, 0, 10, 8], fill=SK); d.rectangle([2, 6, 10, 8], fill=SKD)
    d.rectangle([1, -1, 9, 2], fill=HAIR); d.rectangle([1, 2, 3, 6], fill=HAIR)        # hair on top + back of head
    for x in (2, 4, 6, 8):
        d.point((x, 0), fill=HAIR_D)
    d.point((8, 4), fill=(40, 160, 70)); d.point((8, 5), fill=OL)                     # eye looking right
    d.rectangle([9, 7, 10, 7], fill=(150, 40, 50))                                    # mouth
    # torso
    d.rectangle([1, 9, 10, 21], fill=GRN); d.rectangle([1, 9, 3, 21], fill=GRN_D)    # back is darker
    d.rectangle([2, 12, 4, 16], outline=WH)                                           # the 0 on his back
    return im


def _paste_rot(canvas, part, joint, ang):
    """paste `part` so that its top-centre sits on `joint`; ang = degrees from 'straight down', + = toward his front (right)"""
    w, h = part.size
    big_ = Image.new("RGBA", (h * 2 + 4, h * 2 + 4), (0, 0, 0, 0))
    big_.alpha_composite(part, (big_.width // 2 - w // 2, big_.height // 2))
    r = big_.rotate(ang, resample=Image.NEAREST)                                      # CCW in image = swing toward +x below the joint
    canvas.alpha_composite(r, (int(joint[0] - r.width // 2), int(joint[1] - r.height // 2)))


def _leg_tip(joint, ang, L=17):
    a = math.radians(ang)
    return (joint[0] + math.sin(a) * L, joint[1] + math.cos(a) * L)


KEYS = [  # p, body tilt back (deg CCW), kick leg, support leg, near arm, far arm  (limbs relative to the body: 0 = along the body down)
    (0.00, 0, 35, 0, -30, 30),
    (0.30, 55, 105, 25, -100, -60),
    (0.58, 110, 95, 25, -150, -120),      # CONTACT: back flat in the air, kicking leg straight UP over him
    (0.80, 100, 45, 70, -160, -140),      # scissors: legs swap
    (1.00, 90, 10, 20, -175, -170),       # landed on his back/hands
]


def pose(p):
    for (a, *va), (b, *vb) in zip(KEYS, KEYS[1:]):
        if a <= p <= b:
            t = (p - a) / (b - a); t = t * t * (3 - 2 * t)
            return [x + (y - x) * t for x, y in zip(va, vb)]
    return list(KEYS[-1][1:])


def sprite(p):
    """returns (rotated sprite, kicking-foot position in sprite px, hip position in sprite px)"""
    body, kick, sup, a1, a2 = pose(p)
    cv = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    hip = (C, C)
    _paste_rot(cv, _arm(), (C, C - 11), a2)                       # far arm (behind)
    _paste_rot(cv, _leg(), hip, sup)                              # support leg
    th = _torso_head()
    cv.alpha_composite(th, (C - 6, C - 21))                       # torso above the hips
    _paste_rot(cv, _leg(), hip, kick)                             # kicking leg (near)
    _paste_rot(cv, _arm(bracelet=True), (C + 1, C - 11), a1)      # near arm, red string on the right wrist
    cv = outline(cv)
    foot = _leg_tip(hip, kick)
    r = cv.rotate(body, resample=Image.NEAREST)                   # tilt back (CCW): head goes left/down, feet go up
    th_ = math.radians(body)
    dx, dy = foot[0] - C, foot[1] - C
    fx = C + dx * math.cos(th_) + dy * math.sin(th_)
    fy = C - dx * math.sin(th_) + dy * math.cos(th_)
    return r, (fx, fy), hip
