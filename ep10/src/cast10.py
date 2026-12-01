"""EP10 cast in the EP9 'Proyecto Guardian' look (dark dot eyes, distinct hair per player)."""
from style import *
import style as _st

GREY, GREY_N = (128, 128, 140), (250, 250, 250)
BLK = (34, 34, 42)
WHT = (240, 240, 246)
YEL = (246, 206, 40)
GRN = (40, 168, 74)
SKIN["pale"] = ((244, 214, 196), (222, 188, 170))
SKIN["mid"] = ((222, 176, 136), (196, 148, 110))


def _hair(kind, hc, hl=None):
    hl = hl or shade(hc, 1.3)

    def fn(d, ox, oy, view="front"):
        R = lambda x0, y0, x1, y1, c: d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=c)
        P = lambda x, y, c: d.point((ox + x, oy + y), fill=c)
        if view == "back":
            top = {"flat": -3, "hero": -1, "bob": -2, "bob2": -2, "long": -2, "locs": -2}.get(kind, -1)
            bot = {"bob": 7, "bob2": 7, "long": 7, "locs": 4}.get(kind, 5)
            R(4 - (kind in ("bob", "bob2", "long")), top, 13 + (kind in ("bob", "bob2", "long")), bot, hc)
            if kind == "hero":
                for i, x in enumerate(range(3, 15, 2)):
                    R(x, -3 + (i % 2), x, -2, hc)
            if kind == "bob":
                R(3, 0, 14, 0, (222, 40, 44))
            if kind in ("long", "locs", "bob", "bob2"):              # strands so the back of the head reads as hair
                for x in (6, 9, 12):
                    R(x, top + 2, x, bot - 1, shade(hc, 1.8) if kind != "bob" else shade(hc, 1.25))
            return
        if kind == "hero":          # light-brown spiky mop, EP9
            R(4, -1, 13, 1, hc); R(4, 2, 4, 3, hc); R(13, 2, 13, 2, hc)
            for i, x in enumerate(range(3, 15, 2)):
                R(x, -3 + (i % 2), x, -2, hc)
                P(x + 1, -2, hc)
            for x in (6, 9, 12):
                pass
            R(5, 2, 7, 2, OL); R(9, 2, 11, 2, OL)                # strong brows
        elif kind in ("bob", "bob2"):   # Rafa: brown bob (+ red headband unless bob2)
            R(3, -2, 14, 1, hc); R(3, 2, 4, 6, hc); R(13, 2, 14, 6, hc)
            if kind == "bob":
                R(3, 0, 14, 0, (222, 40, 44))
        elif kind == "long":        # Leo: black hair down to the jaw
            R(4, -2, 13, 1, hc); R(3, -1, 4, 7, hc); R(13, -1, 14, 7, hc)
        elif kind == "buzz":
            R(4, -1, 13, 0, hc)
        elif kind == "flat":        # Cruz: bleached flat top
            R(4, -3, 13, 0, hc)
            for x in (5, 8, 11):
                P(x, -3, hl)
            R(4, 1, 4, 2, shade(hc, 0.7)); R(13, 1, 13, 2, shade(hc, 0.7))
        elif kind == "locs":        # Benali: short locs
            R(4, -2, 13, 1, hc)
            for x in (4, 6, 8, 10, 12, 13):
                R(x, 2, x, 3, hc)
        elif kind == "short":
            R(4, -1, 13, 1, hc); R(4, 2, 4, 3, hc); R(13, 2, 13, 3, hc)
        elif kind == "angry":       # Salas: buzz + angry brows
            R(4, -1, 13, 0, hc)
            P(5, 2, OL); P(6, 2, OL); P(7, 3, OL); P(11, 2, OL); P(10, 2, OL); P(9, 3, OL)
    return fn


def _green_eyes(d, ox, oy):
    pass


def P(kit, skin, kind, hc, eyes=None, **kw):
    ex = list(kw.pop("extra", []) or [])
    old = _st.EYE_TOP[0]
    if eyes:
        _st.EYE_TOP[0] = eyes
    try:
        sp = person(kit, skin=skin, hair="dark", style="none", extra=[_hair(kind, hc)] + ex, **kw)
    finally:
        _st.EYE_TOP[0] = old
    return sp


# ---------------- Block S
def hero(**kw):
    kw.setdefault("bracelet", True)
    kw.setdefault("gloves", True)
    return P(Kit(GRN, (245, 245, 250), GRN, 0), "light", "hero", (176, 126, 62), eyes=(40, 160, 70), **kw)


def rafa(**kw):
    kw.setdefault("gloves", True)
    return P(Kit(YEL, BLK, YEL, 13, num_col=(250, 250, 250)), "mid", "bob", (92, 52, 28), **kw)


def leo(**kw):
    return P(Kit(GREY, BLK, GREY, 9), "tan", "long", (26, 22, 24), **kw)


def einar(**kw):
    return P(Kit(GREY, BLK, GREY, 4), "pale", "buzz", (232, 222, 196), **kw)


# ---------------- Block A
def cruz(**kw):
    return P(Kit(WHT, WHT, WHT, 7, num_col=(30, 30, 40)), "tan", "flat", (244, 234, 176), **kw)


def ten(**kw):
    return P(Kit(BLK, BLK, BLK, 10), "light", "short", (60, 40, 28), **kw)


def salas(**kw):
    kw.setdefault("gloves", True)
    return P(Kit(BLK, BLK, BLK, 1), "mid", "angry", (26, 22, 24), **kw)


def benali(**kw):
    return P(Kit(WHT, WHT, WHT, 9, num_col=(30, 30, 40)), "dark", "locs", (20, 16, 18), **kw)


def sheet(path):
    rows = [
        [hero(), hero(view="back"), hero(pose="ready"), hero(pose="reach"), hero(pose="run", phase=.25), hero(mouth="open")],
        [rafa(), rafa(pose="ready"), rafa(mouth="sad"), leo(), einar(), rafa(pose="hurt")],
        [cruz(), cruz(pose="run", phase=.3), ten(), salas(), benali(), benali(pose="kick", phase=.6)],
    ]
    S = 6
    out = Image.new("RGBA", (6 * 34 * S, len(rows) * 52 * S), (40, 44, 58, 255))
    for r, row in enumerate(rows):
        for c, sp in enumerate(row):
            out.alpha_composite(big(sp, S), (c * 34 * S + 10, r * 52 * S + 10))
    out.convert("RGB").save(path)


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1])


def lying(fn, flip=False, **kw):
    """a player lying on the grass, side-on, arms spread (ready pose rotated), head to screen-right (or left if flip)"""
    sp = fn(pose="ready", **kw)
    return sp.rotate(90 if flip else -90, resample=Image.NEAREST, expand=True)


def bench_sit(fn, scale, **kw):
    """sitting sprite (thighs + shins) — bench drawn by the caller"""
    return fn(pose="sit", **kw)


def rafa_nb(**kw):
    """Rafa after he gave the hero his red headband (EP11 on)"""
    kw.setdefault("gloves", False)
    return P(Kit(YEL, BLK, YEL, 13, num_col=(250, 250, 250)), "mid", "bob2", (92, 52, 28), **kw)
