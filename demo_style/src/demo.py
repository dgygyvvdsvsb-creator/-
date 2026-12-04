"""Style demo: EP6 segments re-rendered with the new reference look
(depth-of-field, cool grade, vignette, bloom, grain, slow camera push)."""
import os, sys, math
sys.path[:0] = [os.path.join(os.path.dirname(__file__), "../../ep6/src"), os.path.join(os.path.dirname(__file__), "../../ep5/src")]
import numpy as np
from PIL import Image, ImageFilter
import ep6
from style import FW, FH, clamp, ease_in_out

# EP6 timeline pieces used for the demo: (start, end) in EP6 seconds
SEGS = [(0.0, 2.06), (38.66, 44.82), (54.67, 61.3), (68.73, ep6.TOTAL)]
UI_SCENES = {"s_choice", "s_end", "s_notyet"}          # flat navy screens: no depth blur

H, W = FH, FW
yy = np.linspace(0, 1, H)[:, None]
xx = np.linspace(-1, 1, W)[None, :]
# vignette: corners -35 %, centre untouched
VIG = 1 - 0.30 * np.clip((xx ** 2 * 0.8 + ((yy - 0.55) * 2) ** 2 * 0.6) - 0.25, 0, 1) ** 1.2
VIG = VIG[..., None].astype(np.float32)
# depth mask: background (top ~45 %) blurred, fading to sharp by ~58 %
DOF = np.clip((0.58 - yy) / 0.16, 0, 1)[..., None].astype(np.float32) * np.ones((1, W, 1), np.float32)
# top shade for caption headroom (reference: darker sky under the text)
TOPSH = (1 - 0.22 * np.clip((0.30 - yy) / 0.30, 0, 1))[..., None].astype(np.float32)
RNG = np.random.default_rng(7)
GRAIN = [RNG.normal(0, 1.6, (H, W, 1)).astype(np.float32) for _ in range(6)]


def pitch_top(a):
    """first row (from the top) that is mostly grass: everything above is background (stands/trees/sky)"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    grass = ((g > r + 25) & (g > b + 10)).mean(axis=1)
    rows = np.where(grass[200:] > 0.55)[0]
    return None if len(rows) == 0 else 200 + int(rows[0])


def post(img, t, ui):
    a = np.asarray(img.convert("RGB"), np.float32)
    if False:   # depth blur removed (user: picture looked soft)
        y0 = pitch_top(a)
        if y0 is not None and y0 > 260:
            m = np.clip((y0 - 6 - np.arange(H)) / 40.0, 0, 1)[:, None, None].astype(np.float32)
            b = np.asarray(img.convert("RGB").filter(ImageFilter.GaussianBlur(3.2)), np.float32)
            a = a * (1 - m) + b * m
    # cool grade: slight desaturation, blue lifted shadows, gentle contrast
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 0.95
    sh = np.clip(1 - lum / 140.0, 0, 1)[..., None]
    a = a + sh * np.array([-5, 0, 10], np.float32)
    a = (a - 128) * 1.06 + 124
    # bloom on highlights
    hi = np.clip((a - 200) * 2.5, 0, 255).astype(np.uint8)
    bl = np.asarray(Image.fromarray(hi).filter(ImageFilter.GaussianBlur(14)), np.float32)
    a = a + bl * 0.0
    a = a * VIG * TOPSH
    a = a + GRAIN[int(t * 30) % len(GRAIN)]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def push(img, u, seed):
    """slow push-in + drift inside every shot (reference: camera never stands still)"""
    z = 1.0 + 0.045 * ease_in_out(u)
    dx = math.sin(seed * 1.7) * 14 * u
    nw, nh = W / z, H / z
    x0 = (W - nw) / 2 + dx
    y0 = (H - nh) * 0.55
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + nw, y0 + nh), Image.BICUBIC)


OW, OH = 1080, 1920      # output: full HD


def push_hd(img, u, seed, still=False):
    """camera push done on a 3x NEAREST-upscaled copy, then area-downsampled to 1080x1920: crisp pixel edges, no smear"""
    big = img.resize((W * 3, H * 3), Image.NEAREST)
    z = 1.0 if still else 1.0 + 0.045 * ease_in_out(u)
    dx = 0 if still else math.sin(seed * 1.7) * 14 * u * 3
    nw, nh = W * 3 / z, H * 3 / z
    x0 = min(max(0.0, (W * 3 - nw) / 2 + dx), W * 3 - nw)
    y0 = (H * 3 - nh) * 0.55
    return big.resize((OW, OH), Image.BOX, box=(x0, y0, x0 + nw, y0 + nh))


def frame_hd(t):
    i = ep6.line_at(t)
    T = ep6.STARTS[i]
    end = ep6.STARTS[i + 1] if i + 1 < len(ep6.STARTS) else ep6.TOTAL
    u = clamp((t - T) / max(0.1, end - T))
    ep6.DEFER.clear()
    name = ep6.SCENES[i].__name__
    img = ep6.SCENES[i](t, u, T).convert("RGB")
    img = ep6.grade(img)
    ui = name in UI_SCENES
    img = post(img, t, ui)
    img = push_hd(img, u, i, still=ui)
    # UI + captions on a transparent 720 layer, upscaled smoothly (no camera move on text)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for fn in ep6.DEFER:
        fn(lay)
    ep6.overlay(lay, t, i)
    lay = lay.resize((OW, OH), Image.LANCZOS)
    img = img.convert("RGBA")
    img.alpha_composite(lay)
    if i > 0 and t - T < 0.07 and ep6.SCENES[i] is not ep6.SCENES[i - 1]:
        img = Image.blend(img, Image.new("RGBA", img.size, (255, 255, 255, 255)), 0.3)
    return img.convert("RGB")


def frame(t):
    i = ep6.line_at(t)
    T = ep6.STARTS[i]
    end = ep6.STARTS[i + 1] if i + 1 < len(ep6.STARTS) else ep6.TOTAL
    u = clamp((t - T) / max(0.1, end - T))
    ep6.DEFER.clear()
    name = ep6.SCENES[i].__name__
    img = ep6.SCENES[i](t, u, T).convert("RGB")
    img = ep6.grade(img)
    ui = name in UI_SCENES
    if not ui:
        img = push(img, u, i)
    img = post(img, t, ui).convert("RGBA")
    for fn in ep6.DEFER:
        fn(img)
    if i > 0 and t - T < 0.07 and ep6.SCENES[i] is not ep6.SCENES[i - 1]:
        img = ep6.flash(img, 0.3)
    ep6.overlay(img, t, i)
    return img.convert("RGB")


def timeline():
    """demo frame index -> EP6 time"""
    out = []
    for a, b in SEGS:
        n = int(round((b - a) * 30))
        out += [a + (k + 0.5) / 30 for k in range(n)]
    return out


if __name__ == "__main__":
    ts = [float(x) for x in sys.argv[1].split(",")]
    for x in ts:
        frame_hd(x).save(f"{sys.argv[2]}_{x:.2f}.png")
