# SANDSEA's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the desert as approved (a colossal robed figure standing on the horizon before a low sun, broken pillars, dunes
# with lit crests, drifting sand), now built as solid shapes seen by a low camera (neon3d.py): the colossus and the
# ruins in black gloss with neon edges, the dunes rolling away in perspective. Our own design: no film's imagery.
#
#   python3 -I tools/expansion_art/sandsea3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -24.0, 15.0), (0.0, 120.0, 26.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2330, 330, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(28)
CY = 170.0                                                   # where the colossus stands

# ---- the sky: dusk, burning low; two moons ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((5, 1, 3), (120, 26, 14), (y / max(hzS, 1)) ** 2.4))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((40, 10, 6), (8, 2, 2), ((y - hzS) / max(1, HS - hzS)) ** 0.5))
rs = random.Random(91)                                       # stars coming out where the dusk has gone dark
for _ in range(int(420 * WS / 2200)):
    x, y = rs.uniform(0, WS), (rs.random() ** 1.8) * hzS * 0.62
    if math.hypot(x - P((0, 400, 30))[0], y - P((0, 400, 30))[1]) < v.px(190, (0, 400, 30)): continue
    b = rs.uniform(0.25, 1.0) * (1 - y / max(1, hzS * 0.62)) ** 0.6; rad = rs.choice((0.6, 0.6, 0.9, 1.3)) * S
    ad.ellipse([x - rad, y - rad, x + rad, y + rad], fill=mix((5, 1, 3), (255, 205, 190), b))
    if rad > S: gd.ellipse([x - 3 * rad, y - 3 * rad, x + 3 * rad, y + 3 * rad], fill=dim((255, 120, 110), 0.35 * b))
for (mx, mz, mr) in ((-70, 120, 5.5), (-52, 132, 3.0)):
    c = P((mx, 400, mz)); rr_ = v.px(mr, (mx, 400, mz))
    ad.ellipse([c[0] - rr_, c[1] - rr_, c[0] + rr_, c[1] + rr_], fill=(150, 110, 120))
    ad.ellipse([c[0] - rr_ * 0.75 + rr_ * 0.35, c[1] - rr_ * 0.85, c[0] + rr_ * 1.1 + rr_ * 0.35, c[1] + rr_ * 0.85], fill=mix((5, 1, 3), (120, 26, 14), 0.15))
    hd.ellipse([c[0] - 3 * rr_, c[1] - 3 * rr_, c[0] + 3 * rr_, c[1] + 3 * rr_], fill=(40, 20, 30))
# the low sun behind the colossus
sc_ = P((0, 400, 30)); R_ = v.px(95, (0, 400, 30))
sun = Image.new('RGB', (WS, HS)); sd = ImageDraw.Draw(sun)
for k in range(8):
    rk = R_ * (1.9 - 0.11 * k); sd.ellipse([sc_[0] - rk, sc_[1] - rk, sc_[0] + rk, sc_[1] + rk], fill=dim((200, 50, 14), 0.06 + 0.04 * k))
