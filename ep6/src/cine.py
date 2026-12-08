"""Cinema tools, from EP18 on (CINEMA_GUIDE.md §7, steps 1–4).

New file: nothing here is imported by EP1–EP17, so they render exactly as before.

1. Aimed push: `aim_box` / `aim_world` / `hd_crop`. The camera closes in on the important object (ball, goal, player,
   wall): that object stays on screen and drifts toward a composition anchor, instead of everything zooming into the
   frame centre. Done on the 3x NEAREST copy, so pixels stay crisp.
2. Ground and low cameras: `ground_world` (ankle height: boot + ball, ball in the foreground) and `sky_world`
   (worm's-eye: horizon near the bottom, a strip of crowd, the ball high in the sky). Both use the same `Cam`
   projection as every other shot, so world positions (metres) carry over between shots unchanged.
3. Top-down tactics: `Board` draws the pitch from straight above on the navy UI background, in the same world metres
   as the perspective shots: players as top-view heads in kit colours, ball, run and pass arrows, a line, free zones.
4. Phone replay: `phone_replay` shows an already-rendered shot inside a phone on navy (only when the story needs a replay).
"""
import math
from persp import *          # Cam, backdrop, pitch_persp, goal3d, ball_at, sprite_at, glow, FW, FH, lerp, clamp, ...

OW, OH = 1080, 1920          # final export size (the scene is drawn at FW x FH = 720 x 1280)


# ------------------------------------------------------------------ 1. aimed push
def aim_box(u, target, z1=1.25, anchor=None, lead=.5, ease=None, z0=1.0):
    """crop box (x0, y0, x1, y1) in 720x1280 scene pixels for shot progress u (0..1).
    target: screen point (x, y) of the important object, from Cam.p (may move every frame: a ball in flight).
    z1: zoom reached at u = 1 (1.25 = the reference's ≈25 %).
    anchor: where the target should end up on screen (default: where it already is).
    lead: how far (0..1) the target travels toward the anchor by the end of the shot."""
    e = (ease or ease_out)(clamp(u))
    z = z0 + (z1 - z0) * e
    tx, ty = target
    ax, ay = anchor if anchor else target
    ox, oy = lerp(tx, ax, lead * e), lerp(ty, ay, lead * e)       # target's position on the OUTPUT screen
    nw, nh = FW / z, FH / z
    x0 = min(max(0.0, tx - ox / z), FW - nw)                      # keep the crop inside the drawn image
    y0 = min(max(0.0, ty - oy / z), FH - nh)
    return (x0, y0, x0 + nw, y0 + nh)


def aim_world(u, c, X, Z, Y=0.0, **kw):
    """aim_box at a world point (metres), projected with the shot's camera"""
    return aim_box(u, c.p(X, Z, Y), **kw)


def to_view(box, x, y):
    """scene pixel -> output pixel (720 space) after the crop: for UI anchored to something in the world"""
    x0, y0, x1, y1 = box
    return (x - x0) * FW / (x1 - x0), (y - y0) * FH / (y1 - y0)


def hd_crop(img, box, dx=0.0, dy=0.0):
    """final 1080x1920 frame from the 720 scene: 3x NEAREST, then area-downsample the crop (crisp, no smear).
    dx, dy: shake in 720 pixels."""
    x0, y0, x1, y1 = box
    big = img.resize((FW * 3, FH * 3), Image.NEAREST)
    s = 3
    w, h = x1 - x0, y1 - y0
    sx = min(max(0.0, x0 - dx), FW - w)                           # shake never shows outside the drawn image
    sy = min(max(0.0, y0 - dy), FH - h)
    bx = sx * s, sy * s, (sx + w) * s, (sy + h) * s
    return big.resize((OW, OH), Image.BOX, box=bx)


def centre_box(u, z1=1.03):
    """the old behaviour (zoom into the frame centre), kept for before/after comparisons only"""
    z = 1.0 + (z1 - 1.0) * ease_in_out(clamp(u))
    nw, nh = FW / z, FH / z
    x0, y0 = (FW - nw) / 2, (FH - nh) * .55
    return (x0, y0, x0 + nw, y0 + nh)


# ------------------------------------------------------------------ 2. ground and low cameras
def ground_world(camX=0.0, camH=.28, hor=360, Zg=None, stadium=True, goal=True):
    """ankle-height camera (MACRO, BALL-FG). Same projection as every shot; only height and horizon change.
    Low horizon value = the stand and sky fill the top, the grass rushes toward the lens at the bottom."""
    img = backdrop(hor, stadium=stadium).convert("RGBA")
    c = Cam(camX=camX, camH=camH, hor=hor)
    pitch_persp(img, c, Zgoal=Zg)
    if goal and Zg is not None:
        goal3d(img, c, Zg)
    return img, c


_sky = {}


def _sky_backdrop(hor, rows=5):
    """worm's-eye backdrop: deep evening sky over most of the frame, then a short strip of crowd + ad band above
    the horizon. backdrop() fills everything from the horizon up with crowd, so the strip is cut from one of its
    normal stadium backdrops and placed on a sky gradient."""
    key = (hor, rows)
    if key in _sky:
        return _sky[key].copy()
    img = Image.new("RGBA", (FW, FH))
    d = ImageDraw.Draw(img)
    for y in range(FH):
        k = clamp(y / max(1, hor))
        d.line([(0, y), (FW, y)], fill=tuple(int(lerp(a, b, k)) for a, b in zip((6, 10, 30), (52, 78, 140))) + (255,))
    H0 = 900
    src = backdrop(H0, stadium=True).convert("RGBA")
    top = H0 - 26 - rows * 54
    strip = src.crop((0, top, FW, H0 + 4))
    img.alpha_composite(strip, (0, hor + 4 - strip.height))
    _sky[key] = img
    return img.copy()


def sky_world(camX=0.0, camH=.3, hor=1130, Zg=None, rows=5, goal=True):
    """SKY: camera on the grass looking along the pitch with the horizon near the bottom of the frame, so the sky
    takes most of it and a ball high in the air sits in the middle of the screen. Players far away are small."""
    img = _sky_backdrop(hor, rows)
    c = Cam(camX=camX, camH=camH, hor=hor)
    pitch_persp(img, c, Zgoal=Zg)
    if goal and Zg is not None:
        goal3d(img, c, Zg)
    return img, c


