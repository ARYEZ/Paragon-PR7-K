# RONIN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (feudal Japan at sunset: a castle keep on its stone base against a vast red sun, cranes
# across it, a mountain behind, a village of tiled roofs and lanterns, a torii gate standing in the bay among
# woodblock waves, a foreign ship, a cherry branch, a stone lantern, a windswept pine and plain banners on the hill),
# now built in depth (neon3d.py), seen from the hill over the bay. Nothing from any one film or series.
#
#   python3 -I tools/expansion_art/ronin3d.py <fonts folder> <out folder> [tall|wide]
#   python3 -I tools/expansion_art/steeltitans3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (2.0, -30.0, 15.0), (2.0, 100.0, 15.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 640, 550, 730)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
r = random.Random(104)
for y in range(HS):                                                    # sunset: deep red at the horizon, black above
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((160, 34, 30), (12, 1, 6), t ** 0.55) if y < hz else (12, 2, 6))
sq = P((-40, 3000, 900)); sr = v.px(620, (0, 3000, 0))                 # the vast sun, thin clouds across it
hd.ellipse([sq[0] - sr * 1.8, sq[1] - sr * 1.8, sq[0] + sr * 1.8, sq[1] + sr * 1.8], fill=(140, 30, 20))
ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(225, 48, 38)); gd.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(70, 8, 6))
for k in range(4):
    y = sq[1] - sr * 0.1 + k * sr * 0.24; ad.line([(sq[0] - sr * 1.3, y), (sq[0] + sr * 1.3, y + sr * 0.04)], fill=mix((40, 6, 12), (160, 34, 30), 0.25 + 0.15 * k), width=int(sr * 0.05))
for bx, by, s_ in ((0.25, -0.55, 1.9), (0.5, -0.38, 1.6), (0.05, -0.28, 1.4), (0.68, -0.12, 1.2), (-0.12, -0.02, 1.0)):   # cranes across the sun
    c0 = (sq[0] + bx * sr, sq[1] + by * sr); k_ = s_ * sr / 260
    Q = lambda pts: [(c0[0] + x * k_, c0[1] + y * k_) for x, y in pts]
    ad.polygon(Q([(-46, -18), (-10, 0), (0, -4), (10, 0), (46, -22), (14, 6), (0, 8), (-14, 6)]), fill=(10, 1, 4))
    ad.line(Q([(0, 0), (-30, 10), (-44, 8)]), fill=(10, 1, 4), width=max(2, int(3 * k_))); ad.line(Q([(0, 4), (34, 12)]), fill=(10, 1, 4), width=max(1, int(2 * k_)))
    gd.point(Q([(-44, 8)])[0], fill=RED)

# ---- the mountain far behind, a wire ridge and its snow ----
peak = [(-420, 900, 0), (-200, 900, 150), (-60, 900, 330), (-20, 900, 345), (30, 900, 332), (200, 900, 160), (420, 900, 0)]
ridge = [P(p) for p in peak]
ad.polygon(ridge, fill=(38, 6, 12)); gd.polygon(ridge, fill=(0, 0, 0)); v.tube(ridge, dim(PINK, 0.55), 1.2, 5)
for x0, z0, x1, z1 in ((-90, 280, -50, 310), (-50, 310, -20, 290), (-20, 290, 10, 312), (10, 312, 50, 284)):
    v.line3d((x0, 899, z0), (x1, 899, z1), dim(WHITE, 0.6), 1, 4, steps=4)
mist = Image.new('L', (WS, HS)); md = ImageDraw.Draw(mist)              # a band of cloud round the mountain's middle
for k in range(5):
    zc = 150 + k * 22; a0 = P((-300 + k * 30, 880, zc)); a1 = P((300 - k * 40, 880, zc + 30))
    md.ellipse([min(a0[0], a1[0]), a1[1], max(a0[0], a1[0]), a0[1] + (a0[1] - a1[1])], fill=60 - k * 6)
