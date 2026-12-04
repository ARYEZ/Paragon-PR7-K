# GUNSLINGER's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (high noon on the plain: the sun high over the mesas, a frontier town where the road runs
# out, a water tower, a church steeple, heat haze, cacti; no centre figure), now built in depth (neon3d.py): on the
# dirt road leading into town, saguaros either side, the main street's false fronts and porches facing each other, the
# water tower and the church at the street's end, the mesas standing up behind, the sun burning over them. Our own
# scene: no film's town or shot copied.
#
#   python3 -I tools/expansion_art/gunslinger3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -12.0, 2.4), (0.0, 60.0, 9.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 820, 550, 790)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 840, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = P((0, 5000, 0))[1]
TY_ = 26.0                                                 # the town's front row faces the road; the road runs on between
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((18, 3, 6), (150, 48, 24), min(1, max(0, y / HZ)) ** 1.5) if y < HZ else (30, 9, 6))

# ---- the sun, high over the mesas ----
sq = P((0, 600, 215)) if MODE == 'tall' else P((14, 600, 110)); sr = (190 if MODE == 'tall' else 120) * S
hd.ellipse([sq[0] - sr * 1.7, sq[1] - sr * 1.7, sq[0] + sr * 1.7, sq[1] + sr * 1.7], fill=(150, 56, 32))
for k, c in enumerate(((200, 60, 34), (225, 76, 40), (240, 92, 48))):
    rr = sr * (1 - 0.06 * k); ad.ellipse([sq[0] - rr, sq[1] - rr, sq[0] + rr, sq[1] + rr], fill=c)
for k in range(7):                                         # bands across the sun, as heat and the family's look
    yy = sq[1] + sr * (0.15 + 0.12 * k); hw = math.sqrt(max(0, sr * sr - (yy - sq[1]) ** 2))
    ad.rectangle([sq[0] - hw, yy, sq[0] + hw, yy + sr * (0.02 + 0.012 * k)], fill=(150, 50, 30))
gd.ellipse([sq[0] - sr, sq[1] - sr, sq[0] + sr, sq[1] + sr], outline=(255, 100, 60), width=6 * S)

# ---- the mesas: flat-topped and steep, extruded back ----
def mesa(xs, y, depth, col=(18, 4, 4)):
    for i in range(len(xs) - 1):
        (x0, z0), (x1, z1) = xs[i], xs[i + 1]
        v.face(0, [(x0, y, z0), (x1, y, z1), (x1, y + depth, z1), (x0, y + depth, z0)], None, fill=(22, 6, 5))   # its top or slope
    v.face(0, [(xs[0][0], y, 0)] + [(x, y, z) for x, z in xs] + [(xs[-1][0], y, 0)], (0, -1, 0), fill=col)
L = 1.0 if MODE == 'tall' else 1.1
mesa([(-130 * L, 0), (-120 * L, 24), (-96 * L, 26), (-80 * L, 50), (-40 * L, 52), (-30 * L, 30), (-14 * L, 24), (-6 * L, 0)], 190.0, 40.0)
mesa([(6 * L, 0), (16 * L, 22), (30 * L, 26), (44 * L, 44), (96 * L, 46), (106 * L, 26), (130 * L, 20), (150 * L, 0)], 210.0, 40.0)
mesa([(-30, 0), (-24, 12), (-8, 13), (-2, 0)], 150.0, 20.0, (20, 5, 5))
v.render_faces(); ad, gd = v.ad, v.gd

# ---- the ground: the plain, the road into town ----
for xg in np.arange(-60.0, 60.01, 4.0):
    v.line3d((xg, -6, 0), (xg, 140, 0), dim(GRIDC, 0.35), 1.0, 3, steps=30, dimGlow=0.3)
for yg in np.arange(-6.0, 140, 4.0):
    v.line3d((-60, yg, 0), (60, yg, 0), dim(GRIDC, 0.28), 1.0, 2, steps=24, dimGlow=0.25)
for x in (-2.6, 2.6):                                      # the road's edges, its wheel ruts
    v.line3d((x, -8, 0.02), (x * 1.1, TY_, 0.02), dim(ORANGE, 0.6), 1.3, 5, steps=30)
for x in (-1.3, 1.3):
    v.line3d((x, -8, 0.02), (x, TY_, 0.02), dim(RED, 0.35), 1.0, 3, steps=30)

