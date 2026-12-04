# FINAL DIVIDE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (heaven against hell at a crossroads: on the left the road to a farmhouse, a windmill and a
# cornfield under a pale dawn; on the right a hellish city of spiked casino towers under a red sky, flames, smoke, a
# blood moon and a welcome sign of our own, SIN CITY), now built in depth (neon3d.py): the road from us forking, the
# farm and the city solid, the sign a lit diamond on its posts. Our own scene: no series' places or shots copied, the
# sign's words our own. The lone figure at the fork is left out.
#
#   python3 -I tools/expansion_art/finaldivide3d.py <fonts folder> <out folder> [tall|wide]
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



CAM, TARGET = (0.0, -14.0, 5.0), (0.0, 100.0, 5.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 800, 550, 820)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 480, 2130, 420, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]; MID = P((0, 100, 0))[0]
sky = np.zeros((HS, WS, 3), np.float32); ys = np.arange(HS)[:, None] / HZ; xs = np.arange(WS)[None, :]
t = np.clip(ys, 0, 1) ** 1.6
dawn = np.stack([30 + (150 - 30) * t, 10 + (70 - 10) * t, 20 + (70 - 20) * t], -1)
hell = np.stack([20 + (190 - 20) * t, 0 + 34 * t, 2 + 6 * t], -1)
wgt = np.clip((xs - MID) / (5 * S) + 0.5, 0, 1)[..., None]
sky = dawn * (1 - wgt) + hell * wgt
sky[int(HZ):] = (14, 4, 6)
v.art = Image.fromarray(sky.astype(np.uint8)); v.ad = ad = ImageDraw.Draw(v.art)
for y in range(int(HZ), HS): ad.line([(0, y), (WS, y)], fill=mix((30, 8, 10), (6, 1, 3), (y - HZ) / (HS - HZ)))

# ---- the dawn over the farm, the blood moon over the city ----
fq = P((-34, 55, 0)); hd.ellipse([fq[0] - 260 * S, fq[1] - 170 * S, fq[0] + 260 * S, fq[1] + 60 * S], fill=(150, 80, 64))
mq = (WS * (0.76 if MODE == 'tall' else 0.82), HZ * (0.4 if MODE == 'tall' else 0.36)); mr = (120 if MODE == 'tall' else 70) * S
hd.ellipse([mq[0] - mr * 2, mq[1] - mr * 2, mq[0] + mr * 2, mq[1] + mr * 2], fill=(130, 14, 10))
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(200, 36, 22)); gd.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(90, 10, 6))
for (dx, dy, rr) in ((-0.3, -0.2, 0.18), (0.2, 0.15, 0.13), (-0.08, 0.42, 0.1), (0.36, -0.36, 0.08), (-0.42, 0.28, 0.07)):
    ad.ellipse([mq[0] + dx * mr - rr * mr, mq[1] + dy * mr - rr * mr, mq[0] + dx * mr + rr * mr, mq[1] + dy * mr + rr * mr], fill=(120, 16, 10))
for k in range(4):                                                    # smoke across its face
    y = mq[1] - mr * 0.45 + k * mr * 0.27
    ad.line([(mq[0] - mr * 1.3, y + 6 * S * math.sin(k)), (mq[0] + mr * 1.4, y - 10 * S)], fill=(60, 8, 6), width=int((6 + 2 * k) * S))
    gd.line([(mq[0] - mr * 1.3, y + 6 * S * math.sin(k)), (mq[0] + mr * 1.4, y - 10 * S)], fill=(0, 0, 0), width=int((6 + 2 * k) * S))
v.tube([(mq[0] + mr * math.cos(a), mq[1] + mr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 80)], dim(RED, 0.9), 2.0, 10)

# ---- hell's city: flames behind spiked casino towers ----
r = random.Random(95)
for k in range(40):                                                   # flames licking up behind
    x = r.uniform(14, 80); y = 128.0; h = r.uniform(30, 75); w = r.uniform(2.5, 5.0)
    tongue = [P((x - w, y, 0)), P((x - w * 0.4, y, h * 0.55)), P((x + r.uniform(-1, 1), y, h)), P((x + w * 0.5, y, h * 0.5)), P((x + w, y, 0))]
    gd.polygon(tongue, fill=dim(mix(RED, ORANGE, r.random() * 0.6), 0.6)); ad.polygon(tongue, fill=mix((110, 12, 6), (200, 50, 12), r.random()))
