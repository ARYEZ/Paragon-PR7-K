# PLAYGROUND's pictures in 3D (1.46.0, the owner's ask: "the same thing" as CHROMEFURY): the same evil playground
# as before (the caged yard under a blood sky, crows on the barbed wire, the watchtower's searchlight, the leaning
# swing set with one broken swing and one moving by itself, the cracked slide into a black pit, the tilted
# merry-go-round, the hopscotch crumbling into the pit, a lone ball, the red light, the glass piggy bank of gold
# out of reach), now built as solid shapes seen by a low camera (neon3d.py), with fog, a searchlight beam, crows
# in the air and the red light's glare. Our own design: no show's imagery.
#
#   python3 -I tools/expansion_art/playground3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
sys.path.insert(0, HERE)
from neon3d import View
mix, dim, hue, WHITE = g['mix'], g['dim'], g['hue'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (1.5, -11.5, 1.5), (0.0, 8.0, 3.6)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1000, 600, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 760, 2420, 195, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(94)

# ---- the sky and the ground ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((4, 0, 2), (120, 8, 14), (y / max(hzS, 1)) ** 4.0))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((40, 4, 6), (6, 0, 1), (y - hzS) / max(1, HS - hzS)))
c0 = P((0, 40, 0)); hd.ellipse([c0[0] - 0.45 * WS, c0[1] - 0.1 * HS, c0[0] + 0.45 * WS, c0[1] + 0.06 * HS], fill=(80, 4, 8))
for k in range(-12, 13):                       # the yard's grid, faint
    a, b = (k * 2.5, -12, 0), (k * 2.5, 20, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.35), width=S)
for k in range(-4, 13):
    a, b = (-40, k * 2.5, 0), (40, k * 2.5, 0)
    if v.depth(a) > 1 and v.depth(b) > 1: ad.line([P(a), P(b)], fill=dim(GRIDC, 0.3), width=S)
for _ in range(16):                            # cracks across it
    x0, y0 = r.uniform(-9, 9), r.uniform(-8, 16); pts = [(x0, y0, 0)]
    for i in range(5): x0 += r.uniform(-0.7, 0.7); y0 += r.uniform(-0.2, 0.6); pts.append((x0, y0, 0))
    ad.line([P(p) for p in pts], fill=(80, 8, 8), width=max(1, int(1.5 * S)))

# ---- far away: the watchtower and its searchlight, the fence with its wire and crows ----
tx, ty = 9.0, 23.5
for dx, dy in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1)):
    v.rod(1, (tx + dx, ty + dy, 0), (tx + dx * 0.6, ty + dy * 0.6, 9.0), 0.12)
for z in (3.0, 6.0):
    v.rod(1, (tx - 0.95, ty - 0.95, z), (tx + 0.95, ty - 0.95, z), 0.07)
v.box(1, tx - 1.2, tx + 1.2, ty - 1.2, ty + 1.2, 9.0, 10.8)
v.box(1, tx - 1.5, tx + 1.5, ty - 1.5, ty + 1.5, 10.8, 11.1)
lamp = (tx - 1.25, ty - 1.25, 10.2)
lx, ly = (-3.0 if MODE == 'tall' else -112.0), 90.0                                # the red light, high on its pole far off beyond the fence
HP = 44.0 if MODE == 'tall' else 26.0             # its height: over the swings, in the empty sky
v.rod(1, (lx, ly, 0), (lx, ly, HP), 0.45)
v.box(1, lx - 1.5, lx + 1.5, ly - 1.1, ly + 1.1, HP, HP + 8.6)
fy = 20.0
FENCE = (-14, 15) if MODE == 'tall' else (-4, 15)
for k in range(*FENCE):                       # fence posts, bent out at the top
    x = k * 3.0
    v.rod(2, (x, fy, 0), (x, fy, 4.2), 0.07, caps=False)
    v.rod(2, (x, fy, 4.2), (x, fy - 0.6, 4.75), 0.06, caps=False)