# ---- the town: the main street's false fronts and porches, the water tower, the church at the end ----
rb = random.Random(91)
BLD = []
for side in (-1, 1):
    x = 3.4
    while x < 22:
        w = rb.uniform(3.6, 5.2); h = rb.uniform(3.6, 5.2); fh = h + rb.uniform(1.4, 2.8)
        BLD.append((side, x, w, h, fh)); x += w + rb.uniform(0.4, 1.4)
def bx(side, x, w): return (min(side * x, side * (x + w)), max(side * x, side * (x + w)))
def building(side, x, w, h, fh):
    xl, xr = bx(side, x, w)
    v.box(1, xl, xr, TY_, TY_ + 7, 0, h, fill=(14, 4, 4))
    v.box(1, xl, xr, TY_ - 0.3, TY_, 0, fh, fill=(16, 5, 5))       # the false front
for b in sorted(BLD, key=lambda b: -abs(b[1])): building(*b)
WTX, WTY = -11.0, 38.0                                      # the water tower
for dx in (-1.2, 1.2):
    for dy in (-1.2, 1.2):
        v.rod(1, (WTX + dx * 1.3, WTY + dy * 1.3, 0), (WTX + dx, WTY + dy, 9.0), 0.13, fill=(12, 3, 3))
v.cyl(1, (WTX, WTY, 9.0), (WTX, WTY, 12.5), 2.0, n=14, fill=(16, 5, 4))
for k in range(14):
    a0, a1 = 2 * math.pi * k / 14, 2 * math.pi * (k + 1) / 14
    v.face(1, [(WTX + 2.2 * math.cos(a0), WTY + 2.2 * math.sin(a0), 12.5), (WTX + 2.2 * math.cos(a1), WTY + 2.2 * math.sin(a1), 12.5), (WTX, WTY, 14.2)], None, seams=False, fill=(17, 5, 4))
CY_ = 46.0                                                 # the church across the street's end, its steeple
v.box(1, -3.5, 3.5, CY_, CY_ + 9, 0, 5.0, fill=(15, 4, 5))
v.face(1, [(-3.5, CY_, 5.0), (3.5, CY_, 5.0), (0, CY_, 8.0)], (0, -1, 0), fill=(15, 4, 5))
for sd in (-1, 1): v.face(1, [(sd * 3.5, CY_, 5.0), (0, CY_, 8.0), (0, CY_ + 9, 8.0), (sd * 3.5, CY_ + 9, 5.0)], (sd, 0, 1.2), fill=(17, 5, 5))
v.box(1, -1.1, 1.1, CY_ - 0.5, CY_ + 1.7, 0, 11.0, fill=(15, 4, 5))
for k in range(4):
    a0, a1 = math.pi / 2 * k + math.pi / 4, math.pi / 2 * (k + 1) + math.pi / 4
    v.face(1, [(1.55 * math.cos(a0), CY_ + 0.6 + 1.55 * math.sin(a0), 11.0), (1.55 * math.cos(a1), CY_ + 0.6 + 1.55 * math.sin(a1), 11.0), (0, CY_ + 0.6, 14.5)], None, fill=(17, 5, 5))
v.render_faces(); ad, gd = v.ad, v.gd
for side, x, w, h, fh in BLD:                              # the false fronts' stepped tops, signs, windows, doors, porches
    xl, xr = bx(side, x, w); fy = TY_ - 0.32
    q = [P((xl, fy, 0)), P((xl, fy, fh)), P((xl + 0.5, fy, fh)), P((xl + 0.5, fy, fh + 0.5)), P((xr - 0.5, fy, fh + 0.5)), P((xr - 0.5, fy, fh)), P((xr, fy, fh)), P((xr, fy, 0))]
    v.tube(q, dim(v.neon(P(((xl + xr) / 2, fy, 0))[0]), 0.9), 1.5, 6)
    sg = [P((xl + 0.6, fy, fh - 1.5)), P((xr - 0.6, fy, fh - 1.5)), P((xr - 0.6, fy, fh - 0.4)), P((xl + 0.6, fy, fh - 0.4))]
    ad.polygon(sg, fill=(45, 12, 8)); v.tube(sg + [sg[0]], dim(ORANGE, 0.75), 1.0, 3)
    for k in range(2):
        xx = xl + (xr - xl) * (0.25 + 0.5 * k); wq = [P((xx - 0.45, fy, 2.5)), P((xx + 0.45, fy, 2.5)), P((xx + 0.45, fy, 3.6)), P((xx - 0.45, fy, 3.6))]
        ad.polygon(wq, fill=dim(ORANGE, rb.uniform(0.4, 0.75))); gd.polygon(wq, fill=dim(ORANGE, 0.3))
    xm = (xl + xr) / 2; dq = [P((xm - 0.55, fy, 0)), P((xm + 0.55, fy, 0)), P((xm + 0.55, fy, 2.0)), P((xm - 0.55, fy, 2.0))]
    ad.polygon(dq, fill=(10, 2, 2)); v.tube(dq, dim(ORANGE, 0.6), 1.0, 3)
    py = TY_ - 2.0                                         # the porch: posts and a sloped roof
    for xx in (xl + 0.2, xr - 0.2): v.tube([P((xx, py, 0)), P((xx, py, 2.4))], dim(ORANGE, 0.6), 1.0, 3)
    v.tube([P((xl + 0.2, py, 2.4)), P((xr - 0.2, py, 2.4)), P((xr - 0.2, fy, 2.9)), P((xl + 0.2, fy, 2.9)), P((xl + 0.2, py, 2.4))], dim(ORANGE, 0.6), 1.0, 3)
    v.tube([P((xl, py + 0.1, 0.05)), P((xr, py + 0.1, 0.05))], dim(ORANGE, 0.4), 1.0, 2)   # the boardwalk's edge
