# EPIC 88's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a grand piano alone on a dark stage under one spotlight, its lid raised, its keys glowing,
# light rising off the strings into the dark, a bench), now built in depth (neon3d.py): a concert grand seen from the
# audience's side, its case curving in along the bentside to the rounded tail, the lid up on its prop, the strings
# lit under it, the keyboard's eighty-eight keys, the music desk, three legs, the lyre and pedals, the bench, all on
# a stage floor in the spotlight's cone. Our own model: no maker's piano copied.
#
#   python3 -I tools/expansion_art/epic883d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (3.3, -2.6, 2.9), (0.62, 1.05, 0.75)         # metres; from the audience's side, a little above
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1320, 600, 690)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 860, 2330, 250, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (26, 5, 12), (y / HS) ** 2))
R = random.Random(83)

# ---- the stage: a grid floor, the spotlight's pool ----
def fadeLine(a, b, col, w, gw, n):                       # a grid line broken into pieces, fading with distance from the piano
    a, b = np.array(a, float), np.array(b, float)
    for k in range(n):
        p0, p1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        m = (p0 + p1) / 2; d = math.hypot(m[0] - 0.8, m[1] - 1.2)
        f = math.exp(-max(0.0, d - 1.5) / 2.6)
        if f > 0.03: v.line3d(p0, p1, dim(col, f), w, gw, steps=2, dimGlow=0.4 * f)
for i in np.arange(-14.0, 14.01, 0.5):
    fadeLine((i, -3.0, 0), (i, 16.0, 0), dim(GRIDC, 0.6), 1.0, 3, 38)
for j in np.arange(-3.0, 16.01, 0.5):
    fadeLine((-14.0, j, 0), (14.0, j, 0), dim(GRIDC, 0.55), 1.0, 2, 56)