a = v.render_faces()
ad, gd = v.ad, v.gd
for k in range(FENCE[0] * 4 - 6, FENCE[1] * 4 + 6):                       # the chain-link: diamonds, dim
    x = k * 0.7
    for sgn in (1, -1):
        p0, p1 = (x, fy, 0), (x + sgn * 4.2, fy, 4.2)
        ad.line([P(p0), P(p1)], fill=(70, 8, 12), width=S)
for zz, yy in ((4.45, fy - 0.35), (4.72, fy - 0.58)):   # barbed wire along the top, coiled
    pts = [P((x, yy, zz + 0.09 * math.sin(x * 3.1))) for x in np.linspace(FENCE[0] * 3, 42, 700) if v.depth((x, yy, zz)) > 1]
    v.tube(pts, dim(ORANGE, 0.6), 1.0, 3)
    for x in np.arange(FENCE[0] * 3, 42, 0.45):
        q = P((x, yy, zz)); s_ = v.px(0.08, (x, yy, zz))
        ad.line([(q[0] - s_, q[1] - s_), (q[0] + s_, q[1] + s_)], fill=dim(ORANGE, 0.6), width=max(1, S))
def crow(q, s_, flying=False, flap=0.0):
    if flying:                                   # wings up or down, a black V
        w = [(q[0] - 2.2 * s_, q[1] - s_ * flap), (q[0] - 0.8 * s_, q[1] - 0.2 * s_), (q[0], q[1] + 0.3 * s_),
             (q[0] + 0.8 * s_, q[1] - 0.2 * s_), (q[0] + 2.2 * s_, q[1] - s_ * flap), (q[0] + 0.6 * s_, q[1] + 0.25 * s_),
             (q[0], q[1] + 0.6 * s_), (q[0] - 0.6 * s_, q[1] + 0.25 * s_)]
        ad.polygon(w, fill=(0, 0, 0)); gd.line(w + [w[0]], fill=(60, 6, 10), width=2 * S)
        return
    body = [(q[0] - s_, q[1]), (q[0] - 0.4 * s_, q[1] - 1.1 * s_), (q[0] + 0.4 * s_, q[1] - 1.25 * s_), (q[0] + 1.1 * s_, q[1] - 0.7 * s_), (q[0] + 0.7 * s_, q[1] - 0.1 * s_)]
    ad.polygon(body, fill=(0, 0, 0))
    ad.polygon([(q[0] + 0.8 * s_, q[1] - 1.1 * s_), (q[0] + 1.6 * s_, q[1] - 0.95 * s_), (q[0] + 0.95 * s_, q[1] - 0.7 * s_)], fill=(0, 0, 0))
    e = (q[0] + 0.75 * s_, q[1] - 1.0 * s_); gd.ellipse([e[0] - 0.15 * s_, e[1] - 0.15 * s_, e[0] + 0.15 * s_, e[1] + 0.15 * s_], fill=(255, 50, 40))
    ad.ellipse([e[0] - 0.08 * s_, e[1] - 0.08 * s_, e[0] + 0.08 * s_, e[1] + 0.08 * s_], fill=(255, 120, 100))
for x in (-8.8, -7.6, -6.4, -1.0, 1.8, 3.6, 4.4, 8.2, 13.0, 15.5):
    p = (x, fy - 0.58, 4.72 + 0.09 * math.sin(x * 3.1)); crow(P(p), v.px(0.42, p))
