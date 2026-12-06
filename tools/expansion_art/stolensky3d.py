# STOLEN SKY's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a perfect suburb under a false sky: rows of houses with picket fences, a painted sky of
# panels on a vast ceiling, one panel fallen out showing the dark rock beyond, the mountain's walls closing round it),
# now built in depth (neon3d.py): standing in the street, houses with pitched roofs and lit windows down both sides,
# picket fences and street lamps, the ceiling of sky panels high overhead with painted clouds on them, the gap where a
# panel fell (dark rock and cracks), the panel itself lying broken in the road, the cavern's rock walls rising to the
# ceiling. Our own design: no show's town or sky copied.
#
#   python3 -I tools/expansion_art/stolensky3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -8.0, 2.4), (0.0, 50.0, 8.5)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 820, 550, 860)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 620, 2130, 360, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=(5, 1, 4))

# ---- the cavern: its rock walls, the ceiling of painted sky panels ----
XW, YF, CZ = 34.0, 150.0, 30.0                             # the walls' places, the far wall, the ceiling's height
def ceilZ(x, y): return CZ + 6.0 * math.cos(min(1.0, abs(x) / XW) * math.pi / 2)   # a shallow vault
rw = random.Random(4)
for side in (-1, 1):                                       # the side walls, rough: a column of rock faces
    for yy in np.arange(-10.0, YF, 10.0):
        x0 = side * (XW + rw.uniform(-1.5, 1.5)); x1 = side * (XW + rw.uniform(-1.5, 1.5))
        v.face(0, [(x0, yy, 0), (x1, yy + 10, 0), (x1, yy + 10, ceilZ(XW, yy + 10)), (x0, yy, ceilZ(XW, yy))], (-side, 0, 0), fill=(10, 2, 5))
v.face(0, [(-XW, YF, 0), (XW, YF, 0), (XW, YF, CZ), (-XW, YF, CZ)], (0, -1, 0), fill=(9, 2, 5))
NX, NY = 12, 14
xs = np.linspace(-XW, XW, NX + 1); ys = np.linspace(-10.0, YF, NY + 1)
GAP = (7, 4)                                               # the panel that fell out
for i in range(NX):
    for j in range(NY):
        q = [(xs[i], ys[j], ceilZ(xs[i], ys[j])), (xs[i], ys[j + 1], ceilZ(xs[i], ys[j + 1])),
             (xs[i + 1], ys[j + 1], ceilZ(xs[i + 1], ys[j + 1])), (xs[i + 1], ys[j], ceilZ(xs[i + 1], ys[j]))]
        if (i, j) == GAP:
            v.face(0, q, (0, 0, -1), fill=(2, 0, 2)); continue
        t = j / NY                                         # the painted sky: deep rose overhead to a hazy orange low down
        c = mix((120, 34, 58), (150, 60, 40), t ** 0.8)
        v.face(0, q, (0, 0, -1), fill=dim(c, 0.78 + 0.12 * math.sin(i * 1.7 + j)))
v.render_faces(); ad, gd = v.ad, v.gd
fw = lambda x, z: P((x, YF - 0.05, z))                     # the far wall painted as sky too: a sun setting on it
for k in range(10):
    z0, z1 = CZ * k / 10, CZ * (k + 1) / 10
    ad.polygon([fw(-XW, z0), fw(XW, z0), fw(XW, z1), fw(-XW, z1)], fill=mix((150, 64, 40), (110, 32, 54), (k / 9) ** 0.8))
SZ = 9.0
for rr, c in ((8.5, (120, 40, 30)), (6.6, (190, 66, 38)), (5.0, (240, 100, 52)), (3.4, (255, 140, 90))):
    ad.polygon([fw(rr * math.cos(a), SZ + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)], fill=c)
gd.polygon([fw(7 * math.cos(a), SZ + 7 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)], fill=(160, 46, 24))
for k in range(20):
    a = 2 * math.pi * k / 20
    v.tube([fw(10 * math.cos(a), SZ + 10 * math.sin(a)), fw(14.5 * math.cos(a), SZ + 14.5 * math.sin(a))], dim(ORANGE, 0.6), 1.2, 4)
