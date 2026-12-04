# ATOMIC AGE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the bright 1950s future: a space-age diner with a boomerang roof and a starburst sign, a
# needle tower crowned by an atom, a flying saucer gliding over, a rocket on the horizon, sparkles in the sky; the title
# in rounded stripes), now built in depth (neon3d.py): the diner a real building under its folded roof with a glass
# front, the sign on its pole, the tower tapering up through its saucer deck to the atom, the saucer a lens with a dome,
# the rocket on its fins, the grid running away under it all. Our own design: no real place, product or mascot.
#
#   python3 -I tools/expansion_art/atomicage3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (-14.0, -20.0, 6.0), (6.0, 44.0, 12.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1150, 560, 660)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 880, 2300, 285, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
XW = 70.0 if MODE == 'tall' else 170.0
hzr = v.hz * S
for y in range(HS):                                        # a warm 1950s night, rose low down
    if y < hzr:
        t = max(0.0, min(1.0, (hzr - y) / hzr)); ad.line([(0, y), (WS, y)], fill=mix((110, 24, 40), (10, 2, 8), t ** 0.6))
    else:
        ad.line([(0, y), (WS, y)], fill=(10, 2, 6))
rs = random.Random(8)
for _ in range(int(220 * WS / 2200)):                       # stars
    x, y = rs.uniform(0, WS), rs.uniform(0, hzr * 0.85); b = rs.random() ** 2
    ad.point((x, y), fill=dim(mix(WHITE, hue(x / WS), 0.4), 0.3 + 0.6 * b))
for _ in range(int(16 * WS / 2200)):                        # the era's sparkles: four-pointed and eight-pointed starbursts
    x, y = rs.uniform(60 * S, WS - 60 * S), rs.uniform(hzr * 0.3, hzr * 0.92); L = rs.uniform(9, 24) * S
    c = dim(hue(x / WS), 0.8)
    for k in range(8):
        a = k * math.pi / 4; l_ = L if k % 2 == 0 else L * 0.5
        gd.line([(x, y), (x + l_ * math.cos(a), y + l_ * math.sin(a))], fill=c, width=2 * S)
        ad.line([(x, y), (x + l_ * 0.7 * math.cos(a), y + l_ * 0.7 * math.sin(a))], fill=mix(c, WHITE, 0.4), width=S)

# ---- a ringed planet hanging in the sky: banded, lit from the left, its ring passing behind it then in front ----
PLX, PLY, PLR = (950, 330, 46) if MODE == 'tall' else (1640, 150, 44)
PLX, PLY, PLR = PLX * S, PLY * S, PLR * S
def planetRing(half):                                      # the ring's back (upper) or front (lower) half, tilted
    tilt = math.radians(-14); pts = []
    for t in (np.linspace(math.pi, 2 * math.pi, 50) if half == 'back' else np.linspace(0, math.pi, 50)):
        x0, y0 = 1.95 * PLR * math.cos(t), 0.42 * PLR * math.sin(t)
        pts.append((PLX + x0 * math.cos(tilt) - y0 * math.sin(tilt), PLY + x0 * math.sin(tilt) + y0 * math.cos(tilt)))
    return pts
v.tube(planetRing('back'), dim(ORANGE, 0.8), 2.4, 9)
disc = Image.new('L', (v.WS, v.HS)); ImageDraw.Draw(disc).ellipse([PLX - PLR, PLY - PLR, PLX + PLR, PLY + PLR], fill=255)
bands = Image.new('RGB', (v.WS, v.HS)); bd = ImageDraw.Draw(bands)
for k in range(-6, 7):                                     # its bands, darker away from the light
    yb = PLY + k * PLR / 6.5
    bd.rectangle([PLX - PLR, yb - PLR / 13, PLX + PLR, yb + PLR / 13], fill=mix((150, 40, 60), (255, 120, 60), 0.5 + 0.5 * math.sin(k * 1.7)))
sh_ = Image.new('L', (v.WS, v.HS)); ImageDraw.Draw(sh_).ellipse([PLX - PLR * 0.1, PLY - PLR * 1.4, PLX + PLR * 2.4, PLY + PLR * 1.4], fill=170)
bands = Image.composite(Image.new('RGB', (v.WS, v.HS)), bands, sh_.filter(ImageFilter.GaussianBlur(PLR * 0.35)))
v.art = Image.composite(bands, v.art, disc); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.tube([(PLX + PLR * math.cos(a), PLY + PLR * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)], dim(PINK, 0.55), 1.0, 5)
v.tube([(PLX + PLR * math.cos(a), PLY + PLR * math.sin(a)) for a in np.linspace(math.pi * 0.5, math.pi * 1.5, 40)], PINK, 2.0, 10)
v.tube(planetRing('front'), mix(ORANGE, WHITE, 0.15), 2.4, 9)

# ---- the grid floor ----
for i in range(-int(XW) * 2, int(XW) * 2 + 1, 3):
    v.line3d((i, -12.0, 0), (i, 400, 0), dim(GRIDC, 0.55), 1.0, 3, steps=60, dimGlow=0.45)
