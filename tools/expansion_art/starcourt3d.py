# STARCOURT's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the synthwave sunset as approved (the striped sun on the horizon, palms, neon stars, the grid), now with a 1980s
# shopping mall at night in front of it, built as solid shapes seen by a low camera across its parking lot
# (neon3d.py): black gloss, neon edges, lit glass, a big neon star on the roof. Our own mall: no show's logo.
#
#   python3 -I tools/expansion_art/starcourt3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -16.0, 2.6), (0.0, 40.0, 9.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 720, 550, 700)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2330, 330, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(84)
MY = 30.0                                                     # the mall's front

# ---- the sky: purple night, warm at the horizon, stars ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((6, 2, 10), (70, 12, 46), (y / max(hzS, 1)) ** 2.2))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((26, 6, 20), (6, 2, 6), ((y - hzS) / max(1, HS - hzS)) ** 0.5))
for _ in range(int(160 * WS / 2200)):
    x, y = r.uniform(0, WS), r.uniform(0, hzS * 0.8); rr_ = r.uniform(0.6, 1.8) * S
    ad.ellipse([x - rr_, y - rr_, x + rr_, y + rr_], fill=mix((120, 90, 110), WHITE, r.random() * 0.5))

# ---- the striped sun setting behind the mall ----
sc_ = P((0, 400, 0)); R_ = v.px(230, (0, 400, 0))
sun = Image.new('RGB', (WS, HS)); sd = ImageDraw.Draw(sun)
for y in range(int(sc_[1] - R_), int(sc_[1]) + 1):
    t = (y - (sc_[1] - R_)) / R_
    hw = math.sqrt(max(0.0, R_ * R_ - (sc_[1] - y) ** 2))
    gap = t > 0.3 and int((y - sc_[1]) / (R_ * 0.045)) % 2 == 0 and ((y - (sc_[1] - R_)) / R_ - 0.3) * 0.9 > ((sc_[1] - y) % (R_ * 0.09)) / (R_ * 0.09) * 0 + (1 - ((y - (sc_[1] - R_)) / R_)) * 0.5
    if not gap: sd.line([(sc_[0] - hw, y), (sc_[0] + hw, y)], fill=mix((255, 110, 60), (230, 30, 110), t))
