# NOWHERE's pictures in 3D (1.66.0, NEGATIVE SPACE re-themed; the owner's theme: the eerie, threatening side of a
# long-running island-mystery series). Built in depth (neon3d.py), seen from a beach at night: the sea and a low moon
# on the left, a broken airliner's fuselage half in the sand, the black jungle wall across the island, a column of dark
# smoke twisting up out of the trees, and close in front a round steel door set in the ground, ajar, its light spilling
# out over THE GRID. Our own design: nothing from the series (no logos, symbols, numbers, characters or places).
#
#   python3 -I tools/expansion_art/nowhere3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -30.0, 5.0), (0.0, 100.0, 12.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 740)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 320, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(66)

# ---- the night sky: a dark red haze at the horizon, black above, a few stars ----
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((70, 12, 18), (6, 1, 4), t ** 0.5) if y < hz else (8, 2, 5))
for k in range(140):
    x_, y_ = R.random() * WS, R.random() * hz * 0.8
    b = R.random()
    ad.point((x_, y_), fill=mix((40, 10, 16), (230, 170, 160), b * b))

# ---- the moon low over the sea on the left, clouds across it ----
mq = P((-700, 3000, 520)); mr = v.px(170, (0, 3000, 0))
hd.ellipse([mq[0] - mr * 2.6, mq[1] - mr * 2.6, mq[0] + mr * 2.6, mq[1] + mr * 2.6], fill=(70, 18, 20))
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(235, 150, 120))
gd.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(60, 18, 12))
ad.ellipse([mq[0] - mr * 0.62, mq[1] - mr * 1.05, mq[0] + mr * 1.25, mq[1] + mr * 0.95], fill=(18, 4, 8))   # a crescent

# ---- the sea to the left: the moon's path, long low waves ----
for k in range(26):
    yy = 140 + k * k * 1.6
    x0, x1 = -900, -60 - 30 * math.sin(k)
    v.line3d((x0, yy, 0.02), (x1, yy, 0.02), dim(mix(PINK, ORANGE, 0.3), 0.18 + 0.02 * (26 - k) / 26), 0.6, 3, steps=20, dimGlow=0.3)
for k in range(30):                                               # the moon's glitter path
    yy = 200 + k * 60
    xx = -260 - k * 14 + R.uniform(-8, 8)
    v.line3d((xx - 6, yy, 0.03), (xx + 6, yy, 0.03), mix(ORANGE, WHITE, 0.4), 0.8, 4, steps=4)

# ---- the jungle wall across the island: layered black canopy with a faint rim ----
def canopy(y, base, height, seed, col, x0=-120, x1=900):
    rr = random.Random(seed); pts = [(x0, y, 0)]
    x_ = x0
    while x_ < x1:
        x_ += rr.uniform(10, 26)
        pts.append((x_, y, base + height * (0.55 + 0.45 * rr.random())))
    pts.append((x1, y, 0))
    q = [P(p) for p in pts]
    ad.polygon(q, fill=(10, 2, 5)); gd.polygon(q, fill=(0, 0, 0)); v.tube(q[1:-1], col, 0.9, 4)
canopy(170, 0, 34, 1, dim(RED, 0.45), x0=-20, x1=300)
# ---- the black smoke twisting up out of the trees (drawn before the near canopy hides its foot) ----
smoke = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(smoke)
for k in range(70):
    t = k / 69
    for j in range(3):
        c = P((95 + 12 * math.sin(t * 6.0) + 14 * t + R.uniform(-3, 3) * (0.5 + t), 170, 14 + t * 140 + R.uniform(-3, 3)))
        rr = v.px((6 + 12 * t) * R.uniform(0.6, 1.1), (0, 170, 0))
        sd.ellipse([c[0] - rr, c[1] - rr * 0.85, c[0] + rr, c[1] + rr * 0.85], fill=int(235 - 90 * t))
smoke = smoke.filter(ImageFilter.GaussianBlur(4 * S))
sm_ = np.asarray(smoke, np.float32)[..., None] / 255.0
art = np.asarray(v.art, np.float32)
art = art * (1 - 0.97 * sm_) + np.array((7, 1, 3), np.float32) * 0.97 * sm_
v.art = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad
edge = np.clip(sm_ * (1 - sm_) * 4.0, 0, 1) ** 3
glow = np.asarray(v.glow, np.float32) * (1 - 0.9 * sm_) + edge * np.array(dim(RED, 0.9), np.float32) * 0.14
v.glow = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8)); v.gd = ImageDraw.Draw(v.glow); gd = v.gd
canopy(105, 0, 16, 2, dim(mix(RED, PINK, 0.4), 0.55), x0=-2, x1=220)

