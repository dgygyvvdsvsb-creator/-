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
    if label:                                       # render 3: s23 passes none — the caption already says HALF-TIME.
        d.text((360, y0 + H * .86), label, font=font(900, int(34 * s)), fill=Y_, anchor="mm")
    return im


def score_chip(im, txt):
    """the match chip: minute · score (green = our side, purple = Dante's side). Centred in the band between the
    episode banner and the caption: never over the ad boards or the play (it sat on the boards at y 282 before)."""
    d = ImageDraw.Draw(im)
    fo = font(800, 22)
    w = d.textlength(txt, font=fo)
    x0, y0 = 360 - (w + 52) / 2, 100
    d.rounded_rectangle([x0, y0, x0 + w + 52, y0 + 32], 10, fill=(10, 14, 32), outline=W_, width=2)
    d.rectangle([x0 + 9, y0 + 10, x0 + 19, y0 + 22], fill=GREEN)
    d.rectangle([x0 + w + 33, y0 + 10, x0 + w + 43, y0 + 22], fill=PURPLE)
    d.text((x0 + 26 + w / 2, y0 + 16), txt, font=fo, fill=W_, anchor="mm")
    return im


VOTE = (("1", "TRUST #3. KEEP FEEDING HIM THE BALL.", "+ HE'S LEARNING FAST", "− #17 ALL GAME", Y_),
        ("2", "PLAY SAFE. I'LL FIND LEO.", "+ YOUR BEST PASS", "− DANTE IS WAITING", G_))


def vote_cards(im, k1, k2, hi=0.0):
    """EP18's card layout, EP19's options. Render 2: x 24–604 (was 40–680) so the cards stay clear of TikTok's
    right-hand buttons (x ≈ 630–710) as well as the bottom bar (everything above y 1085).
    hi (0–1): card 1 pulses when the comment box has typed "1"."""
    d = ImageDraw.Draw(im)
    X0, X1 = 24, 604
    for i, ((n, t1, plus, minus, col), k) in enumerate(zip(VOTE, (k1, k2))):
        if k <= .02:
            continue
        y = 884 + i * 104 + int(60 * (1 - min(1, k)))
        h = hi if i == 0 else 0.0
        if h > 0:
            g = int(8 * h)
            d.rounded_rectangle([X0 - g, y - g, X1 + g, y + 94 + g], 18 + g, outline=col, width=max(2, g // 2))
        d.rounded_rectangle([X0, y, X1, y + 94], 16, fill=NAVY, outline=col, width=5)
        d.ellipse([38, y + 17, 98, y + 77], fill=col, outline=(22, 18, 30), width=4)
        d.text((68, y + 47), n, font=font(900, 36), fill=(22, 18, 30), anchor="mm")
        size = 30
        while size > 18 and d.textlength(t1, font=font(900, size)) > X1 - 16 - 112:
            size -= 1
        d.text((112, y + 22), t1, font=font(900, size), fill=col, anchor="lm")
        d.text((112, y + 52), plus, font=font(800, 20), fill=W_, anchor="lm")
        d.text((112, y + 75), minus, font=font(800, 20), fill=(240, 150, 150), anchor="lm")
    return im


def comment_box(im, text, cursor):
    d = ImageDraw.Draw(im)
    Y = -90
    d.rounded_rectangle([24, 880 + Y, 604, 960 + Y], 36, fill=(250, 250, 252), outline=(22, 18, 30), width=4)
    d.text((64, 920 + Y), "Add comment…" if not text else text, font=font(800, 30),
           fill=(150, 150, 160) if not text else (22, 18, 30), anchor="lm")
    if cursor and text:
        w = d.textlength(text, font=font(800, 30))
        d.rectangle([68 + w, 902 + Y, 72 + w, 938 + Y], fill=(22, 18, 30))
    d.ellipse([538, 892 + Y, 594, 948 + Y], fill=(234, 46, 72))
    d.polygon([(556, 908 + Y), (556, 932 + Y), (578, 920 + Y)], fill=W_)
    return im