# figures: a body from joints (head, neck, hips, elbows, hands, knees, feet) drawn as thick limbs, in a vertical plane
def body(draw, plane, x0, h, pose, fill, lean=0.0, ground=None):
    """pose: torso lean and limb angles in degrees (0 = straight down, positive = forward/right); plane: the y of a
    vertical plane, or ground=(y0) to lay the figure flat on the floor, its feet at x0."""
    def to(x, z):
        if ground is not None: return P((x0 + z, ground + x, 0.02))
        return P((x0 + x + lean * z, plane, z))
    t = math.radians(pose.get('torso', 0))
    hip = (0.0, 0.53 * h); neck = (hip[0] + 0.3 * h * math.sin(t), hip[1] + 0.3 * h * math.cos(t))
    head = (neck[0] + 0.07 * h * math.sin(t), neck[1] + 0.07 * h * math.cos(t))
    def limb(start, a1, a2, l1, l2):
        a1, a2 = math.radians(a1), math.radians(a2)
        j = (start[0] + l1 * math.sin(a1), start[1] - l1 * math.cos(a1))
        e = (j[0] + l2 * math.sin(a2), j[1] - l2 * math.cos(a2))
        return [start, j, e]
    ref = (x0, plane if ground is None else ground, 0.5 * h) if ground is None else (x0, ground, 0.0)
    w = lambda k: max(1, int(v.px(k * h, ref)))
    for a1, a2 in (pose['armA'], pose['armB']):
        draw.line([to(*p) for p in limb(neck, a1, a2, 0.17 * h, 0.16 * h)], fill=fill, width=w(0.06), joint='curve')
    for a1, a2 in (pose['legA'], pose['legB']):
        draw.line([to(*p) for p in limb(hip, a1, a2, 0.25 * h, 0.25 * h)], fill=fill, width=w(0.085), joint='curve')
    draw.line([to(*hip), to(*neck)], fill=fill, width=w(0.16))
    hc = to(*head); hr = v.px(0.065 * h, ref)
    draw.ellipse([hc[0] - hr, hc[1] - hr * 1.15, hc[0] + hr, hc[1] + hr * 1.15], fill=fill)
    return hc, hr

def mask(hc, hr, glow=True):
    """A guard's blank white mask with our own mark: one red slash down it (not the show's shapes)."""
    ad.ellipse([hc[0] - hr * 0.78, hc[1] - hr, hc[0] + hr * 0.78, hc[1] + hr], fill=(225, 210, 205))
    for ex in (-0.33, 0.33):
        e = (hc[0] + ex * hr, hc[1] - 0.12 * hr)
        ad.ellipse([e[0] - 0.14 * hr, e[1] - 0.09 * hr, e[0] + 0.14 * hr, e[1] + 0.09 * hr], fill=(0, 0, 0))
    sl = [(hc[0] + 0.12 * hr, hc[1] - 0.85 * hr), (hc[0] - 0.12 * hr, hc[1] + 0.85 * hr)]
    ad.line(sl, fill=(230, 20, 34), width=max(1, int(0.16 * hr)))
    if glow:
        gd.line(sl, fill=(200, 0, 20), width=max(2, int(0.4 * hr)))
        gd.ellipse([hc[0] - hr, hc[1] - hr * 1.2, hc[0] + hr, hc[1] + hr * 1.2], fill=(60, 40, 40))

# a guard in the tower's window, watching
wx0, wx1, wz0, wz1 = tx - 0.95, tx + 0.95, 9.25, 10.6
win = [P((wx0, ty - 1.21, wz0)), P((wx1, ty - 1.21, wz0)), P((wx1, ty - 1.21, wz1)), P((wx0, ty - 1.21, wz1))]
ad.polygon(win, fill=(120, 26, 18)); gd.polygon(win, fill=(80, 14, 8))
gx = tx + 0.15
def W(x, z): return P((x, ty - 1.22, z))
ad.polygon([W(gx - 0.5, wz0), W(gx - 0.42, 9.9), W(gx - 0.15, 10.05), W(gx + 0.15, 10.05), W(gx + 0.42, 9.9), W(gx + 0.5, wz0)], fill=(0, 0, 0))
hc = W(gx, 10.27); hr = v.px(0.2, (gx, ty - 1.22, 10.27))
ad.ellipse([hc[0] - hr, hc[1] - hr * 1.2, hc[0] + hr, hc[1] + hr * 1.2], fill=(0, 0, 0))
mask(hc, hr * 0.92)

