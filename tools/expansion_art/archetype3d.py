# ARCHETYPE's pictures in 3D (1.67.0; the owner's theme: a superhero city of the 2000s, heroes, villains and the
# streets between, after a game the owner loved). Built in depth (neon3d.py), seen from a rooftop at night: a caped hero
# on the ledge looking out over the city, an avenue of towers running away to a tall spire, a searchlight beam lighting
# the clouds, a flyer's light trail arcing over the towers, a bolt of energy leaping between two rooftops, traffic below
# on THE GRID. Our own design: nothing from the game (no logos, emblems, characters, places or costumes).
#
#   python3 -I tools/expansion_art/archetype3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -40.0, 52.0), (0.0, 300.0, 70.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 620, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
R = random.Random(67)
RW = random.Random(167)   # the windows (their own, so other changes don't move them)

# ---- the night sky: red haze low, black above, a few stars ----
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((80, 14, 22), (6, 1, 4), t ** 0.55) if y < hz else (10, 2, 6))
for k in range(160):
    x_, y_ = R.random() * WS, R.random() * hz * 0.75
    b = R.random()
    ad.point((x_, y_), fill=mix((40, 10, 16), (230, 170, 160), b * b))

# ---- searchlights: two beams from behind the towers sweeping up into the sky, crossing ----
beam = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beam)
for footP, topP, wide in (((-120, 700, 120), (-900, 1400, 1300), 110), ((140, 760, 120), (600, 1500, 1400), 90)):
    f_ = P(footP); t_ = P(topP); sw = v.px(wide, topP)
    bd.polygon([(f_[0] - 3 * S, f_[1]), (f_[0] + 3 * S, f_[1]), (t_[0] + sw, t_[1]), (t_[0] - sw, t_[1])], fill=150)
beam = beam.filter(ImageFilter.GaussianBlur(10 * S))
bm = np.asarray(beam, np.float32)[..., None] / 255.0
bm = bm * np.clip((hz - np.arange(HS, dtype=np.float32)[:, None, None]) / (hz * 0.9), 0, 1) ** 0.35   # fading up the sky
glow = np.asarray(v.glow, np.float32) + bm * np.array(mix(ORANGE, WHITE, 0.3), np.float32) * 0.9
v.glow = Image.fromarray(np.clip(glow, 0, 255).astype(np.uint8)); v.gd = ImageDraw.Draw(v.glow); gd = v.gd

# ---- a flyer's light trail arcing over the towers, its head bright ----
trail = []
for k in range(60):
    t = k / 59
    trail.append(P((300 - 560 * t, 760 - 200 * t, 640 - 330 * t + 70 * math.sin(t * math.pi))))
v.tube(trail[:20], dim(mix(PINK, ORANGE, 0.4), 0.35), 1.0, 6)
v.tube(trail[19:], mix(dim(mix(PINK, ORANGE, 0.5), 0.95), WHITE, 0.15), 2.4, 14)
hx, hy = trail[-1]
gd.ellipse([hx - 7 * S, hy - 7 * S, hx + 7 * S, hy + 7 * S], fill=mix(ORANGE, WHITE, 0.7))
hd.ellipse([hx - 30 * S, hy - 30 * S, hx + 30 * S, hy + 30 * S], fill=(150, 70, 40))

# ---- the towers: two rows along the avenue, a tall spire at its end; windows lit at random ----
def windows(view, fc, rd, rgd, nc):
    p0, p1, p2, p3 = fc['pts']
    cols, rows = fc['detail_grid']
    for i in range(cols):
        for j in range(rows):
            if RW.random() > 0.38: continue
            u0, u1 = (i + 0.25) / cols, (i + 0.75) / cols
            w0, w1 = (j + 0.25) / rows, (j + 0.6) / rows
            corner = lambda u, w: p0 + (p1 - p0) * u + (p3 - p0) * w
            q = [view.proj(corner(u0, w0)), view.proj(corner(u1, w0)), view.proj(corner(u1, w1)), view.proj(corner(u0, w1))]
            c = mix(nc, WHITE, 0.35 * RW.random())
            rd.polygon(q, fill=dim(c, 0.55 + 0.45 * RW.random()) + (255,))
            rgd.polygon(q, fill=dim(c, 0.45))

def tower(x0, x1, y0, y1, h, group=1):
    k = dict(detail=windows)
    v.box(group, x0, x1, y0, y1, 0, h, **k)
    for fc in v.faces[-6:]:
        n = fc['n']
        w = (x1 - x0) if abs(n[1]) > 0.5 else (y1 - y0)
        fc['detail_grid'] = (max(2, int(w / 6)), max(3, int(h / 7))) if abs(n[2]) < 0.5 else (0, 0)
        if abs(n[2]) > 0.5: fc['detail'] = None

for side in (-1, 1):
    y_ = 80.0
    while y_ < 900:
        d = R.uniform(30, 55); w = R.uniform(30, 55)
        x_in = 26 + R.uniform(0, 10)
        h = R.uniform(60, 180) * (1.0 + 0.4 * (y_ / 900))
        if side < 0: tower(-x_in - w, -x_in, y_, y_ + d, h)
        else: tower(x_in, x_in + w, y_, y_ + d, h)
        y_ += d + R.uniform(6, 16)
