# NIGHTDRIVE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a highway at night racing to a skyline, streetlights passing, a car's tail lights ahead, a
# low moon, the title a hot-pink neon script), now built in depth (neon3d.py): the road running away to the city,
# solid streetlights on both sides with their pools of light, the car solid (a generic 1970s fastback seen from
# behind), its tail lights across its back, the wet road giving back every light, the far lights streaked by speed.
# Our own design: no film's car, characters, places or songs.
#
#   python3 -I tools/expansion_art/nightdrive3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (1.0, -1.0, 1.55), (1.0, 100.0, 1.55)          # level, low behind the car
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 780, 550, 640)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = int(v.hz * S)
FAR = 260.0

# ---- the sky, stars, the moon ----
for y in range(HS):
    if y < HZ:
        t = (y / HZ) ** 2.2; ad.line([(0, y), (WS, y)], fill=mix((6, 0, 6), (120, 16, 54), t))
    else:
        t = min(1.0, (y - HZ) / (HS - HZ)); ad.line([(0, y), (WS, y)], fill=mix((26, 3, 12), (4, 0, 2), t ** 0.6))
rs = random.Random(5)
for _ in range(110 if MODE == 'tall' else 260):
    ad.point((rs.uniform(0, WS), rs.uniform(0, HZ * 0.55)), fill=dim(WHITE, rs.uniform(0.2, 0.55)))
moon = np.array((-150.0, 420.0, 62.0)); mc = P(moon); mr = v.px(26.0, moon)
hd.ellipse([mc[0] - mr * 4, mc[1] - mr * 4, mc[0] + mr * 4, mc[1] + mr * 4], fill=(100, 16, 24))
gd.ellipse([mc[0] - mr * 1.3, mc[1] - mr * 1.3, mc[0] + mr * 1.3, mc[1] + mr * 1.3], fill=(120, 18, 26))
for k in range(18):
    t = k / 17; rr = mr * (1 - 0.5 * t)
    ad.ellipse([mc[0] - rr, mc[1] - rr, mc[0] + rr, mc[1] + rr], fill=mix((220, 70, 90), (255, 175, 150), t))
for k in range(5):                                          # thin cloud bands across it
    yy = mc[1] - mr * 0.6 + k * mr * 0.32
    ad.line([(mc[0] - mr * 1.6, yy), (mc[0] + mr * 1.4, yy)], fill=(40, 6, 20), width=max(1, int(mr * 0.07)))

# ---- the far city on the horizon ----
rc = random.Random(31); TOWERS = []
x = -200.0 if MODE == 'tall' else -700.0
while x < (200 if MODE == 'tall' else 320):
    w = rc.uniform(6, 16); h = rc.uniform(8, 30) * (1.6 if abs(x) < 50 else 1.0)
    yb = FAR + rc.uniform(0, 40)
    if abs(x + w / 2) > 7: v.box(1, x, x + w, yb, yb + w, 0, h); TOWERS.append((x, w, yb, h))
    x += w + rc.uniform(0.5, 4)
v.render_faces(); ad, gd = v.ad, v.gd
for (x, w, yb, h) in TOWERS:                                # lit windows
    for _ in range(int(w * h / 18)):
        wx = x + rc.uniform(0.6, w - 0.6); wz = rc.uniform(1, h - 1)
        q = P((wx, yb - 0.01, wz)); s_ = max(1, int(v.px(0.5, (wx, yb, wz))))
        ad.rectangle([q[0], q[1], q[0] + s_, q[1] + s_], fill=dim(mix(ORANGE, PINK, rc.random()), rc.uniform(0.4, 0.9)))
    if rc.random() < 0.35:                                  # a red light on the roof
        q = P((x + w / 2, yb, h + 0.6)); gd.ellipse([q[0] - 3 * S, q[1] - 3 * S, q[0] + 3 * S, q[1] + 3 * S], fill=RED)

