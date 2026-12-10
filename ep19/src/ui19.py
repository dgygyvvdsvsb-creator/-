"""EP19 · new UI pieces, drawn straight onto a frame (same look as EP17/EP18 chips: navy, 3 px outline, Poppins 800).

  minute(im, "14'", k)        the montage minute chip, top-right under the banner; k 0..1 pops it in
  scoreboard(im, "HT", k)     the half-time board: crests, 1–1, HT
Nothing here touches the shared engine: it only imports style.font and the EP17 palette.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../ep18/src")]
import frames18 as F                                    # noqa: E402
from PIL import ImageDraw                               # noqa: E402

font, W_, Y_, R_, G_, NAVY = F.font, F.W_, F.Y_, F.R_, F.G_, F.NAVY
PURPLE = (150, 80, 210)
GREEN = (40, 170, 80)


def _pop(k):
    """overshoot spring 0 -> 1.12 -> 1"""
    if k <= 0:
        return 0.0
    if k < .6:
        return 1.12 * k / .6
    return 1.12 - .12 * min(1.0, (k - .6) / .4)


def minute(im, txt, k=1.0, col=Y_):
    s = _pop(k)
    if s <= .02:
        return im
    d = ImageDraw.Draw(im)
    size = int(40 * s)
    fo = font(900, size)
    w = d.textlength(txt, font=fo)
    cx, cy = 600, 300
    d.rounded_rectangle([cx - w / 2 - 22, cy - size * .8, cx + w / 2 + 22, cy + size * .8], 14, fill=(10, 14, 32),
                        outline=col, width=4)
    d.text((cx, cy), txt, font=fo, fill=col, anchor="mm")
    return im


def scoreboard(im, label="HT", k=1.0, home=1, away=1):
    s = _pop(k)
    if s <= .02:
        return im
    d = ImageDraw.Draw(im)
    W, H = int(560 * s), int(170 * s)
    x0, y0 = 360 - W // 2, 560 - H // 2
    d.rounded_rectangle([x0, y0, x0 + W, y0 + H], 22, fill=NAVY, outline=W_, width=6)
    for cx, col in ((x0 + W * .16, GREEN), (x0 + W * .84, PURPLE)):            # crests
        r = int(38 * s)
        d.rounded_rectangle([cx - r, y0 + H * .28, cx + r, y0 + H * .28 + 2 * r], 10, fill=col, outline=(22, 18, 30), width=4)
    d.text((360, y0 + H * .46), f"{home} – {away}", font=font(900, int(78 * s)), fill=W_, anchor="mm",
           stroke_width=4, stroke_fill=(22, 18, 30))
    d.text((360, y0 + H * .86), label, font=font(900, int(34 * s)), fill=Y_, anchor="mm")
    return im
