# LOST WORLD's pictures in 3D (1.71.0, the owner's theme: the 1930s pulp adventure of an uncharted island). Built in
# depth (neon3d.py), seen from the beach at night: a mountain with a skull's face far behind under a full moon, a vast
# ape on its shoulder against the moon, the island's great wall across the jungle with its gate and torches, the
# expedition's steamer in the bay, drum fires on the beach, mist, jungle fronds framing it, THE GRID as the sand. Our
# own design: nothing taken from any film's frames.
#
#   python3 -I tools/expansion_art/lostworld3d.py <fonts folder> <out folder> [tall|wide]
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


CAM, TARGET = (0.0, -30.0, 6.0), (0.0, 100.0, 16.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, (0.0, 100.0, 40.0), 470, 2130, 230, hue0=0.5)   # aimed higher: the beast in frame
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(71)

# ---- the night sky: deep red at the horizon, black above; a full moon high behind the mountain ----
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((110, 18, 26), (6, 1, 5), t ** 0.5) if y < hz else (8, 2, 6))
mq = P((-300, 3000, 2300)); mr = v.px(260, (0, 3000, 0))
hd.ellipse([mq[0] - mr * 2.2, mq[1] - mr * 2.2, mq[0] + mr * 2.2, mq[1] + mr * 2.2], fill=(110, 30, 40))
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(235, 120, 110))
gd.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(80, 22, 22))
for k in range(6):                                                    # the moon's seas
    a = R.uniform(0, 6.28); d = R.uniform(0.1, 0.6) * mr; rr = R.uniform(0.12, 0.25) * mr
    c = (mq[0] + math.cos(a) * d, mq[1] + math.sin(a) * d)
    ad.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(210, 95, 92))
for k in range(140):                                                   # stars, kept to the open sky
    x = R.uniform(0, WS); y = R.uniform(0, hz * 0.7)
    if math.hypot(x - mq[0], y - mq[1]) < mr * 1.3: continue
    b = R.uniform(0.3, 1.0); r_ = S * R.uniform(0.6, 1.4)
    gd.ellipse([x - r_, y - r_, x + r_, y + r_], fill=mix(PINK, WHITE, 0.5 * b))

# ---- the mountain with a skull's face, far behind ----
MY = 700
peak = [(-520, MY, 0), (-330, MY, 150), (-200, MY, 300), (-120, MY, 380), (-40, MY, 420), (40, MY, 428), (120, MY, 395),
        (200, MY, 330), (310, MY, 190), (520, MY, 0)]
ridge = [P(p) for p in peak]
ad.polygon(ridge, fill=(30, 5, 10)); gd.polygon(ridge, fill=(0, 0, 0)); v.tube(ridge, dim(PINK, 0.6), 1.3, 6)
for side in (-1, 1):                                                   # the eye caves: angular sockets under a brow
    pts = [(side * 22, 318), (side * 52, 330), (side * 92, 312), (side * 100, 282), (side * 70, 262), (side * 30, 270)]
    q = [P((x_, MY - 1, z_)) for x_, z_ in pts]
    ad.polygon(q, fill=(4, 0, 2)); v.tube(q + [q[0]], dim(RED, 0.75), 1.3, 7)
    brow = [P((side * 14, MY - 1, 326)), P((side * 56, MY - 1, 344)), P((side * 108, MY - 1, 318))]
    v.tube(brow, dim(PINK, 0.5), 1.0, 4)
for side in (-1, 1):                                                   # the nose: two slits
    nose = [P((side * 4, MY - 1, 250)), P((side * 18, MY - 1, 218)), P((side * 6, MY - 1, 214))]
    ad.polygon(nose, fill=(4, 0, 2)); v.tube(nose + [nose[0]], dim(RED, 0.6), 1.0, 4)
for k in range(7):                                                     # the teeth: a row of crags
    x0 = -66 + k * 22; tq = [P((x0, MY - 1, 168)), P((x0 + 9, MY - 1, 140)), P((x0 + 18, MY - 1, 168))]
    v.tube(tq, dim(ORANGE, 0.55), 1.0, 4)

