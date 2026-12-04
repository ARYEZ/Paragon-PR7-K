# LAST DAY's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a sealed city of the 1970s future: domes linked by tubes and a monorail, a glowing
# sun-disc over its heart, overgrown ruins outside), now built in depth (neon3d.py): the domes as
# lattices of glass panes (the pyramid taken out at the owner's word), the monorail on its pylons with a capsule train, broken columns and
# vines on the plain in front. Our own city: no film's city, set or shot copied.
#
#   python3 -I tools/expansion_art/lastday3d.py <fonts folder> <out folder> [tall|wide]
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


CAM, TARGET = (0.0, -20.0, 3.0), (0.0, 100.0, 3.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 900)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 460, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((14, 3, 8), (110, 34, 30), min(1, max(0, y / HZ)) ** 1.5) if y < HZ else (10, 2, 5))
rs = random.Random(31)
for _ in range(140 if MODE == 'tall' else 220):                      # stars
    x, y = rs.uniform(0, WS), rs.uniform(0, HZ * 0.7); b = rs.random()
    ad.ellipse([x - S * (0.6 + b), y - S * (0.6 + b), x + S * (0.6 + b), y + S * (0.6 + b)], fill=mix((120, 60, 60), WHITE, 0.4 * b))

# ---- the sun-disc over the city ----
SUN = (0.0, 55.0, 41.0); sq = P(SUN); sr = v.px(6.5, SUN)
hd.ellipse([sq[0] - sr * 3, sq[1] - sr * 3, sq[0] + sr * 3, sq[1] + sr * 3], fill=(120, 50, 34))

# ---- the real sun, rising over the world outside (the city's own sun is the disc) ----
rx = WS * (0.965 if MODE == 'tall' else 0.93); rr0 = (60 if MODE == 'tall' else 40) * S
hd.ellipse([rx - rr0 * 3.5, HZ - rr0 * 2.2, rx + rr0 * 3.5, HZ + rr0 * 2.2], fill=(140, 40, 26))
for k, c in enumerate(((190, 70, 34), (220, 90, 40), (240, 110, 48))):
    r_ = rr0 * (1 - 0.08 * k); ad.pieslice([rx - r_, HZ - r_, rx + r_, HZ + r_], 180, 360, fill=c)
for k in range(5):
    yy = HZ - rr0 * (0.12 + 0.17 * k); hw = math.sqrt(max(0, rr0 * rr0 - (HZ - yy) ** 2)); ad.rectangle([rx - hw, yy, rx + hw, yy + rr0 * 0.05], fill=(160, 56, 30))
gd.arc([rx - rr0, HZ - rr0, rx + rr0, HZ + rr0], 180, 360, fill=(255, 110, 60), width=5 * S)

# ---- the domes: lattices of glass panes ----
def dome(cx, cy, r, nl=6, nm=20, group=1):
    c = np.array((cx, cy, 0.0))
    def pt(i, j):
        th = (math.pi / 2) * i / nl; ph = 2 * math.pi * j / nm
        return c + r * np.array((math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), math.sin(th)))
    for i in range(nl):
        for j in range(nm):
            q = [pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)]
            v.face(group, q, np.mean(q, 0) - c, fill=(16, 4, 9))
DOMES = [(-46.0, 112.0, 27.0), (0.0, 104.0, 36.0), (44.0, 118.0, 20.0)]
for d in DOMES: dome(*d)
ARC = lambda t: (-44 + 88 * t, 104.0, 48 * math.sin(math.pi * t))   # a track arching over the big dome
ts = np.linspace(0, 1, 26)
for t0, t1 in zip(ts[:-1], ts[1:]): v.boxAlong(1, ARC(t0), ARC(t1), 1.0, 0.7, fill=(14, 3, 8))
for t0, t1 in zip(np.linspace(0.58, 0.72, 6)[:-1], np.linspace(0.58, 0.72, 6)[1:]):
    a, b = ARC(t0), ARC(t1); v.cyl(1, (a[0], a[1], a[2] + 1.2), (b[0], b[1], b[2] + 1.2), 1.0, n=10, caps=False, fill=(22, 6, 10))
v.render_faces(); ad, gd = v.ad, v.gd
for cx, cy, r in DOMES:                                             # each dome's rim on the ground, lit
    v.tube([P((cx + r * math.cos(t), cy + r * math.sin(t), 0.05)) for t in np.linspace(math.pi, 2 * math.pi, 40)], dim(v.neon(P((cx, cy, 0))[0]), 0.9), 1.8, 7)