for y in list(np.arange(-12.0, 40, 2.0)) + list(np.arange(40, 400, 6.0)):
    v.line3d((-XW * 2, y, 0), (XW * 2, y, 0), dim(GRIDC, 0.3 + 0.4 * min(1, 10 / max(y + 20, 1))), 1.0, 2, dimGlow=0.35)
v.line3d((-XW * 3, 400, 0), (XW * 3, 400, 0), mix(PINK, WHITE, 0.2), 2.0, 10, steps=60)

# ---- the sky city far behind: Googie buildings on stilts (our own designs in the 1950s style: saucer pods on legs, stacked
#      discs on one stalk, a curved glass tower on a platform, a crown pod, rings round a stalk), drawn a little dim ----
artBefore, glowBefore = np.asarray(v.art, np.float32), np.asarray(v.glow, np.float32)
CAMV = np.array(CAM)
def frontRing(c, r, z, n=40):                              # the near half of a ring round a vertical axis
    c = np.array(c, float); pts = []
    for a in np.linspace(0, 2 * math.pi, n + 1):
        p = np.array((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z))
        pts.append(P(p) if (p[:2] - c[:2]) @ (CAMV[:2] - c[:2]) > -0.15 * r * np.linalg.norm(CAMV[:2] - c[:2]) else None)
    runs, cur = [], []
    for q in pts:
        if q is None:
            if len(cur) > 1: runs.append(cur)
            cur = []
        else: cur.append(q)
    if len(cur) > 1: runs.append(cur)
    return runs