hd.rectangle([P((14, 120, 0))[0], P((0, 120, 40))[1], WS, HZ + 20 * S], fill=(150, 34, 10))
TOW = []
for x, w, h in ((24, 6, 58), (36, 7, 66), (48, 6, 52), (60, 8, 62)):   # taller towers behind
    y0 = 116.0; TOW.append((x, x + w, y0, y0 + 6, h)); v.box(1, x, x + w, y0, y0 + 6, 0, h, fill=(14, 1, 4))
    for k in range(3):
        sx0, sx1 = x + w * k / 3, x + w * (k + 1) / 3; v.face(1, [(sx0, y0, h), (sx1, y0, h), (0.5 * (sx0 + sx1), y0 + 3, h + 5)], (0, -1, 0.3), fill=(14, 1, 4))
x = 15.0
while x < 70:
    w = r.uniform(4.5, 7); d = r.uniform(4, 7); h = r.uniform(18, 46); y0 = r.uniform(92, 108)
    TOW.append((x, x + w, y0, y0 + d, h)); v.box(1, x, x + w, y0, y0 + d, 0, h, fill=(14, 1, 4))
    for k in range(3):                                                 # spikes on top
        sx0, sx1 = x + w * k / 3, x + w * (k + 1) / 3; tip = (0.5 * (sx0 + sx1), y0 + d / 2, h + r.uniform(2, 5))
        v.face(1, [(sx0, y0, h), (sx1, y0, h), tip], (0, -1, 0.3), fill=(14, 1, 4))
    x += w + r.uniform(0.6, 2.0)
v.render_faces(); ad, gd = v.ad, v.gd
rw = random.Random(3)
for x0, x1, y0, y1, h in TOW:                                          # lit windows
    for zz in np.arange(3, h - 2, 3.0):
        for xx in np.arange(x0 + 0.8, x1 - 0.8, 1.6):
            if rw.random() < 0.55:
                q = [P((xx, y0 - 0.05, zz)), P((xx + 0.9, y0 - 0.05, zz)), P((xx + 0.9, y0 - 0.05, zz + 1.1)), P((xx, y0 - 0.05, zz + 1.1))]
                ad.polygon(q, fill=dim(mix(RED, ORANGE, rw.random()), 0.6))