for (ax, ay, ar), (bx_, by_, br) in ((DOMES[0], DOMES[1]), (DOMES[1], DOMES[2])):   # tubes linking them
    a = (ax + ar * 0.85 * np.sign(bx_ - ax), ay - 4, 7.0); b = (bx_ - br * 0.85 * np.sign(bx_ - ax), by_ - 4, 7.0)
    v.cyl(2, a, b, 1.6, n=12, fill=(16, 4, 9))
v.render_faces(); ad, gd = v.ad, v.gd
for t in np.linspace(0.59, 0.71, 6):
    a = ARC(t); q = P((a[0], a[1] - 1.02, a[2] + 1.3)); w_ = v.px(0.3, a)
    ad.rectangle([q[0] - w_, q[1] - w_ * 0.6, q[0] + w_, q[1] + w_ * 0.6], fill=(255, 220, 200)); gd.rectangle([q[0] - w_ * 2, q[1] - w_, q[0] + w_ * 2, q[1] + w_], fill=(200, 120, 90))

ri = random.Random(41)
for cx, cy, r in DOMES:                                             # life inside, seen through the glass: towers, gardens, lights
    for k in range(int(r / 3)):
        x = cx + ri.uniform(-0.6, 0.6) * r; y = cy - r * 0.2; h = ri.uniform(0.2, 0.6) * r * math.sqrt(max(0, 1 - ((x - cx) / r) ** 2))
        w = ri.uniform(0.04, 0.08) * r; col = dim(v.neon(P((x, y, 0))[0]), 0.4)
        v.tube([P((x - w, y, 0)), P((x - w, y, h)), P((x + w, y, h)), P((x + w, y, 0))], col, 0.9, 3, dimGlow=0.4)
        for z in np.arange(h * 0.2, h, h / 5):
            q = P((x, y, z)); ad.point(q, fill=(255, 170, 120)); gd.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=(120, 50, 30))
    for k in range(6):                                              # garden canopies
        x = cx + ri.uniform(-0.55, 0.55) * r; y = cy - r * 0.3; q = P((x, y, r * 0.08)); rr_ = v.px(r * 0.07, (x, y, 0))
        ad.ellipse([q[0] - rr_, q[1] - rr_ * 0.7, q[0] + rr_, q[1] + rr_ * 0.7], outline=dim(PINK, 0.45), width=max(1, S))
bx, by, br = DOMES[1]                                             # the ceremony: lights rising in a ring towards the big dome's top
for k in range(26):
    t = k / 26; a = t * 5 * math.pi; z = 4 + t * br * 0.8; rad = br * 0.35 * (1 - t * 0.7)
    c3 = (bx + rad * math.cos(a), by - br * 0.25 + rad * 0.3 * math.sin(a), z); q = P(c3); r_ = max(1.2 * S, v.px(0.4 * (1 - 0.5 * t), c3))
    gd.ellipse([q[0] - r_ * 2, q[1] - r_ * 2, q[0] + r_ * 2, q[1] + r_ * 2], fill=(150, 50, 40)); ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(255, 200, 170))
hq = P((0, by - br + 0.4, 4.2)); hrr = v.px(4.0, (0, by - br, 4.2))  # the sealed way out: a round hatch at the big dome's foot, light leaking round it
gd.ellipse([hq[0] - hrr * 1.15, hq[1] - hrr * 1.15, hq[0] + hrr * 1.15, hq[1] + hrr * 1.15], outline=(200, 80, 50), width=int(hrr * 0.25))
ad.ellipse([hq[0] - hrr, hq[1] - hrr, hq[0] + hrr, hq[1] + hrr], fill=(20, 5, 8))
v.tube([(hq[0] + hrr * math.cos(t), hq[1] + hrr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)], ORANGE, 2.0, 6, dimGlow=0.6)
for k in range(8):
    a = k * math.pi / 4; v.tube([(hq[0] + hrr * 0.2 * math.cos(a), hq[1] + hrr * 0.2 * math.sin(a)), (hq[0] + hrr * 0.85 * math.cos(a), hq[1] + hrr * 0.85 * math.sin(a))], dim(ORANGE, 0.55), 1.0, 3)