mist = mist.filter(ImageFilter.GaussianBlur(14 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [mist.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.45, 0.5)]))
v.ad = ImageDraw.Draw(v.art)
for k in range(3):                                                     # its edges, drawn as woodblock cloud lines
    zc = 170 + k * 28; xs = np.linspace(-220 + k * 40, 200 - k * 50, 40)
    v.tube([P((x, 878, zc + 6 * math.sin(x / 18 + k))) for x in xs], dim(PINK, 0.45), 1, 4, 0.5)
ad, gd = v.ad, v.gd

LANDX = -31.0                                                          # the village's shore: land left of here
SHORE = 62.0                                                           # the shore runs out to here; the bay lies behind the village too
# ---- the bay: still water, the sun's road across it, ripples; the shore on the left ----
for k in range(160):
    y_ = -25 + k ** 1.5 * 1.2
    if y_ > 1500: break
    c = dim(mix(PINK, ORANGE, 0.5), 0.18 + 0.1 * (k % 3 == 0)); v.line3d((LANDX if y_ < SHORE else -600, y_, 0), (600, y_, 0), c, 0.8, 2, steps=4, dimGlow=0.3)
for k in range(70):                                                    # the sun's road on the water
    y_ = 14 + k ** 1.6 * 2.2
    if y_ > 1400: break
    w_ = 2 + y_ * 0.04 * r.uniform(0.5, 1.2); x_ = y_ * -0.013 + r.uniform(-1, 1) * y_ * 0.01
    v.line3d((x_ - w_, y_, 0.01), (x_ + w_, y_, 0.01), dim(mix(RED, ORANGE, r.random() * 0.5), 0.8), 1.2, 5, steps=3, dimGlow=0.6)
shore = [P((-600, 1500, 0)), P((-10, 1500, 0)), P((-10, 20, 0)), P((-600, 20, 0))]
for k in range(-40, -6):                                               # the shore's ground grid
    v.line3d((k * 6, -25, 0.02), (k * 6, SHORE, 0.02), dim(GRIDC, 0.35), 1, 3, steps=12, dimGlow=0.35)
z_ = -25.0
while z_ < SHORE: v.line3d((-600, z_, 0.02), (LANDX, z_, 0.02), dim(GRIDC, 0.35), 1, 3, steps=6, dimGlow=0.35); z_ += 4 * (1 + max(0, z_) / 60)
TORII, WAVES = False, False                                            # the torii in the bay and the woodblock waves (the owner took them out)
if WAVES:
    for k in range(9):                                                     # woodblock waves curling in the bay
        wx, wy = 2 + k * 5 + (k % 2) * 2, 22 + (k % 3) * 5
        pts = [(wx - 3, wy, 0.1), (wx - 1, wy, 0.9), (wx + 1, wy, 1.2)] + [(wx + 1.6 + 1.1 * math.cos(t), wy, 0.6 + 1.1 * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi * 1.1, 12)]
        v.tube([P(p) for p in pts], dim(PINK, 0.7), 1, 4)
        for j in range(3): gd.point(P((wx + 0.4 + j * 0.6, wy, 1.4 + j * 0.2)), fill=WHITE)
ad, gd = v.ad, v.gd

# ---- the castle keep on its stone base ----
def roofTier(group, cx, cy, w, d, z, rise, over):                      # a flared roof: four sloping faces from the eaves up
    e = [(cx - w - over, cy - d - over, z), (cx + w + over, cy - d - over, z), (cx + w + over, cy + d + over, z), (cx - w - over, cy + d + over, z)]
    tw, td = w * 0.35, d * 0.35
    t_ = [(cx - tw, cy - td, z + rise), (cx + tw, cy - td, z + rise), (cx + tw, cy + td, z + rise), (cx - tw, cy + td, z + rise)]
    for i, nrm in enumerate(((0, -1, 0.8), (1, 0, 0.8), (0, 1, 0.8), (-1, 0, 0.8))):
        j = (i + 1) % 4; v.face(group, [e[i], e[j], t_[j], t_[i]], nrm)
    v.face(group, t_, (0, 0, 1))