from PIL import ImageFont
def fronted(side, k):
    bs = sorted([b for b in BLD if b[0] == side], key=lambda b: b[1]); return bs[k]
def signText(text, xl, xr, z, col, size):
    q = P(((xl + xr) / 2, TY_ - 0.34, z)); f = ImageFont.truetype(os.path.join(FONTS, 'Rye-Regular.ttf'), max(8, int(v.px(size, (xl, TY_, z)))))
    gd.text(q, text, font=f, anchor='mm', fill=dim(col, 0.8), stroke_width=2 * S, stroke_fill=dim(col, 0.5))
    ad.text(q, text, font=f, anchor='mm', fill=mix(col, WHITE, 0.15))
side, x, w, h, fh = fronted(1, 0); xl, xr = bx(side, x, w); fy = TY_ - 0.33   # the saloon: a balcony, batwing doors, its sign
signText('SALOON', xl, xr, fh - 0.95, ORANGE, 0.75)
by = TY_ - 1.6
v.tube([P((xl, by, 3.0)), P((xr, by, 3.0))], ORANGE, 1.3, 5); v.tube([P((xl, by, 3.9)), P((xr, by, 3.9))], ORANGE, 1.3, 5)
for xx in np.arange(xl, xr + 0.01, 0.45): v.tube([P((xx, by, 3.0)), P((xx, by, 3.9))], dim(ORANGE, 0.7), 0.9, 3)
xm = (xl + xr) / 2
for sd in (-1, 1):
    q = [P((xm, fy - 0.01, 0.5)), P((xm + sd * 0.55, fy - 0.01, 0.6)), P((xm + sd * 0.55, fy - 0.01, 1.6)), P((xm, fy - 0.01, 1.5))]
    ad.polygon(q, fill=(40, 10, 6)); v.tube(q + [q[0]], ORANGE, 1.1, 4)
side, x, w, h, fh = fronted(-1, 0); xl, xr = bx(side, x, w)  # the jail: barred windows, its sign
signText('JAIL', xl, xr, fh - 0.95, RED, 0.8)
for k in range(2):
    xx = xl + (xr - xl) * (0.25 + 0.5 * k)
    for bxx in np.linspace(xx - 0.4, xx + 0.4, 5): v.tube([P((bxx, TY_ - 0.36, 2.5)), P((bxx, TY_ - 0.36, 3.6))], (40, 8, 8), 1.2, 0)
# vultures circling against the sun
for k, (dx, dy, sz) in enumerate(((-0.5, -0.35, 1.0), (0.35, -0.6, 0.8), (0.7, -0.1, 0.65))):
    c = (sq[0] + dx * sr, sq[1] + dy * sr); L_ = 34 * S * sz
    wing = [(c[0] - L_, c[1] - L_ * 0.25), (c[0] - L_ * 0.5, c[1] - L_ * 0.3), (c[0], c[1]), (c[0] + L_ * 0.5, c[1] - L_ * 0.3), (c[0] + L_, c[1] - L_ * 0.25)]
    ad.line(wing, fill=(16, 3, 4), width=int(5 * S * sz), joint='curve'); gd.line(wing, fill=(0, 0, 0), width=int(7 * S * sz))