pool = [P((0.78 + 2.0 * math.cos(a), 1.1 + 2.4 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 60)]
hd.polygon(pool, fill=(110, 40, 40))
SPOT = np.array((0.9, 0.9, 7.5))                           # the spotlight's cone, from high above
top_ = P(SPOT); cone = [P((0.78 + 2.0 * math.cos(a), 1.1 + 2.4 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 40)]
xs_ = [q[0] for q in cone]; lft, rgt = cone[int(np.argmin(xs_))], cone[int(np.argmax(xs_))]
beam = Image.new('L', (WS, HS)); ImageDraw.Draw(beam).polygon([(top_[0] - 30 * S, top_[1]), (top_[0] + 30 * S, top_[1]), rgt, lft], fill=255)
beamA = np.asarray(beam.filter(ImageFilter.GaussianBlur(14 * S)), np.float32) / 255 * 0.16
artA = np.asarray(v.art, np.float32)
v.art = Image.fromarray(np.clip(artA + beamA[..., None] * np.array((255, 150, 140), np.float32), 0, 255).astype(np.uint8)); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the piano: drawn by one function, so it can be drawn again from below the floor for its reflection ----
ZB, ZT = 0.62, 1.0                                         # the case's bottom and top
def piano(v):
    P, ad, gd, hd, S = v.proj, v.ad, v.gd, v.hd, v.S
    OUT_ = [(0.0, 0.0), (1.55, 0.0), (1.55, 0.72), (1.47, 1.02), (1.3, 1.32), (1.15, 1.66), (1.08, 2.0), (1.0, 2.34),
            (0.86, 2.58), (0.62, 2.72), (0.34, 2.7), (0.12, 2.58), (0.02, 2.4), (0.0, 2.15)]
    def smooth(pts, n=6):                                      # round the bentside and tail with a Catmull-Rom curve
        res = [pts[0], pts[1]]
        for i in range(1, len(pts) - 2):
            p0, p1, p2, p3 = map(np.array, (pts[i - 1], pts[i], pts[i + 1], pts[i + 2]))
            for t in np.linspace(0, 1, n + 1)[1:]:
                res.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
        res.append(pts[-1]); return res
    OUTL = smooth(OUT_ + [(0.0, 0.0)])[:-1]
    # legs, lyre, then the case over them
    for lx, ly in ((0.12, 0.12), (1.43, 0.12), (0.5, 2.42)):
        v.cyl(1, (lx, ly, 0), (lx, ly, ZB), 0.055, n=10, fill=(12, 2, 8))
        v.cyl(1, (lx, ly, 0), (lx, ly, 0.05), 0.08, n=10, fill=(14, 3, 9))          # the casters' cups
    v.box(1, 0.72, 0.84, 0.36, 0.42, 0.1, ZB, fill=(12, 2, 8))                    # the lyre
    v.box(1, 0.66, 0.9, 0.34, 0.44, 0.06, 0.1, fill=(14, 3, 9))
    v.render_faces(); ad, gd = v.ad, v.gd
    for k in range(3):                                         # the pedals
        px = 0.7 + 0.07 * k
        v.line3d((px, 0.34, 0.08), (px + 0.005, 0.22, 0.07), dim(ORANGE, 0.9), 2.0, 6, steps=4)
    # the lid, up on its prop: hinged along the straight (bass) side, its curved edge raised towards us
    LA = math.radians(42)
    def lidP(x, y): return (-(x - 0.0) * 0.0 + x * math.cos(LA), y, ZT + 0.02 + x * math.sin(LA))
    LIDL = [lidP(x, y) for x, y in OUTL]
    v.face(4, LIDL, None, fill=(16, 3, 10))
    v.face(4, LIDL[::-1], None, fill=(16, 3, 10))
    v.render_faces(); ad, gd = v.ad, v.gd
    v.tube([P(p) for p in LIDL] + [P(LIDL[0])], dim(ORANGE, 0.95), 2.0, 9)
    nb = len(OUTL)
    for i in range(nb):                                        # the rim: its sides, smooth (no seams)
        a_, b_ = OUTL[i], OUTL[(i + 1) % nb]
        q = [(a_[0], a_[1], ZB), (b_[0], b_[1], ZB), (b_[0], b_[1], ZT), (a_[0], a_[1], ZT)]
        nx, ny = (b_[1] - a_[1]), -(b_[0] - a_[0])
        v.face(2, [q[0], q[1], q[2]], (nx, ny, 0), seams=False, fill=(14, 3, 9)); v.face(2, [q[0], q[2], q[3]], (nx, ny, 0), seams=False, fill=(14, 3, 9))
    v.face(2, [(x, y, ZB) for x, y in OUTL][::-1], (0, 0, -1), fill=(10, 2, 6))
    v.face(2, [(x, y, ZT - 0.12) for x, y in OUTL], (0, 0, 1), fill=(18, 4, 11))        # the soundboard, inside
    KB0, KB1 = -0.42, 0.0                                      # the keyboard's bed, out in front
    v.box(2, -0.06, 1.61, KB0, 0.02, ZB + 0.02, 0.72, fill=(12, 2, 8))
    v.box(2, -0.06, 0.0, KB0, 0.02, 0.72, 0.84, fill=(14, 3, 9)); v.box(2, 1.55, 1.61, KB0, 0.02, 0.72, 0.84, fill=(14, 3, 9))   # the cheeks
    v.box(2, 0.0, 1.55, -0.02, 0.06, 0.74, 0.92, fill=(12, 2, 8))                  # the fallboard behind the keys
    v.render_faces(); ad, gd = v.ad, v.gd
    # the rim's lit edges (the top and bottom lines round the case)
    v.tube([P((x, y, ZT)) for x, y in OUTL] + [P((OUTL[0][0], OUTL[0][1], ZT))], mix(PINK, WHITE, 0.3), 2.2, 10)
    v.tube([P((x, y, ZB)) for x, y in OUTL] + [P((OUTL[0][0], OUTL[0][1], ZB))], dim(PINK, 0.7), 1.4, 6)
    # the strings under the lid, lit, light rising off them
    rs = random.Random(5)
    for k in range(44):
        u = k / 43                                             # bass at x 0.08, treble at x 1.45
        x0 = 0.08 + 1.37 * u
        ylen = 2.55 - 1.9 * u ** 0.8                           # the bass strings run to the tail, the treble ones short
        x1 = x0 * 0.85 + 0.25 * (1 - u)                        # the bass strings fan across the treble
        ya, yb = 0.3, 0.3 + ylen * 0.92
        col = hue(u)
        v.line3d((x0, ya, ZT - 0.11), (x1, yb, ZT - 0.11), dim(col, 0.75), 0.8, 3, steps=6, dimGlow=0.5)
        if k % 3 == 0:                                         # light rising off them into the dark
            a_, b_ = P((x0 * 0.5 + x1 * 0.5, (ya + yb) / 2, ZT)), P((x0 * 0.5 + x1 * 0.5, (ya + yb) / 2, ZT + 1.6 + rs.random()))
            hd.line([a_, b_], fill=dim(col, 0.75), width=16 * S)
            gd.line([a_, b_], fill=dim(col, 0.18), width=2 * S)
    v.tube([P((0.06, 0.32, ZT - 0.11)), P((1.5, 0.32, ZT - 0.11))], dim(ORANGE, 0.6), 1.2, 4)   # the frame's front bar
    # the keys: white keys as lit strips, black keys between
    nW = 52; KW = 1.55 / nW
    kt = 0.78
    for i in range(nW):
        x0, x1 = i * KW + 0.002, (i + 1) * KW - 0.002
        q = [P((x0, KB0 + 0.08, kt)), P((x1, KB0 + 0.08, kt)), P((x1, -0.02, kt)), P((x0, -0.02, kt))]
        ad.polygon(q, fill=mix((70, 26, 30), (230, 170, 160), 0.5 + 0.5 * math.sin(i * 0.4)) if False else (205, 150, 145))
        gd.polygon(q, fill=dim(hue(i / (nW - 1)), 0.35))
        v.tube([q[0], q[1]], dim(hue(i / (nW - 1)), 0.9), 1.0, 3)                  # each key's lit front
    blackOf = [1, 1, 0, 1, 1, 1, 0]                            # a black key after these white keys, octave by octave (from A)
    for i in range(nW - 1):
        if blackOf[(i + 5) % 7] and i > 0 or i == 0:
            if (i + 5) % 7 in (2, 6): continue
            xc = (i + 1) * KW; w = KW * 0.32
            for zz, fillc in ((kt + 0.012, (16, 3, 8)),):
                q = [P((xc - w, KB0 + 0.17, zz)), P((xc + w, KB0 + 0.17, zz)), P((xc + w, -0.02, zz)), P((xc - w, -0.02, zz))]
                ad.polygon(q, fill=fillc)
    v.tube([P((0, KB0 + 0.08, kt)), P((1.55, KB0 + 0.08, kt))], mix(PINK, WHITE, 0.5), 1.4, 6)
    v.tube([P((-0.06, KB0, ZB + 0.02)), P((1.61, KB0, ZB + 0.02))], dim(PINK, 0.8), 1.4, 6)
    # the music desk, leaning back over the keys
    v.face(4, [(0.25, 0.12, ZT + 0.0), (1.3, 0.12, ZT + 0.0), (1.3, 0.24, ZT + 0.32), (0.25, 0.24, ZT + 0.32)], (0, -1, 0.35), fill=(14, 3, 9))
    # the bench
    v.box(5, 0.3, 1.05, -0.86, -0.56, 0.42, 0.5, fill=(14, 3, 9))
    for bx, by in ((0.34, -0.82), (1.01, -0.82), (0.34, -0.6), (1.01, -0.6)):
        v.box(5, bx - 0.025, bx + 0.025, by - 0.025, by + 0.025, 0.0, 0.42, fill=(12, 2, 8))
    v.render_faces(); ad, gd = v.ad, v.gd
    v.line3d((1.32, 1.05, ZT), lidP(1.05, 1.0), dim(ORANGE, 0.7), 1.2, 5, steps=4)
    # the pianist on the bench, playing: one smooth silhouette (our own), dark, rimmed in neon, the tailcoat over the bench
    HIP = np.array((0.7, -0.72, 0.53)); hq = P(HIP); m_ = v.px(1.0, HIP)
    FIG = [(-0.12, 0.06), (-0.18, -0.12), (-0.18, -0.32), (-0.12, -0.5), (-0.05, -0.58), (-0.01, -0.62), (-0.04, -0.68), (-0.04, -0.76),
           (0.02, -0.83), (0.09, -0.82), (0.13, -0.75), (0.12, -0.67), (0.08, -0.62), (0.16, -0.57), (0.23, -0.49), (0.28, -0.35),
           (0.42, -0.29), (0.49, -0.27), (0.48, -0.22), (0.31, -0.23), (0.2, -0.27), (0.14, -0.22), (0.13, -0.06), (0.34, -0.03),
           (0.45, 0.0), (0.47, 0.38), (0.54, 0.45), (0.43, 0.47), (0.38, 0.06), (0.1, 0.09), (-0.03, 0.22), (-0.16, 0.2)]
    def sm(pts, n=5):                                      # a closed Catmull-Rom curve through the points
        out_ = []; L = len(pts)
        for a in range(L):
            p0, p1, p2, p3 = (np.array(pts[(a + d) % L]) for d in (-1, 0, 1, 2))
            for t in np.linspace(0, 1, n, endpoint=False):
                out_.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        return out_
    fq = [(hq[0] + m_ * x, hq[1] + m_ * y) for x, y in sm(FIG)]
    ad.polygon(fq, fill=(20, 4, 10)); gd.polygon(fq, fill=(0, 0, 0))
    v.tube(fq + [fq[0]], mix(PINK, WHITE, 0.35), 1.6, 7)
    v.tube([(hq[0] + m_ * x, hq[1] + m_ * y) for x, y in ((0.03, -0.8), (-0.02, -0.74), (-0.01, -0.68))], dim(PINK, 0.6), 1.0, 3)   # the hair's edge
    v.tube([(hq[0] + m_ * x, hq[1] + m_ * y) for x, y in ((0.14, -0.55), (0.13, -0.42), (0.15, -0.3))], dim(ORANGE, 0.5), 1.0, 3)   # the coat's lapel
    v.tube([(hq[0] + m_ * x, hq[1] + m_ * y) for x, y in ((-0.08, 0.02), (-0.12, 0.17))], dim(ORANGE, 0.5), 1.0, 3)                    # the split of the tails
    # notes rising off the strings with the light
    rn = random.Random(31)
    for k in range(9):
        t_ = k / 8; c3 = np.array((0.3 + 1.0 * rn.random(), 0.7 + 1.2 * rn.random(), ZT + 0.3 + 1.25 * t_))
        q = P(c3); sz = v.px(0.042 * (1 - 0.3 * t_), c3)
        col = hue(rn.random()); hd_ = sz * 0.75
        if q[1] < 330 * S: continue                        # none over the title
        gd.ellipse([q[0] - sz * 1.3, q[1] - sz * 1.3, q[0] + sz * 1.3, q[1] + sz * 1.3], fill=dim(col, 0.5))
        ad.ellipse([q[0] - sz, q[1] - hd_ * 0.75, q[0] + sz, q[1] + hd_ * 0.75], fill=mix(col, WHITE, 0.4))   # the note's head
        ad.line([(q[0] + sz * 0.9, q[1]), (q[0] + sz * 0.9, q[1] - sz * 3.4)], fill=mix(col, WHITE, 0.4), width=max(1, int(sz * 0.3)))
        if k % 2: ad.line([(q[0] + sz * 0.9, q[1] - sz * 3.4), (q[0] + sz * 2.0, q[1] - sz * 2.3)], fill=mix(col, WHITE, 0.4), width=max(1, int(sz * 0.3)))


# the polished stage: the piano seen from a camera below the floor, its picture turned over about the eye line
MC, MT = (CAM[0], CAM[1], -CAM[2]), (TARGET[0], TARGET[1], -TARGET[2])
mv = View(g, v.W, v.H, S, MC, MT, v.FOC / S, v.CX / S, v.CY / S, hue0=v.hue0)
piano(mv)
down = np.asarray(mv.render(), np.float32)
rows = np.clip((2 * v.CY - np.arange(HS)).astype(int), 0, HS - 1)
mirror = down[rows] * (np.arange(HS)[:, None, None] < 2 * v.CY)
mirror = Image.fromarray(np.clip(mirror * 0.3, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5 * S))
v.art = ImageChops.add(v.art, mirror); v.ad = ImageDraw.Draw(v.art); ad = v.ad
piano(v); ad, gd = v.ad, v.gd
for _ in range(110):                                       # dust drifting in the beam
    t_ = R.random(); a = R.uniform(0, 2 * math.pi)
    p_ = SPOT * (1 - t_) + np.array((0.78 + 1.6 * t_ * math.cos(a) * R.random(), 1.1 + 1.9 * t_ * math.sin(a) * R.random(), 0)) * t_
    q = P(p_); ad.point(q, fill=dim(WHITE, R.uniform(0.25, 0.7)))
# a chandelier hanging in the dark: tiers of crystal on rings, its chain up out of sight
CH = np.array((-2.41, 1.43, 1.71)) if MODE == 'tall' else np.array((-2.2, 1.6, 1.45))
cq_ = P(CH + (0, 0, 0.35)); v.tube([cq_, (cq_[0], 0)], dim(ORANGE, 0.6), 1.0, 4)      # its chain, straight up out of sight
rc = random.Random(12)
for tier, (rr, dz) in enumerate(((0.42, 0.0), (0.3, 0.16), (0.17, 0.3))):
    ring = [P(CH + (rr * math.cos(a), rr * math.sin(a), dz)) for a in np.linspace(0, 2 * math.pi, 50)]
    v.tube(ring, mix(ORANGE, WHITE, 0.3), 1.3, 7)
    for a in np.linspace(0, 2 * math.pi, 14 - 3 * tier, endpoint=False):     # crystal drops hanging off each ring
        top3 = CH + (rr * math.cos(a), rr * math.sin(a), dz); bot3 = top3 + (0, 0, -0.1 - 0.05 * rc.random())
        v.tube([P(top3), P(bot3)], dim(PINK, 0.7), 0.8, 3)
        q = P(bot3); r_ = max(1.2 * S, v.px(0.018, bot3))
        gd.ellipse([q[0] - r_ * 3, q[1] - r_ * 3, q[0] + r_ * 3, q[1] + r_ * 3], fill=dim(hue(rc.random()), 0.7)); ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(255, 230, 215))
    for a in np.linspace(0, 2 * math.pi, 6, endpoint=False):                 # arms up to the stem
        v.tube([P(CH + (rr * math.cos(a), rr * math.sin(a), dz)), P(CH + (0, 0, dz + 0.18))], dim(ORANGE, 0.5), 0.8, 3)
cq = P(CH + (0, 0, 0.12)); hd.ellipse([cq[0] - 90 * S, cq[1] - 90 * S, cq[0] + 90 * S, cq[1] + 90 * S], fill=(110, 50, 40))

def curtain(x0, x1, inward):                               # a velvet curtain drawn back to the side: folds as dark bands with lit crests
    rcu = random.Random(int(x0))
    n = 7; w_ = (x1 - x0) / n
    for k in range(n):
        xa = x0 + k * w_; sway = (k / (n - 1)) if inward > 0 else (1 - k / (n - 1))
        pts_l, pts_r = [], []
        for y in np.linspace(0, HS, 40):
            t_ = y / HS; bow = inward * sway * 26 * S * math.sin(math.pi * min(1, t_ * 1.25)) * (1 - t_) ** 0.3
            pts_l.append((xa + bow, y)); pts_r.append((xa + w_ + bow, y))
        ad.polygon(pts_l + pts_r[::-1], fill=mix((28, 4, 10), (60, 10, 20), 0.5 + 0.5 * math.sin(k * 1.9)))
        gd.polygon(pts_l + pts_r[::-1], fill=(0, 0, 0))
        crest = [((a[0] + b[0]) / 2, a[1]) for a, b in zip(pts_l, pts_r)]
        v.tube(crest, dim(mix(RED, PINK, rcu.random()), 0.55), 1.0, 5)
    edge = [(x1 if inward > 0 else x0, y) for y in np.linspace(0, HS, 8)]
    v.tube(edge, dim(PINK, 0.8), 1.4, 7)

def seats(x0, x1, ytop, scale):                            # the first row of the audience: seat backs and a few heads, in silhouette
    rsx = random.Random(77); w_ = 118 * S * scale; x = x0
    while x < x1:
        top = ytop + rsx.uniform(-3, 3) * S
        back = [(x + 6 * S * scale, HS), (x + 6 * S * scale, top + 22 * S * scale), (x + w_ * 0.5, top), (x + w_ - 6 * S * scale, top + 22 * S * scale), (x + w_ - 6 * S * scale, HS)]
        ad.polygon(back, fill=(10, 2, 6)); gd.polygon(back, fill=(0, 0, 0))
        v.tube(back[1:4], dim(RED, 0.55), 1.0, 4)
        if rsx.random() < 0.8:                            # someone sitting there, watching
            hx = x + w_ * rsx.uniform(0.38, 0.62); hy = top - 18 * S * scale; hr_ = 24 * S * scale
            ad.ellipse([hx - hr_, hy - hr_ * 1.15, hx + hr_, hy + hr_ * 1.15], fill=(12, 2, 7)); gd.ellipse([hx - hr_, hy - hr_ * 1.15, hx + hr_, hy + hr_ * 1.15], fill=(0, 0, 0))
            ad.arc([hx - hr_, hy - hr_ * 1.15, hx + hr_, hy + hr_ * 1.15], 200, 340, fill=dim(PINK, 0.55), width=int(1.4 * S))
        x += w_

if MODE == 'tall':
    curtain(0, 96 * S, 1); curtain(WS - 96 * S, WS, -1)
    seats(-40 * S, WS + 40 * S, HS - 118 * S, 1.2)
else:
    curtain(WS - 110 * S, WS, -1)
    seats(1800 * S, WS - 90 * S, HS - 78 * S, 0.8)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('EPIC 88', 'AbrilFatface-Regular.ttf', 150, 100, 'carved', spacing=10)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_EP.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'EP')