def windows(view, fc, rd, rgd, nc):                                    # lit windows across a tier's front
    pts = fc['pts']; x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); z0, z1 = min(p[2] for p in pts), max(p[2] for p in pts); y_ = pts[0][1] - 0.05
    n_ = max(2, int((x1 - x0) / (2.6 * KS)))
    for k in range(n_):
        xa = x0 + (k + 0.3) * (x1 - x0) / n_; xb = xa + (x1 - x0) / n_ * 0.4
        q = [view.proj((xa, y_, z0 + (z1 - z0) * 0.3)), view.proj((xb, y_, z0 + (z1 - z0) * 0.3)), view.proj((xb, y_, z0 + (z1 - z0) * 0.75)), view.proj((xa, y_, z0 + (z1 - z0) * 0.75))]
        rd.polygon(q, fill=(255, 110, 55, 255)); rgd.polygon(q, fill=(110, 26, 10))
def buildKeep(group, KX, KY, KZ, ks):                                  # the castle keep: a battered stone base, four tiers, flared roofs
    F = lambda x, y, z: (KX + x * ks, KY + y * ks, KZ + z * ks)
    v.face(group, [F(-16, -12, 0), F(16, -12, 0), F(12, -9, 12), F(-12, -9, 12)], (0, -1, 0.3))
    v.face(group, [F(16, -12, 0), F(16, 12, 0), F(12, 9, 12), F(12, -9, 12)], (1, 0, 0.3))
    v.face(group, [F(-16, 12, 0), F(-16, -12, 0), F(-12, -9, 12), F(-12, 9, 12)], (-1, 0, 0.3))
    v.face(group, [F(-12, -9, 12), F(12, -9, 12), F(12, 9, 12), F(-12, 9, 12)], (0, 0, 1))
    z = 12.0
    for tier, (w, d, h) in enumerate(((10, 7.5, 7), (8, 6, 6), (6, 4.5, 5.5), (4.2, 3.2, 5))):
        a_, b_ = F(-w, -d, z), F(w, d, z + h)
        v.box(group, a_[0], b_[0], a_[1], b_[1], a_[2], b_[2]); v.faces[-4]['detail'] = windows
        roofTier(group, KX, KY, w * ks, d * ks, KZ + (z + h) * ks, (2.6 if tier < 3 else 4.5) * ks, (2.4 if tier < 3 else 1.8) * ks)
        z += h + (2.0 if tier < 3 else 0)
    for k in range(5):                                                 # stone courses on the base
        zz = k * 2.4; f_ = zz / 12
        v.line3d(F(-16 + 4 * f_, -12 + 3 * f_ - 0.05, zz), F(16 - 4 * f_, -12 + 3 * f_ - 0.05, zz), (60, 14, 16), 0.8, 1, steps=3, dimGlow=0)
KEEP_ON_HILL = True                                                    # the owner's idea: the keep up on the hill in front, not in the bay
KX, KY, KZ, KS = (15.5, -2.5, 2.7, 0.36) if KEEP_ON_HILL else (-18.0, 76.0, 0.0, 1.0)
if not KEEP_ON_HILL: buildKeep(1, KX, KY, KZ, KS)

# ---- the village below the keep: tiled roofs, lanterns ----
houses = []
for row in range(6):
    for k in range(2):
        hx = -38 - k * 10 - (row % 2) * 4 + r.uniform(-1, 1); hy = 14 + row * 15 + r.uniform(-1, 1); w = r.uniform(3.2, 4.4); d = 2.6
        v.box(1, hx - w, hx + w, hy - d, hy + d, 0, 3)
        roofTier(1, hx, hy, w, d, 3, 2.2, 1.0); houses.append((hx, hy, w, d))

# ---- the torii standing in the bay ----
TX, TY = 10.0, 46.0
if TORII:
    for side in (-1, 1): v.cyl(1, (TX + side * 5, TY, -0.5), (TX + side * 5 * 0.94, TY, 15), 0.55, n=12)
    v.boxAlong(1, (TX - 6.5, TY, 12.4), (TX + 6.5, TY, 12.4), 0.7, 0.8)
    kas = []
    for k in range(17):                                                    # the top beam, its ends sweeping up
        t = k / 16 - 0.5; kas.append((TX + t * 18, TY, 15.4 + 3.2 * (2 * t) ** 4))
    for i in range(16): v.boxAlong(1, kas[i], kas[i + 1], 1.1, 1.0, up=(0, 0, 1))
    v.box(1, TX - 0.4, TX + 0.4, TY - 0.3, TY + 0.3, 12.8, 15.0)

