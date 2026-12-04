# MAESTRO's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the conductor seen from behind on the podium, baton raised, the orchestra fanned out in arcs
# of music stands and bows before him, the hall's lights rising), now built in depth (neon3d.py): the orchestra on
# curved risers stepping up away from us, a music stand at every place and the instruments as the players (bows in the
# front arcs, cellos, woodwinds, brass bells, kettle drums, double basses, a harp), the hall's organ pipes on the back
# wall with its lights fanning up behind, and the conductor on the podium as one smooth silhouette. Our own design.
#
#   python3 -I tools/expansion_art/maestro3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -7.6, 3.7), (0.0, 3.8, 1.1)            # metres; behind the podium, a little above
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1180, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 720, 2330, 330, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (40, 8, 18), (y / HS) ** 1.5))
R = random.Random(84)

# ---- the hall: lights fanning up behind the organ, the organ's pipes on the back wall ----
BW = 11.5
fan = P((0, BW, 2.0))
for k in range(13):
    a = math.pi * (1.08 + 0.84 * k / 12)
    hd.line([fan, (fan[0] + 1600 * S * math.cos(a), fan[1] + 1600 * S * math.sin(a))], fill=dim(hue(k / 12), 0.35), width=12 * S)
for i in range(-14, 15):                                    # the pipes, tallest in the middle and at the towers
    x = i * 0.55; hgt = 2.2 + 2.0 * math.exp(-(x / 3.2) ** 2) + 1.1 * math.exp(-((abs(x) - 6.0) / 0.9) ** 2)
    v.cyl(0, (x, BW, 1.2), (x, BW, 1.2 + hgt), 0.2, n=10, fill=(12, 2, 8))
    v.face(0, [(x - 0.2, BW, 1.2 + hgt), (x + 0.2, BW, 1.2 + hgt), (x, BW, 1.2 + hgt + 0.35)], (0, -1, 0), fill=(14, 3, 9))   # its pointed top
v.box(0, -8.2, 8.2, BW + 0.1, BW + 0.6, 0.0, 1.2, fill=(12, 2, 8))                        # the organ's case under the pipes
v.render_faces(); ad, gd = v.ad, v.gd
for i in range(-14, 15):
    x = i * 0.55; q = P((x, BW - 0.21, 1.9)); r_ = v.px(0.07, (x, BW, 1.9))
    ad.ellipse([q[0] - r_, q[1] - r_ * 0.6, q[0] + r_, q[1] + r_ * 0.6], fill=dim(hue((i + 14) / 28), 0.6))   # each pipe's mouth

# a choir in its gallery in front of the organ: two rows of singers in silhouette behind a lit rail
GY = BW - 0.9
v.box(0, -6.5, 6.5, GY, BW, 1.2, 2.05, fill=(12, 2, 8))
v.render_faces(); ad, gd = v.ad, v.gd
rch = random.Random(6)
for row, (yy, zz) in enumerate(((GY + 0.6, 2.75), (GY + 0.2, 2.45))):   # the back row first
    for k in range(15 - row):
        x = -6.2 + 12.4 * (k + 0.5 * row + 0.25) / (15 - row); c3 = np.array((x, yy, zz))
        q = P(c3); hr_ = v.px(0.26, c3)
        sh_ = [(q[0] - hr_ * 2.1, q[1] + hr_ * 3.2), (q[0] - hr_ * 1.6, q[1] + hr_ * 1.2), (q[0] + hr_ * 1.6, q[1] + hr_ * 1.2), (q[0] + hr_ * 2.1, q[1] + hr_ * 3.2)]
        ad.polygon(sh_, fill=(12, 2, 7)); gd.polygon(sh_, fill=(0, 0, 0))
        ad.ellipse([q[0] - hr_, q[1] - hr_ * 1.15, q[0] + hr_, q[1] + hr_ * 1.0], fill=(14, 3, 8)); gd.ellipse([q[0] - hr_, q[1] - hr_ * 1.15, q[0] + hr_, q[1] + hr_ * 1.0], fill=(0, 0, 0))
        ad.ellipse([q[0] - hr_, q[1] - hr_ * 1.15, q[0] + hr_, q[1] + hr_ * 1.0], outline=dim(hue((x + 6.2) / 12.4), 0.85), width=max(1, int(1.4 * S)))
        v.tube(sh_[:4], dim(hue((x + 6.2) / 12.4), 0.6), 1.0, 4)
        if rch.random() < 0.5:                             # a few open mouths, singing
            ad.ellipse([q[0] - hr_ * 0.2, q[1] + hr_ * 0.2, q[0] + hr_ * 0.2, q[1] + hr_ * 0.5], fill=dim(ORANGE, 0.4))