# the spire at the avenue's end
tower(-22, 22, 940, 990, 420)
v.box(1, -9, 9, 955, 975, 420, 520, detail=None)
v.render_faces()
ad, gd = v.ad, v.gd   # (render_faces replaced the glow layer: draw on the new one)
tip = P((0, 965, 600))
v.line3d((0, 965, 520), (0, 965, 600), mix(ORANGE, WHITE, 0.4), 1.4, 8, steps=6)
gd.ellipse([tip[0] - 5 * S, tip[1] - 5 * S, tip[0] + 5 * S, tip[1] + 5 * S], fill=mix(RED, WHITE, 0.5))

# ---- a bolt of energy leaping between two rooftops ----
a_, b_ = np.array((-70.0, 320.0, 150.0)), np.array((80.0, 420.0, 175.0))
bolt = [a_]
for k in range(1, 14):
    t = k / 14
    p_ = a_ + (b_ - a_) * t + np.array((R.uniform(-10, 10), R.uniform(-8, 8), R.uniform(-22, 22)))
    bolt.append(p_)
bolt.append(b_)
v.tube([P(p) for p in bolt], mix(PINK, WHITE, 0.5), 1.6, 12)
for e in (a_, b_):
    q = P(e); hd.ellipse([q[0] - 26 * S, q[1] - 26 * S, q[0] + 26 * S, q[1] + 26 * S], fill=(160, 50, 70))

# ---- THE GRID: the avenue, traffic streaking along it ----
for k in range(-12, 13):
    v.line3d((k * 4.0, 20.0, 0), (k * 4.0, 940, 0), dim(GRIDC, 0.45), 0.8, 3, steps=40, dimGlow=0.35)
yy = 20.0
while yy < 940:
    v.line3d((-25, yy, 0), (25, yy, 0), dim(GRIDC, 0.45), 0.8, 3, steps=10, dimGlow=0.35); yy += 4.0 * (1 + yy / 120)
for k in range(10):
    lane = R.choice((-14, -6, 6, 14)); y0 = R.uniform(60, 800); L_ = R.uniform(30, 90)
    col = mix(ORANGE, WHITE, 0.3) if lane > 0 else dim(RED, 0.9)
    v.line3d((lane, y0, 0.3), (lane, y0 + L_, 0.3), col, 1.0, 5, steps=8)

# ---- the near rooftop: a ledge in front with its own grid ----
roof = [(-200, -30, 38), (200, -30, 38), (200, 6, 38), (-200, 6, 38)]
q = [P(p) for p in roof]
ad.polygon(q, fill=(14, 3, 7)); gd.polygon(q, fill=(0, 0, 0))
for k in range(-40, 41):
    v.line3d((k * 3.0, -30, 38.02), (k * 3.0, 6, 38.02), dim(GRIDC, 0.55), 0.8, 3, steps=6, dimGlow=0.4)
for yy in np.arange(-30, 7, 3.0):
    v.line3d((-200, yy, 38.02), (200, yy, 38.02), dim(GRIDC, 0.55), 0.8, 3, steps=20, dimGlow=0.4)
v.line3d((-200, 6, 38.2), (200, 6, 38.2), mix(PINK, WHITE, 0.25), 1.6, 8, steps=30)   # the ledge's edge

# ---- the hero on the ledge, seen from behind, cape stirring: a black silhouette with a neon rim ----
def hero(cx, base, s, col):
    # points in picture units relative to the feet, y up; s = the figure's height in pixels. Feet apart, fists at the
    # sides, a round head, the cape billowing out to the right in the wind.
    body = [(-0.11, 0.0), (-0.05, 0.0), (-0.02, 0.38), (0.0, 0.42), (0.02, 0.38), (0.05, 0.0), (0.11, 0.0),
            (0.085, 0.46), (0.11, 0.5), (0.13, 0.62), (0.15, 0.72), (0.13, 0.8), (0.06, 0.835), (0.035, 0.86),
            (-0.035, 0.86), (-0.06, 0.835), (-0.13, 0.8), (-0.15, 0.72), (-0.13, 0.62), (-0.11, 0.5), (-0.085, 0.46)]
    cape = [(-0.08, 0.83), (-0.14, 0.7), (-0.16, 0.42), (-0.14, 0.12), (-0.04, 0.16), (0.08, 0.1), (0.22, 0.14),
            (0.38, 0.22), (0.5, 0.26), (0.42, 0.42), (0.3, 0.58), (0.16, 0.74), (0.08, 0.83)]
    conv = lambda pts: [(cx + x * s, base - y * s) for x, y in pts]
    for shape, rim in ((cape, dim(col, 0.8)), (body, mix(col, WHITE, 0.3))):
        q = conv(shape)
        ad.polygon(q, fill=(6, 1, 3)); gd.polygon(q, fill=(0, 0, 0))
        v.tube(q + [q[0]], rim, 1.2, 6, dimGlow=0.6)
    hc = (cx, base - 0.92 * s); r = 0.06 * s
    ad.ellipse([hc[0] - r, hc[1] - r * 1.1, hc[0] + r, hc[1] + r * 1.1], fill=(6, 1, 3))
    gd.ellipse([hc[0] - r, hc[1] - r * 1.1, hc[0] + r, hc[1] + r * 1.1], fill=(0, 0, 0))
    v.tube([(hc[0] + r * math.cos(a), hc[1] + r * 1.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28)], mix(col, WHITE, 0.3), 1.2, 6, dimGlow=0.6)
foot = P((16, 3, 38.2))
hero(foot[0], foot[1], v.px(22, (16, 3, 38)), ORANGE if MODE == 'wide' else PINK)

out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ARCHETYPE', 'Bangers-Regular.ttf', 150, 110, 'stripe', spacing=10)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_AR.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'AR')