def stars_of_motion(img, x, y, k, col=(255, 255, 255)):
    """short speed ticks around a ball in the air (reference ex1 46–50 s)"""
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(8):
        a = i * math.pi / 4 + .3
        r0, r1 = 34 + 8 * k, 52 + 14 * k
        d.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))],
               fill=col + (int(170 * (1 - .4 * k)),), width=3)


# ------------------------------------------------------------------ 3. top-down tactics board
class Board:
    """pitch seen from straight above, drawn in the SAME world metres as the perspective shots.
    World X (metres, right) -> screen x; world Z (metres toward their goal) -> screen y (goal at the top), so the
    attack goes UP the screen exactly as in our over-the-shoulder shots."""

    def __init__(self, Zgoal, z_from, z_to, half_w=15.0, top=250, bottom=1150, margin=40):
        self.G, self.z0, self.z1 = Zgoal, z_from, z_to
        self.top, self.bottom = top, bottom
        self.s = min((bottom - top) / (z_to - z_from), (FW - 2 * margin) / (2 * half_w))
        self.half_w = half_w
        self.cx = FW / 2
        self.bottom = (top + bottom) / 2 + (z_to - z_from) * self.s / 2       # centred vertically in [top, bottom]

    def p(self, X, Z):
        return self.cx + X * self.s, self.bottom - (Z - self.z0) * self.s

    def draw_pitch(self, img):
        d = ImageDraw.Draw(img, "RGBA")
        x0, y0 = self.p(-self.half_w, self.z1)
        x1, y1 = self.p(self.half_w, self.z0)
        stripe = 3.0
        z = self.z0
        i = 0
        while z < self.z1:                                       # same mowing stripes, seen from above
            ya, yb = self.p(0, min(z + stripe, self.z1))[1], self.p(0, z)[1]
            d.rectangle([x0, ya, x1, yb], fill=(42, 150, 72) if i % 2 else (36, 132, 60))
            z += stripe
            i += 1
        w = max(3, int(.12 * self.s))
        L = lambda a, b, c_, e: d.line([self.p(a, b), self.p(c_, e)], fill=(240, 244, 236), width=w)
        G = self.G
        L(-self.half_w, G, self.half_w, G)                       # goal line
        L(-14, G, -14, G - 11); L(14, G, 14, G - 11); L(-14, G - 11, 14, G - 11)    # penalty box (youth, as persp)
        L(-6, G, -6, G - 4); L(6, G, 6, G - 4); L(-6, G - 4, 6, G - 4)            # 6-yard box
        sx, sy = self.p(0, G - 8)
        d.ellipse([sx - w, sy - w, sx + w, sy + w], fill=(240, 244, 236))         # penalty spot
        gx0, gy = self.p(-2.5, G)
        gx1, gy1 = self.p(2.5, G + 1.4)
        d.rectangle([gx0, gy1, gx1, gy], fill=(255, 255, 255, 30))                                    # net from above
        for i in range(1, 12):
            xx = lerp(gx0, gx1, i / 12)
            d.line([(xx, gy1), (xx, gy)], fill=(255, 255, 255, 90), width=1)
        for i in range(1, 4):
            yy = lerp(gy1, gy, i / 4)
            d.line([(gx0, yy), (gx1, yy)], fill=(255, 255, 255, 90), width=1)
        d.line([(gx0, gy), (gx1, gy)], fill=(250, 250, 255), width=w + 2)                              # posts + bar
        d.line([(gx0, gy1), (gx0, gy)], fill=(250, 250, 255), width=w)
        d.line([(gx1, gy1), (gx1, gy)], fill=(250, 250, 255), width=w)
        d.rectangle([x0, y0, x1, y1], outline=(10, 16, 40), width=4)

    def zone(self, img, X0, Z0, X1, Z1, col=(110, 222, 120), a=70, label=None):
        """free space: a soft coloured rectangle on the grass"""
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        (ax, ay), (bx, by) = self.p(X0, Z1), self.p(X1, Z0)
        d.rectangle([ax, ay, bx, by], fill=col + (a,), outline=col + (200,), width=3)
        img.alpha_composite(ov)
        if label:
            ImageDraw.Draw(img).text(((ax + bx) / 2, (ay + by) / 2), label, font=font(800, 22), fill=(255, 255, 255),
                                     anchor="mm", stroke_width=3, stroke_fill=(10, 16, 40))

    def line_across(self, img, Z, col=(250, 206, 40), w=5, dash=False):
        """a line across the pitch at depth Z (offside line, defensive line)"""
        d = ImageDraw.Draw(img)
        a, b = self.p(-self.half_w, Z), self.p(self.half_w, Z)
        if not dash:
            d.line([a, b], fill=col, width=w)
            return
        n = 24
        for i in range(0, n, 2):
            d.line([(lerp(a[0], b[0], i / n), a[1]), (lerp(a[0], b[0], (i + 1) / n), a[1])], fill=col, width=w)

    def arrow(self, img, pts, col=(250, 206, 40), upto=1.0, dashed=True, w=5):
        """run / pass arrow along world points [(X, Z), ...]; upto animates it (0..1)"""
        sp = [self.p(X, Z) for X, Z in pts]
        seg = [(sp[i], sp[i + 1]) for i in range(len(sp) - 1)]
        tot = sum(math.dist(a, b) for a, b in seg) or 1
        left = tot * clamp(upto)
        d = ImageDraw.Draw(img)
        drawn, last, ang = 0.0, sp[0], 0.0
        for a, b in seg:
            L_ = math.dist(a, b)
            if left <= 0:
                break
            f = min(1.0, left / L_) if L_ else 1.0
            e = (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
            ang = math.atan2(e[1] - a[1], e[0] - a[0])
            if dashed:
                n = max(1, int(L_ * f / 14))
                for i in range(0, n, 2):
                    d.line([(lerp(a[0], e[0], i / n), lerp(a[1], e[1], i / n)),
                            (lerp(a[0], e[0], min(1, (i + 1) / n)), lerp(a[1], e[1], min(1, (i + 1) / n)))], fill=col, width=w)
            else:
                d.line([a, e], fill=col, width=w)
            last = e
            left -= L_
        if upto > .02:
            hx, hy = last
            s = 16
            d.polygon([(hx + s * math.cos(ang), hy + s * math.sin(ang)),
                       (hx + s * .7 * math.cos(ang + 2.4), hy + s * .7 * math.sin(ang + 2.4)),
                       (hx + s * .7 * math.cos(ang - 2.4), hy + s * .7 * math.sin(ang - 2.4))], fill=col)

    def player(self, img, X, Z, shirt, hair, skin=(240, 196, 160), number=None, ring=None, facing=0.0, label=None):
        """top-view head + shoulders, pixel style: shoulders in the shirt colour, round head, hair on top.
        facing: radians, 0 = toward their goal (up the screen); a small nose tick shows where the player looks."""
        x, y = self.p(X, Z)
        r = .7 * self.s                                      # a bit bigger than life, readable on a phone
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([x - r * 1.05, y - r * .55 + 6, x + r * 1.05, y + r * .55 + 6], fill=(0, 0, 0, 70))       # shadow
        if ring:
            d.ellipse([x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5], outline=ring, width=4)
        d.ellipse([x - r, y - r * .55, x + r, y + r * .55], fill=shirt, outline=OL, width=3)              # shoulders
        hr = r * .48
        d.ellipse([x - hr, y - hr, x + hr, y + hr], fill=skin, outline=OL, width=3)                       # head
        d.ellipse([x - hr * .8, y - hr * .8, x + hr * .8, y + hr * .55], fill=hair)                        # hair (top)
        nx, ny = x + math.sin(facing) * hr * 1.15, y - math.cos(facing) * hr * 1.15
        d.ellipse([nx - 3, ny - 3, nx + 3, ny + 3], fill=skin, outline=OL)                                 # looking dir
        tag = label if label is not None else (str(number) if number is not None else None)
        if tag:
            d.text((x, y + r * .55 + 16), tag, font=font(800, 20), fill=(255, 255, 255), anchor="mm",
                   stroke_width=3, stroke_fill=(10, 16, 40))
        return x, y

    def ball(self, img, X, Z, Y=0.0):
        x, y = self.p(X, Z)
        r = max(7, .2 * self.s) * (1 + .12 * Y)           # a ball in the air looks bigger from above
        d = ImageDraw.Draw(img, "RGBA")
        if Y > 0:
            d.ellipse([x - r, y - r * .5 + Y * 6, x + r, y + r * .5 + Y * 6], fill=(0, 0, 0, 60))
        draw_ball(img, x, y - Y * 6 + r, r / 6.5)
        return x, y


def board_frame(board, bg=None):
    """navy UI background with the tactics pitch on it"""
    import ep6
    img = (bg or ep6.navy_bg()).convert("RGBA")
    board.draw_pitch(img)
    return img


# ------------------------------------------------------------------ 4. replay inside a phone
def phone_replay(shot, k=1.0, cx=360, cy=700, w=430, label=None, likes=None, t=0.0):
    """shot: an already-rendered 720x1280 scene image (the replay). Returns navy UI with a phone showing it.
    k: 0..1 entry (phone rises and scales in). label: small top line on the phone screen (e.g. 'REPLAY')."""
    import ep6
    img = ep6.navy_bg().convert("RGBA")
    e = ease_out(clamp(k))
    w = w * lerp(.85, 1.0, e)
    h = w * FH / FW
    cy = cy + (1 - e) * 220
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2 - 16, cy - h / 2 - 22, cx + w / 2 + 16, cy + h / 2 + 22], 44, fill=(20, 22, 32),
                        outline=OL, width=6)
    scr = shot.convert("RGBA").resize((int(w), int(h)), Image.BOX)
    m = Image.new("L", scr.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.width - 1, scr.height - 1], 26, fill=255)
    img.paste(scr, (int(cx - w / 2), int(cy - h / 2)), m)
    d.rounded_rectangle([cx - 40, cy - h / 2 - 14, cx + 40, cy - h / 2 - 6], 4, fill=(8, 8, 12))     # speaker slot
    if label:
        bx, by = cx - w / 2 + 18, cy - h / 2 + 18
        d.rounded_rectangle([bx, by, bx + 150, by + 38], 10, fill=(220, 40, 50))
        dot = (int(t * 2) % 2 == 0)
        if dot:
            d.ellipse([bx + 12, by + 13, bx + 24, by + 25], fill=(255, 255, 255))
        d.text((bx + 88, by + 19), label, font=font(800, 20), fill=(255, 255, 255), anchor="mm")
    if likes is not None:
        lx, ly = cx + w / 2 - 20, cy + h / 2 - 30
        d.text((lx, ly), f"{likes} LIKES", font=font(800, 24), fill=(255, 255, 255), anchor="rm",
               stroke_width=3, stroke_fill=(10, 16, 40))
    return img


