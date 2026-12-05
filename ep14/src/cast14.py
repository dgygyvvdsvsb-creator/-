"""EP14 cast + shared helpers. Import THIS first: it loads the EP14 style (extra poses) before the older modules."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import style                                    # EP14 copy of the EP10 style (kneel / walk / carry poses)
for sub in ("ep10", "ep11", "ep12", "ep13"):
    sys.path.append(os.path.join(HERE, "..", "..", sub, "src"))
from sb13d import *                             # night stadium, pitch3d, cast10, cards, mask, captions …
import sb13d
from pitch3d import *
from cast10 import P as _P, _hair
import cast10

_old_hair = cast10._hair


def _hair_side(kind, hc, hl=None):
    """cast10 hair + a profile version (view 'side': face to screen-right, head spans x 4..12)"""
    front = _old_hair(kind, hc, hl)

    def fn(d, ox, oy, view="front"):
        if view != "side":
            return front(d, ox, oy, view)
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        if kind == "hero":
            R(3, -1, 12, 1, hc); R(3, 2, 6, 4, hc)
            for i, x in enumerate(range(3, 13, 2)):
                R(x, -3 + (i % 2), x, -2, hc)
        elif kind == "long":
            R(3, -2, 12, 1, hc); R(3, -1, 7, 7, hc)
        elif kind == "buzz":
            R(4, -1, 12, 0, hc)
        elif kind == "flat":
            R(3, -3, 12, 0, hc); R(3, 1, 5, 3, hc)
        elif kind in ("bob", "bob2"):
            R(3, -2, 12, 1, hc); R(3, 2, 7, 6, hc)
            if kind == "bob":
                R(3, 0, 12, 0, (222, 40, 44))
        else:
            R(3, -1, 12, 1, hc); R(3, 2, 6, 4, hc)
    return fn


cast10._hair = _hair_side
_hair = _hair_side

ORANGE = (250, 132, 30)
COAT = (236, 238, 244)
MEDIC = (240, 196, 40)
PURPLE = (130, 70, 200)


def _bastian_details(young=False, kneel=False):
    def fn(d, ox, oy, view="front"):
        if kneel:
            R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
            Pt = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
            R(4, 15, 13, 17, COAT); R(11, 15, 13, 17, (210, 212, 222))
            for y in range(9, 13):
                Pt(5, y, (40, 40, 50)); Pt(12, y, (40, 40, 50))
            R(10, 12, 12, 12, (220, 40, 50)); Pt(11, 11, (220, 40, 50)); Pt(11, 13, (220, 40, 50))
            R(6, 5, 11, 5, (120, 120, 128))
            return
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        Pt = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        if view == "side":                                                   # profile: coat over the body
            R(4, 8, 10, 20, COAT); R(4, 8, 5, 20, (210, 212, 222)); R(10, 9, 10, 12, (70, 80, 110))
            R(8, 12, 10, 12, (220, 40, 50)); Pt(9, 11, (220, 40, 50)); Pt(9, 13, (220, 40, 50))
            R(11, 6, 12, 6, (120, 120, 128))                                 # moustache
            return
        if view != "front":
            R(4, 15, 13, 20, COAT); R(11, 15, 13, 20, (210, 212, 222))      # coat tails from behind
            return
        R(4, 15, 13, 20, COAT); R(11, 15, 13, 20, (210, 212, 222))          # coat down to the knees
        R(8, 15, 9, 20, (200, 204, 214))                                    # the opening of the coat
        R(6, 8, 7, 11, (70, 80, 110)); R(10, 8, 11, 11, (70, 80, 110))      # blue scrubs under the lapels
        for y in range(9, 13):                                             # stethoscope round the neck
            Pt(5, y, (40, 40, 50)); Pt(12, y, (40, 40, 50))
        R(5, 13, 6, 13, (40, 40, 50)); Pt(6, 14, (190, 196, 210))
        R(10, 12, 12, 12, (220, 40, 50)); Pt(11, 11, (220, 40, 50)); Pt(11, 13, (220, 40, 50))   # red cross badge
        R(6, 5, 11, 5, (120, 120, 128) if not young else (40, 30, 26))      # moustache
    return fn


def _bag(pose, phase):
    """black medical bag in his left hand (screen-right in front view), moves with the hand"""
    def fn(d, ox, oy, view="front"):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        if view == "side":                                                   # bag swinging in the near hand
            hy = 14 + int(round(math.sin(phase * math.tau) * 1))
            hx = 9 - int(round(math.sin(phase * math.tau) * 3))
            R(hx - 2, hy + 1, hx + 3, hy + 5, (40, 30, 28)); R(hx, hy + 2, hx + 1, hy + 4, (220, 40, 50)); R(hx - 1, hy + 3, hx + 2, hy + 3, (220, 40, 50))
            return
        if view != "front" or pose.startswith("kneel"):
            return
        hy = 15
        if pose == "run":
            hy = 13 - int(math.sin(phase * math.tau) * 2)
        elif pose == "walk":
            hy = 15 + int(round(math.sin(phase * math.tau)))
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        R(14, hy + 1, 19, hy + 5, (40, 30, 28)); R(16, hy, 17, hy, (40, 30, 28))
        R(16, hy + 2, 17, hy + 4, (220, 40, 50)); R(15, hy + 3, 18, hy + 3, (220, 40, 50))
    return fn


def bastian(bag=True, **kw):
    kw.setdefault("trousers", True)
    ex = [_bastian_details(kneel=kw.get("pose", "").startswith("kneel"))]
    if bag:
        ex.append(_bag(kw.get("pose", "stand"), kw.get("phase", 0.0)))
    return style.person(Kit(COAT, (56, 62, 80), (36, 36, 44)), skin="brown", hair="grey", style="short", extra=ex, **kw)


def medic(dark=True, **kw):
    kw.setdefault("trousers", True)

    def det(d, ox, oy, view="front"):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        if view == "side":
            R(4, 12, 10, 12, (90, 90, 100)); return
        R(3, 12, 14, 12, (90, 90, 100))                                   # reflective stripe
        if view == "front":
            R(8, 9, 8, 11, (220, 40, 50)); R(7, 10, 9, 10, (220, 40, 50))
    return style.person(Kit(MEDIC, (200, 150, 30), (30, 30, 36)), skin="dark" if dark else "light",
                        hair="black" if dark else "brown", style="short", extra=[det], **kw)


def _angry(d, ox, oy, view="front"):
    if view == "side":
        d.point((ox + 10, oy + 2), fill=OL); d.point((ox + 11, oy + 3), fill=OL); return
    if view != "front":
        return
    Pt = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
    for x, y in ((5, 2), (6, 2), (7, 3), (9, 3), (10, 2), (11, 2)):
        Pt(x, y, OL)


def dante(**kw):
    """Block D striker #11, 84 — black kit with orange, dark flat top, angry brows"""
    ex = list(kw.pop("extra", []) or []) + [_angry]
    return _P(Kit((30, 30, 38), (30, 30, 38), ORANGE, 11, num_col=ORANGE), "tan", "flat", (40, 28, 22), extra=ex, **kw)