v.line3d((-6.5, GY - 0.01, 2.05), (6.5, GY - 0.01, 2.05), mix(PINK, WHITE, 0.2), 1.6, 7, steps=20)
v.line3d((-6.5, GY - 0.01, 2.4), (6.5, GY - 0.01, 2.4), dim(ORANGE, 0.75), 1.2, 5, steps=20)   # the gallery's rail
for k in range(14): xx = -6.5 + 13 * k / 13; v.line3d((xx, GY - 0.01, 2.05), (xx, GY - 0.01, 2.4), dim(ORANGE, 0.45), 0.8, 3, steps=2)

# theatre boxes along the side walls, gold-edged, a figure or two watching
for sx in (-1, 1):
    for j in range(3):
        yb = 4.0 + 2.2 * j
        for lvl, zb in enumerate((2.2, 3.4)):
            x0 = sx * 6.6; x1 = sx * 7.4
            v.box(1, min(x0, x1), max(x0, x1), yb, yb + 1.7, zb, zb + 0.55, fill=(16, 3, 10))
v.render_faces(); ad, gd = v.ad, v.gd
rbx = random.Random(9)
for sx in (-1, 1):
    for j in range(3):
        yb = 4.0 + 2.2 * j
        for zb in (2.2, 3.4):
            xf = sx * 6.6
            v.line3d((xf, yb, zb + 0.55), (xf, yb + 1.7, zb + 0.55), mix(ORANGE, WHITE, 0.35), 1.6, 7, steps=6)   # its gilded rail
            v.line3d((xf, yb, zb), (xf, yb + 1.7, zb), dim(ORANGE, 0.6), 1.0, 4, steps=6)
            for k in range(1, 4): yy = yb + 1.7 * k / 4; v.line3d((xf, yy, zb), (xf, yy, zb + 0.55), dim(ORANGE, 0.4), 0.8, 3, steps=2)
            if rbx.random() < 0.6:                         # someone watching over the rail
                c3 = np.array((sx * 6.9, yb + rbx.uniform(0.4, 1.3), zb + 0.78)); q = P(c3); hr_ = v.px(0.12, c3)
                ad.ellipse([q[0] - hr_, q[1] - hr_ * 1.15, q[0] + hr_, q[1] + hr_], fill=(14, 3, 8))
                ad.arc([q[0] - hr_, q[1] - hr_ * 1.15, q[0] + hr_, q[1] + hr_], 200, 340, fill=dim(PINK, 0.6), width=max(1, int(S)))

# ---- the stage floor ----
for xg in np.arange(-12.0, 12.01, 0.75):
    v.line3d((xg, -4.0, 0), (xg, BW, 0), dim(GRIDC, 0.45), 1.0, 3, steps=20, dimGlow=0.35)
for yg in np.arange(-4.0, BW, 0.75):
    v.line3d((-12.0, yg, 0), (12.0, yg, 0), dim(GRIDC, 0.4), 1.0, 2, steps=20, dimGlow=0.3)

# ---- the risers: arcs round the podium, stepping up towards the back ----
A0, A1 = math.radians(14), math.radians(166)
RADII = [2.4 + 1.3 * i for i in range(6)]
HT = [0.0, 0.0, 0.3, 0.6, 0.9, 1.2]
def arcPts(r, z, n=40): return [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(A0, A1, n)]
for i in range(2, 5):                                      # far to near: each tier's riser, its top and its front
    r0, r1, z = RADII[i], RADII[i + 1], HT[i]
    inner, outer = arcPts(r0, z), arcPts(r1, z)
    for a in range(len(inner) - 1):
        v.face(1, [inner[a], inner[a + 1], outer[a + 1]], (0, 0, 1), seams=False, fill=(16, 3, 10))
        v.face(1, [inner[a], outer[a + 1], outer[a]], (0, 0, 1), seams=False, fill=(16, 3, 10))
        fl0, fl1 = (inner[a][0], inner[a][1], HT[i - 1]), (inner[a + 1][0], inner[a + 1][1], HT[i - 1])
        nn = (-(inner[a][0] + inner[a + 1][0]), -(inner[a][1] + inner[a + 1][1]), 0)
        v.face(1, [fl0, fl1, inner[a + 1]], nn, seams=False, fill=(12, 2, 8)); v.face(1, [fl0, inner[a + 1], inner[a]], nn, seams=False, fill=(12, 2, 8))