# ------------------------------------------------------------------ 2c. the hero's own body sizes (from the sprite)
# Every length below is measured on person() (back view, 24 x 39 px; 31 px = 1.6 m), so the posed body has EXACTLY
# the hero's proportions and no part ever has to be stretched to reach a joint:
#   head rows 8-17 (10 px) | shirt rows 18-25 (8 px) | shorts rows 26-28, hip joint at row 27 |
#   thigh row 27 -> knee row 32 (5 px) | shin + boot row 32 -> ground row 37 (5 px; sole rows 37-38 sit on the grass,
#   as sprite_at draws every player) | legs 6 px apart |
#   arm: shoulder row 18 -> elbow row 22 (4 px) -> hand row 28 (6 px), shoulders 14 px apart
PX_M = 1.6 / 31                      # metres per sprite pixel
THIGH, SHIN = 5 * PX_M, 5 * PX_M     # hip -> knee, knee -> ground
ARM1, ARM2 = 4 * PX_M, 6 * PX_M      # shoulder -> elbow, elbow -> hand
HIP_W = 3 * PX_M                     # half the distance between the hip joints
SHO_W = 7 * PX_M                     # half the distance between the shoulder joints
WAIST = 1 * PX_M                     # hip joint -> top of the shorts
TORSO = 8 * PX_M                     # top of the shorts -> neck (shirt)
HEAD = 10 * PX_M                     # neck -> top of the hair
L_LEG = THIGH + SHIN
BALL_R = .16                         # drawn ball radius (m), as ball_at


def _v(*a):
    return list(a)


def _add(a, b, k=1.0):
    return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]


def _norm(a):
    n = math.sqrt(sum(x * x for x in a)) or 1.0
    return [x / n for x in a]


def kick_dir(p0, p1):
    """unit kick direction (X, Y, Z) in world from two points of the ball's path (X, Z, Y as ball_world gives them)"""
    return _norm([p1[0] - p0[0], p1[2] - p0[2], p1[1] - p0[1]])