sd.ellipse([sc_[0] - R_, sc_[1] - R_, sc_[0] + R_, sc_[1] + R_], fill=(235, 76, 30))
sd.ellipse([sc_[0] - R_ * 0.8, sc_[1] - R_ * 0.8, sc_[0] + R_ * 0.8, sc_[1] + R_ * 0.8], fill=(250, 92, 40))
sun = sun.filter(ImageFilter.GaussianBlur(1.5 * S))
v.art = ImageChops.add(v.art, sun); v.glow = ImageChops.add(v.glow, sun.point(lambda q: q // 6))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# ---- the dunes: ridges far to near, each a dark slope under a lit crest ----
def crest(y, amp, seed, x0=None, x1=400, n=None):
    if x0 is None: x0 = -400 if MODE == 'tall' else -1600
    if n is None: n = int((x1 - x0) / 5.7)
    rr = random.Random(seed); ph = [rr.uniform(0, 6.3) for _ in range(3)]; fr = [rr.uniform(0.02, 0.04), rr.uniform(0.05, 0.09), rr.uniform(0.13, 0.2)]
    return [(x, y + 4 * math.sin(x * 0.03 + ph[0]), amp * (0.55 + 0.3 * math.sin(x * fr[0] + ph[0]) + 0.12 * math.sin(x * fr[1] + ph[1]) + 0.04 * math.sin(x * fr[2] + ph[2])))
            for x in np.linspace(x0, x1, n)]
DUNES = [(330, 26, 3), (270, 22, 4), (220, 18, 5)]          # behind the colossus
NEAR = [(130, 10, 6), (95, 9, 7), (62, 8, 8), (36, 7, 9), (16, 6, 10), (2, 5.2, 11)]
def drawDune(y, amp, seed):
    pts = crest(y, amp, seed); q = [P(p) for p in pts if v.depth(p) > 1]
    if len(q) < 2: return
    poly = q + [(q[-1][0], HS * 2), (q[0][0], HS * 2)]
    lit = min(1.0, 60 / max(v.depth(pts[len(pts) // 2]), 1))
    for i in range(1, len(pts) - 1):
        if pts[i][2] > pts[i - 1][2] and pts[i][2] >= pts[i + 1][2] and v.depth(pts[i]) > 1: SPRAY.append((P(pts[i]), lit, v.px(1.0, pts[i])))
    ad.polygon(poly, fill=mix((16, 4, 3), (70, 18, 10), lit))
    for x0 in range(0, len(q) - 1):                           # the crest: neon by its place across the picture
        c = v.neon(q[x0][0])
        ad.line([q[x0], q[x0 + 1]], fill=mix(c, WHITE, 0.25), width=max(1, int((1.0 + 1.6 * lit) * S)))
        gd.line([q[x0], q[x0 + 1]], fill=dim(c, 0.4 + 0.5 * lit), width=int((3 + 4 * lit) * S))
    # wind ripples down the near slope
    rr = random.Random(seed + 50)
    for _ in range(int(14 * lit) + 2):
        xx = rr.uniform(-60, 60); pts_ = [(xx + u, y - 2 - rr.uniform(0, 3), 0.2) for u in np.linspace(0, rr.uniform(4, 12), 8)]
        qq = [P(p) for p in pts_ if v.depth(p) > 1]
        if len(qq) > 1: ad.line(qq, fill=mix((40, 10, 6), (110, 30, 14), lit), width=max(1, S))
SPRAY = []                                                    # crest peaks the wind lifts sand from
def sil(pts3, lit, edge=True, width=1.6):
    q = [P(p) for p in pts3]
    ad.polygon(q, fill=mix((10, 2, 2), (60, 16, 9), lit))
    if edge:
        for a, b in zip(q, q[1:] + q[:1]):
            c = v.neon(a[0]); ad.line([a, b], fill=mix(c, WHITE, 0.2), width=max(1, int(width * S))); gd.line([a, b], fill=dim(c, 0.55), width=int(5 * S))
    return q
def rockArch(x, y, span, h, thick, seed, z0=0.0):
    """A wind-carved arch of rock: two leaning legs of stacked, eroded slabs and a thin sagging bridge."""
    rr = random.Random(seed); o = []
    n = 26
    for i in range(n + 1):                                    # the outer edge: up the left leg, over, down the right
        t = i / n; ang = math.pi * (1 - t)
        o.append((x + span * 0.62 * math.cos(ang) + rr.uniform(-0.6, 0.6), y, z0 + h * math.sin(ang) ** 0.55 + rr.uniform(-0.5, 0.5)))
    inner = []
    for i in range(n + 1):
        t = i / n; ang = math.pi * t
        inner.append((x + span * 0.42 * math.cos(ang), y, z0 + (h - thick) * math.sin(ang) ** 0.75))
    sil(o + inner, 0.35)
    for k in range(5):                                         # the strata, wind-cut across it
        zz = z0 + h * (0.15 + 0.16 * k); a = (x - span * 0.62 + k * 0.5, y, zz); b = (x - span * 0.45, y, zz + 0.4)
        a2 = (x + span * 0.45, y, zz + 0.3); b2 = (x + span * 0.62 - k * 0.5, y, zz)
        for p, q_ in ((a, b), (a2, b2)):
            gd.line([P(p), P(q_)], fill=dim(v.neon(P(p)[0]), 0.4), width=2 * S)
def worm(x0, y, segs, seed):
    """Something vast moving under the sand: humps of a ribbed back breaking the surface, the last one rearing."""
    rr = random.Random(seed); x = x0
    for k in reversed(range(segs)):
        L = 15 - k * 0.8; hgt = 4.5 + k * 1.3
        top = [(x - L * u, y - k * 4, 2.5 + hgt * math.sin(math.pi * u)) for u in np.linspace(0, 1, 18)]
        q = sil(top, 0.25)
        for u in np.linspace(0.12, 0.88, 7):                    # its ribs
            p = (x - L * u, y - k * 4, 2.5 + hgt * math.sin(math.pi * u))
            gd.line([P(p), P((p[0], p[1], 2.5))], fill=dim(v.neon(P(p)[0]), 0.45), width=2 * S)
            ad.line([P(p), P((p[0], p[1], 2.5))], fill=dim(v.neon(P(p)[0]), 0.5), width=max(1, S))
        for _ in range(16):                                    # sand pouring off it
            u = rr.uniform(0, 1); p = (x - L * u, y - k * 4, 2.5 + hgt * math.sin(math.pi * u))
            a = P(p); d = rr.uniform(4, 14) * S
            gd.line([a, (a[0] + d * 0.5, a[1] + d)], fill=dim((240, 120, 60), rr.uniform(0.15, 0.4)), width=S)
        x -= (14 - k * 0.8) + 1.5
    # the head, rearing out of the sand, its round mouth towards us, ringed with teeth
    hx, hy = x - 5, y - segs * 4
    neck = [(hx - 6, hy, 2.5), (hx - 8, hy, 20), (hx - 6, hy, 36), (hx - 1, hy, 44), (hx + 6, hy, 42), (hx + 8, hy, 26), (hx + 6.5, hy, 2.5)]
    sil(neck, 0.3)
    m = P((hx + 0.5, hy - 0.5, 36)); mr = v.px(5.0, (hx, hy, 36))
    ad.ellipse([m[0] - mr, m[1] - mr * 0.8, m[0] + mr, m[1] + mr * 0.8], fill=(4, 0, 0), outline=(255, 120, 70), width=max(1, S))
    gd.ellipse([m[0] - 1.6 * mr, m[1] - 1.3 * mr, m[0] + 1.6 * mr, m[1] + 1.3 * mr], outline=(200, 40, 10), width=4 * S)
    for k in range(18):
        a = 2 * math.pi * k / 18; p0 = (m[0] + mr * math.cos(a), m[1] + 0.8 * mr * math.sin(a))
        ad.line([p0, (m[0] + 0.62 * mr * math.cos(a + 0.12), m[1] + 0.5 * mr * math.sin(a + 0.12))], fill=(255, 150, 100), width=max(1, S))
    for _ in range(40):                                        # the burst of sand where it broke out
        a = rr.uniform(0.15 * math.pi, 0.85 * math.pi); d = rr.uniform(6, 30) * S; b0 = P((hx, hy, 3))
        gd.line([b0, (b0[0] + d * math.cos(a) * 1.6, b0[1] - d * math.sin(a))], fill=dim((240, 110, 50), rr.uniform(0.15, 0.4)), width=S)
rockArch(-205 if MODE == 'tall' else -470, 345, 48 if MODE == 'tall' else 60, 56 if MODE == 'tall' else 64, 11, 3, 6)  # wind-carved arches on the horizon
rockArch(205 if MODE == 'tall' else -345, 355, 34, 40, 8, 5, 6)
drawDune(*DUNES[0])
drawDune(*DUNES[1])
drawDune(*DUNES[2])
worm(150 if MODE == 'tall' else -80, 205, 4, 8)                  # something vast under the sand

# ---- the colossus: a robed giant, hooded, hands folded, standing in the sand ----
def frustumY(group, cx, cy, z0, z1, w0, w1, d0, d1):
    B = [(cx - w0, cy - d0, z0), (cx + w0, cy - d0, z0), (cx + w0, cy + d0, z0), (cx - w0, cy + d0, z0)]
    T = [(cx - w1, cy - d1, z1), (cx + w1, cy - d1, z1), (cx + w1, cy + d1, z1), (cx - w1, cy + d1, z1)]
    h = z1 - z0
    for i in range(4):
        j = (i + 1) % 4; n = [(0, -h, d0 - d1), (h, 0, w0 - w1), (0, h, d0 - d1), (-h, 0, w0 - w1)][i]
        v.face(group, [B[i], B[j], T[j], T[i]], n, detail=folds if i == 0 else None)
    v.face(group, T, (0, 0, 1))
def folds(view, fc, rd, rgd, nc):                            # the robe's folds, carved down its front
    p0, p1, p2, p3 = fc['pts']
    for u in (0.2, 0.34, 0.5, 0.66, 0.8):
        a = view.proj(p0 + (p1 - p0) * u); b = view.proj(p3 + (p2 - p3) * (0.5 + (u - 0.5) * 0.7))
        rd.line([a, b], fill=dim(nc, 0.55) + (255,), width=max(1, S)); rgd.line([a, b], fill=dim(nc, 0.25), width=3 * S)
def camel(x, y, z, h, led):
    """A pack beast and its walker in silhouette, rimmed by the sun: h its height."""
    b = P((x, y, z)); u = v.px(h, (x, y, z))
    shape = [(-0.52, -0.52), (-0.48, -0.66), (-0.3, -0.84), (-0.08, -0.96), (0.12, -0.9), (0.3, -0.72), (0.42, -0.68),
             (0.52, -0.78), (0.6, -0.95), (0.68, -1.08), (0.8, -1.12), (0.9, -1.07), (0.88, -1.0), (0.76, -0.99), (0.7, -0.88),
             (0.62, -0.66), (0.5, -0.5), (0.3, -0.46), (-0.1, -0.44), (-0.4, -0.46)]
    body = [(b[0] + px_ * u, b[1] + py_ * u) for px_, py_ in shape]
    legs = [(-0.38, -0.08), (-0.26, 0.05), (0.3, -0.05), (0.42, 0.07)]
    for lx, sw in legs:
        ad.line([(b[0] + lx * u, b[1] - 0.48 * u), (b[0] + (lx + sw) * u, b[1])], fill=(5, 1, 1), width=max(2, int(0.045 * u)))
    ad.polygon(body, fill=(5, 1, 1)); gd.line(body + body[:1], fill=dim(v.neon(b[0]), 0.65), width=2 * S)
    ad.line(body + body[:1], fill=dim(mix(v.neon(b[0]), WHITE, 0.3), 0.8), width=max(1, S // 2))
    if led:                                                   # the walker leading it, a staff in hand
        wx = b[0] + 1.05 * u
        man = [(wx - 0.12 * u, b[1]), (wx - 0.07 * u, b[1] - 0.6 * u), (wx, b[1] - 0.8 * u), (wx + 0.07 * u, b[1] - 0.6 * u), (wx + 0.12 * u, b[1])]
        ad.polygon(man, fill=(5, 1, 1)); gd.line(man, fill=dim(v.neon(wx), 0.6), width=2 * S)
        ad.line([(wx + 0.2 * u, b[1]), (wx + 0.16 * u, b[1] - 0.95 * u)], fill=(5, 1, 1), width=max(1, int(0.03 * u)))
for d in NEAR[:1]: drawDune(*d)
cy_ = NEAR[0]; cpts = crest(*cy_)                              # the caravan crossing the dune behind the ruins
for k, x in enumerate(((-100, -84, -68, -52) if MODE == 'tall' else (-262, -240, -218, -196, -174))):
    pz = min(cpts, key=lambda p: abs(p[0] - x)); camel(x, pz[1], pz[2], 9.5 if MODE == "tall" else 15.0, k == len(range(4)) - 1 if MODE == 'tall' else k == 4)
for d in NEAR[1:]: drawDune(*d)                                 # the near dunes, under the ruins standing on them
frustumY(3, 0, CY, 0, 8, 30, 24, 12, 10)                        # the robe's hem, spread on the sand
frustumY(3, 0, CY, 8, 42, 24, 16, 10, 8)                         # the robe to the waist
frustumY(3, 0, CY, 42, 70, 16, 21, 8, 8)                         # the chest, widening
frustumY(3, 0, CY, 70, 77, 21, 22, 8, 8)                         # the shoulders, broad
frustumY(3, 0, CY, 77, 84, 22, 11, 8, 7)                         # sloping in to the neck
frustumY(3, 0, CY - 0.5, 84, 104, 10.0, 6.0, 7.5, 5.5)          # the hood, its cowl wide
frustumY(3, 0, CY - 0.5, 104, 110, 6.0, 0.8, 5.5, 1.0)          # its peak
# its left arm across the body, its right holding a staff out at its side
v.cyl(5, (-17.5, CY - 9.5, 74), (-11, CY - 12.5, 58), 3.0, n=10)
v.cyl(5, (-11, CY - 12.5, 58), (-2, CY - 13.5, 54), 2.7, n=10)
v.box(5, -3, 3, CY - 15.5, CY - 12, 50, 57)                      # its left hand
v.cyl(5, (17.5, CY - 9.5, 74), (22, CY - 11.5, 60), 3.0, n=10)
v.cyl(5, (22, CY - 11.5, 60), (25, CY - 12.5, 52), 2.7, n=10)
v.cyl(4, (26, CY - 12.5, 0), (26, CY - 12.5, 118), 1.1, n=8)     # the staff
v.box(5, 23, 29, CY - 15, CY - 10.5, 49, 57)                     # its right hand on the staff
v.box(3, -30, -22, CY - 5, CY + 5, 0, 6)                        # the plinth's broken stones at its feet
v.box(3, 21, 30, CY - 6, CY + 3, 0, 4.5)

# ---- the ruins: broken pillars and a fallen arch on the near dunes ----
def pillar(x, y, h, w, broken):
    v.box(4, x - w * 1.3, x + w * 1.3, y - w * 1.3, y + w * 1.3, 0, w * 0.6)
    v.box(4, x - w, x + w, y - w, y + w, w * 0.6, h)
    if broken:                                                 # a jagged top: two stubs
        v.box(4, x - w, x, y - w, y + w, h, h + w * 1.6); v.box(4, x, x + w * 0.6, y - w, y + w, h, h + w * 0.7)
    else:
        v.box(4, x - w * 1.25, x + w * 1.25, y - w * 1.25, y + w * 1.25, h, h + w * 0.5)
for x, y, h, w, b in ((-22, 48, 14, 1.4, True), (-15, 52, 9, 1.4, True), (20, 44, 16, 1.5, False), (27, 40, 6, 1.5, True), (-34, 70, 18, 1.8, False), (36, 75, 11, 1.8, True)):
    pillar(x, y, h, w, b)
v.boxAlong(4, (20, 44, 16.5), (8, 50, 2.5), 2.2, 1.5)          # a lintel fallen against the pillar
for _ in range(12):                                            # tumbled blocks half-buried
    x, y = r.uniform(-40, 40), r.uniform(26, 80); s_ = r.uniform(0.8, 2.0)
    if abs(x) < 6: continue
    v.box(4, x - s_, x + s_, y - s_ * 0.8, y + s_ * 0.8, 0, s_ * r.uniform(0.6, 1.4))

# ---- in front: a fallen stone face half-buried, and a toppled statue's hand reaching out of the sand ----
def faceCarve(view, fc, rd, rgd, nc):
    p0, p1, p2, p3 = [np.asarray(p, float) for p in fc['pts']]
    def at(u, w): return view.proj((p0 + (p1 - p0) * u) * (1 - w) + (p3 + (p2 - p3) * u) * w)
    def ln(pts, a=0.8):
        rd.line(pts, fill=dim(nc, a) + (255,), width=max(1, S)); rgd.line(pts, fill=dim(nc, 0.35), width=3 * S)
    for sx in (0.3, 0.7):                                       # closed eyes under a heavy brow
        ln([at(sx - 0.13, 0.62), at(sx, 0.57), at(sx + 0.13, 0.62)])
        ln([at(sx - 0.16, 0.72), at(sx, 0.76), at(sx + 0.16, 0.72)], 0.55)
    ln([at(0.5, 0.66), at(0.45, 0.38), at(0.55, 0.36)])        # the nose
    ln([at(0.36, 0.24), at(0.5, 0.21), at(0.64, 0.24)])        # the lips, set
    ln([at(0.5, 0.21), at(0.5, 0.17)], 0.5)
    ln([at(0.78, 1.0), at(0.7, 0.8), at(0.84, 0.55), at(0.76, 0.3)], 0.6)   # a crack across it
FX, FY = (-17.0, 22.0) if MODE == 'tall' else (-34.0, 30.0)
fp = [(FX - 6.5, FY, 0.0), (FX + 6.5, FY + 1.2, 0.0), (FX + 6.0, FY + 4.5, 9.0), (FX - 6.0, FY + 3.3, 9.0)]
v.face(6, fp, (0.0, -1.0, 0.36), detail=faceCarve)                # its face, tilted back to the sky
back = [(p[0], p[1] + 6.0, p[2] * 0.6) for p in fp]
v.face(6, [fp[3], fp[2], back[2], back[3]], (0, 0.3, 1))          # the top of its head
v.face(6, [fp[0], fp[3], back[3], back[0]], (-1, 0, 0))
v.face(6, [fp[1], back[1], back[2], fp[2]], (1, 0, 0))
HX, HY = (15.0, 20.0) if MODE == 'tall' else (30.0, 26.0)
W = np.array((HX, HY, 3.0))
v.boxAlong(6, (HX + 6, HY + 5, -1.5), tuple(W), 3.4, 3.0)          # the forearm, out of the sand
Pm = W + np.array((-0.6, -1.6, 6.0))
v.boxAlong(6, tuple(W), tuple(Pm), 6.0, 1.8, up=(0, -1, 0.25))     # the palm, open to the sky
for dx, ln_, spread in ((-2.3, 4.6, -1.6), (-0.8, 5.4, -0.5), (0.8, 5.2, 0.6), (2.3, 4.2, 1.7)):
    a_ = Pm + np.array((dx, 0, 0)); b_ = a_ + np.array((spread, -ln_ * 0.35, ln_ * 0.55)); c_ = b_ + np.array((spread * 0.5, -ln_ * 0.55, ln_ * 0.12))
    v.boxAlong(6, tuple(a_), tuple(b_), 1.25, 1.15, up=(0, -1, 0.3)); v.boxAlong(6, tuple(b_), tuple(c_), 1.1, 1.0, up=(0, -1, 0.3))
v.boxAlong(6, tuple(W + np.array((-3.0, -0.5, 1.5))), tuple(W + np.array((-6.0, -2.8, 3.5))), 1.5, 1.4)   # the thumb
for _ in range(10):                                            # chips of the statue around them
    x, y = r.uniform(FX - 10, HX + 10), r.uniform(FY - 6, FY + 8); s_ = r.uniform(0.4, 1.1)
    if abs(x - FX) < 8 or abs(x - HX) < 5: continue
    v.box(6, x - s_, x + s_, y - s_, y + s_, 0, s_)
mask = v.render_faces()
ad, gd = v.ad, v.gd
face = [P((-4.0, CY - 7.1, 88)), P((4.0, CY - 7.1, 88)), P((3.0, CY - 6.4, 100)), P((0, CY - 6.2, 103)), P((-3.0, CY - 6.4, 100))]
ad.polygon(face, fill=(3, 0, 0)); gd.polygon(face, fill=(0, 0, 0))
for sx in (-1, 1):
    c = P((sx * 1.6, CY - 7.2, 94)); rr_ = v.px(0.55, (0, CY, 94))
    gd.ellipse([c[0] - 4 * rr_, c[1] - 2 * rr_, c[0] + 4 * rr_, c[1] + 2 * rr_], fill=(255, 40, 10))
    ad.ellipse([c[0] - rr_, c[1] - 0.5 * rr_, c[0] + rr_, c[1] + 0.5 * rr_], fill=(255, 130, 70))
c = P((26, CY - 12.5, 120)); rr_ = v.px(1.6, (26, CY, 120))   # the staff's stone, burning
gd.ellipse([c[0] - 5 * rr_, c[1] - 5 * rr_, c[0] + 5 * rr_, c[1] + 5 * rr_], fill=(110, 14, 4))
gd.ellipse([c[0] - 2 * rr_, c[1] - 2 * rr_, c[0] + 2 * rr_, c[1] + 2 * rr_], fill=(230, 40, 8))
ad.polygon([(c[0], c[1] - 1.4 * rr_), (c[0] + rr_, c[1]), (c[0], c[1] + 1.4 * rr_), (c[0] - rr_, c[1])], fill=(255, 96, 40))

out = v.render(halo=90)

# ---- sand blowing across everything ----
sand = Image.new('RGB', (WS, HS)); sdd = ImageDraw.Draw(sand); rr = random.Random(4)
for _ in range(int(900 * WS / 2200)):
    x, y = rr.uniform(-0.1 * WS, WS), rr.uniform(0.3 * HS, HS); L = rr.uniform(6, 30) * S
    sdd.line([(x, y), (x + L, y + 0.08 * L)], fill=dim((230, 120, 70), rr.uniform(0.08, 0.3)), width=max(1, S // 2 + 1))
out = ImageChops.add(out, sand.filter(ImageFilter.GaussianBlur(0.8 * S)))
spray = Image.new('RGB', (WS, HS)); spd = ImageDraw.Draw(spray); rr = random.Random(12)   # sand blown off the crests, sunlit
for (pt, lit, unit) in SPRAY:
    if not (0 <= pt[0] < WS and 0 <= pt[1] < HS) or rr.random() > 0.55: continue
    for _ in range(int(10 + 22 * lit)):
        L = rr.uniform(2, 9) * unit; dy = rr.uniform(-0.5, 0.15) * L; x0 = pt[0] + rr.uniform(-1.2, 1.2) * unit
        spd.line([(x0, pt[1]), (x0 + L, pt[1] + dy)], fill=dim((255, 120, 55), rr.uniform(0.1, 0.32) * (0.5 + lit)), width=max(1, S))
out = ImageChops.add(out, spray.filter(ImageFilter.GaussianBlur(1.6 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: carved Cinzel ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('SANDSEA', 'Cinzel%5Bwght%5D.ttf', 170, 150, 'carved', spacing=28, variation=[900])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'SS')