for (ax, ay, ar), (bx_, by_, br_) in ((DOMES[0], DOMES[1]), (DOMES[1], DOMES[2])):   # passenger tubes between the domes, a capsule in each
    for z, f in ((14.0, 0.62), (20.0, 0.4)):
        a = np.array((ax + ar * 0.75 * np.sign(bx_ - ax), ay - ar * 0.3, z)); b = np.array((bx_ - br_ * 0.75 * np.sign(bx_ - ax), by_ - br_ * 0.3, z))
        for off in (-0.9, 0.9): v.line3d(a + (0, 0, off), b + (0, 0, off), dim(v.neon(P(a)[0]), 0.55), 1.0, 4, steps=20)
        c3 = a + (b - a) * f; q = P(c3); w_ = v.px(1.6, c3); h_ = v.px(0.6, c3)
        ad.rounded_rectangle([q[0] - w_, q[1] - h_, q[0] + w_, q[1] + h_], radius=h_, fill=(255, 210, 180)); gd.rounded_rectangle([q[0] - w_ * 1.6, q[1] - h_ * 2, q[0] + w_ * 1.6, q[1] + h_ * 2], radius=h_ * 2, fill=(200, 90, 60))
# ---- the sun-disc over the city ----
PY, PB = 68.0, 0.0                                                  # where the walkway reaches the big dome
ring = [(sq[0] + sr * math.cos(t), sq[1] + sr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)]
ad.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], fill=(70, 22, 16))
ad.ellipse([sq[0] - sr * 0.8, sq[1] - sr * 0.8, sq[0] + sr * 0.8, sq[1] + sr * 0.8], fill=(110, 38, 24))
v.tube(ring, (255, 210, 160), 2.2, 10)
for k in range(12):
    a = k * math.pi / 6; v.tube([(sq[0] + sr * 1.22 * math.cos(a), sq[1] + sr * 1.22 * math.sin(a)), (sq[0] + sr * 1.65 * math.cos(a), sq[1] + sr * 1.65 * math.sin(a))], dim(ORANGE, 0.85), 1.4, 5)

# ---- a grand hall of the old world, broken open and overgrown ----
HX, HY = -26.0, 46.0
v.box(3, HX - 7, HX + 7, HY - 3.5, HY + 3.5, 0, 0.8, fill=(16, 4, 7)); v.box(3, HX - 6.2, HX + 6.2, HY - 2.8, HY + 2.8, 0.8, 1.4, fill=(16, 4, 7))
COLS = [(-5.0, 7.0), (-3.0, 7.0), (-1.0, 3.2), (1.0, 7.0), (3.0, 5.1), (5.0, 7.0)]   # columns, two broken
for dx, h in COLS: v.cyl(3, (HX + dx, HY - 2.2, 1.4), (HX + dx, HY - 2.2, 1.4 + h), 0.42, n=10, fill=(18, 5, 8))
v.box(3, HX - 6.0, HX - 0.2, HY - 2.9, HY + 2.6, 8.4, 9.3, fill=(16, 4, 7))         # what's left of the entablature
v.box(3, HX + 1.6, HX + 6.0, HY - 2.9, HY + 2.6, 8.4, 9.3, fill=(16, 4, 7))
hc = np.array((HX, HY + 0.6, 9.3)); hr = 3.6                                         # its dome, half fallen in
for i in range(4):
    for j in range(16):
        if j in (4, 5, 6) and i >= 1: continue
        th0, th1 = (math.pi / 2) * i / 4, (math.pi / 2) * (i + 1) / 4; ph0, ph1 = 2 * math.pi * j / 16, 2 * math.pi * (j + 1) / 16
        pt = lambda th, ph: hc + hr * np.array((math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), math.sin(th)))
        q = [pt(th0, ph0), pt(th0, ph1), pt(th1, ph1), pt(th1, ph0)]; v.face(3, q, np.mean(q, 0) - hc, fill=(18, 5, 8))
v.render_faces(); ad, gd = v.ad, v.gd
rv = random.Random(66)
for dx, h in COLS:                                                  # vines over the hall
    pts = [P((HX + dx + 0.45 * math.cos(k * 1.1), HY - 2.65, 1.4 + h * k / 12)) for k in range(13)]; v.tube(pts, dim(PINK, 0.5), 0.9, 3)