def _ik(a, b, l1, l2, pole):
    """knee between hip a and foot b, bending toward `pole` (forward), segment lengths l1, l2"""
    ab = [b[i] - a[i] for i in range(3)]
    d = math.sqrt(sum(x * x for x in ab)) or 1e-6
    d = min(d, l1 + l2 - 1e-6)
    u = [x / (math.sqrt(sum(y * y for y in ab)) or 1e-6) for x in ab]
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    hgt = math.sqrt(max(0.0, l1 * l1 - x * x))
    pd = sum(pole[i] * u[i] for i in range(3))
    perp = _norm([pole[i] - pd * u[i] for i in range(3)])
    return [a[i] + u[i] * x + perp[i] * hgt for i in range(3)]


# ------------------------------------------------------------------ 2d. a camera turned a little (<= 35 deg)
class YawCam(Cam):
    """camera standing at world (x, z), turned `yaw` degrees to the LEFT (positive) of looking straight down +Z.
    p() takes WORLD coordinates (pitch lines, goal). For sprites and the ball use flat() with to_cam() coordinates
    (sprite sizes need the depth along the view, which a world Z alone does not give). Keep |yaw| <= 35 deg: our
    sprites are front/back views only."""

    def __init__(self, x, z, yaw, camH=.28, hor=700):
        super().__init__(0.0, camH, hor)
        a = math.radians(yaw)
        self.x0, self.z0, self.ca, self.sa = x, z, math.cos(a), math.sin(a)

    def to_cam(self, X, Z):
        dx, dz = X - self.x0, Z - self.z0
        return dx * self.ca + dz * self.sa, -dx * self.sa + dz * self.ca

    def p(self, X, Z, Y=0.0):
        xr, zr = self.to_cam(X, Z)
        return Cam.p(self, xr, zr, Y)

    def flat(self):
        return Cam(0.0, self.camH, self.hor)

    @staticmethod
    def behind(target, dist, yaw, camH=.28, hor=700):
        """camera `dist` metres from target (X, Z), turned `yaw` deg left, target straight ahead (screen centre)"""
        a = math.radians(yaw)
        return YawCam(target[0] + math.sin(a) * dist, target[1] - math.cos(a) * dist, yaw, camH, hor)


def yaw_world(ycam, Zg=None, stadium=True, goal=True):
    img = backdrop(ycam.hor, stadium=stadium).convert("RGBA")
    pitch_persp(img, ycam, Zgoal=Zg)
    if goal and Zg is not None:
        goal3d(img, ycam, Zg)
    return img


def kick_cam(ball, kdir, dist=2.4, side_deg=30.0, max_yaw=35.0, camH=.28, hor=700, foot=1):
    """camera for a strike, chosen from the kick: behind the ball, on the side AWAY from the body (right of the kick
    line for a right-footer), so the kick line runs `side_deg` off the view axis and the body never covers the ball.
    The turn is capped at max_yaw (front/back sprites)."""
    heading = math.degrees(math.atan2(-kdir[0], kdir[2]))      # degrees LEFT of +Z
    yaw = max(-max_yaw, min(max_yaw, heading + side_deg * foot))
    return YawCam.behind((ball[0], ball[1]), dist, yaw, camH, hor)


# ------------------------------------------------------------------ 2e. whole-body kick: the sprite animated as one body
# A footballer strikes with the whole body: he looks at the target, shifts his
# weight, steps in with the plant foot while the kicking leg draws back, turns hips and shoulders, balances with the
# arms, leans over (drive) or back (chip), follows through toward the target and recovers his balance.
# Everything is drawn with the sprite's OWN pixels (head, shirt, arms, shorts, legs cut out of person()), posed in 3D.
# Time s is in seconds relative to the contact (s = 0). Phases:
#   PREP     -0.60 .. -0.42  head up to the target, weight onto the kicking foot, shoulders open toward the target
#   STEP     -0.42 .. -0.12  plant foot steps beside the ball (lands at -0.12), kicking leg pushes off and draws back
#   STRIKE   -0.12 ..  0.00  leg whips through, body over the ball, plant-side arm out wide
#   FOLLOW    0.00 ..  0.28  leg carries on toward the target, hips turn through, arms swap
#   RECOVER   0.28 ..  0.95  kicking foot lands ahead (0.45), plant foot steps up beside it (0.50 .. 0.90), upright
PHASES = (("PREP", -.60), ("STEP", -.42), ("STRIKE", -.12), ("FOLLOW", 0.0), ("RECOVER", .28), ("SET", .95))
STAND_H = .985 * L_LEG             # pelvis height standing (legs straight but not locked)
CONTACT_H = STAND_H - .06          # pelvis height at the contact: knees bent, body low over the ball


def _ground(v):
    return [v[0], 0.0, v[2]]


def _rot(v, a):
    """ground vector v turned a radians to the LEFT (counter-clockwise seen from above; X right, Z forward)"""
    l = [-v[2], 0.0, v[0]]
    return [math.cos(a) * v[0] + math.sin(a) * l[0], 0.0, math.cos(a) * v[2] + math.sin(a) * l[2]]


def _heading(v):
    return math.atan2(-v[0], v[2])               # radians LEFT of +Z


def _from_heading(a):
    return [-math.sin(a), 0.0, math.cos(a)]


def _keys(s, keys, ease=ease_in_out):
    """piecewise interpolation of numbers or vectors over (time, value) keys with easing per segment"""
    if s <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if s <= t1:
            u = ease((s - t0) / (t1 - t0)) if t1 > t0 else 1.0
            if isinstance(v0, (int, float)):
                return v0 + (v1 - v0) * u
            return [a + (b - a) * u for a, b in zip(v0, v1)]
    return keys[-1][1]


def _angle_keys(s, keys, ease=ease_in_out):
    """like _keys for angles in radians (shortest way round)"""
    base = keys[0][1]
    un = [(t, base + (a - base + math.pi) % math.tau - math.pi) for t, a in keys]
    return _keys(s, un, ease)


def kick_phase_name(s):
    name = PHASES[0][0]
    for n, t0 in PHASES:
        if s >= t0:
            name = n
    return "STAND" if s < PHASES[0][1] else name