# ---- the foreign ship ----
SX, SY = 36.0, 96.0
hull = [(SX - 16, SY, 3), (SX + 15, SY, 3), (SX + 12, SY, -0.5), (SX - 12, SY, -0.5)]
for dy, nrm in ((-2.5, (0, -1, 0)), (2.5, (0, 1, 0))): v.face(1, [(x, y + dy, z) for x, y, z in hull][::(1 if dy < 0 else -1)], nrm)
v.face(1, [(SX - 16, SY - 2.5, 3), (SX + 15, SY - 2.5, 3), (SX + 15, SY + 2.5, 3), (SX - 16, SY + 2.5, 3)], (0, 0, 1))
v.box(1, SX + 8, SX + 15, SY - 2.5, SY + 2.5, 3, 6)                    # its high stern
sails = []
for mx, mh in ((-8, 20), (1, 24), (9, 17)):
    v.rod(1, (SX + mx, SY, 3), (SX + mx, SY, 3 + mh), 0.25)
    for j in range(2):
        z0 = 3 + mh * (0.95 - j * 0.45); hh = mh * 0.36; sw = 4.2 - j * 0.6
        sails.append([(SX + mx - sw, SY - 0.3, z0), (SX + mx + sw, SY - 0.3, z0), (SX + mx + sw + 0.5, SY - 0.3, z0 - hh), (SX + mx - sw - 0.5, SY - 0.3, z0 - hh)])
for sl in sails: v.face(1, sl, (0, -1, 0), fill=(34, 10, 12))
BR0, BR1, BRY = -32.0, -16.0, 24.0                                       # an arched bridge from the shore out over the water
deck = [(BR0 + (BR1 - BR0) * t, BRY, 0.6 + 2.6 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)]
for i in range(12): v.boxAlong(1, deck[i], deck[i + 1], 2.2, 0.35)
posts = []
for i in range(0, 13, 3):
    for side in (-1.05, 1.05):
        x, y, z = deck[i]; v.rod(1, (x, y + side, z), (x, y + side, z + 1.2), 0.1); posts.append((x, y + side, z + 1.2))
    if i < 12:
        for side in (-1.05, 1.05):
            a, b = deck[i], deck[i + 3]; v.rod(1, (a[0], a[1] + side, a[2] + 1.0), (b[0], b[1] + side, b[2] + 1.0), 0.07)
for x in (BR0 + 3.5, BR1 - 3.5): v.rod(1, (x, BRY, 0), (x, BRY, 0.6 + 2.6 * math.sin(math.pi * (x - BR0) / (BR1 - BR0))), 0.18)
BOATS = ((-4.0, 34.0, 0.5), (2.0, 82.0, -0.4), (24.0, 150.0, 0.3), (-12.0, 140.0, -0.7), (26.0, 24.0, 2.6), (48.0, 46.0, 0.25))
for bx, by, a_ in BOATS:                                               # fishing boats, each with a lantern at its bow
    ca, sa = math.cos(a_), math.sin(a_); L, Wd = 4.6, 1.3
    pts = [(bx + ca * x - sa * y, by + sa * x + ca * y) for x, y in ((-L, 0), (-L * 0.6, Wd), (L * 0.7, Wd), (L, 0), (L * 0.7, -Wd), (-L * 0.6, -Wd))]
    v.face(1, [(x, y, 0.7) for x, y in pts], (0, 0, 1))
    for i in range(6):
        j = (i + 1) % 6; (x0, y0), (x1, y1) = pts[i], pts[j]; n_ = (y1 - y0, -(x1 - x0), 0)
        v.face(1, [(x0, y0, 0), (x1, y1, 0), (x1, y1, 0.7), (x0, y0, 0.7)], n_)
    v.rod(1, (bx + ca * L * 0.8, by + sa * L * 0.8, 0.7), (bx + ca * L * 1.1, by + sa * L * 1.1, 2.0), 0.06)
    v.rod(1, (bx - ca * 0.6, by - sa * 0.6, 0.7), (bx - ca * 0.6, by - sa * 0.6, 6.0), 0.08)   # a mast and a small square sail
    c0 = np.array((bx - ca * 0.6, by - sa * 0.6, 0.0)); u_ = np.array((-sa, ca, 0.0)) * 0.0 + np.array((ca, sa, 0.0)) * 0.0
    sw_ = np.array((-sa, ca, 0.0)) if abs(sa) > 0.95 else np.array((1.0, 0.0, 0.0))
    v.face(1, [c0 + sw_ * -1.6 + (0, 0, 5.6), c0 + sw_ * 1.6 + (0, 0, 5.6), c0 + sw_ * 1.8 + (0, 0, 1.6), c0 + sw_ * -1.8 + (0, 0, 1.6)], (0, -1, 0), fill=(34, 10, 12))