# the countdown on the tower: how many are left, in red digits
def digits(text, x0, z0, hgt, plane):
    segs = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
    wd = hgt * 0.55
    for i, ch in enumerate(text):
        X = x0 + i * wd * 1.35
        pts = {'a': ((0, 1), (1, 1)), 'b': ((1, 1), (1, 0.5)), 'c': ((1, 0.5), (1, 0)), 'd': ((0, 0), (1, 0)),
               'e': ((0, 0.5), (0, 0)), 'f': ((0, 1), (0, 0.5)), 'g': ((0, 0.5), (1, 0.5))}
        for sgm in segs[ch]:
            (u0, w0), (u1, w1) = pts[sgm]
            p0, p1 = P((X + u0 * wd, plane, z0 + w0 * hgt)), P((X + u1 * wd, plane, z0 + w1 * hgt))
            gd.line([p0, p1], fill=(255, 10, 30), width=max(3, int(v.px(0.25, (X, plane, z0)))))
            ad.line([p0, p1], fill=(255, 170, 160), width=max(2, int(v.px(0.09, (X, plane, z0)))))
bz = 7.0
bz = 6.6
board = [P((tx - 2.1, ty - 1.3, bz)), P((tx + 2.1, ty - 1.3, bz)), P((tx + 2.1, ty - 1.3, bz + 2.2)), P((tx - 2.1, ty - 1.3, bz + 2.2))]
ad.polygon(board, fill=(6, 0, 2)); v.tube(board + [board[0]], dim(ORANGE, 0.7), 1.0, 4)
digits('017', tx - 1.6, bz + 0.4, 1.4, ty - 1.31)

# the competitors' shadows thrown huge across the fence by the searchlight: grown men and women frozen mid-run,
# caught as the light turned red; one stumbling, one with an arm flung out
shm = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(shm)
runners = [(-10.8, 5.2, dict(torso=14, armA=(-40, 10), armB=(50, 100), legA=(-35, -5), legB=(40, -20))),
           (-7.4, 5.6, dict(torso=8, armA=(-30, 20), armB=(40, 95), legA=(30, -40), legB=(-25, -5))),
           (-3.8, 5.0, dict(torso=32, armA=(70, 110), armB=(-60, -20), legA=(45, 0), legB=(-30, -60))),     # stumbling
           (-0.4, 5.8, dict(torso=4, armA=(-120, -150), armB=(35, 80), legA=(-20, 10), legB=(30, -5))),      # an arm flung up
           (3.1, 5.3, dict(torso=12, armA=(-35, 15), armB=(45, 100), legA=(35, -45), legB=(-30, -10))),
           (6.6, 5.5, dict(torso=6, armA=(30, 80), armB=(-30, 10), legA=(-30, 5), legB=(25, -30)))]
for x0, h, pose in runners:
    body(sd, fy - 0.02, x0, h, pose, 255)
shm = shm.filter(ImageFilter.GaussianBlur(3 * S))   # laid over the finished picture, behind the yard's things

# guards along the fence, inside it, standing still: black, masked (kept clear of the shadows)
keep = Image.new('L', (WS, HS)); keep_d = ImageDraw.Draw(keep)
def guard(draw, gx_, gy, h, fill, outline=False):
    """A guard standing still: a hooded jumpsuit, square-shouldered, hands clasped, a solid shape."""
    o = [(-0.13, 0), (-0.03, 0), (-0.02, 0.44), (0.02, 0.44), (0.03, 0), (0.13, 0), (0.15, 0.5), (0.2, 0.55),
         (0.24, 0.8), (0.17, 0.84), (0.09, 0.86), (-0.09, 0.86), (-0.17, 0.84), (-0.24, 0.8), (-0.2, 0.55), (-0.15, 0.5)]
    pts_ = [P((gx_ + x * h, gy, z * h)) for x, z in o]
    if outline: draw.line(pts_ + [pts_[0]], fill=fill, width=3 * S, joint='curve')
    else: draw.polygon(pts_, fill=fill)
    hc_ = P((gx_, gy, 0.93 * h)); hr_ = v.px(0.085 * h, (gx_, gy, 0.93 * h))
    hb = [hc_[0] - hr_ * 1.05, hc_[1] - hr_ * 1.25, hc_[0] + hr_ * 1.05, hc_[1] + hr_ * 1.1]
    if outline: draw.ellipse(hb, outline=fill, width=3 * S)
    else: draw.ellipse(hb, fill=fill)   # the hood
    return hc_, hr_