# ---- the road ----
RW = 5.6
road = [P((-RW, 2.0, 0)), P((RW, 2.0, 0)), P((RW, FAR, 0)), P((-RW, FAR, 0))]
ad.polygon(road, fill=(14, 2, 8))
v.line3d((-RW, 1.5, 0.01), (-RW, FAR, 0.01), RED, 1.6, 8, steps=80)
v.line3d((RW, 1.5, 0.01), (RW, FAR, 0.01), RED, 1.6, 8, steps=80)
v.line3d((-RW - 3.5, 1.5, 0.01), (-RW - 3.5, FAR, 0.01), dim(PINK, 0.5), 1.0, 4, steps=60, dimGlow=0.4)  # the hard shoulder's edge
v.line3d((RW + 3.5, 1.5, 0.01), (RW + 3.5, FAR, 0.01), dim(ORANGE, 0.5), 1.0, 4, steps=60, dimGlow=0.4)
yy = 1.5
while yy < FAR:                                             # the dashes down the middle
    q = [P((-0.08, yy, 0.01)), P((0.08, yy, 0.01)), P((0.08, yy + 3.0, 0.01)), P((-0.08, yy + 3.0, 0.01))]
    fd_ = min(1.0, 18.0 / v.depth((0, yy, 0))) ** 0.0; nr = min(1.0, v.depth((0, yy, 0)) / 14.0)
    ad.polygon(q, fill=mix((70, 20, 24), (255, 205, 175), 0.35 + 0.65 * nr)); gd.polygon(q, fill=dim(ORANGE, 0.6 * nr))
    yy += 9.0

# ---- the streetlights ----
LAMPS = []
for k in range(0 if MODE == 'tall' else 1, 26):
    ly = 6.0 + k * 13.0
    for sd in (-1, 1):
        lx = sd * (RW + 2.2)
        v.cyl(3, (lx, ly, 0), (lx, ly, 9.0), 0.16, n=8)
        v.boxAlong(3, (lx, ly, 9.0), (lx - sd * 2.6, ly, 9.25), 0.18, 0.14)
        v.box(3, lx - sd * 2.6 - 0.45, lx - sd * 2.6 + 0.45, ly - 0.22, ly + 0.22, 8.95, 9.25)
        LAMPS.append((lx - sd * 2.6, ly))
v.line3d((-RW - 0.6, 1.5, 0.45), (-RW - 0.6, FAR, 0.45), dim(PINK, 0.8), 1.2, 5, steps=80)   # the crash barriers
v.line3d((RW + 0.6, 1.5, 0.45), (RW + 0.6, FAR, 0.45), dim(ORANGE, 0.8), 1.2, 5, steps=80)
for k in range(80):
    by = 2.0 + k * 3.2
    for sd in (-1, 1):
        v.line3d((sd * (RW + 0.6), by, 0), (sd * (RW + 0.6), by, 0.45), dim(v.neon(P((sd * RW, by, 0))[0]), 0.5), 0.8, 2, steps=2, dimGlow=0.3)