for xx in np.linspace(-XW, XW, NX + 1): v.tube([fw(xx, 0), fw(xx, CZ)], dim(v.neon(fw(xx, 0)[0]), 0.5), 1.0, 3)
for zz in np.linspace(0, CZ, 8): v.tube([fw(-XW, zz), fw(XW, zz)], dim(ORANGE, 0.4), 1.0, 3)
rs_ = random.Random(14)
for side in (-1, 1):                                       # the rock walls: strata, ledges
    for zz in np.arange(3.0, CZ, 2.6):
        pts = []
        for yy in np.arange(-6.0, YF, 3.0):
            pts.append(P((side * (XW - 0.05), yy, zz + rs_.uniform(-0.6, 0.6))))
        v.tube(pts, dim(RED, 0.4), 1.0, 3)
    for _ in range(14):                                    # ledges jutting out
        yy = rs_.uniform(0, YF - 10); zz = rs_.uniform(4, CZ - 4); L = rs_.uniform(3, 8)
        v.tube([P((side * (XW - 0.05), yy, zz)), P((side * (XW - 1.4), yy + 0.6, zz - 0.3)), P((side * (XW - 1.4), yy + L, zz - 0.3)), P((side * (XW - 0.05), yy + L + 0.6, zz))], dim(ORANGE, 0.55), 1.2, 4)
for side in (-1, 1):                                       # pipes and cables along the ceiling's edge, work lights hung off them
    for dz, col, w in ((0.7, dim(ORANGE, 0.75), 2.0), (1.4, dim(RED, 0.7), 1.4)):
        v.tube([P((side * (XW - 0.6), yy, ceilZ(XW, yy) - dz)) for yy in np.linspace(-8, YF, 40)], col, w, 6)
    v.tube([P((side * (XW - 0.9), yy, ceilZ(XW, yy) - 2.0 - 0.5 * abs(math.sin(yy * 0.2)))) for yy in np.linspace(-8, YF, 90)], dim(PINK, 0.6), 1.0, 3)
    for yy in np.arange(4.0, YF, 14.0):
        c3 = np.array((side * (XW - 1.2), yy, ceilZ(XW, yy) - 1.8)); q = P(c3); r_ = max(2 * S, v.px(0.35, c3))
        ad.rectangle([q[0] - r_, q[1] - r_ * 0.6, q[0] + r_, q[1] + r_ * 0.6], fill=(255, 205, 170))
        cone = Image.new('L', (WS, HS)); ImageDraw.Draw(cone).polygon([q, P(c3 + (-side * 6, -3, -ceilZ(XW, yy) + 4)), P(c3 + (-side * 6, 3, -ceilZ(XW, yy) + 4))], fill=26)
        v.glow = ImageChops.add(v.glow, Image.merge('RGB', [cone.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.42, 0.3)])); v.gd = ImageDraw.Draw(v.glow); gd = v.gd
rc = random.Random(9)
for _ in range(18):                                        # painted clouds across the panels
    cx, cy, w = rc.uniform(-28, 28), rc.uniform(5, 130), rc.uniform(4, 9)
    pts = []
    for k in range(18):
        t = math.pi * k / 17; x = cx + w * math.cos(t); y = cy + w * 0.35 * math.sin(t) * 0 + 0.0
        pts.append(P((x, cy, ceilZ(x, cy) - 0.05 - 0.0)))
    for bump in range(3):                                  # a cloud: three puffs over a flat base
        bx = cx - w * 0.5 + bump * w * 0.5; br = w * (0.32 + 0.12 * (bump == 1))
        arc = [P((bx + br * math.cos(t), cy + br * 0.9 * math.sin(t), ceilZ(bx, cy) - 0.05)) for t in np.linspace(math.pi, 2 * math.pi, 14)]
        v.tube(arc, dim(mix(PINK, WHITE, 0.6), 0.6), 1.1, 5)
    v.tube([P((cx - w, cy, ceilZ(cx, cy) - 0.05)), P((cx + w, cy, ceilZ(cx, cy) - 0.05))], dim(mix(PINK, WHITE, 0.6), 0.35), 1.0, 3)