for gx_, gy, gh in ():
    gd_o = [(gx_ + x, gy, z) for x, z in ((0, 0),)]
    guard(gd, gx_, gy, gh, (150, 14, 26), outline=True)     # a rim of red light round each
    hc_, hr_ = guard(ad, gx_, gy, gh, (0, 0, 0))
    guard(keep_d, gx_, gy, gh, 255)
    mask(hc_, hr_ * 0.85)

# ---- the black pit, the hopscotch running into it ----
pit = (6.0, 2.6)
pp = [P((pit[0] + 1.5 * math.cos(t), pit[1] + 1.2 * math.sin(t), 0.01)) for t in np.linspace(0, 2 * math.pi, 60)]
ad.polygon(pp, fill=(0, 0, 0)); v.tube(pp, dim(RED, 0.85), 1.6, 7)
try: font = ImageFont.truetype(os.path.join(FONTS, 'Fredoka%5Bwdth,wght%5D.ttf'), 40)
except Exception: font = None
for k in range(7):
    y0 = -7.6 + k * 1.45; x0 = 2.6 + k * 0.5
    sq = [(x0 - 0.55, y0, 0.01), (x0 + 0.55, y0, 0.01), (x0 + 0.55, y0 + 1.25, 0.01), (x0 - 0.55, y0 + 1.25, 0.01)]
    col = dim(WHITE, 0.5) if k < 6 else dim(RED, 0.5)
    pts = [P(p) for p in sq]
    if k == 6:                                  # the last square crumbling over the pit's edge
        pts = [pts[0], pts[1], (pts[2][0] - 6 * S, pts[2][1] + 4 * S), (pts[3][0] + 9 * S, pts[3][1] - 3 * S)]
    v.tube(pts + [pts[0]], col, 1.0, 3, 0.5)
    c = P((x0, y0 + 0.62, 0)); fs = max(8, int(v.px(0.42, (x0, y0 + 0.62, 0))))
    if font:
        f2 = ImageFont.truetype(os.path.join(FONTS, 'Fredoka%5Bwdth,wght%5D.ttf'), fs)
        ad.text((c[0], c[1]), str(k + 1), fill=col, font=f2, anchor='mm')

# ---- the swing set, leaning; one swing on a broken chain, the other swinging by itself ----
SY = -3.0
L0, R0 = (-5.6, SY, 4.0), (0.3, SY, 4.45)
for (x, z), sgn in (((-5.6, 4.0), -1), ((0.3, 4.45), 1)):
    for dy in (-0.9, 0.9):
        v.rod(3, (x + sgn * 0.25, SY + dy, 0), (x, SY, z), 0.09)
v.rod(3, L0, R0, 0.1)
def onbar(t): return np.array(L0) + (np.array(R0) - np.array(L0)) * t
a1, a2 = onbar(0.36), onbar(0.52)
chains = [(a1, (a1[0] - 0.1, SY, 0.95)), (a2, (a2[0] + 0.05, SY, 2.9))]
v.rod(4, a1, (a1[0] - 0.1, SY, 0.95), 0.025, caps=False)          # the chain that held
v.rod(4, a2, (a2[0] + 0.05, SY, 2.9), 0.025, caps=False)          # the one that snapped, dangling
v.boxAlong(4, (a1[0] - 0.1, SY, 0.95), (a1[0] + 0.45, SY, 0.3), 0.45, 0.08)   # the seat hanging from the one chain left
b1, b2 = onbar(0.68), onbar(0.84)
ang = math.radians(32); Lc = 3.0
e1 = (b1[0], SY - Lc * math.sin(ang), b1[2] - Lc * math.cos(ang)); e2 = (b2[0], SY - Lc * math.sin(ang), b2[2] - Lc * math.cos(ang))
v.rod(4, b1, e1, 0.025, caps=False); v.rod(4, b2, e2, 0.025, caps=False)
chains += [(b1, e1), (b2, e2)]
v.boxAlong(4, e1, e2, 0.45, 0.08)