# palms standing out of the canopy
def palm(x, y, height, col, lean=0.12):
    foot = P((x, y, 0)); top = P((x + height * lean, y, height))
    trunk = [(foot[0] + (top[0] - foot[0]) * t + math.sin(t * 3) * (top[1] - foot[1]) * 0.02, foot[1] + (top[1] - foot[1]) * t)
             for t in np.linspace(0, 1, 12)]
    w_ = max(2, int(v.px(1.2, (x, y, 0))))
    ad.line(trunk, fill=(8, 1, 4), width=w_); gd.line(trunk, fill=(0, 0, 0), width=w_); v.tube(trunk, dim(col, 0.5), 0.9, 4)
    L = v.px(height * 0.45, (x, y, 0))
    for k in range(7):
        a = math.radians(15 + k * 25)
        spine = [(top[0] + math.cos(a) * L * t, top[1] - math.sin(a) * L * t + 0.9 * L * t * t) for t in np.linspace(0, 1, 12)]
        ad.line(spine, fill=(8, 1, 4), width=max(2, int(L * 0.06))); v.tube(spine, dim(col, 0.6), 0.9, 4)
for x_, y_, h_, c_ in ((4, 100, 20, PINK), (18, 130, 26, RED), (34, 110, 18, ORANGE), (80, 150, 30, PINK), (110, 125, 22, RED),
                       (140, 165, 28, ORANGE), (180, 140, 24, PINK)):
    palm(x_, y_, h_, c_)

# ---- THE GRID: the beach ----
for k in range(-70, 71):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 900, 0), dim(GRIDC, 0.4), 0.8, 3, steps=40, dimGlow=0.35)
yy = -24.0
while yy < 900:
    v.line3d((-500, yy, 0), (500, yy, 0), dim(GRIDC, 0.4), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- a broken airliner fuselage half in the sand on the left: rings and a torn end ----
x0_, x1_, fy, fr = -40.0, -10.0, 22.0, 3.2                       # lying side-on in the sand, its nose gone
def ringAt(x_):
    return [(x_, fy + fr * math.cos(a), fr * 0.75 + fr * math.sin(a)) for a in np.linspace(-0.25, math.pi + 0.25, 20)]
xs_ = np.linspace(x0_, x1_, 15)
body = [P((x_, fy - fr, fr * 0.75)) for x_ in xs_] + [P((x_, fy, fr * 1.75)) for x_ in xs_[::-1]]
body += [P((x0_, fy - fr * 0.3, 0.0)), P((x1_, fy - fr * 0.3, 0.0))][::-1]
sil = [P((x_, fy - fr * 0.6, 0.0)) for x_ in xs_] + [P((x_, fy, fr * 1.75)) for x_ in xs_[::-1]]
ad.polygon(sil, fill=(12, 2, 6)); gd.polygon(sil, fill=(0, 0, 0))
top_ = [P((x_, fy, fr * 1.75)) for x_ in xs_]; low_ = [P((x_, fy - fr * 0.95, fr * 0.55)) for x_ in xs_]
v.tube(top_, dim(mix(PINK, ORANGE, 0.3), 0.8), 1.2, 5); v.tube(low_, dim(RED, 0.6), 1.0, 4)
for i, x_ in enumerate(xs_):
    if 1 <= i <= 12:                                              # a row of windows, dark but for one still lit
        wq = P((x_ + 0.9, fy - fr * 0.82, fr * 1.25)); r_ = v.px(0.42, (x_, fy, 0))
        gd.ellipse([wq[0] - r_, wq[1] - r_ * 1.4, wq[0] + r_, wq[1] + r_ * 1.4], fill=mix(ORANGE, WHITE, 0.4) if i == 8 else dim(RED, 0.35))
v.tube([P((x1_ + R.uniform(-0.6, 0.6), y_, z_)) for y_, z_ in [(p[1], p[2]) for p in ringAt(x1_)]], mix(ORANGE, WHITE, 0.25), 1.4, 8)   # the torn end
fin = [(x0_ + 1, fy, fr * 1.6), (x0_ - 3, fy, fr * 4.2), (x0_ + 2.5, fy, fr * 4.2), (x0_ + 6, fy, fr * 1.6)]
q = [P(p) for p in fin]; ad.polygon(q, fill=(12, 2, 6)); gd.polygon(q, fill=(0, 0, 0)); v.tube(q + [q[0]], dim(PINK, 0.75), 1.1, 5)
wing = [(-30, fy - 1, 0.15), (-24, fy - 1, 0.15), (-20, fy - 9, 0.05), (-27, fy - 9, 0.05)]
q = [P(p) for p in wing]; ad.polygon(q, fill=(12, 2, 6)); gd.polygon(q, fill=(0, 0, 0)); v.tube(q + [q[0]], dim(RED, 0.7), 1.0, 4)

# ---- close in front: a round steel door in the ground, ajar, light pouring out ----
dx, dy, dr = 3.5, -12.0, 1.7
rim = [(dx + dr * math.cos(a), dy + dr * math.sin(a), 0.15) for a in np.linspace(0, 2 * math.pi, 48)]
rq = [P(p) for p in rim]
ad.polygon(rq, fill=(255, 190, 150)); hd.polygon(rq, fill=(200, 110, 80)); gd.polygon(rq, fill=mix(ORANGE, WHITE, 0.55))
v.tube(rq, mix(ORANGE, WHITE, 0.3), 2.0, 12)
# the beam of light rising out of it
beam = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beam)
top = P((dx + 1, dy + 4, 40)); base = [P((dx - dr, dy, 0.2)), P((dx + dr, dy, 0.2))]
bd.polygon([base[0], base[1], (top[0] + v.px(5, (dx, dy, 0)), top[1]), (top[0] - v.px(4, (dx, dy, 0)), top[1])], fill=90)
beam = beam.filter(ImageFilter.GaussianBlur(10 * S))
bm = np.asarray(beam, np.float32)[..., None] / 255.0
bm = bm * np.clip((np.arange(HS, dtype=np.float32)[:, None, None] - HS * 0.15) / (HS * 0.55), 0, 1)
glow = np.asarray(v.glow, np.float32) + bm * np.array(mix(ORANGE, WHITE, 0.25), np.float32) * 0.55
v.glow = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8)); v.gd = ImageDraw.Draw(v.glow); gd = v.gd
# the lid, swung up and leaning back on its hinge
lid = [(dx + dr * math.cos(a), dy + dr + dr * (1 + math.sin(a)) * 0.85, dr * (1 + math.sin(a)) * 0.45) for a in np.linspace(0, 2 * math.pi, 48)]
lq = [P(p) for p in lid]
ad.polygon(lq, fill=(16, 3, 8)); gd.polygon(lq, fill=(0, 0, 0)); v.tube(lq, mix(PINK, WHITE, 0.2), 1.6, 8)
ring = [(dx + dr * 0.7 * math.cos(a), dy + dr + dr * 0.85 + dr * 0.7 * math.sin(a) * 0.85, dr * 0.45 + dr * 0.7 * math.sin(a) * 0.45)
        for a in np.linspace(0, 2 * math.pi, 40)]                  # the wheel on its face
