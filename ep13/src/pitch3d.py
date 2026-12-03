"""A real football pitch in metres + a pinhole camera, so lines, goals, players and the ball always sit
in the right place. World: X along the length 0..105 (X=0 = the goal Block S attacks in EP13), Y across 0..68, Z up."""
import math
from PIL import Image, ImageDraw, ImageFilter
from style import FW, FH, OL, big, shadow

L, Wd = 105.0, 68.0
LINE = (232, 238, 232)


class Cam:
    def __init__(self, pos, look, fov=62.0):
        self.C = pos
        fx, fy, fz = (look[0] - pos[0], look[1] - pos[1], look[2] - pos[2])
        n = math.sqrt(fx * fx + fy * fy + fz * fz)
        self.f = (fx / n, fy / n, fz / n)
        r = (self.f[1], -self.f[0], 0.0)
        rn = math.hypot(r[0], r[1]) or 1
        self.r = (r[0] / rn, r[1] / rn, 0.0)
        f, rr = self.f, self.r
        self.u = (rr[1] * f[2] - rr[2] * f[1], rr[2] * f[0] - rr[0] * f[2], rr[0] * f[1] - rr[1] * f[0])
        self.F = (FW / 2) / math.tan(math.radians(fov / 2))

    def cam_xyz(self, P):
        v = (P[0] - self.C[0], P[1] - self.C[1], P[2] - self.C[2])
        dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
        return dot(v, self.r), dot(v, self.u), dot(v, self.f)

    def p(self, P):
        x, y, z = self.cam_xyz(P)
        z = max(z, 0.05)
        return (FW / 2 + self.F * x / z, FH / 2 - self.F * y / z), z

    def scale_at(self, P, height_m=1.75, sprite_px=34):
        _, z = self.cam_xyz(P)[0:3][2:3] and (None, self.cam_xyz(P)[2])
        return self.F * height_m / max(z, .3) / sprite_px


def seg(img, cam, a, b, col=LINE, w=0.12, n=40):
    """a line on the ground (z=0) from a to b, width w metres"""
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(n + 1):
        t = i / n
        P = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] if len(a) > 2 else 0.0)
        if cam.cam_xyz(P)[2] > 0.4:
            pts.append(cam.p(P))
        else:
            if len(pts) > 1:
                _poly(d, pts, w, cam, col)
            pts = []
    if len(pts) > 1:
        _poly(d, pts, w, cam, col)


def _poly(d, pts, w, cam, col):
    for (p0, z0), (p1, z1) in zip(pts, pts[1:]):
        px = max(2, int(cam.F * w / max(min(z0, z1), .3)))
        d.line([p0, p1], fill=col, width=min(px, 14))


def arc(img, cam, c, r, a0, a1, n=48, **kw):
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    for p0, p1 in zip(pts, pts[1:]):
        seg(img, cam, p0, p1, n=2, **kw)


def ground(img, cam, horizon_fill=None):
    """grass with mowing stripes across the length, drawn as projected quads (clipped at the camera)"""
    d = ImageDraw.Draw(img)
    stripes = 14
    for i in range(-4, stripes + 4):
        x0, x1 = i * L / stripes, (i + 1) * L / stripes
        col = (44, 92, 58) if i % 2 else (40, 84, 54)
        quad = []
        for (X, Y) in ((x0, -30), (x1, -30), (x1, Wd + 30), (x0, Wd + 30)):
            quad.append((X, Y))
        # clip the quad to z > 0.5 by subdividing
        pts = []
        for k in range(4):
            a, b = quad[k], quad[(k + 1) % 4]
            for j in range(30):
                t = j / 30
                P = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0)
                if cam.cam_xyz(P)[2] > 0.5:
                    pts.append(cam.p(P)[0])
        if len(pts) > 2:
            d.polygon(pts, fill=col)


def markings(img, cam):
    s = lambda a, b: seg(img, cam, a, b)
    s((0, 0), (L, 0)); s((0, Wd), (L, Wd)); s((0, 0), (0, Wd)); s((L, 0), (L, Wd)); s((L / 2, 0), (L / 2, Wd))
    arc(img, cam, (L / 2, Wd / 2), 9.15, 0, 360, n=72)
    for X0, sg in ((0, 1), (L, -1)):
        s((X0, Wd / 2 - 20.16), (X0 + sg * 16.5, Wd / 2 - 20.16)); s((X0 + sg * 16.5, Wd / 2 - 20.16), (X0 + sg * 16.5, Wd / 2 + 20.16)); s((X0 + sg * 16.5, Wd / 2 + 20.16), (X0, Wd / 2 + 20.16))
        s((X0, Wd / 2 - 9.16), (X0 + sg * 5.5, Wd / 2 - 9.16)); s((X0 + sg * 5.5, Wd / 2 - 9.16), (X0 + sg * 5.5, Wd / 2 + 9.16)); s((X0 + sg * 5.5, Wd / 2 + 9.16), (X0, Wd / 2 + 9.16))
        sp = (X0 + sg * 11, Wd / 2)
        arc(img, cam, sp, 0.08, 0, 360, n=6)
        a = math.degrees(math.acos(5.5 / 9.15))
        if sg > 0:
            arc(img, cam, sp, 9.15, -a, a, n=24)
        else:
            arc(img, cam, sp, 9.15, 180 - a, 180 + a, n=24)
    for cx, cy, a0 in ((0, 0, 0), (0, Wd, 270), (L, 0, 90), (L, Wd, 180)):
        arc(img, cam, (cx, cy), 1.0, a0, a0 + 90, n=10)