# ---- the slide, cracked, down into the pit ----
sx, sy = 4.0, 6.4
for dx in (-0.35, 0.35):
    v.rod(5, (sx + dx, sy + 0.4, 0), (sx + dx, sy, 3.6), 0.06)
for k in range(1, 8):
    t = k / 8; v.rod(5, (sx - 0.35, sy + 0.4 - 0.4 * t, 3.6 * t), (sx + 0.35, sy + 0.4 - 0.4 * t, 3.6 * t), 0.035, caps=False)
v.box(5, sx - 0.45, sx + 0.45, sy - 0.7, sy + 0.05, 3.5, 3.62)
top, foot = np.array([sx, sy - 0.65, 3.55]), np.array([pit[0] - 0.4, pit[1] + 0.3, 0.25])
v.boxAlong(6, top, foot, 0.8, 0.07)
for s_ in (-0.42, 0.42):                        # its side rails
    side = np.cross(foot - top, [0, 0, 1.0]); side /= np.linalg.norm(side)
    v.rod(6, top + side * s_ + [0, 0, 0.15], foot + side * s_ + [0, 0, 0.15], 0.04)

# ---- the tilted merry-go-round ----
mc = np.array([-7.0, 8.0, 0.0])
v.cyl(7, mc + [0, 0, 0.15], mc + [0.09, -0.03, 0.42], 1.6, n=28)
v.rod(7, mc, mc + [0.05, 0, 0.3], 0.12)
for k in range(4):
    t = k * math.pi / 2 + 0.4; base = mc + [1.4 * math.cos(t), 1.4 * math.sin(t), 0.45 + 0.08 * math.cos(t)]
    v.rod(7, base, base + [0, 0, 0.75], 0.04)
v.rod(7, mc + [-1.3, 0.3, 1.2], mc + [1.3, -0.3, 1.25], 0.04)

# ---- the traffic light on red, the lamp post, the ball ----
v.rod(8, (10.4, 11.0, 0), (10.4, 11.0, 5.6), 0.09); v.rod(8, (10.4, 11.0, 5.6), (9.6, 11.0, 5.8), 0.06)
mask = v.render_faces()
ad, gd = v.ad, v.gd
# the red lamp, glaring; the other two dead
for k, zz in enumerate((HP + 7.2, HP + 4.3, HP + 1.4)):
    c = P((lx, ly - 1.12, zz)); rr = v.px(1.0, (lx, ly - 1.12, zz))
    if k == 0:
        ad.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(255, 40, 46))
        ad.ellipse([c[0] - rr * 0.55, c[1] - rr * 0.55, c[0] + rr * 0.55, c[1] + rr * 0.55], fill=(255, 190, 180))
        gd.ellipse([c[0] - 2.2 * rr, c[1] - 2.2 * rr, c[0] + 2.2 * rr, c[1] + 2.2 * rr], fill=(255, 0, 20))
        R_ = v.px(9.0, (lx, ly, zz)); hd.ellipse([c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_], fill=(130, 0, 10))
        for kk in range(6):                       # its glare: thin rays
            t = kk * math.pi / 3 + 0.3; L_ = rr * (3.5 if kk % 2 else 6)
            gd.line([c, (c[0] + L_ * math.cos(t), c[1] + L_ * math.sin(t))], fill=(255, 10, 30), width=3 * S)
    else:
        ad.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], outline=dim(WHITE, 0.2), width=max(1, S))
for c0_, c1_ in chains: v.line3d(c0_, c1_, dim(PINK, 0.8), 1.2, 4)
lp = P((9.6, 11.0, 5.7)); lr = v.px(0.25, (9.6, 11.0, 5.7))
gd.ellipse([lp[0] - lr, lp[1] - lr, lp[0] + lr, lp[1] + lr], fill=(200, 120, 90))
# motion arcs behind the swing that swings by itself
for k in range(3):
    pts = []
    for t in np.linspace(math.radians(-5), math.radians(28) - k * 0.05, 14):
        pts.append(P((b1[0] + 0.25, SY + (Lc + 0.25 + k * 0.25) * math.sin(t), b1[2] - (Lc + 0.25 + k * 0.25) * math.cos(t))))
    v.tube(pts, dim(WHITE, 0.5 - 0.1 * k), 1.0, 4, 0.5)