def kai(**kw):
    """Block D keeper #1, 79 — orange keeper shirt, blond bob, gloves"""
    kw.setdefault("gloves", True)
    return _P(Kit(PURPLE, (30, 30, 38), PURPLE, 1, num_col=(250, 250, 250)), "pale", "bob2", (240, 204, 96), **kw)


def leo_angry(**kw):
    ex = list(kw.pop("extra", []) or []) + [_angry]
    return cast10.leo(extra=ex, **kw)


hero, leo, einar, cruz = cast10.hero, cast10.leo, cast10.einar, cast10.cruz


def lying_of(fn, flip=False, **kw):
    sp = fn(pose="ready", **kw)
    return sp.rotate(90 if flip else -90, resample=Image.NEAREST, expand=True)


def sheet(path):
    rows = [
        [bastian(), bastian(view="back"), bastian(pose="run", phase=.25), bastian(pose="kneelreach"), bastian(pose="walk", phase=.25), bastian(mouth="open")],
        [medic(pose="carryL"), medic(dark=False, pose="carryR"), medic(view="back"), einar(mouth="open"), lying_of(einar, mouth="sad"), einar(pose="hurt", mouth="sad")],
        [dante(), dante(pose="run", phase=.3), dante(view="back"), kai(), kai(pose="ready"), kai(pose="reach")],
        [hero(), hero(pose="kneel"), hero(gloves=False, pose="run", phase=.2), leo_angry(), leo(gloves=True, pose="ready"), leo(view="back", pose="run", phase=.6)],
    ]
    S = 6
    out = Image.new("RGBA", (6 * 40 * S, len(rows) * 52 * S), (40, 44, 58, 255))
    for r, row in enumerate(rows):
        for c, sp in enumerate(row):
            out.alpha_composite(big(sp, S), (c * 40 * S + 10, r * 52 * S + 10))
    out.convert("RGB").save(path)


if __name__ == "__main__":
    sheet(sys.argv[1])