# ---- the beast on the mountain's shoulder, against the moon (a 2D silhouette) ----
# Standing on the peak beating its chest: massive shoulders, a small head sunk between them, the elbows out wide,
# the forearms across the chest (drawn inside), short bowed legs.
APE = [(-0.9, 0.0), (-1.1, -0.6), (-1.2, -1.4), (-1.35, -1.95), (-2.15, -2.2), (-2.35, -2.55), (-2.1, -3.05), (-1.45, -3.55),
       (-0.6, -3.72), (-0.45, -4.0), (-0.25, -4.32), (0.25, -4.32), (0.45, -4.0), (0.6, -3.72), (1.45, -3.55), (2.1, -3.05),
       (2.35, -2.55), (2.15, -2.2), (1.35, -1.95), (1.2, -1.4), (1.1, -0.6), (0.9, 0.0), (0.38, 0.0), (0.3, -0.85),
       (0.0, -1.1), (-0.3, -0.85), (-0.38, 0.0)]
def smooth(pts, n=4):
    out_ = []; L = len(pts)
    for a in range(L):
        p0, p1, p2, p3 = (np.array(pts[(a + d) % L]) for d in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out_.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out_
foot = P((10, MY - 2, 426)); m = v.px(38, (10, MY, 426))
ape = [(foot[0] + m * x_, foot[1] + m * y_) for x_, y_ in smooth(APE)]
ad.polygon(ape, fill=(6, 0, 3)); gd.polygon(ape, fill=(0, 0, 0)); v.tube(ape + [ape[0]], mix(PINK, WHITE, 0.25), 1.4, 8)
for side in (-1, 1):                                                   # the forearms across the chest, the fists
    arm = [(foot[0] + m * side * 2.05, foot[1] - m * 2.4), (foot[0] + m * side * 1.1, foot[1] - m * 2.6), (foot[0] + m * side * 0.32, foot[1] - m * 2.85)]
    v.tube(arm, mix(PINK, WHITE, 0.15), 1.1, 6)
    f = (foot[0] + m * side * 0.3, foot[1] - m * 2.85); fr = m * 0.22
    v.tube([(f[0] + fr * math.cos(t), f[1] + fr * math.sin(t)) for t in np.linspace(0, 6.3, 20)], mix(PINK, WHITE, 0.15), 1.0, 5)
for ex in (-0.13, 0.13):
    e = (foot[0] + m * ex, foot[1] - m * 4.05)
    gd.ellipse([e[0] - 2.2 * S, e[1] - 2.2 * S, e[0] + 2.2 * S, e[1] + 2.2 * S], fill=mix(ORANGE, WHITE, 0.5))

# ---- mist lying over the jungle at the mountain's foot ----
mist = Image.new('L', (WS, HS)); md = ImageDraw.Draw(mist)
for k in range(26):
    c = P((R.uniform(-520, 520), R.uniform(380, 680), R.uniform(10, 60))); rr = v.px(R.uniform(60, 120), (0, 500, 0))
    md.ellipse([c[0] - rr * 2.2, c[1] - rr * 0.45, c[0] + rr * 2.2, c[1] + rr * 0.45], fill=R.randint(60, 120))
mist = mist.filter(ImageFilter.GaussianBlur(14 * S))
mm = np.asarray(mist, np.float32)[..., None] / 255.0
art = np.asarray(v.art, np.float32)
art = art * (1 - 0.7 * mm) + np.array((120, 40, 52), np.float32) * 0.7 * mm
v.art = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the great wall across the jungle, its gate in the middle, torches along it ----
WY = 330
wall = []
for x in np.linspace(-520, 520, 60):
    h = 40 + (36 if abs(x) < 46 else 0) + 4 * math.sin(x * 0.2)
    wall.append((x, WY, h))
top = [P(p) for p in wall]
face = [P((-520, WY, 0))] + top + [P((520, WY, 0))]
ad.polygon(face, fill=(20, 3, 8)); gd.polygon(face, fill=(0, 0, 0)); v.tube(top, dim(ORANGE, 0.8), 1.6, 8)
for x in np.linspace(-500, 500, 52):                                   # the logs
    v.line3d((x, WY - 1, 0), (x, WY - 1, 38 + (36 if abs(x) < 46 else 0)), dim(RED, 0.35), 0.6, 2, steps=4, dimGlow=0.3)
gate = [P((-34, WY - 2, 0)), P((-34, WY - 2, 62)), P((34, WY - 2, 62)), P((34, WY - 2, 0))]
ad.polygon(gate, fill=(8, 1, 4)); v.tube(gate, mix(ORANGE, WHITE, 0.25), 1.8, 10)
bar = [P((-40, WY - 3, 34)), P((40, WY - 3, 34))]
v.tube(bar, mix(ORANGE, WHITE, 0.35), 2.4, 10)                           # the gate's great bar
for x in (-300, -190, -80, 80, 190, 300):                               # torches along the wall's top
    t_ = P((x, WY - 2, 44)); r_ = v.px(2.6, (x, WY, 44))
    hd.ellipse([t_[0] - r_ * 7, t_[1] - r_ * 7, t_[0] + r_ * 7, t_[1] + r_ * 7], fill=(110, 40, 12))
    flame = [(t_[0] - r_, t_[1]), (t_[0] - r_ * 0.5, t_[1] - r_ * 1.8), (t_[0], t_[1] - r_ * 3.0), (t_[0] + r_ * 0.6, t_[1] - r_ * 1.6), (t_[0] + r_, t_[1])]
    ad.polygon(flame, fill=(210, 90, 34)); gd.polygon(flame, fill=dim(ORANGE, 0.9))
    v.line3d((x, WY - 2, 44), (x, WY - 2, 30), dim(RED, 0.6), 0.8, 2, steps=3)

# ---- the jungle: palms rising over the wall ----
def palm2(x, y, height, col):
    base = P((x, y, 0)); top = P((x + height * 0.1, y, height))
    trunk = [(base[0] + (top[0] - base[0]) * t + math.sin(t * 3) * (top[1] - base[1]) * 0.03, base[1] + (top[1] - base[1]) * t) for t in np.linspace(0, 1, 12)]
    w_ = max(2, int(v.px(1.2, (x, y, 0))))
    ad.line(trunk, fill=(8, 1, 4), width=w_); v.tube(trunk, dim(col, 0.5), 0.9, 3)
    L = abs(top[1] - base[1]) * 0.45
    for k in range(7):
        a = math.radians(15 + k * 25); tip = []
        for i in range(10):
            t = i / 9; aa = a - 0.9 * t * t * (1 if k < 3 else -1 if k > 3 else 0)
            tip.append((top[0] + math.cos(a) * L * t, top[1] - math.sin(a) * L * t + 0.6 * L * t * t))
        ad.line(tip, fill=(8, 1, 4), width=max(2, w_)); v.tube(tip, dim(col, 0.7), 0.9, 3)
for i, x in enumerate((-470, -400, -330, -250, 250, 320, 390, 460)):
    palm2(x + (i % 2) * 18, WY + 20 + (i % 3) * 25, 70 + (i % 3) * 18, PINK if x < 0 else ORANGE)

# ---- the bay on the left and the expedition's steamer riding at anchor ----
if MODE == 'tall':
    bx, by_ = -150, 520
else:
    bx, by_ = -260, 470
hull = [P((bx - 40, by_, 6)), P((bx + 40, by_, 6)), P((bx + 33, by_, 0)), P((bx - 36, by_, 0))]
ad.polygon(hull, fill=(10, 1, 5)); v.tube(hull + [hull[0]], dim(PINK, 0.8), 1.2, 6)
cabin = [P((bx - 12, by_, 6)), P((bx - 12, by_, 13)), P((bx + 14, by_, 13)), P((bx + 14, by_, 6))]
ad.polygon(cabin, fill=(10, 1, 5)); v.tube(cabin, dim(PINK, 0.7), 1.0, 4)
v.line3d((bx + 2, by_, 13), (bx + 2, by_, 24), dim(ORANGE, 0.8), 1.4, 4, steps=4)      # the funnel
v.line3d((bx - 26, by_, 6), (bx - 26, by_, 34), dim(PINK, 0.6), 0.8, 3, steps=4)        # masts
v.line3d((bx + 28, by_, 6), (bx + 28, by_, 30), dim(PINK, 0.6), 0.8, 3, steps=4)
v.line3d((bx - 26, by_, 34), (bx + 28, by_, 30), dim(PINK, 0.35), 0.6, 2, steps=6)
for k in range(5):                                                      # portholes
    q = P((bx - 24 + k * 12, by_ - 1, 3)); gd.ellipse([q[0] - 1.5 * S, q[1] - 1.5 * S, q[0] + 1.5 * S, q[1] + 1.5 * S], fill=mix(ORANGE, WHITE, 0.4))

# ---- THE GRID: the beach ----
for k in range(-60, 61):
    v.line3d((k * 6.0, -24.0, 0), (k * 6.0, 330, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35)
yy = -24.0
while yy < 330:
    v.line3d((-400, yy, 0), (400, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=30, dimGlow=0.35); yy += 3.0 * (1 + max(0.0, yy) / 25)

# ---- drum fires on the beach, and their drums ----
for fx_, fy_ in ((-40, 240), (46, 210), (-4, 170)):
    c = P((fx_, fy_, 0)); r_ = v.px(3.2, (fx_, fy_, 0))
    hd.ellipse([c[0] - r_ * 5, c[1] - r_ * 3, c[0] + r_ * 5, c[1] + r_ * 3], fill=(150, 60, 16))
    flame = [(c[0] - r_, c[1]), (c[0] - r_ * 0.4, c[1] - r_ * 1.6), (c[0], c[1] - r_ * 2.6), (c[0] + r_ * 0.5, c[1] - r_ * 1.4), (c[0] + r_, c[1])]
    ad.polygon(flame, fill=(200, 80, 30)); gd.polygon(flame, fill=dim(ORANGE, 0.8))
    for k, side in enumerate((-1, 1)):                                   # a drum either side
        dx = fx_ + side * 9; d = P((dx, fy_, 0)); dw = v.px(1.8, (dx, fy_, 0)); dh = dw * 2.2
        body = [(d[0] - dw, d[1]), (d[0] - dw * 0.8, d[1] - dh), (d[0] + dw * 0.8, d[1] - dh), (d[0] + dw, d[1])]
        ad.polygon(body, fill=(10, 1, 4)); v.tube(body + [body[0]], dim(ORANGE, 0.7), 1.0, 4)
        ad.ellipse([d[0] - dw * 0.8, d[1] - dh - dw * 0.3, d[0] + dw * 0.8, d[1] - dh + dw * 0.3], fill=(60, 14, 12))

# ---- foreground: jungle fronds framing it (as PANGEA's) ----
def frond(base, angle, length, leaves, col, droop=0.35):
    spine = []
    for i in range(16):
        t = i / 15
        a = angle - droop * t * t
        spine.append((base[0] + math.cos(a) * length * t, base[1] - math.sin(a) * length * t))
    ad.line(spine, fill=(8, 1, 4), width=max(2, int(length * 0.02)))
    v.tube(spine, dim(col, 0.8), 1.0, 4)
    for i in range(2, 16):
        t = i / 15; p = spine[i]; a = angle - droop * t * t
        lw = length * 0.22 * math.sin(math.pi * t) * leaves
        for sgn in (-1, 1):
            q = (p[0] + math.cos(a + sgn * 1.2) * lw, p[1] - math.sin(a + sgn * 1.2) * lw)
            ad.line([p, q], fill=(8, 1, 4), width=max(2, int(length * 0.012)))
            gd.line([p, q], fill=dim(col, 0.55), width=max(1, int(1.6 * S)))
if MODE == 'tall':
    for k in range(6):
        frond((WS * (0.02 + 0.035 * k), HS * 1.01), math.radians(80 - k * 9), HS * (0.36 - 0.025 * k), 1.0, PINK)
        frond((WS * (0.98 - 0.035 * k), HS * 1.01), math.radians(100 + k * 9), HS * (0.34 - 0.025 * k), 1.0, ORANGE)
else:
    for k in range(5):
        frond((WS * (0.72 + 0.03 * k), HS * 1.01), math.radians(68 - k * 8), HS * 0.6, 1.0, PINK)
        frond((WS * (0.995 - 0.03 * k), HS * 1.01), math.radians(112 + k * 8), HS * 0.55, 1.0, ORANGE)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('LOST WORLD', 'AbrilFatface-Regular.ttf', 132, 96, 'carved', spacing=6)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_LW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'LW')
