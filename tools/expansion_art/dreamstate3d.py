# DREAMSTATE's pictures in 3D (1.70.0, re-themed at the owner's word: the Sandman, the King of Dreams and his realm,
# not Inception's folding city). Built in depth (neon3d.py), seen from low on THE GRID at night: a gothic palace on a
# floating rock far behind under a vast crescent moon, a road of light running to it, a tall cloaked figure seen from
# behind with sand streaming from his hand in a spiral up into the sky, a raven on a dead branch. Our own design: no
# costume, helm, logo or character likeness from the series.
#
#   python3 -I tools/expansion_art/dreamstate3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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
mix, dim, WHITE = g['mix'], g['dim'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, -30.0, 5.0), (0.0, 100.0, 16.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 780)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(70)

# ---- the night sky: deep crimson at the horizon, black above, stars ----
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((70, 10, 22), (6, 1, 5), t ** 0.5) if y < hz else (8, 1, 5))
for _ in range(int(260 * (WS / 2200))):
    x, y = R.uniform(0, WS), R.uniform(0, hz * 0.95)
    r = R.choice((1, 1, 1, 2)) * S * 0.6
    c = mix(R.choice((PINK, ORANGE, WHITE)), WHITE, 0.5)
    ad.ellipse([x - r, y - r, x + r, y + r], fill=dim(c, R.uniform(0.35, 0.9)))

# ---- a vast crescent moon ----
mq = P((-900, 3000, 2300)) if MODE == 'tall' else P((-900, 3000, 1500))
mr = v.px(560, (0, 3000, 0))
hd.ellipse([mq[0] - mr * 1.7, mq[1] - mr * 1.7, mq[0] + mr * 1.7, mq[1] + mr * 1.7], fill=(90, 18, 30))
moon = Image.new('L', (WS, HS)); md = ImageDraw.Draw(moon)
md.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=255)
md.ellipse([mq[0] - mr * 0.55, mq[1] - mr * 1.12, mq[0] + mr * 1.45, mq[1] + mr * 0.88], fill=0)
v.art.paste((236, 120, 120), (0, 0), moon)
v.glow.paste((120, 30, 40), (0, 0), moon)

# ---- the floating rock and the palace on it, far behind ----
PY = 640
LIFT, SC = (150.0, 1.35) if MODE == 'tall' else (30.0, 0.95)
def q(x, z): return P((x * SC, PY, LIFT + z * SC))
rock = [q(-150, 120), q(-120, 100), q(-90, 70), q(-60, 52), q(-20, 34), q(10, 28), q(40, 40), q(80, 62), q(120, 92), q(150, 120)]
ad.polygon(rock, fill=(26, 4, 12)); gd.polygon(rock, fill=(0, 0, 0)); v.tube(rock, dim(PINK, 0.6), 1.2, 6)
for x, z in ((-40, 30), (20, 26), (60, 48)):                         # roots of rock trailing below
    v.tube([q(x, z), q(x + 4, z - 18), q(x - 3, z - 34)], dim(RED, 0.5), 0.9, 4)
palace = []
def spire(x, w, top, base=120):
    pts = [q(x - w, base), q(x - w, top - w * 3.2), q(x, top), q(x + w, top - w * 3.2), q(x + w, base)]
    ad.polygon(pts, fill=(14, 2, 8)); gd.polygon(pts, fill=(0, 0, 0))
    v.tube(pts, mix(PINK, ORANGE, 0.4 + x / 400), 1.2, 6)
    return pts
hall = [q(-110, 120), q(-110, 190), q(110, 190), q(110, 120)]
ad.polygon(hall, fill=(14, 2, 8)); gd.polygon(hall, fill=(0, 0, 0)); v.tube(hall + [hall[0]], dim(RED, 0.8), 1.2, 5)
for x, w, top in ((-100, 9, 280), (-70, 7, 250), (-40, 10, 330), (0, 14, 400), (40, 10, 340), (72, 7, 260), (100, 9, 290)):
    spire(x, w, top)
for x in range(-96, 100, 16):                                        # arched windows lit
    for zb in (132, 160):
        win = [q(x - 3, zb), q(x - 3, zb + 14), q(x, zb + 19), q(x + 3, zb + 14), q(x + 3, zb)]
        gd.polygon(win, fill=mix(ORANGE, WHITE, 0.2) if R.random() < 0.7 else dim(RED, 0.5))
for x, z in ((0, 330), (-40, 270), (40, 280)):                        # rose windows
    c = q(x, z); rr = v.px(5 * SC, (x, PY, z))
    gd.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=mix(PINK, WHITE, 0.3))