def kick_plan(ball, kdir, face0=(0.0, 1.0)):
    """everything about one strike that does not change with time: directions, contact, where each foot stands.
    ball: centre at rest (X, Z, Y). kdir: unit (X, Y, Z) from the ball's path. face0: the way the player faces
    before the kick (ground X, Z), normally +Z; the body turns from it to the kick direction. Right-footed."""
    bc = [ball[0], ball[2], ball[1]]
    B = [ball[0], 0.0, ball[1]]
    h = _norm([kdir[0], 0.0, kdir[2]])
    g = _norm([face0[0], 0.0, face0[1]])
    up = [0.0, 1.0, 0.0]
    e = math.asin(max(-.9, min(.9, kdir[1])))

    def at(f, l, F=h):                                       # point f ahead, l to the left of the ball, along F
        return [B[0] + F[0] * f - F[2] * l, 0.0, B[2] + F[2] * f + F[0] * l]
    # contact: toe on the back of the ball, opposite the flight; the kicking hip is where a nearly straight leg,
    # swinging in the vertical plane through h, reaches exactly that point
    C = _add(bc, kdir, -BALL_R)
    C[1] = max(C[1], .03)
    th_c = min(e, math.radians(20))                          # a chip gets its height from the low contact point
    Rc = min(.92 * L_LEG, (CONTACT_H - C[1]) / math.cos(th_c))   # knees bent, body low over the ball
    Hc = _add(_add(C, h, -Rc * math.sin(th_c)), up, Rc * math.cos(th_c))
    a_h = _heading(h)
    a_g = a_h + (_heading(g) - a_h + math.pi) % math.tau - math.pi
    fc = _from_heading(a_h - math.radians(6))
    Pc = _add(Hc, [-fc[2], 0.0, fc[0]], HIP_W)              # pelvis centre at contact (kicking hip on its right)
    pc_f = (Pc[0] - B[0]) * h[0] + (Pc[2] - B[2]) * h[2]
    return {"B": B, "h": h, "hl": [-h[2], 0.0, h[0]], "g": g, "up": up, "e": e, "C": C, "Rc": Rc, "th_c": th_c,
            "a_h": a_h, "a_g": a_g, "Pc": Pc, "dir": list(kdir),
            "K0": at(-.26, -.08, F=g),                       # kicking foot at the start (ball at his right foot)
            "P0": at(-.36, .20, F=g),                        # plant foot at the start
            "PF": at(min(-.04, pc_f + .12), .27),            # plant foot beside the ball (further back for a chip)
            "K1": at(.22, -.10),                             # kicking foot lands ahead, right of the kick line
            "P2": at(.26, .18)}                              # plant foot steps up beside it


def _pelvis(pl, s):
    """pelvis centre, its heading and the two hip joints (kicking, plant) at time s"""
    K0, P0, K1, P2, Pc, h, a_g, a_h, B = (pl[k] for k in ("K0", "P0", "K1", "P2", "Pc", "h", "a_g", "a_h", "B"))
    mid0 = [(K0[0] + P0[0]) / 2, 0.0, (K0[2] + P0[2]) / 2]
    over_k = [K0[0] * .7 + P0[0] * .3, 0.0, K0[2] * .7 + P0[2] * .3]        # weight onto the kicking foot
    after = [B[0] + h[0] * .08 + pl["hl"][0] * .03, 0.0, B[2] + h[2] * .08 + pl["hl"][2] * .03]
    end = [(K1[0] + P2[0]) / 2, 0.0, (K1[2] + P2[2]) / 2]
    pel = _keys(s, [(-.60, mid0), (-.42, over_k), (-.12, _add(Pc, h, -.04)), (0.0, Pc), (.28, _add(Pc, h, .15)),
                    (.45, after), (.95, end)])
    pel[1] = _keys(s, [(-.60, STAND_H), (-.42, STAND_H - .015), (-.12, STAND_H - .05), (0.0, Pc[1]),
                       (.28, Pc[1] + .015), (.45, STAND_H - .035), (.95, STAND_H)])
    a = _angle_keys(s, [(-.60, a_g), (-.42, a_g + (a_h - a_g) * .3), (-.12, a_h - math.radians(22)),   # hips wind up
                        (0.0, a_h - math.radians(6)), (.28, a_h + math.radians(16)), (.95, a_h)])      # and unwind
    fp = _from_heading(a)
    lft = [-fp[2], 0.0, fp[0]]
    hk, hp = _add(pel, lft, -HIP_W), _add(pel, lft, HIP_W)
    # a foot on the ground can't be further than the leg: the knees bend and the pelvis sinks instead
    drop = 0.0
    feet = [(hp, _plant(pl, s))] + ([(hk, _toe(pl, s))] if s < S_LIFT or s >= S_LAND else [])
    for hip, ft in feet:
        dh = math.hypot(hip[0] - ft[0], hip[2] - ft[2])
        reach = .985 * L_LEG
        if dh < reach:
            drop = max(drop, (hip[1] - ft[1]) - math.sqrt(reach * reach - dh * dh))
    if drop > 0:
        pel, hk, hp = (_add(v, [0.0, 1.0, 0.0], -drop) for v in (pel, hk, hp))
    return pel, a, hk, hp


S_LIFT, S_BACK, S_FOLLOW, S_LAND = -.32, -.12, .28, .45