v.render_faces(); ad, gd = v.ad, v.gd
for i in range(2, 6):
    v.tube([P(p) for p in arcPts(RADII[i], HT[i])], dim(hue((i - 2) / 3), 0.75), 1.4, 6)   # the risers' lit edges
    if i < 5: v.tube([P(p) for p in arcPts(RADII[i], HT[i - 1])], dim(hue((i - 2) / 3), 0.4), 1.0, 4)

# ---- the orchestra: a stand at every place, the instruments as the players ----
def stand(x, y, z, face):                                  # a music stand facing the podium: pole, tilted desk with a lit edge
    ux, uy = -face[0], -face[1]; sx, sy = -uy, ux
    v.line3d((x, y, z), (x, y, z + 1.0), dim(ORANGE, 0.45), 0.8, 3, steps=3)
    dc = np.array((x - ux * 0.05, y - uy * 0.05, z + 1.08))
    q = [dc + (sx * 0.24, sy * 0.24, -0.12), dc + (-sx * 0.24, -sy * 0.24, -0.12), dc + (-sx * 0.24 + ux * 0.1, -sy * 0.24 + uy * 0.1, 0.16), dc + (sx * 0.24 + ux * 0.1, sy * 0.24 + uy * 0.1, 0.16)]
    pq = [P(p) for p in q]
    ad.polygon(pq, fill=(18, 4, 11)); v.tube(pq + [pq[0]], dim(ORANGE, 0.75), 1.0, 4)
    gd.polygon(pq, fill=(40, 16, 10))                      # a stand light on the music
def bow(x, y, z, col):
    v.line3d((x - 0.3, y - 0.2, z + 0.85), (x + 0.32, y + 0.1, z + 1.2), col, 1.0, 4, steps=3)
def cello(x, y, z, col, big=1.0):                          # a cello or a bass: its body upright, the neck up, a bow across
    c = np.array((x, y, z + 0.38 * big)); ring = [P(c + (0.2 * big * math.cos(a), 0, 0.3 * big * math.sin(a) * (1.0 if math.sin(a) < 0 else 0.85))) for a in np.linspace(0, 2 * math.pi, 30)]
    ad.polygon(ring, fill=(16, 3, 10)); v.tube(ring, col, 1.2, 5)
    v.line3d(c + (0, 0, 0.28 * big), c + (0, 0, 0.95 * big), col, 1.0, 4, steps=3)
    v.line3d(c + (-0.32 * big, 0, 0.0), c + (0.3 * big, 0, 0.1), dim(col, 0.7), 0.8, 3, steps=3)