v.tube([P((WTX - 2.0, WTY - 2.0, 9.0)), P((WTX - 2.0, WTY - 2.0, 12.5)), P((WTX + 2.0, WTY - 2.0, 12.5)), P((WTX + 2.0, WTY - 2.0, 9.0)), P((WTX - 2.0, WTY - 2.0, 9.0))], dim(ORANGE, 0.85), 1.4, 6)
for zz in (3.0, 6.0): v.tube([P((WTX - 1.3, WTY - 1.3, zz)), P((WTX + 1.2, WTY - 1.2, zz + 3.0))], dim(RED, 0.5), 1.0, 3)
v.tube([P((-3.5, CY_ - 0.02, 0)), P((-3.5, CY_ - 0.02, 5)), P((0, CY_ - 0.02, 8)), P((3.5, CY_ - 0.02, 5)), P((3.5, CY_ - 0.02, 0))], dim(ORANGE, 0.85), 1.4, 6)
cq = P((0, CY_ - 0.5, 14.5)); v.tube([cq, (cq[0], cq[1] - 20 * S)], ORANGE, 1.4, 5); v.tube([(cq[0] - 7 * S, cq[1] - 13 * S), (cq[0] + 7 * S, cq[1] - 13 * S)], ORANGE, 1.2, 4)
dq = [P((-0.8, CY_ - 0.52, 0)), P((-0.8, CY_ - 0.52, 2.6)), P((0, CY_ - 0.52, 3.3)), P((0.8, CY_ - 0.52, 2.6)), P((0.8, CY_ - 0.52, 0))]
ad.polygon(dq, fill=(60, 18, 12))

# ---- saguaros either side of the road ----
CAC = [(-8.5, 8.0, 6.0), (10.0, 12.0, 7.0), (-17.0, 15.0, 5.5)] if MODE == 'tall' else [(-7.5, 9.0, 6.5), (8.5, 14.0, 7.5), (-14.0, 22.0, 6.0), (16.0, 28.0, 5.5), (24.0, 16.0, 7.0), (-24.0, 34.0, 6.0)]
def capsule(segs, r3, base, col):                          # a rounded limb: outlined in light, filled dark
    rr = v.px(r3, base); ow = max(2, int(1.3 * S))
    pts = [[P(p) for p in sg] for sg in segs]
    for layer, (c, extra) in enumerate(((col, ow), ((14, 4, 4), 0))):
        for sg in pts:
            ad.line(sg, fill=c, width=int(2 * rr + 2 * extra), joint='curve')
            for q in (sg[0], sg[-1]): ad.ellipse([q[0] - rr - extra, q[1] - rr - extra, q[0] + rr + extra, q[1] + rr + extra], fill=c)
        if layer == 0:
            for sg in pts: gd.line(sg, fill=dim(col, 0.6), width=int(2 * rr + 6 * S), joint='curve')
            for sg in pts: gd.line(sg, fill=(0, 0, 0), width=int(2 * rr), joint='curve')
    for sg in pts:                                         # its ribs, and spines along them
        for f in (-0.5, 0.0, 0.5):
            dx = sg[-1][0] - sg[0][0]; dy = sg[-1][1] - sg[0][1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
            ln = [(q[0] + nx * rr * f, q[1] + ny * rr * f) for q in sg]
            ad.line(ln, fill=dim(col, 0.45), width=max(1, int(S * 0.8)))
            for k in range(1, 12):
                t = k / 12; q = (ln[0][0] + (ln[-1][0] - ln[0][0]) * t, ln[0][1] + (ln[-1][1] - ln[0][1]) * t)
                ad.point((q[0] + nx * 2 * S * (1 if f >= 0 else -1), q[1] + ny * 2 * S), fill=mix(col, WHITE, 0.4))
for x, y, h in sorted(CAC, key=lambda c: -c[1]):
    col = dim(v.neon(P((x, y, 0))[0]), 0.95); b = (x, y, 0)
    capsule([[(x, y, 0), (x, y, h)]], 0.45, b, col)
    for sd, fz, top in [(-1, 0.42, 0.75), (1, 0.55, 0.88)]:
        capsule([[(x + sd * 0.3, y, h * fz), (x + sd * 1.0, y, h * fz), (x + sd * 1.3, y, h * fz + 0.4), (x + sd * 1.3, y, h * top)]], 0.32, b, col)

# a hitching post, a water trough and a broken wagon wheel at the roadside
HX, HY, K = -3.9, 3.0, 1.0                                 # facing us, near the camera so it reads
for xx in (HX - 1.6 * K, HX + 1.6 * K): v.box(3, xx - 0.1 * K, xx + 0.1 * K, HY - 0.1 * K, HY + 0.1 * K, 0, 1.2 * K, fill=(14, 4, 4))
v.box(3, HX - 1.2 * K, HX + 1.2 * K, HY - 0.7 * K, HY - 0.15 * K, 0, 0.7 * K, fill=(15, 4, 4))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((HX - 1.7 * K, HY, 1.15 * K)), P((HX + 1.7 * K, HY, 1.15 * K))], ORANGE, 1.8, 6)
for xx in (HX - 1.6 * K, HX + 1.6 * K): v.tube([P((xx, HY - 0.1 * K, 0)), P((xx, HY - 0.1 * K, 1.2 * K))], dim(ORANGE, 0.8), 1.5, 5)
ty0 = HY - 0.71 * K
v.tube([P((HX - 1.2 * K, ty0, 0.7 * K)), P((HX + 1.2 * K, ty0, 0.7 * K)), P((HX + 1.2 * K, ty0, 0)), P((HX - 1.2 * K, ty0, 0)), P((HX - 1.2 * K, ty0, 0.7 * K))], dim(ORANGE, 0.75), 1.5, 5)
v.tube([P((HX - 1.1 * K, ty0, 0.55 * K)), P((HX + 1.1 * K, ty0, 0.55 * K))], dim(RED, 0.7), 1.0, 3)   # the water line
wr = 1.15 * K; wc = np.array((HX - 1.6 * K - 0.6, HY - 0.9, wr))   # the wheel, leaning on the left-hand post
def wp(t, r): return P(wc + (r * math.cos(t), -0.35 * r * math.sin(t), r * math.sin(t)))
v.tube([wp(t, wr) for t in np.linspace(0, 2 * math.pi, 56)], dim(ORANGE, 0.9), 2.0, 7)
v.tube([wp(t, wr * 0.9) for t in np.linspace(0, 2 * math.pi, 56)], dim(ORANGE, 0.55), 1.0, 3)
v.tube([wp(t, 0.18 * K) for t in np.linspace(0, 2 * math.pi, 20)], ORANGE, 1.4, 4)
for k in range(12):
    if k in (3, 4): continue                               # broken spokes
    t = 2 * math.pi * k / 12; v.tube([wp(t, 0.18 * K), wp(t, wr * 0.9)], dim(ORANGE, 0.7), 1.3, 4)