cityLines = []                                             # drawn after the faces: (kind, args)
def pod(x, y, h, r, legs=3, dome=True, bands=3, spread=None):
    spread = spread if spread is not None else r * 0.5
    for k in range(legs):                                  # thin legs gathering under the pod
        a = k * 2 * math.pi / legs + 0.3
        v.rod(1, (x + spread * math.cos(a), y + spread * math.sin(a), 0), (x + 0.15 * r * math.cos(a), y + 0.15 * r * math.sin(a), h - 0.6 * r), 0.18 * r / 5 + 0.12, fill=(10, 2, 6))
    low = [np.array((x + r * 0.85 * math.cos(a), y + r * 0.85 * math.sin(a), h)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    for i in range(24):                                    # the pod's underside, a shallow cone
        nn = (low[i] + low[(i + 1) % 24]) / 2 - np.array((x, y, h)); nn[2] = -r * 0.8
        v.face(1, [low[i], low[(i + 1) % 24], (x, y, h - 0.6 * r)], nn, seams=False, fill=(10, 2, 6))
    bh = 0.32 * r * bands / 3
    v.cyl(1, (x, y, h), (x, y, h + bh), r * 0.85, n=24, fill=(14, 3, 9))
    v.cyl(1, (x, y, h + bh), (x, y, h + bh + 0.12 * r), r * 1.12, n=28, fill=(16, 4, 10))   # the overhanging roof
    if dome: v.sphere(1, (x, y, h + bh + 0.12 * r), r * 0.62, n=10, scale=(1, 1, 0.5), fill=(16, 4, 10))
    for j in range(1, bands + 1):
        cityLines.append(('ring', (x, y), r * 0.86, h + bh * j / (bands + 1), dim(ORANGE, 0.55), 0.8))
    cityLines.append(('ring', (x, y), r * 1.13, h + bh + 0.06 * r, PINK, 1.3))
def disc(x, y, z, r):                                      # a disc on a stalk
    v.cyl(1, (x, y, z), (x, y, z + 0.18 * r), r, n=24, fill=(14, 3, 9))
    v.cyl(1, (x, y, z + 0.18 * r), (x, y, z + 0.45 * r), r * 0.7, n=20, fill=(14, 3, 9))
    cityLines.append(('ring', (x, y), r * 0.71, z + 0.32 * r, dim(ORANGE, 0.6), 0.8))
    cityLines.append(('ring', (x, y), r * 1.01, z + 0.09 * r, PINK, 1.1))
def stalk(x, y, h, rings=0):
    v.cyl(1, (x, y, 0), (x, y, h), 0.45, n=8, fill=(10, 2, 6))
    for k in range(rings): cityLines.append(('ring', (x, y), 2.2 + 0.3 * k, 4 + 2.2 * k, dim(PINK, 0.7), 1.0))
def glassTower(x, y, z0, h, r):                            # a rounded glass tower standing on a platform on legs
    for dx in (-0.6, 0.6):
        for dy in (-0.5, 0.5):
            v.rod(1, (x + dx * r, y + dy * r, 0), (x + dx * r, y + dy * r, z0), 0.2, fill=(10, 2, 6))
    v.cyl(1, (x, y, z0 - 0.4), (x, y, z0), r * 1.6, n=28, fill=(14, 3, 9))
    v.cyl(1, (x, y, z0), (x, y, z0 + h), r, n=24, fill=(14, 3, 9))
    for j in range(1, 13): cityLines.append(('ring', (x, y), r * 1.01, z0 + h * j / 13, dim(ORANGE, 0.5), 0.7))
    cityLines.append(('ring', (x, y), r * 1.03, z0 + h, RED, 1.8))
    cityLines.append(('ring', (x, y), r * 1.6, z0 - 0.2, PINK, 1.1))
    cityLines.append(('spire', (x, y, z0 + h), 5.0))
def crown(x, y, h, r):                                     # a pod crowned with folded glass points
    pod(x, y, h, r, legs=2, dome=False, bands=2, spread=r * 0.3)
    top = h + 0.32 * r * 2 / 3 + 0.12 * r
    cityLines.append(('crown', (x, y), r * 1.0, top, r * 0.45))
if MODE == 'tall':
    BLD = [('pod', -55, 170, 62, 10), ('tower', -30, 240, 26, 46, 7), ('stack', 70, 190, [30, 44, 58, 70], 6),
           ('crown', 100, 260, 54, 11), ('pod', 38, 290, 84, 12), ('stack', -85, 260, [36, 52], 7), ('ring', 92, 150, 40, 8),
           ('pod', -5, 340, 98, 13), ('pod', 130, 330, 76, 11), ('stack', 15, 230, [40, 54], 6)]
else:
    BLD = [('pod', -55, 170, 44, 10), ('tower', 75, 220, 20, 34, 7), ('stack', 52, 160, [24, 34, 44], 6),
           ('crown', 110, 250, 40, 11), ('pod', 30, 270, 56, 12), ('stack', -80, 230, [28, 40], 7), ('ring', 95, 140, 32, 8),
           ('pod', -15, 320, 62, 13), ('pod', 140, 290, 48, 11), ('stack', 165, 190, [26, 36, 46], 6), ('pod', -110, 280, 50, 11),
           ('tower', -40, 260, 18, 30, 6)]
for b in BLD:
    if b[0] == 'pod': pod(b[1], b[2], b[3], b[4])
    elif b[0] == 'tower': glassTower(b[1], b[2], b[3], b[4], b[5])
    elif b[0] == 'crown': crown(b[1], b[2], b[3], b[4])
    elif b[0] == 'ring': stalk(b[1], b[2], b[3] - 1, rings=3); disc(b[1], b[2], b[3], b[4])
    elif b[0] == 'stack':
        stalk(b[1], b[2], max(b[3]) + 2)
        for i, z in enumerate(b[3]): disc(b[1], b[2], z, b[4] * (1.0 - 0.12 * (i % 2)))
v.render_faces(); ad, gd = v.ad, v.gd
for L in cityLines:
    if L[0] == 'ring':
        for run in frontRing(L[1], L[2], L[3]): v.tube(run, L[4], L[5], 4, dimGlow=0.6)
    elif L[0] == 'spire':
        v.line3d(L[1], np.array(L[1]) + (0, 0, L[2]), dim(RED, 0.8), 1.0, 4, steps=4)
    elif L[0] == 'crown':
        (cx_, cy_), r_, z_, hgt = L[1], L[2], L[3], L[4]
        pts = [P((cx_ + r_ * math.cos(a), cy_ + r_ * math.sin(a), z_ + (hgt if k % 2 else 0))) for k, a in enumerate(np.linspace(math.pi * 1.05, math.pi * 1.95 + math.pi, 25))]
        v.tube(pts, mix(PINK, ORANGE, 0.5), 1.2, 5)
CITY = 0.62                                                # the city far off: its light only so bright
dA = np.asarray(v.art, np.float32) - artBefore              # dark faces stay solid in front of the sky; only their light is dimmed
v.art = Image.fromarray(np.clip(artBefore + np.where(dA > 0, dA * CITY, dA), 0, 255).astype(np.uint8))
v.glow = Image.fromarray(np.clip(glowBefore + (np.asarray(v.glow, np.float32) - glowBefore) * CITY, 0, 255).astype(np.uint8))
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd

# ---- far things first: the rocket on its fins and the needle tower ----
RX, RY, RZ = 38.0, 80.0, 6.0                             # lifting off: RZ off the ground
v.cyl(2, (RX, RY, RZ + 3.0), (RX, RY, RZ + 17.0), 1.5, n=16, fill=(12, 2, 8))
nose = [np.array((RX + 1.5 * math.cos(a), RY + 1.5 * math.sin(a), RZ + 17.0)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
tipR = np.array((RX, RY, RZ + 23.0))
for i in range(16):
    nn = (nose[i] + nose[(i + 1) % 16]) / 2 - np.array((RX, RY, RZ + 17.0)); nn[2] = 0.4
    v.face(2, [nose[i], nose[(i + 1) % 16], tipR], nn, seams=False, fill=(12, 2, 8))
for k in range(3):                                         # its fins
    a = math.pi / 2 + k * 2 * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
    fin = [(RX + 1.4 * ca, RY + 1.4 * sa, RZ + 8.0), (RX + 4.5 * ca, RY + 4.5 * sa, RZ + 0.0), (RX + 1.4 * ca, RY + 1.4 * sa, RZ + 3.0)]
    v.face(2, fin, (-sa, ca, 0), fill=(14, 3, 8)); v.face(2, fin[::-1], (sa, -ca, 0), fill=(14, 3, 8))
v.render_faces(); ad, gd = v.ad, v.gd
rf = random.Random(21)
for k in range(70):                                        # the launch's smoke: billows rolling out along the ground, lit from under
    a = rf.uniform(0, 2 * math.pi); d = rf.uniform(0, 13) ** 1.05; z = rf.uniform(0, 2.2) + max(0, 3 - d) * 0.8
    c3 = (RX + d * math.cos(a), RY + 0.5 * d * math.sin(a), z); q = P(c3); r_ = v.px(rf.uniform(2.2, 4.0), c3)
    lit = max(0.0, 1 - d / 11)
    ad.ellipse([q[0] - r_, q[1] - r_ * 0.75, q[0] + r_, q[1] + r_ * 0.75], fill=mix((48, 22, 28), (170, 80, 56), lit * 0.85))
    ad.arc([q[0] - r_, q[1] - r_ * 0.75, q[0] + r_, q[1] + r_ * 0.75], 190, 350, fill=dim(mix(ORANGE, PINK, rf.random() * 0.5), 0.25 + 0.4 * lit), width=S)
fb = [P((RX + 1.2 * math.cos(a), RY + 1.2 * math.sin(a), RZ + 3.0)) for a in np.linspace(0, math.pi, 12)]
for L, col, wgt in ((6.5, RED, 1.0), (4.8, ORANGE, 1.0), (3.0, (255, 220, 170), 1.0)):   # the flame: three tongues of fire under the nozzle
    tip = P((RX, RY, RZ + 3.0 - L)); poly = [P((RX - 1.2 * L / 6.5, RY, RZ + 3.0)), P((RX + 1.2 * L / 6.5, RY, RZ + 3.0)), tip]
    gd.polygon(poly, fill=dim(col, 0.9)); ad.polygon(poly, fill=mix(col, WHITE, 0.25) if L < 4 else dim(col, 0.8))
fq = P((RX, RY, RZ)); fr = v.px(5.0, (RX, RY, RZ))
hd.ellipse([fq[0] - fr * 2, fq[1] - fr, fq[0] + fr * 2, fq[1] + fr * 1.6], fill=(170, 70, 30))
TX, TY, TH = 16.0, 50.0, (30.0 if MODE == 'tall' else 25.0)                             # the needle tower: four legs tapering to a spire
legs = [(TX + dx, TY + dy) for dx, dy in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6))]
for (lx, ly) in legs:
    v.rod(2, (lx, ly, 0), (TX + (lx - TX) * 0.12, TY + (ly - TY) * 0.12, TH * 0.82), 0.22, fill=(12, 2, 6))
v.cyl(2, (TX, TY, TH * 0.82), (TX, TY, TH), 0.25, n=8, fill=(12, 2, 6))
DZ = (19.0 if MODE == 'tall' else 16.0)                                                  # its saucer deck
v.cyl(2, (TX, TY, DZ), (TX, TY, DZ + 1.0), 4.6, n=24, fill=(14, 3, 8))
v.cyl(2, (TX, TY, DZ - 0.8), (TX, TY, DZ), 3.2, n=20, fill=(12, 2, 6))
v.render_faces(); ad, gd = v.ad, v.gd
for j in range(1, 7):                                      # the tower's cross braces
    z = TH * 0.82 * j / 7; f = 1 - 0.88 * j / 7
    sq = [P((TX + (lx - TX) * f, TY + (ly - TY) * f, z)) for lx, ly in legs]
    v.tube(sq + [sq[0]], dim(ORANGE, 0.5), 1.0, 4)
for k in range(8):                                         # the deck's lit windows
    a = math.pi * (1.0 + k / 8)
    q = P((TX + 4.62 * math.cos(a), TY + 4.62 * math.sin(a), DZ + 0.5)); rq = max(1.5 * S, v.px(0.25, (TX, TY, DZ)))
    ad.ellipse([q[0] - rq, q[1] - rq * 0.7, q[0] + rq, q[1] + rq * 0.7], fill=(255, 200, 140)); gd.ellipse([q[0] - rq * 2, q[1] - rq * 2, q[0] + rq * 2, q[1] + rq * 2], fill=(180, 80, 50))
AC = np.array((TX, TY, TH + 4.5))                         # the atom on top: three orbits round a glowing nucleus
for k in range(3):
    a0 = k * math.pi / 3
    e1 = np.array((math.cos(a0), 0.25 * math.sin(a0), math.sin(a0))); e2 = np.array((-0.3 * math.sin(a0), 1.0, 0.3 * math.cos(a0)))
    ring = [P(AC + 4.2 * math.cos(t) * e1 + 1.6 * math.sin(t) * e2) for t in np.linspace(0, 2 * math.pi, 60)]
    v.tube(ring, hue(k / 2), 2.0, 9)
    eq = P(AC + 4.2 * math.cos(1.2 + k * 2) * e1 + 1.6 * math.sin(1.2 + k * 2) * e2)   # an electron on each
    gd.ellipse([eq[0] - 6 * S, eq[1] - 6 * S, eq[0] + 6 * S, eq[1] + 6 * S], fill=(255, 210, 180))
nq = P(AC); nr = v.px(0.7, AC)
gd.ellipse([nq[0] - nr * 1.6, nq[1] - nr * 1.6, nq[0] + nr * 1.6, nq[1] + nr * 1.6], fill=(255, 220, 200)); ad.ellipse([nq[0] - nr, nq[1] - nr, nq[0] + nr, nq[1] + nr], fill=WHITE)
hd.ellipse([nq[0] - nr * 10, nq[1] - nr * 10, nq[0] + nr * 10, nq[1] + nr * 10], fill=(140, 60, 60))
for k in range(4):                                         # the rocket's bands and its porthole
    v.tube([P((RX + 1.52 * math.cos(a), RY + 1.52 * math.sin(a), RZ + 6 + 3 * k)) for a in np.linspace(math.pi * 0.9, math.pi * 2.1, 14)], dim(ORANGE, 0.5), 1.0, 3)
pq = P((RX - 1.0, RY - 1.1, RZ + 14.5)); pr = v.px(0.45, (RX, RY, RZ + 14.5))
gd.ellipse([pq[0] - pr, pq[1] - pr, pq[0] + pr, pq[1] + pr], fill=(255, 180, 120)); ad.ellipse([pq[0] - pr * 0.7, pq[1] - pr * 0.7, pq[0] + pr * 0.7, pq[1] + pr * 0.7], fill=(255, 210, 170))

# ---- the diner: walls under a folded boomerang roof, a glass front ----
DY0, DY1 = 30.0, 40.0
def roofZ(x): return 7.0 + (abs(x - (-6.0)) / 12.0) * (2.2 if x < -6 else 4.0)
xs_ = [-16.0, -6.0, 4.0]
front = [(-16, DY0, 0), (4, DY0, 0), (4, DY0, roofZ(4) - 0.6), (-6, DY0, roofZ(-6) - 0.6), (-16, DY0, roofZ(-16) - 0.6)]
v.face(3, front, (0, -1, 0), fill=(12, 2, 8))
v.face(3, [(-16, DY1, 0), (-16, DY0, 0), (-16, DY0, roofZ(-16) - 0.6), (-16, DY1, roofZ(-16) - 0.6)], (-1, 0, 0), fill=(14, 3, 8))
v.face(3, [(4, DY0, 0), (4, DY1, 0), (4, DY1, roofZ(4) - 0.6), (4, DY0, roofZ(4) - 0.6)], (1, 0, 0), fill=(14, 3, 8))
for xa, xb in ((-18.5, -6.0), (-6.0, 7.0)):                # the roof's two wings, overhanging
    za, zb = roofZ(xa), roofZ(xb)
    q = [(xa, DY0 - 2.0, za), (xb, DY0 - 2.0, zb), (xb, DY1 + 1.5, zb), (xa, DY1 + 1.5, za)]
    n_ = np.cross(np.array(q[1]) - np.array(q[0]), np.array(q[3]) - np.array(q[0]))
    v.face(4, q, n_ if n_[2] > 0 else -n_, fill=(16, 3, 10))
    v.face(4, q[::-1], -(n_ if n_[2] > 0 else -n_), fill=(16, 3, 10))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((-18.5, DY0 - 2.0, roofZ(-18.5))), P((-6.0, DY0 - 2.0, roofZ(-6.0))), P((7.0, DY0 - 2.0, roofZ(7.0)))], PINK, 2.6, 11)