# ---- THE GRID ----
for k in range(-60, 61):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 900, 0), dim(GRIDC, 0.45), 0.8, 3, steps=40, dimGlow=0.35)
yy = -24.0
while yy < 900:
    v.line3d((-400, yy, 0), (400, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- a road of light running out to the palace ----
road = [(2 * math.sin(y_ / 60.0), y_, 0.03) for y_ in np.linspace(-4, 600, 100)]
for side in (-1, 1):
    v.tube([P((x + side * (2.2 + y_ * 0.012), y_, z)) for x, y_, z in road], dim(ORANGE, 0.75), 1.4, 8)
for y_ in np.linspace(4, 400, 24):                                    # its paving, as rungs
    w_ = 2.2 + y_ * 0.012
    v.line3d((-w_, y_, 0.04), (w_, y_, 0.04), dim(PINK, 0.5), 0.8, 3, steps=4)

# ---- the cloaked figure, seen from behind, a little right of the road ----
FX, FY, FH = (5.5, 14.0, 15.0) if MODE == 'tall' else (10.0, 18.0, 13.0)
foot = P((FX, FY, 0)); m = v.px(FH, (FX, FY, 0))
FIG = [(-0.30, 0.0), (-0.22, -0.18), (-0.17, -0.42), (-0.16, -0.62), (-0.20, -0.70), (-0.13, -0.82), (-0.075, -0.86),
       (-0.07, -0.93), (-0.05, -0.99), (0.0, -1.0), (0.05, -0.99), (0.07, -0.93), (0.075, -0.86), (0.13, -0.82),
       (0.16, -0.74), (0.24, -0.66), (0.34, -0.60), (0.40, -0.62), (0.39, -0.56), (0.30, -0.55), (0.19, -0.58),
       (0.17, -0.42), (0.20, -0.18), (0.32, 0.0), (0.12, -0.04), (0.0, 0.0), (-0.14, -0.05)]
fig = [(foot[0] + m * x, foot[1] + m * y) for x, y in FIG]
ad.polygon(fig, fill=(6, 1, 4)); gd.polygon(fig, fill=(0, 0, 0))
v.tube(fig + [fig[0]], mix(PINK, WHITE, 0.2), 1.6, 9)
hand = (foot[0] + m * 0.40, foot[1] - m * 0.60)
hair = [(foot[0] + m * x, foot[1] + m * y) for x, y in ((-0.07, -0.95), (-0.085, -1.0), (-0.06, -1.035), (0.0, -1.05),
                                                         (0.06, -1.035), (0.085, -1.0), (0.07, -0.95))]
ad.polygon(hair, fill=(6, 1, 4)); v.tube(hair, dim(PINK, 0.8), 1.0, 4)

# ---- sand streaming from his hand in a spiral, up into the sky ----
sand = Image.new('RGB', (WS, HS)); sdr = ImageDraw.Draw(sand); rs = random.Random(11)
for i in range(1400):
    t = rs.random() ** 0.8
    ang = t * 7.5 * math.pi + rs.uniform(-0.35, 0.35)
    rad = m * (0.05 + 0.55 * t) * (1 + rs.uniform(-0.25, 0.25))
    cx = hand[0] + m * 0.9 * t * (1 if MODE == 'tall' else 1.6)
    cy = hand[1] - m * 2.4 * t ** 1.1
    x = cx + math.cos(ang) * rad; y = cy + math.sin(ang) * rad * 0.35
    r = S * rs.uniform(0.6, 1.8) * (1.2 - 0.6 * t)
    col = mix(ORANGE, WHITE, rs.uniform(0.1, 0.6)) if rs.random() < 0.6 else mix(PINK, WHITE, 0.3)
    sdr.ellipse([x - r, y - r, x + r, y + r], fill=dim(col, 1.0 - 0.55 * t))
v.glow.paste(Image.blend(v.glow, sand, 0.5), (0, 0))
v.art = Image.fromarray(np.clip(np.asarray(v.art, np.int32) + np.asarray(sand, np.int32), 0, 255).astype(np.uint8))
v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- a dead tree on the left, a raven on its branch ----
TX = WS * (0.06 if MODE == 'tall' else 0.62)
base = (TX, HS * 1.01)
trunk = [(TX + math.sin(t * 2.4) * WS * 0.01, HS * (1.01 - 0.62 * t)) for t in np.linspace(0, 1, 14)]
ad.line(trunk, fill=(6, 1, 4), width=int(HS * 0.03)); v.tube(trunk, dim(RED, 0.7), 1.2, 5)
def branch(p, ang, length, depth):
    if depth == 0 or length < 6 * S:
        return
    e = (p[0] + math.cos(ang) * length, p[1] - math.sin(ang) * length)
    ad.line([p, e], fill=(6, 1, 4), width=max(2, int(length * 0.07))); gd.line([p, e], fill=dim(RED, 0.45), width=max(1, int(S)))
    for d in (-0.5, 0.45):
        branch(e, ang + d + R.uniform(-0.15, 0.15), length * 0.68, depth - 1)
top = trunk[-1]
branch(top, math.radians(70), HS * 0.12, 5)
branch(trunk[9], math.radians(18), HS * 0.11, 3)
perch = (trunk[9][0] + math.cos(math.radians(18)) * HS * 0.08, trunk[9][1] - math.sin(math.radians(18)) * HS * 0.08)
k = HS * 0.012
raven = [(perch[0] - 2.2 * k, perch[1] - 1.0 * k), (perch[0] - 1.0 * k, perch[1] - 2.6 * k), (perch[0] + 0.2 * k, perch[1] - 3.4 * k),
         (perch[0] + 1.0 * k, perch[1] - 4.4 * k), (perch[0] + 1.8 * k, perch[1] - 4.5 * k), (perch[0] + 2.8 * k, perch[1] - 4.1 * k),
         (perch[0] + 1.9 * k, perch[1] - 3.6 * k), (perch[0] + 1.6 * k, perch[1] - 2.0 * k), (perch[0] + 0.6 * k, perch[1] - 0.2 * k),
         (perch[0] - 0.6 * k, perch[1]), (perch[0] - 3.8 * k, perch[1] + 0.6 * k)]
ad.polygon(raven, fill=(4, 0, 3)); v.tube(raven + [raven[0]], dim(PINK, 0.85), 1.0, 5)
eye = (perch[0] + 1.6 * k, perch[1] - 4.15 * k)
gd.ellipse([eye[0] - 2 * S, eye[1] - 2 * S, eye[0] + 2 * S, eye[1] + 2 * S], fill=mix(ORANGE, WHITE, 0.5))

out = v.render(halo=70)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('DREAMSTATE', 'CinzelDecorative-Bold.ttf', 104, 110, 'carved', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_DR.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'DR')