def bell(x, y, z, col):                                    # a horn's bell turned up, lit at its rim
    c = np.array((x, y, z + 1.05))
    v.tube([P(c + (0.13 * math.cos(a), 0.13 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 24)], mix(col, WHITE, 0.3), 1.2, 6)
    v.line3d(c, c + (0, 0, -0.45), dim(col, 0.6), 1.0, 3, steps=3)
def clarinet(x, y, z, col):
    v.line3d((x, y, z + 0.55), (x + 0.08, y - 0.12, z + 1.05), col, 1.0, 4, steps=3)
seatsOf = [7, 10, 13, 15, 0]
for i in range(4, -1, -1):                                 # back rows first
    r = (RADII[i] + RADII[i + 1]) / 2; z = HT[i] if i >= 2 else 0.0; n = seatsOf[i]
    if n == 0: continue
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n
        if abs(a - math.pi / 2) < 0.06: continue          # the aisle down the middle
        x, y = r * math.cos(a), r * math.sin(a); col = hue(k / max(1, n - 1))
        stand(x * 0.93, y * 0.93, z, (math.cos(a), math.sin(a)))
        if i == 0: bow(x, y, z, dim(PINK, 0.85))
        elif i == 1: (cello(x, y, z, dim(col, 0.85)) if k >= n // 2 else bow(x, y, z, dim(PINK, 0.8)))
        elif i == 2: clarinet(x, y, z, dim(col, 0.85))
        elif i == 3: bell(x, y, z, col)
r5 = (RADII[5] + 0.7); z5 = HT[5]
for k, a in enumerate((math.radians(80), math.radians(90), math.radians(100))):   # the kettle drums at the back
    c = np.array((r5 * math.cos(a), r5 * math.sin(a), z5))
    v.cyl(3, c, c + (0, 0, 0.75), 0.42, n=18, fill=(14, 3, 9))
for a in (math.radians(25), math.radians(33), math.radians(41)):                   # the double basses at the back right
    c = (r5 * math.cos(a), r5 * math.sin(a), z5)
v.render_faces(); ad, gd = v.ad, v.gd
for a in (math.radians(80), math.radians(90), math.radians(100)):
    c = np.array((r5 * math.cos(a), r5 * math.sin(a), z5 + 0.75))
    v.tube([P(c + (0.42 * math.cos(t), 0.42 * math.sin(t), 0)) for t in np.linspace(0, 2 * math.pi, 40)], mix(ORANGE, WHITE, 0.35), 1.6, 8)
for a in (math.radians(25), math.radians(33), math.radians(41)):
    cello(r5 * math.cos(a), r5 * math.sin(a), z5, dim(RED, 0.9), big=1.7)
hb = np.array((RADII[4] * math.cos(math.radians(152)), RADII[4] * math.sin(math.radians(152)), HT[4]))   # the harp at the left
harp = [hb, hb + (0.0, 0, 1.9), hb + (0.55, 0, 1.7), hb + (0.75, 0, 1.25), hb + (0.25, 0, 0.15)]
v.tube([P(p) for p in harp] + [P(hb)], mix(ORANGE, WHITE, 0.25), 1.6, 7)
for k in range(1, 9):                                      # its strings
    t = k / 9; v.line3d(hb + (0.05, 0, 0.15 + 1.6 * t), hb + (0.05 + 0.65 * t ** 0.7, 0, 1.75 - 0.3 * t), dim(PINK, 0.6), 0.6, 2, steps=2)

# sound rising off the orchestra: wide rings of light lifting into the hall
for k, zr in enumerate((2.9, 3.6, 4.3)):
    rr = 4.2 + 1.2 * k
    pts = [P((rr * math.cos(a), 3.4 + rr * 0.55 * math.sin(a), zr)) for a in np.linspace(0, 2 * math.pi, 120)]
    pts = [q for q in pts if q[1] > (330 if MODE == 'tall' else 40) * S]
    if len(pts) > 2: v.tube(pts, dim(mix(PINK, WHITE, 0.3), 0.6 - 0.12 * k), 1.0, 10, dimGlow=0.6)
# loose pages of music fluttering up over the orchestra
rp = random.Random(44)
for k in range(11):
    c3 = np.array((rp.uniform(-4.5, 4.5), rp.uniform(2.0, 7.5), rp.uniform(2.2, 4.4)))
    a1, a2 = rp.uniform(0, math.pi), rp.uniform(-0.8, 0.8)
    e1 = np.array((math.cos(a1), math.sin(a1), 0.2 * a2)); e2 = np.array((-math.sin(a1) * 0.5, math.cos(a1) * 0.5, 0.85))
    e1, e2 = e1 / np.linalg.norm(e1) * 0.22, e2 / np.linalg.norm(e2) * 0.3
    q = [P(c3 - e1 - e2), P(c3 + e1 - e2), P(c3 + e1 + e2), P(c3 - e1 + e2)]
    if min(p_[1] for p_ in q) < (320 if MODE == 'tall' else 30) * S: continue      # none over the title
    ad.polygon(q, fill=(70, 30, 34)); gd.polygon(q, fill=(60, 24, 22)); v.tube(q + [q[0]], mix(PINK, WHITE, 0.45), 1.0, 4)
    for st in range(5):                                    # its staff lines
        t_ = 0.25 + st * 0.12
        a_, b_ = c3 - e1 * 0.8 + e2 * (1 - 2 * t_), c3 + e1 * 0.8 + e2 * (1 - 2 * t_)
        ad.line([P(a_), P(b_)], fill=dim(ORANGE, 0.7), width=max(1, int(S)))

# ---- the podium and the conductor ----
SP = np.array((0.0, -0.3, 9.0)); tq_ = P(SP)                # a spotlight picking out the podium
poolC = [P((1.5 * math.cos(a), -0.3 + 1.2 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 50)]
hd.polygon(poolC, fill=(140, 60, 50))
xsC = [q[0] for q in poolC]; lC, rC = poolC[int(np.argmin(xsC))], poolC[int(np.argmax(xsC))]
bm = Image.new('L', (WS, HS)); ImageDraw.Draw(bm).polygon([(tq_[0] - 20 * S, tq_[1]), (tq_[0] + 20 * S, tq_[1]), rC, lC], fill=255)
bmA = np.asarray(bm.filter(ImageFilter.GaussianBlur(12 * S)), np.float32) / 255 * 0.2
v.art = Image.fromarray(np.clip(np.asarray(v.art, np.float32) + bmA[..., None] * np.array((255, 160, 140), np.float32), 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.box(4, -0.7, 0.7, -0.9, 0.3, 0.0, 0.35, fill=(14, 3, 9))
v.render_faces(); ad, gd = v.ad, v.gd
v.line3d((-0.7, -0.9, 0.35), (0.7, -0.9, 0.35), mix(ORANGE, WHITE, 0.2), 2.0, 9, steps=6)
v.line3d((-0.7, 0.25, 0.35), (-0.7, 0.25, 1.35), dim(ORANGE, 0.6), 1.0, 4, steps=3); v.line3d((0.7, 0.25, 0.35), (0.7, 0.25, 1.35), dim(ORANGE, 0.6), 1.0, 4, steps=3)
v.line3d((-0.7, 0.25, 1.35), (0.7, 0.25, 1.35), dim(ORANGE, 0.7), 1.2, 5, steps=6)        # its rail
FOOT = np.array((0.0, -0.35, 0.35)); fq = P(FOOT); m_ = v.px(1.0, FOOT)
FIG = [(-0.2, 0.0), (-0.24, -0.45), (-0.27, -0.95), (-0.24, -1.3), (-0.36, -1.38), (-0.55, -1.6), (-0.7, -1.95), (-0.62, -1.99), (-0.46, -1.68),
       (-0.24, -1.48), (-0.08, -1.5), (-0.1, -1.62), (-0.07, -1.74), (0.0, -1.78), (0.07, -1.74), (0.1, -1.62), (0.08, -1.5), (0.24, -1.48),
       (0.45, -1.72), (0.6, -2.08), (0.68, -2.05), (0.55, -1.62), (0.36, -1.38), (0.24, -1.3), (0.27, -0.95), (0.25, -0.45), (0.2, 0.0),
       (0.06, 0.0), (0.0, -0.75), (-0.06, 0.0)]
def sm(pts, n=5):
    out_ = []; L = len(pts)
    for a in range(L):
        p0, p1, p2, p3 = (np.array(pts[(a + d) % L]) for d in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out_.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out_
fig = [(fq[0] + m_ * x, fq[1] + m_ * y) for x, y in sm(FIG)]
ad.polygon(fig, fill=(14, 3, 8)); gd.polygon(fig, fill=(0, 0, 0))
v.tube(fig + [fig[0]], mix(PINK, WHITE, 0.35), 1.6, 7)
v.tube([(fq[0] + m_ * x, fq[1] + m_ * y) for x, y in ((-0.12, -0.02), (-0.16, 0.08), (-0.2, 0.18))], dim(ORANGE, 0.6), 1.2, 5)   # the tails of the coat
v.tube([(fq[0] + m_ * x, fq[1] + m_ * y) for x, y in ((0.12, -0.02), (0.16, 0.08), (0.2, 0.18))], dim(ORANGE, 0.6), 1.2, 5)
bt0, bt1 = (fq[0] + m_ * 0.64, fq[1] - m_ * 2.06), (fq[0] + m_ * 0.98, fq[1] - m_ * 2.5)      # the baton
trail = []                                                 # the baton's sweep: an arc of light behind its tip, fading
for t in np.linspace(0, 1, 30):
    a = math.radians(-70 + 85 * t); rr_ = m_ * 0.8
    trail.append((bt0[0] + rr_ * math.cos(a) * 1.0, bt0[1] - rr_ * math.sin(a) * 0.9 - m_ * 0.08))
for k in range(len(trail) - 1):
    f_ = (k + 1) / len(trail)
    gd.line([trail[k], trail[k + 1]], fill=dim(mix(ORANGE, WHITE, 0.4), f_), width=int((4 + 12 * f_) * S))
    ad.line([trail[k], trail[k + 1]], fill=dim(mix(ORANGE, WHITE, 0.7), f_), width=max(1, int(3 * f_ * S)))
v.tube([bt0, bt1], (255, 236, 228), 2.0, 10)
gd.ellipse([bt1[0] - 8 * S, bt1[1] - 8 * S, bt1[0] + 8 * S, bt1[1] + 8 * S], fill=WHITE)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('MAESTRO', 'CinzelDecorative-Bold.ttf', 128, 100, 'carved', spacing=12)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_MA.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'MA')