for k in range(9):                                                    # smoke rolling over the city
    x = 18 + k * 6; z = 40 + r.uniform(0, 14); q = P((x, 115, z)); rr_ = v.px(r.uniform(5, 8), (x, 115, z))
    v.tube([(q[0] + rr_ * math.cos(a), q[1] + rr_ * 0.45 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], dim(RED, 0.25), 1.0, 5)

# ---- the farm in the dawn: a farmhouse, a windmill, a cornfield ----
FKF = 12.0
FX, FY = -30.0, 55.0
v.box(2, FX - 5, FX + 5, FY - 3.5, FY + 3.5, 0, 5, fill=(20, 5, 8))
for sd in (-1, 1):                                                    # its gable roof
    v.face(2, [(FX - 5.4, FY + sd * 3.9, 5), (FX + 5.4, FY + sd * 3.9, 5), (FX + 5.4, FY, 8.6), (FX - 5.4, FY, 8.6)], (0, sd, 1), fill=(20, 5, 8))
v.face(2, [(FX - 5, FY - 3.5, 5), (FX - 5, FY + 3.5, 5), (FX - 5, FY, 8.6)], (-1, 0, 0), fill=(20, 5, 8))
v.face(2, [(FX + 5, FY + 3.5, 5), (FX + 5, FY - 3.5, 5), (FX + 5, FY, 8.6)], (1, 0, 0), fill=(20, 5, 8))
WX, WY = -18.0, 62.0                                                  # the windmill's lattice tower
for a, b in (((-1.4, -1.4), (-0.3, -0.3)), ((1.4, -1.4), (0.3, -0.3)), ((-1.4, 1.4), (-0.3, 0.3)), ((1.4, 1.4), (0.3, 0.3))):
    v.rod(2, (WX + a[0], WY + a[1], 0), (WX + b[0], WY + b[1], 14), 0.14, fill=(20, 5, 8))
BX, BY = -44.0, 66.0                                                  # a barn with a gambrel roof
v.box(2, BX - 5, BX + 5, BY - 4, BY + 4, 0, 6, fill=(20, 5, 8))
prof = [(-5.4, 6), (-4.2, 9.2), (0, 11.2), (4.2, 9.2), (5.4, 6)]
v.face(2, [(BX - 5.02, BY + a, b) for a, b in prof[::-1]], (-1, 0, 0), fill=(20, 5, 8)); v.face(2, [(BX + 5.02, BY + a, b) for a, b in prof], (1, 0, 0), fill=(20, 5, 8))
for (a0, b0), (a1, b1) in zip(prof[:-1], prof[1:]):
    n = (0, b1 - b0, -(a1 - a0)); n = n if (a0 + a1) * n[1] + (b0 + b1 - 14) * n[2] > 0 else (0, -n[1], -n[2])
    v.face(2, [(BX - 5.02, BY + a0, b0), (BX + 5.02, BY + a0, b0), (BX + 5.02, BY + a1, b1), (BX - 5.02, BY + a1, b1)], n, fill=(20, 5, 8))
TX_, TY2 = -40.0, 46.0                                                # a water tower on legs
for a, b in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)): v.rod(2, (TX_ + a * 1.3, TY2 + b * 1.3, 0), (TX_ + a, TY2 + b, 9), 0.13, fill=(20, 5, 8))
v.cyl(2, (TX_, TY2, 9), (TX_, TY2, 13), 2.2, n=14, fill=(20, 5, 8))
v.render_faces(); ad, gd = v.ad, v.gd
bq = P((BX, BY - 4.05, 3)); bw = v.px(1.6, (BX, BY, 3)); v.tube([(bq[0] - bw, bq[1] + bw * 1.9), (bq[0] - bw, bq[1] - bw), (bq[0] + bw, bq[1] - bw), (bq[0] + bw, bq[1] + bw * 1.9)], dim(ORANGE, 0.6), 1.0, 3)
v.tube([(bq[0] - bw, bq[1] - bw), (bq[0] + bw, bq[1] + bw * 1.9)], dim(ORANGE, 0.45), 0.9, 2); v.tube([(bq[0] + bw, bq[1] - bw), (bq[0] - bw, bq[1] + bw * 1.9)], dim(ORANGE, 0.45), 0.9, 2)
v.tube([P((TX_ - 2.2 * math.cos(a), TY2 - 2.2 * math.sin(a) * 0 - 2.2, 13.6 - 0.6 * k)) for k, a in enumerate([0])] + [P((TX_, TY2 - 1, 15.2)), P((TX_ + 2.2, TY2 - 2.2, 13.6))], dim(PINK, 0.6), 1.0, 3)
for k in range(9):                                                   # a fence along the farm road
    t = k / 8; x = -1.4 - 3.0 + (-38 - (-4.4)) * t; y = FKF - 1.5 + (50 - (FKF - 1.5)) * t - 1.2
    v.line3d((x, y, 0), (x, y, 1.3), dim(ORANGE, 0.55), 1.0, 3, steps=3)
for z in (0.6, 1.15): v.line3d((-4.4, FKF - 2.7, z), (-38, 48.8, z), dim(ORANGE, 0.4), 0.9, 2, steps=30)
fw = [P((FX - 2.5, FY - 3.55, 1.6)), P((FX - 0.5, FY - 3.55, 1.6)), P((FX - 0.5, FY - 3.55, 3.4)), P((FX - 2.5, FY - 3.55, 3.4))]
ad.polygon(fw, fill=dim(ORANGE, 0.8)); gd.polygon(fw, fill=dim(ORANGE, 0.5))           # a lit window
for zz in (4, 8, 12): v.line3d((WX - 1.1, WY - 1.1, zz), (WX + 1.1, WY - 1.1, zz), dim(PINK, 0.6), 1.0, 3)
hub = (WX, WY - 0.6, 14.2); hq = P(hub)
for k in range(8):
    a = k * math.pi / 4 + 0.3; tip = (WX + 3.6 * math.cos(a), WY - 0.6, 14.2 + 3.6 * math.sin(a)); v.tube([hq, P(tip)], dim(PINK, 0.85), 1.3, 5)