v.art = ImageChops.add(v.art, sun); v.glow = ImageChops.add(v.glow, sun.point(lambda q: q // 12))
hd.ellipse([sc_[0] - 1.6 * R_, sc_[1] - 1.3 * R_, sc_[0] + 1.6 * R_, sc_[1] + 0.4 * R_], fill=(70, 14, 40))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
gl = [P((-400, 400, 0)), P((400, 400, 0))]
ad.line(gl, fill=(255, 120, 200), width=max(1, S)); gd.line(gl, fill=(220, 40, 140), width=6 * S)

# ---- a red storm creeping in at the edges of the sky ----
storm = Image.new('L', (WS, HS)); std = ImageDraw.Draw(storm); rr = random.Random(9)
for side in (-1, 1):
    for _ in range(140):
        x = side * rr.uniform(45, 300); z = 20 + rr.uniform(0, 150) * (abs(x) / 300) ** 0.7 + rr.uniform(0, 25)
        c = P((x, 320, z)); rad = v.px(rr.uniform(16, 40), (x, 320, z))
        std.ellipse([c[0] - rad, c[1] - rad * 0.55, c[0] + rad, c[1] + rad * 0.55], fill=int(rr.uniform(150, 255)))
storm = storm.filter(ImageFilter.GaussianBlur(10 * S))
hl = storm.filter(ImageFilter.GaussianBlur(30 * S)).point(lambda q: int(q * 0.55))   # the storm's own red glow, from the lightning inside
v.art = ImageChops.add(v.art, Image.merge('RGB', (hl, hl.point(lambda q: q // 12), hl.point(lambda q: q // 8))))
v.art = Image.composite(Image.new('RGB', (WS, HS), (10, 1, 5)), v.art, storm)
rim = ImageChops.subtract(storm, ImageChops.offset(storm, 0, 6 * S)).filter(ImageFilter.GaussianBlur(2 * S)).point(lambda q: min(255, int(q * 1.6)))   # lit from below at their edges
v.art = ImageChops.add(v.art, Image.merge('RGB', (rim.point(lambda q: q), rim.point(lambda q: q // 14), rim.point(lambda q: q // 8))))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for side, seed in ((-1, 2), (1, 5), (-1, 7), (1, 11), (-1, 13), (1, 17)):   # red lightning in the storm, forking
    rl = random.Random(seed); x, z = side * rl.uniform(80, 220), rl.uniform(120, 170); pts = [(x, 310, z)]
    for i in range(11):
        x += rl.uniform(-9, 9); z -= rl.uniform(8, 13); pts.append((x, 310, max(z, 0)))
        if rl.random() < 0.35:
            fx, fz = x, z; fp = [(fx, 310, fz)]
            for j in range(4): fx += side * rl.uniform(2, 9); fz -= rl.uniform(5, 9); fp.append((fx, 310, max(fz, 0)))
            fq = [P(p) for p in fp]; ad.line(fq, fill=(255, 120, 120), width=max(1, S)); gd.line(fq, fill=(200, 10, 24), width=4 * S)
    q = [P(p) for p in pts]
    ad.line(q, fill=(255, 170, 170), width=max(1, int(1.6 * S))); gd.line(q, fill=(240, 20, 34), width=8 * S)
# ---- grand-opening searchlights sweeping up from behind the mall ----
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for bx, ang in ((-22.0, -0.42), (4.0, 0.12), (24.0, 0.5)):
    base = np.array([bx, MY + 26, 2.0]); dv = np.array([110 * math.sin(ang), 40, 150 * math.cos(ang)])
    side = np.array([math.cos(ang), 0, -math.sin(ang)])
    for j in range(14):
        t0, t1 = j / 14, (j + 1) / 14
        a0, a1 = base + dv * t0, base + dv * t1
        q = [P(a0 - side * (0.6 + 7 * t0)), P(a0 + side * (0.6 + 7 * t0)), P(a1 + side * (0.6 + 7 * t1)), P(a1 - side * (0.6 + 7 * t1))]
        bd.polygon(q, fill=dim((120, 60, 90), (1 - t0) ** 1.3))
v.art = ImageChops.add(v.art, beams.filter(ImageFilter.GaussianBlur(5 * S)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# ---- the parking lot: the grid, painted bays ----
for k in range(-30, 31):
    a, b = (k * 4.0, -12, 0), (k * 4.0, 400, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.85), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.25), width=4 * S)
for k in range(-5, 60):
    y = k * 4.0 + (0 if k < 10 else (k - 10) * 3)
    a, b = (-400, y, 0), (400, y, 0)
    if v.depth(a) > 1 and v.depth(b) > 1: ad.line([P(a), P(b)], fill=dim(GRIDC, 0.8), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.22), width=4 * S)
for row in (-5.0, 2.0, 12.0):                                       # the bays' white lines
    for k in range(-14, 15):
        x = k * 3.0
        q = [P((x, row - 2.4, 0.01)), P((x, row + 2.4, 0.01))]
        ad.line(q, fill=(110, 90, 110), width=max(1, S))

# ---- the mall: a long low front, glass entrance hall, towers, the star on the roof ----
def glass(cols, rows, lit=0.9, seed=0):
    def draw(view, fc, rd, rgd, nc):
        if abs(fc['n'][2]) > 0.5 or fc['n'][1] > -0.5: return
        rr = random.Random(seed); p0, p1, p2, p3 = fc['pts']
        for i in range(rows):
            for j in range(cols):
                u0, u1 = (j + 0.08) / cols, (j + 0.92) / cols; w0, w1 = (i + 0.1) / rows, (i + 0.9) / rows
                q = [view.proj((p0 + (p1 - p0) * u) * (1 - w) + (p3 + (p2 - p3) * u) * w) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]
                c = mix((50, 10, 40), (230, 90, 110), (rr.random() ** 1.5) * lit) if rr.random() < 0.8 else (16, 4, 16)
                rd.polygon(q, fill=c + (255,)); rgd.polygon(q, fill=dim(c, 0.3))
    return draw
def stripe(view, fc, rd, rgd, nc):                            # a neon band along a front
    if fc['n'][1] > -0.5: return
    p0, p1, p2, p3 = fc['pts']
    for w in (0.82, 0.9):
        q = [view.proj((p0 + (p1 - p0) * u) * (1 - w) + (p3 + (p2 - p3) * u) * w) for u in (0.0, 1.0)]
        rd.line(q, fill=mix(nc, WHITE, 0.4) + (255,), width=max(1, int(1.4 * S))); rgd.line(q, fill=nc, width=5 * S)
v.box(3, -46, -12, MY, MY + 20, 0, 9, detail=stripe)          # the two wings
v.box(3, 12, 46, MY, MY + 20, 0, 9, detail=stripe)
v.box(3, -12, 12, MY - 3, MY + 18, 0, 15, detail=glass(16, 7, seed=3))   # the glass hall
v.box(3, -13, 13, MY - 4, MY + 19, 15, 16.2)                  # its cornice
for sx in (-1, 1):                                            # the entrance towers
    v.box(3, sx * 14 - 2.5, sx * 14 + 2.5, MY - 1.5, MY + 3.5, 0, 19, detail=stripe)
v.box(3, 17, 32, MY - 1, MY + 20, 0, 13, detail=stripe)        # the cinema at the east end
v.box(3, 18.5, 30.5, MY - 4.2, MY - 1, 7.0, 10.6)             # its marquee
for k in range(-4, 5):                                        # store fronts lit along the wings
    if abs(k) < 2 or k in (2, 3): continue
    x = k * 9.5
    v.box(3, x - 3.5, x + 3.5, MY - 0.6, MY, 0.4, 5.4, detail=glass(6, 3, 0.7, seed=k + 20))
# the canopy over the doors
v.box(3, -9, 9, MY - 7, MY - 3, 6.5, 7.1)
for sx in (-8.4, -2.8, 2.8, 8.4): v.rod(3, (sx, MY - 6.6, 0), (sx, MY - 6.6, 6.5), 0.18)

# ---- palms, lamp posts, cars ----
PALMS = [(-15.0, 6.0, 12.0), (15.0, 7.0, 13.0), (-28.0, 18.0, 15.0), (28.0, 19.0, 15.0), (-20, 25, 12.0), (20, 25, 12.0)]
TOPS = []
for i, (px_, py_, ph) in enumerate(PALMS):
    lean = 1 if px_ > 0 else -1; prev = np.array([px_, py_, 0.0])
    for k in range(1, 9):
        t = k / 8; p = np.array([px_ + lean * 1.6 * t * t, py_, ph * t])
        v.cyl(4, prev, p, 0.42 - 0.18 * t, n=8, caps=False); prev = p
    TOPS.append(prev)
LAMPS = [(-12.5, -2.0), (12.5, -2.0), (-22.0, 12.0), (22.0, 12.0)]
for lx, ly in LAMPS:
    v.rod(5, (lx, ly, 0), (lx, ly, 8.0), 0.12)
    v.box(5, lx - 0.9, lx + 0.9, ly - 0.35, ly + 0.35, 8.0, 8.4)
CARS = [(-8.0, -5.0, 1), (7.0, -5.0, 0), (-10.0, 2.0, 0), (-4.0, 2.0, 1), (9.0, 2.0, 0), (-16.0, 12.0, 1), (6.0, 12.0, 0), (15, 12.0, 1)]
for cx, cy, kind in CARS:                                     # boxy 1980s cars, nose to the mall
    v.box(6, cx - 0.95, cx + 0.95, cy - 2.3, cy + 2.3, 0.3, 1.05)
    v.box(6, cx - 0.85, cx + 0.85, cy - 0.9 - 0.4 * kind, cy + 1.0, 1.05, 1.55)
    for wy in (-1.5, 1.5):
        for wx in (-1, 1): v.cyl(6, (cx + wx * 0.95, cy + wy, 0.33), (cx + wx * 1.05, cy + wy, 0.33), 0.33, n=10)

BIKES = [(-2.0, -9.0, 1), (4.5, -3.0, -1)]
for bx, by, d in BIKES:                                        # kids on BMX bikes crossing the lot
    for wx in (-0.55, 0.55): v.cyl(7, (bx + d * wx, by - 0.04, 0.34), (bx + d * wx, by + 0.04, 0.34), 0.34, n=14)
    v.rod(7, (bx - d * 0.55, by, 0.34), (bx, by, 0.55), 0.035); v.rod(7, (bx, by, 0.55), (bx + d * 0.42, by, 0.85), 0.035)
    v.rod(7, (bx + d * 0.55, by, 0.34), (bx + d * 0.42, by, 0.95), 0.035); v.rod(7, (bx - d * 0.55, by, 0.34), (bx - d * 0.1, by, 0.85), 0.035)
    v.boxAlong(7, (bx - d * 0.12, by, 0.95), (bx + d * 0.2, by, 1.5), 0.36, 0.26)      # the rider leaning in
    v.sphere(7, (bx + d * 0.3, by, 1.72), 0.2, n=7)
    v.rod(7, (bx + d * 0.15, by, 1.45), (bx + d * 0.42, by, 1.0), 0.04)                # arm to the bars
    v.rod(7, (bx - d * 0.1, by, 0.95), (bx, by, 0.55), 0.05)                           # leg to the pedals
v.box(8, 17.0, 18.3, MY - 6.5, MY - 5.2, 0, 2.5, detail=glass(1, 3, 0.9, seed=40))   # a phone booth by the doors
v.box(8, 16.9, 18.4, MY - 6.6, MY - 5.1, 2.5, 2.75)
for k in range(5): v.rod(8, (-21 + k * 0.7, 6.2, 0), (-21 + k * 0.7, 6.2, 1.0), 0.03)  # a cart corral
v.rod(8, (-21, 6.2, 1.0), (-18.2, 6.2, 1.0), 0.03); v.rod(8, (-21, 8.4, 1.0), (-18.2, 8.4, 1.0), 0.03)
for c_ in (-21, -18.2): v.rod(8, (c_, 6.2, 1.0), (c_, 8.4, 1.0), 0.03)
# the bikes' headlight beams on the lot (under the bikes)
cones = Image.new('RGB', (WS, HS)); cd = ImageDraw.Draw(cones)
for bx, by, d in BIKES:
    for j in range(8):
        t0, t1 = j / 8, (j + 1) / 8
        q = [P((bx + d * (0.6 + 7 * t0), by - 0.3 - 1.8 * t0, 0.01)), P((bx + d * (0.6 + 7 * t1), by - 0.3 - 1.8 * t1, 0.01)),
             P((bx + d * (0.6 + 7 * t1), by + 0.3 + 1.8 * t1, 0.01)), P((bx + d * (0.6 + 7 * t0), by + 0.3 + 1.8 * t0, 0.01))]
        cd.polygon(q, fill=dim((200, 150, 160), 0.5 * (1 - t0)))
v.art = ImageChops.add(v.art, cones.filter(ImageFilter.GaussianBlur(3 * S)))
mask = v.render_faces()
ad, gd = v.ad, v.gd

# the palms' fronds: drooping neon blades
for i, top in enumerate(TOPS):
    rr = random.Random(i)
    for k in range(9):
        a = 2 * math.pi * k / 9 + rr.uniform(-0.2, 0.2); L = rr.uniform(3.2, 4.6)
        pts = [top + np.array([math.cos(a) * L * t, math.sin(a) * L * t * 0.6, 0.9 * t - 2.4 * t * t]) for t in np.linspace(0, 1, 10)]
        q = [P(p) for p in pts]; c = v.neon(q[0][0])
        ad.line(q, fill=mix(c, WHITE, 0.3), width=max(1, int(2.2 * S * 14 / v.depth(top))), joint='curve'); gd.line(q, fill=dim(c, 0.7), width=int(6 * S * 14 / v.depth(top)))
# lamp light pooling on the lot
for lx, ly in LAMPS:
    c = P((lx, ly, 7.95)); rr_ = min(5 * S, v.px(0.5, (lx, ly, 8)))
    gd.ellipse([c[0] - 2.5 * rr_, c[1] - 1.2 * rr_, c[0] + 2.5 * rr_, c[1] + 1.2 * rr_], fill=(200, 60, 100))
    ad.ellipse([c[0] - rr_, c[1] - 0.5 * rr_, c[0] + rr_, c[1] + 0.5 * rr_], fill=(255, 220, 230))
    pool = [P((lx + 4 * math.cos(a), ly + 3 * math.sin(a), 0.01)) for a in np.linspace(0, 2 * math.pi, 30)]
    hd.polygon(pool, fill=(60, 14, 34))
# the cars' tail lights, glowing towards us (their backs face the camera)
for cx, cy, kind in CARS:
    for sx in (-1, 1):
        c = P((cx + sx * 0.62, cy - 2.31, 0.82)); rr_ = max(S, v.px(0.16, (cx, cy, 0)))
        gd.ellipse([c[0] - 3 * rr_, c[1] - 1.6 * rr_, c[0] + 3 * rr_, c[1] + 1.6 * rr_], fill=(255, 20, 40))
        ad.rectangle([c[0] - 1.6 * rr_, c[1] - 0.6 * rr_, c[0] + 1.6 * rr_, c[1] + 0.6 * rr_], fill=(255, 120, 130))
# the star on the roof: a big neon star on a pole, and two smaller ones on the towers
def neonStar(c3, R3, col, w=2.2):
    pts = []
    for k in range(11):
        a = math.pi / 2 + k * math.pi / 5; rad = R3 if k % 2 == 0 else R3 * 0.42
        pts.append(P(np.asarray(c3) + np.array([rad * math.cos(a), -0.01, rad * math.sin(a)])))
    ad.polygon(pts, fill=(14, 2, 8)); ImageDraw.Draw(v.glow).polygon(pts, fill=(0, 0, 0))   # a dark sign face, so the sun doesn't tint the tube
    ad.line(pts, fill=col, width=max(1, int(w * 1.6 * S)), joint='curve'); ad.line(pts, fill=mix(col, WHITE, 0.55), width=max(1, int(w * 0.6 * S)), joint='curve'); gd.line(pts, fill=dim(col, 0.6), width=int(w * 2.5 * S))
    cc = P(c3); hr = v.px(R3 * 1.6, c3); hd.ellipse([cc[0] - hr, cc[1] - hr, cc[0] + hr, cc[1] + hr], fill=dim(col, 0.12))
v.line3d((0, MY + 6, 16.2), (0, MY + 6, 20.5), (180, 60, 120), 1.2, 3)
neonStar((0, MY + 6, 24.2), 3.8, (255, 40, 90), 2.6)
neonStar((-14, MY - 1.6, 21.2), 1.6, (255, 40, 140)); neonStar((14, MY - 1.6, 21.2), 1.6, (255, 90, 30))
# the cinema's marquee: chasing bulbs round its edge, our own made-up films on its letter boards
from PIL import ImageFont
m0, m1 = P((18.5, MY - 4.21, 10.6)), P((30.5, MY - 4.21, 7.0))
mx0, my0, mx1, my1 = m0[0], m0[1], m1[0], m1[1]
ad.rectangle([mx0 + 0.06 * (mx1 - mx0), my0 + 0.12 * (my1 - my0), mx1 - 0.06 * (mx1 - mx0), my1 - 0.12 * (my1 - my0)], fill=(40, 10, 24))
for i in range(40):
    t = i / 40; per = 2 * ((mx1 - mx0) + (my1 - my0)); d_ = t * per
    if d_ < mx1 - mx0: x, y = mx0 + d_, my0
    elif d_ < (mx1 - mx0) + (my1 - my0): x, y = mx1, my0 + d_ - (mx1 - mx0)
    elif d_ < 2 * (mx1 - mx0) + (my1 - my0): x, y = mx1 - (d_ - (mx1 - mx0) - (my1 - my0)), my1
    else: x, y = mx0, my1 - (d_ - 2 * (mx1 - mx0) - (my1 - my0))
    rb = max(1.5, 1.5 * S); col = (255, 200, 140) if i % 2 else (255, 110, 70)
    ad.ellipse([x - rb, y - rb, x + rb, y + rb], fill=col); gd.ellipse([x - 3 * rb, y - 3 * rb, x + 3 * rb, y + 3 * rb], fill=(200, 60, 30))
fnt = ImageFont.truetype(os.path.join(FONTS, 'BebasNeue-Regular.ttf'), max(8, int(0.3 * (my1 - my0))))
for k, txt in enumerate(('LASER KIDS', 'NIGHT RIDERS')):
    tw = ad.textlength(txt, font=fnt); ty = my0 + (0.2 + 0.36 * k) * (my1 - my0)
    ad.text(((mx0 + mx1) / 2 - tw / 2, ty), txt, font=fnt, fill=(255, 210, 190))
# neon signs over the stores: an ice-cream cone, a cassette, a joystick, a record
ICONS = {
    'cone': [[(-0.5, 0.2), (0, -1), (0.5, 0.2)], [(-0.55, 0.2), (-0.45, 0.6), (-0.2, 0.85), (0.2, 0.85), (0.45, 0.6), (0.55, 0.2), (-0.55, 0.2)]],
    'tape': [[(-0.9, -0.5), (0.9, -0.5), (0.9, 0.5), (-0.9, 0.5), (-0.9, -0.5)], [(-0.5, 0.0), (-0.3, 0.2), (-0.1, 0.0), (-0.3, -0.2), (-0.5, 0.0)],
             [(0.1, 0.0), (0.3, 0.2), (0.5, 0.0), (0.3, -0.2), (0.1, 0.0)]],
    'stick': [[(-0.7, -0.6), (0.7, -0.6), (0.7, -0.2), (-0.7, -0.2), (-0.7, -0.6)], [(0, -0.2), (0.15, 0.55)], [(0.05, 0.55), (0.25, 0.75), (0.35, 0.55), (0.15, 0.45), (0.05, 0.55)]],
    'disc': [[(math.cos(a) * 0.75, math.sin(a) * 0.75) for a in np.linspace(0, 2 * math.pi, 24)], [(math.cos(a) * 0.2, math.sin(a) * 0.2) for a in np.linspace(0, 2 * math.pi, 12)]],
}
for (x, name, col) in ((-38.0, 'disc', (255, 60, 160)), (-28.5, 'cone', (255, 60, 150)), (-19.0, 'tape', (255, 50, 110)), (38.0, 'stick', (255, 110, 40))):
    c = P((x, MY - 0.05, 7.2)); sz = v.px(1.5, (x, MY, 7.2))
    for line in ICONS[name]:
        q = [(c[0] + u * sz, c[1] - w * sz) for u, w in line]
        ad.line(q, fill=mix(col, WHITE, 0.3), width=max(1, int(1.8 * S)), joint='curve'); gd.line(q, fill=col, width=6 * S)
# the bikes' lamps
for bx, by, d in BIKES:
    c = P((bx + d * 0.48, by, 0.9)); rb = max(1.0 * S, v.px(0.05, (bx, by, 1)))
    ad.ellipse([c[0] - rb, c[1] - rb, c[0] + rb, c[1] + rb], fill=(255, 240, 230)); gd.ellipse([c[0] - 3 * rb, c[1] - 2 * rb, c[0] + 3 * rb, c[1] + 2 * rb], fill=(200, 110, 130))
out = v.render(halo=80)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: Monoton's stripes ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('STARCOURT', 'Monoton-Regular.ttf', 130, 160, 'stripe')
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SC.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'SC')