gq = [P((xs[GAP[0] + a], ys[GAP[1] + b], ceilZ(xs[GAP[0] + a], ys[GAP[1] + b]))) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))]
v.tube(gq + [gq[0]], RED, 2.0, 9)                          # the gap: its raw edge, cracks running out
rk = random.Random(21)
for k in range(5):
    a = gq[k % 4]; b = (rk.uniform(gq[0][0], gq[2][0]), rk.uniform(min(p[1] for p in gq), max(p[1] for p in gq)))
    pts = g['bolt'](rk, *a, a[0] + (a[0] - b[0]) * 1.4, a[1] + (a[1] - b[1]) * 1.4, 5, 6 * S)
    ad.line(pts, fill=dim(RED, 0.8), width=max(1, int(S))); gd.line(pts, fill=dim(RED, 0.6), width=3 * S)
lat = Image.new('RGB', (WS, HS)); ld = ImageDraw.Draw(lat)  # through the gap: the panels' lattice and a catwalk above
ZU = 3.0
for xx in np.arange(xs[GAP[0]] - 6, xs[GAP[0] + 1] + 6, 1.4):
    ld.line([P((xx, ys[GAP[1]] - 6, ceilZ(xx, ys[GAP[1]]) + ZU)), P((xx + 6, ys[GAP[1] + 1] + 6, ceilZ(xx, ys[GAP[1]]) + ZU))], fill=(90, 26, 24), width=max(1, int(S)))
    ld.line([P((xx, ys[GAP[1] + 1] + 6, ceilZ(xx, ys[GAP[1]]) + ZU)), P((xx + 6, ys[GAP[1]] - 6, ceilZ(xx, ys[GAP[1]]) + ZU))], fill=(90, 26, 24), width=max(1, int(S)))
ym = (ys[GAP[1]] + ys[GAP[1] + 1]) / 2
for dy in (-0.9, 0.9):                                     # the catwalk's rails across the gap
    ld.line([P((-XW, ym + dy, ceilZ(0, ym) + 1.6)), P((XW, ym + dy, ceilZ(0, ym) + 1.6))], fill=(255, 120, 60), width=2 * S)
for xx in np.arange(-XW, XW, 0.8):
    ld.line([P((xx, ym - 0.9, ceilZ(0, ym) + 1.6)), P((xx, ym + 0.9, ceilZ(0, ym) + 1.6))], fill=(160, 60, 34), width=max(1, int(S)))