for k in range(5):
    x0 = HX - 6 + rv.uniform(0, 12); pts = [P((x0 + 0.6 * math.sin(t * 6), HY - 2.95, 9.3 - t * rv.uniform(2, 5))) for t in np.linspace(0, 1, 10)]; v.tube(pts, dim(PINK, 0.45), 0.8, 3)

# ---- the monorail: a beam on pylons sweeping across in front, a capsule train on it ----
def railAt(x): return (x, 44.0 + 0.004 * x * x, 22.0)
for x in np.arange(-75, 76, 30):
    p = railAt(x); v.box(4, p[0] - 0.6, p[0] + 0.6, p[1] - 0.6, p[1] + 0.6, 0, p[2] - 0.8, fill=(14, 3, 8))
xs = np.arange(-100, 100.1, 5)
for x0, x1 in zip(xs[:-1], xs[1:]): v.boxAlong(4, railAt(x0), railAt(x1), 1.2, 0.8, fill=(14, 3, 8))
v.render_faces(); ad, gd = v.ad, v.gd
TX = -22.0
tr = [railAt(x) for x in np.linspace(TX, TX + 12, 9)]
for a, b in zip(tr[:-1], tr[1:]): v.cyl(5, (a[0], a[1], a[2] + 1.6), (b[0], b[1], b[2] + 1.6), 1.3, n=12, caps=False, fill=(22, 6, 10))
v.render_faces(); ad, gd = v.ad, v.gd
for k in range(8):
    a = railAt(TX + 0.8 + k * 1.4); q = P((a[0], a[1] - 1.32, a[2] + 1.8)); w_ = v.px(0.4, a)
    ad.rectangle([q[0] - w_, q[1] - w_ * 0.6, q[0] + w_, q[1] + w_ * 0.6], fill=(255, 220, 200)); gd.rectangle([q[0] - w_ * 2, q[1] - w_, q[0] + w_ * 2, q[1] + w_], fill=(200, 120, 90))

# ---- the plain outside: the grid, broken columns and vines ----
for xg in np.arange(-120.0, 120.01, 6.0):
    v.line3d((xg, -12, 0), (xg, 200, 0), dim(GRIDC, 0.38), 1.0, 3, steps=30, dimGlow=0.3)
for yg in np.arange(-12.0, 200, 6.0):
    v.line3d((-120, yg, 0), (120, yg, 0), dim(GRIDC, 0.3), 1.0, 2, steps=24, dimGlow=0.25)
for x in (-3.2, 3.2):                                               # a walkway to the big dome
    v.line3d((x, -12, 0.03), (x * 0.9, PY - PB, 0.03), dim(ORANGE, 0.6), 1.3, 5, steps=40)
for y in np.arange(-8, PY - PB, 3.0): v.line3d((-3.1, y, 0.03), (3.1, y, 0.03), dim(ORANGE, 0.28), 1.0, 2, steps=6)
v.box(6, 7.0, 7.8, 5.0, 5.8, 0, 4.2, fill=(16, 4, 7))                      # a fallen arch: one post standing, its top on the ground
v.box(6, 11.6, 12.4, 5.0, 5.8, 0, 1.6, fill=(16, 4, 7))
v.boxAlong(6, (9.0, 4.0, 0.4), (14.5, 6.5, 0.4), 0.8, 0.8, fill=(16, 4, 7))
v.sphere(6, (-7.5, 6.0, 1.2), 1.6, n=8, scale=(1.0, 0.9, 1.15), fill=(18, 5, 8))   # a statue's head, half sunk
v.box(6, -9.4, -5.6, 4.0, 8.0, -0.5, 0.15, fill=(10, 2, 5))
rr = random.Random(17)
RUINS = [(-13, 8), (12, 11), (-20, 20), (21, 24), (-30, 34), (30, 38)]
for x, y in RUINS:
    h = rr.uniform(2.0, 4.5); v.cyl(6, (x, y, 0), (x, y, h), 0.7, n=12, fill=(16, 4, 7))
    v.box(6, x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0, 0.45, fill=(16, 4, 7))
    RUINS[RUINS.index((x, y))] = (x, y, h)
for x, y in [(17, 17)]:                       # a fallen drum or two
    v.cyl(6, (x - 1.6, y, 0.7), (x + 1.6, y + 0.4, 0.7), 0.7, n=12, fill=(16, 4, 7))