rw = random.Random(4)
for x in np.arange(-15.0, 3.6, 1.7):                       # the glass front: mullions, warm panes, people inside
    ztop = roofZ(x) - 0.8
    v.line3d((x, DY0 - 0.03, 0.1), (x, DY0 - 0.03, ztop), dim(ORANGE, 0.5), 1.0, 3, steps=4)
    if rw.random() < 0.7:
        q = [P((x + 0.15, DY0 - 0.02, 1.2)), P((x + 1.55, DY0 - 0.02, 1.2)), P((x + 1.55, DY0 - 0.02, 4.2)), P((x + 0.15, DY0 - 0.02, 4.2))]
        ad.polygon(q, fill=dim(ORANGE, rw.uniform(0.35, 0.55))); gd.polygon(q, fill=dim(ORANGE, 0.22))
        if rw.random() < 0.4:                              # a diner at the counter, in silhouette
            cx_ = x + rw.uniform(0.5, 1.2); hb = P((cx_, DY0 - 0.01, 2.6)); ht = P((cx_, DY0 - 0.01, 3.6)); r_ = v.px(0.28, (cx_, DY0, 3))
            ad.ellipse([ht[0] - r_, ht[1] - r_, ht[0] + r_, ht[1] + r_], fill=(30, 8, 8))
            ad.polygon([(hb[0] - r_ * 1.5, hb[1] + r_ * 2.5), (hb[0] + r_ * 1.5, hb[1] + r_ * 2.5), (hb[0] + r_, ht[1] + r_), (hb[0] - r_, ht[1] + r_)], fill=(30, 8, 8))
