# HELLFORGE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the hell gate as approved (a horned stone arch over a burning rune circle, lava pouring out of it, spiked fortress
# towers, jagged mountains under a crimson sky, embers in the air), now built as solid shapes seen by a low camera
# (neon3d.py): black gloss, neon edges, the glow of what's behind blocked by what's in front. Our own design.
#
#   python3 -I tools/expansion_art/hellforge3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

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

CAM, TARGET = (0.0, -34.0, 5.0), (0.0, 40.0, 15.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 860, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2330, 360, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(31)
H0 = 22.0                                                   # the gate's springing line
GY = 40.0                                                   # the gate's plane

def archPt(t, inner):
    """A pointed (two-centred) arch: t from -1 (left foot) through 0 (the point) to 1 (right foot)."""
    w = 10.5 if inner else 14.5
    c, R_ = 0.4 * w, 1.4 * w
    th = math.acos(c / R_) * (1 - abs(t)); s_ = 1 if t >= 0 else -1
    return s_ * (R_ * math.cos(th) - c), H0 + R_ * math.sin(th)

# ---- the sky: crimson, burning at the horizon; the ground: black rock ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((6, 0, 2), (150, 18, 10), (y / max(hzS, 1)) ** 2.6))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((50, 6, 4), (6, 1, 1), ((y - hzS) / max(1, HS - hzS)) ** 0.5))
c0 = P((0, GY, 14)); hd.ellipse([c0[0] - 0.4 * WS, c0[1] - 0.25 * HS, c0[0] + 0.4 * WS, c0[1] + 0.2 * HS], fill=(110, 14, 4))
for _ in range(40):                                         # clouds lit from below
    x, z = r.uniform(-200, 200), r.uniform(40, 140); c = P((x, 260, z)); w_ = r.uniform(60, 240) * S; h_ = w_ * 0.18
    ad.ellipse([c[0] - w_, c[1] - h_, c[0] + w_, c[1] + h_], fill=mix((20, 2, 2), (90, 12, 6), r.random() * 0.5))

# ---- far away: jagged mountains ----
def ridge(y, base, top, seed, n=40, x0=-260, x1=260):
    rr = random.Random(seed); pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; pts.append((x, y, base if i in (0, n) else rr.uniform(base + 0.3 * top, base + top)))
    return pts
def eclipse():
    """A black sun in a ring of fire, high behind the gate."""
    c = P((0, 330, 238)); R_ = v.px(52, (0, 330, 238))
    ring_ = Image.new('RGB', (WS, HS)); rd_ = ImageDraw.Draw(ring_)
    for k in range(10):
        rk = R_ * (1.55 - 0.05 * k); rd_.ellipse([c[0] - rk, c[1] - rk, c[0] + rk, c[1] + rk], fill=dim((200, 34, 8), 0.12 + 0.07 * k))
    rd_.ellipse([c[0] - R_ * 1.06, c[1] - R_ * 1.06, c[0] + R_ * 1.06, c[1] + R_ * 1.06], fill=(255, 120, 50))
    for k in range(48):                                    # flares off its rim
        a = 2 * math.pi * k / 48 + random.Random(k).uniform(-0.05, 0.05); L = R_ * random.Random(k + 9).uniform(1.1, 1.45)
        rd_.line([(c[0] + R_ * math.cos(a), c[1] + R_ * math.sin(a)), (c[0] + L * math.cos(a), c[1] + L * math.sin(a))], fill=(230, 60, 14), width=max(1, int(1.6 * S)))
    ring_ = ring_.filter(ImageFilter.GaussianBlur(2 * S))
    v.art.paste(ImageChops.add(v.art, ring_)); v.glow.paste(ImageChops.add(v.glow, ring_.point(lambda q: q // 3)))
    ImageDraw.Draw(v.art).ellipse([c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_], fill=(4, 0, 0))
    ImageDraw.Draw(v.glow).ellipse([c[0] - R_, c[1] - R_, c[0] + R_, c[1] + R_], fill=(0, 0, 0))
def lightning(seed):
    rr = random.Random(seed)
    for _ in range(3):
        x, z = rr.uniform(-160, 160), rr.uniform(110, 150); pts = [(x, 300, z)]
        for i in range(9):
            x += rr.uniform(-9, 9); z -= rr.uniform(6, 11); pts.append((x, 300, z))
            if rr.random() < 0.3:                          # a fork
                fx, fz = x, z; fp = [(fx, 300, fz)]
                for j in range(3): fx += rr.uniform(-8, 8); fz -= rr.uniform(4, 8); fp.append((fx, 300, fz))
                q = [P(p) for p in fp]; ImageDraw.Draw(v.art).line(q, fill=(255, 140, 100), width=max(1, S)); ImageDraw.Draw(v.glow).line(q, fill=(200, 30, 10), width=4 * S)
        q = [P(p) for p in pts]
        ImageDraw.Draw(v.art).line(q, fill=(255, 190, 160), width=max(1, int(1.4 * S))); ImageDraw.Draw(v.glow).line(q, fill=(220, 40, 14), width=6 * S)
def colossus():
    """A vast horned shape rising out of the smoke behind the gate: only its outline and burning eyes."""
    y = 220.0; SC_ = 1.3
    body = [(-95, 0), (-80, 40), (-58, 68), (-34, 80), (-20, 92), (-17, 108), (-11, 117), (0, 120), (11, 117), (17, 108), (20, 92),
            (34, 80), (58, 68), (80, 40), (95, 0)]
    body = [(x * SC_, z * SC_) for x, z in body]
    q = [P((x, y, z)) for x, z in body]
    ImageDraw.Draw(v.art).polygon(q, fill=(10, 1, 1)); ImageDraw.Draw(v.glow).line(q, fill=(150, 16, 4), width=6 * S)
    ImageDraw.Draw(v.art).line(q, fill=(200, 30, 10), width=max(1, int(1.4 * S)))
    for side in (-1, 1):                                   # its horns, sweeping up and out
        pts_o, pts_i = [], []
        for k in range(13):
            t = k / 12; x = SC_ * side * (14 + 30 * t + 10 * t * t); z = SC_ * (110 + 34 * t - 12 * t ** 3); w_ = SC_ * (6.5 * (1 - t) + 0.4)
            pts_o.append(P((x + side * w_ * 0.4, y, z + w_ * 0.5))); pts_i.append(P((x - side * w_ * 0.4, y, z - w_ * 0.5)))
        hq = pts_o + pts_i[::-1]
        ImageDraw.Draw(v.art).polygon(hq, fill=(10, 1, 1)); ImageDraw.Draw(v.art).line(hq, fill=(200, 30, 10), width=max(1, int(1.4 * S)))
        ImageDraw.Draw(v.glow).line(hq, fill=(150, 16, 4), width=6 * S)
    for side in (-1, 1):                                   # its eyes
        c = P((SC_ * side * 6.5, y - 4, SC_ * 106)); rr_ = v.px(1.8 * SC_, (0, y, 106))
        ImageDraw.Draw(v.glow).ellipse([c[0] - 4 * rr_, c[1] - 2 * rr_, c[0] + 4 * rr_, c[1] + 2 * rr_], fill=(255, 40, 10))
        ImageDraw.Draw(v.art).polygon([(c[0] - 2 * rr_, c[1] - 0.5 * rr_), (c[0] + 2 * rr_, c[1] - rr_ * side * 0.6), (c[0] + 1.6 * rr_, c[1] + 0.7 * rr_), (c[0] - 1.6 * rr_, c[1] + 0.7 * rr_)], fill=(255, 96, 44))
    smoke = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(smoke); rr = random.Random(12)
    for _ in range(60):                                    # the smoke it rises from
        x, z = rr.uniform(-200, 200), rr.uniform(0, 70); c = P((x, y - 10, z)); rad = v.px(rr.uniform(14, 30), (x, y, z))
        sd.ellipse([c[0] - rad, c[1] - rad * 0.6, c[0] + rad, c[1] + rad * 0.6], fill=int(rr.uniform(90, 170)))
    smoke = smoke.filter(ImageFilter.GaussianBlur(14 * S))
    v.art = Image.composite(Image.new('RGB', (WS, HS), (70, 10, 6)), v.art, smoke)
eclipse(); lightning(3)
for k, (y, top, col) in enumerate(((260, 70, (26, 3, 3)), (180, 46, (14, 1, 1)))):
    if k == 1:
        colossus(); ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
    pts = ridge(y, 0, top, 5 + k)
    q = [P(p) for p in pts] + [P((260, y, 0)), P((-260, y, 0))]
    ad.polygon(q, fill=col)
    edge = [P(p) for p in pts]
    ad.line(edge, fill=dim(RED, 0.5 - 0.15 * k), width=max(1, S), joint='curve'); gd.line(edge, fill=dim(RED, 0.25), width=4 * S)

# ---- the portal inside the gate: a burning vortex and a rune circle ----
portal = Image.new('RGB', (WS, HS)); pd = ImageDraw.Draw(portal)
pc = np.array([0.0, GY + 0.5, 14.0])
def ring(rad, n=96): return [P(pc + [rad * math.cos(2 * math.pi * i / n), 0, rad * math.sin(2 * math.pi * i / n)]) for i in range(n)]
pd.polygon([P((x, GY + 0.5, z)) for x, z in [archPt(t, True) for t in np.linspace(-1, 1, 60)]] + [P((10.5, GY + 0.5, 0)), P((-10.5, GY + 0.5, 0))], fill=(110, 14, 3))
for i in range(160):                                        # streaks pulled into the centre
    a = r.uniform(0, 2 * math.pi); r0, r1 = r.uniform(1.6, 4), r.uniform(6, 12)
    pd.line([P(pc + [r0 * math.cos(a), 0, r0 * math.sin(a)]), P(pc + [r1 * math.cos(a + 0.3), 0, r1 * math.sin(a + 0.3)])],
            fill=mix((170, 30, 6), (240, 80, 28), r.random()), width=max(1, int(r.uniform(1, 3) * S)))
pd.polygon(ring(2.6), fill=(230, 70, 20)); pd.polygon(ring(1.4), fill=(255, 130, 70))
portal = portal.filter(ImageFilter.GaussianBlur(2 * S))
v.art = ImageChops.add(v.art, portal); v.glow = ImageChops.add(v.glow, portal.point(lambda q: q // 4))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for rad in (6.6, 7.9):                                     # the rune circle
    q = ring(rad); ad.line(q + [q[0]], fill=(255, 110, 60), width=max(1, int(1.2 * S))); gd.line(q + [q[0]], fill=(160, 24, 4), width=4 * S)
RUNES = [[(0, 0), (0, 1), (0.5, 0.6)], [(0, 1), (0.5, 0), (1, 1)], [(0, 0), (0.5, 1), (1, 0), (0.5, 0.4)], [(0, 1), (0, 0), (1, 0.5), (0, 0.5)],
         [(0.5, 0), (0.5, 1), (0, 0.6), (1, 0.4)], [(0, 0), (1, 1), (0, 1), (1, 0)]]
for i in range(20):
    a = 2 * math.pi * i / 20; c = pc + [7.25 * math.cos(a), 0, 7.25 * math.sin(a)]
    t_ = np.array([-math.sin(a), 0, math.cos(a)]); rad_ = np.array([math.cos(a), 0, math.sin(a)])
    shape = RUNES[i % len(RUNES)]
    pts = [P(c + t_ * (u - 0.5) * 0.75 + rad_ * (w - 0.5) * 0.85) for u, w in shape]
    ad.line(pts, fill=(255, 120, 70), width=max(1, int(1.1 * S))); gd.line(pts, fill=(160, 24, 4), width=3 * S)

# ---- the lava pouring out of the gate towards us ----
lava = Image.new('RGB', (WS, HS)); ld = ImageDraw.Draw(lava)
def channel(k, col):
    left, right = [], []
    for i in range(30):
        t = i / 29; y = GY - 2 - t * (GY + 30); w_ = (4 + 5 * t ** 1.4) * k
        x = 3.0 * math.sin(t * 4.0) * t
        left.append(P((x - w_, y, 0))); right.append(P((x + w_, y, 0)))
    ld.polygon(left + right[::-1], fill=col)
channel(1.0, (110, 14, 2)); channel(0.6, (160, 28, 4)); channel(0.25, (220, 64, 14)); channel(0.08, (255, 130, 60))
for _ in range(260):                                         # its crust: dark plates drifting on it
    t = r.uniform(0.05, 1); y = GY - 2 - t * (GY + 30); x = 3.0 * math.sin(t * 4.0) * t + r.uniform(-1, 1) * (4 + 5 * t ** 1.4) * 0.8
    s_ = r.uniform(0.5, 1.6) * (0.4 + t)
    q = [P((x + s_ * math.cos(a), y + 0.6 * s_ * math.sin(a), 0.02)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + r.uniform(0, 1)]
    ld.polygon(q, fill=(22, 3, 2))
lava = lava.filter(ImageFilter.GaussianBlur(1.2 * S))
v.art = ImageChops.add(v.art, lava); v.glow = ImageChops.add(v.glow, lava.point(lambda q: int(q * 0.45)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for _ in range(14):                                          # cracks running out across the rock, glowing
    side = r.choice((-1, 1)); y0 = r.uniform(-20, GY - 6); t = (GY - 2 - y0) / (GY + 30)
    x0 = side * (4 + 5 * t ** 1.4); pts = [(x0, y0, 0)]
    for i in range(6): x0 += side * r.uniform(1.5, 5); y0 += r.uniform(-2.5, 1.5); pts.append((x0, y0, 0))
    q = [P(p) for p in pts if v.depth(p) > 1]
    if len(q) > 1:
        ad.line(q, fill=(255, 120, 40), width=max(1, int(1.2 * S))); gd.line(q, fill=(200, 40, 6), width=5 * S)

# ---- the gate: a pointed stone arch, horns sweeping up off it ----
N = 22
v.box(3, -14.5, -10.5, GY - 2.6, GY + 2.6, 0, H0)                # the jambs
v.box(3, 10.5, 14.5, GY - 2.6, GY + 2.6, 0, H0)
for i in range(N):                                           # the arch's voussoirs
    t0, t1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N
    (xi0, zi0), (xo0, zo0) = archPt(t0, True), archPt(t0, False)
    (xi1, zi1), (xo1, zo1) = archPt(t1, True), archPt(t1, False)
    for yy, nn, order in ((GY - 3, (0, -1, 0), 0), (GY + 3, (0, 1, 0), 1)):
        q = [(xi0, yy, zi0), (xi1, yy, zi1), (xo1, yy, zo1), (xo0, yy, zo0)]
        v.face(3, q if order == 0 else q[::-1], nn)
    v.face(3, [(xo0, GY - 3, zo0), (xo1, GY - 3, zo1), (xo1, GY + 3, zo1), (xo0, GY + 3, zo0)], None)
HORNTIP = {}
for side in (-1, 1):                                         # the horns: curling up and out, tapering
    bx, bz = archPt(side * 0.55, False); prev = np.array([bx - side * 1.5, GY, bz - 1.5])
    for k in range(1, 17):
        t = k / 16; p = np.array([bx + side * (13 * t + 5 * t * t), GY - 3 * t, bz + 18 * t - 8 * t ** 3])
        v.cyl(3, prev, p, 2.6 * (1 - t) + 0.2, n=10, caps=False); prev = p
    HORNTIP[side] = prev
    v.box(3, side * 12.5 - 2.7, side * 12.5 + 2.7, GY - 3.1, GY + 3.1, H0 - 1.2, H0)   # the capital

# ---- the fortress towers either side, spiked ----
def spire(group, cx, cy, z0, h, w):
    """A square spike on top of a tower."""
    B = [(cx - w, cy - w, z0), (cx + w, cy - w, z0), (cx + w, cy + w, z0), (cx - w, cy + w, z0)]
    T = (cx, cy, z0 + h)
    for i in range(4):
        j = (i + 1) % 4; n = np.cross(np.subtract(B[j], B[i]), np.subtract(T, B[i]))
        v.face(group, [B[i], B[j], T], n)
def slits(seed):
    def draw(view, fc, rd, rgd, nc):
        if abs(fc['n'][2]) > 0.5 or len(fc['pts']) != 4: return
        rr = random.Random(seed + int(10 * fc['n'][0])); p0, p1, p2, p3 = fc['pts']
        for k in range(3):
            if rr.random() < 0.3: continue
            u = 0.5 + rr.uniform(-0.15, 0.15); w0, w1 = 0.2 + 0.25 * k, 0.32 + 0.25 * k
            q = [view.proj(p0 + (p1 - p0) * (u + du) + (p3 - p0) * w) for du, w in ((-0.06, w0), (0.06, w0), (0.06, w1), (-0.06, w1))]
            rd.polygon(q, fill=(255, 90, 30, 255)); rgd.polygon(q, fill=(180, 30, 4))
    return draw
TOWERS = [(-36, 52, 34, 3.6), (-52, 70, 48, 4.4), (-30, 26, 18, 2.6), (36, 50, 38, 3.6), (54, 68, 52, 4.6), (30, 24, 16, 2.6), (-74, 96, 40, 5.0), (76, 98, 44, 5.0)]
for tx, ty, th, tw in TOWERS:
    v.box(2, tx - tw, tx + tw, ty - tw, ty + tw, 0, th, detail=slits(int(tx * 7 + ty)))
    v.box(2, tx - tw * 1.25, tx + tw * 1.25, ty - tw * 1.25, ty + tw * 1.25, th, th + 1.0)
    spire(2, tx, ty, th + 1.0, tw * 3.2, tw * 1.1)
    for dx in (-1, 1):                                       # little spikes on the battlement corners
        for dy in (-1, 1): spire(2, tx + dx * tw, ty + dy * tw, th + 1.0, tw * 0.9, tw * 0.22)
# the causeway's rocks: broken slabs either side of the lava
for _ in range(26):
    side = r.choice((-1, 1)); y = r.uniform(-14, GY - 4); t = (GY - 2 - y) / (GY + 30)
    x = side * (4 + 5 * t ** 1.4 + r.uniform(1, 9)); s_ = r.uniform(0.8, 2.2)
    v.box(4, x - s_, x + s_, y - s_ * 0.7, y + s_ * 0.7, 0, r.uniform(0.3, 1.6) * s_)

def laneHalf(y):
    t = (GY - 2 - y) / (GY + 30); return 4 + 5 * t ** 1.4
BRAZIERS = []
for k, y in enumerate((-4.0, 6.0, 15.0, 23.0, 30.0)):          # pairs of fire bowls lining the lava, smaller towards the gate
    for side in (-1, 1):
        x = side * (laneHalf(y) + 3.0)
        v.rod(5, (x, y, 0), (x, y, 2.6), 0.16)
        v.cyl(5, (x, y, 2.6), (x, y, 3.3), 0.9, n=14)
        v.cyl(5, (x, y, 2.35), (x, y, 2.6), 0.35, n=10)
        BRAZIERS.append((x, y, 3.3))
mask = v.render_faces()
ad, gd = v.ad, v.gd
FIRE = [Image.new('RGB', (WS, HS))]
def flame(base, length, width, seed):
    base = np.asarray(base, float)
    def shape(k, lk=1.0):
        left, right = [], []
        for i in range(25):
            t = i / 24
            c = base + np.array([0.12 * length * math.sin(t * 5 + seed) * t, 0, length * lk * t])
            wv = width * k * math.sin(math.pi * min(1, t * 1.25)) ** 0.6 * (1 - t) ** 0.5
            left.append(P(c + [wv, 0, 0])); right.append(P(c - [wv, 0, 0]))
        return left + right[::-1]
    fl = Image.new('RGB', (WS, HS)); fd = ImageDraw.Draw(fl)
    fd.polygon(shape(1.0), fill=(190, 28, 6)); fd.polygon(shape(0.7, 0.8), fill=(230, 64, 16)); fd.polygon(shape(0.4, 0.5), fill=(255, 130, 76))
    FIRE[0] = ImageChops.lighter(FIRE[0], fl.filter(ImageFilter.GaussianBlur(1.0 * S)))
    gd.polygon(shape(1.0), fill=(110, 12, 2))
    tip = P(base + [0, 0, length * 0.4]); r_ = v.px(length * 1.3, base)
    hd.ellipse([tip[0] - r_, tip[1] - r_, tip[0] + r_, tip[1] + r_], fill=(70, 8, 2))
for i, (x, y, z) in enumerate(BRAZIERS):
    for k in range(3): flame((x + (k - 1) * 0.3, y, z), 2.6 - 0.6 * k, 0.75 - 0.15 * k, 5 + i * 3 + k)
# lava pouring off the near towers' battlements into the river, steaming where it lands
falls = Image.new('RGB', (WS, HS)); fld = ImageDraw.Draw(falls)
steam = Image.new('L', (WS, HS)); std = ImageDraw.Draw(steam)
for tx, ty, th, tw in ((-30, 26, 18, 2.6), (30, 24, 16, 2.6), (-36, 52, 34, 3.6), (36, 50, 38, 3.6)):
    side = 1 if tx < 0 else -1; x0 = tx + side * tw * 0.4; y0 = ty - tw - 0.05
    for k, (w_, col) in enumerate(((0.9, (150, 20, 3)), (0.5, (210, 50, 10)), (0.18, (250, 100, 46)))):
        left = [P((x0 - w_ + 0.2 * math.sin(z * 0.7), y0, z)) for z in np.linspace(th, 0, 20)]
        right = [P((x0 + w_ + 0.2 * math.sin(z * 0.7), y0, z)) for z in np.linspace(0, th, 20)]
        fld.polygon(left + right, fill=col)
    for j in range(8):
        c = P((x0 + random.Random(j).uniform(-2, 2), y0 - 1, random.Random(j + 3).uniform(0.5, 4))); rad = v.px(2.2, (x0, y0, 0))
        std.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=120)
falls = falls.filter(ImageFilter.GaussianBlur(0.8 * S))
FIRE[0] = ImageChops.lighter(FIRE[0], falls)
v.art = ImageChops.add(v.art, FIRE[0]); v.glow = ImageChops.add(v.glow, falls.point(lambda q: int(q * 0.2)))
v.art = Image.composite(Image.new('RGB', (WS, HS), (90, 40, 34)), v.art, steam.filter(ImageFilter.GaussianBlur(5 * S)).point(lambda q: int(q * 0.6)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
# chains drooping from the horn tips to the towers, red-hot nearest the portal
def chain(a, b, sag, seed):
    a = np.asarray(a, float); b = np.asarray(b, float); n = 34
    pts = [a + (b - a) * (i / n) - np.array([0, 0, sag * 4 * (i / n) * (1 - i / n)]) for i in range(n + 1)]
    for i in range(n):
        c = (pts[i] + pts[i + 1]) / 2; q0, q1 = P(pts[i]), P(pts[i + 1])
        L = math.hypot(q1[0] - q0[0], q1[1] - q0[1]); w_ = max(1.2 * S, v.px(0.35, c))
        mx, my = (q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2; ang = math.atan2(q1[1] - q0[1], q1[0] - q0[0])
        hot = max(0.0, 1 - i / (n * 0.45))
        col = mix(mix(PINK, ORANGE, 0.5 + 0.5 * math.copysign(1, a[0])) if a[0] else RED, (255, 110, 50), hot)
        if i % 2 == 0:
            box = [(mx + 0.6 * L * math.cos(ang) * s1 - w_ * math.sin(ang) * s2, my + 0.6 * L * math.sin(ang) * s1 + w_ * math.cos(ang) * s2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            ad.polygon(box, outline=dim(col, 0.8 + 0.2 * hot), width=max(1, S)); gd.polygon(box, outline=dim(col, 0.35 + 0.4 * hot), width=3 * S)
        else:
            ad.line([q0, q1], fill=dim(col, 0.8 + 0.2 * hot), width=max(1, int(1.4 * S))); gd.line([q0, q1], fill=dim(col, 0.35 + 0.4 * hot), width=3 * S)
for side in (-1, 1):
    tip = HORNTIP[side]
    chain(tip, (side * 36 - side * 3.6, 52 - 3.6, 35.0), 7.0, 1)
    chain(tip - np.array([side * 6, 0, 6]), (side * 30 - side * 2.6, 26 - 2.6, 19.0), 6.0, 2)
# sparks spitting up off the lava: short hot streaks at all heights, drifting up
rs = random.Random(5)
for _ in range(120):
    yb = rs.uniform(-14, GY - 6); t_ = (GY - 2 - yb) / (GY + 30)
    xb = 3.0 * math.sin(t_ * 4.0) * t_ + rs.uniform(-1, 1) * laneHalf(yb); zb = rs.uniform(0.3, 7) ** 1.0
    a_ = P((xb, yb, zb)); b_ = P((xb + rs.uniform(-0.2, 0.2), yb, zb + rs.uniform(0.25, 0.6)))
    ad.line([a_, b_], fill=(255, 110, 54), width=max(1, S)); gd.line([a_, b_], fill=(170, 18, 3), width=3 * S)
out = v.render(halo=90)
# heat shimmer: the air over the lava wavers
lm = np.asarray(lava.convert('L').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(20 * S)), np.float32) / 255
arr = np.asarray(out); sh_ = np.zeros_like(arr)
ys = np.arange(HS)
for yy in range(HS):
    dx = int(round(2.2 * S * math.sin(yy / (6.0 * S)) * min(1.0, lm[yy].max() * 1.6)))
    sh_[yy] = np.roll(arr[yy], dx, axis=0)
k_ = np.clip(lm * 1.6, 0, 1)[..., None]
out = Image.fromarray((arr * (1 - k_) + sh_ * k_).astype(np.uint8))

# ---- embers rising, ash falling ----
em = Image.new('RGB', (WS, HS)); ed = ImageDraw.Draw(em); rr = random.Random(77)
for _ in range(int(500 * WS / 2200)):
    x, y = rr.uniform(0, WS), rr.uniform(0, HS); L = rr.uniform(2, 9) * S
    c = mix((255, 80, 20), (255, 200, 120), rr.random())
    ed.line([(x, y), (x + rr.uniform(-2, 2) * S, y - L)], fill=dim(c, rr.uniform(0.4, 1)), width=max(1, S))
out = ImageChops.add(out, ImageChops.add(em, em.filter(ImageFilter.GaussianBlur(3 * S))))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: forged hot metal ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['forgedTitle']('HELLFORGE', 'BlackHanSans-Regular.ttf', 150, 110)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_HF.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'HF')