def _toe(pl, s):
    """kicking toe: planted at K0, pushes off at S_LIFT, draws back until S_BACK, whips onto the contact point at 0
    (exactly), follows through toward the target, lands at K1 (S_LAND) and stays there"""
    h, hl, up, C, Rc, th_c = (pl[k] for k in ("h", "hl", "up", "C", "Rc", "th_c"))
    if s < S_LIFT:
        return pl["K0"][:]
    if s >= S_LAND:
        return pl["K1"][:]
    if s == 0.0:
        return C[:]
    if s > S_FOLLOW:
        T1 = _toe(pl, S_FOLLOW)
        u = (s - S_FOLLOW) / (S_LAND - S_FOLLOW)
        t = _add(T1, [pl["K1"][i] - T1[i] for i in range(3)], ease_in_out(clamp(u / .8)))
        t[1] = T1[1] * (1 - u) ** 1.5 + .04 * math.sin(math.pi * u)      # comes down onto the grass, last bit straight down
        return t
    hip = _pelvis(pl, s)[2]
    th_back = th_c - math.radians(110)
    off = [0.0, 0.0, 0.0]
    if s < 0:
        hip_l = _pelvis(pl, S_LIFT)[2]
        v = [pl["K0"][i] - hip_l[i] for i in range(3)]
        a_, b_ = v[0] * h[0] + v[2] * h[2], v[1]
        R0, th0 = math.hypot(a_, b_), math.atan2(a_, -b_)
        if s < S_BACK:                                       # push-off and back-swing (the knee bends)
            u = ease_in_out((s - S_LIFT) / (S_BACK - S_LIFT))
            th, R = lerp(th0, th_back, u), lerp(R0, .72 * L_LEG, u)
            # the part of K0 outside the swing plane, and the hip's travel since the push-off, fade out: the toe
            # starts exactly on K0 and is in the kick's plane by the top of the back-swing
            side = [v[i] - h[i] * a_ - up[i] * b_ for i in range(3)]
            off = [(side[i] + hip_l[i] - hip[i]) * (1 - u) for i in range(3)]
        else:                                                # the whip: accelerates into the ball
            u = ((s - S_BACK) / -S_BACK) ** 2
            th, R = lerp(th_back, th_c, u), lerp(.72 * L_LEG, Rc, u ** .6)
    else:                                                    # follow-through toward the target
        u = ease_out(s / S_FOLLOW)
        th, R = lerp(th_c, th_c + math.radians(58), u), lerp(Rc, .84 * L_LEG, u)
    t = _add(_add(_add(hip, h, R * math.sin(th)), up, -R * math.cos(th)), off)
    if s < S_LIFT + .08:                                     # push-off: the boot leaves the grass before it travels
        w = ease_in_out((s - S_LIFT) / .08)
        K0 = pl["K0"]
        t = [K0[0] + (t[0] - K0[0]) * w, max(t[1], .05 * math.sin(math.pi / 2 * (s - S_LIFT) / .08)), K0[2] + (t[2] - K0[2]) * w]
    return t


def _step_u(u):
    """horizontal progress of a step: the foot rises before it travels and stops before it touches down"""
    return ease_in_out(clamp((u - .15) / .70))


def _plant(pl, s):
    up = pl["up"]
    if s < -.42:
        return pl["P0"][:]
    if s < -.12:                                             # the plant step: lands before the contact
        u = (s + .42) / .30
        return _add(_add(pl["P0"], [pl["PF"][i] - pl["P0"][i] for i in range(3)], _step_u(u)), up, .07 * math.sin(math.pi * u))
    if s < .50:
        return pl["PF"][:]
    if s < .90:                                              # steps up beside the landed kicking foot
        u = (s - .50) / .40
        return _add(_add(pl["PF"], [pl["P2"][i] - pl["PF"][i] for i in range(3)], _step_u(u)), up, .06 * math.sin(math.pi * u))
    return pl["P2"][:]


def kick_body(ball, kdir, s, face0=(0.0, 1.0), plan=None):
    """joint positions (world X, Y, Z) of the whole player at time s (seconds, 0 = contact). See kick_plan."""
    pl = plan or kick_plan(ball, kdir, face0)
    up, e, a_g, a_h = pl["up"], pl["e"], pl["a_g"], pl["a_h"]
    pel, pel_a, hipK, hipP = _pelvis(pl, s)
    fp = _from_heading(pel_a)
    toe, pfoot = _toe(pl, s), _plant(pl, s)
    # kicking knee: always on the leading side of the hip-toe line, in the swing plane (never flips)
    h = pl["h"]
    d = [toe[i] - hipK[i] for i in range(3)]
    a_, b_ = d[0] * h[0] + d[2] * h[2], d[1]
    knee = _ik(hipK, toe, THIGH, SHIN, _norm(_add(_add([0.0, 0.0, 0.0], h, -b_), up, a_)))
    pknee = _ik(hipP, pfoot, THIGH, SHIN, _norm(_add(fp, up, .35)))
    # shoulders lead: they open toward the target first (the player shows where the ball goes), counter-turn a
    # little against the hips at the back-swing, then turn through
    sho_a = _angle_keys(s, [(-.60, a_g), (-.42, a_h), (-.12, a_h + math.radians(6)), (0.0, a_h),
                            (.28, a_h + math.radians(10)), (.95, a_h)])
    fs = _from_heading(sho_a)
    sl = [-fs[2], 0.0, fs[0]]
    # torso lean: over the ball for a drive, back for a chip; sideways toward the plant leg for balance
    lean_c = math.radians(14 - .4 * math.degrees(e))
    lean_f = _keys(s, [(-.60, math.radians(4)), (-.42, math.radians(10)), (-.12, math.radians(8)), (0.0, lean_c),
                       (.28, lean_c * .7), (.60, math.radians(6)), (.95, math.radians(3))])
    lean_s = _keys(s, [(-.60, 0.0), (-.42, math.radians(-4)), (-.12, math.radians(10)), (0.0, math.radians(13)),
                       (.28, math.radians(6)), (.95, 0.0)])
    waist = _add(pel, up, WAIST)
    tdir = _norm(_add(_add([0.0, math.cos(lean_f) * math.cos(lean_s), 0.0], fs, math.sin(lean_f)), sl,
                      math.sin(lean_s)))
    neck = _add(waist, tdir, TORSO)
    # head: up at the target in PREP, down on the ball through the strike, then up after the ball
    look_down = _keys(s, [(-.60, 0.0), (-.48, 0.0), (-.36, 1.0), (.12, 1.0), (.40, 0.0)])
    look = _keys(s, [(-.60, 0.0), (-.54, 1.0), (-.42, 1.0), (-.34, 0.0), (.30, 0.0), (.45, 1.0)])
    head_dir = _norm(_add(tdir, fs, .15 * look_down))              # a small nod (from behind a big one reads as a tilt)
    shL = _add(neck, sl, SHO_W)                              # the sprite's shoulders sit on the shirt's top row
    shR = _add(neck, sl, -SHO_W)

    def hand(sh, f, l, u):                                   # in the shoulders' frame: forward, his left, up
        v = [fs[i] * f + sl[i] * l + up[i] * u for i in range(3)]
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return _add(sh, [x * min(1.0, .99 * (ARM1 + ARM2) / n) for x in v])
    # plant-side (left) arm swings out wide for balance, kicking-side arm goes back; they swap through the follow
    HANG = [0.0, PX_M, -10 * PX_M]                           # the sprite's arm: 1 px out over 10 px down
    kL = _keys(s, [(-.60, HANG), (-.42, [.08, .16, -.42]), (-.12, [.12, .40, -.16]),
                   (0.0, [.04, .44, -.12]), (.28, [-.22, .30, -.28]), (.65, [-.05, .12, -.44]), (.95, HANG)])
    kR = _keys(s, [(-.60, [0.0, -PX_M, -10 * PX_M]), (-.42, [-.05, -.12, -.46]), (-.12, [-.24, -.24, -.32]),
                   (0.0, [-.16, -.22, -.38]), (.28, [.26, -.12, -.34]), (.65, [.06, -.10, -.44]),
                   (.95, [0.0, -PX_M, -10 * PX_M])])
    hL, hR = hand(shL, *kL), hand(shR, *kR)
    eL = _ik(shL, hL, ARM1, ARM2, _norm(_add(_add(sl, fs, -.6), up, -.3)))            # elbows bend out and back
    eR = _ik(shR, hR, ARM1, ARM2, _norm(_add(_add([-x for x in sl], fs, -.6), up, -.3)))
    return {"hip": hipK, "knee": knee, "toe": toe, "contact": pl["C"], "phip": hipP, "pknee": pknee, "pfoot": pfoot,
            "pelvis": pel, "waist": waist, "neck": neck, "head": _add(neck, head_dir, HEAD),
            "shL": shL, "shR": shR, "elL": eL, "elR": eR, "haL": hL, "haR": hR,
            "dir": pl["dir"], "pel_a": pel_a, "sho_a": sho_a, "lean_f": lean_f, "lean_s": lean_s, "look": look,
            "look_down": look_down, "face_t": a_h, "phase": kick_phase_name(s)}