JX0, JX1, JZ0, JZ1 = -8.0, -6.7, 1.0, 3.3                  # a jukebox glowing through one pane: an arched cabinet, bubble tubes
jc, jr = (JX0 + JX1) / 2, (JX1 - JX0) / 2
def jP(x, z): return P((x, DY0 - 0.015, z))
cab = [jP(JX0, JZ0), jP(JX1, JZ0), jP(JX1, JZ1)] + [jP(jc + jr * math.cos(a), JZ1 + jr * 1.1 * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [jP(JX0, JZ1)]
ad.polygon(cab, fill=(26, 6, 10)); gd.polygon(cab, fill=(90, 34, 24))
for k, f in enumerate((1.0, 0.72, 0.44)):                  # nested arches of light, pink outside to orange in
    arch = [jP(jc + jr * f * math.cos(a), JZ1 + jr * f * 1.1 * math.sin(a)) for a in np.linspace(0, math.pi, 16)]
    arch = [jP(jc + jr * f, JZ0 + 0.3 + 0.25 * k)] + arch + [jP(jc - jr * f, JZ0 + 0.3 + 0.25 * k)]
    v.tube(arch, hue(k / 2), 1.4, 6, dimGlow=1.0)
for k in range(3):                                         # the grille and the record window
    v.tube([jP(JX0 + 0.25, JZ0 + 0.3 + 0.25 * k), jP(JX1 - 0.25, JZ0 + 0.3 + 0.25 * k)], dim(ORANGE, 0.7), 0.8, 3)
wq = jP(jc, JZ1 - 0.2); wr = v.px(0.28, (jc, DY0, JZ1))
ad.ellipse([wq[0] - wr, wq[1] - wr * 0.6, wq[0] + wr, wq[1] + wr * 0.6], fill=(255, 210, 160))
hd.ellipse([wq[0] - wr * 8, wq[1] - wr * 8, wq[0] + wr * 8, wq[1] + wr * 8], fill=(110, 40, 40))
v.line3d((-16, DY0 - 0.04, 4.9), (4, DY0 - 0.04, 4.9), dim(RED, 0.7), 1.2, 5, steps=10)
v.line3d((-16, DY0 - 0.04, 0.9), (4, DY0 - 0.04, 0.9), dim(RED, 0.6), 1.0, 4, steps=10)
hd.polygon([P((-16, DY0 - 0.1, 0)), P((4, DY0 - 0.1, 0)), P((6, 20, 0)), P((-18, 20, 0))], fill=(70, 26, 20))   # its light on the ground
# ---- the starburst sign on its pole ----
SPX, SPY, SPH = -11.0, 26.0, 16.0
v.line3d((SPX, SPY, 0), (SPX, SPY, SPH), dim(RED, 0.8), 2.0, 6, steps=6)
sc_ = np.array((SPX, SPY, SPH)); sq = P(sc_)
for k in range(12):
    a = k * math.pi / 6; L = 3.0 if k % 2 == 0 else 1.8
    v.line3d(sc_, sc_ + (L * math.cos(a), 0, L * math.sin(a)), hue(k / 11), 2.0, 8, steps=6)
    tq = P(sc_ + (L * math.cos(a), 0, L * math.sin(a))); gd.ellipse([tq[0] - 4 * S, tq[1] - 4 * S, tq[0] + 4 * S, tq[1] + 4 * S], fill=dim(hue(k / 11), 0.9))
sr_ = v.px(0.6, sc_)
gd.ellipse([sq[0] - sr_ * 1.5, sq[1] - sr_ * 1.5, sq[0] + sr_ * 1.5, sq[1] + sr_ * 1.5], fill=(255, 210, 180)); ad.ellipse([sq[0] - sr_, sq[1] - sr_, sq[0] + sr_, sq[1] + sr_], fill=WHITE)
hd.ellipse([sq[0] - sr_ * 9, sq[1] - sr_ * 9, sq[0] + sr_ * 9, sq[1] + sr_ * 9], fill=(120, 40, 50))

# ---- two finned cars parked out front, chrome lines, tail fins, white-wall wheels ----
CY0, CY1 = 22.4, 24.3
CARS = [(-17.5, -12.6), (-6.4, -1.5)]
for xa, xb in CARS:                                        # nose at xa (towards the sign), tail fins at xb
    L = xb - xa
    v.box(6, xa, xb, CY0, CY1, 0.35, 1.05, fill=(14, 3, 9))
    cab = [(xa + 0.30 * L, 1.05), (xa + 0.42 * L, 1.65), (xa + 0.72 * L, 1.65), (xa + 0.86 * L, 1.05)]   # the cabin, its glass raked
    for y_, sg in ((CY0 + 0.15, -1), (CY1 - 0.15, 1)):
        v.face(6, [(x, y_, z) for x, z in cab], (0, sg, 0), fill=(16, 4, 10))
    for (x0, z0), (x1, z1) in zip(cab[:-1], cab[1:]):
        n_ = (-(z1 - z0), 0, x1 - x0)
        v.face(6, [(x0, CY0 + 0.15, z0), (x1, CY0 + 0.15, z1), (x1, CY1 - 0.15, z1), (x0, CY1 - 0.15, z0)], n_, fill=(18, 5, 12))
    for y_, sg in ((CY0, -1), (CY1, 1)):                    # the fins, sweeping up at the tail
        v.face(6, [(xb - 1.5, y_, 1.05), (xb, y_, 1.05), (xb + 0.15, y_, 1.75)], (0, sg, 0), fill=(16, 4, 10))
v.render_faces(); ad, gd = v.ad, v.gd
for xa, xb in CARS:
    L = xb - xa
    v.line3d((xa, CY0 - 0.02, 0.75), (xb, CY0 - 0.02, 0.75), mix(PINK, WHITE, 0.4), 1.2, 5, steps=8)   # the chrome side spear
    for wx in (xa + 0.2 * L, xa + 0.8 * L):               # wheels: a dark tyre, a white wall, a hub
        wc = np.array((wx, CY0 - 0.03, 0.35))
        rim_ = [P(wc + (0.42 * math.cos(a), 0, 0.42 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 28)]
        ad.polygon(rim_, fill=(8, 2, 4)); v.tube(rim_, dim(ORANGE, 0.7), 1.0, 4)
        v.tube([P(wc + (0.22 * math.cos(a), 0, 0.22 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 20)], mix(ORANGE, WHITE, 0.5), 0.9, 3)
    for y_ in (CY0 + 0.3, CY1 - 0.3):                      # headlights and tail lights
        hq = P((xa - 0.02, y_, 0.85)); tq = P((xb + 0.1, y_, 1.25)); r_ = v.px(0.17, (xa, y_, 0.85))
        gd.ellipse([hq[0] - r_ * 1.8, hq[1] - r_ * 1.8, hq[0] + r_ * 1.8, hq[1] + r_ * 1.8], fill=(150, 90, 70)); ad.ellipse([hq[0] - r_, hq[1] - r_, hq[0] + r_, hq[1] + r_], fill=(255, 225, 200))
        gd.ellipse([tq[0] - r_ * 1.8, tq[1] - r_ * 1.8, tq[0] + r_ * 1.8, tq[1] + r_ * 1.8], fill=dim(RED, 0.7)); ad.ellipse([tq[0] - r_, tq[1] - r_, tq[0] + r_, tq[1] + r_], fill=mix(RED, WHITE, 0.3))
    hd.polygon([P((xa - 0.1, CY0 + 0.3, 0.2)), P((xa - 0.1, CY1 - 0.3, 0.2)), P((xa - 6, CY1 + 1, 0)), P((xa - 6, CY0 - 1, 0))], fill=(60, 24, 20))

# ---- the drive-in's arrow sign: a bent arrow full of chasing bulbs, pointing in ----
AX, AY = (12.0, 14.0) if MODE == 'tall' else (27.0, 24.0)
arrow = [(0.0, 11.0), (2.2, 11.0), (2.2, 5.2), (0.6, 3.6), (1.6, 3.6), (-1.6, 0.6), (-2.6, 4.8), (-1.6, 4.0), (0.0, 5.6)]   # x, z in its own plane
A3 = [(AX + x, AY, z) for x, z in arrow]
v.rod(7, (AX + 1.1, AY + 0.2, 0), (AX + 1.1, AY + 0.2, 4.0), 0.12, fill=(12, 2, 6))
v.face(7, A3, (0, -1, 0), fill=(16, 3, 10))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P(p) for p in A3 + [A3[0]]], RED, 2.0, 9)
rb = random.Random(5)
per = 0.0
for a_, b_ in zip(A3, A3[1:] + [A3[0]]):                   # bulbs every half unit round its edge, inset a little
    a_, b_ = np.array(a_), np.array(b_); n = max(1, int(np.linalg.norm(b_ - a_) / 0.5))
    for i in range(n):
        p_ = a_ + (b_ - a_) * (i / n); p_ = p_ + (np.array((AX - 0.2, AY - 0.02, 5.5)) - p_) * 0.09
        q = P(p_); r_ = v.px(0.11, p_); on = (int(per / 0.5) % 3) != 0; per += 0.5
        c = mix(ORANGE, (255, 230, 190), 0.5) if on else dim(ORANGE, 0.35)
        ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=c)
        if on: gd.ellipse([q[0] - r_ * 2.5, q[1] - r_ * 2.5, q[0] + r_ * 2.5, q[1] + r_ * 2.5], fill=dim(ORANGE, 0.8))

# ---- the flying saucer gliding over, a lens with a dome, lights round its rim ----
UC = np.array((2.0, 62.0, 33.0)) if MODE == 'tall' else np.array((-26.0, 70.0, 22.0)); UR = 8.0
ringU = [UC + (UR * math.cos(a), UR * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
for i in range(32):                                       # the lens: two shallow cones, smooth (no seams)
    a_, b_ = ringU[i], ringU[(i + 1) % 32]
    for apex, sg in ((UC + (0, 0, 1.6), 1), (UC + (0, 0, -1.3), -1)):
        nn = (a_ + b_) / 2 - UC; nn[2] = sg * 4.0
        v.face(5, [a_, b_, apex], nn, seams=False, fill=(14, 2, 8) if sg > 0 else (10, 2, 6))
v.sphere(5, UC + (0, 0, 1.2), 2.8, n=8, scale=(1, 1, 0.75), fill=(20, 5, 12))
v.render_faces(); ad, gd = v.ad, v.gd
rim = [P(UC + (UR * math.cos(a), UR * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 80)]
v.tube(rim, mix(PINK, WHITE, 0.3), 2.0, 9)
for k in range(9):
    a = math.pi * (1.05 + 0.9 * k / 8)
    lq = P(UC + (UR * math.cos(a), UR * math.sin(a), -0.3))
    gd.ellipse([lq[0] - 7 * S, lq[1] - 5 * S, lq[0] + 7 * S, lq[1] + 5 * S], fill=hue(k / 8)); ad.ellipse([lq[0] - 3 * S, lq[1] - 2 * S, lq[0] + 3 * S, lq[1] + 2 * S], fill=mix(hue(k / 8), WHITE, 0.5))
beam = [P(UC + (-2.5, 0, -1.2)), P(UC + (2.5, 0, -1.2)), P((UC[0] + 7, UC[1], 0)), P((UC[0] - 7, UC[1], 0))]
hd.polygon(beam, fill=(70, 30, 30))
bm = Image.new('L', (v.WS, v.HS)); ImageDraw.Draw(bm).polygon(beam, fill=255)   # the tractor beam: a pale cone, brightest under the saucer
fade = np.clip((np.arange(v.HS)[:, None] - beam[0][1]) / max(1, beam[2][1] - beam[0][1]), 0, 1)
bmA = (np.asarray(bm, np.float32) / 255 * (0.32 * (1 - fade) ** 1.3 + 0.04)).astype(np.float32)
artA = np.asarray(v.art, np.float32); col_ = np.array(mix(PINK, WHITE, 0.45), np.float32)
v.art = Image.fromarray(np.clip(artA + bmA[..., None] * col_, 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad
for e0, e1 in ((beam[0], beam[3]), (beam[1], beam[2])):
    v.tube([e0, (e0[0] + (e1[0] - e0[0]) * 0.7, e0[1] + (e1[1] - e0[1]) * 0.7)], dim(PINK, 0.6), 0.8, 4, dimGlow=0.5)
CW = UC + (0.6, 0, -UC[2] * 0.45)                           # a cow caught in it, legs dangling, turning as it rises
cq = P(CW); u_ = v.px(1.7, CW); tilt = math.radians(-18)
def cw(x, y): return (cq[0] + u_ * (x * math.cos(tilt) - y * math.sin(tilt)), cq[1] + u_ * (x * math.sin(tilt) + y * math.cos(tilt)))
body = [cw(x, y) for x, y in ((-1.3, -0.45), (0.9, -0.55), (1.15, -0.2), (1.1, 0.4), (-1.2, 0.45), (-1.45, 0.0))]
head = [cw(x, y) for x, y in ((1.05, -0.5), (1.75, -0.75), (2.0, -0.45), (1.75, 0.05), (1.2, 0.0))]
ad.polygon(body, fill=(22, 6, 10)); ad.polygon(head, fill=(22, 6, 10))
v.tube(body + [body[0]], mix(PINK, WHITE, 0.25), 1.2, 6); v.tube(head + [head[0]], mix(PINK, WHITE, 0.25), 1.2, 6)
for lx, sw in ((-1.0, -0.15), (-0.6, 0.1), (0.5, -0.1), (0.85, 0.2)):   # dangling legs
    v.tube([cw(lx, 0.42), cw(lx + sw, 1.15)], mix(PINK, WHITE, 0.25), 1.2, 5)
v.tube([cw(1.65, -0.72), cw(1.55, -1.05)], mix(ORANGE, WHITE, 0.3), 1.0, 4); v.tube([cw(1.85, -0.68), cw(2.05, -0.95)], mix(ORANGE, WHITE, 0.3), 1.0, 4)
v.tube([cw(-1.4, 0.0), cw(-1.85, 0.6)], mix(PINK, WHITE, 0.25), 1.0, 4)   # its tail
for sx, sy in ((-0.4, -0.1), (0.3, 0.15)):                 # its patches
    pq = cw(sx, sy); ad.ellipse([pq[0] - u_ * 0.3, pq[1] - u_ * 0.2, pq[0] + u_ * 0.3, pq[1] + u_ * 0.2], outline=dim(PINK, 0.6), width=S)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ATOMIC AGE', 'Righteous-Regular.ttf', 120, 105, 'stripe', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_AA.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'AA')