ad.line([P(top + (foot - top) * 0.4), P(top + (foot - top) * 0.55 + [0.1, 0, 0])], fill=(10, 0, 0), width=3 * S)   # the crack

# ---- the piggy bank of gold, high up out of reach on its chain ----
pg = np.array([1.8, 15.0, 8.6])
c = P(pg); bw, bh = v.px(1.35, pg), v.px(0.95, pg); bx, by = c
for z in np.arange(pg[2] + 1.0, 40, 0.35):     # the chain, up out of the picture
    q = P((pg[0], pg[1], z)); s_ = v.px(0.12, (pg[0], pg[1], z))
    if q[1] < -50: break
    ad.ellipse([q[0] - s_ * 0.5, q[1] - s_, q[0] + s_ * 0.5, q[1] + s_], outline=(130, 66, 44), width=max(1, S))
hd.polygon([(bx - bw * 0.3, 0), (bx + bw * 0.3, 0), (bx + bw * 1.8, by + bh), (bx - bw * 1.8, by + bh)], fill=(70, 30, 20))
hd.ellipse([bx - bw * 2, by - bh * 2, bx + bw * 2, by + bh * 2], fill=(150, 70, 30))
ad.ellipse([bx - bw, by - bh, bx + bw, by + bh], fill=(26, 8, 8))
for k in range(90):
    u = r.uniform(-1, 1); w_ = r.uniform(-0.15, 1)
    if u * u + w_ * w_ > 0.82: continue
    x, y = bx + u * bw, by + w_ * bh; a0 = r.uniform(0, math.pi); Ln, Tn = bw * r.uniform(0.15, 0.25), bw * r.uniform(0.07, 0.1)
    cc = mix((250, 130, 50), (190, 60, 24), r.random())
    if r.random() < 0.7:
        ca, sa = math.cos(a0), math.sin(a0)
        ad.polygon([(x + l * ca - t * sa, y + (l * sa + t * ca) * 0.5) for l, t in ((Ln, Tn), (Ln, -Tn), (-Ln, -Tn), (-Ln, Tn))], fill=cc, outline=(110, 30, 12))
    else:
        ad.ellipse([x - bw * 0.06, y - bw * 0.05, x + bw * 0.06, y + bw * 0.05], fill=cc)
gd.ellipse([bx - bw * 0.7, by - 4, bx + bw * 0.7, by + bh * 0.8], fill=(70, 18, 4))
glass = [(bx + bw * math.cos(t), by + bh * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)]
v.tube(glass, dim(WHITE, 0.6), 1.2, 6)
v.tube([(bx + bw - 4, by - bh * 0.3), (bx + bw * 1.25, by - bh * 0.24), (bx + bw * 1.25, by + bh * 0.2), (bx + bw - 4, by + bh * 0.27)], dim(WHITE, 0.55), 1.0, 4)
for ex in (bx + bw * 0.3, bx + bw * 0.6):
    v.tube([(ex - bw * 0.14, by - bh + bh * 0.13), (ex, by - bh - bh * 0.27), (ex + bw * 0.12, by - bh + bh * 0.07)], dim(WHITE, 0.55), 1.0, 4)
for lx2 in (-0.58, -0.26, 0.28, 0.6):
    x = bx + lx2 * bw
    v.tube([(x - bw * 0.09, by + bh * 0.83), (x - bw * 0.09, by + bh * 1.2), (x + bw * 0.09, by + bh * 1.2), (x + bw * 0.09, by + bh * 0.86)], dim(WHITE, 0.5), 1.0, 3)