# ---- the lamps lit: their heads, their pools on the road, their streaks in the wet ----
LAMPMASK = Image.new('L', (WS, HS)); lmd = ImageDraw.Draw(LAMPMASK)
for (lx, ly) in LAMPS:
    q = P((lx, ly, 8.92)); rr = max(1.5 * S, v.px(0.45, (lx, ly, 9)))
    if v.depth((lx, ly, 9)) < 1: continue
    ad.ellipse([q[0] - rr, q[1] - rr * 0.4, q[0] + rr, q[1] + rr * 0.4], fill=(255, 200, 185))
    gd.ellipse([q[0] - rr * 2.2, q[1] - rr * 1.3, q[0] + rr * 2.2, q[1] + rr * 1.3], fill=mix(ORANGE, RED, 0.55))
    lmd.ellipse([q[0] - rr * 2.2, q[1] - rr * 1.3, q[0] + rr * 2.2, q[1] + rr * 1.3], fill=255)
    pool = [P((lx + 3.2 * math.cos(a), ly + 3.2 * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 24)]
    hd.polygon(pool, fill=(70, 18, 20))
    a_ = P((lx, ly, 0.0)); b_ = P((lx, ly, -5.0))             # the wet road's streak under it
    wdt = max(1, int(v.px(0.35, (lx, ly, 0))))
    gd.line([a_, b_], fill=dim(mix(ORANGE, RED, 0.3), 0.45), width=wdt)

# ---- the car: a generic 1970s fastback, seen from behind ----
CX0, CY0 = 2.1, 5.4
def Wc(u, w, z): return (CX0 - w, CY0 + u, z)
D3, E3 = np.array((0, 1.0, 0)), np.array((-1.0, 0, 0))
L2 = 2.45
PROF = [(L2, 0.32), (L2 + 0.04, 0.68), (0.55, 0.8), (0.15, 0.82), (-0.45, 1.24), (-1.05, 1.27), (-2.15, 0.94),
        (-L2, 0.9), (-L2 - 0.04, 0.42), (-L2 + 0.12, 0.2)]
HW = lambda u: 0.95
GLASS = {3, 5}
for sg in (-1, 1):
    pts = [np.array(Wc(u, sg * HW(u), z)) for u, z in PROF]
    v.face(7, pts if sg < 0 else pts[::-1], E3 * sg)
for i in range(len(PROF)):
    (u0, z0), (u1, z1) = PROF[i], PROF[(i + 1) % len(PROF)]
    q = [np.array(Wc(u0, -HW(u0), z0)), np.array(Wc(u1, -HW(u1), z1)), np.array(Wc(u1, HW(u1), z1)), np.array(Wc(u0, HW(u0), z0))]
    t = np.array((u1 - u0, z1 - z0)); nrm2 = np.array((t[1], -t[0])); nrm2 /= np.linalg.norm(nrm2) + 1e-9
    nn = D3 * nrm2[0] + np.array((0, 0, 1.0)) * nrm2[1]
    v.face(7, q, nn, fill=(30, 8, 18) if i in GLASS else None)
for sg in (-1, 1):                                          # side windows, inset
    wq = [np.array(Wc(u, sg * (HW(u) - 0.05), z)) for u, z in ((0.05, 0.86), (-0.45, 1.18), (-1.05, 1.2), (-1.95, 0.96))]
    wq = [p_ + E3 * sg * 0.06 for p_ in wq]
    v.face(7, wq if sg < 0 else wq[::-1], E3 * sg, fill=(28, 8, 16))
WHEELS = [-L2 + 0.72, L2 - 0.75]
for wu in WHEELS:
    v.cyl(6, Wc(wu, 1.0, 0.34), Wc(wu, 0.72, 0.34), 0.34, n=18)
    v.cyl(6, Wc(wu, -0.72, 0.34), Wc(wu, -1.0, 0.34), 0.34, n=18)
# the ducktail spoiler across the deck's end
v.face(7, [np.array(Wc(-L2 + 0.02, 0.95, 0.9)), np.array(Wc(-L2 + 0.02, -0.95, 0.9)), np.array(Wc(-L2 - 0.12, -0.95, 1.02)), np.array(Wc(-L2 - 0.12, 0.95, 1.02))], (0, -0.6, 0.8))
v.face(7, [np.array(Wc(-L2 - 0.12, 0.95, 1.02)), np.array(Wc(-L2 - 0.12, -0.95, 1.02)), np.array(Wc(-L2 - 0.12, -0.95, 0.9)), np.array(Wc(-L2 - 0.12, 0.95, 0.9))], (0, -1, 0))
carMask = v.render_faces(); ad, gd = v.ad, v.gd
v.halo = Image.composite(Image.new('RGB', (WS, HS)), v.halo, carMask.filter(ImageFilter.MaxFilter(9))); v.hd = ImageDraw.Draw(v.halo); hd = v.hd

# the tail lights across its back, the plate, the exhaust's glow
rz0, rz1 = 0.55, 0.78; ru = -L2 - 0.045
for sg in (-1, 1):
    a_, b_ = sorted((sg * 0.12, sg * 0.88))
    q = [P(Wc(ru, a_, rz0)), P(Wc(ru, b_, rz0)), P(Wc(ru, b_, rz1)), P(Wc(ru, a_, rz1))]
    gd.polygon(q, fill=(170, 0, 12)); ad.polygon(q, fill=(190, 6, 22))
    for j in range(1, 4):                                   # the lenses' ribs
        ww = a_ + (b_ - a_) * j / 4; ad.line([P(Wc(ru, ww, rz0)), P(Wc(ru, ww, rz1))], fill=(150, 8, 20), width=max(1, S // 2))
    inner = [P(Wc(ru, a_ + 0.05 * sg, rz0 + 0.06)), P(Wc(ru, b_ - 0.05 * sg, rz0 + 0.06)), P(Wc(ru, b_ - 0.05 * sg, rz1 - 0.06)), P(Wc(ru, a_ + 0.05 * sg, rz1 - 0.06))]
    ad.polygon(inner, fill=(255, 36, 40))
    c_ = np.mean([p[0] for p in q]), np.mean([p[1] for p in q]); rr = v.px(0.8, Wc(ru, 0, 0.6))
    hd.ellipse([c_[0] - rr, c_[1] - rr * 0.6, c_[0] + rr, c_[1] + rr * 0.6], fill=(150, 10, 20))
pq = [P(Wc(ru, -0.22, 0.32)), P(Wc(ru, 0.22, 0.32)), P(Wc(ru, 0.22, 0.47)), P(Wc(ru, -0.22, 0.47))]
ad.polygon(pq, fill=(60, 30, 36)); gd.polygon(pq, fill=(60, 24, 24))
v.tube([P(Wc(ru, -0.95, 0.9)), P(Wc(ru, 0.95, 0.9))], mix(PINK, WHITE, 0.2), 1.2, 5)    # the deck lid's edge, chrome
v.tube([P(Wc(ru - 0.02, -0.98, 0.3)), P(Wc(ru - 0.02, 0.98, 0.3))], dim(ORANGE, 0.9), 1.4, 5)   # the bumper
for sg in (-0.55, 0.55):
    e = P(Wc(ru - 0.05, sg, 0.2)); er = v.px(0.06, Wc(ru, 0, 0.2))
    ad.ellipse([e[0] - er, e[1] - er * 0.7, e[0] + er, e[1] + er * 0.7], fill=(20, 4, 8), outline=dim(ORANGE, 0.7), width=max(1, S))
for j in range(7):                                          # louvres over the rear glass
    t = (j + 0.6) / 7.4; uu = -1.05 + (-2.15 + 1.05) * t; zz = 1.27 + (0.94 - 1.27) * t
    v.tube([P(Wc(uu, -0.82, zz + 0.04)), P(Wc(uu, 0.82, zz + 0.04))], dim(v.neon(P(Wc(uu, 0, zz))[0]), 0.8), 1.4, 4, dimGlow=0.5)
# twin stripes over the roof, the wheels' rims, the side's chrome line
for sw in (-0.22, 0.22):
    v.tube([P(Wc(u, sw, z + 0.01)) for u, z in PROF[3:5]], dim(ORANGE, 0.85), 1.1, 4, dimGlow=0.5)
v.tube([P(Wc(u, 0.96, 0.62)) for u in np.linspace(L2, -L2, 30)], PINK, 1.2, 5)
for wu in WHEELS:
    v.tube([P(Wc(wu + 0.34 * math.cos(a), 1.01, 0.34 + 0.34 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 34)], RED, 1.3, 5)
    v.tube([P(Wc(wu + 0.2 * math.cos(a), 1.02, 0.34 + 0.2 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 26)], mix(ORANGE, WHITE, 0.2), 1.0, 3)
CARART = v.art.copy(); CARGLOW = Image.composite(v.glow, Image.new('RGB', (WS, HS)), carMask)
# its headlights' throw on the road far ahead
hd.polygon([P(Wc(L2, -0.6, 0)), P(Wc(L2, 0.6, 0)), P(Wc(L2 + 40, 3.0, 0)), P(Wc(L2 + 40, -3.0, 0))], fill=(70, 30, 26))

# the far lights streaked by speed: the lamps' and city's glow smeared towards the vanishing point
vp = np.array(P((CAM[0], 1e4, CAM[2])))
glw = v.glow; acc = np.asarray(glw, np.float32).copy()
for k in range(1, 25):
    sc_ = 1 + 0.007 * k
    big = glw.transform((WS, HS), Image.AFFINE, (1 / sc_, 0, vp[0] - vp[0] / sc_, 0, 1 / sc_, vp[1] - vp[1] / sc_), Image.BILINEAR)
    acc += np.asarray(big, np.float32) * (0.24 * (1 - k / 25))
cm = np.asarray(carMask.filter(ImageFilter.MaxFilter(5)), np.float32)[..., None] / 255
acc = acc * (1 - cm) + np.asarray(glw, np.float32) * cm
v.glow = Image.fromarray(np.clip(acc * 0.6, 0, 255).astype(np.uint8)); v.gd = ImageDraw.Draw(v.glow); gd = v.gd

out = v.render(halo=80)
# the car stays solid: only its own lights glow on it, the street's glow kept faint over it
cm2 = np.asarray(carMask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.5 * S)), np.float32)[..., None] / 255 * 0.8
own = ImageChops.add(ImageChops.add(CARART, CARGLOW.filter(ImageFilter.GaussianBlur(6 * S))), CARGLOW.filter(ImageFilter.GaussianBlur(2 * S)))
out = Image.fromarray(np.clip(np.asarray(out, np.float32) * (1 - cm2) + np.asarray(own, np.float32) * cm2, 0, 255).astype(np.uint8))
# the wet road gives back what's above it
oa = np.asarray(out, np.float32)
band = oa[:HZ][::-1]; n_ = min(band.shape[0], HS - HZ)
rows = np.arange(n_)
shift = (np.sin(rows / (3.0 * S)) * (0.5 + rows / (160 * S)) * S).astype(int)
refl = np.stack([np.roll(band[i], shift[i], axis=0) for i in range(n_)])
fade = (0.3 * np.exp(-rows / (0.14 * n_)))[:, None, None]
cmk = 1 - np.asarray(carMask, np.float32)[HZ:HZ + n_, :, None] / 255
oa[HZ:HZ + n_] += refl * fade * cmk
# the car's tail lights mirrored on the road under it
carBottom = int(P(Wc(-L2, 0, 0))[1])
seg = oa[int(P(Wc(-L2, 0, 0.9))[1]):carBottom][::-1]
m_ = min(seg.shape[0], HS - carBottom)
red = np.clip(np.asarray(Image.fromarray(np.clip(seg[:m_], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3 * S)), np.float32) - 60, 0, 255) * np.array((0.9, 0.2, 0.3))
cx0_, cx1_ = int(P(Wc(-L2, 1.0, 0.5))[0]), int(P(Wc(-L2, -1.0, 0.5))[0])
colk = np.zeros(WS, np.float32); colk[max(0, cx0_):cx1_] = 1
colk = np.convolve(colk, np.ones(9 * S) / (9 * S), 'same')
oa[carBottom:carBottom + m_] += red * np.linspace(0.45, 0.0, m_)[:, None, None] * colk[None, :, None]
out = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('Nightdrive', 'Yellowtail-Regular.ttf', 200, 90, 'tube'); TKW = {}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_ND.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'ND')
