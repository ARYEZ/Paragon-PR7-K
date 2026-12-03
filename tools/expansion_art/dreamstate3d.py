# DREAMSTATE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a city folding over onto itself, an endless staircase floating between), now built in
# depth (neon3d.py): a street of towers whose far end bends up into the sky and hangs overhead, upside down, the grid
# folding with it; the staircase hovering over the street. Our own design: no film's imagery.
#
#   python3 -I tools/expansion_art/dreamstate3d.py <fonts folder> <out folder> [tall|wide]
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

if MODE == 'tall':
    CAM, TARGET = (0.0, -8.0, 1.8), (0.0, 40.0, 13.0)
    v = View(g, 1100, 1260, 2, CAM, TARGET, 600, 550, 700)
else:                                                              # further back, so the whole fold fits the strip
    CAM, TARGET = (0.0, -48.0, 7.0), (0.0, 40.0, 33.0)      # further back, so the whole fold fits the strip
    v = View(g, 2840, 570, 2, CAM, TARGET, 400, 2000, 290, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(14)

# ---- the fold: flat street to Y0, then the ground bends up round a circle of radius R ----
Y0, R = 26.0, 34.0
SMAX = math.pi * R * 0.93
def Wp(x, s, h):
    if s <= 0: return (x, Y0 + s, h)
    a = s / R
    return (x, Y0 + R * math.sin(a) - h * math.sin(a), R * (1 - math.cos(a)) + h * math.cos(a))
def tangent(s):
    a = max(0.0, s) / R; return np.array([0, math.cos(a), math.sin(a)])
def upN(s):
    a = max(0.0, s) / R; return np.array([0, -math.sin(a), math.cos(a)])

# ---- the sky: violet to black, stars ----
for y in range(HS):
    t = y / HS; ad.line([(0, y), (WS, y)], fill=mix((6, 0, 6), (34, 2, 20), t ** 1.4))
for _ in range(500 if MODE == 'tall' else 900):
    x, y = r.uniform(0, WS), r.uniform(0, HS * 0.8); b = r.random() ** 3
    ad.point((x, y), fill=dim(WHITE, 0.3 + 0.6 * b))
    if b > 0.85: gd.ellipse([x - 2 * S, y - 2 * S, x + 2 * S, y + 2 * S], fill=dim(PINK, 0.5))

# ---- the grid on the folding ground ----
def gridLine(pts, k=0.7):
    q = [P(p) for p in pts if v.depth(p) > 0.6]
    if len(q) > 1:
        ad.line(q, fill=dim(GRIDC, k), width=max(1, S)); gd.line(q, fill=dim(GRIDC, k * 0.3), width=3 * S)
XW = 40 if MODE == 'tall' else 140
for k in range(-XW, XW + 1, 2):
    gridLine([Wp(k, s, 0.01) for s in np.linspace(-34 if MODE == 'tall' else -110, SMAX, 200)], 0.7 if abs(k) < 4 else 0.5)
for s in np.arange(-34 if MODE == 'tall' else -110, SMAX, 2.0):
    gridLine([Wp(x, s, 0.01) for x in np.linspace(-XW, XW, 40)], 0.6)

# ---- the towers, standing on the ground wherever it has bent to ----
def windows(view, fc, rd, rgd, nc):
    q = [view.proj(p) for p in fc['pts']]
    rr = random.Random(int(abs(sum(q[0])) * 7))
    cols, rows = fc['grid']
    for i in range(cols):
        for j in range(rows):
            if rr.random() > 0.22: continue
            u, w = (i + 0.5) / cols, (j + 0.5) / rows
            a_ = np.add(np.multiply(q[0], 1 - u), np.multiply(q[1], u)); b_ = np.add(np.multiply(q[3], 1 - u), np.multiply(q[2], u))
            p_ = np.add(np.multiply(a_, 1 - w), np.multiply(b_, w))
            sz = min(3.0 * S, max(1.0, 0.3 * math.dist(q[0], q[1]) / cols))
            c = ORANGE if rr.random() < 0.6 else PINK
            rd.rectangle([p_[0] - sz, p_[1] - sz * 1.3, p_[0] + sz, p_[1] + sz * 1.3], fill=dim(c, 0.85) + (255,))
            rgd.rectangle([p_[0] - sz * 1.5, p_[1] - sz * 1.8, p_[0] + sz * 1.5, p_[1] + sz * 1.8], fill=dim(c, 0.3))
def tower(x0, x1, s0, s1, h, group=1):
    c = lambda x, s, z: Wp(x, s, z)
    sm = (s0 + s1) / 2; T0, T1, N = tangent(s0), tangent(s1), upN(sm)
    nw, nh = max(1, int(abs(x1 - x0) / 1.1)), max(1, int(h / 1.4))
    ns = max(1, int(abs(s1 - s0) / 1.1))
    k = dict(detail=windows)
    def F(pts, n, grid): v.face(group, pts, n, detail=windows); v.faces[-1]['grid'] = grid
    F([c(x1, s0, 0), c(x1, s1, 0), c(x1, s1, h), c(x1, s0, h)], (1, 0, 0), (ns, nh))
    F([c(x0, s1, 0), c(x0, s0, 0), c(x0, s0, h), c(x0, s1, h)], (-1, 0, 0), (ns, nh))
    F([c(x0, s0, 0), c(x1, s0, 0), c(x1, s0, h), c(x0, s0, h)], -T0, (nw, nh))
    F([c(x1, s1, 0), c(x0, s1, 0), c(x0, s1, h), c(x1, s1, h)], T1, (nw, nh))
    v.face(group, [c(x0, s0, h), c(x1, s0, h), c(x1, s1, h), c(x0, s1, h)], N)
rt = random.Random(5)
XR = (6.0, 26) if MODE == 'tall' else (6.0, 60)
for side in (-1, 1):
    for lane in range(3):
        s = -20.0 + lane * 2 + rt.uniform(0, 3)
        while s < SMAX - 2:
            d = rt.uniform(2.5, 6); xin = XR[0] + lane * 7 + rt.uniform(0, 1.5); xout = xin + rt.uniform(3, 6)
            h = rt.uniform(3, 9) * (1 + lane * 0.6) * (1 + 0.5 * max(0, s) / SMAX)
            if rt.random() < 0.9: tower(side * xin if side > 0 else -xout, side * xout if side > 0 else -xin, s, s + d, h)
            s += d + rt.uniform(0.6, 2.5)
    if MODE == 'wide':
        for lane in range(3, 9 if side < 0 else 6):                                 # more city off to the left, under the title
            s = -20.0 + rt.uniform(0, 3)
            while s < SMAX - 2:
                d = rt.uniform(3, 7); xin = XR[0] + lane * 7 + rt.uniform(0, 1.5); xout = xin + rt.uniform(3, 6)
                h = rt.uniform(4, 12) * (1 + lane * 0.3)
                if rt.random() < 0.8: tower(-xout, -xin, s, s + d, h) if side < 0 else tower(xin, xout, s, s + d, h)
                s += d + rt.uniform(0.6, 3)

# ---- the endless staircase, floating over the street ----
SC_, SY, SZ = 0.0, 15.0, 8.0
steps = [(-1.5, -1.5), (-0.5, -1.5), (0.5, -1.5), (1.5, -1.5), (1.5, -0.5), (1.5, 0.5), (1.5, 1.5), (0.5, 1.5), (-0.5, 1.5), (-1.5, 1.5), (-1.5, 0.5), (-1.5, -0.5)]
for i, (a_, b_) in enumerate(steps):
    z = SZ + i * 0.55; sz = 2.0
    v.box(3, SC_ + a_ * sz - sz / 2, SC_ + a_ * sz + sz / 2, SY + b_ * sz - sz / 2, SY + b_ * sz + sz / 2, z - 0.9, z, fill=(70, 24, 40))
# a lone figure partway round the stair
st = steps[4]; fz = SZ + 4 * 0.55; fx, fy = SC_ + st[0] * 2.0, SY + st[1] * 2.0
for sx in (-1, 1): v.box(4, fx + sx * 0.14 - 0.08, fx + sx * 0.14 + 0.08, fy - 0.1, fy + 0.1, fz, fz + 0.8)
v.box(4, fx - 0.26, fx + 0.26, fy - 0.15, fy + 0.15, fz + 0.8, fz + 1.65)
v.sphere(4, (fx, fy, fz + 1.88), 0.18, n=6)

# its twin, hanging upside down from the city overhead
IY, IZ = 30.0, 34.0
for i, (a_, b_) in enumerate(steps):
    z = IZ - i * 0.55; sz = 1.8
    v.box(1, a_ * sz - sz / 2, a_ * sz + sz / 2, IY + b_ * sz - sz / 2, IY + b_ * sz + sz / 2, z, z + 0.9, fill=(60, 20, 36))

# debris drifting loose between the two halves: broken blocks and grid tiles
rd_ = random.Random(77)
for _ in range(28 if MODE == 'tall' else 40):
    c = np.array([rd_.uniform(-9, 9), rd_.uniform(8, 44), rd_.uniform(5, 38)])
    if abs(c[0]) < 3.5 and abs(c[1] - SY) < 5 and c[2] < 16: continue   # keep clear of the stair
    d = np.array([rd_.uniform(-1, 1), rd_.uniform(-1, 1), rd_.uniform(-1, 1)]); d /= np.linalg.norm(d)
    L = rd_.uniform(0.4, 1.6); up = np.cross(d, [0.3, 0.2, 1.0])
    if rd_.random() < 0.5: v.boxAlong(1, tuple(c), tuple(c + d * L), L * 0.8, 0.08, up=tuple(up))   # a tile
    else: v.boxAlong(1, tuple(c), tuple(c + d * L), L * 0.6, L * 0.6, up=tuple(up))              # a block

# a spinning top on the grid, near us
TX, TY = (2.6, -3.5) if MODE == 'tall' else (14.0, -12.0)
TS = 0.5 if MODE == 'tall' else 1.6
tilt = np.array([0.12, 0.05, 1.0]); tilt /= np.linalg.norm(tilt)
tip = np.array([TX, TY, 0.0]); mid = tip + tilt * TS * 0.9; top = tip + tilt * TS * 1.3
e1 = np.cross(tilt, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(tilt, e1)
ring = lambda c, rad, k, n=16: c + rad * (math.cos(2 * math.pi * k / n) * e1 + math.sin(2 * math.pi * k / n) * e2)
for k in range(16):
    nn = math.cos(2 * math.pi * (k + 0.5) / 16) * e1 + math.sin(2 * math.pi * (k + 0.5) / 16) * e2
    v.face(5, [tip, ring(mid, TS * 0.5, k + 1), ring(mid, TS * 0.5, k)], tuple(nn - tilt * 0.4), seams=False)
    v.face(5, [ring(mid, TS * 0.5, k), ring(mid, TS * 0.5, k + 1), top], tuple(nn + tilt * 0.8), seams=False)
v.cyl(5, tuple(top - tilt * 0.05), tuple(top + tilt * TS * 0.35), TS * 0.07, n=8)
# the seam: a line of light where the street starts to fold (before the towers, so they stand in front of it)
SW_ = 30 if MODE == 'tall' else 70
seam = [P(Wp(x, 0.0, 0.03)) for x in np.linspace(-SW_, SW_, 120) if v.depth(Wp(x, 0.0, 0.03)) > 0.6]
ad.line(seam, fill=(255, 225, 225), width=max(1, 2 * S)); gd.line(seam, fill=(255, 90, 130), width=10 * S)
mask = v.render_faces()
ad, gd = v.ad, v.gd
cc = P((SC_, SY, SZ + 2)); cr = v.px(5.0, (SC_, SY, SZ + 2))
hd.ellipse([cc[0] - cr, cc[1] - cr, cc[0] + cr, cc[1] + cr], fill=(150, 50, 90))
for i, (a_, b_) in enumerate(steps):                                # each step's front edge white-hot
    z = SZ + i * 0.55; sz = 2.0
    e = [P((SC_ + a_ * sz - sz / 2, SY + b_ * sz - sz / 2, z)), P((SC_ + a_ * sz + sz / 2, SY + b_ * sz - sz / 2, z))]
    ad.line(e, fill=(255, 235, 235), width=max(1, S)); gd.line(e, fill=(255, 120, 150), width=6 * S)
# the top's light: its spin as rings round it, its glow on the grid
tc = P(tuple(mid)); trd = v.px(TS * 0.75, tuple(mid))
for k in range(3):
    rr_ = trd * (1 + 0.25 * k)
    gd.arc([tc[0] - rr_, tc[1] - rr_ * 0.35, tc[0] + rr_, tc[1] + rr_ * 0.35], 190, 350, fill=dim(PINK, 0.7 - 0.2 * k), width=2 * S)
    ad.arc([tc[0] - rr_, tc[1] - rr_ * 0.35, tc[0] + rr_, tc[1] + rr_ * 0.35], 200, 340, fill=dim((255, 200, 210), 0.7 - 0.2 * k), width=max(1, S))
tb = P((TX, TY, 0)); hd.ellipse([tb[0] - trd * 1.5, tb[1] - trd * 0.4, tb[0] + trd * 1.5, tb[1] + trd * 0.4], fill=(120, 40, 70))
# mist in the gap between the street and the city overhead
mist = Image.new('RGB', (WS, HS)); md = ImageDraw.Draw(mist); rm = random.Random(9)
for _ in range(40):
    p = (rm.uniform(-14, 14), rm.uniform(18, 44), rm.uniform(14, 30)); q = P(p); rr_ = v.px(rm.uniform(3, 7), p)
    md.ellipse([q[0] - rr_ * 2, q[1] - rr_ * 0.6, q[0] + rr_ * 2, q[1] + rr_ * 0.6], fill=(26, 8, 18))
mist = mist.filter(ImageFilter.GaussianBlur(14 * S))
v.art = ImageChops.add(v.art, mist)
out = v.render(halo=70)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('DREAMSTATE', 'JuliusSansOne-Regular.ttf', 112, 120, 'clean', spacing=22, shadeExtra=0.3)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_DR.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'DR')