gm = Image.new('L', (WS, HS)); ImageDraw.Draw(gm).polygon(gq, fill=255)
v.art.paste(lat, (0, 0), gm); v.glow.paste(lat.point(lambda c: c // 2), (0, 0), gm); v.ad = ImageDraw.Draw(v.art); v.gd = ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
v.tube(gq + [gq[0]], RED, 2.0, 9)

# ---- the street ----
for xg in np.arange(-30.0, 30.01, 3.0):                    # the ground's grid
    v.line3d((xg, -6, 0), (xg, YF, 0), dim(GRIDC, 0.45), 1.0, 3, steps=30, dimGlow=0.35)
for yg in np.arange(-6.0, YF, 3.0):
    v.line3d((-30, yg, 0), (30, yg, 0), dim(GRIDC, 0.35), 1.0, 2, steps=20, dimGlow=0.3)
for x in (-3.6, 3.6):                                      # the kerbs
    v.line3d((x, -6, 0.05), (x, YF, 0.05), dim(WHITE, 0.4), 1.2, 4, steps=30, dimGlow=0.5)
for yy in np.arange(-4.0, 90.0, 6.0):                      # the road's centre line
    v.line3d((0, yy, 0.03), (0, yy + 2.6, 0.03), dim(ORANGE, 0.7), 1.2, 4, steps=3)

HOUSES = []
for side in (-1, 1):
    for k, yy in enumerate(np.arange(12.0, 104.0, 11.0)):
        HOUSES.append((side, yy, k))
def house(side, yy, k):
    x0 = side * 8.5; x1 = side * 15.5; xl, xr = min(x0, x1), max(x0, x1)
    w = 3.4; h = 3.2; ridge = h + 2.4
    v.box(1, xl, xr, yy - w, yy + w, 0, h, fill=(13, 3, 7))
    xm = (xl + xr) / 2                                     # its roof: the ridge runs along the street
    for sg in (-1, 1):
        v.face(1, [(xl - 0.3, yy + sg * (w + 0.4), h), (xr + 0.3, yy + sg * (w + 0.4), h), (xr + 0.3, yy, ridge), (xl - 0.3, yy, ridge)],
               (0, sg, 0.8), fill=(15, 4, 8))
    for xe in (xl - 0.3, xr + 0.3):
        v.face(1, [(xe, yy - w - 0.4, h), (xe, yy + w + 0.4, h), (xe, yy, ridge)], (1 if xe > xm else -1, 0, 0), fill=(14, 3, 8))
    v.box(1, xm - 0.5 + side * 1.2, xm + 0.5 + side * 1.2, yy + 1.0, yy + 2.0, h, ridge + 0.6, fill=(13, 3, 7))   # its chimney
for side, yy, k in sorted(HOUSES, key=lambda h: -h[1]): house(side, yy, k)
rt = random.Random(44)
for side, yy, k in HOUSES:                                 # trees between the houses, cars at the kerb
    if k < 8:
        tx, ty = side * 7.4, yy + 5.5
        v.rod(1, (tx, ty, 0), (tx, ty, 2.4), 0.16, fill=(12, 3, 6))
        v.sphere(1, (tx, ty, 3.3), 1.15, n=7, scale=(1, 1, 0.85), fill=(15, 4, 8))
    if rt.random() < 0.5 and yy > 14:
        cx_ = side * 2.5; v.box(2, cx_ - 0.9, cx_ + 0.9, yy + 2.5, yy + 6.7, 0.25, 1.05, fill=(14, 3, 7))
        v.box(2, cx_ - 0.75, cx_ + 0.75, yy + 3.6, yy + 5.6, 1.05, 1.7, fill=(16, 4, 8))
v.render_faces(); ad, gd = v.ad, v.gd
rw2 = random.Random(31)
for side, yy, k in HOUSES:                                 # their lit windows and doors, facing the street
    xf = side * 8.5 - side * 0.02
    for dy in (-2.0, 2.0):
        if rw2.random() < 0.85:
            q = [P((xf, yy + dy - 0.7, 1.4)), P((xf, yy + dy + 0.7, 1.4)), P((xf, yy + dy + 0.7, 2.5)), P((xf, yy + dy - 0.7, 2.5))]
            ad.polygon(q, fill=dim(ORANGE, rw2.uniform(0.55, 0.85))); gd.polygon(q, fill=dim(ORANGE, 0.5))
            ad.line([((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2), ((q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2)], fill=(20, 5, 6), width=max(1, int(S)))
    q = [P((xf, yy - 0.5, 0)), P((xf, yy + 0.5, 0)), P((xf, yy + 0.5, 2.0)), P((xf, yy - 0.5, 2.0))]
    ad.polygon(q, fill=(30, 6, 10)); v.tube(q + [q[0]], dim(PINK, 0.6), 1.0, 3)
for side, yy, k in HOUSES:                                 # a mailbox at each gate
    b = np.array((side * 6.0, yy + 0.9, 0)); v.tube([P(b), P(b + (0, 0, 1.0))], dim(WHITE, 0.5), 1.0, 2)
    q = [P(b + (0, -0.3, 1.0)), P(b + (0, 0.3, 1.0)), P(b + (0, 0.3, 1.35)), P(b + (0, -0.3, 1.35))]
    ad.polygon(q, fill=(14, 3, 7)); v.tube(q + [q[0]], dim(v.neon(q[0][0]), 0.8), 1.0, 3)
    v.tube([P(b + (0, 0.3, 1.35)), P(b + (0, 0.3, 1.7)), P(b + (0, 0.05, 1.7))], RED, 1.0, 3)   # its little flag
for side in (-1, 1):                                       # picket fences along the front yards
    xf = side * 6.2
    for yy in np.arange(4.0, 104.0, 0.7):
        if abs(((yy - 12.0) % 11.0) - 0.0) < 0.75 or abs(((yy - 12.0) % 11.0) - 11.0) < 0.75: continue   # the gate at each path
        b, t = P((xf, yy, 0)), P((xf, yy, 1.0)); tp = P((xf, yy, 1.18))
        ad.line([b, t], fill=dim(WHITE, 0.55), width=max(1, int(S * 1.2))); ad.line([t, tp], fill=dim(WHITE, 0.55), width=max(1, int(S)))
    for zz in (0.35, 0.8):
        v.line3d((xf, 4, zz), (xf, 104, zz), dim(WHITE, 0.45), 1.0, 3, steps=40, dimGlow=0.4)
for side in (-1, 1):                                       # street lamps, each its pool of light
    for yy in np.arange(15.0, 110.0, 16.0):
        b = np.array((side * 4.3, yy, 0)); t = b + (0, 0, 4.2); hd_ = t + (-side * 1.0, 0, 0.1)
        v.tube([P(b), P(t), P(hd_)], dim(WHITE, 0.55), 1.2, 3)
        q = P(hd_); r_ = v.px(0.22, hd_)
        ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(255, 200, 170)); r2 = min(r_ * 2.5, 22 * S); gd.ellipse([q[0] - r2, q[1] - r2, q[0] + r2, q[1] + r2], fill=(170, 50, 28))
        pool = [P(hd_ + (2.4 * math.cos(a), 2.4 * math.sin(a), -4.28)) for a in np.linspace(0, 2 * math.pi, 30)]
        hd.polygon(pool, fill=(60, 26, 18))

gcx, gcy = (xs[GAP[0]] + xs[GAP[0] + 1]) / 2, ym       # pale light falling from the gap, dust in it
gnd = [P((x, y, 0.02)) for x, y in ((xs[GAP[0]] - 1.5, ys[GAP[1]] - 2), (xs[GAP[0] + 1] + 1.5, ys[GAP[1]] - 2), (xs[GAP[0] + 1] + 1.5, ys[GAP[1] + 1] + 2), (xs[GAP[0]] - 1.5, ys[GAP[1] + 1] + 2))]
bm = Image.new('L', (WS, HS)); bdr = ImageDraw.Draw(bm)
for k in range(4): bdr.polygon([gq[k], gq[(k + 1) % 4], gnd[(k + 1) % 4], gnd[k]], fill=80)
bm = bm.filter(ImageFilter.GaussianBlur(10 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [bm.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.72, 0.74)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
v.hd.polygon(gnd, fill=(80, 40, 40))
for _ in range(70):
    t = rk.random(); a_ = np.array(gq[rk.randrange(4)]); b_ = np.array(gnd[rk.randrange(4)]); p = a_ + (b_ - a_) * t + np.array((rk.uniform(-20, 20) * S, 0))
    r_ = rk.choice((1, 1, 2)) * S * 0.6; ad.ellipse([p[0] - r_, p[1] - r_, p[0] + r_, p[1] + r_], fill=(255, 210, 210))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('STOLEN SKY', 'Quicksand%5Bwght%5D.ttf', 120, 100, 'clean', spacing=20, variation=[400])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SK.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * np.clip((xs_ - 1250) / 260, 0, 1) ** 1.4            # the cavern's near wall would cross the title: the scene starts past it
    w['finish'](sa, (S_, A_, SH_ * 0), 'SK')