JOINTS = ("hip", "knee", "toe", "contact", "phip", "pknee", "pfoot", "pelvis", "waist", "neck", "head",
          "shL", "shR", "elL", "elR", "haL", "haR")


def body_to_cam(rig, ycam):
    """the body's world joints in the turned camera's frame (scalars are passed through)"""
    out = dict(rig)
    for k in JOINTS:
        v = rig[k]
        xr, zr = ycam.to_cam(v[0], v[2])
        out[k] = [xr, v[1], zr]
    return out


ARM_X = {"L": (5.0, 4.5, 4.0), "R": (19.0, 19.5, 19.5)}  # shoulder, elbow, hand x in the sprite (stand pose)


def stand_body(X, Z):
    """the hero's joints standing exactly like the sprite (back view, facing +Z): the identity reference pose"""
    up = [0.0, 1.0, 0.0]
    pel = [X, L_LEG, Z]
    hk, hp = [X + HIP_W, L_LEG, Z], [X - HIP_W, L_LEG, Z]
    toe, pf = [hk[0], 0.0, Z], [hp[0], 0.0, Z]
    waist = _add(pel, up, WAIST)
    neck = _add(waist, up, TORSO)
    sx = lambda col: X + (col - 12.0) * PX_M                 # sprite column -> world X (body centre = column 12)
    shL, shR = [sx(ARM_X["L"][0]), neck[1], Z], [sx(ARM_X["R"][0]), neck[1], Z]
    elL, elR = [sx(ARM_X["L"][1]), neck[1] - ARM1, Z], [sx(ARM_X["R"][1]), neck[1] - ARM1, Z]
    haL, haR = [sx(ARM_X["L"][2]), neck[1] - ARM1 - ARM2, Z], [sx(ARM_X["R"][2]), neck[1] - ARM1 - ARM2, Z]
    return {"hip": hk, "knee": _add(hk, up, -THIGH), "toe": toe, "contact": toe, "phip": hp,
            "pknee": _add(hp, up, -THIGH), "pfoot": pf, "pelvis": pel, "waist": waist, "neck": neck,
            "head": _add(neck, up, HEAD), "shL": shL, "shR": shR,
            "elL": elL, "elR": elR,
            "haL": haL, "haR": haR, "look": 0.0}


def body_parts(sprite):
    """the back-view sprite (person(), 24 x 39) cut at its joints into its own parts. Nothing is redrawn: each part
    is a crop, and the crops tile the sprite (rows 8-17 head, 18-25 shirt, 26-28 shorts, 27-31 thighs with the
    shorts' leg, 32-38 shins and boots; arms 18-21 sleeve, 22-27 forearm and hand)."""
    c = lambda box: sprite.crop(box)
    return {"head": c((6, 8, 18, 18)), "torso": c((6, 18, 18, 26)), "shorts": c((7, 26, 17, 29)),
            "thighL": c((7, 27, 11, 32)), "shinL": c((6, 32, 11, 39)),      # screen-left in a back view: his LEFT leg
            "thighR": c((13, 27, 17, 32)), "shinR": c((13, 32, 18, 39)),    # (the boots are 1 px wider than the leg)
            "uaL": c((2, 18, 6, 22)), "faL": c((2, 22, 6, 28)), "uaR": c((18, 18, 22, 22)), "faR": c((18, 22, 22, 28))}


def _row_x(part, y):
    """centre (in pixels) of the opaque pixels of one row: where the joint sits on that edge of the part"""
    px = part.load()
    xs = [x + .5 for x in range(part.width) if px[x, y][3]]
    return sum(xs) / len(xs) if xs else part.width / 2


FORESHORTEN_MIN = .6                  # a limb pointing at the lens may look shorter, down to 60 %, never longer


JOINT_ROWS = {"shinL": 5, "shinR": 5}   # parts whose lower joint is not their last row (the boot sole hangs below)