def goal(img, cam, X0, sg=1, empty_label=False):
    """goal on the goal line X0; the net goes outward (away from the pitch)"""
    d = ImageDraw.Draw(img, "RGBA")
    y0, y1, H, D = Wd / 2 - 2.5, Wd / 2 + 2.5, 2.0, 1.6     # youth goal: height ≈ 1.2 × a keeper
    back = X0 - sg * D
    net = Image.new("RGBA", img.size, (0, 0, 0, 0)); nd = ImageDraw.Draw(net)
    for k in range(13):
        y = y0 + (y1 - y0) * k / 12
        nd.line([cam.p((X0, y, H))[0], cam.p((back, y, H * .7))[0], cam.p((back, y, 0))[0]], fill=(255, 255, 255, 110), width=2)
    for k in range(6):
        z = H * k / 5
        nd.line([cam.p((back, y0, z * .7 / 1))[0], cam.p((back, y1, z * .7))[0]], fill=(255, 255, 255, 110), width=2)
    for y in (y0, y1):
        nd.polygon([cam.p((X0, y, 0))[0], cam.p((X0, y, H))[0], cam.p((back, y, H * .7))[0], cam.p((back, y, 0))[0]], fill=(255, 255, 255, 40))
    img.alpha_composite(net)
    d = ImageDraw.Draw(img)
    for a, b in (((X0, y0, 0), (X0, y0, H)), ((X0, y1, 0), (X0, y1, H)), ((X0, y0, H), (X0, y1, H))):
        pa, za = cam.p(a); pb, zb = cam.p(b)
        w = max(3, int(cam.F * .14 / min(za, zb)))
        d.line([pa, pb], fill=OL, width=w + 4); d.line([pa, pb], fill=(250, 250, 252), width=w)
    return cam.p((X0, Wd / 2, H + .8))[0]


def flag(img, cam, X, Y):
    d = ImageDraw.Draw(img)
    a, za = cam.p((X, Y, 0)); b, zb = cam.p((X, Y, 1.5)); c, _ = cam.p((X + .6, Y, 1.35)); e, _ = cam.p((X, Y, 1.2))
    d.line([a, b], fill=(240, 240, 240), width=max(2, int(cam.F * .05 / za)))
    d.polygon([b, c, e], fill=(250, 200, 40), outline=OL)


def put_sprite(img, cam, sprite, X, Y, Z=0.0, rot=0, shadow_on=True, height_m=2.05):
    _, z = cam.p((X, Y, 0))
    S = cam.F * height_m / max(z, .3) / 34
    S = max(1, int(round(S)))
    (sx, sy), _ = cam.p((X, Y, Z))
    gx, gy = cam.p((X, Y, 0))[0]
    if shadow_on:
        shadow(img, gx, gy + 2, S * 16, S * 3.5, 100)
    s = big(sprite, S)
    if rot:
        s = s.rotate(rot, resample=Image.NEAREST, expand=True)
    img.alpha_composite(s, (int(sx - s.width / 2), int(sy - s.height + 3 * S)))
    return s, (sx, sy - s.height + 3 * S), S


def ball_at(img, cam, X, Y, Z, draw_ball):
    (sx, sy), z = cam.p((X, Y, Z + .11))
    size = max(1.0, cam.F * .22 / z / 13)
    draw_ball(img, sx, sy + size * 6.5, size)
    return sx, sy


def path3d(img, cam, pts, col=(250, 206, 40), w=8):
    d = ImageDraw.Draw(img)
    sc = [cam.p(P)[0] for P in pts if cam.cam_xyz(P)[2] > .5]
    for a, b in zip(sc, sc[1:]):
        d.line([a, b], fill=col, width=w)
    return sc


def lob(a, b, h, n=30):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + 4 * h * t * (1 - t)) for t in [i / n for i in range(n + 1)]]