v.tube([P(p) for p in ring], dim(PINK, 0.55), 0.8, 4)

# ---- foreground: dark fronds at the edges ----
def frond(base, angle, length, col, droop=0.35):
    spine = []
    for i in range(16):
        t = i / 15; a = angle - droop * t * t
        spine.append((base[0] + math.cos(a) * length * t, base[1] - math.sin(a) * length * t))
    ad.line(spine, fill=(8, 1, 4), width=max(2, int(length * 0.02))); v.tube(spine, dim(col, 0.7), 1.0, 4)
    for i in range(2, 16):
        t = i / 15; p = spine[i]; a = angle - droop * t * t
        lw = length * 0.2 * math.sin(math.pi * t)
        for sgn in (-1, 1):
            q = (p[0] + math.cos(a + sgn * 1.2) * lw, p[1] - math.sin(a + sgn * 1.2) * lw)
            ad.line([p, q], fill=(8, 1, 4), width=max(2, int(length * 0.012)))
            gd.line([p, q], fill=dim(col, 0.6), width=max(1, int(1.6 * S)))
if MODE == 'tall':
    for k in range(5):
        frond((WS * (0.02 + 0.03 * k), HS * 1.01), math.radians(80 - k * 9), HS * (0.36 - 0.03 * k), PINK)
        frond((WS * (0.98 - 0.03 * k), HS * 1.01), math.radians(100 + k * 9), HS * (0.34 - 0.03 * k), ORANGE)
else:
    for k in range(4):
        frond((WS * (0.995 - 0.03 * k), HS * 1.01), math.radians(108 + k * 9), HS * 0.55, ORANGE)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('NOWHERE', 'Jura%5Bwght%5D.ttf', 120, 110, 'clean', spacing=34, variation=[300])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_NW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'NW')