v.tube([P((WX - 0.2, WY + 0.5, 14.2)), P((WX - 0.2, WY + 3.5, 14.6)), P((WX - 0.2, WY + 3.5, 12.6))], dim(PINK, 0.6), 1.0, 3)   # its tail vane
rc = random.Random(5)
for yy in np.arange(-11, 70, 1.4):                                   # the cornfield, row by row
    for xx in np.arange(-44, -3, 1.1):
        if xx > -3.2 - max(0, yy - 12) * 0.8 or (abs(xx - FX) < 7 and abs(yy - FY) < 6): continue
        if v.depth((xx, yy, 0)) < 2: continue
        h = rc.uniform(1.4, 2.2); a, b = P((xx, yy, 0)), P((xx + rc.uniform(-0.2, 0.2), yy, h))
        c_ = mix(ORANGE, PINK, rc.random() * 0.5); wd = max(1, int(S * min(3.5, 26 / v.depth((xx, yy, 0)))))
        gd.line([a, b], fill=dim(c_, 0.25), width=wd * 3); ad.line([a, b], fill=dim(c_, rc.uniform(0.5, 0.85)), width=wd)

# ---- the welcome sign of our own ----
SX, SY, SZ = 15.0, 50.0, 11.0
for dx in (-2.6, 2.6): v.box(3, SX + dx - 0.25, SX + dx + 0.25, SY + 0.3, SY + 0.8, 0, SZ - 3, fill=(18, 4, 6))
dia = [(-9.5, 0), (-7.5, 4.2), (0, 5.6), (7.5, 4.2), (9.5, 0), (7.5, -4.2), (0, -5.6), (-7.5, -4.2)]
v.face(3, [(SX + a, SY, SZ + b) for a, b in dia], (0, -1, 0), fill=(40, 6, 8))
v.face(3, [(SX + a, SY + 0.6, SZ + b) for a, b in dia[::-1]], (0, 1, 0), fill=(40, 6, 8))
for k in range(8):
    (a0, b0), (a1, b1) = dia[k], dia[(k + 1) % 8]; n = (b1 - b0, 0, -(a1 - a0))
    v.face(3, [(SX + a0, SY, SZ + b0), (SX + a1, SY, SZ + b1), (SX + a1, SY + 0.6, SZ + b1), (SX + a0, SY + 0.6, SZ + b0)], (n[0], 0, n[2]) if (a0 + a1) * n[0] + (b0 + b1) * n[2] > 0 else (-n[0], 0, -n[2]), fill=(40, 6, 8))
v.render_faces(); ad, gd = v.ad, v.gd
fp = [P((SX + a, SY - 0.02, SZ + b)) for a, b in dia]
v.tube(fp + [fp[0]], (255, 120, 80), 2.0, 9)
ip = [P((SX + a * 0.92, SY - 0.02, SZ + b * 0.88)) for a, b in dia]; v.tube(ip + [ip[0]], dim(ORANGE, 0.7), 1.0, 4)
U = v.px(1.0, (SX, SY, SZ))
for i, ch in enumerate('WELCOME'):                                    # a letter in each circle
    a = -5.4 + i * 1.8; q = P((SX + a, SY - 0.05, SZ + 3.0 + 0.4 * math.sin(math.pi * i / 6))); rr_ = 0.75 * U
    ad.ellipse([q[0] - rr_, q[1] - rr_, q[0] + rr_, q[1] + rr_], fill=(250, 220, 200)); gd.ellipse([q[0] - rr_ * 1.1, q[1] - rr_ * 1.1, q[0] + rr_ * 1.1, q[1] + rr_ * 1.1], outline=RED, width=max(1, int(0.2 * U)))
    ad.text(q, ch, fill=(160, 20, 20), anchor='mm', font=ImageFont.truetype(FONTS + '/BebasNeue-Regular.ttf', max(6, int(1.25 * U))))