v.render_faces(); ad, gd = v.ad, v.gd
for x, y, h in RUINS:
    top = P((x, y, h)); w_ = v.px(0.7, (x, y, h))                   # a broken top
    ad.line([(top[0] - w_, top[1]), (top[0] - w_ * 0.3, top[1] - w_ * 0.5), (top[0] + w_ * 0.2, top[1] + w_ * 0.2), (top[0] + w_, top[1] - w_ * 0.7)], fill=dim(v.neon(top[0]), 0.9), width=max(1, int(1.3 * S)))
    pts = []                                                       # a vine climbing it
    for k in range(14):
        t = k / 13; a = t * 3 * math.pi + x; pts.append(P((x + 0.75 * math.cos(a), y - 0.75 * abs(math.sin(a)) - 0.1, h * 0.85 * t)))
    v.tube(pts, dim(PINK, 0.5), 0.9, 3)
hq = P((-7.5, 4.5, 1.6)); hw = v.px(1.0, (-7.5, 4.5, 1.6))           # the head's face: a closed eye, a crack
v.tube([(hq[0] - hw * 0.7, hq[1]), (hq[0] - hw * 0.2, hq[1] + hw * 0.12)], dim(PINK, 0.8), 1.0, 3); v.tube([(hq[0] + hw * 0.2, hq[1] + hw * 0.12), (hq[0] + hw * 0.7, hq[1])], dim(PINK, 0.8), 1.0, 3)
v.tube([(hq[0] - hw * 0.1, hq[1] - hw * 0.9), (hq[0] + hw * 0.1, hq[1] - hw * 0.4), (hq[0] - hw * 0.05, hq[1] + hw * 0.3)], dim(ORANGE, 0.7), 1.0, 3)
rg = random.Random(55)
for _ in range(260):                                                # tall grass across the front
    x, y = rg.uniform(-26, 26), rg.uniform(-6, 16)
    if abs(x) < 4.2: continue
    h = rg.uniform(0.4, 1.3); lean = rg.uniform(-0.3, 0.3); a, b = P((x, y, 0)), P((x + lean, y, h))
    ad.line([a, b], fill=dim(v.neon(a[0]), rg.uniform(0.35, 0.7)), width=max(1, S))
out = v.render()
def addLight(mask, rgb, blur):
    global out
    m = mask.filter(ImageFilter.GaussianBlur(blur))
    out = ImageChops.add(out, Image.merge('RGB', [m.point(lambda c, k=k: int(c * k / 255)) for k in rgb]))
beams = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beams)       # the sun-disc's light falling across the domes
for cx, cy, r in DOMES:
    for dx in (-0.45, 0.35):
        p = P((cx + dx * r, cy - r * 0.5, r * 0.55)); w_ = v.px(r * 0.12, (cx, cy, 0))
        bd.polygon([sq, (p[0] - w_, p[1]), (p[0] + w_, p[1])], fill=55)
addLight(beams, (255, 150, 100), 8 * S)
hunt = Image.new('L', (WS, HS)); hb = ImageDraw.Draw(hunt)          # hunters' searchlights sweeping out over the ruins
for src, dst in (((-40, 86, 1.0), (-14, 4)), ((40, 99, 1.0), (16, 8)), ((-8, 70, 1.0), (-22, 22))):
    q = P(src); l, r = P((dst[0] - 3, dst[1], 0)), P((dst[0] + 3, dst[1], 0))
    hb.polygon([q, l, r], fill=40); hb.ellipse([l[0], l[1] - 10 * S, r[0], r[1] + 10 * S], fill=70)
addLight(hunt, (255, 170, 150), 7 * S)
mist = Image.new('L', (WS, HS)); md = ImageDraw.Draw(mist); rm = random.Random(9)   # low mist between the ruins and the city
for _ in range(40):
    x, y = rm.uniform(-60, 60), rm.uniform(10, 60); q = P((x, y, 0.6)); w_ = v.px(rm.uniform(5, 12), (x, y, 0)); h_ = v.px(0.9, (x, y, 0))
    md.ellipse([q[0] - w_, q[1] - h_, q[0] + w_, q[1] + h_], fill=rm.randint(40, 70))
addLight(mist, (230, 120, 130), 10 * S)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('LAST DAY', 'TurretRoad-Bold.ttf', 138, 100, 'stripe', spacing=14)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_LD.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs_ - 1000) / 700, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'LD')