FACES = v.render_faces().filter(ImageFilter.MaxFilter(4 * S + 1)); ad, gd = v.ad, v.gd

for hx, hy, w, d in houses:                                            # lanterns and lit doors in the village
    if r.random() < 0.65:
        q = [P((hx - 0.8, hy - d - 0.05, 0.4)), P((hx + 0.6, hy - d - 0.05, 0.4)), P((hx + 0.6, hy - d - 0.05, 2.0)), P((hx - 0.8, hy - d - 0.05, 2.0))]
        ad.polygon(q, fill=(255, 110, 55)); gd.polygon(q, fill=(110, 26, 10))
    if r.random() < 0.4:
        c3 = (hx + w + 0.6, hy - d - 0.2, 2.3); q = P(c3); rr = v.px(0.55, c3)
        ad.ellipse([q[0] - rr, q[1] - rr * 1.3, q[0] + rr, q[1] + rr * 1.3], fill=(255, 60, 50)); gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=(150, 20, 16))
row0 = sorted([h for h in houses if h[0] > -43], key=lambda h: h[1])
for (ax, ay, aw, adp), (bx, by, bw, bdp) in zip(row0, row0[1:]):       # strings of paper lanterns between the houses
    a3, b3 = np.array((ax + aw + 0.4, ay + adp, 3.3)), np.array((bx + bw + 0.4, by - bdp, 3.3))
    line = [a3 + (b3 - a3) * t - (0, 0, 1.0 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
    v.tube([P(p) for p in line], dim(PINK, 0.4), 0.6, 2, 0.4)
    for p in line[1:-1:2]:
        q = P(p + (0, 0, -0.25)); rr = v.px(0.28, p)
        ad.ellipse([q[0] - rr, q[1] - rr * 1.3, q[0] + rr, q[1] + rr * 1.3], fill=(255, 70, 50)); gd.ellipse([q[0] - rr * 2.2, q[1] - rr * 2.2, q[0] + rr * 2.2, q[1] + rr * 2.2], fill=(150, 24, 16))
for p in posts[::2]:                                                   # lanterns on the bridge
    q = P(p); rr = v.px(0.3, p)
    ad.ellipse([q[0] - rr, q[1] - rr * 1.3, q[0] + rr, q[1] + rr * 1.3], fill=(255, 60, 45)); gd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=(170, 22, 14))
    rq = P((p[0], p[1] - 0.8, -p[2])); gd.line([(rq[0], rq[1] - rr), (rq[0], rq[1] + rr * 3)], fill=(110, 16, 10), width=2 * S)
for bx, by, a_ in BOATS:
    lp = (bx + math.cos(a_) * 5.2, by + math.sin(a_) * 5.2, 2.1); q = P(lp); rr = v.px(0.3, lp)
    ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 120, 70)); gd.ellipse([q[0] - rr * 4, q[1] - rr * 4, q[0] + rr * 4, q[1] + rr * 4], fill=(180, 50, 20))
    rq = P((lp[0], lp[1], -lp[2])); gd.line([(rq[0], rq[1] - rr * 2), (rq[0], rq[1] + rr * 4)], fill=(120, 30, 12), width=2 * S)