ad.text(P((SX + 0.6, SY - 0.05, SZ + 1.2)), 'TO FABULOUS', anchor='mm', fill=(255, 220, 200), font=ImageFont.truetype(FONTS + '/KaushanScript-Regular.ttf', max(6, int(1.1 * U))))
f = ImageFont.truetype(FONTS + '/Rye-Regular.ttf', max(8, int(2.5 * U))); tq = P((SX, SY - 0.05, SZ - 1.6))
gd.text(tq, 'SIN CITY', anchor='mm', fill=RED, font=f); ad.text(tq, 'SIN CITY', anchor='mm', fill=(255, 225, 205), font=f)
st = P((SX, SY - 0.05, SZ + 7.6))
for k in range(10):                                                  # the star on top
    a = k * math.pi / 5; L = (1.6 if k % 2 == 0 else 0.8) * U; v.tube([st, (st[0] + L * math.cos(a - math.pi / 2), st[1] + L * math.sin(a - math.pi / 2))], ORANGE, 1.6, 5)
v.tube([P((SX, SY - 0.05, SZ + 5.6)), P((SX, SY - 0.05, SZ + 6.8))], dim(ORANGE, 0.8), 1.0, 3)
for k in range(13):
    q = P((SX - 9 + k * 1.5, SY - 0.05, SZ - 6.3)); gd.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=dim(ORANGE, 0.8)); ad.point(q, fill=(255, 220, 180))

# ---- the road from us, forking at the crossroads ----
FK = 12.0
for x in (-2.4, 2.4): v.line3d((x, -10, 0.02), (x * 0.6, FK, 0.02), dim(RED, 0.6), 1.4, 5, steps=30)
v.line3d((-1.4, FK, 0.02), (-34, 52, 0.02), dim(ORANGE, 0.75), 1.6, 7, steps=40); v.line3d((-1.4 - 3.0, FK - 1.5, 0.02), (-38, 50, 0.02), dim(ORANGE, 0.5), 1.2, 5, steps=40)
v.line3d((1.4, FK, 0.02), (40, 92, 0.02), dim(PINK, 0.75), 1.6, 7, steps=40); v.line3d((1.4 + 3.0, FK - 1.5, 0.02), (44, 90, 0.02), dim(PINK, 0.5), 1.2, 5, steps=40)
v.line3d((0, FK + 2, 0.02), (0, 60, 0.02), dim(RED, 0.3), 1.0, 3, steps=20)
rk = random.Random(21)
for _ in range(40):                                                  # the ground cracked and glowing on hell's side
    x, y = rk.uniform(3.0, 18), rk.uniform(-10, 40); pts = [(x, y)]
    for k in range(6): x += rk.uniform(-1.5, 2.5); y += rk.uniform(0.5, 2.5); pts.append((x, y))
    if v.depth((pts[0][0], pts[0][1], 0)) < 3: continue
    q = [P((a, b, 0.02)) for a, b in pts]; gd.line(q, fill=dim(RED, 0.55), width=int(5 * S)); ad.line(q, fill=dim(ORANGE, 0.8), width=max(1, int(1.3 * S)))
SPX, SPY = 0.0, FK + 3.5                                                # a signpost at the fork, an arm each way
v.box(4, SPX - 0.15, SPX + 0.15, SPY - 0.15, SPY + 0.15, 0, 4.2, fill=(20, 5, 8))
v.box(4, SPX - 2.6, SPX - 0.2, SPY - 0.2, SPY, 3.2, 3.8, fill=(20, 5, 8)); v.box(4, SPX + 0.2, SPX + 2.6, SPY - 0.2, SPY, 2.4, 3.0, fill=(20, 5, 8))
v.render_faces(); ad, gd = v.ad, v.gd
for zc, sd, col in ((3.5, -1, ORANGE), (2.7, 1, PINK)):
    tip = P((SPX + sd * 3.1, SPY - 0.22, zc)); a = P((SPX + sd * 2.6, SPY - 0.22, zc + 0.3)); b = P((SPX + sd * 2.6, SPY - 0.22, zc - 0.3))
    v.tube([P((SPX + sd * 0.2, SPY - 0.22, zc + 0.3)), a, tip, b, P((SPX + sd * 0.2, SPY - 0.22, zc - 0.3))], col, 1.2, 4)