v.tube([(bx - bw * 0.16, by - bh + 2 * S), (bx + bw * 0.16, by - bh + 2 * S)], dim(ORANGE, 0.85), 1.6, 4)
v.tube([(bx - bw * 0.62 + bw * 0.5 * math.cos(t), by - bh * 0.4 + bh * 0.5 * math.sin(t)) for t in np.linspace(3.6, 4.4, 10)], dim(WHITE, 0.75), 1.0, 4)

# gold notes falling from the piggy bank, drifting down out of reach
rm = random.Random(17)
for _ in range(14):
    p = pg + np.array([rm.uniform(-2.5, 2.5), rm.uniform(-1.5, 1.5), -rm.uniform(1.5, 6.5)])
    q = P(p); L_ = v.px(0.35, p); T_ = L_ * 0.45; a0 = rm.uniform(0, math.pi); ca, sa = math.cos(a0), math.sin(a0)
    note = [(q[0] + l * ca - t * sa, q[1] + (l * sa + t * ca) * 0.6) for l, t in ((L_, T_), (L_, -T_), (-L_, -T_), (-L_, T_))]
    ad.polygon(note, fill=mix((250, 140, 50), (200, 70, 24), rm.random()), outline=(120, 40, 14))
    gd.polygon(note, fill=(90, 34, 8))
# ---- the air: crows flying, fog on the ground ----
for p, flap in (((-2.0, 24, 9.5), 0.9), ((0.5, 28, 11.5), -0.3), ((5.0, 26, 13.0), 0.6), ((-6.5, 30, 12.0), -0.5)):
    crow(P(p), v.px(0.6, p), True, flap)
fog = Image.new('L', (WS, HS)); fd = ImageDraw.Draw(fog); rf = random.Random(5)
for _ in range(160):
    p = (rf.uniform(-14, 14), rf.uniform(-4, 22), rf.uniform(0.0, 0.6)); q = P(p); rr = v.px(rf.uniform(0.8, 2.2), p)
    fd.ellipse([q[0] - rr * 1.8, q[1] - rr * 0.45, q[0] + rr * 1.8, q[1] + rr * 0.45], fill=rf.randint(30, 70))
fog = fog.filter(ImageFilter.GaussianBlur(10 * S))
v.art = Image.composite(Image.new('RGB', (WS, HS), (120, 22, 26)), v.art, fog.point(lambda x: int(x * 0.45)))

out = v.render()
shadow = np.asarray(shm, np.float32) / 255 * 0.85 * (1 - np.maximum(np.asarray(mask, np.float32), np.asarray(keep.filter(ImageFilter.MaxFilter(5)), np.float32)) / 255)
out = Image.fromarray((np.asarray(out, np.float32) * (1 - shadow[..., None]) + np.array([10, 0, 2], np.float32) * shadow[..., None]).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, dripping, as before ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('PLAYGROUND', 'Fredoka%5Bwdth,wght%5D.ttf', 104, 100, 'tube', spacing=4, variation=[75, 600])
rd_ = random.Random(94)
for _ in range(7): rd_.random()
ys, xs = np.nonzero(al > 0.6)
bottom = ys.max(); s = s.copy(); al = al.copy()
for _ in range(24):
    cand = xs[ys > bottom - 6]
    if len(cand) == 0: break
    x = int(rd_.choice(list(cand))); Ld = rd_.randint(16, 70); w = rd_.uniform(2.5, 5)
    for dy in range(Ld):
        y = bottom + dy; rr = w * (1 - 0.5 * dy / Ld)
        s[y, int(x - rr):int(x + rr) + 1] = np.maximum(s[y, int(x - rr):int(x + rr) + 1], np.array([230, 20, 30], np.float32)); al[y, int(x - rr):int(x + rr) + 1] = 1
    yy = bottom + Ld; rr = int(w + 1)
    for dy in range(-rr, rr + 1):
        for dx in range(-rr, rr + 1):
            if dx * dx + dy * dy <= rr * rr: s[yy + dy, x + dx] = (240, 30, 40); al[yy + dy, x + dx] = 1
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_PG.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'PG')