for lx in (-9, -1, 7):                                                 # the ship's lanterns
    q = P((SX + lx, SY - 2.6, 1.6)); rr = v.px(0.5, (SX, SY, 0))
    gd.ellipse([q[0] - rr * 2.5, q[1] - rr * 2.5, q[0] + rr * 2.5, q[1] + rr * 2.5], fill=(200, 80, 30)); ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 200, 150))
if TORII:
    for k in range(6):                                                     # the torii's reflection
        y_ = TY - 1 - k * 1.2
        v.line3d((TX - 6 + k * 0.4, y_, 0.02), (TX + 6 - k * 0.4, y_, 0.02), dim((200, 30, 30), 0.55 - 0.08 * k), 2, 4, steps=3)

# ---- the hill in front: a stone lantern, a windswept pine, plain war banners ----
hill = [(4.5, -18, 0), (6.5, -8, 1.8), (9.5, -6, 2.6), (14, -5, 3.1), (19, -2, 2.9), (30, -6, 2.0), (50, -18, 0)]
hq = [P(p) for p in hill] + [P((90, -14, 0))]
ad.polygon(hq + [(WS, HS), (hq[0][0], HS)], fill=(5, 1, 3)); gd.polygon(hq + [(WS, HS), (hq[0][0], HS)], fill=(0, 0, 0)); hd.polygon(hq + [(WS, HS), (hq[0][0], HS)], fill=(0, 0, 0))
v.tube([P(p) for p in hill[1:-1]], dim(RED, 0.7), 1.2, 5)
HILL_THINGS = False                                                    # the stone lantern, pine and banners (the owner took them out)
if HILL_THINGS:
    LX, LY, LZ = 13.5, -4.5, 3.0
    v.box(2, LX - 1.6, LX + 1.6, LY - 1.6, LY + 1.6, LZ, LZ + 0.6)
    v.cyl(2, (LX, LY, LZ + 0.6), (LX, LY, LZ + 3.6), 0.5, n=8)
    v.box(2, LX - 1.2, LX + 1.2, LY - 1.2, LY + 1.2, LZ + 3.6, LZ + 5.8)
    roofTier(2, LX, LY, 1.2, 1.2, LZ + 5.8, 1.4, 0.9)
    PB = [(20.5, -1, 2.8), (20, -1, 6.5), (18.5, -1, 10), (16, -1, 12), (13, -1, 13.1)]   # the windswept pine on the near shore, leaning over the bay
    for i in range(4): v.cyl(2, PB[i], PB[i + 1], 0.7 - i * 0.12, n=8)
    v.cyl(2, PB[2], (21.5, -1, 11), 0.22, n=6)
    for px_, pz_, w in ((12.5, 13.6, 2.4), (15.5, 12.7, 2.0), (18.5, 10.7, 1.7), (21.9, 11.4, 1.4), (10.3, 12.9, 1.4)):
        v.sphere(2, (px_, -1, pz_), 1, n=7, scale=(w, 1.3, 0.45))
    BAN = ((8.3, -6.0, RED), (10.4, -5.4, PINK))
    for bx, by, col in BAN:                                                # plain war banners
        v.rod(2, (bx, by, 1.8), (bx, by, 11), 0.1); v.rod(2, (bx, by, 10.7), (bx + 1.6, by, 10.7), 0.07)