def _blit(img, part, top, d, s, comp=1.0, rows=None, straight=False):
    """draw `part` at ONE scale s (screen px per sprite px) in both directions, its top joint at screen point `top`,
    turned about that joint so that its own axis (top joint -> bottom joint) points along unit screen vector d.
    comp (FORESHORTEN_MIN .. 1) shortens it along that axis only: a limb seen end-on. Returns the bottom joint."""
    w, h = part.size
    rows = rows or h
    ax = _row_x(part, 0)
    bx = ax if straight else _row_x(part, rows - 1)          # legs: straight in the sprite (boots stick out)
    big = part.resize((max(1, round(w * s)), max(1, round(h * s * comp))), Image.NEAREST)
    axis = ((bx - ax) * s, rows * s * comp)
    deg = math.degrees(math.atan2(-d[1], d[0]) - math.atan2(-axis[1], axis[0]))
    D = 2 * int(math.hypot(big.width, big.height)) + 4
    cv = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    cv.alpha_composite(big, (D // 2 - int(round(ax * s)), D // 2))
    rot = cv.rotate(deg, center=(D // 2, D // 2), resample=Image.NEAREST)
    img.alpha_composite(rot, (int(round(top[0])) - D // 2, int(round(top[1])) - D // 2))
    ln = math.hypot(*axis)
    return (top[0] + d[0] * ln, top[1] + d[1] * ln)


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return ((dx / n, dy / n) if n > 1e-6 else (0.0, 1.0)), n


def draw_body_kick(img, cam, parts, rig, ball=None, heads=None, stats=None):
    """the hero drawn from his own sprite parts, posed by `rig` (kick_body / stand_body joints in camera coordinates,
    see body_to_cam), and the ball (X, Z, Y cam coordinates), far to near.
    The parts are chained on SCREEN from the pelvis: each one starts where its parent was drawn and points at its
    joint's projection, at one uniform scale (sprite pixels x PX_M x perspective). Parts are never stretched; a limb
    pointing at the lens is only shortened along its length (foreshortening, >= 60 %). So the hero keeps exactly the
    sprite's proportions, and no joint can float apart. heads: {-1, 0, 1: head crop} for the head turned left /
    straight / right (the sprite's own look= variants). stats: optional list, gets one record per drawn part.
    Returns the screen toe (end of the drawn kicking boot) and the projected contact point."""
    P = lambda v: cam.p(v[0], v[2], v[1])
    S = lambda *vs: PX_M * cam.k(sum(v[2] for v in vs) / len(vs))        # px per sprite px at that depth
    items = []

    def part(name, img_part, top, target3d, from3d, depth, cmin=FORESHORTEN_MIN):
        """queue one part from screen point `top` toward the projection of target3d; returns its drawn end"""
        s = S(from3d, target3d)
        d, n = _unit(top, P(target3d))
        rows = JOINT_ROWS.get(name, img_part.height)
        full = rows * s
        comp = clamp(n / full, cmin, 1.0) if full > 0 else 1.0
        ln = rows * s * comp
        if stats is not None:
            stats.append({"part": name, "s": s, "comp": comp, "w": img_part.width * s, "h": img_part.height * s * comp,
                          "src": img_part.size, "top": top, "end": (top[0] + d[0] * ln, top[1] + d[1] * ln)})
        straight = name.startswith(("thigh", "shin"))
        items.append((depth, lambda: _blit(img, img_part, top, d, s, comp, rows, straight)))
        ln = rows * s * comp
        return (top[0] + d[0] * ln, top[1] + d[1] * ln)

    if min(rig[k][2] for k in ("pelvis", "neck", "toe", "pfoot")) < .25:
        return P(rig["toe"]), P(rig["contact"])
    pel = P(rig["pelvis"])
    s0 = S(rig["pelvis"])
    # torso axis on screen (waist -> neck); the shorts hang below the waist along the same axis
    tu, _ = _unit(P(rig["waist"]), P(rig["neck"]))
    waist = (pel[0] + tu[0] * WAIST / PX_M * s0, pel[1] + tu[1] * WAIST / PX_M * s0)
    zt = (rig["waist"][2] + rig["neck"][2]) / 2
    # torso: its top row is the neck; drawn from the neck down to the waist
    s_t = S(rig["waist"], rig["neck"])
    neck = (waist[0] + tu[0] * parts["torso"].height * s_t, waist[1] + tu[1] * parts["torso"].height * s_t)
    items.append((zt - .03, lambda: _blit(img, parts["torso"], neck, (-tu[0], -tu[1]), s_t)))
    if stats is not None:
        stats.append({"part": "torso", "s": s_t, "comp": 1.0, "w": parts["torso"].width * s_t,
                      "h": parts["torso"].height * s_t, "src": parts["torso"].size, "top": neck})
    items.append((rig["pelvis"][2] - .02, lambda: _blit(img, parts["shorts"], waist, (-tu[0], -tu[1]), s0)))
    if stats is not None:
        stats.append({"part": "shorts", "s": s0, "comp": 1.0, "w": parts["shorts"].width * s0,
                      "h": parts["shorts"].height * s0, "src": parts["shorts"].size, "top": waist})
    # head: from the neck toward the head joint; turned head = the sprite's own look= variant
    hd = parts["head"]
    if heads:
        hd = heads.get(int(round(rig.get("look_side", 0))), hd)
    hu, _ = _unit(P(rig["neck"]), P(rig["head"]))
    s_h = S(rig["neck"], rig["head"])
    htop = (neck[0] + hu[0] * hd.height * s_h, neck[1] + hu[1] * hd.height * s_h)
    items.append((rig["head"][2] - .04, lambda: _blit(img, hd, htop, (-hu[0], -hu[1]), s_h)))
    if stats is not None:
        stats.append({"part": "head", "s": s_h, "comp": 1.0, "w": hd.width * s_h, "h": hd.height * s_h,
                      "src": hd.size, "top": htop})
    # legs: from the hip joints (on the shorts, where the sprite has them) through the knees
    out = {}
    for side, hip, knee, foot in (("L", "phip", "pknee", "pfoot"), ("R", "hip", "knee", "toe")):
        hp_ = P(rig[hip])
        top = (pel[0] + hp_[0] - P(rig["pelvis"])[0], pel[1] + hp_[1] - P(rig["pelvis"])[1])
        kn = part("thigh" + side, parts["thigh" + side], top, rig[knee], rig[hip], (rig[hip][2] + rig[knee][2]) / 2)
        out[side] = part("shin" + side, parts["shin" + side], kn, rig[foot], rig[knee], (rig[knee][2] + rig[foot][2]) / 2)
    # arms: from the shoulder joints on the shirt's top row
    for side in "LR":
        sh3 = rig["sh" + side]
        sp = P(sh3)
        top = (neck[0] + sp[0] - P(rig["neck"])[0], neck[1] + sp[1] - P(rig["neck"])[1])
        el = part("ua" + side, parts["ua" + side], top, rig["el" + side], sh3, (sh3[2] + rig["el" + side][2]) / 2)
        part("fa" + side, parts["fa" + side], el, rig["ha" + side], rig["el" + side],
             (rig["el" + side][2] + rig["ha" + side][2]) / 2)
    if ball is not None:
        items.append((ball[1] + .02, lambda: ball_at(img, cam, ball[0], ball[1], ball[2])))
    for _, f in sorted(items, key=lambda it: -it[0]):
        f()
    return out["R"], P(rig["contact"])