v.tube([wp(2 * math.pi * 3.5 / 12, 0.18 * K), wp(2 * math.pi * 3.5 / 12, wr * 0.45)], dim(ORANGE, 0.7), 1.3, 4)   # a snapped stub
# tumbleweeds rolling across the road, dust behind them
rt = random.Random(12)
for tx, ty, tr in ((2.0, 4.0, 0.85), (-0.6, 10.0, 0.7)):
    c3 = np.array((tx, ty, tr)); q = P(c3); r_ = v.px(tr, c3)
    dust = Image.new('L', (WS, HS)); ImageDraw.Draw(dust).ellipse([q[0] - r_ * 4, q[1] + r_ * 0.2, q[0] + r_ * 0.5, q[1] + r_ * 1.0], fill=40)
    v.art = ImageChops.add(v.art, Image.merge('RGB', [dust.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.45, 0.3)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
    for k in range(30):
        a0 = rt.uniform(0, 360); r2 = r_ * rt.uniform(0.4, 1.0)
        ad.arc([q[0] - r2, q[1] - r2, q[0] + r2, q[1] + r2], a0, a0 + rt.uniform(60, 200), fill=dim(ORANGE, rt.uniform(0.5, 0.9)), width=max(2, int(1.6 * S)))
    gd.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], outline=dim(ORANGE, 0.4), width=2 * S)
# heat haze over the town and the road, dust in the air
hz2 = Image.new('L', (WS, HS)); hzd = ImageDraw.Draw(hz2)
for k in range(9):
    y = P((0, 60, 0))[1] - k * 7 * S; x0 = WS * 0.2 + 30 * S * math.sin(k)
    hzd.line([(x0, y), (x0 + WS * 0.6, y + 3 * S * math.sin(k * 1.7))], fill=26 - 2 * k, width=2 * S)
hz2 = hz2.filter(ImageFilter.GaussianBlur(3 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [hz2.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.5, 0.3)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
rd = random.Random(5)
for _ in range(90):
    x, y, z = rd.uniform(-20, 20), rd.uniform(0, 50), rd.uniform(0.2, 6); q = P((x, y, z))
    ad.point(q, fill=dim(ORANGE, rd.uniform(0.25, 0.6)))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('GUNSLINGER', 'Rye-Regular.ttf', 108, 105, 'metal', spacing=6)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_GS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs_ - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'GS')