if KEEP_ON_HILL: buildKeep(2, KX, KY, KZ, KS)
v.render_faces(); ad, gd = v.ad, v.gd
if HILL_THINGS:
    for bx, by, col in BAN:
        fl = [P((bx + 0.1, by - 0.1, 10.5)), P((bx + 1.6, by - 0.1, 10.5)), P((bx + 1.5, by - 0.1, 4.0)), P((bx + 0.1, by - 0.1, 4.2))]
        ad.polygon(fl, fill=dim(col, 0.38)); v.tube(fl + [fl[0]], dim(col, 0.9), 1, 6)
        for k in range(3):
            zz = 9.0 - k * 1.8; v.tube([P((bx + 0.25, by - 0.12, zz)), P((bx + 1.45, by - 0.12, zz))], dim(col, 0.75), 1, 3)
    lq = P((LX, LY - 1.25, LZ + 4.7)); lr = v.px(0.8, (LX, LY, LZ))         # the lantern's light
    ad.rectangle([lq[0] - lr, lq[1] - lr, lq[0] + lr, lq[1] + lr], fill=(240, 70, 40)); gd.rectangle([lq[0] - lr * 1.3, lq[1] - lr * 1.3, lq[0] + lr * 1.3, lq[1] + lr * 1.3], fill=(130, 22, 10))
    hd.ellipse([lq[0] - lr * 9, lq[1] - lr * 7, lq[0] + lr * 9, lq[1] + lr * 7], fill=(110, 36, 10))

# ---- the cherry branch and its petals ----
bp = [(-0.03, 0.17), (0.07, 0.2), (0.16, 0.21), (0.24, 0.25), (0.3, 0.26)]
br = [(x * WS, y * HS) for x, y in bp] if MODE == 'tall' else [(WS * 0.97 - x * 1300 * S, (y - 0.12) * HS * 0.8) for x, y in bp]
ad.line(br, fill=(20, 4, 8), width=8 * S); v.tube(br, (60, 10, 20), 2, 3)
for _ in range(90):
    bx, by = r.choice(br); x, y = bx + r.uniform(-40, 60) * S, by + r.uniform(-30, 50) * S
    ad.ellipse([x - 6 * S, y - 5 * S, x + 6 * S, y + 5 * S], fill=dim(PINK, r.uniform(0.55, 1))); gd.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=dim(PINK, 0.55))
x0p = 0 if MODE == 'tall' else 1100 * S
for _ in range(60):
    x, y = r.uniform(x0p, WS), r.uniform(0.2 * HS, 0.9 * HS); a_ = r.uniform(0, math.pi)
    ad.polygon([(x - 4 * S * math.cos(a_), y - 2 * S * math.sin(a_)), (x, y - 2 * S), (x + 4 * S * math.cos(a_), y + 2 * S * math.sin(a_)), (x, y + 2 * S)], fill=dim(PINK, r.uniform(0.5, 0.85)))
rf = random.Random(55)
for _ in range(70):                                                    # fireflies drifting over the hill and the water
    p = (rf.uniform(-14, 6), rf.uniform(-5, 40), rf.uniform(1, 7)); q = P(p); rr = min(2.2 * S, max(1.0, v.px(0.06, p)))
    c = mix(ORANGE, PINK, rf.random() * 0.6)
    ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=mix(c, WHITE, 0.3)); gd.ellipse([q[0] - rr * 4, q[1] - rr * 4, q[0] + rr * 4, q[1] + rr * 4], fill=dim(c, 0.6))
out = v.render(halo=60)
if not KEEP_ON_HILL:
    yw = int(P((KX, KY - 12, 0))[1]); xa, xb = int(P((KX - 17, KY - 12, 0))[0]), int(P((KX + 17, KY - 12, 0))[0])   # the keep reflected in the bay
    top = int(P((KX, KY, 46))[1]); hgt = yw - top
    src = (np.asarray(out.crop((xa, top, xb, yw)), np.float32) * (np.asarray(FACES.crop((xa, top, xb, yw)), np.float32)[..., None] / 255))[::-1]
    o = np.asarray(out, np.float32).copy()
    for i in range(min(hgt, HS - yw)):
        sh_ = int(3 * S * math.sin(i / (2.2 * S)) * (0.4 + i / hgt)); f_ = 0.75 * (1 - i / hgt) ** 1.1
        if i % (3 * S) < S: f_ *= 0.4                                    # the ripples break it into lines
        row = np.roll(src[i], sh_, axis=0)
        o[yw + i, xa:xb] += row * f_
    out = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('RONIN', 'Shojumaru-Regular.ttf', 140, 84, 'carved'); TKW = {'spacing': 18}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_RN.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'RN')