WHX, WHY, WHZ, WHR = 52.0, 86.0, 15.0, 11.0                            # a big wheel on fire among the towers
rim = [P((WHX + WHR * math.cos(a), WHY, WHZ + WHR * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 60)]
v.tube(rim, dim(ORANGE, 0.9), 1.6, 7); v.tube([P((WHX + WHR * 0.93 * math.cos(a), WHY, WHZ + WHR * 0.93 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 60)], dim(RED, 0.6), 1.0, 3)
for k in range(12):
    a = k * math.pi / 6; v.tube([P((WHX, WHY, WHZ)), P((WHX + WHR * math.cos(a), WHY, WHZ + WHR * math.sin(a)))], dim(RED, 0.55), 0.9, 3)
    c = P((WHX + WHR * math.cos(a), WHY, WHZ + WHR * math.sin(a) - 1.2)); cw = v.px(0.7, (WHX, WHY, WHZ))
    ad.rectangle([c[0] - cw, c[1] - cw * 0.6, c[0] + cw, c[1] + cw * 0.9], outline=dim(ORANGE, 0.8), width=max(1, S))
for leg in (-1, 1): v.tube([P((WHX + leg * 5, WHY, 0)), P((WHX, WHY, WHZ)), P((WHX + leg * 5, WHY + 0.1, 0))], dim(ORANGE, 0.6), 1.2, 4)
fl = Image.new('L', (WS, HS)); fd_ = ImageDraw.Draw(fl); rf = random.Random(4)
for k in range(16):                                                  # its flames
    a = rf.uniform(0.1, math.pi - 0.1) if rf.random() < 0.6 else rf.uniform(0, 2 * math.pi); bq_ = P((WHX + WHR * math.cos(a), WHY - 0.2, WHZ + WHR * math.sin(a))); h_ = v.px(rf.uniform(2, 5), (WHX, WHY, WHZ)); w_ = h_ * 0.35
    fd_.polygon([(bq_[0] - w_, bq_[1]), (bq_[0] + rf.uniform(-w_, w_), bq_[1] - h_), (bq_[0] + w_, bq_[1])], fill=200)
fl = fl.filter(ImageFilter.GaussianBlur(2 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [fl.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.26, 0.08)])); v.glow = ImageChops.add(v.glow, Image.merge('RGB', [fl.point(lambda c, m=m: int(c * m)) for m in (0.8, 0.1, 0.03)]))
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
sm = Image.new('L', (WS, HS)); smd = ImageDraw.Draw(sm); rs2 = random.Random(12)   # a column of smoke rising from the city
for k in range(22):
    t = k / 21; c3 = (34 + 10 * t + 4 * math.sin(t * 5), 118, 45 + 70 * t); q = P(c3); r_ = v.px(3 + 9 * t, c3)
    smd.ellipse([q[0] - r_, q[1] - r_ * 0.8, q[0] + r_, q[1] + r_ * 0.8], fill=int(60 * (1 - 0.6 * t)))
sm = sm.filter(ImageFilter.GaussianBlur(10 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [sm.point(lambda c, m=m: int(c * m)) for m in (0.55, 0.12, 0.08)])); v.ad = ad = ImageDraw.Draw(v.art)
for dx, dy, sz in ((-60, -70, 1.0), (-20, -110, 0.8), (30, -85, 0.7), (60, -130, 0.6)):   # morning birds over the farm
    c = (fq[0] + dx * S * 1.5, fq[1] + dy * S * 1.5); L_ = 14 * S * sz
    wing = [(c[0] - L_, c[1] - L_ * 0.3), (c[0] - L_ * 0.45, c[1] - L_ * 0.4), (c[0], c[1]), (c[0] + L_ * 0.45, c[1] - L_ * 0.4), (c[0] + L_, c[1] - L_ * 0.3)]
    ad.line(wing, fill=(24, 6, 10), width=max(2, int(2.4 * S * sz)), joint='curve')
re = random.Random(7)
for _ in range(220):                                                 # embers rising over the city
    x, y, z = re.uniform(10, 70), re.uniform(60, 120), re.uniform(1, 45); q = P((x, y, z)); b_ = re.random()
    ad.point(q, fill=dim(mix(ORANGE, (255, 220, 160), b_), 0.4 + 0.6 * b_))
    if b_ > 0.9: gd.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=ORANGE)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('FINAL DIVIDE', 'IMFeENsc28P.ttf', 118, 100, 'carved', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_FD.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1100) / 600, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'FD')
