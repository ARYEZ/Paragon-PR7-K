# DREAMSTATE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a city folding over onto itself, an endless staircase floating between), now built in
# depth (neon3d.py): a street of towers whose far end bends up into the sky and hangs overhead, upside down, the grid
# folding with it; the staircase hovering over the street. Our own design: no film's imagery.
# (Since redrawn at the owner's word: the two cities top and bottom, a city on the floor and its mirror hanging from a
# ceiling of grid, the staircase and its twin in the gap, a seam of light where they meet at the horizon.)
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


# Two cities, one on the ground and its mirror image hanging from a ceiling of grid above, the stair floating between.
ZC = 52.0                                                          # the ceiling's height
if MODE == 'tall':
    CAM, TARGET = (0.0, -12.0, ZC / 2), (0.0, 40.0, ZC / 2)
    v = View(g, 1100, 1260, 2, CAM, TARGET, 620, 550, 660)
else:
    CAM, TARGET = (0.0, -12.0, ZC / 2), (0.0, 40.0, ZC / 2)
    v = View(g, 2840, 570, 2, CAM, TARGET, 330, 2050, 285, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(14)

# ---- the void: violet at the horizon, black above and below, stars ----
hzS = int(v.hz * S)
for y in range(HS):
    t = abs(y - hzS) / max(hzS, HS - hzS); ad.line([(0, y), (WS, y)], fill=mix((40, 3, 24), (4, 0, 4), t ** 0.7))
for _ in range(400 if MODE == 'tall' else 800):
    x, y = r.uniform(0, WS), r.uniform(0, HS); b = r.random() ** 3
    ad.point((x, y), fill=dim(WHITE, 0.2 + 0.5 * b))

# ---- the two grids: the floor, and the ceiling ----
def gridLine(pts, k=0.7):
    q = [P(p) for p in pts if v.depth(p) > 0.6]
    if len(q) > 1:
        ad.line(q, fill=dim(GRIDC, k), width=max(1, S)); gd.line(q, fill=dim(GRIDC, k * 0.3), width=3 * S)
XW = 60 if MODE == 'tall' else 160
for zz in (0.01, ZC - 0.01):
    for k in range(-XW, XW + 1, 2): gridLine([(k, -14, zz), (k, 260, zz)], 0.65)
    for yy in range(-12, 260, 2): gridLine([(-XW, yy, zz), (XW, yy, zz)], 0.55)

# ---- the towers: the city below, and the same city hanging above ----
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
def tower(x0, x1, y0, y1, h, up=True, group=1):
    Z = (lambda z: z) if up else (lambda z: ZC - z)
    c = lambda x, y, z: (x, y, Z(z))
    nw, nh, ns = max(1, int((x1 - x0) / 1.1)), max(1, int(h / 1.4)), max(1, int((y1 - y0) / 1.1))
    def F(pts, n, grid):
        if not up: pts = pts[::-1]
        v.face(group, pts, n, detail=windows); v.faces[-1]['grid'] = grid
    F([c(x1, y0, 0), c(x1, y1, 0), c(x1, y1, h), c(x1, y0, h)], (1, 0, 0), (ns, nh))
    F([c(x0, y1, 0), c(x0, y0, 0), c(x0, y0, h), c(x0, y1, h)], (-1, 0, 0), (ns, nh))
    F([c(x0, y0, 0), c(x1, y0, 0), c(x1, y0, h), c(x0, y0, h)], (0, -1, 0), (nw, nh))
    F([c(x1, y1, 0), c(x0, y1, 0), c(x0, y1, h), c(x1, y1, h)], (0, 1, 0), (nw, nh))
    top = [c(x0, y0, h), c(x1, y0, h), c(x1, y1, h), c(x0, y1, h)]
    v.face(group, top if up else top[::-1], (0, 0, 1) if up else (0, 0, -1))
rt = random.Random(5); TOWERS = []
XR = 70 if MODE == 'tall' else 180
y = 14.0
while y < 260:
    d = rt.uniform(3, 7)
    x = -XR + rt.uniform(0, 4)
    while x < XR:
        w_ = rt.uniform(3, 7)
        if abs(x + w_ / 2) > 6 + 0.04 * y and rt.random() < (0.5 if MODE == 'tall' else 0.28) and not (MODE == 'wide' and x < -25 and y < 45):  # an avenue down the middle, under the stair
            TOWERS.append((x, x + w_, y, y + d, rt.uniform(2, 9) * (1 + 0.006 * y)))
        x += w_ + (rt.uniform(2, 6) if MODE == 'tall' else rt.uniform(4, 10))
    y += d + (rt.uniform(2, 6) if MODE == 'tall' else rt.uniform(4, 10))
if MODE == 'wide':                                                 # the furthest left (and its mirror) taken out, at the owner's word
    TOWERS.remove(min(TOWERS, key=lambda t: P(((t[0] + t[1]) / 2, (t[2] + t[3]) / 2, 0))[0]))
for t_ in TOWERS:
    tower(*t_, up=True); tower(*t_, up=False)

# ---- the endless staircase, floating in the gap ----
SC_, SY, SZ = 0.0, 14.0, ZC / 2 - 3.5
steps = [(-1.5, -1.5), (-0.5, -1.5), (0.5, -1.5), (1.5, -1.5), (1.5, -0.5), (1.5, 0.5), (1.5, 1.5), (0.5, 1.5), (-0.5, 1.5), (-1.5, 1.5), (-1.5, 0.5), (-1.5, -0.5)]
for i, (a_, b_) in enumerate(steps):
    z = SZ + i * 0.4; sz = 1.5
    v.box(3, SC_ + a_ * sz - sz / 2, SC_ + a_ * sz + sz / 2, SY + b_ * sz - sz / 2, SY + b_ * sz + sz / 2, z - 0.7, z, fill=(70, 24, 40))
# a lone figure partway round
st = steps[4]; fz = SZ + 4 * 0.4; fx, fy = SC_ + st[0] * 1.5, SY + st[1] * 1.5
for sx in (-1, 1): v.box(4, fx + sx * 0.12 - 0.07, fx + sx * 0.12 + 0.07, fy - 0.09, fy + 0.09, fz, fz + 0.7)
v.box(4, fx - 0.22, fx + 0.22, fy - 0.13, fy + 0.13, fz + 0.7, fz + 1.45)
v.sphere(4, (fx, fy, fz + 1.65), 0.16, n=6)
# its twin, upside down, hanging above it
for i, (a_, b_) in enumerate(steps):
    z = ZC - SZ - i * 0.4; sz = 1.5
    v.box(3, SC_ + a_ * sz - sz / 2, SC_ + a_ * sz + sz / 2, SY + 6 + b_ * sz - sz / 2, SY + 6 + b_ * sz + sz / 2, z, z + 0.7, fill=(60, 20, 36))
# debris drifting between the two cities
rd_ = random.Random(77)
for _ in range(30 if MODE == 'tall' else 50):
    c = np.array([rd_.uniform(-12, 12) if MODE == 'tall' else rd_.uniform(-40, 12), rd_.uniform(10, 60), rd_.uniform(10, ZC - 10)])
    if abs(c[0]) < 4 and abs(c[1] - SY - 3) < 7: continue
    d = np.array([rd_.uniform(-1, 1), rd_.uniform(-1, 1), rd_.uniform(-1, 1)]); d /= np.linalg.norm(d)
    L = rd_.uniform(0.4, 1.4); up = np.cross(d, [0.3, 0.2, 1.0])
    if rd_.random() < 0.5: v.boxAlong(2, tuple(c), tuple(c + d * L), L * 0.8, 0.08, up=tuple(up))
    else: v.boxAlong(2, tuple(c), tuple(c + d * L), L * 0.6, L * 0.6, up=tuple(up))
# a spinning top on the stair's highest step
lst = steps[-1]; TS = 0.32
tip = np.array([SC_ + lst[0] * 1.5, SY + lst[1] * 1.5, SZ + 11 * 0.4])
tilt = np.array([0.12, 0.05, 1.0]); tilt /= np.linalg.norm(tilt)
mid = tip + tilt * TS * 0.9; top = tip + tilt * TS * 1.3
e1 = np.cross(tilt, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(tilt, e1)
ring = lambda c, rad, k, n=16: c + rad * (math.cos(2 * math.pi * k / n) * e1 + math.sin(2 * math.pi * k / n) * e2)
for k in range(16):
    nn = math.cos(2 * math.pi * (k + 0.5) / 16) * e1 + math.sin(2 * math.pi * (k + 0.5) / 16) * e2
    v.face(5, [tip, ring(mid, TS * 0.5, k + 1), ring(mid, TS * 0.5, k)], tuple(nn - tilt * 0.4), seams=False)
    v.face(5, [ring(mid, TS * 0.5, k), ring(mid, TS * 0.5, k + 1), top], tuple(nn + tilt * 0.8), seams=False)
v.cyl(5, tuple(top - tilt * 0.05), tuple(top + tilt * TS * 0.35), TS * 0.07, n=8)
# the seam: the far line where the two cities meet, glowing
seam = [P((x, 400, ZC / 2)) for x in np.linspace(-400, 400, 60)]
ad.line(seam, fill=(255, 225, 225), width=max(1, 2 * S)); gd.line(seam, fill=(255, 90, 130), width=10 * S)
mask = v.render_faces()
ad, gd = v.ad, v.gd
cc = P((SC_, SY, SZ + 1)); cr = v.px(4.5, (SC_, SY, SZ + 1))
hd.ellipse([cc[0] - cr, cc[1] - cr, cc[0] + cr, cc[1] + cr], fill=(150, 50, 90))
for i, (a_, b_) in enumerate(steps):                                # each step's front edge white-hot
    z = SZ + i * 0.4; sz = 1.5
    e = [P((SC_ + a_ * sz - sz / 2, SY + b_ * sz - sz / 2, z)), P((SC_ + a_ * sz + sz / 2, SY + b_ * sz - sz / 2, z))]
    ad.line(e, fill=(255, 235, 235), width=max(1, S)); gd.line(e, fill=(255, 120, 150), width=6 * S)
tc = P(tuple(mid)); trd = v.px(TS * 0.8, tuple(mid))                # the top's spin as rings round it
for k in range(3):
    rr_ = trd * (1 + 0.3 * k)
    gd.arc([tc[0] - rr_, tc[1] - rr_ * 0.35, tc[0] + rr_, tc[1] + rr_ * 0.35], 190, 350, fill=dim(PINK, 0.7 - 0.2 * k), width=2 * S)
    ad.arc([tc[0] - rr_, tc[1] - rr_ * 0.35, tc[0] + rr_, tc[1] + rr_ * 0.35], 200, 340, fill=dim((255, 200, 210), 0.7 - 0.2 * k), width=max(1, S))
# mist in the gap, along the horizon
mist = Image.new('RGB', (WS, HS)); md = ImageDraw.Draw(mist); rm = random.Random(9)
for _ in range(50):
    p = (rm.uniform(-40, 40) if MODE == 'tall' else rm.uniform(-120, 40), rm.uniform(30, 120), ZC / 2 + rm.uniform(-3, 3)); q = P(p); rr_ = v.px(rm.uniform(5, 12), p)
    md.ellipse([q[0] - rr_ * 2, q[1] - rr_ * 0.5, q[0] + rr_ * 2, q[1] + rr_ * 0.5], fill=(26, 8, 18))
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
